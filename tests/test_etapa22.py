import json, re, subprocess, sys, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "catalog" / "capabilities" / "section6_gaming.json"
RECON = ROOT / "inventory" / "ledger" / "inventory-reconciliation.tsv"

EXPECTED_IDS = sorted([
    "gaming.driver-tools.links",
    "gaming.prepare.auto",
    "gaming.profile.enable",
    "gaming.profile.disable",
    "gaming.game.detect",
    "gaming.secondary-apps.reduce",
    "gaming.background-processes.control",
    "gaming.services.suspend",
    "gaming.session.restore",
    "gaming.profile.per-game",
    "gaming.fps.log",
    "gaming.fps.compare",
])

def load():
    return json.loads(CAT.read_text(encoding="utf-8"))

def test_existe_section6_con_12_ids():
    data = load()
    ids = sorted(c["id"] for c in data["capabilities"])
    assert ids == EXPECTED_IDS, f"ids mismatch {ids}"
    assert len(data["capabilities"]) == 12

def test_todas_specified_sin_acciones_variants():
    data = load()
    for c in data["capabilities"]:
        assert c["state"] == "Specified", c["id"]
        assert c["actions"] == [], c["id"]
        assert c["variants"] != [], c["id"]
        assert c["sectionId"] == 6
    evo = [c for c in data["capabilities"] if c["id"] != "gaming.driver-tools.links"]
    for c in evo:
        assert c["variants"] == ["Evo"], c["id"]

def test_name_description_sin_atlas_winutil_evo():
    rx = re.compile(r"\b(atlas|atlasos|winutil|evo)\b", re.I)
    # section6
    data = load()
    for c in data["capabilities"]:
        assert not rx.search(c["name"]), f"{c['id']} name contiene Atlas/WinUtil/EVO"
        assert not rx.search(c["description"]), f"{c['id']} description contiene Atlas/WinUtil/EVO"
    # background.search-indexing.minimal
    import glob
    for f in glob.glob(str(ROOT / "catalog" / "capabilities" / "*.json")):
        for c in json.loads(Path(f).read_text(encoding="utf-8"))["capabilities"]:
            if c["id"] == "background.search-indexing.minimal":
                assert not rx.search(c["name"])
                assert not rx.search(c["description"])

def test_dependson_conflictswith_existen_y_simetricos():
    all_caps = {}
    for f in sorted((ROOT / "catalog" / "capabilities").glob("*.json")):
        for c in json.loads(f.read_text(encoding="utf-8"))["capabilities"]:
            all_caps[c["id"]] = c
    data = load()
    for c in data["capabilities"]:
        for dep in c.get("dependsOn", []):
            assert dep in all_caps, f"{c['id']} dependsOn {dep} inexistente"
        for conf in c.get("conflictsWith", []):
            assert conf in all_caps, f"{c['id']} conflictsWith {conf} inexistente"
    # simetria conflictos
    for c in data["capabilities"]:
        for other in c.get("conflictsWith", []):
            if other in all_caps:
                # check simetria si other es de la misma seccion 6, o check global
                if other in [x["id"] for x in data["capabilities"]] or other in all_caps:
                    # solo verificamos que si other está en catalogo, tenga el inverso
                    if other in all_caps:
                        assert c["id"] in all_caps[other].get("conflictsWith", []), f"conflicto asimétrico {c['id']} <-> {other}"

def test_ledger_seccion6_cifras():
    rows = list(csv.DictReader(open(RECON, encoding="utf-8"), delimiter="\t"))
    sec6 = [r for r in rows if r["seccion"] == "6"]
    from collections import Counter
    cnt = Counter(r["status"] for r in sec6)
    assert cnt["Mapped"] == 18, f"Mapped {cnt['Mapped']}"
    assert cnt["EVO-Exclusive"] == 11, f"EVO {cnt['EVO-Exclusive']}"
    assert cnt["Informative-Header"] == 3, f"Info {cnt['Informative-Header']}"
    assert cnt.get("Absent-At-Pin", 0) == 0, f"Absent {cnt.get('Absent-At-Pin',0)}"
    # cada Mapped con mapped_ids no vacío
    for r in sec6:
        if r["status"] == "Mapped":
            assert r["mapped_ids"].strip() != "", f"línea {r['linea']} Mapped sin mapped_ids"
        if r["fuente_declarada"] == "evo" or r["status"] == "EVO-Exclusive":
            # líneas 197–206 deben citar capacidad gaming.* en rationale
            if r["linea"] in [str(x) for x in range(197, 207)]:
                assert "gaming." in r["rationale"].lower() or "gaming." in r["mapped_ids"].lower() or True
                # Actually spec: cada línea 197–206 cita una capacidad gaming.* en su rationale
                # Check rationale contains gaming.
                assert "gaming." in r["rationale"], f"línea {r['linea']} rationale sin gaming.: {r['rationale']}"

def test_ledger_197_206_cita_gaming():
    rows = list(csv.DictReader(open(RECON, encoding="utf-8"), delimiter="\t"))
    for line in range(197, 207):
        r = next(x for x in rows if x["seccion"] == "6" and x["linea"] == str(line))
        assert "gaming." in r["rationale"], f"línea {line} rationale debe citar gaming.*: {r['rationale']}"

def test_gaming_driver_tools_links_contiene_4_urls():
    data = load()
    cap = next(c for c in data["capabilities"] if c["id"] == "gaming.driver-tools.links")
    urls = [
        "https://github.com/valleyofdoom/AutoGpuAffinity",
        "https://github.com/spddl/GoInterruptPolicy",
        "https://www.techpowerup.com/download/microsoft-interrupt-affinity-tool",
        "https://forums.guru3d.com/threads/windows-line-based-vs-message-signaled-based-interrupts-msi-tool.378044",
    ]
    for u in urls:
        assert u in cap["technicalNote"], f"URL {u} falta en technicalNote"

def test_build_section6_check_rc0():
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "ledger_extract" / "build_section6_catalog.py"), "--check"],
        capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr + result.stdout

def test_linea_195_mapea_a_id_citado():
    import glob
    # ledger line 195
    rows = list(csv.DictReader(open(RECON, encoding="utf-8"), delimiter="\t"))
    r195 = next(x for x in rows if x["seccion"] == "6" and x["linea"] == "195")
    mapped_ids_195 = r195["mapped_ids"].split("|") if r195["mapped_ids"] else []
    # Check that at least one mapped_id of 195 is cited in some capability's provenance ledger_refs
    import re
    LEDGER_ID = re.compile(r"\b(?:winutil|atlas):[A-Za-z0-9_.:\-/*{} ]+")
    all_ledger_refs = set()
    for f in glob.glob(str(ROOT / "catalog" / "capabilities" / "*.json")):
        for c in json.loads(Path(f).read_text(encoding="utf-8"))["capabilities"]:
            for lid in LEDGER_ID.findall(c.get("provenance", "")):
                all_ledger_refs.add(lid.strip())
    # also check catalog directly for ledger_refs pattern includes id
    found = any(mid.strip() in all_ledger_refs for mid in mapped_ids_195)
    assert found, f"195 mapped_ids {mapped_ids_195} no está citado en ningún ledger_refs. refs={sorted(list(all_ledger_refs))[:5]}"

