# AERIS-01 验证记录（verify_report.md）

- 时间：2026-12-29（Asia/Shanghai）
- 环境：Windows 11 x64，Blender 5.3.1（build 2026-12-08），i7-14700KF，64GB RAM，RTX 4070 12G
- 命令：`& "D:\Blender\blender.exe" -b "AERIS01_quadcopter_drone.blend" --factory-startup --python "verify.py"`
- 性质：只读（不改 .blend；在内存里改 PARAMS / 帧 / 动作，结束时恢复 ACT_Hover frame 1 与默认 PARAMS）

## 结果：SUMMARY 21 / 21 PASSED

```
OPEN_OK 5.3.1
BLEND D:\接单\02-订单\23337-无人机\AERIS01_quadcopter_drone.blend
MESHES 88 DRONE_MESHES 81
ARMATURES 1 BONES 46
ACTIONS 2 MATERIALS 13
CAMERAS 5 LIGHTS 3
EXTERNAL_PATHS 0
FILE_IMAGES 0
FRAMES 1 240 FPS 24
DRIVERS 13 INVALID 0
PASS A 45+ drone meshes, each with an enabled Armature modifier pointing at RIG_AERIS | drone_meshes=81
PASS A2 native modifiers preserved unapplied (Body_Shell Bevel+Subsurf, Battery_Pack Bevel, Gimbal_Camera Bevel) | Body_Shell=['BEVEL', 'SUBSURF', 'ARMATURE']
PASS B armature has 40+ bones and all body/arm/prop/gimbal/gear bones | bones=46 missing=[]
PASS B2 arm chain hierarchy hinge->arm->motor->prop->blade and gimbal chain | arms_ok=True gimbal_parents=gimbal_yaw/gimbal_pitch/camera
PASS C every vertex of every drone mesh has a positive vertex-group weight | unweighted=[]
PASS C2 named parts are bound to the expected bones (body/battery/prop/blade/gimbal/skid) | checked 6 parts
PASS D no external paths / no image textures / >=10 materials | materials=13
PASS E ACT_Hover and ACT_Tilt actions exist with dense keyframes | fcurves hover=276 tilt=276
PASS F 7 PARAMS properties exist | keys=['arm_fold', 'throttle', 'gimbal_pitch', 'gimbal_yaw', 'led_glow', 'battery_led', 'lens_mm']
PASS G drivers: 7 param groups (4 arm_fold + 4 throttle + 2 gimbal + 2 LED + 1 lens), all valid | total=13 invalid=0
PASS H 4 stage cameras + onboard = 5 cameras, 3 lights, 240 frames @24fps | cameras=5 lights=3 frames=1..240 fps=24
PASS I arm_fold 0->1 moves all four arm tips >0.15m and restores | displacements=FL:0.81, FR:0.81, RL:0.81, RR:0.81 restore_err=0.0000
PASS J throttle=1 spins prop.FL by >3 rad between frame 1 and 15; throttle=0 keeps it still | spin angle 0.00 -> 12.60, zero-throttle 0.00 -> 0.00
PASS K gimbal_pitch 0->0.6 moves the camera/gimbal >0.03m | camera_disp=0.073
PASS L gimbal_yaw 0->0.8 moves the camera/gimbal sideways >0.03m | camera_disp=0.162 camera_x=-0.152
PASS M led_glow 0->1 raises MAT_LED_Cyan Emission Strength | emission 6.20 -> 12.00
PASS N battery_led 0->0.8 raises MAT_LED_Red Emission Strength | emission 0.40 -> 8.08
PASS O lens_mm 24->35 sets CAM_Onboard.data.lens to 35 | lens 24.0 -> 35.0
PASS P ACT_Hover body bone bobs vertically (frames 1/60/120 differ >0.05m) | body_z f1=0.500 f60=0.595 f120=0.540
PASS Q ACT_Tilt changes body bone pitch/roll at frame 60 | rot delta=0.144
PASS R no invalid drivers, scene returned to ACT_Hover frame 1, 240 frames | invalid=0 frame_end=240
SUMMARY 21 / 21 PASSED
```

## 测试分组

| 组 | 项 | 说明 |
|---|---|---|
| 结构 | A–H | 81 无人机 Mesh 全有启用的 Armature 修改器；原生 Bevel/Subsurf 保留；46 骨、臂链/云台链父子关系正确；所有顶点有权重；13 材质无外部；2 Action ×276 F-Curve；7 PARAMS；13 个有效驱动；5 相机 3 灯 240 帧 |
| 折叠 | I | arm_fold 0→1：四臂端位移各 0.81 m；还原误差 0.0000 |
| 动力 | J | throttle=1：prop.FL 第 1→15 帧 0→12.60 rad；throttle=0：0→0 |
| 云台 | K–L | gimbal_pitch 0.6 → 相机位移 0.073 m；gimbal_yaw 0.8 → 0.162 m（x=−0.152） |
| LED / 镜头 | M–O | led_glow 6.20→12.00；battery_led 0.40→8.08；lens_mm 24→35 |
| 动画 | P–Q | ACT_Hover body z 0.500/0.595/0.540；ACT_Tilt 旋转差 0.144 rad |
| 收尾 | R | 0 无效驱动，回到 ACT_Hover frame 1、240 帧 |

## 截图 / 预览

- `screenshots/01_hero.png`（CAM_Hero，展开悬停）
- `screenshots/02_folded.png`（arm_fold=1，CAM_Hero）
- `screenshots/03_topdown.png`（CAM_Top 正交，ortho_scale 3.1）
- `screenshots/04_gimbal_closeup.png`（CAM_Closeup；内存中 gimbal_pitch=0.45、gimbal_yaw=0.25）
- `preview_10s.mp4`：240 帧，960×540，24fps，10.000 s；1–120 CAM_Hero 悬停旋转 → 121–180 CAM_Top 折叠（arm_fold 0→1）→ 181–240 CAM_Hero 展开（arm_fold 1→0）；逐帧由 `render_anim.py` 设 PARAMS。
