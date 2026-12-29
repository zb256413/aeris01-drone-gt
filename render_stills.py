# -*- coding: utf-8 -*-
# AERIS-01 still renders (headless; does NOT save the .blend)
# Run: D:\Blender\blender.exe -b AERIS01_quadcopter_drone.blend --factory-startup --python render_stills.py
import bpy, os
BASE = r"D:\接单\02-订单\23337-无人机"
OUT = os.path.join(BASE, "screenshots")
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_WORKBENCH", "CYCLES"):
    try:
        sc.render.engine = eng; break
    except Exception as ex:
        print("engine skip", eng, ex)
print("ENGINE", sc.render.engine)
sc.render.resolution_x = 1280; sc.render.resolution_y = 720; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
rig = bpy.data.objects["RIG_AERIS"]; P = bpy.data.objects["PARAMS"]
rig.animation_data.action = bpy.data.actions["ACT_Hover"]

def setp(**kw):
    for k, v in kw.items():
        P[k] = v
    P.update_tag(); bpy.context.view_layer.update()

def shot(cam, frame, fn):
    sc.camera = bpy.data.objects[cam]
    sc.frame_set(frame)
    sc.render.filepath = os.path.join(OUT, fn)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", fn)

setp(arm_fold=0.0, throttle=0.5, gimbal_pitch=0.0, gimbal_yaw=0.0, led_glow=0.5, battery_led=0.8, lens_mm=24.0)
shot("CAM_Hero", 1, "01_hero.png")
setp(arm_fold=1.0)
shot("CAM_Hero", 1, "02_folded.png")
setp(arm_fold=0.0)
shot("CAM_Top", 1, "03_topdown.png")
setp(arm_fold=0.0, gimbal_pitch=0.45, gimbal_yaw=0.25)
shot("CAM_Closeup", 1, "04_gimbal_closeup.png")
print("STILLS_DONE", OUT)
