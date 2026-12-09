// ===========================================================================
//  PAApp.swift - PA Lizenz iOS v2.0.0
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//
//  Schluesselprogramm des Pfeiffer-Lizenzsystems fuer das iPhone:
//  v2.0.0: alles wie Keygen 2.0 am PC (Uebersicht, Kunden, Lizenzen, Verlaengern,
//  Mailtext) und Abgleich mit dem PC ueber das eigene WLAN (Sync.swift, Views2.swift).
//  Gleiche Rechnung und gleicher Master-Schluessel wie Pfeiffer_Lizenz_Keygen am PC.
//  Startargumente (nur fuer Test und Bildschirmfotos im Simulator):
//    -demo            Test-Master-Schluessel, keine Keychain, keine Sperre, Beispieldaten
//    -page NAME       uebersicht | neu | lizenzen | kunden | pruefen | info | hilfe | start | sperre | einrichten
// ===========================================================================
import SwiftUI
import UIKit
import LocalAuthentication

let APP_VERSION: String = (Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String) ?? "2.0.0"
let APP_BUILD: Int = Int((Bundle.main.infoDictionary?["CFBundleVersion"] as? String) ?? "0") ?? 0
let COPYRIGHT = "Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten."

enum Look {
    static let bg = Color(red: 0.106, green: 0.125, blue: 0.169)
    static let panel = Color(red: 0.137, green: 0.165, blue: 0.220)
    static let raised = Color(red: 0.235, green: 0.282, blue: 0.376)
    static let line = Color(red: 0.290, green: 0.330, blue: 0.420)
    static let muted = Color(red: 0.557, green: 0.569, blue: 0.596)
    static let accent = Color(red: 0.039, green: 0.518, blue: 1.0)
    static let good = Color(red: 0.188, green: 0.820, blue: 0.345)
    static let bad = Color(red: 1.0, green: 0.271, blue: 0.227)
}

enum Launch {
    static let args = ProcessInfo.processInfo.arguments
    static var demo: Bool { args.contains("-demo") }
    static var page: String {
        if let i = args.firstIndex(of: "-page"), i + 1 < args.count { return args[i + 1] }
        return ""
    }
    static let demoMaster = "00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff"
}

@MainActor
final class AppState: ObservableObject {
    @Published var splash = true
    @Published var locked = true
    @Published var master: String? = nil
    @Published var lockMessage: String? = nil
    @Published var tab = 0
    @Published var products: [String] = []
    @Published var history: [Issued] = []
    @Published var lastResult: LicResult? = nil
    @Published var preselectKunde = ""

    init() {
        if Launch.demo {
            master = Launch.page == "einrichten" ? nil : Launch.demoMaster
            locked = Launch.page == "sperre"
            products = ["PY-PACAD", "QSYS-BYOD200", "APP-STUDIOCONTROL"]
            history = [
                Issued(id: "1", date: "04.12.2026 21:10", name: "max.muster@firma.de", expiry: "2027-12-31",
                       product: "PY-PACAD", binding: "*", license: "max.muster@firma.de|2027-12-31|PY-PACAD|*|demo"),
                Issued(id: "2", date: "03.12.2026 09:42", name: "Musterbau GmbH", expiry: "9999-12-31",
                       product: "QSYS-BYOD200", binding: "00:60:74:aa:bb:cc", license: "Musterbau GmbH|9999-12-31|QSYS-BYOD200|00:60:74:aa:bb:cc|demo"),
            ]
            switch Launch.page {
            case "neu", "erzeugen", "ergebnis": tab = 1
            case "lizenzen", "verlauf": tab = 2
            case "kunden": tab = 3
            case "info", "pruefen", "hilfe": tab = 4
            default: tab = 0
            }
            if Launch.page == "ergebnis" {
                lastResult = try? Keygen.make(master: Launch.demoMaster, name: "max.muster@firma.de",
                                              expiry: "2027-12-31", product: "PY-PACAD", binding: "*")
            }
            splash = Launch.page == "start"
            return
        }
        products = UserDefaults.standard.stringArray(forKey: "products") ?? []
        if let d = UserDefaults.standard.data(forKey: "history"),
           let h = try? JSONDecoder().decode([Issued].self, from: d) {
            history = h
        }
    }

    var hasMaster: Bool {
        if Launch.demo { return master != nil }
        return master != nil || Vault.load() != nil
    }

    // ---- Sperre: Face ID / Touch ID / Geraetecode
    func unlock() {
        if Launch.demo { locked = false; return }
        let ctx = LAContext()
        var err: NSError?
        if !ctx.canEvaluatePolicy(.deviceOwnerAuthentication, error: &err) {
            // kein Geraetecode eingerichtet: nichts, womit gesperrt werden koennte
            master = Vault.load()
            locked = false
            lockMessage = nil
            return
        }
        ctx.evaluatePolicy(.deviceOwnerAuthentication, localizedReason: "PA Lizenz entsperren") { ok, _ in
            Task { @MainActor in
                if ok {
                    self.master = Vault.load()
                    self.locked = false
                    self.lockMessage = nil
                } else {
                    self.lockMessage = "Nicht entsperrt."
                }
            }
        }
    }

    func lock() {
        if Launch.demo { return }
        master = nil
        lastResult = nil
        locked = true
    }

    // ---- Master-Schluessel
    func setMaster(_ text: String) -> Bool {
        guard let m = Keygen.validMaster(text) else { return false }
        if !Launch.demo {
            if !Vault.save(m) { return false }
        }
        master = m
        return true
    }

    func createMaster() -> Bool {
        return setMaster(Keygen.newMaster())
    }

    func removeMaster() {
        if !Launch.demo { Vault.delete() }
        master = nil
        lastResult = nil
    }

    // ---- Lizenz ausstellen
    func issue(name: String, expiry: String, product: String, binding: String) throws -> LicResult {
        guard let m = master else { throw LicError.text("Kein Master-Schlüssel geladen") }
        let r = try Keygen.make(master: m, name: name, expiry: expiry, product: product, binding: binding)
        if !products.contains(r.product) {
            products.append(r.product)
            products.sort()
        }
        let f = DateFormatter()
        f.dateFormat = "dd.MM.yyyy HH:mm"
        f.locale = Locale(identifier: "de_DE")
        history.insert(Issued(id: UUID().uuidString, date: f.string(from: Date()), name: r.name, expiry: r.expiry,
                              product: r.product, binding: r.binding, license: r.license), at: 0)
        if history.count > 500 { history.removeLast(history.count - 500) }
        persist()
        lastResult = r
        return r
    }

    func removeProduct(_ p: String) {
        products.removeAll { $0 == p }
        persist()
    }

    func clearHistory() {
        history = []
        persist()
    }

    func deleteHistory(at offsets: IndexSet) {
        history.remove(atOffsets: offsets)
        persist()
    }

    private func persist() {
        if Launch.demo { return }
        UserDefaults.standard.set(products, forKey: "products")
        if let d = try? JSONEncoder().encode(history) {
            UserDefaults.standard.set(d, forKey: "history")
        }
    }
}

func copyText(_ s: String) {
    UIPasteboard.general.string = s
}

@main
struct PALizenzApp: App {
    var body: some Scene {
        WindowGroup {
            RootView()
        }
    }
}

struct RootView: View {
    @StateObject private var app = AppState()
    @StateObject private var upd = UpdateCenter()
    @StateObject private var store = LicStore()
    @Environment(\.scenePhase) private var phase

    var body: some View {
        ZStack {
            Look.bg.ignoresSafeArea()
            if app.splash {
                SplashView()
            } else if app.locked {
                LockView()
            } else if app.master == nil {
                SetupView()
            } else {
                MainTabs()
            }
        }
        .environmentObject(app)
        .environmentObject(upd)
        .environmentObject(store)
        .preferredColorScheme(.dark)
        .task {
            if app.splash && Launch.page != "start" {
                try? await Task.sleep(nanoseconds: 1_600_000_000)
                app.splash = false
                if app.locked && !Launch.demo { app.unlock() }
            }
            await upd.check(force: false)
        }
        .onAppear {
            if !Launch.demo && !app.hasMaster {
                // noch nichts eingerichtet: nichts zu sperren
                app.locked = false
            }
        }
        .onChange(of: phase) { p in
            if p == .background { app.lock(); store.stopTimer() }
            if p == .active { store.localKennung = app.master.map { LicInfo.fingerprint($0) } ?? ""; store.startTimer() }
        }
        .onChange(of: app.master) { m in store.localKennung = m.map { LicInfo.fingerprint($0) } ?? "" }
        .onAppear {
            store.localKennung = app.master.map { LicInfo.fingerprint($0) } ?? ""
            store.startTimer()
        }
    }
}

// ---------------------------------------------------------------------------
// Startbild
// ---------------------------------------------------------------------------
struct SplashView: View {
    var body: some View {
        VStack(spacing: 10) {
            Spacer()
            Text("Pfeiffer Audio")
                .font(.system(size: 20, weight: .medium))
                .foregroundColor(Look.muted)
            Text("PA Lizenz")
                .font(.system(size: 46, weight: .bold))
            Text("Lizenzschlüssel ausstellen und prüfen")
                .foregroundColor(Look.muted)
            Spacer()
            Text("Version \(APP_VERSION)")
                .font(.system(size: 13))
                .foregroundColor(Look.muted)
            Text(COPYRIGHT)
                .font(.system(size: 12))
                .foregroundColor(Look.muted)
                .padding(.bottom, 24)
        }
        .padding(.horizontal, 24)
    }
}

// ---------------------------------------------------------------------------
// Sperre
// ---------------------------------------------------------------------------
struct LockView: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        VStack(spacing: 16) {
            Spacer()
            Image(systemName: "lock.fill")
                .font(.system(size: 54))
                .foregroundColor(Look.accent)
            Text("PA Lizenz ist gesperrt")
                .font(.system(size: 22, weight: .bold))
            Text("Mit Face ID, Touch ID oder dem Gerätecode entsperren.")
                .multilineTextAlignment(.center)
                .foregroundColor(Look.muted)
            BigButton(title: "Entsperren", color: Look.accent) { app.unlock() }
            if let m = app.lockMessage {
                Text(m).foregroundColor(.orange)
            }
            Spacer()
        }
        .padding(.horizontal, 26)
    }
}

struct BigButton: View {
    let title: String
    let color: Color
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Text(title)
                .font(.system(size: 17, weight: .semibold))
                .frame(maxWidth: .infinity)
                .padding(.vertical, 14)
                .background(color)
                .foregroundColor(.white)
                .cornerRadius(13)
        }
    }
}

// ---------------------------------------------------------------------------
// Einrichten: Master-Schluessel vom PC uebernehmen oder neu erzeugen
// ---------------------------------------------------------------------------
struct SetupView: View {
    @EnvironmentObject var app: AppState
    @State private var text = ""
    @State private var wrong = false
    @State private var askNew = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                Spacer().frame(height: 24)
                Text("PA Lizenz einrichten")
                    .font(.system(size: 30, weight: .bold))
                Text("Damit das iPhone dieselben Schlüssel ausstellt wie der PC, braucht es denselben Master-Schlüssel: den Inhalt der Datei master.secret neben dem Schlüsselprogramm am PC (64 Zeichen).")
                    .foregroundColor(Look.muted)
                Text("Master-Schlüssel vom PC")
                    .font(.system(size: 14, weight: .semibold))
                    .padding(.top, 6)
                TextEditor(text: $text)
                    .font(.system(size: 14, design: .monospaced))
                    .frame(height: 84)
                    .autocapitalization(.none)
                    .disableAutocorrection(true)
                    .padding(6)
                    .background(Look.panel)
                    .cornerRadius(11)
                    .overlay(RoundedRectangle(cornerRadius: 11).stroke(Look.line, lineWidth: 1))
                HStack {
                    Button("Aus Zwischenablage einfügen") {
                        text = UIPasteboard.general.string ?? ""
                    }
                    Spacer()
                }
                BigButton(title: "Übernehmen", color: Look.accent) {
                    wrong = !app.setMaster(text)
                    if !wrong { copyText("") }
                }
                if wrong {
                    Text("Das ist kein Master-Schlüssel: genau 64 Zeichen aus 0-9 und a-f.")
                        .font(.system(size: 14))
                        .foregroundColor(.orange)
                }
                Text("Noch kein Schlüsselprogramm am PC benutzt?")
                    .font(.system(size: 14, weight: .semibold))
                    .padding(.top, 14)
                BigButton(title: "Neuen Master-Schlüssel erzeugen", color: Look.raised) { askNew = true }
                Text("Der Master-Schlüssel liegt nur in der Keychain dieses iPhones und verlässt es nicht (kein iCloud). Wer ihn hat, kann Lizenzen für alle Programme ausstellen.")
                    .font(.system(size: 13))
                    .foregroundColor(Look.muted)
            }
            .padding(.horizontal, 22)
            .padding(.bottom, 30)
        }
        .alert("Neuen Master-Schlüssel erzeugen?", isPresented: $askNew) {
            Button("Erzeugen", role: .destructive) { _ = app.createMaster() }
            Button("Abbrechen", role: .cancel) {}
        } message: {
            Text("Schlüssel aus diesem iPhone passen dann nur zu Programmen, deren Produkt-Key aus diesem iPhone stammt - nicht zu einem master.secret am PC.")
        }
    }
}

// ---------------------------------------------------------------------------
// Hauptseiten
// ---------------------------------------------------------------------------
struct MainTabs: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        TabView(selection: $app.tab) {
            OverviewView()
                .tabItem { Label("Übersicht", systemImage: "square.grid.2x2") }
                .tag(0)
            NewLicenseView()
                .tabItem { Label("Neu", systemImage: "key.fill") }
                .tag(1)
            LicensesView()
                .tabItem { Label("Lizenzen", systemImage: "list.bullet.rectangle") }
                .tag(2)
            CustomersView()
                .tabItem { Label("Kunden", systemImage: "person.2") }
                .tag(3)
            InfoView()
                .tabItem { Label("Mehr", systemImage: "gearshape") }
                .tag(4)
        }
    }
}

// ---------------------------------------------------------------------------
// Erzeugen
// ---------------------------------------------------------------------------
struct CreateView: View {
    @EnvironmentObject var app: AppState
    @State private var name = Launch.demo ? "max.muster@firma.de" : ""
    @State private var product = Launch.demo ? "PY-PACAD" : ""
    @State private var unlimited = false
    @State private var date = Calendar.current.date(byAdding: .year, value: 1, to: Date()) ?? Date()
    @State private var binding = "*"
    @State private var error: String? = nil
    @State private var copied = ""

    var body: some View {
        NavigationView {
            Form {
                Section(header: Text("Lizenznehmer"), footer: Text("Name oder E-Mail-Adresse. E-Mail wird klein geschrieben.")) {
                    TextField("Name oder E-Mail", text: $name)
                        .autocapitalization(.none)
                        .disableAutocorrection(true)
                }
                Section(header: Text("Produkt"), footer: Text("Muss mit der Produkt-ID im Programm übereinstimmen, z. B. PY-PACAD.")) {
                    TextField("Produkt-ID", text: $product)
                        .autocapitalization(.allCharacters)
                        .disableAutocorrection(true)
                    if !app.products.isEmpty {
                        Picker("Bekannte Produkte", selection: $product) {
                            Text("-").tag(product)
                            ForEach(app.products.filter { $0 != product }, id: \.self) { p in
                                Text(p).tag(p)
                            }
                        }
                    }
                }
                Section(header: Text("Laufzeit")) {
                    Toggle("Unbegrenzt", isOn: $unlimited)
                    if !unlimited {
                        DatePicker("Gültig bis", selection: $date, displayedComponents: .date)
                            .environment(\.locale, Locale(identifier: "de_DE"))
                    }
                }
                Section(header: Text("Bindung"), footer: Text("* = keine. Sonst die Kennung, die das Programm beim Kunden anzeigt (MAC des PCs oder Cores, Geräte-ID des iPhones).")) {
                    TextField("* oder Kennung", text: $binding)
                        .autocapitalization(.none)
                        .disableAutocorrection(true)
                        .font(.system(size: 15, design: .monospaced))
                }
                Section {
                    Button("Lizenzschlüssel erzeugen") { make() }
                        .font(.system(size: 17, weight: .semibold))
                    if let e = error {
                        Text(e).foregroundColor(.orange)
                    }
                }
                if let r = app.lastResult {
                    ResultSection(r: r, copied: $copied)
                }
            }
            .navigationTitle("Lizenz erzeugen")
            .navigationBarTitleDisplayMode(.inline)
        }
        .navigationViewStyle(.stack)
    }

    private func make() {
        copied = ""
        do {
            _ = try app.issue(name: name, expiry: unlimited ? "" : Keygen.isoString(date), product: product, binding: binding)
            error = nil
            UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
        } catch let e as LicError {
            error = e.message
        } catch {
            self.error = "Fehler beim Erzeugen"
        }
    }
}

struct ResultSection: View {
    let r: LicResult
    @Binding var copied: String

    var body: some View {
        Section(header: Text("Lizenzschlüssel für den Kunden"),
                footer: Text("\(r.name) · \(Keygen.german(r.expiry)) · \(r.product) · \(r.binding == "*" ? "ohne Bindung" : r.binding)")) {
            Text(r.license)
                .font(.system(size: 13, design: .monospaced))
                .textSelection(.enabled)
            Button(copied == "lic" ? "Kopiert" : "Lizenzschlüssel kopieren") {
                copyText(r.license)
                copied = "lic"
            }
            ShareLink(item: r.license) {
                Text("Senden ...")
            }
        }
        Section(header: Text("Produkt-Key für \(r.product)"),
                footer: Text("Kommt einmal ins Programm oder Plugin - nicht an den Kunden.")) {
            Text(r.productKey)
                .font(.system(size: 13, design: .monospaced))
                .textSelection(.enabled)
            Button(copied == "pk" ? "Kopiert" : "Produkt-Key kopieren") {
                copyText(r.productKey)
                copied = "pk"
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Pruefen
// ---------------------------------------------------------------------------
struct CheckView: View {
    @EnvironmentObject var app: AppState
    @State private var text = Launch.demo
        ? ((try? Keygen.make(master: Launch.demoMaster, name: "max.muster@firma.de", expiry: "2027-12-31", product: "PY-PACAD", binding: "*").license) ?? "")
        : ""
    @State private var result: (Bool, String)? = Launch.demo && Launch.page == "pruefen" ? (true, "Gültig: max.muster@firma.de, bis 31.12.2027, Produkt PY-PACAD, ohne Bindung") : nil

    var body: some View {
        Group {
            Form {
                Section(header: Text("Lizenzschlüssel")) {
                    TextEditor(text: $text)
                        .font(.system(size: 13, design: .monospaced))
                        .frame(height: 110)
                        .autocapitalization(.none)
                        .disableAutocorrection(true)
                    Button("Aus Zwischenablage einfügen") {
                        text = UIPasteboard.general.string ?? ""
                        result = nil
                    }
                    Button("Prüfen") {
                        if let m = app.master {
                            result = Keygen.check(master: m, license: text)
                        }
                        UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
                    }
                    .font(.system(size: 17, weight: .semibold))
                }
                if let r = result {
                    Section(header: Text("Ergebnis")) {
                        HStack(alignment: .top) {
                            Image(systemName: r.0 ? "checkmark.circle.fill" : "xmark.octagon.fill")
                                .foregroundColor(r.0 ? Look.good : Look.bad)
                            Text(r.1)
                        }
                    }
                }
            }
            .navigationTitle("Lizenz prüfen")
            .navigationBarTitleDisplayMode(.inline)
        }
        .navigationBarTitleDisplayMode(.inline)
    }
}

// ---------------------------------------------------------------------------
// Verlauf
// ---------------------------------------------------------------------------
struct HistoryView: View {
    @EnvironmentObject var app: AppState
    @State private var copiedId = ""
    @State private var askClear = false

    var body: some View {
        Group {
            List {
                if app.history.isEmpty {
                    Text("Noch keine Lizenz ausgestellt.").foregroundColor(Look.muted)
                }
                ForEach(app.history) { h in
                    VStack(alignment: .leading, spacing: 4) {
                        Text(h.name).font(.system(size: 16, weight: .semibold))
                        Text("\(h.product) · \(Keygen.german(h.expiry)) · \(h.binding == "*" ? "ohne Bindung" : h.binding)")
                            .font(.system(size: 13))
                            .foregroundColor(Look.muted)
                        HStack {
                            Text("ausgestellt \(h.date)")
                                .font(.system(size: 12))
                                .foregroundColor(Look.muted)
                            Spacer()
                            Button(copiedId == h.id ? "Kopiert" : "Kopieren") {
                                copyText(h.license)
                                copiedId = h.id
                            }
                            .buttonStyle(.borderless)
                            .font(.system(size: 14))
                        }
                    }
                    .padding(.vertical, 3)
                }
                .onDelete { app.deleteHistory(at: $0) }
            }
            .navigationTitle("Ausgestellte Lizenzen")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Leeren") { askClear = true }
                        .disabled(app.history.isEmpty)
                }
            }
            .alert("Verlauf leeren?", isPresented: $askClear) {
                Button("Leeren", role: .destructive) { app.clearHistory() }
                Button("Abbrechen", role: .cancel) {}
            } message: {
                Text("Die ausgestellten Lizenzen bleiben gültig - nur die Liste in dieser App wird gelöscht.")
            }
        }
        .navigationBarTitleDisplayMode(.inline)
    }
}

// ---------------------------------------------------------------------------
// Info: Produkt-Keys, Master-Schluessel, App und Update
// ---------------------------------------------------------------------------
struct InfoView: View {
    @EnvironmentObject var app: AppState
    @EnvironmentObject var upd: UpdateCenter
    @State private var pkProduct = Launch.demo ? "PY-PACAD" : ""
    @State private var pk = Launch.demo ? Keygen.productKey(master: Launch.demoMaster, product: "PY-PACAD") : ""
    @State private var pkError: String? = nil
    @State private var copied = ""
    @State private var showMaster = false
    @State private var askRemove = false

    var body: some View {
        NavigationView {
            Form {
                PCSection()
                Section(header: Text("Werkzeuge")) {
                    NavigationLink("Lizenz prüfen") { CheckView() }
                    NavigationLink("Alter Verlauf (Version 1.x)") { HistoryView() }
                    NavigationLink("Anleitung (Handbuch)") { HelpView() }
                }
                Section(header: Text("Produkt-Key anzeigen"),
                        footer: Text("Der Produkt-Key wird einmal in das Programm oder Plugin eingetragen (in vier Teile zerlegt).")) {
                    TextField("Produkt-ID, z. B. PY-PACAD", text: $pkProduct)
                        .autocapitalization(.allCharacters)
                        .disableAutocorrection(true)
                    Button("Produkt-Key berechnen") { calc() }
                    if let e = pkError { Text(e).foregroundColor(.orange) }
                    if !pk.isEmpty {
                        Text(pk).font(.system(size: 13, design: .monospaced)).textSelection(.enabled)
                        Button(copied == "pk" ? "Kopiert" : "Produkt-Key kopieren") {
                            copyText(pk)
                            copied = "pk"
                        }
                    }
                }
                if !app.products.isEmpty {
                    Section(header: Text("Bekannte Produkte")) {
                        ForEach(app.products, id: \.self) { p in
                            Text(p).font(.system(size: 15, design: .monospaced))
                        }
                        .onDelete { idx in
                            for i in idx { app.removeProduct(app.products[i]) }
                        }
                    }
                }
                Section(header: Text("Master-Schlüssel"),
                        footer: Text("Liegt nur in der Keychain dieses iPhones. Wer ihn hat, kann Lizenzen für alle Programme ausstellen - nicht weitergeben. Am PC ist es die Datei master.secret.")) {
                    if showMaster, let m = app.master {
                        Text(m).font(.system(size: 13, design: .monospaced)).textSelection(.enabled)
                        Button(copied == "m" ? "Kopiert" : "Master-Schlüssel kopieren") {
                            copyText(m)
                            copied = "m"
                        }
                    }
                    Button(showMaster ? "Verbergen" : "Anzeigen (für den PC)") { showMaster.toggle() }
                    Button("Jetzt sperren") { app.lock() }
                    Button("Master-Schlüssel von diesem iPhone entfernen", role: .destructive) { askRemove = true }
                }
                Section(header: Text("App")) {
                    Text("PA Lizenz \(APP_VERSION) (Build \(APP_BUILD))")
                    HStack {
                        Image(systemName: Keygen.selfTest() ? "checkmark.circle.fill" : "xmark.octagon.fill")
                            .foregroundColor(Keygen.selfTest() ? Look.good : Look.bad)
                        Text(Keygen.selfTest() ? "Selbsttest: rechnet wie der PC" : "Selbsttest fehlgeschlagen - App nicht benutzen")
                    }
                    UpdateRows()
                    NavigationLink("Lizenzvertrag (EULA)") { EulaView() }
                    Text(COPYRIGHT)
                        .font(.system(size: 13))
                        .foregroundColor(Look.muted)
                    Text("Lizenzpflichtige Software. Nutzung nur mit Lizenz von T. Pfeiffer; Nutzung ohne Lizenz ist eine Urheberrechtsverletzung und strafbar (§§ 106 ff. UrhG).")
                        .font(.system(size: 13))
                        .foregroundColor(Look.muted)
                }
            }
            .navigationTitle("Mehr")
            .navigationBarTitleDisplayMode(.inline)
            .alert("Master-Schlüssel entfernen?", isPresented: $askRemove) {
                Button("Entfernen", role: .destructive) { app.removeMaster() }
                Button("Abbrechen", role: .cancel) {}
            } message: {
                Text("Ohne Master-Schlüssel kann dieses iPhone keine Lizenzen mehr ausstellen. Gibt es ihn sonst nirgends (master.secret am PC), ist er verloren.")
            }
        }
        .navigationViewStyle(.stack)
    }

    private func calc() {
        copied = ""
        guard let m = app.master else { return }
        do {
            let p = try Keygen.normProduct(pkProduct)
            pkProduct = p
            pk = Keygen.productKey(master: m, product: p)
            pkError = nil
        } catch let e as LicError {
            pk = ""
            pkError = e.message
        } catch {
            pk = ""
            pkError = "Fehler"
        }
        UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
    }
}

// ---------------------------------------------------------------------------
// Lizenzvertrag (EULA T. Pfeiffer) - Text und PDF liegen in der App
// ---------------------------------------------------------------------------
struct EulaView: View {
    private var text: String {
        guard let u = Bundle.main.url(forResource: "LIZENZ", withExtension: "txt"),
              let d = try? Data(contentsOf: u) else { return "Lizenzvertrag nicht gefunden." }
        var t = String(data: d, encoding: .utf8) ?? ""
        if t.hasPrefix("\u{FEFF}") { t.removeFirst() }
        return t.replacingOccurrences(of: "\r\n", with: "\n")
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 12) {
                if let pdf = Bundle.main.url(forResource: "Lizenzvertrag_T_Pfeiffer_v1.1.0", withExtension: "pdf") {
                    ShareLink(item: pdf) {
                        Text("Als PDF öffnen oder senden")
                    }
                }
                Text(text)
                    .font(.system(size: 13))
                    .textSelection(.enabled)
            }
            .padding(16)
        }
        .background(Look.bg)
        .navigationTitle("Lizenzvertrag")
        .navigationBarTitleDisplayMode(.inline)
    }
}

struct UpdateRows: View {
    @EnvironmentObject var upd: UpdateCenter

    var body: some View {
        if let r = upd.remote {
            if upd.updateAvailable {
                Text("Neu: Version \(r.version) (Build \(r.build)) vom \(r.date)")
                    .foregroundColor(.orange)
                Button("Mit SideStore installieren") { upd.openInStore("sidestore") }
                Button("Mit AltStore installieren") { upd.openInStore("altstore") }
                Button("Download-Seite öffnen") { upd.open(r.page.isEmpty ? UpdateCenter.pageURL : r.page) }
            } else {
                Text("Die App ist aktuell.").foregroundColor(Look.muted)
            }
        }
        Button(upd.checking ? "Prüft ..." : "Nach Update suchen") {
            Task { await upd.check(force: true) }
        }
        .disabled(upd.checking)
        if let m = upd.message {
            Text(m).font(.system(size: 14)).foregroundColor(Look.muted)
        }
        Text("Signatur gültig bis: \(upd.expiryText)")
            .font(.system(size: 14))
            .foregroundColor(upd.expiresSoon ? .orange : Look.muted)
    }
}
