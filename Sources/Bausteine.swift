// ===========================================================================
//  Bausteine.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
//  Gemeinsame Teile: Geraeteliste, Geraete-Fenster, Hinweise, Vergleich
// ===========================================================================
import SwiftUI
import UIKit

func hideKeyboard() {
    UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
}

struct IPField: View {
    let hint: String
    @Binding var text: String
    var body: some View {
        TextField(hint, text: $text)
            .textFieldStyle(.roundedBorder)
            .keyboardType(.numbersAndPunctuation)
            .autocorrectionDisabled()
            .textInputAutocapitalization(.never)
    }
}

struct StartStop: View {
    let running: Bool
    let title: String
    let start: () -> Void
    let stop: () -> Void
    var body: some View {
        if running {
            Button(role: .destructive) { stop() } label: {
                Label("Stop", systemImage: "stop.fill").frame(maxWidth: .infinity)
            }
            .buttonStyle(.bordered)
        } else {
            Button { hideKeyboard(); start() } label: {
                Label(title, systemImage: "play.fill").frame(maxWidth: .infinity)
            }
            .buttonStyle(.borderedProminent)
        }
    }
}

/// erscheint nur, wenn iOS den Zugriff sperrt oder kein WLAN da ist
struct NetHint: View {
    @EnvironmentObject var net: LocalNet
    var body: some View {
        if net.state == .denied {
            Card {
                Label("iOS sperrt das lokale Netzwerk", systemImage: "exclamationmark.triangle.fill")
                    .foregroundColor(.warnOrange).font(.subheadline.bold())
                Text("Ohne die Freigabe findet keine Suche etwas. Einstellungen öffnen und \"Lokales Netzwerk\" einschalten.")
                    .font(.footnote)
                Button("Einstellungen öffnen") {
                    if let u = URL(string: UIApplication.openSettingsURLString) { UIApplication.shared.open(u) }
                }
                .buttonStyle(.bordered)
            }
        } else if net.state == .noWifi {
            Card {
                Label("Kein WLAN", systemImage: "wifi.slash").foregroundColor(.warnOrange).font(.subheadline.bold())
                Text("Das iPhone muss im WLAN der Geräte sein. Über Mobilfunk gibt es nichts zu finden.").font(.footnote)
            }
        }
    }
}

enum SortKey: String, CaseIterable, Identifiable {
    case ip = "IP-Adresse"
    case name = "Name"
    case vendor = "Hersteller"
    case model = "Modell"
    case ports = "Anzahl Ports"
    case mark = "Vergleich"
    var id: String { rawValue }
}

// ===========================================================================
//  Geraeteliste mit Filter, Sortierung, Mehrfachauswahl, Vergleich
// ===========================================================================
struct DeviceList: View {
    @EnvironmentObject var app: AppState
    let all: [Device]
    let running: Bool
    let empty: String
    let snapshotTitle: String
    let remove: (Set<String>) -> Void

    @State private var query = ""
    @State private var sort: SortKey = .ip
    @State private var down = false
    @State private var selecting = false
    @State private var sel: Set<String> = []
    @State private var pick: Device?
    @State private var showCompare = false
    @State private var base: Snapshot?

    private func key(_ d: Device) -> String {
        switch sort {
        case .ip, .ports: return ""
        case .name: return d.title.lowercased()
        case .vendor: return d.vendor.lowercased()
        case .model: return d.model.lowercased()
        case .mark: return d.mark.isEmpty ? "z" : d.mark
        }
    }

    private var rows: [Device] {
        var list = all
        if let b = base { list = Snapshots.compare(all, with: b.devices) }
        let q = query.trimmingCharacters(in: .whitespaces)
        if !q.isEmpty { list = list.filter { $0.matches(q) } }
        list.sort { a, b in
            if sort == .ports && a.ports.count != b.ports.count { return a.ports.count > b.ports.count }
            let x = key(a), y = key(b)
            if x != y {
                if x.isEmpty { return false }
                if y.isEmpty { return true }
                return x < y
            }
            return Net.ipKey(a.ip) < Net.ipKey(b.ip)
        }
        return down ? list.reversed() : list
    }

    var body: some View {
        let shown = rows
        Card {
            HStack {
                Text("Geräte").font(.headline)
                Text(shown.count == all.count ? "\(all.count)" : "\(shown.count) von \(all.count)")
                    .font(.subheadline).foregroundColor(.secondary)
                Spacer()
                Menu {
                    Picker("Sortieren nach", selection: $sort) {
                        ForEach(SortKey.allCases) { Text($0.rawValue).tag($0) }
                    }
                    Toggle("Umgekehrt", isOn: $down)
                } label: { Image(systemName: "arrow.up.arrow.down") }
                Button { showCompare = true } label: { Image(systemName: "clock.arrow.circlepath") }
                    .padding(.leading, 10)
                Button(selecting ? "Fertig" : "Wählen") {
                    selecting.toggle()
                    sel = []
                }
                .font(.subheadline)
                .padding(.leading, 10)
                .disabled(all.isEmpty)
            }
            if !all.isEmpty {
                TextField("Filter: Name, Marke, Port, IP ...", text: $query)
                    .textFieldStyle(.roundedBorder)
                    .autocorrectionDisabled()
                    .textInputAutocapitalization(.never)
            }
            if let b = base {
                HStack {
                    Text("Vergleich mit: \(b.title)").font(.caption).foregroundColor(.warnOrange)
                    Spacer()
                    Button("Beenden") { base = nil }.font(.caption)
                }
            }
            if selecting { selectionBar(shown) }
            if all.isEmpty {
                Text(empty).font(.footnote).foregroundColor(.secondary)
            }
            LazyVStack(spacing: 0) {
                ForEach(shown) { d in
                    Button { tap(d) } label: { DeviceRow(d: d, selecting: selecting, on: sel.contains(d.ip)) }
                        .buttonStyle(.plain)
                    Divider()
                }
            }
        }
        .sheet(item: $pick) { DeviceSheet(device: $0) }
        .sheet(isPresented: $showCompare) {
            CompareSheet(devices: all, title: snapshotTitle, running: running, base: $base)
        }
    }

    private func tap(_ d: Device) {
        if selecting {
            if sel.contains(d.ip) { sel.remove(d.ip) } else { sel.insert(d.ip) }
        } else {
            pick = d
        }
    }

    private func selectionBar(_ shown: [Device]) -> some View {
        HStack {
            Button("Alle") { sel = Set(shown.map { $0.ip }) }
            Button("Keine") { sel = [] }
            Spacer()
            Button("Monitor") {
                app.toMonitor(shown.filter { sel.contains($0.ip) })
                selecting = false
            }
            .disabled(sel.isEmpty)
            Button("Löschen", role: .destructive) {
                remove(sel)
                sel = []
            }
            .disabled(sel.isEmpty || running)
        }
        .font(.footnote)
        .buttonStyle(.bordered)
    }
}

struct DeviceRow: View {
    let d: Device
    let selecting: Bool
    let on: Bool

    private var markColor: Color {
        switch d.mark {
        case "neu": return .okGreen
        case "fehlt": return .errRed
        default: return .warnOrange
        }
    }

    var body: some View {
        let label = Labels.shared.get(d.ip)
        HStack(alignment: .top, spacing: 10) {
            if selecting {
                Image(systemName: on ? "checkmark.circle.fill" : "circle")
                    .foregroundColor(on ? .accentBlue : .secondary)
            }
            VStack(alignment: .leading, spacing: 3) {
                HStack {
                    Text(d.ip).font(.system(.body, design: .monospaced)).bold()
                    if d.confirmed { Image(systemName: "checkmark.seal.fill").font(.caption).foregroundColor(.okGreen) }
                    if !d.mark.isEmpty { Text(d.mark).font(.caption.bold()).foregroundColor(markColor) }
                    Spacer()
                    Text(d.msText).font(.caption2).foregroundColor(.secondary)
                }
                if !label.isEmpty { Text(label).font(.subheadline.bold()) }
                if !d.name.isEmpty { Text(d.name).font(.subheadline) }
                if !d.subtitle.isEmpty { Text(d.subtitle).font(.caption) }
                if !d.portsText.isEmpty {
                    Text(d.portsText).font(.caption).foregroundColor(.portText)
                        .multilineTextAlignment(.leading).lineLimit(4)
                }
            }
        }
        .padding(.vertical, 6)
        .frame(maxWidth: .infinity, alignment: .leading)
        .contentShape(Rectangle())
    }
}

// ===========================================================================
//  Ein Geraet: alles, was bekannt ist, und was man damit machen kann
// ===========================================================================
struct WebLink: Identifiable {
    let url: String
    let title: String
    var id: String { url }
}

struct DeviceSheet: View {
    @EnvironmentObject var app: AppState
    @Environment(\.dismiss) private var dismiss
    @Environment(\.openURL) private var openURL
    let device: Device
    @State private var label = ""

    private var webPorts: [WebLink] {
        var a: [WebLink] = []
        for p in device.ports {
            switch p {
            case 80: a.append(WebLink(url: "http://\(device.ip)", title: "Web-Oberfläche"))
            case 443: a.append(WebLink(url: "https://\(device.ip)", title: "Web-Oberfläche (HTTPS)"))
            case 81, 8000, 8008, 8080, 8081, 8088, 8888: a.append(WebLink(url: "http://\(device.ip):\(p)", title: "Web auf Port \(p)"))
            case 8443, 9443: a.append(WebLink(url: "https://\(device.ip):\(p)", title: "HTTPS auf Port \(p)"))
            default: break
            }
        }
        if a.isEmpty { a.append(WebLink(url: "http://\(device.ip)", title: "Web-Oberfläche versuchen")) }
        return a
    }

    var body: some View {
        NavigationStack {
            List {
                Section("Eigene Bezeichnung") {
                    TextField("z.B. Core Saal A", text: $label)
                        .onSubmit { Labels.shared.set(device.ip, label) }
                }
                Section("Gerät") {
                    row("IP-Adresse", device.ip)
                    row("Name", device.name)
                    row("Hersteller", device.vendor)
                    row("Modell", device.model)
                    row("Firmware", device.firmware)
                    row("MAC", device.mac)
                    row("Antwortzeit", device.msText)
                    row("Gefunden über", device.via.joined(separator: ", "))
                }
                Section("Aktionen") {
                    ForEach(webPorts) { w in
                        Button { if let u = URL(string: w.url) { openURL(u) } } label: { Label(w.title, systemImage: "safari") }
                    }
                    Button { leave { app.toTerminal(ip: device.ip) } } label: { Label("Im Terminal öffnen", systemImage: "terminal") }
                    Button { leave { app.toPing(ip: device.ip) } } label: { Label("Ping starten", systemImage: "waveform.path.ecg") }
                    Button { leave { app.toMonitor([device]) } } label: { Label("In den Monitor", systemImage: "heart.text.square") }
                    Button { leave { app.toPortScan(ip: device.ip) } } label: { Label("Port-Scan vorbereiten", systemImage: "list.number") }
                    Button { leave { app.toSNMP(ip: device.ip) } } label: { Label("SNMP auslesen", systemImage: "server.rack") }
                    Button { UIPasteboard.general.string = device.ip } label: { Label("IP kopieren", systemImage: "doc.on.doc") }
                    Button { UIPasteboard.general.string = summary } label: { Label("Alles kopieren", systemImage: "doc.on.doc.fill") }
                }
                if !device.ports.isEmpty {
                    Section("Offene Ports - antippen öffnet das Terminal") {
                        ForEach(device.ports, id: \.self) { p in
                            Button { leave { app.toTerminal(ip: device.ip, port: p) } } label: {
                                HStack {
                                    Text(String(p)).font(.system(.body, design: .monospaced))
                                    Spacer()
                                    Text(serviceName(p)).foregroundColor(.secondary)
                                }
                            }
                        }
                    }
                }
                if !device.info.isEmpty {
                    Section("Hinweise") {
                        ForEach(device.info, id: \.self) { Text($0).font(.footnote).textSelection(.enabled) }
                    }
                }
            }
            .navigationTitle(device.title.isEmpty ? device.ip : device.title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Schließen") { dismiss() } }
            }
            .onAppear { label = Labels.shared.get(device.ip) }
            .onDisappear { Labels.shared.set(device.ip, label) }
        }
    }

    private var summary: String {
        var a = [device.ip, device.name, device.subtitle, device.mac, device.portsText]
        a += device.info
        return a.filter { !$0.isEmpty }.joined(separator: "\n")
    }

    /// erst schliessen, dann den Reiter wechseln
    private func leave(_ action: @escaping () -> Void) {
        dismiss()
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.35, execute: action)
    }

    @ViewBuilder
    private func row(_ t: String, _ v: String) -> some View {
        if !v.isEmpty {
            HStack(alignment: .top) {
                Text(t).foregroundColor(.secondary)
                Spacer()
                Text(v).multilineTextAlignment(.trailing).textSelection(.enabled)
            }
        }
    }
}

// ===========================================================================
//  Ergebnis speichern und spaeter vergleichen
// ===========================================================================
struct CompareSheet: View {
    let devices: [Device]
    let title: String
    let running: Bool
    @Binding var base: Snapshot?
    @Environment(\.dismiss) private var dismiss
    @State private var name = ""
    @State private var list: [Snapshot] = []
    @State private var message = ""

    var body: some View {
        NavigationStack {
            List {
                Section {
                    TextField("Bezeichnung", text: $name)
                    Button("Aktuelles Ergebnis speichern (\(devices.count) Geräte)") {
                        let ok = Snapshots.save(name.isEmpty ? title : name, devices)
                        message = ok ? "Gespeichert" : "Speichern fehlgeschlagen"
                        list = Snapshots.list()
                    }
                    .disabled(devices.isEmpty || running)
                    if !message.isEmpty { Text(message).font(.footnote).foregroundColor(.secondary) }
                }
                Section {
                    if list.isEmpty { Text("Noch nichts gespeichert").foregroundColor(.secondary) }
                    ForEach(list) { s in
                        Button {
                            base = s
                            dismiss()
                        } label: {
                            VStack(alignment: .leading) {
                                Text(s.title)
                                Text("\(stamp(s.date)) - \(s.devices.count) Geräte").font(.caption).foregroundColor(.secondary)
                            }
                        }
                        .disabled(devices.isEmpty)
                    }
                    .onDelete { idx in
                        for i in idx { Snapshots.delete(list[i].id) }
                        list = Snapshots.list()
                    }
                } header: {
                    Text("Mit gespeichertem Stand vergleichen")
                } footer: {
                    Text("Zeigt neue, fehlende und geänderte Geräte. Nach links wischen löscht.")
                }
            }
            .navigationTitle("Vergleich")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Schließen") { dismiss() } }
            }
            .onAppear {
                name = title
                list = Snapshots.list()
            }
        }
    }

    private func stamp(_ d: Date) -> String {
        let f = DateFormatter()
        f.dateFormat = "dd.MM.yyyy HH:mm"
        return f.string(from: d)
    }
}

/// Protokoll, ausblendbar; die Wahl bleibt gespeichert
struct LogCard: View {
    let lines: [String]
    let key: String
    @State private var open = false
    var body: some View {
        Card {
            DisclosureGroup("Protokoll", isExpanded: $open) { LogBox(lines: lines) }
        }
        .onAppear { open = UserDefaults.standard.bool(forKey: key) }
        .onChange(of: open) { v in UserDefaults.standard.set(v, forKey: key) }
    }
}
