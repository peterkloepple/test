// ===========================================================================
//  Thema.swift - PA AV Toolbox iOS v2.1.0
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//  Designs wie im Windows-Programm: Farben, Pixelschrift, Pixel-Symbole,
//  Tasten. Schrift VT323: Copyright 2011 The VT323 Project Authors,
//  SIL Open Font License 1.1 (VT323_Lizenz_OFL.txt).
// ===========================================================================
import SwiftUI
import UIKit

struct Palette: Identifiable {
    let id: String
    let name: String
    let info: String
    let pixel: Bool
    let light: Bool
    let bg, panel, field, line, fg, dim, acc, on: UInt32
    let ok, warn, bad, textBg, textFg, tx, rx, inf: UInt32
    let body, edge, bezel, text, text2, btn, btnHi, btnFg: UInt32
    let pad, pill, navSel, navOn: UInt32
}

let PALETTES: [Palette] = [
    Palette(id: "gameboy", name: "Gameboy", info: "Dunkles Gehäuse, grüner Bildschirm, Tasten in Magenta", pixel: true, light: false,
            bg: 0x0C170E, panel: 0x13241A, field: 0x1B3322, line: 0x2F5A36, fg: 0xD3E58A, dim: 0x8FAE4A, acc: 0x9BBC0F, on: 0x0F380F,
            ok: 0x9BE04A, warn: 0xF2C14E, bad: 0xFF6B9D, textBg: 0x081009, textFg: 0xC5DC74, tx: 0x8FE3C0, rx: 0xC5F07A, inf: 0xF2D27A,
            body: 0x25272E, edge: 0x17181D, bezel: 0x121318, text: 0xE9EAF0, text2: 0x9498A6, btn: 0xB52A67, btnHi: 0xE2528F, btnFg: 0xFFFFFF,
            pad: 0x0F1014, pill: 0x4A4D59, navSel: 0x9BBC0F, navOn: 0x0F380F),
    Palette(id: "klassik", name: "Gameboy Klassik", info: "Helles Gehäuse, heller Bildschirm wie beim ersten Gerät", pixel: true, light: true,
            bg: 0xC6D292, panel: 0xB7C580, field: 0xD9E2B0, line: 0x7F9150, fg: 0x17250F, dim: 0x43552B, acc: 0x2F5A2F, on: 0xEDF4CF,
            ok: 0x1F5F24, warn: 0x7A4A00, bad: 0x9A1F4F, textBg: 0xBBC985, textFg: 0x17250F, tx: 0x114C66, rx: 0x1F5F24, inf: 0x6A4700,
            body: 0xCDCAC2, edge: 0xA8A59D, bezel: 0x5C5E6E, text: 0x2B2F63, text2: 0x5E6070, btn: 0x9B2257, btnHi: 0xC7477E, btnFg: 0xFFFFFF,
            pad: 0x26272C, pill: 0x8C8A86, navSel: 0x2F5A2F, navOn: 0xEDF4CF),
    Palette(id: "pocket", name: "Pocket Silber", info: "Aluminium und Graustufen, sehr ruhig", pixel: true, light: false,
            bg: 0x141516, panel: 0x1F2123, field: 0x2B2E31, line: 0x4A4E53, fg: 0xEDEFF1, dim: 0xA3A8AE, acc: 0xD5D9DD, on: 0x17181A,
            ok: 0x8BE28B, warn: 0xF0B94A, bad: 0xFF6E6E, textBg: 0x0D0E0F, textFg: 0xDDE0E3, tx: 0xA9CFFF, rx: 0xB9E8B9, inf: 0xEBCB86,
            body: 0x8E939B, edge: 0x6D727A, bezel: 0x1B1C1F, text: 0x101114, text2: 0x2F3238, btn: 0x2A2C31, btnHi: 0x4A4D55, btnFg: 0xFFFFFF,
            pad: 0x1A1B1F, pill: 0x5A5E66, navSel: 0x101114, navOn: 0xF2F4F6),
    Palette(id: "lila", name: "Color Lila", info: "Durchsichtiges Lila mit farbigem Bildschirm", pixel: true, light: false,
            bg: 0x12101F, panel: 0x1C1930, field: 0x2A2546, line: 0x4B4378, fg: 0xF1EEFF, dim: 0xA9A1D6, acc: 0x5CE1E6, on: 0x0B2A2C,
            ok: 0x7CF29A, warn: 0xFFCC4D, bad: 0xFF6FA5, textBg: 0x0B0A15, textFg: 0xDCD6FF, tx: 0x7FC4FF, rx: 0x9CF5B4, inf: 0xFFDC8A,
            body: 0x4B2F86, edge: 0x35205F, bezel: 0x150F26, text: 0xFFFFFF, text2: 0xCBBBF0, btn: 0xE8467C, btnHi: 0xFF7DA6, btnFg: 0xFFFFFF,
            pad: 0x1B1230, pill: 0x6E57A8, navSel: 0xFFCC4D, navOn: 0x2B1B05),
    Palette(id: "dunkel", name: "Dunkel", info: "Die bisherigen Farben: Grau mit Blau, normale Schrift", pixel: false, light: false,
            bg: 0x1C1C1E, panel: 0x2C2C2E, field: 0x3A3A3C, line: 0x48484A, fg: 0xF2F2F7, dim: 0x8E8E93, acc: 0x0A84FF, on: 0xFFFFFF,
            ok: 0x30D158, warn: 0xFF9F0A, bad: 0xFF453A, textBg: 0x10151C, textFg: 0xD7DEEA, tx: 0x7FB8FF, rx: 0x9BE09B, inf: 0xE0C07F,
            body: 0x2A2D35, edge: 0x1A1C21, bezel: 0x101114, text: 0xF2F2F7, text2: 0x9A9FA8, btn: 0x0A84FF, btnHi: 0x409CFF, btnFg: 0xFFFFFF,
            pad: 0x111216, pill: 0x4A4D57, navSel: 0x0A84FF, navOn: 0xFFFFFF),
]

enum Theme {
    static var cur: Palette = PALETTES.first(where: { $0.id == (UserDefaults.standard.string(forKey: "design") ?? "") }) ?? PALETTES[0]
    static var pixel: Bool {
        return cur.pixel && (UserDefaults.standard.object(forKey: "pixel_font") == nil || UserDefaults.standard.bool(forKey: "pixel_font"))
    }

    /// Design setzen; die Oberflaeche baut sich ueber den Zaehler design_rev neu auf
    static func select(_ id: String) {
        UserDefaults.standard.set(id, forKey: "design")
        cur = PALETTES.first(where: { $0.id == id }) ?? PALETTES[0]
        apply()
        rebuild()
    }

    static func rebuild() {
        UserDefaults.standard.set(UserDefaults.standard.integer(forKey: "design_rev") + 1, forKey: "design_rev")
    }

    static func uiFont(_ size: CGFloat) -> UIFont {
        if pixel, let f = UIFont(name: "VT323-Regular", size: size * 1.25) { return f }
        return UIFont.systemFont(ofSize: size, weight: .semibold)
    }

    static func ui(_ v: UInt32) -> UIColor { return UIColor(Color(hex: v)) }

    /// UIKit-Teile, die SwiftUI nicht selbst einfaerbt
    static func apply() {
        let n = UINavigationBarAppearance()
        n.configureWithOpaqueBackground()
        n.backgroundColor = ui(cur.bezel)
        n.shadowColor = ui(cur.btn)
        n.titleTextAttributes = [.foregroundColor: UIColor.white, .font: uiFont(18)]
        n.largeTitleTextAttributes = [.foregroundColor: UIColor.white, .font: uiFont(28)]
        let p = UINavigationBar.appearance()
        p.standardAppearance = n
        p.scrollEdgeAppearance = n
        p.compactAppearance = n
        let s = UISegmentedControl.appearance()
        s.backgroundColor = ui(cur.field)
        s.selectedSegmentTintColor = ui(cur.acc)
        s.setTitleTextAttributes([.foregroundColor: ui(cur.fg), .font: uiFont(13)], for: .normal)
        s.setTitleTextAttributes([.foregroundColor: ui(cur.on), .font: uiFont(13)], for: .selected)
    }
}

extension Color {
    init(hex: UInt32) {
        self.init(red: Double((hex >> 16) & 0xFF) / 255.0,
                  green: Double((hex >> 8) & 0xFF) / 255.0,
                  blue: Double(hex & 0xFF) / 255.0)
    }
    static var paBg: Color { Color(hex: Theme.cur.bg) }
    static var paPanel: Color { Color(hex: Theme.cur.panel) }
    static var paField: Color { Color(hex: Theme.cur.field) }
    static var paLine: Color { Color(hex: Theme.cur.line) }
    static var paText: Color { Color(hex: Theme.cur.fg) }
    static var paDim: Color { Color(hex: Theme.cur.dim) }
    static var paOn: Color { Color(hex: Theme.cur.on) }
    static var portText: Color { Color(hex: Theme.cur.tx) }
    static var accentBlue: Color { Color(hex: Theme.cur.acc) }
    static var okGreen: Color { Color(hex: Theme.cur.ok) }
    static var warnOrange: Color { Color(hex: Theme.cur.warn) }
    static var errRed: Color { Color(hex: Theme.cur.bad) }
    static var consoleBg: Color { Color(hex: Theme.cur.textBg) }
    static var consoleFg: Color { Color(hex: Theme.cur.textFg) }
}

// ===========================================================================
//  Schrift
// ===========================================================================
enum PaText {
    case caption2, caption, footnote, subheadline, body, headline, title3, title2, title

    var px: CGFloat {
        switch self {
        case .caption2: return 14
        case .caption: return 15
        case .footnote: return 17
        case .subheadline: return 18
        case .body: return 20
        case .headline: return 22
        case .title3: return 24
        case .title2: return 28
        case .title: return 46
        }
    }

    var style: Font.TextStyle {
        switch self {
        case .caption2: return .caption2
        case .caption: return .caption
        case .footnote: return .footnote
        case .subheadline: return .subheadline
        case .body: return .body
        case .headline: return .headline
        case .title3: return .title3
        case .title2: return .title2
        case .title: return .largeTitle
        }
    }
}

extension Font {
    static func pa(_ t: PaText, bold: Bool = false) -> Font {
        if Theme.pixel { return .custom("VT323-Regular", size: t.px, relativeTo: t.style) }
        let f = Font.system(t.style)
        return bold ? f.bold() : f
    }

    static func paMono(_ t: PaText) -> Font {
        if Theme.pixel { return .custom("VT323-Regular", size: t.px, relativeTo: t.style) }
        return .system(t.style, design: .monospaced)
    }
}

// ===========================================================================
//  Formen aus Bildpunkten
// ===========================================================================
/// Rechteck mit gestuften Ecken; big = groessere Stufe unten rechts
struct PixelRect: Shape {
    var step: CGFloat = 3
    var big: Int = 0

    func path(in r: CGRect) -> Path {
        var p = Path()
        func corner(_ x: CGFloat, _ y: CGFloat, _ sx: CGFloat, _ sy: CGFloat, _ n: Int, _ up: Bool) -> [CGPoint] {
            // Treppe von der senkrechten zur waagerechten Kante (up) oder zurueck
            var pts: [CGPoint] = []
            for i in 0...n {
                let a = CGFloat(i) * step, b = CGFloat(n - i) * step
                pts.append(CGPoint(x: x + sx * a, y: y + sy * b))
                if i < n { pts.append(CGPoint(x: x + sx * (a + step), y: y + sy * b)) }
            }
            return up ? pts : Array(pts.reversed())
        }
        let limit = Swift.max(1, Int(Swift.min(r.width, r.height) / step / 2) - 1)
        let s = Swift.min(2, limit), b = Swift.min(Swift.max(2, big), limit)
        var pts = corner(r.minX, r.minY, 1, 1, s, true)
        pts += corner(r.maxX, r.minY, -1, 1, s, false)
        pts += corner(r.maxX, r.maxY, -1, -1, b, true)
        pts += corner(r.minX, r.maxY, 1, -1, s, false)
        p.addLines(pts)
        p.closeSubpath()
        return p
    }
}

struct PixelDisc: Shape {
    var dots = 17
    func path(in r: CGRect) -> Path {
        var p = Path()
        let d = Swift.min(r.width, r.height) / CGFloat(dots)
        let rad = Double(dots) / 2
        for i in 0..<dots {
            let dy = Double(i) + 0.5 - rad
            let half = CGFloat((rad * rad - dy * dy).squareRoot().rounded()) * d
            p.addRect(CGRect(x: r.midX - half, y: r.midY + CGFloat(Double(i) - rad) * d, width: half * 2, height: d + 0.4))
        }
        return p
    }
}

let PIXEL_ICONS: [String: [String]] = [
    "tools": ["........##..", ".......##...", ".......##..#", ".......#####", "......#####.", ".....###....", "....###.....", "...###......", "..###.......", ".###........", ".##.........", "............"],
    "discovery": ["...####.....", "..#....#....", ".#......#...", ".#......#...", ".#......#...", ".#......#...", "..#....#....", "...####.#...", ".........#..", "..........#.", "...........#", "............"],
    "netscan": ["....####....", "..##....##..", ".#...##...#.", ".#.#....#.#.", "#..#.##.#..#", "#.#.####.#.#", "#.#.####.#.#", "#..#.##.#..#", ".#.#....#.#.", ".#...##...#.", "..##....##..", "....####...."],
    "terminal": ["############", "#..........#", "#.#........#", "#..#.......#", "#...#......#", "#..#.......#", "#.#..####..#", "#..........#", "#..........#", "############", "............", "............"],
    "ping": ["............", "....#.......", "....#.......", "...###......", "...#.#...#..", "...#.#..###.", "####.#..#.##", ".....#.#....", ".....###....", "......#.....", "......#.....", "............"],
    "monitor": ["............", "..##...##...", ".####.####..", ".#########..", ".#########..", ".#########..", "..#######...", "...#####....", "....###.....", ".....#......", "............", "............"],
    "adapter": ["...#....#...", "...#....#...", "...#....#...", ".##########.", ".##########.", ".##########.", "..########..", "...######...", ".....##.....", ".....##.....", ".....##.....", ".....#####.."],
    "addresses": ["............", "##.########.", "##.########.", "............", "............", "##.########.", "##.########.", "............", "............", "##.########.", "##.########.", "............"],
    "nettools": [".##########.", ".#........#.", ".#.######.#.", ".#.######.#.", ".#........#.", ".#.##..##.#.", ".#........#.", ".#.##..##.#.", ".#........#.", ".#.##..##.#.", ".#........#.", ".##########."],
    "more": ["............", "............", "............", "............", ".##..##..##.", ".##..##..##.", "............", "............", "............", "............", "............", "............"],
]

struct PixelIcon: View {
    let name: String
    let color: Color
    var size: CGFloat = 24
    var body: some View {
        Canvas { ctx, sz in
            let rows = PIXEL_ICONS[name] ?? []
            let d = sz.width / 12
            for (y, row) in rows.enumerated() {
                for (x, c) in row.enumerated() where c == "#" {
                    ctx.fill(Path(CGRect(x: CGFloat(x) * d, y: CGFloat(y) * d, width: d + 0.3, height: d + 0.3)), with: .color(color))
                }
            }
        }
        .frame(width: size, height: size)
    }
}

// ===========================================================================
//  Bedienelemente
// ===========================================================================
struct PxButton: ButtonStyle {
    var main = false
    func makeBody(configuration: Configuration) -> some View { Face(c: configuration, main: main) }

    struct Face: View {
        let c: ButtonStyleConfiguration
        let main: Bool
        @Environment(\.isEnabled) private var enabled

        private var fill: Color {
            if !enabled { return Color.paPanel }
            if c.role == .destructive { return Color(hex: Theme.cur.btn) }
            return main ? Color.accentBlue : Color.paField
        }
        private var fg: Color {
            if !enabled { return Color.paDim.opacity(0.6) }
            if c.role == .destructive { return Color(hex: Theme.cur.btnFg) }
            return main ? Color.paOn : Color.paText
        }

        var body: some View {
            c.label
                .padding(.horizontal, 12)
                .padding(.vertical, 8)
                .foregroundColor(fg)
                .background(PixelRect(step: 2).fill(fill))
                .overlay(PixelRect(step: 2).stroke(enabled ? Color.paLine : Color.clear, lineWidth: 1))
                .offset(y: c.isPressed ? 2 : 0)
        }
    }
}

struct PxField: TextFieldStyle {
    func _body(configuration: TextField<Self._Label>) -> some View {
        configuration
            .padding(.horizontal, 8)
            .padding(.vertical, 7)
            .foregroundColor(.paText)
            .background(PixelRect(step: 2).fill(Color.paField))
            .overlay(PixelRect(step: 2).stroke(Color.paLine, lineWidth: 1))
    }
}

extension View {
    /// Seite mit Bildschirm-Hintergrund und kleiner Titelzeile
    func paScreen() -> some View {
        self.background(Color.paBg).navigationBarTitleDisplayMode(.inline)
    }

    /// Listen und Formulare in den Farben des Designs
    func paList() -> some View {
        self.scrollContentBackground(.hidden).background(Color.paBg).foregroundColor(.paText)
            .navigationBarTitleDisplayMode(.inline)
    }
}

// ===========================================================================
//  Leiste unten: Seiten, Steuerkreuz, SELECT / START, Tasten B und A
// ===========================================================================
struct ControlBar: View {
    @EnvironmentObject var app: AppState
    @EnvironmentObject var scanner: ScannerModel
    @EnvironmentObject var discovery: DiscoveryModel
    @EnvironmentObject var monitor: MonitorModel
    @EnvironmentObject var term: TermModel
    @EnvironmentObject var ping: PingModel
    @Environment(\.verticalSizeClass) private var vertical
    @AppStorage("pad_show") private var padShow = true

    private let tabs: [(tab: AppTab, icon: String, text: String)] = [
        (tab: .scanner, icon: "netscan", text: "Scanner"), (tab: .discovery, icon: "discovery", text: "Discovery"),
        (tab: .monitor, icon: "monitor", text: "Monitor"), (tab: .terminal, icon: "terminal", text: "Terminal"),
        (tab: .more, icon: "more", text: "Mehr"),
    ]

    var body: some View {
        VStack(spacing: 4) {
            HStack(spacing: 4) {
                ForEach(0..<tabs.count, id: \.self) { i in tabButton(i) }
            }
            if padShow && vertical != .compact { pad }
        }
        .padding(.horizontal, 8)
        .padding(.top, 6)
        .padding(.bottom, 4)
    }

    private func tabButton(_ i: Int) -> some View {
        let t = tabs[i]
        let on = app.tab == t.tab
        let col = Color(hex: on ? Theme.cur.navOn : Theme.cur.text)
        return Button { app.go(t.tab) } label: {
            VStack(spacing: 2) {
                PixelIcon(name: t.icon, color: col, size: 24)
                Text(t.text).font(.pa(.caption2)).foregroundColor(col).lineLimit(1).minimumScaleFactor(0.7)
            }
            .frame(maxWidth: .infinity)
            .padding(.vertical, 5)
            .background(PixelRect(step: 2).fill(on ? Color(hex: Theme.cur.navSel) : Color.clear))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(t.text)
    }

    // ---- Was A und B auf dieser Seite tun: Text und Funktion (nil = nicht moeglich)
    private var a: (text: String, act: (() -> Void)?) {
        switch app.tab {
        case .scanner: return (scanner.mode.rawValue + "-Scan", scanner.running ? nil : { scanner.start() })
        case .discovery: return ("Suchen", discovery.running ? nil : { discovery.start() })
        case .monitor: return ("Start", monitor.running || monitor.targets.isEmpty ? nil : { monitor.start() })
        case .terminal: return (term.connected ? "Trennen" : "Verbinden", { term.toggle() })
        case .more:
            if app.morePath.last == .ping { return ("Start", ping.running ? nil : { ping.start() }) }
            if app.morePath.last == .tools { return ("Rechnen", { app.tools.calculate() }) }
            return ("", nil)
        }
    }

    private var b: (text: String, act: (() -> Void)?) {
        switch app.tab {
        case .scanner: return ("Stop", scanner.running ? { scanner.stopScan() } : nil)
        case .discovery: return ("Stop", discovery.running ? { discovery.stopScan() } : nil)
        case .monitor: return ("Stop", monitor.running ? { monitor.halt() } : nil)
        case .terminal: return ("Leeren", { term.clear() })
        case .more:
            if app.morePath.last == .ping && ping.running { return ("Stop", { ping.stopPing() }) }
            return ("Zurück", app.morePath.isEmpty ? nil : { app.morePath.removeLast() })
        }
    }

    private var pad: some View {
        HStack(spacing: 0) {
            cross
            Spacer(minLength: 6)
            VStack(spacing: 6) {
                pill("SELECT", "Design") { app.morePath = [.design]; app.go(.more) }
                pill("START", "Protokoll") { app.toggleLog() }
            }
            Spacer(minLength: 6)
            round("B", b.text, b.act).padding(.top, 14)
            round("A", a.text, a.act).padding(.bottom, 14)
        }
        .frame(height: 92)
    }

    private func arrow(_ key: String, _ symbol: String, _ label: String) -> some View {
        Button { app.pad(key) } label: {
            Image(systemName: symbol).font(.system(size: 11, weight: .black))
                .foregroundColor(Color(hex: Theme.cur.text2))
                .frame(width: 29, height: 29)
                .background(Color(hex: Theme.cur.pad))
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(label)
    }

    private var cross: some View {
        VStack(spacing: 0) {
            arrow("up", "arrowtriangle.up.fill", "Vorige Seite")
            HStack(spacing: 0) {
                arrow("left", "arrowtriangle.left.fill", "Zuletzt offene Seite")
                Rectangle().fill(Color(hex: Theme.cur.pad)).frame(width: 29, height: 29)
                arrow("right", "arrowtriangle.right.fill", "Verlauf vor")
            }
            arrow("down", "arrowtriangle.down.fill", "Nächste Seite")
        }
    }

    private func pill(_ t: String, _ sub: String, _ go: @escaping () -> Void) -> some View {
        Button(action: go) {
            VStack(spacing: 1) {
                PixelRect(step: 2).fill(Color(hex: Theme.cur.pill)).frame(width: 60, height: 12)
                Text(t + "  " + sub).font(.pa(.caption2)).foregroundColor(Color(hex: Theme.cur.text2)).lineLimit(1).minimumScaleFactor(0.7)
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    private func round(_ t: String, _ label: String, _ go: (() -> Void)?) -> some View {
        let on = go != nil
        return Button { hideKeyboard(); go?() } label: {
            VStack(spacing: 2) {
                ZStack {
                    PixelDisc(dots: 19).fill(Color(hex: Theme.cur.edge)).frame(width: 54, height: 54)
                    PixelDisc(dots: 17).fill(Color(hex: on ? Theme.cur.btn : Theme.cur.pill)).frame(width: 48, height: 48)
                    Text(t).font(.pa(.title2, bold: true)).foregroundColor(Color(hex: on ? Theme.cur.btnFg : Theme.cur.text2))
                }
                Text(label.isEmpty ? " " : label).font(.pa(.caption2)).foregroundColor(Color(hex: on ? Theme.cur.text : Theme.cur.text2))
                    .lineLimit(1).minimumScaleFactor(0.6)
            }
            .frame(width: 68)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(!on)
        .accessibilityLabel(label.isEmpty ? t : label)
    }
}

// ===========================================================================
//  Design waehlen
// ===========================================================================
struct DesignView: View {
    @AppStorage("pad_show") private var padShow = true
    @State private var pixel = UserDefaults.standard.object(forKey: "pixel_font") == nil || UserDefaults.standard.bool(forKey: "pixel_font")

    var body: some View {
        ScrollView {
            VStack(spacing: 12) {
                LazyVGrid(columns: [GridItem(.adaptive(minimum: 140), spacing: 12)], spacing: 12) {
                    ForEach(PALETTES) { p in
                        Button { Theme.select(p.id) } label: { DesignCard(p: p, on: p.id == Theme.cur.id) }
                            .buttonStyle(.plain)
                    }
                }
                Card {
                    Text(Theme.cur.info).font(.pa(.footnote)).foregroundColor(.paDim)
                    Toggle("Pixelschrift", isOn: $pixel).font(.pa(.subheadline))
                    Toggle("Steuerkreuz und Tasten unten", isOn: $padShow).font(.pa(.subheadline))
                }
            }
            .padding(16)
        }
        .onChange(of: pixel) { v in
            UserDefaults.standard.set(v, forKey: "pixel_font")
            Theme.apply()
            Theme.rebuild()
        }
        .paScreen()
        .navigationTitle("Design")
    }
}

struct DesignCard: View {
    let p: Palette
    let on: Bool
    var body: some View {
        VStack(spacing: 8) {
            ZStack(alignment: .topLeading) {
                PixelRect(step: 2, big: 5).fill(Color(hex: p.bezel))
                VStack(alignment: .leading, spacing: 5) {
                    Rectangle().fill(Color(hex: p.acc)).frame(width: 40, height: 7)
                    ForEach(0..<4, id: \.self) { i in
                        Rectangle().fill(Color(hex: i == 0 ? p.ok : p.fg)).frame(width: CGFloat(28 + i * 9), height: 4)
                    }
                }
                .padding(8)
                .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
                .background(Color(hex: p.bg))
                .padding(10)
            }
            .frame(height: 92)
            HStack {
                ZStack {
                    Rectangle().fill(Color(hex: p.pad)).frame(width: 30, height: 10)
                    Rectangle().fill(Color(hex: p.pad)).frame(width: 10, height: 30)
                }
                Spacer()
                PixelDisc(dots: 9).fill(Color(hex: p.btn)).frame(width: 20, height: 20).padding(.top, 10)
                PixelDisc(dots: 9).fill(Color(hex: p.btn)).frame(width: 20, height: 20).padding(.bottom, 10)
            }
            Text(p.name).font(.pa(.subheadline, bold: true)).foregroundColor(Color(hex: p.text)).lineLimit(1).minimumScaleFactor(0.7)
        }
        .padding(12)
        .background(PixelRect(step: 3, big: 6).fill(Color(hex: p.body)))
        .overlay(PixelRect(step: 3, big: 6).stroke(on ? Color.accentBlue : Color.paLine, lineWidth: on ? 3 : 1))
        .accessibilityLabel(p.name + (on ? ", gewählt" : ""))
    }
}
