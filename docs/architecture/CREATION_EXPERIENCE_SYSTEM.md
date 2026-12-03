# 씨네목화 통합 제작 경험 — AI 감독 중심 E2E 아키텍처

> 2026-12-03 / **계획 정본(사용자 경험 + 계약), 실제 E2E 연결 미구현**.
> [제품 정체성](../product/PRODUCT_NORTH_STAR.md) → [감독 대화](../specs/DIRECTOR_DIALOGUE_A0_A1.md) → [제작 모드](../specs/MULTIMODE_CREATION_STRATEGY.md) → [P2 Contracts](../P2_CONTRACTS.md) → [로드맵](../operations/BUILD_SEQUENCE_2026-12-03.md).

## 1. 사용자·감독·제작 엔진의 분리

```text
User expression (voice/audio + text + image/video + reference assets)
   ↓ Input Normalizer (transcription optional / role-tag references)
   ↓ Intent + Constraint Ledger (explicit / hard / soft / inferred / questions)
   ↔ AI Director (context questions → directing suggestions; reasons, costs)
   ↓ Story Bible / Project Plan / Visual Style Lock / Render Mode
   ↓ Scene storyboards: 1..3 true variants per scene
   ↔ user review/selection/approval (project → key visual → key shot)
   ↓ Approved production plan + shared asset registry + versioned constraints
   ↓ Render Router: M-A Live Action | M-B 2D Adaptive | M-C 3D Animation (final render) | optional T0
   ↓ mode-specific frame/clip production + per-step evidence + QA
   ↔ user reviews key shot; if approved produce rest
   ↓ Timeline Assembly / TTS, narration, captions, BGM, lipsync (capability-gated)
   ↓ Non-destructive Edit Router: clip/temporal/ROI/spatiotemporal
   ↓ final QA + export + manifest/rollback/version
```

**공통 데이터 계약을 먼저 구현해 모드별 엔진 개발은 별도 파트로 분리.** 작업이 여러 세션·AI 에이전트로 갈려도 승인된 기획과 입력 자산을 잃지 않게.

## 2. 기능별 인터페이스·인계 기준

| 단계 | 입력 | 출력 계약 | 완료 조건 |
|---|---|---|---|
| Intake/ASR | voice/text/image/video, permissions | `input_manifest` + media refs + transcribed text (신뢰도/검수) | 원본·출처 보존, 입력 이해 후보 |
| Director | normalized input + history + capabilities | `intent_brief`, `questions`, `recommendations` | 사실/추론 분리, 질문 또는 설명 가능한 안 |
| Storyboard | `intent_brief` + assets | `scene_spec` + 1..3 `variant_id` | 일관성·차별화·사용자 선택 |
| Approval | selection + constraints + identity | `approval_event`, `locks`, `approved_shot` | 비승인 비디오 렌더 불가 |
| Asset Bank | referenced or generated files, rights | `asset_id` + version/hash + capability | 동일 인물/배경/브랜드 고정 |
| Render Router | `approved_shot` + mode/style | `renderer_capability` + plan | 지원/미지원 명확, 예상 cost/status |
| Renderer | approved spec + assets + constraints | clips + frames + manifest + metrics | 모델 실행·필수 QA/시각 컨펌 분리 |
| Assembly/Edit | clips + timeline + edits/ROI | immutable clip revision / exported video | 다른 샷 재생성 0, 변경 범위·이음새 검증 |

## 3. 필수 프로젝트 데이터 (제안, H-002 이전 미동결)

```text
project
├─ input_manifest.json          # 원본/모드/레퍼런스 역할(바이너리 외부 저장)
├─ intent_brief.json             # 원문/명시 조건/가정/질문/감독 추천
├─ production_bible.json        # 인물·소품·배경·톤/내레이션/에셋 버전 잠금
├─ storyboard.json             # scene_id(int), variant_id(str), shot_id(str 선택 후)
├─ approvals.json              # user actor, timestamp, scope, revision, decision
├─ assets/registry.json        # 적법 사용/원본 SHA
├─ runs/<run_id>/               # 모델/렌더별 캐시·작업 단계·비디오/프레임
├─ timeline.json               # 샷/클립 시간 및 전환
├─ edit_history.json           # temporal/spatial/combined immutable revisions
├─ evaluations/                # 자동 지표 + 사람이 실제 본 결론
└─ exports/                    # 영상 파일 및 내보내기 메타
```

**주의:** 기존 P1 저장 구조 `work/<run_id>`와 P2 계획 `work/<run_id>`의 범위를 A1이 정리해야 한다. 위 트리는 **개념 구조**이며 확정된 실제 디렉터리라고 구현체를 단정하지 않는다. 앱 밖 파일·모델 가중치·사용자 음성/사진·생성 비디오는 Git에서 제외한다.

## 4. 승인 원칙

- **기획 초안**은 필수로 노출(아주 짧은 요청도 1화면 요약 제공).
- **영상 고비용 시작** 전 장면·렌더 모드·예상 범위를 승인. 간단한 요청에는 '한 번 승인으로 키샷부터 진행', 복잡한 제작에는 전체 기획→대표 키샷→잔여 샷 단계 승인.
- 자동 진행 허용 시 **승인된 비용/길이/샷 범위·제약** 안에서만; 알 수 없는 인물·상품·반전 사건을 임의 추가 금지.
- 비디오 3안 전체 렌더는 사용자가 명시 선택할 때만; 1~3안 콘티는 이미지나 텍스트 중심.
- '기술적 생성 성공'과 '감독 품질 평가'와 '사용자 최종 승인' **3개 다른 상태**로 기록.
- 부분 수정/모드 전환/에셋 변경에 따른 **캐시 영향 그래프** 작성. 미리보기/완성본/이전 버전은 보존.

## 5. 무결성/실현 가능성 제한

- 입력 비디오는 프레임·동작·카메라/스타일의 어떤 역할로 쓰이는지 명시; 현재 영상 이해 VLM 엔진은 실제 P2에 연결되지 않았으므로 계획으로 표시.
- 음성→전사의 신뢰도가 낮거나 목소리와 지시가 모순되면 사용자 확인; ASR/립싱크 기술은 추후 별도 실험.
- M-A/M-B/M-C/T0 모두 동일한 QA `approved_for_render`와 `accepted_visual` 상태를 지원하지만 각 모드의 자동 지표는 다름.
- **M-C 어댑터는 최종 3D 렌더 경로다.** 캐릭터/리그/모션/소품 capability를 preflight에서 확인하고, 불가능하면 `blocked/unsupported`로 반환한다. 실사 프리비즈를 M-C로 라우팅하지 않는다. 상세 [M-C 제작 방식](../specs/MC_3D_ANIMATION_PIPELINE.md).
- 생성형 모델이 3D·객체 위치를 완전히 따르거나 상품 로고를 정확히 출력한다고 단정 금지.
- '실사+애니 장면이 한 프로젝트 안에서 혼합 가능'은 기존 D34 프로젝트당 모드 고정과 충돌하기 때문에 현행에 자동 지원 금지. 별도 결정/렌더 평가 후에만 가능.
- 기존 '목소리' 기반 오디오 우선 제작과 문자/레퍼런스 기반 빠른 감독 흐름은 별도 입력 어댑터로 연결.

## 6. 같은 AI 모델이어야 하는가?

아니다. **AI 감독의 의사결정 계약**과 **생성 엔진의 모델·workflow**를 분리하면 구형 P1 Wan, P2 LTX, 2D 컷아웃, 3D Blender 모두 같은 승인된 콘티를 입력으로 받을 수 있다. 이것이 팀 간 연결의 우선 설계 목표다.
