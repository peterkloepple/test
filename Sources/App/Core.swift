// ===========================================================================
//  Core.swift - PA Lizenz iOS v1.0.0
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten.
//
//  Rechenkern des Pfeiffer-Lizenzsystems (Format v1), gleich wie
//  Pfeiffer_Lizenz_Keygen (PC):
//    Lizenz     = Name|Ablauf|Produkt|Bindung|Signatur
//    ProduktKey = HMAC-SHA256(MasterSecret, "PFA-PRODUCT|" + Produkt)   (Hex)
//    Signatur   = HMAC-SHA256(ProduktKey, "Name|Ablauf|Produkt|Bindung") (Hex)
//  Das MasterSecret liegt nur in der Keychain dieses Geraets (kein iCloud,
//  kein Backup auf andere Geraete) und steht NIE im Quellcode.
// ===========================================================================
import Foundation
import CryptoKit
import Security

enum LicError: Error {
    case text(String)
    var message: String {
        switch self { case .text(let s): return s }
    }
}

struct LicResult {
    var license: String
    var productKey: String
    var name: String
    var expiry: String
    var product: String
    var binding: String
}

enum Keygen {
    static let unlimited = "9999-12-31"

    static func hmacHex(_ key: String, _ msg: String) -> String {
        let k = SymmetricKey(data: Data(key.utf8))
        let mac = HMAC<SHA256>.authenticationCode(for: Data(msg.utf8), using: k)
        return mac.map { String(format: "%02x", $0) }.joined()
    }

    static func productKey(master: String, product: String) -> String {
        return hmacHex(master, "PFA-PRODUCT|" + product)
    }

    static func sign(pkey: String, name: String, expiry: String, product: String, binding: String) -> String {
        return hmacHex(pkey, [name, expiry, product, binding].joined(separator: "|"))
    }

    static func matches(_ s: String, _ pattern: String) -> Bool {
        return s.range(of: pattern, options: .regularExpression) != nil
    }

    // ---- Eingaben normieren (wie am PC)
    static func normName(_ raw: String) throws -> String {
        var n = raw.split(whereSeparator: { $0 == " " || $0 == "\t" || $0 == "\n" || $0 == "\r" }).joined(separator: " ")
        if n.isEmpty || n.contains("|") { throw LicError.text("Lizenznehmer fehlt oder enthält das Zeichen |") }
        if n.contains("@") {
            n = n.lowercased()
            if n.contains(" ") || !matches(n, "^[a-z0-9._%+\\-]+@[a-z0-9.\\-]+\\.[a-z]{2,}$") {
                throw LicError.text("E-Mail-Adresse ungültig: " + n)
            }
        }
        return n
    }

    static func normProduct(_ raw: String) throws -> String {
        let p = raw.trimmingCharacters(in: .whitespacesAndNewlines).uppercased()
        if !matches(p, "^[A-Z0-9][A-Z0-9_\\-]{1,39}$") {
            throw LicError.text("Produkt-ID ungültig (A-Z, 0-9, - und _, 2 bis 40 Zeichen)")
        }
        return p
    }

    static func normDate(_ raw: String) throws -> String {
        let d = raw.trimmingCharacters(in: .whitespacesAndNewlines)
        if d.isEmpty || d == "*" { return unlimited }
        if !matches(d, "^[0-9]{4}-[0-9]{2}-[0-9]{2}$") || isoDate(d) == nil {
            throw LicError.text("Ablaufdatum muss JJJJ-MM-TT sein")
        }
        return d
    }

    static func normBinding(_ raw: String) throws -> String {
        let b = raw.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        if b.isEmpty || b == "*" { return "*" }
        let mac = b.replacingOccurrences(of: "-", with: ":")
        if matches(mac, "^([0-9a-f]{2}:){5}[0-9a-f]{2}$") { return mac }
        if b.contains("|") || b.contains(" ") { throw LicError.text("Bindung enthält | oder Leerzeichen") }
        return b
    }

    static func isoDate(_ s: String) -> Date? {
        let f = DateFormatter()
        f.dateFormat = "yyyy-MM-dd"
        f.locale = Locale(identifier: "en_US_POSIX")
        f.timeZone = TimeZone.current
        f.isLenient = false
        return f.date(from: s)
    }

    static func isoString(_ d: Date) -> String {
        let f = DateFormatter()
        f.dateFormat = "yyyy-MM-dd"
        f.locale = Locale(identifier: "en_US_POSIX")
        f.timeZone = TimeZone.current
        return f.string(from: d)
    }

    static func german(_ iso: String) -> String {
        if iso == unlimited { return "unbegrenzt" }
        guard let d = isoDate(iso) else { return iso }
        let f = DateFormatter()
        f.dateFormat = "dd.MM.yyyy"
        f.locale = Locale(identifier: "de_DE")
        return f.string(from: d)
    }

    static func daysLeft(_ iso: String) -> Int? {
        if iso == unlimited { return 999999 }
        guard let exp = isoDate(iso) else { return nil }
        let cal = Calendar.current
        return cal.dateComponents([.day], from: cal.startOfDay(for: Date()), to: cal.startOfDay(for: exp)).day
    }

    // ---- Lizenz erzeugen
    static func make(master: String, name: String, expiry: String, product: String, binding: String) throws -> LicResult {
        let n = try normName(name)
        let p = try normProduct(product)
        let e = try normDate(expiry)
        let b = try normBinding(binding)
        let pk = productKey(master: master, product: p)
        let sig = sign(pkey: pk, name: n, expiry: e, product: p, binding: b)
        return LicResult(license: [n, e, p, b, sig].joined(separator: "|"), productKey: pk,
                         name: n, expiry: e, product: p, binding: b)
    }

    // ---- Lizenz pruefen -> (gueltig, Text)
    static func check(master: String, license: String) -> (Bool, String) {
        let lic = license.trimmingCharacters(in: .whitespacesAndNewlines)
        if lic.isEmpty { return (false, "Kein Lizenzschlüssel eingetragen") }
        let parts = lic.components(separatedBy: "|").map { $0.trimmingCharacters(in: .whitespaces) }
        if parts.count != 5 { return (false, "Falsches Format: 5 Felder erwartet, \(parts.count) gefunden") }
        var name = parts[0]
        let expiry = parts[1], product = parts[2], binding = parts[3], sig = parts[4].lowercased()
        if name.contains("@") { name = name.lowercased() }
        let pk = productKey(master: master, product: product)
        if sign(pkey: pk, name: name, expiry: expiry, product: product, binding: binding) != sig {
            return (false, "Signatur ungültig - nicht mit diesem Master-Schlüssel ausgestellt oder verändert")
        }
        guard matches(expiry, "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"), let rest = daysLeft(expiry) else {
            return (false, "Ablaufdatum ungültig")
        }
        if rest < 0 { return (false, "Abgelaufen am \(german(expiry))") }
        let dur = expiry == unlimited ? "unbegrenzt" : "bis \(german(expiry)), noch \(rest) Tage"
        let bind = binding == "*" ? "ohne Bindung" : "gebunden an \(binding)"
        return (true, "Gültig: \(name), \(dur), Produkt \(product), \(bind)")
    }

    /// Rechnet einen festen Testwert nach (gleich wie am PC) - zeigt, dass die App richtig rechnet
    static func selfTest() -> Bool {
        let m = "00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff"
        let pk = productKey(master: m, product: "QSYS-DEMO")
        let sig = sign(pkey: pk, name: "max@firma.de", expiry: "2027-06-30", product: "QSYS-DEMO", binding: "*")
        return pk == "4bbee850d02a38c436d29c19d8f0958815511850a25fe255a6acffbcd8f35568"
            && sig == "72416b40a81fb170670698d22ef0e9e695b0734ac490b34b224e178f740cf029"
    }

    static func validMaster(_ s: String) -> String? {
        let t = s.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        return matches(t, "^[0-9a-f]{64}$") ? t : nil
    }

    static func newMaster() -> String {
        var bytes = [UInt8](repeating: 0, count: 32)
        let rc = SecRandomCopyBytes(kSecRandomDefault, bytes.count, &bytes)
        if rc != errSecSuccess {
            return SymmetricKey(size: .bits256).withUnsafeBytes { Data($0) }.map { String(format: "%02x", $0) }.joined()
        }
        return bytes.map { String(format: "%02x", $0) }.joined()
    }
}

// ---------------------------------------------------------------------------
// Keychain: Master-Schluessel nur auf diesem Geraet
// ---------------------------------------------------------------------------
enum Vault {
    static let account = "de.tpfeiffer.palizenz.master"

    static func load() -> String? {
        let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword,
                                kSecAttrAccount as String: account,
                                kSecReturnData as String: true,
                                kSecMatchLimit as String: kSecMatchLimitOne]
        var out: AnyObject?
        guard SecItemCopyMatching(q as CFDictionary, &out) == errSecSuccess, let d = out as? Data else { return nil }
        return String(data: d, encoding: .utf8)
    }

    @discardableResult
    static func save(_ master: String) -> Bool {
        delete()
        let add: [String: Any] = [kSecClass as String: kSecClassGenericPassword,
                                  kSecAttrAccount as String: account,
                                  kSecValueData as String: Data(master.utf8),
                                  kSecAttrAccessible as String: kSecAttrAccessibleWhenUnlockedThisDeviceOnly]
        return SecItemAdd(add as CFDictionary, nil) == errSecSuccess
    }

    static func delete() {
        let q: [String: Any] = [kSecClass as String: kSecClassGenericPassword,
                                kSecAttrAccount as String: account]
        SecItemDelete(q as CFDictionary)
    }
}

// ---------------------------------------------------------------------------
// Verlauf und Produktliste (ohne Geheimnisse, UserDefaults)
// ---------------------------------------------------------------------------
struct Issued: Codable, Identifiable, Equatable {
    var id: String
    var date: String
    var name: String
    var expiry: String
    var product: String
    var binding: String
    var license: String
}
