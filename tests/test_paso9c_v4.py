#!/usr/bin/env python3
"""Tests de la etapa 9C v4: correcciones de clasificaciones en la seccion 14.

Todo se mide sobre los artefactos reales del repositorio (catalog JSON +
herramientas de tools/ledger_extract/).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.ledger_extract.evo_exclusive_capabilities import (
    EVO_EXCLUSIVE_CAPABILITY_IDS,
)
from tools.ledger_extract.generate_coverage_matrix import load
from tools.ledger_extract import validate_reconciliation as reconciliation_validator
from tools.ledger_extract import report_rules_state

ROOT = Path(__file__).resolve().parents[1]
CATALOG14 = ROOT / "catalog" / "capabilities" / "section14_repair_diagnostic.json"
CATALOG12 = ROOT / "catalog" / "capabilities" / "section12_windows_update.json"


def _caps(path: Path) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {c["id"]: c for c in data["capabilities"]}


def test_ntp_fix_esta_en_catalogo_seccion14_con_clasificacion_correcta() -> None:
    caps = _caps(CATALOG14)
    assert "repair.ntp-fix" in caps, "repair.ntp-fix debe existir en seccion 14"
    c = caps["repair.ntp-fix"]
    assert c["reversibility"] == "Reversible", c["id"]
    assert c["restore"] == "RestorePoint", c["id"]
    assert c["risk"] == "High", c["id"]
    assert c["confirmation"] == "SummaryAndRestorePoint", c["id"]


def test_reversibilidad_de_red_acl_y_ntp_respeta_estado_capturable() -> None:
    caps = _caps(CATALOG14)
    for capability_id in (
        "repair.network-adapter-defaults",
        "repair.windows-installer-errors",
        "repair.ntp-fix",
    ):
        capability = caps[capability_id]
        assert capability["reversibility"] == "Reversible", capability_id
        assert capability["restore"] == "RestorePoint", capability_id
        assert capability["risk"] == "High", capability_id
        assert capability["confirmation"] == "SummaryAndRestorePoint", capability_id


def test_windows_update_reset_esta_en_catalogo_seccion12() -> None:
    caps = _caps(CATALOG12)
    assert "updates.windows-update.reset" in caps, (
        "updates.windows-update.reset debe existir en seccion 12"
    )


def test_windows_update_reset_no_esta_en_catalogo_seccion14() -> None:
    caps = _caps(CATALOG14)
    assert "repair.windows-update-reset" not in caps, (
        "repair.windows-update-reset fue eliminado de seccion 14"
    )
    assert "updates.windows-update.reset" not in caps, (
        "updates.windows-update.reset pertenece a seccion 12, no a seccion 14"
    )


def test_descriptions_seccion14_no_exponen_jerga_interna() -> None:
    for capability in _caps(CATALOG14).values():
        description = capability["description"].lower()
        for jargon in ("motor", "pin", "adr-", "2d", "no se expresa", "ledger"):
            assert jargon not in description, (capability["id"], jargon)


def test_diagnosticos_de_solo_lectura_son_nothing_to_restore() -> None:
    caps = _caps(CATALOG14)
    for capability_id in (
        "repair.disk-check", "repair.dns-benchmark", "repair.environment-report",
        "repair.installed-appx-detection", "repair.package-log-summary",
        "repair.recent-logs", "repair.system-health-check",
        "repair.tweak-state-detection", "repair.winget-trust-verification",
    ):
        assert caps[capability_id]["reversibility"] == "NothingToRestore"


def test_no_telemetry_es_reversible_por_estados_add_remove_del_pin() -> None:
    cap = _caps(CATALOG14)["privacy.telemetry.no-telemetry-package"]
    assert cap["reversibility"] == "Reversible"
    assert cap["restore"] == "RestorePoint"
    assert set(cap["variants"]) == {"Evo", "Atlas"}
    assert "Add o Remove" in cap["technicalNote"]
    assert "NoStateRecord" in cap["technicalNote"]
    assert "estado opuesto Add/Remove" in cap["technicalNote"]


def test_explorer_restart_y_microsoft_store_reset_son_nothing_to_restore() -> None:
    caps = _caps(CATALOG14)
    for cid in ("repair.explorer-restart", "repair.microsoft-store-reset"):
        assert cid in caps, cid
        c = caps[cid]
        assert c["reversibility"] == "NothingToRestore", cid
        assert c["risk"] == "Low", cid
        assert c["confirmation"] == "SimpleClick", cid


def test_capacidades_evo_exclusivas_no_tienen_id_de_origen() -> None:
    data = load()
    source_tables = (
        "winutil-items",
        "winutil-apps",
        "atlas-toggles",
        "atlas-manifest",
        "atlas-reg-entries",
        "atlas-effects",
        "winutil-tweak-ops",
    )
    source_ids = {
        row["item_id"]
        for table in source_tables
        for row in data[table]
        if row.get("item_id")
    }
    assert EVO_EXCLUSIVE_CAPABILITY_IDS.isdisjoint(source_ids)


def test_capacidades_evo_exclusivas_existen_en_catalogo_y_se_usan_en_reconciliacion() -> None:
    catalog_ids = set()
    for path in sorted((ROOT / "catalog" / "capabilities").glob("*.json")):
        catalog_ids.update(_caps(path))
    rows = [line.split("\t") for line in (ROOT / "inventory/ledger/inventory-reconciliation.tsv")
            .read_text(encoding="utf-8").splitlines()[1:]]
    mapped_ids = {mapped_id for row in rows if row[4] == "Mapped"
                  for mapped_id in (row[5] or "").split("|") if mapped_id}
    assert EVO_EXCLUSIVE_CAPABILITY_IDS <= catalog_ids
    assert EVO_EXCLUSIVE_CAPABILITY_IDS <= mapped_ids
    assert "repair.ntp-fix" in EVO_EXCLUSIVE_CAPABILITY_IDS
    assert "privacy.telemetry.diagtrack" not in EVO_EXCLUSIVE_CAPABILITY_IDS
    assert "updates.windows-update.mode" not in EVO_EXCLUSIVE_CAPABILITY_IDS
    assert "repair.system-corruption-scan" not in EVO_EXCLUSIVE_CAPABILITY_IDS
    assert "repair.windows-components" not in EVO_EXCLUSIVE_CAPABILITY_IDS
    assert "repair.windows-update-reset" not in EVO_EXCLUSIVE_CAPABILITY_IDS
    assert "updates.windows-update.reset" not in EVO_EXCLUSIVE_CAPABILITY_IDS


def test_r3_valores_persisten_sin_regresion_respecto_a_v8() -> None:
    capabilities = {}
    for path in sorted((ROOT / "catalog" / "capabilities").glob("*.json")):
        capabilities.update(_caps(path))
    expected_v8 = {
        "services.atlas.lanmanworkstation": ("Medium", "Neutral", "Admin", "Summary",
                                               "RestorePoint", "Reversible"),
        "updates.windows-update.mode": ("Medium", "Reduces", "Admin", "SummaryAndRestorePoint",
                                          "RestorePoint", "Reversible"),
        "updates.windows-update.reset": ("Medium", "Reduces", "Admin", "SummaryAndRestorePoint",
                                           "RestorePoint", "Reversible"),
    }
    for capability_id, values in expected_v8.items():
        cap = capabilities[capability_id]
        actual = tuple(cap[key] for key in
                       ("risk", "securityImpact", "privilege", "confirmation",
                        "restore", "reversibility"))
        assert actual == values
        rule = report_rules_state.evaluate(cap)
        assert rule["R3_aplica"] == "si"
        assert rule["R3_ok"] == "si"


def test_r3_compara_minimos_por_orden_sin_ampliar_el_ambito() -> None:
    capability = {
        "privilege": "Admin",
        "risk": "Medium",
        "confirmation": "Summary",
        "actions": [{"type": "service"}],
    }
    assert report_rules_state.r3_ok(capability) == "si"
    capability["risk"] = "Safe"
    assert report_rules_state.r3_ok(capability) == "no"
    capability["risk"] = "Medium"
    capability["confirmation"] = "None"
    assert report_rules_state.r3_ok(capability) == "no"
    capability["confirmation"] = "Summary"
    capability["actions"] = [{"type": "registry"}]
    assert report_rules_state.r3_ok(capability) == "-"


def test_linea_136_windows_update_services_sigue_mapeada_a_mode() -> None:
    rows = [line.split("\t") for line in
            (ROOT / "inventory/ledger/inventory-reconciliation.tsv").read_text(
                encoding="utf-8").splitlines()[1:]]
    row = next(row for row in rows if row[0] == "4" and row[1] == "136")
    assert row[3] == "Windows Update Services."
    assert row[4] == "Mapped"
    assert row[5] == "updates.windows-update.mode"

def test_lineas_401_y_403_update_troubleshooting_siguen_ausentes_en_el_pin() -> None:
    rows = [line.split("\t") for line in
            (ROOT / "inventory/ledger/inventory-reconciliation.tsv").read_text(
                encoding="utf-8").splitlines()[1:]]
    for line_number in ("401", "403"):
        row = next(row for row in rows if row[0] == "12" and row[1] == line_number)
        assert row[4] == "Absent-At-Pin", row
        assert row[5] == "", row
        assert "sin candidato en los ledgers y no es requisito EVO" in row[7], row


def test_no_auto_reboot_solo_declara_los_dos_efectos_de_registro_medidos() -> None:
    caps = _caps(CATALOG12)
    c = caps["updates.no-auto-reboot"]
    actions = c["actions"]
    assert {(a["valueName"], a["operation"], a["value"]) for a in actions} == {
        ("AUPowerManagement", "Set", "0"),
        ("NoAutoRebootWithLoggedOnUsers", "Set", "1"),
    }
    assert "AUOptions=4" in c["technicalNote"]
    assert "atlas:manifest:qol/windows-update/disable-auto-reboot" in c["provenance"]


def test_update_orchestrator_se_registra_aparte_de_no_auto_reboot() -> None:
    caps = _caps(CATALOG12)
    c = caps["updates.windows-update.mode-tasks-and-files"]
    assert c["state"] == "Specified"
    assert c["actions"] == []
    for task in ("Schedule Scan", "USO_UxBroker", "Reboot"):
        assert task in c["technicalNote"]
    assert "Disable-ScheduledTask" in c["technicalNote"]
    assert "Enable-ScheduledTask" in c["technicalNote"]
    assert len(caps["updates.no-auto-reboot"]["actions"]) == 2


def test_effects_composite_seccion14_separados_por_efecto_real() -> None:
    caps = _caps(CATALOG14)
    expected = {
        "452": ("repair.disk-check", "repair.sfc-scan", "repair.dism-restore-health"),
        "468": ("repair.network-adapter-defaults",),
        "472": ("repair.dism-restore-health", "repair.sfc-scan"),
        "474": ("privacy.telemetry.no-telemetry-package",),
        "475": ("repair.process-explorer-install-removal",
                "atlas:effect:package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1::<top>#0"),
    }
    rows = [line.split("\t") for line in (ROOT / "inventory/ledger/inventory-reconciliation.tsv")
            .read_text(encoding="utf-8").splitlines()[1:]]
    for line_number, capability_id in expected.items():
        row = next(row for row in rows if row[0] == "14" and row[1] == line_number)
        assert row[4] == "Mapped"
        assert row[5].split("|") == list(capability_id)
        for cid in capability_id:
            if cid in caps:
                if cid in {"repair.disk-check", "repair.sfc-scan", "repair.dism-restore-health"}:
                    assert caps[cid]["state"] == "Implemented"
                    assert len(caps[cid]["actions"]) == 1
                else:
                    assert caps[cid]["state"] == "Specified"
                    assert caps[cid]["actions"] == []
            else:
                assert cid == (
                    "atlas:effect:package/Executables/AtlasModules/Scripts/"
                    "Operations/ProcessExplorer-Package.ps1::<top>#0"
                )
    assert "chkdsk /scan /perf" in caps[expected["452"][0]]["technicalNote"]
    assert "sfc /scannow" in caps["repair.sfc-scan"]["technicalNote"]
    assert "DISM /Online" in caps["repair.dism-restore-health"]["technicalNote"]
    assert "repair.system-corruption-scan" not in caps
    assert "repair.windows-components" not in caps
    assert "No detiene DiagTrack" in caps[expected["474"][0]]["technicalNote"]
    assert "Atlas" not in caps[expected["468"][0]]["name"]
    assert "WinUtil" not in caps[expected["468"][0]]["name"]
    assert "Atlas" not in caps[expected["468"][0]]["description"]
    assert "WinUtil" not in caps[expected["468"][0]]["description"]


def test_ntp_fix_no_se_confunde_con_configuracion_ntp_por_registro() -> None:
    caps = _caps(CATALOG14)
    ntp_fix = caps["repair.ntp-fix"]
    assert ntp_fix["state"] == "Implemented"
    assert len(ntp_fix["actions"]) == 5
    assert "manualpeerlist" in ntp_fix["technicalNote"]
    assert "w32tm.exe" in ntp_fix["technicalNote"] or "w32tm" in ntp_fix["technicalNote"]
    section9 = _caps(ROOT / "catalog/capabilities/section9_system_registry.json")
    ntp_servers = section9["system.time.ntp-servers"]
    assert ntp_servers["id"] != ntp_fix["id"]
    assert any(action.get("valueName") == "NtpServer" for action in ntp_servers["actions"])


def test_validador_rechaza_mapped_id_ausente_de_fuentes_lista_y_catalogo() -> None:
    rows = reconciliation_validator.read_tsv(
        ROOT / "inventory/ledger/inventory-reconciliation.tsv"
    )
    mapped = next(row for row in rows if row["status"] == "Mapped")
    mapped["mapped_ids"] += "|evo.not-in-source-list-or-catalog"
    errors = reconciliation_validator.check(rows, reconciliation_validator.source_ids())
    assert any("id inexistente evo.not-in-source-list-or-catalog" in error for error in errors)


def test_validador_rechaza_evo_exclusiva_que_no_existe_en_catalogo(monkeypatch) -> None:
    rows = reconciliation_validator.read_tsv(
        ROOT / "inventory/ledger/inventory-reconciliation.tsv"
    )
    missing_id = "repair.test-only-missing-catalog-entry"
    monkeypatch.setattr(
        reconciliation_validator,
        "EVO_EXCLUSIVE_CAPABILITY_IDS",
        EVO_EXCLUSIVE_CAPABILITY_IDS | {missing_id},
    )
    errors = reconciliation_validator.check(rows, reconciliation_validator.source_ids())
    assert any("EVO-exclusivas sin capacidad en catalogo" in error and missing_id in error
               for error in errors)


def test_validador_rechaza_evo_exclusiva_sin_fila_mapped(monkeypatch) -> None:
    rows = reconciliation_validator.read_tsv(
        ROOT / "inventory/ledger/inventory-reconciliation.tsv"
    )
    unused_id = "repair.test-only-unmapped-capability"
    monkeypatch.setattr(
        reconciliation_validator,
        "EVO_EXCLUSIVE_CAPABILITY_IDS",
        EVO_EXCLUSIVE_CAPABILITY_IDS | {unused_id},
    )
    catalog_ids = reconciliation_validator.catalog_ids
    monkeypatch.setattr(
        reconciliation_validator,
        "catalog_ids",
        lambda: catalog_ids() | {unused_id},
    )
    errors = reconciliation_validator.check(rows, reconciliation_validator.source_ids())
    assert any("EVO-exclusivas sin uso en reconciliacion" in error and unused_id in error
               for error in errors)
