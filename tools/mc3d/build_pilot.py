"""M-C 파일럿 빌더 — Rain v4 리그 + 스튜디오 세트 + 코드 모션 + EEVEE 렌더.

이 스크립트는 "최종 3D 렌더" 경로(M-C)를 실제로 한 번 관통하는 것이 목적이다.
  에셋 → 씬 구성 → IK 타깃 베이킹 → 카메라/조명 → MP4 렌더 → 리포트

사용:
  blender --background --factory-startup --python tools/mc3d/build_pilot.py -- \
      <rain.blend> <out_dir> [--still-only] [--frames 1-108] [--res 1280x720]

모든 수치는 tools/mc3d/motion.py가 만들고, 여기서는 리그에 적용만 한다.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import motion  # noqa: E402

ARM_NAME = "RIG-rain"
SIDES = ("L", "R")
IK_CONTROLS = ("MSTR-Foot.L", "MSTR-Foot.R", "IK-Foot.L", "IK-Foot.R", "IK-Hand.L", "IK-Hand.R")


def log(msg: str) -> None:
    print(f"[mc3d] {msg}", flush=True)


def parse_args() -> dict:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if len(args) < 2:
        raise SystemExit("usage: build_pilot.py -- <asset.blend> <out_dir> [flags]")
    opts = {
        "asset": Path(args[0]).resolve(),
        "out": Path(args[1]).resolve(),
        "still_only": False,
        "still_frames": "8,34,68,94",
        "res": (1280, 720),
        "samples": 48,
        "frame_end": motion.FRAME_END,
        "matte": False,
        "matte_end": 0,
    }
    i = 2
    while i < len(args):
        a = args[i]
        if a == "--still-only":
            opts["still_only"] = True
        elif a == "--still-frames":
            i += 1
            opts["still_frames"] = args[i]
        elif a == "--res":
            i += 1
            w, h = args[i].lower().split("x")
            opts["res"] = (int(w), int(h))
        elif a == "--samples":
            i += 1
            opts["samples"] = int(args[i])
        elif a == "--frame-end":
            i += 1
            opts["frame_end"] = int(args[i])
        elif a == "--matte":
            opts["matte"] = True
        elif a == "--matte-end":
            i += 1
            opts["matte_end"] = int(args[i])
        else:
            raise SystemExit(f"unknown flag: {a}")
        i += 1
    return opts


# ---------------------------------------------------------------- scene setup
def load_asset(path: Path) -> None:
    bpy.ops.wm.open_mainfile(filepath=str(path))
    log(f"opened {path.name} (blender {bpy.app.version_string})")


def prepare_collections() -> None:
    for name in ("rain-rig-widgets", "rain-rig-helpers"):
        coll = bpy.data.collections.get(name)
        if coll:
            coll.hide_render = True
            coll.hide_viewport = True
    for obj in bpy.data.objects:
        if obj.name.startswith("WGT-"):
            obj.hide_render = True


def new_collection(name: str):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def move_to(obj, coll) -> None:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)


def principled(name: str, color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def build_stage(coll) -> dict:
    """바닥 + 백드롭 + 3점 조명 + 카메라. 캐릭터는 원점 부근에서 논다."""
    # --- floor ---
    bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
    floor = bpy.context.active_object
    floor.name = "MC-Floor"
    floor.data.materials.append(principled("MC-FloorMat", (0.095, 0.092, 0.09), 0.5))
    move_to(floor, coll)

    # --- backdrop ---
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 6.0, 4.0))
    back = bpy.context.active_object
    back.name = "MC-Backdrop"
    back.scale = (14, 1, 4)
    back.rotation_euler = (math.radians(90), 0, 0)
    move_to(back, coll)

    mat = bpy.data.materials.new("MC-BackdropMat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.02
    ramp.color_ramp.elements[0].color = (0.035, 0.043, 0.055, 1)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.007, 0.008, 0.011, 1)
    nt.links.new(coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    back.data.materials.append(mat)

    # --- lights ---
    def area(name, loc, target, energy, size, color=(1, 1, 1), shape="SQUARE"):
        data = bpy.data.lights.new(name, type="AREA")
        data.energy = energy
        data.size = size
        data.shape = shape
        data.color = color
        obj = bpy.data.objects.new(name, data)
        coll.objects.link(obj)
        obj.location = loc
        direction = Vector(target) - Vector(loc)
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return obj

    key = area("MC-Key", (2.4, -2.6, 3.1), (0, 0, 1.05), 260, 2.2, (1.0, 0.96, 0.9))
    fill = area("MC-Fill", (-3.0, -1.9, 1.7), (0, 0, 1.0), 85, 3.0, (0.72, 0.8, 1.0))
    rim = area("MC-Rim", (-1.5, 3.1, 2.5), (0, 0, 1.15), 340, 1.2, (1.0, 0.82, 0.66))
    top = area("MC-Top", (0.2, 0.4, 3.6), (0, 0, 1.2), 60, 2.5, (0.9, 0.94, 1.0))

    # --- background practical strip ---
    bpy.ops.mesh.primitive_plane_add(size=1, location=(3.2, 5.7, 2.3))
    strip = bpy.context.active_object
    strip.name = "MC-Strip"
    strip.scale = (0.05, 0.05, 1.5)
    strip.rotation_euler = (0, 0, 0)
    move_to(strip, coll)
    emat = bpy.data.materials.new("MC-StripMat")
    emat.use_nodes = True
    nt = emat.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (1.0, 0.78, 0.55, 1)
    emit.inputs["Strength"].default_value = 6.0
    nt.links.new(emit.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
    strip.data.materials.append(emat)

    # --- world ---
    world = bpy.data.worlds.new("MC-World")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.014, 0.017, 0.024, 1)
    bg.inputs["Strength"].default_value = 1.0
    bpy.context.scene.world = world

    # --- camera ---
    cam_data = bpy.data.cameras.new("MC-Camera")
    cam_data.lens = 40
    cam_data.sensor_width = 36
    cam = bpy.data.objects.new("MC-Camera", cam_data)
    coll.objects.link(cam)
    cam.location = (0.95, -4.9, 1.19)
    bpy.context.scene.camera = cam

    target = bpy.data.objects.new("MC-CamTarget", None)
    target.location = (0.02, 0.05, 1.00)
    coll.objects.link(target)
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"

    # slow dolly-in
    cam.location = (0.95, -4.95, 1.19)
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.62, -4.55, 1.21)
    cam.keyframe_insert("location", frame=motion.FRAME_END)

    return {"floor": floor, "backdrop": back, "camera": cam, "lights": [key, fill, rim, top]}


def configure_render(res, samples: int, frame_end: int) -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.fps = motion.FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = frame_end
    scene.render.film_transparent = False

    ee = scene.eevee
    for attr, value in (
        ("taa_render_samples", samples),
        ("use_raytracing", True),
        ("use_shadows", True),
        ("use_gtao", True),
    ):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, value)
            except Exception as exc:  # pragma: no cover - 버전 방어
                log(f"eevee.{attr} skip: {exc}")

    vs = scene.view_settings
    for transform in ("AgX", "Filmic", "Standard"):
        try:
            vs.view_transform = transform
            break
        except Exception:
            continue
    for look in ("AgX - Medium High Contrast", "AgX - Punchy", "Medium High Contrast"):
        try:
            vs.look = look
            break
        except Exception:
            continue
    vs.exposure = 0.15


# ---------------------------------------------------------------- rig control
class RigDriver:
    """Rain 리그의 IK 타깃을 월드 좌표로 옮기는 얇은 래퍼.

    IK 컨트롤의 부모 본이 발/손을 따라 움직이는 구조라 단순 location 대입으로는
    목표에 정확히 닿지 않는다. 그래서 pose.matrix를 목표로 두고 depsgraph를
    갱신하는 반복 보정으로 수렴시킨 뒤, 위치와 회전을 키로 굽는다.
    """

    def __init__(self, arm_obj):
        self.arm = arm_obj
        self.view = bpy.context.view_layer
        self.pb = arm_obj.pose.bones
        self.residuals = {}
        self.world_to_pose = arm_obj.matrix_world.inverted()

        prop = self.pb.get("Properties_IKFK")
        if prop is not None:
            for key, value in (
                ("ik_stretch_arms", 0.0),
                ("ik_stretch_legs", 0.0),
                ("ik_pole_follow_feet", 1.0),
            ):
                try:
                    prop[key] = value
                except Exception:
                    pass

        # Rain의 손 IK rotation_mode 드라이버가 평가 중 XYZ로 되돌리는 것을 막는다.
        ik_rotation_modes = {self.pb[name].path_from_id("rotation_mode") for name in IK_CONTROLS}
        if arm_obj.animation_data is not None:
            for driver in arm_obj.animation_data.drivers:
                if driver.data_path in ik_rotation_modes:
                    driver.mute = True
        for name in ("ROOT", *IK_CONTROLS):
            self.pb[name].rotation_mode = "QUATERNION"
        self.head = self.pb["FK-Head"]
        self.head.rotation_mode = "QUATERNION"

        self.root_rest = self.arm.data.bones["ROOT"].matrix_local.to_quaternion()
        self.head_rest = self.arm.data.bones["FK-Head"].matrix_local.to_quaternion()
        arm_world_rot = self.arm.matrix_world.to_quaternion()
        world_axes = self.arm.matrix_world.to_3x3()
        self.rest_foot_q = {}
        self.rest_def_foot = {}
        self.wrist_rest_offset = {}
        for side in SIDES:
            ik_foot = self.arm.data.bones[f"IK-Foot.{side}"]
            def_foot = self.arm.data.bones[f"DEF-Foot.{side}"]
            self.rest_foot_q[side] = arm_world_rot @ ik_foot.matrix_local.to_quaternion()
            self.rest_def_foot[side] = world_axes @ (def_foot.tail_local - def_foot.head_local)
            rest_fore_q = self.arm.data.bones[f"DEF-Forearm2.{side}"].matrix_local.to_quaternion()
            rest_hand_q = self.arm.data.bones[f"FK-Hand.{side}"].matrix_local.to_quaternion()
            self.wrist_rest_offset[side] = rest_fore_q.inverted() @ rest_hand_q

    # -- helpers --
    def _world_head(self, pb) -> Vector:
        return self.arm.matrix_world @ pb.head

    def reset_ik(self) -> None:
        for name in IK_CONTROLS:
            self.pb[name].rotation_quaternion = (1, 0, 0, 0)

    def place(self, name: str, target, iters: int = 3, tol: float = 0.002, *,
              world_rot: Quaternion | None = None) -> float:
        pb = self.pb[name]
        tv = Vector(target)
        to_pose = self.world_to_pose.to_3x3()
        for _ in range(iters):
            self.view.update()
            delta = tv - self._world_head(pb)
            if delta.length <= tol:
                break
            m = pb.matrix.copy()
            m.translation += to_pose @ delta
            pb.matrix = m

        if world_rot is not None:
            pose_rot = self.world_to_pose.to_quaternion() @ world_rot
            self.view.update()
            m = pb.matrix
            pb.matrix = Matrix.LocRotScale(m.translation, pose_rot, m.to_scale())
            # ROLL-Foot 부모 체인이 회전에 반응한 뒤 위치와 회전을 함께 보정한다.
            for _ in range(2):
                self.view.update()
                m = pb.matrix
                delta = to_pose @ (tv - self._world_head(pb))
                pb.matrix = Matrix.LocRotScale(m.translation + delta, pose_rot, m.to_scale())

        self.view.update()
        err = (tv - self._world_head(pb)).length
        prev = self.residuals.get(name, 0.0)
        self.residuals[name] = max(prev, err)
        return err

    def set_root(self, pos, yaw_deg: float) -> None:
        pb = self.pb["ROOT"]
        world_delta = Vector(pos)
        pb.location = self.root_rest.inverted() @ world_delta
        q = Quaternion((0, 0, 1), math.radians(yaw_deg))
        pb.rotation_quaternion = self.root_rest.inverted() @ q @ self.root_rest

    def set_head(self, pitch: float, yaw: float, roll: float) -> None:
        q = (
            Quaternion((0, 0, 1), math.radians(yaw))
            @ Quaternion((0, 1, 0), math.radians(roll))
            @ Quaternion((1, 0, 0), math.radians(pitch))
        )
        self.head.rotation_quaternion = self.head_rest.inverted() @ q @ self.head_rest


def _euler_quaternion(degrees: tuple[float, float, float]) -> Quaternion:
    return Euler(tuple(math.radians(angle) for angle in degrees), "XYZ").to_quaternion()


def measure_pose_qc(rig: RigDriver, shot: list[motion.FramePose]) -> dict:
    """키를 다시 평가해 손목 각도와 rest 기준 발 방향 편차를 측정한다."""
    scene = bpy.context.scene
    world_axes = rig.arm.matrix_world.to_3x3()
    wrist_max = {side: 0.0 for side in SIDES}
    stance_max = 0.0
    swing_max = 0.0
    for pose in shot:
        scene.frame_set(pose.frame)
        for side, target in zip(SIDES, (pose.foot_l, pose.foot_r)):
            hand = world_axes @ rig.pb[f"DEF-Hand.{side}"].vector
            forearm = world_axes @ rig.pb[f"DEF-Forearm2.{side}"].vector
            wrist_max[side] = max(wrist_max[side], math.degrees(hand.angle(forearm)))
            foot = world_axes @ rig.pb[f"DEF-Foot.{side}"].vector
            deviation = math.degrees(foot.angle(rig.rest_def_foot[side]))
            if abs(target[2] - motion.ANKLE_Z) <= 1e-6:
                stance_max = max(stance_max, deviation)
            else:
                swing_max = max(swing_max, deviation)
    return {
        "wrist_bend_max_deg": wrist_max,
        "stance_foot_dev_max_deg": stance_max,
        "swing_foot_pitch_max_deg": swing_max,
    }


def animate(rig: RigDriver, frame_end: int) -> dict:
    arm = rig.arm
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    arm.animation_data_create()
    action = bpy.data.actions.new("MC_PILOT_WalkStopWave")
    arm.animation_data.action = action
    try:  # Blender 5.x 슬롯 액션
        slot = action.slots.new(id_type="OBJECT", name=ARM_NAME)
        arm.animation_data.action_slot = slot
    except Exception:
        pass

    shot = [motion.pose_at(f) for f in range(1, frame_end + 1)]
    worst = {"feet": 0.0, "hands": 0.0}

    for pose in shot:
        f = pose.frame
        bpy.context.scene.frame_set(f)
        rig.reset_ik()
        rig.set_root(pose.root, pose.yaw)
        rig.set_head(*pose.head)
        for side, target, angles in zip(SIDES, (pose.foot_l, pose.foot_r),
                                        (pose.foot_l_rot, pose.foot_r_rot)):
            # 피치는 월드 X축 기준이므로 rest 월드 회전 앞에 곱한다.
            pitch = angles[0]
            delta_q = _euler_quaternion((pitch, 0.0, 0.0))
            world_rot = delta_q @ rig.rest_foot_q[side]
            # Rain의 발 마스터는 발목과 rest 위치를 공유하며 IK-Toe도 함께 옮긴다.
            rig.place(f"MSTR-Foot.{side}", target, world_rot=world_rot)
            err = rig.place(f"IK-Foot.{side}", target, world_rot=world_rot)
            worst["feet"] = max(worst["feet"], err)

        hands = (("L", pose.hand_l, pose.hand_l_rot), ("R", pose.hand_r, pose.hand_r_rot))
        for side, target, _ in hands:
            rig.place(f"IK-Hand.{side}", target)
        forearm_world = {
            side: (arm.matrix_world @ rig.pb[f"DEF-Forearm2.{side}"].matrix).to_quaternion()
            for side in SIDES
        }
        for side, target, angles in hands:
            hand_world = forearm_world[side] @ rig.wrist_rest_offset[side] @ _euler_quaternion(angles)
            err = rig.place(f"IK-Hand.{side}", target, world_rot=hand_world)
            worst["hands"] = max(worst["hands"], err)

        rig.pb["ROOT"].keyframe_insert("location", frame=f)
        rig.pb["ROOT"].keyframe_insert("rotation_quaternion", frame=f)
        for name in IK_CONTROLS:
            rig.pb[name].keyframe_insert("location", frame=f)
            rig.pb[name].keyframe_insert("rotation_quaternion", frame=f)
        rig.head.keyframe_insert("rotation_quaternion", frame=f)

    log(f"baked {len(shot)} frames, worst residual feet={worst['feet']*1000:.1f}mm "
        f"hands={worst['hands']*1000:.1f}mm")
    qc = measure_pose_qc(rig, shot)
    qc["worst_residual_m"] = worst
    return {"frames": len(shot), "worst_residual_m": worst, "qc_v2": qc}


# ---------------------------------------------------------------- rendering
def render_matte(out_dir: Path, frame_end: int) -> Path:
    """캐릭터 실루엣만 뽑는 QC 패스. 조명/배경을 끄고 alpha로 형체를 검사한다."""
    scene = bpy.context.scene
    matte_dir = out_dir / "matte"
    matte_dir.mkdir(parents=True, exist_ok=True)
    for obj in bpy.data.collections["MC-STAGE"].objects:
        obj.hide_render = True
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    if hasattr(scene.render.image_settings, "color_depth"):
        scene.render.image_settings.color_depth = "8"
    scene.eevee.taa_render_samples = 4
    scene.render.resolution_percentage = 100
    scene.frame_start = 1
    scene.frame_end = frame_end
    scene.render.filepath = str(matte_dir / "matte_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    log(f"matte {frame_end}f in {time.time()-t0:.1f}s")
    return matte_dir


def render_stills(out_dir: Path, frames: list[int], res) -> list[str]:
    scene = bpy.context.scene
    still_dir = out_dir / "stills"
    still_dir.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    paths = []
    for f in frames:
        scene.frame_set(f)
        path = still_dir / f"frame_{f:03d}.png"
        scene.render.filepath = str(path)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        log(f"still f{f} -> {path.name} ({time.time()-t0:.1f}s)")
        paths.append(str(path))
    return paths


def render_video(out_dir: Path) -> Path:
    scene = bpy.context.scene
    mp4 = out_dir / "mc3d_pilot_walk_stop_wave.mp4"
    # Blender 5.x: 이미지/비디오는 media_type으로 먼저 갈라진다.
    scene.render.image_settings.media_type = "VIDEO"
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.ffmpeg.audio_codec = "NONE"
    scene.render.use_file_extension = True
    scene.render.filepath = str(mp4)
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    elapsed = time.time() - t0
    log(f"video rendered in {elapsed:.1f}s -> {mp4}")
    if not mp4.exists():
        candidates = sorted(out_dir.glob("*.mp4"))
        if candidates:
            return candidates[-1]
    return mp4


def main() -> int:
    opts = parse_args()
    opts["out"].mkdir(parents=True, exist_ok=True)
    t_start = time.time()

    load_asset(opts["asset"])
    prepare_collections()
    stage_coll = new_collection("MC-STAGE")
    build_stage(stage_coll)
    configure_render(opts["res"], opts["samples"], opts["frame_end"])

    arm = bpy.data.objects.get(ARM_NAME)
    if arm is None:
        raise SystemExit(f"armature {ARM_NAME} not found")

    rig = RigDriver(arm)
    log(f"ik props: " + ", ".join(
        f"{k}={rig.pb['Properties_IKFK'][k]}" for k in
        ("ik_leg_left", "ik_arm_left", "ik_spine")
        if k in rig.pb["Properties_IKFK"]
    ))

    anim_report = animate(rig, opts["frame_end"])
    qc_v2 = anim_report.pop("qc_v2")
    log(f"qc_v2: {json.dumps(qc_v2)}")

    if opts["matte"]:
        matte_end = opts["matte_end"] or opts["frame_end"]
        report = {
            "asset": str(opts["asset"]),
            "blender": bpy.app.version_string,
            "mode": "matte",
            "resolution": list(opts["res"]),
            "fps": motion.FPS,
            "frame_end": matte_end,
            "animation": anim_report,
            "qc_v2": qc_v2,
            "matte_dir": str(render_matte(opts["out"], matte_end)),
            "elapsed_s": round(time.time() - t_start, 1),
        }
        (opts["out"] / "build_report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        log(f"done in {report['elapsed_s']}s")
        return 0

    frames = [int(x) for x in opts["still_frames"].split(",") if x.strip()]
    stills = render_stills(opts["out"], frames, opts["res"])

    video = None
    if not opts["still_only"]:
        video = render_video(opts["out"])

    report = {
        "asset": str(opts["asset"]),
        "blender": bpy.app.version_string,
        "resolution": list(opts["res"]),
        "fps": motion.FPS,
        "frame_end": opts["frame_end"],
        "samples": opts["samples"],
        "animation": anim_report,
        "qc_v2": qc_v2,
        "stills": stills,
        "video": str(video) if video else None,
        "elapsed_s": round(time.time() - t_start, 1),
    }
    (opts["out"] / "build_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log(f"done in {report['elapsed_s']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
