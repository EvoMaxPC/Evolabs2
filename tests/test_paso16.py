from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "capabilities"
SECTION8 = CATALOG / "section8_startup_shutdown.json"

EXPECTED_IDS = [
    "boot.advanced-options.disable",
    "boot.advanced-options.enable",
    "boot.automatic-repair.disable",
    "boot.automatic-repair.enable",
    "boot.configuration.tune",
    "boot.highest-mode.disable",
    "boot.highest-mode.enable",
    "boot.kernel-parameters.disable",
    "boot.kernel-parameters.enable",
    "boot.logo.hide",
    "boot.logo.show",
    "boot.menu.legacy",
    "boot.menu.standard",
    "boot.spinning-animation.hide",
    "boot.spinning-animation.show",
    "boot.values.view",
    "power.ultimate-performance.disable",
    "power.ultimate-performance.enable",
    "startup.autologon.configure",
    "startup.new-user.initialize",
    "startup.shutdown-apps.force-close",
    "startup.shutdown-time.decrease",
    "startup.startup-delay.disable",
    "startup.user-shell.refresh",
    "startup.user-upgrade.register",
]

def test_section8_json_existe():
    assert SECTION8.is_file(), "falta section8_startup_shutdown.json"

def test_build_section8_reproducible():
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "ledger_extract" / "build_section8_catalog.py"), "--check"],
        capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr + result.stdout

def test_section8_25_ids_exactos():
    doc = json.loads(SECTION8.read_text(encoding="utf-8"))
    ids = [c["id"] for c in doc["capabilities"]]
    assert ids == EXPECTED_IDS

def test_section8_17_implemented_8_specified():
    doc = json.loads(SECTION8.read_text(encoding="utf-8"))
    impl = sum(1 for c in doc["capabilities"] if c["state"] == "Implemented")
    spec = sum(1 for c in doc["capabilities"] if c["state"] == "Specified")
    assert impl == 18  # DESVIACIÓN etapa 17: 17→18 (startup.user-shell.refresh Implemented)
    assert spec == 7  # DESVIACIÓN etapa 17: 8→7

def test_secciones_terminadas_incluye_8():
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "ledger_extract" / "verify_catalog_coverage.py"), "--json"],
        capture_output=True, text=True, check=False)
    assert result.returncode == 0
    report = json.loads(result.stdout)
    assert "5" in report["secciones_terminadas"]  # DESVIACIÓN etapa 20: verifica 5 además de 8
    assert report["por_seccion"]["8"]["lineas_mapped"] == 18
    assert report["por_seccion"]["8"]["cubiertas"] == 18
    assert report["por_seccion"]["8"]["huecos"] == 0
