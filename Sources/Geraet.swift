// ===========================================================================
//  Geraet.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
//  Ein gefundenes Geraet, Bonjour-Suche, Zertifikat, Tiefen-Abfrage
//  (Q-SYS, Crestron, Extron, Shure, PJLink, Kramer, Lightware, Panasonic,
//  Sennheiser, VISCA, RTSP, SSH, Web, SNMP, NetBIOS)
// ===========================================================================
import Foundation
import Network
import Security
import Darwin

struct Device: Identifiable, Codable, Hashable {
    var ip: String
    var name = ""
    var vendor = ""
    var model = ""
    var firmware = ""
    var mac = ""
    var ports: [Int] = []
    var udp: [Int] = []
    var info: [String] = []
    var via: [String] = []
    var ms: Double = -1
    var confirmed = false
    var mark = ""            // Vergleich: "neu", "fehlt", "geändert"

    var id: String { ip }

    init(ip: String) { self.ip = ip }

    mutating func note(_ text: String) {
        let t = Device.clean(text)
        if !t.isEmpty && !info.contains(t) { info.append(String(t.prefix(140))) }
    }

    mutating func found(_ how: String) {
        if !via.contains(how) { via.append(how) }
    }

    mutating func addPort(_ p: Int) {
        if !ports.contains(p) { ports.append(p); ports.sort() }
    }

    mutating func addUDP(_ p: Int) {
        if !udp.contains(p) { udp.append(p); udp.sort() }
    }

    mutating func setVendor(_ v: String) {
        if v.isEmpty { return }
        vendor = v
        confirmed = true
    }

    static func clean(_ s: String) -> String {
        return s.components(separatedBy: CharacterSet.whitespacesAndNewlines.union(.controlCharacters))
            .filter { !$0.isEmpty }.joined(separator: " ")
    }

    var portsText: String {
        var t = ports.map { portLabel($0) }.joined(separator: ", ")
        if !udp.isEmpty {
            if !t.isEmpty { t += "  " }
            t += "UDP " + udp.map { String($0) }.joined(separator: ", ")
        }
        return t
    }

    var title: String {
        if !name.isEmpty { return name }
        if !model.isEmpty { return model }
        return vendor
    }

    var subtitle: String {
        var a: [String] = []
        if !vendor.isEmpty { a.append(vendor) }
        if !model.isEmpty { a.append(model) }
        if !firmware.isEmpty { a.append("FW \(firmware)") }
        return a.joined(separator: " · ")
    }

    var msText: String { ms < 0 ? "" : String(format: "%.0f ms", ms) }

    func matches(_ q: String) -> Bool {
        let words = q.lowercased().split(separator: " ")
        if words.isEmpty { return true }
        let all = ([ip, name, vendor, model, firmware, mac, portsText, mark, Labels.shared.get(ip)] + info + via)
            .joined(separator: " ").lowercased()
        return words.allSatisfy { all.contains($0) }
    }
}

// ===========================================================================
//  Eigene Bezeichnungen je Adresse
// ===========================================================================
final class Labels {
    static let shared = Labels()
    private let lock = NSLock()
    private var map: [String: String]

    private init() {
        map = (UserDefaults.standard.dictionary(forKey: "labels") as? [String: String]) ?? [:]
    }

    func get(_ ip: String) -> String {
        lock.lock(); defer { lock.unlock() }
        return map[ip] ?? ""
    }

    func set(_ ip: String, _ text: String) {
        let t = text.trimmingCharacters(in: .whitespaces)
        lock.lock()
        if t.isEmpty { map.removeValue(forKey: ip) } else { map[ip] = t }
        let copy = map
        lock.unlock()
        UserDefaults.standard.set(copy, forKey: "labels")
    }
}

// ===========================================================================
//  Bonjour: Geraete melden sich selbst. Geht ohne Multicast-Sonderrecht,
//  weil iOS selbst fragt; nur die Dienste aus NSBonjourServices.
// ===========================================================================
struct BonjourHit {
    let ip: String
    let name: String
    let host: String
    let type: String
    let port: Int
    let txt: String
}

final class BonjourSearch: NSObject, NetServiceBrowserDelegate, NetServiceDelegate {
    private var browsers: [NetServiceBrowser] = []
    private var services: [NetService] = []
    private var hits: [BonjourHit] = []

    /// Aus einem Hintergrund-Thread aufrufen
    static func collect(seconds: Double, stop: StopFlag) -> [BonjourHit] {
        let s = BonjourSearch()
        DispatchQueue.main.async { s.begin() }
        let end = Date().addingTimeInterval(seconds)
        while Date() < end && !stop.isSet { Thread.sleep(forTimeInterval: 0.1) }
        return DispatchQueue.main.sync { s.finish() }
    }

    private func begin() {
        for t in BONJOUR_TYPES {
            let b = NetServiceBrowser()
            b.delegate = self
            browsers.append(b)
            b.searchForServices(ofType: t.type + ".", inDomain: "local.")
        }
    }

    private func finish() -> [BonjourHit] {
        for b in browsers { b.delegate = nil; b.stop() }
        for s in services { s.delegate = nil; s.stop() }
        browsers = []
        services = []
        return hits
    }

    func netServiceBrowser(_ browser: NetServiceBrowser, didFind service: NetService, moreComing: Bool) {
        services.append(service)
        service.delegate = self
        service.resolve(withTimeout: 4)
    }

    func netServiceDidResolveAddress(_ sender: NetService) {
        for a in sender.addresses ?? [] {
            let b = [UInt8](a)
            if b.count >= 8 && b[1] == UInt8(AF_INET) {
                var txt = ""
                if let d = sender.txtRecordData() {
                    txt = NetService.dictionary(fromTXTRecord: d)
                        .map { $0.key + "=" + String(decoding: $0.value, as: UTF8.self) }
                        .sorted().joined(separator: " ")
                }
                let host = (sender.hostName ?? "").replacingOccurrences(of: ".local.", with: "")
                hits.append(BonjourHit(ip: "\(b[4]).\(b[5]).\(b[6]).\(b[7])", name: sender.name, host: host,
                                       type: sender.type, port: sender.port, txt: txt))
            }
        }
    }

    /// Treffer in ein Geraet eintragen
    static func apply(_ h: BonjourHit, to d: inout Device) {
        let label = BONJOUR_TYPES.first(where: { h.type.hasPrefix($0.type) })?.label ?? h.type
        d.found("Bonjour")
        d.note("Bonjour: \(label) - \(h.name)")
        if d.name.isEmpty { d.name = h.host.isEmpty ? h.name : h.host }
        if h.type.contains("_tcp") && h.port > 0 { d.addPort(h.port) }
        if h.type.contains("_netaudio") { d.addUDP(h.port); if d.vendor.isEmpty { d.setVendor("Dante") } }
        if h.type.contains("_ssc") { d.setVendor("Sennheiser") }
        if h.type.contains("_ndi") && d.vendor.isEmpty { d.setVendor("NDI") }
        if h.type.contains("_qsc") { d.setVendor("Q-SYS") }
        for key in ["model=", "md=", "am=", "ty=", "product="] where d.model.isEmpty {
            if let m = Txt.firstMatch("(?:^| )" + key + "([^=]{2,60}?)(?: \\w+=|$)", in: h.txt) { d.model = Device.clean(m) }
        }
        let b = Ident.brand(h.name + " " + h.txt)
        if !b.isEmpty && !d.confirmed { d.setVendor(b) }
    }
}

// ===========================================================================
//  HTTPS: Name aus dem Zertifikat und Seitentitel
// ===========================================================================
enum Tls {
    private final class Box {
        let lock = NSLock()
        var cert = ""
        var body = Data()
        var ended = false
        let sem = DispatchSemaphore(value: 0)
        func end() {
            lock.lock()
            let first = !ended
            ended = true
            lock.unlock()
            if first { sem.signal() }
        }
    }

    static func info(_ ip: String, _ port: Int, timeout: Double = 2.5) -> (cert: String, page: String) {
        guard port > 0, port < 65536, let p = NWEndpoint.Port(rawValue: UInt16(port)) else { return ("", "") }
        let box = Box()
        let q = DispatchQueue(label: "pa.tls")
        let tls = NWProtocolTLS.Options()
        let so = tls.securityProtocolOptions
        sec_protocol_options_set_min_tls_protocol_version(so, .TLSv10)
        // Geraete haben selbst erstellte Zertifikate: hier nur lesen, keine Zugangsdaten senden
        sec_protocol_options_set_verify_block(so, { _, trust, done in
            let t = sec_trust_copy_ref(trust).takeRetainedValue()
            if let chain = SecTrustCopyCertificateChain(t) as? [SecCertificate], let c = chain.first {
                let s = (SecCertificateCopySubjectSummary(c) as String?) ?? ""
                box.lock.lock(); box.cert = s; box.lock.unlock()
            }
            done(true)
        }, q)
        let conn = NWConnection(host: NWEndpoint.Host(ip), port: p, using: NWParameters(tls: tls))
        func read() {
            conn.receive(minimumIncompleteLength: 1, maximumLength: 4096) { data, _, complete, error in
                box.lock.lock()
                if let d = data { box.body.append(d) }
                let n = box.body.count
                box.lock.unlock()
                if complete || error != nil || n > 8192 { box.end() } else { read() }
            }
        }
        conn.stateUpdateHandler = { st in
            switch st {
            case .ready:
                let req = "GET / HTTP/1.0\r\nHost: \(ip)\r\nConnection: close\r\n\r\n"
                conn.send(content: Data(req.utf8), completion: .contentProcessed({ _ in }))
                read()
            case .failed, .cancelled:
                box.end()
            default:
                break
            }
        }
        conn.start(queue: q)
        _ = box.sem.wait(timeout: .now() + timeout)
        conn.stateUpdateHandler = nil
        conn.cancel()
        box.lock.lock(); defer { box.lock.unlock() }
        return (box.cert, String(decoding: box.body, as: UTF8.self))
    }
}

// ===========================================================================
//  Tiefen-Abfrage: was ist das fuer ein Geraet?
// ===========================================================================
enum Ident {
    private static let brandRE: [(NSRegularExpression, String)] = BRANDS.compactMap { b in
        let pat = "(?<![a-z0-9])" + NSRegularExpression.escapedPattern(for: b.word) + "(?![a-z0-9])"
        guard let re = try? NSRegularExpression(pattern: pat) else { return nil }
        return (re, b.name)
    }

    static func brand(_ text: String) -> String {
        let low = text.lowercased()
        let r = NSRange(location: 0, length: (low as NSString).length)
        for (re, name) in brandRE where re.firstMatch(in: low, range: r) != nil { return name }
        return ""
    }

    private static func talk(_ ip: String, _ port: Int, _ send: String, banner: Bool = false, read: Double = 1.0) -> String {
        for _ in 0..<2 {
            if let d = Net.exchange(ip, port, send: send.isEmpty ? nil : Data(send.utf8), connectTimeout: 1.0,
                                    readTimeout: read, limit: 16384, readBannerFirst: banner), !d.isEmpty {
                return String(decoding: d, as: UTF8.self)
            }
        }
        return ""
    }

    private static func pick(_ pattern: String, _ text: String) -> String {
        return Device.clean(Txt.firstMatch(pattern, in: text) ?? "")
    }

    private static func offer(_ d: inout Device, _ text: String) {
        if d.confirmed { return }
        let b = brand(text)
        if !b.isEmpty { d.setVendor(b) }
    }

    static func run(_ d: inout Device, community: String) {
        let ip = d.ip
        let ports = Set(d.ports)

        // ----- Name
        if d.name.isEmpty { d.name = Net.reverseDNS(ip) }

        // ----- UDP: SNMP, NetBIOS, VISCA, Sennheiser
        let ssc = "{\"device\":{\"identity\":{\"vendor\":null,\"product\":null,\"version\":null}},\"osc\":{\"xid\":1}}"
        let visca: [UInt8] = [0x01, 0x10, 0x00, 0x05, 0x00, 0x00, 0x00, 0x01, 0x81, 0x09, 0x00, 0x02, 0xFF]
        let oids = [Snmp.sysDescr, Snmp.sysName, Snmp.sysLocation]
        let probes: [String: (Int, [UInt8])] = [
            "snmp2": (161, Snmp.get(oids, version: 1, community: community)),
            "snmp1": (161, Snmp.get(Array(oids.prefix(2)), version: 0, community: community)),
            "nbns": (137, Nbns.query),
            "visca": (52381, visca),
            "ssc": (45, Array(ssc.utf8)),
        ]
        let u = Udp.ask(ip, probes)
        if let raw = u["snmp2"] ?? u["snmp1"] {
            let s = Snmp.parseSystem(raw)
            d.addUDP(161)
            d.found("SNMP")
            d.note("SNMP: " + (s["descr"] ?? "antwortet"))
            if d.name.isEmpty { d.name = s["name"] ?? "" }
            if let l = s["location"] { d.note("Standort: " + l) }
            offer(&d, s["descr"] ?? "")
        }
        if let raw = u["nbns"] {
            let n = Nbns.parse(raw)
            d.addUDP(137)
            if d.name.isEmpty { d.name = n.name }
            if !n.name.isEmpty { d.note("Windows-Name " + n.name + (n.group.isEmpty ? "" : " (\(n.group))")) }
            if d.mac.isEmpty { d.mac = n.mac }
        }
        if let raw = u["visca"], raw.count >= 10 {
            d.addUDP(52381)
            d.note("VISCA-Kamera antwortet")
            if !d.confirmed { d.setVendor("Kamera (VISCA)") }
        }
        if let raw = u["ssc"] {
            let t = String(decoding: raw, as: UTF8.self)
            if t.contains("\"osc\"") || t.contains("\"device\"") {
                d.addUDP(45)
                d.setVendor("Sennheiser")
                let m = pick("\"product\"\\s*:\\s*\"([^\"]+)\"", t)
                if !m.isEmpty { d.model = m }
                let v = pick("\"version\"\\s*:\\s*\"([^\"]+)\"", t)
                if !v.isEmpty { d.firmware = v }
            }
        }

        // ----- Kennports
        for p in d.ports {
            if d.vendor.isEmpty, let v = PORT_VENDOR[p] { d.setVendor(v) }
        }

        // ----- Q-SYS
        if ports.contains(1710) {
            let raw = talk(ip, 1710, "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"StatusGet\",\"params\":0}\u{0}")
            if raw.contains("jsonrpc") {
                d.setVendor("Q-SYS")
                let m = pick("\"Platform\"\\s*:\\s*\"([^\"]+)\"", raw)
                if !m.isEmpty { d.model = m }
                let des = pick("\"DesignName\"\\s*:\\s*\"([^\"]*)\"", raw)
                let st = pick("\"State\"\\s*:\\s*\"([^\"]*)\"", raw)
                if !des.isEmpty { d.note("Design: " + des + (st.isEmpty ? "" : " (\(st))")) }
                if raw.range(of: "\"IsEmulator\"\\s*:\\s*true", options: .regularExpression) != nil { d.note("Emulator") }
            }
        }
        // ----- PJLink
        if ports.contains(4352) {
            let raw = talk(ip, 4352, "%1INF1 ?\r%1INF2 ?\r%1NAME ?\r%1INFO ?\r%1POWR ?\r%2SVER ?\r", banner: true)
            func pj(_ c: String) -> String {
                let v = pick("%\\d" + c + "=([^\\r\\n]*)", raw)
                return v.hasPrefix("ERR") ? "" : v
            }
            if raw.contains("PJLINK 1") { d.note("PJLink mit Passwort") }
            let mfr = pj("INF1")
            if !mfr.isEmpty { let b = brand(mfr); d.setVendor(b.isEmpty ? String(mfr.prefix(24)) : b) }
            if d.model.isEmpty { d.model = pj("INF2") }
            if d.name.isEmpty { d.name = pj("NAME") }
            if d.firmware.isEmpty { d.firmware = pj("SVER") }
            if !pj("INFO").isEmpty { d.note(pj("INFO")) }
            let pw = ["0": "aus (Standby)", "1": "an", "2": "kühlt ab", "3": "wärmt auf"][pj("POWR")]
            if let t = pw { d.note("Gerät " + t) }
        }
        // ----- Shure
        if ports.contains(2202) {
            let raw = talk(ip, 2202, "< GET MODEL >< GET FW_VER >< GET DEVICE_ID >")
            if raw.contains("REP") {
                d.setVendor("Shure")
                func rep(_ k: String) -> String { pick("REP\\s+(?:\\d+\\s+)?" + k + "\\s+\\{?\\s*([^}>]*?)\\s*\\}?\\s*>", raw) }
                if !rep("MODEL").isEmpty { d.model = rep("MODEL") }
                if !rep("FW_VER").isEmpty { d.firmware = rep("FW_VER") }
                if d.name.isEmpty { d.name = rep("DEVICE_ID") }
            }
        }
        // ----- Crestron-Konsole
        if ports.contains(41795) {
            let raw = talk(ip, 41795, "\r\nver\r\n", banner: true, read: 1.4)
            let m = pick("([A-Z][\\w\\-+ ]{1,40}?)\\s*\\[v[\\d.]+", raw)
            if !m.isEmpty {
                d.setVendor("Crestron")
                d.model = m.replacingOccurrences(of: " Cntrl Eng", with: "").replacingOccurrences(of: " Control Engine", with: "")
                d.firmware = pick("\\[v([\\d.]+)", raw)
            } else if raw.lowercased().contains("login") || raw.lowercased().contains("password") {
                d.note("Crestron-Konsole mit Anmeldung")
            }
        }
        // ----- Telnet
        if ports.contains(23) {
            let raw = talk(ip, 23, "", banner: true, read: 1.2)
            let m = pick("Extron Electronics,\\s*([^,\\r\\n]+?)\\s*,", raw)
            if !m.isEmpty {
                d.setVendor("Extron")
                d.model = m
                let fw = pick("Extron Electronics,[^,\\r\\n]+,\\s*V?(\\d[\\w.]*)", raw)
                if !fw.isEmpty { d.firmware = fw }
            } else {
                offer(&d, raw)
                let line = String(raw.unicodeScalars.filter { $0.value >= 32 && $0.value < 127 }.map { Character($0) })
                if !Device.clean(line).isEmpty { d.note("Telnet: " + String(line.prefix(70))) }
            }
        }
        // ----- SSH
        for p in [22, 22023] where ports.contains(p) {
            let raw = talk(ip, p, "", banner: true, read: 0.8)
            let v = pick("SSH-[\\d.]+-([^\\r\\n]+)", raw)
            if !v.isEmpty { d.note("SSH: " + String(v.prefix(50))); offer(&d, v) }
        }
        // ----- Web
        for p in [80, 8080, 8000, 8008, 81] where ports.contains(p) {
            let raw = talk(ip, p, "GET / HTTP/1.0\r\nHost: \(ip)\r\nConnection: close\r\n\r\n")
            if raw.isEmpty { continue }
            web(&d, raw, "Web")
            break
        }
        for p in [443, 8443] where ports.contains(p) {
            let r = Tls.info(ip, p)
            if !r.cert.isEmpty { d.note("Zertifikat: " + String(r.cert.prefix(60))); offer(&d, r.cert) }
            if !r.page.isEmpty { web(&d, r.page, "HTTPS") }
            break
        }
        if ports.contains(80) && (d.model.isEmpty || d.vendor == "Panasonic") {
            let raw = talk(ip, 80, "GET /cgi-bin/aw_cam?cmd=QID&res=1 HTTP/1.0\r\nHost: \(ip)\r\n\r\n")
            let m = pick("OID:([\\w\\-]+)", raw)
            if !m.isEmpty { d.setVendor("Panasonic"); d.model = m }
        }
        // ----- RTSP, Kramer, Lightware
        if ports.contains(554) {
            let raw = talk(ip, 554, "OPTIONS rtsp://\(ip)/ RTSP/1.0\r\nCSeq: 1\r\n\r\n")
            if raw.hasPrefix("RTSP/") {
                let s = pick("(?i)server:\\s*([^\\r\\n]+)", raw)
                d.note("RTSP-Videostrom" + (s.isEmpty ? "" : ": \(s)"))
                offer(&d, s)
            }
        }
        if ports.contains(5000) {
            let raw = talk(ip, 5000, "#MODEL?\r#VERSION?\r")
            let m = pick("~\\d+@MODEL\\s+([^\\r\\n]+)", raw)
            if !m.isEmpty { d.setVendor("Kramer"); d.model = m; d.firmware = pick("~\\d+@VERSION\\s+([^\\r\\n]+)", raw) }
        }
        if ports.contains(6107) {
            let raw = talk(ip, 6107, "GET /.ProductName\r\nGET /.SerialNumber\r\n")
            let m = pick("/\\.ProductName=([^\\r\\n]+)", raw)
            if !m.isEmpty { d.setVendor("Lightware"); d.model = m }
            let sn = pick("/\\.SerialNumber=([^\\r\\n]+)", raw)
            if !sn.isEmpty { d.note("SN " + sn) }
        }
        if ports.contains(62078) && d.vendor.isEmpty { d.vendor = "Apple" }
        finishVendor(&d)
    }

    /// Hersteller aus der MAC-Adresse nachtragen (wenn der Router sie nennt)
    static func finishVendor(_ d: inout Device) {
        if d.mac.isEmpty { return }
        let v = macVendor(d.mac)
        if v.isEmpty { return }
        if d.vendor.isEmpty { d.vendor = v }
        if !d.confirmed && AV_BRANDS.contains(where: { v.contains($0) }) { d.confirmed = true }
    }

    private static func web(_ d: inout Device, _ raw: String, _ kind: String) {
        let head = raw.components(separatedBy: "\r\n\r\n").first ?? raw
        let srv = pick("(?i)\\nserver:\\s*([^\\r\\n]+)", head)
        let realm = pick("(?i)realm=\"([^\"]*)\"", head)
        var title = ""
        if let t = Txt.firstMatch("<title[^>]*>(.*?)</title>", in: raw,
                                  options: [.caseInsensitive, .dotMatchesLineSeparators]) { title = Device.clean(t) }
        if !srv.isEmpty { d.note(kind + ": " + String(srv.prefix(60))) }
        if !realm.isEmpty { d.note("Anmeldung: " + String(realm.prefix(60))) }
        if title.count >= 2 && title.count <= 80 {
            d.note(kind + "-Titel: " + title)
            if d.model.isEmpty && !brand(title).isEmpty { d.model = title }
        }
        offer(&d, srv + " " + realm + " " + title)
        if !d.confirmed { offer(&d, String(raw.prefix(6000))) }
    }
}
