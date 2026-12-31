// ===========================================================================
//  Kamera1.swift - Studio Control iOS - Kamera 1 (TP-Link Tapo TC65)
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//
//  Native Kamerasteuerung direkt vom iPhone, OHNE PC:
//    - Livebild als Schnappschuss-Folge ueber ONVIF (GetSnapshotUri, Port 2020)
//    - Schwenken/Neigen ueber ONVIF PTZ (ContinuousMove + Stop)
//  Anmeldung ueber WS-Security (UsernameToken, SHA1-Digest) plus HTTP-Digest.
//  Das Kamera-Konto wird in der Tapo-App unter "Erweitert > Kamerakonto"
//  gesetzt; ONVIF und RTSP muessen dort aktiv sein.
// ===========================================================================
import SwiftUI
import UIKit

struct Kamera1Settings: Codable {
    var host = ""
    var user = ""
    var pw = ""
}

@MainActor
final class Kamera1Model: DeviceModel {
    @Published var cfg = Kamera1Settings()
    @Published var frame: UIImage?
    @Published var streaming = false

    private var snapURI: String?
    private var profileToken: String?
    private var http: HTTPClient?
    private var streamTask: Task<Void, Never>?

    override var isConfigured: Bool {
        !cfg.host.trimmed.isEmpty && !cfg.user.trimmed.isEmpty && !cfg.pw.isEmpty
    }
    override var pollInterval: Double { 0 }   // das Livebild aktualisiert sich selbst

    init(id: String = "kamera1", title: String = "Kamera 1",
         subtitle: String = "TP-Link Tapo (ONVIF, verkabelt)") {
        super.init(id: id, title: title, subtitle: subtitle,
                   symbol: "video", tint: Color(hex: 0x30D158))
    }

    override func loadSettings() {
        if let s = SecureStore.loadCodable(Kamera1Settings.self, id) { cfg = s }
    }

    override func saveSettings() {
        SecureStore.saveCodable(cfg, id)
        snapURI = nil
        profileToken = nil
        http = nil
    }

    override var storeKeys: [String] { [id] }

    private func client() -> HTTPClient {
        if let h = http { return h }
        let h = HTTPClient(user: cfg.user.trimmed, password: cfg.pw)
        h.allowInsecure = true
        h.noProxy = true
        http = h
        return h
    }

    // ---- ONVIF ----------------------------------------------------------
    private func endpoints() -> [URL] {
        let host = cfg.host.trimmed
        return ["/onvif/service", "/onvif/device_service", "/onvif/media_service"].compactMap {
            makeURL(host, scheme: "http", port: 2020, path: $0)
        }
    }

    private func wsSecurity() -> String {
        let nonce = Crypto.random(16)
        let created = ISO8601DateFormatter().string(from: Date())
        let digest = Crypto.sha1(nonce + Data(created.utf8) + Data(cfg.pw.utf8)).base64EncodedString()
        let n = nonce.base64EncodedString()
        return "<s:Header><Security s:mustUnderstand=\"1\" xmlns=\"http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-secext-1.0.xsd\"><UsernameToken><Username>\(xmlEscape(cfg.user.trimmed))</Username><Password Type=\"http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-username-token-profile-1.0#PasswordDigest\">\(digest)</Password><Nonce EncodingType=\"http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-soap-message-security-1.0#Base64Binary\">\(n)</Nonce><Created xmlns=\"http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-utility-1.0.xsd\">\(created)</Created></UsernameToken></Security></s:Header>"
    }

    private func soap(_ bodyInner: String, action: String) async -> String? {
        let envelope = "<?xml version=\"1.0\" encoding=\"UTF-8\"?><s:Envelope xmlns:s=\"http://www.w3.org/2003/05/soap-envelope\" xmlns:tds=\"http://www.onvif.org/ver10/device/wsdl\" xmlns:trt=\"http://www.onvif.org/ver10/media/wsdl\" xmlns:tptz=\"http://www.onvif.org/ver20/ptz/wsdl\" xmlns:tt=\"http://www.onvif.org/ver10/schema\">\(wsSecurity())<s:Body>\(bodyInner)</s:Body></s:Envelope>"
        let data = Data(envelope.utf8)
        for url in endpoints() {
            do {
                let (d, r) = try await client().request(
                    "POST", url,
                    headers: ["Content-Type": "application/soap+xml; charset=utf-8; action=\"\(action)\""],
                    body: data, timeout: 8)
                let text = String(decoding: d, as: UTF8.self)
                if (200..<300).contains(r.statusCode), !text.isEmpty { return text }
            } catch {
                continue
            }
        }
        return nil
    }

    private func ensureProfile() async -> Bool {
        if profileToken != nil { return true }
        guard let xml = await soap("<trt:GetProfiles/>",
                                   action: "http://www.onvif.org/ver10/media/wsdl/GetProfiles") else { return false }
        if let t = firstGroup(xml, "token=\"([^\"]+)\"") {
            profileToken = t
            return true
        }
        return false
    }

    func loadSnapshotURI() async -> String? {
        if let s = snapURI { return s }
        guard await ensureProfile(), let tok = profileToken else { return nil }
        let body = "<trt:GetSnapshotUri><trt:ProfileToken>\(xmlEscape(tok))</trt:ProfileToken></trt:GetSnapshotUri>"
        guard let xml = await soap(body, action: "http://www.onvif.org/ver10/media/wsdl/GetSnapshotUri") else { return nil }
        if let u = firstGroup(xml, "<[A-Za-z0-9]*:?Uri>([^<]+)</") {
            snapURI = u.replacingOccurrences(of: "&amp;", with: "&").trimmed
            return snapURI
        }
        return nil
    }

    private func grabFrame() async -> UIImage? {
        guard let s = await loadSnapshotURI(), let u = URL(string: s) else { return nil }
        do {
            let (d, r) = try await client().request("GET", u, timeout: 8)
            guard (200..<300).contains(r.statusCode), let img = UIImage(data: d) else { return nil }
            return img
        } catch {
            return nil
        }
    }

    // ---- PTZ ------------------------------------------------------------
    func ptz(_ x: Double, _ y: Double) {
        perform("Schwenken/Neigen") {
            guard await self.ensureProfile(), let tok = self.profileToken else {
                throw NetError.protocolError("Keine ONVIF-Antwort von der Kamera")
            }
            let move = "<tptz:ContinuousMove><tptz:ProfileToken>\(xmlEscape(tok))</tptz:ProfileToken><tptz:Velocity><tt:PanTilt x=\"\(x)\" y=\"\(y)\"/></tptz:Velocity></tptz:ContinuousMove>"
            _ = await self.soap(move, action: "http://www.onvif.org/ver20/ptz/wsdl/ContinuousMove")
            try? await Task.sleep(nanoseconds: 450_000_000)
            let stop = "<tptz:Stop><tptz:ProfileToken>\(xmlEscape(tok))</tptz:ProfileToken><tptz:PanTilt>true</tptz:PanTilt><tptz:Zoom>false</tptz:Zoom></tptz:Stop>"
            _ = await self.soap(stop, action: "http://www.onvif.org/ver20/ptz/wsdl/Stop")
        }
    }

    // ---- Livebild -------------------------------------------------------
    func startStream() {
        guard isConfigured, streamTask == nil else { return }
        streaming = true
        streamTask = Task { [weak self] in
            while let self, !Task.isCancelled {
                let img = await self.grabFrame()
                if Task.isCancelled { break }
                if let img { self.frame = img }
                try? await Task.sleep(nanoseconds: img == nil ? 1_500_000_000 : 700_000_000)
            }
        }
    }

    func stopStream() {
        streamTask?.cancel()
        streamTask = nil
        streaming = false
    }

    override func disconnect() {
        stopStream()
        http = nil
    }

    override func refresh() async {
        await refreshSafely {
            if await self.loadSnapshotURI() != nil {
                self.summary = "Bereit"
            } else {
                throw NetError.protocolError("Keine ONVIF-Antwort (Konto/ONVIF in der Tapo-App pruefen)")
            }
        }
    }

    override func loadDemo() {
        summary = "Bereit (Demo)"
        state = .online
    }
}

// ---------------------------------------------------------------------------
// Ansicht
// ---------------------------------------------------------------------------
struct Kamera1View: View {
    @ObservedObject var model: Kamera1Model
    @State private var host = ""
    @State private var user = ""
    @State private var pw = ""

    var body: some View {
        DevicePage(model: model) {
            SettingsSheet(title: model.title, onSave: {
                model.cfg.host = host.trimmed
                model.cfg.user = user.trimmed
                model.cfg.pw = pw
                model.saveSettings()
            }) {
                Section("Tapo-Kamera (verkabelt, Pan/Tilt)") {
                    FieldRow(label: "IP-Adresse", text: $host, placeholder: "192.168.1.50",
                             keyboard: .numbersAndPunctuation)
                    FieldRow(label: "Tapo-Benutzer", text: $user, placeholder: "Kamerakonto-Name")
                    FieldRow(label: "Tapo-Kennwort", text: $pw, secure: true)
                }
                Section {
                    Text("Benutzer und Kennwort sind das Kamera-Konto aus der Tapo-App (Erweitert > Kamerakonto), nicht das TP-Link-Login. In der Tapo-App muessen ONVIF und das lokale Streaming (RTSP) eingeschaltet sein.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
            }
            .onAppear {
                host = model.cfg.host
                user = model.cfg.user
                pw = model.cfg.pw
            }
        } content: {
            Section("Livebild") {
                Kamera1Live(model: model)
                    .listRowInsets(EdgeInsets())
            }
            Section("Schwenken / Neigen") {
                PTZPad(model: model)
            }
        }
    }
}

struct Kamera1Live: View {
    @ObservedObject var model: Kamera1Model

    var body: some View {
        ZStack {
            Color.black
            if let img = model.frame {
                Image(uiImage: img).resizable().scaledToFit()
            } else if model.isConfigured {
                VStack(spacing: 8) {
                    ProgressView()
                    Text("Livebild wird geladen ...").font(.footnote).foregroundStyle(.secondary)
                }
            } else {
                VStack(spacing: 8) {
                    Image(systemName: "video.slash").font(.title)
                    Text("Erst einrichten (Zahnrad oben rechts)").font(.footnote)
                }
                .foregroundStyle(.secondary)
            }
        }
        .frame(maxWidth: .infinity, minHeight: 210)
        .onAppear { model.startStream() }
        .onDisappear { model.stopStream() }
    }
}

struct PTZPad: View {
    @ObservedObject var model: Kamera1Model

    var body: some View {
        VStack(spacing: 10) {
            dirButton("chevron.up", 0, 0.6)
            HStack(spacing: 44) {
                dirButton("chevron.left", -0.6, 0)
                dirButton("chevron.right", 0.6, 0)
            }
            dirButton("chevron.down", 0, -0.6)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 6)
        .disabled(!model.isConfigured || model.busy)
    }

    private func dirButton(_ symbol: String, _ x: Double, _ y: Double) -> some View {
        Button {
            Haptics.tap()
            model.ptz(x, y)
        } label: {
            Image(systemName: symbol).font(.title2)
                .frame(width: 64, height: 46)
                .background(model.tint.opacity(0.2))
                .clipShape(RoundedRectangle(cornerRadius: 10))
        }
        .buttonStyle(.plain)
    }
}

// ---------------------------------------------------------------------------
// kleine Helfer
// ---------------------------------------------------------------------------
private func xmlEscape(_ s: String) -> String {
    s.replacingOccurrences(of: "&", with: "&amp;")
        .replacingOccurrences(of: "<", with: "&lt;")
        .replacingOccurrences(of: ">", with: "&gt;")
}

private func firstGroup(_ s: String, _ pattern: String) -> String? {
    guard let re = try? NSRegularExpression(pattern: pattern,
                                            options: [.caseInsensitive, .dotMatchesLineSeparators]) else { return nil }
    let range = NSRange(s.startIndex..., in: s)
    guard let m = re.firstMatch(in: s, options: [], range: range), m.numberOfRanges > 1,
          let g = Range(m.range(at: 1), in: s) else { return nil }
    return String(s[g])
}
