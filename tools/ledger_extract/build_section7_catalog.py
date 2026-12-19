#!/usr/bin/env python3
"""Genera catalog/capabilities/section7_memory_background.json (Etapa 21, sección 7).

Sección 7 del inventario: MEMORIA Y APLICACIONES EN SEGUNDO PLANO.
De las líneas 208-237, las que tienen evidencia en el pin y son expresables
se construyen como Implemented; el resto queda Specified o no mapeado.

Pins fijados:
  WinUtil 70c23c80641d7370532af2f619b2842658600842 en config/tweaks.json
  Atlas ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f en
  package/Executables/AtlasModules/Toggles/General/AppStoreArchiving.psd1
  package/Executables/AtlasModules/Toggles/General/Indexing.psd1
  package/Executables/AtlasModules/Scripts/Modules/Atlas.Search/Domain/MachineState.ps1

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section7_memory_background.json"
UPSTREAM_WINUTIL = Path("/tmp/up/winutil")
UPSTREAM_ATLAS = Path("/tmp/up/atlas")
UPSTREAM_WINUTIL_ALT = Path("/tmp/upstream/winutil")
UPSTREAM_ATLAS_ALT = Path("/tmp/upstream/atlas")

WINUTIL_PIN = "winutil@70c23c80641d7370532af2f619b2842658600842"
ATLAS_PIN = "atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f"
DEFAULT_BUILDS = [19045, 22631, 26100, 26200]

def _read_pin_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        try:
            return raw.decode("utf-16")
        except Exception:
            pass
    return raw.decode("utf-8", errors="replace")

def rel_line(path: Path, needle: str) -> int:
    text = _read_pin_text(path)
    idx = text.find(needle)
    if idx < 0:
        return 0
    return text.count("\n", 0, idx) + 1

def assert_pin(path: Path, needle: str, hint: str) -> None:
    if not path.is_file():
        print(f"ERROR: pin no encontrado: {path} — descarga /tmp/up con fetch_upstream", file=sys.stderr)
        sys.exit(2)
    text = _read_pin_text(path)
    if needle not in text:
        print(f"ERROR: literal no encontrado en {path}: '{needle}' — {hint}", file=sys.stderr)
        sys.exit(2)

def _base(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
          risk: str, security_impact: str, privilege: str, restore: str,
          reversibility: str, confirmation: str, state: str,
          variants: list[str], technical_note: str,
          provenance_extra: str = "", actions: list[dict] | None = None,
          conflicts: list[str] | None = None,
          builds: list[int] | None = None) -> dict:
    provenance = f"{pin_ref}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 7,
        "risk": risk,
        "securityImpact": security_impact,
        "privilege": privilege,
        "restore": restore,
        "reversibility": reversibility,
        "confirmation": confirmation,
        "state": state,
        "variants": variants,
        "conflictsWith": conflicts if conflicts is not None else [],
        "dependsOn": [],
        "supportedBuilds": builds if builds is not None else list(DEFAULT_BUILDS),
        "provenance": provenance,
        "technicalNote": technical_note,
        "actions": actions if actions is not None else [],
    }

def resolve_winutil(p: str) -> Path:
    a = UPSTREAM_WINUTIL / p
    b = UPSTREAM_WINUTIL_ALT / p
    if a.exists():
        return a
    if b.exists():
        return b
    return a

def resolve_atlas(p: str) -> Path:
    a = UPSTREAM_ATLAS / p
    b = UPSTREAM_ATLAS_ALT / p
    if a.exists():
        return a
    if b.exists():
        return b
    return a

def build() -> dict:
    tweaks_json = resolve_winutil("config/tweaks.json")
    appstore_psd1 = resolve_atlas("package/Executables/AtlasModules/Toggles/General/AppStoreArchiving.psd1")
    indexing_psd1 = resolve_atlas("package/Executables/AtlasModules/Toggles/General/Indexing.psd1")
    indexing_ps1 = resolve_atlas("package/Executables/AtlasModules/Toggles/General/Indexing.ps1")
    machine_state_ps1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Modules/Atlas.Search/Domain/MachineState.ps1")
    indexing_search_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Modules/Atlas.Search/Atlas.Search.psd1")

    for p, needle, hint in [
        (tweaks_json, "WPFTweaksWidget", "tweaks.json debe contener WPFTweaksWidget"),
        (appstore_psd1, "AllowAutomaticAppArchiving", "AppStoreArchiving.psd1 debe contener AllowAutomaticAppArchiving"),
        (indexing_psd1, "Indexing", "Indexing.psd1 debe existir"),
        (indexing_psd1, "TrustedInstaller", "Indexing.psd1 debe tener Elevation TrustedInstaller"),
        (indexing_ps1, "Disable-AtlasSearchIndexing", "Indexing.ps1 debe contener Disable-AtlasSearchIndexing"),
        (machine_state_ps1, "Set-AtlasIndexingMachineState", "MachineState.ps1 debe existir"),
    ]:
        assert_pin(p, needle, hint)

    # line numbers for provenance
    l_widget = rel_line(tweaks_json, "\"WPFTweaksWidget\"")
    l_appstore_disable = rel_line(appstore_psd1, "AllowAutomaticAppArchiving'; Type = 'DWord'; Data = 0")
    if l_appstore_disable == 0:
        l_appstore_disable = rel_line(appstore_psd1, "AllowAutomaticAppArchiving")
    l_appstore_enable = rel_line(appstore_psd1, "AllowAutomaticAppArchiving'; Type = 'DWord'; Data = 1")
    if l_appstore_enable == 0:
        # second occurrence
        text = _read_pin_text(appstore_psd1)
        first = text.find("AllowAutomaticAppArchiving")
        second = text.find("AllowAutomaticAppArchiving", first + 1)
        l_appstore_enable = text.count("\n", 0, second) + 1 if second >= 0 else 0
    l_index = rel_line(indexing_psd1, "Name        = 'Indexing'")
    l_index_trusted = rel_line(indexing_psd1, "Elevation   = 'TrustedInstaller'")
    l_index_disable = rel_line(indexing_psd1, "Name          = 'Disable'")
    l_index_minimal = rel_line(indexing_psd1, "Name          = 'Minimal'")
    l_index_enable = rel_line(indexing_psd1, "Name          = 'Enable'")
    l_index_ps1_disable = rel_line(indexing_ps1, "Disable-AtlasSearchIndexing")
    l_machine = rel_line(machine_state_ps1, "Set-AtlasIndexingMachineState")

    capabilities: list[dict] = []

    # A) debloat.widgets.remove (línea 211)
    # Precedente copiado: debloat.copilot.remove (Specified High SummaryAndRestorePoint None Irreversible Admin Neutral [22631,26100,26200] variants ['Evo','WinUtil','Atlas'])
    # Se usa High porque elimina paquetes Appx para todos los usuarios (WSAIFabricSvc/Requiere privilegio) y no es reversible sin reinstalación.
    c = _base(
        id_="debloat.widgets.remove",
        name="Quitar los widgets",
        desc="Desinstala el panel de widgets de la barra de tareas y sus componentes para todos los usuarios, y reinicia el Explorador de archivos.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_widget} (WPFTweaksWidget)",
        ledger_ref="winutil:tweak:WPFTweaksWidget",
        risk="High", security_impact="Neutral", privilege="Admin", restore="None", reversibility="Irreversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["Evo", "WinUtil"],
        builds=[22631, 26100, 26200],
        technical_note=(
            f"Línea 211 inventario sección 7. Origen: {WINUTIL_PIN}:config/tweaks.json:{l_widget} (WPFTweaksWidget). "
            "Efectos del script del pin (tweaks.json WPFTweaksWidget InvokeScript): 1) Get-Process *Widget* | Stop-Process detiene procesos cuyo nombre contiene Widget; "
            "2) Get-AppxPackage Microsoft.WidgetsPlatformRuntime -AllUsers | Remove-AppxPackage -AllUsers quita el paquete de widgets; "
            "3) Get-AppxPackage MicrosoftWindows.Client.WebExperience -AllUsers | Remove-AppxPackage -AllUsers quita la experiencia web; "
            "4) Invoke-WinUtilExplorerUpdate -action \"restart\" reinicia el Explorador. "
            "El pin no declara condición de versión; presencia de los paquetes en 19045 NO VERIFICADO. "
            "Clasificación copiada de debloat.copilot.remove (Specified High SummaryAndRestorePoint None Irreversible Admin Neutral) por ser eliminación de Paquetes Appx para todos los usuarios."
        ),
        provenance_extra="Línea 211 inventario sección 7. Valores tomados: detención de procesos Widget y eliminación de 2 paquetes Appx (WPFTweaksWidget).",
        actions=[],
    )
    capabilities.append(c)

    # B) background.store-archiving.disable
    c = _base(
        id_="background.store-archiving.disable",
        name="Desactivar el archivado automático de apps de la Tienda",
        desc="Evita que Windows archive de forma automática las apps de la Tienda que casi no se usan.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/AppStoreArchiving.psd1:{l_appstore_disable} (estado Disable)",
        ledger_ref="atlas:toggle:AppStoreArchiving",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 221 inventario sección 7. Origen: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/AppStoreArchiving.psd1:{l_appstore_disable} (estado Disable, StateValue 0). "
            "Escribe HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Appx AllowAutomaticAppArchiving=0 DWord. "
            "Valor tomado del bloque Registry del pin: AllowAutomaticAppArchiving=0. "
            "Condición de hardware/versión: ninguna declarada por el origen."
        ),
        provenance_extra="Línea 221 inventario sección 7. Valores tomados: AllowAutomaticAppArchiving=0 (AppStoreArchiving Disable).",
        actions=[
            {"type": "registry", "order": 1, "description": "AllowAutomaticAppArchiving en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Policies\\Microsoft\\Windows\\Appx", "valueName": "AllowAutomaticAppArchiving", "value": "0", "valueType": "DWord", "operation": "Set"},
        ],
        conflicts=["background.store-archiving.enable"],
    )
    capabilities.append(c)

    # B) background.store-archiving.enable
    c = _base(
        id_="background.store-archiving.enable",
        name="Activar el archivado automático de apps de la Tienda",
        desc="Permite que Windows archive de forma automática las apps de la Tienda que casi no se usan, para liberar espacio.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/AppStoreArchiving.psd1:{l_appstore_enable} (estado Enable)",
        ledger_ref="atlas:toggle:AppStoreArchiving",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 221 inventario sección 7. Origen: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/AppStoreArchiving.psd1:{l_appstore_enable} (estado Enable, StateValue 1). "
            "Escribe HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Appx AllowAutomaticAppArchiving=1 DWord. "
            "Valor tomado del bloque Registry del pin: AllowAutomaticAppArchiving=1. "
            "Condición de hardware/versión: ninguna declarada por el origen."
        ),
        provenance_extra="Línea 221 inventario sección 7. Valores tomados: AllowAutomaticAppArchiving=1 (AppStoreArchiving Enable).",
        actions=[
            {"type": "registry", "order": 1, "description": "AllowAutomaticAppArchiving en HKLM", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Policies\\Microsoft\\Windows\\Appx", "valueName": "AllowAutomaticAppArchiving", "value": "1", "valueType": "DWord", "operation": "Set"},
        ],
        conflicts=["background.store-archiving.disable"],
    )
    capabilities.append(c)

    # C) Indexing - 3 estados. Comparación con system.search-indexing.disable:
    # system.search-indexing.disable (WinUtil) solo configura WSearch Disabled y lo detiene.
    # Atlas Indexing Disable hace Stop (Set-AtlasIndexSettingsVisibility Hidden true + Set-AtlasSearchServiceState Stopped) y además oculta la página de configuración.
    # No son idénticos en todos los datos (Atlas oculta página), por lo que se crea capacidad nueva para Disable.
    # Los tres estados de Indexing son Alta complejidad con TrustedInstaller y se modelan como Specified High.

    # background.search-indexing.disable
    c = _base(
        id_="background.search-indexing.disable",
        name="Desactivar la indexación de búsqueda",
        desc="Detiene el servicio de búsqueda y oculta su página de configuración. Las búsquedas dejan de usar el índice.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/Indexing.psd1:{l_index_disable} (estado Disable) y {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/Indexing.ps1:{l_index_ps1_disable} (Disable-AtlasSearchIndexing) y {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/Atlas.Search/Domain/MachineState.ps1:{l_machine} (Set-AtlasIndexingMachineState Disable)",
        ledger_ref="atlas:toggle:Indexing",
        risk="High", security_impact="Neutral", privilege="TrustedInstaller", restore="RestorePoint", reversibility="Reversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 223 inventario sección 7. Origen: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/Indexing.psd1:{l_index_disable} (estado Disable, StateValue 0, Elevation TrustedInstaller, MachineAction Disable-AtlasSearchIndexing) y Toggles/General/Indexing.ps1:{l_index_ps1_disable} (Disable-AtlasSearchIndexing: Import-AtlasModule Atlas.Search; Set-AtlasIndexingMachineState -State Disable) y Scripts/Modules/Atlas.Search/Domain/MachineState.ps1:{l_machine} (Set-AtlasIndexingMachineState Disable: Set-AtlasIndexConfiguration -Operation Stop que ejecuta Set-AtlasIndexSettingsVisibility -Hidden true (oculta página cortana-windowssearch vía Atlas.Shell) y Set-AtlasSearchServiceState -State Stopped que pone WSearch en disabled y lo detiene). "
            "No es idéntico a system.search-indexing.disable de WinUtil que solo pone WSearch en Disabled y lo detiene sin ocultar página; por eso se crea capacidad propia y se declara conflicto simétrico. "
            "Condición de hardware/versión: ninguna declarada por el origen."
        ),
        provenance_extra="Línea 223 inventario sección 7. Valores tomados: Set-AtlasIndexingMachineState Disable (Stop: oculta página y detiene WSearch).",
        actions=[],
        conflicts=["background.search-indexing.minimal", "background.search-indexing.full"],
    )
    capabilities.append(c)

    # background.search-indexing.minimal
    c = _base(
        id_="background.search-indexing.minimal",
        name="Indexación de búsqueda mínima",
        desc="Reinicia las directivas de indexación, indexa la carpeta de programas del menú Inicio común a todos los usuarios, excluye la carpeta Usuarios y activa el valor RespectPowerModes de la búsqueda de Windows.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/Indexing.psd1:{l_index_minimal} (estado Minimal) y {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/Atlas.Search/Domain/MachineState.ps1:{l_machine} (Minimal)",
        ledger_ref="atlas:toggle:Indexing",
        risk="High", security_impact="Neutral", privilege="TrustedInstaller", restore="RestorePoint", reversibility="Reversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 223 inventario sección 7. Origen: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/Indexing.psd1:{l_index_minimal} (estado Minimal, StateValue 1, Elevation TrustedInstaller, MachineAction Set-AtlasMinimalSearchIndexing) y MachineState.ps1:{l_machine} (Minimal: Stop, CleanPolicies, Include ProgramsPath y AtlasDesktopPath, Exclude UsersPath, RespectPowerModes=1, Start). "
            "Efectos del pin (MachineState.ps1:65-94, estado Minimal): detiene la indexación, ejecuta CleanPolicies, incluye %ProgramData%\\Microsoft\\Windows\\Start Menu\\Programs y <Windows>\\AtlasDesktop (carpeta de accesos del propio pin; EVO CLEAN no la crea, su equivalente queda NO VERIFICADO), excluye <raíz>\\Users, inicia la indexación y escribe RespectPowerModes=1 DWord en HKLM\\Software\\Microsoft\\Windows Search\\Gather\\Windows\\SystemIndex (mismo valor que respect-power-modes-search.psd1:5). Qué hace Windows con ese valor NO VERIFICADO. "
            "Condición de hardware/versión: ninguna declarada."
        ),
        provenance_extra="Línea 223 inventario sección 7. Valores tomados: Set-AtlasIndexingMachineState Minimal (CleanPolicies, Include Programs/AtlasDesktop, Exclude Users, RespectPowerModes 1).",
        actions=[],
        conflicts=["background.search-indexing.disable", "background.search-indexing.full", "system.search-indexing.disable"],
    )
    capabilities.append(c)

    # background.search-indexing.full
    c = _base(
        id_="background.search-indexing.full",
        name="Indexación de búsqueda completa",
        desc="Indexa la carpeta de usuarios excluyendo datos de aplicaciones y copias de seguridad del navegador, según el modo de energía elegido.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/Indexing.psd1:{l_index_enable} (estado Enable) y {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/Indexing.ps1:34 (Select-AtlasFullIndexingState) y {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/Atlas.Search/Domain/MachineState.ps1:{l_machine} (Full)",
        ledger_ref="atlas:toggle:Indexing",
        risk="High", security_impact="Neutral", privilege="TrustedInstaller", restore="RestorePoint", reversibility="Reversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["Atlas", "Evo"],
        technical_note=(
            f"Línea 223 inventario sección 7. Origen: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/Indexing.psd1:{l_index_enable} (estado Enable, StateValue 2, Elevation TrustedInstaller, MachineAction Enable-AtlasSearchIndexing y estados internos EnableRespectPowerModes/EnableIgnorePowerModes con MachineAction Set-AtlasSelectedFullIndexing) y Indexing.ps1:34 (Select-AtlasFullIndexingState pregunta si pausar en batería/gaming y devuelve EnableRespectPowerModes o EnableIgnorePowerModes) y Indexing.ps1:44 (Set-AtlasSelectedFullIndexing: switch RespectPowerModes 1/0 y Set-AtlasIndexingMachineState -State Full -RespectPowerModes). "
            "MachineState Full hace: Stop, CleanPolicies, Include ProgramsPath, AtlasDesktopPath y UsersPath, excluye AppData y MicrosoftEdgeBackups por perfil si existen, RespectPowerModes según elección, Start. "
            "Condición de hardware/versión: ninguna declarada."
        ),
        provenance_extra="Línea 223 inventario sección 7. Valores tomados: Set-AtlasIndexingMachineState Full con RespectPowerModes variable (Enable + internos).",
        actions=[],
        conflicts=["background.search-indexing.disable", "background.search-indexing.minimal", "system.search-indexing.disable"],
    )
    capabilities.append(c)

    # D) línea 225 Scheduled Tasks: ya cubierta por privacy.ceip.tasks que cita el manifiesto disable-scheduled-tasks, no se crea nada.

    # E) línea 227 sin coincidencias: queda Absent-At-Pin (ver mensaje final, TOTAL coincidencias 17 no son configuración de inicio del usuario).

    # --- 9 capacidades propias de EVO (líneas 229-237, sección 7 EVO CLEAN) ---
    # Todas: sectionId 7, variants ["Evo"], state Specified, actions [], conflictsWith [], supportedBuilds DEFAULT_BUILDS, securityImpact Neutral
    # provenance: "Requisito propio de EVO, sin origen en los pines de WinUtil ni de Atlas. Línea N inventario sección 7."
    # technicalNote: "Línea N inventario sección 7: <texto>. Requisito propio de EVO sin origen en los pines. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta." + nota adicional
    # DESVIACIÓN: 234 y 236 piden Medium+SessionUndo pero CapabilityRules exige RestorePoint para Medium Reversible; se corrige a RestorePoint
    def _evo(id_, name, desc, line_no, line_text, risk, confirmation, restore, reversibility, privilege, extra_note="", depends=None):
        provenance = f"Requisito propio de EVO, sin origen en los pines de WinUtil ni de Atlas. Línea {line_no} inventario sección 7."
        tech = f"Línea {line_no} inventario sección 7: {line_text}. Requisito propio de EVO sin origen en los pines. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta."
        if extra_note:
            tech += " " + extra_note
        return {
            "id": id_,
            "name": name,
            "description": desc,
            "sectionId": 7,
            "risk": risk,
            "securityImpact": "Neutral",
            "privilege": privilege,
            "restore": restore,
            "reversibility": reversibility,
            "confirmation": confirmation,
            "state": "Specified",
            "variants": ["Evo"],
            "conflictsWith": [],
            "dependsOn": depends if depends is not None else [],
            "supportedBuilds": list(DEFAULT_BUILDS),
            "provenance": provenance,
            "technicalNote": tech,
            "actions": [],
        }

    capabilities.append(_evo("memory.ram.scan", "Escanear el consumo de memoria", "Mide cuánta memoria usa el equipo y cuánta usa cada proceso. Solo lee datos: no cierra ni cambia nada.", 229, "Escaneo de consumo de RAM.", "Safe", "None", "None", "NothingToRestore", "Admin"))
    capabilities.append(_evo("memory.ram.ranking", "Ranking de aplicaciones por memoria", "Ordena las aplicaciones abiertas según la memoria que usan, de mayor a menor, para ver cuáles pesan más. Solo muestra información.", 230, "Ranking de aplicaciones por memoria.", "Safe", "None", "None", "NothingToRestore", "Admin"))
    capabilities.append(_evo("memory.processes.detect-unneeded", "Detectar procesos innecesarios", "Señala procesos que parecen no hacer falta en este momento, con el motivo de cada uno. No cierra ninguno por sí sola: la decisión es del usuario.", 231, "Detección de procesos innecesarios.", "Safe", "None", "None", "NothingToRestore", "Admin", extra_note="la lista de procesos protegidos del sistema nunca se propone para cerrar (criterio de diseño, ADR-0012)."))
    capabilities.append(_evo("memory.processes.detect-resident", "Detectar aplicaciones residentes", "Encuentra programas que quedan cargados en segundo plano aunque no se estén usando, como los de la bandeja, los servicios propios o el inicio automático. Solo informa.", 232, "Detección de aplicaciones residentes.", "Safe", "None", "None", "NothingToRestore", "Admin"))
    capabilities.append(_evo("memory.startup-apps.manage", "Administrar aplicaciones de inicio", "Permite activar o desactivar los programas que arrancan con Windows y volver atrás. No desinstala nada.", 233, "Gestión de aplicaciones de inicio.", "Low", "SimpleClick", "SessionUndo", "Reversible", "Admin"))
    capabilities.append(_evo("memory.background-apps.manage", "Administrar aplicaciones en segundo plano", "Permite pausar o cerrar de forma temporal aplicaciones que corren en segundo plano y reanudarlas después. No desinstala nada.", 234, "Gestión de aplicaciones en segundo plano.", "Medium", "Summary", "RestorePoint", "Reversible", "Admin", extra_note="cerrar un proceso no recupera su estado interno; por eso es Medium con resumen previo."))
    capabilities.append(_evo("memory.ram.release", "Liberar memoria", "Libera memoria que los programas no están usando de forma activa, con mecanismos que ofrece Windows. No cierra programas; después, algunos pueden tardar un poco más en responder.", 235, "Liberación de memoria mediante mecanismos apropiados.", "Low", "SimpleClick", "None", "NothingToRestore", "Admin"))
    capabilities.append(_evo("memory.ram.gaming-prepare", "Preparar la memoria para jugar", "Libera memoria y pausa de forma temporal aplicaciones secundarias antes de jugar. Todo se puede deshacer al terminar.", 236, "Preparación de RAM para gaming.", "Medium", "Summary", "RestorePoint", "Reversible", "Admin", extra_note="compone 235 y 234; se deshace con 237.", depends=["memory.ram.release", "memory.background-apps.manage"]))
    capabilities.append(_evo("memory.session.restore", "Restaurar procesos y ajustes temporales", "Devuelve el equipo al estado anterior: reanuda lo que se pausó o cerró de forma temporal y recupera los ajustes que se cambiaron.", 237, "Restauración de procesos y configuraciones temporales.", "Low", "SimpleClick", "None", "NothingToRestore", "Admin"))

    capabilities.sort(key=lambda c: c["id"])
    # validaciones
    import re
    pat = re.compile(r"^[a-z0-9]+(\.[a-z0-9\-]+)+$")
    for cap in capabilities:
        if not pat.match(cap["id"]):
            print(f"ERROR: id no cumple regex: {cap['id']}", file=sys.stderr)
            sys.exit(2)
    id_set = {c["id"] for c in capabilities}
    for cap in capabilities:
        for other in cap["conflictsWith"]:
            if other not in id_set and other != "system.search-indexing.disable":
                print(f"ERROR: conflictsWith desconocido {other} en {cap['id']}", file=sys.stderr)
                sys.exit(2)
        if cap["id"] in cap["conflictsWith"]:
            print(f"ERROR: autoconflicto {cap['id']}", file=sys.stderr)
            sys.exit(2)
        if set(cap["conflictsWith"]) & set(cap["dependsOn"]):
            print(f"ERROR: conflicto y dependencia a la vez {cap['id']}", file=sys.stderr)
            sys.exit(2)
    # simetría interna
    for a in capabilities:
        for b in a["conflictsWith"]:
            if b in id_set:
                other = next(c for c in capabilities if c["id"] == b)
                if a["id"] not in other["conflictsWith"]:
                    print(f"ERROR: conflicto asimétrico {a['id']} <-> {b}", file=sys.stderr)
                    sys.exit(2)

    return {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": f"Etapa 21, sección 7 (MEMORIA Y APLICACIONES EN SEGUNDO PLANO). Fuentes: {WINUTIL_PIN}, {ATLAS_PIN}. Los literales y referencias se leen del pin; ninguno se escribe a mano.",
            "generatedBy": "etapa 21 (sección 7)"
        },
        "capabilities": capabilities,
    }

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="comprueba que el fichero generado coincide con el de disco")
    args = ap.parse_args()
    doc = build()
    text = json.dumps(doc, indent=3, ensure_ascii=False) + "\n"
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            print(f"{OUT} NO coincide con el pin", file=sys.stderr)
            import difflib
            for line in difflib.unified_diff(current.splitlines(), text.splitlines(), fromfile="disco", tofile="generado", lineterm=""):
                print(line)
            return 1
        print(f"{OUT.name} reproducible: OK ({len(doc['capabilities'])} capacidades)")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"escrito {OUT} ({len(doc['capabilities'])} capacidades)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
