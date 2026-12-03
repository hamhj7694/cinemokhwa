# M-B 적응형 2D 애니메이션 제작 전략 — A0/A1/A3/A4/A5

> 2026-12-03 · **상위 제품 목표·기술 선택 설계. 현재 구현 완료 아님.** 사용자가 분명히 정정: **'2D는 컷아웃에 한정하지 않는다. 인풋·레퍼런스·장면에 맞는 높은 완성도의 2D를 만든다.'**
> 기존 [D59/FR-24 초기 2D 컷아웃](../product/ORIGINAL_SCOPE_TRACEABILITY.md)은 **첫 후보 기술로 보존**, 제품 목표의 기술 상한이 아니다.
> [AI Director](DIRECTOR_DIALOGUE_A0_A1.md) · [Render Router](MULTIMODE_CREATION_STRATEGY.md) · [Acceptance](../experiments/2D_ANIMATION_VALIDATION.md) 참조.

## 1. 사용자 약속 — 기술 선택의 최상위 기준

사용자는 '귀엽고 손그림 같은 2D', '매끄러운 액션', '동화책처럼 부드럽게', '제공 캐릭터를 유지하고 걷기' 등 결과의 **화풍·움직임·감정·레퍼런스**를 요청한다.
AI 감독은 스타일·움직임·연출을 분석하여 가장 적합한 **2D 내부 제작 경로**를 제안한다. '원하는 고급 2D를 위해 컷아웃만 사용해야 한다'는 강제 규칙 금지.

**목표는 부드러운 24fps 자체가 아니라 의도한 timing/posing/캐릭터 디자인이 유지되는 2D 완성도.**
의도적인 on-twos/limited animation·hold frames는 **예술적 선택**이고, 원하지 않는 로봇 같은 관절 흔들림, 디테일 녹음, 일관성 붕괴는 **결함**이다.

## 2. 제작 기법(서로 배타적이지 않음)

| technique_id | 처리 개념 | 적합한 장면 | 제약/실패 모드 | 현재 |
|---|---|---|---|---|
| `rig_cutout` | 인물·소품을 여러 레이어/rig로 나눠 이동·변형·drawing substitution | 고정 인물 반복동작, 대화/간단 동작, 2D 소품·배경 parallax | 몸 돌리기·원근/복잡한 액션 시 종이인형 같은 변형 | **초기 실험 후보**, 엔드투엔드 미구현 |
| `frame_by_frame` | 키포즈·브레이크다운·중간 그림으로 각 포즈/모양 변화 | 격투·달리기·회전·변형·섬세한 표정 | 프레임별 선/색/인물 비율의 일관성·제작비용 | **연구/파일럿 후보** |
| `generative_2d_video` | 승인된 캐릭터/스타일 키프레임·모션/프리비즈를 조건으로 2D 시각 영상을 생성 | 손그림 느낌의 동적 장면/복잡한 변화 | model drift·흔들림·손/얼굴 붕괴·스타일 변형; 12GB VRAM 문제 | **연구/파일럿 후보** |
| `hybrid_2d` | 배경/대사는 cutout, 핵심 액션·얼굴은 새 그림 또는 2D 비디오 생성, 합성 | 동일 영상에서 반복/복잡 행동 공존 | 레이어+그림/생성영상의 경계·선 두께/타이밍 일치 | **장기 기본 후보(검증 전)** |
| `2d_with_3d_guides` | 3D 카메라/동선 가이드로 2D 룩을 제작. **완성 영상은 2D 외형** | 복잡한 카메라/공간 회전 | 3D 외형·그림체 불일치·타이밍 문제 | **실험 옵션, M-C와 구별** |

**결정:** `rig_cutout`은 2D의 **하나의 제작 도구**. 2D 출력 전체를 규정하거나 강제하는 기술 아키텍처로 승격하지 않는다.

## 3. Director 판단·질문 구조

### 최소 입력
`original_prompt`, `desired_mood`, `output_visual_style`, `reference_assets[]`(role), `character_ids`, `action_beats`, `duration`, `shot_complexity`(estimated), `motion_priority`(smooth/stylized/expressive), `look_lock` 및 사용자 `must_keep`.

입력 영상에 선호하는 움직임이 있으면 `reference_role=motion`, 캐릭터 시트는 `identity/style` 등으로 구별한다. **사용자 제공 참조가 없어도** 먼저 스타일·캐릭터 후보를 생성하고 승인 받은 뒤 렌더링한다.

### 추천 휴리스틱 (실측 전 자동 확정 금지)
- 말하기·고정된 정면 상반신·간단한 몸짓 → `rig_cutout` 후보.
- 전신 회전·강한 원근 변화·액션·과장된 shape 변형 → `frame_by_frame` 또는 `generative_2d_video` 후보.
- 같은 영상에 정적/동적인 움직임이 섞이면 `hybrid_2d` 후보.
- 레퍼런스의 시각 스타일이 가장 중요한 경우 → style fidelity와 동작 정확성에 따라 후보 순위 결정.
- **'컷아웃을 썼다'는 사실이 낮은 품질의 허용 근거가 될 수 없다.** 불가능한 경우 기술 제약을 알리고 다른 방식으로 시험/제안.
- AI 감독은 사용자에게 기술명보다 **'부드러운 손그림 액션' / '안정적인 캐릭터 대사' / '스타일 우선'** 등의 결과 옵션과 이유를 보여준다.

## 4. 기술 라우터 계약 초안 (H-002/H-034에서 확정)

```json
{
  "schema_version": "p2.render_method_2d.v1",
  "render_mode": "M-B",
  "output_visual_style": "2d_cel",
  "technique_preference": "auto",
  "technique_candidates": ["rig_cutout", "frame_by_frame", "hybrid_2d"],
  "approved_technique": null,
  "style_reference_ids": ["asset-char-001"],
  "motion_reference_ids": [],
  "look_lock": true,
  "motion_priority": "expressive",
  "quality_policy": {
    "must_keep_character_design": true,
    "must_preserve_art_style": true,
    "require_human_review": true
  },
  "capability_status": "not_implemented"
}
```

- `technique_preference = auto`는 스타일과 장면 정보가 확보된 후 **후보 추천**을 뜻함, 지원되지 않는 기술을 실행시킨다는 뜻 아님.
- `approved_technique`이 `null`이면 GPU 렌더 금지; Director/사용자에게 대체 가능한 방법과 한계 표시.
- `render_mode=M-B`는 고정하고 내부 `technique_id`는 **샷별로 변경 가능**(한 영상이 2D 스타일을 유지한다는 조건). 이는 기존 '프로젝트당 M-A/B/C 모드 고정' 정책과 **충돌하지 않는다**.
- `output_visual_style`과 `technique_id`는 별개의 축. '수채화'를 특정 컷아웃 렌더로 강제하지 않는다.
- 실제 model/ComfyUI/Blender Grease Pencil/2D rig/render nodes 여부와 최신 사용권을 확인한 후 `capabilities`를 true로 바꾼다.

## 5. 품질 평가 — '부드러움' 하나만으로는 부족

1. **스타일 일치:** 이미지/영상/캐릭터 참고자료의 팔레트·선·채색·질감·인물 비율 유지.
2. **시간 일관성:** 선·색·얼굴·의상·배경이 불필요하게 물결치거나 녹지 않는가.
3. **움직임과 동작:** 액션 의도, key pose, 무게감, easing, 자연스러운 중간 변형, 원근·접촉. 의도한 hold/stepped animation은 결함 아님.
4. **샷/장면 일관성:** 같은 캐릭터 ID와 스타일, 배경/소품/카메라 연결.
5. **제어·수정:** 표정/손/배경 등 해당 기법이 지원하는 범위에 대해 사용자 선택적 수정 가능성.
6. **실제 비용/능력:** 로컬 12GB 시간·VRAM·에셋 정리/노동·라이선스, UI는 실제 사용 가능한 경로만 활성.

고급 2D 품질 달성은 **3~5초 파일럿의 사용자 육안 수용 결과로 검증**. 영상 생성 기술이 움직임을 보장한다는 전제 금지.

## 6. 개발 순서와 모드 도입 기준

**S0 계약/콘티 Mock(공통 시스템) → S1 컷아웃의 단순 움직임 3~5초 → S2 형태 변화·액션이 큰 고급 2D 3~5초(frame_by_frame/generative 후보) → S3 동일한 인물/스타일로 cutout vs 고급 방식 vs hybrid 2~3개 비교 → S4 선택된 방식의 샷별 라우터·편집·자산 재사용 통합**.

**중요:** S1 컷아웃만 작동하면 **'기술 스모크 통과'**이지 M-B 전체 '고급 2D 지원 완료'가 아님. **S2/S3를 제품의 필수 성공 조건**으로 설계하고, 실제 일정·성능·품질 게이트에 따라 가장 효과적인 기술을 채택한다.

## 7. 참고 자료(기법의 존재만 입증, 씨네목화 구현 근거 아님)
- Toon Boom 공식: 컷아웃의 보간·drawing substitution 가능 <https://docs.toonboom.com/help/harmony-21/advanced/getting-started/cut-out.html>.
- Toon Boom 공식: deformers로 컷아웃의 움직임 확장 <https://docs.toonboom.com/help/harmony-24/advanced/getting-started/deformation.html>.
- Blender 공식: Grease Pencil 2D frame-by-frame <https://docs.blender.org/manual/en/4.2/grease_pencil/animation/introduction.html>.
