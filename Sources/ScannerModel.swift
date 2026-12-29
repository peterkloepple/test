// ===========================================================================
//  ScannerModel.swift - PA AV Toolbox iOS v2.1.0
//  Autor: T. Pfeiffer
//  NetScanner: Port-Scan / IP-Scan / Deep-Scan
//  Deep-Scan: eigenes Netz + gefundene Subnetze, alle Geraete, bis zu allen
//  65535 Ports. Ergebnisse erscheinen laufend und bleiben bei Stop stehen.
// ===========================================================================
import Foundation

enum ScanMode: String, CaseIterable, Identifiable {
    case port = "Port"
    case ip = "IP"
    case deep = "Deep"
    var id: String { rawValue }
    var title: String { rawValue + "-Scan" }
}

enum ScanDepth: String, CaseIterable, Identifiable {
    case services = "Dienste"
    case low = "1-10000"
    case full = "Alle Ports"
    var id: String { rawValue }
}

struct PortRow: Identifiable, Hashable {
    let port: Int
    let service: String
    var id: Int { port }
}

final class ScannerModel: ObservableObject {
    @Published var target: String { didSet { UserDefaults.standard.set(target, forKey: "ns_target") } }
    @Published var p1: String { didSet { UserDefaults.standard.set(p1, forKey: "ns_p1") } }
    @Published var p2: String { didSet { UserDefaults.standard.set(p2, forKey: "ns_p2") } }
    @Published var mode: ScanMode { didSet { UserDefaults.standard.set(mode.rawValue, forKey: "ns_mode") } }
    @Published var depth: ScanDepth { didSet { UserDefaults.standard.set(depth.rawValue, forKey: "ns_depth") } }
    @Published var subnets: Bool { didSet { UserDefaults.standard.set(subnets, forKey: "ns_subnets") } }
    @Published var everyHost: Bool { didSet { UserDefaults.standard.set(everyHost, forKey: "ns_every") } }
    @Published var community: String { didSet { UserDefaults.standard.set(community, forKey: "snmp_comm") } }
    @Published var rows: [Device] = []
    @Published var portRows: [PortRow] = []
    @Published var log: [String] = []
    @Published var status = "Bereit"
    @Published var progress: Double = 0
    @Published var running = false
    @Published var lastTarget = ""
    @Published var lastMode: ScanMode = .ip

    private let stop = StopFlag()

    init() {
        let d = UserDefaults.standard
        target = d.string(forKey: "ns_target") ?? Net.defaultTarget()
        p1 = d.string(forKey: "ns_p1") ?? "1"
        p2 = d.string(forKey: "ns_p2") ?? "65535"
        mode = ScanMode(rawValue: d.string(forKey: "ns_mode") ?? "") ?? .deep
        depth = ScanDepth(rawValue: d.string(forKey: "ns_depth") ?? "") ?? .full
        subnets = d.object(forKey: "ns_subnets") == nil ? true : d.bool(forKey: "ns_subnets")
        everyHost = d.bool(forKey: "ns_every")
        community = d.string(forKey: "snmp_comm") ?? "public"
    }

    // ------------------------------------------------ UI-Rueckmeldungen
    private func ui(_ block: @escaping () -> Void) { DispatchQueue.main.async(execute: block) }

    private func addLog(_ m: String) {
        let line = "[\(Txt.now())] " + m
        ui {
            self.log.append(line)
            if self.log.count > 500 { self.log.removeFirst(100) }
        }
    }

    func useOwnNet() { target = Net.defaultTarget() }

    func clear() {
        rows = []
        portRows = []
        log = []
        progress = 0
        status = "Bereit"
    }

    func stopScan() {
        stop.set()
        status = "Stoppe ..."
    }

    func remove(_ ids: Set<String>) { rows.removeAll { ids.contains($0.ip) } }

    func start() {
        if running { return }
        LocalNet.shared.trigger()
        clear()
        stop.reset()
        running = true
        status = "Scan läuft ..."
        Awake.set("scan", true)
        let t = target.trimmingCharacters(in: .whitespaces)
        lastTarget = t
        lastMode = mode
        let m = mode
        var a = Int(p1) ?? 1
        var b = Int(p2) ?? 65535
        if a > b { swap(&a, &b) }
        a = max(1, a)
        b = min(65535, b)
        let from = a, to = b
        let dep = depth, sub = subnets, every = everyHost
        let comm = community.isEmpty ? "public" : community
        let th = Thread {
            let t0 = Date()
            let text: String
            switch m {
            case .port: text = self.runPorts(t, from, to)
            case .ip: text = self.runHosts(t, comm, deep: false, depth: .services, subnets: false, every: false)
            case .deep: text = self.runHosts(t, comm, deep: true, depth: dep, subnets: sub, every: every)
            }
            let sec = Int(Date().timeIntervalSince(t0))
            let dur = sec < 120 ? "\(sec) s" : "\(sec / 60) min"
            self.addLog("FERTIG nach \(dur) - \(text)")
            self.ui {
                self.status = (self.stop.isSet ? "Gestoppt - " : "Fertig - ") + text + " (\(dur))"
                self.progress = 1
                self.running = false
                Awake.set("scan", false)
            }
        }
        th.stackSize = 1024 * 1024
        th.start()
    }

    // ------------------------------------------------------- Port-Scan
    private func runPorts(_ host: String, _ from: Int, _ to: Int) -> String {
        guard let ip = Net.resolveIPv4(host) else {
            addLog("Bitte EINE Ziel-Adresse angeben (z.B. 192.168.0.10)")
            return "Ziel nicht gefunden"
        }
        addLog("PORT-SCAN \(ip)  Ports \(from)-\(to)")
        let total = to - from + 1
        var refused = 0
        var silent: [Int] = []
        var found = 0
        let hit: (Int) -> Void = { port in
            found += 1
            self.addLog("OFFEN -> \(portLabel(port))")
            self.ui {
                self.portRows.append(PortRow(port: port, service: serviceName(port)))
                self.portRows.sort { $0.port < $1.port }
            }
        }
        Mass.tcp(count: total, parallel: 400, timeout: 0.5, stop: stop,
                 at: { (ip, from + $0) },
                 tick: { d in
                     let f = found
                     self.ui { self.progress = Double(d) / Double(total); self.status = "\(d) / \(total) Ports - \(f) offen" }
                 },
                 result: { i, r, _ in
                     switch r {
                     case .open: hit(from + i)
                     case .refused: refused += 1
                     case .timeout: silent.append(from + i)
                     }
                 })
        // Ports ohne Antwort noch einmal mit mehr Geduld (nur wenn das Geraet lebt)
        if !stop.isSet && !silent.isEmpty && silent.count <= 8000 && (refused > 0 || found > 0) {
            let rest = silent
            addLog("\(rest.count) Ports ohne Antwort werden wiederholt")
            Mass.tcp(count: rest.count, parallel: 200, timeout: 1.0, stop: stop,
                     at: { (ip, rest[$0]) },
                     tick: { d in self.ui { self.status = "Wiederholung \(d) / \(rest.count)" } },
                     result: { i, r, _ in if r == .open { hit(rest[i]) } })
        }
        if found == 0 && refused == 0 { addLog("Keine einzige Antwort - Gerät aus, falsche Adresse oder Firewall") }
        return "\(found) Ports offen"
    }

    // ------------------------------------------------- IP- / Deep-Scan
    private func runHosts(_ text: String, _ comm: String, deep: Bool, depth: ScanDepth,
                          subnets: Bool, every: Bool) -> String {
        var hosts = Net.hostsFrom(text, cap: 65536)
        if hosts.isEmpty, let ip = Net.resolveIPv4(text) { hosts = [ip] }
        if hosts.isEmpty {
            addLog("Ungültiges Ziel (z.B. 192.168.0 oder 192.168.0.0/24)")
            return "Ziel ungültig"
        }
        addLog((deep ? "DEEP-SCAN " : "IP-SCAN ") + "\(text)  (\(hosts.count) Adressen)")
        let eng = SearchEngine(stop: stop, community: comm,
                               log: { self.addLog($0) },
                               progress: { s, p in self.ui { self.status = s; self.progress = min(1, max(0, p)) } },
                               publish: { list in self.ui { self.rows = list } })
        // Bonjour laeuft nebenher
        let bon = DispatchGroup()
        var hits: [BonjourHit] = []
        if deep {
            bon.enter()
            let t = Thread {
                let h = BonjourSearch.collect(seconds: 7, stop: self.stop)
                hits = h
                bon.leave()
            }
            t.start()
        }
        if deep && subnets {
            let r = Subnets.find(communities: comm == "public" ? ["public"] : [comm, "public"], stop: stop,
                                 log: { self.addLog($0) },
                                 tick: { d, t in self.ui { self.status = "Subnetz-Suche: \(d) / \(t)"; self.progress = Double(d) / Double(max(1, t)) } })
            var known = Set(hosts)
            for n in r.nets {
                addLog("Subnetz gefunden: \(n.net.text)  (\(n.from))")
                for ip in Net.hostsFrom(n.net.text, cap: 1024) where known.insert(ip).inserted { hosts.append(ip) }
            }
            for n in r.big { addLog("Großes Netz \(n.text) gefunden - zum Durchsuchen selbst als Ziel eintragen") }
            eng.macs(r.macs)
        }
        eng.presence(hosts)
        addLog("Anwesend: \(eng.all().count) von \(hosts.count) Adressen")
        if !deep {
            Par.run(eng.all(), max: 24, stop: stop) { d in
                let n = Net.reverseDNS(d.ip)
                if !n.isEmpty { eng.edit(d.ip) { if $0.name.isEmpty { $0.name = n } } }
            }
            eng.push(true)
            return "\(eng.all().count) Geräte"
        }
        bon.wait()
        eng.bonjour(hits)
        addLog("Bonjour: \(hits.count) Meldungen")
        // Runde 1: bekannte Dienste
        let present = eng.all().map { $0.ip }
        let first = every ? hosts : present
        eng.ports(first, SERVICE_PORTS, label: "Dienste", parallel: 400, timeout: 0.6, again: !every)
        eng.identify(eng.all())
        addLog("Dienste geprüft: \(eng.all().count) Geräte, \(eng.all().filter { $0.confirmed }.count) erkannt")
        // Runde 2: der Rest der Ports auf allen gefundenen Geraeten
        if depth != .services && !stop.isSet {
            let top = depth == .full ? 65535 : 10000
            let done = Set(SERVICE_PORTS)
            let rest = (1...top).filter { !done.contains($0) }
            let before = eng.all()
            addLog("Alle Ports bis \(top) auf \(before.count) Geräten")
            eng.ports(before.map { $0.ip }, rest, label: "Ports bis \(top)", parallel: 500, timeout: 0.5, again: false)
            var old: [String: Int] = [:]
            for d in before { old[d.ip] = d.ports.count }
            let grown = eng.all().filter { $0.ports.count > (old[$0.ip] ?? 0) }
            if !grown.isEmpty { addLog("\(grown.count) Geräte mit weiteren offenen Ports"); eng.identify(grown) }
        }
        eng.push(true)
        return "\(eng.all().count) Geräte"
    }

    // ---------------------------------------------------------- Export
    func exportData() -> ExportData {
        let f = DateFormatter()
        f.dateFormat = "dd.MM.yyyy HH:mm"
        let title = "NetScanner - Ziel: \(lastTarget) - \(f.string(from: Date())) - T. Pfeiffer"
        if lastMode == .port {
            return ExportData(name: "Port_Scan", title: title, heads: ["Port", "Dienst"], widths: [1, 3],
                              rows: portRows.map { [String($0.port), $0.service] })
        }
        return ExportData.devices(rows, name: "NetScanner", title: title)
    }
}
