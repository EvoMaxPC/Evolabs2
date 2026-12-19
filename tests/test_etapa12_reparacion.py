def test_el_check_de_rangos_falla_si_el_fichero_difiere(tmp_path, monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location("m", "tools/ledger_extract/build_build_ranges_report.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    p = tmp_path / "rangos.md"
    p.write_text("contenido distinto", encoding="utf-8")
    monkeypatch.setattr(mod, "OUT", p)
    assert mod.main(["--check"]) == 1

def test_las_notas_de_la_etapa_12_conservan_la_evidencia_del_pin():
    import json, pathlib
    caps = {}
    for f in pathlib.Path("catalog/capabilities").glob("*.json"):
        data = json.loads(f.read_text(encoding="utf-8"))
        for c in data["capabilities"]:
            caps[c["id"]] = c
    n = caps["privacy.telemetry.no-telemetry-package"]["technicalNote"]
    assert "Add o Remove" in n
    assert "NoStateRecord" in n
    assert "estado opuesto Add/Remove" in n
    m = caps["repair.network-configuration-reset"]["technicalNote"]
    assert "NO VERIFICADO en este entorno porque no hay Windows" in m
    assert "no ofrece una operación propia para reponer" in m
    for c in caps.values():
        assert "ADR-0005, pendiente" not in (c.get("technicalNote") or "")
