"""Render one Rain v4 shot as a clean EEVEE clay previs and export its tracks."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import motion  # noqa: E402
import previs_shots  # noqa: E402
from build_pilot import (  # noqa: E402
    ARM_NAME, RigDriver, animate, configure_render, log, move_to, new_collection,
    prepare_collections, principled,
)


def resolution_arg(value: str) -> tuple[int, int]:
    try:
        width, height = map(int, value.lower().split("x"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected WIDTHxHEIGHT") from exc
    if min(width, height) <= 0:
        raise argparse.ArgumentTypeError("resolution must be positive")
    return width, height


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--shot", required=True, choices=previs_shots.SHOTS)
    parser.add_argument("--res", type=resolution_arg, default=(1280, 720))
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--still-only", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.samples < 1:
        parser.error("--samples must be positive")
    if not args.still_only and any(dimension % 2 for dimension in args.res):
        parser.error("H.264 resolution must have even dimensions")
    return args


def build_previs_stage():
    scene = bpy.context.scene
    stage = new_collection("MC-PREVIS-STAGE")
    clay = principled("MC-Previs-Clay", (0.56, 0.56, 0.56), roughness=0.8)
    ground = principled("MC-Previs-Ground", (0.44, 0.44, 0.44), roughness=0.9)

    for obj in scene.objects:
        if obj.type == "MESH" and obj.name.startswith("GEO-rain-"):
            if obj.material_slots:
                for slot in obj.material_slots:
                    slot.material = clay
            else:
                obj.data.materials.append(clay)

    bpy.ops.mesh.primitive_plane_add(size=24)
    floor = bpy.context.active_object
    floor.name = "MC-Previs-Floor"
    floor.data.materials.append(ground)
    move_to(floor, stage)

    for index, (location, size) in enumerate((((2.5, 2.0, 0.5), 1.0),
                                               ((-3.0, 2.5, 0.75), 1.5)), start=1):
        bpy.ops.mesh.primitive_cube_add(size=size, location=location)
        block = bpy.context.active_object
        block.name = f"MC-Previs-Block-{index}"
        block.data.materials.append(clay)
        move_to(block, stage)

    for name, location, energy in (
        ("MC-Previs-Key", (1.5, -3.5, 5.0), 750),
        ("MC-Previs-Fill", (-3.0, 0.0, 4.0), 550),
    ):
        data = bpy.data.lights.new(name, type="AREA")
        data.energy = energy
        data.size = 5.0
        light = bpy.data.objects.new(name, data)
        stage.objects.link(light)
        light.location = location
        light.rotation_euler = (-Vector(location)).to_track_quat("-Z", "Y").to_euler()

    world = bpy.data.worlds.new("MC-Previs-World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.25, 0.25, 1)
    scene.world = world
    return stage


def key_camera(shot_id, stage, poses):
    data = bpy.data.cameras.new("MC-Previs-Camera")
    data.sensor_fit = "HORIZONTAL"  # Matches the pinhole projection used by the overlay.
    data.sensor_width = 36.0
    camera = bpy.data.objects.new(data.name, data)
    target = bpy.data.objects.new("MC-Previs-Camera-Target", None)
    stage.objects.link(camera)
    stage.objects.link(target)
    bpy.context.scene.camera = camera

    track = camera.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    for pose in poses:
        spec = previs_shots.camera_at(shot_id, pose.frame, pose.root[:2])
        camera.location = spec["location"]
        target.location = spec["target"]
        data.lens = spec["lens"]
        camera.keyframe_insert("location", frame=pose.frame)
        target.keyframe_insert("location", frame=pose.frame)
        data.keyframe_insert("lens", frame=pose.frame)
    return camera


def contact_intervals(poses, foot: str) -> list[list[int]]:
    intervals = []
    for pose in poses:
        if getattr(pose, foot)[2] <= motion.ANKLE_Z + 0.003:
            if intervals and intervals[-1][1] == pose.frame - 1:
                intervals[-1][1] = pose.frame
            else:
                intervals.append([pose.frame, pose.frame])
    return intervals


def collect_control(shot_id, scene, camera, poses) -> dict:
    view = bpy.context.view_layer
    frames = []
    for pose in poses:
        scene.frame_set(pose.frame)
        view.update()
        matrix = camera.matrix_world
        frames.append({
            "frame": pose.frame,
            "root": pose.root,
            "yaw": pose.yaw,
            "camera_location": list(matrix.translation),
            "camera_matrix_world": [list(row) for row in matrix],
            "foot_l": pose.foot_l,
            "foot_r": pose.foot_r,
        })
    return {
        "shot": shot_id,
        "fps": scene.render.fps,
        "frame_start": scene.frame_start,
        "frame_end": scene.frame_end,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "camera": {"lens": camera.data.lens, "sensor_width": camera.data.sensor_width},
        "frames": frames,
        "events": {f"foot_contact_{side}": contact_intervals(poses, f"foot_{side}")
                   for side in ("l", "r")},
    }


def render_stills(scene, out_dir: Path, frames) -> list[str]:
    still_dir = out_dir / "stills"
    still_dir.mkdir(exist_ok=True)
    settings = scene.render.image_settings
    settings.media_type = "IMAGE"
    settings.file_format = "PNG"
    settings.color_mode = "RGB"
    settings.color_depth = "8"
    paths = []
    for frame in frames:
        scene.frame_set(frame)
        path = still_dir / f"frame_{frame:03d}.png"
        scene.render.filepath = str(path)
        if bpy.ops.render.render(write_still=True) != {"FINISHED"} or not path.stat().st_size:
            raise RuntimeError(f"still render failed: {path}")
        paths.append(str(path))
    return paths


def render_video(scene, out_dir: Path) -> str:
    render = scene.render
    render.image_settings.media_type = "VIDEO"
    render.image_settings.file_format = "FFMPEG"
    render.ffmpeg.format = "MPEG4"
    render.ffmpeg.codec = "H264"
    render.ffmpeg.constant_rate_factor = "HIGH"
    render.ffmpeg.audio_codec = "NONE"
    destination = out_dir / "clean.mp4"
    # Blender can append the frame range to the filename. Resolve it in an empty directory.
    with TemporaryDirectory(prefix=".video-", dir=out_dir) as temporary:
        render.filepath = str(Path(temporary) / "clean.mp4")
        status = bpy.ops.render.render(animation=True)
        videos = list(Path(temporary).glob("*.mp4"))
        if status != {"FINISHED"} or len(videos) != 1 or not videos[0].stat().st_size:
            raise RuntimeError("clean video render failed")
        videos[0].replace(destination)
    return str(destination)


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
                    encoding="utf-8")


def main() -> int:
    args = parse_args()
    start = time.perf_counter()
    asset, out_dir = args.asset.resolve(), args.out_dir.resolve()
    shot = previs_shots.SHOTS[args.shot]
    with asset.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(asset), use_scripts=False)
    arm = bpy.data.objects.get(ARM_NAME)
    if arm is None or arm.type != "ARMATURE":
        raise RuntimeError(f"armature {ARM_NAME} not found in {asset}")

    prepare_collections()
    stage = build_previs_stage()
    scene = bpy.context.scene
    configure_render(args.res, args.samples, shot["frame_end"])
    render = scene.render
    if hasattr(render, "use_motion_blur"):
        render.use_motion_blur = False
    render.use_compositing = False
    render.use_sequencer = False
    render.use_border = False
    render.use_file_extension = True
    render.pixel_aspect_x = render.pixel_aspect_y = 1.0
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    animation = animate(RigDriver(arm), shot["frame_end"])
    poses = [motion.pose_at(frame) for frame in range(scene.frame_start, scene.frame_end + 1)]
    camera = key_camera(args.shot, stage, poses)
    control = collect_control(args.shot, scene, camera, poses)

    out_dir.mkdir(parents=True, exist_ok=True)
    stills = render_stills(scene, out_dir, shot["stills"])
    video = None if args.still_only else render_video(scene, out_dir)
    control_path = out_dir / "control.json"
    write_json(control_path, control)
    manifest = {
        "shot": args.shot,
        "mode": "previs_joint_lite",
        "asset": {
            "path": str(asset), "sha256": digest, "license": "CC-BY 4.0",
            "attribution": "Rain character by Blender Studio, CC-BY 4.0",
        },
        "blender": bpy.app.version_string,
        "fps": control["fps"],
        "frame_end": control["frame_end"],
        "resolution": control["resolution"],
        "samples": scene.eevee.taa_render_samples,
        "engine": render.engine,
        "outputs": {"clean_video": video, "stills": stills, "control": str(control_path),
                    "debug_video": None},
        "render": {"motion_blur": getattr(render, "use_motion_blur", False),
                   "film_transparent": render.film_transparent},
        "measured": {"elapsed_s": round(time.perf_counter() - start, 2),
                     "worst_ik_residual_m": animation["worst_residual_m"]},
        "unmeasured": {"peak_vram_mb": None, "cycles_quality": None, "owner_visual": "not_run"},
    }
    write_json(out_dir / "manifest.json", manifest)
    log(f"{args.shot} completed in {manifest['measured']['elapsed_s']}s -> {out_dir}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as exc:
        log(str(exc))
        raise SystemExit(1) from exc
