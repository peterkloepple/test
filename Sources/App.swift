// ===========================================================================
//  App.swift - PA AV Toolbox iOS v2.1.0
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//  iPhone-Version der Pfeiffer-Audio AV Toolbox.
//  Reiter: NetScanner, Discovery, Monitor, Terminal, Mehr (Ping, Netz-Tools,
//  Handbuch, Lizenz, Info)
// ===========================================================================
import SwiftUI
import UIKit

enum AppInfo {
    static let name = "PA AV Toolbox"
    static let version = "2.1.0"
    static let basedOn = "Windows-Toolbox 3.0.0"
    static let author = "T. Pfeiffer"
    static let copyright = "© 2026 T. Pfeiffer. Alle Rechte vorbehalten."
}

enum AppTab: Hashable {
    case scanner, discovery, monitor, terminal, more
}

enum MorePage: Hashable {
    case ping, tools, design, handbook, eula, info
}

/// Gemeinsamer Zustand: alle Modelle + Reiterwahl (fuer Uebergaben)
final class AppState: ObservableObject {
    @Published var tab: AppTab = .scanner {
        didSet {
            if moving || oldValue == tab { return }
            hist = Array(hist.prefix(hpos + 1).suffix(30)) + [tab]
            hpos = hist.count - 1
        }
    }
    private var hist: [AppTab] = [.scanner]
    private var hpos = 0
    private var moving = false
    @Published var morePath: [MorePage] = []
    let scanner = ScannerModel()
    let discovery = DiscoveryModel()
    let monitor = MonitorModel()
    let term = TermModel()
    let ping = PingModel()
    let tools = ToolsModel()
    let license = License()

    #if targetEnvironment(simulator)
    /// Beispielwerte fuer die Probebilder beim Bau
    init() {
        let d = UserDefaults.standard
        let tabs: [AppTab] = [.scanner, .discovery, .monitor, .terminal, .more]
        tab = tabs[min(4, max(0, d.integer(forKey: "shot_tab")))]
        let pages: [String: MorePage] = ["design": .design, "tools": .tools, "ping": .ping, "info": .info]
        if let p = pages[d.string(forKey: "shot_page") ?? ""] { morePath = [p] }
        func dev(_ ip: String, _ v: String, _ m: String, _ n: String, _ p: [Int], _ i: String) -> Device {
            var x = Device(ip: ip)
            x.setVendor(v); x.model = m; x.name = n; x.ports = p; x.note(i); x.ms = 3; x.found("TCP")
            return x
        }
        let list = [dev("192.168.10.10", "Crestron", "CP3", "CP3-TECHNIK", [22, 41794, 41795], "SSH: Crestron"),
                    dev("192.168.10.20", "Q-SYS", "Core 110f", "core-saal-a", [80, 443, 1710], "Design: Saal_A (Active)"),
                    dev("192.168.10.31", "Shure", "MXA920", "Decke-Saal-A", [80, 443, 2202], "FW 1.6.23"),
                    dev("192.168.10.44", "Epson", "EB-L735U", "Beamer-1", [80, 4352], "Gerät an")]
        scanner.rows = list
        scanner.target = "192.168.10"
        scanner.status = "Fertig - 4 Geräte (212 s)"
        scanner.progress = 1
        discovery.rows = list
        discovery.ranges = "192.168.10"
        discovery.status = "4 bestätigt, 4 gesamt"
        var t1 = MonTarget(address: "192.168.10.20", name: "Core Saal A"), t2 = MonTarget(address: "192.168.10.44", name: "Beamer 1")
        t1.up = true; t1.ms = 3; t1.sent = 90
        t2.up = false; t2.sent = 90; t2.lost = 34; t2.fails = 1; t2.lastFail = "10:31:07"
        monitor.targets = [t1, t2]
        monitor.events = ["28.12. 10:31:07  AUSFALL  Beamer 1 (192.168.10.44)"]
        term.ip = "192.168.10.60"
        term.lines = [TermLine(kind: .info, text: "--- TCP 192.168.10.60:23 verbunden ---"), TermLine(kind: .rx, text: "(c) Extron Electronics, IN1808, V1.05"),
                      TermLine(kind: .tx, text: "> 1!"), TermLine(kind: .rx, text: "In1 All")]
        tools.calc = "192.168.10.37/24"
        tools.calculate()
    }
    #endif

    /// Seite oeffnen; noch einmal auf Mehr geht zurueck zur Uebersicht
    func go(_ t: AppTab) {
        hideKeyboard()
        if t == .more && tab == .more && !morePath.isEmpty { morePath = [] }
        tab = t
    }

    /// Steuerkreuz: hoch / runter = Seiten, links / rechts = Verlauf
    func pad(_ key: String) {
        hideKeyboard()
        let all: [AppTab] = [.scanner, .discovery, .monitor, .terminal, .more]
        let i = all.firstIndex(of: tab) ?? 0
        switch key {
        case "up": tab = all[(i + all.count - 1) % all.count]
        case "down": tab = all[(i + 1) % all.count]
        default:
            let p = hpos + (key == "right" ? 1 : -1)
            if hist.indices.contains(p) {
                moving = true
                hpos = p
                tab = hist[p]
                moving = false
            }
        }
    }

    /// START: Protokoll der offenen Seite ein- oder ausklappen
    func toggleLog() {
        let keys: [AppTab: String] = [.scanner: "log_scan", .discovery: "log_disc", .monitor: "log_mon"]
        guard let k = keys[tab] else { return }
        UserDefaults.standard.set(!UserDefaults.standard.bool(forKey: k), forKey: k)
    }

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
        Theme.apply()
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
        }
    }
}

// ===========================================================================
//  Startbild, danach Lizenz oder Programm
// ===========================================================================
struct StartView: View {
    @EnvironmentObject var license: License
    @State private var splash = true
    @AppStorage("design_rev") private var rev = 0
    @Environment(\.scenePhase) private var phase

    var body: some View {
        ZStack {
            if splash {
                SplashView().transition(.opacity)
            } else if license.ok {
                RootView().id(rev)
            } else {
                LicenseView().id(rev)
            }
        }
        .environment(\.font, .pa(.body))
        .tint(Color.accentBlue)
        .preferredColorScheme(Theme.cur.light ? .light : .dark)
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
    @State private var drop: CGFloat = -120
    var body: some View {
        ZStack {
            Color(hex: Theme.cur.body).ignoresSafeArea()
            VStack(spacing: 0) {
                VStack(alignment: .leading, spacing: 10) {
                    Text("Pfeiffer Audio").font(.pa(.title2)).foregroundColor(.paDim)
                    Text(AppInfo.name).font(.pa(.title, bold: true)).foregroundColor(.accentBlue)
                        .minimumScaleFactor(0.5).lineLimit(1)
                        .offset(y: drop)
                    HStack(spacing: 5) {
                        ForEach(0..<12, id: \.self) { _ in Rectangle().fill(Color.paLine).frame(height: 4) }
                    }
                    Text("Version \(AppInfo.version)").font(.pa(.footnote)).foregroundColor(.paText)
                }
                .padding(20)
                .frame(maxWidth: .infinity, alignment: .leading)
                .frame(height: 230)
                .background(Color.paBg)
                .clipped()
                .padding(16)
                .background(PixelRect(step: 4, big: 8).fill(Color(hex: Theme.cur.bezel)))
                .padding(.horizontal, 20)
                HStack {
                    ZStack {
                        Rectangle().fill(Color(hex: Theme.cur.pad)).frame(width: 84, height: 28)
                        Rectangle().fill(Color(hex: Theme.cur.pad)).frame(width: 28, height: 84)
                    }
                    Spacer()
                    PixelDisc().fill(Color(hex: Theme.cur.btn)).frame(width: 52, height: 52).padding(.top, 30)
                    PixelDisc().fill(Color(hex: Theme.cur.btn)).frame(width: 52, height: 52).padding(.bottom, 30)
                }
                .padding(.horizontal, 44)
                .padding(.top, 60)
            }
            VStack {
                Spacer()
                Text(AppInfo.copyright).font(.pa(.caption)).foregroundColor(Color(hex: Theme.cur.text2)).padding(.bottom, 20)
            }
        }
        .onAppear { withAnimation(.easeOut(duration: 0.7)) { drop = 0 } }
    }
}

struct RootView: View {
    @EnvironmentObject var app: AppState
    @EnvironmentObject var scanner: ScannerModel
    @EnvironmentObject var discovery: DiscoveryModel
    @EnvironmentObject var monitor: MonitorModel
    @State private var keyboard = false

    private var busy: Bool { scanner.running || discovery.running || monitor.running }

    var body: some View {
        VStack(spacing: 0) {
            HStack(spacing: 8) {
                PixelDisc(dots: 5).fill(Color(hex: busy ? 0xFFD23F : 0xFF3B4E)).frame(width: 10, height: 10)
                Text(AppInfo.name.uppercased()).font(.pa(.caption)).foregroundColor(Color(hex: Theme.cur.text))
                Spacer()
                Text(busy ? "läuft" : "bereit").font(.pa(.caption)).foregroundColor(Color(hex: Theme.cur.text2))
            }
            .padding(.horizontal, 18)
            .padding(.vertical, 4)
            TabView(selection: $app.tab) {
                ScannerView().toolbar(.hidden, for: .tabBar).tag(AppTab.scanner)
                DiscoveryView().toolbar(.hidden, for: .tabBar).tag(AppTab.discovery)
                MonitorView().toolbar(.hidden, for: .tabBar).tag(AppTab.monitor)
                TerminalView().toolbar(.hidden, for: .tabBar).tag(AppTab.terminal)
                MoreView().toolbar(.hidden, for: .tabBar).tag(AppTab.more)
            }
            .background(Color.paBg)
            .clipShape(PixelRect(step: 3, big: 6))
            .padding(5)
            .background(PixelRect(step: 3, big: 7).fill(Color(hex: Theme.cur.bezel)))
            .padding(.horizontal, 6)
            if !keyboard { ControlBar() }
        }
        .background(Color(hex: Theme.cur.body).ignoresSafeArea())
        .foregroundColor(.paText)
        .onReceive(NotificationCenter.default.publisher(for: UIResponder.keyboardWillShowNotification)) { _ in keyboard = true }
        .onReceive(NotificationCenter.default.publisher(for: UIResponder.keyboardWillHideNotification)) { _ in keyboard = false }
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
            .foregroundColor(.paText)
            .background(PixelRect(step: 3).fill(Color.paPanel))
            .overlay(PixelRect(step: 3).stroke(Color.paLine, lineWidth: 1))
    }
}

struct FieldLabel: View {
    let text: String
    var body: some View {
        Text(text).font(.pa(.caption)).foregroundColor(.paDim)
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
                            .font(.paMono(.footnote))
                            .foregroundColor(.consoleFg)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .id(i)
                    }
                }
                .padding(8)
            }
            .frame(height: height)
            .background(Color.consoleBg)
            .clipShape(PixelRect(step: 3))
            .onChange(of: lines.count) { n in
                if n > 0 { proxy.scrollTo(n - 1, anchor: .bottom) }
            }
        }
    }
}

