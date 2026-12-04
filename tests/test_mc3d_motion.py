"""M-C 모션 스펙 오프라인 검증 — Blender 없이 수치로 확인한다.

렌더 결과를 보기 전에 "발이 미끄러지지 않는가 / 팔이 닿는가 / 타임라인이
깨지지 않는가"를 코드로 먼저 잠근다. 렌더 육안 검증은 MCV-02에서 별도로 한다.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.mc3d import motion  # noqa: E402

shot = motion.build_shot()
assert len(shot) == motion.FRAME_END == 108, len(shot)
assert motion.FPS == 24

# 1) 모든 수치가 유한하고 프레임 번호가 연속이다.
for i, p in enumerate(shot, start=1):
    assert p.frame == i, (i, p.frame)
    for vec in (p.root, p.foot_l, p.foot_r, p.hand_l, p.hand_r, p.head):
        assert all(math.isfinite(v) for v in vec), (i, vec)
print("PASS: 108프레임 연속 · 수치 유한")


# 2) 접지 — 정지 구간의 발은 월드에 고정되고, 스탠스는 몸 폭 안에 있다.
def planted_positions(key):
    out = []
    for p in shot:
        pos = getattr(p, key)
        if abs(pos[2] - motion.ANKLE_Z) < 1e-9:
            if not out or math.dist(out[-1], pos) > 1e-9:
                out.append(pos)
    return out


for key in ("foot_l", "foot_r"):
    plants = planted_positions(key)
    # 걷기 4걸음 + 정지 자세 = 서로 다른 접지점 5~6개
    assert 5 <= len(plants) <= 7, (key, len(plants))
    steps = [math.dist(a, b) for a, b in zip(plants, plants[1:])]
    assert max(steps) < 0.55, (key, steps)
    assert min(steps) > 0.10, (key, steps)
print("PASS: 걷기 4걸음 접지점 분리 · 보폭 0.10~0.55m")


# 3) 접지 중 미끄러짐 — 같은 접지점이 유지되는 프레임 사이 이동은 0이다.
def slide(key):
    worst = 0.0
    prev = None
    for p in shot:
        pos = getattr(p, key)
        planted = abs(pos[2] - motion.ANKLE_Z) < 1e-9
        if planted and prev is not None and prev[2] == pos[2]:
            worst = max(worst, math.dist(prev, pos))
        prev = pos if planted else None
    return worst


assert slide("foot_l") < 1e-6 and slide("foot_r") < 1e-6, (slide("foot_l"), slide("foot_r"))
print("PASS: 접지 중 발 미끄러짐 0.000mm")


# 4) 루트 이동/회전 — 걷기 종점과 최종 정면이 맞는다.
assert math.dist(shot[0].root[:2], motion.WALK_START) < 1e-6
assert math.dist(shot[-1].root[:2], motion.WALK_END) < 1e-6
yaws = [p.yaw for p in shot]
assert yaws[0] == motion.WALK_YAW and abs(yaws[-1]) < 1e-6
turn = [y for y in yaws[motion.WALK_END_F : motion.TURN_END_F + 1]]
assert all(a >= b - 1e-9 for a, b in zip(turn, turn[1:])), "turn must be monotonic"
print(f"PASS: 이동 {math.dist(motion.WALK_START, motion.WALK_END):.2f}m · 회전 {motion.WALK_YAW:.1f}°→0°")


# 5) 도달 가능성 — 손 타깃이 어깨에서 팔 길이(0.415m) 안에 있다.
UPPER_ARM = 0.204
FOREARM = 0.211
REACH = UPPER_ARM + FOREARM
SHOULDER_SIDE = 0.113
SHOULDER_Z = 1.251
worst_reach = (0.0, 0)
for p in shot:
    for side, hand in ((1.0, p.hand_l), (-1.0, p.hand_r)):
        shoulder = motion.body_to_world(
            p.root[:2], p.yaw, SHOULDER_SIDE * side, 0.004, SHOULDER_Z
        )
        d = math.dist(shoulder, hand)
        if d > worst_reach[0]:
            worst_reach = (d, p.frame)
        assert d <= REACH + 1e-6, (p.frame, side, round(d, 3))
        assert d > 0.12, (p.frame, side, round(d, 3))
print(f"PASS: 손 도달 최대 {worst_reach[0]:.3f}m (한계 {REACH:.3f}m, f{worst_reach[1]})")


# 6) 손 흔들기 — 86~102프레임에서 손이 머리 높이로 올라가 2회 왕복한다.
wave = shot[motion.RAISE_END_F - 1 : motion.WAVE_END_F]
assert all(p.hand_r[2] > 1.40 for p in wave), min(p.hand_r[2] for p in wave)
xs = [p.hand_r[0] for p in wave]
dir_changes = sum(
    1 for a, b, c in zip(xs, xs[1:], xs[2:]) if (b - a) * (c - b) < 0
)
assert dir_changes >= 2, dir_changes
assert max(xs) - min(xs) > 0.10, max(xs) - min(xs)
print(f"PASS: 손 흔들기 높이 {min(p.hand_r[2] for p in wave):.2f}m · 좌우 폭 {max(xs)-min(xs):.2f}m")


# 7) 프레임 간 점프 — 접지/스윙 모두 24fps에서 0.25m를 넘지 않는다.
for key in ("foot_l", "foot_r", "hand_l", "hand_r"):
    worst = max(
        math.dist(getattr(a, key), getattr(b, key)) for a, b in zip(shot, shot[1:])
    )
    assert worst < 0.25, (key, round(worst, 3))
print("PASS: 프레임 간 최대 이동 < 0.25m (24fps 연속성)")


# 8) 머리 각도 — 파일럿 범위(±10도) 안에서만 움직인다.
assert all(abs(v) <= 10.0 for p in shot for v in p.head)
print("PASS: 머리 회전 ±10° 이내")

print("\nALL PASS")
