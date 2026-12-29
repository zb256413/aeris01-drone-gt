# -*- coding: utf-8 -*-
# AERIS-01 preview animation frames: hover+spin -> fold (top view) -> unfold
# Run: D:\Blender\blender.exe -b AERIS01_quadcopter_drone.blend --factory-startup --python render_anim.py
import bpy, os, math
BASE = r"D:\接单\02-订单\23337-无人机"
FR = os.path.join(BASE, "preview_frames")
os.makedirs(FR, exist_ok=True)
sc = bpy.context.scene
rig = bpy.data.objects["RIG_AERIS"]; P = bpy.data.objects["PARAMS"]
sc.render.resolution_x = 960; sc.render.resolution_y = 540; sc.render.resolution_percentage = 100
try:
    sc.render.engine = 'BLENDER_EEVEE'
except Exception:
    pass
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.fps = 24
sc.frame_start = 1; sc.frame_end = 240
rig.animation_data.action = bpy.data.actions["ACT_Hover"]

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

for g in range(1, 241):
    sc.frame_set(g)
    if g <= 120:
        fold = 0.0; throttle = 0.55; cam = "CAM_Hero"
    elif g <= 180:
        fold = clamp((g - 120) / 35.0); throttle = 0.35; cam = "CAM_Top"
    else:
        fold = clamp(1.0 - (g - 180) / 40.0); throttle = 0.55; cam = "CAM_Hero"
    yaw = 0.35 * math.sin(2.0 * math.pi * (g - 1) / 80.0)
    pitch = 0.18 * math.sin(2.0 * math.pi * (g - 1) / 110.0)
    P["arm_fold"] = fold; P["throttle"] = throttle; P["gimbal_yaw"] = yaw; P["gimbal_pitch"] = pitch
    P["led_glow"] = 0.45 + 0.35 * math.sin(2.0 * math.pi * (g - 1) / 60.0) ** 2
    P["battery_led"] = 0.8
    P.update_tag(); bpy.context.view_layer.update()
    sc.camera = bpy.data.objects[cam]
    sc.render.filepath = os.path.join(FR, "frame_%04d.png" % g)
    bpy.ops.render.render(write_still=True)
    if g % 40 == 0:
        print("SEGMENT_PROGRESS", g)
print("ANIM_DONE", FR)
