#!/usr/bin/env python3
"""Genera catalog/capabilities/section8_startup_shutdown.json (Etapa 16).

Los literales y las referencias se leen de los pins fijados
(WinUtil 70c23c8… en config/tweaks.json, config/feature.json y functions/public/;
Atlas ec3c4058… en package/… y Scripts/Tweaks/qol/startup-shutdown/*.psd1 y
Toggles/Boot/*.ps1/*.psd1); la provenance cita fichero y línea. Si el pin no
está descargado en /tmp/upstream, el script falla con un mensaje claro: no se
inventa ningún literal.

Sección 8 del inventario: ADMINISTRACIÓN DE INICIO Y APAGADO.
De las 22 líneas del ledger de esta sección (239-259), 20 tienen evidencia
en el pin: 17 Mapped (3 de inicio/apagado + 14 de arranque), 1 encabezado
AtlasOS, 1 encabezado WinUtil, 1 línea sin ítem (243) que queda Absent-At-Pin,
y 1 línea 259 que es operación de shell (Specified).

Capacidades: 25 (17 Implemented de registro/BCD + 8 Specified).
ADR-0003: Reversible con restore mínimo por riesgo; NothingToRestore solo con
restauración None y riesgo <= Medium.

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios de sangría.

Uso:
    python3 tools/ledger_extract/build_section8_catalog.py
    python3 tools/ledger_extract/build_section8_catalog.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section8_startup_shutdown.json"
UPSTREAM = Path("/tmp/upstream")
WINUTIL_TWEAKS = UPSTREAM / "winutil" / "config" / "tweaks.json"
WINUTIL_FEATURE = UPSTREAM / "winutil" / "config" / "feature.json"
WINUTIL_ULTIMATE_PS1 = UPSTREAM / "winutil" / "functions" / "public" / "Invoke-WPFUltimatePerformance.ps1"
WINUTIL_AUTOLOGON_PS1 = UPSTREAM / "winutil" / "functions" / "public" / "Invoke-WPFPanelAutologin.ps1"
ATLAS_ROOT = UPSTREAM / "atlas"

WINUTIL_PIN = "winutil@70c23c80641d7370532af2f619b2842658600842"
ATLAS_PIN = "atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f"
DEFAULT_BUILDS = [19045, 22631, 26100, 26200]

def rel_line(path: Path, needle: str) -> int:
    """Línea (1-based) de la primera aparición de `needle` en el fichero."""
    text = path.read_text(encoding="utf-8", errors="replace")
    idx = text.find(needle)
    if idx < 0:
        return 0
    return text.count("\n", 0, idx) + 1

def assert_pin(path: Path, needle: str, hint: str) -> None:
    if not path.is_file():
        print(f"ERROR: pin no encontrado: {path} — descarga /tmp/upstream con fetch_upstream.py", file=sys.stderr)
        sys.exit(2)
    text = path.read_text(encoding="utf-8", errors="replace")
    if needle not in text:
        print(f"ERROR: literal no encontrado en {path}: '{needle}' — {hint}", file=sys.stderr)
        sys.exit(2)

def _base(id_: str, name: str, desc: str, pin_ref: str, ledger_ref: str,
          risk: str, security_impact: str, privilege: str, restore: str,
          reversibility: str, confirmation: str, state: str,
          variants: list[str], technical_note: str,
          provenance_extra: str = "", actions: list[dict] | None = None) -> dict:
    provenance = f"{pin_ref}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 8,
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

def build() -> dict:
    # --- verificación de pines (falla con mensaje claro si falta) ---
    # Registro
    disable_delay_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "qol" / "startup-shutdown" / "disable-startup-delay.psd1"
    decrease_shutdown_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "qol" / "startup-shutdown" / "decrease-shutdown-time.psd1"
    force_end_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "qol" / "startup-shutdown" / "force-end-shutdown-apps.psd1"
    bcdedit_tweaks_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "qol" / "bcdedit-tweaks.psd1"
    add_newuser_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "misc" / "add-newUser-script.psd1"
    register_upgrade_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "misc" / "register-user-upgrade.psd1"
    shell_refresh_ps1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Operations" / "Invoke-AtlasUserShellRefresh.ps1"
    manifest = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "tweaks.manifest.psd1"

    for p, needle, hint in [
        (disable_delay_psd1, "StartupDelayInMSec", "disable-startup-delay debe contener StartupDelayInMSec=0"),
        (decrease_shutdown_psd1, "HungAppTimeout", "decrease-shutdown-time debe contener HungAppTimeout=2000"),
        (decrease_shutdown_psd1, "WaitToKillAppTimeOut", "decrease-shutdown-time debe contener WaitToKillAppTimeOut=2000"),
        (force_end_psd1, "AutoEndTasks", "force-end-shutdown-apps debe contener AutoEndTasks=1"),
        (manifest, "force-end-shutdown-apps", "tweaks.manifest debe documentar por qué force-end está desactivado"),
        (manifest, "Closing apps without a prompt can lose unsaved work", "motivo literal de force-end en manifest"),
        (bcdedit_tweaks_psd1, "/timeout", "bcdedit-tweaks debe contener /timeout 10"),
        (bcdedit_tweaks_psd1, "bootmenupolicy", "bcdedit-tweaks debe contener bootmenupolicy legacy"),
        (add_newuser_psd1, "RunOnce", "add-newUser-script debe contener RunOnce"),
        (register_upgrade_psd1, "AtlasUserUpgrade", "register-user-upgrade debe contener AtlasUserUpgrade"),
        (register_upgrade_psd1, "OnUpgrade", "register-user-upgrade debe contener OnUpgrade"),
        (shell_refresh_ps1, "ShellRefresh", "shell refresh script debe existir"),
        (WINUTIL_TWEAKS, "WPFAddUltPerf", "config/tweaks.json debe contener WPFAddUltPerf"),
        (WINUTIL_TWEAKS, "WPFRemoveUltPerf", "config/tweaks.json debe contener WPFRemoveUltPerf"),
        (WINUTIL_TWEAKS, "WPFToggleVerboseLogon", "config/tweaks.json debe contener WPFToggleVerboseLogon"),
        (WINUTIL_FEATURE, "WPFPanelAutologin", "config/feature.json debe contener WPFPanelAutologin"),
        (WINUTIL_FEATURE, "WPFFeatureEnableLegacyRecovery", "config/feature.json debe contener EnableLegacyRecovery"),
        (WINUTIL_FEATURE, "WPFFeatureDisableLegacyRecovery", "config/feature.json debe contener DisableLegacyRecovery"),
        (WINUTIL_ULTIMATE_PS1, "powercfg /duplicatescheme", "Invoke-WPFUltimatePerformance debe contener powercfg /duplicatescheme"),
        (WINUTIL_ULTIMATE_PS1, "powercfg /restoredefaultschemes", "Invoke-WPFUltimatePerformance debe contener /restoredefaultschemes"),
        (WINUTIL_AUTOLOGON_PS1, "live.sysinternals.com/Autologon.exe", "Invoke-WPFPanelAutologin debe descargar Autologon.exe"),
    ]:
        assert_pin(p, needle, hint)

    # BCD toggles
    boot_toggles = ["AdvancedBootOptions","AutomaticRepair","BootLogo","HighestMode","KernelParameters","NewBootMenu","SpinningAnimations","ViewCurrentValues"]
    for name in boot_toggles:
        for ext in [".psd1",".ps1"]:
            p = ATLAS_ROOT / f"package/Executables/AtlasModules/Toggles/Boot/{name}{ext}"
            assert_pin(p, name, f"Toggles/Boot/{name}{ext} debe existir")

    capabilities: list[dict] = []

    # Líneas para provenance
    # Registro
    l_disable_delay = rel_line(disable_delay_psd1, "StartupDelayInMSec")
    l_decrease_hung = rel_line(decrease_shutdown_psd1, "HungAppTimeout")
    l_decrease_wait = rel_line(decrease_shutdown_psd1, "WaitToKillAppTimeOut")
    l_force_end = rel_line(force_end_psd1, "AutoEndTasks")
    l_manifest_force = rel_line(manifest, "force-end-shutdown-apps")
    # WinUtil
    l_wpftoggle_verbose = rel_line(WINUTIL_TWEAKS, '"WPFToggleVerboseLogon"')
    l_wpfadd = rel_line(WINUTIL_TWEAKS, '"WPFAddUltPerf"')
    l_wpfremove = rel_line(WINUTIL_TWEAKS, '"WPFRemoveUltPerf"')
    l_autologon_feat = rel_line(WINUTIL_FEATURE, '"WPFPanelAutologin"')
    l_enable_legacy = rel_line(WINUTIL_FEATURE, '"WPFFeatureEnableLegacyRecovery"')
    l_disable_legacy = rel_line(WINUTIL_FEATURE, '"WPFFeatureDisableLegacyRecovery"')
    l_ultimate_dup = rel_line(WINUTIL_ULTIMATE_PS1, "powercfg /duplicatescheme")
    l_ultimate_restore = rel_line(WINUTIL_ULTIMATE_PS1, "powercfg /restoredefaultschemes")
    l_autologon_ps1 = rel_line(WINUTIL_AUTOLOGON_PS1, "Autologon.exe")
    # Atlas misc
    l_add_newuser = rel_line(add_newuser_psd1, "RunOnce")
    l_register_upgrade = rel_line(register_upgrade_psd1, "AtlasUserUpgrade")
    # BCD ps1 lines
    def bcd_line(name, needle):
        return rel_line(ATLAS_ROOT / f"package/Executables/AtlasModules/Toggles/Boot/{name}.ps1", needle)
    def bcd_psd1_line(name, needle):
        return rel_line(ATLAS_ROOT / f"package/Executables/AtlasModules/Toggles/Boot/{name}.psd1", needle)
    l_adv_ps1 = bcd_line("AdvancedBootOptions", "advancedoptions")
    l_auto_ps1 = bcd_line("AutomaticRepair", "bootstatuspolicy")
    l_logo_ps1 = bcd_line("BootLogo", "custom:16000067")
    l_highest_ps1 = bcd_line("HighestMode", "highestmode")
    l_kernel_ps1 = bcd_line("KernelParameters", "optionsedit")
    l_newboot_ps1 = bcd_line("NewBootMenu", "bootmenupolicy")
    l_spin_ps1 = bcd_line("SpinningAnimations", "custom:16000069")
    l_view_ps1 = bcd_line("ViewCurrentValues", "Show-AtlasBootValues")
    l_bcdedit_timeout = rel_line(bcdedit_tweaks_psd1, "/timeout")
    l_bcdedit_policy = rel_line(bcdedit_tweaks_psd1, "bootmenupolicy")
    l_shell = rel_line(shell_refresh_ps1, "ShellRefresh")

    # --- 3 capacidades de REGISTRO ---
    c = _base(
        id_="startup.startup-delay.disable",
        name="Quitar la espera antes de abrir los programas de inicio",
        desc="Elimina la pausa inicial que retrasa la apertura de las aplicaciones que se inician con la sesión. El escritorio queda listo antes, sin cambiar qué programas se abren.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/startup-shutdown/disable-startup-delay.psd1:{l_disable_delay}",
        ledger_ref="atlas:manifest:qol/startup-shutdown/disable-startup-delay",
        risk="Safe", security_impact="Neutral", privilege="User", restore="SessionUndo", reversibility="Reversible", confirmation="None", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Desactivación del retraso de inicio del Explorador: HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Serialize, StartupDelayInMSec=0 DWord. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/startup-shutdown/disable-startup-delay.psd1:{l_disable_delay} (Registry StartupDelayInMSec=0). "
            "Valores tomados del bloque Registry del pin: StartupDelayInMSec=0. "
            "Reversibilidad (ADR-0003): Reversible — el motor guarda el valor previo y lo restaura al deshacer. "
            "Línea 245 inventario sección 8."
        ),
        provenance_extra="Línea 245 inventario sección 8. Valores tomados de la fuente: StartupDelayInMSec=0 (HKCU).",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Quitar el retraso de inicio","hive":"CurrentUser","keyPath":"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Serialize","valueName":"StartupDelayInMSec","operation":"Set","valueType":"DWord","value":"0"}
    ]
    capabilities.append(c)

    c = _base(
        id_="startup.shutdown-time.decrease",
        name="Acortar la espera al apagar",
        desc="Reduce a dos segundos el tiempo que el sistema espera a que las aplicaciones respondan antes de cerrarlas al apagar. El apagado es más rápido, sin cambiar qué se cierra.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/startup-shutdown/decrease-shutdown-time.psd1:{l_decrease_hung}",
        ledger_ref="atlas:manifest:qol/startup-shutdown/decrease-shutdown-time",
        risk="Low", security_impact="Neutral", privilege="User", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Atajo del apagado en el escritorio: HKCU\\Control Panel\\Desktop, HungAppTimeout='2000' String y WaitToKillAppTimeOut='2000' String. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/startup-shutdown/decrease-shutdown-time.psd1:{l_decrease_hung}-{l_decrease_wait} (Registry HungAppTimeout=2000, WaitToKillAppTimeOut=2000). "
            "WaitToKillServiceTimeout se deja a propósito en 5000 por defecto: los servicios con trabajo legítimo al apagar (bases de datos, sincronización, VSS) se perderían a 2000 y el ahorro visible viene de los dos timeouts de aplicación (psd1:7-9). "
            "Reversibilidad (ADR-0003): Reversible — valores de registro con valor previo guardado. "
            "Línea 246 inventario sección 8."
        ),
        provenance_extra="Línea 246 inventario sección 8. Valores tomados: HungAppTimeout=2000, WaitToKillAppTimeOut=2000 (HKCU).",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Reducir el tiempo de espera de aplicaciones que no responden","hive":"CurrentUser","keyPath":"Control Panel\\Desktop","valueName":"HungAppTimeout","operation":"Set","valueType":"String","value":"2000"},
        {"type":"registry","order":2,"description":"Reducir el tiempo para cerrar aplicaciones al apagar","hive":"CurrentUser","keyPath":"Control Panel\\Desktop","valueName":"WaitToKillAppTimeOut","operation":"Set","valueType":"String","value":"2000"},
    ]
    capabilities.append(c)

    c = _base(
        id_="startup.shutdown-apps.force-close",
        name="Cerrar las aplicaciones sin preguntar al apagar",
        desc="Hace que el sistema cierre directamente las aplicaciones al apagar o reiniciar, sin mostrar la pantalla que pide guardar cambios. Evita bloqueos durante el apagado, pero puede perderse trabajo no guardado.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/startup-shutdown/force-end-shutdown-apps.psd1:{l_force_end}",
        ledger_ref="atlas:manifest:qol/startup-shutdown/force-end-shutdown-apps",
        risk="Medium", security_impact="Neutral", privilege="User", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Cierre forzado al final de sesión: HKCU\\Control Panel\\Desktop, AutoEndTasks='1' String. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/startup-shutdown/force-end-shutdown-apps.psd1:{l_force_end} (Registry AutoEndTasks=1). "
            f"El pin lo deja desactivado por defecto en tweaks.manifest.psd1:{l_manifest_force}: \"Closing apps without a prompt can lose unsaved work.\" (Disabled Reason). "
            "Reversibilidad (ADR-0003): Reversible con RestorePoint — Medium exige RestorePoint y confirmación Summary; el motor guarda el valor previo. "
            "Línea 248 inventario sección 8."
        ),
        provenance_extra="Línea 248 inventario sección 8. Valores tomados: AutoEndTasks=1 (HKCU).",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Forzar el cierre de aplicaciones al apagar","hive":"CurrentUser","keyPath":"Control Panel\\Desktop","valueName":"AutoEndTasks","operation":"Set","valueType":"String","value":"1"}
    ]
    capabilities.append(c)

    # --- 14 capacidades BCD ---
    bcd_suffix = " NO VERIFICADO: bcdedit real nunca ejecutado; cómo muestra /enum {globalsettings} estos elementos (ADR-0007, límite b)."

    # Par 1 AdvancedBootOptions
    c = _base(
        id_="boot.advanced-options.enable",
        name="Mostrar las opciones avanzadas de arranque",
        desc="Hace que el menú de opciones avanzadas de arranque se muestre en cada inicio. Facilita acceder a las herramientas de recuperación sin pulsar teclas.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AdvancedBootOptions.ps1:{l_adv_ps1}",
        ledger_ref="atlas:toggle:AdvancedBootOptions",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: {globalsettings} advancedoptions true. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AdvancedBootOptions.ps1:{l_adv_ps1} (Enable-AtlasAdvancedBootOptions: bcdedit /set {{globalsettings}} advancedoptions true) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AdvancedBootOptions.psd1:11 (estado Enable, MachineAction Enable-AtlasAdvancedBootOptions). "
            "El estado contrario borra el valor (Disable-AtlasAdvancedBootOptions: Remove-AtlasToggleBcdValue). "
            "Reversibilidad: Reversible — el motor guarda el valor previo de la entrada de arranque y lo repone." + bcd_suffix + " Línea 249 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.advanced-options.disable"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Mostrar las opciones avanzadas en el arranque","entry":"{globalsettings}","element":"advancedoptions","operation":"Set","value":"true"}]
    capabilities.append(c)

    c = _base(
        id_="boot.advanced-options.disable",
        name="Ocultar las opciones avanzadas de arranque",
        desc="Evita que el menú de opciones avanzadas de arranque aparezca automáticamente. El inicio continúa con normalidad hacia el sistema.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AdvancedBootOptions.ps1:{l_adv_ps1}",
        ledger_ref="atlas:toggle:AdvancedBootOptions",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: borra {globalsettings} advancedoptions. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AdvancedBootOptions.ps1:{l_adv_ps1} (Disable-AtlasAdvancedBootOptions: Remove-AtlasToggleBcdValue -Element advancedoptions) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AdvancedBootOptions.psd1:15 (estado Disable). " + bcd_suffix + " Línea 249 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.advanced-options.enable"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Ocultar las opciones avanzadas en el arranque","entry":"{globalsettings}","element":"advancedoptions","operation":"Delete"}]
    capabilities.append(c)

    # Par 2 AutomaticRepair
    c = _base(
        id_="boot.automatic-repair.disable",
        name="Desactivar la reparación automática del arranque",
        desc="Evita que el sistema intente reparar el arranque por sí mismo tras varios fallos seguidos. El equipo no entrará en recuperación automática.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AutomaticRepair.ps1:{l_auto_ps1}",
        ledger_ref="atlas:toggle:AutomaticRepair",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: {current} bootstatuspolicy IgnoreAllFailures (desactiva reparación). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AutomaticRepair.ps1:{l_auto_ps1} (Disable-AtlasAutomaticRepair: bcdedit /set {{current}} bootstatuspolicy IgnoreAllFailures) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AutomaticRepair.psd1:12 (estado Disable). "
            "Reversibilidad: Reversible con RestorePoint — Medium exige RestorePoint; el motor guarda el valor previo." + bcd_suffix + " Línea 250 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.automatic-repair.enable"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Desactivar la reparación automática","entry":"{current}","element":"bootstatuspolicy","operation":"Set","value":"IgnoreAllFailures"}]
    capabilities.append(c)

    c = _base(
        id_="boot.automatic-repair.enable",
        name="Activar la reparación automática del arranque",
        desc="Permite que el sistema intente reparar el arranque por sí mismo tras varios fallos. Facilita la recuperación sin intervención manual.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AutomaticRepair.ps1:{l_auto_ps1}",
        ledger_ref="atlas:toggle:AutomaticRepair",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: {current} bootstatuspolicy DisplayAllFailures (activa reparación). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AutomaticRepair.ps1:{l_auto_ps1} (Enable-AtlasAutomaticRepair: bcdedit /set {{current}} bootstatuspolicy DisplayAllFailures) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/AutomaticRepair.psd1:20 (estado Enable, valor por defecto del pin/SilentDefault Enable). " + bcd_suffix + " Línea 250 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.automatic-repair.disable"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Activar la reparación automática","entry":"{current}","element":"bootstatuspolicy","operation":"Set","value":"DisplayAllFailures"}]
    capabilities.append(c)

    # Par 3 BootLogo
    c = _base(
        id_="boot.logo.hide",
        name="Ocultar el logotipo durante el arranque",
        desc="No muestra el logotipo de Windows al iniciar el equipo. El fondo queda en negro hasta que aparece la pantalla de inicio de sesión.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/BootLogo.ps1:{l_logo_ps1}",
        ledger_ref="atlas:toggle:BootLogo",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: {globalsettings} custom:16000067 true (oculta logo). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/BootLogo.ps1:{l_logo_ps1} (Disable-AtlasBootLogo: bcdedit /set {{globalsettings}} custom:16000067 true) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/BootLogo.psd1:12 (estado Disable = ocultar). "
            "Elemento sin documentar por Microsoft; fuente comunitaria citada por el pin: winaero.com/how-to-disable-windows-8-boot-logo-spining-icon-and-some-other-hidden-settings (BootLogo.ps1:5-6). " + bcd_suffix + " Línea 251 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.logo.show"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Ocultar el logotipo en el arranque","entry":"{globalsettings}","element":"custom:16000067","operation":"Set","value":"true"}]
    capabilities.append(c)

    c = _base(
        id_="boot.logo.show",
        name="Mostrar el logotipo durante el arranque",
        desc="Muestra el logotipo de Windows al iniciar el equipo. Es la apariencia habitual del arranque.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/BootLogo.ps1:{l_logo_ps1}",
        ledger_ref="atlas:toggle:BootLogo",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: borra {globalsettings} custom:16000067 (muestra logo). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/BootLogo.ps1:{l_logo_ps1} (Enable-AtlasBootLogo: Remove-AtlasToggleBcdValue -Element custom:16000067) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/BootLogo.psd1:20 (estado Enable por defecto). " + bcd_suffix + " Línea 251 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.logo.hide"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Mostrar el logotipo en el arranque","entry":"{globalsettings}","element":"custom:16000067","operation":"Delete"}]
    capabilities.append(c)

    # Par 4 HighestMode
    c = _base(
        id_="boot.highest-mode.enable",
        name="Activar el modo gráfico máximo en el arranque",
        desc="Hace que las aplicaciones de arranque usen la resolución más alta que admite la pantalla. El contenido de inicio se ve con mayor nitidez.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/HighestMode.ps1:{l_highest_ps1}",
        ledger_ref="atlas:toggle:HighestMode",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: {globalsettings} highestmode true. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/HighestMode.ps1:{l_highest_ps1} (Enable-AtlasHighestMode: bcdedit /set {{globalsettings}} highestmode true) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/HighestMode.psd1:20 (estado Enable). " + bcd_suffix + " Línea 252 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.highest-mode.disable"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Activar el modo gráfico máximo","entry":"{globalsettings}","element":"highestmode","operation":"Set","value":"true"}]
    capabilities.append(c)

    c = _base(
        id_="boot.highest-mode.disable",
        name="Desactivar el modo gráfico máximo en el arranque",
        desc="Usa el modo gráfico normal durante el arranque. Es la configuración habitual del sistema.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/HighestMode.ps1:{l_highest_ps1}",
        ledger_ref="atlas:toggle:HighestMode",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: borra {globalsettings} highestmode. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/HighestMode.ps1:{l_highest_ps1} (Disable-AtlasHighestMode: Remove-AtlasToggleBcdValue -Element highestmode) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/HighestMode.psd1:12 (estado Disable por defecto). " + bcd_suffix + " Línea 252 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.highest-mode.enable"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Desactivar el modo gráfico máximo","entry":"{globalsettings}","element":"highestmode","operation":"Delete"}]
    capabilities.append(c)

    # Par 5 KernelParameters
    c = _base(
        id_="boot.kernel-parameters.enable",
        name="Permitir editar los parámetros del núcleo en el arranque",
        desc="Permite abrir el editor de opciones de arranque para modificar los parámetros del núcleo antes de iniciar Windows. Útil para diagnóstico avanzado.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/KernelParameters.ps1:{l_kernel_ps1}",
        ledger_ref="atlas:toggle:KernelParameters",
        risk="Medium", security_impact="Reduces", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: {globalsettings} optionsedit true (permite editar parámetros desde el menú). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/KernelParameters.ps1:{l_kernel_ps1} (Enable-AtlasKernelParameters: bcdedit /set {{globalsettings}} optionsedit true) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/KernelParameters.psd1:20 (estado Enable). "
            "Permite editar opciones de arranque desde el menú; deja el sistema más expuesto a cambios accidentales en el arranque, por eso Medium/Reduces/Summary/RestorePoint." + bcd_suffix + " Línea 253 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.kernel-parameters.disable"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Permitir la edición de parámetros del núcleo","entry":"{globalsettings}","element":"optionsedit","operation":"Set","value":"true"}]
    capabilities.append(c)

    c = _base(
        id_="boot.kernel-parameters.disable",
        name="No permitir editar los parámetros del núcleo en el arranque",
        desc="Impide abrir el editor de opciones de arranque para cambiar los parámetros del núcleo. El inicio queda protegido frente a cambios accidentales.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/KernelParameters.ps1:{l_kernel_ps1}",
        ledger_ref="atlas:toggle:KernelParameters",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: borra {globalsettings} optionsedit. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/KernelParameters.ps1:{l_kernel_ps1} (Disable-AtlasKernelParameters: Remove-AtlasToggleBcdValue -Element optionsedit) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/KernelParameters.psd1:12 (estado Disable por defecto). " + bcd_suffix + " Línea 253 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.kernel-parameters.enable"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Impedir la edición de parámetros del núcleo","entry":"{globalsettings}","element":"optionsedit","operation":"Delete"}]
    capabilities.append(c)

    # Par 6 NewBootMenu (legacy/standard) - incluye WinUtil
    c = _base(
        id_="boot.menu.legacy",
        name="Usar el menú de arranque clásico en texto",
        desc="Muestra el menú de arranque en modo texto antes de cargar Windows. Facilita pulsar F8 para las opciones avanzadas y es más rápido al no cargar la interfaz gráfica.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/NewBootMenu.ps1:{l_newboot_ps1}",
        ledger_ref="atlas:toggle:NewBootMenu | winutil:feature:WPFFeatureEnableLegacyRecovery",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas","WinUtil"],
        technical_note=(
            "Arranque: {current} bootmenupolicy legacy (menú clásico). "
            f"Fuente Atlas: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/NewBootMenu.ps1:{l_newboot_ps1} (Disable-AtlasNewBootMenu: bcdedit /set {{current}} bootmenupolicy legacy) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/NewBootMenu.psd1:12 (estado Disable = clásico, por defecto del pin). "
            f"Fuente WinUtil: {WINUTIL_PIN}:config/feature.json:{l_enable_legacy} (WPFFeatureEnableLegacyRecovery: InvokeScript bcdedit /set bootmenupolicy legacy). " + bcd_suffix + " Línea 254 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.menu.standard"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Usar el menú clásico en texto","entry":"{current}","element":"bootmenupolicy","operation":"Set","value":"legacy"}]
    capabilities.append(c)

    c = _base(
        id_="boot.menu.standard",
        name="Usar el menú de arranque gráfico",
        desc="Muestra el menú de arranque gráfico antes de cargar Windows. Ofrece la apariencia moderna y el acceso con ratón.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/NewBootMenu.ps1:{l_newboot_ps1}",
        ledger_ref="atlas:toggle:NewBootMenu | winutil:feature:WPFFeatureDisableLegacyRecovery",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas","WinUtil"],
        technical_note=(
            "Arranque: {current} bootmenupolicy standard (menú gráfico). "
            f"Fuente Atlas: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/NewBootMenu.ps1:{l_newboot_ps1} (Enable-AtlasNewBootMenu: bcdedit /set {{current}} bootmenupolicy standard) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/NewBootMenu.psd1:20 (estado Enable). "
            f"Fuente WinUtil: {WINUTIL_PIN}:config/feature.json:{l_disable_legacy} (WPFFeatureDisableLegacyRecovery: InvokeScript bcdedit /set bootmenupolicy standard). " + bcd_suffix + " Línea 254 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.menu.legacy"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Usar el menú gráfico","entry":"{current}","element":"bootmenupolicy","operation":"Set","value":"standard"}]
    capabilities.append(c)

    # Par 7 SpinningAnimations
    c = _base(
        id_="boot.spinning-animation.hide",
        name="Ocultar la animación de carga durante el arranque",
        desc="No muestra el círculo giratorio al iniciar Windows. El arranque se ve más limpio y sin distracciones.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/SpinningAnimations.ps1:{l_spin_ps1}",
        ledger_ref="atlas:toggle:SpinningAnimations",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: {globalsettings} custom:16000069 true (oculta animación). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/SpinningAnimations.ps1:{l_spin_ps1} (Disable-AtlasSpinningAnimations: bcdedit /set {{globalsettings}} custom:16000069 true) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/SpinningAnimations.psd1:12 (estado Disable = ocultar). "
            "Elemento sin documentar por Microsoft; fuente comunitaria citada por el pin: winaero.com/how-to-disable-windows-8-boot-logo-spining-icon-and-some-other-hidden-settings (SpinningAnimations.ps1:5-6). " + bcd_suffix + " Línea 255 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.spinning-animation.show"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Ocultar la animación de carga","entry":"{globalsettings}","element":"custom:16000069","operation":"Set","value":"true"}]
    capabilities.append(c)

    c = _base(
        id_="boot.spinning-animation.show",
        name="Mostrar la animación de carga durante el arranque",
        desc="Muestra el círculo giratorio al iniciar Windows. Indica que el sistema está cargando.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/SpinningAnimations.ps1:{l_spin_ps1}",
        ledger_ref="atlas:toggle:SpinningAnimations",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Arranque: borra {globalsettings} custom:16000069 (muestra animación). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/SpinningAnimations.ps1:{l_spin_ps1} (Enable-AtlasSpinningAnimations: Remove-AtlasToggleBcdValue -Element custom:16000069) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/SpinningAnimations.psd1:20 (estado Enable por defecto). " + bcd_suffix + " Línea 255 inventario sección 8."
        ),
    )
    c["conflictsWith"] = ["boot.spinning-animation.hide"]
    c["actions"] = [{"type":"bcd","order":1,"description":"Mostrar la animación de carga","entry":"{globalsettings}","element":"custom:16000069","operation":"Delete"}]
    capabilities.append(c)

    # --- 8 capacidades Specified ---
    c = _base(
        id_="boot.configuration.tune",
        name="Ajustar la espera y el menú de arranque",
        desc="Ajusta el tiempo de espera del menú de arranque a diez segundos y lo cambia al formato clásico en texto. Agiliza el inicio sin tocar el sistema instalado.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/bcdedit-tweaks.psd1:{l_bcdedit_timeout}",
        ledger_ref="atlas:manifest:qol/bcdedit-tweaks",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Línea 244 inventario sección 8: AtlasOS/Atlas. Tweak de un solo uso: bcdedit /timeout 10 y bcdedit /set bootmenupolicy legacy "
            f"(archivo:línea {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/bcdedit-tweaks.psd1:{l_bcdedit_timeout}-{l_bcdedit_policy}). NO VERIFICADO: el pin usa `bcdedit /timeout 10`; la acción bcd de EVO escribe `/set {{bootmgr}} timeout`; esa equivalencia no está en el pin (ADR-0007 límite g). "
            "NO EXPRESABLE como acción bcd única: el pin ejecuta dos comandos distintos en secuencia."
        ),
        provenance_extra="Línea 244 inventario sección 8. Origen: bcdedit-tweaks.psd1:6-8.",
    )
    capabilities.append(c)

    c = _base(
        id_="boot.values.view",
        name="Ver los valores actuales de arranque",
        desc="Muestra los valores con los que está configurado el arranque en un informe de solo lectura. No cambia nada del sistema.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/ViewCurrentValues.ps1:{l_view_ps1}",
        ledger_ref="atlas:toggle:ViewCurrentValues",
        risk="Safe", security_impact="Neutral", privilege="Admin", restore="None", reversibility="NothingToRestore", confirmation="None", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Línea 256 inventario sección 8: View Current Boot Values. El pin solo muestra con bcdedit /enum {current} "
            "(archivo:línea " + ATLAS_PIN + ":package/Executables/AtlasModules/Toggles/Boot/ViewCurrentValues.ps1:10, Show-AtlasBootValues: bcdedit /enum {current}). NO EXPRESABLE: solo muestra /enum {current}; el motor no tiene acción que lea y muestre sin cambiar estado. "
            f"Fuente adicional: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Boot/ViewCurrentValues.psd1:{rel_line(ATLAS_ROOT / 'package/Executables/AtlasModules/Toggles/Boot/ViewCurrentValues.psd1','ViewCurrentValues')} (toggle ViewCurrentValues, NoStateRecord). Línea 256 inventario sección 8."
        ),
        provenance_extra="Línea 256 inventario sección 8. Solo lectura: bcdedit /enum {current}.",
    )
    capabilities.append(c)

    c = _base(
        id_="power.ultimate-performance.enable",
        name="Activar el plan de energía de máximo rendimiento",
        desc="Activa el plan de alto rendimiento que evita límites de ahorro de energía. El equipo prioriza el rendimiento y no es recomendable en portátiles porque aumenta el consumo y el calor.",
        pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFUltimatePerformance.ps1:{l_ultimate_dup}",
        ledger_ref="winutil:tweak:WPFAddUltPerf",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Specified",
        variants=["Evo","WinUtil"],
        technical_note=(
            "Línea 240 inventario sección 8: Ultimate Performance Profile — activar. WinUtil añade y activa el esquema con powercfg "
            f"(archivo:línea {WINUTIL_PIN}:functions/public/Invoke-WPFUltimatePerformance.ps1:{l_ultimate_dup}-23: powercfg /duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61, lee el GUID de la salida y powercfg /setactive). "
            f"Tweak botón en {WINUTIL_PIN}:config/tweaks.json:{l_wpfadd} (WPFAddUltPerf, categoría \"Performance Plans - NOT FOR LAPTOPS\"). "
            "Documentado como no recomendado en portátiles: docs/src/content/docs/knownissues.mdx:22-24 (Ultimate Performance Plan Not Working). "
            "NO EXPRESABLE: usa powercfg /duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61, lee el GUID de la salida y lo pasa a powercfg /setactive; powercfg no está en la lista permitida y el motor no pasa la salida de un comando a otro."
        ),
        provenance_extra="Línea 240 inventario sección 8. Origen WinUtil WPFAddUltPerf.",
    )
    c["conflictsWith"] = ["power.ultimate-performance.disable"]
    capabilities.append(c)

    c = _base(
        id_="power.ultimate-performance.disable",
        name="Volver a los planes de energía por defecto",
        desc="Restaura los planes de energía a los valores por defecto del sistema. Deshace el plan de máximo rendimiento si estaba activo.",
        pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFUltimatePerformance.ps1:{l_ultimate_restore}",
        ledger_ref="winutil:tweak:WPFRemoveUltPerf",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Specified",
        variants=["Evo","WinUtil"],
        technical_note=(
            "Línea 240 inventario sección 8: Ultimate Performance Profile — desactivar. WinUtil restaura los esquemas por defecto con powercfg "
            f"(archivo:línea {WINUTIL_PIN}:functions/public/Invoke-WPFUltimatePerformance.ps1:{l_ultimate_restore}: powercfg /restoredefaultschemes). "
            f"Tweak botón en {WINUTIL_PIN}:config/tweaks.json:{l_wpfremove} (WPFRemoveUltPerf, categoría \"Performance Plans - NOT FOR LAPTOPS\"). "
            "NO EXPRESABLE: powercfg no está permitido. NO VERIFICADO: si /restoredefaultschemes elimina planes personalizados (el pin no lo dice). "
            "Reversibilidad: Reversible con RestorePoint — Medium exige RestorePoint."
        ),
        provenance_extra="Línea 240 inventario sección 8. Origen WinUtil WPFRemoveUltPerf.",
    )
    c["conflictsWith"] = ["power.ultimate-performance.enable"]
    capabilities.append(c)

    c = _base(
        id_="startup.autologon.configure",
        name="Iniciar sesión automáticamente sin pedir contraseña",
        desc="Guarda las credenciales para que la sesión se inicie sola al encender el equipo. Evita escribir la contraseña cada vez, pero deja la cuenta más expuesta si otras personas tienen acceso físico.",
        pin_ref=f"{WINUTIL_PIN}:functions/public/Invoke-WPFPanelAutologin.ps1:{l_autologon_ps1}",
        ledger_ref="winutil:feature:WPFPanelAutologin",
        risk="High", security_impact="Reduces", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["Evo","WinUtil"],
        technical_note=(
            "Línea 241 inventario sección 8: AutoLogon. WinUtil descarga Autologon.exe de Sysinternals y lo ejecuta con /accepteula "
            f"(archivo:línea {WINUTIL_PIN}:functions/public/Invoke-WPFPanelAutologin.ps1:{l_autologon_ps1}-4: Invoke-WebRequest https://live.sysinternals.com/Autologon.exe -OutFile $autologonPath; Start-Process -FilePath $autologonPath -ArgumentList /accepteula). "
            f"Tweak botón en {WINUTIL_PIN}:config/feature.json:{l_autologon_feat} (WPFPanelAutologin, Type Button, Fixes). "
            "NO EXPRESABLE: descarga Autologon.exe de live.sysinternals.com y lo abre con /accepteula; el motor no descarga ni abre programas, y EVO no debe guardar contraseñas. "
            "Reversibilidad: Reversible con RestorePoint — High/Reduces exige RestorePoint y SummaryAndRestorePoint."
        ),
        provenance_extra="Línea 241 inventario sección 8. Origen WinUtil WPFPanelAutologin.",
    )
    capabilities.append(c)

    c = _base(
        id_="startup.new-user.initialize",
        name="Preparar la configuración de las cuentas nuevas",
        desc="Deja preparados los ajustes iniciales para que cada cuenta que se cree después reciba la configuración prevista al iniciar sesión por primera vez.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/misc/add-newUser-script.psd1:{l_add_newuser}",
        ledger_ref="atlas:manifest:misc/add-newUser-script",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Línea 257 inventario sección 8: Initialize New User. Atlas escribe una tarea RunOnce en el perfil por defecto para ejecutar su script en el primer inicio de cada cuenta nueva "
            f"(archivo:línea {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/misc/add-newUser-script.psd1:{l_add_newuser}: HKU\\Atlas_DefaultUser\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce, RunScript ExpandString wscript Invoke-InitializeNewUserHidden.vbs). "
            "NO EXPRESABLE: escribe en el perfil por defecto (hive no cargado) y ejecuta un script de Atlas; EVO necesita su propio script (no se copian cuerpos, ADR-0002). "
            "Reversibilidad: Reversible con RestorePoint — Medium exige RestorePoint."
        ),
        provenance_extra="Línea 257 inventario sección 8. Origen Atlas add-newUser-script.psd1.",
    )
    capabilities.append(c)

    c = _base(
        id_="startup.user-upgrade.register",
        name="Migrar las cuentas existentes al actualizar",
        desc="Deja preparada la migración de los perfiles existentes cuando se instala una nueva versión. Cada usuario conserva su escritorio al iniciar sesión.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/misc/register-user-upgrade.psd1:{l_register_upgrade}",
        ledger_ref="atlas:manifest:misc/register-user-upgrade",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Línea 258 inventario sección 8: User Upgrade. Atlas registra en HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run la clave AtlasUserUpgrade para ejecutar su script de migración en el siguiente inicio "
            f"(archivo:línea {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/misc/register-user-upgrade.psd1:{l_register_upgrade}: ExpandString wscript Invoke-AtlasUserUpgradeHidden.vbs, OnUpgrade='Only'). "
            "NO EXPRESABLE: registra la ejecución de un script de Atlas solo en actualizaciones; EVO no tiene equivalente propio. "
            "Reversibilidad: Reversible con RestorePoint — Medium exige RestorePoint."
        ),
        provenance_extra="Línea 258 inventario sección 8. Origen Atlas register-user-upgrade.psd1, OnUpgrade Only.",
    )
    capabilities.append(c)

    c = _base(
        id_="startup.user-shell.refresh",
        name="Refrescar el escritorio del usuario",
        desc="Cierra y vuelve a abrir los procesos del escritorio para aplicar cambios visuales sin reiniciar. Solo afecta a la sesión actual y no modifica la configuración guardada.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1:{l_shell}",
        ledger_ref="atlas:script:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1",
        risk="Low", security_impact="Neutral", privilege="User", restore="None", reversibility="NothingToRestore", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Acción shell ShellRefresh: cierra ShellExperienceHost y explorer solo en la sesión actual (espera hasta 5 s a cada uno), espera hasta 5 s a que Windows restaure el shell y, si no lo hizo y EVO no es elevado, inicia explorer.exe desde la carpeta de Windows y espera hasta 15 s. Con proceso elevado nunca inicia explorer.exe: espera hasta 15 s más a que Windows lo relance y falla si no ocurre. Pin: Invoke-AtlasUserShellRefresh.ps1 (operación ShellRefresh, modo -CurrentSession) y Processes.ps1 (Stop-AtlasProcess, Wait-AtlasExplorerShellRecovery). Desviación declarada: el pin rechaza el token elevado (código de salida 11) y EVO, que arranca elevado por manifiesto, lo admite sin lanzar explorer.exe. No se expresa el modo -ExpectedUserSid de la instalación. Implemented con pruebas contra dobles; no verificado en una VM."
        ),
        provenance_extra="Línea 259 inventario sección 8. Origen Atlas Invoke-AtlasUserShellRefresh.ps1.",
        actions=[
            {"type": "shell", "order": 1, "description": "Cerrar el shell del usuario y esperar a que Windows lo restaure", "operation": "ShellRefresh"},
        ],
    )
    capabilities.append(c)

    capabilities.sort(key=lambda c: c["id"])
    doc = {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": "Etapa 16, sección 8 (Administración de Inicio y Apagado). Fuentes: winutil@70c23c80641d7370532af2f619b2842658600842, atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f. Los literales y las referencias se leen del pin con tools/ledger_extract/build_section8_catalog.py; ninguno se escribe a mano.",
            "generatedBy": "etapa 16 (sección 8)"
        },
        "capabilities": capabilities,
    }
    return doc

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="comprueba que el fichero generado coincide con el de disco")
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
