"""H-002a P2 contract and P1 adapter tests. No GPU, network or dependencies."""
import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import p2_contracts as c  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures" / "p2"

docs = c.load_fixtures(FIXTURES)
print("PASS: load 3 fixtures and cross-check references")


def expect_error(code, fn):
    try:
        fn()
    except c.ContractError as exc:
        assert exc.code == code, (exc.code, code, exc)
        return
    raise AssertionError("expected ContractError " + code)


# 1) version, shape and P1 adapter
bad = copy.deepcopy(docs["intent"])
bad["schema_version"] = "p2.intent.v0"
expect_error("INTENT-002", lambda: c.validate_intent(bad))
p1 = {
    "schema": 2,
    "title": "adapted",
    "bible": {"characters": [{"id": "mina", "desc": "woman"}], "places": [], "look": "rainy"},
    "scenes": [
        {"id": 1, "shot": "S1", "anchors": ["char:mina"], "visual": "wide shot", "motion": "dolly forward"}
    ],
}
adapted = c.adapt_p1_script(p1)
assert adapted["intent"]["schema_version"] == c.INTENT_VERSION
assert adapted["storyboard"]["scenes"][0]["selected_variant_id"] is None
assert "shot_id" not in adapted["storyboard"]["scenes"][0]
print("PASS: P1 script schema2 -> p2.intent/storyboard adapter (read only)")

# 2) duplicate scene/variant ids
bad = copy.deepcopy(docs["storyboard"])
bad["scenes"][0]["scene_id"] = 2
bad["scenes"].append(copy.deepcopy(bad["scenes"][0]))
expect_error("STORY-008", lambda: c.validate_storyboard(bad))
bad = copy.deepcopy(docs["storyboard"])
bad["scenes"][0]["variants"][1]["variant_id"] = bad["scenes"][0]["variants"][0]["variant_id"]
expect_error("STORY-015", lambda: c.validate_storyboard(bad))
print("PASS: reject duplicate scene_id/variant_id")

# 3) unsafe relative path
for value in ("../secret.json", "/abs/file.png", "C:\\secret.png", "~\\secret"):
    bad = copy.deepcopy(docs["storyboard"])
    bad["scenes"][0]["variants"][0]["preview_uri"] = value
    expect_error("STORY-017", lambda b=bad: c.validate_storyboard(b))
print("PASS: reject path traversal, absolute path, drive and home escape")

# 4) frame and source provenance via inferred defaults
bad = copy.deepcopy(docs["intent"])
bad["director_translation"]["motion_beats"][0]["time_s"] = -1
expect_error("INTENT-017", lambda: c.validate_intent(bad))
bad = copy.deepcopy(docs["intent"])
bad["inferred_defaults"][0]["reason"] = ""
expect_error("INTENT-011", lambda: c.validate_intent(bad))
print("PASS: reject negative motion beat and unexplained inference")

# 5) variant count contract
for count in (0, 4):
    bad = copy.deepcopy(docs["storyboard"])
    bad["scenes"][0]["variant_count"] = count
    expect_error("STORY-011", lambda b=bad: c.validate_storyboard(b))
for count in (1, 2, 3):
    good = copy.deepcopy(docs["storyboard"])
    good["scenes"][0]["variant_count"] = count
    good["scenes"][0]["variants"] = good["scenes"][0]["variants"][:count]
    good["scenes"][0]["selected_variant_id"] = good["scenes"][0]["variants"][0]["variant_id"]
    c.validate_storyboard(good)
print("PASS: allow variant_count 1/2/3, reject 0/4")

# 6) render gate
assert c.render_allowed(docs["approvals"]) is True
bad = copy.deepcopy(docs["approvals"])
bad["shots"][0]["approval"] = "pending"
expect_error("APPR-018", lambda: c.validate_approvals(bad))
assert c.render_allowed(bad) is False
bad = copy.deepcopy(docs["approvals"])
bad["shots"][0]["variant_id"] = "scene-01-vA"
expect_error("APPR-020", lambda: c.validate_approvals(bad, docs["storyboard"]))
print("PASS: block video render for unapproved shot or unselected variant")

# 7) fixture write/read round trip
with tempfile.TemporaryDirectory() as tmp:
    paths = c.write_fixtures(tmp)
    assert all(p.exists() for p in paths.values())
    loaded = c.load_fixtures(tmp)
    assert loaded["approvals"]["state"] == "approved_for_keyshot"
    assert json.loads(paths["intent"].read_text(encoding="utf-8")) == docs["intent"]
print("PASS: fixture write/read round trip")

# 8) approval version, duplicate shot and cross-document link
bad = copy.deepcopy(docs["approvals"])
bad["schema_version"] = "p2.approvals.v0"
expect_error("APPR-002", lambda: c.validate_approvals(bad))
bad = copy.deepcopy(docs["approvals"])
bad["shots"].append(copy.deepcopy(bad["shots"][0]))
expect_error("APPR-014", lambda: c.validate_approvals(bad))
try:
    c.adapt_p1_script({"schema": 1, "scenes": []})
except c.ContractError as exc:
    assert exc.code == "ADAPT-002"
else:
    raise AssertionError("expected ADAPT-002 for P1 schema 1")
with tempfile.TemporaryDirectory() as tmp:
    c.write_fixtures(tmp)
    intent_path = Path(tmp) / "p2_intent_v1.json"
    changed = json.loads(intent_path.read_text(encoding="utf-8"))
    changed["request_id"] = "req-other"
    intent_path.write_text(json.dumps(changed, ensure_ascii=False), encoding="utf-8")
    expect_error("LINK-001", lambda: c.load_fixtures(tmp))
print("PASS: reject wrong approval version, duplicate shot, P1 schema1, broken intent link")

print("\nALL PASS")
