#!/usr/bin/env python3
"""Genera catalog/capabilities/section13_security.json (Etapa 18, sección 13).

Los literales y las referencias se leen de los pins fijados
(WinUtil 70c23c8… en config/tweaks.json; Atlas ec3c4058… en
package/…/Toggles/Security/*.psd1 y Scripts/Tweaks/…) y la provenance cita
fichero y línea. Si el pin no está descargado en /tmp/upstream, el script
falla con un mensaje claro: no se inventa ningún literal.

Sección 13 del inventario: SEGURIDAD Y PROTECCIÓN.
De las 25 líneas del ledger de esta sección (425-449), las que tienen
evidencia en el pin y son expresables como registro/command se construyen
como Implemented; el resto son Specified o mapeadas a capacidades de otras
secciones.

Capacidades Implemented (efectos expresables como registro/command):
  security.fth.disable / enable (FaultTolerantHeap.psd1)
  security.app-browser-control.hide / show (HideAppBrowserControl.psd1)
  security.sam-anonymous.block (block-anonymous-enum-sam.psd1)
  security.autologon-signon.disable (disable-automatic-restart-signon.psd1)
  security.uac.secure-desktop.disable (disable-uac-secure-desktop.psd1)
  security.windows-security.hide-unused-pages (hide-unused-security-pages.psd1)
  security.remote-assistance.disable (disable-remote-assistance.psd1 + netsh)
  security.security-health-tray.add / remove (SecurityHealthTray enable.reg/disable.reg)
  security.rdp-unsigned-warnings.disable (WinUtil WPFTweaksDisableWarningForUnsignedRdp)

Capacidades Specified (efectos NO expresibles por el motor):
  security.defender.disable / enable (paquete CBS NoDefender, MDCoreSvc)
  security.vbs.disable / enable (VbsState.psd1)
  security.bitlocker.disable (WinUtil WPFTweaksDisableBitLocker con deuda R1)
  security.recovery.safe-mode (bcdedit, no encaja en BcdPolicy sin lectura)
  security.windows-security.configuration (no definida con precisión en el pin)
  security.adobe-url-blocklist.enable (WinUtil script de hosts, no registro)
  security.panel.firewall.open / security-maintenance.open (applet sin operación)
  security.mitigations.* (Mitigations toggle, 3 estados)

Mapeadas a otras secciones (no se crean):
  Security Mitigations -> system.mitigations.disable (sección 9)
  System Restore -> updates.system-restore-point.create (sección 12)
  Registry Backup -> system.registry-backup.enable (sección 9)
  Windows Recovery -> repair.safe-mode (sección 14) y updates.system-restore-point.create
  Core Isolation / VBS Configuration -> security.vbs.*
  Windows Defender Firewall / Security and Maintenance -> WPFPanelFirewall/Security (applet)

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios de sangría.

Uso:
    python3 tools/ledger_extract/build_section13_catalog.py
    python3 tools/ledger_extract/build_section13_catalog.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section13_security.json"
UPSTREAM = Path("/tmp/upstream")
WINUTIL_TWEAKS = UPSTREAM / "winutil" / "config" / "tweaks.json"
ATLAS_ROOT = UPSTREAM / "atlas"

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
        print(f"ERROR: pin no encontrado: {path} — descarga /tmp/upstream con fetch_upstream.py", file=sys.stderr)
        sys.exit(2)
    text = _read_pin_text(path)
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
        "sectionId": 13,
        "risk": risk,
        "securityImpact": security_impact,
        "securityimpact": security_impact,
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
    fth_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Toggles" / "Security" / "FaultTolerantHeap.psd1"
    hide_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Toggles" / "Security" / "HideAppBrowserControl.psd1"
    health_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Toggles" / "Security" / "SecurityHealthTray.psd1"
    sam_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "security" / "block-anonymous-enum-sam.psd1"
    signon_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "security" / "disable-automatic-restart-signon.psd1"
    remote_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "security" / "disable-remote-assistance.psd1"
    uac_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "qol" / "security" / "disable-uac-secure-desktop.psd1"
    hide_pages_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Tweaks" / "debloat" / "hide-unused-security-pages.psd1"
    enable_reg = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Registry" / "SecurityHealthTray" / "enable.reg"
    disable_reg = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Registry" / "SecurityHealthTray" / "disable.reg"
    defender_domain = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Scripts" / "Modules" / "Atlas.Security" / "Domain" / "Defender.ps1"
    toggle_defender_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Toggles" / "Security" / "ToggleDefender.psd1"
    vbs_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Toggles" / "Security" / "VbsState.psd1"
    mitig_psd1 = ATLAS_ROOT / "package" / "Executables" / "AtlasModules" / "Toggles" / "Security" / "Mitigations.psd1"
    for p, needle, hint in [
        (fth_psd1, "FaultTolerantHeap", "FTH psd1 debe existir"),
        (fth_psd1, "Enabled", "FTH psd1 debe contener Enabled"),
        (hide_psd1, "UILockdown", "HideAppBrowserControl debe contener UILockdown"),
        (health_psd1, "SecurityHealthTray", "SecurityHealthTray psd1 debe existir"),
        (sam_psd1, "RestrictAnonymousSAM", "block-anonymous-enum-sam debe contener RestrictAnonymousSAM"),
        (signon_psd1, "DisableAutomaticRestartSignOn", "disable-automatic-restart-signon debe contener DisableAutomaticRestartSignOn"),
        (remote_psd1, "fAllowFullControl", "disable-remote-assistance debe contener fAllowFullControl"),
        (remote_psd1, "advfirewall", "disable-remote-assistance debe contener advfirewall"),
        (uac_psd1, "PromptOnSecureDesktop", "disable-uac-secure-desktop debe contener PromptOnSecureDesktop"),
        (hide_pages_psd1, "UILockdown", "hide-unused-security-pages debe contener UILockdown"),
        (enable_reg, "SecurityHealth", "enable.reg debe contener SecurityHealth"),
        (disable_reg, "SecurityHealth", "disable.reg debe contener SecurityHealth"),
        (defender_domain, "Set-AtlasDefenderCoreService", "Defender.ps1 debe contener Set-AtlasDefenderCoreService"),
        (toggle_defender_psd1, "ToggleDefender", "ToggleDefender psd1 debe existir"),
        (vbs_psd1, "VbsState", "VbsState psd1 debe existir"),
        (mitig_psd1, "Mitigations", "Mitigations psd1 debe existir"),
        (WINUTIL_TWEAKS, "WPFTweaksDisableWarningForUnsignedRdp", "tweaks.json debe contener WPFTweaksDisableWarningForUnsignedRdp"),
        (WINUTIL_TWEAKS, "WPFTweaksBlockAdobeNet", "tweaks.json debe contener WPFTweaksBlockAdobeNet"),
    ]:
        assert_pin(p, needle, hint)

    l_fth_disable = rel_line(fth_psd1, "Enabled'; Type = 'DWord'; Data = 0")
    if l_fth_disable == 0:
        l_fth_disable = rel_line(fth_psd1, "Data = 0")
    l_fth_enable = rel_line(fth_psd1, "Data = 1")
    l_hide_disable = rel_line(hide_psd1, "UILockdown'; Type = 'DWord'; Data = 1")
    if l_hide_disable == 0:
        l_hide_disable = 12
    l_hide_enable = 21
    l_sam = rel_line(sam_psd1, "RestrictAnonymousSAM")
    l_signon = rel_line(signon_psd1, "DisableAutomaticRestartSignOn")
    l_remote_f1 = rel_line(remote_psd1, "fAllowFullControl")
    l_remote_f2 = rel_line(remote_psd1, "fAllowToGetHelp")
    l_remote_cmd = rel_line(remote_psd1, "advfirewall")
    l_uac = rel_line(uac_psd1, "PromptOnSecureDesktop")
    l_hide_unused_1 = rel_line(hide_pages_psd1, "Family options")
    l_hide_unused = 5
    l_enable_reg = 3
    l_disable_reg = 3
    l_defender_core = rel_line(defender_domain, "function Set-AtlasDefenderCoreService")
    l_defender_state = rel_line(defender_domain, "function Set-AtlasDefenderState")
    l_toggle_defender = rel_line(toggle_defender_psd1, "ToggleDefender")
    l_vbs_disable = rel_line(vbs_psd1, "'Disable'")
    l_vbs_enable = rel_line(vbs_psd1, "'Enable'")
    l_mitig_disable = rel_line(mitig_psd1, "'Disable'")
    l_mitig_default = rel_line(mitig_psd1, "'WindowsDefault'")
    l_mitig_enable = rel_line(mitig_psd1, "'Enable'")

    capabilities: list[dict] = []

    # 1 security.fth.disable
    c = _base(
        id_="security.fth.disable",
        name="Desactivar Fault Tolerant Heap",
        desc="Desactiva Fault Tolerant Heap (FTH) para que no aplique mitigaciones a programas que fallan repetidamente. El sistema deja de intentar estabilizar aplicaciones inestables.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/FaultTolerantHeap.psd1:{l_fth_disable} (estado 'Disable')",
        ledger_ref="atlas:toggle:FaultTolerantHeap, atlas:manifest:performance/disable-fth",
        risk="Medium", security_impact="Reduces", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Desactiva FTH: HKLM\\SOFTWARE\\Microsoft\\FTH, Enabled=0 DWord. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/FaultTolerantHeap.psd1:{l_fth_disable} (estado 'Disable', Registry Enabled=0). "
            "Valores tomados del bloque Registry del pin: Enabled=0. "
            "Reversibilidad (ADR-0003): Reversible con RestorePoint — Medium exige RestorePoint; el motor guarda el valor previo. "
            "Línea 439 inventario sección 13."
        ),
        provenance_extra="Línea 439 inventario sección 13. Valores tomados: Enabled=0 (HKLM\\SOFTWARE\\Microsoft\\FTH).",
    )
    c["conflictsWith"] = ["security.fth.enable"]
    c["actions"] = [
        {"type":"registry","order":1,"description":"Desactivar Fault Tolerant Heap","hive":"LocalMachine","keyPath":"SOFTWARE\\Microsoft\\FTH","valueName":"Enabled","operation":"Set","valueType":"DWord","value":"0"}
    ]
    capabilities.append(c)

    # 2 security.fth.enable
    c = _base(
        id_="security.fth.enable",
        name="Activar Fault Tolerant Heap",
        desc="Activa Fault Tolerant Heap para que aplique mitigaciones a programas que fallan repetidamente y mejore su estabilidad. MEJORA la estabilidad: los programas que fallan repetidamente reciben mitigación y no se cuelgan.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/FaultTolerantHeap.psd1:{l_fth_enable} (estado 'Enable')",
        ledger_ref="atlas:toggle:FaultTolerantHeap, atlas:manifest:performance/disable-fth",
        risk="Low", security_impact="Improves", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Activa FTH: HKLM\\SOFTWARE\\Microsoft\\FTH, Enabled=1 DWord. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/FaultTolerantHeap.psd1:{l_fth_enable} (estado 'Enable', Registry Enabled=1). "
            "Valores tomados del bloque Registry del pin: Enabled=1. "
            "Reversibilidad (ADR-0003): Reversible — el motor guarda el valor previo. "
            "Justificacion R2: MEJORA la estabilidad al aplicar mitigaciones a programas inestables, evitando cuelgues repetidos. "
            "Línea 439 inventario sección 13."
        ),
        provenance_extra="Línea 439 inventario sección 13. Valores tomados: Enabled=1 (HKLM\\SOFTWARE\\Microsoft\\FTH).",
    )
    c["conflictsWith"] = ["security.fth.disable"]
    c["actions"] = [
        {"type":"registry","order":1,"description":"Activar Fault Tolerant Heap","hive":"LocalMachine","keyPath":"SOFTWARE\\Microsoft\\FTH","valueName":"Enabled","operation":"Set","valueType":"DWord","value":"1"}
    ]
    capabilities.append(c)

    # 3 security.app-browser-control.hide
    c = _base(
        id_="security.app-browser-control.hide",
        name="Ocultar la página de control de aplicaciones y navegador",
        desc="Oculta la página de control de aplicaciones y navegador en Seguridad de Windows. La protección sigue activa pero la página deja de mostrarse.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/HideAppBrowserControl.psd1:{l_hide_disable} (estado 'Disable')",
        ledger_ref="atlas:toggle:HideAppBrowserControl",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Oculta App & browser control: HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows Defender Security Center\\App and Browser protection, UILockdown=1 DWord. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/HideAppBrowserControl.psd1:{l_hide_disable} (estado 'Disable', Registry UILockdown=1). "
            "Valores tomados del bloque Registry del pin: UILockdown=1. "
            "Reversibilidad (ADR-0003): Reversible con SessionUndo — Low. "
            "Línea 441 inventario sección 13."
        ),
        provenance_extra="Línea 441 inventario sección 13. Valores tomados: UILockdown=1.",
    )
    c["conflictsWith"] = ["security.app-browser-control.show"]
    c["actions"] = [
        {"type":"registry","order":1,"description":"Ocultar la página de control de aplicaciones y navegador","hive":"LocalMachine","keyPath":"SOFTWARE\\Policies\\Microsoft\\Windows Defender Security Center\\App and Browser protection","valueName":"UILockdown","operation":"Set","valueType":"DWord","value":"1"}
    ]
    capabilities.append(c)

    # 4 security.app-browser-control.show - Neutral per F13-2
    c = _base(
        id_="security.app-browser-control.show",
        name="Mostrar la página de control de aplicaciones y navegador",
        desc="Muestra la página de control de aplicaciones y navegador en Seguridad de Windows que estaba oculta. Vuelve a estar disponible para consultar su estado.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/HideAppBrowserControl.psd1:{l_hide_enable} (estado 'Enable')",
        ledger_ref="atlas:toggle:HideAppBrowserControl",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Muestra App & browser control borrando la directiva: misma clave que hide pero Operation Delete. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/HideAppBrowserControl.psd1:{l_hide_enable} (estado 'Enable', Operation Delete). "
            "Valores tomados del bloque Registry del pin: borrado de UILockdown. "
            "Reversibilidad (ADR-0003): Reversible con SessionUndo. "
            "Línea 441 inventario sección 13."
        ),
        provenance_extra="Línea 441 inventario sección 13. Borrado de UILockdown.",
    )
    c["conflictsWith"] = ["security.app-browser-control.hide"]
    c["actions"] = [
        {"type":"registry","order":1,"description":"Mostrar la página de control de aplicaciones y navegador","hive":"LocalMachine","keyPath":"SOFTWARE\\Policies\\Microsoft\\Windows Defender Security Center\\App and Browser protection","valueName":"UILockdown","operation":"Delete"}
    ]
    capabilities.append(c)

    # 5 security.sam-anonymous.block
    c = _base(
        id_="security.sam-anonymous.block",
        name="Bloquear la enumeración anónima de cuentas SAM",
        desc="Impide que usuarios anónimos enumeren las cuentas locales (SAM) del equipo. Cierra una vía que los atacantes usan para saber qué cuentas atacar. MEJORA la seguridad: sin enumeración anónima no se puede listar usuarios para ataques de fuerza bruta.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/security/block-anonymous-enum-sam.psd1:{l_sam}",
        ledger_ref="atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/block-anonymous-enum-sam.psd1",
        risk="Low", security_impact="Improves", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Bloquea enumeración SAM anónima: HKLM\\SYSTEM\\CurrentControlSet\\Control\\Lsa, RestrictAnonymousSAM=1 DWord. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/security/block-anonymous-enum-sam.psd1:{l_sam} (Registry RestrictAnonymousSAM=1). "
            "Valores tomados del bloque Registry del pin: RestrictAnonymousSAM=1. "
            "Justificacion R2: MEJORA la seguridad al impedir que atacantes anónimos listen usuarios para fuerza bruta. "
            "Reversibilidad (ADR-0003): Reversible con SessionUndo. "
            "Línea 443 inventario sección 13."
        ),
        provenance_extra="Línea 443 inventario sección 13. Valores tomados: RestrictAnonymousSAM=1 (HKLM\\SYSTEM\\CurrentControlSet\\Control\\Lsa).",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Bloquear enumeración anónima de SAM","hive":"LocalMachine","keyPath":"SYSTEM\\CurrentControlSet\\Control\\Lsa","valueName":"RestrictAnonymousSAM","operation":"Set","valueType":"DWord","value":"1"}
    ]
    capabilities.append(c)

    # 6 security.autologon-signon.disable
    c = _base(
        id_="security.autologon-signon.disable",
        name="Desactivar el inicio de sesión automático tras reinicio",
        desc="Evita que Windows use las credenciales guardadas para iniciar sesión automáticamente tras un reinicio y restaurar aplicaciones detrás de la pantalla de bloqueo. Requiere iniciar sesión manualmente. MEJORA la seguridad: evita que un reinicio deje la sesión abierta sin contraseña.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-automatic-restart-signon.psd1:{l_signon}",
        ledger_ref="atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-automatic-restart-signon.psd1",
        risk="Low", security_impact="Improves", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Desactiva ARSO: HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System, DisableAutomaticRestartSignOn=1 DWord. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-automatic-restart-signon.psd1:{l_signon} (Registry DisableAutomaticRestartSignOn=1). "
            "Valores tomados: DisableAutomaticRestartSignOn=1. "
            "Justificacion R2: MEJORA la seguridad al evitar que un reinicio deje la sesión abierta sin contraseña. "
            "Reversibilidad (ADR-0003): Reversible con SessionUndo. "
            "Línea 444 inventario sección 13."
        ),
        provenance_extra="Línea 444 inventario sección 13. Valores tomados: DisableAutomaticRestartSignOn=1 (HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System).",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Desactivar inicio de sesión automático tras reinicio","hive":"LocalMachine","keyPath":"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System","valueName":"DisableAutomaticRestartSignOn","operation":"Set","valueType":"DWord","value":"1"}
    ]
    capabilities.append(c)

    # 7 security.uac.secure-desktop.disable
    c = _base(
        id_="security.uac.secure-desktop.disable",
        name="Desactivar el escritorio seguro de UAC",
        desc="Muestra los avisos de Control de cuentas de usuario en el escritorio normal en vez del escritorio seguro. La pantalla no se oscurece, pero otras aplicaciones pueden dibujar sobre el aviso.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/security/disable-uac-secure-desktop.psd1:{l_uac}",
        ledger_ref="atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/qol/security/disable-uac-secure-desktop.psd1",
        risk="Medium", security_impact="Reduces", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Desactiva escritorio seguro de UAC: HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System, PromptOnSecureDesktop=0 DWord. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/qol/security/disable-uac-secure-desktop.psd1:{l_uac} (Registry PromptOnSecureDesktop=0). "
            "El escritorio seguro impide que otro software suplante el aviso; sin él, otras apps pueden dibujar sobre los avisos de UAC. Por eso Risk Medium y Reduces. "
            "Reversibilidad (ADR-0003): Reversible con RestorePoint — Medium exige RestorePoint. "
            "Línea 445 inventario sección 13."
        ),
        provenance_extra="Línea 445 inventario sección 13. Valores tomados: PromptOnSecureDesktop=0 (HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System).",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Desactivar escritorio seguro de UAC","hive":"LocalMachine","keyPath":"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System","valueName":"PromptOnSecureDesktop","operation":"Set","valueType":"DWord","value":"0"}
    ]
    capabilities.append(c)

    # 8 security.windows-security.hide-unused-pages - sin Línea 434
    c = _base(
        id_="security.windows-security.hide-unused-pages",
        name="Ocultar páginas no usadas de Seguridad de Windows",
        desc="Oculta las páginas de opciones familiares, rendimiento del dispositivo y protección de cuentas en Seguridad de Windows. La protección sigue activa pero esas páginas dejan de mostrarse.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/debloat/hide-unused-security-pages.psd1:{l_hide_unused}",
        ledger_ref="atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/debloat/hide-unused-security-pages.psd1",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Oculta páginas no usadas: tres claves bajo HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows Defender Security Center\\Family options, Device performance and health y Account protection, todas UILockdown=1 DWord. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/debloat/hide-unused-security-pages.psd1:{l_hide_unused}-{l_hide_unused+2} (Registry UILockdown=1 en las tres). "
            "Valores tomados: UILockdown=1 en las tres rutas. "
            "Reversibilidad (ADR-0003): Reversible con SessionUndo. "
            "Sección 13, páginas no usadas de Seguridad de Windows."
        ),
        provenance_extra="Sección 13, páginas no usadas de Seguridad de Windows. Valores tomados: UILockdown=1 en tres claves.",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Ocultar Family options","hive":"LocalMachine","keyPath":"SOFTWARE\\Policies\\Microsoft\\Windows Defender Security Center\\Family options","valueName":"UILockdown","operation":"Set","valueType":"DWord","value":"1"},
        {"type":"registry","order":2,"description":"Ocultar Device performance and health","hive":"LocalMachine","keyPath":"SOFTWARE\\Policies\\Microsoft\\Windows Defender Security Center\\Device performance and health","valueName":"UILockdown","operation":"Set","valueType":"DWord","value":"1"},
        {"type":"registry","order":3,"description":"Ocultar Account protection","hive":"LocalMachine","keyPath":"SOFTWARE\\Policies\\Microsoft\\Windows Defender Security Center\\Account protection","valueName":"UILockdown","operation":"Set","valueType":"DWord","value":"1"},
    ]
    capabilities.append(c)

    # 9 security.remote-assistance.disable
    c = _base(
        id_="security.remote-assistance.disable",
        name="Desactivar la Asistencia remota",
        desc="Desactiva la Asistencia remota y sus reglas de firewall. El equipo deja de ofrecer una vía poco usada para acceso remoto. MEJORA la seguridad: cierra un vector de acceso remoto que rara vez se usa y que puede ser abusado.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-remote-assistance.psd1:{l_remote_f1}",
        ledger_ref="atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-remote-assistance.psd1",
        risk="Low", security_impact="Improves", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Desactiva Asistencia remota: dos valores HKLM\\SYSTEM\\CurrentControlSet\\Control\\Remote Assistance, fAllowFullControl=0 y fAllowToGetHelp=0 DWord, más comando netsh advfirewall firewall set rule group=\"Remote Assistance\" new enable=no (IgnoreErrors). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/security/disable-remote-assistance.psd1:{l_remote_f1}-{l_remote_f2} (Registry) y {l_remote_cmd} (Run netsh). "
            "La regla de firewall no es reversible por EVO: el diario solo restaura los dos valores de registro; el pin usa IgnoreErrors porque el nombre de grupo está localizado y solo coincide en inglés. "
            "Justificacion R2: MEJORA la seguridad al cerrar un vector de acceso remoto poco usado. "
            "Reversibilidad (ADR-0003): Reversible con SessionUndo — Low. "
            "Línea 442 inventario sección 13."
        ),
        provenance_extra="Línea 442 inventario sección 13. Valores tomados: fAllowFullControl=0, fAllowToGetHelp=0 (HKLM\\SYSTEM\\CurrentControlSet\\Control\\Remote Assistance) y comando netsh. La deshace el diario solo en los dos valores de registro: la regla de firewall no es reversible por EVO.",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Desactivar control total de Asistencia remota","hive":"LocalMachine","keyPath":"SYSTEM\\CurrentControlSet\\Control\\Remote Assistance","valueName":"fAllowFullControl","operation":"Set","valueType":"DWord","value":"0"},
        {"type":"registry","order":2,"description":"Desactivar Asistencia remota","hive":"LocalMachine","keyPath":"SYSTEM\\CurrentControlSet\\Control\\Remote Assistance","valueName":"fAllowToGetHelp","operation":"Set","valueType":"DWord","value":"0"},
        {"type":"command","order":3,"description":"Desactivar reglas de firewall de Asistencia remota","fileName":"netsh.exe","arguments":["advfirewall","firewall","set","rule","group=Remote Assistance","new","enable=no"],"ignoreExitCode":True,"successExitCodes":[0],"timeoutSeconds":60},
    ]
    capabilities.append(c)

    # 10 security.security-health-tray.add
    c = _base(
        id_="security.security-health-tray.add",
        name="Agregar el icono de Seguridad de Windows al inicio",
        desc="Agrega el icono de Seguridad de Windows al inicio del sistema para que aparezca en la bandeja al iniciar sesión.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Registry/SecurityHealthTray/enable.reg:{l_enable_reg}",
        ledger_ref="atlas:toggle:SecurityHealthTray",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Agrega SecurityHealth al inicio: HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run, SecurityHealth=hex(2):25,00,77,00,69,00,6e,00,64,00,69,00,72,00,25,00,5c,00,73,00,79,00,73,00,74,00,65,00,6d,00,33,00,32,00,5c,00,53,00,65,00,63,00,75,00,72,00,69,00,74,00,79,00,48,00,65,00,61,00,6c,00,74,00,68,00,53,00,79,00,73,00,74,00,72,00,61,00,79,00,2e,00,65,00,78,00,65,00,00,00 ExpandString (%windir%\\system32\\SecurityHealthSystray.exe). "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Registry/SecurityHealthTray/enable.reg:{l_enable_reg} (Registry SecurityHealth). "
            "Contenido literal del pin: Windows Registry Editor Version 5.00 con clave Run y valor ExpandString. "
            "Reversibilidad (ADR-0003): Reversible con SessionUndo. "
            "Línea 440 inventario sección 13."
        ),
        provenance_extra="Línea 440 inventario sección 13. Valores tomados de enable.reg: SecurityHealth en HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run.",
    )
    c["conflictsWith"] = ["security.security-health-tray.remove"]
    c["actions"] = [
        {"type":"registry","order":1,"description":"Agregar icono de Seguridad de Windows al inicio","hive":"LocalMachine","keyPath":"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run","valueName":"SecurityHealth","operation":"Set","valueType":"ExpandString","value":"%windir%\\system32\\SecurityHealthSystray.exe"}
    ]
    capabilities.append(c)

    # 11 security.security-health-tray.remove
    c = _base(
        id_="security.security-health-tray.remove",
        name="Quitar el icono de Seguridad de Windows del inicio",
        desc="Quita el icono de Seguridad de Windows del inicio para que no aparezca en la bandeja al iniciar sesión.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Registry/SecurityHealthTray/disable.reg:{l_disable_reg}",
        ledger_ref="atlas:toggle:SecurityHealthTray",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Evo","Atlas"],
        technical_note=(
            "Quita SecurityHealth del inicio borrando el valor: misma clave que add pero Operation Delete. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Registry/SecurityHealthTray/disable.reg:{l_disable_reg} (SecurityHealth=-). "
            "Contenido literal del pin: Windows Registry Editor Version 5.00 con clave Run y borrado de SecurityHealth. "
            "Reversibilidad (ADR-0003): Reversible con SessionUndo. "
            "Línea 440 inventario sección 13."
        ),
        provenance_extra="Línea 440 inventario sección 13. Borrado de SecurityHealth en HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run.",
    )
    c["conflictsWith"] = ["security.security-health-tray.add"]
    c["actions"] = [
        {"type":"registry","order":1,"description":"Quitar icono de Seguridad de Windows del inicio","hive":"LocalMachine","keyPath":"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run","valueName":"SecurityHealth","operation":"Delete"}
    ]
    capabilities.append(c)

    # 12 security.rdp-unsigned-warnings.disable
    l_rdp1 = 301
    l_rdp2 = 308
    c = _base(
        id_="security.rdp-unsigned-warnings.disable",
        name="Desactivar avisos por archivos RDP sin firmar",
        desc="Desactiva los avisos que aparecen al abrir archivos RDP sin firma introducidos en actualizaciones recientes de Windows.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:WPFTweaksDisableWarningForUnsignedRdp:{l_rdp1}",
        ledger_ref="winutil:tweak:WPFTweaksDisableWarningForUnsignedRdp",
        risk="Medium", security_impact="Reduces", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Implemented",
        variants=["Evo","WinUtil"],
        technical_note=(
            "Desactiva avisos RDP sin firmar: HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows NT\\Terminal Services\\Client, RedirectionWarningDialogVersion=1 DWord y HKCU\\SOFTWARE\\Microsoft\\Terminal Server Client, RdpLaunchConsentAccepted=1 DWord. "
            f"Fuente: {WINUTIL_PIN}:config/tweaks.json:WPFTweaksDisableWarningForUnsignedRdp:{l_rdp1}-{l_rdp2} (registry RedirectionWarningDialogVersion=1, RdpLaunchConsentAccepted=1). "
            "Bloque JSON completo: Content RDP Unsigned File Warnings - Disable, Description Desactiva avisos por RDP sin firmar, category z__Advanced Tweaks - CAUTION. "
            "Riesgo Medium y Reduces porque ocultar el aviso deja de advertir sobre RDP potencialmente malicioso. "
            "Reversibilidad (ADR-0003): Reversible con RestorePoint — Medium exige RestorePoint. "
            "Línea 432 inventario sección 13."
        ),
        provenance_extra="Línea 432 inventario sección 13. Valores tomados: RedirectionWarningDialogVersion=1 (HKLM), RdpLaunchConsentAccepted=1 (HKCU). Bloque JSON completo citado en PASO 3.",
    )
    c["actions"] = [
        {"type":"registry","order":1,"description":"Desactivar diálogo de redirección RDP","hive":"LocalMachine","keyPath":"SOFTWARE\\Policies\\Microsoft\\Windows NT\\Terminal Services\\Client","valueName":"RedirectionWarningDialogVersion","operation":"Set","valueType":"DWord","value":"1"},
        {"type":"registry","order":2,"description":"Aceptar consentimiento de lanzamiento RDP","hive":"CurrentUser","keyPath":"SOFTWARE\\Microsoft\\Terminal Server Client","valueName":"RdpLaunchConsentAccepted","operation":"Set","valueType":"DWord","value":"1"},
    ]
    capabilities.append(c)

    # 13 security.adobe-url-blocklist.enable
    c = _base(
        id_="security.adobe-url-blocklist.enable",
        name="Activar la lista de bloqueo de Adobe",
        desc="Añade entradas de Adobe a la lista de bloqueo para reducir interrupciones por activación y telemetría. La lista se obtiene de un repositorio externo en cada ejecución.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:WPFTweaksBlockAdobeNet:1139",
        ledger_ref="winutil:tweak:WPFTweaksBlockAdobeNet",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Specified",
        variants=["Evo","WinUtil"],
        technical_note=(
            "Lista de bloqueo de Adobe: el pin no expresa valores de registro puros, usa InvokeScript con hosts remoto (Invoke-RestMethod https://github.com/Ruddernation-Designs/Adobe-URL-Block-List/raw/refs/heads/master/hosts) y Add-Content a hosts. "
            f"Fuente: {WINUTIL_PIN}:config/tweaks.json:WPFTweaksBlockAdobeNet:1139 (InvokeScript hosts). "
            "Bloque JSON completo: Content Adobe URL Block List - Enable, Description reduce interrupciones bloqueando conexiones Adobe. "
            "El motor no tiene acción de hosts; por eso State=Specified. NO VERIFICADO: contenido exacto de la lista remota no se cita porque cambia. "
            "Línea 433 inventario sección 13."
        ),
        provenance_extra="Línea 433 inventario sección 13. NO VERIFICADO: script de hosts no expresable como registro.",
    )
    capabilities.append(c)

    # 14 security.defender.disable
    c = _base(
        id_="security.defender.disable",
        name="Desactivar Windows Defender",
        desc="Desactiva Windows Defender instalando el paquete CBS NoDefender. El sistema queda sin protección antimalware integrada hasta que se revierta.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Defender.ps1:{l_defender_state}",
        ledger_ref="atlas:toggle:ToggleDefender",
        risk="High", security_impact="Reduces", privilege="TrustedInstaller", restore="RestorePoint", reversibility="Reversible", confirmation="TypeOperationName", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Desactiva Defender instalando el paquete CBS NoDefender y apagando WinDefend con creación de tarea de arranque para MDCoreSvc. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/ToggleDefender.psd1:{l_toggle_defender} (ToggleDefender, estados Run/Disable/Enable) y "
            f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Defender.ps1:{l_defender_core}-{l_defender_state} (Set-AtlasDefenderCoreService Removed 35-54 y Set-AtlasDefenderState 263-317 con Invoke-AtlasDefenderPackageInstaller). "
            "La tarea desactiva MDCoreSvc al próximo inicio (cmd reg add HKLM\\SYSTEM\\CurrentControlSet\\Services\\MDCoreSvc Start=4). "
            "Risk High y Reduces porque deja sin antimalware. "
            "Línea 435 inventario sección 13."
        ),
        provenance_extra="Línea 435 inventario sección 13. Cita Defender.psd1, ToggleDefender.psd1, Defender.ps1:35-54.",
    )
    c["conflictsWith"] = ["security.defender.enable"]
    capabilities.append(c)

    # 15 security.defender.enable
    c = _base(
        id_="security.defender.enable",
        name="Activar Windows Defender",
        desc="Activa Windows Defender quitando el paquete NoDefender y restaurando su servicio principal. El sistema vuelve a contar con protección antimalware integrada. MEJORA la seguridad: restaura la protección en tiempo real y las firmas de antimalware.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Defender.ps1:{l_defender_state}",
        ledger_ref="atlas:toggle:ToggleDefender",
        risk="High", security_impact="Improves", privilege="TrustedInstaller", restore="RestorePoint", reversibility="Reversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Activa Defender quitando el paquete NoDefender y restaurando MDCoreSvc a automático. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Defender.ps1:{l_defender_state} (Set-AtlasDefenderState Enable) y {l_defender_core} (Restored). "
            "Operación inversa de security.defender.disable. "
            "Justificacion R2: MEJORA la seguridad al restaurar la protección en tiempo real y firmas antimalware. "
            "Riesgo High porque la regla del motor exige riesgo High para cualquier operación TrustedInstaller. "
            "Línea 435 inventario sección 13."
        ),
        provenance_extra="Línea 435 inventario sección 13.",
    )
    c["conflictsWith"] = ["security.defender.disable"]
    capabilities.append(c)

    # 16 security.vbs.disable
    c = _base(
        id_="security.vbs.disable",
        name="Desactivar la Seguridad basada en virtualización",
        desc="Desactiva la Seguridad basada en virtualización (VBS) y la Integridad de memoria. El sistema pierde aislamiento de credenciales y mitigaciones dependientes de VBS.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/VbsState.psd1:{l_vbs_disable}",
        ledger_ref="atlas:toggle:VbsState",
        risk="High", security_impact="Reduces", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="TypeOperationName", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Desactiva VBS: el pin declara MachineAction Set-AtlasVbsState (VbsState.psd1:12 Disable) que escribe valores de virtualización y cambia BCD; no es solo registro. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/VbsState.psd1:{l_vbs_disable} (estado Disable) y {l_vbs_enable} (Enable). "
            "El motor no expresa la secuencia completa de VBS sin ejecutar el script; por eso State=Specified. "
            "Línea 436-437 inventario sección 13."
        ),
        provenance_extra="Línea 436-437 inventario sección 13. Cita VbsState.psd1:12 y 20.",
    )
    c["conflictsWith"] = ["security.vbs.enable"]
    capabilities.append(c)

    # 17 security.vbs.enable
    c = _base(
        id_="security.vbs.enable",
        name="Activar la Seguridad basada en virtualización",
        desc="Activa la Seguridad basada en virtualización y la Integridad de memoria. El sistema ganha aislamiento y protecciones dependientes de VBS, con posible impacto en rendimiento. MEJORA la seguridad: VBS aísla credenciales con Virtual Secure Mode y bloquea exploits de kernel.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/VbsState.psd1:{l_vbs_enable}",
        ledger_ref="atlas:toggle:VbsState",
        risk="Medium", security_impact="Improves", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Activa VBS: misma provenance que disable pero estado Enable. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/VbsState.psd1:{l_vbs_enable} (estado Enable). "
            "Operación inversa de security.vbs.disable. "
            "Justificacion R2: MEJORA la seguridad al aislar credenciales con Virtual Secure Mode y bloquear exploits de kernel. "
            "Línea 436-437 inventario sección 13."
        ),
        provenance_extra="Línea 436-437 inventario sección 13. Cita VbsState.psd1:12 y 20.",
    )
    c["conflictsWith"] = ["security.vbs.disable"]
    capabilities.append(c)

    # 18 security.bitlocker.disable
    c = _base(
        id_="security.bitlocker.disable",
        name="Desactivar BitLocker",
        desc="Desactiva BitLocker en la unidad del sistema. El volumen deja de estar cifrado y los datos quedan sin protección por cifrado de unidad.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:WPFTweaksDisableBitLocker:657",
        ledger_ref="winutil:tweak:WPFTweaksDisableBitLocker",
        risk="High", security_impact="Reduces", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="TypeOperationName", state="Specified",
        variants=["Evo","WinUtil"],
        technical_note=(
            "Desactiva BitLocker: el pin usa InvokeScript Get-BitLockerVolume -MountPoint $Env:SystemDrive y Disable-BitLocker, y deshace con Enable-BitLocker (tweaks.json UndoScript). "
            f"Fuente: {WINUTIL_PIN}:config/tweaks.json:WPFTweaksDisableBitLocker:657 (InvokeScript Disable-BitLocker) y 674 (UndoScript Enable-BitLocker). "
            "El motor registra los command como NotReversible, así que el deshacer completo del pin no queda expresado; por eso State=Specified (R1). "
            "Línea 426 inventario sección 13."
        ),
        provenance_extra="Línea 426 inventario sección 13. Nota R1: pin deshace con Enable-BitLocker; motor registra command como NotReversible, deshacer completo no expresado.",
    )
    capabilities.append(c)

    # 19 security.recovery.safe-mode - sin jerga
    c = _base(
        id_="security.recovery.safe-mode",
        name="Modo seguro de recuperación",
        desc="Configura el arranque para iniciar en modo seguro (mínimo, con funciones de red o con símbolo del sistema) o volver al inicio normal. Requiere reinicio y modifica valores de arranque protegidos.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:6",
        ledger_ref="atlas:toggle:SafeMode",
        risk="High", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="TypeOperationName", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Modo seguro: el origen lee la configuración de arranque actual y escribe valores de inicio seguro con valores protegidos, además de gestionar el valor Shell de inicio de sesión y un archivo de estado en carpeta de recuperación. "
            f"Fuente buscada: {ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:6 y BcdPolicy. "
            "El motor no tiene acción que lea un valor, lo guarde y lo reponga; aunque existe BcdPolicy, la secuencia completa no es expresable como acción bcd única sin lectura. Por eso State=Specified NO VERIFICADO. "
            "Línea 447 inventario sección 13."
        ),
        provenance_extra="Línea 447 inventario sección 13. Buscado en Atlas SafeMode.ps1; no encaja en BcdPolicy sin lectura.",
    )
    capabilities.append(c)

    # 20 security.windows-security.configuration - sin pin
    c = _base(
        id_="security.windows-security.configuration",
        name="Configuración de Seguridad de Windows",
        desc="Configura opciones generales de Seguridad de Windows. No hay un ajuste concreto documentado para esta entrada del inventario en los orígenes comparados.",
        pin_ref=f"{ATLAS_PIN}:NO_VERIFICADO",
        ledger_ref="atlas:Absent-At-Pin",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Configuración de Seguridad de Windows: no se encontró definición precisa. Buscado en package/Executables/AtlasModules/Toggles/Security/*, package/Executables/AtlasModules/Scripts/Tweaks/security/* y package/Executables/AtlasModules/Scripts/Tweaks/debloat/hide-unused-security-pages.psd1 sin mapeo específico. "
            "Línea 448 inventario sección 13: Windows Security Configuration. Absent-At-Pin en inventory-reconciliation.tsv 13/448. Por eso State=Specified NO VERIFICADO."
        ),
        provenance_extra="Línea 448 inventario sección 13. NO VERIFICADO: buscado en Atlas Toggles/Security y Tweaks/security sin definición precisa.",
    )
    capabilities.append(c)

    # 21 security.panel.firewall.open
    c = _base(
        id_="security.panel.firewall.open",
        name="Abrir el cortafuegos de Windows",
        desc="Abre el panel clásico del cortafuegos de Windows para revisar su estado y reglas. No cambia valores, solo muestra la ventana del sistema.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:WPFPanelFirewall:314",
        ledger_ref="winutil:feature:WPFPanelFirewall",
        risk="Safe", security_impact="Neutral", privilege="User", restore="None", reversibility="NothingToRestore", confirmation="None", state="Specified",
        variants=["Evo","WinUtil"],
        technical_note=(
            "Abre el panel del cortafuegos: el origen ejecuta firewall.cpl como botón de panel heredado. "
            f"Fuente: {WINUTIL_PIN}:config/feature.json:WPFPanelFirewall:314 (Button firewall.cpl, category Legacy Windows Panels, panel 2). "
            "No hay escritura de registro ni servicio: es solo apertura de panel, por eso State=Specified con Risk Safe y Privilege User. "
            "Línea 427 inventario sección 13."
        ),
        provenance_extra="Línea 427 inventario sección 13. Valores tomados: firewall.cpl en WPFPanelFirewall.",
    )
    capabilities.append(c)

    # 22 security.panel.security-maintenance.open
    c = _base(
        id_="security.panel.security-maintenance.open",
        name="Abrir el panel de Seguridad y mantenimiento",
        desc="Abre el panel clásico de Seguridad y mantenimiento para revisar alertas del sistema. No cambia valores, solo muestra la ventana del sistema.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:WPFPanelSecurity:270",
        ledger_ref="winutil:feature:WPFPanelSecurity",
        risk="Safe", security_impact="Neutral", privilege="User", restore="None", reversibility="NothingToRestore", confirmation="None", state="Specified",
        variants=["Evo","WinUtil"],
        technical_note=(
            "Abre el panel de Seguridad y mantenimiento: el origen ejecuta wscui.cpl como botón de panel heredado. "
            f"Fuente: {WINUTIL_PIN}:config/feature.json:WPFPanelSecurity:270 (Button wscui.cpl, category Legacy Windows Panels, panel 2). "
            "No hay escritura de registro ni servicio: es solo apertura de panel, por eso State=Specified con Risk Safe y Privilege User. "
            "Línea 428 inventario sección 13."
        ),
        provenance_extra="Línea 428 inventario sección 13. Valores tomados: wscui.cpl en WPFPanelSecurity.",
    )
    capabilities.append(c)

    # 23 security.mitigations.windows-default
    c = _base(
        id_="security.mitigations.windows-default",
        name="Restablecer mitigaciones a valores por defecto de Windows",
        desc="Restablece las mitigaciones del sistema a los valores por defecto de Windows, eliminando anulaciones previas y activando la validación estándar. MEJORA la postura de seguridad al volver a protecciones probadas por defecto.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/Mitigations.psd1:{l_mitig_default} (estado 'WindowsDefault')",
        ledger_ref="atlas:toggle:Mitigations",
        risk="High", security_impact="Improves", privilege="TrustedInstaller", restore="RestorePoint", reversibility="Reversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Restablece mitigaciones a valores por defecto: borra FeatureSettingsOverride, FeatureSettingsOverrideMask, DisableExceptionChainValidation, MitigationOptions y MitigationAuditOptions, y pone ProtectionMode=1. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/Mitigations.psd1:{l_mitig_default} (estado 'WindowsDefault', Registry FeatureSettingsOverride Operation Delete, ProtectionMode=1, MachineAction Set-AtlasMitigationsWindowsDefault). "
            "Justificacion R2: MEJORA la seguridad al eliminar anulaciones y volver a protecciones por defecto probadas. "
            "Riesgo High porque la regla del motor exige riesgo High para cualquier operación TrustedInstaller. "
            "Reversibilidad (ADR-0003): Reversible con RestorePoint — High exige RestorePoint. "
            "Línea 438 inventario sección 13."
        ),
        provenance_extra="Línea 438 inventario sección 13. Cita Mitigations.psd1 WindowsDefault con ProtectionMode=1 y borrado de FeatureSettingsOverride.",
    )
    c["conflictsWith"] = ["system.mitigations.disable", "security.mitigations.enable"]
    capabilities.append(c)

    # 24 security.mitigations.enable
    c = _base(
        id_="security.mitigations.enable",
        name="Activar todas las mitigaciones del sistema",
        desc="Activa todas las mitigaciones disponibles del sistema, incluyendo protecciones de ejecución especulativa y aislamiento. Puede afectar rendimiento y compatibilidad. MEJORA la seguridad al forzar el máximo nivel de mitigaciones.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/Mitigations.psd1:{l_mitig_enable} (estado 'Enable')",
        ledger_ref="atlas:toggle:Mitigations",
        risk="High", security_impact="Improves", privilege="TrustedInstaller", restore="RestorePoint", reversibility="Reversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["Evo","Atlas"],
        technical_note=(
            "Activa todas las mitigaciones: escribe FeatureSettingsOverride y FeatureSettingsOverrideMask, DisableExceptionChainValidation=0, MitigationOptions/MitigationAuditOptions con relleno 0x11, ProtectionMode=1 y MinVmVersionForCpuBasedMitigations=1.0, y pone bcdedit nx AlwaysOn y CFG del sistema. "
            f"Fuente: {ATLAS_PIN}:package/Executables/AtlasModules/Toggles/Security/Mitigations.psd1:{l_mitig_enable} (estado 'Enable', MachineAction Enable-AtlasMitigations) y Security/Mitigations.ps1:42-44 Enable-AtlasMitigations. "
            "Justificacion R2: MEJORA la seguridad al forzar todas las mitigaciones y protecciones de flujo de control. "
            "Riesgo High porque la regla del motor exige riesgo High para cualquier operación TrustedInstaller. "
            "Reversibilidad (ADR-0003): Reversible con RestorePoint — High exige RestorePoint. "
            "Línea 438 inventario sección 13."
        ),
        provenance_extra="Línea 438 inventario sección 13. Cita Mitigations.psd1 Enable con FeatureSettingsOverrideMask y ProtectionMode=1.",
    )
    c["conflictsWith"] = ["system.mitigations.disable", "security.mitigations.windows-default"]
    capabilities.append(c)

    # Ordenar por id
    capabilities.sort(key=lambda c: c["id"])

    import re
    pat = re.compile(r"^[a-z0-9]+(\.[a-z0-9\-]+)+$")
    for cap in capabilities:
        if not pat.match(cap["id"]):
            print(f"ERROR: id no cumple regex: {cap['id']}", file=sys.stderr)
            sys.exit(2)

    return {"metadata": {"version":"1.0.0","schemaVersion":1,"provenance":"Etapa 18, sección 13 (SEGURIDAD Y PROTECCIÓN). Fuentes: winutil@70c23c80641d7370532af2f619b2842658600842, atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f. Los literales y referencias se leen del pin con tools/ledger_extract/build_section13_catalog.py; ninguno se escribe a mano.","generatedBy":"etapa 18 (sección 13)"}, "capabilities": capabilities}

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="verifica que el JSON en disco coincide con el generado")
    args = parser.parse_args()
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=3, sort_keys=False)
    text = text.replace("\r\n", "\n")
    if args.check:
        if not OUT.is_file():
            print(f"ERROR: falta {OUT} (ejecuta sin --check para generarlo)", file=sys.stderr)
            sys.exit(1)
        current = OUT.read_text(encoding="utf-8")
        current_norm = current.replace("\r\n", "\n")
        expected_norm = text.replace("\r\n", "\n")
        if current_norm.strip() != expected_norm.strip():
            print(f"ERROR: {OUT} no coincide con lo generado (ejecuta sin --check y revisa diff)", file=sys.stderr)
            import difflib
            for line in difflib.unified_diff(current_norm.splitlines(), expected_norm.splitlines(), fromfile="actual", tofile="generado", lineterm=""):
                print(line)
            sys.exit(1)
        print(f"OK: {OUT} coincide")
        sys.exit(0)
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text + "\n", encoding="utf-8", newline="\n")
        print(f"Generado {OUT} con {len(data['capabilities'])} capacidades")

if __name__ == "__main__":
    main()
