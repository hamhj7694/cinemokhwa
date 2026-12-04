# M-C 모션 전략 비교 준비 (MCV-10)

> 2026-12-04 / 상태: `prepared_not_run`. 공정 비교 계약과 후보 검증만 정리했다.
> **에셋 추가 다운로드·설치·외부 서비스 사용 전 오너 승인 필요.** 이 문서만으로 비교 결과를 주장하지 않는다.

## 1. 목적

동일 샷에서 ① 기존 모션 재사용/리타기팅 ② AI 생성 모션 ③ 수동/절차적 키프레임 ④ 혼합을 비교해, M-C의 **기본 제작 전략**을 오너가 결정할 근거를 만든다.

-기준(baseline): [MCV-02 1차 파일럿](MC_3D_ANIMATION_VALIDATION.md#81-실행-기록--mcv-02--mcv-04-2026-12-03) — Rain v4, 코드 키프레임, 108f, 24fps, 1280x720, EEVEE 48 samples, 122.4초.
- 비교 대상은 **모션 제작 전략**이다. 캐릭터/조명/카메라/해상도/fps/길이를 바꾸면 공정하지 않다.

## 2. 비교 샷 계약 (동일 조건)

| 항목 | 고정값 |
|---|---|
| 길이 / fps | 108프레임 / 24fps (4.5초) |
| 해상도 / 엔진 | 1280x720 / BLENDER_EEVEE 48 samples |
| 캐릭터 | 원칙적으로 Rain v4 동일 인스턴스. 리타기팅 후보는 별도 A/B로 명시 |
| 씬 | `build_pilot.py`의 바닥·백드롭·조명 4점·40mm 슬로우 돌리인 그대로 |
| 동작 비트 | 걷기(1–61) → 정지·회전(62–73) → 오른손 흔들기(74–102) → 정착(103–108) |
| 모션 입력 | 각 전략의 결과를 `FramePose` 계약(월드 루트/양발/양손/머리)으로 변환 |
| 렌더/검증 | `build_pilot.py` → `render_check.py`, 동일 manifest 필드 |

## 3. 후보와 승인 게이트

| 전략 | 후보 | 공식 확인 사실 | 로컬 상태 | 다음 행동 |
|---|---|---|---|---|
| 기존 모션 재사용 | Quaternius Universal Animation Library + Universal Base Characters | 공식 페이지: 120+ 애니메이션, 휴머노이드 리그, CC0. 단 **무료 티어는 일부**, `.blend` Source는 유료 티어 | `not_downloaded` | 오너가 무료 티어 범위/구매 여부 결정 |
| 기존 모션 재사용(보조) | Kenney Animated Characters Protagonists | 공식 페이지: CC0, 10 assets, animated (2026-11-30 갱신) | `not_downloaded` | 다운로드 승인 후 포맷·리그 실측 |
| AI 생성 모션 | Motion Diffusion Model 등 | 연구 코드 공개, 가중치/데이터 약관 별도, 품질·재현성 미검증 | `not_downloaded` | 오너가 외부 모델 사용 승인 시에만 시도 |
| 수동/절차적 | `tools/mc3d/motion.py` | 이미 108f 구현·기술 검증 완료 | `done_technical` | baseline으로 유지 |
| 혼합 | 재사용 클립 + 수동 보정 | 미실시 | `not_run` | 위 후보 확보 후 블렌딩 |

> Mixamo는 Adobe 서버 업로드가 필요해 “로컬 우선” 원칙상 제외한다.
> Hunyuan3D는 국내 라이선스 제외, TRELLIS.2는 24GB VRAM 요구로 이 비교에서 제외한다.

## 4. 측정표 (실측 전 `null`)

| 지표 | 수동/절차(baseline) | 재사용 | AI | 혼합 | 측정 방법 |
|---|---:|---:|---:|---:|---|
| 준비·제작 시간 | 122.4s(렌더 포함) | `null` | `null` | `null` | 시작~최종 MP4 wall clock |
| 모션 제작 시간 | `null` | `null` | `null` | `null` | 씬 조립 제외, 순 제작 시간 |
| 수정 횟수 | `null` | `null` | `null` | `null` | 요청→재렌더 이력 |
| 렌더 시간 | 79.8s | `null` | `null` | `null` | `build_report.json.elapsed_s` |
| 프레임 무결성 | 108/108 | `null` | `null` | `null` | `render_check.py` |
| IK 잔차 | ≤2.0mm | `null` | `null` | `null` | `build_report.json.animation` |
| 접지 미끄러짐 | 0.000mm | `null` | `null` | `null` | `tests/test_mc3d_motion.py` 또는 리타기팅 본 좌표 |
| 발/손 도달 오차 | 실측 로그 참조 | `null` | `null` | `null` | 목표 IK vs 실제 본 좌표 |
| 품질(육안 5점) | `null` | `null` | `null` | `null` | 사용자 MCV-12 |
| 실패 유형 | 없음 | `null` | `null` | `null` | 관통/꺾임/root 드리프트/프레임 튐 |

`null`은 **미측정**을 뜻하며 0이나 합격이 아니다.

## 5. 실행 순서 (승인 후)

1. 오너가 다운로드/구매/외부 모델 사용 여부를 결정한다.
2. 후보 자산의 라이선스 원문·해시·용량·포맷·본 구조를 `tools/mc3d/ASSETS.md`에 등록한다.
3. 각 전략의 모션을 `FramePose`로 변환하는 어댑터를 만든다(새 전략마다 별도 파일).
4. 동일 씬 계약으로 각각 렌더하고 `render_check.py`를 실행한다.
5. 표를 채우고 사용자 육안 점수(MCV-12)를 받아 오너가 기본 전략을 결정한다.

## 6. 비교의 공정성 한계

- AI 모델/seed/가중치 버전이 다르면 결과 일반화가 어렵다. **한 번 잘 나온 결과**를평균으로 쓰지 않는다.
- 재사용 클립의 체형·리그가 다르면 리타기팅 오차가 전략 자체의 품질이 아니라 자산 차이일 수 있다.
- 시간 측정은 환경(CPU/GPU, EEVEE 캐시)에 따라 달라지므로 동일 머신에서 순차 실행한다.
- 육안 점수는 사용자가 실제 24fps 영상을 본 뒤에만 기록한다.

## 7. 현재 결론

비교 **준비만 완료**다. 어떤 전략도 우승으로 확정하지 않는다. 다음 행동은 오너의 에셋/외부 서비스 승인과 MCV-12 육안 verdict다.
