# M-C 3D 파일럿 툴킷

M-C(최종 3D 렌더) 경로를 실제로 한 번 관통하기 위한 최소 파이프라인.
기획: [`docs/specs/MC_3D_ANIMATION_PIPELINE.md`](../../docs/specs/MC_3D_ANIMATION_PIPELINE.md)
검증: [`docs/experiments/MC_3D_ANIMATION_VALIDATION.md`](../../docs/experiments/MC_3D_ANIMATION_VALIDATION.md)

## 구성

| 파일 | 역할 | Blender 필요 |
|---|---|---|
| `motion.py` | 샷 모션 스펙(순수 파이썬). 프레임별 루트/발/손/머리 월드 좌표 | 아니오 |
| `build_pilot.py` | `.blend` 로드 → 세트/조명/카메라 → IK 타깃 베이킹 → EEVEE 렌더 | 예 |
| `probe_asset.py` | `.blend`의 본/메시/액션/커스텀 프로퍼티 실측 → JSON | 예 |
| `render_check.py` | MP4 fps/프레임/해상도/밝기/이동 검사 + 콘택트시트 | 아니오 |

## 실행 순서

```powershell
# 0) Blender 포터블 (예: 5.2.5 LTS Windows x64 ZIP)
$blender = "C:\path\to\blender.exe"
$asset   = "C:\path\to\rain_v4.blend"
$out     = "work\mc3d\pilot"

# 1) 자산 실측 (본 수/리그 구조/액션 확인)
& $blender --background --factory-startup --python tools/mc3d/probe_asset.py -- $asset work\mc3d\probe

# 2) 오프라인 모션 검증 (Blender 없이)
python tests/test_mc3d_motion.py

# 3) 정지 프레임으로 구도/조명 확인
& $blender --background --factory-startup --python tools/mc3d/build_pilot.py -- `
    $asset $out --still-only --still-frames 8,34,68,94 --res 1280x720 --samples 48

# 4) 전체 렌더 (108f @ 24fps, H.264 MP4)
& $blender --background --factory-startup --python tools/mc3d/build_pilot.py -- `
    $asset $out --res 1280x720 --samples 48

# 5) 산출물 기술 검증 + 콘택트시트
python tools/mc3d/render_check.py $out\mc3d_pilot_walk_stop_wave.mp4 $out --report $out\build_report.json
```

## 설계 메모

- **모션은 코드가 아니라 데이터:** `motion.py`는 "무엇을 언제 어디로"만 정한다. 리타기팅·AI 모션·수동 보정을 같은 인터페이스(프레임별 월드 타깃)로 끼워 넣을 수 있게 한 경계다.
- **IK 컨트롤만 사용:** Rain v4는 IK/FK 전환이 스냅 없이 이뤄지면 포즈가 붕괴한다. 그래서 `IK-Foot.*`/`IK-Hand.*`를 월드 타깃으로 배치하고 `ROOT`/`FK-Head`만 회전한다.
- **접지 고정:** 접지 구간의 발 타깃은 착지 시점 월드 좌표에 완전히 고정한다. 정지 후 스탠스로 미끄러뜨리지 않고, 멈춘 발 위치를 그대로 유지한다(`FOOT_L_STOP`/`FOOT_R_STOP`).
- **반복 보정:** IK 컨트롤의 부모 체인이 발을 따라오는 구조라 `pose.matrix` 대입 후 depsgraph를 갱신하는 3회 보정으로 잔차 ≤2mm를 만든다.
- **렌더:** Blender 5.x는 `image_settings.media_type`을 `VIDEO`로 두고 `file_format="FFMPEG"`를 써야 한다(4.x와 다름).
- **QC:** `render_check.py`는 기술 검증만 한다. 24fps 육안 수용(MCV-12)은 사람이 별도로 판정한다.

## 산출물 위치

`work/`는 Git 제외 대상이다. 파일럿 산출물은 `work/mc3d/pilot/`에 남는다.

```text
pilot/
  mc3d_pilot_walk_stop_wave.mp4   # 최종 영상 108f @ 24fps
  stills/frame_*.png              # 스틸
  contact_sheet.png               # 12열 콘택트시트
  build_report.json               # 설정·IK 잔차·소요 시간
  render_check.json               # fps/프레임/밝기/이동 검사
```

## B-02 clay 프리비즈

위의 `$blender`, `$asset`을 사용한다. 샷은 `B-S1`, `B-S2`, `B-S3a`, `B-S3b`, `B-S3c` 중 하나를 지정한다.

```powershell
$out = 'work/mc3d/previs/B-S1'
& $blender --background --factory-startup --python tools/mc3d/build_previs.py -- $asset $out --shot B-S1
python tools/mc3d/previs_debug_overlay.py "$out/control.json" "$out/clean.mp4" "$out/debug.mp4"
python tools/mc3d/render_check.py "$out/clean.mp4" $out --expected-frames 108
```

- 기본값은 24fps, 1280×720, EEVEE 16 samples. `--still-only`는 영상 렌더를 생략한다.
- 매 실행은 `stills/frame_XXX.png` 4장, `control.json`, `manifest.json`을 남긴다. 영상 렌더 시 `clean.mp4`가 추가된다.
- `debug.mp4`는 내부 검수용이다. 인코딩에는 H.264 지원 OpenCV 또는 로컬 FFmpeg(`PATH` / `CINEMOKHWA_FFMPEG`)가 필요하다.
- `render_check.py`는 기본 해상도 기준이다. `B-S2`는 `--expected-frames 96`을 사용한다.
