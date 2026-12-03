# 씨네목화 AI 코딩 에이전트 실행·인계 플레이북 (OpenCode / Codex 중립)

> 2026-12-03 · **도구 선택은 아직 미확정.** 이전 OpenCode(Big Pickle)에서 개발을 시작했더라도 앞으로 OpenCode를 강제하거나 기존 상태를 폐기하지 않는다.
> 반드시 [AGENTS.md](../../AGENTS.md) → [DOCS_INDEX](../DOCS_INDEX.md) → [제품 북극성](../product/PRODUCT_NORTH_STAR.md) → [제품 승인 게이트](OWNER_DECISION_GATES.md) → [기술 조사 절차](TECH_RADAR_AND_EVALUATION.md) 순으로 읽는다.

## 1. 도구는 교체 가능, 제품·데이터·브랜치는 보존

- **OpenCode, Codex 둘 다 후보**. 동일한 저장소 문서, 구조화 계약, GitHub 이슈/PR, 실제 테스트와 사용자 승인 기록을 공유하는 **도구 독립** 접근.
- 기존 OpenCode 설정/스크립트/학습한 환경을 정리하기 전에 **현재 작동 상태·로컬 브랜치·환경 변수/모델 파일·별도 세션의 미커밋 변경**을 확인. GitHub에 안 올라온 로컬 작업은 이 문서만으로 자동 파악 불가능.
- 서로 다른 에이전트에 같은 로컬 working tree/동일 파일을 동시 편집하게 하지 않는다. 기능별 브랜치/워크트리 분리, GPU·CLI·스키마 소유자 1명.
- 기존 OpenCode를 계속 쓰는 데 결정적 불이익이 없다면 바로 이주할 이유는 없다. **같은 작은 티켓을 두 도구로 비교한 뒤** 성공률·실질 코드 변경·오류 수정·시간/비용·계약 준수 평가를 통해 도구를 선택할 수 있다.
- '에이전트가 자동으로 모든 기능을 개발한다'는 요청으로 해석 금지. 우선 **하나의 작은 티켓 단위**로 실행하고 PR/테스트 결과를 확인.

## 2. 한 작업의 표준 사이클 (Ticket → Research → Design → Spike → PR)

1. **현재 상태 동기화**: `main`/티켓 상태, 실제 코드·테스트·작업물, AGENTS/우선 정본 읽기. 추측 대신 파일 확인.
2. **범위·입출력 확정**: 수정 가능한 파일, 계약 v1/fixture, 성공/실패/blocked/error, DoD, 영향 받는 사용자 데이터.
3. **기술 조사**: 관련 공식 최신 문서/릴리스/구현, 기존 기준선과 후보 비교. 도입 전 오너 승인 대상 판단.
4. **소규모 설계/검증**: 필요시 mock(데이터 구조·질문·콘티 승인) → 한 샷·3~5초 spike(영상 품질) → 원본 영상과 비교.
5. **승인 게이트**: 기술/예산/데이터/핵심 UX 등 큰 변경은 사용자 결정 전 적용 불가.
6. **제한된 구현**: 기존 P1 유지, 샷·기술별 브랜치, 최소 변경/반환 가능한 단계별 캐시/로그/아티팩트.
7. **검사**: 단위/거부/회귀, 오디오·영상 품질·얼굴/색/시간 연속성, 가능한 경우 사용자가 직접 본 verdict. 이미지나 영상 파일 미확보면 미검증.
8. **PR 인계**: 변경/근거/실측/미실행/위험/승인 대기/롤백/다음 티켓까지 보고. 오너 승인이 필요한 PR은 바로 자동 merge 금지.

## 3. 지금 가장 먼저 시킬 작업

**트랙 A — 고품질 회귀 H-032**: 예전 좋았던 영상과 최근 나쁜 영상의 실제 MP4/키프레임/실행 로그를 비교; 원본 미확보면 추정하지 말고 자료 위치/수집 계획 제공.
**트랙 B — AI 감독 H-002+H-024/H-033**: 텍스트 한 문장 또는 음성 전사 mock으로 `intent_brief`를 만들고 핵심 질문·전문 추천·장면별 1~3 대안을 **GPU 없이** 검증; 입력 사실/AI 추론 분리 및 미승인 비디오 생성 차단.

이 두 작업은 병렬 가능. **GPU 생성 실험은 12GB 단일 환경에서 직렬**; 모델 업그레이드/대규모 다운로드는 오너 승인 필요.

## 4. 분야별 기술 선택과 품질 판정

- M-A 실사: 기존 Wan/SDXL 기준과 LTX 공식 워크플로 등을 공정 비교. 새 모델이 화질·드리프트/속도 개선하지 못하면 교체하지 않는다.
- M-B 2D: 컷아웃만 성공해도 완료 아님. 프레임별·생성형·혼합 기법으로 레퍼런스/액션/캐릭터 일관성 평가.
- M-C 3D: Blender 최종 렌더와 M-A 실사 프리비즈 별개.
- T0/음성/부분 편집·브랜드 교체: 원 기획 목록에 남겨두되 기술 성공/비용을 가정하지 않는다.
- 사용자 입력의 **느낌 → 질문·감독안 → 1~3 콘티 → 승인 → 키샷 → 본 영상 → 선택 수정**을 변경할 때 제품 오너에게 미리 승인 요청.

## 5. AI 에이전트용 티켓 핸드오프 템플릿

```text
Repository: hamhj7694/cinemokhwa
Starting point: main at exact SHA (run git rev-parse HEAD)
Ticket: H-### / owner role: A#
Scope: one user problem / one measurable hypothesis
Required reading: AGENTS.md, docs/DOCS_INDEX.md, docs/operations/{OWNER_DECISION_GATES,TECH_RADAR_AND_EVALUATION}.md, relevant docs/specs and actual source/tests
Immutable constraints: M-A/M-B/M-C/T0, voice capability, approved references and user intent, preserve P1
Input: fixture/clip paths + schema_version + IDs
Output: artifact names, expected status/errors, manifest, review location
Research: official URLs, exact versions, last-checked, candidates/risks
Allowed file changes: ...
Forbidden: main commits, data exfiltration, unsupported GPU use, speculative PASS, unrelated feature changes
Acceptance: unit + invalid fixture + regression + human visual when needed
Decision gate: what user must approve / what is already approved
Deliverable: small branch + PR with evidence; do not auto-merge if owner gate required
```

## 6. 실험·PR 완료 보고 표준

```text
Ticket / branch / commit / PR:
What changed:
Why this solves the user problem:
Sources & last-verified dates:
Actual inputs/outputs & status:
Unit tests run / failures:
Visual experiment videos and human verdict (or not_run):
Model version/checkpoint hash, runtime, VRAM, license:
What was NOT tested:
Regression/risk/rollback:
Owner approval required now:
Proposed next smallest ticket:
```

## 7. OpenCode와 Codex의 선택 기준 (선정은 추후)

두 도구 중 **기존 개발 환경을 확실하게 재현하는 쪽**을 우선한다.
동일한 작은 비GPU fixture 티켓을 수행시켜 `설명된 문서/제약 준수`, `테스트 통과`, `불필요한 파일 수정 수`, `실행 시간/비용`, `리뷰 없이 주요 결정을 바꿨는지`, `PR 품질`을 비교한다.
이 비교 없이 이름/인기만으로 개발 에이전트를 교체하지 않는다. 아직 어느 도구도 **사용자가 최종 선택하지 않았다**.

## 8. 기존 설계의 정본

[PRODUCT_NORTH_STAR](../product/PRODUCT_NORTH_STAR.md) · [ORIGINAL_SCOPE_TRACEABILITY](../product/ORIGINAL_SCOPE_TRACEABILITY.md) · [P2_CONTRACTS](../P2_CONTRACTS.md) · [P2_ROADMAP](../P2_ROADMAP.md) · [TEAM_PLAYBOOK](../TEAM_PLAYBOOK.md).
