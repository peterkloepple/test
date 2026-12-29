// ===========================================================================
//  Lizenz.swift - PA AV Toolbox iOS v2.1.0
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//  Pruefmodul des Pfeiffer-Lizenzsystems, Schluessel Format v1:
//     Name|Ablauf|PY-AVTOOLBOX|Bindung|Signatur
//  Der Quellcode liegt zum Bauen bei GitHub (dort oeffentlich lesbar). Der
//  Produkt-Key darf deshalb NICHT hier stehen - wer ihn liest, kann selbst
//  Lizenzen ausstellen. Zwei Wege:
//   1. LIC_FREE: SHA-256 der fertig ausgestellten Schluessel, die gelten.
//      Daraus laesst sich kein Schluessel zurueckrechnen.
//   2. GitHub-Secret PA_AVTOOLBOX_KEY: der Bau traegt den Produkt-Key in
//      LicKey.swift ein, dann gilt jeder Schluessel aus dem Keygen.
// ===========================================================================
import Foundation
import CryptoKit

let LIC_PRODUKT = "PY-AVTOOLBOX"
let LIC_UNLIMITED = "9999-12-31"
let LIC_FREE: Set<String> = [
    "7afdfd1dba35bf17243c6020090d58f332ccfeee6dadc9d10963ae25f37a0bde",   // Dauerlizenz T. Pfeiffer
]

final class License: ObservableObject {
    @Published var ok = false
    @Published var text = "Kein Lizenzschlüssel eingetragen"

    init() {
        #if targetEnvironment(simulator)
        ok = true                  // nur im Simulator beim Bau (Probebilder), nie auf einem iPhone
        text = "Simulator"
        #else
        check(UserDefaults.standard.string(forKey: "lic_key") ?? "")
        #endif
    }

    private func result(_ good: Bool, _ msg: String) -> Bool {
        ok = good
        text = msg
        return good
    }

    /// prueft und speichert einen gueltigen Schluessel
    func enter(_ raw: String) {
        let key = License.tidy(raw)
        if check(key) { UserDefaults.standard.set(key, forKey: "lic_key") }
    }

    func forget() {
        UserDefaults.standard.removeObject(forKey: "lic_key")
        check("")
    }

    private static func tidy(_ s: String) -> String {
        return s.replacingOccurrences(of: "\u{FEFF}", with: "").trimmingCharacters(in: .whitespacesAndNewlines)
    }

    private static func hex<D: Sequence>(_ d: D) -> String where D.Element == UInt8 {
        return d.map { String(format: "%02x", $0) }.joined()
    }

    @discardableResult
    func check(_ raw: String) -> Bool {
        let key = License.tidy(raw)
        if key.isEmpty { return result(false, "Kein Lizenzschlüssel eingetragen") }
        var p = key.components(separatedBy: "|").map { $0.trimmingCharacters(in: .whitespaces) }
        guard p.count == 5 else { return result(false, "Lizenzschlüssel hat das falsche Format") }
        if p[0].contains("@") { p[0] = p[0].lowercased() }
        guard p[2] == LIC_PRODUKT else {
            return result(false, "Der Schlüssel gehört zu einem anderen Produkt (\(p[2]))")
        }
        // Signatur
        var valid = LIC_FREE.contains(License.hex(SHA256.hash(data: Data(key.utf8))))
        if !valid && LIC_KEY.count == 64 {
            let msg = Data(p[0...3].joined(separator: "|").utf8)
            let mac = HMAC<SHA256>.authenticationCode(for: msg, using: SymmetricKey(data: Data(LIC_KEY.utf8)))
            valid = License.hex(mac) == p[4].lowercased()
        }
        guard valid else { return result(false, "Lizenzschlüssel ist ungültig oder nicht für diese App freigegeben") }
        // Ablauf
        let f = DateFormatter()
        f.locale = Locale(identifier: "en_US_POSIX")
        f.dateFormat = "yyyy-MM-dd"
        guard let exp = f.date(from: p[1]) else { return result(false, "Ablaufdatum im Schlüssel ist ungültig") }
        let days = Calendar.current.dateComponents([.day], from: Calendar.current.startOfDay(for: Date()), to: exp).day ?? -1
        let g = DateFormatter()
        g.dateFormat = "dd.MM.yyyy"
        if days < 0 { return result(false, "Die Lizenz ist am \(g.string(from: exp)) abgelaufen") }
        guard p[3] == "*" else {
            return result(false, "Der Schlüssel ist an einen Computer gebunden. Fürs iPhone einen ohne Bindung ausstellen.")
        }
        if p[1] == LIC_UNLIMITED { return result(true, "Lizenz: \(p[0]) (unbegrenzt)") }
        return result(true, "Lizenz: \(p[0]) bis \(g.string(from: exp))" + (days <= 30 ? " - noch \(days) Tage" : ""))
    }
}
