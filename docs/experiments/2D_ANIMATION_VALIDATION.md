# 씨네목화 M-B 2D 애니메이션 기법 선택 검증 계획

> 2026-12-03 · **계획/실험 전**. [상세 설계](../specs/ADAPTIVE_2D_ANIMATION_A3_A4.md) · [제품 정의](../product/PRODUCT_NORTH_STAR.md).
> 컷아웃 기술 성공을 최종 품질 성공과 혼동하지 않는다.

## 비교할 샷 (모두 3~5초, 가능하면 동일 캐릭터/색채/배경·타임코드)

| Case | 사용자 목표 | 비교 기술 | 필수 평가 |
|---|---|---|---|
| 2D-01 | 인물이 부드럽게 손짓/대사 | cutout rig, 생성형 2D 후보 | 동작·팔/손 변형, 얼굴/선/채색·시간 안정, 입 모양(후속) |
| 2D-02 | 인물이 전신을 회전하며 달리거나 빠르게 움직임 | frame_by_frame/생성형/hybrid (+cutout 기준군) | 원근·포즈 변화·타이밍·손발/실루엣 자연스러움, identity 유지 |
| 2D-03 | 얼굴의 미묘한 표정 변화 | drawing substitution/partial redraw/generative | 눈·입·표정 정확도, 프레임 흔들림·감정 의도 |
| 2D-04 | 제공한 캐릭터/동화풍 그림을 보존한 움직임 | cutout/frame-by-frame/generative | **사용자 reference fidelity**, 선/색/비율/소품의 정체성 |
| 2D-05 | 사용자 말만으로 새 캐릭터+화풍+장면 생성 | generative still asset + selected method | 키비주얼/캐릭터 sheet 먼저 승인, clip과의 style continuity |
| 2D-06 | 배경 정지·인물 액션 동시 | hybrid vs single technique | 레이어간 선·색/합성 경계, 움직임 자연스러움, 재생성 비용 |

## 사전 고정
- **같은 인물 레퍼런스·캐릭터 디자인/팔레트·동작 시나리오/길이**를 기준으로 비교. 특정 방식만 가능한 기능은 별도 장면으로 실험하고 공정 비교 범위를 명시.
- 화면 출력 fps와 **새 그림 수는 다른 값**. 의도한 on-ones/on-twos/hold과 의도하지 않은 끊김(튐/관절 파손)을 구분.
- 사용한 image/video model/seed, auto layer separation/drawing method, mask quality, rig parameters, GPU VRAM, CPU시간, 합성/인코딩 조건을 기록.
- **사람 육안 평가:** 동작의 의도/기술적 artifact/캐릭터 스타일/선·색 시간 안정·카메라/장면 분위기, 샷별 1~5와 이유.
- 실제 render tool/모델·라이선스/하드웨어 미확인인 방식은 `blocked`로 처리. 자동 좋은 점수 부여 금지.

## 성공/전환 결정
- S1 cutout 기술 검증은 단순 손짓/대사의 **low-complexity baseline**.
- 2D-02와 2D-04처럼 **동작이 크게 변하거나 레퍼런스 충실도가 중요**한 샷에서, 컷아웃이 품질 미달이면 frame-by-frame/생성형/혼합 후보를 시험.
- 기법별 장점을 확인하면 **샷별 method routing** 채택. 공통 2D 스타일·캐릭터·키장면 잠금이 무너지면 사용 불가.
- **M-B의 제품 수준 품질 승인**은 적어도 정적 대화 + 복잡한 액션 + 사용자 지정 스타일 3종 이상에서 사용자 최종 수용 여부를 확인한 뒤 검토. 실제 측정 전 장면 길이·성능 수치 약속 금지.
- 문서/단위 테스트 PASS와 실제 2D 영상의 수용 PASS를 서로 별도로 기록.
