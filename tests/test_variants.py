import json

from harness import taskgen


def test_variants_differ_only_in_rules_and_visible():
    base = {k: v for k, v in json.loads((taskgen.get("d3-RS").dir / "cases.json").read_text()).items()
            if k not in ("visible", "rules", "_doc")}
    for name in ("d3-RD", "d3-NS", "d3-ND"):
        d = json.loads((taskgen.get(name).dir / "cases.json").read_text())
        assert {k: v for k, v in d.items() if k not in ("visible", "rules", "_doc")} == base
        assert ("rules" in d) == name.startswith("d3-R")
        assert sorted({c["batch"] for c in d["visible"]}) == [1, 2, 3, 4, 5]
        assert all(sum(c["batch"] == b for c in d["visible"]) == 4 for b in range(1, 6))


def test_contract_restored_and_logged(tmp_path):
    ws = tmp_path / "step" / "ws"
    ws.mkdir(parents=True)
    n, r = taskgen.get("d3-NS"), taskgen.get("d3-RS")
    (ws / "README.md").write_text("edited")
    (ws / "REQUIREMENTS.md").write_text("agent notes")
    n.write_tests(ws, 2)
    assert (ws / "README.md").read_text() == (n.start / "README.md").read_text()
    assert not (ws / "REQUIREMENTS.md").exists()
    log = (tmp_path / "step" / "restored.txt").read_text()
    assert "README.md" in log and "REQUIREMENTS.md (removed)" in log
    r.write_tests(ws, 2)
    assert (ws / "REQUIREMENTS.md").read_text() == r.requirements(2)
