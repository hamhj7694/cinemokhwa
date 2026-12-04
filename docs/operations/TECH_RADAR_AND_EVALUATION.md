# 씨네목화 기술 레이더·도입 검증 절차 (2026-12-03)

> **상태:** 기술 조사와 채택 판단을 위한 **운영 규칙**. 후보가 언급됐다고 설치·적용·실행·품질 검증이 끝난 것은 아니다.
> 제품 기준: [제품 북극성](../product/PRODUCT_NORTH_STAR.md) · [M-A/B/C/T0 기획 보존](../product/ORIGINAL_SCOPE_TRACEABILITY.md).
> **기술 도입 최종 승인:** [OWNER_DECISION_GATES](OWNER_DECISION_GATES.md). 실행 절차: [AGENT_EXECUTION_PLAYBOOK](AGENT_EXECUTION_PLAYBOOK.md).

## 1. 원칙: 가장 최신 모델 ≠ 가장 좋은 영상

씨네목화가 최적화할 대상은 **사용자가 자연어·음성·레퍼런스로 표현한 의도에 부합하는, 안정적이고 수정 가능한 고품질 실사·2D·3D 영상**이다.
기술 선택은 정확한 품질·캐릭터/배경 일관성·프롬프트/카메라 제어력·사용자 승인/부분 수정 가능성·실행 시간/VRAM·운영비·라이선스·안전/재현성을 함께 평가한다.

- **기술 조사 범위는 넓게**: 기존 엔진만 고집하지 않고 오픈소스 모델·공식 배포 워크플로·논문·실제 재현 코드·필요한 경우 상용/API 후보도 조사할 수 있다.
- **도입 범위는 좁게**: 조사했다고 모두 설치/전환하지 않는다. 변경의 목적은 구체적인 실패 증상을 개선하는 것이다.
- **최신성 재검증**: 중요한 기능 티켓 착수 전과 새로운 모델/노드 교체 제안 시 최신 공식 릴리스, 지원 모델/노드 버전, 설치/모델 라이선스, 변경 이력을 다시 확인. 날짜와 URL을 기록. 오래된 결과의 재사용은 '역사 근거'라고 명시.
- **오픈소스/로컬 우선은 현재 범위 유지**: 클라우드 전송/유료 API 사용은 후보 **연구**는 가능하지만 실제 업로드·설치·비용 집행은 오너 승인 필요.
- 사용자 제공 이미지/음성/영상, 로고/브랜드 파일을 외부 AI 서비스·원격 추론에 보내기 전에도 **명시 승인** 필수. 민감한 샘플을 공개 이슈/PR에 업로드하지 않는다.
- 신규 2D가 반드시 컷아웃이어야 한다거나, 실사가 반드시 LTX여야 한다거나, 프리비즈가 모든 샷에 필요하다는 고정 관념 금지.

## 2. 기능별 비교 조사 대상 (예시, 2026-12-03 조회; '최신 세계 1위' 아님)

| 기술 영역 | 조사할 기능/후보 | 현재 판단 | 증거/주의 |
|---|---|---|---|
| M-A 실사 영상 | 기존 Wan2.2 기준선 vs LTX-2.5 공식 I2V / First+Last / two-stage | 비교 필요 | [LTX 공식 I2V](https://docs.ltx.io/open-source-model/usage-guides/image-to-video/) 및 [워크플로 호환](https://docs.ltx.io/open-source-model/reference/workflow-asset-compatibility/) 참고. 현재 씨네목화 P2 완결 품질 미승인 |
| 공간·카메라/모션 제어 | Blender 가이드, LTX Layout-to-Render, sparse-track Motion Control | 연구 후보 | [LTX Motion Control](https://docs.ltx.io/open-source-model/feature-guides/structural-control/motion-control/). 가이드 종류·필요한 모델 자산·VRAM 별도 |
| M-B 고급 2D | 리깅/컷아웃·프레임별 작화·생성형 2D·혼합 | 기존 [적응형 2D 명세](../specs/ADAPTIVE_2D_ANIMATION_A3_A4.md)에 따라 비교 | **캐릭터/선/색/움직임 품질**이 채택 기준. [Blender Grease Pencil](https://docs.blender.org/manual/en/4.5/editors/dope_sheet/modes/grease_pencil.html) 관련 기능 존재 자체는 E2E 자동화 근거 아님 |
| M-C 3D 최종 애니 | Blender 애니메이션·리그/카메라·렌더링, 재사용 가능한 자산 | 독립 파일럿 필요 | 실사 Blender 프리비즈와 M-C 최종 3D는 다름. 후보: Rigify/기존 rig, UniRig(MIT, 8GB 경계), TRELLIS.2(24GB·Linux), Hunyuan3D(대한민국 라이선스 제외). 상세 [M-C 제작 방식](../specs/MC_3D_ANIMATION_PIPELINE.md) |
| 시간/영역 수정 | 샷 교체, 비디오 마스크 추적, 인페인팅/합성 | 단계적 연구 | [SAM 2 공식 repo](https://github.com/facebookresearch/sam2): 비디오 마스크 전파 후보. 편집한 상품 라벨이 원본과 같다는 보장 아님 |
| AI 감독/이해 | 제약 추출·질문 정책·레퍼런스 이해·카메라 명세, 텍스트/음성/영상 인풋 | GPU 없는 구조/평가부터 | 간단한 요청, 과잉 추론, 브랜드 객체 동일성, 1~3 콘티 차별화를 검증 |
| 오디오/나레이션 | ASR·TTS·립싱크·음성 보존·자막·BGM | 초기 기능 보존, 도입 전 개별 기술 조사 | 언어·발화시간·저작권·인물 권리·모드별 동기화 평가 |

이 표는 **발견된 공식 사례의 일부**다. 매 티켓의 담당 에이전트는 그 시점에 실제 후보를 새로 조사하고, 최소 기준선 + 유력 대안(가능하면 2종 이상) + 도입하지 않을 이유도 기록해야 한다. 절대 '모든 최신 AI를 조사 완료'라고 주장하지 않는다.

## 3. 기술 제안서 필수 포맷 (`TECH_EVALUATION`)

1. **문제/목표:** 사용자가 느끼는 어떤 결함이나 미지원 기능을 해결하는가 (예: 얼굴 뭉개짐, 2D 움직임 부자연스러움).
2. **현재 기준선:** 기존 엔진 버전/설정/원본 영상·인풋/실측/실패 기록.
3. **후보 목록:** 이름·모델/노드/코드 정확한 버전·출시/업데이트 확인일·공식 문서 URL·라이선스·권한/데이터 외부 전송 여부.
4. **입력/출력 호환:** 키프레임/비디오/레퍼런스/마스크, fps/length·resolution·오디오/샷 ID·에셋 관리.
5. **현장 실행성:** RTX 3060 12GB 기준 VRAM 실측, wall-clock, 설치 전제, CPU 사용, 허용 드라이버/ComfyUI 버전, 대체 실행 환경. 실행 안 했으면 `unmeasured`.
6. **품질 비교:** 동일 시나리오·가능한 한 동일 첫 이미지/참조/길이/평가 기준. seed는 엔진 간 의미가 달라 무조건 같은 seed가 공정성 보장하지 않음. 사용자 육안 승인/실패 원인·영상 예시 포함.
7. **회귀 영향:** P1 Wan/기존 결과, 실사/2D/3D/T0, 콘티/승인·ROI·에셋·오디오·캐시; rollback 필요.
8. **대안/선택 근거:** 현재 방식 유지 / 대안 도입 / 혼합 경로 / 연기 중 추천 1안과 불확실성.
9. **승인 필요 여부:** [오너 결정 기준](OWNER_DECISION_GATES.md)에 따라 `proposed → awaiting_owner_approval → approved/rejected/deferred`.

## 4. 기술 변경 통제 흐름

```text
기능/품질 문제 확인
 → 최신 공식 릴리스·모델·재현 코드 조사
 → 라이선스·RTX3060 12GB·참조 데이터의 제약 선별
 → 후보를 표준 형식으로 비교
 → (범위가 작은 경우) mock/짧은 feasibility spike
 → 사용자에게 1페이지 결정 제안
 → 중요 결정은 사용자 승인
 → 별도 브랜치에서 최소 구현 + 동일 기준선 A/B
 → 자동 QA + 인간 시각 검증
 → 승인된 경우에만 기본 모델/워크플로 전환
 → 벤치마크 기록·롤백 가능 상태 유지
```

**중요:** 사용자는 최신 기술의 조사·추천을 허용했지만, 어떤 최신 기술이든 **자동 실제 적용**을 허용한 것은 아니다. 특히 핵심 모델 교체·유료 API/외부 전송·제품 범위/아키텍처/상업 라이선스의 선택은 오너 게이트를 통과해야 한다.

## 5. 갱신 단위

- 새 기술·버전 변경 이슈/PR을 만들 때 **조사 날짜, 원본 링크, 실측 여부**를 함께 업데이트.
- 신규 큰 마일스톤 전에는 공식 문서·릴리스/지원 상태를 다시 확인.
- 중요한 사실이 30일 이상 묵었거나 새 릴리스가 발견되면 사용 전 재검증(30일은 **운영상 권장값**, 외부 사실 아님).
- 속도·품질·VRAM 수치는 엔진·워크플로·설정·하드웨어·측정일 없이는 다른 모델과 비교하지 않는다.

## 6. 리서치 기록 템플릿

```text
Ticket:
Date (Asia/Seoul):
Feature/Failure:
Baseline artifact (local URI+digest, no personal media in Git):
Candidate name + exact version:
Official changelog/documentation URLs:
License / model usage limits / data residency:
Required input / output / supported workflow:
Claimed specs (source, not our test):
Local feasibility status (not_run / blocked / smoke_pass / visually_accepted):
VRAM/time observed (or null):
A/B quality metrics + human notes:
Risk & rollback:
Recommendation: adopt / trial / retain / reject / defer
Owner decision required: yes/no and reason
```
