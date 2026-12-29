// ===========================================================================
//  DiscoveryModel.swift - PA AV Toolbox iOS v2.1.0
//  Autor: T. Pfeiffer
//  AV-Discovery: Kennports je Geraeteklasse + Bonjour + Modell-Abfrage
// ===========================================================================
import Foundation

final class DiscoveryModel: ObservableObject {
    @Published var ranges: String { didSet { UserDefaults.standard.set(ranges, forKey: "disc_range") } }
    @Published var ports: String { didSet { UserDefaults.standard.set(ports, forKey: "disc_ports") } }
    @Published var parallel: Int { didSet { UserDefaults.standard.set(parallel, forKey: "disc_par2") } }
    @Published var subnets: Bool { didSet { UserDefaults.standard.set(subnets, forKey: "disc_subnets") } }
    @Published var classes: Set<String> = Set(DISC_CLASSES.map { $0.name })
    @Published var onlyConfirmed: Bool { didSet { UserDefaults.standard.set(onlyConfirmed, forKey: "disc_only") } }
    @Published var rows: [Device] = []
    @Published var log: [String] = []
    @Published var status = "Bereit"
    @Published var progress: Double = 0
    @Published var running = false

    private let stop = StopFlag()

    init() {
        let d = UserDefaults.standard
        ranges = d.string(forKey: "disc_range") ?? Net.defaultTarget()
        ports = d.string(forKey: "disc_ports") ?? ""
        let p = d.integer(forKey: "disc_par2")
        parallel = p > 0 ? p : 300
        subnets = d.bool(forKey: "disc_subnets")
        onlyConfirmed = d.bool(forKey: "disc_only")
    }

    var visibleRows: [Device] { onlyConfirmed ? rows.filter { $0.confirmed } : rows }

    private func ui(_ block: @escaping () -> Void) { DispatchQueue.main.async(execute: block) }

    private func addLog(_ m: String) {
        let line = "[\(Txt.now())] " + m
        ui {
            self.log.append(line)
            if self.log.count > 500 { self.log.removeFirst(100) }
        }
    }

    func portList() -> [Int] {
        var out: [Int] = []
        var seen = Set<Int>()
        for tok in ports.split(whereSeparator: { $0 == "," || $0 == " " || $0 == ";" }) {
            if let p = Int(tok), p > 0, p < 65536, seen.insert(p).inserted { out.append(p) }
        }
        if out.isEmpty {
            for c in DISC_CLASSES where classes.contains(c.name) || classes.isEmpty {
                for p in c.ports where seen.insert(p).inserted { out.append(p) }
            }
        }
        return out.sorted()
    }

    func stopScan() {
        stop.set()
        status = "Stoppe ..."
    }

    func clear() {
        rows = []
        log = []
        progress = 0
        status = "Bereit"
    }

    func remove(_ ids: Set<String>) { rows.removeAll { ids.contains($0.ip) } }

    func start() {
        if running { return }
        LocalNet.shared.trigger()
        clear()
        stop.reset()
        running = true
        status = "Suche läuft ..."
        Awake.set("disc", true)
        let text = ranges
        let ps = portList()
        let par = max(16, min(600, parallel))
        let sub = subnets
        let comm = UserDefaults.standard.string(forKey: "snmp_comm") ?? "public"
        let th = Thread {
            let res = self.scan(text, ps, par, sub, comm.isEmpty ? "public" : comm)
            self.addLog(res)
            self.ui {
                self.status = (self.stop.isSet ? "Gestoppt - " : "") + res
                self.progress = 1
                self.running = false
                Awake.set("disc", false)
            }
        }
        th.stackSize = 1024 * 1024
        th.start()
    }

    private func scan(_ text: String, _ ps: [Int], _ par: Int, _ sub: Bool, _ comm: String) -> String {
        var hosts = Net.hostsFrom(text, cap: 16384)
        if hosts.isEmpty { return "Bereiche prüfen (z.B. 192.168.0.1-254)" }
        let eng = SearchEngine(stop: stop, community: comm,
                               log: { self.addLog($0) },
                               progress: { s, p in self.ui { self.status = s; self.progress = min(1, max(0, p)) } },
                               publish: { list in self.ui { self.rows = list } })
        let bon = DispatchGroup()
        var hits: [BonjourHit] = []
        bon.enter()
        let t = Thread {
            let h = BonjourSearch.collect(seconds: 6, stop: self.stop)
            hits = h
            bon.leave()
        }
        t.start()
        if sub {
            let r = Subnets.find(communities: [comm], stop: stop, log: { self.addLog($0) },
                                 tick: { d, n in self.ui { self.status = "Subnetz-Suche: \(d) / \(n)" } })
            var known = Set(hosts)
            for n in r.nets {
                addLog("Subnetz gefunden: \(n.net.text)  (\(n.from))")
                for ip in Net.hostsFrom(n.net.text, cap: 1024) where known.insert(ip).inserted { hosts.append(ip) }
            }
        }
        addLog("\(hosts.count) Adressen x \(ps.count) Ports")
        eng.ports(hosts, ps, label: "Kennports", parallel: par, timeout: 0.8, again: hosts.count * ps.count <= 20000)
        bon.wait()
        eng.bonjour(hits)
        eng.identify(eng.all())
        let list = eng.all()
        eng.push(true)
        return "\(list.filter { $0.confirmed }.count) bestätigt, \(list.count) gesamt"
    }

    func exportData() -> ExportData {
        let f = DateFormatter()
        f.dateFormat = "dd.MM.yyyy HH:mm"
        return ExportData.devices(visibleRows, name: "Discovery",
                                  title: "AV-Discovery - \(ranges) - \(f.string(from: Date())) - T. Pfeiffer")
    }
}
