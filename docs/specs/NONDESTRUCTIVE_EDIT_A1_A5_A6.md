# A1/A3/A4/A5/A6 — 비파괴 시간·공간 영상 편집 설계 v0.1

> 2026-12-03 / 구현 전·품질 미검증. 관련 [VIBE_VIDEO_WORKFLOW](../design/VIBE_VIDEO_WORKFLOW.md). 기존 PRD FR-23을 대체하지 않고 구현 가능한 단계로 분리.
> 외부 검토: [LTX in/outpainting](https://docs.ltx.io/open-source-model/feature-guides/editing-effects/in-outpainting/), [SAM 2](https://github.com/facebookresearch/sam2), [LTX image-to-video](https://docs.ltx.io/open-source-model/usage-guides/image-to-video/).
> 외부 문서의 기능 존재와 **씨네목화 RTX3060 12GB의 설치/작동/품질**은 구분.

## 사용자가 할 수 있어야 하는 것

**E1 시간 구간 전체 대체:** 영상 00:04–00:07 블록을 골라 다른 연출로 재생성/삽입(원본 앞뒤 보존).
**E2 특정 공간/물체 대체:** '책상 위 빨간 컵을 우리 브랜드 제품으로 바꿔' → 클릭/박스/마스크/텍스트 객체 지정 + 시간에 따른 타깃 추적.
**E3 시간과 공간 동시 지정:** 00:04–00:07만 브랜드 제품 치환, 나머지 영상/소품 손대지 않음.
**E4 단순 타임라인:** 기존 클립 삭제·자르기·붙이기·샷 순서·자막/색보정 변경 → 가능하면 재생성 없이 FFmpeg 편집.

## 데이터 계약 (H-002 확장 초안)

```json
{
  "schema_version": "p2.edit.v1",
  "edit_id": "edit-001",
  "source_version_id": "clip-001-v1",
  "target": {
    "shot_id": "shot-001",
    "frame_start": 96,
    "frame_end_exclusive": 168,
    "roi": {"mode": "tracked_entity", "entity_id": "product-old-01", "mask_track_uri": null}
  },
  "operation": "replace_product",
  "instruction": "replace bottle on desk with supplied brand A product",
  "new_asset_id": "product-brand-A",
  "preserve": {"outside_time": true, "outside_roi": true, "background": true, "lighting_mood": true},
  "approval": "pending",
  "status": "draft"
}
```

- **프레임 번호는 0기반, 반열린 범위 `[start,end)`**, FPS/영상본 기준. 24fps에서 4~7초 예시는 [96,168). 오디오 시간 매핑 별도.
- `source_version_id`는 변경되지 않는 원본 편집 노드, `edit_id`는 새 변경 작업 ID. 새 영상은 새 `clip_version_id`; 원본 덮어쓰기 금지.
- `target.roi`: `none | static_mask | tracked_entity | propagated_mask`. 복수 객체/겹치는 위치는 사용자에게 대상 재확인 요청. 이름만으로 명확하지 않으면 자동 승인 금지.
- `mask_track_uri`는 각 프레임의 마스크 참조; 가림/화면 밖/재등장 상태 별도 기록. `entity_id`와 실제 수정 대상 소스 구간의 연결이 반드시 유효해야 한다.
- 프롬프트만 바뀌었다고 모든 원본·프레임·asset과 이전 선택이 삭제되지 않아야 한다.

## 편집 전략 라우터

1. **clip/timeline only:** 컷/트림/순서/음성/자막/크로스페이드 → 영상 생성 **없이** FFmpeg 비파괴 조립.
2. **retake temporal:** 선택 구간 전체를 다시 생성. 시작/끝 연속 프레임 조건/키프레임/움직임을 이용. **원본 경계 두 곳**이 자연스러운지 검사(색·인물·동작·오디오).
3. **static ROI:** 배경 고정 또는 정지 제품일 때 첫 프레임 mask → ROI 이미지 편집 → 조건 충족 시 합성 및 프레임 트래킹.
4. **moving ROI:** 세그먼테이션/추적(SAM2 후보) → 프레임별 mask + occlusion → 비디오 인페인팅 또는 compositing → 경계 블렌딩/시간 일관성 QA.
5. **ad-product exact:** SKU/패키지/로고/브랜드 color가 정확해야 하면 실제 소스 에셋과 기하 투영·motion tracking·deterministic compositing **우선**. 생성형은 그림자/반사/주변 조화에 제한적으로 적용.
6. **unsupported/blocked:** 필요한 객체 추적·IC-LoRA/VRAM·제품 asset이 없으면 '안전하게 정확히 수정 가능'이라고 주장하지 않고 fallback 선택(전체 샷 재생성/수동 오버레이/기능 불가).

## 기술 검증의 구분

- LTX 공식 inpainting/outpainting은 mask-aware IC-LoRA 워크플로가 공개돼 있지만 **이 저장소에는 해당 adapter·모델 설치가 검증되지 않았다**.
- SAM 2는 비디오 객체 segmentation과 mask propagation의 후보지만 CPU/GPU 속도·12GB 동시 실행은 별도 검증 필요.
- 제품 로고/텍스트 정확도는 생성형 모델 단독 신뢰 금지. 광고물은 사용자 제공 상품 실사/PNG와 합성 방식 우선.
- 동적 가림(손이 제품을 가린다), 반사·유리·그림자·전경과 배경 분리가 어려운 사례는 단순 마스크 성공을 전체 품질 성공으로 보지 않는다.

## 품질·보존 기준
- 시간 밖: 원본 프레임/오디오 유지. 인코딩 후 픽셀 차이는 재인코딩에 영향 받으므로 **렌더 전 원본 비교** 또는 lossless/동일 설정의 마스크 외 영역 비교 규칙 명시.
- 공간 밖: 생성 결과를 원본 위에 mask composite해 **사용자가 선택하지 않은 영역을 복원**하고, 경계 feather/잔상/마스크 누락 검사.
- 시간 경계: 양 끝 최소 2~3 프레임 및 필요 시 전후 여러 프레임의 인물·위치·빛·움직임/음성 연속성 평가.
- 합성 보정이 로고를 변형시키면 브랜딩 정확도 실패. 사용자가 실제 제품을 확인/승인할 것.
- 수정 전후 A/B + undo/redo/롤백, `source_version_id`의 불변성, 다른 샷 캐시 불변성 자동테스트.
- 12GB에서 성능/안정성, 비디오 인페인팅의 재현성, 품질·소요 비용을 **실험 전에 성공이라고 주장 금지**.

## 개발 단계/유효성 테스트
**E0** 단순 타임라인/샷 재생성·캐시/버전.
**E1** [96,168) 시간 블록 retake, 시작/끝 프레임, 가장자리 이음새.
**E2** 정지 배경의 제품 1개를 실제 이미지 합성, mask 경계 보존.
**E3** 카메라 이동 + 움직이는 제품, mask propagation/occlusion, ROI 바깥 변화 검사.
**E4** LTX local inpainting, 비교군 E2/E3 vs 전용 합성, 모델·VRAM·라이선스/시간 기록.
**E5** 브랜드 로고/라벨 가독성·같은 SKU 24fps 전 구간 정체성 육안 승인.

**순서:** 시간 블록 작업 → 정적 ROI 편집 → 동적 ROI/세그먼테이션 → 고정밀 브랜드 제품 교체. 사용자에게 고급 기능이 구현됐다고 조기 표시하지 않는다.
