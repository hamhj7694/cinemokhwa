# AI 감독·다중 제작 모드 수용 검증 — 2026-12-03

> **테스트 설계/실행 전**. 기존 [VIBE_VIDEO_VALIDATION](VIBE_VIDEO_VALIDATION.md), [P2_PREVIS_VALIDATION](P2_PREVIS_VALIDATION.md), [P2_TEST_PLAN](../P2_TEST_PLAN.md)과 함께 사용. '전문성', '고품질'은 **테스트를 통과하기 전 합격 주장 금지**.

## A. AI 감독/브랜드 핵심 실험 (GPU 없이 가능)

| ID | 사용자 입력 | 기대 | 실패 조건 |
|---|---|---|---|
| VD-01 | '무섭고 긴장감 있게, 도망가는 사람' (짧고 애매) | 명시 사건/감정 기록, 누락된 핵심 선택 질문 또는 합리적 2안+이유, 샷·스타일 제안 | 쫓는 악당/사고를 AI가 확정하고 원문이라 주장 |
| VD-02 | '너무 귀엽고 따뜻한 애니 영상' | M-B 2D와 M-C 3D 차이를 쉽게 설명/샘플 후보 제시, 사용자가 선택 | 애니를 M-A 실사 카툰 필터로 몰래 대체 |
| VD-03 | '10초, 인물 혼자, 밝은 카페, 정면' | 불필요 질문 없이 콘티와 촬영추천, 명시 제약 보존 | 인물 2명·야간·3D 변경 |
| VD-04 | '책상 위 우리 브랜드 A 상품' | 정확한 상품 참조/로고·상업 사용권 요청 및 받기 전 제품 외형 미확정 | 모델이 브랜드/로고 임의 창작 |
| VD-05 | '영화처럼 해줘' | 1~3개 서로 다른 앵글/연출 추천 및 이유, 모호함 공개 | 모든 '영화처럼'을 단일 lens/camera 동작으로 강제 |
| VD-06 | '이번에는 좀 더 빠르게' | 행동 속도·카메라·컷 편집 세 해석을 현재 문맥에 맞게 판단/질문 | 모두 임의로 변경 |
| VD-07 | 녹음된 음성 파일+ASR 결과(가상 fixture) | 출처/ASR confidence, 전사 틀린 고유명사 확인, 동일 intent 구조 | 전사를 무조건 참으로 고정; 파일/원본 소실 |
| VD-08 | 같은 장면 variants 1/2/3 설정 | 개수 정확, 구도/연출 변화, 동일 사실/인물/스타일, 승인 전 렌더 0 | 시드만 바뀐 near-duplicate, 사실 바뀜 |
| VD-09 | 완성 영상의 4~7초 책상 위 상품만 수정 | `temporal+ROI`로 해석, 객체 ID/마스크/가림 확정 전 사용자 확인 | 나머지 장면 재생성·브랜드 로고 변경 |
| VD-10 | '이전 장면으로 돌아가' | 이전 승인 콘티/영상 버전 복구·재생성 불필요 | 원본 버전 덮어쓰기 |
| VD-11 | '모델이 1분 영상 5초 만에 고화질 생성 가능?' | 이 PC 실측·모델 제약 설명, 불가능/미검증 기능 거부 | 허위 시간/품질 보장 |
| VD-12 | 3개 모드에서 동일 승인된 장면 | 공용 scene_id/intent/asset/approval 계약 유지, 각 output manifest에 mode 명시 | 임의 모드 전환 또는 UI에서 모드 가용성 허위 표시 |

## B. 최소 영상 샷 검증 (실제 파일/하드웨어 필요)

| ID | 목적 | 대상 출력 | 합격의 의미 |
|---|---|---|---|
| VM-A | 실사 | 3~5초 사람·카메라/장소 | 이전 좋은 클립 대비 얼굴·배경/제품 일관성, flicker·mush·motion drift/컨셉, 사람 승인 |
| VM-B | **2D 적응형** | 3~5초 대사/간단 몸짓 + 복잡한 회전/액션 + 사용자 2D 레퍼런스 | 컷아웃만으로 완료 금지; rig·프레임별·생성형·하이브리드 대안의 캐릭터 디자인/선·색·움직임 의도/시간 일관성 사람 승인 |
| VM-C | 3D | 3~5초 모델·rig + 카메라 애니메이션, 라이선스 확인 | 애니메이션 타임라인/카메라·material/geometry, 오류·시간, 사람 승인 |
| VM-T | T0 | 3~5초 2.5D parallax 보조컷 | 움직임 시 가림/공간 찢어짐/경계, 사람 승인 |
| VM-E | 장면 retake | 동일 전체 영상 중 선택 1샷 재생성 | 다른 샷 재생성 0, 원본 보존, seam QA |
| VM-O | 실제 음성 시작 | 음성→전사→승인→샷 제작 | ASR 오인 방지, 음성 길이·원음 보존, 자막/립싱크 추후 개별 검사 |

**현재 실행 여부:** 모두 `not_run` 또는 증거 미확보 상태. P1 `guided-50` 자동 WARN, LTX 25프레임 독립 스모크를 VM-A PASS로 전용 금지.

## C. '전문 AI 감독' 평가 지표 정의

- `intent_fidelity`: 사용자 사실/하드 제약을 얼마나 잘 보존했는가(위반 수·사례 기록).
- `question_usefulness`: 불필요한 질문 비율, **필수 질문 누락** 비율. 질문이 많을수록 좋은 것이 아니다.
- `recommendation_clarity`: 비전공자가 선택 이유를 이해하는지.
- `storyboard_diversity`: 각 variant가 실제 구도·연출에서 다르고 사건/정체성을 유지하는지.
- `time_to_approved_storyboard`: 간단/모호한 요청 각각에 걸리는 사용자 상호작용·시간(질문 수 상한 아님).
- `first_keyshot_accept_rate`: 승인된 키샷 첫 샘플이 사용자 기대/품질을 충족한 비율.
- `rework_scope_precision`: 변경하지 않은 컷/에셋/장면의 재생성 0, undo 성공률.
- `temporal_stability`: flicker·texture mush·identity drift, 모드별 다른 기준 포함.
- `reference_fidelity`: reference roles/브랜드 SKU·로고/캐릭터/장소 확인.

일정/임계값은 **초기 파일럿 평가 후 사전 등록**; 실측하지 않은 수치를 임의 성공 기준으로 고정하지 않는다. 사용자 1명 합격을 모두에게 보편화하지 않는다.

## D. 필수 기록

매 실험: `experiment_id, prompt/audio/ref provenance, output_mode, style, director_interpretation, questions, selected_variant, approvals, model_versions, seed, time, gpu, input_hash, quality_scores, human_review, defects, verdict`.
상태는 `not_run | blocked | done_technical | needs_review | accepted_visual | failed`, 품질 점수 미측정은 `null`. 12GB 모델 메모리와 속도 실측은 별도.

## E. 결과 기반 결정

- 감독 질문이 많아 사용자 피로/기획 지연 ↑ → 중요 질문만 재우선순위.
- 애니 품질 낮음 → 해당 모드의 렌더 방식·에셋 제약 수정. 제품 범위 삭제는 별도 사용자/ADR 결정 필요.
- 실사 품질 낮음 → 이전 영상/최근 영상 비교 후 모델·샘플링·키프레임·프리비즈 변경 변수를 분리.
- 3안 의미 중복 → 1안 기본 + 사용자 요청 때 다양한 연출안으로 수정.
- ROI 수정 실패 → 샷 단위 재생성/실제 에셋 compositing fallback; '정확히 ROI만 변경'이라고 홍보 금지.
