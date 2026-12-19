import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "catalog" / "capabilities" / "section7_memory_background.json"

def load():
    return json.loads(CAT.read_text(encoding="utf-8"))

def test_existen_9_evo():
    data = load()
    evo = [c for c in data["capabilities"] if c["variants"] == ["Evo"]]
    assert len(evo) == 9, f"esperado 9 EVO, hay {len(evo)}: {[c['id'] for c in evo]}"

def test_lineas_229_237_citadas():
    data = load()
    caps = data["capabilities"]
    for n in range(229, 238):
        txt = f"Línea {n} inventario sección 7"
        hits = [c for c in caps if txt in c.get("provenance","")]
        assert len(hits) == 1, f"Línea {n} debe aparecer exactamente una vez en provenance, hits={len(hits)}"
        # también en technicalNote?
        # provenance debe contener el texto literal

def test_todas_specified_actions_vacias():
    data = load()
    evo = [c for c in data["capabilities"] if c["variants"] == ["Evo"]]
    for c in evo:
        assert c["state"] == "Specified", c["id"]
        assert c["actions"] == [], c["id"]
        assert c["sectionId"] == 7

def test_dependson_existen_y_236():
    data = load()
    ids = {c["id"] for c in data["capabilities"]}
    for c in data["capabilities"]:
        for dep in c.get("dependsOn", []):
            assert dep in ids, f"{c['id']} depende de {dep} inexistente"
    cap236 = next(c for c in data["capabilities"] if c["id"] == "memory.ram.gaming-prepare")
    assert sorted(cap236["dependsOn"]) == ["memory.background-apps.manage", "memory.ram.release"]

def test_tabla_ids():
    # sanity check ids exactos
    data = load()
    evo_ids = sorted(c["id"] for c in data["capabilities"] if c["variants"] == ["Evo"])
    expected = sorted([
        "memory.ram.scan","memory.ram.ranking","memory.processes.detect-unneeded",
        "memory.processes.detect-resident","memory.startup-apps.manage",
        "memory.background-apps.manage","memory.ram.release",
        "memory.ram.gaming-prepare","memory.session.restore"
    ])
    assert evo_ids == expected

def test_section7_no_absent_excepto_declarado():
    import csv
    recon = ROOT / "inventory" / "ledger" / "inventory-reconciliation.tsv"
    rows = list(csv.DictReader(open(recon, encoding="utf-8"), delimiter="\t"))
    sec7 = [r for r in rows if r["seccion"] == "7"]
    # Solo 227 debe quedar Absent-At-Pin con justificación TOTAL=17
    absent = [r for r in sec7 if r["status"] == "Absent-At-Pin"]
    assert len(absent) == 1, f"esperado 1 Absent-At-Pin en sec7, hay {len(absent)}: {[r['linea'] for r in absent]}"
    assert absent[0]["linea"] == "227"
    assert "TOTAL = 17" in absent[0]["rationale"] or "TOTAL = 17" in absent[0].get("confidence","") or "17" in absent[0]["rationale"]

def test_section7_mapped_cubiertas():
    import json, sys
    sys.path.insert(0, str(ROOT / "tools" / "ledger_extract"))
    import verify_catalog_coverage as vcc
    caps = vcc.load_capabilities()
    rows = vcc.load_rows()
    sec7_mapped = [r for r in rows if r["seccion"] == "7" and r["status"].startswith("Mapped")]
    for r in sec7_mapped:
        supporters = vcc.supporters_of_row(r, caps)
        assert supporters, f"línea 7:{r['linea']} Mapped sin cobertura: {r['mapped_ids']}"
