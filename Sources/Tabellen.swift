// ===========================================================================
//  Tabellen.swift - PA AV Toolbox iOS v2.1.0
//  Autor: T. Pfeiffer
//  Dienste, Kennports, Marken, MAC-Hersteller, Bonjour-Dienste
// ===========================================================================
import Foundation

/// Dienst-Ports fuer die erste Runde jedes Deep-Scans
let SERVICE_PORTS: [Int] = [
    20, 21, 22, 23, 25, 37, 49, 53, 69, 79, 80, 81, 82, 88, 102, 110, 111, 113, 119, 135, 139, 143, 161, 179,
    199, 264, 389, 427, 443, 444, 445, 465, 497, 502, 512, 513, 514, 515, 541, 543, 544, 548, 554, 587, 593,
    623, 631, 636, 646, 873, 902, 990, 992, 993, 995, 1023, 1024, 1025, 1026, 1027, 1028, 1029, 1080, 1194,
    1234, 1400, 1433, 1515, 1521, 1688, 1700, 1702, 1705, 1710, 1720, 1723, 1755, 1883, 1900, 1935, 2000,
    2001, 2002, 2049, 2121, 2202, 2222, 2323, 2375, 2404, 3000, 3001, 3128, 3260, 3306, 3389, 3702, 4000,
    4001, 4080, 4196, 4352, 4353, 4357, 4430, 4440, 4444, 4840, 4899, 5000, 5001, 5002, 5009, 5051, 5060,
    5061, 5101, 5190, 5201, 5222, 5357, 5405, 5432, 5555, 5568, 5631, 5666, 5678, 5800, 5900, 5901, 5960,
    5961, 5985, 5986, 6000, 6001, 6024, 6053, 6107, 6379, 6466, 6467, 6646, 7000, 7001, 7070, 7142, 7443,
    7681, 7788, 7990, 8000, 8001, 8002, 8008, 8009, 8010, 8060, 8080, 8081, 8082, 8083, 8086, 8088, 8089,
    8090, 8096, 8123, 8181, 8200, 8291, 8443, 8554, 8728, 8800, 8883, 8888, 8899, 9000, 9001, 9090, 9091,
    9100, 9443, 9588, 9761, 9993, 9999, 10000, 10001, 10023, 10500, 11000, 12345, 16992, 17990, 18080, 20000,
    22023, 23008, 23023, 23399, 25105, 27017, 32400, 32768, 37777, 41794, 41795, 41796, 41797, 44818, 47808,
    49152, 49153, 49154, 49280, 50000, 50001, 50002, 52323, 52381, 55443, 55555, 56000, 61616, 62078, 64000,
]

/// Ports fuer den Lebend-Test (offen oder abgelehnt = Geraet ist da)
let PRESENCE_PORTS: [Int] = [80, 443, 22, 23, 445, 1710, 41794, 4352, 2202, 7000, 8080, 3389, 62078, 9100]

let SERVICE_NAMES: [Int: String] = [
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3", 111: "RPC-Unix",
    135: "RPC", 139: "NetBIOS", 143: "IMAP", 161: "SNMP", 389: "LDAP", 443: "HTTPS", 445: "SMB", 502: "Modbus",
    515: "LPD", 548: "AFP", 554: "RTSP", 623: "IPMI", 631: "IPP", 636: "LDAPS", 902: "VMware", 1400: "Sonos",
    1433: "MSSQL", 1515: "Samsung-MDC", 1521: "Oracle", 1702: "QSYS-ECP", 1710: "QSYS-QRC", 1720: "H.323",
    1723: "PPTP", 1883: "MQTT", 1935: "RTMP", 2049: "NFS", 2202: "Shure", 3306: "MySQL", 3389: "RDP",
    4352: "PJLink", 4840: "OPC-UA", 5000: "HTTP/Kramer", 5060: "SIP", 5061: "SIPS", 5201: "iperf", 5222: "XMPP",
    5357: "WSD", 5432: "Postgres", 5678: "VISCA-TCP", 5900: "VNC", 5960: "NDI", 5961: "NDI", 5985: "WinRM",
    6024: "Yealink", 6107: "Lightware", 7000: "QSYS/AirPlay", 7142: "NEC", 8000: "HTTP-Alt", 8008: "Cast",
    8009: "Cast", 8080: "HTTP-Alt", 8123: "Home-Assistant", 8291: "MikroTik", 8443: "HTTPS-Alt", 8554: "RTSP-Alt",
    8883: "MQTTS", 9100: "Drucker", 9761: "LG", 22023: "Extron-SSH", 32400: "Plex", 41794: "Crestron-CIP",
    41795: "Crestron-Konsole", 41796: "Crestron-CIP-TLS", 41797: "Crestron-Konsole-TLS", 47808: "BACnet",
    49280: "Yamaha", 62078: "iPhone/iPad",
]

func serviceName(_ p: Int) -> String { return SERVICE_NAMES[p] ?? "" }

func portLabel(_ p: Int) -> String {
    let s = serviceName(p)
    return s.isEmpty ? String(p) : "\(p)/\(s)"
}

let PORT_VENDOR: [Int: String] = [
    1710: "Q-SYS", 41794: "Crestron", 41795: "Crestron", 22023: "Extron", 2202: "Shure",
    4352: "Display", 7142: "NEC", 1515: "Samsung", 9761: "LG", 6107: "Lightware",
]

let DISC_CLASSES: [(name: String, ports: [Int])] = [
    (name: "Q-SYS", ports: [1710]),
    (name: "Crestron", ports: [41794, 41795, 22, 23, 443]),
    (name: "Extron", ports: [22023, 23, 80, 443]),
    (name: "Mikrofone", ports: [2202, 80, 443]),
    (name: "Displays", ports: [4352, 7142, 1515, 9761, 80, 443]),
    (name: "Kameras", ports: [554, 5678, 80, 443]),
]

let BRANDS: [(word: String, name: String)] = [
    (word: "sennheiser", name: "Sennheiser"), (word: "audio-technica", name: "Audio-Technica"), (word: "televic", name: "Televic"),
    (word: "plixus", name: "Televic"), (word: "confidea", name: "Televic"), (word: "beyerdynamic", name: "beyerdynamic"),
    (word: "shure", name: "Shure"), (word: "biamp", name: "Biamp"), (word: "tesira", name: "Biamp"),
    (word: "clearone", name: "ClearOne"), (word: "dicentis", name: "Bosch"), (word: "samsung", name: "Samsung"),
    (word: "panasonic", name: "Panasonic"), (word: "sony", name: "Sony"), (word: "barco", name: "Barco"),
    (word: "clickshare", name: "Barco"), (word: "christie", name: "Christie"), (word: "epson", name: "Epson"),
    (word: "viewsonic", name: "ViewSonic"), (word: "optoma", name: "Optoma"), (word: "benq", name: "BenQ"),
    (word: "philips", name: "Philips"), (word: "sharp", name: "Sharp"), (word: "iiyama", name: "iiyama"),
    (word: "webos", name: "LG"), (word: "lg electronics", name: "LG"), (word: "yealink", name: "Yealink"),
    (word: "polycom", name: "Poly"), (word: "logitech", name: "Logitech"), (word: "kramer", name: "Kramer"),
    (word: "lightware", name: "Lightware"), (word: "atlona", name: "Atlona"), (word: "wolfvision", name: "WolfVision"),
    (word: "lumens", name: "Lumens"), (word: "vaddio", name: "Vaddio"), (word: "brightsign", name: "BrightSign"),
    (word: "yamaha", name: "Yamaha"), (word: "dante", name: "Dante"), (word: "audinate", name: "Dante"),
    (word: "crestron", name: "Crestron"), (word: "extron", name: "Extron"), (word: "q-sys", name: "Q-SYS"),
    (word: "qsys", name: "Q-SYS"), (word: "qsc", name: "QSC"),
    (word: "axis", name: "Axis"), (word: "avm", name: "AVM"), (word: "mikrotik", name: "MikroTik"),
    (word: "ubiquiti", name: "Ubiquiti"), (word: "netgear", name: "Netgear"), (word: "cisco", name: "Cisco"),
    (word: "synology", name: "Synology"), (word: "bose", name: "Bose"), (word: "sonos", name: "Sonos"),
]

/// Marken, die allein schon ein AV-Geraet belegen
let AV_BRANDS: Set<String> = Set(BRANDS.map { $0.name })
    .subtracting(["AVM", "MikroTik", "Ubiquiti", "Netgear", "Cisco", "Synology"])

let OUI_TABLE: [String: String] = [
    "00107F": "Crestron", "C44268": "Crestron", "0005A6": "Extron",
    "006074": "QSC", "58856E": "QSC", "000EDD": "Shure",
    "D834EE": "Shure", "784501": "Biamp", "001B66": "Sennheiser",
    "001694": "Sennheiser Communications", "001565": "Yealink", "805EC0": "Yealink",
    "805E0C": "Yealink", "249AD8": "Yealink", "44DBD2": "Yealink",
    "C4FC22": "Yealink", "0004A5": "Barco", "000D0A": "Barco",
    "000063": "Barco", "00504B": "Barco", "001DC1": "Audinate (Dante)",
    "001D56": "Kramer", "A8D236": "Lightware", "B898B0": "Atlona",
    "00165A": "Harman (AMX/BSS)", "000FD7": "Harman (AMX/BSS)", "0004F2": "Polycom/Poly",
    "64167F": "Polycom/Poly", "001F20": "Logitech", "38F0C8": "Logitech",
    "C0288D": "Logitech", "EC8193": "Logitech", "88C626": "Logitech",
    "4473D6": "Logitech", "0022BB": "beyerdynamic", "000131": "Bosch Security",
    "000463": "Bosch Security", "001C44": "Bosch Security", "A41894": "Bosch Security",
    "001AD7": "Christie", "E0F379": "Vaddio", "DCE2AC": "Lumens",
    "00181A": "AVerMedia", "000E3D": "Televic", "00A0DE": "Yamaha",
    "AC44F2": "Yamaha", "F4D580": "Yamaha", "3CC0C6": "d&b audiotechnik",
    "000CD0": "Symetrix", "000C92": "WolfVision", "009079": "ClearOne",
    "000A45": "Audio-Technica", "B4827B": "AKG", "E4CE02": "WyreStorm",
    "001C91": "Gefen", "90AC3F": "BrightSign", "000FE7": "Lutron",
    "00408C": "Axis", "ACCC8E": "Axis", "B8A44F": "Axis",
    "E82725": "Axis", "000C8A": "Bose", "B827EB": "Raspberry Pi",
    "DCA632": "Raspberry Pi", "E45F01": "Raspberry Pi", "D83ADD": "Raspberry Pi",
    "2CCF67": "Raspberry Pi", "28CDC1": "Raspberry Pi",
]

func macVendor(_ mac: String) -> String {
    let h = mac.uppercased().filter { $0.isHexDigit }
    if h.count < 6 { return "" }
    return OUI_TABLE[String(h.prefix(6))] ?? ""
}

/// Bonjour-Dienste - muessen gleichlautend in project.yml (NSBonjourServices) stehen
let BONJOUR_TYPES: [(type: String, label: String)] = [
    (type: "_http._tcp", label: "Web"), (type: "_https._tcp", label: "Web (HTTPS)"),
    (type: "_netaudio-arc._udp", label: "Dante"), (type: "_netaudio-cmc._udp", label: "Dante"),
    (type: "_netaudio-chan._udp", label: "Dante"), (type: "_netaudio-dbc._udp", label: "Dante"),
    (type: "_ssc._udp", label: "Sennheiser"), (type: "_ndi._tcp", label: "NDI"),
    (type: "_airplay._tcp", label: "AirPlay"), (type: "_raop._tcp", label: "AirPlay-Ton"),
    (type: "_googlecast._tcp", label: "Google Cast"), (type: "_rtsp._tcp", label: "RTSP"),
    (type: "_ssh._tcp", label: "SSH"), (type: "_telnet._tcp", label: "Telnet"),
    (type: "_smb._tcp", label: "Dateifreigabe"), (type: "_ipp._tcp", label: "Drucker"),
    (type: "_printer._tcp", label: "Drucker"), (type: "_pdl-datastream._tcp", label: "Drucker"),
    (type: "_workstation._tcp", label: "Rechner"), (type: "_device-info._tcp", label: "Geräteinfo"),
    (type: "_sip._udp", label: "SIP"), (type: "_hap._tcp", label: "HomeKit"),
    (type: "_spotify-connect._tcp", label: "Spotify Connect"), (type: "_qsc._tcp", label: "Q-SYS"),
]
