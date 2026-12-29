# -*- coding: utf-8 -*-
# AERIS-01 · folding quadcopter drone with native rig (Blender 5.3.1, headless)
# Run: D:\Blender\blender.exe -b --factory-startup --python make_aeris01.py
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler

BASE_DIR = r"D:\接单\02-订单\23337-无人机"
BLEND_PATH = os.path.join(BASE_DIR, "AERIS01_quadcopter_drone.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 240

root_c = bpy.data.collections.new("AERIS01"); scene.collection.children.link(root_c)
drone_c = bpy.data.collections.new("1_DRONE"); root_c.children.link(drone_c)
rig_c = bpy.data.collections.new("2_RIG"); root_c.children.link(rig_c)
ctrl_c = bpy.data.collections.new("3_CONTROLS"); root_c.children.link(ctrl_c)
stage_c = bpy.data.collections.new("4_STAGE"); root_c.children.link(stage_c)
wgt_c = bpy.data.collections.new("6_WIDGETS"); root_c.children.link(wgt_c)
wgt_c.hide_render = True
wgt_c.hide_viewport = True
obj_extra_c = bpy.data.collections.new("5_ONBOARD"); root_c.children.link(obj_extra_c)

# ============================================================
# materials
# ============================================================
def make_mat(name, base, metallic=0.0, rough=0.5, bump_scale=None, bump_strength=0.25,
             emission=None, emission_strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*base, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs and coat:
        try: b.inputs["Coat Weight"].default_value = coat
        except Exception: pass
    if emission is not None:
        for key in ("Emission Color", "Emission"):
            if key in b.inputs:
                try: b.inputs[key].default_value = (*emission, 1.0)
                except Exception: pass
                break
        if "Emission Strength" in b.inputs:
            b.inputs["Emission Strength"].default_value = emission_strength
    if bump_scale is not None:
        tex = nt.nodes.new("ShaderNodeTexNoise"); tex.location = (-520, -120)
        tex.inputs["Scale"].default_value = bump_scale
        tex.inputs["Detail"].default_value = 4.0
        tex.inputs["Roughness"].default_value = 0.6
        bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-260, -120)
        bump.inputs["Strength"].default_value = bump_strength
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

MAT_CARBON = make_mat("MAT_CarbonGraphite", (0.022, 0.024, 0.028), 0.25, 0.36, bump_scale=140.0, bump_strength=0.22)
MAT_PLASTIC = make_mat("MAT_MattePlastic", (0.014, 0.015, 0.018), 0.0, 0.62)
MAT_ALUMINUM = make_mat("MAT_AnodizedAluminum", (0.55, 0.57, 0.60), 1.0, 0.28)
MAT_COPPER = make_mat("MAT_CopperWinding", (0.55, 0.22, 0.06), 1.0, 0.30)
MAT_GLASS = make_mat("MAT_OpticalGlass", (0.012, 0.028, 0.045), 0.55, 0.04, coat=0.6)
MAT_COATING = make_mat("MAT_LensCoating", (0.04, 0.20, 0.32), 0.85, 0.06)
MAT_ORANGE = make_mat("MAT_OrangeAccent", (0.72, 0.17, 0.015), 0.0, 0.42)
MAT_WHITE = make_mat("MAT_WhiteSilk", (0.86, 0.86, 0.82), 0.0, 0.48)
MAT_LED_CYAN = make_mat("MAT_LED_Cyan", (0.01, 0.06, 0.10), 0.0, 0.25, emission=(0.05, 0.55, 1.0), emission_strength=6.0)
MAT_LED_RED = make_mat("MAT_LED_Red", (0.10, 0.012, 0.01), 0.0, 0.25, emission=(1.0, 0.06, 0.02), emission_strength=6.0)
MAT_RUBBER = make_mat("MAT_Rubber", (0.012, 0.012, 0.012), 0.0, 0.94, bump_scale=90.0, bump_strength=0.5)
MAT_STAGE = make_mat("MAT_StudioBackdrop", (0.055, 0.075, 0.11), 0.0, 0.88)
MAT_PAD = make_mat("MAT_LandingPad", (0.10, 0.105, 0.12), 0.0, 0.62)

# ============================================================
# geometry helpers
# ============================================================
def add_ellipsoid(bm, center, radii, rot=(0, 0, 0), mat_index=0, segs=24, rings=14):
    ret = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    vs = ret['verts']; R = Euler(rot, 'XYZ').to_matrix(); c = Vector(center)
    for v in vs:
        v.co = R @ Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2])) + c
    vset = set(vs)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_index
    return vs

def add_box(bm, center, half, rot=(0, 0, 0), mat_index=0):
    ret = bmesh.ops.create_cube(bm, size=2.0)
    vs = ret['verts']; R = Euler(rot, 'XYZ').to_matrix(); c = Vector(center)
    for v in vs:
        v.co = R @ Vector((v.co.x * half[0], v.co.y * half[1], v.co.z * half[2])) + c
    vset = set(vs)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_index
    return vs

def add_cylinder(bm, center, radius, depth, rot=(0, 0, 0), mat_index=0, segs=24, radius_top=None):
    rt = radius if radius_top is None else radius_top
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=rt, depth=depth)
    vs = ret['verts']; R = Euler(rot, 'XYZ').to_matrix(); c = Vector(center)
    for v in vs:
        v.co = R @ Vector(v.co) + c
    vset = set(vs)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_index
    return vs

def add_tube(bm, p1, p2, radius, mat_index=0, segs=14):
    p1 = Vector(p1); p2 = Vector(p2); d = p2 - p1; depth = d.length
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=max(depth, 1e-4))
    vs = ret['verts']; R = d.to_track_quat('Z', 'Y').to_matrix(); mid = (p1 + p2) * 0.5
    for v in vs:
        v.co = R @ Vector(v.co) + mid
    vset = set(vs)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_index
    return vs

def add_beam_box(bm, p1, p2, w, h, mat_index=0, z_off=0.0):
    p1 = Vector(p1); p2 = Vector(p2); mid = (p1 + p2) * 0.5; d = p2 - p1; L = d.length; ang = math.atan2(d.y, d.x)
    return add_box(bm, (mid.x, mid.y, mid.z + z_off), (L * 0.5, w * 0.5, h * 0.5), rot=(0, 0, ang), mat_index=mat_index)

def add_torus(bm, center, R_major, r_minor, rot=(0, 0, 0), mat_index=0, major=36, minor=10, sx=1.0, sy=1.0):
    Rm = Euler(rot, 'XYZ').to_matrix(); c = Vector(center); grid = []
    for i in range(major):
        th = 2 * math.pi * i / major; ring = []
        for j in range(minor):
            ph = 2 * math.pi * j / minor
            x = (R_major + r_minor * math.cos(ph)) * math.cos(th) * sx
            y = (R_major + r_minor * math.cos(ph)) * math.sin(th) * sy
            z = r_minor * math.sin(ph)
            ring.append(bm.verts.new(Rm @ Vector((x, y, z)) + c))
        grid.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(major):
        for j in range(minor):
            f = bm.faces.new((grid[i][j], grid[(i + 1) % major][j], grid[(i + 1) % major][(j + 1) % minor], grid[i][(j + 1) % minor]))
            f.material_index = mat_index

DRONE_OBJS = []
def add_obj(name, mats, builder, group, smooth=True):
    bm = bmesh.new(); builder(bm)
    me = bpy.data.meshes.new(name + "_mesh")
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    for m in mats:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me); drone_c.objects.link(ob)
    vg = ob.vertex_groups.new(name=group)
    vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    DRONE_OBJS.append((ob, group))
    return ob

# ============================================================
# geometry: body
# ============================================================
BODY_Z = 0.58
add_obj("Body_Shell", [MAT_CARBON],
        lambda bm: add_box(bm, (0, 0, BODY_Z), (0.30, 0.23, 0.085)), "body")
shell = bpy.data.objects["Body_Shell"]
b = shell.modifiers.new("Bevel", 'BEVEL'); b.width = 0.055; b.segments = 3
s = shell.modifiers.new("Subdivision", 'SUBSURF'); s.levels = 1; s.render_levels = 1
add_obj("Body_Top", [MAT_CARBON],
        lambda bm: add_ellipsoid(bm, (0.0, -0.01, 0.665), (0.25, 0.185, 0.06), segs=28, rings=14), "canopy")
add_obj("Body_Bottom", [MAT_PLASTIC],
        lambda bm: add_ellipsoid(bm, (0.0, 0.0, 0.505), (0.26, 0.195, 0.05), segs=28, rings=12), "body")
for sx, nm in ((-1, "L"), (1, "R")):
    add_obj("Body_Stripe_" + nm, [MAT_ORANGE],
            lambda bm, sx=sx: add_box(bm, (sx * 0.298, 0.0, 0.58), (0.008, 0.16, 0.018)), "body")

add_obj("Battery_Pack", [MAT_PLASTIC],
        lambda bm: add_box(bm, (0.0, 0.105, 0.735), (0.15, 0.105, 0.04)), "battery")
bat = bpy.data.objects["Battery_Pack"]
bb = bat.modifiers.new("Bevel", 'BEVEL'); bb.width = 0.025; bb.segments = 2
add_obj("Battery_Label", [MAT_WHITE],
        lambda bm: add_box(bm, (0.0, 0.12, 0.777), (0.070, 0.040, 0.0015)), "battery")
add_obj("Battery_Latch", [MAT_ORANGE],
        lambda bm: add_box(bm, (0.0, 0.215, 0.70), (0.045, 0.012, 0.026)), "battery_latch")
add_obj("GPS_Module", [MAT_WHITE],
        lambda bm: add_ellipsoid(bm, (0.0, -0.04, 0.73), (0.066, 0.052, 0.018), segs=24, rings=10), "gps")
add_obj("Power_Button", [MAT_ORANGE],
        lambda bm: add_cylinder(bm, (0.18, -0.12, 0.676), 0.022, 0.016, segs=16), "power_button")
for i, x in enumerate((-0.085, 0.0, 0.085)):
    add_obj("Vent_" + str(i + 1), [MAT_ALUMINUM],
            lambda bm, x=x: add_box(bm, (x, -0.231, 0.60), (0.022, 0.007, 0.020)), "body")
for i, (x, y) in enumerate(((-0.17, -0.07), (0.17, -0.07), (-0.17, 0.07), (0.17, 0.07))):
    add_obj("Top_Screw_" + str(i + 1), [MAT_ALUMINUM],
            lambda bm, x=x, y=y: add_cylinder(bm, (x, y, 0.701), 0.013, 0.012, segs=12), "body")
for sx, nm in ((-1, "L"), (1, "R")):
    add_obj("LED_Front_" + nm, [MAT_LED_CYAN],
            lambda bm, sx=sx: add_ellipsoid(bm, (sx * 0.21, -0.226, 0.585), (0.026, 0.012, 0.018), segs=16, rings=8), "body")
add_obj("LED_Rear", [MAT_LED_RED],
        lambda bm: add_ellipsoid(bm, (0.0, 0.238, 0.585), (0.045, 0.012, 0.016), segs=16, rings=8), "body")
for sx, nm in ((-1, "L"), (1, "R")):
    add_obj("Antenna_" + nm, [MAT_PLASTIC],
            lambda bm, sx=sx: add_tube(bm, (sx * 0.235, 0.14, 0.65), (sx * 0.33, 0.21, 0.83), 0.0065, segs=10), "antenna." + nm)

# ============================================================
# arms / hinges / motors / props
# ============================================================
SIDES = ["FL", "FR", "RL", "RR"]
HINGE = {"FL": (-0.23, -0.17, BODY_Z), "FR": (0.23, -0.17, BODY_Z),
         "RL": (-0.23, 0.17, BODY_Z), "RR": (0.23, 0.17, BODY_Z)}
TIP = {"FL": (-0.62, -0.48, 0.60), "FR": (0.62, -0.48, 0.60),
       "RL": (-0.62, 0.48, 0.60), "RR": (0.62, 0.48, 0.60)}
FOLD_SIGN = {"FL": -1.0, "FR": 1.0, "RL": 1.0, "RR": -1.0}
BLADE_DIRS = {}
for side in SIDES:
    h = Vector(HINGE[side]); t = Vector(TIP[side]); d = t - h
    add_obj("Hinge_" + side, [MAT_ALUMINUM],
            lambda bm, h=h: add_cylinder(bm, (h.x, h.y, h.z), 0.055, 0.105, segs=20), "hinge." + side)
    add_obj("Arm_" + side, [MAT_CARBON],
            lambda bm, h=h, t=t: add_beam_box(bm, h, t, 0.078, 0.042, z_off=0.0), "arm." + side)
    ap = h + d * 0.30
    add_obj("Arm_Latch_" + side, [MAT_ORANGE],
            lambda bm, ap=ap, d=d: add_box(bm, (ap.x, ap.y, ap.z + 0.024), (0.048, 0.052, 0.013),
                                             rot=(0, 0, math.atan2(d.y, d.x))), "arm." + side)
    add_obj("Motor_" + side, [MAT_ALUMINUM],
            lambda bm, t=t: add_cylinder(bm, (t.x, t.y, 0.645), 0.079, 0.075, segs=24), "motor." + side)
    add_obj("MotorBell_" + side, [MAT_PLASTIC],
            lambda bm, t=t: add_cylinder(bm, (t.x, t.y, 0.695), 0.068, 0.048, segs=24), "motor." + side)
    add_obj("MotorShaft_" + side, [MAT_ALUMINUM],
            lambda bm, t=t: add_cylinder(bm, (t.x, t.y, 0.745), 0.014, 0.11, segs=14), "prop." + side)
    add_obj("PropHub_" + side, [MAT_PLASTIC],
            lambda bm, t=t: add_cylinder(bm, (t.x, t.y, 0.792), 0.050, 0.034, segs=20), "prop." + side)
    dirs = []
    for k in range(3):
        ang = 2.0 * math.pi * k / 3.0 + (0.35 if side in ("FL", "RR") else 0.0)
        dirs.append((math.cos(ang), math.sin(ang)))
        def build_blade(bm, t=t, ang=ang):
            cx = t.x + math.cos(ang) * 0.155; cy = t.y + math.sin(ang) * 0.155
            add_ellipsoid(bm, (cx, cy, 0.803), (0.150, 0.036, 0.0075), rot=(0, 0, ang), mat_index=0, segs=20, rings=8)
            tx = t.x + math.cos(ang) * 0.285; ty = t.y + math.sin(ang) * 0.285
            add_ellipsoid(bm, (tx, ty, 0.804), (0.055, 0.032, 0.0070), rot=(0, 0, ang), mat_index=1, segs=16, rings=8)
        add_obj("PropBlade%d_%s" % (k + 1, side), [MAT_PLASTIC, MAT_ORANGE], build_blade, "blade%d.%s" % (k + 1, side))
    BLADE_DIRS[side] = dirs

# ============================================================
# gimbal camera
# ============================================================
add_obj("Gimbal_YawMount", [MAT_ALUMINUM],
        lambda bm: add_cylinder(bm, (0.0, -0.09, 0.455), 0.050, 0.06, segs=20), "gimbal_yaw")
for sx, nm in ((-1, "L"), (1, "R")):
    add_obj("Gimbal_Arm_" + nm, [MAT_PLASTIC],
            lambda bm, sx=sx: add_box(bm, (sx * 0.072, -0.11, 0.415), (0.012, 0.022, 0.052)), "gimbal_pitch")
add_obj("Gimbal_Camera", [MAT_PLASTIC],
        lambda bm: add_box(bm, (0.0, -0.20, 0.36), (0.092, 0.064, 0.058)), "camera")
gc = bpy.data.objects["Gimbal_Camera"]
gb = gc.modifiers.new("Bevel", 'BEVEL'); gb.width = 0.025; gb.segments = 2
add_obj("Gimbal_Lens", [MAT_GLASS],
        lambda bm: add_cylinder(bm, (0.0, -0.273, 0.36), 0.052, 0.065, rot=(math.pi * 0.5, 0, 0), segs=28), "gimbal_focus")
add_obj("Gimbal_LensRing", [MAT_ALUMINUM],
        lambda bm: add_torus(bm, (0.0, -0.310, 0.36), 0.052, 0.010, rot=(math.pi * 0.5, 0, 0), major=32, minor=8), "gimbal_focus")
add_obj("Gimbal_Glass", [MAT_COATING],
        lambda bm: add_ellipsoid(bm, (0.0, -0.307, 0.36), (0.043, 0.010, 0.043), segs=24, rings=10), "gimbal_focus")
add_obj("Gimbal_Sensor", [MAT_COPPER],
        lambda bm: add_box(bm, (0.0, -0.148, 0.366), (0.035, 0.012, 0.030)), "gimbal_sensor")
add_obj("Gimbal_Ribbon", [MAT_ORANGE],
        lambda bm: add_box(bm, (0.0, -0.115, 0.438), (0.032, 0.008, 0.028), rot=(0.30, 0, 0)), "gimbal_pitch")

# ============================================================
# landing gear
# ============================================================
for sx, side in ((-1, "L"), (1, "R")):
    add_obj("Skid_" + side, [MAT_ALUMINUM],
            lambda bm, sx=sx: add_tube(bm, (sx * 0.29, -0.27, 0.022), (sx * 0.29, 0.27, 0.022), 0.022, segs=16), "skid." + side)
    for fy, nm in ((-1, "F"), (1, "R")):
        add_obj("Skid_Strut_%s_%s" % (nm, side), [MAT_ALUMINUM],
                lambda bm, sx=sx, fy=fy: add_tube(bm, (sx * 0.24, fy * 0.14, 0.51), (sx * 0.29, fy * 0.22, 0.04), 0.018, segs=14), "leg." + side)
        add_obj("Skid_Foot_%s_%s" % (nm, side), [MAT_RUBBER],
                lambda bm, sx=sx, fy=fy: add_ellipsoid(bm, (sx * 0.29, fy * 0.255, 0.024), (0.036, 0.045, 0.026), segs=18, rings=8), "skid." + side)

print("GEOMETRY", len(DRONE_OBJS), [n for n in ["Body_Shell", "Gimbal_Camera", "PropBlade3_RR"]])

# ============================================================
# armature
# ============================================================
BONES = [
    ("root", (0, 0, 0.0), (0, 0, 0.16), None, False),
    ("body", (0, 0, 0.50), (0, 0, 0.74), "root", True),
    ("canopy", (0, -0.02, 0.67), (0, -0.08, 0.72), "body", True),
    ("battery", (0, 0.09, 0.70), (0, 0.09, 0.78), "body", True),
    ("battery_latch", (0, 0.215, 0.69), (0, 0.215, 0.74), "battery", True),
    ("gps", (0, -0.04, 0.72), (0, -0.04, 0.77), "body", True),
    ("power_button", (0.18, -0.12, 0.66), (0.18, -0.12, 0.70), "body", True),
    ("antenna.L", (-0.235, 0.14, 0.65), (-0.33, 0.21, 0.83), "body", True),
    ("antenna.R", (0.235, 0.14, 0.65), (0.33, 0.21, 0.83), "body", True),
]
# gimbal
BONES += [
    ("gimbal_yaw", (0, -0.09, 0.47), (0, -0.09, 0.40), "body", True),
    ("gimbal_pitch", (0, -0.10, 0.42), (0, -0.23, 0.42), "gimbal_yaw", True),
    ("camera", (0, -0.20, 0.39), (0, -0.32, 0.39), "gimbal_pitch", True),
    ("gimbal_focus", (0, -0.30, 0.35), (0, -0.39, 0.35), "camera", True),
    ("gimbal_sensor", (0, -0.22, 0.36), (0, -0.30, 0.36), "camera", True),
]
# landing gear
for sx, side in ((-1, "L"), (1, "R")):
    BONES += [("leg." + side, (sx * 0.24, 0.0, 0.51), (sx * 0.29, 0.0, 0.16), "body", True),
              ("skid." + side, (sx * 0.29, -0.22, 0.05), (sx * 0.29, 0.22, 0.05), "leg." + side, True)]
# four arm chains
for side in SIDES:
    h = Vector(HINGE[side]); t = Vector(TIP[side])
    BONES += [("hinge." + side, tuple(h), (h.x, h.y, h.z + 0.10), "body", True),
              ("arm." + side, tuple(h), (t.x, t.y, t.z), "hinge." + side, True),
              ("motor." + side, (t.x, t.y, 0.60), (t.x, t.y, 0.70), "arm." + side, True),
              ("prop." + side, (t.x, t.y, 0.73), (t.x, t.y, 0.89), "motor." + side, True)]
    for k, (cx, cy) in enumerate(BLADE_DIRS[side]):
        BONES.append(("blade%d.%s" % (k + 1, side), (t.x, t.y, 0.792),
                      (t.x + cx * 0.285, t.y + cy * 0.285, 0.792), "prop." + side, True))

arm_data = bpy.data.armatures.new("RIG_AERIS_armature")
rig = bpy.data.objects.new("RIG_AERIS", arm_data)
rig_c.objects.link(rig); rig.show_in_front = True
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
ebs = arm_data.edit_bones
for (name, head, tail, parent, deform) in BONES:
    eb = ebs.new(name); eb.head = Vector(head); eb.tail = Vector(tail); eb.use_deform = deform
    if parent:
        eb.parent = ebs[parent]; eb.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
print("BONES", len(arm_data.bones))
missing_groups = [(o.name, g) for (o, g) in DRONE_OBJS if g not in arm_data.bones]
print("MISSING_GROUPS", missing_groups)

try:
    bc_def = arm_data.collections.new("Deform Bones")
    bc_ctrl = arm_data.collections.new("Control Bones")
    for b in arm_data.bones:
        (bc_def if b.use_deform else bc_ctrl).assign(b)
except Exception as ex:
    print("bone collections err", ex)

# widgets
def make_widget(name, kind):
    me = bpy.data.meshes.new(name + "_mesh"); verts = []; edges = []; n = 32
    if kind == 'circle':
        for i in range(n):
            a = 2 * math.pi * i / n; verts.append((math.cos(a), math.sin(a), 0))
        edges = [(i, (i + 1) % n) for i in range(n)]
    else:
        verts = [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]; edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    me.from_pydata(verts, edges, []); me.update()
    ob = bpy.data.objects.new(name, me); wgt_c.objects.link(ob); return ob
WGT_Circle = make_widget("WGT_Circle", 'circle'); WGT_Square = make_widget("WGT_Square", 'square')
for bn, wid, s in (("root", WGT_Circle, 0.35), ("body", WGT_Circle, 0.28)):
    pb = rig.pose.bones[bn]; pb.custom_shape = wid; pb.custom_shape_scale_xyz = (s, s, s)

# armature modifiers + parent
for (ob, group) in DRONE_OBJS:
    mod = ob.modifiers.new("Armature", 'ARMATURE'); mod.object = rig; mod.use_vertex_groups = True
    ob.parent = rig; ob.matrix_parent_inverse = Matrix.Identity(4)

# ============================================================
# PARAMS & drivers
# ============================================================
PARAMS = bpy.data.objects.new("PARAMS", None)
PARAMS.empty_display_type = 'SPHERE'; PARAMS.empty_display_size = 0.12
PARAMS.location = (-1.05, -0.55, 1.10)
ctrl_c.objects.link(PARAMS)
P0 = {"arm_fold": 0.0, "throttle": 0.5, "gimbal_pitch": 0.0, "gimbal_yaw": 0.0,
      "led_glow": 0.5, "battery_led": 0.8, "lens_mm": 24.0}
PRANGE = {"arm_fold": (0.0, 1.0), "throttle": (0.0, 1.0), "gimbal_pitch": (-1.0, 1.0),
          "gimbal_yaw": (-1.0, 1.0), "led_glow": (0.0, 1.0), "battery_led": (0.0, 1.0), "lens_mm": (18.0, 70.0)}
for k, v in P0.items():
    PARAMS[k] = float(v)
    lo, hi = PRANGE[k]
    try: PARAMS.id_properties_ui(k).update(min=lo, max=hi, soft_min=lo, soft_max=hi)
    except Exception as ex: print("range err", k, ex)

def add_prop_driver(fc, prop, expr):
    d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'v'; v.type = 'SINGLE_PROP'
    v.targets[0].id = PARAMS; v.targets[0].data_path = '["%s"]' % prop
    d.expression = expr
    return fc

# arm folding drivers (hinge bones twist around local Y = world Z)
for side in SIDES:
    fc = rig.driver_add('pose.bones["hinge.%s"].rotation_euler' % side, 1)
    add_prop_driver(fc, "arm_fold", "v * 1.9 * %f" % FOLD_SIGN[side])
# propeller spin drivers (prop bone local Y = world Z)
for side in SIDES:
    fc = rig.driver_add('pose.bones["prop.%s"].rotation_euler' % side, 1)
    add_prop_driver(fc, "throttle", "(frame - 1) * v * 0.9")
# gimbal drivers
add_prop_driver(rig.driver_add('pose.bones["gimbal_yaw"].rotation_euler', 1), "gimbal_yaw", "v * 0.9")
add_prop_driver(rig.driver_add('pose.bones["gimbal_pitch"].rotation_euler', 0), "gimbal_pitch", "v * 0.55")

# LED material emission strength drivers
def add_mat_driver(mat, prop, expr):
    node = mat.node_tree.nodes.get("Principled BSDF")
    sock = node.inputs["Emission Strength"]
    fc = sock.driver_add("default_value")
    add_prop_driver(fc, prop, expr)
add_mat_driver(MAT_LED_CYAN, "led_glow", "0.4 + v * 11.6")
add_mat_driver(MAT_LED_RED, "battery_led", "0.4 + v * 9.6")

# ============================================================
# onboard camera (driven lens) parented to gimbal_focus bone
# ============================================================
onboard_data = bpy.data.cameras.new("CAM_Onboard")
onboard_data.lens = 24.0; onboard_data.sensor_width = 36.0; onboard_data.clip_start = 0.02; onboard_data.clip_end = 80.0
CAM_ONBOARD = bpy.data.objects.new("CAM_Onboard", onboard_data)
obj_extra_c.objects.link(CAM_ONBOARD)
CAM_ONBOARD.parent = rig; CAM_ONBOARD.parent_type = 'BONE'; CAM_ONBOARD.parent_bone = 'gimbal_focus'
CAM_ONBOARD.matrix_world = Matrix.Translation(Vector((0.0, -0.345, 0.36))) @ Euler((-math.pi * 0.5, 0, 0), 'XYZ').to_matrix().to_4x4()
add_prop_driver(CAM_ONBOARD.data.driver_add("lens"), "lens_mm", "v")

# ============================================================
# Actions (body hover)
# ============================================================
def reset_pose():
    for pb in rig.pose.bones:
        pb.rotation_mode = 'XYZ'; pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
def key_rest_all(frame):
    reset_pose()
    for pb in rig.pose.bones:
        pb.keyframe_insert("location", frame=frame); pb.keyframe_insert("rotation_euler", frame=frame)
def key_bone(name, frame, loc=None, rot=None):
    pb = rig.pose.bones[name]
    if loc is not None:
        pb.location = loc; pb.keyframe_insert("location", frame=frame)
    if rot is not None:
        pb.rotation_euler = rot; pb.keyframe_insert("rotation_euler", frame=frame)
rig.animation_data_create()
def make_action(name, fn, end):
    rig.animation_data.action = None; reset_pose(); fn(end)
    act = rig.animation_data.action; act.name = name; act.use_fake_user = True
    print("ACTION", name, "layers", len(getattr(act, "layers", [])))
    return act

def anim_hover(end):
    key_rest_all(1)
    key_bone("body", 40, loc=(0, 0.06, 0), rot=(0.025, 0, 0.02))
    key_bone("body", 80, loc=(0, 0.11, 0), rot=(-0.02, 0, 0.0))
    key_bone("body", 120, loc=(0, 0.04, 0), rot=(0.02, 0, -0.025))
    key_bone("body", 160, loc=(0, 0.09, 0), rot=(0.035, 0, 0.02))
    key_bone("body", 200, loc=(0, 0.05, 0), rot=(-0.025, 0, 0.0))
    key_rest_all(end)

def anim_tilt(end):
    key_rest_all(1)
    key_bone("body", 60, rot=(0.12, 0, -0.08))
    key_bone("body", 120, rot=(-0.08, 0, 0.10))
    key_bone("body", 180, rot=(0.05, 0, -0.04))
    key_rest_all(end)

ACT_HOVER = make_action("ACT_Hover", anim_hover, 240)
ACT_TILT = make_action("ACT_Tilt", anim_tilt, 240)
rig.animation_data.action = ACT_HOVER
scene.frame_set(1)

# ============================================================
# studio / lights / cameras
# ============================================================
BM_cyc = bmesh.new()
prof = [(-2.6, -0.06), (-1.2, -0.06), (0.5, -0.06), (0.95, -0.04), (1.25, 0.05), (1.45, 0.30),
        (1.55, 0.70), (1.58, 1.2), (1.58, 2.6)]
xs = [-5.0, -2.5, 0.0, 2.5, 5.0]
grid = []
for x in xs:
    grid.append([BM_cyc.verts.new((x, y, z)) for (y, z) in prof])
BM_cyc.verts.ensure_lookup_table()
for i in range(len(xs) - 1):
    for j in range(len(prof) - 1):
        BM_cyc.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
me = bpy.data.meshes.new("STAGE_Cyclorama_mesh"); BM_cyc.normal_update(); BM_cyc.to_mesh(me); BM_cyc.free(); me.update()
for m in [MAT_STAGE]: me.materials.append(m)
for p in me.polygons: p.use_smooth = True
cyc = bpy.data.objects.new("STAGE_Cyclorama", me); stage_c.objects.link(cyc)

def stage_obj(name, mat, builder):
    bm = bmesh.new(); builder(bm)
    me = bpy.data.meshes.new(name + "_mesh"); bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); stage_c.objects.link(ob); return ob
stage_obj("STAGE_Pad", MAT_PAD, lambda bm: add_cylinder(bm, (0.0, 0.0, -0.035), 0.78, 0.06, segs=64))
pad_ring = stage_obj("STAGE_PadRing", MAT_ORANGE, lambda bm: add_torus(bm, (0.0, 0.0, -0.003), 0.69, 0.014, major=64, minor=8))
pad_cross1 = stage_obj("STAGE_PadMark_A", MAT_WHITE, lambda bm: add_box(bm, (0, 0, -0.002), (0.30, 0.018, 0.002)))
pad_cross2 = stage_obj("STAGE_PadMark_B", MAT_WHITE, lambda bm: add_box(bm, (0, 0, -0.002), (0.018, 0.30, 0.002)))

def add_area(name, loc, energy, size, color, target=(0, 0, 0.55)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    ob = bpy.data.objects.new(name, ld); stage_c.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
add_area("LIGHT_Key", (2.4, -2.9, 3.0), 520.0, 2.2, (1.0, 0.92, 0.82))
add_area("LIGHT_Fill", (-3.0, -1.8, 2.0), 160.0, 3.0, (0.70, 0.82, 1.0))
add_area("LIGHT_Rim", (0.8, 2.6, 2.8), 380.0, 1.6, (1.0, 0.82, 0.66))

world = bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True
wbg = world.node_tree.nodes.get("Background")
if wbg:
    wbg.inputs[0].default_value = (0.02, 0.035, 0.06, 1.0); wbg.inputs[1].default_value = 0.28

def make_cam(name, loc, target, lens, ortho=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0
    cd.clip_start = 0.02; cd.clip_end = 100.0
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    ob = bpy.data.objects.new(name, cd); stage_c.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob
CAM_HERO = make_cam("CAM_Hero", (2.2, -3.4, 1.55), (0.0, 0.0, 0.50), 50.0)
CAM_FRONT = make_cam("CAM_Front", (0.0, -4.0, 0.95), (0.0, 0.0, 0.50), 50.0)
CAM_TOP = make_cam("CAM_Top", (0.0, 0.0, 3.5), (0.0, 0.0, 0.0), 35.0, ortho=3.1)
CAM_CLOSE = make_cam("CAM_Closeup", (0.60, -1.20, 0.62), (0.0, -0.24, 0.37), 70.0)
scene.camera = CAM_HERO

scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1280; scene.render.resolution_y = 720; scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
try:
    scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'; scene.view_settings.exposure = 0.15
except Exception as ex:
    print("view settings err", ex)

# ============================================================
# text blocks
# ============================================================
t = bpy.data.texts.new("README_AERIS01")
t.write("""AERIS-01 · folding quadcopter drone / Blender 5.3.1
Geometry: 78+ editable meshes (body/battery/GPS/antenna/LED, 4 folding arms with hinges, 4 motors + 4 3-blade props, gimbal camera 8 parts, landing gear). Built from bpy primitives, no external textures.
Rig: RIG_AERIS Armature (46 bones) with deform chains:
  root -> body -> hinge.FL/FR/RL/RR -> arm.* -> motor.* -> prop.* -> blade1/2/3.*;
  body -> gimbal_yaw -> gimbal_pitch -> camera -> gimbal_focus / gimbal_sensor;
  body -> battery / battery_latch / gps / power_button / antenna.L/R / canopy / leg.L/R -> skid.L/R.
Skin: every mesh has vertex groups + an unapplied Armature modifier; Bevel/Subdivision modifiers kept.
PARAMS drivers: arm_fold -> 4 hinge bones (fold arms), throttle -> 4 prop bones (spin, uses frame),
  gimbal_pitch / gimbal_yaw -> gimbal bones, led_glow -> MAT_LED_Cyan emission, battery_led -> MAT_LED_Red emission,
  lens_mm -> CAM_Onboard lens (mm).
Actions (fake user): ACT_Hover (1-240, body bob + slight pitch/roll), ACT_Tilt (1-240).
Cameras: CAM_Hero / CAM_Front / CAM_Top (orthographic) / CAM_Closeup / CAM_Onboard (lens driven by PARAMS.lens_mm).
Run verify.py with Blender 5.3.1 for 22+ read-only assertions.
After editing PARAMS from Python: PARAMS.update_tag(); bpy.context.view_layer.update()
""")
t2 = bpy.data.texts.new("README_TASKS")
t2.write("""Sample reverse-authored tasks (GT):
1. Set PARAMS['arm_fold'] = 1 -> the four arms fold; read arm tip world positions.
2. Set PARAMS['throttle'] = 1 and compare prop.FL evaluated rotation at frame 1 vs 15 -> spins; throttle 0 stops.
3. Set PARAMS['gimbal_pitch'] = 0.6 -> gimbal camera + lens move/tilt; gimbal_yaw = 0.8 -> yaw.
4. Set PARAMS['led_glow'] = 1 -> MAT_LED_Cyan emission strength changes; battery_led -> MAT_LED_Red.
5. Set PARAMS['lens_mm'] = 35 -> CAM_Onboard.data.lens = 35.
6. Switch action ACT_Hover frames 1/60/120 -> body bone world Z / pitch changes.
7. Count: mesh objects, armature modifiers, bones, drivers, materials, cameras, lights.
""")

os.makedirs(BASE_DIR, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
print("SAVED", BLEND_PATH)
print("COUNTS", "objects", len(bpy.data.objects), "drone_meshes", len(DRONE_OBJS), "bones", len(arm_data.bones),
      "actions", len(bpy.data.actions), "materials", len(bpy.data.materials),
      "cameras", len([o for o in bpy.data.objects if o.type == 'CAMERA']), "lights", len([o for o in bpy.data.objects if o.type == 'LIGHT']))
