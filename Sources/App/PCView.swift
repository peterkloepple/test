// ===========================================================================
//  PCView.swift - Studio Control iOS v1.6.0
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//
//  Seite "Studio-PC": zeigt alles, was das Windows-Programm kann, direkt in
//  der App - Szenen, Endstufen mit Pegelanzeige, Kamera, Funktionen und
//  Werkzeuge je Geraet. Die App findet den PC selbst im WLAN; gekoppelt wird
//  einmal mit der 6-stelligen PIN des Programms (kein QR-Code).
// ===========================================================================
import SwiftUI
import WebKit

struct PCWeb: UIViewRepresentable {
    let url: URL
    @Binding var reload: Int

    func makeCoordinator() -> Coordinator { Coordinator() }

    func makeUIView(context: Context) -> WKWebView {
        let cfg = WKWebViewConfiguration()
        cfg.allowsInlineMediaPlayback = true
        let w = WKWebView(frame: .zero, configuration: cfg)
        w.uiDelegate = context.coordinator
        w.isOpaque = false
        w.backgroundColor = .black
        w.scrollView.backgroundColor = .black
        context.coordinator.last = reload
        w.load(URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 8))
        return w
    }

    func updateUIView(_ w: WKWebView, context: Context) {
        if context.coordinator.last != reload {
            context.coordinator.last = reload
            w.load(URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 8))
        }
    }

    final class Coordinator: NSObject, WKUIDelegate {
        var last = 0

        private func top() -> UIViewController? {
            let scenes = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
            var vc = scenes.flatMap { $0.windows }.first(where: { $0.isKeyWindow })?.rootViewController
            while let p = vc?.presentedViewController { vc = p }
            return vc
        }

        // Rueckfragen des Programms ("Wirklich ausfuehren?")
        func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                     initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
            guard let vc = top() else {
                completionHandler(false)
                return
            }
            let a = UIAlertController(title: "Studio", message: message, preferredStyle: .alert)
            a.addAction(UIAlertAction(title: "Abbrechen", style: .cancel) { _ in completionHandler(false) })
            a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(true) })
            vc.present(a, animated: true)
        }

        func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                     initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
            guard let vc = top() else {
                completionHandler()
                return
            }
            let a = UIAlertController(title: "Studio", message: message, preferredStyle: .alert)
            a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler() })
            vc.present(a, animated: true)
        }
    }
}

struct PCView: View {
    @EnvironmentObject var updates: UpdateCenter
    @AppStorage("pc.code") private var code: String = ""
    @State private var pin: String = ""
    @State private var msg: String = ""
    @State private var busy = false
    @State private var reload = 0

    var body: some View {
        Group {
            if updates.pcAddress.isEmpty {
                searchView
            } else if code.isEmpty {
                pairView
            } else if let u = URL(string: "http://\(updates.pcAddress)/?k=\(code)") {
                PCWeb(url: u, reload: $reload)
                    .ignoresSafeArea(edges: .bottom)
            } else {
                Text("Adresse des PCs ist ungültig.")
            }
        }
        .background(Color.black)
        .navigationTitle("Studio-PC")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                Menu {
                    Button {
                        reload += 1
                    } label: {
                        Label("Neu laden", systemImage: "arrow.clockwise")
                    }
                    Button {
                        Task { await updates.searchPC() }
                    } label: {
                        Label("PC neu suchen", systemImage: "magnifyingglass")
                    }
                    Button(role: .destructive) {
                        code = ""
                    } label: {
                        Label("Neu koppeln", systemImage: "link.badge.plus")
                    }
                } label: {
                    Image(systemName: "ellipsis.circle")
                }
            }
        }
    }

    private var searchView: some View {
        VStack(spacing: 16) {
            if updates.searching {
                ProgressView()
                Text("Suche die Studio Control App im WLAN ...")
            } else {
                Image(systemName: "desktopcomputer").font(.system(size: 44)).foregroundColor(.secondary)
                Text("Das Windows-Programm wurde nicht gefunden.")
                Text("Am PC die Studio Control App starten, auf der Seite Handy-App den Server einschalten und das iPhone ins selbe WLAN bringen.")
                    .font(.footnote).foregroundColor(.secondary).multilineTextAlignment(.center)
                Button("Erneut suchen") {
                    Task { await updates.searchPC() }
                }
                .buttonStyle(.borderedProminent)
            }
        }
        .padding(24)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .task {
            if updates.pcAddress.isEmpty && !updates.searching {
                await updates.searchPC(quiet: true)
            }
        }
    }

    private var pairView: some View {
        VStack(spacing: 16) {
            Image(systemName: "lock.shield").font(.system(size: 44)).foregroundColor(.accentColor)
            Text("Mit dem Programm koppeln").font(.title3.bold())
            Text("PC gefunden: \(updates.pcAddress)\nEinmal die 6-stellige PIN der Studio Control App eingeben.")
                .font(.footnote).foregroundColor(.secondary).multilineTextAlignment(.center)
            SecureField("PIN", text: $pin)
                .keyboardType(.numberPad)
                .textContentType(.oneTimeCode)
                .multilineTextAlignment(.center)
                .font(.title2)
                .padding(10)
                .background(Color(.secondarySystemBackground))
                .cornerRadius(10)
                .frame(maxWidth: 200)
            Button {
                Task { await pair() }
            } label: {
                if busy {
                    ProgressView()
                } else {
                    Text("Koppeln")
                }
            }
            .buttonStyle(.borderedProminent)
            .disabled(busy || pin.count != 6)
            if !msg.isEmpty {
                Text(msg).font(.footnote).foregroundColor(.orange).multilineTextAlignment(.center)
            }
        }
        .padding(24)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private func pair() async {
        guard let u = URL(string: "http://\(updates.pcAddress)/api/pair") else { return }
        busy = true
        msg = ""
        defer { busy = false }
        var req = URLRequest(url: u, timeoutInterval: 8)
        req.httpMethod = "POST"
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try? JSONSerialization.data(withJSONObject: ["pin": pin])
        do {
            let (data, _) = try await URLSession.shared.data(for: req)
            let obj = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any]
            if let c = obj?["code"] as? String, !c.isEmpty {
                pin = ""
                code = c
            } else if let r = obj?["r"] as? String {
                msg = r
                pin = ""
            } else if let e = obj?["err"] as? String {
                msg = e
            } else {
                msg = "Das Programm am PC ist zu alt. Bitte die Studio Control App auf 1.33.1 oder neuer aktualisieren."
            }
        } catch {
            msg = "Keine Verbindung zum PC: \(error.localizedDescription)"
        }
    }
}
