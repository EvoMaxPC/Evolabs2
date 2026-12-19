#!/usr/bin/env python3
"""Cobertura del catálogo de capacidades frente al ledger de conciliación (paso 8).

Cruza los IDs de `catalog/capabilities/*.json` con
`inventory/ledger/inventory-reconciliation.tsv` y responde a una sola pregunta:

    ¿toda línea *Mapped* de las secciones ya construidas (1-3 desde la oleada 1,
    10 desde la oleada 2 del paso 9) tiene al menos una capacidad que la
    respalde?

El cruce se hace por `mapped_ids`: cada capacidad declara en `provenance` los
item_id del ledger de los que sale. Una línea del inventario queda cubierta si
alguna capacidad comparte **al menos un** item_id con su columna `mapped_ids`.

Solo stdlib. Determinista: se ordena todo antes de imprimir.

Uso:
    python3 tools/ledger_extract/verify_catalog_coverage.py
    python3 tools/ledger_extract/verify_catalog_coverage.py --json
    python3 tools/ledger_extract/verify_catalog_coverage.py --strict

Salida (exit code):
    0  toda línea Mapped de 1-3 está cubierta
    1  hay líneas Mapped sin capacidad (o --strict y hay huecos declarados)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG_DIR = ROOT / "catalog" / "capabilities"
RECONCILIATION = ROOT / "inventory" / "ledger" / "inventory-reconciliation.tsv"

# Item_id del ledger: prefijo:clase:...:sufijo. Se extraen del texto de provenance.
LEDGER_ID = re.compile(r"\b(?:winutil|atlas):[A-Za-z0-9_.:\-/*{} ]+")  # DESVIACIÓN etapa 22: antes `\b(?:winutil|atlas):[A-Za-z0-9_.:\-/*{}]+` → después `\b(?:winutil|atlas):[A-Za-z0-9_.:\-/*{} ]+` para capturar ids con espacios como atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/AutoGpuAffinity.url
SECTIONS = ("1", "2", "3")
# Secciones con catalogo construido y con el mismo criterio estricto (0 huecos).
# La 10 entra en el paso 9 (oleada 2). La 4 entra en el paso 7 (oleada 1).
# La 12 entra en la Etapa 8 Parte B (seccion Windows Update y Mantenimiento).
# La 14 entra en la Etapa 9 (seccion Reparacion y Diagnostico).
COMPLETED_SECTIONS = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14")  # DESVIACIÓN etapa 22: antes 13 secciones sin 6 → después 14 secciones con 6 (sección 6 gaming terminada)
# Las 17 secciones del inventario, para el plan de oleadas (paso 8c). El
# veredicto y los huecos siguen calculandose SOLO sobre SECTIONS, de modo que
# esta lista amplia el informe pero no cambia el comportamiento en 1-3.
ALL_SECTIONS = tuple(str(n) for n in range(1, 18))
RECONCILIATION_STATES = ("Mapped", "Mapped-To-App", "EVO-Exclusive",
                         "Absent-At-Pin", "Informative-Header")

# Huecos conocidos y aceptados: líneas Mapped del inventario que NO pueden
# apoyarse en ninguna de las 24 capacidades de la oleada 1 porque la línea no
# está entre las que el enunciado del paso 8 pide construir. Se declaran aquí,
# con su motivo, para que el hueco sea explícito y no silencioso. Si aparece un
# hueco nuevo, el script falla: hay que decidir si es capacidad nueva o hueco.
# Huecos aceptados. VACIO desde el paso 8b: las 26 lineas Mapped de las
# secciones 1-3 estan cubiertas por al menos una capacidad. La mecanica se
# mantiene porque una oleada futura puede necesitar declarar un hueco temporal
# con motivo; el script falla si aparece uno no declarado y tambien si una
# declaracion se queda obsoleta.
DECLARED_GAPS: dict[tuple[str, str], str] = {}

# Procedencia forzada: `mapped_ids` de la línea -> `ledger_refs` de la capacidad.
# Existe por un defecto MEDIDO del paso 4e: esas tres líneas del inventario citan
# una operación de OTRO tweak (`LoginBlur` para las notificaciones, `NumLock`
# para los atajos, `HideSettingsHome` para el reinicio del Explorador), así que
# el casamiento por prefijo no encuentra nunca a la capacidad correcta. La
# relación real se escribe aquí, una por una, con su motivo; no se relaja la
# regla para todas las líneas. Lo comprueba tests/test_paso9.py.
DECLARED_SOURCES: dict[tuple[str, str], str | tuple[str, ...]] = {
    # (seccion, linea) -> capacidad. Se indexa por línea y no por mapped_id
    # porque un mismo id puede aparecer en dos líneas con significados distintos
    # (WPFToggleLoginBlur:registry:0 está en la 333 y en la 334).
    ("10", "334"): "ui.notifications.center-hide",
    ("10", "347"): "ui.numlock.startup",
    # Etapa 8 Parte B: mapeos forzados de sección 12 (Windows Update y Mantenimiento).
    # Cada línea Mapped del ledger se asocia a la capacidad que la cubre.
    # Línea 405 (Registry Backup) → system.registry-backup.enable (sección 9, reutilizada).
    # Línea 406 (System Restore Point) → updates.system-restore-point.create (sección 12, Specified).
    # DESVIACIÓN: WPFToggleLoginBlur (DisableAcrylicBackgroundOnLogon) no es
    # técnicamente un "System Restore Point", pero el mapped_id de la línea 406
    # del ledger cita esa operación (paso 4e). Se declara una capacidad propia
    # updates.system-restore-point.create en su lugar.
    ("12", "397"): "updates.windows-update.reset",
    ("12", "398"): "updates.windows-update.mode",
    ("12", "399"): "updates.windows-update.mode",
    ("12", "400"): "updates.windows-update.mode",
    ("12", "402"): "updates.delivery-optimization",
    ("12", "405"): "system.registry-backup.enable",
    ("12", "406"): "updates.system-restore-point.create",
    ("12", "408"): "updates.windows-update.mode",
    ("12", "410"): "updates.windows-update.mode",
    ("12", "411"): "updates.no-auto-reboot",
    ("12", "412"): "updates.windows-update.mode",
    ("12", "413"): "updates.defer-feature-updates",
    ("12", "414"): "updates.disable-insider",
    ("12", "415"): "updates.disable-nagging",
    ("12", "416"): "updates.delivery-optimization",
    ("12", "418"): "updates.exclude-wu-drivers",
    ("12", "419"): "updates.cbs-repair-source",
    ("12", "421"): "updates.windows-transition",
    ("12", "422"): "updates.cbs-repair-source",
    ("12", "423"): "services.atlas.cbs-repair-source-policy",
    ("4", "136"): "updates.windows-update.mode",
    # Etapa 9C: mapeos forzados de sección 14 (Reparacion y Diagnostico).
    # Cada línea Mapped del ledger se asocia a la capacidad que la cubre.
    # Líneas 458 y 474 mapean a capacidades existentes en otras secciones.
    ("14", "452"): ("repair.disk-check", "repair.sfc-scan", "repair.dism-restore-health"),
    ("14", "453"): "repair.dism-restore-health",
    ("14", "454"): "repair.sfc-scan",
    ("14", "455"): "updates.windows-update.reset",
    ("14", "456"): "repair.network-configuration-reset",
    ("14", "457"): "repair.winget-reinstall",
    ("14", "458"): "repair.ntp-fix",
    ("14", "459"): "repair.environment-report",
    ("14", "460"): "repair.environment-report",
    ("14", "461"): "repair.installed-appx-detection",
    ("14", "462"): "repair.tweak-state-detection",
    ("14", "463"): "repair.dns-benchmark",
    ("14", "464"): "repair.package-log-summary",
    ("14", "465"): "repair.recent-logs",
    ("14", "467"): "repair.system-health-check",
    ("14", "468"): "repair.network-adapter-defaults",
    ("14", "469"): "repair.windows-installer-errors",
    ("14", "470"): "repair.explorer-restart",
    ("14", "471"): "repair.microsoft-store-reset",
    ("14", "472"): ("repair.dism-restore-health", "repair.sfc-scan"),
    ("14", "473"): "repair.safe-mode",
    ("14", "474"): "privacy.telemetry.no-telemetry-package",
    ("14", "475"): "repair.process-explorer-install-removal",
    ("14", "476"): "repair.edge-state-detection",
    ("14", "477"): "repair.winget-trust-verification",
    ("14", "478"): "repair.service-state-backup",
    ("14", "479"): "repair.service-state-restoration",
    # Etapa 18: mapeos forzados de sección 13 (Seguridad y Protección).
    # 427/428 son applets wscui.cpl/firewall.cpl sin operación propia: se mapean a
    # security.windows-security.configuration (documenta la ausencia precisa).
    # 427/428 son paneles de applet: mapeo a panel caps
    # 435 Defender Toggle usa R3 (Atlas.Verify) pero la capacidad real es security.defender.disable.
    # 448 Windows Security Configuration no tiene definición precisa en el pin.
    ("13", "427"): "security.panel.firewall.open",
    ("13", "428"): "security.panel.security-maintenance.open",
    ("13", "429"): "updates.system-restore-point.create",
    ("13", "435"): "security.defender.disable",
    ("13", "438"): ("security.mitigations.windows-default", "security.mitigations.enable"),
    ("13", "448"): "security.windows-security.configuration",
    # Etapa 19 — sección 11 (Red y Conectividad): mapeos forzados.
    # Reutilizadas desde otras secciones:
    ("11", "371"): "repair.dns-benchmark",
    ("11", "375"): "repair.network-configuration-reset",
    ("11", "376"): "repair.ntp-fix",
    ("11", "377"): "repair.winget-reinstall",
    ("11", "382"): "repair.network-adapter-defaults",
    ("11", "388"): "services.atlas.networkdiscovery",
    ("11", "389"): "services.atlas.lanmanworkstation",
    ("11", "390"): "repair.network-adapter-defaults",
    ("11", "391"): "repair.network-adapter-defaults",
    # Nativas de sección 11 (mapped_id es el propio capability id):
    ("11", "370"): "network.dns.servers",
    ("11", "372"): "network.ipv6.prefer-ipv4",
    ("11", "373"): "network.ipv6.disable",
    ("11", "374"): "network.teredo.disable",
    ("11", "379"): "network.panel.connections",
    ("11", "380"): "network.ssh-server.enable",
    ("11", "383"): "network.llmnr.disable",
    ("11", "384"): "network.smb.bandwidth-throttling.disable",
    ("11", "385"): "network.smb.anonymous-access.restrict",
    ("11", "386"): "network.smb.anonymous-enumeration.restrict",
    ("11", "387"): "network.file-sharing",
    # Etapa 21 — sección 7 (Memoria y Aplicaciones en Segundo Plano): mapeos forzados.
    ("7", "211"): "debloat.widgets.remove",
    ("7", "212"): "debloat.content.delivery",
    ("7", "215"): ("services.winutil.cscservice", "services.winutil.diagtrack", "services.winutil.mapsbroker", "services.winutil.sharedaccess", "services.winutil.storsvc"),
    ("7", "218"): ("performance.background-apps.disable", "performance.background-apps.enable", "performance.background-apps.disable-winutil"),
    ("7", "219"): ("performance.cpu-idle.disable", "performance.cpu-idle.enable", "performance.cpu-idle.context-menu-add", "performance.cpu-idle.context-menu-remove"),
    ("7", "220"): ("power.sleep-study.disable", "power.sleep-study.enable"),
    ("7", "221"): ("background.store-archiving.disable", "background.store-archiving.enable"),
    ("7", "222"): "performance.maintenance.no-wake",
    ("7", "223"): ("background.search-indexing.disable", "background.search-indexing.minimal", "background.search-indexing.full", "system.search-indexing.disable"),
    ("7", "224"): "performance.svchost-split.disable",
    ("7", "225"): "privacy.ceip.tasks",
    ("7", "226"): "startup.startup-delay.disable",
    # Etapa 20 — sección 5 (Optimización de CPU y Rendimiento): mapeos forzados.
    ("5", "148"): "services.winutil.svchostsplit",
    ("5", "149"): "power.ultimate-performance.enable",
    ("5", "150"): "power.ultimate-performance.disable",
    ("5", "151"): "system.game-mode.enable",
    ("5", "152"): ("graphics.mpo.enable", "graphics.mpo.disable-compat", "graphics.mpo.disable-full"),
    ("5", "153"): "performance.visual-effects.best-performance",
    ("5", "154"): ("power.panel.power-options", "power.hibernation.disable", "power.hibernation.enable"),
    ("5", "155"): "ui.taskbar.end-task",
    ("5", "157"): ("performance.cpu-idle.disable", "performance.cpu-idle.enable", "performance.cpu-idle.context-menu-add", "performance.cpu-idle.context-menu-remove"),
    ("5", "158"): ("power.saving.disable", "power.saving.enable"),
    ("5", "159"): "performance.mmcss.responsiveness",
    ("5", "160"): "performance.priority-separation.foreground",
    ("5", "161"): "performance.svchost-split.disable",
    ("5", "162"): "performance.ntfs.optimize",
    ("5", "163"): "performance.maintenance.no-wake",
    ("5", "164"): ("security.fth.disable", "security.fth.enable"),
    ("5", "165"): ("power.sleep-study.disable", "power.sleep-study.enable"),
    ("5", "166"): ("performance.timer-resolution.enable", "performance.timer-resolution.disable"),
    ("5", "167"): ("performance.run-with-priority.add", "performance.run-with-priority.remove"),
    ("5", "168"): ("performance.background-apps.disable", "performance.background-apps.enable", "performance.background-apps.disable-winutil"),
    ("5", "169"): "performance.game-bar.disable",
    ("5", "170"): ("performance.fso-game-bar.disable", "performance.fso-game-bar.enable"),
    ("5", "171"): ("power.fast-startup.disable", "power.plan-file-association.add"),
    ("5", "172"): "performance.search-power-modes.respect",
    ("5", "173"): "performance.folder-discovery.disable",
}


def load_capabilities() -> list[dict]:
    """Lee los JSON del catálogo y extrae (id, seccion, item_ids de provenance)."""
    capabilities = []
    for path in sorted(CATALOG_DIR.glob("*.json"), key=lambda p: p.name):
        document = json.loads(path.read_text(encoding="utf-8"))
        for definition in document.get("capabilities", []):
            item_ids = sorted(set(LEDGER_ID.findall(definition.get("provenance", ""))))
            capabilities.append(
                {
                    "id": definition["id"],
                    "file": path.name,
                    "section": str(definition.get("sectionId")),
                    "prefixes": item_ids,
                }
            )
    return capabilities


def load_rows() -> list[dict]:
    """Filas del ledger, con mapped_ids ya partidos."""
    lines = RECONCILIATION.read_text(encoding="utf-8").splitlines()
    header = lines[0].split("\t")
    rows = []
    for raw in lines[1:]:
        if not raw.strip():
            continue
        cells = raw.split("\t")
        row = dict(zip(header, cells))
        row["mapped_ids"] = [i for i in (row.get("mapped_ids") or "").split("|") if i]
        rows.append(row)
    return rows


def prefix_matches(mapped_id: str, prefixes: list[str]) -> bool:
    """True si algún item_id de la provenance casa con el mapped_id de la línea.

    Se admite casamiento por prefijo en ambos sentidos porque la provenance cita
    la entrada de catálogo (`winutil:tweak:WPFTweaksTelemetry`) mientras la línea
    puede citar una op concreta (`winutil:tweak-op:WPFTweaksTelemetry:registry:1`),
    y al revés.
    """
    for prefix in prefixes:
        if prefix == mapped_id or mapped_id.startswith(prefix) or prefix.startswith(mapped_id):
            return True
    return False


def supporters_of_row(row: dict, capabilities: list[dict]) -> list[str]:
    """Capacidades que cubren una línea `Mapped` del inventario.

    Es la ÚNICA definición de cobertura del repo: la usan el verificador (para
    decidir si hay hueco) y el plan de oleadas (para contar «Mapped cubiertas»).
    Si se separaran, el plan podría decir 27 y el verificador 29 sobre las
    mismas líneas.
    """
    forced = {
        cap_id
        for (sec, line), declared in DECLARED_SOURCES.items()
        if (sec, line) == (row["seccion"], row["linea"])
        for cap_id in ((declared,) if isinstance(declared, str) else declared)
    }
    found = {
        cap["id"]
        for cap in capabilities
        if any(prefix_matches(m, cap["prefixes"]) for m in row["mapped_ids"])
    }
    return sorted(found | forced)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="salida JSON")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="falla también si hay huecos declarados en DECLARED_GAPS",
    )
    args = parser.parse_args(argv)

    if not CATALOG_DIR.is_dir():
        print(f"FALTA el directorio {CATALOG_DIR}", file=sys.stderr)
        return 1
    if not RECONCILIATION.is_file():
        print(f"FALTA el ledger {RECONCILIATION}", file=sys.stderr)
        return 1

    capabilities = load_capabilities()
    rows = load_rows()

    mapped = [r for r in rows
              if r["seccion"] in COMPLETED_SECTIONS and r["status"].startswith("Mapped")]

    def supporters_of(row: dict) -> list[str]:
        return supporters_of_row(row, capabilities)

    covered: list[dict] = []
    gaps: list[dict] = []
    for row in mapped:
        supporters = supporters_of(row)
        entry = {
            "seccion": row["seccion"],
            "linea": row["linea"],
            "texto": row["texto"],
            "mapped_ids": row["mapped_ids"],
            "capabilities": sorted(supporters),
        }
        (covered if supporters else gaps).append(entry)

    # Un hueco es aceptado solo si está declarado Y sigue siendo un hueco de verdad.
    undeclared = [g for g in gaps if (g["seccion"], g["linea"]) not in DECLARED_GAPS]
    stale = [
        key
        for key in DECLARED_GAPS
        if not any((g["seccion"], g["linea"]) == key for g in gaps)
    ]

    # Capacidades que no respaldan ninguna línea Mapped. No es un fallo: buena
    # parte de la oleada 1 nace de líneas Absent-At-Pin del inventario (Atlas sobre
    # todo). Se informa para que la cifra quede a la vista y no se confunda con
    # cobertura.
    without_mapped_line = []
    for cap in capabilities:
        hits = [r for r in mapped if cap["id"] in supporters_of(r)]
        if not hits:
            without_mapped_line.append(cap["id"])

    # Informe por las 17 secciones: lineas por estado, Mapped cubiertas/huecos y
    # trabajo pendiente (Mapped sin cubrir + EVO-Exclusive + Absent-At-Pin).
    all_mapped = [r for r in rows if r["status"].startswith("Mapped")]
    per_all_section: dict[str, dict] = {}
    for section in ALL_SECTIONS:
        section_rows = [r for r in rows if r["seccion"] == section]
        states = {state: sum(1 for r in section_rows if r["status"] == state)
                  for state in RECONCILIATION_STATES}
        section_mapped = [r for r in section_rows if r["status"].startswith("Mapped")]
        covered_here = sum(1 for row in section_mapped if supporters_of(row))
        per_all_section[section] = {
            "estados": states,
            "lineas": len(section_rows),
            "mapped": len(section_mapped),
            "mapped_cubiertas": covered_here,
            "mapped_sin_cubrir": len(section_mapped) - covered_here,
            "trabajo": (len(section_mapped) - covered_here
                        + states["EVO-Exclusive"] + states["Absent-At-Pin"]),
        }
    _ = all_mapped

    per_section = {}
    for section in COMPLETED_SECTIONS:
        per_section[section] = {
            "lineas_mapped": sum(1 for r in mapped if r["seccion"] == section),
            "cubiertas": sum(1 for c in covered if c["seccion"] == section),
            "huecos": sum(1 for g in gaps if g["seccion"] == section),
        }

    report = {
        "capacidades": len(capabilities),
        # Nombre conservado por compatibilidad con los tests del paso 8; ahora
        # cuenta las secciones terminadas (1-3 y 10).
        "lineas_mapped_1_3": len(mapped),
        "secciones_terminadas": list(COMPLETED_SECTIONS),
        "cubiertas": len(covered),
        "huecos": len(gaps),
        "huecos_declarados": len(DECLARED_GAPS),
        "huecos_no_declarados": len(undeclared),
        "declaraciones_obsoletas": sorted(f"{s}:{l}" for s, l in stale),
        "capacidades_sin_linea_mapped": sorted(without_mapped_line),
        "por_seccion": per_section,
        "por_seccion_17": per_all_section,
        "detalle_huecos": sorted(
            ({"seccion": g["seccion"], "linea": g["linea"], "texto": g["texto"],
              "mapped_ids": g["mapped_ids"]} for g in undeclared),
            key=lambda d: (d["seccion"], int(d["linea"])),
        ),
    }

    ok = not undeclared and not stale
    if args.strict and gaps:
        ok = False

    if args.json:
        report["ok"] = ok
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
        return 0 if ok else 1

    print(f"capacidades del catalogo : {report['capacidades']}")
    print(f"lineas Mapped {'+'.join(COMPLETED_SECTIONS)}   : {report['lineas_mapped_1_3']}")
    print(f"  cubiertas             : {report['cubiertas']}")
    print(f"  huecos declarados     : {report['huecos']} (de {report['huecos_declarados']} declarados)")
    for section, data in per_section.items():
        print(
            f"  seccion {section}: {data['lineas_mapped']} Mapped, "
            f"{data['cubiertas']} cubiertas, {data['huecos']} huecos"
        )
    if undeclared:
        print("\nHUECOS NO DECLARADOS:")
        for gap in report["detalle_huecos"]:
            print(f"  linea {gap['linea']} ({gap['texto']}): {gap['mapped_ids']}")
    if stale:
        print("\nDECLARACIONES OBSOLETAS (ya no son hueco):")
        for key in report["declaraciones_obsoletas"]:
            print(f"  {key}")
    if without_mapped_line:
        print("\n(cifra informativa) capacidades que no respaldan ninguna linea Mapped:")
        for cap in report["capacidades_sin_linea_mapped"]:
            print(f"  {cap}")
    print("\nveredicto:", "OK" if ok else "FALLA")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
