# 문서 지도 및 우선순위 — 씨네목화

> 2026-11-26. 목적: 다음 세션/에이전트가 오래된 지침을 최신 계획으로 오인하지 않게 한다.

## 어떤 문서를 언제 읽나?
## 2026-12-03 최상위 제품 정본 (구현 완료와 별개)

| 우선순위 | 파일 | 규범 |
|---|---|---|
| **1 제품 북극성** | [`product/PRODUCT_NORTH_STAR.md`](product/PRODUCT_NORTH_STAR.md) | **비전공자·바이브영상·AI 감독·목소리/영화 브랜드 의미** |
| **2 원 기획 보존** | [`product/ORIGINAL_SCOPE_TRACEABILITY.md`](product/ORIGINAL_SCOPE_TRACEABILITY.md) | **M-A 실사, M-B 2D, M-C 3D, T0, 녹음/장르/편집/화풍** 누락 방지 |
| **3 감독 대화 상세** | [`specs/DIRECTOR_DIALOGUE_A0_A1.md`](specs/DIRECTOR_DIALOGUE_A0_A1.md) | 짧은 느낌 입력·적극 질문·전문 연출·의도 보존 |
| **4 렌더 모드 상세** | [`specs/MULTIMODE_CREATION_STRATEGY.md`](specs/MULTIMODE_CREATION_STRATEGY.md) | 실사/2D/3D 기술 경로와 실제 상태 분리 |
| **5 통합 아키텍처** | [`architecture/CREATION_EXPERIENCE_SYSTEM.md`](architecture/CREATION_EXPERIENCE_SYSTEM.md) | Input → Director → 1~3 콘티 → 승인 → Render Router → 품질/수정 |
| **6 개발 순서** | [`operations/BUILD_SEQUENCE_2026-12-03.md`](operations/BUILD_SEQUENCE_2026-12-03.md) | H-002~038 및 모드별 시험의 선행/병렬 게이트 |
| **7 수용 기준** | [`experiments/VIBE_DIRECTOR_ACCEPTANCE.md`](experiments/VIBE_DIRECTOR_ACCEPTANCE.md) | 감독 질문·고품질·실사/2D/3D/오디오/보존 평가 |
| **8 결정·감사** | [`adr/ADR-003-voice-vibe-multimode.md`](adr/ADR-003-voice-vibe-multimode.md), [`PLANNING_AUDIT_2026-12-03.md`](PLANNING_AUDIT_2026-12-03.md) | 초기 voice-first와 최신 Vibe Video 충돌 해소, 46 MD/82 tree 검사 범위 |

> **우선순위 규칙:** 제품 정체성/초기 범위는 위 문서가 현재 정본, **기술 단계·데이터**는 아래 `P2_REQUIREMENTS/ARCHITECTURE/CONTRACTS/ROADMAP`, 과거 `PRD/DESIGN/TASKS`는 역사 기록(미구현을 구현처럼 표시 금지). 역사 문서 내용과 제품 정체성이 다를 때 새 ADR로 결정한다.



| 상태 | 파일 | 역할 |
|---|---|---|
| **필수: 작업 원칙** | `../AGENTS.md` | 모든 에이전트의 시작점 |
| **현행 요약** | `PROJECT_CONTEXT.md` | 실제 구현·계획 상태, 기술 제약 |
| **검토 결과** | `PLANNING_AUDIT_2026-11-26.md` | 모순/누락/위험과 개선 조치 |
| **P2 요구사항 정본(계획)** | `P2_REQUIREMENTS.md` | 목적·범위·기능·비기능·게이트 |
| **P2 설계 정본(계획)** | `P2_ARCHITECTURE.md` | 단계 연결, 소유 모듈, 오류 처리 |
| **P2 통합 계약(계획)** | `P2_CONTRACTS.md` | 파일 스키마, 식별자, 데이터 산출물 |
| **P2 실행 로드맵(계획)** | `P2_ROADMAP.md` | 단계·티켓·선행조건·DoD |
| **P2 품질 게이트(계획)** | `P2_TEST_PLAN.md` | 자동/육안 검증, 성능 기준 |
| **협업 방식(계획)** | `TEAM_PLAYBOOK.md` | 담당 역할, 작업 병렬화, PR 및 통합 |
| **현재 P2 구현 근거** | `HANDOFF_P2.md`, `../engine/{photo,animate,facegate}.py` | 독립 모듈, 시험 기록 및 미완료 |
| **현재 P1 구현 근거** | `../cli.py`, `../engine/README.md`, `WORKLOG.md` | 실행 중인 Wan 경로 및 실측 |
| **역사적 제품/설계** | `PRD.md`, `DESIGN.md`, `TASKS.md`, `HANDOFF.md` | P1 중심 당시 결정·기능 요구·기록 |
| **연구·아이디어** | `design/IDENTITY_FIRST_PIPELINE.md`, `design/3D_GUIDED_REALISM.md` | 선택 이유, 미검증 기술 가설 |
| **UI 설계 참고** | `design/DESIGN-PLAN.md`, `prompts/` | UI 목표, 이전 에이전트 안내(현행 기준 아님) |

## 2026-11-28 Adaptive Previs 업데이트

| 상태 | 파일 | 역할 |
|---|---|---|
| **현행 P2 프리비즈 상세 설계(계획)** | [`design/ADAPTIVE_PREVIS.md`](design/ADAPTIVE_PREVIS.md) | 샷별 proxy 복잡도, 컨트롤 트랙·실사화 분리, LTX 전달 채널 |
| **근거 결정(검증 전 가설)** | [`adr/ADR-001-adaptive-previs.md`](adr/ADR-001-adaptive-previs.md) | coarse 기본 가설과 경계 조건/되돌림 |
| **P2 기술 실험 설계** | [`experiments/P2_PREVIS_VALIDATION.md`](experiments/P2_PREVIS_VALIDATION.md) | 달리기·접촉·표정·카메라 장면 비교, 모델/시간/사람 게이트 |
| **전 Markdown 32개 검토 기록** | [`PLANNING_REVIEW_2026-11-28.md`](PLANNING_REVIEW_2026-11-28.md) | 기존 문서 분류·오류·보존/변경 근거 |
| **A2 상세 설계** | [`specs/PREVIS_A2.md`](specs/PREVIS_A2.md) | Blender control/render 계층, coarse·joint_lite·clean RGB |
| **A3 상세 설계** | [`specs/APPEARANCE_A3.md`](specs/APPEARANCE_A3.md) | 외형 참조/키프레임/승인 및 프록시 외관 분리 |
| **A4 상세 설계** | [`specs/LTX_GUIDE_A4.md`](specs/LTX_GUIDE_A4.md) | 가이드 채널별 어댑터·메타·GPU 실험 |
| **A5 상세 설계** | [`specs/QUALITY_A5.md`](specs/QUALITY_A5.md) | 동작·접촉·프록시 전이 평가 및 오류 분류 |

**우선순위:** 제품 요구/아키텍처/계약 → Adaptive Previs 상세/ADR → 로드맵/테스트/팀 플레이북. 기존 2026-11-21 P1 기술 문서와 UI 프롬프트는 과거 기록으로 계속 보존한다. 신설 문서가 LTX 구현 완료를 뜻하지 않는다.

## 2026-12-03 Vibe Video 사용자 제작 경험 설계

| 상태 | 문서 | 사용 |
|---|---|---|
| **현행 사용자 제작 흐름 (계획)** | [`design/VIBE_VIDEO_WORKFLOW.md`](design/VIBE_VIDEO_WORKFLOW.md) | 입력 이해·1~3 연출안·승인·핵심 샷 우선·부분 수정 |
| **기획 결정** | [`adr/ADR-002-vibe-video-production.md`](adr/ADR-002-vibe-video-production.md) | 바이브영상 및 비파괴 편집 구조 채택·되돌림 조건 |
| **A0/A1 의도 해석** | [`specs/VIBE_DIRECTOR_A0_A1.md`](specs/VIBE_DIRECTOR_A0_A1.md) | 비전공자 자연어를 연출 명세로 번역 |
| **A1/A3/A6 멀티 콘티** | [`specs/STORYBOARD_VARIANTS_A1_A6.md`](specs/STORYBOARD_VARIANTS_A1_A6.md) | scene vs variant vs shot, 후보 비용, 선택/승인 |
| **A1/A3/A4/A5/A6 선택 편집** | [`specs/NONDESTRUCTIVE_EDIT_A1_A5_A6.md`](specs/NONDESTRUCTIVE_EDIT_A1_A5_A6.md) | time/space/time+space, 제품 정확성 |
| **검증** | [`experiments/VIBE_VIDEO_VALIDATION.md`](experiments/VIBE_VIDEO_VALIDATION.md) | V1~V11 기능·품질·성능 수용 테스트 |

기존 `PRD.md` FR-03/04/15/17/21/23는 장기 비전의 원문 보존. 새로운 P2 기획을 위한 해석·실험 및 제약은 위 문서와 `P2_CONTRACTS.md`, `P2_ROADMAP.md`를 따른다. **구현 전 계획**으로 표시한다.

## 2026-12-03 M-B 적응형 2D 제작 정본

- [M-B 적응형 2D 기술 선택](specs/ADAPTIVE_2D_ANIMATION_A3_A4.md): **컷아웃은 기술 후보**, 최종 목표는 사용자 입력·레퍼런스·연출에 적합한 전문적 2D 결과물. frame-by-frame / generative 2D / hybrid 기술 비교.
- [M-B 2D 품질·기법 비교 실험](experiments/2D_ANIMATION_VALIDATION.md): 단순/복잡 동작·사용자 참조 이미지/스타일 fidelity, 시간적 안정·모델 비용 검증.
- 기존 M-B 최초 컷아웃 기술 범위는 **역사 기록**, 이 문서가 그 목표를 폐기하지는 않는다.

## 2026-12-03 M-C 완성형 3D 애니메이션 정본

| 구분 | 문서 | 역할 |
|---|---|---|
| **M-C 제작 방식** | [`specs/MC_3D_ANIMATION_PIPELINE.md`](specs/MC_3D_ANIMATION_PIPELINE.md) | 최종 3D 렌더 정의·리깅/모션/리타기팅/일관성·M-C-01~05·기술 후보·오너 결정 |
| **M-C 검증** | [`experiments/MC_3D_ANIMATION_VALIDATION.md`](experiments/MC_3D_ANIMATION_VALIDATION.md) | MCV-01~12, 108f 파일럿의 기술 검증 완료·육안 수용 대기 |
| **M-C 육안 검수** | [`experiments/MC_3D_VISUAL_REVIEW.md`](experiments/MC_3D_VISUAL_REVIEW.md) | MCV-12 24fps 사용자 검수 체크리스트·결함 기록·verdict 템플릿 |
| **M-C 모션 전략 비교 준비** | [`experiments/MC_3D_MOTION_STRATEGY_COMPARISON.md`](experiments/MC_3D_MOTION_STRATEGY_COMPARISON.md) | MCV-10 공정 비교 계약·후보 다운로드 게이트·측정표 |

- M-C는 **최종 결과물이 3D 렌더인 캐릭터 애니메이션**이며, M-A 실사 프리비즈와 별개다.
- 모션은 재사용·AI 생성·수동 키프레임·절차·혼합을 허용하고, 코드 계산을 기본값으로 강제하지 않는다.
- 2026-12-04 기준: Rain v4 + Blender 5.2.5로 108f MP4 기술 검증 완료, 사용자 육안 수용은 대기다.

## 2026-12-03 기술 고도화·오너 승인·에이전트 작업 기준

| 구분 | 문서 | 역할 |
|---|---|---|
| **기술 조사·검증** | [`operations/TECH_RADAR_AND_EVALUATION.md`](operations/TECH_RADAR_AND_EVALUATION.md) | 기능별 공식 최신 자료·후보 비교·실측/승인 판단·기술 레이더 |
| **사용자 결정권** | [`operations/OWNER_DECISION_GATES.md`](operations/OWNER_DECISION_GATES.md) | 무엇을 자율 개발하고 무엇을 반드시 사용자에게 승인받아야 하는지 |
| **OpenCode/Codex 중립** | [`operations/AGENT_EXECUTION_PLAYBOOK.md`](operations/AGENT_EXECUTION_PLAYBOOK.md) | 기존 OpenCode 상태 보존, 티켓→브랜치→작은 실험→PR, 에이전트 인계 |
| **운영 ADR** | [`adr/ADR-004-evidence-driven-technology-and-approvals.md`](adr/ADR-004-evidence-driven-technology-and-approvals.md) | 최신 기술 적극 조사·검증하되 도입/큰 변경은 오너 결정 |

**읽기 순서:** `AGENTS.md` → 제품 북극성/기획 유실 방지 → **오너 승인 게이트/기술 조사·에이전트 실행 지침** → 해당 담당 기술/계약/티켓·실제 코드 및 테스트. **기술은 쉽게 교체해도 사용자 의도·브랜드·원래 모드 범위는 임의 변경 불가**.

## 출처 간 충돌 시 처리
1. 실행 여부는 **현재 코드와 재현 가능한 결과**가 우선한다.
2. 앞으로 만들 기능·범위는 **P2_REQUIREMENTS → P2_ARCHITECTURE → P2_CONTRACTS → P2_ROADMAP** 순서로 결정한다. 계약 변경은 이를 함께 반영.
3. 이전 PRD의 `P2 = 음성·자막`과 새로운 `P2 = 하이브리드 파이프라인`이 충돌한다. 신규 계획의 단계 ID는 `H0~H6`, 티켓은 `H-###`를 사용한다. 기존 P0~P7 ID는 역사 기록으로 보존한다.
4. 장기 제품 비전(음성 우선, 장르/립싱크/UI)과 **현재 검증 목표(텍스트+참조 기반 3~5초 단일 샷)**를 구분한다.
5. 모순 발견 시 무언의 재해석 금지. 근거·영향·선택지를 문서와 PR에서 명시하고 통합 담당이 판정한다.

## 문서 변경 규칙
- 현행 계획 변경: 요구사항 ID/ADR → 계약 → 로드맵 → 테스트 → 컨텍스트 순서로 동기화.
- 구현 변경: 코드/테스트 → WORKLOG → 상태표 순서로 동기화.
- 이 문서 세트는 **승인된 개발 코드가 아니라 계획 기준선**이다. 임계값·속도·라이선스는 미검증이면 미검증으로 표기한다.
