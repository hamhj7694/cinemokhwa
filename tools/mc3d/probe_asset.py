"""M-C 단계 0: 3D 에셋 실측 프로브.

Blender 백그라운드에서 .blend를 열어 리그/메시/액션 구조를 JSON으로 덤프한다.
M-C 파일럿은 리그의 실제 본 이름을 모르면 애니메이션을 걸 수 없으므로,
"추측으로 포징"하지 않고 이 프로브 결과를 근거로 모션 매핑을 정한다.

사용:
  blender --background --factory-startup --python tools/mc3d/probe_asset.py -- \
      <input.blend> <out.json>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy


def _argv_after_dashdash() -> list[str]:
    if "--" not in sys.argv:
        return []
    return sys.argv[sys.argv.index("--") + 1 :]


def _collections(obj) -> list[str]:
    return [c.name for c in obj.users_collection]


def _bone_record(pbone) -> dict:
    bone = pbone.bone
    rec = {
        "name": pbone.name,
        "parent": bone.parent.name if bone.parent else None,
        "deform": bool(bone.use_deform),
        "head": [round(v, 4) for v in bone.head_local],
        "tail": [round(v, 4) for v in bone.tail_local],
        "constraints": [
            {"type": c.type, "name": c.name} for c in pbone.constraints
        ],
        "rotation_mode": pbone.rotation_mode,
    }
    # 리그 스위치(예: IK/FK)는 보통 커스텀 프로퍼티로 노출된다.
    props = {}
    for key in pbone.keys():
        if key in {"_RNA_UI"}:
            continue
        try:
            value = pbone[key]
        except Exception:  # pragma: no cover - 방어적
            continue
        if isinstance(value, (int, float, bool, str)):
            props[key] = value
    if props:
        rec["custom_props"] = props
    return rec


def _armature_record(obj) -> dict:
    arm = obj.data
    return {
        "object": obj.name,
        "collection": _collections(obj),
        "parent": obj.parent.name if obj.parent else None,
        "scale": [round(v, 4) for v in obj.scale],
        "dimensions": [round(v, 4) for v in obj.dimensions],
        "bone_count": len(arm.bones),
        "bones": [_bone_record(pb) for pb in obj.pose.bones],
        "object_props": {
            k: obj[k]
            for k in obj.keys()
            if isinstance(obj[k], (int, float, bool, str))
        },
    }


def _mesh_record(obj) -> dict:
    mesh = obj.data
    return {
        "object": obj.name,
        "collection": _collections(obj),
        "parent": obj.parent.name if obj.parent else None,
        "parent_type": obj.parent_type,
        "verts": len(mesh.vertices),
        "polys": len(mesh.polygons),
        "vertex_groups": [vg.name for vg in obj.vertex_groups],
        "modifiers": [
            {"type": m.type, "name": m.name} for m in obj.modifiers
        ],
        "shape_keys": (
            [k.name for k in mesh.shape_keys.key_blocks]
            if mesh.shape_keys
            else []
        ),
        "materials": [ms.material.name for ms in obj.material_slots if ms.material],
    }


def _action_fcurve_count(action) -> int:
    """Blender 4.4+ 레이어드 액션과 구형 액션을 모두 센다."""
    try:
        if hasattr(action, "fcurves"):
            return len(action.fcurves)
    except Exception:  # pragma: no cover - 방어적
        pass
    count = 0
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                count += len(bag.fcurves)
    return count


def main() -> int:
    args = _argv_after_dashdash()
    if len(args) < 2:
        print("usage: probe_asset.py -- <input.blend> <out.json>")
        return 2

    source = Path(args[0]).resolve()
    out_path = Path(args[1]).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(source))

    scenes = []
    for scene in bpy.data.scenes:
        scenes.append(
            {
                "name": scene.name,
                "fps": scene.render.fps,
                "fps_base": scene.render.fps_base,
                "frame_start": scene.frame_start,
                "frame_end": scene.frame_end,
                "resolution": [scene.render.resolution_x, scene.render.resolution_y],
                "engine": scene.render.engine,
                "camera": scene.camera.name if scene.camera else None,
            }
        )

    report = {
        "source": str(source),
        "blender_version": bpy.app.version_string,
        "scenes": scenes,
        "objects": [
            {
                "name": o.name,
                "type": o.type,
                "collection": _collections(o),
                "location": [round(v, 4) for v in o.location],
                "hidden_render": o.hide_render,
            }
            for o in bpy.data.objects
        ],
        "armatures": [
            _armature_record(o) for o in bpy.data.objects if o.type == "ARMATURE"
        ],
        "meshes": [
            _mesh_record(o) for o in bpy.data.objects if o.type == "MESH"
        ],
        "actions": [
            {
                "name": a.name,
                "frame_range": [round(v, 2) for v in a.frame_range],
                "fcurves": _action_fcurve_count(a),
                "users": a.users,
            }
            for a in bpy.data.actions
        ],
        "materials": [m.name for m in bpy.data.materials],
    }

    out_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"[probe] blender {report['blender_version']}  {source.name}")
    for arm in report["armatures"]:
        print(
            f"[probe] armature {arm['object']}  bones={arm['bone_count']}  "
            f"scale={arm['scale']}  dims={arm['dimensions']}"
        )
        names = [b["name"] for b in arm["bones"]]
        print("[probe] first bones:", ", ".join(names[:24]))
        deform = [b["name"] for b in arm["bones"] if b["deform"]]
        print(f"[probe] deform bones ({len(deform)}):", ", ".join(deform[:40]))
    for mesh in report["meshes"]:
        print(
            f"[probe] mesh {mesh['object']}  v={mesh['verts']}  "
            f"vgroups={len(mesh['vertex_groups'])}  keys={len(mesh['shape_keys'])}"
        )
    print(f"[probe] actions: {[a['name'] for a in report['actions']]}")
    print(f"[probe] wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
