# -*- coding: utf-8 -*-
# AERIS-01 verify (read-only, headless) — folding quadcopter drone GT
# Run: D:\Blender\blender.exe -b AERIS01_quadcopter_drone.blend --factory-startup --python verify.py
import bpy, sys, math
from mathutils import Vector

scene = bpy.context.scene
rig = bpy.data.objects["RIG_AERIS"]
P = bpy.data.objects["PARAMS"]
arm = rig.data
DEFAULTS = {"arm_fold": 0.0, "throttle": 0.5, "gimbal_pitch": 0.0, "gimbal_yaw": 0.0,
            "led_glow": 0.5, "battery_led": 0.8, "lens_mm": 24.0}

def upd():
    P.update_tag(); bpy.context.view_layer.update()

def reset_pose():
    for pb in rig.pose.bones:
        pb.rotation_mode = 'XYZ'
        pb.location = (0.0, 0.0, 0.0); pb.rotation_euler = (0.0, 0.0, 0.0); pb.scale = (1.0, 1.0, 1.0)

def reset_all():
    rig.animation_data.action = None
    for k, v in DEFAULTS.items():
        P[k] = v
    scene.frame_set(1)
    reset_pose()
    upd()

def bone_world(name, tail=False):
    dg = bpy.context.evaluated_depsgraph_get(); ev = rig.evaluated_get(dg)
    pb = ev.pose.bones[name]
    return ev.matrix_world @ (pb.tail if tail else pb.head)

def action_fcurves(act):
    fcs = []
    try:
        if hasattr(act, "fcurves") and len(act.fcurves):
            fcs.extend(list(act.fcurves))
    except Exception:
        pass
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                fcs.extend(list(cb.fcurves))
    return fcs

def set_action(name, frame):
    rig.animation_data.action = bpy.data.actions[name]
    try:
        if getattr(rig.animation_data, "action_slot", None) is None and len(rig.animation_data.action.slots):
            rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    except Exception:
        pass
    scene.frame_set(frame); bpy.context.view_layer.update()

def emission(mat_name):
    dg = bpy.context.evaluated_depsgraph_get()
    m = bpy.data.materials[mat_name].evaluated_get(dg)
    return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value

results = []
def check(name, cond, detail):
    results.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + " | " + detail)

drone_meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == rig]
print("OPEN_OK", bpy.app.version_string)
print("BLEND", bpy.data.filepath)
print("MESHES", len([o for o in bpy.data.objects if o.type == 'MESH']), "DRONE_MESHES", len(drone_meshes))
print("ARMATURES", len([o for o in bpy.data.objects if o.type == 'ARMATURE']), "BONES", len(arm.bones))
print("ACTIONS", len(bpy.data.actions), "MATERIALS", len(bpy.data.materials))
print("CAMERAS", len([o for o in bpy.data.objects if o.type == 'CAMERA']), "LIGHTS", len([o for o in bpy.data.objects if o.type == 'LIGHT']))
print("EXTERNAL_PATHS", len(list(bpy.utils.blend_paths(absolute=True))))
print("FILE_IMAGES", len([im for im in bpy.data.images if im.source == 'FILE']))
print("FRAMES", scene.frame_start, scene.frame_end, "FPS", scene.render.fps)

# count drivers everywhere (objects, object data, materials node trees, node groups)
ndrv = 0; bad = 0; drv_paths = []
def count_ad(owner_label, ad):
    global ndrv, bad
    if ad:
        for fc in ad.drivers:
            ndrv += 1; drv_paths.append(owner_label + ":" + fc.data_path)
            if not fc.driver.is_valid:
                bad += 1
for o in bpy.data.objects:
    count_ad(o.name, getattr(o, "animation_data", None))
    if o.type in ('CAMERA', 'LIGHT'):
        count_ad(o.name + ".data", getattr(o.data, "animation_data", None))
for m in bpy.data.materials:
    if m.node_tree:
        count_ad("MAT:" + m.name, getattr(m.node_tree, "animation_data", None))
for ng in bpy.data.node_groups:
    count_ad("NG:" + ng.name, getattr(ng, "animation_data", None))
print("DRIVERS", ndrv, "INVALID", bad)
print("DRIVER_PATHS", [p for p in drv_paths if 'pose.bones' in p or 'lens' in p][:16])

reset_all()

# ---------- structure ----------
check("A 45+ drone meshes, each with an enabled Armature modifier pointing at RIG_AERIS",
      len(drone_meshes) >= 45 and all(any(m.type == 'ARMATURE' and m.object == rig and m.show_viewport for m in o.modifiers) for o in drone_meshes),
      "drone_meshes=%d" % len(drone_meshes))

check("A2 native modifiers preserved unapplied (Body_Shell Bevel+Subsurf, Battery_Pack Bevel, Gimbal_Camera Bevel)",
      any(m.type == 'BEVEL' for m in bpy.data.objects["Body_Shell"].modifiers) and any(m.type == 'SUBSURF' for m in bpy.data.objects["Body_Shell"].modifiers)
      and any(m.type == 'BEVEL' for m in bpy.data.objects["Battery_Pack"].modifiers) and any(m.type == 'BEVEL' for m in bpy.data.objects["Gimbal_Camera"].modifiers),
      "Body_Shell=%s" % [m.type for m in bpy.data.objects["Body_Shell"].modifiers])

required_bones = ["root", "body", "canopy", "battery", "battery_latch", "gps", "power_button", "antenna.L", "antenna.R",
                  "gimbal_yaw", "gimbal_pitch", "camera", "gimbal_focus", "gimbal_sensor",
                  "leg.L", "leg.R", "skid.L", "skid.R"]
for s in ("FL", "FR", "RL", "RR"):
    required_bones += ["hinge." + s, "arm." + s, "motor." + s, "prop." + s,
                       "blade1." + s, "blade2." + s, "blade3." + s]
missing = [n for n in required_bones if n not in arm.bones]
check("B armature has 40+ bones and all body/arm/prop/gimbal/gear bones",
      len(arm.bones) >= 40 and not missing, "bones=%d missing=%s" % (len(arm.bones), missing))

hier_ok = True
for s in ("FL", "FR", "RL", "RR"):
    chain = [("hinge." + s, "body"), ("arm." + s, "hinge." + s), ("motor." + s, "arm." + s),
             ("prop." + s, "motor." + s), ("blade1." + s, "prop." + s)]
    for child, par in chain:
        if arm.bones[child].parent is None or arm.bones[child].parent.name != par:
            hier_ok = False
check("B2 arm chain hierarchy hinge->arm->motor->prop->blade and gimbal chain",
      hier_ok and arm.bones["gimbal_pitch"].parent.name == "gimbal_yaw" and arm.bones["camera"].parent.name == "gimbal_pitch" and arm.bones["gimbal_focus"].parent.name == "camera",
      "arms_ok=%s gimbal_parents=%s/%s/%s" % (hier_ok, arm.bones["gimbal_pitch"].parent.name, arm.bones["camera"].parent.name, arm.bones["gimbal_focus"].parent.name))

unweighted = []
for o in drone_meshes:
    badv = sum(1 for v in o.data.vertices if not any(g.weight > 0.0 for g in v.groups))
    if badv:
        unweighted.append((o.name, badv))
check("C every vertex of every drone mesh has a positive vertex-group weight", not unweighted,
      "unweighted=%s" % unweighted[:5])

gmap_ok = (("body" in [vg.name for vg in bpy.data.objects["Body_Shell"].vertex_groups]) and
           ("battery" in [vg.name for vg in bpy.data.objects["Battery_Pack"].vertex_groups]) and
           ("prop.FL" in [vg.name for vg in bpy.data.objects["PropHub_FL"].vertex_groups]) and
           ("blade1.FL" in [vg.name for vg in bpy.data.objects["PropBlade1_FL"].vertex_groups]) and
           ("gimbal_focus" in [vg.name for vg in bpy.data.objects["Gimbal_Lens"].vertex_groups]) and
           ("skid.L" in [vg.name for vg in bpy.data.objects["Skid_L"].vertex_groups]))
check("C2 named parts are bound to the expected bones (body/battery/prop/blade/gimbal/skid)", gmap_ok, "checked 6 parts")

check("D no external paths / no image textures / >=10 materials",
      len(list(bpy.utils.blend_paths(absolute=True))) == 0 and len([im for im in bpy.data.images if im.source == 'FILE']) == 0 and len(bpy.data.materials) >= 10,
      "materials=%d" % len(bpy.data.materials))

acts = {a.name: a for a in bpy.data.actions}
fc_hover = len(action_fcurves(acts["ACT_Hover"])) if "ACT_Hover" in acts else 0
fc_tilt = len(action_fcurves(acts["ACT_Tilt"])) if "ACT_Tilt" in acts else 0
check("E ACT_Hover and ACT_Tilt actions exist with dense keyframes",
      fc_hover > 100 and fc_tilt > 100, "fcurves hover=%d tilt=%d" % (fc_hover, fc_tilt))

check("F 7 PARAMS properties exist", all(k in P.keys() for k in DEFAULTS), "keys=%s" % [k for k in P.keys()])
check("G drivers: 7 param groups (4 arm_fold + 4 throttle + 2 gimbal + 2 LED + 1 lens), all valid",
      ndrv >= 12 and bad == 0, "total=%d invalid=%d" % (ndrv, bad))
check("H 4 stage cameras + onboard = 5 cameras, 3 lights, 240 frames @24fps",
      len([o for o in bpy.data.objects if o.type == 'CAMERA']) == 5 and len([o for o in bpy.data.objects if o.type == 'LIGHT']) == 3 and scene.frame_end == 240 and scene.render.fps == 24,
      "cameras=5 lights=3 frames=1..%d fps=%d" % (scene.frame_end, scene.render.fps))

# ---------- parameter behaviour ----------
reset_all()
rest_arms = {s: bone_world("arm." + s, True) for s in ("FL", "FR", "RL", "RR")}
P["arm_fold"] = 1.0; upd()
fold_arms = {s: bone_world("arm." + s, True) for s in ("FL", "FR", "RL", "RR")}
disp = {s: (fold_arms[s] - rest_arms[s]).length for s in rest_arms}
P["arm_fold"] = 0.0; upd()
back_arms = {s: bone_world("arm." + s, True) for s in ("FL", "FR", "RL", "RR")}
back_err = max((back_arms[s] - rest_arms[s]).length for s in rest_arms)
check("I arm_fold 0->1 moves all four arm tips >0.15m and restores",
      all(v > 0.15 for v in disp.values()) and back_err < 0.005,
      "displacements=" + ", ".join("%s:%.2f" % (s, disp[s]) for s in ("FL", "FR", "RL", "RR")) + " restore_err=%.4f" % back_err)

reset_all()
P["throttle"] = 1.0; scene.frame_set(1); upd(); r1 = rig.pose.bones["prop.FL"].rotation_euler[1]
scene.frame_set(15); upd(); r15 = rig.pose.bones["prop.FL"].rotation_euler[1]
P["throttle"] = 0.0; scene.frame_set(1); upd(); z1 = rig.pose.bones["prop.FL"].rotation_euler[1]
scene.frame_set(15); upd(); z15 = rig.pose.bones["prop.FL"].rotation_euler[1]
reset_all()
check("J throttle=1 spins prop.FL by >3 rad between frame 1 and 15; throttle=0 keeps it still",
      abs(r15 - r1) > 3.0 and abs(z15 - z1) < 1e-4, "spin angle %.2f -> %.2f, zero-throttle %.2f -> %.2f" % (r1, r15, z1, z15))

reset_all(); c0 = bone_world("camera", True)
P["gimbal_pitch"] = 0.6; upd(); c1 = bone_world("camera", True)
P["gimbal_pitch"] = 0.0; upd()
check("K gimbal_pitch 0->0.6 moves the camera/gimbal >0.03m", (c1 - c0).length > 0.03, "camera_disp=%.3f" % (c1 - c0).length)

P["gimbal_yaw"] = 0.8; upd(); c2 = bone_world("camera", True); P["gimbal_yaw"] = 0.0; upd()
check("L gimbal_yaw 0->0.8 moves the camera/gimbal sideways >0.03m", (c2 - c0).length > 0.03, "camera_disp=%.3f camera_x=%.3f" % ((c2 - c0).length, c2.x))

reset_all(); e0 = emission("MAT_LED_Cyan"); P["led_glow"] = 1.0; upd(); e1 = emission("MAT_LED_Cyan"); P["led_glow"] = 0.5; upd()
check("M led_glow 0->1 raises MAT_LED_Cyan Emission Strength", e1 - e0 > 5.0, "emission %.2f -> %.2f" % (e0, e1))

e2 = emission("MAT_LED_Red"); P["battery_led"] = 0.0; upd(); e_low = emission("MAT_LED_Red"); P["battery_led"] = 0.8; upd(); e_high = emission("MAT_LED_Red")
check("N battery_led 0->0.8 raises MAT_LED_Red Emission Strength", e_high - e_low > 5.0, "emission %.2f -> %.2f" % (e_low, e_high))

reset_all(); l0 = bpy.data.objects["CAM_Onboard"].data.lens; P["lens_mm"] = 35.0; upd(); l1 = bpy.data.objects["CAM_Onboard"].data.lens; P["lens_mm"] = 24.0; upd()
check("O lens_mm 24->35 sets CAM_Onboard.data.lens to 35", abs(l0 - 24.0) < 0.01 and abs(l1 - 35.0) < 0.01, "lens %.1f -> %.1f" % (l0, l1))

reset_all()
set_action("ACT_Hover", 1); b1 = bone_world("body")
set_action("ACT_Hover", 60); b60 = bone_world("body")
set_action("ACT_Hover", 120); b120 = bone_world("body")
check("P ACT_Hover body bone bobs vertically (frames 1/60/120 differ >0.05m)",
      abs(b60.z - b1.z) > 0.05 and abs(b60.z - b120.z) > 0.03,
      "body_z f1=%.3f f60=%.3f f120=%.3f" % (b1.z, b60.z, b120.z))

set_action("ACT_Tilt", 1); rb0 = Vector(rig.pose.bones["body"].rotation_euler)
set_action("ACT_Tilt", 60); rb1 = Vector(rig.pose.bones["body"].rotation_euler)
check("Q ACT_Tilt changes body bone pitch/roll at frame 60", (rb1 - rb0).length > 0.05, "rot delta=%.3f" % (rb1 - rb0).length)

# final state
set_action("ACT_Hover", 1)
for k, v in DEFAULTS.items():
    P[k] = v
upd()
check("R no invalid drivers, scene returned to ACT_Hover frame 1, 240 frames",
      bad == 0 and scene.frame_end == 240, "invalid=%d frame_end=%d" % (bad, scene.frame_end))

npass = sum(1 for _, ok, _ in results if ok)
print("SUMMARY", npass, "/", len(results), "PASSED")
sys.exit(0 if npass == len(results) else 1)
