// ===========================================================================
//  HandbookView.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
//  Zeigt Handbuch und Lizenzvertrag (PDF im App-Paket) mit PDFKit an:
//  Blaettern, Zoomen, Inhaltsverzeichnis-Links, Teilen/Sichern.
// ===========================================================================
import SwiftUI
import PDFKit

struct PDFKitView: UIViewRepresentable {
    let url: URL

    func makeUIView(context: Context) -> PDFView {
        let v = PDFView()
        v.autoScales = true
        v.displayMode = .singlePageContinuous
        v.displayDirection = .vertical
        v.backgroundColor = UIColor.systemGroupedBackground
        v.document = PDFDocument(url: url)
        return v
    }

    func updateUIView(_ uiView: PDFView, context: Context) {}
}

struct PDFScreen: View {
    let resource: String
    let title: String

    private var url: URL? { Bundle.main.url(forResource: resource, withExtension: "pdf") }

    var body: some View {
        Group {
            if let u = url {
                PDFKitView(url: u).ignoresSafeArea(edges: .bottom)
            } else {
                Text("\(title) fehlt im App-Paket").foregroundColor(.secondary)
            }
        }
        .navigationTitle(title)
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                if let u = url { ShareLink(item: u) { Image(systemName: "square.and.arrow.up") } }
            }
        }
    }
}
