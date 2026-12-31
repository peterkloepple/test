// ===========================================================================
//  Splash.swift - Studio Control iOS - Startbild wie bei den anderen
//  Pfeiffer-Audio-Programmen (PA CAD): oben "Pfeiffer Audio", gross der Name.
//  Autor: T. Pfeiffer
//  Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit einer
//  von T. Pfeiffer erteilten Lizenz (Lizenzvertrag T. Pfeiffer); unerlaubte
//  Nutzung ist strafbar.
// ===========================================================================
import SwiftUI

let APP_COPYRIGHT = "Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten."
let APP_LICENSE_NOTE = "Nutzung nur mit einer von T. Pfeiffer erteilten Lizenz. Unerlaubte Nutzung ist eine Urheberrechtsverletzung und strafbar (§§ 106, 108a UrhG)."

struct SplashView: View {
    var body: some View {
        ZStack {
            Color.black.ignoresSafeArea()
            VStack(alignment: .leading, spacing: 0) {
                Rectangle().fill(Color(hex: 0x0A84FF)).frame(height: 6)
                VStack(alignment: .leading, spacing: 0) {
                    HStack(spacing: 10) {
                        Image("Notenschluessel")
                            .renderingMode(.template)
                            .resizable()
                            .scaledToFit()
                            .frame(width: 22, height: 30)
                            .foregroundColor(Color(hex: 0x0A84FF))
                        Text("Pfeiffer Audio")
                            .font(.system(size: 20, weight: .bold))
                            .tracking(1.5)
                            .foregroundColor(Color(hex: 0x0A84FF))
                    }
                    .padding(.top, 26)
                    Rectangle().fill(Color(hex: 0x2C3444)).frame(height: 1).padding(.top, 12)
                    Text("Studio Control")
                        .font(.system(size: 36, weight: .bold))
                        .foregroundColor(.white)
                        .minimumScaleFactor(0.6)
                        .lineLimit(1)
                        .padding(.top, 22)
                    Text("Studio-Steuerung: Beamer, Mics, Steckdosen, Netzwerk")
                        .font(.system(size: 13))
                        .foregroundColor(Color(hex: 0x9AA4B5))
                        .padding(.top, 6)
                    HStack {
                        Text("wird gestartet ...")
                            .foregroundColor(Color(hex: 0x6CB6FF))
                        Spacer()
                        Text("Version \(APP_VERSION)")
                            .foregroundColor(Color(hex: 0x5B6578))
                    }
                    .font(.system(size: 13))
                    .padding(.top, 34)
                    Text("© 2026 T. Pfeiffer  -  Nutzung nur mit Lizenz")
                        .font(.system(size: 10))
                        .foregroundColor(Color(hex: 0x5B6578))
                        .padding(.top, 10)
                        .padding(.bottom, 18)
                }
                .padding(.horizontal, 26)
            }
            .background(Color(hex: 0x1B202B))
            .clipShape(RoundedRectangle(cornerRadius: 14))
            .padding(.horizontal, 20)
            .frame(maxWidth: 520)
        }
    }
}
