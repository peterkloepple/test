; ============================================================================
; PA SchemaCAD - Setup
; Version : 2.1.0 (Setup 2.1.0)
; Autor   : T. Pfeiffer
; Baut PA_SchemaCAD_Setup_v2.1.0.exe: das Windows-Programm PA_SchemaCAD.exe (alles eingebaut:
; Qt, VTK, OpenCascade, DWG-Konverter, Schaltplan-Teil - kein Python, keine andere Software noetig),
; Beispiele, Handbuch, Verknuepfungen, Dateizuordnung, Deinstallation.
; Die EXE (Ordner dist\PA_SchemaCAD) baut build_exe.py mit PyInstaller auf einem Windows-Rechner.
; Alle Ordner sind waehlbar. Laeuft ohne Administratorrechte.
; Bauen: makensis PA_SchemaCAD_Setup_exe.nsi
; 2.0.2: Code-Signatur. Mit /DSIGNINC=<datei.nsh> signieren !finalize und !uninstfinalize Setup und Deinstaller
;        (PA_Signieren erzeugt die Datei). Der Produkt-Key steht VOR der Signatur (siehe KeyFromSetup).
;        Setup.exe /S /AUSPACKEN=<ordner> legt nur die Dateien ab (Programm + payload\app), fuer den
;        Neubau des Setups mit signierter PA_SchemaCAD.exe auf dem eigenen PC - sonst wird nichts veraendert.
; ============================================================================
Unicode true
SetCompressor /SOLID lzma
SetCompressorDictSize 64
ManifestDPIAware true
RequestExecutionLevel user

!define APP      "PA SchemaCAD"
!define VER      "2.1.0"
!define SETUPVER "2.1.0"
!define AUTHOR   "T. Pfeiffer"
!define UNKEY    "Software\Microsoft\Windows\CurrentVersion\Uninstall\PA SchemaCAD"
!define SKEY     "Software\PA SchemaCAD Setup"
!define PAY      "payload"
!ifndef DIST
  !define DIST     "dist\PA_SchemaCAD"
!endif

!ifdef SIGNINC
  !include "${SIGNINC}"
!endif

Name "${APP} ${VER}"
Caption "${APP} ${VER} - Setup"
BrandingText "${APP} ${VER}  -  (c) 2026 ${AUTHOR} - lizenzpflichtige Software"
OutFile "out\PA_SchemaCAD_Setup_v${VER}.exe"
InstallDir "$LOCALAPPDATA\Programs\PA SchemaCAD"
InstallDirRegKey HKCU "${SKEY}" "Programm"
ShowInstDetails show
ShowUninstDetails show

VIProductVersion "2.1.0.0"
VIAddVersionKey /LANG=1031 "ProductName" "${APP}"
VIAddVersionKey /LANG=1031 "ProductVersion" "${VER}"
VIAddVersionKey /LANG=1031 "FileVersion" "${VER}"
VIAddVersionKey /LANG=1031 "FileDescription" "${APP} Setup"
VIAddVersionKey /LANG=1031 "LegalCopyright" "(c) 2026 ${AUTHOR}. Alle Rechte vorbehalten."
VIAddVersionKey /LANG=1031 "CompanyName" "${AUTHOR}"

!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
!include "FileFunc.nsh"
!include "Sections.nsh"
!include "WinMessages.nsh"

Var DATEN
Var PROJ
Var SMFOLDER
Var hDaten
Var hProj
Var AUSPACK
Var PAYOUT

; ---------------------------------------------------------------- Aussehen
!define MUI_ICON "res\PA_SchemaCAD.ico"
!define MUI_UNICON "res\PA_SchemaCAD.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "res\welcome.bmp"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "res\welcome.bmp"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_RIGHT
!define MUI_HEADERIMAGE_BITMAP "res\header.bmp"
!define MUI_HEADERIMAGE_UNBITMAP "res\header.bmp"
!define MUI_ABORTWARNING
!define MUI_COMPONENTSPAGE_SMALLDESC

; ---------------------------------------------------------------- Seiten
!define MUI_WELCOMEPAGE_TITLE "Willkommen bei ${APP} ${VER}"
!define MUI_WELCOMEPAGE_TEXT "Dieses Setup richtet ${APP} auf diesem PC ein.$\r$\n$\r$\nEin Programm für Konstruktion und Schaltplan (PA CAD und PA Schematic in einem). Ein eigenständiges Windows-Programm: Es braucht keine weitere Software - kein Python, kein Zusatzprogramm für DWG, nichts muss vorher installiert sein.$\r$\n$\r$\nAuf den nächsten Seiten wählst du, was installiert wird und in welche Ordner Programm, Daten und Projekte kommen.$\r$\n$\r$\nAdministratorrechte werden nicht gebraucht.$\r$\n$\r$\nVorhandene Projekte, Bauteile und Einstellungen bleiben erhalten."
!insertmacro MUI_PAGE_WELCOME
!define MUI_LICENSEPAGE_CHECKBOX
!define MUI_LICENSEPAGE_CHECKBOX_TEXT "Ich habe eine Lizenz von T. Pfeiffer und erkenne den Lizenzvertrag an."
!define MUI_LICENSEPAGE_TEXT_TOP "PA SchemaCAD ist lizenzpflichtige Software von T. Pfeiffer. Nutzung ohne Lizenz ist strafbar (§§ 106 ff. UrhG)."
!insertmacro MUI_PAGE_LICENSE "res\LIZENZ.txt"
!insertmacro MUI_PAGE_COMPONENTS
!define MUI_DIRECTORYPAGE_TEXT_TOP "In diesen Ordner kommt das Programm selbst (PA_SchemaCAD.exe mit allem, was es braucht, und das Handbuch).$\r$\n$\r$\nDer Ordner muss ohne Administratorrechte beschreibbar sein - der vorgeschlagene Ordner ist es immer."
!define MUI_DIRECTORYPAGE_TEXT_DESTINATION "Programmordner"
!define MUI_PAGE_CUSTOMFUNCTION_LEAVE DirLeave
!insertmacro MUI_PAGE_DIRECTORY
Page custom OrdnerShow OrdnerLeave
!define MUI_STARTMENUPAGE_DEFAULTFOLDER "PA SchemaCAD"
!define MUI_STARTMENUPAGE_REGISTRY_ROOT "HKCU"
!define MUI_STARTMENUPAGE_REGISTRY_KEY "${SKEY}"
!define MUI_STARTMENUPAGE_REGISTRY_VALUENAME "Startmenue"
!insertmacro MUI_PAGE_STARTMENU SM $SMFOLDER
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_TITLE "${APP} ist installiert"
!define MUI_FINISHPAGE_TEXT "${APP} ${VER} ist eingerichtet.$\r$\n$\r$\nNeue Versionen kommen weiter als Update-Datei (*.pscupdate): einfach doppelklicken oder im Programm über Info und Update einspielen."
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "${APP} jetzt starten"
!define MUI_FINISHPAGE_RUN_FUNCTION StartApp
!define MUI_FINISHPAGE_SHOWREADME "$INSTDIR\PA_SchemaCAD_Handbuch.pdf"
!define MUI_FINISHPAGE_SHOWREADME_TEXT "Handbuch öffnen"
!define MUI_FINISHPAGE_SHOWREADME_NOTCHECKED
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

!insertmacro MUI_LANGUAGE "German"

; ---------------------------------------------------------------- Hilfen
; Backslash fuer JSON verdoppeln: Push "C:\a\b" / Call JsonPath / Pop $0
Function JsonPath
  Exch $0
  Push $1
  Push $2
  Push $3
  StrCpy $1 ""
  StrCpy $2 0
  loop:
    StrCpy $3 $0 1 $2
    StrCmp $3 "" done
    StrCmp $3 "\" 0 +3
      StrCpy $1 "$1\\"
      Goto next
    StrCmp $3 '"' 0 +3
      StrCpy $1 '$1\"'
      Goto next
    StrCpy $1 "$1$3"
    next:
    IntOp $2 $2 + 1
    Goto loop
  done:
  StrCpy $0 $1
  Pop $3
  Pop $2
  Pop $1
  Exch $0
FunctionEnd

; Ordner anlegen und Schreibrecht pruefen: Push "C:\..." / Call CanWrite / Pop $0 (1 = ok)
Function CanWrite
  Exch $0
  Push $1
  ClearErrors
  CreateDirectory "$0"
  FileOpen $1 "$0\~pa_schreibtest.tmp" w
  ${If} ${Errors}
    StrCpy $0 0
  ${Else}
    FileClose $1
    Delete "$0\~pa_schreibtest.tmp"
    StrCpy $0 1
  ${EndIf}
  Pop $1
  Exch $0
FunctionEnd

; ---------------------------------------------------------------- Start
Function .onInit
  StrCpy $PAYOUT ""
  ${GetParameters} $R0
  ClearErrors
  ${GetOptions} $R0 "/AUSPACKEN=" $R1
  ${IfNot} ${Errors}
  ${AndIf} $R1 != ""
    StrCpy $AUSPACK $R1
    SetSilent silent
    StrCpy $INSTDIR "$AUSPACK\Programm"
    StrCpy $PAYOUT "$AUSPACK\payload\app"
    StrCpy $PROJ "$AUSPACK\payload\app"
    StrCpy $DATEN "$AUSPACK\daten"
    Return
  ${EndIf}
  ; Vorschlaege: letzte Wahl des Setups, sonst Standard (wie bisher Dokumente\PA SchemaCAD)
  ReadRegStr $DATEN HKCU "${SKEY}" "Daten"
  ${If} $DATEN == ""
    StrCpy $DATEN "$DOCUMENTS\PA SchemaCAD"
  ${EndIf}
  ReadRegStr $PROJ HKCU "${SKEY}" "Projekte"
  ${If} $PROJ == ""
    StrCpy $PROJ "$DOCUMENTS\PA SchemaCAD\Projekte"
  ${EndIf}
FunctionEnd

Function DirLeave
  Push $INSTDIR
  Call CanWrite
  Pop $0
  ${If} $0 != 1
    MessageBox MB_ICONEXCLAMATION "In $INSTDIR darf ohne Administratorrechte nicht geschrieben werden.$\r$\n$\r$\nBitte einen Ordner unter deinem Benutzer wählen, z. B.$\r$\n$LOCALAPPDATA\Programs\PA SchemaCAD"
    Abort
  ${EndIf}
FunctionEnd

; ---------------------------------------------------------------- Seite Ordner
!macro OrdnerZeile Y LABEL HINT VAR HWND FUNC
  !define /math _Y1 ${Y} + 11
  !define /math _Y2 ${Y} + 10
  !define /math _Y3 ${Y} + 26
  ${NSD_CreateLabel} 0 ${Y}u 100% 10u "${LABEL}"
  Pop $0
  ${NSD_CreateText} 0 ${_Y1}u 78% 13u "${VAR}"
  Pop ${HWND}
  ${NSD_CreateBrowseButton} 80% ${_Y2}u 20% 15u "Durchsuchen ..."
  Pop $0
  ${NSD_OnClick} $0 ${FUNC}
  ${NSD_CreateLabel} 0 ${_Y3}u 100% 10u "${HINT}"
  Pop $0
  SetCtlColors $0 0x6E6E73 transparent
  !undef _Y1
  !undef _Y2
  !undef _Y3
!macroend

Function OrdnerShow
  !insertmacro MUI_HEADER_TEXT "Ordner wählen" "Wo Daten und Projekte liegen"
  nsDialogs::Create 1018
  Pop $0
  ${If} $0 == error
    Abort
  ${EndIf}
  !insertmacro OrdnerZeile 0  "Datenordner (Updates, Protokolle):" "Hier legt der Starter neue Versionen aus Update-Dateien ab (Unterordner Programm)." $DATEN $hDaten BrowseDaten
  !insertmacro OrdnerZeile 46 "Projektordner (Projekte wie in Inventor, Beispiele):" "Hier entstehen neue Projekte und das Projekt Standard; die Beispiele kommen nach Beispiel." $PROJ $hProj BrowseProj
  nsDialogs::Show
FunctionEnd

!macro Browse NAME HWND TITLE
Function ${NAME}
  ${NSD_GetText} ${HWND} $0
  nsDialogs::SelectFolderDialog "${TITLE}" $0
  Pop $0
  ${If} $0 != error
    ${NSD_SetText} ${HWND} $0
  ${EndIf}
FunctionEnd
!macroend
!insertmacro Browse BrowseDaten $hDaten "Datenordner wählen"
!insertmacro Browse BrowseProj $hProj "Projektordner wählen"

Function OrdnerLeave
  ${NSD_GetText} $hDaten $DATEN
  ${NSD_GetText} $hProj $PROJ
  ${If} $DATEN == ""
  ${OrIf} $PROJ == ""
    MessageBox MB_ICONEXCLAMATION "Bitte beide Ordner angeben."
    Abort
  ${EndIf}
  ${ForEach} $1 1 2 + 1
    ${If} $1 == 1
      StrCpy $2 $DATEN
    ${Else}
      StrCpy $2 $PROJ
    ${EndIf}
    Push $2
    Call CanWrite
    Pop $0
    ${If} $0 != 1
      MessageBox MB_ICONEXCLAMATION "In $2 kann nicht geschrieben werden.$\r$\nBitte einen anderen Ordner wählen."
      Abort
    ${EndIf}
  ${Next}
FunctionEnd

; ---------------------------------------------------------------- Teile
Section "Programm ${APP} ${VER}" SEC_PROG
  SectionIn RO
  SetOutPath "$INSTDIR"
  SetOverwrite on
  ; Reste der Python-Fassung 1.x entfernen (Programmdateien, mitgeliefertes Python, BAT-Dateien)
  RMDir /r "$INSTDIR\_internal"
  Delete "$INSTDIR\PA_SchemaCAD.exe"
  Delete "$INSTDIR\pacad_key.py"
  Delete "$INSTDIR\LIZENZ.txt"
  Delete "$INSTDIR\Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf"
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\pylib"
  RMDir /r "$INSTDIR\schematic"
  RMDir /r "$INSTDIR\ivl"
  RMDir /r "$INSTDIR\stempel"
  RMDir /r "$INSTDIR\dwg"
  RMDir /r "$INSTDIR\__pycache__"
  Delete "$INSTDIR\PA_SchemaCAD_v*.py"
  Delete "$INSTDIR\pacad_*.py"
  Delete "$INSTDIR\schemacad_*.py"
  Delete "$INSTDIR\PA_SchemaCAD_Start.py"
  Delete "$INSTDIR\PA_SchemaCAD_Diagnose.bat"
  Delete "$INSTDIR\PA_SchemaCAD_starten.bat"
  Delete "$INSTDIR\PA_SchemaCAD_EXE_bauen.bat"
  IfFileExists "$INSTDIR\pacad_key.py" 0 +2
    Rename "$INSTDIR\pacad_key.py" "$INSTDIR\pacad_key.alt"    ; Schluessel der alten Fassung behalten (unten zurueck)
  ; das Programm
  RMDir /r "$INSTDIR\_internal"
  File "${DIST}\PA_SchemaCAD.exe"
  SetOutPath "$INSTDIR\_internal"
  File /r "${DIST}\_internal\*.*"
  SetOutPath "$INSTDIR"
  IfFileExists "$INSTDIR\pacad_key.alt" 0 +2
    Rename "$INSTDIR\pacad_key.alt" "$INSTDIR\pacad_key.py"
  ${If} $AUSPACK != ""
    SetOutPath "$PAYOUT"                            ; 2.0.2: nur auspacken - Zusatzdateien getrennt ablegen
  ${EndIf}
  File "${PAY}\app\PA_SchemaCAD.ico"
  File "${PAY}\app\LIZENZ.txt"
  File "${PAY}\app\Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf"
  ${If} $AUSPACK != ""
    Return                                          ; keine Ordner, kein Schluessel, keine Registry
  ${EndIf}
  CreateDirectory "$DATEN\Programm"
  CreateDirectory "$PROJ"

  ; gewaehlte Ordner fuer Starter und Programm
  Push $DATEN
  Call JsonPath
  Pop $1
  Push $PROJ
  Call JsonPath
  Pop $2
  FileOpen $0 "$INSTDIR\installation.json" w
  FileWrite $0 '{"setup": "${VER}", "daten": "$1", "projekte": "$2"}$\r$\n'
  FileClose $0
  Call KeyFromSetup                                 ; product key carried at the end of this setup
  WriteRegStr HKCU "${SKEY}" "Programm" "$INSTDIR"
  WriteRegStr HKCU "${SKEY}" "Daten" "$DATEN"
  WriteRegStr HKCU "${SKEY}" "Projekte" "$PROJ"
  WriteRegStr HKCU "${SKEY}" "Version" "${VER}"

  WriteUninstaller "$INSTDIR\Deinstallieren.exe"
SectionEnd

Section "Beispiele" SEC_BSP
  SetOutPath "$PROJ\Beispiel"
  SetOverwrite ifnewer
  File /r "${PAY}\app\Beispiel\*.*"
  SetOverwrite on
SectionEnd

Section "Handbuch (PDF)" SEC_HB
  SetOutPath "$INSTDIR"
  ${If} $AUSPACK != ""
    SetOutPath "$PAYOUT"
  ${EndIf}
  File "${PAY}\app\PA_SchemaCAD_Handbuch.pdf"
SectionEnd

;  v7.6.0: Entwicklung\Produktkey_eintragen appends pacad_key.py with the product key to the setup:
;  <pacad_key.py> <10 digits: 1000000000 + length> "PFAKEY01".  NSIS ignores data behind its own block.
;  2.0.2: a signed setup has the Authenticode signature (certificate table) BEHIND the key block. The end of
;  the key block is then the file offset of the certificate table (PE header, data directory 4); the
;  tool pads the key so that this end is 8-byte aligned (signtool adds no fill bytes), up to 7 zero bytes
;  are skipped anyway. Written into the installation and an already installed update of the same version.
Function KeyFromSetup
  ClearErrors
  FileOpen $3 "$EXEPATH" r
  IfErrors kfs_done
  FileSeek $3 0 END $9                              ; $9 = end of the data (file size)
  FileSeek $3 60 SET
  Call ReadU32
  Pop $0                                            ; e_lfanew
  IntOp $0 $0 + 152                                 ; PE32: certificate table entry of the data directory
  FileSeek $3 $0 SET
  Call ReadU32
  Pop $1                                            ; file offset of the signature (0 = not signed)
  IntCmp $1 0 kfs_end_ok kfs_end_ok
    IntCmp $1 $9 0 0 kfs_end_ok
    StrCpy $9 $1
  kfs_end_ok:
  StrCpy $2 0
  kfs_find:
    IntOp $6 $9 - 8
    FileSeek $3 $6 SET
    FileRead $3 $4 8
    StrCmp $4 "PFAKEY01" kfs_found
    IntOp $9 $9 - 1                                 ; fill bytes in front of the signature
    IntOp $2 $2 + 1
    IntCmp $2 8 kfs_close kfs_find kfs_close
  kfs_found:
  IntOp $6 $9 - 18
  FileSeek $3 $6 SET
  FileRead $3 $5 10
  IntOp $5 $5 - 1000000000
  IntCmp $5 0 kfs_close kfs_close
  IntCmp $5 65536 kfs_ok kfs_ok kfs_close
  kfs_ok:
  IntOp $6 $9 - 18
  IntOp $6 $6 - $5
  FileSeek $3 $6 SET
  FileOpen $7 "$INSTDIR\pacad_key.py" w
  kfs_loop:
    FileReadByte $3 $8
    FileWriteByte $7 $8
    IntOp $5 $5 - 1
    IntCmp $5 0 kfs_end kfs_end kfs_loop
  kfs_end:
  FileClose $7
  DetailPrint "Produkt-Key aus dem Setup eingetragen."
  IfFileExists "$DATEN\Programm\v${VER}\pacad_key.py" 0 kfs_close
    CopyFiles /SILENT "$INSTDIR\pacad_key.py" "$DATEN\Programm\v${VER}"
  kfs_close:
  FileClose $3
  kfs_done:
FunctionEnd

; 4 bytes little endian from file handle $3 -> value on the stack (Call ReadU32 / Pop $x)
Function ReadU32
  Push $R5
  Push $R6
  FileReadByte $3 $R5
  FileReadByte $3 $R6
  IntOp $R6 $R6 << 8
  IntOp $R5 $R5 | $R6
  FileReadByte $3 $R6
  IntOp $R6 $R6 << 16
  IntOp $R5 $R5 | $R6
  FileReadByte $3 $R6
  IntOp $R6 $R6 << 24
  IntOp $R5 $R5 | $R6
  Pop $R6
  Exch $R5
FunctionEnd

Function StartApp
  Exec '"$INSTDIR\PA_SchemaCAD.exe"'
FunctionEnd

SectionGroup "Verknüpfungen" SEC_LNK
  Section "Symbol auf dem Desktop" SEC_DESK
    StrCmp $AUSPACK "" 0 desk_end
    SetOutPath "$INSTDIR"
    CreateShortcut "$DESKTOP\PA SchemaCAD.lnk" "$INSTDIR\PA_SchemaCAD.exe" "" "$INSTDIR\PA_SchemaCAD.exe" 0 SW_SHOWNORMAL "" "PA SchemaCAD ${VER}"
    desk_end:
  SectionEnd
  Section "Dateien .pacad, .pacadasm, .pacadprj und .pscupdate mit PA SchemaCAD öffnen" SEC_ASSOC
    ${If} $AUSPACK != ""
      Return
    ${EndIf}
    StrCpy $3 '"$INSTDIR\PA_SchemaCAD.exe" "%1"'
    !macro Zuordnung EXT CLS TXT
      WriteRegStr HKCU "Software\Classes\${EXT}" "" "${CLS}"
      WriteRegStr HKCU "Software\Classes\${CLS}" "" "${TXT}"
      WriteRegStr HKCU "Software\Classes\${CLS}\DefaultIcon" "" "$INSTDIR\PA_SchemaCAD.exe,0"
      WriteRegStr HKCU "Software\Classes\${CLS}\shell\open\command" "" '$3'
    !macroend
    !insertmacro Zuordnung ".pacad" "PASCHEMACAD.Bauteil" "PA SchemaCAD Bauteil"
    !insertmacro Zuordnung ".pacadasm" "PASCHEMACAD.Baugruppe" "PA SchemaCAD Baugruppe"
    !insertmacro Zuordnung ".pacadprj" "PASCHEMACAD.Projekt" "PA SchemaCAD Projekt"
    !insertmacro Zuordnung ".pacadzng" "PASCHEMACAD.Zeichnung" "PA SchemaCAD Zeichnung"
    !insertmacro Zuordnung ".pscupdate" "PASCHEMACAD.Update" "PA SchemaCAD Update"
    WriteRegStr HKCU "${SKEY}" "Zuordnung" "1"
    System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
  SectionEnd
SectionGroupEnd

; immer zuletzt: Startmenue und Eintrag in Apps und Features
Section "-Abschluss"
  ${If} $AUSPACK != ""
    DetailPrint "Ausgepackt nach $AUSPACK"
    Return
  ${EndIf}
  !insertmacro MUI_STARTMENU_WRITE_BEGIN SM
    CreateDirectory "$SMPROGRAMS\$SMFOLDER"
    SetOutPath "$INSTDIR"
    Delete "$SMPROGRAMS\$SMFOLDER\PA SchemaCAD (mit Meldungsfenster).lnk"
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\PA SchemaCAD.lnk" "$INSTDIR\PA_SchemaCAD.exe" "" "$INSTDIR\PA_SchemaCAD.exe" 0 SW_SHOWNORMAL "" "PA SchemaCAD ${VER}"
    ${If} ${FileExists} "$INSTDIR\PA_SchemaCAD_Handbuch.pdf"
      CreateShortcut "$SMPROGRAMS\$SMFOLDER\Handbuch.lnk" "$INSTDIR\PA_SchemaCAD_Handbuch.pdf"
    ${EndIf}
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\Projektordner.lnk" "$PROJ"
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\Datenordner.lnk" "$DATEN"
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\PA SchemaCAD deinstallieren.lnk" "$INSTDIR\Deinstallieren.exe"
  !insertmacro MUI_STARTMENU_WRITE_END

  WriteRegStr HKCU "${UNKEY}" "DisplayName" "${APP}"
  WriteRegStr HKCU "${UNKEY}" "DisplayVersion" "${VER}"
  WriteRegStr HKCU "${UNKEY}" "Publisher" "${AUTHOR}"
  WriteRegStr HKCU "${UNKEY}" "DisplayIcon" "$INSTDIR\PA_SchemaCAD.exe,0"
  WriteRegStr HKCU "${UNKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNKEY}" "UninstallString" '"$INSTDIR\Deinstallieren.exe"'
  WriteRegStr HKCU "${UNKEY}" "QuietUninstallString" '"$INSTDIR\Deinstallieren.exe" /S'
  WriteRegDWORD HKCU "${UNKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNKEY}" "NoRepair" 1
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  IntFmt $0 "0x%08X" $0
  WriteRegDWORD HKCU "${UNKEY}" "EstimatedSize" "$0"
SectionEnd

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_PROG} "PA_SchemaCAD.exe mit allem, was das Programm braucht (Konstruktion, Schaltplan, DWG, PDF, 3D). Immer dabei."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_BSP} "Beispielteile und -baugruppe im Projektordner unter Beispiel."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_HB} "Das Handbuch als PDF, auch im Programm unter Hilfe."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_LNK} "Desktop-Symbol und Dateizuordnung."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_DESK} "Symbol PA SchemaCAD auf dem Desktop."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_ASSOC} "Doppelklick auf Bauteil, Baugruppe oder Projekt öffnet es in PA SchemaCAD, auf eine Update-Datei spielt sie ein."
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; ---------------------------------------------------------------- Deinstallation
Function un.onInit
  ReadRegStr $DATEN HKCU "${SKEY}" "Daten"
  ReadRegStr $PROJ HKCU "${SKEY}" "Projekte"
FunctionEnd

Section "Uninstall"
  !insertmacro MUI_STARTMENU_GETFOLDER SM $SMFOLDER
  RMDir /r "$INSTDIR\_internal"
  Delete "$INSTDIR\PA_SchemaCAD.exe"
  Delete "$INSTDIR\pacad_key.py"
  Delete "$INSTDIR\LIZENZ.txt"
  Delete "$INSTDIR\Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf"
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\dwg"
  RMDir /r "$INSTDIR\ivl"
  RMDir /r "$INSTDIR\stempel"
  RMDir /r "$INSTDIR\pylib"
  RMDir /r "$INSTDIR\__pycache__"
  Delete "$INSTDIR\PA_SchemaCAD_v*.py"
  Delete "$INSTDIR\pacad_*.py"
  Delete "$INSTDIR\schemacad_*.py"
  Delete "$INSTDIR\PA_SchemaCAD_Start.py"
  Delete "$INSTDIR\PA_SchemaCAD.ico"
  Delete "$INSTDIR\PA_SchemaCAD_Diagnose.bat"
  Delete "$INSTDIR\PA_SchemaCAD_starten.bat"
  Delete "$INSTDIR\PA_SchemaCAD_EXE_bauen.bat"
  Delete "$INSTDIR\PA_SchemaCAD_Handbuch.pdf"
  Delete "$INSTDIR\installation.json"
  Delete "$INSTDIR\Deinstallieren.exe"
  RMDir "$INSTDIR"

  Delete "$DESKTOP\PA SchemaCAD.lnk"
  ${If} $SMFOLDER != ""
    RMDir /r "$SMPROGRAMS\$SMFOLDER"
  ${EndIf}

  !macro UnZuordnung EXT CLS
    ReadRegStr $0 HKCU "Software\Classes\${EXT}" ""
    ${If} $0 == "${CLS}"
      DeleteRegKey HKCU "Software\Classes\${EXT}"
    ${EndIf}
    DeleteRegKey HKCU "Software\Classes\${CLS}"
  !macroend
  !insertmacro UnZuordnung ".pacad" "PASCHEMACAD.Bauteil"
  !insertmacro UnZuordnung ".pacadasm" "PASCHEMACAD.Baugruppe"
  !insertmacro UnZuordnung ".pacadprj" "PASCHEMACAD.Projekt"
  !insertmacro UnZuordnung ".pacadzng" "PASCHEMACAD.Zeichnung"
  !insertmacro UnZuordnung ".pscupdate" "PASCHEMACAD.Update"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'

  ${If} $DATEN != ""
  ${AndIf} ${FileExists} "$DATEN\Programm\*.*"
    MessageBox MB_YESNO|MB_DEFBUTTON2|MB_ICONQUESTION "Auch die eingespielten Updates und Protokolle löschen?$\r$\n$DATEN\Programm$\r$\n$\r$\nProjekte, Bauteile und Zeichnungen bleiben in jedem Fall erhalten." /SD IDNO IDNO keepdata
      RMDir /r "$DATEN\Programm"
      RMDir "$DATEN"
    keepdata:
  ${EndIf}

  DeleteRegKey HKCU "${UNKEY}"
  DeleteRegKey HKCU "${SKEY}"
SectionEnd
