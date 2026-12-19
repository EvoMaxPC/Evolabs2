#!/usr/bin/env python3
"""Conciliacion DEFINITIVA del inventario del responsable (588 lineas).

Entrada:
    docs/requirements/INVENTARIO_USUARIO.md          (**solo lectura**)
    inventory/ledger/winutil-items.tsv               162 items
    inventory/ledger/winutil-apps.tsv                239 apps
    inventory/ledger/atlas-toggles.tsv               91 toggles
    inventory/ledger/atlas-manifest.tsv              182 entradas de manifiesto
    inventory/ledger/atlas-effects.tsv               986 efectos
    inventory/ledger/winutil-tweak-ops.tsv           179 operaciones
    docs/inventory-recon/seccion16-17-probe.tsv       39 sondas

Salida:
    inventory/ledger/inventory-reconciliation.tsv    588 filas
    docs/requirements/CONCILIACION_INVENTARIO.md     resumen legible

Estados (exactamente cinco, sin variantes):
    Mapped            ajuste/tweak/toggle/servicio/clave presente en WinUtil o
                      Atlas en el pin, con al menos un `mapped_id` del ledger.
    Mapped-To-App     linea de la seccion 15 que corresponde a una entrada de
                      `winutil-apps.tsv`.
    EVO-Exclusive     requerimiento propio de EVO (secciones 6, 7, 14, 17 y las
                      lineas "Capacidad EVO a desarrollar:").
    Absent-At-Pin     funcionalidad de Atlas/WinUtil nombrada en el inventario
                      que en el pin NO existe como codigo/parser ejecutable.
    Informative-Header encabezados, notas metodologicas y cabeceras de tabla.

Reglas, en orden (gana la primera que aplica):
    E1  encabezado de seccion / nota metodologica / cabecera de tabla  -> Informative-Header
    E2  linea marcada como EVO (bloque EVO de la seccion o prefijo)     -> EVO-Exclusive
    E3  seccion 16/17 con sonda `dudoso` o sin ficheros                -> Absent-At-Pin
    E4  seccion 15 con app de `winutil-apps.tsv`                        -> Mapped-To-App
    E5  R1/R2/R3 del borrador del paso 4e con candidato valido          -> Mapped
    E6  resto                                                           -> Absent-At-Pin

Ninguna linea puede quedar sin estado; lo comprueba `validate_reconciliation.py`.

Uso:
    python3 tools/ledger_extract/build_final_reconciliation.py [--json]
    python3 tools/ledger_extract/build_final_reconciliation.py --check
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "ledger_extract"))

import count_inventory as ci  # noqa: E402
import build_conciliacion as bc  # noqa: E402

LEDGER = ROOT / "inventory" / "ledger"
OUT_TSV = LEDGER / "inventory-reconciliation.tsv"
OUT_MD = ROOT / "docs" / "requirements" / "CONCILIACION_INVENTARIO.md"

STATUSES = ("Mapped", "Mapped-To-App", "EVO-Exclusive", "Absent-At-Pin",
            "Informative-Header")
COLUMNS = ("seccion", "linea", "fuente_declarada", "texto", "status",
           "mapped_ids", "confidence", "rationale")

# Bloque EVO: desde la linea que lo anuncia hasta la linea de cierre del bloque.
EVO_START = re.compile(r"^(EVO CLEAN|Capacidad EVO a desarrollar:)", re.I)
EVO_STOP = re.compile(r"^(Estas últimas capacidades|AtlasOS|WinUtil|"
                      r"Fuentes de arquitectura|GitHub\+1)", re.I)
# Encabezados de columna de la tabla aplanada de la seccion 17 y de los
# encabezados de modo que el conteo ya marca como `general`.
MODE_HEADERS = {"WinUtil", "AtlasOS"}

# Lineas del inventario que son funcionalidad nombrada pero NO existe en el pin
# como codigo/parser ejecutable. Medido en los pasos 4b/4c/4e; ver
# docs/reports/paso5.md (seccion T1) para la evidencia de cada una.
ABSENT_KEYWORDS = (
    "ame wizard", "playbook", "iso creation", "iso injection", "creación de usb",
    "creacion de usb", "instalación de iso", "instalacion de iso",
    "upgrade system", "install plan", "install session", "installation phases",
    "choices phase", "features phase", "services phase", "tweaks phase",
    "components phase", "software phase", "shell refresh", "appx support",
    "windows transition", "environment phase", "pre-install",
    "new user initialization", "atlas manager", "trustedinstaller broker",
)

# Secciones con preponderancia EVO declarada por el encargo (6, 7, 14, 17) no se
# fuerzan enteras: solo se aplican EVO_START/E2 y la palabra "evo".
GAMING_EVO = ("perfil", "detección del juego", "rededucción", "reducción temporal",
              "suspensión temporal", "recuperación del estado", "registro de fps",
              "comparación antes", "preparación automática", "control de procesos")


# Correcciones medidas en el paso 9 (oleada 2). El paso 4e dejo estas lineas en
# `Absent-At-Pin` por un falso negativo: el TEXTO de la linea no casa con el
# ledger y no se miro que si hubiera efecto. Ahora que existe seccion 10 en el
# catalogo, cada una se puede comprobar contra el pin. Se indexa por
# (seccion, linea) y NO por texto: el texto puede repetirse en dos secciones.
# Evidencia de cada una en docs/reports/paso9.md.
MAPPED_OVERRIDES: dict[tuple[int, str], tuple[str, str]] = {
    (10, "326"): ("winutil:tweak:WPFTweaksRightClickMenu",
                  "falso negativo del paso 4e: WinUtil aplica el menu contextual clasico "
                  "(functions/private/Set-WinUtilClassicContextMenu, invocado por "
                  "WPFTweaksRightClickMenu) y Atlas tiene el mismo efecto en OldContextMenu.psd1"),
    (10, "339"): ("atlas:toggle:AppIconThumbnail",
                  "falso negativo del paso 4e: Atlas lo expone como toggle "
                  "(Toggles/Interface/AppIconThumbnail.psd1, ShowTypeOverlay)"),
    (10, "341"): ("atlas:toggle:CompactView",
                  "falso negativo del paso 4e: Atlas lo expone como toggle "
                  "(Toggles/Interface/CompactView.psd1, UseCompactMode)"),
    (10, "343"): ("winutil:tweak-op:WPFTweaksEdgeDebloat:registry:0",
                  "falso negativo del paso 4e: el efecto real esta en el debloat de Edge, "
                  "que ya estaba mapeado como Mapped en la linea 9:291"),
    (10, "344"): ("atlas:toggle:ExtractContextMenu",
                  "falso negativo del paso 4e: Atlas lo expone como toggle "
                  "(Toggles/Interface/ExtractContextMenu.psd1)"),
    (10, "347"): ("winutil:tweak-op:WPFToggleNumLock:registry:0",
                  "falso negativo del paso 4e: la linea del inventario agrupa los atajos de "
                  "teclado; en el pin el unico efecto de esa familia es NumLock al iniciar"),
    # Correcciones medidas en el paso 10 (oleada 3, seccion 9).
    (9, "265"): ("winutil:tweak:WPFTweaksServices",
                 "mapeo erroneo del paso 4e: la linea dice 'Services.' y en el pin el unico "
                 "efecto de servicios de esa familia es WPFTweaksServices "
                 "(config/tweaks.json: CscService, DiagTrack, MapsBroker, StorSvc, "
                 "SharedAccess). La regla R3 habia casado el texto con un artefacto de las "
                 "pruebas de Atlas (tests/Atlas.Toggles.Tests.ps1), que no es producto"),
    (9, "308"): ("atlas:toggle:KeyboardShortcuts",
                 "mapeo erroneo del paso 4e: la linea esta en el bloque AtlasOS y Atlas SI "
                 "expone Toggles/Interface/KeyboardShortcuts.psd1, que escribe Hotkey, "
                 "Language Hotkey y Layout Hotkey en HKCU\\Keyboard Layout\\Toggle; el "
                 "paso 4e la habia casado con el NumLock de WinUtil, que es otro ajuste"),
    # Falsos negativos del paso 4e medidos en el paso 10: la regla R3 no cruzó el
    # texto con el item del ledger, pero el pin lo implementa y ahora hay
    # capacidad que lo cubre. Evidencia en docs/reports/paso10.md (T0-e).
    (9, "269"): ("atlas:manifest:qol/system/disable-wpbt",
                 "falso negativo del paso 4e: la linea esta en el bloque AtlasOS y el "
                 "pin implementa WPBT en Scripts/Tweaks/qol/system/disable-wpbt.psd1 "
                 "(DisableWpbtExecution=1 en HKLM\\SYSTEM\\CurrentControlSet\\Control\\"
                 "Session Manager); la capacidad system.error-reporting.wpbt-disable lo "
                 "declara"),
    (9, "302"): ("atlas:manifest:misc/config-oem-information",
                 "falso negativo del paso 4e: el pin implementa OEM Information en "
                 "Scripts/Tweaks/misc/config-oem-information.psd1 (Manufacturer, "
                 "SupportURL y SupportPhone en HKLM\\SOFTWARE\\Microsoft\\Windows\\"
                 "CurrentVersion\\OEMInformation); la capacidad "
                 "system.oem-information.identify lo declara"),
    (9, "307"): ("atlas:toggle:KeyboardShortcuts",
                 "falso negativo del paso 4e: la linea 'Keyboard Switching' del bloque "
                 "AtlasOS es el manifiesto qol/set-keyboard-switching, cuyo script "
                 "(set-keyboard-switching.ps1) no escribe valores propios: aplica el "
                 "estado del toggle KeyboardShortcuts, que es el mismo efecto que la "
                 "linea 308 y que declara system.keyboard-shortcuts.disable"),
    (9, "316"): ("atlas:manifest:qol/set-hidden-settings-pages",
                 "mapeo erroneo del paso 4e: la linea esta en el bloque AtlasOS y Atlas "
                 "escribe SettingsPageVisibility en "
                 "Scripts/Tweaks/qol/set-hidden-settings-pages.ps1; el paso 4e la habia "
                 "casado con WPFTweaksTelemetry:registry:7, que es AcceptedPrivacyPolicy y "
                 "no la visibilidad de paginas"),
    # Correcciones medidas en el paso 7 (oleada 1, seccion 4 "Optimizacion de servicios").
    # El paso 4e dejo estas lineas en `Absent-At-Pin` pero el pin SI las implementa.
    # Linea 121 "Services — configuración de inicio Manual." (bloque WinUtil): WPFTweaksServices
    # SÍ se expresa en el pin (config/tweaks.json:146) y las capacidades
    # services.winutil.cscservice/diagtrack/mapsbroker/sharedaccess/storsvc declaran
    # winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:WPFTweaksServices,
    # por lo que la linea 121 queda Mapped (no Absent-At-Pin).
    (4, "121"): ("winutil:tweak:WPFTweaksServices",
                 "medido en el paso 7: WPFTweaksServices se expresa en el pin "
                 "(config/tweaks.json:146) y las capacidades services.winutil.cscservice, "
                 "diagtrack, mapsbroker, sharedaccess y storsvc declaran "
                 "winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:WPFTweaksServices; "
                 "la linea 121 describe esa configuracion de inicio de servicios de WinUtil."),
    (4, "127"): ("winutil:tweak:WPFTweaksSvcHostSplitting",
                 "el pin implementa Service Host Splitting en WPFTweaksSvcHostSplitting "
                 "(config/tweaks.json:180): escribe SvcHostSplitThresholdInKB en "
                 "HKLM\\\\SYSTEM\\\\CurrentControlSet\\\\Control. El valor depende de la memoria "
                 "fisica (no es literal fijo), por eso la capacidad queda en State=Specified."),
    (4, "131"): ("atlas:toggle:LanmanWorkstation",
                 "el pin implementa Lanman Workstation en Toggles/Services/LanmanWorkstation.psd1 "
                 "(estado Disable): KSecPkg, LanmanServer, LanmanWorkstation, mrxsmb, mrxsmb20, "
                 "rdbss y srv2 a StartupType Disabled/Manual. La MachineAction "
                 "Set-AtlasSmbDirectFeature no se declara (R1), por eso State=Specified."),
    (4, "132"): ("atlas:toggle:NetworkDiscovery",
                 "el pin implementa Network Discovery en Toggles/Services/NetworkDiscovery.psd1 "
                 "(estado Disable): fdPHost, FDResPub, lmhosts y SSDPSRV a StartupType Disabled. "
                 "Estado Disable sin MachineAction, expresable completo."),
    (4, "133"): ("atlas:toggle:NVidiaDisplayContainer",
                 "el pin implementa NVIDIA Display Container en Toggles/Services/NVidiaDisplayContainer.psd1 "
                 "(estado Disable): solo declara MachineAction Set-AtlasNVidiaDisplayContainerState, "
                 "sin registro ni tipo de servicio expresables. No cabe en acciones del motor: State=Specified."),
    (4, "134"): ("atlas:toggle:Printing",
                 "el pin implementa Printing en Toggles/Services/Printing.psd1 (estado Disable): "
                 "solo declara MachineAction Set-AtlasPrintingMachineState y ContextAction, sin "
                 "registro ni tipo de servicio expresables. No cabe en acciones del motor: State=Specified."),
    (4, "135"): ("atlas:toggle:SuperFetch",
                 "el pin implementa SuperFetch/SysMain en Toggles/Services/SuperFetch.psd1 "
                 "(estado Disable): solo declara MachineAction Set-AtlasSuperFetchMachineState, sin "
                 "registro ni tipo de servicio expresables. No cabe en acciones del motor: State=Specified."),
    # Seccion 9, linea 278 "System Tray Configuration." (bloque WinUtil).
    # El paso 7 lo mueve a MAPPED_OVERRIDES: el pin SI tiene WPFToggleBatteryPercentage
    # (config/tweaks.json:1395) y WPFTweaksDisableNotifications (config/tweaks.json:1116).
    (9, "278"): ("winutil:tweak:WPFToggleBatteryPercentage",
                 "medido en el paso 7: el pin de WinUtil no tiene un ajuste unico de "
                 "'configuracion de la bandeja'; config/tweaks.json declara dos ajustes "
                 "concretos - 'System Tray Notifications & Calendar - Disable' "
                 "(WPFTweaksDisableNotifications, linea 1116) y 'System Tray Battery "
                 "Percentage' (WPFToggleBatteryPercentage, linea 1395) - y no una "
                 "'configuracion de la bandeja' generica. `xaml/` no tiene pagina de "
                 "bandeja. Se cubre WPFToggleBatteryPercentage con la capacidad "
                 "system.tray.battery-percentage (seccion 9)."),
    # ===================== Etapa 8 Parte B — sección 12 (Windows Update) =====
    # Líneas con evidencia de grep en los pins (2B): se pasan de Absent-At-Pin a Mapped.
    # mapped_ids citan la operación del pin; verify_catalog_coverage las cubre
    # vía DECLARED_SOURCES (capacidad forzada) o prefix_matches contra el catálogo.
    # DESVIACION linea 406 "System Restore Point": el mapeo del ledger apuntaba a
    # winutil:tweak-op:WPFToggleLoginBlur:registry:0 (DisableAcrylicBackgroundOnLogon,
    # efecto de registro acrilico en el logon), que es un efecto DISTINTO al de
    # crear un punto de restauracion. El efecto real en el pin es Checkpoint-Computer
    # (config/tweaks.json:914, WPFTweaksRestorePoint:InvokeScript), un script no
    # expresable por el motor 2D. La capacidad updates.system-restore-point.create queda
    # Specified con 0 acciones y confirmacion SimpleClick.
    (12, "406"): ("winutil:tweak-op:WPFTweaksRestorePoint:script:0",
                  "DESVIACION: el efecto real en el pin es Checkpoint-Computer "
                  "(config/tweaks.json:914, WPFTweaksRestorePoint:InvokeScript), no "
                  "WPFToggleLoginBlur/acrilico. El mapped_id del ledger apuntaba a "
                  "winutil:tweak-op:WPFToggleLoginBlur:registry:0 (DisableAcrylicBackgroundOnLogon), "
                  "que es un efecto distinto. Capacidad updates.system-restore-point.create "
                  "queda Specified con 0 acciones (efecto de script no expresable por el motor 2D)."),
    (12, "398"): ("winutil:feature:WPFFixesUpdate",
                  "medido en el paso 12 (2B): Invoke-WPFUpdatesdisable.ps1 detiene "
                  "BITS/wuauserv/UsoSvc y establece DODownloadMode=0, NoAutoUpdate=1, "
                  "AUOptions=1; el pin implementa el efecto de 'Windows Update Disable'."),
    (12, "399"): ("winutil:feature:WPFFixesUpdate",
                  "medido en el paso 12 (2B): Invoke-WPFUpdatessecurity.ps1 detiene "
                  "servicios WU y establece directivas de seguridad de actualización; "
                  "el pin implementa el efecto de 'Windows Update Security'."),
    (12, "400"): ("winutil:feature:WPFFixesUpdate",
                  "medido en el paso 12 (2B): Invoke-WPFUpdatesdefault.ps1 restaura "
                  "servicios WU a valores de fábrica y WaaSMedicSvc a Manual; el pin "
                  "implementa el efecto de 'Windows Update Default'."),
    (12, "402"): ("winutil:tweak:WPFTweaksDeliveryOptimization",
                  "medido en el paso 12 (2B): Invoke-WPFUpdatesdisable/security.ps1 "
                  "establece DODownloadMode=0 en DeliveryOptimization\\Config; el pin "
                  "implementa el efecto de 'Delivery Optimization'."),
    (12, "408"): ("atlas:toggle:AutomaticUpdates",
                  "medido en el paso 12 (2B): Atlas AutomaticUpdates.psd1 y "
                  "ToggleWindowsUpdates.ps1 gestionan wuauserv/UsoSvc/WaaSMedicSvc; "
                  "el pin implementa el efecto de 'Automatic Updates'."),
    (12, "411"): ("atlas:manifest:qol/windows-update/disable-auto-reboot",
                  "medido en el paso 12 (2B): Atlas disable-auto-reboot.psd1:11 "
                  "establece NoAutoRebootWithLoggedOnUsers=1; el pin implementa el "
                  "efecto de 'Disable Automatic Reboot' (no PauseUpdates)."),
    (12, "412"): ("winutil:feature:WPFFixesUpdate",
                  "medido en el paso 12 (2B): Invoke-WPFUpdatesdisable.ps1 establece "
                  "NoAutoUpdate=1 y AUOptions=1; el pin implementa el efecto de "
                  "'Disable Automatic Updates Option'."),
    (12, "413"): ("atlas:toggle:PauseUpdates",
                  "medido en el paso 12 (2B): Invoke-WPFUpdatessecurity.ps1 establece "
                  "DeferFeatureUpdates=1 y DeferFeatureUpdatesPeriodInDays=365; el pin "
                  "implementa el efecto de 'Disable Feature Updates'."),
    (12, "414"): ("winutil:feature:WPFFixesUpdate",
                  "medido en el paso 12 (2B): Invoke-WPFFixesUpdate.ps1 borra la clave "
                  "WindowsSelfHost (Insider); el pin implementa el efecto de "
                  "'Disable Insider Updates'."),
    (12, "415"): ("atlas:toggle:UpdateNotifications",
                  "medido en el paso 12 (2B): Atlas toggles.manifest declara "
                  "windows-update/disable-nagging; el pin implementa el efecto de "
                  "'Disable Update Nagging'."),
    (12, "416"): ("winutil:tweak:WPFTweaksDeliveryOptimization",
                  "medido en el paso 12 (2B): mismo efecto que línea 402 "
                  "(DODownloadMode=0); el pin implementa el efecto de "
                  "'Disable Delivery Optimization'."),
    (12, "418"): ("atlas:toggle:UpdateDrivers",
                  "medido en el paso 12 (2B): Invoke-WPFUpdatessecurity.ps1 establece "
                  "ExcludeWUDriversInQualityUpdate=1; el pin implementa el efecto de "
                  "'Update Drivers'."),
    (12, "419"): ("atlas:effect:package/Executables/AtlasModules/Scripts/"
                  "Modules/Atlas.Software/Domain/CbsPackages.ps1::"
                  "Remove-AtlasCbsRepairSourcePolicy#0",
                  "medido en el paso 12 (2B): CbsPackages.ps1 establece LocalSourcePath "
                  "para CBS; el pin implementa el efecto de 'Update Client CBS'."),
    (12, "421"): ("atlas:effect:package/Executables/AtlasModules/Scripts/Preparation/WindowsTransition.ps1::Set-AtlasFeatureUpdateTarget#0",
                  "medido en el paso 12 (2B): WindowsTransition.ps1 establece "
                  "TargetReleaseVersion/ProductVersion/TargetReleaseVersionInfo; el pin "
                  "implementa el efecto de 'Windows Transition'."),
    (12, "422"): ("atlas:effect:package/Executables/AtlasModules/Scripts/"
                  "Modules/Atlas.Software/Domain/CbsPackages.ps1::"
                  "Remove-AtlasCbsRepairSourcePolicy#0",
                  "medido en el paso 12 (2B): CbsPackages.ps1 gestiona CBS repair "
                  "source policy; el pin implementa el efecto de 'CBS Retry'."),
    (12, "404"): ("winutil:feature:WPFFeatureInstall",
                   "medido en el paso 12 (2B): winutil config/feature.json WPFFeatureInstall "
                   "e Invoke-WinUtilFeatureInstall.ps1 instalan características de Windows; "
                   "el pin implementa el efecto de 'Feature Installation'."),
    (12, "409"): ("atlas:toggle:PauseUpdates",
                  "medido en el paso 12 (2B): atlas update_access.rs declara const "
                  "PAUSE_UPDATES y escribe valores pause.*; el pin implementa el efecto de "
                  "'Pause Updates'."),
    (12, "417"): ("atlas:manifest:qol/windows-update/disable-msrt-telemetry",
                  "medido en el paso 12 (2B): atlas disable-msrt-telemetry.psd1:6 establece "
                  "DontReportInfectionInformation=1; el pin implementa el efecto de "
                  "'Disable MSRT Telemetry'."),
    (12, "420"): ("atlas:effect:package/Executables/AtlasModules/Scripts/Preparation/Update-Windows.ps1::Invoke-PreparationRestoreHealth#0",
                  "medido en el paso 12 (2B): preparation.rs:806 crea la entrada de ejecución "
                  "AtlasWindowsPreparation y el mutex Global\\AtlasOS.WindowsPreparation; el pin "
                  "implementa el efecto de 'Update Windows Preparation'."),
    # Línea 136 sección 4 "Windows Update Services." nombra los servicios que
    # administra `updates.windows-update.mode`; no es el reset de componentes
    # `updates.windows-update.reset` ni el toggle independiente no-auto-reboot.
    (4, "136"): ("updates.windows-update.mode",
                 "medido en el paso 9C v6: la línea 136 del inventario es el "
                 "encabezado 'Windows Update Services.' y se asigna a "
                 "updates.windows-update.mode, que administra wuauserv, UsoSvc, "
                 "BITS y WaaSMedicSvc con estados Default/Security/Disable. "
                 "No es el reset de componentes updates.windows-update.reset "
                 "ni el toggle independiente updates.no-auto-reboot."),

    # ===================== Etapa 9C — sección 14 (Reparación y Diagnóstico) ====
    # Líneas con evidencia real en el pin (medido en Etapa 9C con greps reales):
    (14, "452"): ("repair.disk-check|repair.sfc-scan|repair.dism-restore-health",
                  "medido en el paso 9C v6: Invoke-WPFSystemRepair ejecuta chkdsk /scan /perf, "
                  "sfc /scannow y dism /online /cleanup-image /restorehealth; cada comando "
                  "se asigna a su capacidad única."),
    (14, "453"): ("repair.dism-restore-health",
                  "medido en el paso 9C: DISM /Online /Cleanup-Image /RestoreHealth en "
                  "RepairWindowsComponents.ps1:14; la línea 453 anuncia 'DISM Repair' y "
                  "el pin lo implementa."),
    (14, "454"): ("repair.sfc-scan",
                  "medido en el paso 9C: sfc /scannow en Invoke-WPFSystemRepair.ps1:29 "
                  "(winutil) y RepairWindowsComponents.ps1:21 (atlas); la línea 454 "
                  "anuncia 'SFC Repair' y el pin lo implementa."),
    (14, "455"): ("updates.windows-update.reset",
                  "medido en el paso 9C: Invoke-WPFFixesUpdate.ps1 restablece "
                  "componentes de Windows Update (mismo efecto que la capacidad "
                  "sección 12 updates.windows-update.reset, línea 397); la línea "
                  "455 anuncia 'Windows Update Reset' y el pin lo implementa."),
    (14, "456"): ("repair.network-configuration-reset",
                  "medido en el paso 9C: Invoke-WPFFixesNetwork.ps1 ejecuta netsh "
                  "winsock reset y netsh int ip reset; la línea 456 anuncia 'Network "
                  "Reset' y el pin lo implementa."),
    (14, "457"): ("repair.winget-reinstall",
                  "medido en el paso 9C: Invoke-WPFFixesWinget.ps1 reinstala Winget; "
                  "la línea 457 anuncia 'Winget Reinstall' y el pin lo implementa."),
    (14, "458"): ("repair.ntp-fix",
                  "medido en el paso 9C: w32tm /config /update en Invoke-WPFFixesNTPPool.ps1:12; "
                  "efecto distinto de system.time.ntp-servers (sección 9), capacidad propia "
                  "repair.ntp-fix; la línea 458 anuncia 'NTP Fix' y el pin lo implementa."),
    (14, "459"): ("repair.environment-report",
                  "medido en el paso 9C: Get-WinUtilEnvironmentReport.ps1 genera informe "
                  "de entorno; la línea 459 anuncia 'Environment Report' y el pin lo implementa."),
    (14, "460"): ("repair.environment-report",
                  "medido en el paso 9C: Invoke-WPFExportEnvironmentReport.ps1 exporta "
                  "informe de entorno como JSON; la línea 460 anuncia 'Export Environment "
                  "Report' y el pin lo implementa."),
    (14, "462"): ("repair.tweak-state-detection",
                  "medido en el paso 9C: Get-WinUtilTweaksStateReport.ps1 detecta estado "
                  "de tweaks; la línea 462 anuncia 'Tweak State Detection' y el pin lo "
                  "implementa."),
    (14, "464"): ("repair.package-log-summary",
                  "medido en el paso 9C: Get-WinUtilPackageLogSummary construye el resumen "
                  "de paquetes al instalar o desinstalar; la línea 464 anuncia 'Package Log "
                  "Summary' y el pin incluye la función."),
    (14, "468"): ("repair.network-adapter-defaults",
                  "medido en el paso 9C: Defaults.ps1 escribe '0' en propiedades de ahorro "
                  "de energía gestionadas de las claves de clase de adaptadores; no ejecuta "
                  "los comandos netsh de la línea 456 (atlas/package/Executables/AtlasModules/"
                  "Scripts/Modules/Atlas.Network/Domain/Defaults.ps1:163-186)."),
    (14, "469"): ("repair.windows-installer-errors",
                  "medido en el paso 9C: Invoke-AtlasWindowsTempPermissionsRepair repara "
                  "permisos de TEMP para errores 2502/2503 (Permissions.ps1); la línea 469 "
                  "anuncia 'Fix Errors 2502 and 2503' y el pin lo implementa."),
    (14, "470"): ("repair.explorer-restart",
                  "medido en el paso 9C: taskkill.exe /F /IM explorer.exe en "
                  "Invoke-WinUtilExplorerUpdate.ps1:37; la línea 470 anuncia 'Fix Explorer "
                  "Runtime Error' y el pin lo implementa."),
    (14, "471"): ("repair.microsoft-store-reset",
                  "medido en el paso 9C: wsreset -i en Update-Windows.ps1:1601 vuelve a registrar "
                  "frameworks de Store y actualiza la app de compras; la línea 471 anuncia "
                  "'Fix Microsoft Store Issues' y el pin lo implementa."),
    (14, "472"): ("repair.dism-restore-health|repair.sfc-scan",
                  "medido en el paso 9C v6: RepairWindowsComponents ejecuta DISM RestoreHealth "
                  "seguido de sfc /scannow; cada comando se asigna a su capacidad única."),
    (14, "473"): ("repair.safe-mode",
                  "medido en el paso 9C: la operación SafeMode.ps1 cambia los valores de "
                  "arranque con bcdedit; el toggle despacha esa operación (atlas/package/"
                  "Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:3-6)."),
    (14, "461"): ("repair.installed-appx-detection",
                  "medido en el paso 9C: Get-WinUtilInstalledAPPX.ps1 lista paquetes "
                  "AppX instalados; la línea 461 anuncia 'Installed APPX Detection' y "
                  "el pin lo implementa."),
    (14, "463"): ("repair.dns-benchmark",
                  "medido en el paso 9C: Get-WinUtilDNSBenchmark.ps1 hace benchmark de "
                  "proveedores DNS; la línea 463 anuncia 'DNS Benchmark' y el pin lo "
                  "implementa."),
    (14, "465"): ("repair.recent-logs",
                  "medido en el paso 9C: Get-WinUtilRecentLogs.ps1 concatena registros "
                  "de sesión; la línea 465 anuncia 'Recent Logs' y el pin lo implementa."),
    (14, "467"): ("repair.system-health-check",
                  "medido en el paso 9C: Test-AtlasHealth.ps1 + AtlasHealth.ps1 "
                  "reportan estado del sistema; la línea 467 anuncia 'Atlas Health "
                  "Check' y el pin lo implementa."),
    (14, "476"): ("repair.edge-state-detection",
                  "medido en el paso 9C: Test-EdgeState.cmd invoca Remove-Edge.ps1 con "
                  "InstallWebView e InstallEdge según el estado detectado (atlas/package/"
                  "Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd:82-84)."),
    (14, "477"): ("repair.winget-trust-verification",
                  "medido en el paso 9C: Test-TrustedWinget.ps1 verifica fuente "
                  "confiable de Winget; la línea 477 anuncia 'Winget Trust "
                  "Verification' y el pin lo implementa."),
    (14, "474"): ("privacy.telemetry.no-telemetry-package",
                  "medido en el paso 9C: el toggle Atlas TelemetryComponents elige Add o Remove "
                  "para el paquete Atlas NoTelemetry (TelemetryComponents.psd1 y "
                  "TelemetryComponents.ps1); no opera sobre DiagTrack ni equivale al "
                  "tweak WPFTweaksTelemetry."),
    (14, "475"): ("repair.process-explorer-install-removal|atlas:effect:package/Executables/AtlasModules/Scripts/"
                  "Operations/ProcessExplorer-Package.ps1::<top>#0",
                  "medido en el paso 9C v6: repair.process-explorer-install-removal identifica la "
                  "capacidad atómica; atlas:effect conserva la referencia exacta del pin. "
                  "ProcessExplorer-Package.ps1 declara instalación, desinstalación y restauración "
                  "de integración, por lo que la línea 475 queda cubierta sin descartar el ID fuente."),
    (14, "478"): ("repair.service-state-backup",
                  "medido en el paso 9C: Export-AtlasServicesBackup en "
                  "Invoke-ServicesPhase.ps1:23; la línea 478 anuncia 'Service State "
                  "Backup' y el pin lo implementa."),
    (14, "479"): ("repair.service-state-restoration",
                  "medido en el paso 9C: Invoke-AtlasResetServices envía la operación "
                  "ResetServices al broker TrustedInstaller (atlas/package/Executables/"
                  "AtlasModules/Scripts/Entry/Invoke-AtlasResetServices.ps1:112)."),
    # ===================== Etapa 16 — sección 8 (Administración de Inicio y Apagado) ===
    # Líneas con evidencia real en el pin (medido con greps y cat -n sobre /tmp/upstream).
    (8, "241"): ("winutil:feature:WPFPanelAutologin",
                 "AutoLogon existe en el pin como botón Fix: config/feature.json:137-145 WPFPanelAutologin ejecuta Autologon.exe de Sysinternals con /accepteula."),
    (8, "245"): ("atlas:manifest:qol/startup-shutdown/disable-startup-delay",
                 "Disable Startup Delay existe en el pin como tweak activo: Scripts/Tweaks/qol/startup-shutdown/disable-startup-delay.psd1:5 pone StartupDelayInMSec=0."),
    (8, "246"): ("atlas:manifest:qol/startup-shutdown/decrease-shutdown-time",
                 "Decrease Shutdown Time existe en el pin como tweak activo: Scripts/Tweaks/qol/startup-shutdown/decrease-shutdown-time.psd1:5-6 acorta HungAppTimeout y WaitToKillAppTimeOut a 2000."),
    (8, "247"): ("atlas:toggle:VerboseMessages",
                 "Enable Verbose Messages corresponde al toggle VerboseMessages: Toggles/Interface/VerboseMessages.psd1:11 pone verbosestatus=1 en HKLM."),
    (8, "248"): ("atlas:manifest:qol/startup-shutdown/force-end-shutdown-apps",
                 "Force End Shutdown Apps existe en el pin aunque desactivado: Scripts/Tweaks/qol/startup-shutdown/force-end-shutdown-apps.psd1:6 pone AutoEndTasks=1."),
    (8, "249"): ("atlas:toggle:AdvancedBootOptions",
                 "Advanced Boot Options corresponde al toggle de arranque: Toggles/Boot/AdvancedBootOptions.ps1 pone advancedoptions true en {globalsettings}."),
    (8, "250"): ("atlas:toggle:AutomaticRepair",
                 "Automatic Repair es el toggle de arranque que escribe bootstatuspolicy en {current}: Toggles/Boot/AutomaticRepair.ps1."),
    (8, "251"): ("atlas:toggle:BootLogo",
                 "Boot Logo corresponde al toggle que oculta/muestra el logo: Toggles/Boot/BootLogo.ps1 escribe custom:16000067 en {globalsettings}."),
    (8, "252"): ("atlas:toggle:HighestMode",
                 "Highest Mode es el toggle de arranque que escribe highestmode en {globalsettings}: Toggles/Boot/HighestMode.ps1."),
    (8, "253"): ("atlas:toggle:KernelParameters",
                 "Kernel Parameters es el toggle que permite editar parámetros del núcleo: Toggles/Boot/KernelParameters.ps1 escribe optionsedit en {globalsettings}."),
    (8, "254"): ("atlas:toggle:NewBootMenu|winutil:feature:WPFFeatureEnableLegacyRecovery|winutil:feature:WPFFeatureDisableLegacyRecovery",
                 "New Boot Menu combina el toggle gráfico/clásico de Atlas y los dos botones de WinUtil que ponen bootmenupolicy legacy/standard en {current}."),
    (8, "255"): ("atlas:toggle:SpinningAnimations",
                 "Spinning Animations es el toggle que oculta/muestra la animación: Toggles/Boot/SpinningAnimations.ps1 escribe custom:16000069 en {globalsettings}."),
    (8, "256"): ("atlas:toggle:ViewCurrentValues",
                 "View Current Boot Values es la consulta de solo lectura del arranque: Toggles/Boot/ViewCurrentValues.ps1 hace bcdedit /enum {current}."),
    (8, "257"): ("atlas:manifest:misc/add-newUser-script",
                 "Initialize New User es el manifiesto que deja RunOnce en el perfil por defecto: Scripts/Tweaks/misc/add-newUser-script.psd1:11."),
    (8, "258"): ("atlas:manifest:misc/register-user-upgrade",
                 "User Upgrade es el manifiesto de migración en actualización: Scripts/Tweaks/misc/register-user-upgrade.psd1:6 deja Run AtlasUserUpgrade."),
    # ===================== Etapa 18 — sección 13 (Seguridad y protección) =========
    # Líneas con efecto real en el pin (medido en /tmp/upstream pin atlas@ec3c4058).
    # Sin estas, el validador marca Absent; con ellas, Mapped correcto.
    (13, "427"): ("winutil:feature:WPFPanelFirewall",
                  "medido en el paso 13: Windows Defender Firewall corresponde a WPFPanelFirewall (firewall.cpl) en config/feature.json:314. Capacidad security.panel.firewall.open (Specified, Safe, Neutral, User)."),
    (13, "428"): ("winutil:feature:WPFPanelSecurity",
                  "medido en el paso 13: Security and Maintenance corresponde a WPFPanelSecurity (wscui.cpl) en config/feature.json:270. Capacidad security.panel.security-maintenance.open (Specified, Safe, Neutral, User)."),
    (13, "429"): ("winutil:tweak:WPFTweaksRestorePoint",
                  "medido en el paso 13: System Restore corresponde a WPFTweaksRestorePoint (config/tweaks.json:893), capacidad updates.system-restore-point.create. Reemplaza el mapeo heredado a WPFToggleLoginBlur, que no corresponde."),
    (13, "435"): ("atlas:toggle:ToggleDefender",
                  "medido en el paso 13: Defender Toggle corresponde a Toggles/Security/ToggleDefender.psd1 (estados Run/Disable/Enable). Capacidades security.defender.disable y security.defender.enable (Specified). Reemplaza el mapeo heredado a un efecto de tests."),
    (13, "436"): ("atlas:toggle:VbsState",
                  "medido en el paso 13: VbsState.psd1:12 Disable y :20 Enable con MachineAction Set-AtlasVbsState y Show-AtlasVbsConfiguration (ConfigVBS.psd1). Capacidades security.vbs.disable/enable (Specified)."),
    (13, "437"): ("atlas:toggle:VbsState",
                  "medido en el paso 13: Core Isolation usa el mismo VbsState.psd1 (VBS incluye Core Isolation/Memory Integrity). Capacidades security.vbs.* (Specified)."),
    (13, "438"): ("atlas:toggle:Mitigations",
                  "medido en el paso 13: Security Mitigations corresponde a Toggles/Security/Mitigations.psd1. Capacidades security.mitigations.* y system.mitigations.disable (3 estados: Disable, WindowsDefault, Enable)."),
    (13, "439"): ("atlas:toggle:FaultTolerantHeap",
                  "medido en el paso 13: FaultTolerantHeap.psd1:8 Disable y :20 Enable."),
    (13, "440"): ("atlas:toggle:SecurityHealthTray",
                  "medido en el paso 13: SecurityHealthTray.psd1 con enable.reg SecurityHealth."),
    (13, "441"): ("atlas:toggle:HideAppBrowserControl",
                  "medido en el paso 13: HideAppBrowserControl.psd1:12 Disable UILockdown=1."),
    (13, "442"): ("atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-remote-assistance.psd1",
                  "medido en el paso 13: disable-remote-assistance.psd1:8-9 fAllowFullControl=0 fAllowToGetHelp=0 + netsh advfirewall group=Remote Assistance enable=no. Capacidad security.remote-assistance.disable (Implemented, 2 registros + 1 comando netsh)."),
    (13, "443"): ("atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/block-anonymous-enum-sam.psd1",
                  "medido en el paso 13: block-anonymous-enum-sam.psd1:8 RestrictAnonymousSAM=1 en HKLM\\SYSTEM\\CurrentControlSet\\Control\\Lsa. Capacidad security.sam-anonymous.block (Implemented)."),
    (13, "444"): ("atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-automatic-restart-signon.psd1",
                  "medido en el paso 13: disable-automatic-restart-signon.psd1:8 DisableAutomaticRestartSignOn=1 en HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System. Capacidad security.autologon-signon.disable (Implemented)."),
    (13, "445"): ("atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/qol/security/disable-uac-secure-desktop.psd1",
                  "medido en el paso 13: disable-uac-secure-desktop.psd1:8 PromptOnSecureDesktop=0 en HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System. Capacidad security.uac.secure-desktop.disable (Implemented, Reduces)."),
    (13, "447"): ("atlas:toggle:SafeMode",
                  "medido en el paso 13: SafeMode toggle con bcdedit /enum {current} y Winlogon Shell + SafeMode.json (SafeMode.ps1:3-6). Capacidad security.recovery.safe-mode (Specified, bcdedit no expresable como BcdPolicy sin lectura)."),
    (13, "448"): ("security.windows-security.configuration",
                  "medido en el paso 13: Windows Security Configuration no tiene definición precisa en el pin; buscado en Toggles/Security/* y Tweaks/security/* sin candidato único. Capacidad security.windows-security.configuration (Specified) documenta la ausencia."),

    (8, "259"): ("atlas:script:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1",
                 "User Shell Refresh es el refresco del shell del usuario: Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1 reinicia el shell en la sesión actual."),
    # ===================== Etapa 19 — sección 11 (Red y Conectividad) =========
    (11, "370"): ("network.dns.servers",
                  "sección 11 red y conectividad: WPFchangedns (config/tweaks.json) y Set-WinUtilDNS.ps1 con config/dns.json; capacidad network.dns.servers (Specified, R1)."),
    (11, "371"): ("repair.dns-benchmark",
                  "sección 11 red y conectividad: Get-WinUtilDNSBenchmark.ps1 mide latencia DNS; capacidad repair.dns-benchmark (sección 14, reutilizada vía DECLARED_SOURCES)."),
    (11, "372"): ("network.ipv6.prefer-ipv4",
                  "sección 11 red y conectividad: WPFTweaksIPv46 escribe DisabledComponents=32 en Tcpip6\\Parameters; capacidad network.ipv6.prefer-ipv4 (Implemented)."),
    (11, "373"): ("network.ipv6.disable",
                  "sección 11 red y conectividad: WPFTweaksDisableIPv6 escribe DisabledComponents=255 y Disable-NetAdapterBinding ms_tcpip6; capacidad network.ipv6.disable (Specified, R1)."),
    (11, "374"): ("network.teredo.disable",
                  "sección 11 red y conectividad: WPFTweaksTeredo escribe DisabledComponents=1 y netsh interface teredo set state disabled; capacidad network.teredo.disable (Specified, R1)."),
    (11, "375"): ("repair.network-configuration-reset",
                  "sección 11 red y conectividad: Invoke-WPFFixesNetwork.ps1 ejecuta netsh winsock reset y netsh int ip reset; capacidad repair.network-configuration-reset (sección 14, reutilizada)."),
    (11, "376"): ("repair.ntp-fix",
                  "sección 11 red y conectividad: Invoke-WPFFixesNTPPool.ps1 configura pool.ntp.org con w32tm; capacidad repair.ntp-fix (sección 14, reutilizada)."),
    (11, "377"): ("repair.winget-reinstall",
                  "sección 11 red y conectividad: Invoke-WPFFixesWinget.ps1 reinstala winget; capacidad repair.winget-reinstall (sección 14, reutilizada)."),
    (11, "379"): ("network.panel.connections",
                  "sección 11 red y conectividad: WPFPanelNetwork abre ncpa.cpl; capacidad network.panel.connections (Specified, panel)."),
    (11, "380"): ("network.ssh-server.enable",
                  "sección 11 red y conectividad: WPFWinUtilSSHServer e Invoke-WinUtilSSHServer.ps1 instalan OpenSSH.Server y abren puerto 22; capacidad network.ssh-server.enable (Specified, R1)."),
    (11, "382"): ("repair.network-adapter-defaults",
                  "sección 11 red y conectividad: DefaultAtlasNetwork.ps1 y Atlas.Network/Domain/Defaults.ps1 aplican valores predeterminados a adaptadores; capacidad repair.network-adapter-defaults (sección 14, reutilizada)."),
    (11, "383"): ("network.llmnr.disable",
                  "sección 11 red y conectividad: disable-llmnr.psd1 escribe EnableMulticast=0 en DNSClient; capacidad network.llmnr.disable (Implemented)."),
    (11, "384"): ("network.smb.bandwidth-throttling.disable",
                  "sección 11 red y conectividad: disable-smb-bandwidth-throttling.psd1 escribe DisableBandwidthThrottling=1 en LanmanWorkstation\\Parameters; capacidad network.smb.bandwidth-throttling.disable (Implemented)."),
    (11, "385"): ("network.smb.anonymous-access.restrict",
                  "sección 11 red y conectividad: restrict-anonymous-access.psd1 escribe RestrictNullSessAccess=1 en LanManServer\\Parameters; capacidad network.smb.anonymous-access.restrict (Implemented)."),
    (11, "386"): ("network.smb.anonymous-enumeration.restrict",
                  "sección 11 red y conectividad: restrict-anonymous-enumeration.psd1 escribe RestrictAnonymous=1 en Lsa; capacidad network.smb.anonymous-enumeration.restrict (Implemented)."),
    (11, "387"): ("network.file-sharing",
                  "sección 11 red y conectividad: FileSharing.psd1 y FileSharing.ps1 modifican bindings y NetBT por interfaz; capacidad network.file-sharing (Specified, R1)."),
    (11, "388"): ("services.atlas.networkdiscovery",
                  "sección 11 red y conectividad: NetworkDiscovery.psd1 gestiona fdPHost/FDResPub/lmhosts/SSDPSRV; capacidad services.atlas.networkdiscovery (sección 4, reutilizada)."),
    (11, "389"): ("services.atlas.lanmanworkstation",
                  "sección 11 red y conectividad: LanmanWorkstation.psd1 gestiona KSecPkg/LanmanServer/LanmanWorkstation/mrxsmb; capacidad services.atlas.lanmanworkstation (sección 4, reutilizada)."),
    (11, "390"): ("repair.network-adapter-defaults",
                  "sección 11 red y conectividad: DefaultAtlasNetwork (Windows Default) restablece pilas y dispositivos; capacidad repair.network-adapter-defaults (sección 14, reutilizada)."),
    (11, "391"): ("repair.network-adapter-defaults",
                  "sección 11 red y conectividad: Windows Default Network es el inverso explícito del modo Atlas; capacidad repair.network-adapter-defaults (sección 14, reutilizada)."),
    # ===================== Etapa 20 — sección 5 (Optimización de CPU y Rendimiento) =========
    (5, "148"): ("services.winutil.svchostsplit",
                  "sección 5 optimización de CPU y rendimiento: WPFTweaksSvcHostSplitting (config/tweaks.json:180) escribe SvcHostSplitThresholdInKB; capacidad services.winutil.svchostsplit (sección 4, reutilizada, Specified)."),
    (5, "149"): ("power.ultimate-performance.enable",
                  "sección 5 optimización de CPU y rendimiento: WPFAddUltPerf agrega plan Ultimate Performance; capacidad power.ultimate-performance.enable (sección 8, reutilizada)."),
    (5, "150"): ("power.ultimate-performance.disable",
                  "sección 5 optimización de CPU y rendimiento: WPFRemoveUltPerf quita plan Ultimate Performance; capacidad power.ultimate-performance.disable (sección 8, reutilizada)."),
    (5, "151"): ("system.game-mode.enable",
                  "sección 5 optimización de CPU y rendimiento: WPFToggleGameMode (config/tweaks.json) activa modo juego; capacidad system.game-mode.enable (sección 9, reutilizada)."),
    (5, "152"): ("graphics.mpo.enable|graphics.mpo.disable-compat|graphics.mpo.disable-full",
                  "sección 5 optimización de CPU y rendimiento: WPFMultiplaneOverlay en config/tweaks.json con 3 estados (Enabled, Disabled Compatibility, Fully Disabled); capacidades graphics.mpo.* (Implemented, sección 5)."),
    (5, "153"): ("performance.visual-effects.best-performance",
                  "sección 5 optimización de CPU y rendimiento: WPFTweaksDisplay (config/tweaks.json) aplica 10 valores + UserPreferencesMask binario; capacidad performance.visual-effects.best-performance (Implemented, sección 5)."),
    (5, "154"): ("power.panel.power-options|power.hibernation.disable|power.hibernation.enable",
                  "sección 5 optimización de CPU y rendimiento: WPFPanelPower abre powercfg.cpl y WPFTweaksHiber/Hibernation.psd1 gestionan hibernación; capacidades power.panel.power-options, power.hibernation.* (Specified, sección 5)."),
    (5, "155"): ("ui.taskbar.end-task",
                  "sección 5 optimización de CPU y rendimiento: WPFTweaksEndTaskOnTaskbar activa finalizar tarea con clic derecho; capacidad ui.taskbar.end-task (sección 10, reutilizada)."),
    (5, "157"): ("performance.cpu-idle.disable|performance.cpu-idle.enable|performance.cpu-idle.context-menu-add|performance.cpu-idle.context-menu-remove",
                  "sección 5 optimización de CPU y rendimiento: CpuIdle.psd1/CpuIdle.ps1 con powercfg sub_processor 5d76a2ca-e8c0-402f-a133-2158492d58ad y CpuIdleContextMenu.psd1; capacidades performance.cpu-idle.* (Specified, sección 5, corrige falso positivo del paso 4e)."),
    (5, "158"): ("power.saving.disable|power.saving.enable",
                  "sección 5 optimización de CPU y rendimiento: PowerSaving.psd1/PowerSaving.ps1 con Set-AtlasPowerSavingState y docs/power-saving-policy.md; capacidades power.saving.* (Specified, sección 5, corrige falso positivo del paso 4e)."),
    (5, "159"): ("performance.mmcss.responsiveness",
                  "sección 5 optimización de CPU y rendimiento: config-mmcss.psd1 escribe SystemResponsiveness=10; capacidad performance.mmcss.responsiveness (Implemented, sección 5)."),
    (5, "160"): ("performance.priority-separation.foreground",
                  "sección 5 optimización de CPU y rendimiento: win32-priority-separation.psd1 escribe Win32PrioritySeparation=38; capacidad performance.priority-separation.foreground (Implemented, sección 5)."),
    (5, "161"): ("performance.svchost-split.disable",
                  "sección 5 optimización de CPU y rendimiento: disable-service-host-split.psd1/.ps1 marca SvcHostSplitDisable=1 en servicios svchost; capacidad performance.svchost-split.disable (Specified, sección 5)."),
    (5, "162"): ("performance.ntfs.optimize",
                  "sección 5 optimización de CPU y rendimiento: optimize-ntfs.psd1 ejecuta fsutil disablelastaccess 1 y 8dot3name 1; capacidad performance.ntfs.optimize (Specified, sección 5)."),
    (5, "163"): ("performance.maintenance.no-wake",
                  "sección 5 optimización de CPU y rendimiento: config-automatic-maintenance.psd1 escribe WakeUp=0; capacidad performance.maintenance.no-wake (Implemented, sección 5)."),
    (5, "164"): ("security.fth.disable|security.fth.enable",
                  "sección 5 optimización de CPU y rendimiento: Disable Fault Tolerant Heap en Atlas; capacidades security.fth.* (sección 13, reutilizadas)."),
    (5, "165"): ("power.sleep-study.disable|power.sleep-study.enable",
                  "sección 5 optimización de CPU y rendimiento: disable-sleep-study.psd1 y SleepStudy.psd1/.ps1 con wevtutil y tarea AnalyzeSystem; capacidades power.sleep-study.* (Specified, sección 5)."),
    (5, "166"): ("performance.timer-resolution.enable|performance.timer-resolution.disable",
                  "sección 5 optimización de CPU y rendimiento: TimerResolution.psd1/.ps1 con GlobalTimerResolutionRequests y tarea Force Timer Resolution; capacidades performance.timer-resolution.* (Specified, sección 5)."),
    (5, "167"): ("performance.run-with-priority.add|performance.run-with-priority.remove",
                  "sección 5 optimización de CPU y rendimiento: RunWithPriority.psd1/.ps1 con submenú exefile Shell Priority; capacidades performance.run-with-priority.* (Specified, sección 5)."),
    (5, "168"): ("performance.background-apps.disable|performance.background-apps.enable|performance.background-apps.disable-winutil",
                  "sección 5 optimización de CPU y rendimiento: disable-background-apps.psd1 y BackgroundApps.psd1 con GlobalUserDisabled y BackgroundAppGlobalToggle; capacidades performance.background-apps.* (Implemented, sección 5)."),
    (5, "169"): ("performance.game-bar.disable",
                  "sección 5 optimización de CPU y rendimiento: disable-game-bar.psd1 con 8 valores GameDVR; capacidad performance.game-bar.disable (Implemented, sección 5)."),
    (5, "170"): ("performance.fso-game-bar.disable|performance.fso-game-bar.enable",
                  "sección 5 optimización de CPU y rendimiento: FSOGameBar.psd1/.ps1 con 15 registros y Appx xboxgamingoverlay; capacidades performance.fso-game-bar.* (Specified, sección 5)."),
    (5, "171"): ("power.fast-startup.disable|power.plan-file-association.add",
                  "sección 5 optimización de CPU y rendimiento: set-power-settings.psd1 con HiberbootEnabled=0 e import-power-plan.psd1 con .pow; capacidades power.fast-startup.disable, power.plan-file-association.add (Implemented/Specified, sección 5, corrige falso positivo del paso 4e)."),
    (5, "172"): ("performance.search-power-modes.respect",
                  "sección 5 optimización de CPU y rendimiento: respect-power-modes-search.psd1 escribe RespectPowerModes=1; capacidad performance.search-power-modes.respect (Implemented, sección 5, corrige falso positivo del paso 4e)."),
    (5, "173"): ("performance.folder-discovery.disable",
                  "sección 5 optimización de CPU y rendimiento: disable-auto-folder-discovery.psd1 con DeleteKey Bags y FolderType NotSpecified; capacidad performance.folder-discovery.disable (Implemented, sección 5, corrige falso positivo del paso 4e)."),
    # ===================== Etapa 21 — sección 7 (Memoria y Aplicaciones en Segundo Plano) =========
    (7, "211"): ("winutil:tweak:WPFTweaksWidget",
                  "línea 211 Widgets — Remove del bloque WinUtil: WPFTweaksWidget en config/tweaks.json:61 elimina Microsoft.WidgetsPlatformRuntime y MicrosoftWindows.Client.WebExperience; capacidad debloat.widgets.remove (Specified)"),
    (7, "212"): ("winutil:tweak:WPFTweaksConsumerFeatures",
                  "línea 212 Consumer Features — Disable del bloque WinUtil: WPFTweaksConsumerFeatures en config/tweaks.json:444 cubierto por debloat.content.delivery (Specified)"),
    (7, "215"): ("winutil:tweak:WPFTweaksServices",
                  "línea 215 Service Management del bloque WinUtil: WPFTweaksServices en config/tweaks.json:146 cubierto por services.winutil.* (5 servicios, Specified)"),
    (7, "218"): ("atlas:toggle:BackgroundApps",
                  "línea 218 Background Apps del bloque AtlasOS: atlas:toggle:BackgroundApps en Toggles/General; capacidades performance.background-apps.* (Implemented)"),
    (7, "219"): ("atlas:toggle:CpuIdle|atlas:toggle:CpuIdleContextMenu",
                  "medido en la Etapa 21: el pin implementa CPU Idle en Toggles/General/CpuIdle.psd1 y "
                  "CpuIdleContextMenu.psd1; las capacidades performance.cpu-idle.* (sección 5) lo declaran. "
                  "Corrige mapeo del paso 4e a tests/Atlas.InstallState.Tests.ps1 que no es producto."),
    (7, "220"): ("atlas:toggle:SleepStudy",
                  "línea 220 Sleep Study del bloque AtlasOS: atlas:toggle:SleepStudy en Toggles/General; capacidades power.sleep-study.* (Specified)"),
    (7, "221"): ("atlas:toggle:AppStoreArchiving",
                  "medido en la Etapa 21: el pin implementa App Store Archiving en "
                  "Toggles/General/AppStoreArchiving.psd1 (AllowAutomaticAppArchiving DWord 0/1 en "
                  "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Appx); las capacidades "
                  "background.store-archiving.disable/enable lo declaran. Falso negativo del paso 4e."),
    (7, "222"): ("atlas:manifest:performance/config-automatic-maintenance",
                  "línea 222 Automatic Maintenance del bloque AtlasOS: atlas:manifest:performance/config-automatic-maintenance en Scripts/Tweaks/performance/config-automatic-maintenance.psd1; capacidad performance.maintenance.no-wake (Implemented)"),
    (7, "223"): ("winutil:tweak:WPFTweaksDisableSearchIndexing|atlas:toggle:Indexing",
                  "línea 223 Windows Search Indexing: winutil:tweak:WPFTweaksDisableSearchIndexing y atlas:toggle:Indexing en Toggles/General/Indexing.psd1; capacidades system.search-indexing.disable y background.search-indexing.*"),
    (7, "224"): ("atlas:manifest:performance/system/disable-service-host-split",
                  "línea 224 Service Host Splitting del bloque AtlasOS: atlas:manifest:performance/system/disable-service-host-split en Scripts/Tweaks/performance/system/disable-service-host-split.psd1; capacidad performance.svchost-split.disable (Specified)"),
    (7, "225"): ("atlas:manifest:debloat/disable-scheduled-tasks",
                  "línea 225 Scheduled Tasks seleccionadas del bloque AtlasOS: atlas:manifest:debloat/disable-scheduled-tasks en Scripts/Tweaks/debloat/disable-scheduled-tasks.psd1; capacidad privacy.ceip.tasks (Implemented, CITA_MANIFIESTO)"),
    (7, "226"): ("atlas:manifest:qol/startup-shutdown/disable-startup-delay",
                  "línea 226 Startup Delay del bloque AtlasOS: atlas:manifest:qol/startup-shutdown/disable-startup-delay en Scripts/Tweaks/qol/startup-shutdown/disable-startup-delay.psd1; capacidad startup.startup-delay.disable (Implemented)"),
    # ===================== Etapa 22 — sección 6 (Optimización Gaming) =========
    (6, "178"): ("winutil:tweak:WPFMultiplaneOverlay",
                  "línea 178 MPO del bloque WinUtil: winutil:tweak:WPFMultiplaneOverlay en config/tweaks.json con 3 estados (Enabled, Disabled Compatibility, Fully Disabled); capacidades graphics.mpo.disable-compat, graphics.mpo.disable-full, graphics.mpo.enable (Implemented, sección 5)"),
    (6, "180"): ("winutil:tweak:WPFTweaksDisplay",
                  "línea 180 Visual Effects del bloque WinUtil: winutil:tweak:WPFTweaksDisplay en config/tweaks.json aplica 10 valores + UserPreferencesMask; capacidad performance.visual-effects.best-performance (Implemented, sección 5)"),
    (6, "181"): ("winutil:tweak:WPFTweaksSvcHostSplitting",
                  "línea 181 Service Host Splitting del bloque WinUtil: winutil:tweak:WPFTweaksSvcHostSplitting en config/tweaks.json:180 escribe SvcHostSplitThresholdInKB; capacidad services.winutil.svchostsplit (Specified, sección 4)"),
    (6, "184"): ("atlas:toggle:FSOGameBar",
                  "línea 184 Fullscreen Optimizations del bloque AtlasOS: atlas:toggle:FSOGameBar en Toggles/Gaming/FSOGameBar.psd1/.ps1 con 15 registros y Appx xboxgamingoverlay; capacidades performance.fso-game-bar.disable, performance.fso-game-bar.enable (Specified, sección 5)"),
    (6, "185"): ("atlas:manifest:performance/disable-game-bar",
                  "línea 185 Game Bar del bloque AtlasOS: atlas:manifest:performance/disable-game-bar en Scripts/Tweaks/performance/disable-game-bar.psd1 con GameDVR_Enabled=0, AppCaptureEnabled=0 y AllowGameDVR=0; capacidad performance.game-bar.disable (Implemented, sección 5)"),
    (6, "186"): ("atlas:manifest:performance/disable-game-bar|atlas:toggle:FSOGameBar",
                  "línea 186 Game DVR del bloque AtlasOS: atlas:manifest:performance/disable-game-bar en Scripts/Tweaks/performance/disable-game-bar.psd1 escribe GameDVR_Enabled=0, AppCaptureEnabled=0 y AllowGameDVR=0 y atlas:toggle:FSOGameBar en Toggles/Gaming/FSOGameBar.psd1; capacidades performance.game-bar.disable y performance.fso-game-bar.* (disable-game-bar.psd1 y FSOGameBar.psd1, sección 5)"),
    (6, "187"): ("atlas:toggle:CpuIdle|atlas:toggle:CpuIdleContextMenu",
                  "línea 187 CPU Idle del bloque AtlasOS: atlas:toggle:CpuIdle en Toggles/General/CpuIdle.psd1 y atlas:toggle:CpuIdleContextMenu en Toggles/General/CpuIdleContextMenu.psd1; capacidades performance.cpu-idle.disable, performance.cpu-idle.enable, performance.cpu-idle.context-menu-add, performance.cpu-idle.context-menu-remove (Specified, sección 5). Corrige el mapeo al test Atlas.InstallState.Tests.ps1"),
    (6, "188"): ("atlas:toggle:TimerResolution",
                  "línea 188 Timer Resolution del bloque AtlasOS: atlas:toggle:TimerResolution en Toggles/Gaming/TimerResolution.psd1/.ps1 con GlobalTimerResolutionRequests; capacidades performance.timer-resolution.disable, performance.timer-resolution.enable (Specified, sección 5)"),
    (6, "189"): ("atlas:manifest:performance/config-mmcss",
                  "línea 189 MMCSS del bloque AtlasOS: atlas:manifest:performance/config-mmcss en Scripts/Tweaks/performance/config-mmcss.psd1 escribe SystemResponsiveness=10; capacidad performance.mmcss.responsiveness (Implemented, sección 5)"),
    (6, "190"): ("atlas:manifest:performance/system/win32-priority-separation|atlas:toggle:RunWithPriority",
                  "línea 190 Process Priority del bloque AtlasOS: atlas:manifest:performance/system/win32-priority-separation en Scripts/Tweaks/performance/system/win32-priority-separation.psd1 escribe Win32PrioritySeparation=38 y atlas:toggle:RunWithPriority en Toggles/General/RunWithPriority.psd1 con submenú exefile; capacidades performance.priority-separation.foreground y performance.run-with-priority.add, performance.run-with-priority.remove (Implemented/Specified, sección 5)"),
    (6, "191"): ("atlas:toggle:PowerSaving",
                  "línea 191 Power Saving del bloque AtlasOS: atlas:toggle:PowerSaving en Toggles/Power/PowerSaving.psd1/.ps1 con Set-AtlasPowerSavingState; capacidades power.saving.disable, power.saving.enable (Specified, sección 5). Corrige el mapeo a WPFToggleS3Sleep, que es de WinUtil"),
    (6, "192"): ("atlas:toggle:BackgroundApps",
                  "línea 192 Windows Background Apps del bloque AtlasOS: atlas:toggle:BackgroundApps en Toggles/General/BackgroundApps.psd1; capacidades performance.background-apps.disable, performance.background-apps.enable, performance.background-apps.disable-winutil (Implemented, sección 5)"),
    (6, "193"): ("atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/AutoGpuAffinity.url|atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/GoInterruptPolicy.url|atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/Interrupt Affinity Tool.url|atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/MSI Utility V3.url",
                  "línea 193 Driver Configuration del bloque AtlasOS: 4 accesos directos .url en package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/ (AutoGpuAffinity.url, GoInterruptPolicy.url, Interrupt Affinity Tool.url, MSI Utility V3.url) con URLs a herramientas de terceros; capacidad gaming.driver-tools.links (Specified, sección 6)"),
    (6, "194"): ("atlas:toggle:NVidiaDisplayContainer|atlas:toggle:NVidiaDisplayContainerContextMenu",
                  "línea 194 NVIDIA Display Container del bloque AtlasOS: atlas:toggle:NVidiaDisplayContainer en Toggles/Services/NVidiaDisplayContainer.psd1 y atlas:toggle:NVidiaDisplayContainerContextMenu en Context Menu; capacidad services.atlas.nvidiadisplaycontainer (Specified, sección 4)"),
    (6, "195"): ("atlas:toggle:ProcessExplorer",
                  "línea 195 Process Explorer del bloque AtlasOS: atlas:toggle:ProcessExplorer en Toggles/Advanced/ProcessExplorer.psd1 con Enable/Disable y MachineAction Install-AtlasProcessExplorer/Uninstall-AtlasProcessExplorer; capacidad repair.process-explorer-install-removal (Specified, sección 14). Caso (c) aplicado: la provenance original citaba atlas:effect:ProcessExplorer-Package.ps1 sin toggle; se agregó atlas:toggle:ProcessExplorer a los ledger_refs"),

}

# Confianza corregida en la etapa 19: la línea 448 no tiene definición precisa
# en el pin (ver nota en MAPPED_OVERRIDES) y debe quedar en "media".
CONFIDENCE_OVERRIDES: dict[tuple[int, str], str] = {
    (13, "448"): "media",
    (7, "216"): "media",
    (6, "190"): "media",
}

# Lineas que el paso 4e dejo en `Mapped` por la regla R3 y que en el pin NO tienen
# el efecto que anuncia la linea. Se corrigen a `Absent-At-Pin`, con la medicion.
ABSENT_OVERRIDES: dict[tuple[int, str], str] = {
    # Seccion 4, linea 144 "Reset Services." (bloque AtlasOS).
    (4, "144"): ("medido en el paso 7: el pin tiene Defaults.ps1 en Atlas.Network/Domain "
                 "(Invoke-AtlasWindowsNetworkDefault) pero es un script de restablecimiento de red, "
                 "no un toggle de servicios con el efecto que anuncia la linea. "
                 "El mapped_id que puso el paso 4e (regla R3 contra tests de Atlas) no es producto. (REQ-002)"),
    # Sección 12, líneas sin evidencia en los pins WinUtil ni Atlas.
    (12, "401"): ("medido en el paso 12 (2B): grep vacío para 'Windows Update "
                  "Configuration' en los pins WinUtil y Atlas; sin candidato en los ledgers "
                  "y no es requisito EVO."),
    (12, "403"): ("medido en el paso 12 (2B): grep vacío para 'Update Troubleshooting' "
                  "en los pins WinUtil y Atlas; sin candidato en los ledgers "
                  "y no es requisito EVO."),
    # ===================== Sección 13 — líneas sin evidencia en pin (paso 13) ===
    (13, "431"): ("No hay un ítem llamado Windows Recovery. El único ítem de recuperación del pin es Legacy F8 Boot Recovery (config/feature.json:96-117), ya asignado a la línea 254 (sección 8); no se duplica."),
    (13, "446"): ("buscado reagentc, winre, rstrui y 'recovery environment' en winutil/config, winutil/functions y atlas/package; no hay operación de WinRE; los otros resultados de 'recovery' son Legacy F8 Boot Recovery (sección 8) y el archivo de recuperación de SafeMode (línea 447). No se mapea sin evidencia."),
    # ===================== Etapa 19 — sección 11 (Red y Conectividad) =========
    (11, "378"): ("Sin ítem equivalente en el pin: se buscó Troubleshoot en config/feature.json, config/tweaks.json y functions/ del pin WinUtil; los ítems de red del pin son Reset (WPFFixesNetwork), WinGet (WPFFixesWinget), NTP (WPFFixesNTPPool), panel (WPFPanelNetwork) y SSH (WPFWinUtilSSHServer)."),
    (11, "392"): ("El pin no tiene un ítem de actualización de drivers de red: el único ítem de drivers es el toggle genérico de AtlasOS en package/Executables/AtlasModules/Toggles/General/UpdateDrivers.psd1 más Scripts/Operations/Update-Drivers.ps1, que no es específico de red."),
    (11, "393"): ("Sin ítem con ese nombre ni con efecto equivalente: los ajustes de red del pin están individualizados (LLMNR, SMB, uso compartido, descubrimiento, adaptadores, Lanman) y se declaran en las líneas 382 a 391 de esta sección."),
    (11, "394"): ("Sin ítem de compatibilidad de hotspot: la búsqueda de hotspot, tethering, icssvc y MobileHotspot no tiene coincidencias en todo AtlasModules del pin."),
    # ===================== Etapa 9C — sección 14 (Reparación y Diagnóstico) ====
        (7, "227"): ("búsqueda en todo el pin de Atlas sin coincidencias (TOTAL = 17) para Application Startup Configuration: ninguna de las 17 coincidencias de regex startup|StartupApproved|CurrentVersion\\Run en Atlas corresponde a configuración de aplicaciones al inicio del usuario",
                  "medido en P21-3 2h: búsqueda exhaustiva en pin Atlas con regex CurrentVersion\\Run|StartupApproved|startup = 17 coincidencias (6 en Initialize-NewUser, etc.) pero ninguna es configuración de aplicaciones al inicio del usuario (ver 2h walk)"),
    # Líneas sin efecto real en el pin (medido en Etapa 9C con greps reales):
}


def read_tsv(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def probes() -> dict[str, dict]:
    out = {}
    for r in read_tsv(ROOT / "docs" / "inventory-recon" / "seccion16-17-probe.tsv"):
        out[r["item"].strip().lower()] = r
    return out


def apps_in_text(texto: str, index) -> list[str]:
    """`item_id` de winutil-apps cuyo nombre de producto aparece en el texto.

    Exige >= 4 caracteres para no casar 'go' o 'cc'. Devuelve como maximo 5,
    ordenados por longitud descendente (el nombre mas especifico gana).
    """
    n = bc.norm(texto)
    hits = []
    for item_id, norm_label, label in index:
        if len(norm_label) < 4:
            continue
        if re.search(rf"(?<![a-z0-9]){re.escape(norm_label)}(?![a-z0-9])", n):
            hits.append((len(norm_label), item_id))
    hits.sort(reverse=True)
    return [i for _, i in hits][:5]


S17_HEADERS = {"Funcionalidad", "WinUtil", "AtlasOS",
               "También hay funcionalidades que no son optimizaciones directas, "
               "pero forman parte de las herramientas que debemos estudiar."}


def is_s17_header(texto: str) -> bool:
    return texto.strip().rstrip(".") in {h.rstrip(".") for h in S17_HEADERS}


def s17_label_status(feature: str) -> str:
    n = bc.norm(feature)
    for kw in ("creacion de usb", "instalacion de iso", "perfiles y presets"):
        if kw in n:
            return "Absent-At-Pin"
    return "EVO-Exclusive"


def s17_label_reason(feature: str) -> str:
    if s17_label_status(feature) == "Absent-At-Pin":
        return ("el pin no tiene creador de USB ni motor de ISO propio; "
                "EVO lo implementa de forma nativa")
    return "requisito transversal del responsable, lo asume EVO"


def s17_match(feature: str, file_index) -> tuple[list[str], str]:
    """Busca la fila de la seccion 17 en los ficheros de Atlas.

    Se compara el nombre de la funcionalidad con el nombre del fichero
    (sin extension) y con la ruta. Devuelve (ids, motivo).
    """
    n = bc.norm(feature)
    hits: list[tuple[int, str]] = []
    for item_id, norm_path, fname in file_index:
        stem = bc.norm(fname.rsplit(".", 1)[0])
        if not stem or len(stem) < 3:
            continue
        # Solo se acepta que el nombre del fichero CONTENGA el nombre de la
        # funcionalidad (nunca al reves: 'iso' dentro de 'instalacion de iso'
        # casaba con iso.rs) y con al menos 5 caracteres.
        if stem == n or (len(n) >= 5 and len(stem) >= 5 and n in stem):
            hits.append((len(stem), item_id))
    hits.sort(reverse=True)
    ids = []
    for _, i in hits:
        if i not in ids:
            ids.append(i)
    if ids:
        return ids, f"fichero de Atlas con nombre coincidente ('{feature}')"
    return [], ""


def service_index() -> dict[str, str]:
    """nombre de servicio normalizado -> item_id de la operacion que lo toca."""
    out: dict[str, str] = {}
    for r in read_tsv(LEDGER / "winutil-tweak-ops.tsv"):
        if r["kind"] == "service" and r["name"]:
            out.setdefault(bc.norm(r["name"]), r["item_id"])
    for r in read_tsv(LEDGER / "atlas-tweak-ops.tsv"):
        if r["value_name"]:
            out.setdefault(bc.norm(r["value_name"]), r["item_id"])
    return out


# --------------------------------------------------------------------- E1
def informative(seccion: int, texto: str, bucket: str) -> str | None:
    s = texto.strip()
    if s in MODE_HEADERS:
        return "encabezado de modo (WinUtil/AtlasOS) de la tabla aplanada"
    if ci.is_note(s):
        return "nota metodologica (regla d del conteo)"
    if s.startswith("Fuentes de arquitectura"):
        return "fuente citada, no una capacidad"
    if s == "GitHub+1":
        return "referencia bibliografica, no una capacidad"
    if seccion == 17 and len(s.split()) <= 4 and not s.endswith("."):
        return "cabecera de tabla aplanada de la seccion 17"
    return None


# --------------------------------------------------------------------- E3
def absent_probe(texto: str, prb: dict[str, dict]) -> str | None:
    n = bc.norm(texto)
    for item, r in prb.items():
        if n == bc.norm(item) or (len(n) > 8 and bc.norm(item).startswith(n)):
            if "dudoso" in r["patron"] or int(r["atlas_ficheros"]) == 0:
                return (f"sonda '{r['item']}': atlas={r['atlas_ficheros']}, "
                        f"winutil={r['winutil_ficheros']}"
                        + (", patron dudoso" if "dudoso" in r["patron"] else ""))
            return None
    for kw in ABSENT_KEYWORDS:
        if kw in n:
            return f"'{kw}' no existe como codigo ejecutable en el pin"
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--md", type=Path, default=ci.DEFAULT_MD)
    ap.add_argument("--tsv", type=Path, default=OUT_TSV)
    ap.add_argument("--report", type=Path, default=OUT_MD)
    ap.add_argument("--check", action="store_true",
                    help="compara TSV e informe generados con los archivos existentes")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    sections, body_start = ci.parse(args.md)
    raw = args.md.read_text(encoding="utf-8").splitlines()

    # linea -> seccion y bucket declarado (mismo criterio que count_inventory)
    sec_at: dict[int, int] = {}
    for s in sections:
        sec_at[s["linea"]] = s["numero"]

    sources = bc.load_sources()
    targets = bc.effect_targets()
    df = bc.token_df(sources)
    prb = probes()
    apps_index = [(r["item_id"], bc.norm(r["label"]), r["label"])
                  for r in read_tsv(LEDGER / "winutil-apps.tsv")]
    # claves de servicio / claves de registro del inventario que si existen en el pin
    svc_ids = service_index()
    file_index = [(r["item_id"], bc.norm(r["source_ref"]),
                   r["source_ref"].rsplit("/", 1)[-1]) for r in
                  read_tsv(LEDGER / "atlas-files.tsv")]
    known_text: set[str] = set()

    # ids validos por ledger de origen
    valid_ids: dict[str, set[str]] = {
        "winutil-items": {r["item_id"] for r in read_tsv(LEDGER / "winutil-items.tsv")},
        "winutil-apps": {r["item_id"] for r in read_tsv(LEDGER / "winutil-apps.tsv")},
        "atlas-toggles": {r["item_id"] for r in read_tsv(LEDGER / "atlas-toggles.tsv")},
        "atlas-manifest": {r["item_id"] for r in read_tsv(LEDGER / "atlas-manifest.tsv")},
        "atlas-effects": {r["item_id"] for r in read_tsv(LEDGER / "atlas-effects.tsv")},
        "winutil-tweak-ops": {r["item_id"] for r in read_tsv(LEDGER / "winutil-tweak-ops.tsv")},
    }
    all_valid = set().union(*valid_ids.values())

    rows: list[dict] = []
    cur_sec: int | None = None
    bucket = "general"
    in_evo = False
    s17_row: str | None = None
    prev_text: str | None = None
    sec_iter = iter(sections)
    nxt = next(sec_iter, None)

    for idx, line in enumerate(raw[body_start:], start=body_start + 1):
        prev_text = raw[idx - 2].strip() if idx >= 2 else None
        if nxt is not None and idx == nxt["linea"]:
            cur_sec = nxt["numero"]
            title = nxt["titulo"]
            bucket = "general"
            in_evo = False
            nxt = next(sec_iter, None)
            # Los encabezados de seccion NO son lineas del conteo (588 excluye
            # encabezados): se usan solo para saber en que seccion estamos.
            continue
        if cur_sec is None or not line.strip():
            continue

        texto = html.unescape(line).strip()

        # bloque EVO
        if EVO_START.match(texto):
            in_evo = True
        elif EVO_STOP.match(texto):
            in_evo = False

        # fuente declarada (reglas d y e del conteo)
        if ci.NO_MODE_SECTION_TITLE == sections[cur_sec - 1]["titulo"] or ci.is_note(texto):
            fuente = "general"
        else:
            nb = ci.bucket_of(texto)
            if nb:
                bucket = nb
            fuente = bucket

        # --- E0 tabla aplanada de la seccion 17: cada fila de datos es un
        # requisito del responsable, no una cabecera. Se resuelve por su celda
        # "Funcionalidad".
        if cur_sec == 17:
            if is_s17_header(texto):
                rows.append({
                    "seccion": 17, "linea": idx, "fuente_declarada": "general",
                    "texto": texto[:bc.TEXTO_MAX], "status": "Informative-Header",
                    "mapped_ids": "", "confidence": "alta",
                    "rationale": "cabecera o nota de la tabla aplanada de la seccion 17",
                })
                continue
            if not s17_row:
                s17_row = texto
                rows.append({
                    "seccion": 17, "linea": idx, "fuente_declarada": "general",
                    "texto": texto[:bc.TEXTO_MAX],
                    "status": s17_label_status(texto),
                    "mapped_ids": "", "confidence": "media",
                    "rationale": ("celda 'Funcionalidad' de la tabla: %s"
                                  % s17_label_reason(texto)),
                })
                continue
            # el resto de celdas de la fila (Sí / No / columnas de modo)
            if bc.norm(texto) == "no como motor propio":
                rows.append({
                    "seccion": 17, "linea": idx, "fuente_declarada": "general",
                    "texto": texto[:bc.TEXTO_MAX], "status": "Absent-At-Pin",
                    "mapped_ids": "", "confidence": "alta",
                    "rationale": ("fila '%s': Atlas declara TrustedInstaller, pero en el "
                                  "pin no hay motor propio reutilizable" % s17_row),
                })
                continue
            if bc.norm(texto) in ("si", "no") or texto in MODE_HEADERS:
                rows.append({
                    "seccion": 17, "linea": idx, "fuente_declarada": "general",
                    "texto": texto[:bc.TEXTO_MAX], "status": "Informative-Header",
                    "mapped_ids": "", "confidence": "alta",
                    "rationale": ("celda de columna (WinUtil/AtlasOS) de la fila "
                                  "'%s'; no es una operacion atomica" % s17_row),
                })
                continue
            s17_ids, s17_why = s17_match(s17_row, file_index)
            rows.append({
                "seccion": 17, "linea": idx, "fuente_declarada": "general",
                "texto": texto[:bc.TEXTO_MAX],
                "status": "Mapped" if s17_ids else "EVO-Exclusive",
                "mapped_ids": "|".join(s17_ids[:5]), "confidence": "media" if s17_ids else "baja",
                "rationale": (s17_why if s17_ids else
                              "fila de la tabla de la seccion 17 sin implementacion "
                              "en el pin: la asume EVO"),
            })
            continue

        # --- E0 correcciones medidas del paso 10 (lineas que el pin NO implementa)
        rejected = ABSENT_OVERRIDES.get((cur_sec, str(idx)))
        if rejected:
            rows.append({
                "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
                "texto": texto[:bc.TEXTO_MAX], "status": "Absent-At-Pin",
                "mapped_ids": "", "confidence": "alta", "rationale": rejected,
            })
            continue

        # --- E0 correcciones medidas del paso 9 (antes de cualquier heuristica)
        forced = MAPPED_OVERRIDES.get((cur_sec, str(idx)))
        if forced:
            conf = CONFIDENCE_OVERRIDES.get((cur_sec, str(idx)), "alta")
            rows.append({
                "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
                "texto": texto[:bc.TEXTO_MAX], "status": "Mapped",
                "mapped_ids": forced[0], "confidence": conf,
                "rationale": forced[1],
            })
            continue

        # --- E1 informativos
        why = informative(cur_sec, texto, fuente)
        if why:
            rows.append({
                "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
                "texto": texto[:bc.TEXTO_MAX], "status": "Informative-Header",
                "mapped_ids": "", "confidence": "alta", "rationale": why,
            })
            continue

        # --- E2 EVO
        if in_evo or fuente == "evo":
            evo_map = {229: "memory.ram.scan", 230: "memory.ram.ranking", 231: "memory.processes.detect-unneeded", 232: "memory.processes.detect-resident", 233: "memory.startup-apps.manage", 234: "memory.background-apps.manage", 235: "memory.ram.release", 236: "memory.ram.gaming-prepare", 237: "memory.session.restore", 197: "gaming.prepare.auto", 198: "gaming.profile.enable", 199: "gaming.game.detect", 200: "gaming.secondary-apps.reduce", 201: "gaming.background-processes.control", 202: "gaming.services.suspend", 203: "gaming.session.restore", 204: "gaming.profile.per-game", 205: "gaming.fps.log", 206: "gaming.fps.compare"}
            if idx == 198:
                suffix = "; capacidad gaming.profile.enable (Specified), gaming.profile.disable (Specified)"
            else:
                suffix = f"; capacidad {evo_map[idx]} (Specified)" if idx in evo_map else ""
            rows.append({
                "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
                "texto": texto[:bc.TEXTO_MAX], "status": "EVO-Exclusive",
                "mapped_ids": "", "confidence": "alta",
                "rationale": (("bloque 'EVO CLEAN' del inventario: requisito propio"
                              if in_evo else "linea marcada como capacidad EVO") + suffix),
            })
            continue

        # --- E2b servicios / claves que SI existen en el pin
        svc_hit = svc_ids.get(bc.norm(texto.rstrip(".")))
        if svc_hit:
            rows.append({
                "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
                "texto": texto[:bc.TEXTO_MAX], "status": "Mapped",
                "mapped_ids": svc_hit, "confidence": "alta",
                "rationale": "nombre de servicio presente en las operaciones del ledger",
            })
            continue

        # --- E3 ausente en el pin
        why = absent_probe(texto, prb)
        if why:
            rows.append({
                "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
                "texto": texto[:bc.TEXTO_MAX], "status": "Absent-At-Pin",
                "mapped_ids": "", "confidence": "media", "rationale": why,
            })
            continue

        # --- E4 apps de la seccion 15
        regla, cands, conf, _estado = bc.classify(texto, sources, targets, df)
        app_ids = [c for c in cands if c.startswith("winutil:catalog-entry:")]
        # La seccion 15 nombra aplicaciones por su nombre de producto; R1/R2 del
        # paso 4e no las encontraba porque la etiqueta del catalogo no coincide
        # con la redaccion del inventario. Se anade una regla explicita SOLO
        # para esta seccion: nombre de producto contenido en el texto.
        if cur_sec == 15 and not app_ids:
            app_ids = apps_in_text(texto, apps_index)
        if cur_sec == 15 and app_ids:
            rows.append({
                "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
                "texto": texto[:bc.TEXTO_MAX], "status": "Mapped-To-App",
                "mapped_ids": "|".join(app_ids[:5]), "confidence": "alta",
                "rationale": f"entrada de applications.json ({regla})",
            })
            continue

        # --- E5 mapeado
        if cands and all(c in all_valid for c in cands):
            rows.append({
                "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
                "texto": texto[:bc.TEXTO_MAX], "status": "Mapped",
                "mapped_ids": "|".join(cands[:5]), "confidence": conf,
                "rationale": f"regla {regla} del paso 4e: coincide con el ledger",
            })
            continue

        # --- E6 resto
        rows.append({
            "seccion": cur_sec, "linea": idx, "fuente_declarada": fuente,
            "texto": texto[:bc.TEXTO_MAX], "status": "Absent-At-Pin",
            "mapped_ids": "", "confidence": "baja",
            "rationale": ("sin candidato en los ledgers y no es requisito EVO: "
                          "no hay nada que mapear en el pin"),
        })

    rows.sort(key=lambda r: r["linea"])
    meta = summarise(rows)
    if args.check:
        with tempfile.TemporaryDirectory() as temp_dir:
            expected_tsv = Path(temp_dir) / "inventory-reconciliation.tsv"
            expected_report = Path(temp_dir) / "CONCILIACION_INVENTARIO.md"
            write_tsv(expected_tsv, rows)
            write_report(expected_report, rows, meta)
            matches = (
                args.tsv.is_file() and args.tsv.read_bytes() == expected_tsv.read_bytes()
                and args.report.is_file()
                and args.report.read_bytes() == expected_report.read_bytes()
            )
        print("reconciliación e informe reproducibles: "
              + ("OK" if matches else "NO COINCIDEN"))
        return 0 if matches else 1
    write_tsv(args.tsv, rows)
    write_report(args.report, rows, meta)
    summary = {**meta, "sha256": hashlib.sha256(args.tsv.read_bytes()).hexdigest()}

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    print(f"filas          : {meta['filas']} (esperado 588)")
    print(f"por estado     : {meta['por_estado']}")
    for sec, c in meta["por_seccion"].items():
        print(f"  sec {sec:>2}: " + " ".join(f"{k}={v}" for k, v in c.items()))
    print(f"sha256         : {summary['sha256']}")
    return 0


def summarise(rows: list[dict]) -> dict:
    por_estado = Counter(r["status"] for r in rows)
    por_seccion: dict[int, Counter] = defaultdict(Counter)
    for r in rows:
        por_seccion[r["seccion"]][r["status"]] += 1
    return {
        "filas": len(rows),
        "por_estado": {s: por_estado.get(s, 0) for s in STATUSES},
        "por_seccion": {int(k): dict(v) for k, v in sorted(por_seccion.items())},
        "por_confianza": dict(sorted(Counter(r["confidence"] for r in rows).items())),
        "sin_mapped_id": sum(1 for r in rows
                             if r["status"] in ("Mapped", "Mapped-To-App")
                             and not r["mapped_ids"]),
        "con_mapped_id": sum(1 for r in rows if r["mapped_ids"]),
    }


def write_tsv(path: Path, rows: list[dict]) -> None:
    lines = ["\t".join(COLUMNS)]
    for r in rows:
        cells = []
        for c in COLUMNS:
            v = str(r.get(c, ""))
            v = v.replace("\t", " ").replace("\r", " ").replace("\n", " ")
            cells.append(v[:400])
        lines.append("\t".join(cells))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def write_report(path: Path, rows: list[dict], meta: dict) -> None:
    titles = {s["numero"]: s["titulo"] for s in ci.parse(ci.DEFAULT_MD)[0]}
    out = [
        "# Conciliación del inventario del responsable",
        "",
        "Generado por `tools/ledger_extract/build_final_reconciliation.py`.",
        "Fuente: `docs/requirements/INVENTARIO_USUARIO.md` (solo lectura,",
        "sha256 `0b6aeaef…f709`). **No se modifica el inventario.**",
        "",
        f"Total: **{meta['filas']}** líneas no vacías.",
        "",
        "## Estados",
        "",
        "| estado | líneas | qué significa |",
        "|---|---:|---|",
        "| `Mapped` | {} | existe como tweak/toggle/servicio/clave en el pin, con id |".format(
            meta["por_estado"]["Mapped"]),
        "| `Mapped-To-App` | {} | entrada de `winutil-apps.tsv` (sección 15) |".format(
            meta["por_estado"]["Mapped-To-App"]),
        "| `EVO-Exclusive` | {} | requisito propio de EVO |".format(
            meta["por_estado"]["EVO-Exclusive"]),
        "| `Absent-At-Pin` | {} | nombrado en el inventario, no existe en el pin |".format(
            meta["por_estado"]["Absent-At-Pin"]),
        "| `Informative-Header` | {} | encabezado, nota o cabecera de tabla |".format(
            meta["por_estado"]["Informative-Header"]),
        "",
        "## Tabla 17 × 5",
        "",
        "| sección | título | Mapped | Mapped-To-App | EVO-Exclusive | Absent-At-Pin | Informative-Header | total |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    tot = Counter()
    for sec in sorted(meta["por_seccion"]):
        c = meta["por_seccion"][sec]
        vals = [c.get(s, 0) for s in STATUSES]
        tot.update({s: v for s, v in zip(STATUSES, vals)})
        out.append(f"| {sec} | {titles.get(sec, '')[:44]} | "
                   + " | ".join(str(v) for v in vals)
                   + f" | {sum(vals)} |")
    out.append("| **Σ** | | " + " | ".join(str(tot[s]) for s in STATUSES)
               + f" | **{sum(tot.values())}** |")
    out += [
        "",
        "## Reglas aplicadas",
        "",
        "1. `Informative-Header`: encabezados de sección, encabezados de modo",
        "   (`WinUtil`/`AtlasOS`), notas metodológicas y referencias",
        "   bibliográficas.",
        "2. `EVO-Exclusive`: todo el bloque que abre `EVO CLEAN` o",
        "   `Capacidad EVO a desarrollar:` y cierra con la nota «Estas últimas",
        "   capacidades…» o el siguiente encabezado de modo.",
        "3. `Absent-At-Pin`: la sonda de `seccion16-17-probe.tsv` da `atlas=0` o",
        "   patrón dudoso, o el texto cae en la lista de funcionalidades que en",
        "   el pin no existen como código ejecutable.",
        "4. `Mapped-To-App`: sección 15 y candidato `winutil:catalog-entry:*`.",
        "5. `Mapped`: regla R1/R2/R3 del paso 4e con candidato presente en los",
        "   ledgers; se añaden dos reglas propias: `apps_in_text()` (nombre de",
        "   producto de `winutil-apps.tsv`, ≥4 caracteres, con límites de",
        "   palabra) y `service_index()` (servicios de `winutil-tweak-ops.tsv`",
        "   cruzados con `value_name` de `atlas-tweak-ops.tsv`).",
        "6. `Absent-At-Pin` (resto): sin candidato y sin ser requisito EVO.",
        "7. Sección 17: la tabla está aplanada en el inventario (una celda por",
        "   línea). La primera celda de cada fila es la `Funcionalidad` y se",
        "   clasifica como requisito (`EVO-Exclusive`, o `Absent-At-Pin` para",
        "   las tres que ningún pin implementa: perfiles y presets, instalación",
        "   de ISO, creación de USB); las celdas `Sí`/`No` y las cabeceras",
        "   `Funcionalidad`/`WinUtil`/`AtlasOS` son `Informative-Header`;",
        "   `No como motor propio` es `Absent-At-Pin`.",
        "",
        "## Límites",
        "",
        "- `Absent-At-Pin` **no** afirma que la funcionalidad no exista en",
        "  Windows: solo que no hay código/parser en el pin medido.",
        "- `Mapped` usa la coincidencia de etiquetas del paso 4e; su precisión",
        "  está auditada en `docs/reports/paso4e.md`.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(("\n".join(out) + "\n").encode("utf-8"))


if __name__ == "__main__":
    raise SystemExit(main())
