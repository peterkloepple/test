// ===========================================================================
//  LocalNet.swift - PA AV Toolbox iOS v2.0.0
//  Autor: T. Pfeiffer
//  iOS-Freigabe "Lokales Netzwerk": Abfrage anstossen und Zustand pruefen.
//  Ohne die Freigabe blockiert iOS jeden Zugriff auf Geraete im WLAN.
//  Einen sicheren Ausloeser bietet Apple nicht an (TN3179). Empfohlen sind
//  UDP-Verbindungen an link-lokale IPv6-Nachbaradressen; zusaetzlich startet
//  ein Bonjour-Browser. Die Suche selbst (TCP) loest die Abfrage ebenfalls
//  aus, kann beim ersten Mal aber schon vor der Antwort abgelehnt werden.
// ===========================================================================
import Foundation
import Network
import Darwin

enum LocalNetState {
    case unknown, noWifi, denied, allowed
}

final class LocalNet: ObservableObject {
    static let shared = LocalNet()

    @Published var state: LocalNetState = .unknown

    private var browser: NWBrowser?
    private let q = DispatchQueue(label: "pa.localnet", qos: .utility)
    private var fired = false
    private let lock = NSLock()

    func trigger() {
        lock.lock()
        let first = !fired
        fired = true
        lock.unlock()
        q.async {
            if first {
                self.startBrowser()
                self.nudge()
            }
            self.check()
        }
    }

    /// Nach Rueckkehr in die App erneut pruefen
    func recheck() { q.async { self.check() } }

    private func startBrowser() {
        let b = NWBrowser(for: .bonjour(type: "_http._tcp", domain: nil), using: NWParameters())
        b.start(queue: q)
        browser = b
        q.asyncAfter(deadline: .now() + 6) {
            b.cancel()
            self.browser = nil
        }
    }

    /// UDP-"Verbindung" (es wird nichts gesendet) an zufaellige IPv6-Nachbarn
    private func nudge() {
        var ifap: UnsafeMutablePointer<ifaddrs>?
        guard getifaddrs(&ifap) == 0 else { return }
        defer { freeifaddrs(ifap) }
        var p = ifap
        while let cur = p {
            let ifa = cur.pointee
            p = ifa.ifa_next
            guard (ifa.ifa_flags & UInt32(IFF_BROADCAST)) != 0, let sa = ifa.ifa_addr,
                  sa.pointee.sa_family == sa_family_t(AF_INET6) else { continue }
            var a = sa.withMemoryRebound(to: sockaddr_in6.self, capacity: 1) { $0.pointee }
            let linkLocal = withUnsafeBytes(of: &a.sin6_addr) { $0[0] == 0xFE && ($0[1] & 0xC0) == 0x80 }
            if !linkLocal { continue }
            withUnsafeMutableBytes(of: &a.sin6_addr) { b in
                for i in 8..<16 { b[i] = UInt8.random(in: 0...255) }
            }
            a.sin6_port = UInt16(9).bigEndian
            let fd = socket(AF_INET6, SOCK_DGRAM, 0)
            if fd < 0 { continue }
            _ = withUnsafePointer(to: &a) { ptr -> Int32 in
                ptr.withMemoryRebound(to: sockaddr.self, capacity: 1) { sp in
                    Darwin.connect(fd, sp, socklen_t(MemoryLayout<sockaddr_in6>.size))
                }
            }
            Darwin.close(fd)
        }
    }

    private func set(_ s: LocalNetState) {
        DispatchQueue.main.async { if self.state != s { self.state = s } }
    }

    /// Eine Verbindung ins eigene Netz: iOS nennt den Grund, wenn sie gesperrt ist
    private func check() {
        guard let own = Subnets.ownNet() else { set(.noWifi); return }
        let ip = Net.uintToIP(own.base + 1)
        guard let port = NWEndpoint.Port(rawValue: 80) else { return }
        let c = NWConnection(host: NWEndpoint.Host(ip), port: port, using: .tcp)
        var decided = false
        c.stateUpdateHandler = { st in
            if decided { return }
            switch st {
            case .waiting(let err):
                if c.currentPath?.unsatisfiedReason == .localNetworkDenied {
                    decided = true
                    self.set(.denied)
                    c.cancel()
                } else if case .posix(let code) = err, code == .ECONNREFUSED {
                    decided = true                      // abgelehnt = Geraet hat geantwortet
                    self.set(.allowed)
                    c.cancel()
                }
            case .ready:
                decided = true
                self.set(.allowed)
                c.cancel()
            default:
                break
            }
        }
        c.start(queue: q)
        q.asyncAfter(deadline: .now() + 3) {
            if !decided {
                decided = true
                self.set(.unknown)
            }
            c.stateUpdateHandler = nil
            c.cancel()
        }
    }
}
