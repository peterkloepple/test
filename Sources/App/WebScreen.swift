// ===========================================================================
//  WebScreen.swift - PA CAD iOS - Oberflaeche vom PC in einem WKWebView
//  Autor: T. Pfeiffer
//
//  Bruecke zur Seite (window.webkit.messageHandlers.pa):
//    settings  Fenster "App und Verbindung" oeffnen (Knopf "App" oben rechts)
//  Zeichnung als PDF und 3D-Modell (STEP, STL) gehen in einem eigenen Blatt auf
//  und lassen sich dort sichern oder teilen.
// ===========================================================================
import SwiftUI
import UIKit
import WebKit
import SafariServices

struct WebScreen: UIViewRepresentable {
    let app: AppState

    func makeCoordinator() -> Coordinator {
        Coordinator(app: app)
    }

    func makeUIView(context: Context) -> WKWebView {
        let cfg = WKWebViewConfiguration()
        cfg.allowsInlineMediaPlayback = true
        cfg.preferences.javaScriptCanOpenWindowsAutomatically = true
        cfg.userContentController.add(context.coordinator, name: "pa")
        cfg.applicationNameForUserAgent = "PACADApp/\(APP_VERSION) (Build \(APP_BUILD))"
        let web = WKWebView(frame: .zero, configuration: cfg)
        web.navigationDelegate = context.coordinator
        web.uiDelegate = context.coordinator
        web.isOpaque = false
        web.backgroundColor = UIColor(red: 0.106, green: 0.125, blue: 0.169, alpha: 1)
        web.scrollView.backgroundColor = web.backgroundColor
        web.scrollView.contentInsetAdjustmentBehavior = .never
        web.scrollView.bounces = false
        web.allowsLinkPreview = false
        context.coordinator.web = web
        app.runJS = { [weak web] code in
            web?.evaluateJavaScript(code, completionHandler: nil)
        }
        if let u = URL(string: app.server) {
            web.load(URLRequest(url: u, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 10))
        }
        return web
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {
    }

    static func dismantleUIView(_ uiView: WKWebView, coordinator: Coordinator) {
        uiView.configuration.userContentController.removeScriptMessageHandler(forName: "pa")
    }

    final class Coordinator: NSObject, WKScriptMessageHandler, WKNavigationDelegate, WKUIDelegate {
        let app: AppState
        weak var web: WKWebView?

        init(app: AppState) {
            self.app = app
        }

        // ---- Nachrichten der Seite ----
        func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
            guard let body = message.body as? [String: Any], let cmd = body["cmd"] as? String else { return }
            switch cmd {
            case "settings":
                app.showSettings = true
            default:
                break
            }
        }

        // ---- Laden ----
        func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
            app.failed = nil
        }

        func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
            let e = error as NSError
            if e.code == NSURLErrorCancelled || e.code == 102 { return }       // abgebrochen: Datei-Blatt oder 403
            app.failed = error.localizedDescription
        }

        func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
            let e = error as NSError
            if e.code == NSURLErrorCancelled || e.code == 102 { return }
            app.failed = error.localizedDescription
        }

        func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            // Dateien (PDF, STEP, STL) und Verweise nach aussen gehen in einem eigenen Blatt auf
            if let u = navigationAction.request.url, navigationAction.targetFrame?.isMainFrame ?? true {
                let path = u.path.lowercased()
                let file = path.hasSuffix(".pdf") || path.hasSuffix(".step") || path.hasSuffix(".stl")
                if navigationAction.targetFrame == nil || file {
                    open(u)
                    decisionHandler(.cancel)
                    return
                }
            }
            decisionHandler(.allow)
        }

        func webView(_ webView: WKWebView, decidePolicyFor navigationResponse: WKNavigationResponse,
                     decisionHandler: @escaping (WKNavigationResponsePolicy) -> Void) {
            // 403 = der Zugriffscode am PC wurde neu vergeben
            if navigationResponse.isForMainFrame, let http = navigationResponse.response as? HTTPURLResponse, http.statusCode == 403 {
                app.failed = "Der Zugriffscode stimmt nicht mehr. Bitte neu verbinden und den QR-Code am PC scannen."
                decisionHandler(.cancel)
                return
            }
            decisionHandler(.allow)
        }

        func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                     for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
            if let u = navigationAction.request.url { open(u) }
            return nil
        }

        private func open(_ u: URL) {
            guard let scheme = u.scheme?.lowercased(), scheme == "http" || scheme == "https" else { return }
            let vc = SFSafariViewController(url: u)
            vc.preferredControlTintColor = UIColor(red: 0.039, green: 0.518, blue: 1, alpha: 1)
            top()?.present(vc, animated: true)
        }

        // ---- Meldungen der Seite (alert, confirm, prompt) ----
        func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                     initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
            let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
            a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler() })
            show(a) { completionHandler() }
        }

        func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                     initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
            let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
            a.addAction(UIAlertAction(title: "Abbrechen", style: .cancel) { _ in completionHandler(false) })
            a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(true) })
            show(a) { completionHandler(false) }
        }

        func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?,
                     initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) {
            let a = UIAlertController(title: nil, message: prompt, preferredStyle: .alert)
            a.addTextField { $0.text = defaultText }
            a.addAction(UIAlertAction(title: "Abbrechen", style: .cancel) { _ in completionHandler(nil) })
            a.addAction(UIAlertAction(title: "OK", style: .default) { _ in completionHandler(a.textFields?.first?.text) })
            show(a) { completionHandler(nil) }
        }

        private func show(_ a: UIAlertController, orElse: () -> Void) {
            if let t = top() {
                t.present(a, animated: true)
            } else {
                orElse()
            }
        }

        private func top() -> UIViewController? {
            let scenes = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
            var vc = scenes.flatMap { $0.windows }.first(where: { $0.isKeyWindow })?.rootViewController
            while let p = vc?.presentedViewController { vc = p }
            return vc
        }
    }
}
