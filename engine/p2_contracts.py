"""P2 GPU-free contract validators and P1 script adapter (H-002a).

This module is an implementation of the draft schemas in docs/P2_CONTRACTS.md,
docs/specs/VIBE_DIRECTOR_A0_A1.md and docs/specs/STORYBOARD_VARIANTS_A1_A6.md.
It uses only the Python standard library. No model, GPU, ComfyUI or network call
is made here.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

INTENT_VERSION = "p2.intent.v1"
STORYBOARD_VERSION = "p2.storyboard.v1"
APPROVALS_VERSION = "p2.approvals.v1"

DEFAULT_VARIANT_COUNT = 1
MIN_VARIANT_COUNT = 1
MAX_VARIANT_COUNT = 3

INTENT_AXES = (
    "explicit_facts",
    "hard_constraints",
    "soft_preferences",
    "open_questions",
)
DIRECTOR_KEYS = (
    "mood",
    "framing",
    "camera_motion",
    "lens_intent",
    "lighting",
    "pace",
)
VARIANT_KEYS = (
    "angle",
    "framing",
    "camera_motion",
    "blocking",
    "emotional_focus",
    "lens_intent",
    "rationale",
)
STORYBOARD_APPROVALS = ("pending", "selected", "approved", "revision_requested", "blocked")
APPROVAL_STATES = (
    "draft",
    "variants_ready",
    "selected",
    "approved_for_keyshot",
    "keyshot_approved",
    "production_approved",
    "final_approved",
    "revision_requested",
    "blocked",
)
SAFE_RELATIVE_PATH = re.compile(r"^[A-Za-z0-9._/\-]+$")


class ContractError(ValueError):
    """Raised when a P2 JSON document violates its draft contract."""

    def __init__(self, code: str, message: str, where: str = ""):
        self.code = code
        self.where = where
        full = f"{code}: {message}"
        if where:
            full = f"{full} ({where})"
        super().__init__(full)


def _require(condition: bool, code: str, message: str, where: str = "") -> None:
    if not condition:
        raise ContractError(code, message, where)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _string_list(value: Any) -> bool:
    return isinstance(value, list) and all(_is_nonempty_str(x) for x in value)


def _safe_relpath(value: Any, allow_none: bool = False) -> bool:
    if value is None:
        return allow_none
    if not isinstance(value, str) or not value or value.startswith("/"):
        return False
    if "\\" in value or ":" in value or value.startswith("~"):
        return False
    parts = value.split("/")
    if ".." in parts or any(not p or p in (".", "") for p in parts):
        return False
    return bool(SAFE_RELATIVE_PATH.fullmatch(value))


def _check_defaults(defaults: Any, where: str) -> None:
    _require(isinstance(defaults, list), "INTENT-006", "inferred_defaults must be an array", where)
    for i, item in enumerate(defaults):
        p = f"{where}[{i}]"
        _require(isinstance(item, dict), "INTENT-007", "inferred_default must be an object", p)
        _require(_is_nonempty_str(item.get("field")), "INTENT-008", "field is required", p)
        _require("value" in item, "INTENT-009", "value is required", p)
        _require(item.get("value") is not None, "INTENT-010", "value cannot be null", p)
        _require(_is_nonempty_str(item.get("reason")), "INTENT-011", "reason is required", p)
        _require(
            item.get("confidence") in ("low", "medium", "high"),
            "INTENT-012",
            "confidence must be low, medium or high",
            p,
        )


def validate_intent(data: Any) -> dict:
    """Validate one p2.intent.v1 document and return it unchanged."""
    _require(isinstance(data, dict), "INTENT-001", "intent must be an object")
    _require(
        data.get("schema_version") == INTENT_VERSION,
        "INTENT-002",
        f"schema_version must be {INTENT_VERSION}",
    )
    _require(_is_nonempty_str(data.get("request_id")), "INTENT-003", "request_id is required")
    _require(_is_nonempty_str(data.get("original_input")), "INTENT-004", "original_input is required")
    for axis in INTENT_AXES:
        _require(
            _string_list(data.get(axis)),
            "INTENT-005",
            f"{axis} must be an array of non-empty strings",
            axis,
        )
    _check_defaults(data.get("inferred_defaults"), "inferred_defaults")
    translation = data.get("director_translation")
    _require(isinstance(translation, dict), "INTENT-013", "director_translation is required")
    for key in DIRECTOR_KEYS:
        _require(
            _is_nonempty_str(translation.get(key)),
            "INTENT-014",
            f"director_translation.{key} is required",
            key,
        )
    beats = translation.get("motion_beats")
    _require(isinstance(beats, list), "INTENT-015", "director_translation.motion_beats must be an array")
    if isinstance(beats, list):
        for i, beat in enumerate(beats):
            p = f"motion_beats[{i}]"
            _require(isinstance(beat, dict), "INTENT-015", "motion beat must be an object", p)
            _require(_is_int(beat.get("time_s")), "INTENT-016", "time_s must be an integer", p)
            _require(beat.get("time_s", -1) >= 0, "INTENT-017", "time_s cannot be negative", p)
            _require(_is_nonempty_str(beat.get("action")), "INTENT-018", "action is required", p)
    return data


def validate_storyboard(data: Any) -> dict:
    """Validate one p2.storyboard.v1 document and return it unchanged."""
    _require(isinstance(data, dict), "STORY-001", "storyboard must be an object")
    _require(
        data.get("schema_version") == STORYBOARD_VERSION,
        "STORY-002",
        f"schema_version must be {STORYBOARD_VERSION}",
    )
    _require(_is_nonempty_str(data.get("project_id")), "STORY-003", "project_id is required")
    default_count = data.get("variant_count_default", DEFAULT_VARIANT_COUNT)
    _require(
        _is_int(default_count) and MIN_VARIANT_COUNT <= default_count <= MAX_VARIANT_COUNT,
        "STORY-004",
        "variant_count_default must be 1, 2 or 3",
    )
    scenes = data.get("scenes")
    _require(isinstance(scenes, list) and bool(scenes), "STORY-005", "scenes must be a non-empty array")
    scene_ids: set[int] = set()
    variant_ids: set[str] = set()
    for si, scene in enumerate(scenes):
        sp = f"scenes[{si}]"
        _require(isinstance(scene, dict), "STORY-006", "scene must be an object", sp)
        sid = scene.get("scene_id")
        _require(_is_int(sid), "STORY-007", "scene_id must be an integer", sp)
        _require(sid not in scene_ids, "STORY-008", "duplicate scene_id", sp)
        scene_ids.add(sid)
        _require(_is_nonempty_str(scene.get("intent_id")), "STORY-009", "intent_id is required", sp)
        _require(
            _string_list(scene.get("locked_facts")),
            "STORY-010",
            "locked_facts must be an array of strings",
            sp,
        )
        count = scene.get("variant_count", default_count)
        _require(
            _is_int(count) and MIN_VARIANT_COUNT <= count <= MAX_VARIANT_COUNT,
            "STORY-011",
            "variant_count must be 1, 2 or 3",
            sp,
        )
        variants = scene.get("variants")
        _require(
            isinstance(variants, list) and len(variants) == count,
            "STORY-012",
            "variants length must equal variant_count",
            sp,
        )
        for vi, variant in enumerate(variants):
            vp = f"{sp}.variants[{vi}]"
            _require(isinstance(variant, dict), "STORY-013", "variant must be an object", vp)
            vid = variant.get("variant_id")
            _require(_is_nonempty_str(vid), "STORY-014", "variant_id is required", vp)
            _require(vid not in variant_ids, "STORY-015", "duplicate variant_id", vp)
            variant_ids.add(vid)
            for key in VARIANT_KEYS:
                _require(
                    _is_nonempty_str(variant.get(key)),
                    "STORY-016",
                    f"variant.{key} is required",
                    vp,
                )
            _require(
                _safe_relpath(variant.get("preview_uri"), allow_none=True),
                "STORY-017",
                "preview_uri must be a safe run-relative path or null",
                vp,
            )
            _require(
                variant.get("status") in ("draft", "ready"),
                "STORY-018",
                "variant.status must be draft or ready",
                vp,
            )
        selected = scene.get("selected_variant_id")
        ids = {v["variant_id"] for v in variants}
        _require(
            selected is None or (isinstance(selected, str) and selected in ids),
            "STORY-019",
            "selected_variant_id must be null or one of this scene's variants",
            sp,
        )
        _require(
            scene.get("approval") in STORYBOARD_APPROVALS,
            "STORY-020",
            "unsupported storyboard approval state",
            sp,
        )
        _require(
            not (selected is not None and scene.get("approval") == "pending"),
            "STORY-021",
            "selected variant requires approval beyond pending",
            sp,
        )
        _require(
            "shot_id" not in scene or _is_nonempty_str(scene.get("shot_id")),
            "STORY-022",
            "shot_id must be a non-empty string when present",
            sp,
        )
    return data


def validate_approvals(data: Any, storyboard: dict | None = None) -> dict:
    """Validate p2.approvals.v1. Video render is blocked unless a shot is approved."""
    _require(isinstance(data, dict), "APPR-001", "approvals must be an object")
    _require(
        data.get("schema_version") == APPROVALS_VERSION,
        "APPR-002",
        f"schema_version must be {APPROVALS_VERSION}",
    )
    _require(_is_nonempty_str(data.get("project_id")), "APPR-003", "project_id is required")
    state = data.get("state") or data.get("status")
    _require(state in APPROVAL_STATES, "APPR-004", "unsupported approval state")
    events = data.get("events")
    _require(isinstance(events, list), "APPR-005", "events must be an array")
    for i, event in enumerate(events):
        p = f"events[{i}]"
        _require(isinstance(event, dict), "APPR-006", "event must be an object", p)
        _require(_is_nonempty_str(event.get("event_id")), "APPR-007", "event_id is required", p)
        _require(_is_nonempty_str(event.get("type")), "APPR-008", "event type is required", p)
        _require(_is_nonempty_str(event.get("actor")), "APPR-009", "actor is required", p)
        _require(_is_nonempty_str(event.get("at")), "APPR-010", "at is required", p)
    shots = data.get("shots")
    _require(isinstance(shots, list), "APPR-011", "shots must be an array")
    shot_ids: set[str] = set()
    for i, shot in enumerate(shots):
        sp = f"shots[{i}]"
        _require(isinstance(shot, dict), "APPR-012", "shot must be an object", sp)
        sid = shot.get("shot_id")
        _require(_is_nonempty_str(sid), "APPR-013", "shot_id is required", sp)
        _require(sid not in shot_ids, "APPR-014", "duplicate shot_id", sp)
        shot_ids.add(sid)
        _require(_is_int(shot.get("scene_id")), "APPR-015", "scene_id must be an integer", sp)
        _require(_is_nonempty_str(shot.get("variant_id")), "APPR-016", "variant_id is required", sp)
        _require(
            _is_nonempty_str(shot.get("source_version_id")),
            "APPR-017",
            "source_version_id is required",
            sp,
        )
        _require(
            shot.get("approval") in ("approved_for_keyshot", "keyshot_approved", "production_approved"),
            "APPR-018",
            "shot is not approved for production",
            sp,
        )
    if storyboard is not None:
        validate_storyboard(storyboard)
        scenes = {s["scene_id"]: s for s in storyboard["scenes"]}
        for shot in shots:
            scene = scenes.get(shot["scene_id"])
            _require(scene is not None, "APPR-019", "shot scene is missing from storyboard")
            _require(
                shot["variant_id"] == scene.get("selected_variant_id"),
                "APPR-020",
                "shot variant is not the selected storyboard variant",
            )
            _require(
                scene.get("approval") in ("selected", "approved"),
                "APPR-021",
                "storyboard scene is not selected or approved",
            )
            _require(_is_nonempty_str(shot.get("shot_id")), "APPR-022", "shot_id is required")
    return data


def render_allowed(approvals: dict) -> bool:
    """True only when every approval shot has an approved production state."""
    try:
        validate_approvals(approvals)
    except ContractError:
        return False
    shots = approvals.get("shots") or []
    return bool(shots) and all(
        shot.get("approval")
        in ("approved_for_keyshot", "keyshot_approved", "production_approved")
        for shot in shots
    )


def _variant_for_scene(scene: dict, index: int) -> dict:
    visual = str(scene.get("visual") or "")
    motion = str(scene.get("motion") or "")
    text = f"{visual} {motion}".lower()
    close = "close" in text or "close-up" in text
    wide = "wide" in text or "dolly" in text
    behind = "behind" in text or "follow" in text
    if close:
        framing, angle, camera = "close-up", "front", "static"
    elif behind:
        framing, angle, camera = "medium", "rear", "tracking"
    elif wide:
        framing, angle, camera = "wide", "side", "dolly"
    else:
        framing, angle, camera = "medium", "front", "static"
    return {
        "variant_id": f"scene-{int(scene['id']):02d}-v{chr(65 + index)}",
        "framing": framing,
        "angle": angle,
        "camera_motion": camera,
        "blocking": motion or "continue action",
        "emotional_focus": str(scene.get("narration") or "scene action"),
        "lens_intent": "natural perspective",
        "rationale": "Adapted from P1 scene visual and motion; review before render.",
        "status": "draft",
        "preview_uri": None,
    }


def adapt_p1_script(script: dict, request_id: str = "req-adapted") -> dict:
    """Build p2.intent.v1 and p2.storyboard.v1 drafts from P1 script.json schema 2.

    The input document is only read. Facts come from explicit fields; every new
    director value is marked as an inferred default with a reason. No shot_id is
    created before storyboard selection.
    """
    _require(isinstance(script, dict), "ADAPT-001", "script must be an object")
    _require(script.get("schema") == 2, "ADAPT-002", "only P1 script schema 2 is supported")
    scenes = script.get("scenes")
    _require(isinstance(scenes, list) and bool(scenes), "ADAPT-003", "script scenes are invalid")
    bible = script.get("bible") or {}
    bible = bible if isinstance(bible, dict) else {}
    look = str(bible.get("look") or "").strip()
    anchors: list[str] = []
    facts: list[str] = []
    for scene in scenes:
        _require(isinstance(scene, dict), "ADAPT-004", "scene must be an object")
        sid = scene.get("id")
        _require(_is_int(sid), "ADAPT-005", "script scene id must be an integer")
        visual = str(scene.get("visual") or "").strip()
        motion = str(scene.get("motion") or "").strip()
        _require(visual and motion, "ADAPT-006", "scene visual and motion are required")
        scene_anchors = scene.get("anchors") or []
        _require(isinstance(scene_anchors, list), "ADAPT-007", "anchors must be an array")
        anchors.extend(str(a) for a in scene_anchors)
        facts.append(f"scene {sid}: {visual} {motion}")
    unique_anchors = sorted(set(anchors))
    hard = [f"preserve anchor {a}" for a in unique_anchors]
    if look:
        hard.append(f"preserve look: {look}")
    intent = {
        "schema_version": INTENT_VERSION,
        "request_id": request_id,
        "original_input": str(script.get("logline") or script.get("title") or "adapted P1 script"),
        "explicit_facts": facts,
        "hard_constraints": hard,
        "soft_preferences": [f"look: {look}"] if look else [],
        "inferred_defaults": [
            {
                "field": "camera",
                "value": "preserve P1 visual and motion intent",
                "reason": "P1 script has no explicit camera vocabulary contract",
                "confidence": "medium",
            }
        ],
        "open_questions": [],
        "director_translation": {
            "mood": "derived from P1 script",
            "framing": "from P1 visual description",
            "camera_motion": "from P1 motion description",
            "lens_intent": "natural perspective",
            "lighting": look or "unspecified",
            "pace": "per scene",
            "motion_beats": [],
        },
    }
    storyboard = {
        "schema_version": STORYBOARD_VERSION,
        "project_id": f"adapted-{request_id}",
        "variant_count_default": DEFAULT_VARIANT_COUNT,
        "scenes": [
            {
                "scene_id": int(scene["id"]),
                "intent_id": request_id,
                "variant_count": DEFAULT_VARIANT_COUNT,
                "locked_facts": hard,
                "variants": [_variant_for_scene(scene, 0)],
                "selected_variant_id": None,
                "approval": "pending",
            }
            for scene in scenes
        ],
    }
    validate_intent(intent)
    validate_storyboard(storyboard)
    return {"intent": intent, "storyboard": storyboard}


def _fixture_text(text: str) -> str:
    return text.strip() + "\n"


def write_fixtures(root: str | Path) -> dict[str, Path]:
    """Write the three H-002a JSON fixtures to a target directory."""
    base = Path(root)
    base.mkdir(parents=True, exist_ok=True)
    intent = {
        "schema_version": INTENT_VERSION,
        "request_id": "req-001",
        "original_input": "A person walks down a rainy alley, then turns around; make it uneasy.",
        "explicit_facts": ["one person walks down an alley", "the person turns around"],
        "hard_constraints": ["person:char-01 must keep identity"],
        "soft_preferences": ["uneasy and cinematic"],
        "inferred_defaults": [
            {
                "field": "camera",
                "value": "slow dolly-in",
                "reason": "supports tension",
                "confidence": "medium",
            }
        ],
        "open_questions": ["Should a pursuer be visible?"],
        "director_translation": {
            "mood": "tense",
            "framing": "medium",
            "camera_motion": "slow_dolly_in",
            "lens_intent": "subtle compression",
            "lighting": "low-key",
            "pace": "slow_to_sudden",
            "motion_beats": [{"time_s": 2, "action": "turn_head"}],
        },
    }
    storyboard = {
        "schema_version": STORYBOARD_VERSION,
        "project_id": "proj-demo",
        "variant_count_default": 1,
        "scenes": [
            {
                "scene_id": 1,
                "intent_id": "req-001",
                "variant_count": 3,
                "locked_facts": ["person:char-01", "place:alley", "turns around"],
                "variants": [
                    {
                        "variant_id": "scene-01-vA",
                        "angle": "side",
                        "framing": "wide",
                        "camera_motion": "static",
                        "blocking": "walks forward",
                        "emotional_focus": "isolation",
                        "lens_intent": "wide perspective",
                        "rationale": "shows the space around the person",
                        "status": "draft",
                        "preview_uri": None,
                    },
                    {
                        "variant_id": "scene-01-vB",
                        "angle": "rear",
                        "framing": "medium",
                        "camera_motion": "tracking",
                        "blocking": "walks forward then turns",
                        "emotional_focus": "suspense",
                        "lens_intent": "natural perspective",
                        "rationale": "follows the person and delays the reveal",
                        "status": "draft",
                        "preview_uri": None,
                    },
                    {
                        "variant_id": "scene-01-vC",
                        "angle": "front",
                        "framing": "close-up",
                        "camera_motion": "handheld",
                        "blocking": "turns toward camera",
                        "emotional_focus": "fear",
                        "lens_intent": "shallow focus",
                        "rationale": "emphasizes the emotional turn",
                        "status": "draft",
                        "preview_uri": None,
                    },
                ],
                "selected_variant_id": "scene-01-vB",
                "approval": "selected",
            }
        ],
    }
    approvals = {
        "schema_version": APPROVALS_VERSION,
        "project_id": "proj-demo",
        "state": "approved_for_keyshot",
        "events": [
            {
                "event_id": "evt-001",
                "type": "variant_selected",
                "actor": "owner",
                "at": "2026-12-03T00:00:00Z",
            }
        ],
        "shots": [
            {
                "shot_id": "shot-001",
                "scene_id": 1,
                "variant_id": "scene-01-vB",
                "source_version_id": "v0",
                "approval": "approved_for_keyshot",
            }
        ],
    }
    paths = {
        "intent": base / "p2_intent_v1.json",
        "storyboard": base / "p2_storyboard_v1.json",
        "approvals": base / "p2_approvals_v1.json",
    }
    for key, doc in (("intent", intent), ("storyboard", storyboard), ("approvals", approvals)):
        paths[key].write_text(
            _fixture_text(json.dumps(doc, ensure_ascii=False, indent=2)), encoding="utf-8"
        )
    return paths


def load_fixtures(root: str | Path) -> dict[str, dict]:
    """Read fixtures and validate their cross-document references."""
    base = Path(root)
    docs = {
        "intent": json.loads((base / "p2_intent_v1.json").read_text(encoding="utf-8")),
        "storyboard": json.loads((base / "p2_storyboard_v1.json").read_text(encoding="utf-8")),
        "approvals": json.loads((base / "p2_approvals_v1.json").read_text(encoding="utf-8")),
    }
    validate_intent(docs["intent"])
    validate_storyboard(docs["storyboard"])
    validate_approvals(docs["approvals"], docs["storyboard"])
    _require(
        all(
            scene["intent_id"] == docs["intent"]["request_id"]
            for scene in docs["storyboard"]["scenes"]
        ),
        "LINK-001",
        "storyboard intent_id does not match intent request_id",
    )
    return docs
