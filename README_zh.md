# AERIS-01 · 四轴折叠航拍无人机（器物/产品/静物 · 专家 GT）

Blender 5.3.1 原生工程（GT / 参考产物）· 方向：器物 / 产品 / 静物 · 对象：无人机 · 复杂度：专家

## 是什么

一个可直接拆题的无人机原生工程：「AERIS-01 四轴折叠航拍无人机」——石墨碳纤机身 + 橙色警示条、可折叠四臂、4 组无刷电机 + 4 副三叶螺旋桨、下挂三轴云台相机、电池/GPS/天线/散热口/LED/顶丝、铝合金起落架，放在带橙色圆环的停机坪上。全部由 `make_aeris01.py`（bpy / bmesh）本机生成，**零外部模型、贴图、HDRI、字体、插件**。

- 文件：`AERIS01_quadcopter_drone.blend`
- Blender 版本：**5.3.1**（只在 5.3.1 上验证）
- 含：
  - **81 个可编辑无人机 Mesh**（机身 22 / 折叠臂 12 / 动力组 12 / 螺旋桨 16 / 云台 9 / 起落架 10），每个都挂了**未 Apply 的 Armature 修改器**指向 `RIG_AERIS`，并按部件写入顶点组
  - **46 骨 Armature `RIG_AERIS`**：root → body → `hinge.FL/FR/RL/RR` → `arm.*` → `motor.*` → `prop.*` → `blade1/2/3.*`；body → gimbal_yaw → gimbal_pitch → camera → gimbal_focus / gimbal_sensor；body → battery/battery_latch/gps/power_button/antenna.L/R/canopy/leg.L/R → skid.L/R
  - **原生修改器保留**：Body_Shell 的 Bevel + Subdivision、Battery_Pack 的 Bevel、Gimbal_Camera 的 Bevel（全部未 Apply）
  - **13 条有效驱动**：arm_fold ×4（4 个 hinge 骨折叠）、throttle ×4（4 个 prop 骨旋转，含 frame 表达式）、gimbal_pitch、gimbal_yaw、led_glow（MAT_LED_Cyan 发光强度）、battery_led（MAT_LED_Red 发光强度）、lens_mm（CAM_Onboard.data.lens）
  - **2 段 Action**：`ACT_Hover`（1–240，body 骨 Z 起伏 + 轻微 pitch/roll）、`ACT_Tilt`（1–240，body 姿态扫动），各 276 条 F-Curve，fake user 保存
  - **7 个 PARAMS**：arm_fold / throttle / gimbal_pitch / gimbal_yaw / led_glow / battery_led / lens_mm
  - **13 个程序化材质**（碳纤石墨/哑光黑塑料/阳极铝/铜绕组/光学玻璃/镜片镀膜/橙警示漆/白丝印/LED 青/LED 红/橡胶/深蓝背景/停机坪）+ 5 台相机（4 台舞台相机 + `CAM_Onboard` 机载相机）+ 3 盏 Area 灯 + 240 帧 @24fps
- 不含：Simulation、Geometry Nodes、第三方贴图/模型/HDRI/字体/插件；`bpy.utils.blend_paths()` 为空，无文件贴图。

## 文件

| 文件 | 内容 |
|---|---|
| `AERIS01_quadcopter_drone.blend` | 交付工程 |
| `README_zh.md` / `LICENSE_grant.md` | 说明 / 来源与授权 |
| `screenshots/01_hero.png` | 展开悬停，CAM_Hero（1280×720） |
| `screenshots/02_folded.png` | `PARAMS.arm_fold=1` 折叠态，CAM_Hero |
| `screenshots/03_topdown.png` | CAM_Top 正交俯视（ortho_scale 3.1） |
| `screenshots/04_gimbal_closeup.png` | 云台相机特写（gimbal_pitch=0.45、gimbal_yaw=0.25 内存中设定），CAM_Closeup |
| `make_aeris01.py` | 生成脚本（bpy headless 一键重建） |
| `verify.py` | 验收脚本（只读，21 项断言） |
| `verify_output.txt` / `verify_report.md` | 实跑输出与记录 |
| `render_stills.py` / `render_anim.py` | 截图 / 240 帧预览渲染脚本 |
| `preview_10s.mp4` | 10.000 s，960×540，24fps（悬停旋转 → 俯视折叠 → 展开） |

## 部件明细（81 个无人机 Mesh）

- **机身 22**：Body_Shell（Bevel+Subsurf）、Body_Top、Body_Bottom、Body_Stripe_L/R、Battery_Pack（Bevel）、Battery_Label、Battery_Latch、GPS_Module、Power_Button、Vent_1..3、Top_Screw_1..4、LED_Front_L/R、LED_Rear、Antenna_L/R
- **折叠臂 12**：Hinge_FL/FR/RL/RR、Arm_FL/FR/RL/RR、Arm_Latch_FL/FR/RL/RR
- **动力组 12**：Motor_FL/FR/RL/RR、MotorBell_*、MotorShaft_*
- **螺旋桨 16**：PropHub_FL/FR/RL/RR、PropBlade1/2/3_FL/FR/RL/RR（每副 3 叶，黑桨 + 橙桨尖）
- **云台相机 9**：Gimbal_YawMount、Gimbal_Arm_L/R、Gimbal_Camera（Bevel）、Gimbal_Lens、Gimbal_LensRing、Gimbal_Glass、Gimbal_Sensor、Gimbal_Ribbon
- **起落架 10**：Skid_L/R、Skid_Strut_F_L/R、Skid_Strut_R_L/R、Skid_Foot_FL/FR/RL/RR（4 个橡胶脚垫）

## 骨架 `RIG_AERIS`（46 骨）

- 机身：root → body → canopy / battery → battery_latch / gps / power_button / antenna.L/R
- 4 条臂链：`hinge.FL/FR/RL/RR`（垂直铰链骨）→ `arm.*` → `motor.*` → `prop.*`（垂直转轴骨）→ `blade1/2/3.*`（3 片桨叶骨，可做桨距）
- 云台：`gimbal_yaw` → `gimbal_pitch` → `camera` → `gimbal_focus` / `gimbal_sensor`
- 起落架：`leg.L/R` → `skid.L/R`
- Bone Collections：Deform Bones / Control Bones；root、body 有自定义圆环 Widget
- 蒙皮：刚性权重（每个部件绑定一根骨，权重 1.0；螺旋桨按桨叶分 3 骨）；所有 Armature 修改器未 Apply。

## PARAMS（空物体，7 个属性）

| 属性 | 默认 | 范围 | 驱动 / 效果 |
|---|---:|---:|---|
| `arm_fold` | 0 | 0..1 | 4 个 hinge 骨绕本地 Y（世界 Z）旋转：FL −1.9·v、FR +1.9·v、RL +1.9·v、RR −1.9·v rad |
| `throttle` | 0.5 | 0..1 | 4 个 prop 骨 `rotation_euler[1] = (frame − 1) × v × 0.9`（frame1 为 0；throttle 0 停转） |
| `gimbal_pitch` | 0 | -1..1 | `gimbal_pitch` 骨 rotation_euler[0] = v×0.55 rad |
| `gimbal_yaw` | 0 | -1..1 | `gimbal_yaw` 骨 rotation_euler[1] = v×0.9 rad |
| `led_glow` | 0.5 | 0..1 | MAT_LED_Cyan 的 Emission Strength = 0.4 + v×11.6 |
| `battery_led` | 0.8 | 0..1 | MAT_LED_Red 的 Emission Strength = 0.4 + v×9.6 |
| `lens_mm` | 24 | 18..70 | CAM_Onboard.data.lens（机载相机焦距 mm） |

改完参数后：`PARAMS.update_tag(); bpy.context.view_layer.update()`。

## 相机 / 灯 / 舞台

- `CAM_Hero`（2.2, −3.4, 1.55）→ (0,0,0.5)，50 mm；`CAM_Front`（0, −4.0, 0.95）→ 中心，50 mm；`CAM_Top` 正交俯视，ortho_scale **3.1**；`CAM_Closeup`（0.60, −1.20, 0.62）→ 云台，70 mm；`CAM_Onboard` 机载相机（parent = 骨 `gimbal_focus`，焦距驱动）
- `LIGHT_Key`（Area 520 W 暖）、`LIGHT_Fill`（Area 160 W 冷）、`LIGHT_Rim`（Area 380 W 暖）
- `STAGE_Cyclorama`（深蓝灰弧面）+ `STAGE_Pad`（圆形停机坪）、`STAGE_PadRing`（橙环）、`STAGE_PadMark_A/B`（白色十字）

## 验证（headless，只读，**21 / 21 PASSED**）

```powershell
& 'D:\Blender\blender.exe' -b 'D:\接单\02-订单\23337-无人机\AERIS01_quadcopter_drone.blend' --factory-startup --python 'D:\接单\02-订单\23337-无人机\verify.py'
```

实测输出摘要（原文见 `verify_output.txt`）：

```
OPEN_OK 5.3.1
MESHES 88 DRONE_MESHES 81
ARMATURES 1 BONES 46
ACTIONS 2 MATERIALS 13
CAMERAS 5 LIGHTS 3
EXTERNAL_PATHS 0
FILE_IMAGES 0
FRAMES 1 240 FPS 24
DRIVERS 13 INVALID 0
PASS A 45+ drone meshes, each with an enabled Armature modifier pointing at RIG_AERIS | drone_meshes=81
PASS A2 native modifiers preserved unapplied (Body_Shell Bevel+Subsurf, Battery_Pack Bevel, Gimbal_Camera Bevel)
PASS B armature has 40+ bones and all body/arm/prop/gimbal/gear bones | bones=46 missing=[]
PASS B2 arm chain hierarchy hinge->arm->motor->prop->blade and gimbal chain
PASS C every vertex of every drone mesh has a positive vertex-group weight | unweighted=[]
PASS C2 named parts are bound to the expected bones ... | checked 6 parts
PASS D no external paths / no image textures / >=10 materials | materials=13
PASS E ACT_Hover and ACT_Tilt actions exist with dense keyframes | fcurves hover=276 tilt=276
PASS F 7 PARAMS properties exist | keys=[arm_fold, throttle, gimbal_pitch, gimbal_yaw, led_glow, battery_led, lens_mm]
PASS G drivers: 7 param groups (4 arm_fold + 4 throttle + 2 gimbal + 2 LED + 1 lens), all valid | total=13 invalid=0
PASS H 4 stage cameras + onboard = 5 cameras, 3 lights, 240 frames @24fps
PASS I arm_fold 0->1 moves all four arm tips >0.15m and restores | FL:0.81 FR:0.81 RL:0.81 RR:0.81 restore_err=0.0000
PASS J throttle=1 spins prop.FL by >3 rad between frame 1 and 15; throttle=0 keeps it still | 0.00 -> 12.60; zero-throttle 0.00 -> 0.00
PASS K gimbal_pitch 0->0.6 moves the camera/gimbal >0.03m | camera_disp=0.073
PASS L gimbal_yaw 0->0.8 moves the camera/gimbal sideways >0.03m | camera_disp=0.162 camera_x=-0.152
PASS M led_glow 0->1 raises MAT_LED_Cyan Emission Strength | emission 6.20 -> 12.00
PASS N battery_led 0->0.8 raises MAT_LED_Red Emission Strength | emission 0.40 -> 8.08
PASS O lens_mm 24->35 sets CAM_Onboard.data.lens to 35 | lens 24.0 -> 35.0
PASS P ACT_Hover body bone bobs vertically (frames 1/60/120 differ >0.05m) | body_z 0.500 / 0.595 / 0.540
PASS Q ACT_Tilt changes body bone pitch/roll at frame 60 | rot delta=0.144
PASS R no invalid drivers, scene returned to ACT_Hover frame 1, 240 frames | invalid=0 frame_end=240
SUMMARY 21 / 21 PASSED
```

## 可拆成题（示例，均可自动判分）

1. `PARAMS["arm_fold"]` 0→1：4 条臂端各移动 0.81 m（hinge 骨分别旋转 −1.9/+1.9/+1.9/−1.9 rad）；还原误差 0.0000。
2. `PARAMS["throttle"]` 1：`prop.FL` 在第 1→15 帧转过 12.60 rad；设为 0 时 0.00 → 0.00（停转）。
3. `gimbal_pitch` 0→0.6：相机骨末端位移 0.073 m；`gimbal_yaw` 0→0.8：位移 0.162 m、x = −0.152。
4. `led_glow` 0→1：MAT_LED_Cyan Emission Strength 6.20→12.00；`battery_led` 0→0.8：MAT_LED_Red 0.40→8.08。
5. `lens_mm` 24→35：`CAM_Onboard.data.lens` 24.0→35.0。
6. `ACT_Hover`：body 骨世界 z 在第 1/60/120 帧为 0.500 / 0.595 / 0.540；`ACT_Tilt` 第 60 帧 body 旋转变化 0.144 rad。
7. 结构题：81 个无人机 Mesh、每个都有未 Apply 的 Armature 修改器；46 骨；13 个有效驱动；2 个 Action 各 276 F-Curve；13 材质；5 相机 3 灯。

## 环境 / 重建 / 渲染

- 环境：Windows 11 x64，i7-14700KF，64GB RAM，RTX 4070 12G，Blender 5.3.1（内置 Python 3.13）
- 重建：`& 'D:\Blender\blender.exe' -b --factory-startup --python 'D:\接单\02-订单\23337-无人机\make_aeris01.py'`
- 截图：`& 'D:\Blender\blender.exe' -b 'D:\接单\02-订单\23337-无人机\AERIS01_quadcopter_drone.blend' --factory-startup --python 'D:\接单\02-订单\23337-无人机\render_stills.py'`
- 预览：`render_anim.py` 逐帧设 arm_fold/throttle/gimbal/led 参数并渲染 240 帧到 `preview_frames/`（打包前已删），再用 ffmpeg 24fps 合成 10 s MP4。
- 截图的折叠/云台状态（02/04）是脚本在内存里改 PARAMS 后渲染，不写回 .blend；默认文件保存 arm_fold=0、gimbal=0、throttle=0.5、lens=24、ACT_Hover frame 1。
- 依赖：仅 Blender 5.3.1 内置 bpy / bmesh / EEVEE；第三方插件 0、网络 0、付费 API 0。

## 已知边界

- 蒙皮是刚性权重（每个部件 1 骨；螺旋桨三片桨叶各 1 骨），不是软蒙皮；适合产品 GT 与自动判分。
- 折叠是水平铰链骨旋转（arm_fold 固定 ±1.9 rad），没有折叠限位器/弹簧物理；为简化模型，折叠时桨叶可能互相遮挡。
- `throttle` 的驱动力依赖全局 `frame`；视频渲染逐帧按 1..240 帧，静止图在第 1 帧（转角 0）。本文件没有把桨旋转烘焙成 Action。
- `CAM_Onboard` 是挂在 `gimbal_focus` 骨上的真实相机对象，演示机载视角；默认主相机为 `CAM_Hero`。
- 只保证 Blender 5.3.1 打开与 `verify.py` 全过。

## 来源

100% 本机原创 bpy 自建；详见 `LICENSE_grant.md`。
