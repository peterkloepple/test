; ============================================================================
; PA Schematic - Setup
; Version : 4.16.4 (Setup 2.0.0)
; Autor   : T. Pfeiffer
; Baut PA_Schematic_Setup_v4.16.4.exe: das Programm als echte Windows-EXE
; (PA_Schematic.exe + Ordner _internal, KEIN Python noetig), Vorlagen, Beispiele,
; Handbuch, Verknuepfungen, Dateizuordnung, Deinstallation. Alle Ordner sind
; waehlbar. Laeuft ohne Administratorrechte.
; Setup 2.0.0: EXE statt Python + Skript; alte Python-Installation wird entfernt.
; Bauen: PA_Schematic_Setup_bauen.bat (baut zuerst die EXE nach exe\PA_Schematic)
; ============================================================================
Unicode true
SetCompressor /SOLID lzma
SetCompressorDictSize 64
ManifestDPIAware true
RequestExecutionLevel user

!define APP      "PA Schematic"
!define VER      "4.16.4"
!define SETUPVER "2.0.0"
!define AUTHOR   "T. Pfeiffer"
!define UNKEY    "Software\Microsoft\Windows\CurrentVersion\Uninstall\PA Schematic"
!define SKEY     "Software\PA Schematic Setup"
!define QSKEY    "Software\PA_Schematic\PA_Schematic"
!define PAY      "payload"

Name "${APP} ${VER}"
Caption "${APP} ${VER} - Setup"
BrandingText "${APP} ${VER}  -  ${AUTHOR}"
OutFile "out\PA_Schematic_Setup_v${VER}.exe"
InstallDir "$LOCALAPPDATA\Programs\PA Schematic"
InstallDirRegKey HKCU "${SKEY}" "Programm"
ShowInstDetails show
ShowUninstDetails show

VIProductVersion "4.16.4.0"
VIAddVersionKey /LANG=1031 "ProductName" "${APP}"
VIAddVersionKey /LANG=1031 "ProductVersion" "${VER}"
VIAddVersionKey /LANG=1031 "FileVersion" "${VER}"
VIAddVersionKey /LANG=1031 "FileDescription" "${APP} Setup"
VIAddVersionKey /LANG=1031 "LegalCopyright" "${AUTHOR}"
VIAddVersionKey /LANG=1031 "CompanyName" "${AUTHOR}"

!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
!include "FileFunc.nsh"
!include "Sections.nsh"
!include "WinMessages.nsh"

Var DATEN
Var PROJ
Var LIB
Var OLDLIB
Var SMFOLDER
Var hDaten
Var hProj
Var hLib

; ---------------------------------------------------------------- Aussehen
!define MUI_ICON "res\PA_Schematic.ico"
!define MUI_UNICON "res\PA_Schematic.ico"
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
!define MUI_WELCOMEPAGE_TEXT "Dieses Setup richtet ${APP} auf diesem PC ein.$\r$\n$\r$\nPA Schematic ist ein eigenständiges Windows-Programm - Python oder andere Programme werden nicht gebraucht.$\r$\n$\r$\nAuf den nächsten Seiten wählst du, was installiert wird und in welche Ordner Programm, Daten, Projekte und Bibliothek kommen.$\r$\n$\r$\nAdministratorrechte werden nicht gebraucht.$\r$\n$\r$\nVorhandene Projekte, die Bibliothek und Einstellungen bleiben erhalten."
!insertmacro MUI_PAGE_WELCOME
!define MUI_LICENSEPAGE_CHECKBOX
!define MUI_LICENSEPAGE_CHECKBOX_TEXT "Ich habe eine Lizenz von T. Pfeiffer und nehme den Lizenzvertrag an"
!insertmacro MUI_PAGE_LICENSE "${PAY}\app\LIZENZ_setup.txt"
!insertmacro MUI_PAGE_COMPONENTS
!define MUI_DIRECTORYPAGE_TEXT_TOP "In diesen Ordner kommt das Programm selbst (PA_Schematic.exe, Q-SYS-Vorlagen, Handbuch).$\r$\n$\r$\nDer Ordner muss ohne Administratorrechte beschreibbar sein - der vorgeschlagene Ordner ist es immer."
!define MUI_DIRECTORYPAGE_TEXT_DESTINATION "Programmordner"
!define MUI_PAGE_CUSTOMFUNCTION_LEAVE DirLeave
!insertmacro MUI_PAGE_DIRECTORY
Page custom OrdnerShow OrdnerLeave
!define MUI_STARTMENUPAGE_DEFAULTFOLDER "PA Schematic"
!define MUI_STARTMENUPAGE_REGISTRY_ROOT "HKCU"
!define MUI_STARTMENUPAGE_REGISTRY_KEY "${SKEY}"
!define MUI_STARTMENUPAGE_REGISTRY_VALUENAME "Startmenue"
!insertmacro MUI_PAGE_STARTMENU SM $SMFOLDER
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_TITLE "${APP} ist installiert"
!define MUI_FINISHPAGE_TEXT "${APP} ${VER} ist eingerichtet.$\r$\n$\r$\nNeue Versionen kommen weiter als Update-Datei (*.psupdate): einfach doppelklicken oder im Programm unter Hilfe > Info und Update einspielen."
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "${APP} jetzt starten"
!define MUI_FINISHPAGE_RUN_FUNCTION StartApp
!define MUI_FINISHPAGE_SHOWREADME "$INSTDIR\PA_Schematic_Handbuch.pdf"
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
  ; Vorschlaege: letzte Wahl des Setups, sonst Einstellungen des Programms, sonst Standard
  ReadRegStr $DATEN HKCU "${SKEY}" "Daten"
  ${If} $DATEN == ""
    StrCpy $DATEN "$DOCUMENTS\PA Schematic"
  ${EndIf}
  ReadRegStr $PROJ HKCU "${SKEY}" "Projekte"
  ${If} $PROJ == ""
    ReadRegStr $PROJ HKCU "${QSKEY}" "dir"
  ${EndIf}
  ${If} $PROJ == ""
    StrCpy $PROJ "$DOCUMENTS\PA Schematic\Projekte"
  ${EndIf}
  ReadRegStr $OLDLIB HKCU "${QSKEY}" "libdir"
  ${If} $OLDLIB == ""
    StrCpy $OLDLIB "$APPDATA\PA_Schematic"
  ${EndIf}
  StrCpy $LIB $OLDLIB
FunctionEnd

Function DirLeave
  Push $INSTDIR
  Call CanWrite
  Pop $0
  ${If} $0 != 1
    MessageBox MB_ICONEXCLAMATION "In $INSTDIR darf ohne Administratorrechte nicht geschrieben werden.$\r$\n$\r$\nBitte einen Ordner unter deinem Benutzer wählen, z. B.$\r$\n$LOCALAPPDATA\Programs\PA Schematic"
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
  !undef _Y1
  !undef _Y2
  !undef _Y3
  Pop $0
  SetCtlColors $0 0x6E6E73 transparent
!macroend

Function OrdnerShow
  !insertmacro MUI_HEADER_TEXT "Ordner wählen" "Wo Daten, Projekte und Bibliothek liegen"
  nsDialogs::Create 1018
  Pop $0
  ${If} $0 == error
    Abort
  ${EndIf}
  !insertmacro OrdnerZeile 0  "Datenordner (Updates, Protokolle, Sicherungen):" "Hier legt der Starter neue Versionen aus Update-Dateien ab." $DATEN $hDaten BrowseDaten
  !insertmacro OrdnerZeile 42 "Projektordner (Vorschlag für Öffnen und Speichern, Beispiele):" "Die Beispielprojekte kommen in den Unterordner Beispiel." $PROJ $hProj BrowseProj
  !insertmacro OrdnerZeile 84 "Bibliothek (eigene Geräte, Q-SYS-Vorlagen):" "Steht dort noch keine Bibliothek, wird die bisherige mitgenommen." $LIB $hLib BrowseLib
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
!insertmacro Browse BrowseLib $hLib "Ordner für die Bibliothek wählen"

Function OrdnerLeave
  ${NSD_GetText} $hDaten $DATEN
  ${NSD_GetText} $hProj $PROJ
  ${NSD_GetText} $hLib $LIB
  ${If} $DATEN == ""
  ${OrIf} $PROJ == ""
  ${OrIf} $LIB == ""
    MessageBox MB_ICONEXCLAMATION "Bitte alle drei Ordner angeben."
    Abort
  ${EndIf}
  ${ForEach} $1 1 3 + 1
    ${If} $1 == 1
      StrCpy $2 $DATEN
    ${ElseIf} $1 == 2
      StrCpy $2 $PROJ
    ${Else}
      StrCpy $2 $LIB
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
  ; Reste der frueheren Installation mit Python entfernen
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\__pycache__"
  RMDir /r "$INSTDIR\Setup_bauen"
  Delete "$INSTDIR\PA_Schematic_v*.py"
  Delete "$INSTDIR\PA_Schematic_Start.py"
  Delete "$INSTDIR\PA_Schematic_Starten.bat"
  Delete "$INSTDIR\PA_Schematic_Diagnose.bat"
  Delete "$INSTDIR\PA_Schematic.ico"
  Delete "$INSTDIR\pyside_install.log"
  Delete "$INSTDIR\PA_Schematic_*_bauen.bat"
  Delete "$INSTDIR\PA_Schematic_*_bauen.py"
  Delete "$INSTDIR\PA_Schematic_Produktkey_eintragen.*"
  ; das Programm: PA_Schematic.exe mit Ordner _internal
  RMDir /r "$INSTDIR\_internal"
  File /r "exe\PA_Schematic\*.*"
  File "${PAY}\app\LIZENZ.txt"
  Delete "$INSTDIR\Lizenzvertrag_T_Pfeiffer_v*.pdf"
  File "${PAY}\app\Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf"
  CreateDirectory "$DATEN\Programm"
  CreateDirectory "$PROJ"
  CreateDirectory "$LIB"

  ; gewaehlte Ordner fuer Starter und Programm
  Push $DATEN
  Call JsonPath
  Pop $1
  Push $PROJ
  Call JsonPath
  Pop $2
  Push $LIB
  Call JsonPath
  Pop $3
  FileOpen $0 "$INSTDIR\installation.json" w
  FileWrite $0 '{"setup": "${VER}", "daten": "$1", "projekte": "$2", "bibliothek": "$3"}$\r$\n'
  FileClose $0
  WriteRegStr HKCU "${SKEY}" "Programm" "$INSTDIR"
  WriteRegStr HKCU "${SKEY}" "Daten" "$DATEN"
  WriteRegStr HKCU "${SKEY}" "Projekte" "$PROJ"
  WriteRegStr HKCU "${SKEY}" "Bibliothek" "$LIB"
  WriteRegStr HKCU "${SKEY}" "Version" "${VER}"
  WriteRegStr HKCU "${QSKEY}" "dir" "$PROJ"

  ; Bibliothek umziehen: neuer Ordner ohne Bibliothek bekommt die bisherige
  ${If} $LIB != $OLDLIB
  ${AndIfNot} ${FileExists} "$LIB\bibliothek.json"
  ${AndIf} ${FileExists} "$OLDLIB\bibliothek.json"
    DetailPrint "Bibliothek wird von $OLDLIB nach $LIB kopiert"
    CopyFiles /SILENT "$OLDLIB\bibliothek.json" "$LIB"
    ${If} ${FileExists} "$OLDLIB\qsys_vorlagen\*.*"
      CreateDirectory "$LIB\qsys_vorlagen"
      CopyFiles /SILENT "$OLDLIB\qsys_vorlagen\*.*" "$LIB\qsys_vorlagen"
    ${EndIf}
  ${EndIf}
  WriteRegStr HKCU "${QSKEY}" "libdir" "$LIB"

  WriteUninstaller "$INSTDIR\Deinstallieren.exe"
SectionEnd

Section "Q-SYS-Vorlagen" SEC_QSYS
  SetOutPath "$INSTDIR\vorlagen_qsys"
  File /nonfatal /r "${PAY}\app\vorlagen_qsys\*.*"
SectionEnd

Section "Beispielprojekte" SEC_BSP
  SetOutPath "$PROJ\Beispiel"
  SetOverwrite ifnewer
  File /nonfatal /r "${PAY}\app\Beispiel\*.*"
  SetOverwrite on
SectionEnd

Section "Handbuch (PDF)" SEC_HB
  SetOutPath "$INSTDIR"
  File "${PAY}\app\PA_Schematic_Handbuch.pdf"
  Delete "$INSTDIR\PA_Schematic_v*_Neuerungen.pdf"
SectionEnd

Section /o "Q-SYS-Testdesigns" SEC_QT
  SetOutPath "$INSTDIR\Q-SYS_Test"
  File /nonfatal /r "${PAY}\app\Q-SYS_Test\*.*"
SectionEnd

Section /o "iPhone-App (Quelltexte)" SEC_IOS
  SetOutPath "$INSTDIR\iPhone-App"
  File /nonfatal /r "${PAY}\app\iPhone-App\*.*"
SectionEnd

SectionGroup "Verknüpfungen" SEC_LNK
  Section "Symbol auf dem Desktop" SEC_DESK
    SetOutPath "$INSTDIR"
    CreateShortcut "$DESKTOP\PA Schematic.lnk" "$INSTDIR\PA_Schematic.exe" "" "$INSTDIR\PA_Schematic.exe" 0 SW_SHOWNORMAL "" "PA Schematic ${VER}"
  SectionEnd
  Section "Dateien .paschem und .psupdate mit PA Schematic öffnen" SEC_ASSOC
    WriteRegStr HKCU "Software\Classes\.paschem" "" "PASchematic.Projekt"
    WriteRegStr HKCU "Software\Classes\PASchematic.Projekt" "" "PA Schematic Projekt"
    WriteRegStr HKCU "Software\Classes\PASchematic.Projekt\DefaultIcon" "" "$INSTDIR\PA_Schematic.exe,0"
    WriteRegStr HKCU "Software\Classes\PASchematic.Projekt\shell\open\command" "" '"$INSTDIR\PA_Schematic.exe" "%1"'
    WriteRegStr HKCU "Software\Classes\.psupdate" "" "PASchematic.Update"
    WriteRegStr HKCU "Software\Classes\PASchematic.Update" "" "PA Schematic Update"
    WriteRegStr HKCU "Software\Classes\PASchematic.Update\DefaultIcon" "" "$INSTDIR\PA_Schematic.exe,0"
    WriteRegStr HKCU "Software\Classes\PASchematic.Update\shell\open\command" "" '"$INSTDIR\PA_Schematic.exe" "%1"'
    WriteRegStr HKCU "${SKEY}" "Zuordnung" "1"
    System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
  SectionEnd
SectionGroupEnd

Function StartApp
  Exec '"$INSTDIR\PA_Schematic.exe"'
FunctionEnd

; immer zuletzt: Startmenue und Eintrag in Apps und Features
Section "-Abschluss"
  !insertmacro MUI_STARTMENU_WRITE_BEGIN SM
    CreateDirectory "$SMPROGRAMS\$SMFOLDER"
    SetOutPath "$INSTDIR"
    Delete "$SMPROGRAMS\$SMFOLDER\PA Schematic (mit Meldungsfenster).lnk"
    Delete "$SMPROGRAMS\$SMFOLDER\Neuerungen *.lnk"
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\PA Schematic.lnk" "$INSTDIR\PA_Schematic.exe" "" "$INSTDIR\PA_Schematic.exe" 0 SW_SHOWNORMAL "" "PA Schematic ${VER}"
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\Startprotokoll.lnk" "$DATEN\Programm\start_protokoll.txt"
    ${If} ${FileExists} "$INSTDIR\PA_Schematic_Handbuch.pdf"
      CreateShortcut "$SMPROGRAMS\$SMFOLDER\Handbuch.lnk" "$INSTDIR\PA_Schematic_Handbuch.pdf"
      CreateShortcut "$SMPROGRAMS\$SMFOLDER\Lizenzvertrag.lnk" "$INSTDIR\Lizenzvertrag_T_Pfeiffer_v1.1.0.pdf"
    ${EndIf}
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\Projektordner.lnk" "$PROJ"
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\Datenordner.lnk" "$DATEN"
    CreateShortcut "$SMPROGRAMS\$SMFOLDER\PA Schematic deinstallieren.lnk" "$INSTDIR\Deinstallieren.exe"
  !insertmacro MUI_STARTMENU_WRITE_END

  WriteRegStr HKCU "${UNKEY}" "DisplayName" "${APP}"
  WriteRegStr HKCU "${UNKEY}" "DisplayVersion" "${VER}"
  WriteRegStr HKCU "${UNKEY}" "Publisher" "${AUTHOR}"
  WriteRegStr HKCU "${UNKEY}" "DisplayIcon" "$INSTDIR\PA_Schematic.exe"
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
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_PROG} "PA_Schematic.exe - das Programm als Windows-Anwendung, ohne Python. Immer dabei."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_QSYS} "Mitgelieferte Q-SYS-Designs als Vorlagen für Design aus dem Plan."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_BSP} "Beispiel Konferenzraum und Beispiel-Kabelzugliste im Projektordner."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_HB} "Das Handbuch als PDF, auch im Programm unter Hilfe."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_QT} "Testdesigns zum Prüfen der Q-SYS-Anbindung im Designer."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_IOS} "Quelltexte der iPhone-App (Bau über GitHub)."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_LNK} "Desktop-Symbol und Dateizuordnung."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_DESK} "Symbol PA Schematic auf dem Desktop."
  !insertmacro MUI_DESCRIPTION_TEXT ${SEC_ASSOC} "Doppelklick auf ein Projekt (.paschem) öffnet es, auf eine Update-Datei (.psupdate) spielt sie ein."
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; ---------------------------------------------------------------- Deinstallation
Function un.onInit
  ReadRegStr $DATEN HKCU "${SKEY}" "Daten"
  ReadRegStr $PROJ HKCU "${SKEY}" "Projekte"
  ReadRegStr $LIB HKCU "${SKEY}" "Bibliothek"
FunctionEnd

Section "Uninstall"
  !insertmacro MUI_STARTMENU_GETFOLDER SM $SMFOLDER
  RMDir /r "$INSTDIR\_internal"
  Delete "$INSTDIR\PA_Schematic.exe"
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\vorlagen_qsys"
  RMDir /r "$INSTDIR\Q-SYS_Test"
  RMDir /r "$INSTDIR\iPhone-App"
  RMDir /r "$INSTDIR\__pycache__"
  Delete "$INSTDIR\PA_Schematic_v*.py"
  Delete "$INSTDIR\PA_Schematic_Start.py"
  Delete "$INSTDIR\PA_Schematic.ico"
  Delete "$INSTDIR\PA_Schematic_Diagnose.bat"
  Delete "$INSTDIR\PA_Schematic_Starten.bat"
  Delete "$INSTDIR\PA_Schematic_Handbuch.pdf"
  Delete "$INSTDIR\LIZENZ.txt"
  Delete "$INSTDIR\Lizenzvertrag_T_Pfeiffer_v*.pdf"
  Delete "$INSTDIR\PA_Schematic_v*_Neuerungen.pdf"
  Delete "$INSTDIR\PA_Schematic_EXE_bauen.bat"
  Delete "$INSTDIR\PA_Schematic_Update_bauen.bat"
  Delete "$INSTDIR\PA_Schematic_Update_bauen.py"
  Delete "$INSTDIR\PA_Schematic_Produktkey_eintragen.bat"
  Delete "$INSTDIR\PA_Schematic_Produktkey_eintragen.py"
  Delete "$INSTDIR\PA_Schematic_Setup_bauen.bat"
  Delete "$INSTDIR\PA_Schematic_Setup_bauen.py"
  Delete "$INSTDIR\PA_Schematic_Setup_v*.exe"
  Delete "$INSTDIR\PA_Schematic_Setup_v*.zip"
  RMDir /r "$INSTDIR\Setup_bauen"
  Delete "$INSTDIR\pyside_install.log"
  Delete "$INSTDIR\installation.json"
  Delete "$INSTDIR\Deinstallieren.exe"
  RMDir "$INSTDIR"

  Delete "$DESKTOP\PA Schematic.lnk"
  ${If} $SMFOLDER != ""
    RMDir /r "$SMPROGRAMS\$SMFOLDER"
  ${EndIf}

  ReadRegStr $0 HKCU "Software\Classes\.paschem" ""
  ${If} $0 == "PASchematic.Projekt"
    DeleteRegKey HKCU "Software\Classes\.paschem"
  ${EndIf}
  ReadRegStr $0 HKCU "Software\Classes\.psupdate" ""
  ${If} $0 == "PASchematic.Update"
    DeleteRegKey HKCU "Software\Classes\.psupdate"
  ${EndIf}
  DeleteRegKey HKCU "Software\Classes\PASchematic.Projekt"
  DeleteRegKey HKCU "Software\Classes\PASchematic.Update"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'

  ; eingespielte Updates und Protokolle nur auf Wunsch; Projekte, Bibliothek und Einstellungen bleiben immer
  ${If} $DATEN != ""
  ${AndIf} ${FileExists} "$DATEN\Programm\*.*"
    MessageBox MB_YESNO|MB_DEFBUTTON2|MB_ICONQUESTION "Auch die eingespielten Updates und Protokolle löschen?$\r$\n$DATEN\Programm$\r$\n$\r$\nProjekte, Bibliothek und Einstellungen bleiben in jedem Fall erhalten." /SD IDNO IDNO keepdata
      RMDir /r "$DATEN\Programm"
      RMDir "$DATEN"
    keepdata:
  ${EndIf}

  DeleteRegKey HKCU "${UNKEY}"
  DeleteRegKey HKCU "${SKEY}"
SectionEnd
