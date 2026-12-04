# M-C 파일럿 자산 등록부

파일럿에 실제로 사용한 자산의 출처·라이선스·해시. 원본 파일은 Git에 올리지 않는다
(`work/`, `*.blend`, `*.mp4` 제외 규칙). 재현 시 아래 해시로 동일 파일인지 확인한다.

| 자산 | 버전 | 라이선스 | 출처 | 크기 | SHA256 |
|---|---|---|---|---|---|
| Blender | 5.2.5 LTS (Windows x64 ZIP) | GPL-2.0-or-later | <https://www.blender.org/download/> | — | `1fad54a676c3bb08fdcb5a2ae1eaaf02f8c492af02bd5ca292bcdbb28b6bb29a` |
| Rain 캐릭터 | v4 (`.blend`) | CC-BY 4.0 | <https://studio.blender.org/characters/rain/v4/> | 67,313,509 B | `b146bdfe74ead7d80468325a4fb410eb785b6a7c880ad39a69eafb52bf32784d` |

## Rain v4 실측 프로필

`probe_asset.py` 결과 요약(전체: `work/mc3d/probe/rain_probe.json`).

| 항목 | 값 |
|---|---|
| 리그 | `RIG-rain`, 본 2,166개(DEF 392) |
| 메시 | 20개 (`GEO-rain-*`) |
| 애니메이션 클립 | 없음 — 모션은 직접 제작 |
| 키 | 1.68m |
| 정면 | -Y, 왼쪽 +X |
| IK/FK | 커스텀 프로퍼티 `Properties_IKFK` (`ik_leg_left/right`, `ik_arm_left/right`, `ik_spine`, `ik_stretch_arms` …) |
| IK 컨트롤 | `IK-Foot.L/R`, `IK-Hand.L/R` |
| 렌더 제외 | `rain-rig-widgets` 컬렉션, `GEO-rain-body_nomask`, `GEO-rain-eyes_viewport` |

## 사용 조건

- Rain v4는 **CC-BY 4.0**: 결과물에 원작자 표기 필요(예: “Rain character by Blender Studio, CC-BY 4.0”).
- 이 파일럿 영상은 내부 검증용이며, 외부 공개 시 위 표기를 포함한다.
- Mixamo 등 서버 업로드가 필요한 자산은 “로컬 우선” 원칙상 사용하지 않는다.
