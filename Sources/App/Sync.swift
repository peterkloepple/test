// ===========================================================================
//  Sync.swift - PA Lizenz iOS v2.0.0
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//
//  Kunden und Lizenz-Historie wie im Pfeiffer Lizenz Keygen 2.0 am PC und der
//  Abgleich mit dem PC ueber das eigene WLAN (kein Internet):
//    - Verbindung per QR-Code (Keygen > Handy-App) oder eingefuegtem Link
//    - verbunden: neue Lizenzen rechnet und speichert der PC, die App zeigt sofort
//      denselben Stand (Abfrage alle 4 s)
//    - ohne PC: die App rechnet selbst mit ihrem Master-Schluessel und schickt die
//      neuen Lizenzen und Kunden beim naechsten Kontakt an den PC
//  Der Master-Schluessel geht nie ueber das Netz. Die Kennung (8 Zeichen) wird
//  verglichen: unterschiedliche Master werden gemeldet und nicht abgeglichen.
// ===========================================================================
import Foundation
import SwiftUI
import CryptoKit
import AVFoundation
import UIKit

// ---------------------------------------------------------------------------
// Datensaetze (gleiche Felder wie kunden.json / lizenzen.json am PC)
// ---------------------------------------------------------------------------
struct Kunde: Codable, Identifiable, Equatable, Hashable {
    var id: String
    var name: String = ""
    var firma: String = ""
    var email: String = ""
    var telefon: String = ""
    var notiz: String = ""
    var angelegt: String = ""

    init(id: String, name: String = "", firma: String = "", email: String = "", telefon: String = "",
         notiz: String = "", angelegt: String = "") {
        self.id = id; self.name = name; self.firma = firma; self.email = email
        self.telefon = telefon; self.notiz = notiz; self.angelegt = angelegt
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        id = (try? c.decode(String.self, forKey: .id)) ?? UUID().uuidString
        name = (try? c.decodeIfPresent(String.self, forKey: .name)) ?? ""
        firma = (try? c.decodeIfPresent(String.self, forKey: .firma)) ?? ""
        email = (try? c.decodeIfPresent(String.self, forKey: .email)) ?? ""
        telefon = (try? c.decodeIfPresent(String.self, forKey: .telefon)) ?? ""
        notiz = (try? c.decodeIfPresent(String.self, forKey: .notiz)) ?? ""
        angelegt = (try? c.decodeIfPresent(String.self, forKey: .angelegt)) ?? ""
    }

    var label: String { name.isEmpty ? email : name }
}

struct Lizenz: Codable, Identifiable, Equatable, Hashable {
    var id: String
    var datum: String = ""
    var kunde_id: String = ""
    var name: String = ""
    var produkt: String = ""
    var ablauf: String = ""
    var bindung: String = "*"
    var schluessel: String = ""
    var notiz: String = ""
    var quelle: String = ""

    init(id: String, datum: String, kunde_id: String, name: String, produkt: String, ablauf: String,
         bindung: String, schluessel: String, notiz: String, quelle: String) {
        self.id = id; self.datum = datum; self.kunde_id = kunde_id; self.name = name; self.produkt = produkt
        self.ablauf = ablauf; self.bindung = bindung; self.schluessel = schluessel; self.notiz = notiz
        self.quelle = quelle
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        id = (try? c.decode(String.self, forKey: .id)) ?? UUID().uuidString
        datum = (try? c.decodeIfPresent(String.self, forKey: .datum)) ?? ""
        kunde_id = (try? c.decodeIfPresent(String.self, forKey: .kunde_id)) ?? ""
        name = (try? c.decodeIfPresent(String.self, forKey: .name)) ?? ""
        produkt = (try? c.decodeIfPresent(String.self, forKey: .produkt)) ?? ""
        ablauf = (try? c.decodeIfPresent(String.self, forKey: .ablauf)) ?? ""
        bindung = (try? c.decodeIfPresent(String.self, forKey: .bindung)) ?? "*"
        schluessel = (try? c.decodeIfPresent(String.self, forKey: .schluessel)) ?? ""
        notiz = (try? c.decodeIfPresent(String.self, forKey: .notiz)) ?? ""
        quelle = (try? c.decodeIfPresent(String.self, forKey: .quelle)) ?? ""
    }
}

enum LicInfo {
    static let names: [String: String] = ["PY-PACAD": "PA CAD", "PY-PASCHEMATIC": "PA Schematic",
                                          "PY-AVTOOLBOX": "PA AV Toolbox", "PY-PARECHNUNG": "Pfeiffer-Audio Rechnung",
                                          "PY-STUDIOCONTROL": "Studio Control App"]
    static let warnDays = 30

    static func program(_ pid: String) -> String { names[pid] ?? pid }

    /// (Text, Farbe) - gruen gueltig, orange laeuft bald ab, rot abgelaufen
    static func state(_ ablauf: String) -> (String, Color) {
        if ablauf == Keygen.unlimited { return ("gültig (unbegrenzt)", Look.good) }
        guard let rest = Keygen.daysLeft(ablauf) else { return ("unbekannt", Look.bad) }
        if rest < 0 { return ("abgelaufen", Look.bad) }
        if rest <= warnDays { return ("läuft in \(rest) Tagen ab", .orange) }
        return ("gültig", Look.good)
    }

    static func fingerprint(_ master: String) -> String {
        let h = SHA256.hash(data: Data(("PFA-ID|" + master).utf8))
        return h.map { String(format: "%02x", $0) }.joined().prefix(8).uppercased()
    }

    static func mail(_ l: Lizenz) -> String {
        let gilt = l.bindung == "*" ? "jeden Rechner" : "den Rechner mit der Kennung " + l.bindung
        return "Guten Tag,\n\nhier ist Ihr Lizenzschlüssel für \(program(l.produkt)) (Produkt \(l.produkt)):\n\n"
            + "\(l.schluessel)\n\nLizenznehmer: \(l.name)\nGültig bis: \(Keygen.german(l.ablauf))\nGilt für: \(gilt)\n\n"
            + "So tragen Sie ihn ein: Programm starten - es erscheint das Fenster \"Lizenzschlüssel\". "
            + "Den Schlüssel vollständig einfügen und \"Prüfen und speichern\" drücken.\n\n"
            + "Bitte geben Sie den Schlüssel nicht weiter. Es gilt der Lizenzvertrag (EULA) T. Pfeiffer.\n\n"
            + "Mit freundlichen Grüßen\nT. Pfeiffer\n"
    }

    static func plusYear(_ iso: String? = nil) -> String {
        let today = Calendar.current.startOfDay(for: Date())
        var base = today
        if let s = iso, s != Keygen.unlimited, let d = Keygen.isoDate(s), d > today { base = d }
        return Keygen.isoString(Calendar.current.date(byAdding: .year, value: 1, to: base) ?? base)
    }

    static func now() -> String {
        let f = DateFormatter()
        f.dateFormat = "yyyy-MM-dd HH:mm"
        f.locale = Locale(identifier: "en_US_POSIX")
        return f.string(from: Date())
    }

    static func newId() -> String {
        let f = DateFormatter()
        f.dateFormat = "yyMMddHHmmss"
        f.locale = Locale(identifier: "en_US_POSIX")
        return f.string(from: Date()) + "i" + String(Int.random(in: 1000...9999))
    }
}

// ---------------------------------------------------------------------------
// Antworten des PCs
// ---------------------------------------------------------------------------
struct PCState: Decodable {
    var rev: Int
    var ver: String
    var kennung: String
    var kunden: [Kunde]
    var lizenzen: [Lizenz]
}

struct PCRev: Decodable { var rev: Int; var ver: String }

struct PCLizenzAntwort: Decodable { var ok: Bool?; var err: String?; var lizenz: Lizenz? }

struct PCImportAntwort: Decodable {
    var ok: Bool?
    var err: String?
    var neu_kunden: Int?
    var neu_lizenzen: Int?
    var abgelehnt: Int?
}

// ---------------------------------------------------------------------------
// Datenhaltung + Abgleich
// ---------------------------------------------------------------------------
@MainActor
final class LicStore: ObservableObject {
    @Published var kunden: [Kunde] = []
    @Published var lizenzen: [Lizenz] = []
    @Published var pendingKunden: [String] = []      // IDs, die der PC noch nicht hat
    @Published var pendingLizenzen: [String] = []
    @Published var pcBase: String = ""                // http://ip:port
    @Published var pcCode: String = ""
    @Published var online = false
    @Published var pcVersion = ""
    @Published var pcKennung = ""
    @Published var lastSync: Date? = nil
    @Published var message: String? = nil
    @Published var masterMismatch = false
    private var rev = -1
    private var timer: Timer? = nil
    private var busy = false
    var localKennung: String = ""

    private var dir: URL {
        FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
    }

    init() {
        if Launch.demo { seedDemo(); return }
        load()
        let d = UserDefaults.standard
        pcBase = d.string(forKey: "pcBase") ?? ""
        pcCode = d.string(forKey: "pcCode") ?? ""
        migrateHistory()
    }

    var connected: Bool { !pcBase.isEmpty && !pcCode.isEmpty }

    // ---- Speicher
    private func load() {
        let dec = JSONDecoder()
        if let d = try? Data(contentsOf: dir.appendingPathComponent("kunden.json")),
           let v = try? dec.decode([Kunde].self, from: d) { kunden = v }
        if let d = try? Data(contentsOf: dir.appendingPathComponent("lizenzen.json")),
           let v = try? dec.decode([Lizenz].self, from: d) { lizenzen = v }
        if let d = try? Data(contentsOf: dir.appendingPathComponent("offen.json")),
           let v = try? dec.decode([String: [String]].self, from: d) {
            pendingKunden = v["kunden"] ?? []
            pendingLizenzen = v["lizenzen"] ?? []
        }
    }

    private func save() {
        if Launch.demo { return }
        let enc = JSONEncoder()
        try? enc.encode(kunden).write(to: dir.appendingPathComponent("kunden.json"), options: .atomic)
        try? enc.encode(lizenzen).write(to: dir.appendingPathComponent("lizenzen.json"), options: .atomic)
        try? enc.encode(["kunden": pendingKunden, "lizenzen": pendingLizenzen])
            .write(to: dir.appendingPathComponent("offen.json"), options: .atomic)
    }

    /// Verlauf aus Version 1.x einmalig in die Historie uebernehmen
    private func migrateHistory() {
        let d = UserDefaults.standard
        if d.bool(forKey: "migrated2") { return }
        d.set(true, forKey: "migrated2")
        guard let data = d.data(forKey: "history"), let h = try? JSONDecoder().decode([Issued].self, from: data) else { return }
        for i in h.reversed() {
            if lizenzen.contains(where: { $0.schluessel == i.license }) { continue }
            let k = findOrMakeKunde(name: i.name.contains("@") ? "" : i.name, email: i.name.contains("@") ? i.name : "")
            let l = Lizenz(id: LicInfo.newId() + String(lizenzen.count), datum: i.date, kunde_id: k.id, name: i.name,
                           produkt: i.product, ablauf: i.expiry, bindung: i.binding, schluessel: i.license,
                           notiz: "aus Verlauf 1.x", quelle: "iPhone")
            lizenzen.append(l)
            pendingLizenzen.append(l.id)
        }
        save()
    }

    private func seedDemo() {
        kunden = [Kunde(id: "k1", name: "Max Muster", firma: "Musterbau GmbH", email: "max.muster@firma.de"),
                  Kunde(id: "k2", name: "Anna Berg", firma: "Berg Medientechnik", email: "anna@berg.de")]
        let m = Launch.demoMaster
        func mk(_ id: String, _ k: String, _ n: String, _ p: String, _ a: String) -> Lizenz {
            let r = try? Keygen.make(master: m, name: n, expiry: a, product: p, binding: "*")
            return Lizenz(id: id, datum: "2026-12-09 10:15", kunde_id: k, name: n, produkt: p, ablauf: a, bindung: "*",
                          schluessel: r?.license ?? "", notiz: "", quelle: "PC")
        }
        lizenzen = [mk("l1", "k1", "max.muster@firma.de", "PY-PACAD", "2027-12-31"),
                    mk("l2", "k2", "Anna Berg", "PY-PARECHNUNG", Keygen.isoString(Date().addingTimeInterval(86400 * 12))),
                    mk("l3", "k2", "Anna Berg", "PY-AVTOOLBOX", "9999-12-31")]
        pcBase = "http://192.168.178.20:8790"
        pcCode = "demo"
        online = true
        pcVersion = "2.0.1"
        pcKennung = LicInfo.fingerprint(m)
        lastSync = Date()
    }

    // ---- Abfragen
    func kunde(_ id: String) -> Kunde? { kunden.first { $0.id == id } }
    func lizenzen(von kid: String) -> [Lizenz] { lizenzen.filter { $0.kunde_id == kid }.sorted { $0.datum > $1.datum } }
    var sortedLizenzen: [Lizenz] { lizenzen.sorted { $0.datum > $1.datum } }
    var sortedKunden: [Kunde] { kunden.sorted { $0.label.lowercased() < $1.label.lowercased() } }

    /// je Kunde und Produkt nur die neueste Lizenz
    var newest: [Lizenz] {
        var best: [String: Lizenz] = [:]
        for l in lizenzen {
            let key = (l.kunde_id.isEmpty ? l.name : l.kunde_id) + "|" + l.produkt
            if let b = best[key], b.ablauf >= l.ablauf { continue }
            best[key] = l
        }
        return Array(best.values)
    }

    var knownProducts: [String] {
        Array(Set(lizenzen.map { $0.produkt }).union(LicInfo.names.keys)).sorted()
    }

    // ---- Kunden
    func findOrMakeKunde(name: String, email: String, firma: String = "") -> Kunde {
        let e = email.trimmingCharacters(in: .whitespaces).lowercased()
        let n = name.trimmingCharacters(in: .whitespaces)
        if !e.isEmpty, let k = kunden.first(where: { $0.email.lowercased() == e }) { return k }
        if !n.isEmpty, let k = kunden.first(where: { $0.name.lowercased() == n.lowercased() }) { return k }
        let k = Kunde(id: LicInfo.newId(), name: n, firma: firma, email: e, angelegt: Keygen.isoString(Date()))
        kunden.append(k)
        pendingKunden.append(k.id)
        save()
        return k
    }

    func saveKunde(_ k: Kunde) {
        if let i = kunden.firstIndex(where: { $0.id == k.id }) { kunden[i] = k } else { kunden.append(k) }
        if !pendingKunden.contains(k.id) { pendingKunden.append(k.id) }
        save()
        Task { await sync() }
    }

    // ---- Lizenz erzeugen: verbunden am PC, sonst hier mit dem eigenen Master
    func erzeugen(master: String?, kundeId: String, neuName: String, neuMail: String, neuFirma: String, aufMail: Bool,
                  produkt: String, ablauf: String, bindung: String, notiz: String) async throws -> Lizenz {
        var kid = kundeId
        var name = ""
        if let k = kunde(kid) {
            name = aufMail && !k.email.isEmpty ? k.email : k.label
        } else {
            name = aufMail && !neuMail.isEmpty ? neuMail : (neuName.isEmpty ? neuMail : neuName)
        }
        if name.trimmingCharacters(in: .whitespaces).isEmpty { throw LicError.text("Name oder E-Mail fehlt") }
        if connected && online && !masterMismatch {
            let body: [String: Any] = ["kunde_id": pendingKunden.contains(kid) ? "" : kid, "name": name,
                                       "produkt": produkt, "ablauf": ablauf, "bindung": bindung, "notiz": notiz,
                                       "email": kid.isEmpty ? neuMail : "", "firma": kid.isEmpty ? neuFirma : "",
                                       "unbegrenzt": ablauf == Keygen.unlimited]
            if let r: PCLizenzAntwort = try? await post("/api/lizenz", body), let l = r.lizenz {
                await sync(force: true)
                return l
            }
        }
        guard let m = master else { throw LicError.text("Kein Master-Schlüssel und kein PC erreichbar") }
        let r = try Keygen.make(master: m, name: name, expiry: ablauf, product: produkt, binding: bindung)
        if kid.isEmpty || kunde(kid) == nil {
            kid = findOrMakeKunde(name: neuName.isEmpty && !name.contains("@") ? name : neuName,
                                  email: neuMail.isEmpty && name.contains("@") ? name : neuMail, firma: neuFirma).id
        }
        let l = Lizenz(id: LicInfo.newId(), datum: LicInfo.now(), kunde_id: kid, name: r.name, produkt: r.product,
                       ablauf: r.expiry, bindung: r.binding, schluessel: r.license, notiz: notiz, quelle: "iPhone")
        lizenzen.append(l)
        pendingLizenzen.append(l.id)
        save()
        Task { await sync() }
        return l
    }

    func verlaengern(master: String?, _ l: Lizenz, neuerAblauf: String) async throws -> Lizenz {
        return try await erzeugen(master: master, kundeId: l.kunde_id, neuName: l.name.contains("@") ? "" : l.name,
                                  neuMail: l.name.contains("@") ? l.name : "", neuFirma: "",
                                  aufMail: l.name.contains("@"), produkt: l.produkt, ablauf: neuerAblauf,
                                  bindung: l.bindung, notiz: "Verlängerung")
    }

    func loeschen(_ l: Lizenz) {
        lizenzen.removeAll { $0.id == l.id }
        pendingLizenzen.removeAll { $0 == l.id }
        save()
    }

    // ---- Verbindung zum PC
    /// Link aus dem QR-Code: http://192.168.1.20:8790/?k=CODE
    func connect(link: String) -> Bool {
        let t = link.trimmingCharacters(in: .whitespacesAndNewlines)
        guard let u = URLComponents(string: t), let host = u.host, let scheme = u.scheme,
              let k = u.queryItems?.first(where: { $0.name == "k" })?.value, !k.isEmpty else { return false }
        pcBase = "\(scheme)://\(host)" + (u.port != nil ? ":\(u.port!)" : "")
        pcCode = k
        UserDefaults.standard.set(pcBase, forKey: "pcBase")
        UserDefaults.standard.set(pcCode, forKey: "pcCode")
        rev = -1
        Task { await sync(force: true) }
        return true
    }

    func disconnect() {
        pcBase = ""
        pcCode = ""
        online = false
        UserDefaults.standard.removeObject(forKey: "pcBase")
        UserDefaults.standard.removeObject(forKey: "pcCode")
    }

    func startTimer() {
        timer?.invalidate()
        timer = Timer.scheduledTimer(withTimeInterval: 4, repeats: true) { [weak self] _ in
            Task { @MainActor in await self?.sync() }
        }
        Task { await sync(force: true) }
    }

    func stopTimer() {
        timer?.invalidate()
        timer = nil
    }

    private func request(_ path: String) -> URLRequest? {
        guard let u = URL(string: pcBase + path + (path.contains("?") ? "&" : "?") + "k=" + pcCode) else { return nil }
        var r = URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 4)
        r.setValue(pcCode, forHTTPHeaderField: "X-K")
        return r
    }

    private func get<T: Decodable>(_ path: String) async throws -> T {
        guard let r = request(path) else { throw LicError.text("Adresse ungültig") }
        let (d, resp) = try await URLSession.shared.data(for: r)
        if let h = resp as? HTTPURLResponse, h.statusCode == 403 { throw LicError.text("Kein Zugriff - QR-Code neu scannen") }
        return try JSONDecoder().decode(T.self, from: d)
    }

    private func post<T: Decodable>(_ path: String, _ body: [String: Any]) async throws -> T {
        guard var r = request(path) else { throw LicError.text("Adresse ungültig") }
        r.httpMethod = "POST"
        r.setValue("application/json", forHTTPHeaderField: "Content-Type")
        r.httpBody = try JSONSerialization.data(withJSONObject: body)
        let (d, resp) = try await URLSession.shared.data(for: r)
        if let h = resp as? HTTPURLResponse, h.statusCode == 403 { throw LicError.text("Kein Zugriff - QR-Code neu scannen") }
        return try JSONDecoder().decode(T.self, from: d)
    }

    /// Abgleich: offene Eintraege zum PC, dann Stand vom PC holen (PC ist fuehrend)
    func sync(force: Bool = false) async {
        if Launch.demo || !connected || busy { return }
        busy = true
        defer { busy = false }
        do {
            let r: PCRev = try await get("/api/rev")
            online = true
            pcVersion = r.ver
            if !force && r.rev == rev && pendingKunden.isEmpty && pendingLizenzen.isEmpty {
                lastSync = Date()
                return
            }
            var st: PCState = try await get("/api/state")
            pcKennung = st.kennung
            masterMismatch = !localKennung.isEmpty && !st.kennung.isEmpty && localKennung != st.kennung
            if masterMismatch {
                message = "Anderer Master am PC (\(st.kennung)) als hier (\(localKennung)) - kein Abgleich."
                return
            }
            if !pendingKunden.isEmpty || !pendingLizenzen.isEmpty {
                let enc = JSONEncoder()
                let ks = kunden.filter { pendingKunden.contains($0.id) }
                let ls = lizenzen.filter { pendingLizenzen.contains($0.id) }
                let kj = (try? JSONSerialization.jsonObject(with: enc.encode(ks))) ?? []
                let lj = (try? JSONSerialization.jsonObject(with: enc.encode(ls))) ?? []
                let a: PCImportAntwort = try await post("/api/import", ["kunden": kj, "lizenzen": lj])
                if let e = a.err { message = "PC: " + e; return }
                pendingKunden = []
                pendingLizenzen = []
                if (a.abgelehnt ?? 0) > 0 {
                    message = "\(a.abgelehnt ?? 0) Lizenz(en) vom PC abgelehnt (anderer Master?)"
                } else if (a.neu_lizenzen ?? 0) + (a.neu_kunden ?? 0) > 0 {
                    message = "An den PC übertragen: \(a.neu_lizenzen ?? 0) Lizenz(en), \(a.neu_kunden ?? 0) Kunde(n)"
                }
                st = try await get("/api/state")
            }
            kunden = st.kunden
            lizenzen = st.lizenzen
            rev = st.rev
            lastSync = Date()
            save()
        } catch {
            online = false
        }
    }
}

// ---------------------------------------------------------------------------
// QR-Code-Scanner (Kamera)
// ---------------------------------------------------------------------------
struct QRScanner: UIViewControllerRepresentable {
    let found: (String) -> Void

    func makeUIViewController(context: Context) -> ScannerVC {
        let vc = ScannerVC()
        vc.found = found
        return vc
    }

    func updateUIViewController(_ vc: ScannerVC, context: Context) {}
}

final class ScannerVC: UIViewController, AVCaptureMetadataOutputObjectsDelegate {
    var found: ((String) -> Void)?
    private let session = AVCaptureSession()
    private var layer: AVCaptureVideoPreviewLayer?
    private var done = false

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .black
        guard let dev = AVCaptureDevice.default(for: .video), let input = try? AVCaptureDeviceInput(device: dev),
              session.canAddInput(input) else {
            let l = UILabel()
            l.text = "Kamera nicht verfügbar - Link einfügen."
            l.textColor = .white
            l.textAlignment = .center
            l.frame = view.bounds
            l.autoresizingMask = [.flexibleWidth, .flexibleHeight]
            view.addSubview(l)
            return
        }
        session.addInput(input)
        let out = AVCaptureMetadataOutput()
        if session.canAddOutput(out) {
            session.addOutput(out)
            out.setMetadataObjectsDelegate(self, queue: .main)
            out.metadataObjectTypes = [.qr]
        }
        let pl = AVCaptureVideoPreviewLayer(session: session)
        pl.videoGravity = .resizeAspectFill
        pl.frame = view.bounds
        view.layer.addSublayer(pl)
        layer = pl
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in self?.session.startRunning() }
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        layer?.frame = view.bounds
    }

    override func viewWillDisappear(_ animated: Bool) {
        super.viewWillDisappear(animated)
        if session.isRunning { session.stopRunning() }
    }

    func metadataOutput(_ output: AVCaptureMetadataOutput, didOutput objs: [AVMetadataObject], from c: AVCaptureConnection) {
        guard !done, let o = objs.first as? AVMetadataMachineReadableCodeObject, let s = o.stringValue else { return }
        done = true
        session.stopRunning()
        found?(s)
    }
}
