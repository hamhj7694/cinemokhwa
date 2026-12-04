# A1/A2/A3/A4 — M-A 실사 · M-B 2D · M-C 3D 및 T0 렌더 경로 설계

> 2026-12-03 / 사용자 재확인: **실사와 애니메이션 둘 다 제품 범위**. 기존 [D59/FR-24](../product/ORIGINAL_SCOPE_TRACEABILITY.md) 보존. **현재 P1 코드는 M-A 실사만 수행**, P2 LTX 통합은 연구. 여기 나머지 모드는 계획/기술 검증 대상.

## 1. 3개 모드 + 보조컷, '화풍' 별도

| 경로 | 사용자가 선택하는 출력 | 기술 구현 가설 | 상태 |
|---|---|---|---|
| `M-A` 실사 | 실사 영화·드라마·광고·다큐 | 기준 사진/키프레임 → Wan(P1)/LTX(P2 후보) I2V + **선택적** Blender 프리비즈 + 마스터 조립 | P1 구현(일관성/품질 한계), P2 통합 미검증 |
| `M-B` 2D 애니메이션 | 사용자 요청·레퍼런스에 맞춘 셀·손그림·동화풍·수채 등 **다양한 2D 움직임** | **상황별 컷아웃/리깅·프레임 기반 작화·생성형 2D 비디오·혼합 제작을 선택**; 공통 캐릭터·스타일 잠금, 2D 품질 검증 | **장기 설계**, 컷아웃과 고급 2D 모두 E2E 미구현 |
| `M-C` 3D 애니메이션 | 3D 캐릭터·공간을 최종 애니메이션으로 렌더 | 3D 에셋 라이브러리/머티리얼 → Blender rig/카메라/애니메이션 → 렌더 → 편집/오디오 | **장기 설계**, 정지 3D layout과 달리 시간축 애니/rig 미구현. 상세 [M-C 제작 방식](MC_3D_ANIMATION_PIPELINE.md) |
| `T0` 보조 컷 | 정적 이미지를 느리게 움직이는 간단 B-roll/타이틀 배경 | 원본 이미지+depth/레이어 → 2.5D parallax/카메라 이동→렌더 | **옵션**, 구현·성능 자체 실측 전 완료 아님 |

> M-A 안에서 쓰는 Blender coarse previs는 **실사 영상 모델의 움직임 가이드**, M-C는 완성 영상 자체가 Blender 3D. 2개가 같은 `render_mode`로 병합되면 안 됨.

## 2. 모든 모드가 공유할 상위 워크플로

```text
자연어/음성/이미지/영상/에셋 입력
  → AI Director (질문·전문 연출 해석)
  → story bible / scenes / scene_id + variant_id(1..3)
  → 전체/장면/대표 키샷 계획 및 승인
  → 승인 에셋 레지스트리+참조 역할/버전
  → Render Router (M-A | M-B | M-C ; T0 ancillary)
  → 모드별 keyvisual/production
  → 표준 clip / duration / audio / frame/metadata / QA
  → 전체 타임라인, 텍스트·영역 부분 수정(지원 가능한 경로만), export
```

공용 엔터티 `project_id`, `scene_id`(정수·P1 호환), `variant_id`, `shot_id`, `entity_id`, `asset_id`, `render_mode`, `visual_style`, `run_id`, `approval_status`, `stage_status`, `clip_version_id`.
모드별 특수 제어는 `render_adapter_config`의 네임스페이스로 보관. 특정 엔진(LTX 노드/Blender bpy 등) 내부 필드를 최상위 Director 출력에 노출하지 않는다.

### 렌더러 추상 인터페이스(설계)
- 입력: `approved_shot_spec`, `render_mode`, `assets`, `references`, `style_lock`, `timebase`, `seed/config`, `budget`.
- 출력: `clip_path`, `clip_version_id`, `frames`, `fps`, `visual_style`, `render_mode`, `entity_identity_map`, `runtime_report`, `quality_report`, `artifacts`.
- `plan() → preview() → render() → verify() → edit_or_retake()`는 **동일 논리 인터페이스**, 각 구현의 실제 지원 기능은 `capabilities`에서 탐색. 미구현 모드/부분 수정은 `blocked` 또는 `unsupported`.
- 출력 FPS/길이/포맷은 마스터 타임라인 어댑터에서 통일. 2D/3D가 반드시 diffusion 영상 모델의 24fps/121f 제약을 따라야 하는 건 아님.

## 3. 모드별 핵심 품질과 위험

**M-A 실사:** 얼굴·손·의상·제품 정체성, 시간적 flicker/drift, 카메라/root 경로, 키프레임/가이드·클립 이음새. 프리비즈는 필요한 샷에만. 기존 `guided-50` 자동 WARN/육안 미승인, 최신 LTX 25f 스모크는 품질 성공 증거 아님.

**M-B 2D 셀:** 캐릭터 선/색/비율·레이어 occlusion·컷아웃 관절의 비자연스러움, 애니 키프레임에 팔/몸/얼굴 분리 가능한지, 배경 일관성. **컷아웃은 2D 애니 전체의 한 방식**이므로 고급 프레임별 손그림형 움직임을 보장하지 않는다. 새 diffusion/2D I2V는 별도 실험 후보.

**M-C 3D:** asset 확보·권리, 기하/머티리얼·rig/skin·관절/물리·카메라·렌더 시간, 2D 스타일처럼 렌더해도 실제 파이프라인은 3D일 수 있음. 기본 도형만으로 시각적으로 완성된 캐릭터 애니메이션 품질을 주장하지 않는다. 모션은 재사용·AI 생성·수동 키프레임·절차·혼합 중 선택하며, **모든 관절을 코드로 계산하는 방식을 기본값으로 강제하지 않는다.** 상세 설계 [M-C_3D_ANIMATION_PIPELINE](MC_3D_ANIMATION_PIPELINE.md), 검증 [MC_3D_ANIMATION_VALIDATION](../experiments/MC_3D_ANIMATION_VALIDATION.md).

**T0:** 느린 카메라/정지 배경에 적합; 달리기나 복잡한 인물 손동작 대체 불가.

**공통:** 컷 사이 정체성, 대화/나레이션/자막/음악/전환, 브랜드 로고 충실도, 사용자 의도 준수, 버전/재개. **1080p 파일 출력만으로 고품질 PASS 금지**.

## 4. 선택 UX / 우선순위

- 사용자는 '실사/2D 애니/3D 애니'처럼 이해하기 쉬운 카드+샘플을 보고 고르되, 전문 용어를 몰라도 Director가 추천. 장르·스타일은 별개.
- '애니메이션으로 해줘'의 경우 M-B와 M-C 중 하나로 **무단 확정 금지**: 차이를 설명하거나 샘플 후보를 보여준 뒤 승인 받는다.
- 초기에 프로젝트 **모드 하나 고정(D34/D59)**. 한 프로젝트에서 실사/2D/3D 혼합하는 것은 새 마일스톤·공통 색/캐릭터 스타일 컨버전 검증 뒤 별도 ADR로 결정.
- 기존 '입력 텍스트만이면 자동 이미지 생성'은 M-A/M-B에서 우선. M-C는 실제 3D asset/rig 필요로 텍스트만으로 완성 캐릭터 영상 제작을 보장하지 않음. 미가용 asset이면 자동 추천/에셋 탐색 또는 `needs_asset`.
- 비교 화면에 각 모드 지원 범위, 대략적 품질/예상 비용·렌더 시간(실측/추정 구분), 미지원 편집 기능을 표시.

## 5. 독립 MVP·검증 게이트

**Gate A (먼저):** M-A 단일 인물 3~5초, 승인된 사진 참조/키프레임, 밝기·선명도·identity·motion drift, 이전 좋은 샘플과 비교. 실패하면 모델/가이드 조건을 분리 실험.

**Gate B (순차·병렬 mock 가능):** M-B 간단 2D 캐릭터 1명+정지 배경 3~5초, 두 개 포즈/한 동작/선·색·얼굴과 배경 일관성, 프레임별 레이어/깊이 검사.

**Gate C (독립):** M-C 단일 3D rig 또는 primitive asset+1개 동작·카메라 3~5초, 정상 Blender frame animation, 재현성·에셋 provenance·렌더 비용. **사용자 육안으로 완성형 애니 품질은 별도 판정**. 최소 파일럿은 **걷기→정지→손 흔들기** 3~5초, 24fps로 구체화하며 상세 단계·합격 기준은 [M-C 검증 설계](../experiments/MC_3D_ANIMATION_VALIDATION.md)를 따른다.

**Gate T:** T0 이미지+depth 작은 카메라 pan/dolly 샷 3~5초, foreground/background 가림 및 이미지 찢어짐 확인.

**Gate Shared:** 같은 Director/scene/variant 승인·asset registry·타임라인/편집 범위·메타 구조를 3개 경로가 읽고, 지원하지 않는 기술은 명시적으로 거부.

하나라도 GPU 예산·라이선스·모델/에셋이 부족하면 해당 경로에 `blocked` 기록; 다수 모드 완성 전 제품이 이미 모든 모드를 지원한다고 홍보하지 않는다.
