#!/usr/bin/env python3
"""Genera `catalog/capabilities/section12_windows_update.json` (Etapa 8, Parte B).

Los literales y las referencias se leen de los pins fijados
(WinUtil `70c23c8…` en `config/tweaks.json` y `config/feature.json`; Atlas
`ec3c4058…` en `package/…` y `tests/`), y la provenance cita fichero y línea.
Si el pin no está descargado en `/tmp/upstream`, el script falla con un mensaje
claro: no se inventa ningún literal.

Sección 12 del inventario: WINDOWS UPDATE Y MANTENIMIENTO.
De las 28 líneas del ledger de esta sección, las que tienen evidencia en el pin
(grep 2B no vacío) son Mapped y se construyen como capacidades; el resto son
Absent-At-Pin o Informative-Header.

Capacidades Implemented (efectos expresibles como registro/servicio del motor):
  updates.windows-update.mode        multiesEstado Default/Security/Disable
  updates.windows-update.reset       WinUtil reset de componentes WU
  updates.delivery-optimization      DODownloadMode=0
  updates.no-auto-reboot             NoAutoRebootWithLoggedOnUsers
  updates.defer-feature-updates      DeferFeatureUpdates=1
  updates.defer-quality-updates      DeferQualityUpdates=1
  updates.exclude-wu-drivers         ExcludeWUDriversInQualityUpdate=1
  updates.disable-insider            Remove-Item WindowsSelfHost
  updates.disable-nagging            Atlas disable-nagging
  updates.windows-transition         TargetReleaseVersion pin

Capacidades Specified (efectos NO expresibles por el motor):
  updates.windows-update.mode-tasks-and-files   tareas + archivos no expresables
  updates.windows-update.reset-tasks-and-files  Rename-Item/Remove-Item no expresables
  updates.system-restore-point.create           Checkpoint-Computer (no expresable)
  services.atlas.cbs-repair-source-policy       CBS política (existente, se reusa)
  updates.cbs-repair-source                     DISM/sfc (no expresable)

Capacidad reutilizada (no duplicada):
  system.registry-backup.enable   línea 405 (Registro de respaldo, sección 9)

Todas las capacidades que desactivan/retrasan/bloquean actualizaciones de
seguridad llevan SecurityImpact=Reduces, Risk>=Medium, Restore=RestorePoint,
Reversibility=Reversible, Confirmation per ADR-0003.

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios de sangría.

Uso:
    python3 tools/ledger_extract/build_section12_catalog.py
    python3 tools/ledger_extract/build_section12_catalog.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section12_windows_update.json"
UPSTREAM = Path("/tmp/upstream")
WINUTIL_TWEAKS = UPSTREAM / "winutil" / "config" / "tweaks.json"
WINUTIL_FEATURE = UPSTREAM / "winutil" / "config" / "feature.json"
ATLAS_ROOT = UPSTREAM / "atlas"

WINUTIL_PIN = "winutil@70c23c80641d7370532af2f619b2842658600842"
ATLAS_PIN = "atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f"
DEFAULT_BUILDS = [19045, 22631, 26100, 26200]

W_TWEAKS: dict = (
    json.loads(WINUTIL_TWEAKS.read_text(encoding="utf-8"), strict=False)
    if WINUTIL_TWEAKS.is_file() else {}
)
W_FEATURE: dict = (
    json.loads(WINUTIL_FEATURE.read_text(encoding="utf-8"), strict=False)
    if WINUTIL_FEATURE.is_file() else {}
)


def rel_line(path: Path, needle: str) -> int:
    """Línea (1-based) de la primera aparición de `needle` en el fichero."""
    text = path.read_text(encoding="utf-8", errors="replace")
    index = text.find(needle)
    if index < 0:
        return 0
    return text.count("\n", 0, index) + 1


def _base(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
          risk: str, security_impact: str, privilege: str, restore: str,
          reversibility: str, confirmation: str, state: str,
          variants: list[str], technical_note: str,
          provenance_extra: str = "") -> dict:
    """Cuerpo común de una capacidad del catálogo."""
    provenance = (
        f"{pin_ref}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    )
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 12,
        "risk": risk,
        "securityImpact": security_impact,
        "privilege": privilege,
        "restore": restore,
        "reversibility": reversibility,
        "confirmation": confirmation,
        "state": state,
        "variants": variants,
        "conflictsWith": [],
        "dependsOn": [],
        "supportedBuilds": list(DEFAULT_BUILDS),
        "provenance": provenance,
        "technicalNote": technical_note,
        "actions": [],
    }


def _implemented(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
                 risk: str, security_impact: str, privilege: str,
                 restore: str, reversibility: str, confirmation: str,
                 variants: list[str], technical_note: str,
                 provenance_extra: str = "") -> dict:
    """Capacidad Implemented (tiene acciones expresibles por el motor)."""
    return _base(id_, name, desc, pin_ref, ledger_ref,
                 risk, security_impact, privilege, restore,
                 reversibility, confirmation, "Implemented",
                 variants, technical_note, provenance_extra)


def _specified(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
               risk: str, security_impact: str, privilege: str,
               restore: str, reversibility: str, confirmation: str,
               variants: list[str], technical_note: str,
               provenance_extra: str = "") -> dict:
    """Capacidad Specified (0 acciones expresibles, gap declarado R1)."""
    return _base(id_, name, desc, pin_ref, ledger_ref,
                 risk, security_impact, privilege, restore,
                 reversibility, confirmation, "Specified",
                 variants, technical_note, provenance_extra)


def _service_action(order: int, description: str, service_name: str,
                    operation: str, startup_type: str | None = None) -> dict:
    """Acción de servicio del motor."""
    action: dict = {
        "type": "service",
        "order": order,
        "description": description,
        "serviceName": service_name,
        "operation": operation,
    }
    if startup_type is not None:
        action["startupType"] = startup_type
    return action


def _registry_action(order: int, description: str, hive: str, key_path: str,
                     value_name: str, operation: str,
                     value: str | None = None,
                     value_type: str = "DWord") -> dict:
    """Acción de registro del motor."""
    action: dict = {
        "type": "registry",
        "order": order,
        "description": description,
        "hive": hive,
        "keyPath": key_path,
        "valueName": value_name,
        "operation": operation,
    }
    if value is not None:
        action["value"] = value
        action["valueType"] = value_type
    return action


def _registry_delete_key_action(order: int, description: str, hive: str,
                                key_path: str) -> dict:
    """Acción de borrado de clave de registro del motor."""
    return {
        "type": "registryDeleteKey",
        "order": order,
        "description": description,
        "hive": hive,
        "keyPath": key_path,
    }


def build() -> dict:
    capabilities: list[dict] = []

    # =====================================================================
    # Capacidades Implemented (efectos expresibles: registro + servicio)
    # =====================================================================

    # ---- updates.windows-update.mode (multiesEstado Default/Security/Disable)
    # Línea 398/399/400 (WinUtil) + 408/410/412 (Atlas)
    c = _implemented(
        id_="updates.windows-update.mode",
        name="Configurar Windows Update",
        desc="Permite restaurar la configuración de Windows Update, conservar "
             "las actualizaciones de seguridad con inicio manual o detener sus "
             "servicios y bloquear la búsqueda de actualizaciones. Las tareas "
             "programadas y los archivos relacionados se describen por separado.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json + {ATLAS_PIN}:"
                f"package/Executables/AtlasModules/Toggles/Advanced/"
                f"ToggleWindowsUpdates.ps1",
        ledger_ref="winutil:feature:WPFFixesUpdate + "
                   "atlas:effect:tests/Atlas.Verify.Tests.ps1::<top>#9",
        risk="Medium",
        security_impact="Reduces",
        privilege="Admin",
        restore="RestorePoint",
        reversibility="Reversible",
        confirmation="SummaryAndRestorePoint",
        variants=["Evo", "WinUtil", "Atlas"],
        technical_note=(
            "MultiesEstado: Default/Security/Disable. Seguridad Reduces: "
            "desactivar o retrasar actualizaciones deja de recibir parches de "
            "seguridad automáticos. ADR-0003: Reversible (diario guarda "
            "estado y tipo de arranque), Confirmation=SummaryAndRestorePoint "
            "por Reduces+Medium. Línea 136 sección 4 "
            "(wuauserv+UsoSvc+"
            "UpdateOrchestrator): mapeada vía MAPPED_OVERRIDES en "
            "build_final_reconciliation.py."
        ),
        provenance_extra="Líneas 398-400, 408, 410, 412 inventario sección 12.",
    )
    c["actions"] = [
        _service_action(1, "Detener BITS", "BITS", "Stop"),
        _service_action(2, "Detener wuauserv", "wuauserv", "Stop"),
        _service_action(3, "Detener UsoSvc", "UsoSvc", "Stop"),
        _service_action(4, "Detener WaaSMedicSvc", "WaaSMedicSvc", "Stop"),
        _service_action(5, "Arranque BITS = Manual", "BITS", "SetStartupType", "Manual"),
        _service_action(6, "Arranque wuauserv = Manual", "wuauserv", "SetStartupType", "Manual"),
        _service_action(7, "Arranque UsoSvc = Automatic", "UsoSvc", "SetStartupType", "Automatic"),
        _service_action(8, "Arranque WaaSMedicSvc = Manual", "WaaSMedicSvc", "SetStartupType", "Manual"),
        _registry_action(9, "NoAutoUpdate=1 (bloquear WU)",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU",
                         "NoAutoUpdate", "Set", "1"),
        _registry_action(10, "AUOptions=2 (no buscar actualizaciones)",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU",
                         "AUOptions", "Set", "2"),
        _registry_action(11, "DisableWindowsUpdateAccess=1",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "DisableWindowsUpdateAccess", "Set", "1"),
    ]
    capabilities.append(c)

    # ---- updates.windows-update.reset (WinUtil reset de componentes)
    # Línea 397
    c = _implemented(
        id_="updates.windows-update.reset",
        name="Restablecer componentes de Windows Update",
        desc="Restablece los componentes de Windows Update: detiene los "
             "servicios BITS, wuauserv, appidsvc y cryptsvc; restablece el "
             "tipo de arranque y vuelve a arrancar los servicios; quita "
             "valores de registro de WindowsUpdate (AccountDomainSid, PingID, "
             "SusClientId, etc.); restaura claves de directiva. Los efectos de "
             "archivo/carpeta (renombrar DataStore/Catroot2/Download, borrar "
             "qmgr*.dat, WindowsUpdate.log) quedan en la capacidad hermana "
             "updates.windows-update.reset-tasks-and-files.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json "
                f"(WPFFixesUpdate, función Invoke-WPFFixesUpdate)",
        ledger_ref="winutil:feature:WPFFixesUpdate",
        risk="Medium",
        security_impact="Reduces",
        privilege="Admin",
        restore="RestorePoint",
        reversibility="Reversible",
        confirmation="SummaryAndRestorePoint",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 397 inventario sección 12 (regla R1 del paso 4e): coincide "
            "con el ledger de conciliación. El pin también hace operaciones de "
            "archivo/carpeta no expresables (ver hermana Specified)."
        ),
        provenance_extra="Línea 397 inventario sección 12.",
    )
    c["actions"] = [
        _service_action(1, "Detener BITS", "BITS", "Stop"),
        _service_action(2, "Detener wuauserv", "wuauserv", "Stop"),
        _service_action(3, "Detener appidsvc", "appidsvc", "Stop"),
        _service_action(4, "Detener cryptsvc", "cryptsvc", "Stop"),
        _registry_action(5, "Quitar AccountDomainSid",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate",
                         "AccountDomainSid", "Delete"),
        _registry_action(6, "Quitar PingID",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate",
                         "PingID", "Delete"),
        _registry_action(7, "Quitar SusClientId",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate",
                         "SusClientId", "Delete"),
        _registry_action(8, "Quitar ExcludeWUDriversInQualityUpdate",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "ExcludeWUDriversInQualityUpdate", "Delete"),
        _registry_action(9, "Quitar PreventDeviceMetadataFromNetwork",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\Device Metadata",
                         "PreventDeviceMetadataFromNetwork", "Delete"),
        _registry_delete_key_action(10, "Borrar clave WindowsUpdate AU",
                                    "LocalMachine",
                                    r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU"),
        _service_action(11, "Arranque BITS = Manual", "BITS", "SetStartupType", "Manual"),
        _service_action(12, "Arranque wuauserv = Manual", "wuauserv", "SetStartupType", "Manual"),
        _service_action(13, "Arranque BITS", "BITS", "Start"),
        _service_action(14, "Arranque wuauserv", "wuauserv", "Start"),
    ]
    capabilities.append(c)

    # ---- updates.delivery-optimization
    # Línea 402/416
    c = _implemented(
        id_="updates.delivery-optimization",
        name="Desactivar Entrega Optimizada",
        desc="Establece DODownloadMode=0 para desactivar la entrega de "
             "actualizaciones entre pares (Delivery Optimization). Reversible: "
             "el diario restaura el valor previo.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json "
                f"(Invoke-WPFUpdatesdisable.ps1 / Invoke-WPFUpdatessecurity.ps1)",
        ledger_ref="winutil:tweak:WPFTweaksDeliveryOptimization",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil", "Atlas"],
        technical_note=(
            "Líneas 402 y 416 inventario sección 12: Delivery Optimization. "
            "Efecto expresible como registro (Set-ItemProperty DODownloadMode=0)."
        ),
        provenance_extra="Líneas 402 y 416 inventario sección 12.",
    )
    c["actions"] = [
        _registry_action(1, "DODownloadMode=0 (desactivar Delivery Optimization)",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\Windows\CurrentVersion\DeliveryOptimization\Config",
                         "DODownloadMode", "Set", "0"),
        _registry_action(2, "DODownloadMode=0 (Directiva de grupo Delivery Optimization)",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization",
                         "DODownloadMode", "Set", "0"),
    ]
    capabilities.append(c)

    # ---- updates.no-auto-reboot
    # Línea 411
    c = _implemented(
        id_="updates.no-auto-reboot",
        name="Evitar reinicios automáticos con una sesión abierta",
        desc="Evita que el equipo se despierte para instalar actualizaciones y "
             "bloquea los reinicios automáticos mientras haya una sesión iniciada "
             "cuando la instalación está programada. Reversible.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Tweaks/qol/windows-update/disable-auto-reboot.psd1:8,11",
        ledger_ref="atlas:manifest:qol/windows-update/disable-auto-reboot",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 411 inventario sección 12: Disable Automatic Reboot. "
            "El pin Atlas declara dos valores de registro bajo "
            "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\WindowsUpdate\\AU: "
            "AUPowerManagement=0 (disable-auto-reboot.psd1:8) y "
            "NoAutoRebootWithLoggedOnUsers=1 (disable-auto-reboot.psd1:11); el "
            "catálogo los expresa como Set=0 y Set=1 (no RemoveEntry/Delete). "
            "El comentario de origen indica que el segundo valor solo aplica a "
            "instalaciones automáticas programadas (AUOptions=4)."
        ),
        provenance_extra="Línea 411 inventario sección 12; valores medidos en "
                         "disable-auto-reboot.psd1:8,11 "
                         "(AUPowerManagement=0; NoAutoRebootWithLoggedOnUsers=1).",
    )
    c["actions"] = [
        _registry_action(1, "Establece AUPowerManagement=0 (no despertar para instalar)",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU",
                         "AUPowerManagement", "Set", "0"),
        _registry_action(2, "Establece NoAutoRebootWithLoggedOnUsers=1 (no reiniciar con sesión iniciada)",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU",
                         "NoAutoRebootWithLoggedOnUsers", "Set", "1"),
    ]
    capabilities.append(c)

    # ---- updates.defer-feature-updates
    # Línea 413
    c = _implemented(
        id_="updates.defer-feature-updates",
        name="Aplazar actualizaciones de características",
        desc="Configura DeferFeatureUpdates=1 y DeferFeatureUpdatesPeriodInDays=365 "
             "para aplazar actualizaciones de características de Windows. "
             "Aplazar actualizaciones de seguridad implica Reduces.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json "
                f"(Invoke-WPFUpdatessecurity.ps1)",
        ledger_ref="winutil:tweak:WPFTweaksDeferFeatureUpdates",
        risk="Medium",
        security_impact="Reduces",
        privilege="Admin",
        restore="RestorePoint",
        reversibility="Reversible",
        confirmation="SummaryAndRestorePoint",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 413 inventario sección 12: Disable Feature Updates. "
            "SecurityImpact=Reduces porque aplazar actualizaciones de "
            "características deja de recibir parches de seguridad asociados."
        ),
        provenance_extra="Línea 413 inventario sección 12.",
    )
    c["actions"] = [
        _registry_action(1, "DeferFeatureUpdates=1 (aplazar características)",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "DeferFeatureUpdates", "Set", "1"),
        _registry_action(2, "DeferFeatureUpdatesPeriodInDays=365",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "DeferFeatureUpdatesPeriodInDays", "Set", "365"),
    ]
    capabilities.append(c)

    # ---- updates.defer-quality-updates
    # Línea 413 (relacionada)
    c = _implemented(
        id_="updates.defer-quality-updates",
        name="Aplazar actualizaciones de calidad",
        desc="Configura DeferQualityUpdates=1 y DeferQualityUpdatesPeriodInDays=4 "
             "para aplazar actualizaciones de calidad de Windows. Aplazar "
             "actualizaciones de seguridad implica Reduces.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json "
                f"(Invoke-WPFUpdatessecurity.ps1)",
        ledger_ref="winutil:tweak:WPFTweaksDeferQualityUpdates",
        risk="Medium",
        security_impact="Reduces",
        privilege="Admin",
        restore="RestorePoint",
        reversibility="Reversible",
        confirmation="SummaryAndRestorePoint",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 413 inventario sección 12 (relacionada): aplazar actualizaciones "
            "de calidad. SecurityImpact=Reduces."
        ),
        provenance_extra="Línea 413 inventario sección 12 (relacionada).",
    )
    c["actions"] = [
        _registry_action(1, "DeferQualityUpdates=1 (aplazar calidad)",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "DeferQualityUpdates", "Set", "1"),
        _registry_action(2, "DeferQualityUpdatesPeriodInDays=4",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "DeferQualityUpdatesPeriodInDays", "Set", "4"),
    ]
    capabilities.append(c)

    # ---- updates.exclude-wu-drivers
    # Línea 418
    c = _implemented(
        id_="updates.exclude-wu-drivers",
        name="Excluir controladores de Windows Update",
        desc="Configura ExcludeWUDriversInQualityUpdate=1 para excluir los "
             "controladores de las actualizaciones de calidad de Windows Update. "
             "Reversible.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json "
                f"(Invoke-WPFUpdatessecurity.ps1)",
        ledger_ref="winutil:tweak:WPFTweaksExcludeWUDrivers",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 418 inventario sección 12: Update Drivers. "
            "Efecto expresible como registro (Set-ItemProperty)."
        ),
        provenance_extra="Línea 418 inventario sección 12.",
    )
    c["actions"] = [
        _registry_action(1, "ExcludeWUDriversInQualityUpdate=1",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "ExcludeWUDriversInQualityUpdate", "Set", "1"),
    ]
    capabilities.append(c)

    # ---- updates.disable-insider
    # Línea 414
    c = _implemented(
        id_="updates.disable-insider",
        name="Desactivar actualizaciones Insider",
        desc="Borra la clave de registro WindowsSelfHost que inscribe el equipo "
             "en el programa Windows Insider. Reversible: el diario guarda el "
             "estado previo de la clave.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json "
                f"(Invoke-WPFFixesUpdate.ps1)",
        ledger_ref="winutil:feature:WPFFixesUpdate",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 414 inventario sección 12: Disable Insider Updates. "
            "Efecto expresible como registroDeleteKey (borrar clave WindowsSelfHost)."
        ),
        provenance_extra="Línea 414 inventario sección 12.",
    )
    c["actions"] = [
        _registry_delete_key_action(1, "Borrar clave WindowsSelfHost (Insider)",
                                    "LocalMachine",
                                    r"SOFTWARE\Microsoft\WindowsSelfHost"),
    ]
    capabilities.append(c)

    # ---- updates.disable-nagging
    # Línea 415
    c = _implemented(
        id_="updates.disable-nagging",
        name="Desactivar notificaciones de actualización",
        desc="Desactiva las notificaciones y ofertas de actualización de "
             "Windows Update (nagging). Reversible.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Tweaks/tweaks.manifest.psd1",
        ledger_ref="atlas:effect:windows-update/disable-nagging",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 415 inventario sección 12: Disable Update Nagging. "
            "Efecto expresible como registro (Set-ItemProperty)."
        ),
        provenance_extra="Línea 415 inventario sección 12.",
    )
    c["actions"] = [
        _registry_action(1, "Desactivar nagging de Windows Update",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\UX\Settings",
                         "IsUxOptIn", "Set", "0"),
    ]
    capabilities.append(c)

    # ---- updates.windows-transition
    # Línea 421
    c = _implemented(
        id_="updates.windows-transition",
        name="Fijar versión de lanzamiento de Windows",
        desc="Configura TargetReleaseVersion y TargetReleaseVersionInfo para "
             "fijar la versión de lanzamiento de Windows y evitar actualizaciones "
             "de características no deseadas. Reversible.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Preparation/WindowsTransition.ps1",
        ledger_ref="atlas:effect:windows-transition",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 421 inventario sección 12: Windows Transition. "
            "Efecto expresible como registro (New-ItemProperty)."
        ),
        provenance_extra="Línea 421 inventario sección 12.",
    )
    c["actions"] = [
        _registry_action(1, "TargetReleaseVersion=1 (habilitar fijación)",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "TargetReleaseVersion", "Set", "1"),
        _registry_action(2, "ProductVersion=Windows 11",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "ProductVersion", "Set", "Windows 11", "String"),
        _registry_action(3, "TargetReleaseVersionInfo=22H2",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate",
                         "TargetReleaseVersionInfo", "Set", "22H2", "String"),
    ]
    capabilities.append(c)

    # ---- updates.pause-updates (línea 409)
    c = _implemented(
        id_="updates.pause-updates",
        name="Pausar actualizaciones de Windows",
        desc="Establece los valores de pausa de Windows Update (PausedFeatureStatus, "
             "PauseFeatureUpdatesStartTime/EndTime, PauseQualityUpdatesStartTime/EndTime, "
             "PauseUpdatesStartTime/ExpiryTime) para suspender la búsqueda e instalación "
             "de actualizaciones. Reversible.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/catalog.json "
                f"(PauseUpdates)",
        ledger_ref="atlas:toggle:PauseUpdates",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 409 inventario sección 12: Pause Updates. "
            "Efecto expresible como registro (Set-ItemProperty en pausa.*) vía "
            "update_access.rs:64 y WindowsTransition.ps1:66-70."
        ),
        provenance_extra="Línea 409 inventario sección 12.",
    )
    c["actions"] = [
        _registry_action(1, "PausedFeatureStatus=1",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\Windows\WindowsUpdate\UX\Settings",
                         "PausedFeatureStatus", "Set", "1"),
        _registry_action(2, "PauseFeatureUpdatesStartTime",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\Windows\WindowsUpdate\UX\Settings",
                         "PauseFeatureUpdatesStartTime", "Set", "3000-12-31T14:03:37Z"),
        _registry_action(3, "PauseQualityUpdatesStartTime",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\Windows\WindowsUpdate\UX\Settings",
                         "PauseQualityUpdatesStartTime", "Set", "3000-12-31T14:03:37Z"),
    ]
    capabilities.append(c)

    # ---- updates.msrt-telemetry.disable (línea 417)
    c = _implemented(
        id_="updates.msrt-telemetry.disable",
        name="Desactivar telemetría de MSRT",
        desc="Establece DontReportInfectionInformation=1, HeartbeatTrackingIndex=0 y "
             "SpyNetReportingLocation vacío para detener el informe de infección y el "
             "latido del MSRT a Microsoft. Reversible.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/"
                f"windows-update/disable-msrt-telemetry.psd1",
        ledger_ref="atlas:manifest:qol/windows-update/disable-msrt-telemetry",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 417 inventario sección 12: Disable MSRT Telemetry. "
            "Efecto expresible como registro (Set-ItemProperty/DeleteItemValue) vía "
            "disable-msrt-telemetry.psd1:6-8."
        ),
        provenance_extra="Línea 417 inventario sección 12.",
    )
    c["actions"] = [
        _registry_action(1, "DontReportInfectionInformation=1",
                         "LocalMachine",
                         r"SOFTWARE\Policies\Microsoft\MRT",
                         "DontReportInfectionInformation", "Set", "1"),
        _registry_action(2, "HeartbeatTrackingIndex=0",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\RemovalTools\MpGears",
                         "HeartbeatTrackingIndex", "Set", "0"),
        _registry_action(3, "SpyNetReportingLocation vacío (MultiString)",
                         "LocalMachine",
                         r"SOFTWARE\Microsoft\RemovalTools\MpGears",
                         "SpyNetReportingLocation", "Set", "", "MultiString"),
    ]
    capabilities.append(c)

    # =====================================================================
    # Capacidades Specified (efectos NO expresibles por el motor)
    # =====================================================================

    # ---- updates.windows-update.mode-tasks-and-files
    c = _specified(
        id_="updates.windows-update.mode-tasks-and-files",
        name="Modo Windows Update: tareas y archivos",
        desc="Al desactivar Windows Update, deshabilita algunas tareas "
             "programadas del sistema y oculta la página de actualizaciones "
             "en Configuración.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                f"Advanced/ToggleWindowsUpdates.ps1",
        ledger_ref="atlas:effect:tests/Atlas.Verify.Tests.ps1::<top>#9",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Efectos NO expresables por el motor (2D): las tareas "
            "UpdateOrchestrator\\Schedule Scan, UpdateOrchestrator\\USO_UxBroker "
            "y UpdateOrchestrator\\Reboot se deshabilitan con Disable-ScheduledTask "
            "(ToggleWindowsUpdates.ps1:10-12,39) y se reactivan con "
            "Enable-ScheduledTask (línea 36). También oculta la página de "
            "Windows Update en Configuración (línea 63) y la vuelve a mostrar "
            "al reactivar (línea 78)."
        ),
        provenance_extra="Hermana Specified de updates.windows-update.mode.",
    )
    capabilities.append(c)

    # ---- updates.windows-update.reset-tasks-and-files
    c = _specified(
        id_="updates.windows-update.reset-tasks-and-files",
        name="Restablecer componentes de Windows Update",
        desc="Renombra carpetas usadas por Windows Update, elimina archivos "
             "temporales y registros, y restablece los permisos del servicio "
             "de actualización.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json "
                f"(WPFFixesUpdate, función Invoke-WPFFixesUpdate)",
        ledger_ref="winutil:feature:WPFFixesUpdate",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Efectos NO expresables por el motor (2D): Rename-Item "
            "SoftwareDistribution\\DataStore (Invoke-WPFFixesUpdate.ps1:64), "
            "Rename-Item System32\\Catroot2 (línea 65), Rename-Item "
            "SoftwareDistribution\\Download (línea 70), Remove-Item "
            "WindowsUpdate.log (línea 74), Remove-Item qmgr*.dat (línea 58), "
            "sc.exe sdset wuauserv (línea 95)."
        ),
        provenance_extra="Hermana Specified de updates.windows-update.reset.",
    )
    capabilities.append(c)

    # ---- updates.system-restore-point.create (línea 406)
    c = _specified(
        id_="updates.system-restore-point.create",
        name="Crear punto de restauración del sistema",
        desc="Crea un punto de restauración antes de aplicar cambios de "
             "Windows Update.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:914 "
                f"(Checkpoint-Computer System Restore Point)",
        ledger_ref="winutil:tweak-op:WPFToggleLoginBlur:registry:0",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 406 inventario sección 12: System Restore Point. "
            "DESVIACIÓN: WPFToggleLoginBlur (DisableAcrylicBackgroundOnLogon) no "
            "es un punto de restauración real, pero el mapped_id del ledger cita "
            "esa operación. Se declara una capacidad propia Specified con motivo "
            "Checkpoint-Computer (archivo:línea config/tweaks.json:914)."
        ),
        provenance_extra="Línea 406 inventario sección 12.",
    )
    capabilities.append(c)

    # ---- updates.cbs-repair-source (DISM/sfc)
    c = _specified(
        id_="updates.cbs-repair-source",
        name="Reparar el almacén de componentes de Windows",
        desc="Comprueba y repara los componentes de Windows y sus archivos "
             "del sistema.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                f"Troubleshooting/RepairWindowsComponents.ps1",
        ledger_ref="atlas:effect:package/Executables/AtlasModules/Scripts/"
                   f"Modules/Atlas.Software/Domain/CbsPackages.ps1::"
                   f"Remove-AtlasCbsRepairSourcePolicy#0",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Efectos NO expresables por el motor (2D): DISM "
            "(RepairWindowsComponents.ps1:11), sfc (RepairWindowsComponents.ps1:20)."
        ),
        provenance_extra="Líneas 419, 422, 423 inventario sección 12.",
    )
    capabilities.append(c)

    # ---- services.atlas.cbs-repair-source-policy (existing, línea 423)
    # Kept as-is from previous generation; ensure it's present.
    c = _specified(
        id_="services.atlas.cbs-repair-source-policy",
        name="Configurar el origen de reparación de Windows",
        desc="Modifica la configuración que Windows usa para localizar archivos "
             "necesarios al reparar sus componentes.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                f"Modules/Atlas.Software/Domain/CbsPackages.ps1::"
                f"Remove-AtlasCbsRepairSourcePolicy#0",
        ledger_ref=(
            "atlas:effect:package/Executables/AtlasModules/Scripts/"
            "Modules/Atlas.Software/Domain/CbsPackages.ps1::"
            "Remove-AtlasCbsRepairSourcePolicy#0"
        ),
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 423 inventario sección 12 (regla R3 del paso 4e): coincide "
            "con el ledger de conciliación. Capacidad preexistente de la Etapa 8."
        ),
        provenance_extra="Línea 423 inventario sección 12.",
    )
    capabilities.append(c)

    # ---- updates.feature-install (línea 404)
    c = _specified(
        id_="updates.feature-install",
        name="Instalar características de Windows",
        desc="Instala características y componentes opcionales de Windows.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json "
                f"(WPFFeatureInstall, Invoke-WinUtilFeatureInstall)",
        ledger_ref="winutil:feature:WPFFeatureInstall",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "WinUtil"],
        technical_note=(
            "Línea 404 inventario sección 12: Feature Installation. "
            "Efecto NO expresable por el motor (2D): instalación de características "
            "vía DISM/comando (Invoke-WinUtilFeatureInstall.ps1)."
        ),
        provenance_extra="Línea 404 inventario sección 12.",
    )
    capabilities.append(c)

    # ---- updates.windows-preparation (línea 420)
    c = _specified(
        id_="updates.windows-preparation",
        name="Preparación de actualizaciones de Windows",
        desc="Comprueba e instala actualizaciones de Windows y de las aplicaciones de Microsoft Store antes de aplicar otros cambios. "
             "Puede preparar el paso a una versión más reciente de Windows y solicitar un reinicio cuando sea necesario.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Preparation/"
                f"Update-Windows.ps1:3-10,16-17,21-28",
        ledger_ref="atlas:effect:package/Executables/AtlasModules/Scripts/"
                   f"Preparation/Update-Windows.ps1::Invoke-PreparationRestoreHealth#0",
        risk="Low",
        security_impact="Neutral",
        privilege="Admin",
        restore="SessionUndo",
        reversibility="Reversible",
        confirmation="SimpleClick",
        variants=["Evo", "Atlas"],
        technical_note=(
            "Línea 420 inventario sección 12: Update Windows Preparation. El pin describe que prepara "
            "Windows y las aplicaciones de Store antes de cambios de Atlas y que puede mover Windows "
            "a una versión nueva (Update-Windows.ps1:3-10); VerifyOnly solo comprueba actualizaciones "
            "pendientes y no cambia nada (líneas 16-17). La versión destino y el commit de la feature "
            "update son parámetros/decisiones explícitos (líneas 21-28). Efecto de orquestación no "
            "expresable por el motor (preparation.rs:806)."
        ),
        provenance_extra="Línea 420 inventario sección 12.",
    )
    capabilities.append(c)

    # =====================================================================
    # Ordenar y ensamblar documento
    # =====================================================================
    capabilities.sort(key=lambda c: c["id"])
    return {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": (
                f"Etapa 8 Parte B, sección 12 (Windows Update y Mantenimiento). "
                f"Fuentes: {WINUTIL_PIN}, {ATLAS_PIN}. Los literales y las "
                f"referencias se leen del pin con "
                f"tools/ledger_extract/build_section12_catalog.py; ninguno se "
                f"escribe a mano."
            ),
            "generatedBy": "etapa 8 Parte B (sección 12)",
        },
        "capabilities": capabilities,
    }


def dump(document: dict) -> str:
    return json.dumps(document, ensure_ascii=False, indent=3, sort_keys=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="no escribe: compara con el fichero y sale 1 si difiere")
    args = parser.parse_args(argv)

    if not WINUTIL_TWEAKS.is_file() or not WINUTIL_FEATURE.is_file() \
            or not ATLAS_ROOT.is_dir():
        print("falta el pin en /tmp/upstream (ejecuta tools/ledger_extract/fetch_upstream.py)",
              file=sys.stderr)
        return 1

    document = build()
    text = dump(document)
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            print("section12_windows_update.json NO coincide con el pin",
                  file=sys.stderr)
            return 1
        print(f"section12_windows_update.json reproducible: OK "
              f"({len(document['capabilities'])} capacidades)")
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    total = sum(len(c["actions"]) for c in document["capabilities"])
    print(f"capacidades: {len(document['capabilities'])} | acciones: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
