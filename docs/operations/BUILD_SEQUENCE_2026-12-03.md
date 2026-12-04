# 씨네목화 개발·문서 정비 실행 순서 v0.2

> 2026-12-03 / 이번 작업은 **기획 정비 단계**, GPU 영상·실행 코드는 변경하지 않는다.
> 과거 [H0~H6/H-001~031](../P2_ROADMAP.md) 삭제 금지. 이번 문서는 **제품 중심 재정렬과 선행·병렬·게이트 기준**으로 사용.
> 전체 인계: [AGENTS](../../AGENTS.md), [TEAM_PLAYBOOK](../TEAM_PLAYBOOK.md), [제품 북극성](../product/PRODUCT_NORTH_STAR.md).

## Phase 0 — 기준선 복원(문서)
**담당 A0+A1+A5 / 완료=오늘 기획 정비**
- 46개 기존 MD / 82개 repo git tree 파일 조사, PRD/DESIGN/Tasks/README/구현 코드 범위 비교.
- 사용자 첨부 대화 370줄의 명시 요구/최근 변경 확인.
- 본 프로젝트명·voice 의미·3 제작 모드·T0·화풍/장르·음성 기능·수정/승인·고품질 정의를 상위 문서로 명시.
- 원문(D1~72/FR01~25) 삭제·덮어쓰기 하지 않고 결정/범위 추적표 제공.
- **품질 근거는 기존 P1 측정**. 새 P2 영상의 실사 품질 성취를 주장하지 않는다.

## 2026-12-03 운영 선행 규칙 — 목표는 고정, 도입 기술은 근거로 변경

- 사용자는 제품 북극성(바이브영상, 적극적 AI 감독, 고급 실사/2D/3D)을 확정했고, **최신 기술을 가능한 넓게 연구·비교하여 고도화**하되 **중요한 선택은 직접 승인**한다고 명시.
- 별도 규칙: [기술조사](TECH_RADAR_AND_EVALUATION.md) · [오너 승인](OWNER_DECISION_GATES.md) · [OpenCode/Codex 중립 개발](AGENT_EXECUTION_PLAYBOOK.md) · [ADR-004](../adr/ADR-004-evidence-driven-technology-and-approvals.md).
- **순서:** 과거 정상 영상 vs 최근 불량 영상의 실제 회귀 H-032 + AI 감독/콘티 H-002/H-024/H-033 mock → 그 결과를 해결할 기술 후보 최신 조사 → 옵션/비용·위험 비교 → **오너 승인 후** 설치/장기 GPU 실험/핵심 모델·파이프라인 교체.
- 코딩 에이전트 **선택은 아직 하지 않음**. 기존 OpenCode 작업물/환경을 검증하지 않고 Codex 이주를 결정하거나, 반대로 GitHub에서 OpenCode만 작동한다고 가정하지 않는다.
- 실제 성능·상업 라이선스·오디오/2D/3D 기능 지원은 기능별 실측/승인 전 **미검증**.

## Phase 1 — 고품질 실패 원인부터 찾기 (최초 실구현 작업)
**담당 A5+A4, A0 육안 승인, A1 manifest 정비.**
- 로컬에 존재하는 '예전 잘 됐던 영상'과 '최신 불량 영상' 원본, 시작 키프레임, ComfyUI 로그/실행 조건 확보.
- 같은 샷의 첫/중간/마지막 및 매 N프레임 contact sheet; 인코딩 전 프레임과 최종 MP4, 원본/신규 세팅 비교.
- 오류 taxonomy: temporal flicker, texture mush, face identity, object shape, visual style drift, layout/camera, seam, encode/upscale.
- 모르는 비디오 파일은 없는 것으로 처리. **원본 영상 미확보 시 `blocked_missing_comparison`**, 특정 원인 확정 금지.
- **Gate Q0:** 품질 저하 차이를 기록·재현 또는 비교 근거 없음을 명시. 적어도 하나의 이전 정상 baseline artifact와 문제 케이스를 저장.

## Phase 2 — AI 감독의 입력·질문·추천과 콘티/승인 Mock
**담당 A0+A1+A6 (A3 저비용 이미지 후속), GPU 없이 진행 가능.**
- H-024 Vibe Director input → `intent_brief`, 질문 우선순위, 감독 추천, 렌더 모드 추천과 초안.
- H-002 공통 schema/fixture와 H-025 scene당 1~3 variants, H-026 승인/locks/version/cache.
- 음성 입력은 지금 ASR 미구현 시 **텍스트 전사 mock**으로 시작. *최종 음성 입력 삭제 금지*.
- **Gate D1:** 단순/모호한/애니/광고 사용자 요청 5개 이상에서 이유 있는 질문·추천; 임의 사실 추가 없음. 승인 전 고비용 생성 차단; 1/2/3안/롤백 재현.

## Phase 3 — 공통 Render Router와 모드별 Mock/기술 feasibility
**담당 A1와 A2/A3/A4 개별, A5 QA.**
- H-021 adaptive previs/contract + 모드별 `capabilities`(M-A/M-B/M-C/T0), model/asset/license/VRAM 지원상태.
- M-A 3~5초 고품질 샘플 우선: P1 Wan baseline vs P2 LTX, prompt/first image/guide 채널 A/B 실험. Blender static→시간축 coarse는 필요 시 검증.
- M-B 2D: 먼저 컷아웃/rig 3~5초로 단순 움직임 기술 테스트. **이것은 최종 목표가 아님**. 이어 동일 캐릭터/장면의 프레임별 작화·생성형 2D·혼합 방식 중 최소 1개를 액션·표정·레퍼런스 보존 테스트에서 비교, 결과에 따라 샷별 기법 라우팅. [2D 적응형 기법](../specs/ADAPTIVE_2D_ANIMATION_A3_A4.md) / [실험](../experiments/2D_ANIMATION_VALIDATION.md).
- M-C 3D: Blender 정적인 P1 layout을 완성 애니로 오인 금지. 3~5초 시간축 rig/asset/lighting/움직임 렌더, 시작은 이미 준비된 사용 가능한 테스트 에셋. 최소 파일럿 **걷기→정지→손 흔들기** 3~5초·24fps, 이후 소품 접촉/표정/자연어 수정/전략 비교 순. 모션은 재사용·AI·수동·절차·혼합을 허용하며 코드 계산을 기본 강제하지 않는다. [M-C 제작 방식](../specs/MC_3D_ANIMATION_PIPELINE.md) · [검증](../experiments/MC_3D_ANIMATION_VALIDATION.md).
- T0: depth/parallax 정적 이미지 컷 3~5초, 왜곡·정면/경계.
- 모드 3개가 렌더할 줄 안다고 말하기 전에 **각 모드 E2E + 24fps 육안 기준**. early prototype에서 비디오엔진 전체 통합 강제 금지.
- **Gate R:** renderer가 공용 approved shot JSON을 읽고 `clip+manifest+status+evaluation` 생성. 모드별 장단점/품질·비용 기록.

## Phase 4 — 키비주얼/키샷 우선 생성 + 공통 제작/수정
**담당 A1/A3/A4/A5+A6.**
- 선택한 variant 1개/샷의 키비주얼/레퍼런스 승인 후 키샷 3~5초 생성, 불합격이면 다른 클립까지 배치하지 않음.
- 사용자 수락 시에만 나머지 샷. stage DAG와 캐시 무효화, 프리비즈·마스크/세그가 필요한 샷 구분.
- 타임라인 컷/샷 재생성·전환/자막 등의 비생성 편집 먼저 → 선택 시간 블록 → 정적 ROI/상품 → 동적 ROI+정확한 브랜드 인페인팅/합성은 후순위 연구.
- **Gate C:** keyshot accepted_visual 이벤트 존재, 나머지 샷 생성 시 승인된 모드·스타일·인물 유지, 선택 밖 샷 재실행 0.

## Phase 5 — 오디오·장르·UI 확장 / 애니 품질 고도화
- 오디오: 음성 녹음/전사·원음 유지/길이·화자, TTS, 자막, 립싱크/음악. 라이선스·동기화·인물 얼굴 신뢰 검증.
- 애니: M-B의 단순 컷아웃 → 다양한 동작·원화 품질, M-C의 캐릭터 rig/표정/무빙/에셋 교체 확장. 실제 제작 시간 실측.
- UX: 채팅 + 간결한 기획 승인 + 1~3 storyboard 이미지 + 렌더 상태 + 샷/ROI 부분 수정 + 이전 버전 선택. UI 완성 전 mock 먼저.
- 서비스 공개/상용 광고 사용은 **모델/에셋 상업 라이선스·브랜드 정확도/프라이버시** 별도 검증.

## 의존성/분업 원칙

- 공통 schema는 A1만 수정. A0 의도·품질 정의, A1 데이터/오케스트레이션, A2 프리비즈·M-C, A3 이미지·M-B 에셋/컷아웃 후보, A4 실사 비디오·영상 adapter, A5 QA, A6 UX/API. **A2의 M-C와 M-A 프리비즈 코드는 공유할 수 있어도 완료 게이트는 분리.**
- Phase 1 품질 조사와 Phase 2 GPU 없는 mock은 **서로 병렬 가능**, 하지만 GPU 실험은 12GB에서 직렬화.
- 모든 티켓은 `inputs → outputs → exceptions → artifact paths → consumer contract → unit/visual/acceptance test → non-goals` 문서가 있어야 착수.
- H-024가 H-002와 서로 선후를 요구하지 않도록, **contract draft를 먼저 joint 리뷰**하고 H-024 fixture와 H-002 frozen schema를 같은 PR 또는 일관된 선행 PR로 관리.
- 기존 `P2` 명칭은 영상 하이브리드 phase와 과거 음성 phase에서 중복되므로 티켓은 `H-###`와 `Phase`로 구분.

## 후속 티켓 추천 (기존 H-001~031 계속 유지)

| 신규 제안 | 담당 | 분리 목적 | 코드 시작 전 필요조건 |
|---|---|---|---|
| H-032 | A0+A1+A5 | 품질 회귀 baseline/비교 도구·실제 영상 검증 | 예전·최신 실제 비디오/키프레임 확보 |
| H-033 | A0+A1+A6 | 질문 전략/Director proactivity/모호성 테스트 | H-024 contract draft |
| H-034 | A1+A2+A3+A4 | Render Router 공통 capability/모드/화풍 계약 | H-002 + 모드별 fake fixtures |
| H-035 | A3+A5 | 2D 컷아웃 최소 3~5초 독립 파일럿 | H-034 mock, 권리 확인 에셋 |
| H-036 | A2+A5 | 3D Blender 애니메이션 최소 3~5초 독립 파일럿 ([M-C-01~05](../specs/MC_3D_ANIMATION_PIPELINE.md), [검증](../experiments/MC_3D_ANIMATION_VALIDATION.md)) | H-034 mock, 사용 가능 3D asset |
| H-037 | A1+A5 | 세 모드/음성/화풍·T0/부분수정 **요구사항 유실 방지 회귀** | 문서·계약 및 fixture |
| H-038 | A0+A1 | 장르/감독/스타일/모드 추천의 UX 사용자 검증 | H-033~036 결과 |

**다음 구현 첫 PR:** (a) A1 H-002 + H-024/033의 **계약·fixture·모의 감독 대화** (코드 착수 사용자 승인 필요); 동시에 (b) A5 H-032 **기존 영상 품질 검토 자료 확보**. 생성·애니 고비용 기능은 검증 후.
