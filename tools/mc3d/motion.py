"""M-C 파일럿 샷의 모션 스펙 — Blender 없이 계산되는 순수 파이썬 레이어.

역할 분리:
  motion.py      : "무엇을 언제 어디로 움직이는가" (프레임 단위 수치)
  build_pilot.py : 그 수치를 Blender 리그의 IK 타깃에 적용하고 렌더

샷: 걷기 → 멈추기 → 카메라 쪽으로 돌기 → 손 흔들기 (108프레임 @ 24fps = 4.5초)

좌표 규약
  - 월드: Z up, 캐릭터 정면은 -Y(레스트 기준).
  - body-local: side(+왼쪽), fwd(+정면), z(지면 기준 높이).
  - 발/손 타깃은 최종적으로 **월드 좌표**로 내보낸다. IK 타깃을 월드에
    고정하면 접지(발 미끄러짐)를 코드로 통제할 수 있기 때문이다.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field


FPS = 24
FRAME_END = 108

# ---- 월드 배치 ----
WALK_START = (-1.70, 0.55)
WALK_END = (0.0, 0.0)
WALK_YAW = 73.3  # 걷는 동안의 몸통 방향(도). 정면 -Y 기준.

# ---- 타이밍 (프레임) ----
IDLE_END = 12
WALK_START_F = 13
WALK_END_F = 61          # 48프레임 = 2.0초, 왼발 착지 시점에서 끝난다
TURN_END_F = 73
RAISE_END_F = 86
WAVE_END_F = 102
SETTLE_END_F = 108

# ---- 릭 기준 수치 (Rain v4 실측) ----
ANKLE_Z = 0.0775         # IK-Foot.L 헤드 높이(레스트)
STEP_PERIOD = 12.0       # 한 걸음(프레임)
CONTACT_RATIO = 0.62     # 한 걸음 중 접지 비율

# ---- 보폭/스탠스 ----
STANCE_SIDE = 0.105
STANCE_FWD = 0.02
WALK_FOOT_SIDE = 0.085
FOOT_FORWARD = 0.21
FOOT_BACK = 0.13
FOOT_LIFT = 0.085

HAND_SIDE = 0.235
HAND_Z = 0.925
WAVE_SIDE = -0.300       # 오른손(-X)
WAVE_FWD = 0.10
WAVE_Z = 1.50
WAVE_AMP = 0.085


def smoothstep(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3.0 - 2.0 * x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp3(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))


def rot_z(x: float, y: float, deg: float):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (x * c - y * s, x * s + y * c)


def body_to_world(root_xy, yaw_deg: float, side: float, fwd: float, z: float):
    """body-local(side, fwd, z) -> world. 레스트 정면이 -Y이므로 fwd는 -Y."""
    x, y = rot_z(side, -fwd, yaw_deg)
    return (root_xy[0] + x, root_xy[1] + y, z)


@dataclass
class FramePose:
    frame: int
    root: tuple           # 월드 위치 (x, y, z=골반 오프셋)
    yaw: float            # 월드 Z 회전(도)
    foot_l: tuple
    foot_r: tuple
    hand_l: tuple
    hand_r: tuple
    head: tuple = (0.0, 0.0, 0.0)   # (pitch, yaw, roll) 월드축 기준 도
    notes: dict = field(default_factory=dict)
    foot_l_rot: tuple[float, float, float] = (0.0, 0.0, 0.0)  # 월드 XYZ, 도
    foot_r_rot: tuple[float, float, float] = (0.0, 0.0, 0.0)
    hand_l_rot: tuple[float, float, float] = (0.0, 0.0, 0.0)  # 손목 추가 XYZ, 도
    hand_r_rot: tuple[float, float, float] = (0.0, 0.0, 0.0)


def position_at(t: float) -> tuple:
    """루트 월드 XY. 걷기 구간은 등속 — 접지 거리와 보폭을 일정하게 유지한다."""
    if t <= WALK_START_F:
        return WALK_START
    if t >= WALK_END_F:
        return WALK_END
    u = (t - WALK_START_F) / (WALK_END_F - WALK_START_F)
    return (lerp(WALK_START[0], WALK_END[0], u), lerp(WALK_START[1], WALK_END[1], u))


def _plant_xy(t_touchdown: float, side_sign: float) -> tuple:
    return body_to_world(
        position_at(t_touchdown), WALK_YAW,
        side_sign * WALK_FOOT_SIDE, FOOT_FORWARD, ANKLE_Z,
    )


def _foot_step(t: float, offset: float) -> tuple[float, float]:
    local = t - WALK_START_F - offset
    k = math.floor(local / STEP_PERIOD)
    td_prev = WALK_START_F + offset + k * STEP_PERIOD
    return td_prev, (t - td_prev) / STEP_PERIOD


def foot_at(t: float, offset: float, side_sign: float) -> tuple:
    """한 발의 월드 궤적. 접지 중에는 착지 시점 위치에 완전히 고정된다."""
    if t < WALK_START_F:
        return body_to_world(
            WALK_START, WALK_YAW, side_sign * STANCE_SIDE, STANCE_FWD, ANKLE_Z
        )
    td_prev, u = _foot_step(t, offset)

    if u < CONTACT_RATIO:
        return _plant_xy(td_prev, side_sign)

    s = (u - CONTACT_RATIO) / (1.0 - CONTACT_RATIO)
    prev = _plant_xy(td_prev, side_sign)
    nxt = _plant_xy(td_prev + STEP_PERIOD, side_sign)
    eased = smoothstep(s)
    x = lerp(prev[0], nxt[0], eased)
    y = lerp(prev[1], nxt[1], eased)
    return (x, y, ANKLE_Z + FOOT_LIFT * math.sin(math.pi * s))


def _foot_rotation(t: float, offset: float) -> tuple[float, float, float]:
    _, u = _foot_step(t, offset)
    if u < CONTACT_RATIO:
        return (0.0, 0.0, 0.0)
    s = (u - CONTACT_RATIO) / (1.0 - CONTACT_RATIO)
    # +X는 정면(-Y)을 아래로, -X는 위로 기울인다.
    return (14.0 * math.sin(2.0 * math.pi * s), 0.0, 0.0)


def stance_foot(root, yaw: float, side_sign: float, fwd: float = STANCE_FWD) -> tuple:
    return body_to_world(root, yaw, side_sign * STANCE_SIDE, fwd, ANKLE_Z)


# 걷기가 끝난 순간의 실제 발 위치. 이후 동작은 이 자리를 그대로 지킨다.
# (정지 후 발을 새 스탠스로 미끄러뜨리면 접지가 깨지므로 위치를 고정한다.)
FOOT_L_STOP = foot_at(WALK_END_F, 0.0, 1.0)
FOOT_R_STOP = foot_at(WALK_END_F, STEP_PERIOD / 2.0, -1.0)


def hand_down(root, yaw: float, side_sign: float, fwd: float = 0.02, z: float = HAND_Z) -> tuple:
    return body_to_world(root, yaw, side_sign * HAND_SIDE, fwd, z)


def pose_idle(t: float) -> FramePose:
    breath = math.sin(math.pi * (t - 1) / IDLE_END)
    return FramePose(
        frame=int(t),
        root=(WALK_START[0], WALK_START[1], -0.004 + 0.004 * breath),
        yaw=WALK_YAW,
        foot_l=foot_at(WALK_START_F, 0.0, 1.0),
        foot_r=foot_at(WALK_START_F, STEP_PERIOD / 2.0, -1.0),
        hand_l=hand_down(WALK_START, WALK_YAW, 1.0),
        hand_r=hand_down(WALK_START, WALK_YAW, -1.0),
        head=(1.5 * breath, 0.0, 0.0),
    )


def pose_walk(t: float) -> FramePose:
    pos = position_at(t)
    g = (t - WALK_START_F) / STEP_PERIOD
    bob = -0.012 * (0.5 + 0.5 * math.cos(4.0 * math.pi * g))
    swing = -math.cos(2.0 * math.pi * g)
    return FramePose(
        frame=int(t),
        root=(pos[0], pos[1], bob),
        yaw=WALK_YAW,
        foot_l=foot_at(t, 0.0, 1.0),
        foot_r=foot_at(t, STEP_PERIOD / 2.0, -1.0),
        hand_l=body_to_world(pos, WALK_YAW, HAND_SIDE, 0.03 + 0.11 * swing, HAND_Z),
        hand_r=body_to_world(pos, WALK_YAW, -HAND_SIDE, 0.03 - 0.11 * swing, HAND_Z),
        head=(2.0, 2.5 * math.sin(2.0 * math.pi * g * 0.5), 0.0),
        foot_l_rot=_foot_rotation(t, 0.0),
        foot_r_rot=_foot_rotation(t, STEP_PERIOD / 2.0),
    )


def _blend(a: FramePose, b: FramePose, t: float, frame: int = 0) -> FramePose:
    return FramePose(
        frame=frame,
        root=lerp3(a.root, b.root, t),
        yaw=lerp(a.yaw, b.yaw, t),
        foot_l=lerp3(a.foot_l, b.foot_l, t),
        foot_r=lerp3(a.foot_r, b.foot_r, t),
        hand_l=lerp3(a.hand_l, b.hand_l, t),
        hand_r=lerp3(a.hand_r, b.hand_r, t),
        head=lerp3(a.head, b.head, t),
        foot_l_rot=lerp3(a.foot_l_rot, b.foot_l_rot, t),
        foot_r_rot=lerp3(a.foot_r_rot, b.foot_r_rot, t),
        hand_l_rot=lerp3(a.hand_l_rot, b.hand_l_rot, t),
        hand_r_rot=lerp3(a.hand_r_rot, b.hand_r_rot, t),
    )


def pose_turn(t: float) -> FramePose:
    u = smoothstep((t - WALK_END_F) / (TURN_END_F - WALK_END_F))
    walk_end = pose_walk(WALK_END_F)
    yaw = lerp(WALK_YAW, 0.0, u)
    final = FramePose(
        frame=int(t),
        root=(WALK_END[0], WALK_END[1], -0.006),
        yaw=0.0,
        foot_l=FOOT_L_STOP,
        foot_r=FOOT_R_STOP,
        hand_l=hand_down(WALK_END, 0.0, 1.0),
        hand_r=hand_down(WALK_END, 0.0, -1.0),
        head=(0.0, -6.0, 0.0),
    )
    pose = _blend(walk_end, final, u, int(t))
    pose.yaw = yaw
    # 회전 중 왼발을 살짝 들어 피벗임을 보이게 한다.
    pivot_lift = 0.035 * math.sin(math.pi * u)
    pose.foot_l = (pose.foot_l[0], pose.foot_l[1], pose.foot_l[2] + pivot_lift)
    pose.head = (lerp(2.0, 0.0, u), lerp(2.5, -6.0, u), 0.0)
    return pose


def neutral_stance(t: float) -> FramePose:
    return FramePose(
        frame=int(t),
        root=(WALK_END[0], WALK_END[1], -0.006),
        yaw=0.0,
        foot_l=FOOT_L_STOP,
        foot_r=FOOT_R_STOP,
        hand_l=hand_down(WALK_END, 0.0, 1.0),
        hand_r=hand_down(WALK_END, 0.0, -1.0),
        head=(0.0, -6.0, 0.0),
    )


def _wave_phase(t: float) -> float:
    u = (t - RAISE_END_F) / (WAVE_END_F - RAISE_END_F)
    return 2.0 * math.pi * 2.0 * u        # 2회 흔들기


def wave_hand(t: float) -> tuple:
    phase = _wave_phase(t)
    side = WAVE_SIDE + WAVE_AMP * math.sin(phase)
    z = WAVE_Z + 0.02 * math.cos(phase)
    return body_to_world(WALK_END, 0.0, side, WAVE_FWD, z)


def pose_raise(t: float) -> FramePose:
    u = smoothstep((t - TURN_END_F) / (RAISE_END_F - TURN_END_F))
    base = neutral_stance(t)
    up = body_to_world(WALK_END, 0.0, WAVE_SIDE, WAVE_FWD, WAVE_Z)
    pose = _blend(base, base, u, int(t))
    pose.hand_r = lerp3(base.hand_r, up, u)
    # 손목은 흔들기 시작 위상(0도)까지 전완을 따라간다.
    pose.head = (lerp(0.0, -2.0, u), lerp(-6.0, -3.0, u), lerp(0.0, -3.0, u))
    pose.root = (base.root[0], base.root[1], base.root[2] + 0.004 * u)
    return pose


def pose_wave(t: float) -> FramePose:
    pose = neutral_stance(t)
    pose.hand_r = wave_hand(t)
    sway = math.sin(_wave_phase(t))
    if t < WAVE_END_F:
        pose.hand_r_rot = (0.0, 0.0, 20.0 * sway)
    pose.root = (pose.root[0], pose.root[1], pose.root[2] + 0.004 + 0.003 * sway)
    pose.head = (-2.0, -3.0 + 1.5 * sway, -6.0)
    pose.hand_l = body_to_world(WALK_END, 0.0, HAND_SIDE, 0.0, HAND_Z - 0.01)
    return pose


def pose_settle(t: float) -> FramePose:
    u = smoothstep((t - WAVE_END_F) / (SETTLE_END_F - WAVE_END_F))
    start = pose_wave(WAVE_END_F)
    end = neutral_stance(t)
    pose = _blend(start, end, u, int(t))
    pose.head = (lerp(-2.0, 0.0, u), lerp(-3.0, 0.0, u), lerp(-6.0, 0.0, u))
    return pose


def pose_at(frame: int) -> FramePose:
    t = float(frame)
    if t <= WALK_START_F:
        return pose_idle(t)
    if t <= WALK_END_F:
        return pose_walk(t)
    if t <= TURN_END_F:
        return pose_turn(t)
    if t <= RAISE_END_F:
        return pose_raise(t)
    if t <= WAVE_END_F:
        return pose_wave(t)
    return pose_settle(t)


def build_shot() -> list[FramePose]:
    return [pose_at(f) for f in range(1, FRAME_END + 1)]
