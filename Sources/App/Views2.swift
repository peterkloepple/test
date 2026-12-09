// ===========================================================================
//  Views2.swift - PA Lizenz iOS v2.0.0
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//
//  Seiten wie im Keygen 2.0 am PC: Uebersicht, Neue Lizenz (mit Kunde),
//  Lizenzen (Historie), Kunden, Verbindung zum PC (QR-Code / Link).
// ===========================================================================
import SwiftUI
import UIKit

func hideKeyboard() {
    UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
}

// ---------------------------------------------------------------------------
// Statuszeile PC-Verbindung (oben in den Seiten)
// ---------------------------------------------------------------------------
struct SyncBadge: View {
    @EnvironmentObject var store: LicStore

    var body: some View {
        HStack(spacing: 6) {
            Circle().fill(!store.connected ? Look.muted : (store.online ? (store.masterMismatch ? Color.orange : Look.good) : Look.bad))
                .frame(width: 8, height: 8)
            Text(!store.connected ? "nur iPhone" : (store.online ? (store.masterMismatch ? "anderer Master" : "mit PC synchron") : "PC nicht erreichbar"))
                .font(.system(size: 12))
                .foregroundColor(Look.muted)
            if !store.pendingLizenzen.isEmpty || !store.pendingKunden.isEmpty {
                Text("· \(store.pendingLizenzen.count + store.pendingKunden.count) offen")
                    .font(.system(size: 12)).foregroundColor(.orange)
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Uebersicht
// ---------------------------------------------------------------------------
struct OverviewView: View {
    @EnvironmentObject var store: LicStore
    @EnvironmentObject var app: AppState

    var body: some View {
        let newest = store.newest
        let ok = newest.filter { LicInfo.state($0.ablauf).1 == Look.good }.count
        let soon = newest.filter { LicInfo.state($0.ablauf).1 == .orange || LicInfo.state($0.ablauf).1 == Look.bad }
            .sorted { $0.ablauf < $1.ablauf }
        NavigationView {
            List {
                Section {
                    SyncBadge()
                    LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 10) {
                        Tile(value: "\(store.kunden.count)", title: "Kunden", color: .white)
                        Tile(value: "\(store.lizenzen.count)", title: "Lizenzen ausgestellt", color: .white)
                        Tile(value: "\(ok)", title: "gültig", color: Look.good)
                        Tile(value: "\(soon.count)", title: "bald ab / abgelaufen", color: soon.isEmpty ? .white : .orange)
                    }
                    .padding(.vertical, 4)
                }
                if !soon.isEmpty {
                    Section(header: Text("Läuft bald ab oder ist abgelaufen")) {
                        ForEach(soon) { l in NavigationLink { LicenseDetail(lic: l) } label: { LicRow(l: l) } }
                    }
                }
                Section(header: Text("Zuletzt ausgestellt")) {
                    if store.lizenzen.isEmpty { Text("Noch keine Lizenz.").foregroundColor(Look.muted) }
                    ForEach(store.sortedLizenzen.prefix(8)) { l in NavigationLink { LicenseDetail(lic: l) } label: { LicRow(l: l) } }
                }
                Section {
                    Button("Neue Lizenz") { app.tab = 1 }.font(.system(size: 17, weight: .semibold))
                }
            }
            .refreshable { await store.sync(force: true) }
            .navigationTitle("Übersicht")
        }
        .navigationViewStyle(.stack)
    }
}

struct Tile: View {
    let value: String
    let title: String
    let color: Color

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(value).font(.system(size: 28, weight: .bold)).foregroundColor(color)
            Text(title).font(.system(size: 12)).foregroundColor(Look.muted)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(12)
        .background(Look.raised.opacity(0.5))
        .cornerRadius(12)
    }
}

struct LicRow: View {
    @EnvironmentObject var store: LicStore
    let l: Lizenz

    var body: some View {
        let st = LicInfo.state(l.ablauf)
        HStack(spacing: 10) {
            Circle().fill(st.1).frame(width: 10, height: 10)
            VStack(alignment: .leading, spacing: 2) {
                Text(l.name).font(.system(size: 16, weight: .semibold)).lineLimit(1)
                Text("\(LicInfo.program(l.produkt)) · bis \(Keygen.german(l.ablauf)) · \(st.0)")
                    .font(.system(size: 13)).foregroundColor(Look.muted).lineLimit(1)
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Neue Lizenz
// ---------------------------------------------------------------------------
struct NewLicenseView: View {
    @EnvironmentObject var store: LicStore
    @EnvironmentObject var app: AppState
    @State private var kundeId = ""
    @State private var name = ""
    @State private var mail = ""
    @State private var firma = ""
    @State private var aufMail = false
    @State private var product = "PY-PACAD"
    @State private var unlimited = false
    @State private var date = Calendar.current.date(byAdding: .year, value: 1, to: Date()) ?? Date()
    @State private var binding = "*"
    @State private var notiz = ""
    @State private var error: String? = nil
    @State private var result: Lizenz? = nil
    @State private var busy = false
    @State private var copied = false

    var body: some View {
        NavigationView {
            Form {
                Section { SyncBadge() }
                Section(header: Text("Kunde")) {
                    Picker("Kunde", selection: $kundeId) {
                        Text("– neuer Kunde –").tag("")
                        ForEach(store.sortedKunden) { k in
                            Text(k.firma.isEmpty ? k.label : "\(k.label) · \(k.firma)").tag(k.id)
                        }
                    }
                    if kundeId.isEmpty {
                        TextField("Name", text: $name).disableAutocorrection(true)
                        TextField("E-Mail", text: $mail).keyboardType(.emailAddress).autocapitalization(.none).disableAutocorrection(true)
                        TextField("Firma", text: $firma).disableAutocorrection(true)
                    }
                    Toggle("Lizenz lautet auf die E-Mail", isOn: $aufMail)
                }
                Section(header: Text("Produkt")) {
                    Picker("Programm", selection: $product) {
                        ForEach(Array(Set(store.knownProducts + app.products)).sorted(), id: \.self) { p in
                            Text("\(LicInfo.program(p)) (\(p))").tag(p)
                        }
                    }
                    TextField("oder Produkt-ID eintippen", text: $product)
                        .autocapitalization(.allCharacters).disableAutocorrection(true)
                }
                Section(header: Text("Laufzeit")) {
                    Toggle("Unbegrenzt", isOn: $unlimited)
                    if !unlimited {
                        DatePicker("Gültig bis", selection: $date, displayedComponents: .date)
                            .environment(\.locale, Locale(identifier: "de_DE"))
                    }
                }
                Section(header: Text("Bindung und Notiz"), footer: Text("* = jeder Rechner. Sonst die Kennung (MAC), die das Programm beim Kunden anzeigt.")) {
                    TextField("* oder Kennung", text: $binding)
                        .autocapitalization(.none).disableAutocorrection(true)
                        .font(.system(size: 15, design: .monospaced))
                    TextField("Notiz (nur für dich)", text: $notiz)
                }
                Section(footer: Text(store.connected && store.online && !store.masterMismatch
                                     ? "Wird am PC berechnet und gespeichert."
                                     : "Wird auf dem iPhone berechnet und beim nächsten Kontakt an den PC übertragen.")) {
                    Button(busy ? "Erzeuge ..." : "Lizenz erzeugen") { make() }
                        .font(.system(size: 17, weight: .semibold))
                        .disabled(busy)
                    if let e = error { Text(e).foregroundColor(.orange) }
                }
                if let r = result {
                    Section(header: Text("Lizenzschlüssel für \(r.name)"),
                            footer: Text("\(LicInfo.program(r.produkt)) · bis \(Keygen.german(r.ablauf)) · \(r.bindung == "*" ? "jeder Rechner" : r.bindung)")) {
                        Text(r.schluessel).font(.system(size: 13, design: .monospaced)).textSelection(.enabled)
                        Button(copied ? "Kopiert" : "Schlüssel kopieren") { copyText(r.schluessel); copied = true }
                        ShareLink(item: LicInfo.mail(r), subject: Text("Lizenzschlüssel \(LicInfo.program(r.produkt))")) {
                            Text("Per Mail / Teilen ...")
                        }
                    }
                }
            }
            .navigationTitle("Neue Lizenz")
            .navigationBarTitleDisplayMode(.inline)
            .onAppear {
                if !app.preselectKunde.isEmpty { kundeId = app.preselectKunde; app.preselectKunde = "" }
            }
        }
        .navigationViewStyle(.stack)
    }

    private func make() {
        hideKeyboard()
        busy = true
        copied = false
        let ab = unlimited ? Keygen.unlimited : Keygen.isoString(date)
        Task {
            do {
                let l = try await store.erzeugen(master: app.master, kundeId: kundeId, neuName: name, neuMail: mail,
                                                 neuFirma: firma, aufMail: aufMail, produkt: product, ablauf: ab,
                                                 bindung: binding, notiz: notiz)
                result = l
                error = nil
                if !app.products.contains(l.produkt) { app.products.append(l.produkt) }
            } catch let e as LicError {
                error = e.message
            } catch {
                self.error = "Fehler beim Erzeugen"
            }
            busy = false
        }
    }
}

// ---------------------------------------------------------------------------
// Lizenzen (Historie)
// ---------------------------------------------------------------------------
struct LicensesView: View {
    @EnvironmentObject var store: LicStore
    @State private var q = ""
    @State private var filter = 0

    var body: some View {
        NavigationView {
            List {
                Section { SyncBadge() }
                Picker("Status", selection: $filter) {
                    Text("Alle").tag(0)
                    Text("Gültig").tag(1)
                    Text("Bald ab").tag(2)
                    Text("Abgelaufen").tag(3)
                }
                .pickerStyle(.segmented)
                ForEach(list) { l in NavigationLink { LicenseDetail(lic: l) } label: { LicRow(l: l) } }
                if list.isEmpty { Text("Nichts gefunden.").foregroundColor(Look.muted) }
            }
            .searchable(text: $q, prompt: "Name, Programm, Firma")
            .refreshable { await store.sync(force: true) }
            .navigationTitle("Lizenzen")
        }
        .navigationViewStyle(.stack)
    }

    private var list: [Lizenz] {
        let t = q.lowercased()
        return store.sortedLizenzen.filter { l in
            let c = LicInfo.state(l.ablauf).1
            if filter == 1 && c != Look.good { return false }
            if filter == 2 && c != .orange { return false }
            if filter == 3 && c != Look.bad { return false }
            if t.isEmpty { return true }
            let k = store.kunde(l.kunde_id)
            return [l.name, l.produkt, LicInfo.program(l.produkt), k?.label ?? "", k?.firma ?? "", l.notiz]
                .joined(separator: " ").lowercased().contains(t)
        }
    }
}

struct LicenseDetail: View {
    @EnvironmentObject var store: LicStore
    @EnvironmentObject var app: AppState
    let lic: Lizenz
    @State private var copied = false
    @State private var askExtend = false
    @State private var newDate = Date()
    @State private var info: String? = nil
    @State private var neu: Lizenz? = nil

    var body: some View {
        let st = LicInfo.state(lic.ablauf)
        Form {
            Section(header: Text(LicInfo.program(lic.produkt) + " (" + lic.produkt + ")")) {
                HStack { Text("Status"); Spacer(); Text(st.0).foregroundColor(st.1) }
                HStack { Text("Gültig bis"); Spacer(); Text(Keygen.german(lic.ablauf)) }
                HStack { Text("Bindung"); Spacer(); Text(lic.bindung == "*" ? "jeder Rechner" : lic.bindung) }
                HStack { Text("Kunde"); Spacer(); Text(store.kunde(lic.kunde_id)?.label ?? "-") }
                HStack { Text("Ausgestellt"); Spacer(); Text("\(lic.datum) (\(lic.quelle))") }
                if !lic.notiz.isEmpty { HStack { Text("Notiz"); Spacer(); Text(lic.notiz) } }
            }
            Section(header: Text("Lizenzschlüssel")) {
                Text(lic.schluessel).font(.system(size: 13, design: .monospaced)).textSelection(.enabled)
                Button(copied ? "Kopiert" : "Schlüssel kopieren") { copyText(lic.schluessel); copied = true }
                ShareLink(item: LicInfo.mail(lic), subject: Text("Lizenzschlüssel \(LicInfo.program(lic.produkt))")) {
                    Text("Per Mail / Teilen ...")
                }
            }
            Section(header: Text("Verlängern")) {
                DatePicker("Neu gültig bis", selection: $newDate, displayedComponents: .date)
                    .environment(\.locale, Locale(identifier: "de_DE"))
                Button("Neue Lizenz mit diesem Datum") { extend() }
                if let i = info { Text(i).foregroundColor(.orange) }
                if let n = neu {
                    Text(n.schluessel).font(.system(size: 12, design: .monospaced)).textSelection(.enabled)
                    ShareLink(item: LicInfo.mail(n), subject: Text("Lizenzschlüssel \(LicInfo.program(n.produkt))")) {
                        Text("Neue Lizenz per Mail / Teilen ...")
                    }
                }
            }
        }
        .navigationTitle(lic.name)
        .navigationBarTitleDisplayMode(.inline)
        .onAppear { newDate = Keygen.isoDate(LicInfo.plusYear(lic.ablauf)) ?? Date() }
    }

    private func extend() {
        Task {
            do {
                neu = try await store.verlaengern(master: app.master, lic, neuerAblauf: Keygen.isoString(newDate))
                copyText(neu?.schluessel ?? "")
                info = "Neue Lizenz erzeugt und kopiert."
            } catch let e as LicError {
                info = e.message
            } catch {
                info = "Fehler"
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Kunden
// ---------------------------------------------------------------------------
struct CustomersView: View {
    @EnvironmentObject var store: LicStore
    @State private var q = ""
    @State private var showNew = false

    var body: some View {
        NavigationView {
            List {
                Section { SyncBadge() }
                ForEach(store.sortedKunden.filter { q.isEmpty || [$0.name, $0.firma, $0.email, $0.telefon].joined(separator: " ").lowercased().contains(q.lowercased()) }) { k in
                    NavigationLink { CustomerDetail(k: k) } label: {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(k.label).font(.system(size: 16, weight: .semibold))
                            Text([k.firma, k.email].filter { !$0.isEmpty }.joined(separator: " · ") + " · \(store.lizenzen(von: k.id).count) Lizenz(en)")
                                .font(.system(size: 13)).foregroundColor(Look.muted)
                        }
                    }
                }
                if store.kunden.isEmpty { Text("Noch keine Kunden.").foregroundColor(Look.muted) }
            }
            .searchable(text: $q, prompt: "Kunde suchen")
            .refreshable { await store.sync(force: true) }
            .navigationTitle("Kunden")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button { showNew = true } label: { Image(systemName: "plus") }
                }
            }
            .sheet(isPresented: $showNew) {
                NavigationView { CustomerEdit(k: Kunde(id: LicInfo.newId(), angelegt: Keygen.isoString(Date())), isNew: true) }
            }
        }
        .navigationViewStyle(.stack)
    }
}

struct CustomerDetail: View {
    @EnvironmentObject var store: LicStore
    @EnvironmentObject var app: AppState
    let k: Kunde
    @State private var edit = false

    var body: some View {
        let cur = store.kunde(k.id) ?? k
        List {
            Section(header: Text("Kunde")) {
                if !cur.firma.isEmpty { HStack { Text("Firma"); Spacer(); Text(cur.firma) } }
                if !cur.email.isEmpty { HStack { Text("E-Mail"); Spacer(); Text(cur.email) } }
                if !cur.telefon.isEmpty { HStack { Text("Telefon"); Spacer(); Text(cur.telefon) } }
                if !cur.notiz.isEmpty { HStack { Text("Notiz"); Spacer(); Text(cur.notiz) } }
                Button("Bearbeiten") { edit = true }
            }
            Section(header: Text("Lizenzen")) {
                ForEach(store.lizenzen(von: k.id)) { l in NavigationLink { LicenseDetail(lic: l) } label: { LicRow(l: l) } }
                Button("Lizenz für diesen Kunden") { app.preselectKunde = k.id; app.tab = 1 }
            }
        }
        .navigationTitle(cur.label)
        .navigationBarTitleDisplayMode(.inline)
        .sheet(isPresented: $edit) { NavigationView { CustomerEdit(k: cur, isNew: false) } }
    }
}

struct CustomerEdit: View {
    @EnvironmentObject var store: LicStore
    @Environment(\.dismiss) private var dismiss
    @State var k: Kunde
    let isNew: Bool

    var body: some View {
        Form {
            TextField("Name", text: $k.name)
            TextField("Firma", text: $k.firma)
            TextField("E-Mail", text: $k.email).keyboardType(.emailAddress).autocapitalization(.none).disableAutocorrection(true)
            TextField("Telefon", text: $k.telefon).keyboardType(.phonePad)
            TextField("Notiz", text: $k.notiz)
        }
        .navigationTitle(isNew ? "Neuer Kunde" : "Kunde bearbeiten")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .cancellationAction) { Button("Abbrechen") { dismiss() } }
            ToolbarItem(placement: .confirmationAction) {
                Button("Sichern") { store.saveKunde(k); dismiss() }
                    .disabled(k.name.trimmingCharacters(in: .whitespaces).isEmpty && k.email.trimmingCharacters(in: .whitespaces).isEmpty)
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Verbindung zum PC (in Info)
// ---------------------------------------------------------------------------
struct PCSection: View {
    @EnvironmentObject var store: LicStore
    @State private var scan = false
    @State private var link = ""
    @State private var bad = false

    var body: some View {
        Section(header: Text("Abgleich mit dem PC (Keygen 2.0)"),
                footer: Text("Im Keygen am PC: Seite Handy-App > Handy-App starten, dann hier den QR-Code scannen. Nur im eigenen WLAN, kein Internet. Der Master-Schlüssel wird nie übertragen.")) {
            SyncBadge()
            if store.connected {
                HStack { Text("PC"); Spacer(); Text(store.pcBase).font(.system(size: 13, design: .monospaced)).foregroundColor(Look.muted) }
                if !store.pcVersion.isEmpty { HStack { Text("Keygen am PC"); Spacer(); Text("v" + store.pcVersion).foregroundColor(Look.muted) } }
                if !store.pcKennung.isEmpty {
                    HStack { Text("Master PC / iPhone"); Spacer()
                        Text("\(store.pcKennung) / \(store.localKennung.isEmpty ? "-" : store.localKennung)")
                            .foregroundColor(store.masterMismatch ? .orange : Look.muted) }
                }
                if let d = store.lastSync {
                    HStack { Text("Zuletzt abgeglichen"); Spacer(); Text(d.formatted(date: .omitted, time: .standard)).foregroundColor(Look.muted) }
                }
                Button("Jetzt abgleichen") { Task { await store.sync(force: true) } }
                Button("Verbindung trennen", role: .destructive) { store.disconnect() }
            }
            Button(store.connected ? "Neu verbinden (QR-Code scannen)" : "Mit PC verbinden (QR-Code scannen)") { scan = true }
            TextField("oder Link einfügen: http://…/?k=…", text: $link)
                .autocapitalization(.none).disableAutocorrection(true).font(.system(size: 13, design: .monospaced))
            if !link.isEmpty {
                Button("Link übernehmen") { bad = !store.connect(link: link); if !bad { link = "" } }
            }
            if bad { Text("Das ist kein Link aus dem Keygen (http://…/?k=…).").foregroundColor(.orange) }
            if let m = store.message { Text(m).font(.system(size: 13)).foregroundColor(.orange) }
        }
        .sheet(isPresented: $scan) {
            ZStack(alignment: .bottom) {
                QRScanner { s in
                    bad = !store.connect(link: s)
                    scan = false
                }
                .ignoresSafeArea()
                Text("QR-Code am PC (Keygen > Handy-App) in den Rahmen halten")
                    .padding(12).background(.black.opacity(0.6)).cornerRadius(10).padding(.bottom, 40)
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Anleitung (Handbuch in der App)
// ---------------------------------------------------------------------------
struct HelpView: View {
    private let teile: [(String, [String])] = [
        ("Was die App kann", [
            "PA Lizenz ist das Schlüsselprogramm des Pfeiffer-Lizenzsystems für das iPhone. Ab Version 2.0 kann sie dasselbe wie der Keygen 2.0 am PC: Kunden verwalten, Lizenzen ausstellen, alle ausgestellten Lizenzen ansehen, verlängern, den Schlüssel kopieren oder per Mail verschicken.",
            "Die App arbeitet allein (mit dem Master-Schlüssel in der Keychain) oder zusammen mit dem PC über dein eigenes WLAN. Es wird nichts ins Internet geschickt."]),
        ("Erster Start", [
            "1. App öffnen. Steht noch kein Master-Schlüssel drin, erscheint \"Einrichten\".",
            "2. Am PC im Keygen den Master-Schlüssel anzeigen (Seite Einstellungen) und hier einfügen. Nur dann rechnet das iPhone dieselben Schlüssel wie der PC.",
            "3. Danach ist die App mit Face ID gesperrt. Beim Wechsel in den Hintergrund sperrt sie sich wieder."]),
        ("Mit dem PC verbinden", [
            "1. Am PC: Keygen starten, Seite \"Handy-App\", Knopf \"Handy-App starten\". Es erscheint ein QR-Code.",
            "2. iPhone und PC müssen im selben WLAN sein.",
            "3. In der App: Mehr > \"Mit PC verbinden (QR-Code scannen)\" und den QR-Code in den Rahmen halten. Alternativ den Link vom PC (http://…/?k=…) einfügen.",
            "4. Beim ersten Mal fragt iOS nach \"Lokales Netzwerk\" und \"Kamera\" - beides erlauben.",
            "5. Oben auf jeder Seite steht jetzt grün \"mit PC synchron\". Die App fragt alle 4 Sekunden nach, ob sich am PC etwas geändert hat, und holt dann den neuen Stand.",
            "Die Kennung (8 Zeichen) des Master-Schlüssels von PC und iPhone wird verglichen. Sind es verschiedene Master, steht dort orange \"anderer Master\" und es wird nichts abgeglichen."]),
        ("Übersicht", [
            "Zeigt die Anzahl Kunden, ausgestellte Lizenzen, gültige Lizenzen und solche, die in 30 Tagen ablaufen oder abgelaufen sind. Darunter die Liste der bald ablaufenden und der zuletzt ausgestellten Lizenzen. Antippen öffnet die Lizenz. Nach unten ziehen gleicht sofort mit dem PC ab."]),
        ("Neue Lizenz ausstellen", [
            "1. Seite \"Neu\" öffnen.",
            "2. Kunde wählen oder \"neuer Kunde\" lassen und Name, E-Mail, Firma eintragen. Der Kunde wird automatisch angelegt.",
            "3. \"Lizenz lautet auf die E-Mail\" einschalten, wenn der Kunde den Schlüssel mit seiner E-Mail-Adresse eintragen soll.",
            "4. Programm wählen oder die Produkt-ID eintippen (z. B. PY-PACAD).",
            "5. Laufzeit: Datum wählen oder \"Unbegrenzt\".",
            "6. Bindung: * = jeder Rechner. Sonst die Kennung, die das Programm beim Kunden anzeigt.",
            "7. \"Lizenz erzeugen\". Mit PC-Verbindung rechnet und speichert der PC, sonst das iPhone. Was auf dem iPhone entsteht, wird beim nächsten Kontakt an den PC übertragen (oben steht dann \"… offen\").",
            "8. \"Schlüssel kopieren\" oder \"Per Mail / Teilen\" - der fertige Mailtext mit Anleitung für den Kunden ist schon drin."]),
        ("Lizenzen", [
            "Alle ausgestellten Lizenzen, neueste oben. Oben filtern nach Gültig, Bald ab, Abgelaufen. Suchen nach Name, Programm, Firma oder Notiz.",
            "Punkt-Farbe: grün gültig, orange läuft in 30 Tagen ab, rot abgelaufen.",
            "Eine Lizenz antippen: alle Angaben, Schlüssel kopieren, per Mail teilen.",
            "Verlängern: Datum wählen (Vorschlag: ein Jahr nach dem bisherigen Ablauf) und \"Neue Lizenz mit diesem Datum\". Es entsteht ein neuer Schlüssel für denselben Kunden, dasselbe Programm und dieselbe Bindung; er wird gleich kopiert."]),
        ("Kunden", [
            "Liste aller Kunden mit Firma, E-Mail und Anzahl Lizenzen. Mit + einen Kunden anlegen. Einen Kunden antippen: Angaben, Bearbeiten, seine Lizenzen und \"Lizenz für diesen Kunden\" (springt auf Neu mit dem Kunden vorausgewählt)."]),
        ("Mehr", [
            "Abgleich mit dem PC: Status, Adresse, Version des Keygen am PC, Kennungen der Master, letzter Abgleich, \"Jetzt abgleichen\", \"Verbindung trennen\".",
            "Lizenz prüfen: einen Schlüssel einfügen und prüfen, ob er mit deinem Master gemacht wurde und bis wann er gilt.",
            "Alter Verlauf: die Liste aus Version 1.x. Sie wurde beim ersten Start von 2.0 auch in \"Lizenzen\" übernommen.",
            "Produkt-Key: zu einer Produkt-ID den Produkt-Key berechnen (wird einmal in ein Programm eingebaut).",
            "Master-Schlüssel anzeigen, sperren, entfernen. App-Version, Selbsttest, Update, Lizenzvertrag."]),
        ("Sicherheit", [
            "Der Master-Schlüssel liegt nur in der Keychain des iPhones und in master.secret am PC. Er wird nie über das Netz geschickt - auch nicht beim Abgleich.",
            "Der Zugang zum PC ist mit dem Zugangscode aus dem QR-Code geschützt. Ein neuer Code am PC sperrt alte Handys aus; dann einfach neu scannen.",
            "Vom iPhone kommende Lizenzen prüft der PC mit seinem eigenen Master. Falsche werden abgelehnt."]),
        ("Fehlersuche", [
            "\"PC nicht erreichbar\": Keygen läuft nicht, Handy-App am PC nicht gestartet, anderes WLAN, Windows-Firewall blockt Port 8790, oder iOS-Recht \"Lokales Netzwerk\" fehlt (Einstellungen > PA Lizenz).",
            "\"Kein Zugriff - QR-Code neu scannen\": am PC wurde ein neuer Zugangscode erzeugt.",
            "\"anderer Master\": auf dem iPhone ist ein anderer Master-Schlüssel als am PC. Unter Mehr > Master-Schlüssel vergleichen.",
            "Kamera geht nicht: Recht in Einstellungen > PA Lizenz > Kamera erlauben oder den Link einfügen."]),
        ("Versionen", [
            "2.0.0 - Übersicht, Kunden, Lizenzen-Historie, Verlängern, Mailtext, Abgleich mit dem PC über WLAN (QR-Code), Offline-Ausstellen mit späterer Übertragung.",
            "1.0.0 - Lizenzen erzeugen und prüfen, Produkt-Keys, Verlauf, Face ID."])
    ]

    var body: some View {
        List {
            ForEach(Array(teile.enumerated()), id: \.offset) { i, t in
                Section(header: Text("\(i + 1). \(t.0)")) {
                    ForEach(t.1, id: \.self) { z in Text(z).font(.system(size: 15)) }
                }
            }
        }
        .navigationTitle("Anleitung")
        .navigationBarTitleDisplayMode(.inline)
    }
}
