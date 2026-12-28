// ===========================================================================
//  Snmp.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
//  SNMP v1 / v2c (nur lesen), NetBIOS-Auskunft, weitere Subnetze finden.
//  Alles UDP an einzelne Adressen - dafuer braucht iOS keine Sonderrechte.
// ===========================================================================
import Foundation
import Darwin

struct VarBind {
    let oid: String
    let tag: UInt8
    let raw: [UInt8]
    var text: String {
        return String(decoding: raw, as: UTF8.self)
            .components(separatedBy: .whitespacesAndNewlines).filter { !$0.isEmpty }.joined(separator: " ")
    }
}

enum Snmp {
    static let sysDescr = "1.3.6.1.2.1.1.1.0"
    static let sysName = "1.3.6.1.2.1.1.5.0"
    static let sysLocation = "1.3.6.1.2.1.1.6.0"
    static let ifAddrMask = "1.3.6.1.2.1.4.20.1.3"
    static let routeMask = "1.3.6.1.2.1.4.21.1.11"
    static let cidrRoute = "1.3.6.1.2.1.4.24.4.1.5"
    static let arpTable = "1.3.6.1.2.1.4.22.1.2"

    // ------------------------------------------------------------- BER
    static func ber(_ tag: UInt8, _ p: [UInt8]) -> [UInt8] {
        let n = p.count
        if n < 128 { return [tag, UInt8(n)] + p }
        if n < 256 { return [tag, 0x81, UInt8(n)] + p }
        return [tag, 0x82, UInt8((n >> 8) & 0xFF), UInt8(n & 0xFF)] + p
    }

    static func berOID(_ text: String) -> [UInt8] {
        let parts = text.split(separator: ".").compactMap { UInt32($0) }
        guard parts.count >= 2 else { return [] }
        var out: [UInt8] = [UInt8(parts[0] * 40 + parts[1])]
        for v in parts.dropFirst(2) {
            var p = v
            var chunk: [UInt8] = [UInt8(p & 0x7F)]
            p >>= 7
            while p > 0 {
                chunk.insert(UInt8(p & 0x7F) | 0x80, at: 0)
                p >>= 7
            }
            out += chunk
        }
        return out
    }

    static func oidText(_ raw: [UInt8]) -> String {
        guard let f = raw.first else { return "" }
        var parts: [UInt32] = [UInt32(f) / 40, UInt32(f) % 40]
        var val: UInt32 = 0
        for b in raw.dropFirst() {
            val = (val << 7) | UInt32(b & 0x7F)
            if b & 0x80 == 0 { parts.append(val); val = 0 }
        }
        return parts.map { String($0) }.joined(separator: ".")
    }

    static func items(_ d: [UInt8]) -> [(tag: UInt8, val: [UInt8])] {
        var out: [(tag: UInt8, val: [UInt8])] = []
        var pos = 0
        while pos + 2 <= d.count {
            let tag = d[pos]
            var ln = Int(d[pos + 1])
            pos += 2
            if ln & 0x80 != 0 {
                let n = ln & 0x7F
                if n > 4 || pos + n > d.count { return out }
                ln = 0
                for i in 0..<n { ln = (ln << 8) | Int(d[pos + i]) }
                pos += n
            }
            if pos + ln > d.count { return out }
            out.append((tag: tag, val: Array(d[pos..<(pos + ln)])))
            pos += ln
        }
        return out
    }

    static func varbinds(_ data: [UInt8]) -> [VarBind] {
        var out: [VarBind] = []
        func walk(_ buf: [UInt8], _ depth: Int) {
            let it = items(buf)
            if it.count == 2 && it[0].tag == 6 {
                out.append(VarBind(oid: oidText(it[0].val), tag: it[1].tag, raw: it[1].val))
                return
            }
            if depth < 8 {
                for x in it where x.tag & 0x20 != 0 { walk(x.val, depth + 1) }
            }
        }
        walk(data, 0)
        return out
    }

    // --------------------------------------------------------- Anfragen
    static func get(_ oids: [String], version: UInt8, community: String) -> [UInt8] {
        var vbs: [UInt8] = []
        for o in oids { vbs += ber(0x30, ber(6, berOID(o)) + [5, 0]) }
        let body: [UInt8] = ber(2, [1]) + ber(2, [0]) + ber(2, [0]) + ber(0x30, vbs)
        let pdu = ber(0xA0, body)
        return ber(0x30, ber(2, [version]) + ber(4, Array(community.utf8)) + pdu)
    }

    static func next(_ oid: String, version: UInt8, community: String, rid: Int) -> [UInt8] {
        let vb = ber(0x30, ber(0x30, ber(6, berOID(oid)) + [5, 0]))
        let r = ber(2, [UInt8((rid >> 8) & 0x7F), UInt8(rid & 0xFF)])
        let pdu: [UInt8]
        if version == 1 {
            pdu = ber(0xA5, r + ber(2, [0]) + ber(2, [24]) + vb)      // GetBulk
        } else {
            pdu = ber(0xA1, r + ber(2, [0]) + ber(2, [0]) + vb)       // GetNext
        }
        return ber(0x30, ber(2, [version]) + ber(4, Array(community.utf8)) + pdu)
    }

    /// Beschreibung, Name, Standort; nil = keine Antwort
    static func system(_ ip: String, community: String, timeout: Double = 1.0) -> [String: String]? {
        let r = Udp.ask(ip, ["v2": (161, get([sysDescr, sysName, sysLocation], version: 1, community: community)),
                             "v1": (161, get([sysDescr, sysName], version: 0, community: community))], timeout: timeout)
        guard let d = r["v2"] ?? r["v1"] else { return nil }
        return parseSystem(d)
    }

    static func parseSystem(_ d: [UInt8]) -> [String: String] {
        var out: [String: String] = [:]
        for v in varbinds(d) where v.tag == 4 && !v.text.isEmpty {
            if v.oid == sysDescr { out["descr"] = String(v.text.prefix(140)) }
            if v.oid == sysName { out["name"] = v.text }
            if v.oid == sysLocation { out["location"] = v.text }
        }
        return out
    }

    /// Teilbaum lesen -> [(Rest der OID, Wert)]
    static func walk(_ ip: String, _ base: String, community: String, limit: Int, stop: StopFlag) -> [(String, VarBind)] {
        var out: [(String, VarBind)] = []
        let fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)
        if fd < 0 { return out }
        defer { Darwin.close(fd) }
        var cur = base
        var version: UInt8 = 1
        var rid = 100
        while out.count < limit && !stop.isSet {
            rid += 1
            var data: [UInt8] = []
            for _ in 0..<2 {
                _ = Net.sendTo(fd, next(cur, version: version, community: community, rid: rid), ip, 161)
                if Net.readable(fd, 1.2), let r = Net.recvFrom(fd, size: 65535), r.ip == ip {
                    data = r.data
                    break
                }
            }
            if data.isEmpty {
                if version == 1 && out.isEmpty { version = 0; continue }
                break
            }
            var moved = false
            for v in varbinds(data) {
                if !v.oid.hasPrefix(base + ".") || v.tag == 0x80 || v.tag == 0x81 || v.tag == 0x82 { return out }
                if v.oid == cur { continue }
                out.append((String(v.oid.dropFirst(base.count + 1)), v))
                cur = v.oid
                moved = true
                if out.count >= limit { break }
            }
            if !moved { break }
        }
        return out
    }
}

// ===========================================================================
//  NetBIOS-Auskunft (UDP 137): Name, Arbeitsgruppe, MAC
// ===========================================================================
enum Nbns {
    static let query: [UInt8] = {
        var q: [UInt8] = [0x50, 0x41, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0x20, 0x43, 0x4B]
        q.append(contentsOf: [UInt8](repeating: 0x41, count: 30))
        q.append(contentsOf: [0, 0, 0x21, 0, 1])
        return q
    }()

    static func parse(_ b: [UInt8]) -> (name: String, group: String, mac: String) {
        if b.count < 57 { return ("", "", "") }
        let cnt = Int(b[56])
        var off = 57
        var name = "", grp = ""
        for _ in 0..<cnt {
            if off + 18 > b.count { return (name, grp, "") }
            let isGroup = b[off + 16] & 0x80 != 0
            if b[off + 15] == 0 {
                let s = String(decoding: b[off..<(off + 15)], as: UTF8.self).trimmingCharacters(in: .whitespaces)
                if isGroup { if grp.isEmpty { grp = s } } else if name.isEmpty { name = s }
            }
            off += 18
        }
        var mac = ""
        if off + 6 <= b.count {
            let m = Array(b[off..<(off + 6)])
            if m.contains(where: { $0 != 0 }) { mac = m.map { String(format: "%02X", $0) }.joined(separator: ":") }
        }
        return (name, grp, mac)
    }
}

// ===========================================================================
//  Weitere Subnetze finden: Router per SNMP, uebliche Router-Adressen
// ===========================================================================
struct SubnetResult {
    var nets: [(net: Net4, from: String)] = []
    var big: [Net4] = []
    var macs: [String: String] = [:]
}

enum Subnets {
    static let maxNets = 32
    static let minPrefix = 22

    static func ownNet() -> Net4? {
        guard let l = Net.localIPv4(), let ip = Net.ipToUInt(l.ip), let m = Net.ipToUInt(l.mask) else { return nil }
        return Net4(ip: ip, prefix: m.nonzeroBitCount)
    }

    static func candidates() -> [String] {
        var out: [String] = []
        for n in 0..<256 {
            out.append("192.168.\(n).1")
            out.append("192.168.\(n).254")
        }
        for n in 0..<256 {
            out.append("10.0.\(n).1")
            out.append("10.\(n).0.1")
            out.append("10.\(n).1.1")
            out.append("10.\(n).\(n).1")
        }
        for a in 16..<32 {
            for n in 0..<32 { out.append("172.\(a).\(n).1") }
        }
        var seen = Set<String>()
        return out.filter { seen.insert($0).inserted }
    }

    static func find(communities: [String], stop: StopFlag, log: (String) -> Void,
                     tick: ((Int, Int) -> Void)?) -> SubnetResult {
        var res = SubnetResult()
        guard let own = ownNet() else {
            log("Subnetz-Suche: kein WLAN")
            return res
        }
        var known = Set<Net4>()
        func add(_ n: Net4, _ from: String) {
            if n.prefix == 0 || n.prefix == 32 || (n.base >> 24) == 127 || (n.base >> 28) >= 14 { return }
            if own.contains(n.base) || known.contains(n) { return }
            known.insert(n)
            if n.prefix < minPrefix { res.big.append(n); return }
            res.nets.append((net: n, from: from))
        }
        // Router: die ersten Stationen nach draussen und .1 / .254 im eigenen Netz
        var routers: [String] = []
        Trace.run("1.1.1.1", maxHops: 3, timeout: 0.8, stop: stop) { h in
            if !h.ip.isEmpty, let v = Net.ipToUInt(h.ip), isPrivate(v) { routers.append(h.ip) }
        }
        for ip in [Net.uintToIP(own.base + 1), Net.uintToIP(own.last - 1)] where !routers.contains(ip) {
            routers.append(ip)
        }
        for r in routers {
            if stop.isSet { return res }
            var comm: String?
            for c in communities {
                if Snmp.system(r, community: c, timeout: 0.9) != nil { comm = c; break }
            }
            guard let c = comm else {
                log("Subnetz-Suche: \(r) gibt per SNMP keine Auskunft")
                continue
            }
            for (rest, v) in Snmp.walk(r, Snmp.ifAddrMask, community: c, limit: 300, stop: stop) {
                if let n = netOf(rest, v.raw) { add(n, "Router \(r)") }
            }
            var routes = 0
            for (rest, v) in Snmp.walk(r, Snmp.routeMask, community: c, limit: 600, stop: stop) {
                if let n = netOf(rest, v.raw) { add(n, "Route in \(r)"); routes += 1 }
            }
            if routes == 0 {
                for (rest, _) in Snmp.walk(r, Snmp.cidrRoute, community: c, limit: 600, stop: stop) {
                    let p = rest.split(separator: ".").compactMap { UInt8($0) }
                    if p.count >= 8 {
                        let ip = p[0..<4].map { String($0) }.joined(separator: ".")
                        if let n = netOf(ip, Array(p[4..<8])) { add(n, "Route in \(r)") }
                    }
                }
            }
            for (rest, v) in Snmp.walk(r, Snmp.arpTable, community: c, limit: 4000, stop: stop) {
                let p = rest.split(separator: ".")
                if v.tag == 4 && v.raw.count == 6 && p.count >= 5 && v.raw.contains(where: { $0 != 0 }) {
                    res.macs[p.suffix(4).joined(separator: ".")] = v.raw.map { String(format: "%02X", $0) }.joined(separator: ":")
                }
            }
            log("Subnetz-Suche: Router \(r) nennt \(known.count) Netze und \(res.macs.count) Geräte")
        }
        if stop.isSet { return res }
        // uebliche Router-Adressen der privaten Bereiche
        let cands = candidates().filter { ip in
            guard let v = Net.ipToUInt(ip) else { return false }
            return !own.contains(v) && !known.contains(where: { $0.contains(v) })
        }
        let ports = [80, 443]
        let total = cands.count * ports.count
        log("Subnetz-Suche: \(cands.count) übliche Router-Adressen werden geprüft")
        var hit = Set<String>()
        Mass.tcp(count: total, parallel: 500, timeout: 0.7, stop: stop,
                 at: { (cands[$0 % cands.count], ports[$0 / cands.count]) },
                 tick: { tick?($0, total) },
                 result: { i, r, _ in
                     if r != .timeout { hit.insert(cands[i % cands.count]) }
                 })
        let rest = cands.filter { !hit.contains($0) }
        for ip in Pinger.sweep(rest, rounds: 1, wait: 0.8, stop: stop).keys { hit.insert(ip) }
        for ip in hit.sorted(by: { Net.ipKey($0) < Net.ipKey($1) }) {
            if let v = Net.ipToUInt(ip) { add(Net4(ip: v, prefix: 24), "Router-Adresse \(ip) antwortet") }
        }
        if res.nets.count > maxNets {
            log("Subnetz-Suche: \(res.nets.count) Netze gefunden, die ersten \(maxNets) werden durchsucht")
            res.nets = Array(res.nets.prefix(maxNets))
        }
        return res
    }

    static func isPrivate(_ v: UInt32) -> Bool {
        return (v >> 24) == 10 || (v >> 20) == 0xAC1 || (v >> 16) == 0xC0A8
    }

    private static func netOf(_ ip: String, _ mask: [UInt8]) -> Net4? {
        guard mask.count == 4, let v = Net.ipToUInt(ip) else { return nil }
        var m: UInt32 = 0
        for b in mask { m = (m << 8) | UInt32(b) }
        let p = m.nonzeroBitCount
        return Net4.mask(p) == m ? Net4(ip: v, prefix: p) : nil
    }
}
