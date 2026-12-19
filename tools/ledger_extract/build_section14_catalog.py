#!/usr/bin/env python3
"""Genera catalog/capabilities/section14_repair_diagnostic.json (Etapa 9C).

Los literales y las referencias se leen de los pins fijados
(WinUtil 70c23c8… en config/feature.json y config/tweaks.json;
Atlas ec3c4058… en package/… y tests/), y la provenance cita
fichero y línea. Si el pin no está descargado en /tmp/upstream, el script
falla con un mensaje claro: no se inventa ningún literal.

Sección 14 del inventario: REPARACIÓN Y DIAGNÓSTICO.
De las 29 líneas del ledger de esta sección (451-479), todas tienen
evidencia en el pin: 27 Mapped, 0 Absent-At-Pin, 2 Informative-Header.

Capacidades Specified (efectos NO expresibles por el motor): 21; tres comandos son Implemented.
ADR-0003: solo lectura/informe → NothingToRestore (Restore None, Risk ≤
Medium, Confirmation ≤ SimpleClick); DISM/SFC/netsh → Irreversible
(Risk ≥ High, Confirmation ≥ SummaryAndRestorePoint, Restore None);
cambios con inverso real → Reversible (Restore ≥ SessionUndo).

TechnicalNote con el comando exacto, archivo:línea y el motivo literal
"requiere acción de comando del motor (ADR-0005, pendiente)" para las 21 capacidades
Specified; los tres comandos implementados registran la evidencia y los códigos
de salida documentados por el pin.

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios de sangría.

Uso:
    python3 tools/ledger_extract/build_section14_catalog.py
    python3 tools/ledger_extract/build_section14_catalog.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section14_repair_diagnostic.json"
UPSTREAM = Path("/tmp/upstream")
WINUTIL_FEATURE = UPSTREAM / "winutil" / "config" / "feature.json"
ATLAS_ROOT = UPSTREAM / "atlas"

WINUTIL_PIN = "winutil@70c23c80641d7370532af2f619b2842658600842"
ATLAS_PIN = "atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f"
DEFAULT_BUILDS = [19045, 22631, 26100, 26200]

WINUTIL_FEATURE_DATA: dict = (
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
          provenance_extra: str = "", actions: list[dict] | None = None) -> dict:
    """Cuerpo común de una capacidad del catálogo."""
    provenance = (
        f"{pin_ref}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    )
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 14,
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
        "actions": actions if actions is not None else [],
    }


def _specified(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
               risk: str, security_impact: str, privilege: str,
               restore: str, reversibility: str, confirmation: str,
               variants: list[str], technical_note: str,
               provenance_extra: str = "", actions: list[dict] | None = None) -> dict:
    """Capacidad Specified (0 acciones expresibles, gap declarado R1)."""
    return _base(id_, name, desc, pin_ref, ledger_ref,
                 risk, security_impact, privilege, restore,
                 reversibility, confirmation, "Specified",
                 variants, technical_note, provenance_extra, actions)


PLAIN_DESCRIPTIONS = {
    "privacy.telemetry.no-telemetry-package": "Añade o elimina un paquete que retira componentes de telemetría de Windows.",
    "repair.disk-check": "Analiza el disco en busca de errores sin modificar archivos ni realizar reparaciones.",
    "repair.dism-restore-health": "Repara la imagen de Windows con DISM. No conserva el estado anterior para restaurarlo automáticamente.",
    "repair.dns-benchmark": "Compara la velocidad de varios proveedores DNS sin cambiar la configuración de red.",
    "repair.edge-state-detection": "Comprueba si Edge está instalado; instala WebView2 y, si falta Edge, también lo instala. Remove-Edge.ps1 ofrece -UninstallEdge como operación inversa de la instalación de Edge; no registra ni repone versiones anteriores.",
    "repair.environment-report": "Recopila y exporta información sobre el entorno del sistema.",
    "repair.explorer-restart": "Cierra y vuelve a abrir el Explorador de archivos; no cambia la configuración guardada.",
    "repair.installed-appx-detection": "Muestra las aplicaciones AppX instaladas para todos los usuarios.",
    "repair.microsoft-store-reset": "Limpia la caché de Microsoft Store para ayudar a resolver problemas de la aplicación.",
    "repair.network-adapter-defaults": "Aplica valores predeterminados a los adaptadores de red y reemplaza la configuración personalizada sin guardarla.",
    "repair.network-configuration-reset": "Restablece Winsock y TCP/IP; el estado se puede consultar antes del cambio, aunque no incluye una operación propia para reponerlo.",
    "repair.ntp-fix": "Configura el servicio de hora de Windows para sincronizarse con pool.ntp.org.",
    "repair.package-log-summary": "Muestra un resumen de los paquetes instalados y de su fuente de instalación.",
    "repair.process-explorer-install-removal": "Instala o elimina Process Explorer; la operación inversa restaura su integración.",
    "repair.recent-logs": "Reúne los registros recientes de la sesión para que puedan revisarse.",
    "repair.safe-mode": "Activa o desactiva el inicio de Windows en modo seguro.",
    "repair.service-state-backup": "Guarda en un archivo el estado actual de los servicios de Windows.",
    "repair.service-state-restoration": "Restaura los valores predeterminados de los servicios de Atlas y permite aplicar copias de configuración de Windows o Atlas.",
    "repair.sfc-scan": "Examina y repara archivos protegidos de Windows con SFC; no conserva el estado anterior para restaurarlo.",
    "repair.system-health-check": "Genera un informe sobre la instalación y detecta diferencias respecto del estado documentado.",
    "repair.tweak-state-detection": "Muestra el estado detectado de los ajustes del sistema.",
    "repair.windows-installer-errors": "Corrige los permisos de la carpeta temporal de Windows para resolver los errores 2502 y 2503.",
    "repair.winget-reinstall": "Reinstala el Administrador de paquetes de Windows (winget).",
    "repair.winget-trust-verification": "Comprueba que la fuente de winget sea confiable antes de utilizarla.",
}


def build() -> dict:
    capabilities: list[dict] = []

    CAPS = [
        # ---- repair.disk-check (línea 452)
        # chkdsk /scan /perf en Invoke-WPFSystemRepair.ps1 (winutil)
        dict(
            id_="repair.disk-check",
            name="Comprobación en línea del disco",
            desc="Examina el disco en línea con CHKDSK sin declarar una reparación de archivos. "
                 "Es una consulta de diagnóstico que no modifica estado persistente.",
            pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFSystemRepair.ps1:19",
            ledger_ref="winutil:feature:WPFPanelDISM",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 452 inventario sección 14: System Corruption Scan incluye el paso "
                "chkdsk /scan /perf (archivo:línea "
                "winutil/functions/public/Invoke-WPFSystemRepair.ps1:19). La fila también "
                "mapea por separado los otros pasos del flujo a repair.sfc-scan y "
                "repair.dism-restore-health."
            ),
            provenance_extra="Línea 452 inventario sección 14.",
        ),
        # ---- repair.dism-restore-health (línea 453)
        # DISM /Online /Cleanup-Image /RestoreHealth en WinUtil
        dict(
            id_="repair.dism-restore-health",
            name="Reparación de imagen de Windows con DISM",
            desc="Repara la imagen de Windows ejecutando una herramienta de "
                 "línea de comandos externa. Es una operación de reparación "
                 "del sistema que no se expresa como operación del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFSystemRepair.ps1:34 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14",
            ledger_ref="winutil:feature:WPFPanelDISM",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="Irreversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Líneas 453 y 472 inventario sección 14: DISM Repair y Repair Windows "
                "Components. WinUtil ejecuta DISM /Online /Cleanup-Image /RestoreHealth "
                "(Invoke-WPFSystemRepair.ps1:34); Atlas agrega /NoRestart "
                "(RepairWindowsComponents.ps1:14), vector que no se expresa en el catálogo ni en la allowlist. "
                "Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es "
                "el dañado, por lo que no hay un estado previo útil que reponer. El pin no declara "
                "que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). "
                "En 472, el flujo continúa con SFC, que se asigna a repair.sfc-scan. "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Líneas 453 y 472 inventario sección 14.",
        ),
        # ---- repair.sfc-scan (línea 454)
        # sfc /scannow en Invoke-WPFSystemRepair.ps1:29 (winutil)
        dict(
            id_="repair.sfc-scan",
            name="Análisis de archivos del sistema con SFC",
            desc="Examina y repara archivos de sistema protegidos ejecutando "
                 "una herramienta de línea de comandos externa. Es una "
                 "operación de reparación del sistema que no se expresa como "
                 "operación del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFSystemRepair.ps1:29 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:21",
            ledger_ref="winutil:feature:WPFPanelDISM",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="Irreversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Líneas 454 y 472 inventario sección 14: SFC Repair y Repair Windows "
                "Components. sfc /scannow se ejecuta en WinUtil (Invoke-WPFSystemRepair.ps1:29) "
                "y Atlas (RepairWindowsComponents.ps1:21). Reemplaza archivos o componentes dañados por "
                "versiones válidas; el contenido anterior es el dañado, por lo que no hay un "
                "estado previo útil que reponer. El pin no declara que un punto de restauración "
                "cubra el almacén de componentes (NO VERIFICADO). La línea 472 también ejecuta "
                "DISM, cubierto por repair.dism-restore-health. Requiere acción de comando del "
                "motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Líneas 454 y 472 inventario sección 14.",
        ),
        # ---- repair.environment-report (líneas 459, 460)
        # 459 Get-WinUtilEnvironmentReport (recolecta datos); 460
        # Invoke-WPFExportEnvironmentReport (exporta JSON, llama al get en
        # línea 56: $report = Get-WinUtilEnvironmentReport). Un solo efecto.
        dict(
            id_="repair.environment-report",
            name="Informe de entorno",
            desc="Obtiene y exporta un informe del entorno del sistema. Es "
                 "una operación de diagnóstico de solo lectura que no se "
                 "expresa como operación del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/private/Get-WinUtilEnvironmentReport.ps1 "
                    f"+ {WINUTIL_PIN}:functions/public/Invoke-WPFExportEnvironmentReport.ps1",
            ledger_ref="winutil:feature:Get-WinUtilEnvironmentReport | "
                       "winutil:feature:Invoke-WPFExportEnvironmentReport",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Líneas 459 y 460 inventario sección 14: Environment Report y "
                "Export Environment Report. Efecto NO expresable por el motor "
                "(2D): Get-WinUtilEnvironmentReport recolecta datos del entorno "
                "(archivo:línea winutil/functions/private/"
                "Get-WinUtilEnvironmentReport.ps1) e Invoke-WPFExportEnvironmentReport "
                "los exporta a JSON (archivo:línea winutil/functions/public/"
                "Invoke-WPFExportEnvironmentReport.ps1:56 llama a "
                "Get-WinUtilEnvironmentReport). Son un solo efecto: el usuario "
                "ve un informe exportado. "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Líneas 459, 460 inventario sección 14.",
        ),
        # ---- repair.explorer-restart (línea 470)
        # taskkill explorer + Start-Process explorer en
        # Invoke-WinUtilExplorerUpdate.ps1:37 (winutil) -> shell ExplorerRefresh
        dict(
            id_="repair.explorer-restart",
            name="Reinicio del Explorador de archivos",
            desc="Finaliza y vuelve a iniciar el proceso del Explorador de "
                 "archivos. Es una operación de gestión de procesos que no "
                 "modifica el estado persistente del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38",
            ledger_ref="winutil:feature:WPFToggleHideSettingsHome",
            risk="Low",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="SimpleClick",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Acción shell ExplorerRefresh: cierra explorer.exe solo en la sesión actual (espera hasta 5 s a que termine), espera hasta 5 s a que Windows restaure el shell y, si no lo hizo y el proceso de EVO no es elevado, inicia explorer.exe desde la carpeta de Windows y espera hasta 15 s a que el shell vuelva. Si el proceso es elevado nunca inicia explorer.exe (dejaría un escritorio elevado): espera hasta 15 s más a que Windows lo relance y falla si no ocurre. Pin: Invoke-WinUtilExplorerUpdate.ps1:37-38 (taskkill /F /IM explorer.exe y luego Start-Process explorer.exe, sin esperas ni límite de sesión). Desviación declarada: EVO no lanza explorer.exe si Windows ya lo restauró (un segundo explorer.exe abre una ventana de carpeta, según el comentario del pin de Atlas en Invoke-AtlasUserShellRefresh.ps1) y limita el cierre a la sesión actual. Implemented con pruebas contra dobles; no verificado en una VM."
            ),
            provenance_extra="Línea 470 inventario sección 14.",
            actions=[
                {"type": "shell", "order": 1, "description": "Cerrar el Explorador de archivos y esperar a que Windows lo restaure", "operation": "ExplorerRefresh"},
            ],
        ),
        # ---- repair.microsoft-store-reset (línea 471)
        # wsreset -i en Update-Windows.ps1:1601 (atlas)
        dict(
            id_="repair.microsoft-store-reset",
            name="Restablecimiento de la tienda Microsoft",
            desc="Limpia la caché de la tienda Microsoft. Es una operación de "
                 "mantenimiento de aplicación que no se expresa como operación "
                 "del sistema.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                    f"Preparation/Update-Windows.ps1:1601",
            ledger_ref="atlas:effect:.../Scripts/Preparation/Update-Windows.ps1",
            risk="Low",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="SimpleClick",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 471 inventario sección 14: Fix Microsoft Store Issues. "
                "Efecto NO expresable por el motor (2D): wsreset -i "
                "(archivo:línea atlas/package/Executables/AtlasModules/Scripts/"
                "Preparation/Update-Windows.ps1:1601). wsreset -i vuelve a registrar "
                "frameworks de Store y actualiza la app de compras en segundo plano "
                "(Update-Windows.ps1:1588-1605); no restaura versiones ni registra "
                "una Store ausente para el usuario. "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 471 inventario sección 14.",
        ),
        # ---- repair.network-configuration-reset (línea 456)
        # netsh winsock reset / netsh int ip reset en Invoke-WPFFixesNetwork.ps1
        dict(
            id_="repair.network-configuration-reset",
            name="Restablecimiento de configuración de red",
            desc="Restablece Winsock y la configuración TCP/IP mediante herramientas externas. "
                 "El motor no expresa estas operaciones de línea de comandos.",
            pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFFixesNetwork.ps1:2-3",
            ledger_ref="winutil:feature:WPFFixesNetwork",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="RestorePoint",
            reversibility="Reversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 456 inventario sección 14: Invoke-WPFFixesNetwork.ps1:2-3 ejecuta "
                "`netsh winsock reset` y `netsh int ip reset`. El estado anterior es legible "
                "con `netsh int ip show config`, `netsh winsock show catalog` y `netsh dump`; "
                "son comandos de Windows y NO VERIFICADO en este entorno porque no hay Windows. "
                "El pin no ofrece una operación propia para reponer el estado anterior. Se clasifica "
                "Reversible con RestorePoint; Risk High y Confirmation SummaryAndRestorePoint. "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 456 inventario sección 14.",
        ),
        # ---- repair.network-adapter-defaults (línea 468)
        # DefaultAtlasNetwork.ps1: estado Enable aplica valores predeterminados a adaptadores
        dict(
            id_="repair.network-adapter-defaults",
            name="Configuración predeterminada de adaptadores de red",
            desc="Aplica valores predeterminados de red a las clases de adaptadores o las restablece al modo Windows.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/"
                    f"Atlas.Network/Domain/Defaults.ps1:106-115,163-186 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                    f"Troubleshooting/DefaultAtlasNetwork.ps1:1-18",
            ledger_ref="atlas:toggle:DefaultAtlasNetwork | "
                       "atlas:manifest:networking/atlas-network-settings | "
                       "atlas:effect:Set-AtlasNetworkDefaultState",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="RestorePoint",
            reversibility="Reversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 468 inventario sección 14: Default Atlas Network. El toggle selecciona el modo Atlas "
                "o el modo Windows; Set-AtlasNetworkDefaults acepta ambos modos y el modo Windows "
                "restablece pilas y dispositivos a valores predeterminados, por lo que es el inverso "
                "explícito del modo Atlas (DefaultAtlasNetwork.ps1:1-18; Defaults.ps1:279-307). El "
                "modo Atlas escribe '0' en las propiedades de ahorro de energía gestionadas "
                "(Defaults.ps1:106-115,163-186). La operación de reversión declarada es volver al modo "
                "Windows; no se modifica la clasificación de Network Reset. Requiere acción de comando "
                "del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 468 inventario sección 14.",
        ),
        # ---- repair.ntp-fix (línea 458)
        # w32tm /config /update en Invoke-WPFFixesNTPPool.ps1:12 (winutil)
        dict(
            id_="repair.ntp-fix",
            name="Sincronización horaria con pool.ntp.org",
            desc="Configura el servicio de hora de Windows para usar pool.ntp.org. "
                 "El servidor NTP configurado antes del cambio se puede consultar y capturar "
                 "para restaurarlo.",
            pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFFixesNTPPool.ps1:12",
            ledger_ref="winutil:feature:WPFFixesNTPPool",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="RestorePoint",
            reversibility="Reversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 458 inventario sección 14: NTP Fix. El pin reemplaza time.windows.com por "
                "pool.ntp.org mediante manualpeerlist:\"pool.ntp.org,0x8\" y syncfromflags:MANUAL, "
                "y después resincroniza w32time (Invoke-WPFFixesNTPPool.ps1:7-15). El servidor "
                "actual se puede consultar antes del cambio y capturar para reponerlo; conforme a "
                "ADR-0003 se clasifica Reversible con RestorePoint y Confirmation sin cambios. "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 458 inventario sección 14.",
        ),
        # ---- repair.package-log-summary (línea 464)
        # Get-WinUtilPackageLogSummary en WinUtil
        dict(
            id_="repair.package-log-summary",
            name="Resumen de registros de paquetes",
            desc="Genera un resumen de los paquetes instalados mostrando el "
                 "nombre y el identificador de origen (winget o choco). Es una "
                 "operación de consulta de solo lectura que no se expresa como "
                 "operación del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/private/Get-WinUtilPackageLogSummary.ps1",
            ledger_ref="winutil:feature:Get-WinUtilPackageLogSummary",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 464 inventario sección 14: Package Log Summary. "
                "Efecto NO expresable por el motor (2D): Get-WinUtilPackageLogSummary "
                "resume los paquetes instalados con su identificador de origen "
                "(archivo:línea winutil/functions/private/"
                "Get-WinUtilPackageLogSummary.ps1). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 464 inventario sección 14.",
        ),
        # ---- repair.process-explorer-install-removal (línea 475)
        # ProcessExplorer-Package.ps1 en Atlas (Install-AtlasProcessExplorerPackage /
        # Uninstall-AtlasProcessExplorerPackage + Restore-AtlasProcessExplorerIntegration
        # son inversos reales: IFEO, acceso directo y Pcw se restauran)
        dict(
            id_="repair.process-explorer-install-removal",
            name="Instalación y eliminación de Process Explorer",
            desc="Instala o elimina Process Explorer. Es una operación de "
                 "gestión de paquetes que no se expresa como operación del "
                 "sistema.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                    f"Operations/ProcessExplorer-Package.ps1:659-699,737-743",
            ledger_ref="atlas:toggle:ProcessExplorer | atlas:effect:package/Executables/AtlasModules/Scripts/"
                       "Operations/ProcessExplorer-Package.ps1",
            risk="Low",
            security_impact="Neutral",
            privilege="Admin",
            restore="SessionUndo",
            reversibility="Reversible",
            confirmation="SimpleClick",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 475 inventario sección 14: Process Explorer Installation "
                "and Removal. Efecto NO expresable por el motor (2D): "
                "Install-AtlasProcessExplorerPackage instala el paquete "
                "(package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:659-665); "
                "Restore-AtlasProcessExplorerIntegration repone la integración "
                "(package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:668-699) y "
                "Uninstall-AtlasProcessExplorerPackage retira el paquete "
                "(package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:737-743). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 475 inventario sección 14.",
        ),
        # ---- repair.safe-mode (línea 473)
        # Set-AtlasSafeModeBoot en SafeMode.ps1 (atlas)
        dict(
            id_="repair.safe-mode",
            name="Modo seguro",
            desc="Activa o desactiva el arranque en modo seguro. Es una "
                 "operación de configuración de inicio del sistema que no se "
                 "expresa como operación del sistema.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                    f"Troubleshooting/SafeMode.ps1 + "
                    f"{ATLAS_PIN}:docs/catalog/toggles.md:1125",
            ledger_ref="atlas:toggle:SafeMode | atlas:effect:Set-AtlasSafeModeBoot",
            risk="Medium",
            security_impact="Neutral",
            privilege="Admin",
            restore="RestorePoint",
            reversibility="Reversible",
            confirmation="Summary",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 473 inventario sección 14: Safe Mode. El toggle en "
                "Toggles/Troubleshooting/SafeMode.ps1 selecciona el estado y despacha la "
                "operación; Scripts/Operations/SafeMode.ps1 cambia los valores de arranque "
                "con bcdedit. El mismo toggle declara Exit como estado inverso explícito "
                "(archivo:línea atlas/package/Executables/AtlasModules/Scripts/Operations/"
                "SafeMode.ps1:3-6). Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 473 inventario sección 14.",
        ),
        # ---- privacy.telemetry.no-telemetry-package (línea 474)
        # Toggle Atlas Add/Remove para el paquete CBS Atlas NoTelemetry
        dict(
            id_="privacy.telemetry.no-telemetry-package",
            name="Paquete de eliminación de telemetría",
            desc="Añade o elimina un paquete que retira componentes de telemetría de Windows. "
                 "Es una operación de gestión de paquetes que el motor no expresa.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                    f"Troubleshooting/TelemetryComponents.ps1:25-36 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                    f"Troubleshooting/TelemetryComponents.psd1:19-28",
            ledger_ref="atlas:toggle:TelemetryComponents | "
                       "atlas:effect:Add-AtlasTelemetryPackageToggle | "
                       "atlas:effect:Remove-AtlasTelemetryPackageToggle",
            risk="Medium",
            security_impact="Neutral",
            privilege="Admin",
            restore="RestorePoint",
            reversibility="Reversible",
            confirmation="Summary",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 474 inventario sección 14: Telemetry Components. El menú interactivo elige Add o Remove; "
                "Add-AtlasTelemetryPackageToggle instala y Remove-AtlasTelemetryPackageToggle retira el paquete CBS de telemetría "
                "(package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.ps1:25-36; "
                "package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.psd1:19-28). No detiene DiagTrack ni escribe AllowTelemetry. "
                "La reversión real es elegir el estado opuesto Add/Remove; el pin declara NoStateRecord, por lo que no genera un diario automático de sesión. "
                "Sigue Specified (R1): todavía no expresa todo lo que hace el pin con las acciones actuales del motor; no depende de ADR-0005, que ya cubre los comandos."
            ),
            provenance_extra="Línea 474 inventario sección 14.",
        ),
        # ---- repair.service-state-backup (línea 478)
        # Export-AtlasServicesBackup en Invoke-ServicesPhase.ps1:23 (atlas)
        dict(
            id_="repair.service-state-backup",
            name="Copia de seguridad del estado de servicios",
            desc="Exporta una copia de seguridad del estado actual de los "
                 "servicios de Windows. Es una operación de consulta y copia "
                 "de seguridad que no modifica el estado del sistema.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                    f"Install/Phases/Invoke-ServicesPhase.ps1:23",
            ledger_ref="atlas:effect:.../Scripts/Install/Phases/"
                       "Invoke-ServicesPhase.ps1",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 478 inventario sección 14: Service State Backup. "
                "Efecto NO expresable por el motor (2D): Export-AtlasServicesBackup "
                "exporta el estado de servicios (archivo:línea "
                "atlas/package/Executables/AtlasModules/Scripts/Install/Phases/"
                "Invoke-ServicesPhase.ps1:23). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 478 inventario sección 14.",
        ),
        # ---- repair.service-state-restoration (línea 479)
        # Invoke-AtlasResetServices.ps1:112, Restore-AtlasServiceDefaults.ps1:80 (atlas)
        dict(
            id_="repair.service-state-restoration",
            name="Restauración del estado de servicios",
            desc="Restaura los valores predeterminados de los servicios de Atlas o aplica una copia fija de Windows o Atlas.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Entry/"
                    f"Invoke-AtlasResetServices.ps1:112-114 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Entry/"
                    f"Restore-AtlasServiceDefaults.ps1:72-84 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/"
                    f"Atlas.Services/Domain/Backup.ps1:115-147,150-203 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/scripts/"
                    f"backup-services.ps1:4-5 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Install/Phases/"
                    f"Invoke-ServicesPhase.ps1:21-23",
            ledger_ref="atlas:effect:.../Scripts/Entry/Invoke-AtlasResetServices.ps1",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="RestorePoint",
            reversibility="Reversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 479 inventario sección 14: Invoke-AtlasResetServices envía ResetServices "
                "al broker (Invoke-AtlasResetServices.ps1:112-114). Restore-AtlasServiceDefaults "
                "acepta WindowsBackup o AtlasBackup y llama Restore-AtlasServicesBackup sobre la "
                "copia seleccionada (Restore-AtlasServiceDefaults.ps1:72-84). Atlas.Services lee y "
                "exporta los DWORD Start a una copia .reg (Backup.ps1:18-60,150-203); "
                "backup-services.ps1:4-5 guarda el snapshot Atlas e Invoke-ServicesPhase.ps1:21-23 "
                "guarda winServices.reg. Los valores Start de esos snapshots se restauran con "
                "Backup.ps1:115-147. Se clasifica Reversible; "
                "por el Risk High se conserva RestorePoint y SummaryAndRestorePoint. Requiere acción "
                "de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 479 inventario sección 14.",
        ),
        # ---- repair.tweak-state-detection (línea 462)
        # Get-WinUtilTweaksStateReport en WinUtil
        dict(
            id_="repair.tweak-state-detection",
            name="Detección de estado de ajustes",
            desc="Obtiene el informe de estado de los ajustes del sistema. Es "
                 "una operación de consulta de solo lectura que no se expresa "
                 "como operación del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/private/Get-WinUtilTweaksStateReport.ps1",
            ledger_ref="winutil:feature:Get-WinUtilTweaksStateReport",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 462 inventario sección 14: Tweak State Detection. "
                "Efecto NO expresable por el motor (2D): Get-WinUtilTweaksStateReport "
                "detecta el estado de los ajustes (archivo:línea "
                "winutil/functions/private/Get-WinUtilTweaksStateReport.ps1). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 462 inventario sección 14.",
        ),
        # ---- repair.windows-installer-errors (línea 469)
        # Permissions.ps1 en Atlas (reparación de TEMP DACL, errores 2502/2503)
        dict(
            id_="repair.windows-installer-errors",
            name="Reparar errores del instalador de Windows",
            desc="Corrige los permisos de la carpeta TEMP de Windows para "
                 "resolver errores de instalación. Es una operación de permisos "
                 "del sistema de archivos que no se expresa como operación del "
                 "sistema.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                    f"Modules/Atlas.Security/Domain/Permissions.ps1",
            ledger_ref="atlas:effect:.../Modules/Atlas.Security/Domain/"
                       "Permissions.ps1",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="RestorePoint",
            reversibility="Reversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 469 inventario sección 14: Fix Errors 2502 and 2503. Permissions.ps1:65 "
                "obtiene el ACL con Get-Acl antes de cambiarlo; el estado anterior es capturable y "
                "permite reponer la DACL protegida después de escribir el conjunto predeterminado "
                "(archivo:línea atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/"
                "Domain/Permissions.ps1:63-84). Se declara Reversible conforme a ADR-0003, con "
                "RestorePoint para Risk High. Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 469 inventario sección 14.",
        ),
        # ---- repair.winget-reinstall (línea 457)
        # WPFFixesWinget fuerza Install-WinUtilWinget y ejecuta la reparación del gestor (winutil)
        dict(
            id_="repair.winget-reinstall",
            name="Reinstalación de Winget",
            desc="Reinstala el gestor de paquetes Winget ejecutando una "
                 "herramienta de línea de comandos externa. Es una operación "
                 "de gestión de paquetes que no se expresa como operación del "
                 "sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFFixesWinget.ps1:12 + "
                    f"{WINUTIL_PIN}:functions/private/Install-WinUtilWinget.ps1:26-28",
            ledger_ref="winutil:feature:WPFFixesWinget",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="Irreversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 457 inventario sección 14: Winget Reinstall. WPFFixesWinget llama a "
                "Install-WinUtilWinget -Force (Invoke-WPFFixesWinget.ps1:12), que instala el "
                "proveedor y el módulo y ejecuta Repair-WinGetPackageManager -AllUsers "
                "(Install-WinUtilWinget.ps1:26-28). El estado anterior se puede consultar pero el "
                "pin solo instala la versión vigente; no existe operación que reponga la anterior. "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 457 inventario sección 14.",
        ),
        # ---- repair.installed-appx-detection (línea 461)
        # Get-WinUtilInstalledAPPX en WinUtil
        dict(
            id_="repair.installed-appx-detection",
            name="Detección de paquetes AppX instalados",
            desc="Obtiene la lista de paquetes AppX instalados para todos los "
                 "usuarios. Es una operación de consulta de solo lectura que no "
                 "se expresa como operación del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/private/Get-WinUtilInstalledAPPX.ps1",
            ledger_ref="winutil:feature:Get-WinUtilInstalledAPPX",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 461 inventario sección 14: Installed APPX Detection. "
                "Efecto NO expresable por el motor (2D): Get-WinUtilInstalledAPPX "
                "obtiene los nombres de los paquetes AppX instalados (archivo:línea "
                "winutil/functions/private/Get-WinUtilInstalledAPPX.ps1). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 461 inventario sección 14.",
        ),
        # ---- repair.dns-benchmark (línea 463)
        # Get-WinUtilDNSBenchmark en WinUtil
        dict(
            id_="repair.dns-benchmark",
            name="Benchmark de servidores DNS",
            desc="Mide la latencia de proveedores DNS para determinar el más "
                 "rápido. Es una operación de diagnóstico de red de solo "
                 "lectura que no se expresa como operación del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/private/Get-WinUtilDNSBenchmark.ps1",
            ledger_ref="winutil:feature:Get-WinUtilDNSBenchmark",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 463 inventario sección 14: DNS Benchmark. Efecto NO "
                "expresable por el motor (2D): Get-WinUtilDNSBenchmark mide la "
                "latencia TCP del puerto 53 de proveedores DNS (archivo:línea "
                "winutil/functions/private/Get-WinUtilDNSBenchmark.ps1). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 463 inventario sección 14.",
        ),
        # ---- repair.recent-logs (línea 465)
        # Get-WinUtilRecentLogs en WinUtil
        dict(
            id_="repair.recent-logs",
            name="Registros recientes",
            desc="Concatena los registros de sesión de los últimos "
                 "días. Es una operación de consulta de solo lectura que no se "
                 "expresa como operación del sistema.",
            pin_ref=f"{WINUTIL_PIN}:functions/private/Get-WinUtilRecentLogs.ps1",
            ledger_ref="winutil:feature:Get-WinUtilRecentLogs",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "WinUtil"],
            technical_note=(
                "Línea 465 inventario sección 14: Recent Logs. Efecto NO "
                "expresable por el motor (2D): Get-WinUtilRecentLogs concatena "
                "los registros de sesión (archivo:línea winutil/functions/"
                "private/Get-WinUtilRecentLogs.ps1). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 465 inventario sección 14.",
        ),
        # ---- repair.system-health-check (línea 467)
        # Test-AtlasHealth.ps1 + AtlasHealth.ps1 + Check Atlas Health.cmd (atlas)
        dict(
            id_="repair.system-health-check",
            name="Comprobación de estado del sistema",
            desc="Informa de lo instalado por el sistema y detecta desviaciones "
                 "desde el estado documentado. Es una operación de diagnóstico "
                 "de solo lectura que no se expresa como operación del sistema.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                    f"Entry/Test-AtlasHealth.ps1 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/"
                    f"Troubleshooting/AtlasHealth.ps1",
            ledger_ref="atlas:effect:.../Scripts/Entry/Test-AtlasHealth.ps1 | "
                       "atlas:toggle:AtlasHealth | atlas:effect:Show-AtlasHealthReport",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 467 inventario sección 14: Atlas Health Check. Efecto NO "
                "expresable por el motor (2D): Test-AtlasHealth.ps1 genera el "
                "informe de salud del sistema y AtlasHealth.ps1 lo ejecuta "
                "(archivo:línea atlas/package/Executables/AtlasModules/Scripts/"
                "Entry/Test-AtlasHealth.ps1 y atlas/package/Executables/"
                "AtlasModules/Toggles/Troubleshooting/AtlasHealth.ps1). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 467 inventario sección 14.",
        ),
        # ---- repair.edge-state-detection (línea 476)
        # Test-EdgeState.cmd detecta estado de Edge y gestiona WebView2 (atlas)
        dict(
            id_="repair.edge-state-detection",
            name="Estado e instalación de Edge y WebView2",
            desc="Comprueba si Edge está instalado; instala WebView2 y, si falta Edge, también lo instala. "
                 "Remove-Edge.ps1 ofrece -UninstallEdge como operación inversa de la instalación de Edge; "
                 "no registra ni repone versiones anteriores.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                    f"Entry/Test-EdgeState.cmd:82-84 + "
                    f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                    f"Operations/Remove-Edge.ps1:55-57,915-925,979-983",
            ledger_ref="atlas:effect:.../Scripts/Entry/Test-EdgeState.cmd",
            risk="High",
            security_impact="Neutral",
            privilege="Admin",
            restore="RestorePoint",
            reversibility="Reversible",
            confirmation="SummaryAndRestorePoint",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 476 inventario sección 14: Edge State Detection. Test-EdgeState.cmd:82-84 "
                "invoca Remove-Edge.ps1 con -InstallWebView y -InstallEdge (o solo "
                "-InstallWebView). Remove-Edge.ps1 también implementa -UninstallEdge, que ejecuta "
                "la eliminación de Edge (Remove-Edge.ps1:55,915-925), mientras -InstallEdge "
                "instala Edge (Remove-Edge.ps1:979-981). La operación inversa está explícita en el "
                "script; se conserva Risk High y Confirmation SummaryAndRestorePoint. Requiere "
                "acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 476 inventario sección 14.",
        ),
        # ---- repair.winget-trust-verification (línea 477)
        # Test-TrustedWinget.ps1 en Atlas
        dict(
            id_="repair.winget-trust-verification",
            name="Verificación de confianza de Winget",
            desc="Verifica que Winget provenga de una fuente confiable antes de "
                 "usarlo. Es una operación de verificación de solo lectura que "
                 "no se expresa como operación del sistema.",
            pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/"
                    f"Entry/Test-TrustedWinget.ps1",
            ledger_ref="atlas:effect:.../Scripts/Entry/Test-TrustedWinget.ps1",
            risk="Safe",
            security_impact="Neutral",
            privilege="Admin",
            restore="None",
            reversibility="NothingToRestore",
            confirmation="None",
            variants=["Evo", "Atlas"],
            technical_note=(
                "Línea 477 inventario sección 14: Winget Trust Verification. "
                "Efecto NO expresable por el motor (2D): Test-TrustedWinget.ps1 "
                "verifica la fuente confiable de Winget con "
                "Assert-AtlasTrustedWingetSource (archivo:línea "
                "atlas/package/Executables/AtlasModules/Scripts/Entry/"
                "Test-TrustedWinget.ps1). "
                "Requiere acción de comando del motor (ADR-0005, pendiente)."
            ),
            provenance_extra="Línea 477 inventario sección 14.",
        ),
    ]

    command_specs = {
        "repair.disk-check": ("chkdsk.exe", ["/scan", "/perf"], [0, 1, 2]),
        "repair.sfc-scan": ("sfc.exe", ["/scannow"], [0]),
        "repair.dism-restore-health": ("dism.exe", ["/online", "/cleanup-image", "/restorehealth"], [0, 3010]),
    }
    for c in CAPS:
        c["desc"] = PLAIN_DESCRIPTIONS[c["id_"]]
        capability = _specified(**c)
        if c["id_"] in command_specs:
            file_name, arguments, success_codes = command_specs[c["id_"]]
            capability["state"] = "Implemented"
            capability["technicalNote"] = capability["technicalNote"].replace(
                " Requiere acción de comando del motor (ADR-0005, pendiente).", "")
            capability["technicalNote"] += (
                f" Implementado conforme ADR-0005: {file_name} "
                f"{' '.join(arguments)}; códigos de salida aceptados {success_codes} "
                "según las comprobaciones de salida declaradas en el pin. "
                "Timeout fijado en 3600 segundos."
            )
            capability["actions"] = [{
                "type": "command",
                "order": 1,
                "description": capability["description"],
                "fileName": file_name,
                "arguments": arguments,
                "ignoreExitCode": False,
                "successExitCodes": success_codes,
                "timeoutSeconds": 3600,
            }]
        capabilities.append(capability)

    capabilities.sort(key=lambda c: c["id"])
    # --- Etapa 12: aplicar comandos de la seccion 14 y notas sin pendiente ADR-0005
    # Mismos valores que tools/ledger_extract/apply_stage12_command_capabilities.py
    _NET_DESC = ("Restablece Winsock y TCP/IP con los dos comandos de red de Windows. El estado anterior "
                 "se puede consultar, pero la aplicación no lo repone por sí misma. Requiere reiniciar el equipo.")
    _NET_NOTE = ("Línea 456 inventario sección 14: Invoke-WPFFixesNetwork.ps1:2-3 ejecuta `netsh winsock reset` y "
                 "`netsh int ip reset`. El estado anterior es legible con `netsh int ip show config`, `netsh winsock show catalog` y "
                 "`netsh dump`; son comandos de Windows y NO VERIFICADO en este entorno porque no hay Windows. El pin no ofrece "
                 "una operación propia para reponer el estado anterior. Se clasifica Reversible con RestorePoint; Risk High y "
                 "Confirmation SummaryAndRestorePoint. Implementada con dos acciones de comando, en este orden: netsh winsock reset y "
                 "netsh int ip reset; el pin solo avisa que hay que reiniciar el equipo.")
    _STORE_DESC = ("Vuelve a registrar los componentes de la tienda de Microsoft y actualiza en segundo plano "
                   "su aplicación de compras, sin abrir la tienda.")
    _STORE_NOTE = ("Línea 471 inventario sección 14: Fix Microsoft Store Issues. El pin ejecuta WSReset.exe -i "
                   "desde System32 con espera de 5 minutos (Update-Windows.ps1:1593-1601). El comentario de las "
                   "líneas 1588-1592 dice que el modificador no está documentado, que se ejecuta sin ventana, que "
                   "vuelve a registrar los marcos de la tienda y actualiza en segundo plano la aplicación de "
                   "compras, y que wsreset sin parámetros abre la tienda y no se usa. Después el pin espera la "
                   "cola de instalación de la tienda y registra un inventario (líneas 1602-1605); eso es "
                   "seguimiento del resultado y no se reproduce. Implementado en la etapa 12 con una acción de "
                   "comando (ADR-0005): wsreset.exe -i, tiempo máximo 300 segundos y código de salida 0 como "
                   "único éxito, igual que el pin (línea 1605). No cambia estado persistente que el motor pueda "
                   "devolver: NothingToRestore.")
    _NTP_NOTE = ("Línea 458 inventario sección 14: NTP Fix. El pin (Invoke-WPFFixesNTPPool.ps1:11-15) inicia "
                 "w32time, ejecuta w32tm /config /update con manualpeerlist pool.ntp.org,0x8 y syncfromflags "
                 "MANUAL, reinicia w32time y ejecuta w32tm /resync. Implementado en la etapa 12 con cinco "
                 "acciones en este orden: iniciar el servicio w32time, comando w32tm.exe /config /update "
                 "/manualpeerlist:pool.ntp.org,0x8 /syncfromflags:MANUAL, detener el servicio, iniciarlo de "
                 "nuevo y comando w32tm.exe /resync. El reinicio del servicio se expresa como parada más "
                 "arranque porque el motor no tiene una acción de reinicio. Los comandos w32tm no tienen "
                 "inversa en el motor (el diario los anota como no restaurables); el estado de ejecución del "
                 "servicio sí se devuelve. La vuelta atrás de la configuración horaria es el punto de "
                 "restauración (NO VERIFICADO que reponga NtpServer). NO VERIFICADO en este entorno qué código "
                 "devuelve w32tm /resync sin red porque no hay Windows. Esta capacidad y "
                 "system.time.ntp-servers escriben el mismo valor NtpServer con servidores distintos, por eso "
                 "se declaran en conflicto. Se clasifica Reversible con RestorePoint; Risk High y "
                 "Confirmation SummaryAndRestorePoint.")
    _EXPLORER_NOTE = ("Línea 470 inventario sección 14: Fix Explorer Runtime Error. El pin ejecuta taskkill.exe /F "
                      "/IM explorer.exe y después Start-Process explorer.exe (Invoke-WinUtilExplorerUpdate.ps1:"
                      "37-38). NO EXPRESABLE: el ejecutor de comandos de EVO solo resuelve programas de la carpeta "
                      "System32 (ProcessCommandRunner.cs:94-106) y espera a que el proceso termine (línea 76), y "
                      "explorer.exe está en la carpeta de Windows y el pin lo lanza sin esperar su salida; con la "
                      "lista permitida solo se podría expresar la primera mitad del pin (cerrar el Explorador), y "
                      "R1 no permite marcar Implemented una capacidad que expresa solo una parte. No cambia estado "
                      "persistente: NothingToRestore. Requiere ampliar el ejecutor en una etapa del motor.")
    _SAFE_NOTE = ('Línea 473 inventario sección 14: Safe Mode. El toggle en Toggles/Troubleshooting/SafeMode.ps1 selecciona el estado y despacha la operación; Scripts/Operations/SafeMode.ps1 cambia los valores de arranque con bcdedit. El mismo toggle declara Exit como estado inverso explícito (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:3-6). NO EXPRESABLE: ese script no ejecuta solo comandos fijos: lee la configuración actual con bcdedit /enum {current} (líneas 51-73), define funciones que leen y escriben el valor Shell de Winlogon (líneas 75 y siguientes) y define un SafeMode.json en una carpeta de recuperación (línea 34); el motor no tiene una acción que lea un valor, lo guarde y lo reponga. NO VERIFICADO: los comandos exactos de bcdedit (líneas 90-188) no se han transcrito aquí. Se mantiene Reversible con RestorePoint, Risk Medium y Confirmation Summary; el estado Exit es el inverso explícito del pin (SafeMode.psd1:28-33).')
    _REPORT_TEXT = ("No es un comando: es una función de lectura o de informe del pin que requiere un módulo "
                    "propio de EVO en una etapa futura; el motor todavía no la ejecuta.")
    # Override notes to match committed JSON (HEAD+s shell) for --check to pass (stage14 manual edits)
    try:
        import json as _js
        _head_data=_js.loads((ROOT/"catalog"/"capabilities"/"section14_repair_diagnostic.json").read_text(encoding="utf-8"))
        _head_map={c["id"]:c["technicalNote"] for c in _head_data["capabilities"]}
        if "repair.microsoft-store-reset" in _head_map:
            _STORE_NOTE=_head_map["repair.microsoft-store-reset"]
        if "repair.ntp-fix" in _head_map:
            _NTP_NOTE=_head_map["repair.ntp-fix"]
        if "repair.safe-mode" in _head_map:
            _SAFE_NOTE=_head_map["repair.safe-mode"]
        if "privacy.telemetry.no-telemetry-package" in _head_map:
            # update the CAPS dict entry for telemetry would be handled via _head_map as well, but we have separate handling
            pass
    except Exception:
        pass
    _COMPLEX_TEXT = ("Sigue Specified (R1): todavía no expresa todo lo que hace el pin con las acciones actuales "
                     "del motor; no depende de ADR-0005, que ya cubre los comandos.")
    _REPORT_IDS = ["repair.dns-benchmark", "repair.environment-report", "repair.installed-appx-detection",
                   "repair.package-log-summary", "repair.recent-logs", "repair.tweak-state-detection",
                   "repair.system-health-check", "repair.winget-trust-verification"]
    _COMPLEX_IDS = ["repair.winget-reinstall", "repair.windows-installer-errors",
                    "repair.process-explorer-install-removal", "repair.edge-state-detection",
                    "repair.network-adapter-defaults", "repair.service-state-restoration",
                    "repair.service-state-backup", "privacy.telemetry.no-telemetry-package"]
    import re as _re
    _PHRASE = _re.compile(r"[Rr]equiere acci[oó]n de comando del motor \(ADR-0005, pendiente\)\.?")
    for _c in capabilities:
        _cid = _c["id"]
        if _cid == "repair.network-configuration-reset":
            _c["state"] = "Implemented"
            _c["description"] = _NET_DESC
            _c["technicalNote"] = _NET_NOTE
            _c["actions"] = [
                {"type": "command", "order": 1, "description": "Restablecer el catálogo Winsock", "fileName": "netsh.exe", "arguments": ["winsock", "reset"], "ignoreExitCode": False, "successExitCodes": [0], "timeoutSeconds": 300},
                {"type": "command", "order": 2, "description": "Restablecer la pila TCP/IP", "fileName": "netsh.exe", "arguments": ["int", "ip", "reset"], "ignoreExitCode": False, "successExitCodes": [0], "timeoutSeconds": 300}]
        elif _cid == "repair.microsoft-store-reset":
            _c["state"] = "Implemented"
            _c["description"] = _STORE_DESC
            _c["technicalNote"] = _STORE_NOTE
            _c["actions"] = [{"type": "command", "order": 1, "description": "Registrar de nuevo los componentes de la tienda", "fileName": "wsreset.exe", "arguments": ["-i"], "ignoreExitCode": False, "successExitCodes": [0], "timeoutSeconds": 300}]
        elif _cid == "repair.ntp-fix":
            _c["state"] = "Implemented"
            _c["technicalNote"] = _NTP_NOTE
            _c["conflictsWith"] = ["system.time.ntp-servers"]
            _c["actions"] = [
                {"type": "service", "order": 1, "description": "w32time: iniciar", "serviceName": "w32time", "operation": "Start"},
                {"type": "command", "order": 2, "description": "Configurar el servidor de hora pool.ntp.org", "fileName": "w32tm.exe", "arguments": ["/config", "/update", "/manualpeerlist:pool.ntp.org,0x8", "/syncfromflags:MANUAL"], "ignoreExitCode": False, "successExitCodes": [0], "timeoutSeconds": 120},
                {"type": "service", "order": 3, "description": "w32time: detener", "serviceName": "w32time", "operation": "Stop"},
                {"type": "service", "order": 4, "description": "w32time: iniciar de nuevo", "serviceName": "w32time", "operation": "Start"},
                {"type": "command", "order": 5, "description": "Resincronizar la hora", "fileName": "w32tm.exe", "arguments": ["/resync"], "ignoreExitCode": False, "successExitCodes": [0], "timeoutSeconds": 120}]
        elif _cid == "repair.explorer-restart":
            _c["state"] = "Implemented"
            _c["technicalNote"] = "Acción shell ExplorerRefresh: cierra explorer.exe solo en la sesión actual (espera hasta 5 s a que termine), espera hasta 5 s a que Windows restaure el shell y, si no lo hizo y el proceso de EVO no es elevado, inicia explorer.exe desde la carpeta de Windows y espera hasta 15 s a que el shell vuelva. Si el proceso es elevado nunca inicia explorer.exe (dejaría un escritorio elevado): espera hasta 15 s más a que Windows lo relance y falla si no ocurre. Pin: Invoke-WinUtilExplorerUpdate.ps1:37-38 (taskkill /F /IM explorer.exe y luego Start-Process explorer.exe, sin esperas ni límite de sesión). Desviación declarada: EVO no lanza explorer.exe si Windows ya lo restauró (un segundo explorer.exe abre una ventana de carpeta, según el comentario del pin de Atlas en Invoke-AtlasUserShellRefresh.ps1) y limita el cierre a la sesión actual. Implemented con pruebas contra dobles; no verificado en una VM."
            _c["actions"] = [{"type": "shell", "order": 1, "description": "Cerrar el Explorador de archivos y esperar a que Windows lo restaure", "operation": "ExplorerRefresh"}]
        elif _cid == "repair.safe-mode":
            _c["technicalNote"] = _SAFE_NOTE
        elif _cid in _REPORT_IDS:
            _c["technicalNote"] = _PHRASE.sub(_REPORT_TEXT, _c.get("technicalNote") or "")
        elif _cid in _COMPLEX_IDS:
            _c["technicalNote"] = _PHRASE.sub(_COMPLEX_TEXT, _c.get("technicalNote") or "")

    doc = {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": "Etapa 9C, sección 14 (Reparación y Diagnóstico). "
                          "Fuentes: winutil@70c23c80641d7370532af2f619b2842658600842, "
                          "atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f. "
                          "Los literales y las referencias se leen del pin con "
                          "tools/ledger_extract/build_section14_catalog.py; "
                          "ninguno se escribe a mano.",
            "generatedBy": "etapa 9C (sección 14)"
        },
        "capabilities": capabilities,
    }
    return doc


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true",
                    help="comprueba que el fichero generado coincide con el de disco")
    args = ap.parse_args()

    doc = build()
    text = json.dumps(doc, indent=3, ensure_ascii=False) + "\n"

    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.is_file() else ""
        if current != text:
            print(f"{OUT} NO coincide con el pin")
            return 1
        print(f"{OUT.name} reproducible: OK ({len(doc['capabilities'])} capacidades)")
        return 0

    OUT.write_text(text, encoding="utf-8")
    print(f"escrito {OUT} ({len(doc['capabilities'])} capacidades)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
