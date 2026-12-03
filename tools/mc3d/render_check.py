"""M-C 파일럿 렌더 검증 — MP4 메타/프레임 무결성 + 콘택트시트.

사용:
  python tools/mc3d/render_check.py <video.mp4> <out_dir> [--report build_report.json]

검사 항목
  - 컨테이너 fps / 프레임 수 / 해상도
  - 프레임 누락·중복(연속 프레임 차분이 0인 구간)
  - 밝기 분포(암부/하이라이트 클리핑)
  - 캐릭터 이동 궤적(프레임 중심 무게중심)
  - 콘택트시트 PNG (육안 검증용)

이 스크립트는 "기술 검증"만 한다. 육안 수용(MCV-12)은 사람이 별도로 판정한다.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def probe(path: Path) -> dict:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise SystemExit(f"cannot open video: {path}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frames = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(frame)
    cap.release()
    return {
        "fps": round(float(fps), 3),
        "frame_count_meta": count,
        "frame_count_decoded": len(frames),
        "width": width,
        "height": height,
        "frames": frames,
    }


def analyse(frames: list[np.ndarray]) -> dict:
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    means = [float(g.mean()) for g in grays]
    p99 = [float(np.percentile(g, 99)) for g in grays]

    diffs = []
    for a, b in zip(frames, frames[1:]):
        d = cv2.absdiff(a, b)
        diffs.append(float(d.mean()))

    # 배경은 정적이므로, 전경 무게중심을 "배경 대비 차분"으로 근사한다.
    bg = np.median(np.stack([g for g in grays[::12]], axis=0), axis=0)
    centroids = []
    for g in grays:
        mask = (cv2.absdiff(g, bg.astype(np.uint8)) > 18).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        ys, xs = np.nonzero(mask)
        if len(xs) < 50:
            centroids.append(None)
        else:
            centroids.append((float(xs.mean()), float(ys.mean())))

    valid = [c for c in centroids if c]
    track = None
    if len(valid) > 2:
        xs = [c[0] for c in valid]
        ys = [c[1] for c in valid]
        track = {
            "x_first": round(xs[0], 1),
            "x_last": round(xs[-1], 1),
            "x_range": round(max(xs) - min(xs), 1),
            "y_range": round(max(ys) - min(ys), 1),
        }

    dup = [i + 2 for i, d in enumerate(diffs) if d < 0.02]
    return {
        "luma_mean": round(float(np.mean(means)), 2),
        "luma_min": round(min(means), 2),
        "luma_max": round(max(means), 2),
        "p99_mean": round(float(np.mean(p99)), 1),
        "frame_diff_mean": round(float(np.mean(diffs)), 3),
        "frame_diff_max": round(max(diffs), 3),
        "identical_frame_pairs": dup[:10],
        "static_tail_pairs": sum(1 for d in diffs[-6:] if d < 0.05),
        "foreground_track": track,
        "centroids": centroids,
    }


def contact_sheet(frames: list[np.ndarray], out: Path, cols: int = 12, cell_w: int = 320) -> Path:
    if not frames:
        raise SystemExit("no frames")
    h, w = frames[0].shape[:2]
    cell_h = int(round(cell_w * h / w))
    rows = (len(frames) + cols - 1) // cols
    sheet = np.zeros((rows * cell_h, cols * cell_w, 3), np.uint8)
    for i, f in enumerate(frames):
        r, c = divmod(i, cols)
        small = cv2.resize(f, (cell_w, cell_h), interpolation=cv2.INTER_AREA)
        cv2.putText(small, f"{i+1}", (6, 18), cv2.FONT_HERSHEY_SIMPLEX,
                    0.45, (255, 255, 255), 1, cv2.LINE_AA)
        sheet[r * cell_h:(r + 1) * cell_h, c * cell_w:(c + 1) * cell_w] = small
    path = out / "contact_sheet.png"
    cv2.imwrite(str(path), sheet)
    return path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out_dir")
    ap.add_argument("--report", default=None)
    ap.add_argument("--expected-frames", type=int, default=108)
    ap.add_argument("--expected-fps", type=float, default=24.0)
    args = ap.parse_args()

    video = Path(args.video)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    info = probe(video)
    frames = info.pop("frames")
    result = {
        "video": str(video),
        "size_bytes": video.stat().st_size,
        **info,
    }
    result["analysis"] = analyse(frames)
    result["checks"] = {
        "fps_ok": abs(result["fps"] - args.expected_fps) < 0.51,
        "frame_count_ok": result["frame_count_decoded"] == args.expected_frames,
        "resolution_ok": (result["width"], result["height"]) == (1280, 720),
        "no_identical_pairs": not result["analysis"]["identical_frame_pairs"],
    }
    if args.report:
        rp = Path(args.report)
        if rp.exists():
            build = json.loads(rp.read_text(encoding="utf-8"))
            result["build_report"] = {
                "blender": build.get("blender"),
                "samples": build.get("samples"),
                "animation": build.get("animation"),
                "elapsed_s": build.get("elapsed_s"),
            }
    result["contact_sheet"] = str(contact_sheet(frames, out))
    result["all_technical_checks"] = all(result["checks"].values())

    (out / "render_check.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    print(json.dumps({k: result[k] for k in ("fps", "frame_count_decoded", "width", "height")}, ensure_ascii=False))
    print(json.dumps(result["checks"], ensure_ascii=False))
    print(json.dumps(result["analysis"]["foreground_track"], ensure_ascii=False))
    print("contact sheet:", result["contact_sheet"])
    return 0 if result["all_technical_checks"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
