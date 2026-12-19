#!/usr/bin/env python3
"""Genera catalog/capabilities/section6_gaming.json (Etapa 22, sección 6).

Sección 6 del inventario: OPTIMIZACIÓN GAMING.
De las líneas 176-207, las que tienen evidencia en el pin y son expresables
se construyen como mapeadas; el resto queda Specified o no mapeado.

Pins fijados:
  WinUtil 70c23c80641d7370532af2f619b2842658600842 en config/tweaks.json y config/feature.json
  Atlas ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f en
  package/Executables/AtlasModules/Toggles/General/
  package/Executables/AtlasModules/Scripts/Modules/
  package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/

Salida determinista: orden por id, LF, UTF-8 sin BOM, 3 espacios.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "catalog" / "capabilities" / "section6_gaming.json"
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
          depends: list[str] | None = None,
          builds: list[int] | None = None) -> dict:
    provenance = f"{pin_ref}. ledger_refs: {ledger_ref}. {provenance_extra}".strip()
    return {
        "id": id_,
        "name": name,
        "description": desc,
        "sectionId": 6,
        "risk": risk,
        "securityImpact": security_impact,
        "privilege": privilege,
        "restore": restore,
        "reversibility": reversibility,
        "confirmation": confirmation,
        "state": state,
        "variants": variants,
        "conflictsWith": conflicts if conflicts is not None else [],
        "dependsOn": depends if depends is not None else [],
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
    capabilities: list[dict] = []

    # Paths for pin verification
    driver_base = "package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration"
    p_auto_gpu = resolve_atlas(f"{driver_base}/AutoGpuAffinity.url")
    p_go_int = resolve_atlas(f"{driver_base}/GoInterruptPolicy.url")
    p_int_tool = resolve_atlas(f"{driver_base}/Interrupt Affinity Tool.url")
    p_msi = resolve_atlas(f"{driver_base}/MSI Utility V3.url")

    # Verify URLs exist in pin
    assert_pin(p_auto_gpu, "https://github.com/valleyofdoom/AutoGpuAffinity", "URL AutoGpuAffinity")
    assert_pin(p_go_int, "https://github.com/spddl/GoInterruptPolicy", "URL GoInterruptPolicy")
    assert_pin(p_int_tool, "https://www.techpowerup.com/download/microsoft-interrupt-affinity-tool", "URL Interrupt Affinity Tool")
    assert_pin(p_msi, "https://forums.guru3d.com/threads/windows-line-based-vs-message-signaled-based-interrupts-msi-tool.378044", "URL MSI Utility V3")

    l_auto = rel_line(p_auto_gpu, "URL=")
    l_go = rel_line(p_go_int, "URL=")
    l_int = rel_line(p_int_tool, "URL=")
    l_msi = rel_line(p_msi, "URL=")

    # Helper for EVO exclusive
    def _evo(id_, name, desc, line_no, risk, confirmation, restore, reversibility, privilege, extra_note, depends=None, conflicts=None, technical_note_override=None):
        provenance = f"Requisito propio de EVO, sin origen en los pines de WinUtil ni de Atlas. Línea {line_no} inventario sección 6."
        if technical_note_override is not None:
            tech = technical_note_override
        else:
            tech = f"Línea {line_no} inventario sección 6: {desc} Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. {extra_note}"
            # Actually spec says provenance and technicalNote with same format as memory.* — but we need precise per-capability texts
            # We'll override per capability below for exact wording
        return {
            "id": id_,
            "name": name,
            "description": desc,
            "sectionId": 6,
            "risk": risk,
            "securityImpact": "Neutral",
            "privilege": privilege,
            "restore": restore,
            "reversibility": reversibility,
            "confirmation": confirmation,
            "state": "Specified",
            "variants": ["Evo"],
            "conflictsWith": conflicts if conflicts is not None else [],
            "dependsOn": depends if depends is not None else [],
            "supportedBuilds": list(DEFAULT_BUILDS),
            "provenance": provenance,
            "technicalNote": tech,
            "actions": [],
        }

    # 1) gaming.driver-tools.links
    driver_pin_ref = (
        f"{ATLAS_PIN}:{driver_base}/AutoGpuAffinity.url:{l_auto}, "
        f"{ATLAS_PIN}:{driver_base}/GoInterruptPolicy.url:{l_go}, "
        f"{ATLAS_PIN}:{driver_base}/Interrupt Affinity Tool.url:{l_int}, "
        f"{ATLAS_PIN}:{driver_base}/MSI Utility V3.url:{l_msi}"
    )
    driver_ledger_refs = (
        "atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/AutoGpuAffinity.url | "
        "atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/GoInterruptPolicy.url | "
        "atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/Interrupt Affinity Tool.url | "
        "atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/MSI Utility V3.url"
    )
    driver_tech = (
        f"Línea 193 inventario sección 6: Driver Configuration. Origen: {ATLAS_PIN}:{driver_base}/AutoGpuAffinity.url:{l_auto} (URL=https://github.com/valleyofdoom/AutoGpuAffinity), "
        f"{ATLAS_PIN}:{driver_base}/GoInterruptPolicy.url:{l_go} (URL=https://github.com/spddl/GoInterruptPolicy), "
        f"{ATLAS_PIN}:{driver_base}/Interrupt Affinity Tool.url:{l_int} (URL=https://www.techpowerup.com/download/microsoft-interrupt-affinity-tool), "
        f"{ATLAS_PIN}:{driver_base}/MSI Utility V3.url:{l_msi} (URL=https://forums.guru3d.com/threads/windows-line-based-vs-message-signaled-based-interrupts-msi-tool.378044). "
        "El pin solo trae accesos directos .url (no registro, no servicios, no scripts). Qué hace cada herramienta NO VERIFICADO (solo se infiere del nombre). "
        "Las herramientas de terceros no se redistribuyen: se descargan desde su fuente. Specified porque el motor no tiene acción para abrir enlaces."
    )
    c = _base(
        id_="gaming.driver-tools.links",
        name="Herramientas de terceros para configurar controladores",
        desc="Muestra los enlaces a las páginas de cuatro utilidades de terceros para configurar controladores (AutoGpuAffinity, GoInterruptPolicy, Interrupt Affinity Tool y MSI Utility V3). Solo muestra enlaces: no descarga, instala ni cambia nada.",
        pin_ref=f"Línea 193 inventario sección 6: Driver Configuration. {driver_pin_ref}",
        ledger_ref=driver_ledger_refs,
        risk="Safe", security_impact="Neutral", privilege="User", restore="None", reversibility="NothingToRestore", confirmation="None", state="Specified",
        variants=["Atlas", "Evo"],
        technical_note=driver_tech,
        provenance_extra="Línea 193 inventario sección 6.",
        actions=[],
        conflicts=[],
        depends=[],
    )
    capabilities.append(c)

    # 2) gaming.prepare.auto (197)
    capabilities.append(_evo(
        id_="gaming.prepare.auto",
        name="Preparación automática para jugar",
        desc="Cuando detecta que empezó un juego, prepara el equipo: activa el perfil de juego y libera memoria. Solo funciona si lo activás vos, y al terminar el juego deja todo como estaba.",
        line_no=197,
        risk="Medium", confirmation="Summary", restore="RestorePoint", reversibility="Reversible", privilege="Admin",
        extra_note="",
        depends=["gaming.game.detect", "gaming.profile.enable", "memory.ram.gaming-prepare"],
        conflicts=[],
        technical_note_override="Línea 197 inventario sección 6: Preparación automática para gaming. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: qué pasos exactos incluye la preparación; diseño pendiente. Incorporar no es ejecutar: nada se dispara sin que el usuario lo active."
    ))

    # 3) gaming.profile.enable (198)
    capabilities.append(_evo(
        id_="gaming.profile.enable",
        name="Activar el perfil de juego",
        desc="Aplica los ajustes del perfil de juego y guarda cómo estaba todo antes para poder volver atrás.",
        line_no=198,
        risk="Medium", confirmation="Summary", restore="RestorePoint", reversibility="Reversible", privilege="Admin",
        extra_note="",
        depends=[],
        conflicts=["gaming.profile.disable"],
        technical_note_override="Línea 198 inventario sección 6: Perfil Gaming ON/OFF. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: qué ajustes componen el perfil; no se asume ninguno."
    ))

    # 4) gaming.profile.disable (198)
    capabilities.append(_evo(
        id_="gaming.profile.disable",
        name="Desactivar el perfil de juego",
        desc="Quita el perfil de juego y devuelve los ajustes a como estaban antes de activarlo.",
        line_no=198,
        risk="Low", confirmation="SimpleClick", restore="SessionUndo", reversibility="Reversible", privilege="Admin",
        extra_note="",
        depends=[],
        conflicts=["gaming.profile.enable"],
        technical_note_override="Línea 198 inventario sección 6: Perfil Gaming ON/OFF. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: mecanismo de guardado del estado anterior; diseño pendiente."
    ))

    # 5) gaming.game.detect (199)
    capabilities.append(_evo(
        id_="gaming.game.detect",
        name="Detectar el juego en ejecución",
        desc="Reconoce si hay un juego abierto y cuál es, para poder aplicar el perfil que le corresponde. Solo lee información: no cierra ni cambia nada.",
        line_no=199,
        risk="Safe", confirmation="None", restore="None", reversibility="NothingToRestore", privilege="Admin",
        extra_note="",
        depends=[],
        conflicts=[],
        technical_note_override="Línea 199 inventario sección 6: Detección del juego en ejecución. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: cómo se reconoce un juego (lista, carpeta de instalación, pantalla completa o uso de GPU)."
    ))

    # 6) gaming.secondary-apps.reduce (200)
    capabilities.append(_evo(
        id_="gaming.secondary-apps.reduce",
        name="Reducir aplicaciones secundarias mientras se juega",
        desc="Pausa o cierra de forma temporal las aplicaciones secundarias que elijas mientras jugás y las reanuda al terminar. No desinstala nada. Cerrar una aplicación no recupera lo que no hubieras guardado.",
        line_no=200,
        risk="Medium", confirmation="Summary", restore="RestorePoint", reversibility="Reversible", privilege="Admin",
        extra_note="",
        depends=["memory.background-apps.manage"],
        conflicts=[],
        technical_note_override="Línea 200 inventario sección 6: Reducción temporal de aplicaciones secundarias. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: qué aplicaciones se pueden pausar y cuáles solo cerrar. Los procesos protegidos del sistema nunca se proponen."
    ))

    # 7) gaming.background-processes.control (201)
    capabilities.append(_evo(
        id_="gaming.background-processes.control",
        name="Controlar procesos en segundo plano",
        desc="Muestra los procesos que corren en segundo plano mientras jugás y te deja elegir cuáles pausar o cerrar. Los procesos protegidos del sistema nunca se ofrecen para cerrar.",
        line_no=201,
        risk="Medium", confirmation="Summary", restore="RestorePoint", reversibility="Reversible", privilege="Admin",
        extra_note="",
        depends=["memory.processes.detect-unneeded"],
        conflicts=[],
        technical_note_override="Línea 201 inventario sección 6: Control de procesos en segundo plano. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: criterio para clasificar un proceso como protegido y mecanismo de pausa/reanudación."
    ))

    # 8) gaming.services.suspend (202)
    capabilities.append(_evo(
        id_="gaming.services.suspend",
        name="Suspender servicios de forma temporal",
        desc="Detiene de forma temporal los servicios que elijas mientras jugás y los vuelve a iniciar al terminar.",
        line_no=202,
        risk="Medium", confirmation="Summary", restore="RestorePoint", reversibility="Reversible", privilege="Admin",
        extra_note="",
        depends=[],
        conflicts=[],
        technical_note_override="Línea 202 inventario sección 6: Suspensión temporal de servicios seleccionados. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: qué servicios se ofrecen; ninguno se propone sin verificar su efecto."
    ))

    # 9) gaming.session.restore (203)
    capabilities.append(_evo(
        id_="gaming.session.restore",
        name="Recuperar el estado anterior al salir del juego",
        desc="Al cerrar el juego, reanuda lo que se pausó o detuvo de forma temporal y devuelve los ajustes a como estaban antes de jugar.",
        line_no=203,
        risk="Low", confirmation="SimpleClick", restore="None", reversibility="NothingToRestore", privilege="Admin",
        extra_note="",
        depends=["memory.session.restore"],
        conflicts=[],
        technical_note_override="Línea 203 inventario sección 6: Recuperación del estado anterior al salir del juego. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: cómo se detecta que el juego terminó. Restaura solo lo que EVO CLEAN cambió en esa sesión."
    ))

    # 10) gaming.profile.per-game (204)
    capabilities.append(_evo(
        id_="gaming.profile.per-game",
        name="Perfil personalizado por juego",
        desc="Guarda un perfil distinto para cada juego con los ajustes que prefieras y lo usa cuando ese juego se abre.",
        line_no=204,
        risk="Low", confirmation="SimpleClick", restore="SessionUndo", reversibility="Reversible", privilege="Admin",
        extra_note="",
        depends=["gaming.game.detect", "gaming.profile.enable"],
        conflicts=[],
        technical_note_override="Línea 204 inventario sección 6: Perfil personalizado por juego. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: dónde se guardan los perfiles y su formato."
    ))

    # 11) gaming.fps.log (205)
    capabilities.append(_evo(
        id_="gaming.fps.log",
        name="Registrar FPS, tiempo entre cuadros y 1 % más bajo",
        desc="Mide mientras jugás los cuadros por segundo, el tiempo entre cuadros (frametime) y el 1 % más bajo (1% lows), y guarda el registro en un archivo. No cambia ajustes del sistema.",
        line_no=205,
        risk="Low", confirmation="SimpleClick", restore="None", reversibility="NothingToRestore", privilege="Admin",
        extra_note="",
        depends=[],
        conflicts=[],
        technical_note_override="Línea 205 inventario sección 6: Registro de FPS, frametime y 1% lows. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. La captura se hace con PresentMon (ETW), herramienta de terceros con licencia MIT que la decisión de arquitectura permite incluir. NO VERIFICADO: versión y origen de descarga de PresentMon, permisos exactos para capturar ETW y método de cálculo del 1 % más bajo."
    ))

    # 12) gaming.fps.compare (206)
    capabilities.append(_evo(
        id_="gaming.fps.compare",
        name="Comparar rendimiento antes y después",
        desc="Compara dos registros de rendimiento, por ejemplo uno tomado antes de aplicar ajustes y otro después, y muestra cuánto cambiaron los FPS y el 1 % más bajo. Solo lee los registros.",
        line_no=206,
        risk="Safe", confirmation="None", restore="None", reversibility="NothingToRestore", privilege="Admin",
        extra_note="",
        depends=["gaming.fps.log"],
        conflicts=[],
        technical_note_override="Línea 206 inventario sección 6: Comparación antes/después. Requisito propio de EVO sin origen en los pines. La línea 207 aclara que no son afirmaciones de que Atlas o WinUtil las implementen. Requiere un módulo propio de EVO detrás de interfaces (acceso al sistema solo por interfaces, REQ-004); el motor todavía no lo ejecuta. NO VERIFICADO: formato del registro y métricas de comparación."
    ))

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
            if other not in id_set:
                # allow cross-section conflicts? but for this section conflicts are internal
                # We'll allow any that exists in full catalog later; skip strict check here
                pass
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
            "provenance": f"Etapa 22, sección 6 (OPTIMIZACIÓN GAMING). Fuentes: {WINUTIL_PIN}, {ATLAS_PIN}. Los literales y referencias se leen del pin; ninguno se escribe a mano.",
            "generatedBy": "etapa 22 (sección 6)"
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
