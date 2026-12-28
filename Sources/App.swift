// ===========================================================================
//  App.swift - PA AV Toolbox iOS v2.0.0
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//  iPhone-Version der Pfeiffer-Audio AV Toolbox.
//  Reiter: NetScanner, Discovery, Monitor, Terminal, Mehr (Ping, Netz-Tools,
//  Handbuch, Lizenz, Info)
// ===========================================================================
import SwiftUI
import UIKit

enum AppInfo {
    static let name = "PA AV Toolbox"
    static let version = "2.0.0"
    static let basedOn = "Windows-Toolbox 2.8.1"
    static let author = "T. Pfeiffer"
    static let copyright = "© 2026 T. Pfeiffer. Alle Rechte vorbehalten."
}

extension Color {
    init(hex: UInt32) {
        self.init(red: Double((hex >> 16) & 0xFF) / 255.0,
                  green: Double((hex >> 8) & 0xFF) / 255.0,
                  blue: Double(hex & 0xFF) / 255.0)
    }
    static let house = Color(hex: 0x3C4860)
    static let portText = Color(hex: 0x9CC2FF)
    static let accentBlue = Color(hex: 0x0A84FF)
    static let okGreen = Color(hex: 0x30D158)
    static let warnOrange = Color(hex: 0xFF9F0A)
    static let errRed = Color(hex: 0xFF453A)
    static let consoleBg = Color(hex: 0x10151C)
    static let consoleFg = Color(hex: 0xD7DEEA)
}

enum AppTab: Hashable {
    case scanner, discovery, monitor, terminal, more
}

enum MorePage: Hashable {
    case ping, tools, handbook, eula, info
}

/// Gemeinsamer Zustand: alle Modelle + Reiterwahl (fuer Uebergaben)
final class AppState: ObservableObject {
    @Published var tab: AppTab = .scanner
    @Published var morePath: [MorePage] = []
    let scanner = ScannerModel()
    let discovery = DiscoveryModel()
    let monitor = MonitorModel()
    let term = TermModel()
    let ping = PingModel()
    let tools = ToolsModel()
    let license = License()

    func toTerminal(ip: String, port: Int? = nil) {
        if !term.connected {
            term.ip = ip
            if let p = port { term.port = String(p); term.proto = "TCP" }
        }
        tab = .terminal
    }

    func toPing(ip: String) {
        ping.restart(ip)
        morePath = [.ping]
        tab = .more
    }

    func toMonitor(_ list: [Device]) {
        for d in list {
            let l = Labels.shared.get(d.ip)
            monitor.add(d.ip, name: l.isEmpty ? d.title : l)
        }
        tab = .monitor
    }

    func toPortScan(ip: String) {
        if scanner.running { return }
        scanner.target = ip
        scanner.mode = .port
        tab = .scanner
    }

    func toSNMP(ip: String) {
        tools.snmpIP = ip
        tools.readSNMP()
        morePath = [.tools]
        tab = .more
    }
}

@main
struct PAAVToolboxApp: App {
    @StateObject private var app = AppState()

    init() {
        print("\(AppInfo.name) iOS v\(AppInfo.version) INIT - Autor: \(AppInfo.author)")
    }

    var body: some Scene {
        WindowGroup {
            StartView()
                .environmentObject(app)
                .environmentObject(app.scanner)
                .environmentObject(app.discovery)
                .environmentObject(app.monitor)
                .environmentObject(app.term)
                .environmentObject(app.ping)
                .environmentObject(app.tools)
                .environmentObject(app.license)
                .environmentObject(LocalNet.shared)
                .tint(Color.accentBlue)
                .preferredColorScheme(.dark)
        }
    }
}

// ===========================================================================
//  Startbild, danach Lizenz oder Programm
// ===========================================================================
struct StartView: View {
    @EnvironmentObject var license: License
    @State private var splash = true
    @Environment(\.scenePhase) private var phase

    var body: some View {
        ZStack {
            if splash {
                SplashView().transition(.opacity)
            } else if license.ok {
                RootView()
            } else {
                LicenseView()
            }
        }
        .onAppear {
            DispatchQueue.main.asyncAfter(deadline: .now() + 1.8) {
                withAnimation(.easeOut(duration: 0.35)) { splash = false }
                if license.ok { LocalNet.shared.trigger() }
            }
        }
        .onChange(of: phase) { p in
            if p == .active && !splash && license.ok { LocalNet.shared.recheck() }
        }
    }
}

struct SplashView: View {
    var body: some View {
        ZStack {
            Color(hex: 0x10151C).ignoresSafeArea()
            VStack(spacing: 14) {
                Text("Pfeiffer Audio").font(.title3).foregroundColor(Color(hex: 0xB9C4D6))
                Text(AppInfo.name).font(.system(size: 40, weight: .bold)).foregroundColor(.white)
                    .minimumScaleFactor(0.6).lineLimit(1)
                Rectangle().fill(Color.accentBlue).frame(width: 90, height: 4)
                Text("Version \(AppInfo.version)").font(.footnote).foregroundColor(Color(hex: 0xB9C4D6))
            }
            .padding(.horizontal, 24)
            VStack {
                Spacer()
                Text(AppInfo.copyright).font(.caption).foregroundColor(Color(hex: 0x8A96AA)).padding(.bottom, 20)
            }
        }
    }
}

struct RootView: View {
    @EnvironmentObject var app: AppState

    var body: some View {
        TabView(selection: $app.tab) {
            ScannerView()
                .tabItem { Label("NetScanner", systemImage: "dot.radiowaves.left.and.right") }
                .tag(AppTab.scanner)
            DiscoveryView()
                .tabItem { Label("Discovery", systemImage: "magnifyingglass") }
                .tag(AppTab.discovery)
            MonitorView()
                .tabItem { Label("Monitor", systemImage: "heart.text.square") }
                .tag(AppTab.monitor)
            TerminalView()
                .tabItem { Label("Terminal", systemImage: "terminal") }
                .tag(AppTab.terminal)
            MoreView()
                .tabItem { Label("Mehr", systemImage: "ellipsis.circle") }
                .tag(AppTab.more)
        }
    }
}

// ===========================================================================
//  Gemeinsame Bausteine
// ===========================================================================
struct Card<Content: View>: View {
    let content: Content
    init(@ViewBuilder _ content: () -> Content) { self.content = content() }
    var body: some View {
        VStack(alignment: .leading, spacing: 10) { content }
            .padding(12)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Color(.secondarySystemGroupedBackground))
            .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
    }
}

struct FieldLabel: View {
    let text: String
    var body: some View {
        Text(text).font(.caption).foregroundColor(.secondary)
    }
}

struct LogBox: View {
    let lines: [String]
    var height: CGFloat = 130
    var body: some View {
        ScrollViewReader { proxy in
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 2) {
                    ForEach(Array(lines.enumerated()), id: \.offset) { i, l in
                        Text(l)
                            .font(.system(size: 11, design: .monospaced))
                            .foregroundColor(.consoleFg)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .id(i)
                    }
                }
                .padding(8)
            }
            .frame(height: height)
            .background(Color.consoleBg)
            .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
            .onChange(of: lines.count) { n in
                if n > 0 { proxy.scrollTo(n - 1, anchor: .bottom) }
            }
        }
    }
}

