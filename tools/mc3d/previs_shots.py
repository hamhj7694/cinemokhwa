"""Frame ranges and camera blocking for the five clay previs shots."""

import math


SHOTS = {
    "B-S1": {
        "frame_end": 108, "stills": (1, 34, 61, 108), "lens": 40.0,
        "location": (0.95, -4.95, 1.19), "target": (0.02, 0.05, 1.0),
        "move": (1, 108, (0.62, -4.55, 1.21)),
    },
    "B-S2": {
        "frame_end": 96, "stills": (1, 34, 61, 96), "lens": 45.0,
        "location": (-1.70, -4.2, 1.35), "target": None, "target_z": 0.88,
        "move": (13, 61, (0.0, -4.2, 1.35)),
    },
    "B-S3a": {
        "frame_end": 108, "stills": (1, 34, 61, 108), "lens": 35.0,
        "location": (0.0, -5.2, 1.6), "target": (0.0, 0.0, 1.0),
    },
    "B-S3b": {
        "frame_end": 108, "stills": (1, 34, 61, 108), "lens": 50.0,
        "location": (0.0, -4.8, 1.25), "target": (-0.85, 0.27, 0.9),
    },
    "B-S3c": {
        "frame_end": 108, "stills": (1, 34, 61, 108), "lens": 24.0,
        "location": (0.2, -3.4, 0.6), "target": (0.0, 0.0, 1.0),
    },
}


def camera_at(shot_id: str, frame: int, root_xy: tuple[float, float]) -> dict:
    """Return world-space location, target and focal length in millimeters."""
    shot = SHOTS[shot_id]
    if not 1 <= frame <= shot["frame_end"]:
        raise ValueError(f"{shot_id}: frame must be in 1..{shot['frame_end']}, got {frame}")

    location = shot["location"]
    if "move" in shot:
        start, end, destination = shot["move"]
        if frame >= end:
            location = destination
        elif frame > start:
            progress = (frame - start) / (end - start)
            location = tuple(a + (b - a) * progress for a, b in zip(location, destination))

    target = shot["target"]
    if target is None:
        x, y = root_xy
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError(f"{shot_id}: root_xy must be finite")
        target = (float(x), float(y), shot.get("target_z", 1.0))
    return {"location": location, "target": target, "lens": shot["lens"]}
