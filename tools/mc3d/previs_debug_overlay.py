"""Draw camera-projected previs tracks onto a separate H.264 review video."""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
from collections import deque
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np


def world_to_camera(frame: dict) -> np.ndarray | None:
    matrix = np.asarray(frame.get("camera_matrix_world"), dtype=float)
    if matrix.shape != (4, 4) or not np.isfinite(matrix).all():
        return None
    try:
        return np.linalg.inv(matrix)
    except np.linalg.LinAlgError:
        return None


def project(point, inverse: np.ndarray, focal_px: float, size) -> tuple[int, int] | None:
    if point is None or len(point) != 3:
        return None
    x, y, z, _ = inverse @ (*point, 1.0)
    if not np.isfinite((x, y, z)).all() or z >= 0:
        return None
    width, height = size
    u = width / 2 + focal_px * (x / -z)
    v = height / 2 - focal_px * (y / -z)
    if max(abs(u), abs(v)) < 2**30:  # Keep coordinates in OpenCV's integer range.
        return round(u), round(v)
    return None


def draw_tracks(image, frame, roots, events, focal_px, number) -> None:
    inverse = world_to_camera(frame)
    if inverse is None or focal_px is None:
        return
    height, width = image.shape[:2]
    size = (width, height)
    trail = [project(root, inverse, focal_px, size) for root in roots]
    for start, end in zip(trail, trail[1:]):
        if start is not None and end is not None:
            cv2.line(image, start, end, (195, 208, 0), 2, cv2.LINE_AA)

    for side, color in (("l", (65, 228, 65)), ("r", (0, 147, 255))):
        pixel = project(frame.get(f"foot_{side}"), inverse, focal_px, size)
        if pixel is None or not (0 <= pixel[0] < width and 0 <= pixel[1] < height):
            continue
        intervals = events.get(f"foot_contact_{side}") or ()
        contact = any(start <= number <= end for start, end in intervals)
        cv2.circle(image, pixel, 6 if contact else 2, color, -1, cv2.LINE_AA)


def draw_labels(image, shot: str | None, number: int, time_s: float, fps: float) -> None:
    font = cv2.FONT_HERSHEY_SIMPLEX
    width = image.shape[1]
    labels = (f"frame {number}  {time_s:.3f}s  {fps:g} fps", "DEBUG OVERLAY - not for model input")
    if shot:
        labels = (f"{shot}  {labels[0]}", labels[1])
    for right, label in enumerate(labels):
        unscaled = cv2.getTextSize(label, font, 1.0, 1)[0][0]
        scale = min(0.6, (width / 2 - 12) / unscaled)
        if scale <= 0:
            continue
        (text_width, text_height), baseline = cv2.getTextSize(label, font, scale, 1)
        x = width - text_width - 10 if right else 10
        origin = (x, text_height + 10)
        cv2.rectangle(image, (x - 4, 5), (x + text_width + 4, origin[1] + baseline + 4),
                      (30, 30, 30), -1)
        cv2.putText(image, label, origin, font, scale, (255, 255, 255), 1, cv2.LINE_AA)


@contextmanager
def h264_writer(path: Path, size: tuple[int, int], fps: float):
    ffmpeg = os.environ.get("CINEMOKHWA_FFMPEG") or shutil.which("ffmpeg")
    if ffmpeg:
        width, height = size
        command = [
            ffmpeg, "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
            "-video_size", f"{width}x{height}", "-framerate", str(fps), "-i", "pipe:0",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
            with process.stdin as stream:
                yield lambda image: stream.write(image.tobytes())
            if process.wait() != 0:
                raise RuntimeError("FFmpeg H.264 encoding failed")
    else:
        writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"avc1"), fps, size)
        try:
            if not writer.isOpened():
                raise RuntimeError("H.264 encoder unavailable: use an H.264-enabled OpenCV or local FFmpeg")
            yield writer.write
        finally:
            writer.release()


def render_overlay(control: dict, clean: Path, debug: Path) -> None:
    if clean.resolve() == debug.resolve() or (debug.exists() and clean.samefile(debug)):
        raise ValueError("debug output must be a separate file from the clean video")

    start = control.get("frame_start") or 1
    frames = {frame.get("frame", index): frame
              for index, frame in enumerate(control.get("frames") or (), start)}
    events = control.get("events") or {}
    camera = control.get("camera") or {}
    lens, sensor = camera.get("lens"), camera.get("sensor_width")
    roots = deque(maxlen=48)

    cap = cv2.VideoCapture(str(clean))
    try:
        if not cap.isOpened():
            raise RuntimeError(f"cannot open clean video: {clean}")
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or fps <= 0:
            raise RuntimeError(f"invalid clean video frame rate: {fps}")
        ok, image = cap.read()
        if not ok:
            raise RuntimeError(f"cannot decode clean video: {clean}")
        height, width = image.shape[:2]
        focal_px = None
        if lens and sensor and math.isfinite(lens) and math.isfinite(sensor) and min(lens, sensor) > 0:
            focal_px = lens / sensor * width

        debug.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=".overlay-", dir=debug.parent) as temporary:
            staged = Path(temporary) / "debug.mp4"
            with h264_writer(staged, (width, height), fps) as write:
                number = start
                while ok:
                    if image.shape[:2] != (height, width):
                        raise RuntimeError(f"clean video resolution changed at frame {number}")
                    frame = frames.get(number, {})
                    roots.append(frame.get("root"))
                    draw_tracks(image, frame, roots, events, focal_px, number)
                    draw_labels(image, control.get("shot"), number, (number - start) / fps, fps)
                    write(image)
                    number += 1
                    ok, image = cap.read()
            if not staged.is_file() or not staged.stat().st_size:
                raise RuntimeError("debug encoder did not produce a video")
            staged.replace(debug)
    finally:
        cap.release()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path)
    parser.add_argument("clean", type=Path)
    parser.add_argument("debug", type=Path)
    args = parser.parse_args()
    try:
        control = json.loads(args.control.read_text(encoding="utf-8"))
        render_overlay(control, args.clean, args.debug)
    except (OSError, ValueError, RuntimeError, cv2.error) as exc:
        parser.exit(1, f"previs overlay: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
