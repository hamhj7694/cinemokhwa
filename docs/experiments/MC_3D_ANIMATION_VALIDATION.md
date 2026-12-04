# M-C 3D 애니메이션 검증·실험 설계

> 2026-12-03 / **테스트 설계 + 1차 파일럿 실행 기록.**
> 대상: [M-C 상세 기술 기획](../specs/MC_3D_ANIMATION_PIPELINE.md) · [H-036](../P2_ROADMAP.md) · [공통 테스트 계층](../P2_TEST_PLAN.md) · [수용 검증](VIBE_DIRECTOR_ACCEPTANCE.md).
>
> 상태: **부분 실행.** MCV-02/MCV-04의 기술 검증은 `done_technical`(108f MP4 렌더 완료). **MCV-12 육안 수용은 아직 `not_run`** — 실제 영상을 사람이 보고 판정해야 한다. MCV-03/05~11은 `not_run`이다. 이 문서의 수치 기준은 **초기 가설**이며, 파일럿 후 보정한다.

## 1. 검증 원칙

1. **육안 승인과 자동 통과 분리:** 프레임 누락·길이·fps 자동 검사가 통과해도 사용자가 24fps 실제 영상을 보고 `accepted_visual` 하기 전에는 완료가 아니다.
2. **같은 조건 비교:** 모션 전략·도구 비교 시 캐릭터, 카메라, 길이, 해상도, fps, 평가 기준을 가능한 동일하게 둔다.
3. **미실측은 미실측:** VRAM·wall-clock·품질 점수는 실제 실행 없이 채우지 않는다(`null`).
4. **증거 보존:** 원본 클립, 프레임, manifest, 로그, 실패 원인, 사용자 판정을 저장한다. 개인 미디어·모델 가중치는 Git에 올리지 않는다.
5. **부분 성공 금지:** “정지 레이아웃 렌더 성공”, “프리뷰 성공”, “proxy 렌더 성공”을 M-C E2E 성공으로 확대 해석하지 않는다.
6. **수정 범위 검증:** 자연어 수정은 “바뀐 것”뿐 아니라 “바뀌지 않아야 할 것이 유지됐는지”를 함께 본다.

## 2. 사전 조건

| 항목 | 요구 | 현재 |
|---|---|---|
| Blender | 4.x LTS 계열, 정확한 버전 고정 | ✅ 5.2.5 LTS **포터블 ZIP**(설치 없음), SHA256 검증 |
| 렌더 엔진 | EEVEE(반복) + 선택적 Cycles(최종) | ✅ EEVEE 48 samples 실측. Cycles 미실행 |
| 캐릭터 | 이미 리깅된 휴머노이드 1종, 권리 확인 | ✅ Rain v4 (CC-BY 4.0), `.blend` 해시 기록 |
| 리그 | 본 매핑·IK/FK·가중치·변형 테스트 가능 | ✅ 본 2,166(DEF 392), IK 컨트롤 실측 |
| 모션 | 재사용 클립 또는 수동 키프레임 최소 1세트 | ✅ 코드 키프레임 108f(`tools/mc3d/motion.py`). 재사용 클립은 없음 |
| 소품 | 컵 등 접촉 가능한 간단 소품 1종 | ❌ 이번 패스 미포함 |
| 공간 | 평평한 바닥/간단 배경, 조명 프리셋 | ✅ 바닥+백드롭+4점 조명 |
| GPU | RTX 3070 8GB (현 환경) | ✅ 720p EEVEE 렌더 완료 |
| 산출물 경로 | `work/<run_id>/mc/...` (Git 제외) | `work/mc3d/pilot/` |

> 캐릭터·모션·소품은 **사용 권한이 확인된 것만** 사용한다. 출처·라이선스·해시를 `asset_registry`에 기록한다.

## 3. 테스트 자산

| ID | 자산 | 요구 | 비고 |
|---|---|---|---|
| A1 | 휴머노이드 캐릭터 | 리깅 완료, 의상 1종, 표정 본 선택 | 파일럿 1순위 |
| A2 | 걷기 클립 | 루프 가능, root motion 유/무 명시 | M-C-02 |
| A3 | 정지/손 흔들기 클립 | 상체 동작 | M-C-02 |
| A4 | 컵 소품 | 손에 붙일 수 있는 크기·스케일 | M-C-03 |
| A5 | 공간/조명 | 바닥·배경·키/필 라이트 | 전 단계 |
| A6 | 카메라 프리셋 | 고정/돌리/팬 | M-C-02/04 |

## 4. 테스트 매트릭스

| ID | 단계 | 목적 | 필수 산출 | 판정 분리 |
|---|---|---|---|---|
| MCV-01 | M-C-01 | 자산·리그 무결성 | 본 목록, 가중치 검사, 변형 포즈 이미지 | 기술 |
| MCV-02 | M-C-02 | 걷기→정지→손 흔들기 3~5초 | MP4, 프레임, manifest | 기술+육안 |
| MCV-03 | M-C-02 | 리타기팅 정확성 | 소스/타깃 본 매핑, 방향/스케일 | 기술+육안 |
| MCV-04 | M-C-02 | 발 접촉·root motion | 접촉 프레임, 이동 거리 | 기술+육안 |
| MCV-05 | M-C-03 | 컵 잡기·접촉 | 접촉 구간 프레임, 관통 검사 | 기술+육안 |
| MCV-06 | M-C-03 | 무게중심·소품 무게 | 들기/내려놓기 타이밍 | 육안 |
| MCV-07 | M-C-03 | 최소 표정/시선 | 표정 키, 렌더 프레임 | 육안 |
| MCV-08 | M-C-04 | “더 빠르게” 수정 | 전/후 클립, diff, 재렌더 수 | 기술+육안 |
| MCV-09 | M-C-04 | “오른손으로”/“카메라 가까이” | 변경 범위 기록, 롤백 | 기술+육안 |
| MCV-10 | M-C-05 | 모션 전략 4종 비교 | 비교표, 시간/품질 | 기술+육안 |
| MCV-11 | M-C-05 | 재현성 | 동일 설정 2회 실행 비교 | 기술 |
| MCV-12 | 전 단계 | 24fps 육안 수용 | 사용자 verdict | 육안 |

## 5. 핵심 테스트 상세

### MCV-01 — 자산·리그 무결성

- **설정:** A1을 빈 씬에 import, 단위/축/스케일 확인.
- **자동 검사:** 본 수, 부모 관계, 가중치 정규화(합≈1), 누락 매핑, 비정상 스케일.
- **변형 테스트:** 팔 90° 올리기, 깊은 스쿼트, 목 좌우 회전, 손가락 굽힘.
- **실패:** 메시 찢어짐, 관통, 본 누락, 축 변환 오류.
- **증거:** 변형 포즈 스크린샷/프레임, 본 매핑 표.

### MCV-02 — 최소 애니메이션 파일럿 (H-036 핵심)

- **설정:** A1 + A2 + A3 + A5 + A6. 3~5초, 24fps, 1샷.
- **동작 비트:** 0.0~1.5s 걷기, 1.5~2.2s 감속·정지, 2.2~4.0s 오른손 흔들기, 마지막 여유.
- **자동 검사:** 출력 프레임 수 = 길이×fps, 누락/중복 프레임, fps 메타, 파일 재생 가능, manifest 필드.
- **육안 검사:** 걷기 리듬, 정지 시 무게중심, 손 흔들기 자연스러움, 카메라 구도, 캐릭터 정체성.
- **합격:** 자동 검사 통과 + 사용자 `accepted_visual`.
- **실패:** 발 미끄러짐이 명확, 팔/손 꺾임, 프레임 드롭, 카메라 흔들림, 캐릭터 변형.

### MCV-03 — 리타기팅

- **설정:** 서로 다른 리그(소스/타깃) 또는 본 이름이 다른 클립 1개.
- **검사:** 본 매핑 누락, 회전 축 반전, 스케일 차이, 손/발 끝 위치 오차.
- **합격:** 주요 관절 방향이 맞고, 누락 본이 문서화되며, 육안으로 동작 의도가 유지됨.
- **실패:** 팔이 반대로 꺾임, root가 회전, 발이 바닥을 뚫음.

### MCV-04 — 발 접촉·root motion

- **설정:** 걷기 클립을 고정 카메라/이동 카메라 각각.
- **자동(가능 시):** 발 끝 월드 좌표의 접지 구간 이동량, root 이동 거리.
- **육안:** 발이 미끄러지는지, 이동 속도와 보폭이 맞는지.
- **합격:** 허용 범위 내 미끄러짐, 방향 일관, 카메라와 이동 혼동 없음.
- **비고:** 자동 지표는 보조이며, 접지 판정 임계값은 파일럿 후 확정.

### MCV-05 — 컵 잡기·접촉

- **설정:** A4를 테이블 위에 두고, 접근→잡기→들기→마시기→내려놓기.
- **자동:** 손-소품 거리, 관통 프레임, 소품이 손을 따라가는 구간.
- **육안:** 잡는 순간 손가락/손목, 컵 중심, 팔꿈치, 시선.
- **합격:** 접촉 구간에서 소품이 손에 붙어 보이고, 관통/미끄러짐이 눈에 띄지 않음.
- **실패:** 컵이 손을 통과, 손이 컵을 놓침, 무게감 없이 붕 떠 보임.

### MCV-06 — 무게중심·소품 무게

- **설정:** 같은 동작을 빠르게/느리게, 빈 컵/무거운 컵 설정으로 비교.
- **육안:** 들기 전 준비 동작, 몸통 기울기, 내려놓을 때 감속.
- **합격:** 무게감이 연출 의도와 맞고, 발/골반이 안정적.
- **실패:** 무게와 무관하게 같은 속도, 몸이 뜨거나 흔들림.

### MCV-07 — 최소 표정/시선

- **설정:** 손 흔들기 또는 컵을 들 때 미소/시선 1개.
- **검사:** 표정 키 적용, 얼굴 변형 품질, 시선 방향.
- **합격:** 표정이 과장/붕괴 없이 의도 전달, 눈/입 주변 변형 자연스러움.
- **실패:** 얼굴 찢어짐, 눈이 따로 놂, 표정이 프레임마다 튐.

### MCV-08 — “더 빠르게” 수정

- **설정:** MCV-02 승인 클립에서 동작 속도만 1.2~1.5배로 변경.
- **검사:** 변경 범위가 모션 타이밍에 국한되는지, 카메라·배경·캐릭터 유지, 재렌더 프레임 수.
- **합격:** 의도한 범위만 변경, 원본 보존, 롤백 가능, 사용자 확인.
- **실패:** 카메라/배경까지 재생성, 다른 샷 변경, 원본 덮어쓰기.

### MCV-09 — 손 교체/카메라 수정

- **설정:** “오른손으로”와 “카메라 가까이”를 각각 독립 적용.
- **검사:** 손/소품 IK 재설정, 카메라만 변경 시 캐릭터 애니메이션 유지, 변경 diff.
- **합격:** 요청 범위만 변경, 접촉 재검증 통과, 사용자 확인.
- **실패:** 손 교체 후 소품 관통, 카메라 수정이 캐릭터 동작을 바꿈.

### MCV-10 — 모션 전략 비교

- **설정:** 동일 샷을 ① 재사용 모션 ② AI 생성 ③ 수동 키프레임 ④ 혼합으로 제작.
- **측정:** 제작 시간, 수정 횟수, 렌더 시간, 품질(육안), 실패 유형.
- **합격:** 4종 모두 같은 기준으로 기록되고, 오너가 기본 전략을 결정.
- **주의:** AI 모델/seed 차이는 공정성 한계로 명시. “한 번 잘 나온 결과”를 평균으로 일반화하지 않는다. 비교 계약과 후보 게이트: [MC_3D_MOTION_STRATEGY_COMPARISON](MC_3D_MOTION_STRATEGY_COMPARISON.md).

### MCV-11 — 재현성

- **설정:** 동일 manifest로 2회 렌더.
- **검사:** 프레임 수, 해상도, fps, 파일 해시(또는 프레임 차이), 렌더 시간 편차.
- **합격:** 결과가 동일하거나 차이가 원인과 함께 설명됨.
- **실패:** 설정 없이 결과만 다름, seed/버전 미기록.

### MCV-12 — 24fps 육안 수용

- **방법:** 사용자가 실제 24fps MP4를 처음부터 끝까지 본다. 스틸 이미지/contact sheet만으로 대체하지 않는다.
- **질문:** 같은 인물인가? 동작이 자연스러운가? 접촉/무게가 맞는가? 카메라가 의도와 맞는가? 다시 보고 싶은가?
- **합격:** `human_review.verdict=accepted_visual` + 근거.
- **실패:** `needs_review`/`failed` + 구체적 결함.
- **파일럿 검수 양식**은 [MCV-12 육안 체크리스트와 verdict 템플릿](MC_3D_VISUAL_REVIEW.md)을 사용한다.

## 6. 지표 정의 (초기 가설, 파일럿 후 보정)

| 지표 | 정의 | 측정 | 초기 목표 |
|---|---|---|---|
| `frame_integrity` | 출력 프레임 수/누락/중복 | 파일 검사 | 100% |
| `fps_metadata` | 컨테이너·manifest fps 일치 | ffprobe/메타 | 24fps |
| `root_drift` | 시작/끝 root 위치와 의도 이동의 차이 | 본 월드 좌표 | 육안 허용 |
| `foot_slide` | 접지 구간 발 끝 이동량 | 프레임 샘플 | 육안 허용 |
| `contact_gap` | 손-소품 최소 거리 | 본/오브젝트 거리 | 관통 0 목표 |
| `joint_limit_violation` | 비정상 관절 회전/꺾임 | 리그 규칙 | 0 목표 |
| `identity_consistency` | 샷 내 얼굴/의상 유지 | 육안 | 합격 |
| `motion_naturalness` | 동작 자연스러움 | 육안 5점 | 파일럿 후 |
| `render_wall_clock` | 최종 렌더 소요 | 실측 | 미정 |
| `peak_vram` | 피크 VRAM | 실측(가능 시) | 8GB 내 |
| `edit_scope_accuracy` | 변경 의도 범위 일치 | diff/육안 | 합격 |
| `reproducibility` | 동일 설정 결과 일치 | 2회 비교 | 동일/설명 가능 |

> 위 수치는 **성공 보장이 아니라 측정 항목**이다. 파일럿 전에 오너와 임계값을 확정하고, 측정하지 않으면 `null`로 둔다.

## 7. 실행 절차

```text
1. 오너 승인: 파일럿 자산·Blender 버전·렌더 엔진·범위
2. A1/A2/A3/A4/A5/A6 준비, 출처·라이선스·해시 등록
3. MCV-01 리그 무결성 → 실패 시 자산 교체/보정
4. MCV-02 최소 애니메이션 → 자동 검사 → 육안
5. MCV-03/04 리타기팅·접촉 보정
6. MCV-05/06/07 소품·무게·표정
7. MCV-08/09 자연어 수정
8. MCV-10/11 전략 비교·재현성
9. MCV-12 최종 육안 수용
10. 결과·실패·비용 기록, 다음 단계/중단 결정
```

각 단계 실패 시 **다음 단계로 넘어가지 않는다.** 자산 문제/도구 문제/연출 문제/렌더 문제를 분리해 기록한다.

## 8. 기록 템플릿

```text
experiment_id:
date (Asia/Seoul):
ticket: H-036 / M-C-0N
goal:
assets (id, hash, license, provenance):
blender_version / addons / render_engine:
character_rig_profile:
motion_source (type, ref, license):
prompt / director_interpretation:
scene / camera / lighting:
duration_sec / fps / resolution / frame_range:
settings (samples, color management, seed):
run_dir:
outputs (mp4, frames, manifest, logs):
auto_checks (frame_integrity, fps, contact, root):
wall_clock / peak_vram / failures:
human_review (who, when, verdict, notes):
defects:
verdict: not_run | blocked | done_technical | needs_review | accepted_visual | failed
next_action:
```

### 8.1 실행 기록 — MCV-02 / MCV-04 (2026-12-03)

```text
experiment_id: MCV-02-pilot-rain-v4
date (Asia/Seoul): 2026-12-03
ticket: H-036 / M-C-02
goal: 걷기→정지→회전→손 흔들기 4.5초 1샷을 최종 3D(EEVEE)로 렌더
assets (id, hash, license, provenance):
  - Rain v4 .blend, sha256 b146bdfe…32784d, 67,313,509 B, CC-BY 4.0, Blender Studio
  - Blender 5.2.5 LTS Windows x64 ZIP, sha256 1fad54a6…b6bb29a, GPL-2.0-or-later
  - 전체 목록: tools/mc3d/ASSETS.md
blender_version / addons / render_engine: 5.2.5 LTS / 애드온 없음 / BLENDER_EEVEE
character_rig_profile: RIG-rain, 본 2,166(DEF 392), 메시 20, IK-Foot/Hand·FK-Head, 키 1.68m
motion_source (type, ref, license): 절차적 키프레임(tools/mc3d/motion.py). 재사용 클립/AI 모션 아님
prompt / director_interpretation: 없음(고정 샷 스펙)
scene / camera / lighting: 바닥+백드롭, area 4점(키/필/림/탑), 40mm, 108f 동안 슬로우 돌리인
duration_sec / fps / resolution / frame_range: 4.5s / 24 / 1280x720 / 1–108
settings (samples, color management, seed): EEVEE 48 samples, AgX Medium High Contrast, exposure +0.15
run_dir: work/mc3d/pilot (Git 제외)
outputs (mp4, frames, manifest, logs): mc3d_pilot_walk_stop_wave.mp4 (576,151 B),
  stills/frame_008,034,068,094.png, contact_sheet.png, build_report.json, render_check.json
auto_checks (frame_integrity, fps, contact, root):
  - mp4: 24.0fps / 108f / 1280x720 / 중복 프레임 0
  - 실루엣(별도 matte 패스): 108/108 단일 연결 성분, 화면 가장자리 접촉 0
  - IK 잔차: 발 2.0mm, 손 2.0mm (반복 보정 후)
  - 모션 스펙(오프라인): 접지 중 발 미끄러짐 0.000mm, 루트 이동 1.787m, 회전 73.3°→0°
  - 밝기: luma 55.4–56.6, p99 213.9 (하이라이트 클리핑 없음)
wall_clock / peak_vram / failures:
  - 전체 122.4s (영상 79.8s = 0.74s/frame, 스틸 4장 9.7s). peak VRAM 미계측
  - 실패/수정 1: Blender 5.x는 image_settings.media_type=VIDEO를 먼저 설정해야 FFMPEG 사용 가능
  - 실패/수정 2: 정지 후 최종 스탠스로 발을 블렌딩하면 접지가 미끄러짐(유사 접지점 17개)
    → 멈춘 발 위치를 고정(FOOT_L_STOP/R_STOP)해 해결
human_review (who, when, verdict, notes): **미실시** — MCV-12 별도
defects: 소품·표정·리타기팅 없음, 회전 시 오른발 피벗 트위스트 육안 미검증,
  Cycles 최종 품질 미실행, 단일 클립
verdict: done_technical
next_action: 사용자 24fps 육안 검수(MCV-12) → MCV-03 리타기팅, MCV-05 소품
```

## 9. H-036 및 상위 티켓 연결

| 연결 | 내용 |
|---|---|
| **H-036** | MCV-02가 최소 독립 파일럿의 핵심. 3~5초 카메라+캐릭터 rig/물체 모션+최종 3D 렌더 |
| **M-C-02~05** | MCV-02~11을 단계별로 매핑 |
| **H-037** | M-C가 M-A/M-B/T0/음성/화풍/편집/캐시 범위를 침범하지 않았는지 회귀 확인 |
| **H-038** | M-C 결과를 포함한 모드 선택·감독 설명 UX 검증 |
| **H-034** | M-C capability/route 계약과 `blocked/unsupported` 반환 확인 |
| **VIBE_DIRECTOR_ACCEPTANCE** | VM-C(3D 최소 샷), VD-02/03/12(모드 선택·제약)와 연결 |

## 10. 현재 상태와 다음 행동

| 항목 | 상태 | 다음 |
|---|---|---|
| MCV-01 리그 무결성 | 부분 — 본/메시/IK 구조 실측 완료, 변형 테스트 세트는 미실시 | 90° 팔·스쿼트·목 회전 변형 프레임 |
| MCV-02 최소 파일럿 | **done_technical** — 108f MP4 렌더·기술 검사 통과 | 사용자 육안(MCV-12) |
| MCV-03 리타기팅 | `not_run` | 다른 리그/클립 1개 |
| MCV-04 접지·root | 부분 — 코드 스펙 0.000mm·루트 1.787m, 영상 실루엣 접지 안정 | 육안 리듬 판정 |
| MCV-05~07 소품·무게·표정 | `not_run` | 컵 소품·표정 1개 |
| MCV-08/09 자연어 수정 | `not_run` | M-C-04 |
| MCV-10/11 전략 비교·재현성 | `not_run` | [비교 준비 완료](../experiments/MC_3D_MOTION_STRATEGY_COMPARISON.md), 에셋 승인 후 실행 |
| MCV-12 육안 수용 | `not_run` | 24fps MP4 처음부터 끝까지 시청 |

| 남은 차단 | 영향 | 해제 조건 |
|---|---|---|
| 육안 판정 | `accepted_visual` 불가 | 사용자가 MP4 시청 후 verdict |
| 소품·표정 자산 | MCV-05/07 불가 | CC0/자체 컵, 표정 키 |
| 리타기팅 대상 리그 | MCV-03 불가 | 두 번째 리그/클립 |
| peak VRAM | 성능 지표 `null` | nvidia-smi 또는 Blender 통계 |
| Cycles 최종 품질 | 최종 품질 비교 불가 | Cycles 1샷 렌더 |

**다음 행동:** ① 사용자가 `work/mc3d/pilot/mc3d_pilot_walk_stop_wave.mp4`를 24fps로 시청해 MCV-12 verdict를 기록한다. ② 통과 시 MCV-03(리타기팅)과 MCV-05(컵)로 진행한다. ③ 보류 시 결함(발 미끄러짐/팔 꺾임/카메라/조명)을 분류해 해당 단계만 재실행한다. 이 문서는 육안 verdict 전까지 “검증 완료”가 아니다.

## 11. 비목표

- 이 문서만으로 M-C 품질·성능·라이선스를 승인하지 않는다.
- Blender 프리뷰/정적 레이아웃/프록시 렌더를 M-C 최종 품질로 간주하지 않는다.
- AI 모션/자동 리깅/3D 생성 모델의 일반 성능을 보증하지 않는다.
- 다인 장면, 복잡한 전투/군중, 정밀 립싱크, 실시간 렌더는 이번 파일럿 범위가 아니다.
