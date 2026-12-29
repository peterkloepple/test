// ===========================================================================
//  Suche.swift - PA AV Toolbox iOS v2.1.0
//  Autor: T. Pfeiffer
//  Gemeinsame Such-Maschine fuer NetScanner und Discovery:
//  1. Anwesenheit (Ping, TCP, SNMP, NetBIOS)  2. Ports  3. Tiefen-Abfrage
//  Laeuft komplett in einem Hintergrund-Thread, meldet ueber Rueckrufe.
// ===========================================================================
import Foundation
import UIKit

final class SearchEngine {
    let stop: StopFlag
    let community: String
    let log: (String) -> Void
    let progress: (String, Double) -> Void      // Text, 0...1
    let publish: ([Device]) -> Void

    private let lock = NSLock()
    private var devs: [String: Device] = [:]
    private var lastPublish: Double = 0

    init(stop: StopFlag, community: String, log: @escaping (String) -> Void,
         progress: @escaping (String, Double) -> Void, publish: @escaping ([Device]) -> Void) {
        self.stop = stop
        self.community = community
        self.log = log
        self.progress = progress
        self.publish = publish
    }

    // ----------------------------------------------------- Geraeteliste
    func edit(_ ip: String, _ change: (inout Device) -> Void) {
        lock.lock()
        var d = devs[ip] ?? Device(ip: ip)
        change(&d)
        devs[ip] = d
        lock.unlock()
        push(false)
    }

    func all() -> [Device] {
        lock.lock(); defer { lock.unlock() }
        return devs.values.sorted { Net.ipKey($0.ip) < Net.ipKey($1.ip) }
    }

    func push(_ force: Bool) {
        lock.lock()
        let now = ProcessInfo.processInfo.systemUptime
        let go = force || now - lastPublish > 0.4
        if go { lastPublish = now }
        lock.unlock()
        if go { publish(all()) }
    }

    private static func eta(_ done: Int, _ total: Int, _ t0: Date) -> String {
        let el = Date().timeIntervalSince(t0)
        if done < 50 || el < 3 { return "" }
        let left = el / Double(done) * Double(total - done)
        if left < 60 { return " - noch ca. \(Int(left)) s" }
        return " - noch ca. \(Int(left / 60) + 1) min"
    }

    // ----------------------------------------------------- Anwesenheit
    func presence(_ hosts: [String]) {
        if hosts.isEmpty || stop.isSet { return }
        progress("Anwesenheit: Ping ...", 0.02)
        for (ip, ms) in Pinger.sweep(hosts, rounds: 2, wait: 1.0, stop: stop) {
            edit(ip) { $0.found("Ping"); $0.ms = ms }
        }
        push(true)
        let ports = PRESENCE_PORTS
        let total = hosts.count * ports.count
        let t0 = Date()
        Mass.tcp(count: total, parallel: 400, timeout: 0.6, stop: stop,
                 at: { (hosts[$0 % hosts.count], ports[$0 / hosts.count]) },
                 tick: { d in
                     self.progress("Anwesenheit: \(d) / \(total)" + SearchEngine.eta(d, total, t0), Double(d) / Double(total))
                 },
                 result: { i, r, ms in
                     if r == .timeout { return }
                     let port = ports[i / hosts.count]
                     self.edit(hosts[i % hosts.count]) {
                         if r == .open { $0.addPort(port) }
                         $0.found("TCP")
                         if $0.ms < 0 && ms > 0 { $0.ms = ms }
                     }
                 })
        if stop.isSet { return }
        // Stumme Geraete: antworten weder auf Ping noch TCP, aber auf SNMP oder NetBIOS
        progress("Anwesenheit: SNMP und NetBIOS ...", 0.98)
        let known = Set(all().map { $0.ip })
        let quiet = hosts.filter { !known.contains($0) }
        let q = Snmp.get([Snmp.sysDescr, Snmp.sysName, Snmp.sysLocation], version: 1, community: community)
        for ip in Udp.sweep(quiet, port: 161, data: q, stop: stop).keys {
            edit(ip) { $0.found("SNMP"); $0.addUDP(161) }
        }
        for (ip, raw) in Udp.sweep(quiet, port: 137, data: Nbns.query, stop: stop) {
            let n = Nbns.parse(raw)
            edit(ip) {
                $0.found("NetBIOS"); $0.addUDP(137)
                if $0.name.isEmpty { $0.name = n.name }
                if $0.mac.isEmpty { $0.mac = n.mac }
            }
        }
        push(true)
    }

    // ----------------------------------------------------------- Ports
    /// Prueft ports auf hosts. again: Ports ohne Antwort einmal wiederholen.
    func ports(_ hosts: [String], _ ports: [Int], label: String, parallel: Int, timeout: Double, again: Bool) {
        if hosts.isEmpty || ports.isEmpty || stop.isSet { return }
        let hc = hosts.count
        let total = hc * ports.count
        let t0 = Date()
        var silent: [Int] = []
        let result: (Int, ProbeResult, Double) -> Void = { i, r, ms in
            if r == .timeout { if again { silent.append(i) }; return }
            let port = ports[i / hc]
            self.edit(hosts[i % hc]) {
                $0.found("TCP")
                if r == .open { $0.addPort(port) }
                if $0.ms < 0 && ms > 0 { $0.ms = ms }
            }
        }
        Mass.tcp(count: total, parallel: parallel, timeout: timeout, stop: stop,
                 at: { (hosts[$0 % hc], ports[$0 / hc]) },
                 tick: { d in
                     self.progress("\(label): \(d) / \(total)" + SearchEngine.eta(d, total, t0), Double(d) / Double(total))
                 },
                 result: result)
        if again && !silent.isEmpty && !stop.isSet {
            let rest = silent
            silent = []
            let n = rest.count
            let t1 = Date()
            Mass.tcp(count: n, parallel: max(32, parallel / 2), timeout: timeout * 1.8, stop: stop,
                     at: { (hosts[rest[$0] % hc], ports[rest[$0] / hc]) },
                     tick: { d in
                         self.progress("\(label), Wiederholung: \(d) / \(n)" + SearchEngine.eta(d, n, t1), Double(d) / Double(n))
                     },
                     result: { i, r, _ in
                         if r != .open { return }
                         self.edit(hosts[rest[i] % hc]) { $0.found("TCP"); $0.addPort(ports[rest[i] / hc]) }
                     })
        }
        push(true)
    }

    // -------------------------------------------------- Tiefen-Abfrage
    func identify(_ list: [Device]) {
        if list.isEmpty || stop.isSet { return }
        let done = Counter()
        let total = list.count
        progress("Modell-Abfrage: 0 / \(total)", 0)
        Par.run(list, max: 16, stop: stop) { dev in
            var d = dev
            Ident.run(&d, community: self.community)
            let res = d
            self.edit(dev.ip) { cur in
                // inzwischen neu gefundene Ports nicht verlieren
                let ports = cur.ports, udp = cur.udp, mac = cur.mac
                cur = res
                for p in ports { cur.addPort(p) }
                for p in udp { cur.addUDP(p) }
                if cur.mac.isEmpty { cur.mac = mac }
            }
            let n = done.inc()
            self.progress("Modell-Abfrage: \(n) / \(total)", Double(n) / Double(total))
        }
        push(true)
    }

    func bonjour(_ hits: [BonjourHit]) {
        for h in hits { edit(h.ip) { BonjourSearch.apply(h, to: &$0) } }
        if !hits.isEmpty { push(true) }
    }

    func macs(_ map: [String: String]) {
        // nur bekannte Geraete ergaenzen und in der Router-Liste gefundene aufnehmen
        for (ip, mac) in map {
            edit(ip) {
                $0.found("Router-Liste")
                if $0.mac.isEmpty { $0.mac = mac }
                Ident.finishVendor(&$0)
            }
        }
        if !map.isEmpty { push(true) }
    }
}

// ===========================================================================
//  Bildschirm waehrend langer Suchen anlassen (iOS haelt Apps sonst an)
// ===========================================================================
enum Awake {
    private static var users = Set<String>()
    /// nur im Haupt-Thread aufrufen
    static func set(_ who: String, _ on: Bool) {
        if on { users.insert(who) } else { users.remove(who) }
        UIApplication.shared.isIdleTimerDisabled = !users.isEmpty
    }
}

// ===========================================================================
//  Gespeicherte Ergebnisse vergleichen
// ===========================================================================
struct Snapshot: Identifiable, Codable {
    var id: String
    var title: String
    var date: Date
    var devices: [Device]
}

enum Snapshots {
    private static var dir: URL {
        let d = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("Vergleiche", isDirectory: true)
        try? FileManager.default.createDirectory(at: d, withIntermediateDirectories: true)
        return d
    }

    static func list() -> [Snapshot] {
        let files = (try? FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil)) ?? []
        var out: [Snapshot] = []
        for f in files where f.pathExtension == "json" {
            if let d = try? Data(contentsOf: f), let s = try? JSONDecoder().decode(Snapshot.self, from: d) { out.append(s) }
        }
        return out.sorted { $0.date > $1.date }
    }

    static func save(_ title: String, _ devices: [Device]) -> Bool {
        let clean: [Device] = devices.filter { $0.mark != "fehlt" }.map { d in
            var x = d
            x.mark = ""
            return x
        }
        let s = Snapshot(id: UUID().uuidString, title: title, date: Date(), devices: clean)
        guard let d = try? JSONEncoder().encode(s) else { return false }
        do {
            try d.write(to: dir.appendingPathComponent(s.id + ".json"), options: .atomic)
            return true
        } catch { return false }
    }

    static func delete(_ id: String) {
        try? FileManager.default.removeItem(at: dir.appendingPathComponent(id + ".json"))
    }

    /// markiert neu / geändert / fehlt gegenueber dem gespeicherten Stand
    static func compare(_ now: [Device], with old: [Device]) -> [Device] {
        var before: [String: Device] = [:]
        for d in old { before[d.ip] = d }
        var out: [Device] = []
        for d in now where d.mark != "fehlt" {
            var x = d
            if let o = before.removeValue(forKey: d.ip) {
                var diff: [String] = []
                let plus = d.ports.filter { !o.ports.contains($0) }
                let minus = o.ports.filter { !d.ports.contains($0) }
                if !plus.isEmpty { diff.append("neue Ports " + plus.map { String($0) }.joined(separator: ", ")) }
                if !minus.isEmpty { diff.append("Ports zu " + minus.map { String($0) }.joined(separator: ", ")) }
                if !o.firmware.isEmpty && !d.firmware.isEmpty && o.firmware != d.firmware {
                    diff.append("Firmware \(o.firmware) -> \(d.firmware)")
                }
                if !o.model.isEmpty && !d.model.isEmpty && o.model != d.model { diff.append("vorher \(o.model)") }
                if !o.mac.isEmpty && !d.mac.isEmpty && o.mac != d.mac { diff.append("anderes Gerät (MAC war \(o.mac))") }
                x.mark = diff.isEmpty ? "" : "geändert"
                if !diff.isEmpty { x.info.insert("Vergleich: " + diff.joined(separator: "; "), at: 0) }
            } else {
                x.mark = "neu"
            }
            out.append(x)
        }
        for o in before.values {
            var x = o
            x.mark = "fehlt"
            out.append(x)
        }
        return out.sorted { Net.ipKey($0.ip) < Net.ipKey($1.ip) }
    }
}
