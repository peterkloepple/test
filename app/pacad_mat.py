# -*- coding: utf-8 -*-
# PA CAD - pacad_mat.py
# Version : 6.0.0
# Author  : T. Pfeiffer
# Copyright (c) 2026 T. Pfeiffer. Alle Rechte vorbehalten. Nutzung nur mit Lizenz von T. Pfeiffer (LIZENZ.txt).
# Purpose : material library - metals, wood, plastics, rubber, glass, stone ...
#           built-in library + own materials, import / export / update from files
#           (*.pcmat = JSON, *.csv, *.xlsx)
# Units   : rho [g/cm3], E [N/mm2], fy = Re / Rp0,2 or strength value [N/mm2], rm [N/mm2]
# Note    : all values are guide values (Richtwerte) - check the certificate / data sheet
"""Material library of PA CAD. No Qt at import time (the phone service uses it too)."""
import os
import json

LIB_VERSION = "1.0"
LIB_DATE = "30.11.2026"
FORMAT = "PA-CAD-Werkstoffe"
EXT = ".pcmat"
NO_MATERIAL = "Kein Werkstoff"
CAT_NONE = "Ohne"
CAT_OWN = "Eigene Werkstoffe"
CAT_FILE = "Aus Dateien"

# category | default colour of the swatch
CATS = [
    ("Baustahl und Blech", "#8a9099"),
    ("Maschinenbau- und Werkzeugstahl", "#767c86"),
    ("Edelstahl (Chrom-Nickel-Stahl)", "#c3c7cc"),
    ("Gusseisen und Stahlguss", "#5d6168"),
    ("Aluminium", "#d0d3d6"),
    ("Kupfer, Messing, Bronze", "#c8803a"),
    ("Sonstige Metalle", "#a9a9b4"),
    ("Holz", "#b88a55"),
    ("Holzwerkstoffe", "#cfa873"),
    ("Kunststoff (Thermoplast)", "#e8e4d8"),
    ("Duroplast und Faserverbund", "#4a4f4a"),
    ("Schaumstoff", "#f2efe6"),
    ("Gummi und Elastomere", "#2c2c2e"),
    ("Glas und Keramik", "#a8d8e0"),
    ("Stein, Beton, Baustoffe", "#b3ada3"),
    ("Sonstiges", "#9c8f7a"),
    (CAT_OWN, "#0a84ff"),
    (CAT_FILE, "#6e6e73"),
    (CAT_NONE, "#6e6e73"),
]
CAT_COLOR = dict(CATS)

# name | rho | E | fy | rm | norm | note
_T = r"""
# Baustahl und Blech
Stahl S235JR | 7.85 | 210000 | 235 | 360 | 1.0038, EN 10025-2 | allgemeiner Baustahl
Stahl S235J2 | 7.85 | 210000 | 235 | 360 | 1.0117, EN 10025-2 | kaltzäh bis -20 °C
Stahl S275JR | 7.85 | 210000 | 275 | 410 | 1.0044, EN 10025-2 |
Stahl S355J2 | 7.85 | 210000 | 355 | 470 | 1.0577, EN 10025-2 | höherfester Baustahl
Stahl S355J2H (Hohlprofil) | 7.85 | 210000 | 355 | 470 | 1.0576, EN 10210 / 10219 | Rohre und Hohlprofile
Stahl S355J2W (wetterfest) | 7.85 | 210000 | 355 | 470 | 1.8965, EN 10025-5 | wetterfester Baustahl (Cortenstahl)
Stahl S355MC | 7.85 | 210000 | 355 | 430 | 1.0976, EN 10149-2 | Kaltumformung
Stahl S420MC | 7.85 | 210000 | 420 | 480 | 1.0980, EN 10149-2 |
Stahl S460N | 7.85 | 210000 | 460 | 540 | 1.8901, EN 10025-3 | Feinkornbaustahl
Stahl S500MC | 7.85 | 210000 | 500 | 550 | 1.0984, EN 10149-2 |
Stahl S690QL | 7.85 | 210000 | 690 | 770 | 1.8928, EN 10025-6 | vergüteter Feinkornbaustahl
Stahl S700MC | 7.85 | 210000 | 700 | 750 | 1.8974, EN 10149-2 |
Stahl S960QL | 7.85 | 210000 | 960 | 980 | 1.8933, EN 10025-6 |
Stahl DC01 (Feinblech) | 7.85 | 210000 | 210 | 270 | 1.0330, EN 10130 | kaltgewalztes Feinblech
Stahl DC04 (Tiefziehblech) | 7.85 | 210000 | 180 | 270 | 1.0338, EN 10130 |
Stahl DD11 (Warmband) | 7.85 | 210000 | 240 | 380 | 1.0332, EN 10111 |
Stahl DX51D+Z (verzinkt) | 7.85 | 210000 | 250 | 330 | 1.0917, EN 10346 | feuerverzinktes Blech
Stahl B500B (Betonstahl) | 7.85 | 200000 | 500 | 550 | 1.0439, DIN 488 |
Stahl verschleißfest 400 HB | 7.85 | 210000 | 1000 | 1250 | z. B. Hardox 400 | Verschleißblech
Stahl verschleißfest 450 HB | 7.85 | 210000 | 1200 | 1400 | z. B. Hardox 450 | Verschleißblech

# Maschinenbau- und Werkzeugstahl
Stahl E295 | 7.85 | 210000 | 295 | 470 | 1.0050, EN 10025-2 | Maschinenbaustahl
Stahl E335 | 7.85 | 210000 | 335 | 570 | 1.0060, EN 10025-2 |
Stahl E360 | 7.85 | 210000 | 360 | 670 | 1.0070, EN 10025-2 |
Stahl C45 (normalgeglüht) | 7.85 | 210000 | 340 | 620 | 1.0503, EN 10083-2 | Vergütungsstahl
Stahl C45E (vergütet) | 7.85 | 210000 | 490 | 700 | 1.1191, EN 10083-2 |
Stahl C60 (normalgeglüht) | 7.85 | 210000 | 380 | 710 | 1.0601, EN 10083-2 |
Stahl 11SMn30 (Automatenstahl) | 7.85 | 210000 | 380 | 460 | 1.0715, EN 10087 | Drehteile
Stahl 25CrMo4 (vergütet) | 7.85 | 210000 | 600 | 800 | 1.7218, EN 10083-3 |
Stahl 42CrMo4 (vergütet) | 7.85 | 210000 | 750 | 1000 | 1.7225, EN 10083-3 | Wellen, Achsen
Stahl 34CrNiMo6 (vergütet) | 7.85 | 210000 | 900 | 1100 | 1.6582, EN 10083-3 |
Stahl 16MnCr5 (Einsatzstahl) | 7.85 | 210000 | 590 | 880 | 1.7131, EN 10084 | Kernfestigkeit nach Härten
Stahl 20MnCr5 (Einsatzstahl) | 7.85 | 210000 | 685 | 980 | 1.7147, EN 10084 | Kernfestigkeit nach Härten
Stahl 18CrNiMo7-6 (Einsatzstahl) | 7.85 | 210000 | 785 | 1080 | 1.6587, EN 10084 | Kernfestigkeit nach Härten
Stahl 100Cr6 (weichgeglüht) | 7.85 | 210000 | 420 | 700 | 1.3505, EN ISO 683-17 | Wälzlagerstahl
Stahl 51CrV4 (Federstahl, vergütet) | 7.85 | 210000 | 900 | 1100 | 1.8159, EN 10089 |
Stahl 1.2312 (vorvergütet) | 7.85 | 210000 | 850 | 1000 | 40CrMnMoS8-6 | Formenstahl
Stahl 1.2343 (geglüht) | 7.80 | 210000 | 400 | 750 | X37CrMoV5-1 | Warmarbeitsstahl
Stahl 1.2379 (geglüht) | 7.70 | 210000 | 450 | 860 | X153CrMoV12 | Kaltarbeitsstahl
Stahl 1.2842 (geglüht) | 7.85 | 210000 | 400 | 750 | 90MnCrV8 | Kaltarbeitsstahl

# Edelstahl (Chrom-Nickel-Stahl)
Edelstahl 1.4301 | 7.90 | 200000 | 210 | 520 | X5CrNi18-10, V2A, AISI 304 | austenitisch
Edelstahl 1.4307 | 7.90 | 200000 | 200 | 500 | X2CrNi18-9, AISI 304L | austenitisch, gut schweißbar
Edelstahl 1.4305 | 7.90 | 200000 | 190 | 500 | X8CrNiS18-9, AISI 303 | Automatenqualität, nicht schweißen
Edelstahl 1.4310 (federhart) | 7.90 | 185000 | 1100 | 1300 | X10CrNi18-8, AISI 301 | Federband
Edelstahl 1.4401 | 7.98 | 200000 | 220 | 520 | X5CrNiMo17-12-2, V4A, AISI 316 | austenitisch
Edelstahl 1.4404 | 7.98 | 200000 | 220 | 520 | X2CrNiMo17-12-2, AISI 316L | austenitisch
Edelstahl 1.4571 | 7.98 | 200000 | 240 | 520 | X6CrNiMoTi17-12-2, V4A, AISI 316Ti | austenitisch
Edelstahl 1.4541 | 7.90 | 200000 | 200 | 500 | X6CrNiTi18-10, AISI 321 | austenitisch
Edelstahl 1.4539 | 8.00 | 195000 | 240 | 530 | X1NiCrMoCu25-20-5, 904L | hochkorrosionsbeständig
Edelstahl 1.4828 (hitzebeständig) | 7.90 | 200000 | 230 | 550 | X15CrNiSi20-12 |
Edelstahl 1.4841 (hitzebeständig) | 7.90 | 200000 | 230 | 550 | X15CrNiSi25-21 |
Edelstahl 1.4462 (Duplex) | 7.80 | 200000 | 460 | 660 | X2CrNiMoN22-5-3 | ferritisch-austenitisch
Edelstahl 1.4362 (Lean Duplex) | 7.80 | 200000 | 400 | 630 | X2CrNiN23-4 |
Edelstahl 1.4410 (Superduplex) | 7.80 | 200000 | 530 | 730 | X2CrNiMoN25-7-4 |
Edelstahl 1.4003 (ferritisch) | 7.70 | 220000 | 280 | 450 | X2CrNi12 |
Edelstahl 1.4016 (ferritisch) | 7.70 | 220000 | 260 | 450 | X6Cr17, AISI 430 |
Edelstahl 1.4512 (ferritisch) | 7.70 | 220000 | 210 | 380 | X2CrTi12, AISI 409 | Abgasanlagen
Edelstahl 1.4021 (vergütet) | 7.70 | 215000 | 500 | 700 | X20Cr13, AISI 420 | martensitisch
Edelstahl 1.4034 (vergütet) | 7.70 | 215000 | 650 | 800 | X46Cr13 | martensitisch
Edelstahl 1.4057 (vergütet) | 7.70 | 215000 | 600 | 800 | X17CrNi16-2, AISI 431 | martensitisch
Edelstahl 1.4104 (vergütet) | 7.70 | 215000 | 500 | 650 | X14CrMoS17 | Automatenqualität
Edelstahl 1.4122 (vergütet) | 7.70 | 215000 | 550 | 750 | X39CrMo17-1 |
Edelstahl 1.4542 (ausgehärtet) | 7.80 | 200000 | 1000 | 1070 | X5CrNiCuNb16-4, 17-4 PH |

# Gusseisen und Stahlguss
Gusseisen EN-GJL-200 | 7.15 | 100000 | 130 | 200 | EN 1561, GG-20 | Grauguss, spröde
Gusseisen EN-GJL-250 | 7.20 | 110000 | 165 | 250 | EN 1561, GG-25 | Grauguss, spröde
Gusseisen EN-GJL-300 | 7.25 | 120000 | 195 | 300 | EN 1561, GG-30 | Grauguss, spröde
Gusseisen EN-GJS-400-15 | 7.10 | 169000 | 250 | 400 | EN 1563, GGG-40 | Sphäroguss
Gusseisen EN-GJS-500-7 | 7.10 | 169000 | 320 | 500 | EN 1563, GGG-50 | Sphäroguss
Gusseisen EN-GJS-600-3 | 7.20 | 174000 | 370 | 600 | EN 1563, GGG-60 | Sphäroguss
Gusseisen EN-GJS-700-2 | 7.20 | 176000 | 420 | 700 | EN 1563, GGG-70 | Sphäroguss
Temperguss EN-GJMW-400-5 | 7.40 | 175000 | 220 | 400 | EN 1562 |
Stahlguss GE240 | 7.85 | 210000 | 240 | 450 | 1.0446, EN 10293, GS-45 |
Stahlguss GE300 | 7.85 | 210000 | 300 | 520 | 1.0558, EN 10293, GS-60 |

# Aluminium
Aluminium EN AW-1050A H14 | 2.70 | 69000 | 85 | 105 | Al99,5 | Reinaluminium
Aluminium EN AW-2007 T4 | 2.85 | 72500 | 210 | 340 | AlCu4PbMgMn | Automatenlegierung, nicht schweißen
Aluminium EN AW-2017A T4 | 2.79 | 72500 | 240 | 380 | AlCu4MgSi(A) | nicht schweißen
Aluminium EN AW-2024 T3 | 2.78 | 73000 | 290 | 435 | AlCu4Mg1 | hochfest, nicht schweißen
Aluminium EN AW-3003 H14 | 2.73 | 69500 | 125 | 145 | AlMn1Cu |
Aluminium EN AW-3103 H14 | 2.73 | 69500 | 120 | 140 | AlMn1 |
Aluminium AlMg1 (EN AW-5005 H14) | 2.70 | 70000 | 120 | 145 | AlMg1(B) | Blech, eloxierbar
Aluminium AlMg5 (EN AW-5019 H112) | 2.65 | 70000 | 110 | 250 | AlMg5 |
Aluminium EN AW-5052 H32 | 2.68 | 70000 | 130 | 210 | AlMg2,5 |
Aluminium EN AW-5083 H111 | 2.66 | 71000 | 125 | 275 | AlMg4,5Mn0,7 | seewasserbeständig, gut schweißbar
Aluminium EN AW-5086 H111 | 2.66 | 71000 | 100 | 240 | AlMg4 | seewasserbeständig
Aluminium EN AW-5754 H111 | 2.67 | 70000 | 80 | 190 | AlMg3 | weich
Aluminium EN AW-5754 H22 | 2.67 | 70000 | 130 | 220 | AlMg3 | Blech, Riffelblech
Aluminium EN AW-6005A T6 | 2.70 | 70000 | 215 | 255 | AlSiMg(A) | Strangpressprofile
Aluminium EN AW-6060 T66 | 2.70 | 70000 | 150 | 195 | AlMgSi | Strangpressprofile
Aluminium EN AW-6061 T6 | 2.70 | 70000 | 240 | 260 | AlMg1SiCu |
Aluminium EN AW-6063 T6 | 2.70 | 69500 | 170 | 215 | AlMg0,7Si | Strangpressprofile
Aluminium EN AW-6082 T4 | 2.70 | 70000 | 110 | 205 | AlSi1MgMn | kalt ausgelagert
Aluminium EN AW-6082 T6 | 2.70 | 70000 | 260 | 310 | AlSi1MgMn | Konstruktionslegierung
Aluminium EN AW-7020 T6 | 2.77 | 70000 | 280 | 350 | AlZn4,5Mg1 | schweißbar, hochfest
Aluminium EN AW-7022 T6 | 2.76 | 72000 | 420 | 490 | AlZn5Mg3Cu | hochfest
Aluminium EN AW-7075 T6 | 2.81 | 72000 | 480 | 540 | AlZn5,5MgCu | hochfest, nicht schweißen
Aluminiumguss EN AC-42100 T6 | 2.68 | 73000 | 190 | 230 | AlSi7Mg0,3 | Sand- und Kokillenguss
Aluminiumguss EN AC-43400 | 2.65 | 75000 | 140 | 240 | AlSi10Mg(Fe) | Druckguss
Aluminiumguss EN AC-44200 | 2.65 | 75000 | 70 | 150 | AlSi12 |
Aluminiumguss EN AC-46000 | 2.76 | 75000 | 140 | 240 | AlSi9Cu3(Fe) | Druckguss

# Kupfer, Messing, Bronze
Kupfer Cu-ETP (hart, R240) | 8.94 | 127000 | 180 | 240 | CW004A, E-Cu58 | Elektrokupfer
Kupfer Cu-ETP (weich, R200) | 8.94 | 127000 | 60 | 200 | CW004A, E-Cu58 | Elektrokupfer
Kupfer Cu-OF (R240) | 8.94 | 127000 | 180 | 240 | CW008A | sauerstofffrei
Kupfer Cu-DHP (R250) | 8.94 | 132000 | 200 | 250 | CW024A, SF-Cu | Rohre, Dachblech
Kupfer CuCr1Zr | 8.91 | 130000 | 350 | 440 | CW106C | Elektroden, hochleitfähig
Kupfer CuBe2 (ausgehärtet) | 8.26 | 131000 | 1000 | 1200 | CW101C | Federwerkstoff
Messing CuZn30 (R350) | 8.53 | 115000 | 170 | 350 | CW505L, Ms70 |
Messing CuZn37 (R300) | 8.44 | 110000 | 180 | 300 | CW508L, Ms63 | Blech
Messing CuZn39Pb3 | 8.47 | 96000 | 250 | 430 | CW614N, Ms58 | Automatenmessing
Messing CuZn40Pb2 | 8.43 | 96000 | 220 | 430 | CW617N | Schmiedemessing
Bronze CuSn6 (R420) | 8.82 | 118000 | 260 | 420 | CW452K | Zinnbronze
Bronze CuSn8 (R450) | 8.80 | 115000 | 280 | 450 | CW453K | Zinnbronze, Gleitlager
Bronze CuSn12-C (Guss) | 8.70 | 100000 | 140 | 260 | CC483K | Gleitlager
Rotguss CuSn5Zn5Pb5-C | 8.70 | 95000 | 90 | 200 | CC491K, Rg5 | Armaturen
Rotguss CuSn7Zn4Pb7-C | 8.80 | 100000 | 120 | 230 | CC493K, Rg7 | Gleitlager
Aluminiumbronze CuAl10Ni5Fe4 | 7.60 | 120000 | 330 | 680 | CW307G | seewasserbeständig
Kupfer-Nickel CuNi10Fe1Mn | 8.90 | 135000 | 100 | 290 | CW352H | Seewasserleitungen
Neusilber CuNi18Zn20 (R450) | 8.72 | 135000 | 250 | 450 | CW409J |

# Sonstige Metalle
Titan Grade 2 | 4.51 | 105000 | 275 | 345 | 3.7035 | Reintitan
Titan Grade 5 (Ti6Al4V) | 4.43 | 114000 | 830 | 900 | 3.7165 |
Magnesium AZ31B | 1.77 | 45000 | 150 | 240 | MgAl3Zn1 | Blech, Profile
Magnesium AZ91 (Druckguss) | 1.81 | 45000 | 150 | 230 | MgAl9Zn1 |
Zink Druckguss ZP0410 | 6.70 | 85000 | 250 | 330 | ZnAl4Cu1, Zamak 5 |
Zink Titanzink (Blech) | 7.18 | 80000 | 100 | 150 | EN 988 | Dach und Fassade
Blei | 11.34 | 16000 | 8 | 15 | Pb 99,9 | kriecht unter Last
Zinn | 7.29 | 47000 | 9 | 15 | Sn 99,9 |
Nickel 99,2 (geglüht) | 8.90 | 205000 | 100 | 380 | 2.4068, Ni 201 |
Nickellegierung 2.4360 (Monel 400) | 8.80 | 180000 | 175 | 450 | NiCu30Fe |
Nickellegierung 2.4819 (C-276) | 8.89 | 205000 | 280 | 700 | NiMo16Cr15W |
Nickellegierung 2.4856 (Alloy 625) | 8.44 | 205000 | 415 | 830 | NiCr22Mo9Nb |
Nickellegierung 2.4668 (Alloy 718) | 8.19 | 200000 | 1030 | 1240 | NiCr19Fe19Nb5Mo3 | ausgehärtet
Molybdän | 10.22 | 329000 | 550 | 650 | Mo 99,95 |
Wolfram | 19.25 | 405000 | 750 | 980 | W 99,95 | spröde

# Holz
Holz Nadelholz C16 | 0.37 | 8000 | 16 | 0 | EN 338 | Bauholz; fy = Biegefestigkeit
Holz Nadelholz C24 | 0.42 | 11000 | 24 | 0 | EN 338 | Bauholz (Fichte / Tanne); fy = Biegefestigkeit
Holz Nadelholz C30 | 0.46 | 12000 | 30 | 0 | EN 338 | Bauholz; fy = Biegefestigkeit
Holz Laubholz D30 | 0.64 | 11000 | 30 | 0 | EN 338 | z. B. Eiche; fy = Biegefestigkeit
Holz Laubholz D40 | 0.66 | 13000 | 40 | 0 | EN 338 | z. B. Buche; fy = Biegefestigkeit
Holz Brettschichtholz GL24h | 0.42 | 11500 | 24 | 0 | EN 14080 | Leimbinder
Holz Brettschichtholz GL28h | 0.46 | 12600 | 28 | 0 | EN 14080 | Leimbinder
Holz Brettschichtholz GL32h | 0.49 | 14200 | 32 | 0 | EN 14080 | Leimbinder
Holz Fichte | 0.47 | 11000 | 24 | 78 | Picea abies | rm = Biegefestigkeit fehlerfreier Proben
Holz Tanne | 0.45 | 11000 | 24 | 73 | Abies alba |
Holz Kiefer | 0.52 | 12000 | 24 | 87 | Pinus sylvestris |
Holz Lärche | 0.59 | 13800 | 30 | 99 | Larix decidua | witterungsfest
Holz Douglasie | 0.51 | 12000 | 24 | 85 | Pseudotsuga menziesii |
Holz Eiche | 0.69 | 13000 | 30 | 95 | Quercus robur |
Holz Buche | 0.72 | 16000 | 40 | 123 | Fagus sylvatica |
Holz Esche | 0.69 | 13400 | 35 | 120 | Fraxinus excelsior | zäh
Holz Ahorn | 0.63 | 11400 | 30 | 112 | Acer pseudoplatanus |
Holz Birke | 0.65 | 14500 | 30 | 125 | Betula pendula |
Holz Nussbaum | 0.68 | 12500 | 30 | 119 | Juglans regia |
Holz Kirschbaum | 0.60 | 10500 | 30 | 98 | Prunus avium |
Holz Erle | 0.55 | 9700 | 24 | 85 | Alnus glutinosa |
Holz Linde | 0.53 | 7400 | 18 | 90 | Tilia |
Holz Pappel | 0.45 | 8800 | 18 | 60 | Populus |
Holz Robinie | 0.77 | 13600 | 40 | 136 | Robinia pseudoacacia | sehr dauerhaft
Holz Teak | 0.68 | 13000 | 35 | 100 | Tectona grandis |
Holz Sipo-Mahagoni | 0.59 | 11000 | 30 | 100 | Entandrophragma utile |
Holz Meranti | 0.55 | 12000 | 30 | 85 | Shorea |
Holz Bangkirai | 0.95 | 17000 | 50 | 140 | Shorea laevis | Terrassenholz
Holz Bongossi (Azobé) | 1.06 | 17000 | 60 | 180 | Lophira alata | Wasserbau
Holz Balsa | 0.15 | 2600 | 5 | 19 | Ochroma pyramidale | Modellbau, Kernwerkstoff

# Holzwerkstoffe
Spanplatte P2 | 0.65 | 1800 | 11 | 0 | EN 312 | Möbelbau, trocken
Spanplatte P5 | 0.68 | 2400 | 16 | 0 | EN 312 | tragend, feucht
MDF | 0.75 | 2700 | 22 | 0 | EN 622-5 | mitteldichte Faserplatte
HDF | 0.90 | 4000 | 35 | 0 | EN 622-5 | hochdichte Faserplatte
OSB/3 | 0.62 | 3500 | 20 | 0 | EN 300 | Werte in Hauptachse
Sperrholz Birke (Multiplex) | 0.68 | 9000 | 40 | 0 | EN 636 | Werte in Faserrichtung der Decklage
Sperrholz Buche | 0.76 | 10000 | 50 | 0 | EN 636 |
Sperrholz Pappel | 0.45 | 5000 | 25 | 0 | EN 636 | leicht
Siebdruckplatte Birke | 0.70 | 9000 | 40 | 0 | EN 636, phenolharzbeschichtet | Fahrzeugbau, Böden
Tischlerplatte (Stabsperrholz) | 0.48 | 5000 | 20 | 0 | DIN 68705-2 |
Furnierschichtholz LVL | 0.51 | 13800 | 44 | 0 | EN 14374 | z. B. Kerto-S
Brettsperrholz CLT (Fichte) | 0.47 | 11000 | 24 | 0 | EN 16351 | Wert der Längslagen

# Kunststoff (Thermoplast)
Kunststoff PE-LD | 0.92 | 200 | 9 | 10 | Polyethylen niedriger Dichte |
Kunststoff PE-HD | 0.95 | 1000 | 20 | 25 | Polyethylen hoher Dichte, PE 300 |
Kunststoff PE-HMW (PE 500) | 0.95 | 1200 | 25 | 28 | hochmolekulares Polyethylen |
Kunststoff PE-UHMW (PE 1000) | 0.93 | 700 | 20 | 40 | ultrahochmolekulares Polyethylen | Gleitleisten
Kunststoff PP-H | 0.91 | 1400 | 32 | 35 | Polypropylen Homopolymer |
Kunststoff PP-C | 0.90 | 1100 | 25 | 30 | Polypropylen Copolymer | schlagzäh
Kunststoff PVC-U (hart) | 1.42 | 3000 | 55 | 55 | Polyvinylchlorid ohne Weichmacher |
Kunststoff PVC-C | 1.55 | 3400 | 60 | 60 | nachchloriertes PVC | bis 90 °C
Kunststoff PVC-P (weich) | 1.25 | 50 | 15 | 18 | PVC mit Weichmacher | Schläuche, Folien
Kunststoff PS | 1.05 | 3200 | 45 | 45 | Polystyrol | spröde
Kunststoff PS schlagfest (HIPS) | 1.04 | 1800 | 25 | 28 | SB |
Kunststoff ABS | 1.05 | 2300 | 45 | 45 | Acrylnitril-Butadien-Styrol |
Kunststoff ASA | 1.07 | 2500 | 50 | 50 | Acrylnitril-Styrol-Acrylat | witterungsfest
Kunststoff SAN | 1.08 | 3600 | 70 | 70 | Styrol-Acrylnitril |
Kunststoff PMMA (Acrylglas) | 1.19 | 3300 | 70 | 72 | Polymethylmethacrylat, Plexiglas |
Kunststoff PC | 1.20 | 2400 | 60 | 65 | Polycarbonat, Makrolon |
Kunststoff PET | 1.38 | 3100 | 85 | 85 | Polyethylenterephthalat, PET-C |
Kunststoff PET-G | 1.27 | 2100 | 50 | 50 | glykolmodifiziertes PET |
Kunststoff PBT | 1.31 | 2600 | 55 | 55 | Polybutylenterephthalat |
Kunststoff PA 6 (trocken) | 1.14 | 3000 | 80 | 80 | Polyamid 6 |
Kunststoff PA 6 (konditioniert) | 1.14 | 1000 | 45 | 50 | Polyamid 6, luftfeucht | übliche Einbaufeuchte
Kunststoff PA 66 (trocken) | 1.14 | 3100 | 85 | 85 | Polyamid 66 |
Kunststoff PA 66 (konditioniert) | 1.14 | 1100 | 50 | 55 | Polyamid 66, luftfeucht |
Kunststoff PA 6 GF30 (trocken) | 1.36 | 9500 | 180 | 180 | Polyamid 6, 30 % Glasfaser | kein Fließen: fy = Bruch
Kunststoff PA 12 | 1.02 | 1400 | 45 | 50 | Polyamid 12 |
Kunststoff POM-C | 1.41 | 2800 | 65 | 65 | Polyoxymethylen Copolymer | Zerspanteile
Kunststoff POM-H | 1.42 | 3100 | 70 | 70 | Polyoxymethylen Homopolymer, Delrin |
Kunststoff PTFE | 2.16 | 500 | 10 | 25 | Polytetrafluorethylen, Teflon | kriecht unter Last
Kunststoff PVDF | 1.78 | 2100 | 50 | 50 | Polyvinylidenfluorid |
Kunststoff PEEK | 1.31 | 3800 | 100 | 100 | Polyetheretherketon | bis 250 °C
Kunststoff PPS | 1.35 | 3500 | 85 | 85 | Polyphenylensulfid | kein Fließen: fy = Bruch
Kunststoff PSU | 1.24 | 2500 | 75 | 75 | Polysulfon |
Kunststoff PPSU | 1.29 | 2350 | 70 | 70 | Polyphenylsulfon |
Kunststoff PEI | 1.27 | 3200 | 105 | 105 | Polyetherimid, Ultem |
Kunststoff PLA (3D-Druck) | 1.24 | 3300 | 50 | 55 | Polylactid | gedruckt je nach Füllung weniger

# Duroplast und Faserverbund
Hartpapier HP 2061 | 1.40 | 7000 | 100 | 100 | PF CP 201, Pertinax | kein Fließen: fy = Bruch
Hartgewebe HGW 2082 | 1.40 | 7000 | 80 | 80 | PF CC 201 | kein Fließen: fy = Bruch
Glashartgewebe EP GC 202 (FR4) | 1.90 | 22000 | 300 | 300 | EN 60893 | kein Fließen: fy = Bruch
Epoxidharz (unverstärkt) | 1.20 | 3200 | 70 | 70 | EP |
Polyesterharz (unverstärkt) | 1.20 | 3500 | 55 | 55 | UP |
Phenolharz-Formmasse | 1.40 | 7500 | 50 | 50 | PF, Bakelit | spröde
GFK Matte / Polyester (Handlaminat) | 1.50 | 8000 | 100 | 100 | Glasfaser etwa 30 % | kein Fließen: fy = Bruch
GFK Gewebe / Epoxid | 1.90 | 22000 | 300 | 300 | Glasfaser etwa 50 % | kein Fließen: fy = Bruch
GFK pultrudiert (Profile) | 1.90 | 23000 | 240 | 240 | EN 13706 E23 | Werte in Längsrichtung
CFK Gewebe / Epoxid (quasiisotrop) | 1.55 | 50000 | 500 | 500 | Kohlefaser etwa 55 % | kein Fließen: fy = Bruch
CFK unidirektional / Epoxid | 1.55 | 130000 | 1500 | 1500 | Kohlefaser etwa 60 % | nur in Faserrichtung
HPL-Kompaktplatte | 1.40 | 9000 | 70 | 70 | EN 438 | Schichtstoff
Mineralwerkstoff (Acrylstein) | 1.70 | 9000 | 40 | 40 | z. B. Corian |

# Schaumstoff
Schaum EPS (Styropor, 20 kg/m³) | 0.02 | 6 | 0.1 | 0.2 | expandiertes Polystyrol | fy = Druckspannung bei 10 % Stauchung
Schaum XPS (35 kg/m³) | 0.035 | 20 | 0.3 | 0.4 | extrudiertes Polystyrol | fy = Druckspannung bei 10 % Stauchung
Schaum PUR hart (40 kg/m³) | 0.04 | 6 | 0.2 | 0.3 | Polyurethan-Hartschaum |
Schaum PUR weich (30 kg/m³) | 0.03 | 0.05 | 0.01 | 0.1 | Polyurethan-Weichschaum | Polster
Schaum PE (30 kg/m³) | 0.03 | 0.5 | 0.03 | 0.3 | Polyethylen-Schaum | Verpackung
Schaum PVC hart (Platte) | 0.55 | 900 | 15 | 15 | z. B. Forex | Schilder, Messebau
Zellkautschuk EPDM | 0.15 | 0.3 | 0.05 | 0.5 | Moosgummi | Dichtungen

# Gummi und Elastomere
Gummi NR 65 Shore A | 1.15 | 4 | 18 | 18 | Naturkautschuk | fy = Reißfestigkeit
Gummi SBR 65 Shore A | 1.35 | 5 | 5 | 5 | Styrol-Butadien-Kautschuk | Plattenware
Gummi NBR 70 Shore A | 1.30 | 6 | 12 | 12 | Nitrilkautschuk | ölbeständig
Gummi HNBR 70 Shore A | 1.25 | 7 | 20 | 20 | hydrierter Nitrilkautschuk |
Gummi EPDM 70 Shore A | 1.15 | 6 | 10 | 10 | Ethylen-Propylen-Dien | witterungsfest
Gummi CR 65 Shore A | 1.40 | 5 | 10 | 10 | Chloropren, Neopren |
Gummi IIR 60 Shore A | 1.20 | 4 | 8 | 8 | Butylkautschuk | gasdicht
Gummi FKM 75 Shore A | 1.85 | 8 | 10 | 10 | Fluorkautschuk, Viton | bis 200 °C
Gummi Silikon VMQ 60 Shore A | 1.20 | 3 | 7 | 7 | Silikonkautschuk | bis 200 °C
Polyurethan-Elastomer 90 Shore A | 1.25 | 50 | 40 | 40 | PUR, z. B. Vulkollan | Rollen, Abstreifer
Elastomer TPU 95 Shore A | 1.22 | 100 | 45 | 45 | thermoplastisches Polyurethan |
Elastomer TPE-S 60 Shore A | 1.05 | 3 | 6 | 6 | thermoplastisches Elastomer |

# Glas und Keramik
Glas Floatglas | 2.50 | 70000 | 45 | 45 | Kalk-Natron-Glas, EN 572 | fy = Biegezugfestigkeit, spröde
Glas ESG | 2.50 | 70000 | 120 | 120 | Einscheiben-Sicherheitsglas, EN 12150 | fy = Biegezugfestigkeit
Glas VSG aus Float | 2.50 | 70000 | 45 | 45 | Verbund-Sicherheitsglas | ohne Verbundwirkung gerechnet
Glas Borosilikat | 2.23 | 63000 | 25 | 25 | z. B. Duran |
Glas Quarzglas | 2.20 | 72000 | 50 | 50 | SiO2 |
Keramik Aluminiumoxid 99 % | 3.90 | 370000 | 300 | 300 | Al2O3 | fy = Biegefestigkeit, spröde
Keramik Zirkonoxid | 6.05 | 205000 | 800 | 800 | ZrO2 (Y-TZP) |
Keramik Siliziumkarbid | 3.15 | 410000 | 400 | 400 | SSiC |
Keramik Siliziumnitrid | 3.25 | 300000 | 700 | 700 | Si3N4 |
Keramik Hartporzellan | 2.40 | 70000 | 60 | 60 | C 110 |

# Stein, Beton, Baustoffe
Beton C25/30 | 2.40 | 31000 | 2.6 | 25 | EN 206 | fy = Zugfestigkeit, rm = Druckfestigkeit
Beton C30/37 | 2.40 | 33000 | 2.9 | 30 | EN 206 | fy = Zugfestigkeit, rm = Druckfestigkeit
Stahlbeton | 2.50 | 31000 | 2.6 | 25 | C25/30 mit Bewehrung | nur für die Masse; Bemessung getrennt
Porenbeton | 0.50 | 1750 | 0.4 | 3.5 | PP4-0,50 | rm = Druckfestigkeit
Kalksandstein | 1.80 | 9000 | 1 | 20 | KS 20-1,8 | streut stark
Mauerziegel | 1.80 | 9000 | 1 | 12 | Mz 12-1,8 | streut stark
Gipskartonplatte | 0.80 | 2500 | 6 | 0 | EN 520 | fy = Biegefestigkeit längs
Gipsfaserplatte | 1.15 | 3800 | 5.8 | 0 | EN 15283-2 |
Naturstein Granit | 2.70 | 50000 | 12 | 160 | | fy = Biegefestigkeit, rm = Druckfestigkeit; streut
Naturstein Marmor | 2.70 | 60000 | 10 | 100 | | streut stark
Naturstein Sandstein | 2.30 | 15000 | 5 | 60 | | streut stark
Naturstein Schiefer | 2.80 | 70000 | 40 | 150 | | streut stark

# Sonstiges
Kork (Presskork) | 0.25 | 20 | 1 | 1 | | Dichtungen, Dämmung
Leder | 0.90 | 100 | 20 | 20 | |
Vollpappe | 0.80 | 3000 | 30 | 30 | Karton |
Wollfilz | 0.30 | 5 | 1 | 1 | DIN 61200 |
Wasser | 1.00 | 0 | 0 | 0 | 20 °C | nur für die Masse (Füllungen)
Hydrauliköl | 0.88 | 0 | 0 | 0 | HLP 46 | nur für die Masse (Füllungen)
"""

def _num(s):
    s = str(s).strip().replace(",", ".")
    if not s or s == "-":
        return 0.0
    v = float(s)
    return int(v) if v == int(v) and abs(v) >= 1 else v


def builtin():
    """the built-in library: {name: {cat, rho, E, fy, rm, norm, note}} in library order"""
    out, cat = {}, CAT_NONE
    for line in _T.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            cat = line[1:].strip()
            continue
        c = [x.strip() for x in line.split("|")]
        c += [""] * (7 - len(c))
        out[c[0]] = {"cat": cat, "rho": float(str(c[1]).replace(",", ".")), "E": _num(c[2]), "fy": _num(c[3]), "rm": _num(c[4]),
                     "norm": c[5], "note": c[6], "src": "lib"}
    return out


def user_file():
    d = os.path.join(os.path.expanduser("~"), ".pa_cad")
    return os.path.join(d, "werkstoffe" + EXT)


def clean(d, name=""):
    """one material record with all fields and the right types (raises ValueError with a German text)"""
    def f(key, *alt):
        for k in (key,) + alt:
            if k in d and str(d[k]).strip() != "":
                try:
                    return _num(d[k])
                except Exception:
                    raise ValueError("%s: '%s' bei %s ist keine Zahl" % (name or "Werkstoff", d[k], key))
        return 0.0
    rho = f("rho", "dichte", "Dichte")
    if rho < 0 or rho > 30:
        raise ValueError("%s: Dichte %s g/cm³ ist nicht möglich (0 bis 30)" % (name or "Werkstoff", rho))
    E, fy, rm = f("E", "e"), f("fy", "re", "Re"), f("rm", "Rm")
    if min(E, fy, rm) < 0:
        raise ValueError("%s: negative Werte sind nicht möglich" % (name or "Werkstoff"))
    cat = str(d.get("cat") or d.get("kategorie") or d.get("Kategorie") or CAT_OWN).strip() or CAT_OWN
    return {"cat": cat, "rho": float(rho), "E": E, "fy": fy, "rm": rm, "norm": str(d.get("norm", "") or "").strip(),
            "note": str(d.get("note", d.get("bemerkung", "")) or "").strip()}


class Library:
    """built-in materials plus the user's own ones and his changes"""

    def __init__(self, path=None):
        self.path = path or user_file()
        self.base = builtin()
        self.own = {}                # name -> record: own materials and changed built-in ones
        self.hidden = set()          # built-in materials the user removed from his lists
        self.imports = []            # [{"name", "version", "date", "count"}] what was imported
        self.load()

    # ---- storage
    def load(self):
        self.own, self.hidden, self.imports = {}, set(), []
        try:
            with open(self.path, encoding="utf-8") as fh:
                d = json.load(fh)
            for m in d.get("materials", []):
                try:
                    self.own[str(m["name"]).strip()] = dict(clean(m, m.get("name", "")), src="own")
                except Exception:
                    continue
            self.hidden = set(d.get("hidden", []))
            self.imports = list(d.get("imports", []))
        except Exception:
            pass

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        d = {"format": FORMAT, "version": LIB_VERSION, "name": "Eigene Werkstoffe",
             "materials": [dict({"name": n}, **{k: v for k, v in r.items() if k != "src"}) for n, r in sorted(self.own.items())],
             "hidden": sorted(self.hidden), "imports": self.imports[-30:]}
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(d, fh, indent=1, ensure_ascii=False)
        os.replace(tmp, self.path)

    # ---- content
    def all(self):
        """{name: record} - built-in order, own materials after their category, 'Kein Werkstoff' last"""
        out = {}
        cats = [c for c, _ in CATS]
        items = [(n, r) for n, r in self.base.items() if n not in self.hidden and n not in self.own]
        items += [(n, dict(r, src="changed" if n in self.base else "own")) for n, r in self.own.items()]
        pos = {n: i for i, n in enumerate(self.base)}

        def key(nr):
            n, r = nr
            c = r["cat"]
            return (cats.index(c) if c in cats else len(cats) - 3, c, pos.get(n, 10 ** 6), n.lower())
        for n, r in sorted(items, key=key):
            out[n] = r
        out[NO_MATERIAL] = {"cat": CAT_NONE, "rho": 0.0, "E": 0, "fy": 0, "rm": 0, "norm": "", "note": "ohne Dichte: Masse 0", "src": "lib"}
        return out

    def state(self, name):
        """'lib', 'changed' (built-in, changed by the user) or 'own'"""
        if name in self.own:
            return "changed" if name in self.base else "own"
        return "lib"

    def set(self, name, rec, old=None):
        name = str(name).strip()
        if not name or name == NO_MATERIAL:
            raise ValueError("Bitte einen Namen eingeben.")
        if old and old != name:
            if name in self.all():
                raise ValueError("Den Werkstoff '%s' gibt es schon." % name)
            if old in self.own and old not in self.base:
                del self.own[old]
        self.own[name] = dict(clean(rec, name), src="own")
        self.hidden.discard(name)
        self.save()

    def remove(self, name):
        """own material: deleted. Built-in: change taken back; unchanged built-in: hidden."""
        if name in self.own:
            del self.own[name]
        elif name in self.base:
            self.hidden.add(name)
        self.save()

    def reset(self, name=None):
        """take back changes of built-in materials and show hidden ones again (one or all)"""
        if name is None:
            self.own = {n: r for n, r in self.own.items() if n not in self.base}
            self.hidden = set()
        else:
            if name in self.base:
                self.own.pop(name, None)
            self.hidden.discard(name)
        self.save()

    # ---- files
    def export(self, path, names=None, title="PA CAD Werkstoffe"):
        allm = self.all()
        names = [n for n in (names or allm) if n in allm and n != NO_MATERIAL]
        rows = [dict({"name": n}, **{k: v for k, v in allm[n].items() if k != "src"}) for n in names]
        ext = os.path.splitext(path)[1].lower()
        if ext == ".csv":
            import csv
            with open(path, "w", encoding="utf-8-sig", newline="") as fh:
                w = csv.writer(fh, delimiter=";")
                w.writerow(HEAD)
                for r in rows:
                    w.writerow([r["name"], r["cat"]] + [str(r[k]).replace(".", ",") for k in ("rho", "E", "fy", "rm")] + [r["norm"], r["note"]])
        elif ext == ".xlsx":
            xlsx_write(path, [HEAD] + [[r["name"], r["cat"], r["rho"], r["E"], r["fy"], r["rm"], r["norm"], r["note"]] for r in rows],
                       (42, 34, 14, 14, 16, 12, 36, 50))
        else:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump({"format": FORMAT, "version": LIB_VERSION, "name": title, "materials": rows}, fh, indent=1, ensure_ascii=False)
        return len(rows)

    def read_file(self, path):
        """-> (title, version, [(name, record)], [error texts]) without changing anything"""
        ext = os.path.splitext(path)[1].lower()
        title, ver, raw, errs = os.path.splitext(os.path.basename(path))[0], "", [], []
        if ext in (".csv", ".txt"):
            import csv
            data = open(path, "rb").read()
            for enc in ("utf-8-sig", "cp1252"):
                try:
                    txt = data.decode(enc)
                    break
                except UnicodeDecodeError:
                    continue
            delim = ";" if txt.count(";") >= txt.count(",") or txt.count("\t") == 0 and ";" in txt else ","
            if txt.count("\t") > txt.count(";"):
                delim = "\t"
            raw = _rows(list(csv.reader(txt.splitlines(), delimiter=delim)))
        elif ext in (".xlsx", ".xlsm"):
            raw = _rows(xlsx_read(path))
        else:
            with open(path, encoding="utf-8-sig") as fh:
                d = json.load(fh)
            if isinstance(d, dict) and d.get("format") not in (None, FORMAT):
                raise ValueError("Das ist keine Werkstoff-Datei von PA CAD (Format '%s')." % d.get("format"))
            if isinstance(d, dict):
                title, ver = str(d.get("name") or title), str(d.get("version", ""))
                raw = list(d.get("materials", []))
            else:
                raw = list(d)
        out = []
        for m in raw:
            n = str(m.get("name", "")).strip()
            if not n or n == NO_MATERIAL:
                continue
            try:
                out.append((n, clean(m, n)))
            except ValueError as e:
                errs.append(str(e))
        if not out and not errs:
            raise ValueError("In der Datei wurden keine Werkstoffe gefunden. Erwartet wird eine Kopfzeile mit Name und Dichte.")
        return title, ver, out, errs

    def merge(self, items, overwrite=True, title="", ver=""):
        """take materials over. Existing names are updated (overwrite) or kept. -> (new, updated, same, kept)"""
        allm = self.all()
        new = upd = same = kept = 0
        for n, r in items:
            cur = allm.get(n)
            if cur is None:
                new += 1
            elif all(cur.get(k) == r.get(k) for k in ("cat", "rho", "E", "fy", "rm", "norm", "note")):
                same += 1
                continue
            elif not overwrite:
                kept += 1
                continue
            else:
                upd += 1
            self.own[n] = dict(r, src="own")
            self.hidden.discard(n)
        if new or upd:
            import time
            self.imports.append({"name": title, "version": ver, "date": time.strftime("%d.%m.%Y"), "count": new + upd})
            self.save()
        return new, upd, same, kept


def xlsx_write(path, table, widths=()):
    """a plain Excel workbook with one sheet, written directly (no extra package). First row = bold header."""
    import zipfile
    from xml.sax.saxutils import escape

    def col(i):
        n = ""
        i += 1
        while i:
            i, r = divmod(i - 1, 26)
            n = chr(65 + r) + n
        return n
    rows = []
    for ri, row in enumerate(table, 1):
        cells = []
        for ci, v in enumerate(row):
            ref = "%s%d" % (col(ci), ri)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                cells.append('<c r="%s"><v>%r</v></c>' % (ref, v))
            elif str(v) != "":
                cells.append('<c r="%s" t="inlineStr"%s><is><t xml:space="preserve">%s</t></is></c>'
                             % (ref, ' s="1"' if ri == 1 else "", escape(str(v))))
        rows.append('<row r="%d">%s</row>' % (ri, "".join(cells)))
    cols = "".join('<col min="%d" max="%d" width="%s" customWidth="1"/>' % (i, i, w) for i, w in enumerate(widths, 1))
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    sheet = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet %s><sheetViews><sheetView workbookViewId="0">'
             '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>%s<sheetData>%s</sheetData>'
             '<autoFilter ref="A1:%s%d"/></worksheet>'
             % (ns, ("<cols>%s</cols>" % cols) if cols else "", "".join(rows), col(max(len(table[0]) - 1, 0)), max(len(table), 1)))
    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet %s><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
              '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill>'
              '<fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
              '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="2">'
              '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
              '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>' % ns)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                   '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                   '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" '
                   'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook %s '
                   'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
                   '<sheet name="Werkstoffe" sheetId="1" r:id="rId1"/></sheets></workbook>' % ns)
        z.writestr("xl/_rels/workbook.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
                   '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
        z.writestr("xl/styles.xml", styles)
        z.writestr("xl/worksheets/sheet1.xml", sheet)


def xlsx_read(path):
    """first sheet of an Excel workbook as a list of rows (no extra package)"""
    import zipfile
    import re
    import xml.etree.ElementTree as ET
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        shared = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(ns + "si"):
                shared.append("".join(t.text or "" for t in si.iter(ns + "t")))
        sheets = sorted((n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
                        key=lambda n: int(re.search(r"(\d+)\.xml", n).group(1)))
        if not sheets:
            raise ValueError("Die Excel-Datei enthält kein Tabellenblatt.")
        root = ET.fromstring(z.read(sheets[0]))
    out = []
    for row in root.iter(ns + "row"):
        cells = {}
        for k, c in enumerate(row.iter(ns + "c")):
            ref = c.get("r") or ""
            letters = "".join(ch for ch in ref if ch.isalpha())
            ci = k
            if letters:
                ci = 0
                for ch in letters.upper():
                    ci = ci * 26 + ord(ch) - 64
                ci -= 1
            t = c.get("t")
            v = c.find(ns + "v")
            if t == "s" and v is not None:
                val = shared[int(v.text)] if v.text and int(v.text) < len(shared) else ""
            elif t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter(ns + "t"))
            elif v is not None and v.text is not None:
                val = v.text if t in ("str", "b", "e") else v.text
            else:
                val = ""
            cells[ci] = val
        if cells:
            out.append([cells.get(i, "") for i in range(max(cells) + 1)])
    return out


HEAD = ["Name", "Kategorie", "Dichte [g/cm3]", "E-Modul [N/mm2]", "Re / Rp0,2 [N/mm2]", "Rm [N/mm2]", "Norm / Nummer", "Bemerkung"]
_COLS = (("name", ("name", "werkstoff", "bezeichnung", "material")), ("cat", ("kategorie", "gruppe", "cat", "category")),
         ("rho", ("dichte", "rho", "density")), ("E", ("e-modul", "emodul", "e modul", "e [", "young")),
         ("fy", ("re", "rp0", "streckgrenze", "fy", "yield")), ("rm", ("rm", "zugfestigkeit", "tensile")),
         ("norm", ("norm", "nummer", "standard")), ("note", ("bemerkung", "hinweis", "note", "kommentar")))


def _rows(table):
    """table with a header line -> list of dicts (columns found by their titles, any order)"""
    table = [r for r in table if any(str(c).strip() for c in r)]
    if not table:
        return []
    head = [str(c).strip().lower() for c in table[0]]
    idx = {}
    for key, words in _COLS:
        for i, h in enumerate(head):
            if i in idx.values():
                continue
            if h == "e" and key == "E" or any(h == w or h.startswith(w) for w in words):
                idx[key] = i
                break
    if "name" not in idx or "rho" not in idx:
        if len(head) >= 3:               # no usable header: fixed order as in the export
            idx = {k: i for i, (k, _) in enumerate(_COLS) if i < len(head)}
            try:
                float(str(table[0][2]).replace(",", "."))
                body = table
            except Exception:
                body = table[1:]
        else:
            return []
    else:
        body = table[1:]
    out = []
    for r in body:
        out.append({k: (r[i] if i < len(r) else "") for k, i in idx.items()})
    return out


LIB = None


def lib():
    global LIB
    if LIB is None:
        LIB = Library()
    return LIB


def apply(target):
    """fill the program's material table (pacad_model.MATERIALS) in place from the library"""
    allm = lib().all()
    keep = {n: r for n, r in target.items() if r.get("src") == "file" and n not in allm}
    target.clear()
    for n, r in allm.items():
        if n == NO_MATERIAL:
            continue
        target[n] = r
    target.update(keep)
    target[NO_MATERIAL] = allm[NO_MATERIAL]
    return target


def find(text, table):
    """material for a free text (name of an Inventor material, a number like 1.4404, EN AW-6082 ...) or None"""
    t = str(text or "").strip().lower()
    if not t:
        return None
    for n in table:
        if n.lower() == t:
            return n
    import re
    for num in re.findall(r"\d\.\d{4}", t):                      # material number
        for n, r in table.items():
            if num in n or num in str(r.get("norm", "")):
                return n
    m = re.search(r"(?:en\s*aw|aw|alu\w*)[\s-]*(\d{4}a?)", t)
    if m:
        c = [n for n in table if n.startswith("Aluminium") and m.group(1).upper() in n.upper()]
        for pref in (" T66", " T6", " H22", " H14", ""):         # the usual temper first
            for n in c:
                if n.endswith(pref) or (pref and pref + ")" in n):
                    return n
    return None


def fmt(v, unit=""):
    """number for lists: 0 -> '-', small values with decimals, German comma"""
    if not v:
        return "-"
    if v >= 100:
        s = "%d" % round(v)
    elif v >= 10:
        s = ("%.1f" % v).rstrip("0").rstrip(".")
    else:
        s = ("%.3f" % v).rstrip("0").rstrip(".")
    return s.replace(".", ",") + ((" " + unit) if unit else "")


# ==========================================================================
# user interface (Qt is imported here only)
# ==========================================================================
def fill_combo(combo, table, current=None, usable_only=False):
    """material list of a combo box, grouped by category with headings that cannot be chosen"""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFont, QBrush, QColor
    combo.blockSignals(True)
    cur = current if current is not None else combo.currentText()
    combo.clear()
    last = None
    model = combo.model()
    for n, r in table.items():
        if usable_only and (not r.get("E") or not r.get("fy")):
            continue
        c = r.get("cat", "")
        if c != last and n != NO_MATERIAL:
            combo.addItem("—  %s  —" % c)
            it = model.item(combo.count() - 1)
            it.setFlags(Qt.NoItemFlags)
            f = QFont(combo.font())
            f.setBold(True)
            it.setFont(f)
            it.setForeground(QBrush(QColor("#0a84ff")))
            last = c
        combo.addItem(n)
    if cur and combo.findText(cur) < 0 and not usable_only:
        combo.addItem(cur)
    i = combo.findText(cur) if cur else -1
    if i < 0:
        i = next((k for k in range(combo.count()) if model.item(k).flags() != Qt.NoItemFlags), 0)
    combo.setCurrentIndex(i)
    combo.setMaxVisibleItems(30)
    combo.blockSignals(False)


def edit_dialog(parent, library, name=None, copy=False):
    """new material / edit / copy -> name of the saved material or None"""
    from PySide6.QtWidgets import (QDialog, QFormLayout, QLineEdit, QComboBox, QDialogButtonBox, QMessageBox, QLabel)
    allm = library.all()
    rec = dict(allm.get(name) or {"cat": CAT_OWN, "rho": 7.85, "E": 210000, "fy": 235, "rm": 360, "norm": "", "note": ""})
    d = QDialog(parent)
    d.setWindowTitle("Werkstoff bearbeiten" if name and not copy else "Neuer Werkstoff")
    f = QFormLayout(d)
    e_name = QLineEdit((name + " (Kopie)") if copy and name else (name or ""))
    e_name.setObjectName("mat_name")
    c_cat = QComboBox()
    c_cat.setEditable(True)
    cats = [c for c, _ in CATS if c not in (CAT_NONE, CAT_FILE)]
    cats += sorted({r["cat"] for r in allm.values()} - set(cats) - {CAT_NONE, CAT_FILE})
    c_cat.addItems(cats)
    c_cat.setCurrentText(rec["cat"] if rec["cat"] not in (CAT_NONE, CAT_FILE) else CAT_OWN)
    edits = {}
    f.addRow("Name", e_name)
    f.addRow("Kategorie", c_cat)
    for key, label in (("rho", "Dichte [g/cm³]"), ("E", "E-Modul [N/mm²]"), ("fy", "Streckgrenze Re / Rp0,2 [N/mm²]"),
                       ("rm", "Zugfestigkeit Rm [N/mm²]")):
        edits[key] = QLineEdit(str(rec.get(key, 0)).replace(".", ","))
        edits[key].setObjectName("mat_" + key)
        f.addRow(label, edits[key])
    e_norm = QLineEdit(rec.get("norm", ""))
    e_note = QLineEdit(rec.get("note", ""))
    f.addRow("Norm / Werkstoffnummer", e_norm)
    f.addRow("Bemerkung", e_note)
    hint = QLabel("Ohne Streckgrenze (spröde Werkstoffe, Holz, Gummi): den Festigkeitswert eintragen, mit dem gerechnet werden soll.\n"
                  "E-Modul und Streckgrenze 0: der Werkstoff zählt nur für die Masse.")
    hint.setWordWrap(True)
    f.addRow(hint)
    bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    f.addRow(bb)
    res = [None]

    def ok():
        try:
            new = e_name.text().strip()
            library.set(new, {"cat": c_cat.currentText(), "rho": edits["rho"].text(), "E": edits["E"].text(), "fy": edits["fy"].text(),
                              "rm": edits["rm"].text(), "norm": e_norm.text(), "note": e_note.text()},
                        old=None if copy else name)
            res[0] = new
            d.accept()
        except ValueError as e:
            QMessageBox.warning(d, "Werkstoff", str(e))
    bb.accepted.connect(ok)
    bb.rejected.connect(d.reject)
    d.resize(560, 0)
    d._ok = ok
    d._fields = (e_name, c_cat, edits, e_norm, e_note)
    if getattr(parent, "_test_edit", None):
        parent._test_edit(d)
    else:
        d.exec()
    return res[0]


def MaterialDialog(parent, table, current=None, on_change=None, can_apply=True):
    """the library window. table = pacad_model.MATERIALS (refilled after every change).
    Returns the dialog; dialog.chosen = material to use for the part (or None)."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QColor, QBrush, QFont, QPixmap, QIcon
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, QTreeWidget, QTreeWidgetItem, QPushButton,
                                   QLabel, QFileDialog, QMessageBox, QHeaderView, QAbstractItemView)
    library = lib()
    d = QDialog(parent)
    d.setWindowTitle("Werkstoff-Bibliothek - PA CAD")
    d.setWindowFlag(Qt.WindowMaximizeButtonHint, True)
    d.resize(1180, 720)
    d.chosen = None
    v = QVBoxLayout(d)
    top = QHBoxLayout()
    d.search = QLineEdit()
    d.search.setPlaceholderText("Suchen: Name, Nummer (1.4404), Norm, Kategorie ...")
    d.search.setClearButtonEnabled(True)
    top.addWidget(d.search, 1)
    d.info = QLabel()
    top.addWidget(d.info)
    v.addLayout(top)
    d.tree = QTreeWidget()
    d.tree.setColumnCount(7)
    d.tree.setHeaderLabels(["Werkstoff", "Dichte g/cm³", "E-Modul N/mm²", "Re / Rp0,2 N/mm²", "Rm N/mm²", "Norm / Nummer", "Bemerkung"])
    d.tree.setSelectionMode(QAbstractItemView.ExtendedSelection)
    d.tree.setAlternatingRowColors(True)
    d.tree.setRootIsDecorated(True)
    hd = d.tree.header()
    hd.setSectionResizeMode(0, QHeaderView.Interactive)
    d.tree.setColumnWidth(0, 330)
    for i, w in ((1, 95), (2, 110), (3, 125), (4, 85), (5, 230)):
        d.tree.setColumnWidth(i, w)
    hd.setStretchLastSection(True)
    v.addWidget(d.tree, 1)
    d.status = QLabel()
    d.status.setWordWrap(True)
    v.addWidget(d.status)
    row = QHBoxLayout()
    d.btn = {}

    def button(key, text, tip, fn):
        b = QPushButton(text)
        b.setToolTip(tip)
        b.clicked.connect(fn)
        row.addWidget(b)
        d.btn[key] = b
        return b

    def swatch(col):
        pm = QPixmap(12, 12)
        pm.fill(QColor(col))
        return QIcon(pm)

    def names():
        return [it.text(0) for it in d.tree.selectedItems() if it.parent() is not None]

    def refresh(select=None):
        apply(table)
        open_cats = {d.tree.topLevelItem(i).text(0).split("  (")[0] for i in range(d.tree.topLevelItemCount())
                     if d.tree.topLevelItem(i).isExpanded()}
        first = d.tree.topLevelItemCount() == 0
        words = d.search.text().lower().split()
        d.tree.clear()
        groups, shown = {}, 0
        bold = QFont(d.tree.font())
        bold.setBold(True)
        for n, r in table.items():
            if n == NO_MATERIAL:
                continue
            hay = " ".join((n, r.get("cat", ""), r.get("norm", ""), r.get("note", ""))).lower()
            if any(w not in hay for w in words):
                continue
            g = groups.get(r["cat"])
            if g is None:
                g = groups[r["cat"]] = QTreeWidgetItem(d.tree, [r["cat"]])
                g.setFont(0, bold)
                g.setIcon(0, swatch(CAT_COLOR.get(r["cat"], "#0a84ff")))
                g.setFlags(Qt.ItemIsEnabled)
            st = library.state(n) if r.get("src") != "file" else "file"
            it = QTreeWidgetItem(g, [n, ("%.2f" % r["rho"] if r["rho"] >= 0.1 else "%.3f" % r["rho"]).replace(".", ","), fmt(r["E"]), fmt(r["fy"]), fmt(r.get("rm", 0)), r.get("norm", ""),
                                     r.get("note", "") + {"own": "  [eigener]", "changed": "  [geändert]", "file": "  [aus Datei]"}.get(st, "")])
            for c in (1, 2, 3, 4):
                it.setTextAlignment(c, Qt.AlignRight | Qt.AlignVCenter)
            if st != "lib":
                it.setForeground(0, QBrush(QColor("#0a84ff" if st != "file" else "#ff9f0a")))
            if n == current:
                it.setFont(0, bold)
            shown += 1
            if n == (select or current):
                d.tree.setCurrentItem(it)
        for c, g in groups.items():
            g.setText(0, "%s  (%d)" % (c, g.childCount()))
            g.setExpanded(bool(words) or c in open_cats or (first and any(g.child(i).text(0) == current for i in range(g.childCount()))))
        own = sum(1 for n in table if library.state(n) == "own")
        chg = sum(1 for n in table if library.state(n) == "changed")
        d.info.setText("Bibliothek %s vom %s  ·  %d Werkstoffe  ·  %d eigene, %d geändert" % (LIB_VERSION, LIB_DATE, len(table) - 1, own, chg))
        d.status.setText("%d angezeigt. Alle Werte sind Richtwerte bei Raumtemperatur - für Nachweise gilt das Werkszeugnis bzw. Datenblatt."
                         % shown + ("  %d ausgeblendete Bibliothekswerkstoffe: Zurücksetzen holt sie wieder." % len(library.hidden)
                                    if library.hidden else ""))
        if d.tree.currentItem() is not None:
            d.tree.scrollToItem(d.tree.currentItem())
        sel_changed()
        if on_change:
            on_change()

    def sel_changed():
        ns = names()
        one = len(ns) == 1
        if "use" in d.btn:
            d.btn["use"].setEnabled(one)
        d.btn["edit"].setEnabled(one and table.get(ns[0], {}).get("src") != "file")
        d.btn["copy"].setEnabled(one)
        d.btn["del"].setEnabled(bool(ns))

    def use():
        ns = names()
        if len(ns) == 1:
            d.chosen = ns[0]
            d.accept()

    def new():
        n = edit_dialog(d, library)
        if n:
            refresh(n)

    def edit():
        ns = names()
        if len(ns) == 1:
            n = edit_dialog(d, library, ns[0])
            if n:
                refresh(n)

    def copy():
        ns = names()
        if len(ns) == 1:
            n = edit_dialog(d, library, ns[0], copy=True)
            if n:
                refresh(n)

    def delete():
        ns = names()
        if not ns:
            return
        own = [n for n in ns if library.state(n) == "own"]
        chg = [n for n in ns if library.state(n) == "changed"]
        libn = [n for n in ns if library.state(n) == "lib"]
        txt = []
        if own:
            txt.append("%d eigene Werkstoffe löschen" % len(own))
        if chg:
            txt.append("%d geänderte Bibliothekswerkstoffe auf den Bibliothekswert zurücksetzen" % len(chg))
        if libn:
            txt.append("%d Bibliothekswerkstoffe aus den Listen ausblenden" % len(libn))
        if QMessageBox.question(d, "Werkstoffe", ";\n".join(txt) + "?\n\nBauteile, die einen dieser Werkstoffe schon verwenden, "
                                "behalten ihre Werte.") != QMessageBox.Yes:
            return
        for n in ns:
            library.remove(n)
        refresh()

    def reset():
        if QMessageBox.question(d, "Zurücksetzen", "Alle geänderten Bibliothekswerkstoffe auf die Bibliothekswerte zurücksetzen und "
                                "ausgeblendete wieder anzeigen?\n\nEigene Werkstoffe bleiben erhalten.") == QMessageBox.Yes:
            library.reset()
            refresh()

    def imp(path=None):
        if not path:
            path, _ = QFileDialog.getOpenFileName(d, "Werkstoffe importieren", os.path.join(os.path.expanduser("~"), "Downloads"),
                                                  "Werkstoff-Dateien (*.pcmat *.csv *.xlsx *.json);;Alle Dateien (*)")
        if not path:
            return
        try:
            title, ver, items, errs = library.read_file(path)
        except Exception as e:
            QMessageBox.warning(d, "Import", "Die Datei ließ sich nicht lesen:\n%s" % e)
            return
        allm = library.all()
        n_new = sum(1 for n, r in items if n not in allm)
        n_diff = sum(1 for n, r in items if n in allm and any(allm[n].get(k) != r.get(k) for k in ("cat", "rho", "E", "fy", "rm", "norm", "note")))
        over = True
        if n_diff:
            box = QMessageBox(d)
            box.setWindowTitle("Werkstoffe importieren")
            box.setText("%s%s: %d Werkstoffe, davon %d neu.\n\n%d gibt es schon mit anderen Werten." %
                        (title, (" (Version %s)" % ver) if ver else "", len(items), n_new, n_diff))
            b1 = box.addButton("Aktualisieren", QMessageBox.AcceptRole)
            b2 = box.addButton("Vorhandene behalten", QMessageBox.NoRole)
            box.addButton("Abbrechen", QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() not in (b1, b2):
                return
            over = box.clickedButton() is b1
        new, upd, same, kept = library.merge(items, over, title, ver)
        refresh()
        QMessageBox.information(d, "Import", "%d neu, %d aktualisiert, %d unverändert, %d behalten.%s" %
                                (new, upd, same, kept, ("\n\nNicht übernommen:\n" + "\n".join(errs[:8])) if errs else ""))

    def exp(path=None):
        ns = names()
        box_names = None
        if ns and len(ns) > 1 and not path:
            if QMessageBox.question(d, "Exportieren", "Nur die %d markierten Werkstoffe exportieren?\n(Nein = alle)" % len(ns)) == QMessageBox.Yes:
                box_names = ns
        elif path and ns:
            box_names = ns
        if not path:
            path, flt = QFileDialog.getSaveFileName(d, "Werkstoffe exportieren", os.path.join(os.path.expanduser("~"), "Documents", "PA_CAD_Werkstoffe" + EXT),
                                                    "PA-CAD-Werkstoffe (*.pcmat);;Excel (*.xlsx);;CSV (*.csv)")
            if path and not os.path.splitext(path)[1]:
                path += ".xlsx" if "xlsx" in flt else ".csv" if "csv" in flt else EXT
        if not path:
            return
        try:
            n = library.export(path, box_names)
            QMessageBox.information(d, "Export", "%d Werkstoffe gespeichert:\n%s" % (n, path))
        except Exception as e:
            QMessageBox.warning(d, "Export", "Speichern fehlgeschlagen:\n%s" % e)

    if can_apply:
        b = button("use", "Für Bauteil übernehmen", "Den markierten Werkstoff dem geöffneten Bauteil geben (auch Doppelklick)", use)
        b.setDefault(True)
    button("new", "Neu ...", "Eigenen Werkstoff anlegen", new)
    button("edit", "Bearbeiten ...", "Werte des markierten Werkstoffs ändern (Bibliothekswerkstoffe werden als geändert gemerkt)", edit)
    button("copy", "Kopieren ...", "Markierten Werkstoff als Vorlage für einen eigenen nehmen", copy)
    button("del", "Löschen", "Eigene löschen, geänderte zurücksetzen, Bibliothekswerkstoffe ausblenden", delete)
    button("reset", "Zurücksetzen", "Alle Änderungen an Bibliothekswerkstoffen zurücknehmen, ausgeblendete wieder zeigen", reset)
    row.addStretch(1)
    button("imp", "Importieren ...", "Werkstoffe aus *.pcmat, Excel (*.xlsx) oder *.csv übernehmen bzw. aktualisieren", lambda: imp())
    button("exp", "Exportieren ...", "Bibliothek oder die markierten Werkstoffe als *.pcmat, Excel oder CSV speichern", lambda: exp())
    button("close", "Schließen", "", d.reject)
    v.addLayout(row)
    d.search.textChanged.connect(lambda *_: refresh())
    d.tree.itemSelectionChanged.connect(sel_changed)
    d.tree.itemDoubleClicked.connect(lambda it, c: (use() if can_apply else edit()) if it.parent() is not None else None)
    d.refresh, d.do_import, d.do_export, d.names = refresh, imp, exp, names
    refresh()
    return d
