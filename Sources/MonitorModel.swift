// ===========================================================================
//  MonitorModel.swift - PA AV Toolbox iOS v2.1.0
//  Autor: T. Pfeiffer
//  Geraete ueberwachen: Ping, ersatzweise TCP; Ausfall nach 2 Fehlversuchen
// ===========================================================================
import Foundation
import AudioToolbox

struct MonTarget: Identifiable, Hashable {
    let id: UUID
    var address: String
    var name: String
    var up: Bool?            // nil = noch nicht geprueft
    var ms: Double = 0
    var sent = 0
    var lost = 0
    var misses = 0
    var fails = 0
    var since: Date?
    var lastFail = ""

    init(address: String, name: String) {
        id = UUID()
        self.address = address
        self.name = name
    }

    var lossText: String { sent == 0 ? "-" : String(format: "%.0f %%", 100.0 * Double(lost) / Double(sent)) }
}

final class MonitorModel: ObservableObject {
    @Published var targets: [MonTarget] = []
    @Published var events: [String] = []
    @Published var running = false
    @Published var interval: Int { didSet { UserDefaults.standard.set(interval, forKey: "mon_interval") } }
    @Published var sound: Bool { didSet { UserDefaults.standard.set(sound, forKey: "mon_sound") } }

    private var stop = StopFlag()

    private struct Probe {
        let id: UUID
        let ms: Double?       // nil = keine Antwort
    }

    init() {
        let d = UserDefaults.standard
        let i = d.integer(forKey: "mon_interval")
        interval = i > 0 ? i : 5
        sound = d.object(forKey: "mon_sound") == nil ? true : d.bool(forKey: "mon_sound")
        let saved = (d.array(forKey: "mon_targets") as? [[String]]) ?? []
        targets = saved.filter { $0.count == 2 }.map { MonTarget(address: $0[0], name: $0[1]) }
    }

    private func persist() {
        UserDefaults.standard.set(targets.map { [$0.address, $0.name] }, forKey: "mon_targets")
    }

    /// Eingabe wie in der Suche: Adresse, Bereich, mehrere mit Komma, Namen
    func add(_ text: String, name: String) {
        for part in text.split(separator: ",") {
            let t = part.trimmingCharacters(in: .whitespaces)
            if t.isEmpty { continue }
            let ips = Net.hostsFrom(t, cap: 256)
            for a in ips.isEmpty ? [t] : ips where !targets.contains(where: { $0.address == a }) {
                targets.append(MonTarget(address: a, name: name.trimmingCharacters(in: .whitespaces)))
            }
        }
        persist()
    }

    func remove(_ ids: Set<UUID>) {
        targets.removeAll { ids.contains($0.id) }
        persist()
    }

    func clearCounters() {
        targets = targets.map { MonTarget(address: $0.address, name: $0.name) }
        events = []
    }

    func toggle() { if running { halt() } else { start() } }

    func halt() {
        stop.set()
        running = false
        Awake.set("mon", false)
    }

    func start() {
        if running || targets.isEmpty { return }
        LocalNet.shared.trigger()
        let flag = StopFlag()        // eigenes Flag je Lauf, alter Lauf kann nicht weiterlaufen
        stop = flag
        running = true
        Awake.set("mon", true)
        let t = Thread { self.loop(flag) }
        t.start()
    }

    private func loop(_ flag: StopFlag) {
        while !flag.isSet {
            let t0 = Date()
            var list: [MonTarget] = []
            var pause = 5
            DispatchQueue.main.sync {
                list = self.targets
                pause = self.interval
            }
            let lock = NSLock()
            var results: [Probe] = []
            Par.run(list, max: 24, stop: flag) { t in
                let ms = MonitorModel.reach(t.address)
                lock.lock()
                results.append(Probe(id: t.id, ms: ms))
                lock.unlock()
            }
            if flag.isSet { return }
            let done = results
            DispatchQueue.main.async { if !flag.isSet { self.take(done) } }
            while !flag.isSet && Date().timeIntervalSince(t0) < Double(pause) { Thread.sleep(forTimeInterval: 0.1) }
        }
    }

    /// Antwortzeit in ms; nil = nicht erreichbar
    private static func reach(_ address: String) -> Double? {
        guard let ip = Net.resolveIPv4(address) else { return nil }
        if let p = Pinger(ip: ip), let ms = p.ping(timeout: 1.0) { return ms }
        for port in [80, 443, 22, 445, 1710, 41794] {
            let t0 = ProcessInfo.processInfo.systemUptime
            if Net.tcpProbe(ip, port, timeout: 0.5) != .timeout {
                return (ProcessInfo.processInfo.systemUptime - t0) * 1000
            }
        }
        return nil
    }

    private func take(_ results: [Probe]) {
        var alarm = false
        for r in results {
            guard let i = targets.firstIndex(where: { $0.id == r.id }) else { continue }
            targets[i].sent += 1
            let label = targets[i].name.isEmpty ? targets[i].address : "\(targets[i].name) (\(targets[i].address))"
            if let ms = r.ms {
                targets[i].misses = 0
                targets[i].ms = ms
                if targets[i].up != true {
                    if targets[i].up == false {
                        let sec = Int(Date().timeIntervalSince(targets[i].since ?? Date()))
                        event("WIEDER DA  \(label)  nach \(sec) s")
                    }
                    targets[i].up = true
                    targets[i].since = Date()
                }
            } else {
                targets[i].lost += 1
                targets[i].misses += 1
                if targets[i].misses == 2 && targets[i].up != false {
                    targets[i].up = false
                    targets[i].since = Date()
                    targets[i].fails += 1
                    targets[i].lastFail = Txt.now()
                    event("AUSFALL  \(label)")
                    alarm = true
                }
            }
        }
        if alarm && sound { AudioServicesPlayAlertSound(SystemSoundID(1005)) }
    }

    private func event(_ t: String) {
        let f = DateFormatter()
        f.dateFormat = "dd.MM. HH:mm:ss"
        events.append(f.string(from: Date()) + "  " + t)
        if events.count > 1000 { events.removeFirst(200) }
    }

    func exportData() -> ExportData {
        let rows = targets.map { t -> [String] in
            let state = t.up == nil ? "offen" : (t.up == true ? "erreichbar" : "AUSFALL")
            let ms = t.up == true ? String(format: "%.0f", t.ms) : "-"
            return [t.address, t.name, state, ms, t.lossText, String(t.fails), t.lastFail]
        }
        let ev = events.map { ["", "", "", "", "", "", $0] }
        return ExportData(name: "Monitor", title: "Monitor - \(Txt.now()) - T. Pfeiffer",
                          heads: ["Adresse", "Bezeichnung", "Zustand", "ms", "Verlust", "Ausfälle", "Letzter Ausfall / Ereignis"],
                          widths: [2.2, 2.4, 1.7, 0.8, 1.1, 1.2, 4], rows: rows + ev)
    }
}
