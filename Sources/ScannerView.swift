// ===========================================================================
//  ScannerView.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
// ===========================================================================
import SwiftUI

struct ScannerView: View {
    @EnvironmentObject var app: AppState
    @EnvironmentObject var m: ScannerModel
    @State private var showExport = false

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 12) {
                    NetHint()
                    settings
                    if m.lastMode == .port && !m.lastTarget.isEmpty {
                        portCard
                    } else {
                        DeviceList(all: m.rows, running: m.running,
                                   empty: "Noch keine Geräte. Ziel prüfen und starten.",
                                   snapshotTitle: m.lastTarget, remove: { m.remove($0) })
                    }
                    LogCard(lines: m.log, key: "log_scan")
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 8)
            }
            .background(Color(.systemGroupedBackground))
            .navigationTitle("NetScanner")
            .toolbar {
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button { m.clear() } label: { Image(systemName: "trash") }
                        .disabled(m.running)
                    Button { showExport = true } label: { Image(systemName: "square.and.arrow.up") }
                        .disabled(m.rows.isEmpty && m.portRows.isEmpty)
                }
            }
            .sheet(isPresented: $showExport) { ExportSheet(data: m.exportData()) }
        }
    }

    private var settings: some View {
        Card {
            Picker("Modus", selection: $m.mode) {
                ForEach(ScanMode.allCases) { Text($0.title).tag($0) }
            }
            .pickerStyle(.segmented)
            .disabled(m.running)
            FieldLabel(text: m.mode == .port ? "Gerät (eine IP oder ein Name)" : "Netz: 192.168.0 | 192.168.0.0/22 | 10.0.0.5-90 | mehrere mit Komma")
            HStack {
                IPField(hint: m.mode == .port ? "192.168.0.10" : "192.168.0", text: $m.target)
                Button { m.useOwnNet() } label: { Image(systemName: "location.circle").font(.title3) }
                    .accessibilityLabel("Eigenes Netz eintragen")
            }
            if m.mode == .port { portRange }
            if m.mode == .deep { deepOptions }
            StartStop(running: m.running, title: m.mode.title + " starten", start: { m.start() }, stop: { m.stopScan() })
            ProgressView(value: m.progress)
            Text(m.status).font(.footnote).foregroundColor(.secondary)
        }
    }

    private var portRange: some View {
        HStack {
            FieldLabel(text: "Ports")
            TextField("1", text: $m.p1).textFieldStyle(.roundedBorder).keyboardType(.numberPad).frame(width: 80)
            Text("-")
            TextField("65535", text: $m.p2).textFieldStyle(.roundedBorder).keyboardType(.numberPad).frame(width: 80)
            Spacer()
        }
    }

    private var deepOptions: some View {
        VStack(alignment: .leading, spacing: 8) {
            Picker("Tiefe", selection: $m.depth) {
                ForEach(ScanDepth.allCases) { Text($0.rawValue).tag($0) }
            }
            .pickerStyle(.segmented)
            Toggle("Weitere Subnetze suchen und mitscannen", isOn: $m.subnets).font(.subheadline)
            Toggle("Auch Adressen ohne Lebenszeichen prüfen", isOn: $m.everyHost).font(.subheadline)
            HStack {
                Text("SNMP-Community").font(.subheadline)
                Spacer()
                IPField(hint: "public", text: $m.community).frame(width: 130)
            }
            Text(depthHint).font(.caption2).foregroundColor(.secondary)
        }
        .disabled(m.running)
    }

    private var depthHint: String {
        switch m.depth {
        case .services: return "\(SERVICE_PORTS.count) bekannte Dienste je Gerät, dann Modell-Abfrage."
        case .low: return "Erst die Dienste, dann Ports 1-10000 auf jedem gefundenen Gerät."
        case .full: return "Erst die Dienste, dann alle 65535 Ports auf jedem Gerät. Dauert je stummem Gerät rund eine Minute. App offen lassen; Ergebnisse bleiben bei Stop stehen."
        }
    }

    private var portCard: some View {
        Card {
            HStack {
                Text("Offene Ports").font(.headline)
                Spacer()
                Text("\(m.portRows.count)").foregroundColor(.secondary)
            }
            if m.portRows.isEmpty { Text("Noch kein offener Port gefunden.").font(.footnote).foregroundColor(.secondary) }
            LazyVStack(spacing: 0) {
                ForEach(m.portRows) { r in
                    Button { app.toTerminal(ip: m.lastTarget, port: r.port) } label: {
                        HStack {
                            Text(String(r.port)).font(.system(.body, design: .monospaced)).bold()
                            Spacer()
                            Text(r.service).foregroundColor(.portText)
                            Image(systemName: "terminal").foregroundColor(.secondary)
                        }
                        .padding(.vertical, 6)
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    Divider()
                }
            }
        }
    }
}
