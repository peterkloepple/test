// ===========================================================================
//  PrinterPrint.swift - Studio Control iOS v1.5.0 - Druck-Einstellungen
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Nutzung nur mit Lizenz (EULA T. Pfeiffer).
//
//  Gleiche Funktion wie die Seite "Druck-Einstellungen" der Studio Control App
//  (Windows v1.19.0):
//    - IPP Get-Printer-Attributes (all): Papierfach, -groesse, -sorte,
//      beidseitig, Farbe, Qualitaet, Ausrichtung, Skalierung, Aufloesung,
//      Ausgabefach, Kopien, druckbare Dateiformate
//    - Datei / Foto / Scan drucken mit diesen Einstellungen (Print-Job mit
//      Job-Attributen, Papierfach/-sorte als media-col), Testseite (PDF)
//    - Druck- und Geraete-Einstellungen im Geraet aus der Web Config (Admin)
// ===========================================================================
import Foundation
import SwiftUI
import UIKit
import PhotosUI
import UniformTypeIdentifiers

// ---------------------------------------------------------------------------
// Daten
// ---------------------------------------------------------------------------
struct PrintCaps: Codable {
    var model: String = ""
    var formats: [String] = []
    var media: [String] = []
    var source: [String] = []
    var type: [String] = []
    var sides: [String] = []
    var color: [String] = []
    var quality: [Int] = []
    var orient: [Int] = []
    var scaling: [String] = []
    var bin: [String] = []
    var res: [String] = []          // "720x720"
    var copiesMax: Int = 1
    var defaults: [String: String] = [:]
    var via: String = ""
}

struct PrintOptions: Codable, Equatable {
    var media: String = ""
    var source: String = ""
    var type: String = ""
    var sides: String = ""
    var color: String = ""
    var quality: String = ""
    var orient: String = ""
    var scaling: String = ""
    var res: String = ""
    var bin: String = ""
    var copies: Int = 1
}

enum PrintText {
    static let sides: [String: String] = ["one-sided": "einseitig", "two-sided-long-edge": "beidseitig (lange Kante)",
                                          "two-sided-short-edge": "beidseitig (kurze Kante)"]
    static let color: [String: String] = ["color": "Farbe", "monochrome": "Schwarzweiß", "auto": "Automatisch",
                                          "process-monochrome": "Schwarzweiß (aus Farbe)", "bi-level": "Schwarzweiß 1 Bit"]
    static let quality: [Int: String] = [3: "Entwurf", 4: "Normal", 5: "Hoch"]
    static let orient: [Int: String] = [3: "Hochformat", 4: "Querformat", 5: "Querformat gedreht", 6: "Hochformat gedreht",
                                        7: "Automatisch"]
    static let scaling: [String: String] = ["auto": "Automatisch", "auto-fit": "Automatisch einpassen", "fill": "Seite füllen",
                                            "fit": "Einpassen", "none": "Originalgröße"]
    static let source: [String: String] = ["auto": "Automatisch", "main": "Papierkassette (Fach 1)", "alternate": "Papierkassette 2",
                                           "tray-1": "Fach 1", "tray-2": "Fach 2", "by-pass-tray": "Einzelblatteinzug",
                                           "rear": "Hinterer Einzug", "manual": "Manuelle Zufuhr", "disc": "CD/DVD"]
    static let type: [String: String] = ["stationery": "Normalpapier", "stationery-letterhead": "Briefpapier",
                                         "stationery-heavyweight": "Dickes Papier", "stationery-lightweight": "Dünnes Papier",
                                         "photographic": "Fotopapier", "photographic-glossy": "Fotopapier glänzend",
                                         "photographic-high-gloss": "Fotopapier hochglänzend",
                                         "photographic-semi-gloss": "Fotopapier seidenmatt", "photographic-matte": "Fotopapier matt",
                                         "envelope": "Umschlag", "labels": "Etiketten", "cardstock": "Karton", "auto": "Automatisch"]
    static let words = ["print", "druck", "paper", "papier", "media", "tray", "source", "fach", "power", "energ",
                        "sleep", "ruhe", "sound", "ton", "panel", "bedienfeld", "display", "date", "datum", "time",
                        "zeit", "quiet", "leise", "eco", "language", "sprache", "airprint", "ipp", "pdl", "setting",
                        "einstell"]

    /// iso_a4_210x297mm -> "A4  210 x 297 mm"
    static func media(_ k: String) -> String {
        guard let r = k.range(of: "^[a-z]+_(.+?)_([0-9.]+)x([0-9.]+)(mm|in)$", options: .regularExpression) else { return k }
        let s = String(k[r])
        let parts = s.split(separator: "_").map(String.init)
        guard parts.count >= 3 else { return k }
        let name = parts[1...(parts.count - 2)].joined(separator: "_")
        guard let d = dims(k) else { return k }
        let nice: [String: String] = ["a4": "A4", "a5": "A5", "a6": "A6", "a3": "A3", "b5": "B5", "letter": "Letter",
                                      "legal": "Legal", "index-4x6": "Foto 10 x 15", "5x7": "Foto 13 x 18", "dl": "Umschlag DL",
                                      "c6": "Umschlag C6", "c5": "Umschlag C5", "hagaki": "Postkarte"]
        return String(format: "%@  %.0f x %.0f mm", nice[name] ?? name.uppercased(), Double(d.0) / 100, Double(d.1) / 100)
    }

    /// Masse in 1/100 mm
    static func dims(_ k: String) -> (Int, Int)? {
        guard let last = k.split(separator: "_").last else { return nil }
        var t = String(last)
        let inch = t.hasSuffix("in")
        guard inch || t.hasSuffix("mm") else { return nil }
        t.removeLast(2)
        let xy = t.split(separator: "x").compactMap { Double($0) }
        guard xy.count == 2 else { return nil }
        let f = inch ? 2540.0 : 100.0
        return (Int((xy[0] * f).rounded()), Int((xy[1] * f).rounded()))
    }

    static func res(_ r: String) -> String {
        let p = r.split(separator: "x")
        guard p.count == 2 else { return r }
        return p[0] == p[1] ? "\(p[0]) dpi" : "\(p[0]) x \(p[1]) dpi"
    }
}

// ---------------------------------------------------------------------------
// Modell
// ---------------------------------------------------------------------------
@MainActor
final class PrinterPrintModel: ObservableObject {
    unowned let owner: PrinterModel
    @Published var caps: PrintCaps?
    @Published var opts: PrintOptions
    @Published var message = ""
    @Published var busy = false
    let web: WebCfgPagesModel

    init(owner: PrinterModel) {
        self.owner = owner
        caps = SecureStore.loadCodable(PrintCaps.self, "printer.printcaps")
        opts = SecureStore.loadCodable(PrintOptions.self, "printer.print") ?? PrintOptions()
        web = WebCfgPagesModel(owner: owner, words: PrintText.words, what: "Druck")
        if DeviceModel.demoMode { loadDemo() }
    }

    func save() { SecureStore.saveCodable(opts, "printer.print") }

    static func caps(from a: PrinterIPPAttrs) -> PrintCaps {
        func L(_ n: String) -> [String] { (a[n] ?? []).map { $0.text.trimmed }.filter { !$0.isEmpty } }
        func I(_ n: String) -> [Int] { (a[n] ?? []).compactMap { $0.intValue } }
        var c = PrintCaps()
        c.model = L("printer-make-and-model").first ?? ""
        c.formats = L("document-format-supported").filter { $0 != "application/octet-stream" }
        c.media = L("media-supported")
        c.source = L("media-source-supported")
        c.type = L("media-type-supported")
        c.sides = L("sides-supported")
        c.color = L("print-color-mode-supported")
        c.quality = I("print-quality-supported")
        c.orient = I("orientation-requested-supported")
        c.scaling = L("print-scaling-supported")
        c.bin = L("output-bin-supported")
        c.res = L("printer-resolution-supported").filter { $0.contains("x") }
        if let r = L("copies-supported").first, let hi = Int(r.split(separator: "-").last ?? "1") { c.copiesMax = max(1, hi) }
        for (k, n) in [("media", "media"), ("sides", "sides"), ("color", "print-color-mode"), ("quality", "print-quality"),
                       ("orient", "orientation-requested"), ("scaling", "print-scaling"), ("res", "printer-resolution"),
                       ("bin", "output-bin")] {
            if let v = L(n + "-default").first { c.defaults[k] = v }
        }
        return c
    }

    func loadCaps(then: (() -> Void)? = nil) {
        if DeviceModel.demoMode { message = "Fähigkeiten geladen (Demo)."; then?(); return }
        message = "Lese Druck-Fähigkeiten ..."
        let c = owner.currentClient()
        Task {
            let r = await c.ippAuto("Get-Printer-Attributes", timeout: max(8, Double(owner.settings.timeout) + 5), allAttrs: true)
            guard r.ok, let a = r.printerAttrs else {
                message = "Nicht lesbar: \(r.msg)"
                owner.addLog("Druck-Fähigkeiten: \(r.msg)", error: true)
                return
            }
            var cp = PrinterPrintModel.caps(from: a)
            cp.via = r.via ?? ""
            caps = cp
            SecureStore.saveCodable(cp, "printer.printcaps")
            message = "Fähigkeiten geladen (\(cp.via))."
            owner.addLog("Druck-Fähigkeiten geladen")
            then?()
        }
    }

    func defaults() {
        opts = PrintOptions()
        save()
        message = "Alles auf „Vorgabe des Druckers“."
    }

    /// Job-Attribute (Gruppe 0x02), wie ep_print_job_attrs
    func jobAttrs() -> Data {
        guard let c = caps else { return Data() }
        var b = Data([0x02])
        func kw(_ name: String, _ v: String) { b.append(PrinterProto.ippAttr(0x44, name, v)) }
        func int(_ tag: UInt8, _ name: String, _ v: Int) { b.append(PrinterProto.ippAttr(tag, name, PrinterProto.be32(v))) }
        let n = max(1, min(c.copiesMax, opts.copies))
        if n > 1 { int(0x21, "copies", n) }
        if c.sides.contains(opts.sides) { kw("sides", opts.sides) }
        if c.color.contains(opts.color) { kw("print-color-mode", opts.color) }
        if c.scaling.contains(opts.scaling) { kw("print-scaling", opts.scaling) }
        if c.bin.contains(opts.bin) { kw("output-bin", opts.bin) }
        if let q = Int(opts.quality), c.quality.contains(q) { int(0x23, "print-quality", q) }
        if let o = Int(opts.orient), c.orient.contains(o) { int(0x23, "orientation-requested", o) }
        if c.res.contains(opts.res) {
            let p = opts.res.split(separator: "x").compactMap { Int($0) }
            if p.count == 2 {
                var v = PrinterProto.be32(p[0]); v.append(PrinterProto.be32(p[1])); v.append(3)
                b.append(PrinterProto.ippAttr(0x32, "printer-resolution", v))
            }
        }
        let src = c.source.contains(opts.source) ? opts.source : ""
        let typ = c.type.contains(opts.type) ? opts.type : ""
        let media = c.media.contains(opts.media) ? opts.media : ""
        if !src.isEmpty || !typ.isEmpty {
            b.append(PrinterProto.ippAttr(0x34, "media-col", Data()))
            if !media.isEmpty, let d = PrintText.dims(media) {
                b.append(PrinterProto.ippAttr(0x4A, "", "media-size"))
                b.append(PrinterProto.ippAttr(0x34, "", Data()))
                b.append(PrinterProto.ippAttr(0x4A, "", "x-dimension")); int(0x21, "", d.0)
                b.append(PrinterProto.ippAttr(0x4A, "", "y-dimension")); int(0x21, "", d.1)
                b.append(PrinterProto.ippAttr(0x37, "", Data()))
            }
            if !src.isEmpty { b.append(PrinterProto.ippAttr(0x4A, "", "media-source")); kw("", src) }
            if !typ.isEmpty { b.append(PrinterProto.ippAttr(0x4A, "", "media-type")); kw("", typ) }
            b.append(PrinterProto.ippAttr(0x37, "", Data()))
        } else if !media.isEmpty {
            kw("media", media)
        }
        return b
    }

    func send(_ data: Data, format: String, name: String) {
        guard !busy else { return }
        guard let c = caps else { loadCaps { [weak self] in self?.send(data, format: format, name: name) }; return }
        guard c.formats.contains(format) else {
            message = "Dieses Format kann der Drucker nicht direkt drucken (\(format))."
            return
        }
        save()
        busy = true
        message = "Sende „\(name)“ (\(data.count / 1024) kB) ..."
        if DeviceModel.demoMode { busy = false; message = "Gedruckt - Auftrag 42 angenommen (Demo)."; return }
        let cl = owner.currentClient()
        let extra = jobAttrs()
        Task {
            defer { busy = false }
            let r = await cl.ippAuto("Print-Job", extra: extra, document: data, timeout: max(20, Double(owner.settings.timeout) * 5),
                                     docFormat: format, jobName: String(name.prefix(60)))
            let jid = r.jobs.first?["job-id"]?.first?.intValue
            message = r.ok ? "Gedruckt - Auftrag \(jid.map(String.init) ?? "") angenommen." : "Nicht gedruckt: \(r.msg)"
            owner.addLog("Drucken „\(name)“: \(r.msg)", error: !r.ok)
        }
    }

    func testPage() {
        guard let c = caps else { loadCaps { [weak self] in self?.testPage() }; return }
        guard c.formats.contains("application/pdf") else {
            message = "Testseite braucht PDF-Druck - der Drucker meldet kein PDF."
            return
        }
        let df = DateFormatter()
        df.dateFormat = "dd.MM.yyyy HH:mm:ss"
        var lines = ["Drucker: \(c.model.isEmpty ? "-" : c.model) (\(owner.host))", "Zeit: \(df.string(from: Date()))"]
        lines.append("Papierfach: \(opts.source.isEmpty ? "Vorgabe" : (PrintText.source[opts.source] ?? opts.source))")
        lines.append("Papier: \(opts.media.isEmpty ? "Vorgabe" : PrintText.media(opts.media))")
        lines.append("Sorte: \(opts.type.isEmpty ? "Vorgabe" : (PrintText.type[opts.type] ?? opts.type))")
        lines.append("Beidseitig: \(opts.sides.isEmpty ? "Vorgabe" : (PrintText.sides[opts.sides] ?? opts.sides))")
        lines.append("Farbe: \(opts.color.isEmpty ? "Vorgabe" : (PrintText.color[opts.color] ?? opts.color))")
        lines.append("Qualität: \(Int(opts.quality).flatMap { PrintText.quality[$0] } ?? "Vorgabe")")
        let r = UIGraphicsPDFRenderer(bounds: CGRect(x: 0, y: 0, width: 595, height: 842))
        let pdf = r.pdfData { ctx in
            ctx.beginPage()
            let t = UIFont.boldSystemFont(ofSize: 22), f = UIFont.systemFont(ofSize: 12)
            ("Studio Control iOS - Testseite" as NSString).draw(at: CGPoint(x: 60, y: 50), withAttributes: [.font: t])
            var y: CGFloat = 92
            for l in lines {
                (l as NSString).draw(at: CGPoint(x: 60, y: y), withAttributes: [.font: f])
                y += 20
            }
            UIColor(red: 0.04, green: 0.52, blue: 1, alpha: 1).setFill()
            UIRectFill(CGRect(x: 60, y: y + 10, width: 475, height: 6))
            for (k, col) in [UIColor.cyan, UIColor.magenta, UIColor.yellow, UIColor.black].enumerated() {
                col.setFill()
                UIRectFill(CGRect(x: 60 + CGFloat(k) * 125, y: y + 30, width: 100, height: 100))
            }
            ("(c) 2026 T. Pfeiffer" as NSString).draw(at: CGPoint(x: 60, y: y + 150), withAttributes: [.font: f])
        }
        send(pdf, format: "application/pdf", name: "Testseite Studio Control")
    }

    func printFile(_ url: URL) {
        let ok = url.startAccessingSecurityScopedResource()
        defer { if ok { url.stopAccessingSecurityScopedResource() } }
        guard let d = try? Data(contentsOf: url) else { message = "Datei nicht lesbar."; return }
        let ext = url.pathExtension.lowercased()
        let fmt = ["pdf": "application/pdf", "jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
                   "pwg": "image/pwg-raster", "urf": "image/urf", "txt": "text/plain"][ext] ?? ""
        if fmt == "image/png", let c = caps, !c.formats.contains("image/png"),
           let img = UIImage(data: d), let j = img.jpegData(compressionQuality: 0.92) {
            send(j, format: "image/jpeg", name: url.lastPathComponent)
            return
        }
        send(d, format: fmt, name: url.lastPathComponent)
    }

    func printImage(_ data: Data, name: String) {
        guard let img = UIImage(data: data), let j = img.jpegData(compressionQuality: 0.92) else {
            message = "Bild nicht lesbar."; return
        }
        send(j, format: "image/jpeg", name: name)
    }

    func loadDemo() {
        var c = PrintCaps()
        c.model = "EPSON WF-7830 Series"
        c.formats = ["image/jpeg", "application/pdf", "image/pwg-raster", "image/urf"]
        c.media = ["iso_a4_210x297mm", "iso_a5_148x210mm", "iso_a6_105x148mm", "na_letter_8.5x11in", "na_legal_8.5x14in",
                   "na_index-4x6_4x6in", "na_5x7_5x7in", "iso_dl_110x220mm", "iso_a3_297x420mm"]
        c.source = ["auto", "main", "alternate", "by-pass-tray"]
        c.type = ["stationery", "photographic-glossy", "photographic-matte", "photographic-semi-gloss", "envelope"]
        c.sides = ["one-sided", "two-sided-long-edge", "two-sided-short-edge"]
        c.color = ["auto", "color", "monochrome"]
        c.quality = [3, 4, 5]
        c.orient = [3, 4, 5, 6]
        c.scaling = ["auto", "auto-fit", "fill", "fit", "none"]
        c.res = ["360x360", "720x720", "4800x1200"]
        c.copiesMax = 99
        c.defaults = ["media": "iso_a4_210x297mm", "sides": "one-sided", "color": "color", "quality": "4"]
        c.via = "ipp://192.168.1.154:631/ipp/print"
        caps = c
        opts = PrintOptions()
        opts.sides = "two-sided-long-edge"
        opts.quality = "5"
        message = "Fähigkeiten geladen (ipp://192.168.1.154:631/ipp/print)."
        web.loadDemo()
    }
}

// Web Config: Seiten eines Bereichs (z.B. Druck) finden, anzeigen, uebernehmen
@MainActor
final class WebCfgPagesModel: ObservableObject {
    unowned let owner: PrinterModel
    let words: [String]
    let what: String
    @Published var message = ""
    @Published var pages: [(String, String)] = []
    @Published var selected = 0
    @Published var rows: [WCRow] = []
    @Published var busy = false
    private var http: HTTPClient?
    private var loginPage = ""
    private var url = ""
    private var form: WCForm?

    init(owner: PrinterModel, words: [String], what: String) {
        self.owner = owner
        self.words = words
        self.what = what
    }

    private var timeout: TimeInterval { TimeInterval(max(1, owner.settings.timeout) + 3) }

    private var base: String {
        if !loginPage.isEmpty, let u = URL(string: loginPage), let h = u.host, let s = u.scheme {
            return "\(s)://\(h)" + (u.port.map { ":\($0)" } ?? "")
        }
        return "\(PrinterProto.scheme(owner.settings.webScheme))://\(owner.host)"
    }

    func search() {
        if DeviceModel.demoMode { selected = 0; message = "\(pages.count) \(what)-Seiten gefunden (Demo)."; return }
        guard !busy else { return }
        busy = true
        message = "Admin-Anmeldung ..."
        let s = owner.settings
        let host = owner.host
        Task {
            defer { busy = false }
            let h = HTTPClient()
            h.noProxy = true
            var res = await WebCfg.login(h, base: "\(PrinterProto.scheme(s.webScheme))://\(host)", password: s.adminPassword,
                                         user: s.adminUser, timeout: timeout)
            if !res.0 && PrinterProto.scheme(s.webScheme) == "http" {
                let r2 = await WebCfg.login(h, base: "https://\(host)", password: s.adminPassword, user: s.adminUser,
                                            timeout: timeout)
                if r2.0 { res = r2 }
            }
            guard res.0 else { message = res.1; return }
            http = h
            loginPage = res.2
            message = "Angemeldet - durchsuche die Web Config nach \(what)-Seiten ..."
            let (p, n) = await WebCfg.findScanPages(h, base: base, start: res.2.isEmpty ? nil : res.2, timeout: timeout,
                                                    words: words)
            pages = p
            selected = 0
            if p.isEmpty {
                rows = []
                message = "Keine \(what)-Seite mit Formular gefunden (\(n) Seiten geprüft)."
            } else {
                message = "\(p.count) \(what)-Seiten gefunden (\(n) Seiten geprüft)."
                load()
            }
        }
    }

    func load() {
        if DeviceModel.demoMode { demoRows(); return }
        guard let h = http, selected >= 0, selected < pages.count else { message = "Erst „\(what)-Seiten suchen“."; return }
        let u = pages[selected].0
        busy = true
        message = "Lade Seite ..."
        Task {
            defer { busy = false }
            do {
                let (html, real, _) = try await WebCfg.get(h, u, timeout: timeout + 2)
                guard let f = WebCfg.editForms(html).max(by: { $0.fields.count < $1.fields.count }) else {
                    rows = []; form = nil; message = "Seite hat kein änderbares Formular."; return
                }
                url = real
                form = f
                rows = PrinterScanModel.rows(f)
                message = "\(rows.count) Einstellungen auf \(pages[selected].1)"
            } catch {
                message = "Nicht ladbar: \(DeviceModel.describe(error))"
            }
        }
    }

    func apply() {
        if DeviceModel.demoMode { message = "Übernommen (Demo)."; return }
        guard let h = http, let form = form else { message = "Erst eine Seite laden."; return }
        var pairs: [(String, String)] = []
        let byName = Dictionary(rows.map { ($0.kind == "checkbox" ? "\($0.name)\u{1}\($0.boxValue)" : $0.name, $0) },
                                uniquingKeysWith: { a, _ in a })
        for f in form.fields where !f.name.isEmpty && !f.disabled {
            switch f.kind {
            case "checkbox":
                if byName["\(f.name)\u{1}\(f.value)"]?.on ?? f.checked { pairs.append((f.name, f.value.isEmpty ? "on" : f.value)) }
            case "radio":
                if let r = byName[f.name] { if r.value == f.value { pairs.append((f.name, f.value)) } }
                else if f.checked { pairs.append((f.name, f.value)) }
            case "submit", "button", "image", "reset":
                continue
            default:
                pairs.append((f.name, byName[f.name]?.value ?? f.value))
            }
        }
        if let sb = form.fields.first(where: { $0.kind == "submit" && !$0.name.isEmpty }) { pairs.append((sb.name, sb.value)) }
        busy = true
        message = "Schreibe Einstellungen ..."
        let page = url
        Task {
            defer { busy = false }
            do {
                let (html, real, code) = try await WebCfg.send(h, page: page, form: form, pairs: pairs, timeout: timeout + 5)
                var msg = "HTTP \(code)"
                var ok = code < 400
                if let conf = WebCfg.parse(html).forms.first(where: { WebCfg.isConfirm($0) }) {
                    var cp: [(String, String)] = conf.fields.filter { $0.kind == "hidden" && !$0.name.isEmpty }.map { ($0.name, $0.value) }
                    if let sb = conf.fields.first(where: { $0.kind == "submit" && !$0.name.isEmpty }) { cp.append((sb.name, sb.value)) }
                    let (_, _, c2) = try await WebCfg.send(h, page: real, form: conf, pairs: cp, timeout: timeout + 5)
                    msg += ", Bestätigung HTTP \(c2)"
                    ok = ok && c2 < 400
                }
                message = ok ? "Übernommen (\(msg)) - Seite neu geladen." : "NICHT übernommen (\(msg))."
                owner.addLog("\(what)-Einstellungen Web Config: \(msg)", error: !ok)
                if ok { load() }
            } catch {
                message = "NICHT übernommen: \(DeviceModel.describe(error))"
            }
        }
    }

    func loadDemo() {
        pages = [("http://192.168.1.154/PRESENTATION/ADVANCED/PAPER_SOURCE/TOP", "Papierquellen-Einstellungen"),
                 ("http://192.168.1.154/PRESENTATION/ADVANCED/POWER/TOP", "Energiesparmodus"),
                 ("http://192.168.1.154/PRESENTATION/ADVANCED/SOUND/TOP", "Ton"),
                 ("http://192.168.1.154/PRESENTATION/ADVANCED/DATE/TOP", "Datum und Uhrzeit")]
        message = "4 \(what)-Seiten gefunden (41 Seiten geprüft)."
        demoRows()
    }

    private func demoRows() {
        rows = [
            WCRow(kind: "select", name: "PSIZE", label: "Papiergröße (Kassette 1)", value: "A4", on: false, boxValue: "",
                  options: [WCOption(text: "A4", value: "A4", selected: true), WCOption(text: "Letter", value: "LT", selected: false)],
                  disabled: false),
            WCRow(kind: "select", name: "PTYPE", label: "Papiersorte (Kassette 1)", value: "PLAIN", on: false, boxValue: "",
                  options: [WCOption(text: "Normalpapier", value: "PLAIN", selected: true),
                            WCOption(text: "Fotopapier", value: "PHOTO", selected: false)], disabled: false),
            WCRow(kind: "checkbox", name: "PNOTICE", label: "Hinweis bei falschem Papier", value: "", on: true, boxValue: "1",
                  options: [], disabled: false),
            WCRow(kind: "select", name: "SLEEP", label: "Ruhemodus nach", value: "15", on: false, boxValue: "",
                  options: [WCOption(text: "5 min", value: "5", selected: false), WCOption(text: "15 min", value: "15", selected: true)],
                  disabled: false)
        ]
        if selected < pages.count { message = "\(rows.count) Einstellungen auf \(pages[selected].1)" }
    }
}

// ---------------------------------------------------------------------------
// Ansichten
// ---------------------------------------------------------------------------
struct PrinterPrintView: View {
    @ObservedObject var model: PrinterModel
    @ObservedObject var pm: PrinterPrintModel
    @State private var showFile = false
    @State private var photo: PhotosPickerItem?
    @State private var showWeb = false

    init(model: PrinterModel) {
        _model = ObservedObject(wrappedValue: model)
        _pm = ObservedObject(wrappedValue: model.printing)
    }

    private func bind(_ kp: WritableKeyPath<PrintOptions, String>) -> Binding<String> {
        Binding(get: { pm.opts[keyPath: kp] }, set: { pm.opts[keyPath: kp] = $0; pm.save() })
    }

    private func tagged(_ key: String, _ v: String, _ t: String) -> String {
        (pm.caps?.defaults[key] ?? "") == v ? t + " (Vorgabe)" : t
    }

    @ViewBuilder
    private func picker(_ title: String, _ key: String, _ kp: WritableKeyPath<PrintOptions, String>,
                        _ values: [String], _ text: @escaping (String) -> String) -> some View {
        if !values.isEmpty {
            Picker(title, selection: bind(kp)) {
                Text("Vorgabe des Druckers").tag("")
                ForEach(values, id: \.self) { v in Text(tagged(key, v, text(v))).tag(v) }
            }
        }
    }

    var body: some View {
        List {
            Section {
                if let c = pm.caps {
                    ValueRow(label: "Modell", value: c.model.isEmpty ? "–" : c.model)
                    ValueRow(label: "Dateiformate", value: c.formats.map { Escl.fmtText[$0] ?? $0 }.joined(separator: ", "))
                    ValueRow(label: "Papiergrößen", value: "\(c.media.count)")
                    ValueRow(label: "Papierfächer", value: c.source.map { PrintText.source[$0] ?? $0 }.joined(separator: ", "))
                    ValueRow(label: "Beidseitig", value: c.sides.contains { $0.hasPrefix("two") } ? "ja" : "nein")
                    ValueRow(label: "Auflösungen", value: c.res.map { PrintText.res($0) }.joined(separator: ", "))
                } else {
                    Text("Noch nicht geladen").foregroundStyle(.secondary)
                }
                Button {
                    pm.loadCaps()
                } label: {
                    Label("Druck-Fähigkeiten laden", systemImage: "arrow.down.doc")
                }
                if !pm.message.isEmpty {
                    Text(pm.message).font(.footnote.weight(.semibold)).foregroundStyle(.blue)
                }
            } header: {
                Text("Drucker (IPP)")
            } footer: {
                Text("Liest über IPP (Port 631), was der Drucker kann. Unten erscheint nur, was er meldet.")
            }
            if let c = pm.caps {
                Section {
                    picker("Papierfach", "source", \.source, c.source) { PrintText.source[$0] ?? $0 }
                    picker("Papiergröße", "media", \.media, c.media) { PrintText.media($0) }
                    picker("Papiersorte", "type", \.type, c.type) { PrintText.type[$0] ?? $0 }
                    picker("Beidseitig", "sides", \.sides, c.sides) { PrintText.sides[$0] ?? $0 }
                    picker("Farbe", "color", \.color, c.color) { PrintText.color[$0] ?? $0 }
                    picker("Qualität", "quality", \.quality, c.quality.map(String.init)) { PrintText.quality[Int($0) ?? 0] ?? $0 }
                    picker("Ausrichtung", "orient", \.orient, c.orient.map(String.init)) { PrintText.orient[Int($0) ?? 0] ?? $0 }
                    picker("Skalierung", "scaling", \.scaling, c.scaling) { PrintText.scaling[$0] ?? $0 }
                    picker("Auflösung", "res", \.res, c.res) { PrintText.res($0) }
                    picker("Ausgabefach", "bin", \.bin, c.bin.count > 1 ? c.bin : []) { $0 }
                    Stepper("Kopien: \(pm.opts.copies)", value: Binding(get: { pm.opts.copies },
                                                                         set: { pm.opts.copies = $0; pm.save() }),
                            in: 1...max(1, c.copiesMax))
                    Button("Vorgabe des Druckers") { pm.defaults() }
                } header: {
                    Text("Druck-Einstellungen")
                } footer: {
                    Text("„Vorgabe des Druckers“ = Wert wird nicht mitgeschickt, es gilt die Einstellung im Gerät.")
                }
                Section {
                    TileGrid {
                        ActionTile(title: "Datei drucken", symbol: "doc", tint: .blue, disabled: pm.busy) { showFile = true }
                        PhotosPicker(selection: $photo, matching: .images) {
                            VStack(spacing: 6) {
                                Image(systemName: "photo").font(.title2)
                                Text("Foto drucken").font(.footnote.weight(.semibold))
                            }
                            .frame(maxWidth: .infinity, minHeight: 74)
                            .background(Color.green.opacity(0.18), in: RoundedRectangle(cornerRadius: 14))
                        }
                        .buttonStyle(.plain)
                        .disabled(pm.busy)
                        ActionTile(title: "Testseite", symbol: "printer", tint: .orange, disabled: pm.busy) { pm.testPage() }
                        ActionTile(title: "Letzten Scan drucken", symbol: "doc.viewfinder", tint: .indigo,
                                   disabled: pm.busy || model.scan.files.isEmpty) {
                            if let u = model.scan.files.first { pm.printFile(u) }
                        }
                    }
                } header: {
                    Text("Drucken")
                }
            }
            Section {
                NavigationLink {
                    WebCfgPagesView(web: pm.web, title: "Druck-Einstellungen im Gerät")
                } label: {
                    Label("Druck- und Geräte-Einstellungen im Gerät (Web Config)", systemImage: "gearshape.2")
                }
            } footer: {
                Text("Papierquellen, Druckeinstellungen, Energie / Ruhezustand, Ton, Bedienfeld, Datum/Uhrzeit, Leise-Modus - als Admin.")
            }
        }
        .navigationTitle("Druck-Einstellungen")
        .navigationBarTitleDisplayMode(.inline)
        .navigationDestination(isPresented: $showWeb) { WebCfgPagesView(web: pm.web, title: "Druck-Einstellungen im Gerät") }
        .fileImporter(isPresented: $showFile, allowedContentTypes: [.pdf, .jpeg, .png, .plainText]) { r in
            if case .success(let u) = r { pm.printFile(u) }
        }
        .onChange(of: photo) { item in
            guard let item = item else { return }
            Task {
                if let d = try? await item.loadTransferable(type: Data.self) { pm.printImage(d, name: "Foto") }
                photo = nil
            }
        }
        .onAppear {
            model.scan.reloadFiles()
            if DeviceModel.launchArg("-printweb") != nil { showWeb = true }
            if DeviceModel.demoMode, let n = Int(DeviceModel.launchArg("-scrollPage") ?? "") { DemoScroll.scroll(page: n) }
        }
    }
}

struct WebCfgPagesView: View {
    @ObservedObject var web: WebCfgPagesModel
    let title: String
    @State private var confirm = false

    var body: some View {
        List {
            Section {
                Button {
                    web.search()
                } label: {
                    Label("\(web.what)-Seiten suchen", systemImage: "magnifyingglass")
                }
                .disabled(web.busy)
                if !web.pages.isEmpty {
                    Picker("Seite", selection: Binding(get: { web.selected }, set: { web.selected = $0; web.load() })) {
                        ForEach(web.pages.indices, id: \.self) { i in Text(web.pages[i].1).tag(i) }
                    }
                }
                if !web.message.isEmpty {
                    Text(web.message).font(.footnote.weight(.semibold)).foregroundStyle(.blue)
                }
            } header: {
                Text("Web Config (Admin)")
            } footer: {
                Text("Meldet sich mit dem Admin-Kennwort aus den Drucker-Einstellungen an.")
            }
            if !web.rows.isEmpty {
                Section {
                    ForEach($web.rows) { $r in
                        let v = r
                        switch v.kind {
                        case "checkbox":
                            Toggle(v.label, isOn: $r.on).disabled(v.disabled)
                        case "select", "radio":
                            Picker(v.label, selection: $r.value) {
                                ForEach(v.options, id: \.self) { o in Text(o.text).tag(o.value) }
                            }
                            .disabled(v.disabled)
                        case "password":
                            FieldRow(label: v.label, text: $r.value, placeholder: "unverändert", secure: true)
                        default:
                            FieldRow(label: v.label, text: $r.value, placeholder: "")
                        }
                    }
                } header: {
                    Text(web.selected < web.pages.count ? web.pages[web.selected].1 : "Einstellungen")
                }
                Section {
                    Button {
                        confirm = true
                    } label: {
                        Label("Übernehmen", systemImage: "checkmark.circle")
                    }
                    .disabled(web.busy)
                    Button {
                        web.load()
                    } label: {
                        Label("Seite neu laden", systemImage: "arrow.clockwise")
                    }
                    .disabled(web.busy)
                }
            }
        }
        .navigationTitle(title)
        .navigationBarTitleDisplayMode(.inline)
        .alert("Einstellungen übernehmen?", isPresented: $confirm) {
            Button("Übernehmen") { web.apply() }
            Button("Abbrechen", role: .cancel) {}
        } message: {
            Text("Geänderte Einstellungen dieser Seite jetzt in den Drucker schreiben?")
        }
    }
}
