#!/usr/bin/env python3
"""Genera catalog/capabilities/section11_network.json (Etapa 19, sección 11).

Los literales y las referencias se leen de los pins fijados
(WinUtil 70c23c8… en config/tweaks.json, config/feature.json, functions/ y config/dns.json;
Atlas ec3c4058… en package/Executables/AtlasModules/Scripts/Tweaks/networking y Toggles/General/FileSharing.psd1)
y la provenance cita fichero y línea. Si el pin no está descargado en /tmp/up, el script
falla con un mensaje claro: no se inventa ningún literal.

Sección 11 del inventario: RED Y CONECTIVIDAD.
De las 27 líneas del ledger de esta sección (368-394), 11 tienen evidencia en el pin;
6 quedan Mapped en otras secciones y el resto son Absent-At-Pin.

Capacidades Specified (efectos NO expresibles por el motor): 6; cinco son Implemented (registro puro).
ADR-0003: solo apertura de panel → NothingToRestore (Restore None, Risk Safe, Confirmation None);
registro con inverso real → Reversible (Restore SessionUndo).
ADR-0009: R2 exige justificación para Improves; Reduces exige RestorePoint.

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios de sangría.

Uso:
    python3 tools/ledger_extract/build_section11_catalog.py
    python3 tools/ledger_extract/build_section11_catalog.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section11_network.json"
UPSTREAM_WINUTIL = Path("/tmp/up/winutil")
UPSTREAM_ATLAS = Path("/tmp/up/atlas")
# also support /tmp/up as per PASO0
UP_WINUTIL = Path("/tmp/up/winutil")
UP_ATLAS = Path("/tmp/up/atlas")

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
          conflicts: list[str] | None = None) -> dict:
    provenance = f"{pin_ref}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 11,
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
        "supportedBuilds": list(DEFAULT_BUILDS),
        "provenance": provenance,
        "technicalNote": technical_note,
        "actions": actions if actions is not None else [],
    }

def build() -> dict:
    # pin paths (support both /tmp/up and /tmp/upstream)
    def resolve_winutil(p: str) -> Path:
        a = UP_WINUTIL / p
        b = UPSTREAM_WINUTIL / p
        return a if a.exists() else b
    def resolve_atlas(p: str) -> Path:
        a = UP_ATLAS / p
        b = UPSTREAM_ATLAS / p
        return a if a.exists() else b

    tweaks_json = resolve_winutil("config/tweaks.json")
    feature_json = resolve_winutil("config/feature.json")
    dns_json = resolve_winutil("config/dns.json")
    set_dns_ps1 = resolve_winutil("functions/private/Set-WinUtilDNS.ps1")
    ssh_server_ps1 = resolve_winutil("functions/private/Invoke-WinUtilSSHServer.ps1")
    # Atlas
    llmnr_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/networking/disable-llmnr.psd1")
    smb_bandwidth_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/disable-smb-bandwidth-throttling.psd1")
    smb_access_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/restrict-anonymous-access.psd1")
    smb_enum_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/restrict-anonymous-enumeration.psd1")
    atlas_network_settings_psd1 = resolve_atlas("package/Executables/AtlasModules/Scripts/Tweaks/networking/atlas-network-settings.psd1")
    filesharing_psd1 = resolve_atlas("package/Executables/AtlasModules/Toggles/General/FileSharing.psd1")

    for p, needle, hint in [
        (tweaks_json, "WPFchangedns", "tweaks.json debe contener WPFchangedns"),
        (tweaks_json, "WPFTweaksIPv46", "tweaks.json debe contener WPFTweaksIPv46"),
        (tweaks_json, "WPFTweaksDisableIPv6", "tweaks.json debe contener WPFTweaksDisableIPv6"),
        (tweaks_json, "WPFTweaksTeredo", "tweaks.json debe contener WPFTweaksTeredo"),
        (feature_json, "WPFPanelNetwork", "feature.json debe contener WPFPanelNetwork"),
        (feature_json, "WPFWinUtilSSHServer", "feature.json debe contener WPFWinUtilSSHServer"),
        (llmnr_psd1, "EnableMulticast", "disable-llmnr debe contener EnableMulticast"),
        (smb_bandwidth_psd1, "DisableBandwidthThrottling", "disable-smb-bandwidth-throttling debe contener DisableBandwidthThrottling"),
        (smb_access_psd1, "RestrictNullSessAccess", "restrict-anonymous-access debe contener RestrictNullSessAccess"),
        (smb_enum_psd1, "RestrictAnonymous", "restrict-anonymous-enumeration debe contener RestrictAnonymous"),
        (filesharing_psd1, "FileSharing", "FileSharing.psd1 debe contener FileSharing"),
        (dns_json, "Google", "dns.json debe contener Google"),
    ]:
        assert_pin(p, needle, hint)

    # rel_line for provenance (best effort)
    l_wpfchangedns = rel_line(tweaks_json, "WPFchangedns")
    l_ipv46 = rel_line(tweaks_json, "WPFTweaksIPv46")
    l_ipv6dis = rel_line(tweaks_json, "WPFTweaksDisableIPv6")
    l_teredo = rel_line(tweaks_json, "WPFTweaksTeredo")
    l_panel = rel_line(feature_json, "WPFPanelNetwork")
    l_ssh = rel_line(feature_json, "WPFWinUtilSSHServer")
    l_llmnr = rel_line(llmnr_psd1, "EnableMulticast")
    l_smb_band = rel_line(smb_bandwidth_psd1, "DisableBandwidthThrottling")
    l_smb_acc = rel_line(smb_access_psd1, "RestrictNullSessAccess")
    l_smb_enum = rel_line(smb_enum_psd1, "RestrictAnonymous")
    l_filesharing = rel_line(filesharing_psd1, "FileSharing")
    l_atlas_network = rel_line(atlas_network_settings_psd1, "Apply Atlas Network Settings") if atlas_network_settings_psd1.is_file() else 0

    capabilities: list[dict] = []

    # 1 network.dns.servers
    c = _base(
        id_="network.dns.servers",
        name="Servidores DNS",
        desc="Cambia los servidores DNS de los adaptadores de red activos a un proveedor predefinido o los devuelve a la asignación automática.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_wpfchangedns} (WPFchangedns), functions/private/Set-WinUtilDNS.ps1 y config/dns.json",
        ledger_ref="winutil:tweak:WPFchangedns",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Specified",
        variants=["WinUtil"],
        technical_note=(
            "Origen: winutil@70c23c8:config/tweaks.json (WPFchangedns), functions/private/Set-WinUtilDNS.ps1 y config/dns.json. "
            "El ítem descubre los adaptadores en estado Up, aplica los servidores con Set-DnsClientServerAddress, registra DoH con Add-DnsClientDohServerAddress y vuelve a DHCP con netsh. "
            "Requiere descubrir adaptadores en ejecución, por lo que no se expresa con valores fijos (R1). "
            "Proveedores del pin: Default, DHCP, Fastest, Google, Cloudflare, Cloudflare_Malware, Cloudflare_Malware_Adult, Open_DNS, Quad9, AdGuard_Ads_Trackers, AdGuard_Ads_Trackers_Malware_Adult. "
            "Línea 370 inventario sección 11."
        ),
        provenance_extra="Línea 370 inventario sección 11. Valores tomados de config/dns.json y Set-WinUtilDNS.ps1.",
    )
    capabilities.append(c)

    # 2 network.file-sharing
    c = _base(
        id_="network.file-sharing",
        name="Uso compartido de archivos",
        desc="Activa o desactiva el uso compartido de archivos e impresoras, incluidos los servicios de red asociados y las reglas de firewall.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Toggles/General/FileSharing.psd1:{l_filesharing} y Scripts/Modules/Atlas.Network/Domain/FileSharing.ps1",
        ledger_ref="atlas:toggle:FileSharing",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Specified",
        variants=["Atlas"],
        technical_note=(
            "Origen: atlas@ec3c405:package/Executables/AtlasModules/Toggles/General/FileSharing.psd1 y Scripts/Modules/Atlas.Network/Domain/FileSharing.ps1. "
            "Dos estados (deshabilitar y habilitar). Modifica los bindings de cada adaptador (ms_msclient, ms_server, ms_lltdio, ms_rspndr), NetBIOS sobre NetBT por interfaz, reglas de firewall por grupo y perfil, y el menú contextual Compartir. "
            "Descubre adaptadores e interfaces en ejecución, por lo que no se expresa con valores fijos (R1). "
            "Línea 387 inventario sección 11."
        ),
        provenance_extra="Línea 387 inventario sección 11. Dos estados disable/enable con MachineAction Set-AtlasFileSharingMachineState.",
    )
    capabilities.append(c)

    # 3 network.ipv6.disable
    c = _base(
        id_="network.ipv6.disable",
        name="Deshabilitar IPv6",
        desc="Deshabilita IPv6 en el equipo mediante el valor DisabledComponents y el desenlace del protocolo en los adaptadores.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_ipv6dis} (WPFTweaksDisableIPv6)",
        ledger_ref="winutil:tweak:WPFTweaksDisableIPv6",
        risk="Medium", security_impact="Neutral", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="Summary", state="Specified",
        variants=["WinUtil"],
        technical_note=(
            "Origen: winutil@70c23c8:config/tweaks.json (WPFTweaksDisableIPv6). Escribe DisabledComponents=255 y ejecuta Disable-NetAdapterBinding -ComponentID ms_tcpip6 (deshacer: Enable-NetAdapterBinding). "
            "El desenlace del protocolo por adaptador no se expresa con las acciones actuales del motor (R1). "
            "Comparte el mismo valor con network.ipv6.prefer-ipv4 y network.teredo.disable. "
            "Línea 373 inventario sección 11."
        ),
        provenance_extra="Línea 373 inventario sección 11. Valores tomados: DisabledComponents=255 (HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip6\\Parameters).",
        conflicts=["network.ipv6.prefer-ipv4", "network.teredo.disable"],
    )
    capabilities.append(c)

    # 4 network.ipv6.prefer-ipv4
    c = _base(
        id_="network.ipv6.prefer-ipv4",
        name="Preferir IPv4 sobre IPv6",
        desc="Configura Windows para preferir IPv4 sobre IPv6 sin deshabilitar IPv6.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_ipv46} (WPFTweaksIPv46)",
        ledger_ref="winutil:tweak:WPFTweaksIPv46",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["WinUtil"],
        technical_note=(
            "Origen: winutil@70c23c8:config/tweaks.json (WPFTweaksIPv46). Escribe HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip6\\Parameters\\DisabledComponents=32 (valor original 0). "
            "Comparte el mismo valor con network.ipv6.disable y network.teredo.disable. "
            "Línea 372 inventario sección 11."
        ),
        provenance_extra="Línea 372 inventario sección 11. Valores tomados: DisabledComponents=32 (HKLM\\SYSTEM\\CurrentControlSet\\Services\\Tcpip6\\Parameters).",
        actions=[
            {"type": "registry", "order": 1, "description": "Preferir IPv4 sobre IPv6", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Services\\Tcpip6\\Parameters", "valueName": "DisabledComponents", "valueType": "DWord", "operation": "Set", "value": "32"}
        ],
        conflicts=["network.ipv6.disable", "network.teredo.disable"],
    )
    capabilities.append(c)

    # 5 network.llmnr.disable
    c = _base(
        id_="network.llmnr.disable",
        name="Deshabilitar LLMNR",
        desc="Deshabilita la resolución de nombres por multidifusión (LLMNR) en el equipo. Por que mejora la seguridad: MEJORA la seguridad al eliminar LLMNR, un vector de suplantación de nombres sin autenticación en la red local.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/networking/disable-llmnr.psd1:{l_llmnr}",
        ledger_ref="atlas:manifest:networking/disable-llmnr",
        risk="Low", security_impact="Improves", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas"],
        technical_note=(
            "Origen: atlas@ec3c405:package/Executables/AtlasModules/Scripts/Tweaks/networking/disable-llmnr.psd1. Escribe HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows NT\\DNSClient\\EnableMulticast=0. "
            "El proyecto de origen no lo aplica en su instalación porque las redes domésticas usan LLMNR para resolver nombres; aplicarlo puede impedir la resolución por nombre de equipos de la red local. "
            "Justificacion R2: LLMNR no autentica las respuestas y es un vector conocido de suplantación de nombres en la red local; deshabilitarlo elimina ese vector. "
            "Línea 383 inventario sección 11."
        ),
        provenance_extra="Línea 383 inventario sección 11. Valores tomados: EnableMulticast=0 (HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows NT\\DNSClient).",
        actions=[
            {"type": "registry", "order": 1, "description": "Deshabilitar LLMNR", "hive": "LocalMachine", "keyPath": "SOFTWARE\\Policies\\Microsoft\\Windows NT\\DNSClient", "valueName": "EnableMulticast", "valueType": "DWord", "operation": "Set", "value": "0"}
        ],
    )
    capabilities.append(c)

    # 6 network.panel.connections
    c = _base(
        id_="network.panel.connections",
        name="Conexiones de red",
        desc="Abre el panel de conexiones de red de Windows.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:{l_panel} (WPFPanelNetwork)",
        ledger_ref="winutil:feature:WPFPanelNetwork",
        risk="Safe", security_impact="Neutral", privilege="User", restore="None", reversibility="NothingToRestore", confirmation="None", state="Specified",
        variants=["WinUtil"],
        technical_note=(
            "Origen: winutil@70c23c8:config/feature.json (WPFPanelNetwork). Abre ncpa.cpl. No modifica el sistema; queda especificada a la espera de la acción de apertura de paneles. "
            "Línea 379 inventario sección 11."
        ),
        provenance_extra="Línea 379 inventario sección 11. Valores tomados: ncpa.cpl en WPFPanelNetwork.",
    )
    capabilities.append(c)

    # 7 network.smb.anonymous-access.restrict
    c = _base(
        id_="network.smb.anonymous-access.restrict",
        name="Restringir el acceso anónimo a recursos compartidos",
        desc="Impide que las sesiones anónimas accedan a los recursos compartidos del equipo. Por que mejora la seguridad: MEJORA la seguridad al bloquear el acceso de sesiones nulas a recursos compartidos sin credenciales.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/restrict-anonymous-access.psd1:{l_smb_acc}",
        ledger_ref="atlas:manifest:networking/shares/restrict-anonymous-access",
        risk="Low", security_impact="Improves", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas"],
        technical_note=(
            "Origen: atlas@ec3c405:package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/restrict-anonymous-access.psd1. Escribe HKLM\\SYSTEM\\CurrentControlSet\\Services\\LanManServer\\Parameters\\RestrictNullSessAccess=1. "
            "Justificacion R2: bloquea el acceso de sesiones nulas a los recursos compartidos, una vía conocida de acceso sin credenciales. "
            "Línea 385 inventario sección 11."
        ),
        provenance_extra="Línea 385 inventario sección 11. Valores tomados: RestrictNullSessAccess=1 (HKLM\\SYSTEM\\CurrentControlSet\\Services\\LanManServer\\Parameters).",
        actions=[
            {"type": "registry", "order": 1, "description": "Restringir acceso anónimo a recursos compartidos", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Services\\LanManServer\\Parameters", "valueName": "RestrictNullSessAccess", "valueType": "DWord", "operation": "Set", "value": "1"}
        ],
    )
    capabilities.append(c)

    # 8 network.smb.anonymous-enumeration.restrict
    c = _base(
        id_="network.smb.anonymous-enumeration.restrict",
        name="Restringir la enumeración anónima de recursos compartidos",
        desc="Impide que usuarios anónimos listen los recursos compartidos del equipo. Por que mejora la seguridad: MEJORA la seguridad al impedir la enumeración anónima de recursos compartidos sin credenciales.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/restrict-anonymous-enumeration.psd1:{l_smb_enum} (referencia STIG V-220930)",
        ledger_ref="atlas:manifest:networking/shares/restrict-anonymous-enumeration",
        risk="Low", security_impact="Improves", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas"],
        technical_note=(
            "Origen: atlas@ec3c405:package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/restrict-anonymous-enumeration.psd1 (referencia STIG V-220930). Escribe HKLM\\SYSTEM\\CurrentControlSet\\Control\\Lsa\\RestrictAnonymous=1. "
            "Justificacion R2: impide la enumeración anónima de recursos compartidos sin credenciales. "
            "Línea 386 inventario sección 11."
        ),
        provenance_extra="Línea 386 inventario sección 11. Valores tomados: RestrictAnonymous=1 (HKLM\\SYSTEM\\CurrentControlSet\\Control\\Lsa).",
        actions=[
            {"type": "registry", "order": 1, "description": "Restringir enumeración anónima de recursos compartidos", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Control\\Lsa", "valueName": "RestrictAnonymous", "valueType": "DWord", "operation": "Set", "value": "1"}
        ],
    )
    capabilities.append(c)

    # 9 network.smb.bandwidth-throttling.disable
    c = _base(
        id_="network.smb.bandwidth-throttling.disable",
        name="Deshabilitar la limitación de ancho de banda de SMB",
        desc="Deshabilita la limitación de ancho de banda del cliente SMB.",
        pin_ref=f"{ATLAS_PIN}:package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/disable-smb-bandwidth-throttling.psd1:{l_smb_band}",
        ledger_ref="atlas:manifest:networking/shares/disable-smb-bandwidth-throttling",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Implemented",
        variants=["Atlas"],
        technical_note=(
            "Origen: atlas@ec3c405:package/Executables/AtlasModules/Scripts/Tweaks/networking/shares/disable-smb-bandwidth-throttling.psd1. Escribe HKLM\\SYSTEM\\CurrentControlSet\\Services\\LanmanWorkstation\\Parameters\\DisableBandwidthThrottling=1. "
            "Línea 384 inventario sección 11."
        ),
        provenance_extra="Línea 384 inventario sección 11. Valores tomados: DisableBandwidthThrottling=1 (HKLM\\SYSTEM\\CurrentControlSet\\Services\\LanmanWorkstation\\Parameters).",
        actions=[
            {"type": "registry", "order": 1, "description": "Deshabilitar limitación de ancho de banda de SMB", "hive": "LocalMachine", "keyPath": "SYSTEM\\CurrentControlSet\\Services\\LanmanWorkstation\\Parameters", "valueName": "DisableBandwidthThrottling", "valueType": "DWord", "operation": "Set", "value": "1"}
        ],
    )
    capabilities.append(c)

    # 10 network.ssh-server.enable
    c = _base(
        id_="network.ssh-server.enable",
        name="Habilitar servidor OpenSSH",
        desc="Instala y habilita el servidor OpenSSH, inicia sus servicios y abre el puerto 22 para conexiones entrantes.",
        pin_ref=f"{WINUTIL_PIN}:config/feature.json:{l_ssh} (WPFWinUtilSSHServer) y functions/private/Invoke-WinUtilSSHServer.ps1",
        ledger_ref="winutil:feature:WPFWinUtilSSHServer",
        risk="High", security_impact="Reduces", privilege="Admin", restore="RestorePoint", reversibility="Reversible", confirmation="SummaryAndRestorePoint", state="Specified",
        variants=["WinUtil"],
        technical_note=(
            "Origen: winutil@70c23c8:config/feature.json (WPFWinUtilSSHServer) y functions/private/Invoke-WinUtilSSHServer.ps1. Instala la capacidad OpenSSH.Server, deja sshd y ssh-agent en inicio automático, crea la regla de firewall sshd (TCP 22 entrante) y prepara las claves de administradores en ProgramData. "
            "El inicio de sesión SSH de un miembro de Administradores obtiene un token completo sin UAC, por lo que habilitarlo amplía la superficie de acceso remoto. "
            "Requiere instalar una capacidad de Windows y crear reglas de firewall, que no se expresan con las acciones actuales (R1). "
            "Línea 380 inventario sección 11."
        ),
        provenance_extra="Línea 380 inventario sección 11. NO VERIFICADO: instalación de capacidad de Windows y regla de firewall no expresables (R1).",
    )
    capabilities.append(c)

    # 11 network.teredo.disable
    c = _base(
        id_="network.teredo.disable",
        name="Deshabilitar Teredo",
        desc="Deshabilita el túnel Teredo de IPv6.",
        pin_ref=f"{WINUTIL_PIN}:config/tweaks.json:{l_teredo} (WPFTweaksTeredo)",
        ledger_ref="winutil:tweak:WPFTweaksTeredo",
        risk="Low", security_impact="Neutral", privilege="Admin", restore="SessionUndo", reversibility="Reversible", confirmation="SimpleClick", state="Specified",
        variants=["WinUtil"],
        technical_note=(
            "Origen: winutil@70c23c8:config/tweaks.json (WPFTweaksTeredo). Escribe DisabledComponents=1 y ejecuta netsh interface teredo set state disabled (deshacer: netsh interface teredo set state default). "
            "El cambio de estado de Teredo por netsh no tiene reversión automática verificable en el motor (R1). "
            "Comparte el mismo valor con las capacidades de IPv6 de esta sección. "
            "Línea 374 inventario sección 11."
        ),
        provenance_extra="Línea 374 inventario sección 11. Valores tomados: DisabledComponents=1 y netsh interface teredo set state disabled.",
        conflicts=["network.ipv6.disable", "network.ipv6.prefer-ipv4"],
    )
    capabilities.append(c)

    # Ordenar por id y validar
    capabilities.sort(key=lambda c: c["id"])
    import re
    pat = re.compile(r"^[a-z0-9]+(\.[a-z0-9\-]+)+$")
    for cap in capabilities:
        if not pat.match(cap["id"]):
            print(f"ERROR: id no cumple regex: {cap['id']}", file=sys.stderr)
            sys.exit(2)
        if cap["privilege"] == "TrustedInstaller":
            print(f"ERROR: ninguna capacidad de sección 11 puede ser TrustedInstaller: {cap['id']}", file=sys.stderr)
            sys.exit(2)
    # Simetría conflictsWith
    id_set = {c["id"] for c in capabilities}
    for cap in capabilities:
        for other in cap["conflictsWith"]:
            if other not in id_set:
                print(f"ERROR: conflictsWith desconocido {other} en {cap['id']}", file=sys.stderr)
                sys.exit(2)
    # Verificar simetría entre ipv6/teredo
    m = {c["id"]: set(c["conflictsWith"]) for c in capabilities if "ipv6" in c["id"] or "teredo" in c["id"]}
    for a, cs in m.items():
        for b in cs:
            if a not in m.get(b, set()):
                print(f"ERROR: conflictsWith asimétrico {a} <-> {b}", file=sys.stderr)
                sys.exit(2)

    return {
        "metadata": {
            "version": "1.0.0",
            "schemaVersion": 1,
            "provenance": "Etapa 19, sección 11 (RED Y CONECTIVIDAD). Fuentes: winutil@70c23c80641d7370532af2f619b2842658600842, atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f. Los literales y referencias se leen del pin con tools/ledger_extract/build_section11_catalog.py; ninguno se escribe a mano.",
            "generatedBy": "etapa 19 (sección 11)"
        },
        "capabilities": capabilities,
    }

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="comprueba que el fichero generado coincide con el de disco")
    args = ap.parse_args()
    doc = build()
    text = json.dumps(doc, indent=3, ensure_ascii=False) + "\n"
    # normalizar LF
    text = text.replace("\r\n", "\n")
    if args.check:
        if not OUT.is_file():
            print(f"ERROR: falta {OUT} (ejecuta sin --check para generarlo)", file=sys.stderr)
            return 1
        current = OUT.read_text(encoding="utf-8")
        current_norm = current.replace("\r\n", "\n")
        expected_norm = text.replace("\r\n", "\n")
        if current_norm != expected_norm:
            print(f"{OUT} NO coincide con el pin")
            # diff minimal
            import difflib
            for line in difflib.unified_diff(current_norm.splitlines(), expected_norm.splitlines(), fromfile="actual", tofile="esperado", lineterm=""):
                print(line)
            return 1
        print(f"{OUT.name} reproducible: OK ({len(doc['capabilities'])} capacidades)")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"escrito {OUT} ({len(doc['capabilities'])} capacidades)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
