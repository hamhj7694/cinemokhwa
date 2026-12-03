# A1/A3/A6 — 장면당 1~3 연출안 비교·선택 상세 설계 v0.1

> 2026-12-03 / 구현 전. 관련 [Vibe Video Workflow](../design/VIBE_VIDEO_WORKFLOW.md), [P2_CONTRACTS](../P2_CONTRACTS.md).

## 핵심 구조
- `scene_id`는 기존 `script.json`과 호환되는 **정수 ID**(예 1). 같은 프로젝트 안에서는 장면 순서를 바꾸어도 재번호를 매기지 않고 안정적으로 유지한다. 서로 다른 연출안은 같은 `scene_id`를 공유. 기존 스크립트 밖 새 장면도 기존 ID와 충돌하지 않는 새 정수 부여.
- `variant_id`는 후보 연출안의 불변 **문자열** ID(예 `scene-01-vA`). 수정하면 새 revision/parent variant 생성.
- `shot_id`는 선택되어 실제 제작 대상인 샷 ID. 선택 전 후보에 선제 생성 금지. 장면을 여러 샷으로 확장하는 작업은 별도 사용자 승인 필요.
- `variant_count_default=1`, 장면별 개별 override `1..3`; 값 범위를 벗어나면 거부.
- 매 variant마다 `angle`, `framing`, `camera_motion`, `blocking`, `emotional_focus`, `lens_intent`, `rationale` 기록.
- 대안 생성 목표: 다른 seed 같은 시점이 아니라 **의도적 구성 차이**. 사용자 핵심 사건/브랜드/인물·톤은 공유 잠금.
- 각 장면의 `selected_variant_id` 0~1개만 허용. 사용자가 후보들을 조합하면 **새 샷**으로 승격하고 타임라인 변경을 별도 승인.
- 독립 candidate image는 1~3장 생성 가능하지만 video generation은 selected shot / 명시적으로 요청한 preview에만 수행. 속도/비용 추정치 표시.

### 출력 예시
```json
{
  "schema_version": "p2.storyboard.v1",
  "project_id": "proj-demo",
  "variant_count_default": 1,
  "scenes": [{
    "scene_id": 1,
    "intent_id": "req-001",
    "variant_count": 3,
    "locked_facts": ["person:char-01", "place:alley", "runs left to right"],
    "variants": [
      {"variant_id": "scene-01-vA", "framing": "wide", "angle": "side", "camera_motion": "static", "status": "draft", "preview_uri": null},
      {"variant_id": "scene-01-vB", "framing": "medium", "angle": "rear", "camera_motion": "tracking", "status": "draft", "preview_uri": null},
      {"variant_id": "scene-01-vC", "framing": "close-up", "angle": "front", "camera_motion": "handheld", "status": "draft", "preview_uri": null}
    ],
    "selected_variant_id": null, "approval": "pending"
  }]
}
```

## 사용자 인터페이스
- 장면 카드에 기본 **1개**, 개수 선택 `1/2/3` 및 '다양한 구도', '감정 중심', '다양하게' 방향.
- A/B/C 카드의 이미지·짧은 설명·카메라 방향·연출 의도·생성 전 예상 시간.
- **'이 안으로 진행'** 선택; 다른 안은 비교/재선택/버전 비교로 유지.
- 승인 전 키프레임은 이미지 단위 생성, 비디오 생성 비용은 별도 명시. 사용자가 '3개 영상 모두 비교'를 명시적으로 선택할 때만 3개 비디오 렌더 허용.
- 프로젝트 공통 look, scene constraints, asset ID의 상호 충돌을 사용자에게 알려줌.
- 총 영상 길이: 대안 개수가 증가해도 기본 전체 영상 길이가 3배로 늘어나지 않는다.

## 상태·계약
`draft → variants_ready → selected → approved_for_keyshot → keyshot_approved → production_approved → rendered → final_approved`.
수정 경로: `revision_requested`; 실패: `blocked`; 각각 기존 원본·선택 버전 보존.
- 상위 `approval`과 개별 렌더 `status`는 **별개 필드**. 영상 렌더 상태=done이라도 승인을 뜻하지 않음.
- 프로젝트/장면 승인과 생성 전 UI 단계는 비디오 파이프라인과 독립해 **GPU 없는 mock**으로 먼저 검증.
- 후속 변경 시 잠금 범위에 따라 `photo/previs/video/assemble` 캐시 중 필요한 단계만 무효화.

## QA / DoD
- `variant_count=1,2,3` 정상, 0/4 거부.
- 서로 다른 후보 간 진짜 구도 차이 + 같은 등장인물/필수 사건 유지.
- 미선택·미승인 variant의 고비용 영상 생성 요청 거부.
- 선택을 A→C 바꿔도 이전 A 프리뷰/영상 보존, 캐시 무효화 대상을 정확하게 표시.
- 장면 3개 × 연출안 3개는 **9개의 후보**지만 완성 영상 9개를 뜻하지 않음.
