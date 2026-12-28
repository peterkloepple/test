// ===========================================================================
//  OtherViews.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
//  Discovery, Monitor, Terminal, Ping, Netz-Tools, Mehr, Lizenz, Info
// ===========================================================================
import SwiftUI
import UIKit
import UniformTypeIdentifiers

// ===========================================================================
//  Discovery
// ===========================================================================
struct DiscoveryView: View {
    @EnvironmentObject var m: DiscoveryModel
    @State private var showExport = false

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 12) {
                    NetHint()
                    Card {
                        Group {
                            FieldLabel(text: "IP-Bereiche (Komma getrennt)")
                            IPField(hint: "192.168.0.1-254, 10.0.0.0/24", text: $m.ranges)
                            FieldLabel(text: "Ports (leer = Kennports der Klassen)")
                            IPField(hint: "z.B. 1710, 23, 4352", text: $m.ports)
                        }
                        FieldLabel(text: "Klassen")
                        LazyVGrid(columns: [GridItem(.adaptive(minimum: 100), spacing: 8)], spacing: 8) {
                            ForEach(DISC_CLASSES.map { $0.name }, id: \.self) { c in chip(c) }
                        }
                        Stepper("Gleichzeitig: \(m.parallel)", value: $m.parallel, in: 50...600, step: 50).font(.subheadline)
                        Toggle("Weitere Subnetze suchen", isOn: $m.subnets).font(.subheadline)
                        Toggle("Nur bestätigte Geräte zeigen", isOn: $m.onlyConfirmed).font(.subheadline)
                        StartStop(running: m.running, title: "Suchen", start: { m.start() }, stop: { m.stopScan() })
                        ProgressView(value: m.progress)
                        Text(m.status).font(.footnote).foregroundColor(.secondary)
                    }
                    DeviceList(all: m.visibleRows, running: m.running,
                               empty: "Noch keine Geräte. Bereich prüfen und suchen.",
                               snapshotTitle: "Discovery \(m.ranges)", remove: { m.remove($0) })
                    LogCard(lines: m.log, key: "log_disc")
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 8)
            }
            .background(Color(.systemGroupedBackground))
            .navigationTitle("Discovery")
            .toolbar {
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button { m.clear() } label: { Image(systemName: "trash") }.disabled(m.running)
                    Button { showExport = true } label: { Image(systemName: "square.and.arrow.up") }
                        .disabled(m.visibleRows.isEmpty)
                }
            }
            .sheet(isPresented: $showExport) { ExportSheet(data: m.exportData()) }
        }
    }

    private func chip(_ c: String) -> some View {
        let on = m.classes.contains(c)
        return Button {
            if on { m.classes.remove(c) } else { m.classes.insert(c) }
        } label: {
            Text(c).font(.footnote.bold())
                .frame(maxWidth: .infinity).padding(.vertical, 7)
                .background(on ? Color.house : Color(.tertiarySystemFill))
                .foregroundColor(on ? Color.white : Color.primary)
                .clipShape(Capsule())
        }
        .buttonStyle(.plain)
    }
}

// ===========================================================================
//  Monitor
// ===========================================================================
struct MonitorView: View {
    @EnvironmentObject var m: MonitorModel
    @State private var address = ""
    @State private var name = ""
    @State private var selecting = false
    @State private var sel: Set<UUID> = []
    @State private var showExport = false

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 12) {
                    Card {
                        FieldLabel(text: "Adresse, Bereich oder Name")
                        IPField(hint: "192.168.0.20 | 192.168.0.20-30 | core-saal", text: $address)
                        HStack {
                            TextField("Bezeichnung", text: $name).textFieldStyle(.roundedBorder)
                            Button("Hinzufügen") {
                                hideKeyboard()
                                m.add(address, name: name)
                                address = ""
                                name = ""
                            }
                            .buttonStyle(.bordered)
                            .disabled(address.isEmpty)
                        }
                        Stepper("Alle \(m.interval) Sekunden", value: $m.interval, in: 1...60).font(.subheadline)
                        Toggle("Ton bei Ausfall", isOn: $m.sound).font(.subheadline)
                        StartStop(running: m.running, title: "Überwachen", start: { m.start() }, stop: { m.halt() })
                            .disabled(m.targets.isEmpty && !m.running)
                        Text("Läuft, solange die App offen ist. Der Bildschirm bleibt dabei an.")
                            .font(.caption2).foregroundColor(.secondary)
                    }
                    Card {
                        HStack {
                            Text("Ziele").font(.headline)
                            Text("\(m.targets.count)").foregroundColor(.secondary)
                            Spacer()
                            Button(selecting ? "Fertig" : "Wählen") { selecting.toggle(); sel = [] }
                                .font(.subheadline).disabled(m.targets.isEmpty)
                        }
                        if selecting {
                            HStack {
                                Button("Alle") { sel = Set(m.targets.map { $0.id }) }
                                Button("Keine") { sel = [] }
                                Spacer()
                                Button("Löschen", role: .destructive) { m.remove(sel); sel = [] }.disabled(sel.isEmpty)
                            }
                            .font(.footnote).buttonStyle(.bordered)
                        }
                        if m.targets.isEmpty {
                            Text("Noch keine Ziele. Hier eintragen oder in NetScanner und Discovery auswählen.")
                                .font(.footnote).foregroundColor(.secondary)
                        }
                        ForEach(m.targets) { t in
                            targetRow(t)
                            Divider()
                        }
                    }
                    LogCard(lines: m.events, key: "log_mon")
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 8)
            }
            .background(Color(.systemGroupedBackground))
            .navigationTitle("Monitor")
            .toolbar {
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button { m.clearCounters() } label: { Image(systemName: "arrow.counterclockwise") }
                        .accessibilityLabel("Zähler zurücksetzen")
                    Button { showExport = true } label: { Image(systemName: "square.and.arrow.up") }
                        .disabled(m.targets.isEmpty)
                }
            }
            .sheet(isPresented: $showExport) { ExportSheet(data: m.exportData()) }
        }
    }

    private func targetRow(_ t: MonTarget) -> some View {
        HStack(spacing: 10) {
            if selecting {
                Image(systemName: sel.contains(t.id) ? "checkmark.circle.fill" : "circle").foregroundColor(.accentBlue)
            }
            Circle().fill(t.up == nil ? Color.gray : (t.up == true ? Color.okGreen : Color.errRed)).frame(width: 14, height: 14)
            VStack(alignment: .leading, spacing: 2) {
                Text(t.name.isEmpty ? t.address : t.name).font(.subheadline.bold())
                if !t.name.isEmpty { Text(t.address).font(.system(.caption, design: .monospaced)) }
                if t.fails > 0 { Text("Ausfälle: \(t.fails), zuletzt \(t.lastFail)").font(.caption2).foregroundColor(.warnOrange) }
            }
            Spacer()
            VStack(alignment: .trailing, spacing: 2) {
                Text(t.up == false ? "AUSFALL" : (t.up == nil ? "-" : String(format: "%.0f ms", t.ms)))
                    .font(.footnote.bold()).foregroundColor(t.up == false ? .errRed : .primary)
                Text("Verlust \(t.lossText)").font(.caption2).foregroundColor(.secondary)
            }
        }
        .padding(.vertical, 4)
        .contentShape(Rectangle())
        .onTapGesture {
            if !selecting { return }
            if sel.contains(t.id) { sel.remove(t.id) } else { sel.insert(t.id) }
        }
    }
}

// ===========================================================================
//  Terminal
// ===========================================================================
struct TerminalView: View {
    @EnvironmentObject var t: TermModel
    @FocusState private var inputFocus: Bool
    @State private var showExport = false

    private var groups: [String] {
        var g: [String] = []
        for p in PRESETS where !g.contains(p.group) { g.append(p.group) }
        return g
    }

    var body: some View {
        NavigationStack {
            VStack(spacing: 8) {
                // Verbindung
                HStack(spacing: 6) {
                    TextField("IP / Host", text: $t.ip)
                        .textFieldStyle(.roundedBorder)
                        .keyboardType(.numbersAndPunctuation)
                        .autocorrectionDisabled()
                        .textInputAutocapitalization(.never)
                    TextField("Port", text: $t.port)
                        .textFieldStyle(.roundedBorder)
                        .keyboardType(.numberPad)
                        .frame(width: 70)
                    Picker("", selection: $t.proto) {
                        Text("TCP").tag("TCP")
                        Text("UDP").tag("UDP")
                    }
                    .pickerStyle(.segmented)
                    .frame(width: 100)
                    .disabled(t.connected)
                }
                HStack {
                    Circle().fill(t.connected ? Color.okGreen : Color.gray).frame(width: 12, height: 12)
                    Text(t.state).font(.caption).lineLimit(1)
                    Spacer()
                    Button(t.connected ? "Trennen" : "Verbinden") { hideKeyboard(); t.toggle() }
                        .buttonStyle(.borderedProminent)
                        .tint(t.connected ? Color.errRed : Color.accentBlue)
                }

                // Ausgabe
                ScrollViewReader { proxy in
                    ScrollView {
                        LazyVStack(alignment: .leading, spacing: 2) {
                            ForEach(t.lines) { l in
                                Text(l.text)
                                    .font(.system(size: 12, design: .monospaced))
                                    .foregroundColor(color(l.kind))
                                    .frame(maxWidth: .infinity, alignment: .leading)
                                    .textSelection(.enabled)
                                    .id(l.id)
                            }
                        }
                        .padding(8)
                    }
                    .background(Color.consoleBg)
                    .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
                    .onChange(of: t.lines.count) { _ in
                        if let last = t.lines.last { proxy.scrollTo(last.id, anchor: .bottom) }
                    }
                }

                // Optionen
                HStack {
                    Menu {
                        ForEach(TERMINATORS.map { $0.0 }, id: \.self) { n in
                            Button(n) { t.term = n }
                        }
                    } label: {
                        Label("Ende: \(t.term)", systemImage: "return").font(.caption)
                    }
                    Spacer()
                    Toggle("Hex senden", isOn: $t.hexSend).font(.caption).fixedSize()
                    Toggle("Hex anz.", isOn: $t.hexShow).font(.caption).fixedSize()
                }

                // Eingabe
                HStack {
                    TextField(t.hexSend ? "81 01 04 00 02 FF" : "Befehl  (\\r \\n \\x1b erlaubt)", text: $t.input)
                        .textFieldStyle(.roundedBorder)
                        .font(.system(.body, design: .monospaced))
                        .autocorrectionDisabled()
                        .textInputAutocapitalization(.never)
                        .focused($inputFocus)
                        .submitLabel(.send)
                        .onSubmit { t.send() }
                    Button { t.send() } label: { Image(systemName: "paperplane.fill") }
                        .buttonStyle(.borderedProminent)
                }
            }
            .padding(.horizontal, 16)
            .padding(.bottom, 8)
            .navigationTitle("Terminal")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Menu {
                        ForEach(groups, id: \.self) { g in
                            Section(g) {
                                ForEach(PRESETS.filter { $0.group == g }) { p in
                                    Button(p.desc) { t.use(p) }
                                }
                            }
                        }
                    } label: {
                        Label("Vorlagen", systemImage: "list.bullet.rectangle")
                    }
                }
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button { t.clear() } label: { Image(systemName: "trash") }
                    Button { showExport = true } label: { Image(systemName: "square.and.arrow.up") }
                        .disabled(t.lines.isEmpty)
                }
            }
            .sheet(isPresented: $showExport) { ExportSheet(data: t.exportData()) }
        }
    }

    private func color(_ k: LineKind) -> Color {
        switch k {
        case .tx: return Color(hex: 0x6CB4FF)
        case .rx: return Color(hex: 0x9BE09B)
        case .info: return Color(hex: 0xF5D36B)
        }
    }
}

// ===========================================================================
//  Ping
// ===========================================================================
struct PingView: View {
    @EnvironmentObject var p: PingModel
    @State private var showExport = false

    var body: some View {
            VStack(spacing: 10) {
                HStack {
                    TextField("IP / Hostname", text: $p.target)
                        .textFieldStyle(.roundedBorder)
                        .keyboardType(.numbersAndPunctuation)
                        .autocorrectionDisabled()
                        .textInputAutocapitalization(.never)
                    if p.running {
                        Button("Stop") { p.stopPing() }.buttonStyle(.bordered).tint(.errRed)
                    } else {
                        Button("Start") { hideKeyboard(); p.start() }.buttonStyle(.borderedProminent)
                    }
                }
                HStack(spacing: 8) {
                    stat("Gesendet", "\(p.sent)")
                    stat("Antworten", "\(p.recv)")
                    stat("Verlust", p.lossText + " %")
                }
                Card {
                    FieldLabel(text: "min / avg / max")
                    Text(p.rttText + " ms").font(.system(.title3, design: .monospaced)).bold()
                }
                ScrollViewReader { proxy in
                    ScrollView {
                        LazyVStack(alignment: .leading, spacing: 2) {
                            ForEach(p.lines) { l in
                                Text(l.text)
                                    .font(.system(size: 12, design: .monospaced))
                                    .foregroundColor(l.kind == .rx ? Color(hex: 0x9BE09B) : Color(hex: 0xFF8A8A))
                                    .frame(maxWidth: .infinity, alignment: .leading)
                                    .id(l.id)
                            }
                        }
                        .padding(8)
                    }
                    .background(Color.consoleBg)
                    .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
                    .onChange(of: p.lines.count) { _ in
                        if let last = p.lines.last { proxy.scrollTo(last.id, anchor: .bottom) }
                    }
                }
            }
            .padding(.horizontal, 16)
            .padding(.bottom, 8)
            .navigationTitle("Ping")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button { showExport = true } label: { Image(systemName: "square.and.arrow.up") }
                        .disabled(p.lines.isEmpty)
                }
            }
            .sheet(isPresented: $showExport) { ExportSheet(data: p.exportData()) }
    }

    private func stat(_ title: String, _ value: String) -> some View {
        VStack(spacing: 2) {
            Text(value).font(.system(.title3, design: .rounded)).bold()
            Text(title).font(.caption2).foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 8)
        .background(Color(.secondarySystemGroupedBackground))
        .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
    }
}

// ===========================================================================
//  Netz-Tools
// ===========================================================================
struct ToolsView: View {
    @EnvironmentObject var m: ToolsModel
    @State private var showExport = false

    var body: some View {
        ScrollView {
            VStack(spacing: 12) {
                Card {
                    Text("IP-Rechner").font(.headline)
                    IPField(hint: "192.168.10.20/24", text: $m.calc)
                    IPField(hint: "Zweite Adresse - im selben Netz?", text: $m.calc2)
                    action("Rechnen") { m.calculate() }
                }
                Card {
                    Text("Name und Adresse auflösen").font(.headline)
                    HStack {
                        IPField(hint: "Name oder IP", text: $m.dns)
                        action("Auflösen") { m.resolve() }
                    }
                }
                Card {
                    Text("Wegverfolgung").font(.headline)
                    HStack {
                        IPField(hint: "Ziel", text: $m.trace)
                        action("Start") { m.startTrace() }
                    }
                }
                Card {
                    Text("SNMP auslesen").font(.headline)
                    HStack {
                        IPField(hint: "Switch oder Router", text: $m.snmpIP)
                        action("Lesen") { m.readSNMP() }
                    }
                    Text("Name, Anschlüsse und bekannte Geräte. Community-Name: NetScanner > Deep-Scan.")
                        .font(.caption2).foregroundColor(.secondary)
                }
                Card {
                    Text("Wake-on-LAN").font(.headline)
                    IPField(hint: "MAC 00:60:74:12:34:56", text: $m.mac)
                    HStack {
                        IPField(hint: "IP des Geräts", text: $m.macIP)
                        action("Aufwecken") { m.wake() }
                    }
                    Text("iOS lässt den üblichen Rundruf ohne Apple-Sonderrecht nicht zu. Direkt an die IP klappt es nur, solange Router oder Switch das Gerät noch kennen. Sicher geht es mit der Windows-Toolbox.")
                        .font(.caption2).foregroundColor(.secondary)
                }
                Card {
                    HStack {
                        Text("Ausgabe").font(.headline)
                        Spacer()
                        if m.busy { Button("Stop") { m.halt() }.tint(.errRed) }
                        Button("Leeren") { m.clear() }.disabled(m.out.isEmpty)
                    }
                    LogBox(lines: m.out.map { $0.text }, height: 260)
                }
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 8)
        }
        .background(Color(.systemGroupedBackground))
        .navigationTitle("Netz-Tools")
        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                Button { showExport = true } label: { Image(systemName: "square.and.arrow.up") }
                    .disabled(m.out.isEmpty)
            }
        }
        .sheet(isPresented: $showExport) { ExportSheet(data: m.exportData()) }
    }

    private func action(_ t: String, _ go: @escaping () -> Void) -> some View {
        Button(t) { hideKeyboard(); go() }
            .buttonStyle(.borderedProminent)
            .disabled(m.busy)
    }
}

// ===========================================================================
//  Mehr
// ===========================================================================
struct MoreView: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        NavigationStack(path: $app.morePath) {
            List {
                Section {
                    NavigationLink(value: MorePage.ping) { Label("Ping", systemImage: "waveform.path.ecg") }
                    NavigationLink(value: MorePage.tools) { Label("Netz-Tools", systemImage: "wrench.and.screwdriver") }
                }
                Section {
                    NavigationLink(value: MorePage.handbook) { Label("Handbuch", systemImage: "book") }
                    NavigationLink(value: MorePage.eula) { Label("Lizenzvertrag", systemImage: "doc.text") }
                    NavigationLink(value: MorePage.info) { Label("Info und Lizenz", systemImage: "info.circle") }
                }
                Section {
                    Text(AppInfo.copyright).font(.footnote).foregroundColor(.secondary)
                }
            }
            .navigationTitle("Mehr")
            .navigationDestination(for: MorePage.self) { p in
                switch p {
                case .ping: PingView()
                case .tools: ToolsView()
                case .handbook: PDFScreen(resource: "PA_AV_Toolbox_iOS_Handbuch", title: "Handbuch")
                case .eula: PDFScreen(resource: "Lizenzvertrag_T_Pfeiffer", title: "Lizenzvertrag")
                case .info: InfoView()
                }
            }
        }
    }
}

// ===========================================================================
//  Lizenz-Eingabe (Startsperre)
// ===========================================================================
struct LicenseView: View {
    @EnvironmentObject var license: License
    @State private var key = ""
    @State private var openFile = false
    @State private var showEula = false

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    Text(AppInfo.name).font(.title2.bold())
                    Text("Nutzung nur mit einer von T. Pfeiffer erteilten Lizenz. Unerlaubte Nutzung ist eine Urheberrechtsverletzung und strafbar (§§ 106, 108a UrhG).")
                        .font(.footnote)
                }
                Section {
                    TextField("Lizenzschlüssel", text: $key, axis: .vertical)
                        .lineLimit(3...6)
                        .font(.system(.footnote, design: .monospaced))
                        .autocorrectionDisabled()
                        .textInputAutocapitalization(.never)
                    Button("Aus der Zwischenablage einfügen") {
                        key = UIPasteboard.general.string ?? ""
                        license.enter(key)
                    }
                    Button("Datei schluessel.txt öffnen") { openFile = true }
                    Button("Freischalten") { hideKeyboard(); license.enter(key) }.disabled(key.isEmpty)
                } footer: {
                    Text(license.text)
                }
                Section {
                    Button("Lizenzvertrag lesen") { showEula = true }
                    Text(AppInfo.copyright).font(.footnote).foregroundColor(.secondary)
                }
            }
            .navigationTitle("Lizenz")
            .fileImporter(isPresented: $openFile, allowedContentTypes: [.plainText, .text]) { r in
                guard case .success(let u) = r else { return }
                let scoped = u.startAccessingSecurityScopedResource()
                defer { if scoped { u.stopAccessingSecurityScopedResource() } }
                if let s = try? String(contentsOf: u, encoding: .utf8) {
                    key = s
                    license.enter(s)
                }
            }
            .sheet(isPresented: $showEula) {
                NavigationStack { PDFScreen(resource: "Lizenzvertrag_T_Pfeiffer", title: "Lizenzvertrag") }
            }
        }
    }
}

// ===========================================================================
//  Info
// ===========================================================================
struct InfoView: View {
    @EnvironmentObject var license: License
    @EnvironmentObject var net: LocalNet
    @State private var ownIP = "-"
    @State private var mask = "-"

    private var netText: String {
        switch net.state {
        case .allowed: return "Zugriff geht"
        case .denied: return "von iOS gesperrt"
        case .noWifi: return "kein WLAN"
        case .unknown: return "nicht feststellbar"
        }
    }

    var body: some View {
        List {
            Section {
                Text(AppInfo.name).font(.title2.bold())
                Text("Version \(AppInfo.version) - passend zur \(AppInfo.basedOn)").font(.footnote).foregroundColor(.secondary)
                Text(AppInfo.copyright).font(.footnote)
            }
            Section("Lizenz") {
                Text(license.text).font(.footnote)
                Button("Schlüssel entfernen", role: .destructive) { license.forget() }
            }
            Section {
                row("Eigene IP", ownIP)
                row("Maske", mask)
                row("Lokales Netzwerk", netText)
                Button("Erneut prüfen") { net.recheck(); refresh() }
                Button("Einstellungen öffnen") {
                    if let u = URL(string: UIApplication.openSettingsURLString) { UIApplication.shared.open(u) }
                }
            } header: {
                Text("Netzwerk")
            } footer: {
                Text("\"Nicht feststellbar\" heißt nur, dass die Prüfadresse nicht geantwortet hat. Findet die Suche nichts: Einstellungen > Datenschutz & Sicherheit > Lokales Netzwerk > AV Toolbox einschalten.")
            }
            Section {
                Text("MAC-Adressen gibt es nur, wenn das Gerät (NetBIOS) oder der Router (SNMP) sie nennt.")
                Text("Kein Rundruf und kein Mithören von Multicast (Crestron-Autodiscovery, Q-SYS-QDP). Geräte, die Bonjour sprechen, findet die App trotzdem.")
                Text("Adapter umstellen und Programme starten geht nur unter Windows.")
            } header: {
                Text("Von iOS nicht erlaubt")
            }
            .font(.footnote)
        }
        .navigationTitle("Info")
        .onAppear { refresh() }
    }

    private func refresh() {
        let l = Net.localIPv4()
        ownIP = l?.ip ?? "kein WLAN"
        mask = l?.mask ?? "-"
    }

    private func row(_ t: String, _ v: String) -> some View {
        HStack {
            Text(t)
            Spacer()
            Text(v).font(.system(.footnote, design: .monospaced)).foregroundColor(.secondary)
        }
    }
}
