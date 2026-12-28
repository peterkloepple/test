// ===========================================================================
//  NetScan.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
//  Such-Grundlagen: viele TCP-Verbindungen gleichzeitig (ein Thread, poll),
//  Ping-Rundgang, UDP-Abfragen, Wegverfolgung, Netz-Rechnung.
//  Alles blockierend -> nur aus Hintergrund-Threads aufrufen.
// ===========================================================================
import Foundation
import Darwin

// ===========================================================================
//  IPv4-Netz
// ===========================================================================
struct Net4: Hashable {
    let base: UInt32
    let prefix: Int

    init(ip: UInt32, prefix: Int) {
        let p = Swift.max(0, Swift.min(32, prefix))
        self.prefix = p
        self.base = ip & Net4.mask(p)
    }

    static func mask(_ prefix: Int) -> UInt32 {
        if prefix <= 0 { return 0 }
        if prefix >= 32 { return 0xFFFF_FFFF }
        return ~UInt32(0) << UInt32(32 - prefix)
    }

    /// "192.168.0.5/24", "192.168.0.5 255.255.255.0", "192.168.0.5" (= /24)
    static func parse(_ text: String) -> (ip: UInt32, net: Net4)? {
        let t = text.trimmingCharacters(in: .whitespaces)
        let parts = t.split(whereSeparator: { $0 == "/" || $0 == " " }).map(String.init)
        guard let first = parts.first, let ip = Net.ipToUInt(first) else { return nil }
        if parts.count == 1 { return (ip, Net4(ip: ip, prefix: 24)) }
        if let p = Int(parts[1]), p >= 0, p <= 32 { return (ip, Net4(ip: ip, prefix: p)) }
        if let m = Net.ipToUInt(parts[1]) {
            let p = m.nonzeroBitCount
            return mask(p) == m ? (ip, Net4(ip: ip, prefix: p)) : nil
        }
        return nil
    }

    var last: UInt32 { base | ~Net4.mask(prefix) }
    var text: String { "\(Net.uintToIP(base))/\(prefix)" }
    func contains(_ ip: UInt32) -> Bool { (ip & Net4.mask(prefix)) == base }
    var usable: Int {
        if prefix >= 31 { return prefix == 32 ? 1 : 2 }
        return Int(last - base) - 1
    }
}

// ===========================================================================
//  Viele TCP-Verbindungen gleichzeitig
// ===========================================================================
enum Mass {
    /// Erlaubte Zahl offener Sockets anheben (iOS startet mit 256)
    static let fdLimit: Int = {
        var r = rlimit()
        guard getrlimit(RLIMIT_NOFILE, &r) == 0 else { return 256 }
        if r.rlim_cur < 2048 {
            var n = r
            n.rlim_cur = Swift.min(rlim_t(2048), r.rlim_max)
            if setrlimit(RLIMIT_NOFILE, &n) == 0 { r = n }
        }
        return Int(Swift.min(r.rlim_cur, rlim_t(2048)))
    }()

    private struct Slot {
        let fd: Int32
        let idx: Int
        let t0: Double
    }

    private static func clock() -> Double {
        return ProcessInfo.processInfo.systemUptime
    }

    /// Prueft count Ziele. at(i) liefert Adresse und Port. result kommt fuer
    /// jedes Ziel genau einmal (im aufrufenden Thread), tick etwa 5x je Sekunde.
    static func tcp(count: Int, parallel: Int, timeout: Double, stop: StopFlag,
                    at: (Int) -> (String, Int),
                    tick: ((Int) -> Void)? = nil,
                    result: (Int, ProbeResult, Double) -> Void) {
        if count <= 0 { return }
        var limit = Swift.max(8, Swift.min(parallel, fdLimit - 80))
        var slots: [Slot] = []
        slots.reserveCapacity(limit)
        var again: [Int] = []
        var next = 0
        var done = 0
        var lastTick = clock()

        while !stop.isSet && (next < count || !again.isEmpty || !slots.isEmpty) {
            // auffuellen
            while slots.count < limit && (next < count || !again.isEmpty) {
                let idx: Int
                if let r = again.popLast() { idx = r } else { idx = next; next += 1 }
                let (ip, port) = at(idx)
                guard port > 0, port < 65536, var addr = Net.makeAddr(ip, UInt16(port)) else {
                    done += 1; result(idx, .timeout, 0); continue
                }
                let fd = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP)
                if fd < 0 {
                    // keine Sockets mehr frei: weniger gleichzeitig, spaeter wiederholen
                    again.append(idx)
                    limit = Swift.max(8, slots.count * 3 / 4)
                    if slots.isEmpty { usleep(50_000) }
                    break
                }
                var one: Int32 = 1
                _ = setsockopt(fd, SOL_SOCKET, SO_NOSIGPIPE, &one, socklen_t(MemoryLayout<Int32>.size))
                _ = fcntl(fd, F_SETFL, fcntl(fd, F_GETFL, 0) | O_NONBLOCK)
                let rc = withUnsafePointer(to: &addr) { ptr -> Int32 in
                    ptr.withMemoryRebound(to: sockaddr.self, capacity: 1) { sp in
                        Darwin.connect(fd, sp, socklen_t(MemoryLayout<sockaddr_in>.size))
                    }
                }
                let err = rc == 0 ? 0 : errno
                if err == EINPROGRESS {
                    slots.append(Slot(fd: fd, idx: idx, t0: clock()))
                } else {
                    Darwin.close(fd)
                    done += 1
                    result(idx, err == 0 ? .open : (err == ECONNREFUSED ? .refused : .timeout), 0)
                }
            }
            // warten
            if !slots.isEmpty {
                var pfds = slots.map { pollfd(fd: $0.fd, events: Int16(POLLOUT), revents: 0) }
                let pr = poll(&pfds, nfds_t(pfds.count), 25)
                if pr < 0 && errno == EINVAL { limit = Swift.max(8, limit / 2) }
                let now = clock()
                var keep: [Slot] = []
                keep.reserveCapacity(slots.count)
                for i in 0..<slots.count {
                    let s = slots[i]
                    if pr > 0 && pfds[i].revents != 0 {
                        var soErr: Int32 = 0
                        var len = socklen_t(MemoryLayout<Int32>.size)
                        _ = getsockopt(s.fd, SOL_SOCKET, SO_ERROR, &soErr, &len)
                        Darwin.close(s.fd)
                        done += 1
                        let ms = (now - s.t0) * 1000
                        result(s.idx, soErr == 0 ? .open : (soErr == ECONNREFUSED ? .refused : .timeout), ms)
                    } else if now - s.t0 > timeout {
                        Darwin.close(s.fd)
                        done += 1
                        result(s.idx, .timeout, 0)
                    } else {
                        keep.append(s)
                    }
                }
                slots = keep
            }
            let now = clock()
            if now - lastTick > 0.2 { lastTick = now; tick?(done) }
        }
        for s in slots { Darwin.close(s.fd) }
        tick?(done)
    }
}

// ===========================================================================
//  ICMP-Ping ohne Root (SOCK_DGRAM / IPPROTO_ICMP, unter iOS erlaubt)
// ===========================================================================
final class Pinger {
    private let ip: String
    private var fd: Int32 = -1
    private var seq: UInt16 = 0
    private let ident = UInt16.random(in: 1...0xFFFE)

    init?(ip: String) {
        self.ip = ip
        fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_ICMP)
        if fd < 0 { return nil }
    }

    deinit {
        if fd >= 0 { Darwin.close(fd) }
    }

    static func checksum(_ b: [UInt8]) -> UInt16 {
        var sum: UInt32 = 0
        var i = 0
        while i + 1 < b.count {
            sum += (UInt32(b[i]) << 8) | UInt32(b[i + 1])
            i += 2
        }
        if i < b.count { sum += UInt32(b[i]) << 8 }
        while (sum >> 16) != 0 { sum = (sum & 0xFFFF) + (sum >> 16) }
        return ~UInt16(sum & 0xFFFF)
    }

    static func packet(ident: UInt16, seq: UInt16) -> [UInt8] {
        var pkt = [UInt8](repeating: 0, count: 40)
        pkt[0] = 8
        pkt[4] = UInt8(ident >> 8); pkt[5] = UInt8(ident & 0xFF)
        pkt[6] = UInt8(seq >> 8); pkt[7] = UInt8(seq & 0xFF)
        for i in 8..<pkt.count { pkt[i] = UInt8(i & 0xFF) }
        let ck = checksum(pkt)
        pkt[2] = UInt8(ck >> 8); pkt[3] = UInt8(ck & 0xFF)
        return pkt
    }

    /// Beginn der ICMP-Nachricht (iOS liefert den IP-Kopf mit)
    static func icmpOffset(_ b: [UInt8]) -> Int {
        if let f = b.first, (f >> 4) == 4 { return Int(f & 0x0F) * 4 }
        return 0
    }

    /// Antwortzeit in ms oder nil bei Zeitueberschreitung
    func ping(timeout: Double = 1.0) -> Double? {
        seq &+= 1
        let t0 = ProcessInfo.processInfo.systemUptime
        if Net.sendTo(fd, Pinger.packet(ident: ident, seq: seq), ip, 0) != 0 { return nil }
        while true {
            let left = timeout - (ProcessInfo.processInfo.systemUptime - t0)
            if left <= 0 || !Net.readable(fd, left) { return nil }
            guard let r = Net.recvFrom(fd, size: 1500) else { return nil }
            let off = Pinger.icmpOffset(r.data)
            // Absender pruefen: jeder ICMP-Socket sieht auch fremde Antworten
            if r.ip == ip && r.data.count >= off + 8 && r.data[off] == 0 {
                let rseq = (UInt16(r.data[off + 6]) << 8) | UInt16(r.data[off + 7])
                if rseq == seq { return (ProcessInfo.processInfo.systemUptime - t0) * 1000.0 }
            }
        }
    }

    /// Alle Adressen ueber EINEN Socket anpingen -> Adresse: Antwortzeit ms
    static func sweep(_ hosts: [String], rounds: Int = 2, wait: Double = 1.0, stop: StopFlag,
                      tick: ((Int) -> Void)? = nil) -> [String: Double] {
        var out: [String: Double] = [:]
        let fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_ICMP)
        if fd < 0 { return out }
        defer { Darwin.close(fd) }
        let ident = UInt16.random(in: 1...0xFFFE)
        let wanted = Set(hosts)
        var sentAt: [String: Double] = [:]
        func collect(_ seconds: Double) {
            let end = ProcessInfo.processInfo.systemUptime + seconds
            repeat {
                let left = end - ProcessInfo.processInfo.systemUptime
                if !Net.readable(fd, left) { return }
                while let r = Net.recvFrom(fd, size: 1500) {
                    let off = icmpOffset(r.data)
                    if r.data.count >= off + 8 && r.data[off] == 0 && wanted.contains(r.ip) && out[r.ip] == nil {
                        out[r.ip] = (ProcessInfo.processInfo.systemUptime - (sentAt[r.ip] ?? 0)) * 1000.0
                    }
                }
            } while ProcessInfo.processInfo.systemUptime < end && !stop.isSet
        }
        var n = 0
        for round in 0..<rounds {
            for h in hosts where out[h] == nil {
                if stop.isSet { return out }
                sentAt[h] = ProcessInfo.processInfo.systemUptime
                _ = Net.sendTo(fd, packet(ident: ident, seq: UInt16(round + 1)), h, 0)
                n += 1
                if n % 16 == 0 { collect(0.012); tick?(n) }
            }
            collect(wait)
        }
        return out
    }
}

// ===========================================================================
//  Wegverfolgung per ICMP mit steigender TTL
// ===========================================================================
struct Hop {
    let ttl: Int
    let ip: String
    let ms: Double
    let reached: Bool
}

enum Trace {
    static func run(_ ip: String, maxHops: Int = 20, timeout: Double = 1.2, stop: StopFlag,
                    onHop: (Hop) -> Void) {
        let fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_ICMP)
        if fd < 0 { return }
        defer { Darwin.close(fd) }
        let ident = UInt16.random(in: 1...0xFFFE)
        for ttl in 1...maxHops {
            if stop.isSet { return }
            var t = Int32(ttl)
            _ = setsockopt(fd, IPPROTO_IP, IP_TTL, &t, socklen_t(MemoryLayout<Int32>.size))
            var hop = Hop(ttl: ttl, ip: "", ms: 0, reached: false)
            for attempt in 0..<2 {
                let seq = UInt16(ttl * 8 + attempt)
                let t0 = ProcessInfo.processInfo.systemUptime
                _ = Net.sendTo(fd, Pinger.packet(ident: ident, seq: seq), ip, 0)
                while true {
                    let left = timeout - (ProcessInfo.processInfo.systemUptime - t0)
                    if left <= 0 || !Net.readable(fd, left) { break }
                    guard let r = Net.recvFrom(fd, size: 1500) else { break }
                    let d = r.data
                    let off = Pinger.icmpOffset(d)
                    guard d.count >= off + 8 else { continue }
                    let ms = (ProcessInfo.processInfo.systemUptime - t0) * 1000
                    if d[off] == 0 && r.ip == ip {
                        let rseq = (UInt16(d[off + 6]) << 8) | UInt16(d[off + 7])
                        if rseq == seq { hop = Hop(ttl: ttl, ip: r.ip, ms: ms, reached: true); break }
                    } else if d[off] == 11 || d[off] == 3 {
                        // im Fehlerpaket steckt unser Ping: Kennung und Nummer vergleichen
                        let inner = off + 8
                        guard d.count > inner else { continue }
                        let q = inner + Int(d[inner] & 0x0F) * 4
                        guard d.count >= q + 8 else { continue }
                        let rid = (UInt16(d[q + 4]) << 8) | UInt16(d[q + 5])
                        let rseq = (UInt16(d[q + 6]) << 8) | UInt16(d[q + 7])
                        if rid == ident && rseq == seq {
                            hop = Hop(ttl: ttl, ip: r.ip, ms: ms, reached: false)
                            break
                        }
                    }
                }
                if !hop.ip.isEmpty || stop.isSet { break }
            }
            onHop(hop)
            if hop.reached { return }
        }
    }
}

// ===========================================================================
//  UDP-Abfragen
// ===========================================================================
enum Udp {
    /// Mehrere Fragen gleichzeitig an EIN Geraet -> Antworten nach Namen
    static func ask(_ ip: String, _ probes: [String: (Int, [UInt8])], timeout: Double = 1.0) -> [String: [UInt8]] {
        var out: [String: [UInt8]] = [:]
        var socks: [(String, Int32)] = []
        for (name, p) in probes {
            let fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)
            if fd < 0 { continue }
            if Net.sendTo(fd, p.1, ip, p.0) != 0 { Darwin.close(fd); continue }
            socks.append((name, fd))
        }
        defer { for s in socks { Darwin.close(s.1) } }
        let t0 = ProcessInfo.processInfo.systemUptime
        while out.count < socks.count {
            let left = timeout - (ProcessInfo.processInfo.systemUptime - t0)
            if left <= 0 { break }
            let open = socks.filter { out[$0.0] == nil }
            var pf = open.map { pollfd(fd: $0.1, events: Int16(POLLIN), revents: 0) }
            if poll(&pf, nfds_t(pf.count), Int32(left * 1000)) <= 0 { break }
            for i in 0..<open.count where pf[i].revents != 0 {
                if let r = Net.recvFrom(open[i].1), r.ip == ip { out[open[i].0] = r.data }
            }
        }
        return out
    }

    /// Eine Frage an viele Adressen ueber einen Socket -> wer geantwortet hat
    static func sweep(_ hosts: [String], port: Int, data: [UInt8], wait: Double = 1.2, stop: StopFlag) -> [String: [UInt8]] {
        var out: [String: [UInt8]] = [:]
        let fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)
        if fd < 0 { return out }
        defer { Darwin.close(fd) }
        let wanted = Set(hosts)
        func drain() {
            while let r = Net.recvFrom(fd) {
                if wanted.contains(r.ip) && out[r.ip] == nil { out[r.ip] = r.data }
            }
        }
        for (i, h) in hosts.enumerated() {
            if stop.isSet { return out }
            _ = Net.sendTo(fd, data, h, port)
            if i % 16 == 15 { usleep(8_000); drain() }
        }
        let end = ProcessInfo.processInfo.systemUptime + wait
        while !stop.isSet {
            let left = end - ProcessInfo.processInfo.systemUptime
            if left <= 0 || !Net.readable(fd, left) { break }
            drain()
        }
        return out
    }
}
