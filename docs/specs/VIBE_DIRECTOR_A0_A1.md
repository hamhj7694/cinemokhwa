# A0/A1 — Vibe Director (자연어 영상연출 해석) 구현 명세 v0.1

> **2026-12-03 강화된 감독 대화 규칙:** 이 파일의 구조화 JSON·기본 역할은 유지. **짧거나 감성적인 사용자 요청에서 AI가 적극적으로 핵심을 질문하고 전문가 추천을 제시하는 규칙·사례·상태머신·수용 기준**은 [DIRECTOR_DIALOGUE_A0_A1](DIRECTOR_DIALOGUE_A0_A1.md)가 최신 보완 정본이다. 초기 PRD '3턴'은 최대 질문 수로 사용하지 않는다. 실사/2D/3D 선택도 Director가 설명·추천하되 사용자 승인 우선.


> 2026-12-03 / 구현 전. 관련 [VIBE_VIDEO_WORKFLOW](../design/VIBE_VIDEO_WORKFLOW.md).

## 역할
영상/광고 비전공자의 일상어·느낌을 **촬영감독/편집감독이 검토 가능한 장면 기획**으로 해석. 자유로운 문장 미화가 목표가 아님. 사용자 의도/제약을 먼저 보존한다.

### 입력
- `user_prompt`, 입력 언어, 프로젝트 길이/화풍/대상 플랫폼, optional `references[]` (role=identity/style/motion/framing/start/end/product), 사용자 기본 선호(명시한 경우).
- 사용자가 실제로 제공한 정보/AI 제안/미확정 사항을 provenance/source로 구분.

### 출력 구조(제안)
```json
{
  "schema_version": "p2.intent.v1",
  "request_id": "req-001",
  "explicit_facts": ["one person walks down an alley", "turns around"],
  "hard_constraints": ["person:char-01 must keep identity"],
  "soft_preferences": ["uneasy and cinematic"],
  "inferred_defaults": [{"field": "camera", "value": "slow dolly-in", "reason": "tension", "confidence": "medium"}],
  "open_questions": [],
  "director_translation": {
    "mood": "tense", "framing": "medium", "camera_motion": "slow_dolly_in",
    "lens_intent": "subtle compression", "lighting": "low-key", "pace": "slow_to_sudden",
    "motion_beats": [{"time_s": 2.0, "action": "turn_head"}]
  }
}
```
표현은 프리셋 사전과 사용자 맥락에 의존. '영화처럼'을 항상 `dolly-in`으로 치환하지 않는다.

### 모호성 처리
- 결과가 크게 바뀌는 핵심 사항(인물/제품 식별, 대상 범위, 장면 끝 상태, 길이/비율)은 질문 후보.
- 중요도가 낮은 빈칸은 **이유가 표시되는 AI 제안**으로 채우고 사용자가 수정 가능.
- 사용자의 명시적 지시와 모순되는 새 물체/인물/사건 추가 금지.
- 사용자에게 "더 빠르게" 등 모호한 수정이 오면 camera speed / acting pace / cut pacing 선택 후보를 제안. 상황상 의미가 분명하면 자동 매핑 후 검토.
- 한 장면에 여러 해석이 가능하면 `variant_count`에 맞춰 다른 연출안을 내되 사실/하드 제약은 공통 유지.

### 처리 단계
1. parse input + provenance labels.
2. identify factual subjects/scene/constraints/ambiguities.
3. translate feelings → camera/light/edit/acting candidates (reasons).
4. generate scene script + shot plan and variant axes.
5. detect contradictions vs supplied references and asset registry.
6. show plain-Korean explanation + structured shot plan for user review.
7. approval locks meaning and editable inferred_defaults only; preserve original prompt verbatim.

### 실패/품질 검사
- 광고 제품의 실물/로고 원본이 있는데 AI가 다른 제품이나 브랜드로 바꿀 경우 거부.
- 확정되지 않은 필수 필드가 있으면 렌더 차단/needs_clarification.
- '가장 멋진'이라는 내부 평가만으로 사용자 제약 변경 금지.
- JSON schema validation, scene references, no invented asset file, deterministic fixture for canonical test prompts.
- 사람 검토: 같은 표현에 다른 조명/렌즈를 제안한 이유를 사용자가 이해할 수 있어야 함.

**기술명 변환은 감독의 제안이며 실제 촬영기법 보장을 의미하지 않는다.** 각 영상 모델의 프롬프트 제어 강도/카메라 수행 여부는 독립 시험.
