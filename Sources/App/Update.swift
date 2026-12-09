// ===========================================================================
//  Update.swift - Studio Control iOS - Update-Pruefung, Signatur-Ablauf, Sicherung
//  Autor: T. Pfeiffer
//
//  UpdateCenter  - v1.5.0: holt Updates ueber das Netzwerk vom Windows-Programm
//                  (Studio Control App ab 1.20.0, http://<PC>:8787/ios/...);
//                  ist kein PC erreichbar, wird das GitHub-Release geprueft.
//                  liest version.json und vergleicht die
//                  Build-Nummer mit der installierten App; liest das Ablaufdatum
//                  der Signatur (embedded.mobileprovision) und erinnert vorher.
//  SettingsBackup - alle Geraete-Einstellungen als eine JSON-Datei sichern/laden.
//  Eine iOS-App kann sich nicht selbst installieren: installiert wird weiter mit
//  Sideloadly (PC) oder mit AltStore/SideStore direkt am iPhone.
// ===========================================================================
import Foundation
import SwiftUI
import UIKit
import UserNotifications

let APP_VERSION: String = (Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String) ?? "1.1.0"
let APP_BUILD: Int = Int((Bundle.main.infoDictionary?["CFBundleVersion"] as? String) ?? "0") ?? 0

struct RemoteVersion: Codable, Equatable {
    var version: String = ""
    var build: Int = 0
    var date: String = ""
    var commit: String = ""
    var notes: String = ""
    var ipa: String = ""
    var page: String = ""
    var source: String = ""

    init() {}

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        version = (try? c.decodeIfPresent(String.self, forKey: .version)) ?? ""
        build = (try? c.decodeIfPresent(Int.self, forKey: .build)) ?? 0
        date = (try? c.decodeIfPresent(String.self, forKey: .date)) ?? ""
        commit = (try? c.decodeIfPresent(String.self, forKey: .commit)) ?? ""
        notes = (try? c.decodeIfPresent(String.self, forKey: .notes)) ?? ""
        ipa = (try? c.decodeIfPresent(String.self, forKey: .ipa)) ?? ""
        page = (try? c.decodeIfPresent(String.self, forKey: .page)) ?? ""
        source = (try? c.decodeIfPresent(String.self, forKey: .source)) ?? ""
    }
}

@MainActor
final class UpdateCenter: ObservableObject {
    static let base = "https://github.com/peterkloepple/test/releases/download/studio-ios-latest/"
    static let versionURL = base + "version.json"
    static let ipaURL = base + "StudioControl_iOS.ipa"
    static let sourceURL = base + "apps.json"
    static let pageURL = "https://github.com/peterkloepple/test/releases/tag/studio-ios-latest"

    @Published var remote: RemoteVersion?
    @Published var checking = false
    @Published var lastCheck: Date?
    @Published var error: String?
    /// Ablauf der Signatur (nil = nicht signiert / Simulator / unbekannt)
    @Published var expiry: Date?
    @Published var reminderOn: Bool = UserDefaults.standard.bool(forKey: "update.reminder")
    @Published var skippedBuild: Int = UserDefaults.standard.integer(forKey: "update.skipped")
    @Published var message: String?
    /// v1.5.0: Adresse des Windows-Programms (host:port), leer = noch nicht gefunden
    @Published var pcAddress: String = UserDefaults.standard.string(forKey: "update.pc") ?? ""
    @Published var searching = false
    @Published var origin: String = UserDefaults.standard.string(forKey: "update.origin") ?? ""
    static let pcPort = 8787

    func setPC(_ a: String) {
        pcAddress = a
        UserDefaults.standard.set(a, forKey: "update.pc")
    }

    /// Eingabe -> host:port
    var pcHost: String {
        var t = pcAddress.trimmed
        if let r = t.range(of: "://") { t = String(t[r.upperBound...]) }
        while t.hasSuffix("/") { t.removeLast() }
        if !t.isEmpty && !t.contains(":") { t += ":\(UpdateCenter.pcPort)" }
        return t
    }

    private static func lanSession(_ timeout: TimeInterval) -> URLSession {
        let c = URLSessionConfiguration.ephemeral
        c.timeoutIntervalForRequest = timeout
        c.timeoutIntervalForResource = timeout + 2
        c.connectionProxyDictionary = [:]
        c.requestCachePolicy = .reloadIgnoringLocalCacheData
        return URLSession(configuration: c)
    }

    /// version.json vom PC-Programm holen
    private func fetchPC(_ addr: String, timeout: TimeInterval = 6) async throws -> (RemoteVersion, Data) {
        guard let u = URL(string: "http://\(addr)/ios/version.json") else { throw NetError.badAddress(addr) }
        let (d, r) = try await UpdateCenter.lanSession(timeout).data(from: u)
        guard let h = r as? HTTPURLResponse else { throw NetError.protocolError("keine Antwort") }
        if h.statusCode == 404 { throw NetError.protocolError("Das Programm am PC hat keine iPhone-App dabei (ab 1.20.0)") }
        guard (200..<300).contains(h.statusCode) else { throw NetError.http(h.statusCode, "PC-Programm") }
        let rv = try JSONDecoder().decode(RemoteVersion.self, from: d)
        guard rv.build > 0 else { throw NetError.protocolError("ungültige Versionsdatei") }
        return (rv, d)
    }

    /// Sucht das Windows-Programm im eigenen Netz (alle Adressen x.y.z.1-254, Port 8787).
    func searchPC(quiet: Bool = false) async {
        if DeviceModel.demoMode { setPC("192.168.1.20:8787"); return }
        guard !searching else { return }
        guard let ip = tapoLocalIPv4() else {
            if !quiet { message = "Keine WLAN-Adresse - ist das iPhone im WLAN?" }
            return
        }
        searching = true
        defer { searching = false }
        let parts = ip.split(separator: ".")
        guard parts.count == 4 else { return }
        let prefix = parts[0..<3].joined(separator: ".")
        let session = UpdateCenter.lanSession(1.5)
        let found: String? = await withTaskGroup(of: String?.self) { group in
            for n in 1...254 {
                let addr = "\(prefix).\(n):\(UpdateCenter.pcPort)"
                if addr.hasPrefix(ip + ":") { continue }
                group.addTask {
                    guard let u = URL(string: "http://\(addr)/ios/version.json"),
                          let (d, r) = try? await session.data(from: u),
                          (r as? HTTPURLResponse)?.statusCode == 200,
                          let rv = try? JSONDecoder().decode(RemoteVersion.self, from: d), rv.build > 0 else { return nil }
                    return addr
                }
            }
            while let r = await group.next() {
                if let a = r { group.cancelAll(); return a }
            }
            return nil
        }
        if let a = found {
            setPC(a)
            if !quiet { message = "Windows-Programm gefunden: \(a)" }
        } else if !quiet {
            message = "Kein Windows-Programm im Netz gefunden. Läuft die Studio Control App (ab 1.20.0) am PC und ist die Seite Handy-App „bereit“?"
        }
    }

    init() {
        expiry = UpdateCenter.readExpiry()
        if let t = UserDefaults.standard.object(forKey: "update.lastCheck") as? Date { lastCheck = t }
        if let d = UserDefaults.standard.data(forKey: "update.remote"),
           let r = try? JSONDecoder().decode(RemoteVersion.self, from: d) {
            remote = r
        }
        if DeviceModel.demoMode {
            var r = RemoteVersion()
            r.version = APP_VERSION
            r.build = APP_BUILD + 1
            r.date = "2026-11-20 18:30"
            r.notes = "Beispiel: Fehlerkorrekturen Beamer und Mics."
            pcAddress = "192.168.1.20:8787"
            origin = "PC 192.168.1.20:8787"
            r.ipa = UpdateCenter.ipaURL
            r.page = UpdateCenter.pageURL
            remote = r
            lastCheck = Date()
            expiry = Date().addingTimeInterval(5 * 86400 + 3600)
        }
    }

    var updateAvailable: Bool {
        guard let r = remote else { return false }
        return r.build > APP_BUILD
    }

    /// Banner auf der Startseite zeigen? (nicht, wenn diese Version uebersprungen wurde)
    var showUpdateBanner: Bool {
        guard let r = remote, updateAvailable else { return false }
        return r.build != skippedBuild
    }

    var daysLeft: Int? {
        guard let e = expiry else { return nil }
        return Int(floor(e.timeIntervalSinceNow / 86400))
    }

    var expiryText: String {
        guard let e = expiry else { return "unbekannt (nicht signiert)" }
        let f = DateFormatter()
        f.locale = Locale(identifier: "de_DE")
        f.dateFormat = "EEE dd.MM.yyyy HH:mm"
        let left = e.timeIntervalSinceNow
        if left <= 0 { return "abgelaufen (\(f.string(from: e)))" }
        let d = Int(left / 86400)
        let h = Int(left / 3600) % 24
        return "\(f.string(from: e)) (noch \(d) T \(h) h)"
    }

    /// Signatur laeuft in weniger als 2 Tagen ab?
    var expiresSoon: Bool {
        guard let e = expiry else { return false }
        return e.timeIntervalSinceNow < 2 * 86400
    }

    func skipCurrent() {
        guard let r = remote else { return }
        skippedBuild = r.build
        UserDefaults.standard.set(r.build, forKey: "update.skipped")
    }

    /// Prueft auf eine neue Version. Ohne force hoechstens alle 6 Stunden.
    func check(force: Bool = false) async {
        if DeviceModel.demoMode { return }
        if checking { return }
        if !force, let t = lastCheck, Date().timeIntervalSince(t) < 6 * 3600 { return }
        checking = true
        defer { checking = false }
        // v1.5.0: zuerst das Windows-Programm im Netz
        if pcHost.isEmpty { await searchPC(quiet: true) }
        if !pcHost.isEmpty {
            do {
                let (r, data) = try await fetchPC(pcHost)
                remote = r
                error = nil
                origin = "PC \(pcHost)"
                UserDefaults.standard.set(origin, forKey: "update.origin")
                lastCheck = Date()
                UserDefaults.standard.set(lastCheck, forKey: "update.lastCheck")
                UserDefaults.standard.set(data, forKey: "update.remote")
                if force {
                    message = r.build > APP_BUILD
                        ? "Neue Version \(r.version) (Build \(r.build)) am PC verfügbar."
                        : "Die App ist aktuell (Version \(APP_VERSION), Build \(APP_BUILD)) - Stand vom PC-Programm."
                }
                return
            } catch {
                self.error = "PC-Programm (\(pcHost)): \(DeviceModel.describe(error)) - GitHub geprüft."
            }
        }
        guard let url = URL(string: UpdateCenter.versionURL) else { return }
        do {
            var req = URLRequest(url: url, timeoutInterval: 12)
            req.cachePolicy = .reloadIgnoringLocalAndRemoteCacheData
            let (data, resp) = try await URLSession.shared.data(for: req)
            guard let http = resp as? HTTPURLResponse else { throw NetError.protocolError("keine Antwort") }
            if http.statusCode == 404 {
                throw NetError.protocolError("Noch keine Versionsdatei im Release (version.json)")
            }
            guard (200..<300).contains(http.statusCode) else {
                throw NetError.http(http.statusCode, "GitHub")
            }
            let r = try JSONDecoder().decode(RemoteVersion.self, from: data)
            remote = r
            if pcHost.isEmpty { error = nil }
            origin = "GitHub"
            UserDefaults.standard.set(origin, forKey: "update.origin")
            lastCheck = Date()
            UserDefaults.standard.set(lastCheck, forKey: "update.lastCheck")
            UserDefaults.standard.set(data, forKey: "update.remote")
            if force {
                message = r.build > APP_BUILD
                    ? "Neue Version \(r.version) (Build \(r.build)) verfügbar."
                    : "Die App ist aktuell (Version \(APP_VERSION), Build \(APP_BUILD))."
            }
        } catch {
            self.error = DeviceModel.describe(error)
            if force { message = "Prüfung fehlgeschlagen: \(DeviceModel.describe(error))" }
        }
    }

    // ---- Signatur ----
    static func readExpiry() -> Date? {
        guard let path = Bundle.main.path(forResource: "embedded", ofType: "mobileprovision"),
              let data = FileManager.default.contents(atPath: path) else { return nil }
        guard let a = data.range(of: Data("<?xml".utf8)),
              let b = data.range(of: Data("</plist>".utf8)), a.lowerBound < b.upperBound else { return nil }
        let xml = data.subdata(in: a.lowerBound..<b.upperBound)
        guard let obj = try? PropertyListSerialization.propertyList(from: xml, options: [], format: nil),
              let dict = obj as? [String: Any] else { return nil }
        return dict["ExpirationDate"] as? Date
    }

    // ---- Erinnerung ----
    func setReminder(_ on: Bool) {
        if !on {
            reminderOn = false
            UserDefaults.standard.set(false, forKey: "update.reminder")
            UNUserNotificationCenter.current().removePendingNotificationRequests(withIdentifiers: ["sig.1", "sig.2"])
            return
        }
        UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound]) { granted, _ in
            Task { @MainActor in
                self.reminderOn = granted
                UserDefaults.standard.set(granted, forKey: "update.reminder")
                if granted {
                    self.scheduleReminder()
                } else {
                    self.message = "Mitteilungen sind für Studio nicht erlaubt (iOS-Einstellungen > Mitteilungen > Studio)."
                }
            }
        }
    }

    /// Plant die Erinnerungen 24 h und 3 h vor Ablauf (bei jedem Start neu).
    func scheduleReminder() {
        let center = UNUserNotificationCenter.current()
        center.removePendingNotificationRequests(withIdentifiers: ["sig.1", "sig.2"])
        guard reminderOn, let e = expiry else { return }
        let plan: [(String, TimeInterval, String)] = [
            ("sig.1", 24 * 3600, "Die Signatur der App läuft morgen ab. Mit Sideloadly neu installieren - Einstellungen bleiben erhalten."),
            ("sig.2", 3 * 3600, "Die Signatur der App läuft in 3 Stunden ab. Danach startet Studio nicht mehr, bis sie neu installiert ist.")
        ]
        for (id, before, text) in plan {
            let when = e.addingTimeInterval(-before)
            let delay = when.timeIntervalSinceNow
            if delay < 60 { continue }
            let c = UNMutableNotificationContent()
            c.title = "Studio Control"
            c.body = text
            c.sound = .default
            let trig = UNTimeIntervalNotificationTrigger(timeInterval: delay, repeats: false)
            center.add(UNNotificationRequest(identifier: id, content: c, trigger: trig), withCompletionHandler: nil)
        }
    }

    // ---- Oeffnen ----
    func open(_ s: String) {
        guard let u = URL(string: s) else { return }
        UIApplication.shared.open(u, options: [:]) { ok in
            if !ok {
                Task { @MainActor in self.message = "Konnte nicht geöffnet werden - die passende App ist nicht installiert." }
            }
        }
    }

    func openInStore(_ scheme: String) {
        let ipa = (remote?.ipa.isEmpty == false) ? (remote?.ipa ?? UpdateCenter.ipaURL) : UpdateCenter.ipaURL
        let enc = ipa.addingPercentEncoding(withAllowedCharacters: .alphanumerics) ?? ipa
        open("\(scheme)://install?url=\(enc)")
    }

    /// Quelle fuer SideStore/AltStore: vom PC-Programm, sonst GitHub
    var sourceURL: String {
        if let s = remote?.source, !s.isEmpty { return s }
        if !pcHost.isEmpty { return "http://\(pcHost)/ios/apps.json" }
        return UpdateCenter.sourceURL
    }

    func addSource(_ scheme: String) {
        let src = sourceURL
        let enc = src.addingPercentEncoding(withAllowedCharacters: .alphanumerics) ?? src
        open("\(scheme)://source?url=\(enc)")
    }
}

// ---------------------------------------------------------------------------
// Sicherung aller Einstellungen
// ---------------------------------------------------------------------------
enum SettingsBackup {
    /// Schreibt alle Einstellungen in eine JSON-Datei im Temp-Ordner und liefert deren URL.
    @MainActor
    static func export(_ devices: [DeviceModel]) -> URL? {
        var items: [String: String] = [:]
        for d in devices {
            d.saveSettings()
            for k in d.storeKeys {
                if let data = SecureStore.load(k) { items[k] = data.base64EncodedString() }
            }
        }
        let f = DateFormatter()
        f.dateFormat = "yyyy-MM-dd_HHmm"
        let root: [String: Any] = ["app": "StudioControl", "version": APP_VERSION, "build": APP_BUILD,
                                   "date": f.string(from: Date()), "items": items]
        guard let data = try? JSONSerialization.data(withJSONObject: root, options: [.prettyPrinted, .sortedKeys]) else { return nil }
        let url = FileManager.default.temporaryDirectory.appendingPathComponent("StudioControl_Einstellungen_\(f.string(from: Date())).json")
        do {
            try data.write(to: url, options: .atomic)
            return url
        } catch {
            return nil
        }
    }

    /// Liest eine Sicherung ein. Rueckgabe: Anzahl uebernommener Geraete.
    @MainActor
    static func restore(from url: URL, into devices: [DeviceModel]) throws -> Int {
        let scoped = url.startAccessingSecurityScopedResource()
        defer { if scoped { url.stopAccessingSecurityScopedResource() } }
        let data = try Data(contentsOf: url)
        guard let root = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              (root["app"] as? String) == "StudioControl",
              let items = root["items"] as? [String: String] else {
            throw NetError.protocolError("Das ist keine Studio-Control-Sicherung")
        }
        let allowed = Set(devices.flatMap { $0.storeKeys })
        var n = 0
        for (k, v) in items where allowed.contains(k) {
            if let d = Data(base64Encoded: v) {
                SecureStore.save(k, d)
                n += 1
            }
        }
        for d in devices { d.loadSettings() }
        return n
    }
}
