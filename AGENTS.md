# AGENTS — 씨네목화 공통 에이전트 지침

> 시행 기준: 2026-11-26 기획 정비. 저장소 루트에서 모든 에이전트가 가장 먼저 읽을 파일.
> 이 문서는 **작업 규칙**이며, 구현 완료를 뜻하지 않는다.

## 먼저 읽기 (순서)
## 2026-12-03 최상위 제품/설계 변경 (모든 작업의 필수 전제)

- **읽기 우선:** [제품 정체성](docs/product/PRODUCT_NORTH_STAR.md) → [원 기획 범위 추적표](docs/product/ORIGINAL_SCOPE_TRACEABILITY.md) → [AI 감독 질문·연출 명세](docs/specs/DIRECTOR_DIALOGUE_A0_A1.md) → [실사/2D/3D 제작 명세](docs/specs/MULTIMODE_CREATION_STRATEGY.md) → [통합 아키텍처](docs/architecture/CREATION_EXPERIENCE_SYSTEM.md) → 기존 `P2_` 계약/로드맵/자기 팀 명세.
- **브랜드:** 씨네목화 = 목(목소리)+화(영화), 영상 비전공자의 감각적인 한마디도 사용 가능. AI는 중요한 맥락을 **적극적으로 질문**하고, 나머지는 전문 연출안으로 보완하되 사용자 사실/브랜드/핵심 사건을 마음대로 바꾸지 않는다. **질문 3턴 강제 상한 금지**.
- **원래 제품 범위 유실 금지:** `M-A` 실사 / `M-B` 2D / `M-C` 3D 애니메이션 / `T0` 보조컷, 실제 음성·전사·TTS/립싱크, 화풍/장르, 1~3 콘티·키샷 승인, 비파괴 편집/자산관리·재개, 품질 QA. **M-B는 컷아웃만으로 완료 아님:** 사용자 요청/레퍼런스에 맞춰 cutout·frame-by-frame·generative·hybrid을 비교하고 **고급 2D 품질**을 검증할 것. [2D 기술선택 명세](docs/specs/ADAPTIVE_2D_ANIMATION_A3_A4.md).
- **구현 혼동 금지:** Blender **실사 프리비즈**는 M-C **완성 3D 애니**가 아님. 현재 M-B/M-C 파이프라인·음성 UX·풀 P2는 미구현. AI 감독, 1080p 영상, 로컬 무제한이 자동으로 고품질이라는 주장 금지. M-C 상세는 [제작 방식](docs/specs/MC_3D_ANIMATION_PIPELINE.md) · [검증](docs/experiments/MC_3D_ANIMATION_VALIDATION.md)을 따르며, 모션 제작은 재사용·AI·수동·절차·혼합을 허용한다(코드 계산 기본 강제 금지).
- 현행 설계 변경은 [ADR-003](docs/adr/ADR-003-voice-vibe-multimode.md)와 [수용 실험](docs/experiments/VIBE_DIRECTOR_ACCEPTANCE.md) 기준으로 작성. 과거 D1~72/FR1~25/실측은 **역사 근거**로 보존하고 README/현행 PRD 문구 충돌 시 최신 정본의 범위 해석을 따른다.


1. `docs/DOCS_INDEX.md` — 정본/과거 문서 구분
2. `docs/PROJECT_CONTEXT.md` — 제품 목표, 사실로 확인된 상태, 주요 제약
3. `docs/P2_REQUIREMENTS.md` — 신규 하이브리드의 제품 범위/수용 기준
4. `docs/P2_ARCHITECTURE.md` — A~G 전체 파이프라인, 모듈 분리, 통합 경계
5. `docs/P2_CONTRACTS.md` — 데이터 및 모듈 입력/출력 계약
6. `docs/P2_ROADMAP.md` — 단계/티켓/의존성/완료 조건
7. `docs/P2_TEST_PLAN.md`, `docs/TEAM_PLAYBOOK.md` — 검증 및 팀 협업
8. 작업 대상의 **실제 코드와 테스트**, `docs/HANDOFF_P2.md`, `docs/WORKLOG.md` — 구현 및 실측 근거

## 권위 및 상태 구분
- **현재 구현 사실:** 코드 + 재현 가능한 테스트 + `WORKLOG`/산출물. 문서만 있다고 구현된 것이 아니다.
- **P2 목표 설계:** 본 문서 묶음의 요구사항·아키텍처·계약·로드맵. 목표는 완료 사실이 아니다.
- **기존 P1 설계·실험:** `docs/DESIGN.md`, `docs/PRD.md`, `docs/TASKS.md`, `docs/HANDOFF.md`; 삭제·덮어쓰기 금지, 역사적 근거로만 참조.
- `docs/design/IDENTITY_FIRST_PIPELINE.md`는 P2 기술 연구·아이디어 기록, 위 목표 문서와 충돌하면 별도 이슈로 제기.
- 코드/문서 불일치를 발견하면 자동으로 한쪽이 옳다고 가정하지 말고 `docs/PLANNING_AUDIT_2026-11-26.md`에 준하는 근거와 수정 제안을 남긴다.

## 2026-11-28 P2 프리비즈 정책 (필수)

- P2의 샷별 프리비즈 정밀도는 [ADAPTIVE_PREVIS](docs/design/ADAPTIVE_PREVIS.md)를 먼저 읽는다. **`coarse` 기본은 검증 전 가설**이며, 얼굴·손동작·접촉·카메라 제어가 필요한지에 따라 선택/override.
- **보이는 proxy 메시 정밀도 ≠ 제어 트랙 정밀도**. Blender root/camera/contact 데이터를 보존하되 RGB 전달용 도형은 최소화.
- LTX `LTXVAddGuide`(이미지 앵커)와 Layout-to-Render/Motion Control IC-LoRA(전용 모델)는 **다른 채널**; 사용 가능한 코드·모델·GPU 실측이 없으면 동일하다고 취급하거나 `PASS`로 보고하지 않는다.
- 샷별 `previs_policy`, `guide_channel`, 수동 선택 이유 및 clean/debug 가이드 분리는 [P2_CONTRACTS](docs/P2_CONTRACTS.md)와 [P2_PREVIS_VALIDATION](docs/experiments/P2_PREVIS_VALIDATION.md)을 따른다.
- A2/A3/A4/A5 코딩 착수 시 [파트별 기술 명세](docs/specs/PREVIS_A2.md) / [이미지](docs/specs/APPEARANCE_A3.md) / [영상](docs/specs/LTX_GUIDE_A4.md) / [검증](docs/specs/QUALITY_A5.md) 중 **자기 담당 문서**를 읽는다. H-021 정책·H-002 계약을 먼저 확인하고, H-022 실험은 H-011 통합 게이트에서 확인한다. 기획 승인으로 실험 성공을 주장하지 않는다.

## 2026-12-03 Vibe Video 사전 제작/수정 기획 (필수)

- 비전공자 자연어 연출/장면별 1~3 콘티 대안/승인/시간 및 영역 수정은 [VIBE_VIDEO_WORKFLOW](docs/design/VIBE_VIDEO_WORKFLOW.md)를 읽는다. 특히 [VIBE_DIRECTOR](docs/specs/VIBE_DIRECTOR_A0_A1.md), [STORYBOARD_VARIANTS](docs/specs/STORYBOARD_VARIANTS_A1_A6.md), [NONDESTRUCTIVE_EDIT](docs/specs/NONDESTRUCTIVE_EDIT_A1_A5_A6.md) 중 해당 기능의 명세 필수.
- `scene_id`(이야기)·`variant_id`(대안)·`shot_id`(실제 제작)·`edit_id`(변경)를 혼용하지 않는다. **다안 콘티 3개가 곧 3개 비디오 생성이 아니다.**
- 사용자 원문/명시적 제약/AI 추정은 별도 기록. 모호성은 중요한 부분만 질문하며, 사용자가 명시한 브랜드/인물/행동을 AI가 임의 변경하지 않는다.
- 비파괴 영상 수정은 원본 보존, 시간 프레임/객체 마스크 범위, 합성·선택 외 영역의 보존, 광고 상품/로고 정확성, 승인·롤백을 포함한다. 기술·품질 미검증 모델을 구현 완료처럼 보고 금지.
- 기존 P2의 긴 영상 일괄 렌더보다 **키비주얼·핵심 샷 선승인**이 우선. 기획 mock/승인은 GPU 모델 없이도 설계·검증할 수 있다.

## 2026-12-03 기술 조사·사용자 승인·AI 코딩 에이전트 실행 (필수)

**목표는 이미 확정됨:** 비전공자의 느낌/요청을 AI 감독이 이해·질문·연출하고 **실사(M-A)·2D(M-B)·3D(M-C)**를 높은 완성도로 만드는 바이브영상. **개발 방법은 최신 기술 비교로 계속 고도화할 수 있으나 중요한 결정은 프로젝트 오너가 한다.**

- [기술 레이더·비교](docs/operations/TECH_RADAR_AND_EVALUATION.md): 새 기술을 **폭넓게 탐색**, 공식 최신 릴리스·호환·라이선스·RTX3060 12GB 실측·실제 품질·대안/롤백을 비교한 뒤 제안. 기술이 더 최신이라는 이유만으로 교체 금지.
- [오너 승인 게이트](docs/operations/OWNER_DECISION_GATES.md): 모델/파이프라인·핵심 UX·스키마·외부 업로드/유료 API·대량 자산/환경 변경 등 **중요 결정은 반드시 사용자에게 옵션·근거·위험을 보고하고 승인**. 작은 승인된 티켓의 구현/테스트는 자율 수행 가능.
- [에이전트 실행 지침](docs/operations/AGENT_EXECUTION_PLAYBOOK.md): OpenCode(Big Pickle) / Codex 도구 미확정; 어느 쪽이든 **GitHub 이슈 → 조사 → 계약/fixture → 작은 검증 → 브랜치 PR → 검증 결과 → 오너 게이트** 동일. 이전 OpenCode 로컬 설정·미커밋 변경을 실측 없이 삭제·이주 금지.
- [운영 결정 기록](docs/adr/ADR-004-evidence-driven-technology-and-approvals.md). **기술 연구 승인 ≠ 실행 비용 승인 ≠ 기본 모델 전환 승인 ≠ 품질 PASS**.
- 다음 실제 개발 우선순위는 **H-032 이전/최근 영상 품질 회귀**와 **H-002/H-024/H-033 AI 감독·콘티 계약 mock**. 실사·2D·3D 개발은 이들 검증 결과를 반영. 새로운 기능을 늘리느라 이를 미루지 않는다.
- 에이전트는 실행할 수 없는 도구, 미설치 모델, 누락된 로컬 영상/키프레임은 `blocked`·`not_run`으로 기록. 코드/시각 결과 없이 구현·최신성·고화질을 확정 주장하지 않는다.

## 작업 시작 규칙
- 하나의 티켓만 수행한다. 티켓 ID, 담당 모듈, 선행조건, 읽을 파일, 산출물, 검증 명령, 금지 범위를 먼저 선언한다.
- 신규 구현은 사용자/프로젝트 오너의 승인된 티켓 범위만 진행한다(D39). **문서 정비 승인은 코드 구현 승인과 다르다.**
- 다수 에이전트는 `docs/TEAM_PLAYBOOK.md`의 역할 및 파일 소유권 계약을 따른다.
- 동시에 `cli.py`, `engine/config.py`, 공용 스키마, `docs/PROJECT_CONTEXT.md`를 수정하지 않는다. 통합 담당자만 병합한다.
- 모든 새 데이터 구조는 `docs/P2_CONTRACTS.md`와 버전을 맞추고 소비자 테스트를 포함한다.
- Windows 10 · RTX 3060 12GB · 32GB RAM, 로컬 우선, GPU 무거운 작업 직렬화.
- 민감한 참조 이미지·원본 음성·생성물·모델 가중치·비밀키를 git에 넣지 않는다. 외부 API 업로드 금지.
- 모델 라이선스는 **배포·상업 사용 전 원문을 재검증**한다. 구 문서의 라이선스 표를 현재 법적 승인으로 취급하지 않는다.
- **숫자 PASS ≠ 시각적 품질 PASS.** 실제 영상 수동 리뷰가 완료되기 전 성공 선언 금지.

## 완료 보고 규격
`티켓 / 기준 커밋 / 변경 파일 / 실행한 테스트(명령, 결과) / 실행하지 못한 테스트 / 산출물 경로 / 남은 리스크 / 다음 의존 티켓`을 적는다.
실측이 있으면 `docs/WORKLOG.md`에 run ID·조건·소요·결과를 갱신한다. 결과 없는 성능 주장은 금지한다.
