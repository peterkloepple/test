// ===========================================================================
//  ToolsModel.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
//  Netz-Tools: IP-Rechner, Namen, Wegverfolgung, Wake-on-LAN, SNMP
// ===========================================================================
import Foundation
import Darwin

final class ToolsModel: ObservableObject {
    @Published var calc: String { didSet { UserDefaults.standard.set(calc, forKey: "nt_calc") } }
    @Published var calc2 = ""
    @Published var dns = ""
    @Published var trace: String { didSet { UserDefaults.standard.set(trace, forKey: "nt_tr") } }
    @Published var mac: String { didSet { UserDefaults.standard.set(mac, forKey: "nt_mac") } }
    @Published var macIP: String { didSet { UserDefaults.standard.set(macIP, forKey: "nt_macip") } }
    @Published var snmpIP = ""
    @Published var out: [TermLine] = []
    @Published var busy = false

    private let stop = StopFlag()

    init() {
        let d = UserDefaults.standard
        let own = Net.localIPv4()
        let prefix = own.flatMap { Net.ipToUInt($0.mask) }.map { $0.nonzeroBitCount } ?? 24
        calc = d.string(forKey: "nt_calc") ?? "\(own?.ip ?? "192.168.0.10")/\(prefix)"
        trace = d.string(forKey: "nt_tr") ?? "1.1.1.1"
        mac = d.string(forKey: "nt_mac") ?? ""
        macIP = d.string(forKey: "nt_macip") ?? ""
    }

    private func add(_ k: LineKind, _ t: String) {
        DispatchQueue.main.async {
            self.out.append(TermLine(kind: k, text: t))
            if self.out.count > 1000 { self.out.removeFirst(200) }
        }
    }

    private func run(_ title: String, _ work: @escaping () -> Void) {
        if busy { return }
        LocalNet.shared.trigger()
        busy = true
        stop.reset()
        add(.tx, title)
        let t = Thread {
            work()
            DispatchQueue.main.async { self.busy = false }
        }
        t.start()
    }

    func halt() { stop.set() }
    func clear() { out = [] }

    // ------------------------------------------------------- IP-Rechner
    func calculate() {
        guard let a = Net4.parse(calc) else {
            add(.info, "Adresse / Maske nicht lesbar (z.B. 192.168.10.20/24 oder 192.168.10.20 255.255.255.0)")
            return
        }
        let n = a.net
        let m = Net4.mask(n.prefix)
        add(.tx, "IP-Rechner \(Net.uintToIP(a.ip))/\(n.prefix)")
        add(.rx, "Netz            \(n.text)")
        add(.rx, "Maske           \(Net.uintToIP(m))")
        add(.rx, "Wildcard        \(Net.uintToIP(~m))")
        if n.prefix < 31 {
            add(.rx, "Erste Adresse   \(Net.uintToIP(n.base + 1))")
            add(.rx, "Letzte Adresse  \(Net.uintToIP(n.last - 1))")
            add(.rx, "Rundruf         \(Net.uintToIP(n.last))")
        }
        add(.rx, "Geräte          \(n.usable)")
        add(.rx, Subnets.isPrivate(a.ip) ? "Privater Bereich" : "Kein privater Bereich")
        let t = calc2.trimmingCharacters(in: .whitespaces)
        if t.isEmpty { return }
        guard let b = Net4.parse(t) else { add(.info, "Zweite Adresse nicht lesbar"); return }
        if t.contains("/") || t.contains(" ") {
            let same = n.contains(b.ip) && b.net.contains(a.ip)
            if same && b.net != n {
                add(.info, "Beide sehen sich, haben aber verschiedene Masken (/\(n.prefix) und /\(b.net.prefix))")
            } else {
                add(same ? .rx : .info, same ? "Im selben Netz: ja" : "Im selben Netz: NEIN - nur über einen Router")
            }
        } else {
            let same = n.contains(b.ip)
            add(same ? .rx : .info, same ? "\(Net.uintToIP(b.ip)) ist im selben Netz"
                                         : "\(Net.uintToIP(b.ip)) ist NICHT im selben Netz - nur über einen Router")
        }
    }

    // ------------------------------------------------------------ Namen
    func resolve() {
        let q = dns.trimmingCharacters(in: .whitespaces)
        if q.isEmpty { return }
        run("Auflösen: \(q)") {
            if Net.isIPv4(q) {
                let n = Net.reverseDNS(q)
                self.add(n.isEmpty ? .info : .rx, n.isEmpty ? "DNS: kein Name eingetragen" : "DNS: \(n)")
                let r = Udp.ask(q, ["n": (137, Nbns.query)])
                if let raw = r["n"] {
                    let b = Nbns.parse(raw)
                    let g = b.group.isEmpty ? "" : "  Gruppe \(b.group)"
                    let m = b.mac.isEmpty ? "" : "  MAC \(b.mac)"
                    self.add(.rx, "NetBIOS: \(b.name)\(g)\(m)")
                } else {
                    self.add(.info, "NetBIOS: keine Antwort")
                }
            } else if let ip = Net.resolveIPv4(q) {
                self.add(.rx, "\(q) = \(ip)")
            } else {
                self.add(.info, "\(q): Name nicht gefunden")
            }
        }
    }

    // ---------------------------------------------------- Wegverfolgung
    func startTrace() {
        let q = trace.trimmingCharacters(in: .whitespaces)
        if q.isEmpty { return }
        run("Weg zu \(q)") {
            guard let ip = Net.resolveIPv4(q) else { self.add(.info, "Name nicht gefunden"); return }
            var silent = 0
            var arrived = false
            Trace.run(ip, stop: self.stop) { h in
                if h.ip.isEmpty {
                    silent += 1
                    self.add(.info, String(format: "%2d", h.ttl) + "  * keine Antwort")
                    if silent >= 5 { self.stop.set() }
                } else {
                    silent = 0
                    arrived = h.reached
                    let n = Net.reverseDNS(h.ip)
                    let no = String(format: "%2d", h.ttl)
                    let ms = String(format: "%.0f ms", h.ms)
                    self.add(.rx, "\(no)  \(h.ip)  \(ms)  \(n)")
                }
            }
            self.add(arrived ? .rx : .info, arrived ? "Ziel erreicht" : "Ziel nicht erreicht oder antwortet nicht auf Ping")
        }
    }

    // ------------------------------------------------------ Wake-on-LAN
    /// iOS verbietet Apps ohne Sonderrecht den Rundruf. Gesendet wird
    /// deshalb an die Adresse des Geraets; der Rundruf wird versucht und
    /// das Ergebnis ehrlich gemeldet.
    func wake() {
        let hex = mac.filter { $0.isHexDigit }
        var pairs = ""
        for (i, ch) in hex.enumerated() {
            if i > 0 && i % 2 == 0 { pairs += " " }
            pairs.append(ch)
        }
        guard hex.count == 12, let b = Txt.parseHex(pairs) else {
            add(.info, "MAC-Adresse prüfen (12 Hex-Zeichen, z.B. 00:60:74:12:34:56)")
            return
        }
        let host = macIP.trimmingCharacters(in: .whitespaces)
        run("Wake-on-LAN \(mac)") {
            var pkt = [UInt8](repeating: 0xFF, count: 6)
            for _ in 0..<16 { pkt.append(contentsOf: [UInt8](b)) }
            let fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)
            if fd < 0 { self.add(.info, "Kein Socket verfügbar"); return }
            defer { Darwin.close(fd) }
            var one: Int32 = 1
            _ = setsockopt(fd, SOL_SOCKET, SO_BROADCAST, &one, socklen_t(MemoryLayout<Int32>.size))
            if !host.isEmpty {
                if let ip = Net.resolveIPv4(host) {
                    var err: Int32 = 0
                    for _ in 0..<3 { for p in [9, 7] { err = Net.sendTo(fd, pkt, ip, p) } }
                    self.add(err == 0 ? .rx : .info, err == 0 ? "An \(ip) gesendet" : "An \(ip): nicht gesendet (Fehler \(err))")
                } else { self.add(.info, "Adresse nicht gefunden: \(host)") }
            }
            if let own = Subnets.ownNet() {
                let bc = Net.uintToIP(own.last)
                let err = Net.sendTo(fd, pkt, bc, 9)
                self.add(err == 0 ? .rx : .info,
                         err == 0 ? "Rundruf an \(bc) abgeschickt - ob iOS ihn wirklich hinauslässt, sieht die App nicht"
                                  : "Rundruf an \(bc) von iOS abgelehnt (Fehler \(err))")
            }
        }
    }

    // ------------------------------------------------------------- SNMP
    func readSNMP() {
        let q = snmpIP.trimmingCharacters(in: .whitespaces)
        if q.isEmpty { return }
        let c0 = UserDefaults.standard.string(forKey: "snmp_comm") ?? "public"
        let c = c0.isEmpty ? "public" : c0
        run("SNMP \(q)") {
            guard let ip = Net.resolveIPv4(q) else { self.add(.info, "Name nicht gefunden"); return }
            guard let s = Snmp.system(ip, community: c) else {
                self.add(.info, "Keine Antwort (SNMP aus oder anderer Community-Name als eingestellt)")
                return
            }
            for (k, t) in [("name", "Name"), ("descr", "Beschreibung"), ("location", "Standort")] {
                if let v = s[k] { self.add(.rx, "\(t): \(v)") }
            }
            let ifs = Snmp.walk(ip, "1.3.6.1.2.1.2.2.1.2", community: c, limit: 200, stop: self.stop)
            let states = Snmp.walk(ip, "1.3.6.1.2.1.2.2.1.8", community: c, limit: 200, stop: self.stop)
            var up: [String: Bool] = [:]
            for (i, v) in states { up[i] = v.raw.last == 1 }
            for (i, v) in ifs {
                self.add(up[i] == true ? .rx : .info, "Anschluss \(i): \(v.text)  \(up[i] == true ? "verbunden" : "nicht verbunden")")
            }
            let arp = Snmp.walk(ip, Snmp.arpTable, community: c, limit: 2000, stop: self.stop)
            if !arp.isEmpty { self.add(.tx, "Geräte in seiner Tabelle: \(arp.count)") }
            for (rest, v) in arp where v.raw.count == 6 {
                let a = rest.split(separator: ".").suffix(4).joined(separator: ".")
                let m = v.raw.map { String(format: "%02X", $0) }.joined(separator: ":")
                self.add(.rx, "\(a)  \(m)  \(macVendor(m))")
            }
        }
    }

    func exportData() -> ExportData {
        return ExportData(name: "Netz_Tools", title: "Netz-Tools - T. Pfeiffer", heads: ["Ausgabe"], widths: [1],
                          rows: out.map { [$0.text] })
    }
}
