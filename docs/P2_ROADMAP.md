# P2 단계별 구현 로드맵과 실행 티켓 — v0.1

> 2026-11-26. 이 문서는 **구현 작업 설계**이지 착수·완료 보고가 아니다. 과거 `docs/TASKS.md`의 P0~P7(그중 P2=음성·자막)과 구분하기 위해 신규 단계는 **H0~H6**, 티켓은 **H-###**을 사용한다.
> 신규 코드 착수는 프로젝트 오너가 승인한 티켓에 한정(D39); 이번 문서 정비 자체가 전체 코드 구현 승인은 아니다.

## 전체 의존 그래프
```text
H0 [기획·문서 정리] ✅ (이번 문서 기준선)
        ↓
H1 [계약·fixture·검증 뼈대]
        ↓
    ┌───┴─────────────────┐
    ↓                     ↓
H2-A [Blender 시간축]   H2-B [외형/참조 자산]
    │                     │
    └─────────┬───────────┘
              ↓
H3 [LTX 가이드 연결 + 단일 샷 E2E + 육안 게이트]
              ↓
H4 [다객체/프레임 앵커] → H5 [다샷/연결/속도] → H6 [API·UI/음성/복수 화풍]
```
**병렬화의 조건:** H1 스키마/계약 테스트 완료 후 H2-A와 H2-B는 병렬 개발 가능. **GPU 연산은 12GB 단일 장비에서 여전히 직렬 실행**. `cli.py`·공용 스키마 수정은 통합 담당 단독.

## 역할 구분
- **PO/Architect (A0):** 제품 목표·범위·ADR·승인·위험 수용. 중요한 UX/품질과 마일스톤의 최종 결정.
- **Integration/Contracts (A1):** schema, manifest, CLI/오케스트레이션, 단계 통합.
- **Blender/Geometry (A2):** 결정론적 3D 씬·시간축 애니메이션·depth/seg/pose/bbox/camera 출력.
- **Appearance/Identity (A3):** 레퍼런스 권리/등록, 이미지 모델, 얼굴 일관성, 사진 앵커.
- **Video/Inference (A4):** ComfyUI-LTX 워크플로, 프레임 가이드, 메모리/성능, 영상.
- **QA/Evaluation (A5):** 계약/단위/통합/성능/시각 리뷰 규격과 검증 자동화.
- **UI/Experience (A6):** 사용자 플로우, 웹/API, UX. H3 이후부터 본격 작업.
> 이는 **추후 AI 에이전트/개발자에 배정할 논리적 역할**이다. 현재 여러 에이전트가 이미 동시 작업 중이라는 뜻이 아니다.

## 티켓 백로그 (각 티켓 = 한 개 PR, 필요한 경우 더 작은 PR로 분해)

| 티켓 | 단계·주 책임 | 파일 소유권(주요 경로) | 선행 | 완료 정의(DoD) | 상태 |
|---|---|---|---|---|---|
| H-001 | H0 A0 기획 정비 | `docs/P2_*.md`, `AGENTS.md` | 없음 | 문서 상호 링크/구현-계획 구분/기준선 게시 | 문서 작업 |
| H-002 | H1 A1 계약 v1 동결 | `engine/p2_contracts.py`, `tests/test_p2_contracts.py` | H-001 + H-021 정책 제안 | 4개 주요 JSON 정형/거부 테스트, `previs_policy` / guide channel 포함 fake fixture | 미착수 |
| H-003 | H1 A1 오케스트레이션 뼈대 | `engine/p2_pipeline.py`, `tests/test_p2_resume.py` | H-002 | GPU 없이 stage DAG/cache/partial resume 동작 | 미착수 |
| H-004 | H2-A A2 Blender **coarse 프리비즈** | `engine/previs.py`, `tests/test_p2_previs.py` | H-002 + H-021 | 복잡한 rig 없이 root/camera 시간축 3~5초 + clean RGB/tracks, debug 분리, ID·프레임 정합성 | 미착수 |
| H-005 | H2-A A2 geometry 패스 | `engine/previs.py`(동일 영역, H-004 후), `tests/test_p2_previs.py` | H-004 | depth/seg + 2D bbox/카메라 스펙과 프레임 정합성. pose 미지원이면 null 명시 | 미착수 |
| H-006 | H2-B A3 자산 레지스트리 | `engine/asset_bank.py`, `tests/test_p2_assets.py` | H-002 | 외형 참조별 entity_id, 경로·해시·출처/승인, 부족 시 후속 차단 | 미착수 |
| H-007 | H2-B A3 이미지 앵커 어댑터 | `engine/photo.py` 및 별도 P2 어댑터 | H-006 + H-004 fixture | 동일 참조/구도 입력, 후보선택 메타/육안 보류, Krea2 1회 실측 | 미착수 |
| H-008 | H2-B A3 얼굴 게이트 | `engine/facegate.py`, `tests/test_p2_facegate.py` | H-006 | 얼굴 없거나 점수 낮음=needs_review, 역치 초과도 육안 미승인 | 미착수 |
| H-009 | H3 A4 LTX **sparse RGB anchor** A/B | `engine/animate.py`, `tests/test_p2_animate.py` | H-002 + H-004 fixture | 동일 seed/첫 실사 프레임 guide 무/유 비교; source/applied 인덱스·proxy leakage 기록. IC-LoRA는 별도 연구 | 미착수 |
| H-010 | H3 A5 공간·시간·화질 평가 | `engine/p2_verify.py`, `tests/test_p2_verify.py` | H-005 + H-008 | 얼굴·bbox 중심 이동·깜빡임·길이 측정, false PASS 방지 | 미착수 |
| H-011 | H3 A1 실제 CLI 연결 | `cli.py` (단독 소유), `engine/p2_pipeline.py` | H-003,005,007,008,009,010 + **H-022 결과 검토** | 5초 단일 샷, 승인된 profile/channel만 실행, manifest/evaluation 및 실패 처리 | 미착수 |
| H-012 | H3 A0+A5 사람 육안 pilot | `docs/WORKLOG.md`, 평가 결과(로컬) | H-011 | reference/guide/output 대조, PASS/FAIL 근거·영상 프레임/조건 기록 | 미착수 |
| H-013 | H3 A4 성능/VRAM 최적화 | `engine/animate.py`, `docs/WORKLOG.md` | H-012 | 12GB/OOM/5초 성능 실측, Q2·해상도·분할 각각 비교 | 미착수 |
| H-014 | H4 A2+A3 다객체 트랙·참조 | `engine/previs.py`, `asset_bank.py`, 분리 계약 테스트 | H-012 | 2인물 또는 사람+소품 ID 유지, 가림/재등장 검사 | 미착수 |
| H-015 | H4 A4 여러 레퍼런스 조건 비교 | `engine/animate.py` 및 독립 실험 코드 | H-014 | MSR/guide 조건별 회귀·시간·메모리, 설치 전 라이선스 점검 | 미착수 |
| H-016 | H5 A1 다샷/재개/조립 | `engine/p2_pipeline.py`, `assemble.py` 어댑터 | H-012 + H-014 | 2~3샷, 컷/연장/샷 ID 보존, 부분 재생성/타임라인 검증 | 미착수 |
| H-017 | H5 A5 다샷 품질·성능 결정 | `p2_verify.py`, `WORKLOG.md` | H-016 | 기존 P1 기준과 품질/시간 비교, Go/No-Go/방향변경 보고 | 미착수 |
| H-018 | H6 A6 UI/API 계약 | `api/`, `web/` (미존재, 신규 합의 경로) | H-012/017 | 입력·진행·결과·오류 UI와 CLI 동일 계약, 승인된 Mock 기반 | 대기 |
| H-019 | H6 A6+A1 음성/자막 | 신규 `engine/audio.py` 등 | H-017 | 기존 FR-05/06/12와 연결, 시간축 기준 테스트 | 대기 |
| H-020 | H6 A0 화풍/장르 확대 | 이미지·영상 모델 어댑터 | H-017 | 실사 파일럿 통과 후 별도 PRD/라이선스·육안 기준 | 대기 |

## 2026-11-28 Adaptive Previs 추가 티켓 / 핵심 경로 수정

> 과거 H-001~H-020의 원래 범위는 삭제하지 않고 다음 개발 티켓을 더한다. **실제 개발 미착수**.

| 티켓 | 단계·담당 | 목표 | 선행 | DoD | 상태 |
|---|---|---|---|---|---|
| **H-021** | H1 A0+A1+A2 | 샷의 `none/coarse/joint_lite/geometry_rerender` 및 프롬프트/가이드 채널 정책 계약 설계 | H-001 | `previs_policy` fixture 및 dynamic/contact/face 사례의 분기 근거·수동 override 테스트; H-002 스키마와 동기화 | 미착수 |
| **H-022** | H2/H3 A2+A4+A5 | 간단 3D vs 최소 관절 vs 가이드 없는 baseline, **같은 seed/첫 프레임/장면 A/B** | H-002+H-004+H-009 스모크 | 한 샷에서 채널 유효성 확인 후 dynamic/contact/face 실험 기록, 3D 색·캡슐 전이·얼굴/경로/자연스러움/실측 비용 비교; Go/No-Go | 미착수 |
| **H-023** | H4 A2+A5 (조건부) | 접촉 샷에서 효과가 입증된 경우에만 `joint_lite` 실제 경로 및 소품/신체 교차 검증 | H-022 채택 + H-014 | 선별 관절만 표현, contact events·tracks·가림 관계 검증, 단일 샷 회귀 | 보류 |

### 기존 티켓 해석 보완

- **H-002:** `previs_policy`/프로필·가이드 채널/앵커 인덱스·재개 키를 스키마 v1에 포함. 확정 전 테스트 fixture만 사용.
- **H-004:** **coarse 정본부터** root/camera 시간축 3D 애니메이션 구현. full body rig부터 만들지 않는다.
- **H-005:** depth/seg/pose 자체가 필요한지 사용 채널과 실험 필요성으로 결정. 디버그/clean guide 분리.
- **H-007/008:** 얼굴·외형은 3D 디테일이 아니라 승인된 참조 이미지·검증의 책임.
- **H-009:** 단순히 `LTXVAddGuide` 노드 실행 성공이 아니라 가이드 없음 대비 **조건 추종·프록시 전이 평가**. IC-LoRA Layout-to-Render/Motion Control은 현재 자산 설치·호환 미검증으로 **별도 연구 티켓**.
- **H-011/H-012:** H-022의 early Go/No-Go 결과를 검토하고 적용한 프로필/채널만 통합. 실패 시 `prompt_only` 대안으로 돌아가고 범위를 재결정.
- **H6 UI:** 사용자가 샷별 profile을 보고 변경할 수 있도록 하되 실제 검증·승인된 옵션만 노출.

세부 설계 [Adaptive Previs](design/ADAPTIVE_PREVIS.md), 실행 계획 [P2_PREVIS_VALIDATION](experiments/P2_PREVIS_VALIDATION.md).

## 2026-12-03 Vibe Video 확장 티켓 (기획 승인 / 개발 미착수)

> 기존 H-001~H-023 기술 티켓을 보존하고 **추가 계획 작업 H-024~H-031**을 둔다. 영상 엔진 확립 전 웹 전체 구현을 병렬로 시작하지 않는다.

| 티켓 | 담당·단계 | 목표 | 선행 | DoD / 예산 제약 |
|---|---|---|---|---|
| H-024 | A0+A1 H1 | 사용자 느낌·일상어 → 구조화 연출 명세 (의도/제약/추론) | H-001, H-002 협의 | V1~V3 mock 테스트, 원문 보존·과잉 추론 거부 |
| H-025 | A1+A3+A6 H1 | 장면당 1~3개 구도·앵글·연출안, 저비용 콘티 비교 | H-024 + 계약 fixture | 후보 실질 다양성/동일한 사건·인물, 사용자가 1안 선택 |
| H-026 | A1+A0 H1/H3 | 키비주얼/키샷 우선 제작 승인·잠금·버전 캐시 | H-025 | 미승인 영상 렌더 차단, 승인/롤백/다른 샷 보존 |
| H-027 | A1+A4+A5 H5 | 시간 구간 `[start,end)` 분리·재생성/재조립 | H-011 + H-026 | 고른 구간만 새 버전, seam/오디오 QA |
| H-028 | A5+A6+A4 H5+연구 | 공간/객체 mask 지정, 영상 전체에서 추적 | H-027 + H-014 또는 fixture | mask/ID/가림 추적·ROI 외 변형 검사, SAM2 성능 실측 |
| H-029 | A3+A4+A5 H5+연구 | 실제 브랜드 제품 asset 보존·추적·합성 및 선택적 inpainting | H-028 + 승인 에셋 | 로고/상품 모양 fidelity, 가림·그림자·ROI QA; 12GB 실측 |
| H-030 | A6 H6(목업은 H1 가능) | Vibe Director 설명 UI/연출 후보·타임라인·ROI/승인·버전 비교 | H-024~026, 편집 기능은 H-027~029 | 목업→실제 API를 단계별로 연결; 가용 기능만 활성 |
| H-031 | A5 각 단계 | 사용자의 의도·대안 다양성·비파괴 편집 회귀 및 수용 평가 | H-024~030 해당 티켓 | V1~V11 QA + 모델별 실패/성능·육안 분리 |

**필수 해석 변경:** H1은 데이터 스키마와 함께 **사전 기획·연출안·승인 로직 mock**을 포함. H3에서는 키장면 우선 생성 후 사용자가 품질을 승인한 경우에만 나머지 배치 렌더. H5는 시간축 수정 먼저, 공간·객체 수정은 연구 게이트로 분리. H6의 웹 UI 전체 구현을 H1과 혼동하지 않는다.

기술 근거/범위: [VIBE_VIDEO_WORKFLOW](design/VIBE_VIDEO_WORKFLOW.md) · [검증 V1~V11](experiments/VIBE_VIDEO_VALIDATION.md).

## 2026-12-03 사용자 중심 감독·실사/애니 모드의 추가 실행 순서

> **H-032~H-038은 후속 작업 제안/미착수**. 기존 H-001~H-031을 삭제하지 않는다. 'M-B/M-C 후순위'는 **제품 범위 제외가 아니라 개별 E2E 검증이 아직 없다는 뜻**이다.

| 작업 | 책임 | 선행 | 수용 기준 |
|---|---|---|---|
| H-032 품질 회귀 | A5+A4 | 로컬 이전 정상/최근 불량 MP4와 키프레임/실행로그 | 같은 샷 조건·픽셀 흔들림·뭉개짐·identity drift 진단, 실측/육안 구분 |
| H-033 감독 적극 질문 | A0+A1+A6 | H-024 계약 초안과 H-002 joint schema 협의 | 짧은 프롬프트에서 필수 질문·전문 추천, 오해/과잉 장면 추가 최소화 |
| H-034 공통 render router | A1+A2+A3+A4 | H-002 동결+세 모드 fake fixture | `M-A/M-B/M-C/T0` capability, `style` 구분, 승인 clip+manifest 공통 계약 |
| H-035 2D 첫 기법 파일럿 | A3+A5 | H-034 mock, 권리 확인 2D 에셋 | 3~5초 **컷아웃은 기법별 초기 기술 대조군**, 선·색/움직임 지속·실제 수용 검토; **고급 2D 최종 지원 완료 아님** |
| H-036 3D 애니 파일럿 | A2+A5 | H-034 mock, 사용가능 3D asset, Blender setup | 3~5초 카메라+캐릭터 rig/물체 모션, **최종 3D 렌더**(실사 프리비즈와 별개). 상세 [M-C 제작 방식](specs/MC_3D_ANIMATION_PIPELINE.md) · [검증](experiments/MC_3D_ANIMATION_VALIDATION.md), M-C-01~05 |
| H-037 범위 누락 회귀 | A1+A5 | 각 H-### 코드/문서 PR마다 | M-A/M-B/M-C/T0, 실제 음성, 화풍/장르, 감독, 편집, 캐시, 브랜드 자산/출처/라이선스 체크 |
| H-038 감독 추천 UX 검증 | A0+A6+A5 | H-033/H-035/H-036 최소 결과 | 비전공자 감독 설명·질문 빈도·콘티 비교·모드 선택의 유용성 검증 |

> 2026-12-03 H-036 상태: **MCV-02 기술 파일럿 완료(`done_technical`)** — Rain v4 + Blender 5.2.5 LTS, 108f(4.5s)·24fps·1280x720 EEVEE MP4. 증거: [MCV-02 실행 기록](experiments/MC_3D_ANIMATION_VALIDATION.md#81-실행-기록--mcv-02--mcv-04-2026-12-03).
>
> 2026-12-04 H-036 상태: **`needs_review` → 방향 B(프리비즈/블로킹 재배치) 확정.** 오너 육안 판정에서 손목 꺾임·발 변형·무표정이 확인됐다. A 테스트(손목·발 리그, PR #29)는 수치 기준을 충족했지만 병합하지 않고 증거로 보존한다. 최종 3D 품질 트랙은 재개 승인 전까지 보류하며, H-036 산출물은 M-A 프리비즈/블로킹 용도로만 쓴다. [MCV-12 검수](experiments/MC_3D_VISUAL_REVIEW.md) · [검증 §8.2](experiments/MC_3D_ANIMATION_VALIDATION.md). B-01 범위: [3D 프리비즈/블로킹 범위 정의](specs/MC_3D_PREVIS_SCOPE.md) (오너 확인 대기).

**병렬 가능한 2개 트랙:** (A) 실사 최신 영상 품질 회귀 H-032, (B) GPU 없는 감독/계약·기획 mock H-024/H-025/H-026/H-033; GPU 12GB 실행 시 직렬. A1 H-002 schema와 H-024/033 사이 **계약 순환 의존 회피**를 위해 초안 joint 리뷰→fixture→contract freeze 순.

**다음 기술 실험:** A1 공통 계약 후 M-A 키샷 품질 성공/실패 기록, M-B·M-C를 별도 3~5초 최소 파일럿으로 검증. 실사 전용 H-011 성공은 M-B/M-C 성공이 아니다.

**H6 이후:** 오디오 녹음/전사·자막·TTS·립싱크, 2D/3D 동작/스타일 고도화, 전체 웹 UI/선택적 편집/브랜드 상품 교체. 초기 D59 영상 모드와 D6 음성 우선 모드는 릴리스 범위에서 자동 삭제 금지.

정본: [단계별 실행 순서](operations/BUILD_SEQUENCE_2026-12-03.md) · [제품 전체 기능 보존](product/ORIGINAL_SCOPE_TRACEABILITY.md) · [QA](experiments/VIBE_DIRECTOR_ACCEPTANCE.md).

## 2026-12-03 최신 기술·AI 에이전트 실행 정책 (기능 추가보다 기존 목표 검증)

**중요한 결정은 제품 오너 승인 필요.** 이미 확정한 사용자 가치(바이브영상, 실사/2D/3D, 음성, 1~3 콘티·승인·수정)를 유지하면서, 구현 후보는 최신 공식 자료·라이선스·RTX 3060 12GB 품질/시간/VRAM 결과를 조사·비교한다. **새 모델 자동 기본값 전환 금지**.

- **H-032:** '이전 좋았던 결과가 더 나았다'라는 회귀 문제를 실제 영상·키프레임·모델 설정으로 먼저 재현/분리 분석.
- **H-002 / H-024 / H-033:** GPU 없는 감독·질문·콘티·계약 mock으로 가장 중요한 사용자 경험 먼저 검증.
- 모든 H-###의 **기술 구현/모델 비교 시** [TECH_RADAR_AND_EVALUATION](operations/TECH_RADAR_AND_EVALUATION.md)의 후보·근거·성능/라이선스 표를 작성. 사용자 승인 필요 범위는 [OWNER_DECISION_GATES](operations/OWNER_DECISION_GATES.md)에 따라 판단.
- 개발 에이전트 **OpenCode(Big Pickle) vs Codex는 아직 미정**. [AGENT_EXECUTION_PLAYBOOK](operations/AGENT_EXECUTION_PLAYBOOK.md)에서 도구 독립 계약과 실험 비교 기준을 정의. 도구 선정 때문에 계획 문서를 중복 작성하지 않는다.
- 기존 H-001~H-039와 원기획은 유지. 새로운 연구 항목은 **기능 요청이 아닌, 기존 티켓의 판단/검증 작업**으로 진행하고 불필요한 신규 기능을 추가하지 않는다.

## 마일스톤별 exit gate

### H0: 기획·준비
현재 상태 검증, 근거 기준 문서, 작업 계약, 책임과 파일 소유권, 라이선스 미확정 표현을 정리. 문서 PR만으로 코드/영상 성공 주장 금지.

### H1: 계약 우선
스키마/파일 fixture/단위테스트를 동결. 불법 경로·중복 entity_id·없는 파일·프레임 간격·버전 오류를 차단. **동결 전 GPU 통합 코딩 금지**.

### H2-A: 시간축 Blender
최소 3~5초/24fps, 단일 인물 proxy와 단순 배경, 고정·이동 카메라 2가지 조건. RGB의 실제 시간 변화, 추출 bbox·camera의 정상 추적, 로컬 단독 실행. Blender 정지 이미지 성공을 시간축 성공으로 보지 않는다.

### H2-B: 외형
참조 이미지 1장 → 선정된 키프레임 1장, 타깃/장면 ID 기록, 얼굴 누락·차이 시 차단. H2-A와 H2-B는 통합 전에 각각 mock/fixture에 대해 테스트.

### H3: 첫 끝까지 연결
첫 프레임 + 정해진 guide 프레임을 LTX에 입력, 3~5초 파일 생성, `evaluation.json`, 육안 verdict. 동일 조건에서 guide 유/무를 비교해 **실제 제어 효과**를 확인해야 Go. 단순 영상 생성만으로 완료 아님.

### H4: 객체/정체성 안정화
소품·인물 2개 이상이 프레임별 ID/위치를 유지하는지 검사. 실측 게이트 미달 시 다샷 확장 중단.

### H5: 다샷/길이
단일 샷 안정화 후 2~3샷으로 확대. 15초 ≤70분은 현재 **목표 미충족 위험**으로 관리; 성능·화질이 트레이드오프라면 기획 결정을 별도로 받는다.

### H6: 경험 확장
API/UI/오디오/화풍은 게이트 통과 후 별도 트랙으로 해제. `docs/PRD.md`의 장기 요구를 순서대로 연결.

## 다음 실행순서 (가장 적은 낭비)
H-021 샷별 정책 설계 → H-002 계약·fixture 확정 → H-003 cache/mock runner; 병렬 H-004(coarse Blender)·H-006(실사 참조); H-009 sparse frame guide의 **짧은 기술 스모크**와 H-005/007/008/010; **H-022 모드별 실험/Go-No-Go** → H-011 통합 → H-012 사용자 육안; H-023 접촉 관절 실제 구현은 H-022에서 효과가 입증된 경우에만 진행.

**지금 바로 할 일:** H-002를 첫 독립 구현 티켓으로 확정하고 스키마/fixture/실패 테스트부터 만든다. 기술의 성공 여부가 불확실한 작업을 UI·멀티샷과 병렬로 진행하지 않는다.
