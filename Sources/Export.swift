// ===========================================================================
//  Export.swift - PA AV Toolbox iOS v2.1.0
//  Autor: T. Pfeiffer
//  Tabellen als CSV (Excel) oder PDF; Kopfzeile auf jeder PDF-Seite
// ===========================================================================
import SwiftUI
import UIKit

struct ExportData {
    var name: String
    var title: String
    var heads: [String]
    var widths: [CGFloat]
    var rows: [[String]]

    static func devices(_ list: [Device], name: String, title: String) -> ExportData {
        let rows = list.map { d -> [String] in
            let label = Labels.shared.get(d.ip)
            var info = d.info
            if !d.mark.isEmpty { info.insert(d.mark, at: 0) }
            let both = [label, d.name].filter { !$0.isEmpty }.joined(separator: " / ")
            return [d.ip, both, d.vendor, d.model, d.firmware, d.mac, d.portsText, info.joined(separator: "; ")]
        }
        return ExportData(name: name, title: title,
                          heads: ["IP-Adresse", "Name", "Hersteller", "Modell", "Firmware", "MAC", "Ports", "Hinweise"],
                          widths: [1.5, 1.8, 1.3, 1.6, 1.1, 1.6, 3.2, 3.6], rows: rows)
    }

    func columns(_ keep: Set<Int>) -> ExportData {
        let idx = heads.indices.filter { keep.contains($0) }
        return ExportData(name: name, title: title, heads: idx.map { heads[$0] }, widths: idx.map { widths[$0] },
                          rows: rows.map { r in idx.map { $0 < r.count ? r[$0] : "" } })
    }

    func csv() -> URL? {
        return Txt.writeCSV(name: "\(name)_\(Txt.stamp()).csv", title: title, headers: heads, rows: rows)
    }

    /// A4 quer
    func pdf() -> URL? {
        let page = CGRect(x: 0, y: 0, width: 842, height: 595)
        let margin: CGFloat = 28
        let sum = max(0.1, widths.reduce(0, +))
        let cols = widths.map { $0 / sum * (page.width - 2 * margin) }
        let font = UIFont.systemFont(ofSize: 8)
        let bold = UIFont.boldSystemFont(ofSize: 8)
        let house = UIColor(red: 0.235, green: 0.282, blue: 0.376, alpha: 1)
        let pad: CGFloat = 3
        let bottom = page.height - 34

        func height(_ s: String, _ w: CGFloat, _ f: UIFont) -> CGFloat {
            let r = (s as NSString).boundingRect(with: CGSize(width: w - 2 * pad, height: 5000),
                                                 options: [.usesLineFragmentOrigin, .usesFontLeading],
                                                 attributes: [.font: f], context: nil)
            return ceil(r.height)
        }
        func draw(_ cells: [String], y: CGFloat, h: CGFloat, f: UIFont, color: UIColor, fill: UIColor?) {
            if let c = fill {
                c.setFill()
                UIRectFill(CGRect(x: margin, y: y, width: page.width - 2 * margin, height: h))
            }
            var x = margin
            for i in 0..<cols.count {
                let s = i < cells.count ? cells[i] : ""
                (s as NSString).draw(with: CGRect(x: x + pad, y: y + pad, width: cols[i] - 2 * pad, height: h - pad),
                                     options: [.usesLineFragmentOrigin, .usesFontLeading, .truncatesLastVisibleLine],
                                     attributes: [.font: f, .foregroundColor: color], context: nil)
                x += cols[i]
            }
        }
        let data = UIGraphicsPDFRenderer(bounds: page).pdfData { ctx in
            var y: CGFloat = 0
            var no = 0
            func begin() {
                ctx.beginPage()
                no += 1
                (title as NSString).draw(at: CGPoint(x: margin, y: 22),
                                         withAttributes: [.font: UIFont.boldSystemFont(ofSize: 12), .foregroundColor: house])
                let foot = "\(AppInfo.name) \(AppInfo.version) - T. Pfeiffer - Seite \(no)"
                (foot as NSString).draw(at: CGPoint(x: margin, y: page.height - 24),
                                        withAttributes: [.font: font, .foregroundColor: UIColor.gray])
                y = 46
                draw(heads, y: y, h: 18, f: bold, color: .white, fill: house)
                y += 18
            }
            begin()
            for (n, r) in rows.enumerated() {
                var h: CGFloat = 0
                for i in 0..<cols.count { h = max(h, height(i < r.count ? r[i] : "", cols[i], font)) }
                h = min(h + 2 * pad, bottom - 64)
                if y + h > bottom { begin() }
                draw(r, y: y, h: h, f: font, color: .black, fill: n % 2 == 1 ? UIColor(white: 0.95, alpha: 1) : nil)
                y += h
            }
        }
        let url = FileManager.default.temporaryDirectory.appendingPathComponent("\(name)_\(Txt.stamp()).pdf")
        do {
            try data.write(to: url)
            return url
        } catch { return nil }
    }
}

struct ExportSheet: View {
    let data: ExportData
    @Environment(\.dismiss) private var dismiss
    @State private var off: Set<Int> = []
    @State private var asPDF = false
    @State private var url: URL?

    private var keep: Set<Int> { Set(data.heads.indices).subtracting(off) }

    var body: some View {
        NavigationStack {
            Form { Group {
                Section {
                    Picker("Format", selection: $asPDF) {
                        Text("Excel (CSV)").tag(false)
                        Text("PDF").tag(true)
                    }
                    .pickerStyle(.segmented)
                }
                Section {
                    ForEach(data.heads.indices, id: \.self) { i in
                        Toggle(data.heads[i], isOn: Binding(
                            get: { !off.contains(i) },
                            set: { v in
                                if v { off.remove(i) } else { off.insert(i) }
                                url = nil
                            }))
                    }
                } header: {
                    Text("Spalten")
                } footer: {
                    Text("\(data.rows.count) Zeilen")
                }
                Section {
                    Button("Alle Spalten") { off = []; url = nil }
                    Button("Keine Spalte") { off = Set(data.heads.indices); url = nil }
                }
                Section {
                    if let u = url {
                        ShareLink(item: u) { Label("Teilen / sichern", systemImage: "square.and.arrow.up") }
                    } else {
                        Button {
                            let d = data.columns(keep)
                            url = asPDF ? d.pdf() : d.csv()
                        } label: {
                            Label("Datei erstellen", systemImage: "doc.badge.plus")
                        }
                        .disabled(keep.isEmpty)
                    }
                }
            }.listRowBackground(Color.paPanel) }.paList()
            .onChange(of: asPDF) { _ in url = nil }
            .navigationTitle("Speichern")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Schließen") { dismiss() } }
            }
        }
    }
}
