// ===========================================================================
//  PrinterScan.swift - Studio Control iOS v1.4.0 - Scannen / Scan-Einstellungen
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Nutzung nur mit Lizenz (EULA T. Pfeiffer).
//
//  Gleiche Funktion wie die Seite "Scan-Einstellungen" der Studio Control App
//  (Windows v1.18.0):
//    - eSCL (AirScan): Faehigkeiten des Druckers lesen, daraus ALLE Scan-
//      Einstellungen bauen (Quelle, Art, Farbmodus, Aufloesung, Format, Groesse,
//      Versatz, Farbraum, Schwarzweiss-Wiedergabe, Bildregler, Leerseiten),
//      scannen und die Dateien in der App ablegen (Dateien-App: Studio > Scans)
//    - Web Config (Admin): alle Seiten mit Scan-Bezug finden, Felder anzeigen,
//      Aenderungen in den Drucker schreiben
// ===========================================================================
import Foundation
import SwiftUI
import UIKit
import PDFKit
import QuickLook

// ---------------------------------------------------------------------------
// Kleiner XML-Baum (Namensraum-Praefixe werden entfernt)
// ---------------------------------------------------------------------------
final class XNode {
    let name: String
    var text = ""
    var kids: [XNode] = []

    init(_ name: String) { self.name = name }

    func path(_ p: [String]) -> [XNode] {
        var cur: [XNode] = [self]
        for n in p { cur = cur.flatMap { $0.kids.filter { $0.name == n } } }
        return cur
    }

    func all(_ p: String...) -> [XNode] { path(p) }
    func txt(_ p: String...) -> String { path(p).first?.text.trimmed ?? "" }
}

final class XTree: NSObject, XMLParserDelegate {
    private var stack: [XNode] = []
    private(set) var root: XNode?

    static func parse(_ data: Data) -> XNode? {
        let t = XTree()
        let p = XMLParser(data: data)
        p.shouldProcessNamespaces = false
        p.delegate = t
        guard p.parse() else { return nil }
        return t.root
    }

    func parser(_ parser: XMLParser, didStartElement elementName: String, namespaceURI: String?,
                qualifiedName qName: String?, attributes attributeDict: [String: String] = [:]) {
        let local = elementName.split(separator: ":").last.map(String.init) ?? elementName
        let n = XNode(local)
        if let p = stack.last { p.kids.append(n) } else { root = n }
        stack.append(n)
    }

    func parser(_ parser: XMLParser, didEndElement elementName: String, namespaceURI: String?,
                qualifiedName qName: String?) {
        _ = stack.popLast()
    }

    func parser(_ parser: XMLParser, foundCharacters string: String) {
        stack.last?.text += string
    }
}

// ---------------------------------------------------------------------------
// eSCL - Datentypen
// ---------------------------------------------------------------------------
struct EsclRes: Codable, Hashable {
    var x: Int
    var y: Int
    var key: String { "\(x)x\(y)" }
    var text: String { x == y ? "\(x) dpi" : "\(x) x \(y) dpi" }
}

struct EsclSource: Codable {
    var minW: Int = 16
    var maxW: Int = 2550
    var minH: Int = 16
    var maxH: Int = 3508
    var colors: [String] = ["RGB24", "Grayscale8", "BlackAndWhite1"]
    var formats: [String] = ["application/pdf", "image/jpeg"]
    var formatsExt: [String] = []
    var res: [EsclRes] = [75, 100, 150, 200, 300, 600, 1200].map { EsclRes(x: $0, y: $0) }
    var intents: [String] = ["Document", "TextAndGraphic", "Photo", "Preview"]
    var colorSpaces: [String] = []
    var binary: [String] = []
    var optical: String = ""
}

struct EsclAdjust: Codable {
    var min: Int
    var max: Int
    var normal: Int
    var step: Int
}

struct EsclCaps: Codable {
    var version: String = "2.0"
    var model: String = ""
    var serial: String = ""
    var admin: String = ""
    var sources: [String: EsclSource] = [:]
    var order: [String] = []
    var adjust: [String: EsclAdjust] = [:]
    var blank: Bool = false
    var blankRemove: Bool = false
    var adfCapacity: String = ""
    var hasAdf: Bool = false
    var fallback: Bool = false

    static var standard: EsclCaps {
        var c = EsclCaps()
        var f = EsclSource()
        f.maxH = 4200
        c.sources = ["Platen": EsclSource(), "Feeder": f, "FeederDuplex": f]
        c.order = ["Platen", "Feeder", "FeederDuplex"]
        c.fallback = true
        return c
    }
}

struct ScanOptions: Codable, Equatable {
    var source: String = "Platen"
    var intent: String = "Document"
    var color: String = "RGB24"
    var res: String = "300x300"
    var format: String = "application/pdf"
    var paper: String = "A4  210 x 297 mm"
    var customW: String = "210"
    var customH: String = "297"
    var offX: String = "0"
    var offY: String = "0"
    var adjust: [String: Int] = [:]
    var binary: String = ""
    var colorSpace: String = ""
    var blank: Bool = false
    var blankRemove: Bool = false
    var mergePDF: Bool = true
    var prefix: String = "Scan"
}

// ---------------------------------------------------------------------------
// eSCL - Texte, Parser, Einstellungen
// ---------------------------------------------------------------------------
enum Escl {
    static let nsScan = "http://schemas.hp.com/imaging/escl/2011/05/03"
    static let nsPwg = "http://www.pwg.org/schemas/2010/12/sm"
    static let perMM = 300.0 / 25.4

    static let srcText: [String: String] = [
        "Platen": "Vorlagenglas", "Feeder": "Einzug (ADF) einseitig",
        "FeederDuplex": "Einzug (ADF) beidseitig", "Camera": "Kamera"]
    static let colorText: [String: String] = [
        "RGB24": "Farbe (24 Bit)", "RGB48": "Farbe (48 Bit)", "Grayscale8": "Graustufen (8 Bit)",
        "Grayscale16": "Graustufen (16 Bit)", "BlackAndWhite1": "Schwarzweiß (1 Bit)"]
    static let fmtText: [String: String] = [
        "application/pdf": "PDF", "image/jpeg": "JPEG", "image/png": "PNG", "image/tiff": "TIFF",
        "image/heic": "HEIC", "image/bmp": "BMP", "image/pwg-raster": "PWG-Raster", "image/urf": "URF",
        "application/octet-stream": "Rohdaten", "application/vnd.ms-xpsdocument": "XPS",
        "application/oxps": "OpenXPS"]
    static let fmtExt: [String: String] = [
        "application/pdf": "pdf", "image/jpeg": "jpg", "image/png": "png", "image/tiff": "tif",
        "image/heic": "heic", "image/bmp": "bmp", "image/pwg-raster": "pwg", "image/urf": "urf",
        "application/vnd.ms-xpsdocument": "xps", "application/oxps": "oxps"]
    static let intentText: [String: String] = [
        "Document": "Dokument", "TextAndGraphic": "Text und Grafik", "Photo": "Foto",
        "Preview": "Vorschau", "Object": "Objekt (3D)", "BusinessCard": "Visitenkarte"]
    static let binaryText: [String: String] = ["Halftone": "Raster (Halbton)", "Threshold": "Schwellwert"]
    static let adj: [(String, String)] = [
        ("Brightness", "Helligkeit"), ("Contrast", "Kontrast"), ("Sharpen", "Schärfe"),
        ("Threshold", "Schwellwert (Schwarzweiß)"), ("Highlight", "Lichter"), ("Shadow", "Schatten"),
        ("NoiseRemoval", "Rauschunterdrückung"), ("Gamma", "Gamma"),
        ("CompressionFactor", "Kompression (JPEG)")]
    static func adjName(_ k: String) -> String { adj.first { $0.0 == k }?.1 ?? k }
    static let customPaper = "Benutzerdefiniert (mm)"
    static let papers: [(String, Double, Double)] = [
        ("Ganze Fläche (maximal)", 0, 0),
        ("A4  210 x 297 mm", 210, 297), ("A5  148 x 210 mm", 148, 210),
        ("A5 quer  210 x 148 mm", 210, 148), ("A6  105 x 148 mm", 105, 148),
        ("B5  182 x 257 mm", 182, 257), ("Letter  216 x 279 mm", 215.9, 279.4),
        ("Legal  216 x 356 mm", 215.9, 355.6), ("Foto 10 x 15 cm", 100, 150),
        ("Foto 13 x 18 cm", 127, 178), ("Visitenkarte  85 x 55 mm", 85, 55),
        (customPaper, -1, -1)]
    static let resSteps = [75, 100, 150, 200, 240, 300, 400, 600, 1200, 2400, 4800]
    static let stateText: [String: String] = [
        "Idle": "Bereit", "Processing": "Scannt", "Testing": "Selbsttest", "Stopped": "Gestoppt",
        "Down": "Außer Betrieb", "ScannerAdfLoaded": "Vorlage eingelegt", "ScannerAdfEmpty": "leer",
        "ScannerAdfJam": "Papierstau", "ScannerAdfDoorOpen": "Abdeckung offen",
        "ScannerAdfProcessing": "zieht ein", "ScannerAdfMispick": "Fehleinzug",
        "ScannerAdfHatchOpen": "Klappe offen", "ScannerAdfMultipickDetected": "Doppeleinzug"]

    static func num(_ s: String, _ d: Int) -> Int {
        if let v = Double(s.trimmed) { return Int(v) }
        return d
    }

    static func inputCaps(_ ic: XNode) -> EsclSource {
        var d = EsclSource()
        d.minW = num(ic.txt("MinWidth"), 16)
        d.maxW = num(ic.txt("MaxWidth"), 2550)
        d.minH = num(ic.txt("MinHeight"), 16)
        d.maxH = num(ic.txt("MaxHeight"), 3508)
        var colors: [String] = [], formats: [String] = [], ext: [String] = []
        var res: [EsclRes] = [], spaces: [String] = [], bin: [String] = [], intents: [String] = []
        func add(_ a: inout [String], _ v: String) {
            let t = v.trimmed
            if !t.isEmpty && !a.contains(t) { a.append(t) }
        }
        for prof in ic.all("SettingProfiles", "SettingProfile") {
            for cm in prof.all("ColorModes", "ColorMode") { add(&colors, cm.text) }
            for df in prof.all("DocumentFormats") {
                for k in df.kids {
                    if k.name == "DocumentFormat" { add(&formats, k.text) }
                    if k.name == "DocumentFormatExt" { add(&ext, k.text); add(&formats, k.text) }
                }
            }
            for dr in prof.all("SupportedResolutions", "DiscreteResolutions", "DiscreteResolution") {
                let x = num(dr.txt("XResolution"), 0)
                let y = num(dr.txt("YResolution"), x)
                if x > 0 && !res.contains(EsclRes(x: x, y: y)) { res.append(EsclRes(x: x, y: y)) }
            }
            for rr in prof.all("SupportedResolutions", "ResolutionRange") {
                let lo = num(rr.txt("XResolutionRange", "Min"), 75)
                let hi = num(rr.txt("XResolutionRange", "Max"), 600)
                for s in resSteps where s >= lo && s <= hi && !res.contains(EsclRes(x: s, y: s)) {
                    res.append(EsclRes(x: s, y: s))
                }
            }
            for cs in prof.all("ColorSpaces", "ColorSpace") { add(&spaces, cs.text) }
            for br in prof.all("BinaryRenderings", "BinaryRendering") { add(&bin, br.text) }
        }
        for it in ic.all("SupportedIntents", "Intent") + ic.all("SupportedIntents", "SupportedIntent") {
            add(&intents, it.text)
        }
        if !colors.isEmpty { d.colors = colors }
        if !formats.isEmpty { d.formats = formats }
        d.formatsExt = ext
        if !res.isEmpty { d.res = res.sorted { ($0.x, $0.y) < ($1.x, $1.y) } }
        d.intents = intents
        d.colorSpaces = spaces
        d.binary = bin
        let ox = ic.txt("MaxOpticalXResolution"), oy = ic.txt("MaxOpticalYResolution")
        if !ox.isEmpty { d.optical = "\(ox) x \(oy.isEmpty ? ox : oy) dpi" }
        return d
    }

    static func parseCaps(_ data: Data) throws -> EsclCaps {
        guard let root = XTree.parse(data) else { throw NetError.protocolError("ScannerCapabilities: kein gültiges XML") }
        var c = EsclCaps()
        c.version = root.txt("Version").isEmpty ? "2.0" : root.txt("Version")
        c.model = root.txt("MakeAndModel")
        c.serial = root.txt("SerialNumber")
        c.admin = root.txt("AdminURI")
        if let p = root.all("Platen", "PlatenInputCaps").first {
            c.sources["Platen"] = inputCaps(p); c.order.append("Platen")
        }
        if let a = root.all("Adf").first {
            c.hasAdf = true
            let opts = a.all("AdfOptions", "AdfOption").map { $0.text.trimmed }
            let simplex = a.all("AdfSimplexInputCaps").first
            if let s = simplex { c.sources["Feeder"] = inputCaps(s); c.order.append("Feeder") }
            if let d = a.all("AdfDuplexInputCaps").first {
                c.sources["FeederDuplex"] = inputCaps(d); c.order.append("FeederDuplex")
            } else if opts.contains("Duplex"), let s = simplex {
                c.sources["FeederDuplex"] = inputCaps(s); c.order.append("FeederDuplex")
            }
            c.adfCapacity = a.txt("FeederCapacity")
        }
        if let cam = root.all("Camera", "CameraInputCaps").first {
            c.sources["Camera"] = inputCaps(cam); c.order.append("Camera")
        }
        for (n, _) in adj {
            if let s = root.all(n + "Support").first {
                let lo = num(s.txt("Min"), 0), hi = num(s.txt("Max"), 100)
                c.adjust[n] = EsclAdjust(min: lo, max: hi, normal: num(s.txt("Normal"), (lo + hi) / 2),
                                         step: max(1, num(s.txt("Step"), 1)))
            }
        }
        c.blank = root.txt("BlankPageDetection").lowercased() == "true"
        c.blankRemove = root.txt("BlankPageDetectionAndRemoval").lowercased() == "true"
        if c.sources.isEmpty { throw NetError.protocolError("Drucker meldet keine Scan-Quelle") }
        return c
    }

    static func statusText(_ data: Data) -> String {
        guard let root = XTree.parse(data) else { return "unbekannt" }
        let st = root.txt("State"), adf = root.txt("AdfState")
        var t = stateText[st] ?? (st.isEmpty ? "–" : st)
        if !adf.isEmpty { t += ", Einzug: " + (stateText[adf] ?? adf) }
        let jobs = root.all("Jobs", "JobInfo").count
        if jobs > 0 { t += ", \(jobs) Aufträge im Speicher" }
        return t
    }

    static func mm(_ s: String, _ d: Double) -> Double {
        max(0, Double(s.replacingOccurrences(of: ",", with: ".").trimmed) ?? d)
    }

    static func region(_ o: ScanOptions, _ sc: EsclSource) -> (Int, Int, Int, Int) {
        let p = papers.first { $0.0 == o.paper } ?? papers[1]
        var w: Int, h: Int
        if p.1 == 0 {
            w = sc.maxW; h = sc.maxH
        } else if p.1 < 0 {
            w = Int((mm(o.customW, 210) * perMM).rounded()); h = Int((mm(o.customH, 297) * perMM).rounded())
        } else {
            w = Int((p.1 * perMM).rounded()); h = Int((p.2 * perMM).rounded())
        }
        var x = Int((mm(o.offX, 0) * perMM).rounded()), y = Int((mm(o.offY, 0) * perMM).rounded())
        x = min(x, max(0, sc.maxW - 16)); y = min(y, max(0, sc.maxH - 16))
        w = max(sc.minW, min(w, sc.maxW - x)); h = max(sc.minH, min(h, sc.maxH - y))
        return (x, y, w, h)
    }

    /// -> (XML, Quelle, Format)
    static func settingsXML(_ o: ScanOptions, _ c: EsclCaps) -> (String, String, String) {
        let src = c.sources[o.source] != nil ? o.source : (c.order.first ?? "Platen")
        let sc = c.sources[src] ?? EsclSource()
        let (x, y, w, h) = region(o, sc)
        let parts = o.res.lowercased().replacingOccurrences(of: "dpi", with: "")
            .replacingOccurrences(of: " ", with: "").split(separator: "x").map { Int($0) ?? 0 }
        var rx = parts.first ?? 300, ry = parts.count > 1 ? parts[1] : rx
        if rx <= 0 { rx = 300; ry = 300 }
        if !sc.res.contains(EsclRes(x: rx, y: ry)), let best = sc.res.min(by: {
            abs($0.x - rx) + abs($0.y - ry) < abs($1.x - rx) + abs($1.y - ry) }) {
            rx = best.x; ry = best.y
        }
        let color = sc.colors.contains(o.color) ? o.color : (sc.colors.first ?? "RGB24")
        let fmt = sc.formats.contains(o.format) ? o.format : (sc.formats.first ?? "application/pdf")
        var s: [String] = ["<?xml version=\"1.0\" encoding=\"UTF-8\"?>",
                           "<scan:ScanSettings xmlns:scan=\"\(nsScan)\" xmlns:pwg=\"\(nsPwg)\">",
                           "<pwg:Version>\(c.version)</pwg:Version>"]
        if !o.intent.isEmpty && (sc.intents.isEmpty || sc.intents.contains(o.intent)) {
            s.append("<scan:Intent>\(o.intent)</scan:Intent>")
        }
        s.append("<pwg:ScanRegions pwg:MustHonor=\"false\"><pwg:ScanRegion>")
        s.append("<pwg:ContentRegionUnits>escl:ThreeHundredthsOfInches</pwg:ContentRegionUnits>")
        s.append("<pwg:XOffset>\(x)</pwg:XOffset><pwg:YOffset>\(y)</pwg:YOffset>")
        s.append("<pwg:Width>\(w)</pwg:Width><pwg:Height>\(h)</pwg:Height>")
        s.append("</pwg:ScanRegion></pwg:ScanRegions>")
        s.append("<pwg:DocumentFormat>\(fmt)</pwg:DocumentFormat>")
        if !sc.formatsExt.isEmpty { s.append("<scan:DocumentFormatExt>\(fmt)</scan:DocumentFormatExt>") }
        let input = src == "Platen" ? "Platen" : (src == "Camera" ? "Camera" : "Feeder")
        s.append("<pwg:InputSource>\(input)</pwg:InputSource>")
        s.append("<scan:XResolution>\(rx)</scan:XResolution><scan:YResolution>\(ry)</scan:YResolution>")
        s.append("<scan:ColorMode>\(color)</scan:ColorMode>")
        if !o.colorSpace.isEmpty && sc.colorSpaces.contains(o.colorSpace) {
            s.append("<scan:ColorSpace>\(o.colorSpace)</scan:ColorSpace>")
        }
        if color == "BlackAndWhite1" && sc.binary.contains(o.binary) {
            s.append("<scan:BinaryRendering>\(o.binary)</scan:BinaryRendering>")
        }
        if src == "Feeder" || src == "FeederDuplex" {
            s.append("<scan:Duplex>\(src == "FeederDuplex" ? "true" : "false")</scan:Duplex>")
        }
        for (n, _) in adj {
            guard let a = c.adjust[n] else { continue }
            if n == "Threshold" && color != "BlackAndWhite1" { continue }
            let v = max(a.min, min(a.max, o.adjust[n] ?? a.normal))
            s.append("<scan:\(n)>\(v)</scan:\(n)>")
        }
        if c.blank && o.blank { s.append("<scan:BlankPageDetection>true</scan:BlankPageDetection>") }
        if c.blankRemove && o.blankRemove {
            s.append("<scan:BlankPageDetectionAndRemoval>true</scan:BlankPageDetectionAndRemoval>")
        }
        s.append("</scan:ScanSettings>")
        return (s.joined(separator: "\n"), src, fmt)
    }

    /// Beispiel-Faehigkeiten (Demo / Handbuch-Bilder)
    static let demoXML = """
    <?xml version="1.0" encoding="UTF-8"?>
    <scan:ScannerCapabilities xmlns:pwg="http://www.pwg.org/schemas/2010/12/sm" xmlns:scan="http://schemas.hp.com/imaging/escl/2011/05/03">
    <pwg:Version>2.63</pwg:Version><pwg:MakeAndModel>EPSON WF-7830 Series</pwg:MakeAndModel><pwg:SerialNumber>X4BZ012345</pwg:SerialNumber>
    <scan:Platen><scan:PlatenInputCaps><scan:MinWidth>16</scan:MinWidth><scan:MaxWidth>2550</scan:MaxWidth><scan:MinHeight>16</scan:MinHeight><scan:MaxHeight>3508</scan:MaxHeight>
    <scan:SettingProfiles><scan:SettingProfile><scan:ColorModes><scan:ColorMode>BlackAndWhite1</scan:ColorMode><scan:ColorMode>Grayscale8</scan:ColorMode><scan:ColorMode>RGB24</scan:ColorMode></scan:ColorModes>
    <scan:DocumentFormats><pwg:DocumentFormat>application/pdf</pwg:DocumentFormat><pwg:DocumentFormat>image/jpeg</pwg:DocumentFormat><scan:DocumentFormatExt>application/pdf</scan:DocumentFormatExt></scan:DocumentFormats>
    <scan:SupportedResolutions><scan:DiscreteResolutions>
    <scan:DiscreteResolution><scan:XResolution>100</scan:XResolution><scan:YResolution>100</scan:YResolution></scan:DiscreteResolution>
    <scan:DiscreteResolution><scan:XResolution>200</scan:XResolution><scan:YResolution>200</scan:YResolution></scan:DiscreteResolution>
    <scan:DiscreteResolution><scan:XResolution>300</scan:XResolution><scan:YResolution>300</scan:YResolution></scan:DiscreteResolution>
    <scan:DiscreteResolution><scan:XResolution>600</scan:XResolution><scan:YResolution>600</scan:YResolution></scan:DiscreteResolution>
    <scan:DiscreteResolution><scan:XResolution>1200</scan:XResolution><scan:YResolution>1200</scan:YResolution></scan:DiscreteResolution>
    </scan:DiscreteResolutions></scan:SupportedResolutions><scan:ColorSpaces><scan:ColorSpace>sRGB</scan:ColorSpace></scan:ColorSpaces>
    </scan:SettingProfile></scan:SettingProfiles>
    <scan:SupportedIntents><scan:Intent>Document</scan:Intent><scan:Intent>TextAndGraphic</scan:Intent><scan:Intent>Photo</scan:Intent><scan:Intent>Preview</scan:Intent></scan:SupportedIntents>
    <scan:MaxOpticalXResolution>1200</scan:MaxOpticalXResolution><scan:MaxOpticalYResolution>2400</scan:MaxOpticalYResolution>
    </scan:PlatenInputCaps></scan:Platen>
    <scan:Adf><scan:AdfSimplexInputCaps><scan:MinWidth>16</scan:MinWidth><scan:MaxWidth>2550</scan:MaxWidth><scan:MinHeight>16</scan:MinHeight><scan:MaxHeight>4200</scan:MaxHeight>
    <scan:SettingProfiles><scan:SettingProfile><scan:ColorModes><scan:ColorMode>BlackAndWhite1</scan:ColorMode><scan:ColorMode>Grayscale8</scan:ColorMode><scan:ColorMode>RGB24</scan:ColorMode></scan:ColorModes>
    <scan:DocumentFormats><pwg:DocumentFormat>application/pdf</pwg:DocumentFormat><pwg:DocumentFormat>image/jpeg</pwg:DocumentFormat></scan:DocumentFormats>
    <scan:SupportedResolutions><scan:DiscreteResolutions>
    <scan:DiscreteResolution><scan:XResolution>200</scan:XResolution><scan:YResolution>200</scan:YResolution></scan:DiscreteResolution>
    <scan:DiscreteResolution><scan:XResolution>300</scan:XResolution><scan:YResolution>300</scan:YResolution></scan:DiscreteResolution>
    <scan:DiscreteResolution><scan:XResolution>600</scan:XResolution><scan:YResolution>600</scan:YResolution></scan:DiscreteResolution>
    </scan:DiscreteResolutions></scan:SupportedResolutions></scan:SettingProfile></scan:SettingProfiles>
    <scan:SupportedIntents><scan:Intent>Document</scan:Intent><scan:Intent>TextAndGraphic</scan:Intent></scan:SupportedIntents></scan:AdfSimplexInputCaps>
    <scan:FeederCapacity>35</scan:FeederCapacity><scan:AdfOptions><scan:AdfOption>DetectPaperLoaded</scan:AdfOption><scan:AdfOption>Duplex</scan:AdfOption></scan:AdfOptions></scan:Adf>
    <scan:BrightnessSupport><scan:Min>-100</scan:Min><scan:Max>100</scan:Max><scan:Normal>0</scan:Normal><scan:Step>1</scan:Step></scan:BrightnessSupport>
    <scan:ContrastSupport><scan:Min>-100</scan:Min><scan:Max>100</scan:Max><scan:Normal>0</scan:Normal><scan:Step>1</scan:Step></scan:ContrastSupport>
    <scan:SharpenSupport><scan:Min>0</scan:Min><scan:Max>4</scan:Max><scan:Normal>0</scan:Normal><scan:Step>1</scan:Step></scan:SharpenSupport>
    <scan:ThresholdSupport><scan:Min>0</scan:Min><scan:Max>255</scan:Max><scan:Normal>128</scan:Normal><scan:Step>1</scan:Step></scan:ThresholdSupport>
    <scan:CompressionFactorSupport><scan:Min>1</scan:Min><scan:Max>100</scan:Max><scan:Normal>50</scan:Normal><scan:Step>1</scan:Step></scan:CompressionFactorSupport>
    <scan:BlankPageDetection>true</scan:BlankPageDetection><scan:BlankPageDetectionAndRemoval>true</scan:BlankPageDetectionAndRemoval>
    </scan:ScannerCapabilities>
    """
}

// ---------------------------------------------------------------------------
// eSCL - Client (http Port 80, sonst https Port 443 mit eigenem Zertifikat)
// ---------------------------------------------------------------------------
final class EsclClient {
    let host: String
    var base: String?
    let timeout: TimeInterval
    let http: HTTPClient

    init(host: String, base: String?, timeout: TimeInterval) {
        self.host = host
        self.base = base
        self.timeout = timeout
        http = HTTPClient()
        http.noProxy = true
    }

    func req(_ method: String, _ path: String, body: Data? = nil, headers: [String: String] = [:],
             timeout t: TimeInterval? = nil) async throws -> (Data, HTTPURLResponse) {
        let bases = base.map { [$0] } ?? ["http://\(host)/eSCL", "https://\(host)/eSCL"]
        var lastErr: Error?
        var lastResp: (Data, HTTPURLResponse)?
        for b in bases {
            guard let u = URL(string: b + path) else { continue }
            do {
                let r = try await http.request(method, u, headers: headers, body: body, timeout: t ?? timeout)
                if r.1.statusCode < 400 { base = b; return r }
                lastResp = r
                if base != nil { return r }
            } catch {
                lastErr = error
            }
        }
        if let r = lastResp { return r }
        throw lastErr ?? NetError.protocolError("eSCL nicht erreichbar")
    }

    func caps() async throws -> EsclCaps {
        let (d, r) = try await req("GET", "/ScannerCapabilities")
        guard r.statusCode == 200 else {
            throw NetError.http(r.statusCode, "ScannerCapabilities - eSCL (AirScan) im Drucker aktiv?")
        }
        return try Escl.parseCaps(d)
    }

    func status() async throws -> String {
        let (d, r) = try await req("GET", "/ScannerStatus")
        guard r.statusCode == 200 else { throw NetError.http(r.statusCode, "ScannerStatus") }
        return Escl.statusText(d)
    }

    /// Scanauftrag senden und alle Seiten abholen
    func scan(xml: String, single: Bool, progress: @escaping (String) -> Void,
              stop: @escaping () -> Bool) async throws -> [Data] {
        var resp: (Data, HTTPURLResponse)?
        for _ in 0..<6 {
            resp = try await req("POST", "/ScanJobs", body: Data(xml.utf8), headers: ["Content-Type": "text/xml"])
            if resp?.1.statusCode != 503 { break }
            progress("Scanner beschäftigt - warte ...")
            await pause(2)
        }
        guard let r = resp, r.1.statusCode == 200 || r.1.statusCode == 201 else {
            let code = resp?.1.statusCode ?? 0
            throw NetError.http(code, "Scanauftrag abgelehnt " + String(decoding: (resp?.0 ?? Data()).prefix(160), as: UTF8.self))
        }
        guard let loc = r.1.value(forHTTPHeaderField: "Location"), let b = base,
              let job = URL(string: loc, relativeTo: URL(string: b + "/"))?.absoluteURL else {
            throw NetError.protocolError("Drucker hat keinen Auftrag zurückgegeben")
        }
        var jobStr = job.absoluteString
        while jobStr.hasSuffix("/") { jobStr.removeLast() }
        var pages: [Data] = []
        let end = Date().addingTimeInterval(240)
        while true {
            if stop() {
                if let u = URL(string: jobStr) { _ = try? await http.request("DELETE", u, timeout: timeout) }
                break
            }
            guard let u = URL(string: jobStr + "/NextDocument") else { break }
            let rr: (Data, HTTPURLResponse)
            do {
                rr = try await http.request("GET", u, timeout: max(90, timeout * 10))
            } catch {
                if !pages.isEmpty { break }
                throw error
            }
            if rr.1.statusCode == 200 && !rr.0.isEmpty {
                pages.append(rr.0)
                progress("Seite \(pages.count) empfangen (\(rr.0.count / 1024) kB)")
                if single { break }
                continue
            }
            if rr.1.statusCode == 503 && Date() < end { await pause(1); continue }
            if rr.1.statusCode == 404 || rr.1.statusCode == 410 || !pages.isEmpty { break }
            throw NetError.http(rr.1.statusCode, "Seite abholen")
        }
        return pages
    }
}

// ---------------------------------------------------------------------------
// Web Config - Mini-HTML-Parser (Formulare, Felder, Links)
// ---------------------------------------------------------------------------
struct WCOption: Hashable {
    var text: String
    var value: String
    var selected: Bool
}

struct WCField {
    var kind: String
    var name: String
    var id: String
    var value: String
    var checked: Bool
    var disabled: Bool
    var label: String
    var after: String = ""
    var options: [WCOption] = []
}

struct WCForm {
    var action: String
    var method: String
    var fields: [WCField]
}

struct WCLink {
    var tag: String
    var href: String
    var title: String
}

struct WCPage {
    var forms: [WCForm] = []
    var links: [WCLink] = []
}

enum WebCfg {
    static let loginPaths = ["/PRESENTATION/ADVANCED/PASSWORD/TOP", "/PRESENTATION/ADVANCED/COMMON/TOP",
                             "/PRESENTATION/ADVANCED/FORCE_PASSWORD/TOP", "/PRESENTATION/HTML/TOP/INDEX.HTML",
                             "/PRESENTATION/HTML/TOP/PRTINFO.HTML"]
    static let block = ["logout", "logoff", "reset", "reboot", "delete", "restore", "firmware", "update", "initial"]
    static let scanWords = ["scan", "wsd", "capture", "dcp", "contact", "kontakt", "adress", "address", "folder",
                            "ordner", "email", "e-mail", "mail", "airprint", "escl", "copy", "kopie"]

    private static let tagRE = try! NSRegularExpression(
        pattern: "<!--[\\s\\S]*?-->|<(/?)([A-Za-z][A-Za-z0-9]*)((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>", options: [])
    private static let attrRE = try! NSRegularExpression(
        pattern: "([A-Za-z_:][-A-Za-z0-9_:.]*)(?:\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)'|([^\\s\"'>]+)))?", options: [])
    private static let redirRE = try! NSRegularExpression(
        pattern: "(?:url\\s*=\\s*|location(?:\\.href)?\\s*=\\s*|location\\.(?:replace|assign)\\s*\\(\\s*|window\\.open\\s*\\(\\s*)['\"]?([^'\"\\s>;)]+)",
        options: [.caseInsensitive])

    static func decode(_ s: String) -> String {
        guard s.contains("&") else { return s }
        var t = s.replacingOccurrences(of: "&nbsp;", with: " ").replacingOccurrences(of: "&lt;", with: "<")
            .replacingOccurrences(of: "&gt;", with: ">").replacingOccurrences(of: "&quot;", with: "\"")
            .replacingOccurrences(of: "&#39;", with: "'").replacingOccurrences(of: "&apos;", with: "'")
        let re = try! NSRegularExpression(pattern: "&#(x?)([0-9A-Fa-f]+);")
        let ns = t as NSString
        var out = ""
        var pos = 0
        for m in re.matches(in: t, range: NSRange(location: 0, length: ns.length)) {
            out += ns.substring(with: NSRange(location: pos, length: m.range.location - pos))
            let hex = ns.substring(with: m.range(at: 1)) == "x"
            let num = ns.substring(with: m.range(at: 2))
            if let v = UInt32(num, radix: hex ? 16 : 10), let u = Unicode.Scalar(v) { out += String(Character(u)) }
            pos = m.range.location + m.range.length
        }
        out += ns.substring(from: pos)
        t = out
        return t.replacingOccurrences(of: "&amp;", with: "&")
    }

    static func attrs(_ s: String) -> [String: String] {
        var a: [String: String] = [:]
        let ns = s as NSString
        for m in attrRE.matches(in: s, range: NSRange(location: 0, length: ns.length)) {
            let k = ns.substring(with: m.range(at: 1)).lowercased()
            var v = ""
            for i in 2...4 where m.range(at: i).location != NSNotFound {
                v = ns.substring(with: m.range(at: i)); break
            }
            if a[k] == nil { a[k] = decode(v) }
        }
        return a
    }

    static func parse(_ html: String) -> WCPage {
        var page = WCPage()
        let ns = html as NSString
        var pos = 0
        var form: Int? = nil
        var sel: Int? = nil              // Index des Select-Feldes in forms[form].fields
        var inOpt = false
        var lastText = ""
        var labelFor: String? = nil
        var labels: [String: String] = [:]
        var inLink = false

        func handleText(_ raw: String) {
            let txt = decode(raw).split(whereSeparator: { $0.isWhitespace }).joined(separator: " ")
            if txt.isEmpty { return }
            if inOpt, let f = form, let s = sel, !page.forms[f].fields[s].options.isEmpty {
                page.forms[f].fields[s].options[page.forms[f].fields[s].options.count - 1].text += txt
                return
            }
            if let lf = labelFor { labels[lf] = ((labels[lf] ?? "") + " " + txt).trimmed }
            if let f = form, let last = page.forms[f].fields.indices.last, page.forms[f].fields[last].after.isEmpty,
               sel == nil {
                page.forms[f].fields[last].after = String(txt.prefix(40))
            }
            if inLink, !page.links.isEmpty, page.links[page.links.count - 1].title.count < 120 {
                page.links[page.links.count - 1].title = (page.links[page.links.count - 1].title + " " + txt).trimmed
            }
            lastText = String(txt.prefix(80))
        }

        func closeSelect() {
            if let f = form, let s = sel {
                let opts = page.forms[f].fields[s].options
                let chosen = opts.first(where: { $0.selected }) ?? opts.first
                page.forms[f].fields[s].value = chosen?.value ?? ""
            }
            sel = nil
            inOpt = false
        }

        while pos < ns.length {
            guard let m = tagRE.firstMatch(in: html, range: NSRange(location: pos, length: ns.length - pos)) else {
                handleText(ns.substring(from: pos)); break
            }
            if m.range.location > pos {
                handleText(ns.substring(with: NSRange(location: pos, length: m.range.location - pos)))
            }
            pos = m.range.location + m.range.length
            if m.range(at: 2).location == NSNotFound { continue }       // Kommentar
            let closing = ns.substring(with: m.range(at: 1)) == "/"
            let tag = ns.substring(with: m.range(at: 2)).lowercased()
            let a: [String: String] = closing ? [:] : attrs(m.range(at: 3).location == NSNotFound ? "" : ns.substring(with: m.range(at: 3)))
            if !closing && (tag == "script" || tag == "style") {
                let rest = NSRange(location: pos, length: ns.length - pos)
                let end = ns.range(of: "</" + tag, options: [.caseInsensitive], range: rest)
                if end.location == NSNotFound { break }
                let tail = NSRange(location: end.location, length: ns.length - end.location)
                let gt = ns.range(of: ">", options: [], range: tail)
                pos = gt.location == NSNotFound ? ns.length : gt.location + 1
                continue
            }
            if closing {
                switch tag {
                case "form": form = nil; sel = nil
                case "select": closeSelect()
                case "option": inOpt = false
                case "label": labelFor = nil
                case "a": inLink = false
                default: break
                }
                continue
            }
            switch tag {
            case "form":
                page.forms.append(WCForm(action: a["action"] ?? "", method: (a["method"] ?? "get").lowercased(), fields: []))
                form = page.forms.count - 1
            case "label":
                labelFor = a["for"]
            case "input":
                if let f = form {
                    page.forms[f].fields.append(WCField(kind: (a["type"] ?? "text").lowercased(), name: a["name"] ?? "",
                                                        id: a["id"] ?? "", value: a["value"] ?? "",
                                                        checked: a["checked"] != nil, disabled: a["disabled"] != nil,
                                                        label: lastText))
                }
            case "select":
                if let f = form {
                    if sel != nil { closeSelect() }
                    page.forms[f].fields.append(WCField(kind: "select", name: a["name"] ?? "", id: a["id"] ?? "",
                                                        value: "", checked: false, disabled: a["disabled"] != nil,
                                                        label: lastText))
                    sel = page.forms[f].fields.count - 1
                }
            case "option":
                if let f = form, let s = sel {
                    page.forms[f].fields[s].options.append(WCOption(text: "", value: a["value"] ?? "\u{1}",
                                                                    selected: a["selected"] != nil))
                    inOpt = true
                }
            case "a", "frame", "iframe":
                let href = a["href"] ?? a["src"] ?? ""
                let low = href.lowercased()
                if !href.isEmpty && !low.hasPrefix("javascript:") && !low.hasPrefix("mailto:") && !low.hasPrefix("#") {
                    page.links.append(WCLink(tag: tag, href: href, title: a["title"] ?? ""))
                    inLink = tag == "a"
                }
            default:
                break
            }
        }
        if sel != nil { closeSelect() }
        // Optionen ohne value -> Text; Labels per <label for=...>
        for fi in page.forms.indices {
            for i in page.forms[fi].fields.indices {
                for o in page.forms[fi].fields[i].options.indices where page.forms[fi].fields[i].options[o].value == "\u{1}" {
                    page.forms[fi].fields[i].options[o].value = page.forms[fi].fields[i].options[o].text
                }
                if page.forms[fi].fields[i].kind == "select" && page.forms[fi].fields[i].value == "\u{1}" {
                    let opts = page.forms[fi].fields[i].options
                    page.forms[fi].fields[i].value = (opts.first(where: { $0.selected }) ?? opts.first)?.value ?? ""
                }
                let id = page.forms[fi].fields[i].id
                if !id.isEmpty, let l = labels[id] { page.forms[fi].fields[i].label = l }
            }
        }
        return page
    }

    static func redirects(_ html: String, _ pageURL: String, _ base: String, _ seen: Set<String>) -> [String] {
        let ns = html as NSString
        var out: [String] = []
        for m in redirRE.matches(in: html, range: NSRange(location: 0, length: ns.length)) {
            let target = ns.substring(with: m.range(at: 1))
            guard let full = resolve(target, pageURL), sameHost(full, base), !seen.contains(full), !out.contains(full),
                  !block.contains(where: { full.lowercased().contains($0) }) else { continue }
            out.append(full)
        }
        return out
    }

    static func resolve(_ href: String, _ page: String) -> String? {
        let h = href.trimmed.replacingOccurrences(of: " ", with: "%20")
        guard let b = URL(string: page), let u = URL(string: h, relativeTo: b) else { return nil }
        return u.absoluteURL.absoluteString
    }

    static func sameHost(_ a: String, _ b: String) -> Bool {
        guard let ua = URL(string: a), let ub = URL(string: b), let ha = ua.host else { return false }
        return (ua.scheme == "http" || ua.scheme == "https") && ha == ub.host
    }

    static func formEncode(_ pairs: [(String, String)]) -> Data {
        var allowed = CharacterSet.alphanumerics
        allowed.insert(charactersIn: "-._*")
        func enc(_ s: String) -> String {
            (s.addingPercentEncoding(withAllowedCharacters: allowed) ?? s).replacingOccurrences(of: "%20", with: "+")
        }
        return Data(pairs.map { "\(enc($0.0))=\(enc($0.1))" }.joined(separator: "&").utf8)
    }

    static func get(_ http: HTTPClient, _ url: String, timeout: TimeInterval) async throws -> (String, String, Int) {
        guard let u = URL(string: url) else { throw NetError.badAddress(url) }
        let (d, r) = try await http.request("GET", u, timeout: timeout)
        return (String(decoding: d, as: UTF8.self), r.url?.absoluteString ?? url, r.statusCode)
    }

    static func send(_ http: HTTPClient, page: String, form: WCForm, pairs: [(String, String)],
                     timeout: TimeInterval) async throws -> (String, String, Int) {
        let action = resolve(form.action.isEmpty ? page : form.action, page) ?? page
        if form.method == "get" {
            let q = String(decoding: formEncode(pairs), as: UTF8.self)
            let url = action + (action.contains("?") ? "&" : "?") + q
            return try await get(http, url, timeout: timeout)
        }
        guard let u = URL(string: action) else { throw NetError.badAddress(action) }
        let (d, r) = try await http.request("POST", u, headers: ["Content-Type": "application/x-www-form-urlencoded",
                                                                  "Referer": page],
                                            body: formEncode(pairs), timeout: timeout)
        return (String(decoding: d, as: UTF8.self), r.url?.absoluteString ?? action, r.statusCode)
    }

    /// Admin-Anmeldung an der Web Config -> (ok, Meldung, Anmeldeseite)
    static func login(_ http: HTTPClient, base: String, password: String, user: String,
                      timeout: TimeInterval) async -> (Bool, String, String) {
        guard !password.isEmpty else { return (false, "kein Admin-Kennwort (Drucker-Einstellungen)", "") }
        var todo = [base + "/"] + loginPaths.map { base + $0 }
        var seen = Set<String>()
        let keys = ["login", "logon", "admin", "password", "passwd", "auth", "anmeld", "advanced", "presentation"]
        var found: (String, WCForm)?
        while !todo.isEmpty && seen.count < 24 {
            let url = todo.removeFirst()
            if seen.contains(url) { continue }
            seen.insert(url)
            guard let (html, real, code) = try? await get(http, url, timeout: timeout) else { continue }
            if code >= 400 || !sameHost(real, base) { continue }
            let p = parse(html)
            if let f = p.forms.first(where: { $0.fields.filter { $0.kind == "password" }.count == 1 }) {
                found = (real, f); break
            }
            var nxt: [String] = []
            for l in p.links {
                guard let full = resolve(l.href, real), sameHost(full, base) else { continue }
                let low = (l.href + " " + l.title).lowercased()
                if (l.tag != "a" || keys.contains(where: { low.contains($0) })) && !block.contains(where: { low.contains($0) }) {
                    nxt.append(full)
                }
            }
            todo = redirects(html, real, base, seen) + nxt + todo
        }
        guard let (page, form) = found else { return (false, "Kein Anmeldeformular gefunden (\(seen.count) Seiten geprüft)", "") }
        var pairs: [(String, String)] = []
        for f in form.fields where !f.name.isEmpty {
            switch f.kind {
            case "password": pairs.append((f.name, password))
            case "hidden": pairs.append((f.name, f.value))
            case "text", "email":
                if ["user", "name", "login", "account", "id"].contains(where: { f.name.lowercased().contains($0) }) {
                    pairs.append((f.name, user.isEmpty ? (f.value.isEmpty ? "admin" : f.value) : user))
                }
            case "submit", "button":
                if !pairs.contains(where: { $0.0 == f.name }) { pairs.append((f.name, f.value)) }
            default: break
            }
        }
        do {
            let (html, _, code) = try await send(http, page: page, form: form, pairs: pairs, timeout: timeout)
            let still = parse(html).forms.contains { $0.fields.contains { $0.kind == "password" } }
            let low = html.lowercased()
            let bad = ["incorrect", "invalid password", "falsch", "ungültig", "ungueltig", "wrong password", "failed"]
                .contains { low.contains($0) }
            let good = ["logout", "log out", "abmelden", "logoff"].contains { low.contains($0) } || !still
            if code < 400 && good && !bad { return (true, "Admin angemeldet", page) }
            return (false, "Anmeldung abgelehnt (HTTP \(code)) - Admin-Kennwort prüfen", page)
        } catch {
            return (false, "Anmeldung fehlgeschlagen: \(error.localizedDescription)", page)
        }
    }

    /// Alle Seiten mit Scan-Bezug und Formular -> [(URL, Titel)], geprüfte Seiten
    static func findScanPages(_ http: HTTPClient, base: String, start: String?, timeout: TimeInterval,
                              words: [String] = WebCfg.scanWords) async -> ([(String, String)], Int) {
        var todo = (start.map { [$0] } ?? []) + [base + "/"] + loginPaths.map { base + $0 }
        var seen = Set<String>()
        var found: [(String, String)] = []
        var titles: [String: String] = [:]
        while !todo.isEmpty && seen.count < 80 {
            let url = todo.removeFirst()
            if seen.contains(url) { continue }
            seen.insert(url)
            guard let (html, real, code) = try? await get(http, url, timeout: timeout) else { continue }
            if code >= 400 || !sameHost(real, base) { continue }
            let p = parse(html)
            let hit = words.contains { url.lowercased().contains($0) } || titles[url] != nil
            let editable = p.forms.contains { $0.fields.contains { !["hidden", "submit", "button", "image", "reset"].contains($0.kind) && !$0.name.isEmpty } }
            if hit && editable && !found.contains(where: { $0.0 == real }) {
                let t = titles[url] ?? ""
                found.append((real, t.isEmpty ? (real.components(separatedBy: "/PRESENTATION/").last ?? real) : t))
            }
            var hits: [String] = [], rest: [String] = []
            for l in p.links {
                guard let full = resolve(l.href, real), sameHost(full, base), !seen.contains(full) else { continue }
                let low = (l.href + " " + l.title).lowercased()
                if block.contains(where: { low.contains($0) }) { continue }
                if words.contains(where: { low.contains($0) }) {
                    let t = l.title.split(whereSeparator: { $0.isWhitespace }).joined(separator: " ")
                    if titles[full] == nil || titles[full] == "" { titles[full] = String(t.prefix(60)) }
                    hits.append(full)
                } else if l.tag != "a" || ["menu", "advanced", "top", "index", "basic", "setting"].contains(where: { low.contains($0) }) {
                    rest.append(full)
                }
            }
            todo = hits + todo + rest + redirects(html, real, base, seen)
        }
        return (found, seen.count)
    }

    static func editForms(_ html: String) -> [WCForm] {
        parse(html).forms.filter { f in
            let act = f.action.lowercased()
            if ["logout", "logoff", "lang", "search"].contains(where: { act.contains($0) }) { return false }
            let visible = f.fields.filter { !["hidden", "submit", "button"].contains($0.kind) }
            if f.fields.filter({ $0.kind == "password" }).count == 1 && visible.count <= 2 { return false }
            return f.fields.contains { !["hidden", "submit", "button", "image", "reset"].contains($0.kind) && !$0.name.isEmpty }
        }
    }

    static func isConfirm(_ f: WCForm) -> Bool {
        let act = f.action.lowercased()
        if ["logout", "logoff", "lang", "reset", "reboot", "initial"].contains(where: { act.contains($0) }) { return false }
        if f.fields.contains(where: { ["checkbox", "password", "text"].contains($0.kind) }) { return false }
        return f.fields.contains { x in
            x.kind == "submit" && ["ok", "setzen", "apply", "confirm", "uebernehm", "übernehm", "bestaet", "bestät", "next", "weiter"]
                .contains { "\(x.value) \(x.name)".lowercased().contains($0) }
        }
    }
}

// Eine bearbeitbare Zeile eines Web-Config-Formulars
struct WCRow: Identifiable {
    let id = UUID()
    var kind: String            // checkbox, select, radio, txt, password
    var name: String
    var label: String
    var value: String
    var on: Bool
    var boxValue: String
    var options: [WCOption]
    var disabled: Bool
}

// ---------------------------------------------------------------------------
// Modell
// ---------------------------------------------------------------------------
@MainActor
final class PrinterScanModel: ObservableObject {
    unowned let owner: PrinterModel
    @Published var caps: EsclCaps
    @Published var opts: ScanOptions
    @Published var message = ""
    @Published var scannerState = "–"
    @Published var busy = false
    @Published var files: [URL] = []
    @Published var preview: URL?
    // Web Config
    @Published var wcMessage = ""
    @Published var wcPages: [(String, String)] = []
    @Published var wcSelected = 0
    @Published var wcRows: [WCRow] = []
    @Published var wcBusy = false
    @Published var wcLoggedIn = false

    private var base: String?
    private var stopFlag = false
    private var wcHTTP: HTTPClient?
    private var wcLoginPage = ""
    private var wcURL = ""
    private var wcForm: WCForm?

    init(owner: PrinterModel) {
        self.owner = owner
        caps = SecureStore.loadCodable(EsclCaps.self, "printer.scancaps") ?? EsclCaps.standard
        opts = SecureStore.loadCodable(ScanOptions.self, "printer.scan") ?? ScanOptions()
        if DeviceModel.demoMode { loadDemo() }
        reloadFiles()
    }

    static var scanDir: URL {
        let d = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0].appendingPathComponent("Scans", isDirectory: true)
        try? FileManager.default.createDirectory(at: d, withIntermediateDirectories: true)
        return d
    }

    var source: EsclSource { caps.sources[opts.source] ?? caps.sources[caps.order.first ?? ""] ?? EsclSource() }
    var timeout: TimeInterval { TimeInterval(max(1, owner.settings.timeout) + 3) }

    func save() {
        SecureStore.saveCodable(opts, "printer.scan")
    }

    func fixOptions() {
        if caps.sources[opts.source] == nil { opts.source = caps.order.first ?? "Platen" }
        let s = source
        if !s.intents.isEmpty && !s.intents.contains(opts.intent) { opts.intent = s.intents[0] }
        if !s.colors.contains(opts.color) { opts.color = s.colors.first ?? "RGB24" }
        if !s.res.map({ $0.key }).contains(opts.res) {
            let want = Int(opts.res.split(separator: "x").first ?? "300") ?? 300
            opts.res = (s.res.min(by: { abs($0.x - want) < abs($1.x - want) }) ?? EsclRes(x: 300, y: 300)).key
        }
        if !s.formats.contains(opts.format) { opts.format = s.formats.first ?? "application/pdf" }
        if !s.colorSpaces.isEmpty && !s.colorSpaces.contains(opts.colorSpace) { opts.colorSpace = s.colorSpaces[0] }
        if !s.binary.isEmpty && !s.binary.contains(opts.binary) { opts.binary = s.binary[0] }
        if !Escl.papers.contains(where: { $0.0 == opts.paper }) { opts.paper = Escl.papers[1].0 }
    }

    func defaults() {
        let keepPrefix = opts.prefix, keepMerge = opts.mergePDF
        opts = ScanOptions()
        opts.prefix = keepPrefix
        opts.mergePDF = keepMerge
        for (k, a) in caps.adjust { opts.adjust[k] = a.normal }
        fixOptions()
        save()
        message = "Standardwerte gesetzt."
    }

    func loadCaps(then: (() -> Void)? = nil) {
        if DeviceModel.demoMode { message = "Fähigkeiten geladen (Demo)."; then?(); return }
        let host = owner.host
        message = "Lese Scanner-Fähigkeiten von \(host) ..."
        Task {
            let c = EsclClient(host: host, base: nil, timeout: timeout)
            do {
                let cp = try await c.caps()
                caps = cp
                base = c.base
                SecureStore.saveCodable(cp, "printer.scancaps")
                fixOptions()
                save()
                message = "Fähigkeiten geladen (\(c.base ?? host)) - \(cp.order.count) Quellen."
                owner.addLog("Scanner: Fähigkeiten geladen")
                then?()
            } catch {
                message = "Scanner nicht erreichbar: \(DeviceModel.describe(error))"
                owner.addLog("Scanner: \(DeviceModel.describe(error))", error: true)
            }
        }
    }

    func readStatus() {
        if DeviceModel.demoMode { scannerState = "Bereit, Einzug: Vorlage eingelegt"; return }
        let host = owner.host
        Task {
            do {
                scannerState = try await EsclClient(host: host, base: base, timeout: timeout).status()
            } catch {
                scannerState = "nicht lesbar: \(DeviceModel.describe(error))"
            }
        }
    }

    func scan() {
        guard !busy else { return }
        save()
        if caps.fallback && !DeviceModel.demoMode {
            loadCaps { [weak self] in self?.scan() }
            return
        }
        let (xml, src, fmt) = Escl.settingsXML(opts, caps)
        let df = DateFormatter()
        df.dateFormat = "yyyyMMdd_HHmmss"
        let pre = opts.prefix.trimmed.components(separatedBy: CharacterSet.alphanumerics.union(CharacterSet(charactersIn: "-_")).inverted)
            .filter { !$0.isEmpty }.joined(separator: "_")
        let stem = (pre.isEmpty ? "Scan" : pre) + "_" + df.string(from: Date())
        let ext = Escl.fmtExt[fmt] ?? "bin"
        let merge = opts.mergePDF && fmt == "application/pdf"
        busy = true
        stopFlag = false
        message = "Scanne (\(Escl.srcText[src] ?? src), \(Escl.fmtText[fmt] ?? fmt)) ..."
        owner.addLog("Scan gestartet")
        let host = owner.host
        Task {
            defer { busy = false }
            do {
                var pages: [Data]
                if DeviceModel.demoMode {
                    pages = [Data()]
                } else {
                    let c = EsclClient(host: host, base: base, timeout: timeout)
                    pages = try await c.scan(xml: xml, single: src == "Platen", progress: { [weak self] t in
                        Task { @MainActor in self?.message = t }
                    }, stop: { [weak self] in self?.stopFlag ?? true })
                    base = c.base
                }
                if pages.isEmpty { message = "Keine Seite empfangen (abgebrochen oder Einzug leer)."; return }
                var saved: [URL] = []
                if merge && pages.count > 1 {
                    let doc = PDFDocument()
                    for d in pages {
                        if let p = PDFDocument(data: d) {
                            for i in 0..<p.pageCount { if let pg = p.page(at: i) { doc.insert(pg, at: doc.pageCount) } }
                        }
                    }
                    let u = PrinterScanModel.scanDir.appendingPathComponent(stem + ".pdf")
                    if doc.pageCount > 0, doc.write(to: u) { saved = [u] }
                }
                if saved.isEmpty {
                    for (i, d) in pages.enumerated() {
                        let u = PrinterScanModel.scanDir.appendingPathComponent(stem + (i == 0 ? "" : String(format: "_%03d", i + 1)) + "." + ext)
                        try d.write(to: u)
                        saved.append(u)
                    }
                }
                reloadFiles()
                message = "Fertig: \(pages.count) Seite(n), \(saved.count) Datei(en)" + (merge && pages.count > 1 && saved.count == 1 ? " (eine PDF)" : "")
                owner.addLog("Scan fertig: \(saved.map { $0.lastPathComponent }.joined(separator: ", "))")
                if let f = saved.first, !DeviceModel.demoMode { preview = f }
            } catch {
                message = "Scan fehlgeschlagen: \(DeviceModel.describe(error))"
                owner.addLog("Scan fehlgeschlagen: \(DeviceModel.describe(error))", error: true)
            }
        }
    }

    func stop() {
        if busy { stopFlag = true; message = "Breche ab ..." }
    }

    func reloadFiles() {
        let fm = FileManager.default
        let list = (try? fm.contentsOfDirectory(at: PrinterScanModel.scanDir, includingPropertiesForKeys: [.contentModificationDateKey])) ?? []
        files = list.filter { !$0.lastPathComponent.hasPrefix(".") }.sorted {
            let a = (try? $0.resourceValues(forKeys: [.contentModificationDateKey]).contentModificationDate) ?? .distantPast
            let b = (try? $1.resourceValues(forKeys: [.contentModificationDateKey]).contentModificationDate) ?? .distantPast
            return a > b
        }
        if DeviceModel.demoMode && files.isEmpty {
            files = [PrinterScanModel.scanDir.appendingPathComponent("Scan_20261209_101512.pdf"),
                     PrinterScanModel.scanDir.appendingPathComponent("Rechnung_20261208_163004.pdf")]
        }
    }

    func delete(_ u: URL) {
        try? FileManager.default.removeItem(at: u)
        reloadFiles()
    }

    // ---- Web Config ----
    private var wcBase: String {
        if !wcLoginPage.isEmpty, let u = URL(string: wcLoginPage), let h = u.host, let s = u.scheme {
            return "\(s)://\(h)" + (u.port.map { ":\($0)" } ?? "")
        }
        return "\(PrinterProto.scheme(owner.settings.webScheme))://\(owner.host)"
    }

    func wcSearch() {
        if DeviceModel.demoMode { wcSelected = 0; wcMessage = "4 Scan-Seiten gefunden (Demo)."; return }
        guard !wcBusy else { return }
        wcBusy = true
        wcMessage = "Admin-Anmeldung ..."
        let s = owner.settings
        let host = owner.host
        Task {
            defer { wcBusy = false }
            let http = HTTPClient()
            http.noProxy = true
            var base = "\(PrinterProto.scheme(s.webScheme))://\(host)"
            var res = await WebCfg.login(http, base: base, password: s.adminPassword, user: s.adminUser, timeout: timeout)
            if !res.0 && PrinterProto.scheme(s.webScheme) == "http" {
                let alt = "https://\(host)"
                let r2 = await WebCfg.login(http, base: alt, password: s.adminPassword, user: s.adminUser, timeout: timeout)
                if r2.0 { res = r2; base = alt }
            }
            wcLoggedIn = res.0
            guard res.0 else { wcMessage = res.1; return }
            wcHTTP = http
            wcLoginPage = res.2
            wcMessage = "Angemeldet - durchsuche die Web Config nach Scan-Seiten ..."
            let (pages, n) = await WebCfg.findScanPages(http, base: wcBase, start: res.2.isEmpty ? nil : res.2, timeout: timeout)
            wcPages = pages
            wcSelected = 0
            if pages.isEmpty {
                wcMessage = "Keine Scan-Seite mit Formular gefunden (\(n) Seiten geprüft)."
                wcRows = []
            } else {
                wcMessage = "\(pages.count) Scan-Seiten gefunden (\(n) Seiten geprüft)."
                wcLoad()
            }
            owner.addLog("Web Config: \(pages.count) Scan-Seiten")
        }
    }

    func wcLoad() {
        if DeviceModel.demoMode { loadDemoRows(); return }
        guard let http = wcHTTP, wcSelected >= 0, wcSelected < wcPages.count else {
            wcMessage = "Erst „Scan-Seiten suchen“."; return
        }
        let url = wcPages[wcSelected].0
        wcBusy = true
        wcMessage = "Lade Seite ..."
        Task {
            defer { wcBusy = false }
            do {
                let (html, real, _) = try await WebCfg.get(http, url, timeout: timeout + 2)
                let forms = WebCfg.editForms(html)
                guard let f = forms.max(by: { $0.fields.count < $1.fields.count }) else {
                    wcRows = []; wcForm = nil
                    wcMessage = "Seite hat kein änderbares Formular."
                    return
                }
                wcURL = real
                wcForm = f
                wcRows = PrinterScanModel.rows(f)
                wcMessage = "\(wcRows.count) Einstellungen auf \(wcPages[wcSelected].1)"
            } catch {
                wcMessage = "Nicht ladbar: \(DeviceModel.describe(error))"
            }
        }
    }

    static func rows(_ f: WCForm) -> [WCRow] {
        var out: [WCRow] = []
        var radios = Set<String>()
        for fl in f.fields where !fl.name.isEmpty {
            switch fl.kind {
            case "hidden", "submit", "button", "image", "reset", "file":
                continue
            case "checkbox":
                out.append(WCRow(kind: "checkbox", name: fl.name, label: fl.label.isEmpty ? fl.name : fl.label, value: "",
                                 on: fl.checked, boxValue: fl.value, options: [], disabled: fl.disabled))
            case "select":
                let opts = fl.options.map { WCOption(text: $0.text.isEmpty ? $0.value : $0.text, value: $0.value, selected: $0.selected) }
                out.append(WCRow(kind: "select", name: fl.name, label: fl.label.isEmpty ? fl.name : fl.label, value: fl.value,
                                 on: false, boxValue: "", options: opts, disabled: fl.disabled))
            case "radio":
                if radios.contains(fl.name) { continue }
                radios.insert(fl.name)
                let grp = f.fields.filter { $0.kind == "radio" && $0.name == fl.name }
                let cur = grp.first(where: { $0.checked }) ?? grp[0]
                let opts = grp.map { WCOption(text: $0.after.isEmpty ? $0.value : $0.after, value: $0.value, selected: $0.checked) }
                out.append(WCRow(kind: "radio", name: fl.name, label: fl.label.isEmpty ? fl.name : fl.label, value: cur.value,
                                 on: false, boxValue: "", options: opts, disabled: fl.disabled))
            default:
                out.append(WCRow(kind: fl.kind == "password" ? "password" : "txt", name: fl.name,
                                 label: fl.label.isEmpty ? fl.name : fl.label, value: fl.value, on: false,
                                 boxValue: "", options: [], disabled: fl.disabled))
            }
        }
        return out
    }

    func wcApply() {
        if DeviceModel.demoMode { wcMessage = "Übernommen (Demo)."; return }
        guard let http = wcHTTP, let form = wcForm else { wcMessage = "Erst eine Seite laden."; return }
        // Formular wie im Browser zusammenbauen (alle anderen Felder bleiben wie geladen)
        var pairs: [(String, String)] = []
        let byName = Dictionary(wcRows.map { ($0.kind == "checkbox" ? "\($0.name)\u{1}\($0.boxValue)" : $0.name, $0) },
                                uniquingKeysWith: { a, _ in a })
        for f in form.fields where !f.name.isEmpty && !f.disabled {
            switch f.kind {
            case "checkbox":
                let on = byName["\(f.name)\u{1}\(f.value)"]?.on ?? f.checked
                if on { pairs.append((f.name, f.value.isEmpty ? "on" : f.value)) }
            case "radio":
                if let r = byName[f.name] {
                    if r.value == f.value { pairs.append((f.name, f.value)) }
                } else if f.checked { pairs.append((f.name, f.value)) }
            case "select":
                pairs.append((f.name, byName[f.name]?.value ?? f.value))
            case "submit", "button", "image", "reset":
                continue
            default:
                pairs.append((f.name, byName[f.name]?.value ?? f.value))
            }
        }
        if let sb = form.fields.first(where: { $0.kind == "submit" && !$0.name.isEmpty }) { pairs.append((sb.name, sb.value)) }
        wcBusy = true
        wcMessage = "Schreibe Einstellungen ..."
        let page = wcURL
        Task {
            defer { wcBusy = false }
            do {
                let (html, real, code) = try await WebCfg.send(http, page: page, form: form, pairs: pairs, timeout: timeout + 5)
                var msg = "HTTP \(code)"
                var ok = code < 400
                if let conf = WebCfg.parse(html).forms.first(where: { WebCfg.isConfirm($0) }) {
                    var cp: [(String, String)] = conf.fields.filter { $0.kind == "hidden" && !$0.name.isEmpty }.map { ($0.name, $0.value) }
                    if let sb = conf.fields.first(where: { $0.kind == "submit" && !$0.name.isEmpty }) { cp.append((sb.name, sb.value)) }
                    let (_, _, c2) = try await WebCfg.send(http, page: real, form: conf, pairs: cp, timeout: timeout + 5)
                    msg += ", Bestätigung HTTP \(c2)"
                    ok = ok && c2 < 400
                }
                wcMessage = ok ? "Übernommen (\(msg)) - Seite neu geladen." : "NICHT übernommen (\(msg))."
                owner.addLog("Scan-Einstellungen Web Config: \(msg)", error: !ok)
                if ok { wcLoad() }
            } catch {
                wcMessage = "NICHT übernommen: \(DeviceModel.describe(error))"
            }
        }
    }

    // ---- Demo (Handbuch-Bilder) ----
    func loadDemo() {
        if let c = try? Escl.parseCaps(Data(Escl.demoXML.utf8)) { caps = c }
        base = "http://192.168.1.154/eSCL"
        opts = ScanOptions()
        opts.colorSpace = "sRGB"
        for (k, a) in caps.adjust { opts.adjust[k] = a.normal }
        opts.adjust["Brightness"] = 10
        scannerState = "Bereit, Einzug: Vorlage eingelegt"
        message = "Fähigkeiten geladen (http://192.168.1.154/eSCL) - 3 Quellen."
        wcLoggedIn = true
        wcPages = [("http://192.168.1.154/PRESENTATION/ADVANCED/NWS_SCAN/TOP", "Netzwerkscan"),
                   ("http://192.168.1.154/PRESENTATION/ADVANCED/WSD_SCAN/TOP", "WSD-Scan"),
                   ("http://192.168.1.154/PRESENTATION/ADVANCED/DCP/TOP", "Document Capture Pro"),
                   ("http://192.168.1.154/PRESENTATION/ADVANCED/CONTACT/TOP", "Kontakte")]
        wcMessage = "4 Scan-Seiten gefunden (38 Seiten geprüft)."
        loadDemoRows()
    }

    private func loadDemoRows() {
        wcRows = [
            WCRow(kind: "checkbox", name: "EPSCAN", label: "EPSON Scan", value: "", on: true, boxValue: "1", options: [], disabled: false),
            WCRow(kind: "txt", name: "DEVNAME", label: "Gerätename", value: "EPSON-WF7830", on: false, boxValue: "", options: [], disabled: false),
            WCRow(kind: "txt", name: "LOCATION", label: "Standort", value: "Studio", on: false, boxValue: "", options: [], disabled: false),
            WCRow(kind: "select", name: "WSD", label: "WSD-Scan", value: "1", on: false, boxValue: "",
                  options: [WCOption(text: "Aktivieren", value: "1", selected: true), WCOption(text: "Deaktivieren", value: "0", selected: false)], disabled: false),
            WCRow(kind: "radio", name: "DCP", label: "Document Capture Pro", value: "on", on: false, boxValue: "",
                  options: [WCOption(text: "Client-Modus", value: "on", selected: true), WCOption(text: "Server-Modus", value: "srv", selected: false)], disabled: false)
        ]
        if wcSelected < wcPages.count { wcMessage = "\(wcRows.count) Einstellungen auf \(wcPages[wcSelected].1)" }
    }
}

// ---------------------------------------------------------------------------
// Ansichten
// ---------------------------------------------------------------------------
struct PrinterScanView: View {
    @ObservedObject var model: PrinterModel
    @ObservedObject var scan: PrinterScanModel
    @State private var showWeb = false

    init(model: PrinterModel) {
        _model = ObservedObject(wrappedValue: model)
        _scan = ObservedObject(wrappedValue: model.scan)
    }

    private var src: EsclSource { scan.source }

    private func bind<T>(_ kp: WritableKeyPath<ScanOptions, T>) -> Binding<T> {
        Binding(get: { scan.opts[keyPath: kp] }, set: { scan.opts[keyPath: kp] = $0; scan.fixOptions(); scan.save() })
    }

    var body: some View {
        List {
            infoSection
            settingsSection
            adjustSection
            outputSection
            actionSection
            filesSection
            Section {
                NavigationLink {
                    PrinterWebScanView(scan: scan)
                } label: {
                    Label("Scan-Einstellungen im Gerät (Web Config)", systemImage: "gearshape.2")
                }
            } footer: {
                Text("Netzwerkscan, WSD-Scan, Document Capture Pro, Kontakte / Ziele, Voreinstellungen für Scan in Netzwerkordner / E-Mail / Cloud - jede Seite mit allen Feldern, als Admin.")
            }
        }
        .navigationTitle("Scan-Einstellungen")
        .navigationBarTitleDisplayMode(.inline)
        .navigationDestination(isPresented: $showWeb) { PrinterWebScanView(scan: scan) }
        .quickLookPreview($scan.preview, in: scan.files)
        .onAppear {
            scan.fixOptions()
            scan.reloadFiles()
            if DeviceModel.launchArg("-scanweb") != nil { showWeb = true }
            if DeviceModel.demoMode, let n = Int(DeviceModel.launchArg("-scrollPage") ?? "") {
                DemoScroll.scroll(page: n)
            }
        }
    }

    private var infoSection: some View {
        Section {
            ValueRow(label: "Modell", value: scan.caps.model.isEmpty ? (scan.caps.fallback ? "– (Standardwerte)" : "–") : scan.caps.model)
            ValueRow(label: "eSCL-Version", value: scan.caps.version)
            ValueRow(label: "Quellen", value: scan.caps.order.map { Escl.srcText[$0] ?? $0 }.joined(separator: ", "))
            if let p = scan.caps.sources["Platen"] ?? scan.caps.sources.values.first {
                ValueRow(label: "Max. Fläche", value: String(format: "%.0f x %.0f mm", Double(p.maxW) / Escl.perMM, Double(p.maxH) / Escl.perMM))
                if !p.optical.isEmpty { ValueRow(label: "Optisch", value: p.optical) }
            }
            if scan.caps.hasAdf {
                ValueRow(label: "Einzug (ADF)", value: (scan.caps.adfCapacity.isEmpty ? "vorhanden" : "\(scan.caps.adfCapacity) Blatt")
                         + (scan.caps.sources["FeederDuplex"] != nil ? ", beidseitig" : ""))
            }
            ValueRow(label: "Scannerstatus", value: scan.scannerState)
            Button {
                scan.loadCaps()
            } label: {
                Label("Fähigkeiten laden", systemImage: "arrow.down.doc")
            }
            Button {
                scan.readStatus()
            } label: {
                Label("Scannerstatus lesen", systemImage: "arrow.clockwise")
            }
            if !scan.message.isEmpty {
                Text(scan.message).font(.footnote.weight(.semibold)).foregroundStyle(.blue)
            }
        } header: {
            Text("Scanner (eSCL / AirScan)")
        } footer: {
            Text("Liest aus dem Drucker, was der Scanner kann. Unten wird nur angeboten, was das Gerät meldet.")
        }
    }

    private var settingsSection: some View {
        Section {
            Picker("Quelle", selection: bind(\.source)) {
                ForEach(scan.caps.order, id: \.self) { Text(Escl.srcText[$0] ?? $0).tag($0) }
            }
            if !src.intents.isEmpty {
                Picker("Art der Vorlage", selection: bind(\.intent)) {
                    ForEach(src.intents, id: \.self) { Text(Escl.intentText[$0] ?? $0).tag($0) }
                }
            }
            Picker("Farbmodus", selection: bind(\.color)) {
                ForEach(src.colors, id: \.self) { Text(Escl.colorText[$0] ?? $0).tag($0) }
            }
            Picker("Auflösung", selection: bind(\.res)) {
                ForEach(src.res, id: \.self) { Text($0.text).tag($0.key) }
            }
            Picker("Dateiformat", selection: bind(\.format)) {
                ForEach(src.formats, id: \.self) { Text(Escl.fmtText[$0] ?? $0).tag($0) }
            }
            Picker("Größe", selection: bind(\.paper)) {
                ForEach(Escl.papers.map { $0.0 }, id: \.self) { Text($0).tag($0) }
            }
            if scan.opts.paper == Escl.customPaper {
                FieldRow(label: "Breite (mm)", text: bind(\.customW), placeholder: "210", keyboard: .decimalPad)
                FieldRow(label: "Höhe (mm)", text: bind(\.customH), placeholder: "297", keyboard: .decimalPad)
            }
            FieldRow(label: "Versatz links (mm)", text: bind(\.offX), placeholder: "0", keyboard: .decimalPad)
            FieldRow(label: "Versatz oben (mm)", text: bind(\.offY), placeholder: "0", keyboard: .decimalPad)
            if !src.colorSpaces.isEmpty {
                Picker("Farbraum", selection: bind(\.colorSpace)) {
                    ForEach(src.colorSpaces, id: \.self) { Text($0).tag($0) }
                }
            }
            if !src.binary.isEmpty && scan.opts.color == "BlackAndWhite1" {
                Picker("Schwarzweiß-Wiedergabe", selection: bind(\.binary)) {
                    ForEach(src.binary, id: \.self) { Text(Escl.binaryText[$0] ?? $0).tag($0) }
                }
            }
        } header: {
            Text("Scan-Einstellungen")
        } footer: {
            Text(String(format: "Scanfläche dieser Quelle: %.0f x %.0f mm. Alle Werte werden gespeichert.",
                        Double(src.maxW) / Escl.perMM, Double(src.maxH) / Escl.perMM))
        }
    }

    @ViewBuilder
    private var adjustSection: some View {
        let keys: [String] = Escl.adj.map { $0.0 }.filter { scan.caps.adjust[$0] != nil && !($0 == "Threshold" && scan.opts.color != "BlackAndWhite1") }
        if !keys.isEmpty || scan.caps.blank || scan.caps.blankRemove {
            Section {
                ForEach(keys, id: \.self) { key in
                    if let a = scan.caps.adjust[key] {
                        VStack(alignment: .leading, spacing: 4) {
                            HStack {
                                Text(Escl.adjName(key))
                                Spacer()
                                Text("\(scan.opts.adjust[key] ?? a.normal)").monospacedDigit().foregroundStyle(.secondary)
                            }
                            Slider(value: Binding(get: { Double(scan.opts.adjust[key] ?? a.normal) },
                                                  set: { scan.opts.adjust[key] = Int($0.rounded()) }),
                                   in: Double(a.min)...Double(max(a.max, a.min + 1)), step: Double(a.step),
                                   onEditingChanged: { if !$0 { scan.save() } })
                            Text("Normal \(a.normal)  (\(a.min) … \(a.max))").font(.caption2).foregroundStyle(.secondary)
                        }
                    }
                }
                if scan.caps.blank {
                    Toggle("Leerseiten erkennen", isOn: bind(\.blank))
                }
                if scan.caps.blankRemove {
                    Toggle("Leerseiten entfernen", isOn: bind(\.blankRemove))
                }
            } header: {
                Text("Bildregler")
            }
        }
    }

    private var outputSection: some View {
        Section {
            FieldRow(label: "Dateiname beginnt mit", text: bind(\.prefix), placeholder: "Scan")
            Toggle("Mehrere Seiten zu einer PDF", isOn: bind(\.mergePDF))
            Button("Standardwerte") { scan.defaults() }
        } header: {
            Text("Ablage")
        } footer: {
            Text("Scans liegen in der App (Dateien-App: Auf meinem iPhone › Studio › Scans) und lassen sich teilen.")
        }
    }

    private var actionSection: some View {
        Section {
            TileGrid {
                ActionTile(title: scan.busy ? "Scannt ..." : "Scannen", symbol: "doc.viewfinder", tint: .blue,
                           disabled: scan.busy) { scan.scan() }
                ActionTile(title: "Abbrechen", symbol: "xmark.octagon", tint: .red, disabled: !scan.busy) { scan.stop() }
            }
        }
    }

    private var filesSection: some View {
        Section {
            if scan.files.isEmpty {
                Text("Noch keine Scans").foregroundStyle(.secondary)
            }
            ForEach(scan.files.prefix(30), id: \.self) { u in
                HStack {
                    Button {
                        scan.preview = u
                    } label: {
                        Label(u.lastPathComponent, systemImage: u.pathExtension == "pdf" ? "doc.richtext" : "photo")
                            .lineLimit(1)
                    }
                    Spacer()
                    ShareLink(item: u) { Image(systemName: "square.and.arrow.up") }
                        .buttonStyle(.borderless)
                }
                .swipeActions {
                    Button(role: .destructive) { scan.delete(u) } label: { Label("Löschen", systemImage: "trash") }
                }
            }
        } header: {
            Text("Letzte Scans")
        }
    }
}

struct PrinterWebScanView: View {
    @ObservedObject var scan: PrinterScanModel
    @State private var confirm = false

    var body: some View {
        List {
            Section {
                Button {
                    scan.wcSearch()
                } label: {
                    Label("Scan-Seiten suchen", systemImage: "magnifyingglass")
                }
                .disabled(scan.wcBusy)
                if !scan.wcPages.isEmpty {
                    Picker("Seite", selection: Binding(get: { scan.wcSelected }, set: { scan.wcSelected = $0; scan.wcLoad() })) {
                        ForEach(scan.wcPages.indices, id: \.self) { i in Text(scan.wcPages[i].1).tag(i) }
                    }
                }
                if !scan.wcMessage.isEmpty {
                    Text(scan.wcMessage).font(.footnote.weight(.semibold)).foregroundStyle(.blue)
                }
            } header: {
                Text("Web Config (Admin)")
            } footer: {
                Text("Meldet sich mit dem Admin-Kennwort aus den Drucker-Einstellungen an und sucht alle Seiten zum Scannen.")
            }
            if !scan.wcRows.isEmpty {
                Section {
                    ForEach($scan.wcRows) { $r in
                        row($r)
                    }
                } header: {
                    Text(scan.wcSelected < scan.wcPages.count ? scan.wcPages[scan.wcSelected].1 : "Einstellungen")
                }
                Section {
                    Button {
                        confirm = true
                    } label: {
                        Label("Übernehmen", systemImage: "checkmark.circle")
                    }
                    .disabled(scan.wcBusy)
                    Button {
                        scan.wcLoad()
                    } label: {
                        Label("Seite neu laden", systemImage: "arrow.clockwise")
                    }
                    .disabled(scan.wcBusy)
                }
            }
        }
        .navigationTitle("Scan-Einstellungen im Gerät")
        .navigationBarTitleDisplayMode(.inline)
        .alert("Einstellungen übernehmen?", isPresented: $confirm) {
            Button("Übernehmen") { scan.wcApply() }
            Button("Abbrechen", role: .cancel) {}
        } message: {
            Text("Geänderte Einstellungen dieser Seite jetzt in den Drucker schreiben?")
        }
    }

    @ViewBuilder
    private func row(_ r: Binding<WCRow>) -> some View {
        let v = r.wrappedValue
        switch v.kind {
        case "checkbox":
            Toggle(v.label, isOn: r.on).disabled(v.disabled)
        case "select", "radio":
            Picker(v.label, selection: r.value) {
                ForEach(v.options, id: \.self) { o in Text(o.text).tag(o.value) }
            }
            .disabled(v.disabled)
        case "password":
            FieldRow(label: v.label, text: r.value, placeholder: "unverändert", secure: true)
        default:
            FieldRow(label: v.label, text: r.value, placeholder: "")
        }
    }
}
