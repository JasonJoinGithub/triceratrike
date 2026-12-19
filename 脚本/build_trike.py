import bpy
import math
import os
from mathutils import Vector

# -----------------------------------------------------------------------------
# Tri-3 leaning three-wheeler concept model
# Units: metres. Front of vehicle = +X, left = +Y, up = +Z.
# All dimensions are concept estimates based on public Xiaohongshu material.
# -----------------------------------------------------------------------------

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE, "交付")
os.makedirs(OUT_DIR, exist_ok=True)

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for block in bpy.data.meshes:
    if block.users == 0:
        bpy.data.meshes.remove(block)
for block in bpy.data.curves:
    if block.users == 0:
        bpy.data.curves.remove(block)

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

# Collections
def make_collection(name):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col

COLS = {}
for name in ["FrontWheel", "RearWheel_L", "RearWheel_R", "FrontFork", "Handlebar",
             "Frame", "Seat", "RearSusp_L", "RearSusp_R", "WheelieBar", "RenderDetails", "Studio"]:
    COLS[name] = make_collection(name)

def link_to(obj, col):
    # Remove from all current collections, link to target
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

# Materials
def material(name, base=(0.5,0.5,0.5,1), metallic=0.0, roughness=0.5,
             emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = base
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m

MAT = {
    "rubber": material("Rubber", (0.018,0.018,0.018,1), 0.0, 0.88),
    "frame": material("FrameBlack", (0.012,0.012,0.012,1), 0.55, 0.32),
    "silver": material("MetalSilver", (0.58,0.58,0.58,1), 1.0, 0.22),
    "dark_metal": material("DarkMetal", (0.04,0.04,0.04,1), 0.8, 0.38),
    "seat": material("SeatBrown", (0.075,0.030,0.014,1), 0.0, 0.48),
    "rim_white": material("RimWhite", (0.82,0.82,0.82,1), 0.35, 0.35),
    "spring": material("SpringWhite", (0.86,0.86,0.86,1), 0.25, 0.35),
    "screen": material("ScreenCyan", (0.01,0.12,0.16,1), 0.0, 0.25,
                       (0.02,0.55,0.75,1), 2.5),
    "red": material("RedLight", (0.4,0.01,0.01,1), 0.0, 0.25,
                    (1.0,0.02,0.02,1), 3.0),
    "white": material("WhiteLight", (0.9,0.9,0.8,1), 0.0, 0.2,
                      (1.0,0.9,0.75,1), 4.0),
    "orange": material("AccentOrange", (0.85,0.18,0.02,1), 0.0, 0.4),
    "ground": material("Ground", (0.18,0.18,0.18,1), 0.0, 0.6),
    "black_plastic": material("BlackPlastic", (0.015,0.015,0.015,1), 0.0, 0.45),
    "cable": material("CableBlack", (0.006,0.006,0.006,1), 0.0, 0.6),
}

# Helpers
def add_cylinder(name, p1, p2, radius, mat, col, vertices=32, cap=True):
    p1 = Vector(p1); p2 = Vector(p2)
    d = p2 - p1
    length = d.length
    if length < 1e-9:
        return None
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=length,
                                        location=(p1+p2)/2)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = d.to_track_quat('Z', 'Y')
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_to(obj, col)
    return obj

def add_box(name, loc, size, mat, col, rot=(0,0,0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    obj.data.materials.append(mat)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = 'ANGLE'
    link_to(obj, col)
    return obj

def add_triangle_plate(name, pts, thickness, y_center, mat, col):
    """Triangular plate in XZ, thickness along Y. pts = [(x,z),(x,z),(x,z)]."""
    y0 = y_center - thickness/2
    y1 = y_center + thickness/2
    verts = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    faces = [(0,1,2), (5,4,3),
             (0,3,4,1), (1,4,5,2), (2,5,3,0)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    link_to(obj, col)
    # make normals consistent
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj

def add_uv_sphere(name, loc, scale, mat, col, segments=40, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1.0, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_to(obj, col)
    return obj

def add_torus(name, loc, major, minor, mat, col, rot=(0,0,0), major_seg=96, minor_seg=20):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot,
                                     major_radius=major, minor_radius=minor,
                                     major_segments=major_seg, minor_segments=minor_seg)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    link_to(obj, col)
    return obj

def add_helix(name, p1, p2, radius, turns, wire_radius, mat, col, samples_per_turn=20):
    p1 = Vector(p1); p2 = Vector(p2)
    d = p2 - p1
    length = d.length
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = wire_radius
    curve.bevel_resolution = 3
    curve.resolution_u = 12
    n = int(turns * samples_per_turn)
    spline = curve.splines.new('POLY')
    spline.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1)
        a = 2 * math.pi * turns * t
        spline.points[i].co = (radius * math.cos(a), radius * math.sin(a), length * t, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = p1
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = d.to_track_quat('Z', 'Y')
    curve.materials.append(mat)
    link_to(obj, col)
    return obj

def add_cable(name, points, radius, mat, col):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = radius
    curve.bevel_resolution = 2
    curve.resolution_u = 12
    spline = curve.splines.new('NURBS')
    spline.points.add(len(points) - 1)
    for i, p in enumerate(points):
        spline.points[i].co = (p[0], p[1], p[2], 1)
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(points))
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)
    link_to(obj, col)
    return obj

# -----------------------------------------------------------------------------
# Dimensions (metres)
# -----------------------------------------------------------------------------
R_FRONT = 0.286
R_REAR = 0.127
TRACK = 0.640
WHEELBASE = 1.150
REAR_AXLE_X = WHEELBASE
REAR_AXLE_Z = R_REAR
SEAT_Z = 0.405
HEAD_ANGLE = math.radians(68.0)

# -----------------------------------------------------------------------------
# Wheels
# -----------------------------------------------------------------------------
def knobby_tire(col, name, center, R, width, rim_major, rim_minor, sidewall, n_blocks, block_size,
                row_offsets=None, row_widths=None):
    tire = add_torus(name, center, R - sidewall, sidewall, MAT["rubber"], col,
                     rot=(math.radians(90), 0, 0))
    if row_offsets is None:
        row_offsets = [0.0]
    if row_widths is None:
        row_widths = [width * 1.04]
    # Tread blocks around circumference, in one or more axial rows.
    for j, (yoff, roww) in enumerate(zip(row_offsets, row_widths)):
        # radial position of the tire surface at this axial offset
        surface_r = (R - sidewall) + math.sqrt(max(sidewall * sidewall - yoff * yoff, 0.0))
        radial_center = surface_r - 0.008
        for i in range(n_blocks):
            theta = 2 * math.pi * (i + (0.5 if j % 2 else 0.0)) / n_blocks
            radial = Vector((math.cos(theta), 0, math.sin(theta)))
            pos = Vector(center) + radial * radial_center + Vector((0, yoff, 0))
            bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
            b = bpy.context.object
            b.name = f"{name}_tread_{j}_{i}"
            b.scale = (0.016, roww, block_size)
            b.rotation_euler = (0, -theta, 0)
            b.data.materials.append(MAT["rubber"])
            link_to(b, col)
    return tire

# Front wheel
knobby_tire(COLS["FrontWheel"], "FrontTire", (0,0,R_FRONT), R_FRONT, 0.105,
            0.203, 0.011, 0.058, 32, 0.026,
            row_offsets=[-0.032, 0.0, 0.032], row_widths=[0.032, 0.040, 0.032])
# rim
add_torus("FrontRim", (0,0,R_FRONT), 0.203, 0.011, MAT["rim_white"], COLS["FrontWheel"],
          rot=(math.radians(90),0,0), major_seg=96, minor_seg=16)
# hub
add_cylinder("FrontHub", (0,-0.045,R_FRONT), (0,0.045,R_FRONT), 0.030, MAT["silver"], COLS["FrontWheel"])
# spokes
for i in range(24):
    ang = 2*math.pi*i/24
    y = 0.02 if i % 2 == 0 else -0.02
    p1 = (0.030*math.cos(ang), y, R_FRONT + 0.030*math.sin(ang))
    p2 = (0.200*math.cos(ang), y*0.5, R_FRONT + 0.200*math.sin(ang))
    add_cylinder(f"FrontSpoke_{i}", p1, p2, 0.0025, MAT["silver"], COLS["FrontWheel"], vertices=10)
# front disc rotor on left side (negative Y)
add_torus("FrontDisc", (0,-0.075,R_FRONT), 0.080, 0.006, MAT["silver"], COLS["FrontWheel"],
          rot=(math.radians(90),0,0), major_seg=72, minor_seg=10)
# rotor spider / carrier
add_cylinder("FrontDiscCarrier", (0,-0.079,R_FRONT), (0,-0.084,R_FRONT), 0.030, MAT["dark_metal"], COLS["FrontWheel"], vertices=32)
add_box("FrontCaliper", (0.062,-0.082,R_FRONT+0.072), (0.028,0.032,0.060), MAT["dark_metal"], COLS["FrontFork"], bevel=0.004)

# Rear wheels
for side, colname, y in [("L", "RearWheel_L", +TRACK/2), ("R", "RearWheel_R", -TRACK/2)]:
    col = COLS[colname]
    center = (REAR_AXLE_X, y, REAR_AXLE_Z)
    knobby_tire(col, f"RearTire_{side}", center, R_REAR, 0.078, 0.085, 0.038, 0.038, 24, 0.024,
                row_offsets=[-0.022, 0.022], row_widths=[0.034, 0.034])
    add_torus(f"RearRim_{side}", center, 0.085, 0.008, MAT["dark_metal"], col,
              rot=(math.radians(90),0,0), major_seg=64, minor_seg=14)
    # hub motor
    y_in = y - 0.030 if y > 0 else y + 0.030
    y_out = y + 0.030 if y > 0 else y - 0.030
    add_cylinder(f"RearHubMotor_{side}", (center[0],y_in,center[2]), (center[0],y_out,center[2]),
                 0.070, MAT["dark_metal"], col, vertices=48)
    add_cylinder(f"RearHubCap_{side}", (center[0],y_out,center[2]), (center[0],y_out+0.004,center[2]),
                 0.032, MAT["silver"], col, vertices=32)
    # 5 spokes
    for i in range(5):
        a = 2*math.pi*i/5 + math.pi/2
        p1 = (center[0]+0.020*math.cos(a), y, center[2]+0.020*math.sin(a))
        p2 = (center[0]+0.080*math.cos(a), y, center[2]+0.080*math.sin(a))
        add_cylinder(f"RearSpoke_{side}_{i}", p1, p2, 0.007, MAT["dark_metal"], col, vertices=12)
    # rear disc rotor (outboard side)
    y_disc = y_out + 0.005
    add_torus(f"RearDisc_{side}", (center[0],y_disc,center[2]), 0.055, 0.0045, MAT["silver"], col,
              rot=(math.radians(90),0,0), major_seg=48, minor_seg=8)
    add_cylinder(f"RearDiscCarrier_{side}", (center[0],y_disc+0.005,center[2]), (center[0],y_disc+0.009,center[2]),
                 0.024, MAT["dark_metal"], col, vertices=24)

# -----------------------------------------------------------------------------
# Front fork, head tube, handlebar
# -----------------------------------------------------------------------------
# fork legs: lower black, upper silver, from axle to crown
for side, y in [("L", +0.050), ("R", -0.050)]:
    # lower leg
    add_cylinder(f"ForkLower_{side}", (0.0, y, R_FRONT), (0.145, y, 0.620), 0.018, MAT["frame"],
                 COLS["FrontFork"], vertices=32)
    # upper stanchion
    add_cylinder(f"ForkUpper_{side}", (0.145, y, 0.620), (0.190, y, 0.800), 0.013, MAT["silver"],
                 COLS["FrontFork"], vertices=32)
    # axle stub
    add_cylinder(f"FrontAxle_{side}", (0, y-0.02, R_FRONT), (0, y+0.02, R_FRONT), 0.010, MAT["silver"],
                 COLS["FrontFork"], vertices=24)
# fork crown
add_box("ForkCrown", (0.195, 0.0, 0.805), (0.060, 0.150, 0.035), MAT["frame"], COLS["FrontFork"], rot=(0,0,0), bevel=0.006)
# head tube: cylinder along steering axis
add_cylinder("HeadTube", (0.185, 0.0, 0.805), (0.105, 0.0, 0.945), 0.028, MAT["frame"], COLS["Frame"], vertices=32)
# headset rings
add_cylinder("HeadsetTop", (0.108, 0.0, 0.940), (0.100, 0.0, 0.955), 0.032, MAT["silver"], COLS["Frame"], vertices=32)
# stem / steerer
add_cylinder("Stem", (0.100, 0.0, 0.955), (0.070, 0.0, 1.035), 0.016, MAT["frame"], COLS["Handlebar"], vertices=24)
# handlebar
add_cylinder("Handlebar", (0.070, -0.360, 1.050), (0.070, +0.360, 1.050), 0.012, MAT["frame"], COLS["Handlebar"], vertices=24)
# grips
add_cylinder("Grip_L", (0.070, 0.270, 1.050), (0.070, 0.360, 1.050), 0.016, MAT["black_plastic"], COLS["Handlebar"], vertices=24)
add_cylinder("Grip_R", (0.070, -0.360, 1.050), (0.070, -0.270, 1.050), 0.016, MAT["black_plastic"], COLS["Handlebar"], vertices=24)
# grip end caps
add_cylinder("GripCap_L", (0.070, 0.360, 1.050), (0.070, 0.368, 1.050), 0.018, MAT["silver"], COLS["Handlebar"], vertices=24)
add_cylinder("GripCap_R", (0.070, -0.368, 1.050), (0.070, -0.360, 1.050), 0.018, MAT["silver"], COLS["Handlebar"], vertices=24)

# brake levers (approximate)
add_box("BrakeLever_L", (0.082, 0.270, 1.020), (0.012, 0.090, 0.010), MAT["frame"], COLS["Handlebar"], rot=(0, 0.15, 0), bevel=0.002)
add_box("BrakeLever_R", (0.082, -0.270, 1.020), (0.012, 0.090, 0.010), MAT["frame"], COLS["Handlebar"], rot=(0, 0.15, 0), bevel=0.002)
# throttle on right
add_box("Throttle", (0.070, -0.225, 1.058), (0.040, 0.060, 0.025), MAT["black_plastic"], COLS["Handlebar"], rot=(0,0,0), bevel=0.004)
# display
add_box("DisplayBody", (0.095, 0.000, 1.105), (0.150, 0.085, 0.022), MAT["black_plastic"], COLS["Handlebar"], rot=(0, -0.20, 0), bevel=0.006)
add_box("DisplayScreen", (0.117, 0.000, 1.119), (0.110, 0.062, 0.003), MAT["screen"], COLS["Handlebar"], rot=(0, -0.20, 0))
# display mount
add_cylinder("DisplayMount", (0.075, 0.0, 1.050), (0.090, 0.0, 1.100), 0.010, MAT["frame"], COLS["Handlebar"], vertices=20)
# headlight on front of head tube
add_cylinder("HeadlightBody", (0.195, 0.0, 0.830), (0.225, 0.0, 0.830), 0.027, MAT["frame"], COLS["Handlebar"], vertices=32)
add_cylinder("HeadlightLens", (0.225, 0.0, 0.830), (0.230, 0.0, 0.830), 0.022, MAT["white"], COLS["Handlebar"], vertices=32)

# -----------------------------------------------------------------------------
# Frame: main beam / battery enclosure, head gusset, rear subframe
# -----------------------------------------------------------------------------
# main beam from (0.185, 0, 0.795) to (1.025, 0, 0.425)
P1 = Vector((0.185, 0, 0.795))
P2 = Vector((1.025, 0, 0.425))
beam_len = (P2 - P1).length
beam_center = (P1 + P2) / 2
beam_angle = math.atan2(P2.z - P1.z, P2.x - P1.x)  # negative
add_box("MainBeam", beam_center, (beam_len, 0.120, 0.115), MAT["frame"], COLS["Frame"],
        rot=(0, beam_angle, 0), bevel=0.008)
# production-style head tube truss (replaces the big front box)
add_cylinder("TrussUpper_L", (0.205, 0.056, 0.800), (0.430, 0.056, 0.685), 0.012, MAT["frame"], COLS["Frame"], vertices=20)
add_cylinder("TrussUpper_R", (0.205, -0.056, 0.800), (0.430, -0.056, 0.685), 0.012, MAT["frame"], COLS["Frame"], vertices=20)
add_cylinder("TrussLower_L", (0.205, 0.056, 0.800), (0.310, 0.056, 0.560), 0.012, MAT["frame"], COLS["Frame"], vertices=20)
add_cylinder("TrussLower_R", (0.205, -0.056, 0.800), (0.310, -0.056, 0.560), 0.012, MAT["frame"], COLS["Frame"], vertices=20)
add_cylinder("TrussCross_L", (0.310, 0.056, 0.560), (0.430, 0.056, 0.685), 0.010, MAT["frame"], COLS["Frame"], vertices=20)
add_cylinder("TrussCross_R", (0.310, -0.056, 0.560), (0.430, -0.056, 0.685), 0.010, MAT["frame"], COLS["Frame"], vertices=20)
add_triangle_plate("TrussPlate_L", [(0.205,0.800),(0.430,0.685),(0.310,0.560)], 0.006, 0.050, MAT["frame"], COLS["Frame"])
add_triangle_plate("TrussPlate_R", [(0.205,0.800),(0.430,0.685),(0.310,0.560)], 0.006, -0.050, MAT["frame"], COLS["Frame"])
add_cylinder("TrussPivot_L", (0.310, 0.047, 0.560), (0.310, 0.065, 0.560), 0.016, MAT["silver"], COLS["Frame"], vertices=24)
add_cylinder("TrussPivot_R", (0.310, -0.065, 0.560), (0.310, -0.047, 0.560), 0.016, MAT["silver"], COLS["Frame"], vertices=24)
# folding head latch (simplified production detail)
add_box("HeadHingeBody", (0.150, 0.0, 0.875), (0.055, 0.110, 0.078), MAT["frame"], COLS["Frame"], bevel=0.008)
add_cylinder("HeadHingePin", (0.150, -0.060, 0.875), (0.150, 0.060, 0.875), 0.009, MAT["silver"], COLS["Frame"], vertices=24)
add_box("HeadHingeLever", (0.128, 0.062, 0.855), (0.018, 0.050, 0.018), MAT["silver"], COLS["Frame"], bevel=0.004)
# side panel inset (both sides)
add_box("SidePanel_L", (0.600, 0.062, 0.590), (0.600, 0.003, 0.070), MAT["black_plastic"], COLS["Frame"],
        rot=(0, beam_angle, 0), bevel=0.002)
add_box("SidePanel_R", (0.600, -0.062, 0.590), (0.600, 0.003, 0.070), MAT["black_plastic"], COLS["Frame"],
        rot=(0, beam_angle, 0), bevel=0.002)
# front top head tube gusset plate
add_box("HeadGusset", (0.220, 0.0, 0.790), (0.090, 0.110, 0.060), MAT["frame"], COLS["Frame"], rot=(0, -0.25, 0), bevel=0.006)
# charge port
add_cylinder("ChargePort", (0.480, -0.065, 0.560), (0.480, -0.072, 0.560), 0.018, MAT["silver"], COLS["Frame"], vertices=24)
# battery latch / seam
add_box("BatterySeam", (0.500, 0.0, 0.565), (0.003, 0.121, 0.110), MAT["silver"], COLS["Frame"], rot=(0, beam_angle, 0))
# rear subframe side plates
for side, y in [("L", 0.100), ("R", -0.100)]:
    add_box(f"RearSubframe_{side}", (1.090, y, 0.310), (0.180, 0.018, 0.220), MAT["frame"], COLS["Frame"],
            rot=(0, 0, 0), bevel=0.006)
# rear subframe cross tubes
add_cylinder("RearSubframeCross0", (1.050, -0.100, 0.400), (1.050, 0.100, 0.400), 0.018, MAT["frame"], COLS["Frame"], vertices=24)
add_cylinder("RearSubframeCross1", (1.150, -0.100, 0.240), (1.150, 0.100, 0.240), 0.018, MAT["frame"], COLS["Frame"], vertices=24)
# diagonal brace from beam to rear subframe
add_cylinder("RearBrace", (0.900, 0.0, 0.480), (1.120, 0.0, 0.380), 0.020, MAT["frame"], COLS["Frame"], vertices=24)
# seat post
add_cylinder("SeatPost", (0.950, 0.0, 0.410), (0.950, 0.0, 0.455), 0.022, MAT["frame"], COLS["Frame"], vertices=24)
add_cylinder("SeatPostDiag", (1.090, 0.0, 0.375), (0.960, 0.0, 0.440), 0.016, MAT["frame"], COLS["Frame"], vertices=24)
# seat plate
add_box("SeatPlate", (0.945, 0.0, 0.405), (0.380, 0.230, 0.016), MAT["frame"], COLS["Frame"], bevel=0.006)
# small controller box under seat
add_box("ControllerBox", (0.990, 0.0, 0.375), (0.180, 0.115, 0.070), MAT["black_plastic"], COLS["Frame"], bevel=0.008)
# footpeg bracket / crossbar
add_box("FootBracket", (0.355, 0.0, 0.560), (0.055, 0.110, 0.240), MAT["frame"], COLS["Frame"], rot=(0, -0.25, 0), bevel=0.008)
add_cylinder("FootCrossbar", (0.380, -0.250, 0.450), (0.380, +0.250, 0.450), 0.013, MAT["frame"], COLS["Frame"], vertices=24)
for side, y in [("L", 0.240), ("R", -0.240)]:
    add_cylinder(f"Footpeg_{side}", (0.380, y, 0.450), (0.380, y + (0.085 if y>0 else -0.085), 0.450),
                 0.018, MAT["black_plastic"], COLS["Frame"], vertices=24)
# rear tail light
add_box("TailLight", (1.190, 0.0, 0.290), (0.012, 0.060, 0.025), MAT["red"], COLS["Frame"], bevel=0.004)

# -----------------------------------------------------------------------------
# Seat (wide leather saddle with raised rear lip)
# -----------------------------------------------------------------------------
add_uv_sphere("SeatCushion", (0.945, 0.0, 0.470), (0.310, 0.225, 0.070), MAT["seat"], COLS["Seat"])
add_uv_sphere("SeatNose", (0.755, 0.0, 0.455), (0.150, 0.180, 0.052), MAT["seat"], COLS["Seat"])
add_uv_sphere("SeatBack", (1.185, 0.0, 0.500), (0.095, 0.220, 0.115), MAT["seat"], COLS["Seat"])
# slightly rotate the back to follow the saddle profile
# (Object-level rotation around its own centre)
back = bpy.data.objects.get("SeatBack")
if back:
    back.rotation_euler = (0, math.radians(-20), 0)
# seat pan edge / piping
add_torus("SeatPiping", (0.945, 0.0, 0.430), 0.225, 0.006, MAT["black_plastic"], COLS["Seat"],
          rot=(0,0,0), major_seg=64, minor_seg=10)
# seam line on saddle
add_cylinder("SeatSeam", (0.790, 0.0, 0.502), (1.100, 0.0, 0.508), 0.0025, MAT["black_plastic"], COLS["Seat"], vertices=10)

# -----------------------------------------------------------------------------
# Rear double-wishbone suspension
# -----------------------------------------------------------------------------
def build_rear_suspension(side, y_sign, col):
    y = y_sign * 0.100
    # frame pivot points
    up_f = Vector((0.950, y, 0.380))
    up_r = Vector((1.070, y, 0.380))
    lo_f = Vector((0.930, y, 0.190))
    lo_r = Vector((1.080, y, 0.190))
    # upright points
    up_u = Vector((1.145, y_sign * 0.270, 0.310))
    lo_u = Vector((1.145, y_sign * 0.275, 0.160))
    # A-arm tubes
    for label, a, b in [("UpperFront", up_f, up_u), ("UpperRear", up_r, up_u),
                        ("LowerFront", lo_f, lo_u), ("LowerRear", lo_r, lo_u)]:
        add_cylinder(f"Aarm_{side}_{label}", a, b, 0.013, MAT["frame"], col, vertices=24)
    # rod ends / joints
    for label, p in [("UF", up_f), ("UR", up_r), ("LF", lo_f), ("LR", lo_r),
                     ("UU", up_u), ("LU", lo_u)]:
        add_uv_sphere(f"RodEnd_{side}_{label}", p, (0.020,0.020,0.020), MAT["silver"], col, segments=24, rings=12)
    # upright: plate / box, vertical
    add_box(f"Upright_{side}", (1.145, y_sign * 0.258, 0.235), (0.080, 0.030, 0.190),
            MAT["frame"], col, bevel=0.008)
    # kingpin / axle clamp
    add_cylinder(f"AxleClamp_{side}", (1.145, y_sign*0.245, 0.127), (1.145, y_sign*0.300, 0.127),
                 0.023, MAT["silver"], col, vertices=24)
    # brake caliper on upright (outboard)
    add_box(f"Caliper_{side}", (1.120, y_sign*0.345, 0.225), (0.050, 0.020, 0.060),
            MAT["dark_metal"], col, rot=(0,0,0), bevel=0.004)
    # coilover mount points
    lower = Vector((1.030, y_sign * 0.195, 0.235))
    upper = Vector((1.005, y_sign * 0.085, 0.455))
    # damper body (black), spring (white)
    d = upper - lower
    # spring occupies middle 55% of the damper
    sp1 = lower + d * 0.22
    sp2 = lower + d * 0.78
    add_cylinder(f"DamperBody_{side}", lower, upper, 0.014, MAT["dark_metal"], col, vertices=24)
    add_helix(f"Spring_{side}", sp1, sp2, 0.050, 6.0, 0.007, MAT["spring"], col, samples_per_turn=18)
    # eyelets
    add_uv_sphere(f"ShockEyeLow_{side}", lower, (0.022,0.022,0.022), MAT["silver"], col, segments=24, rings=12)
    add_uv_sphere(f"ShockEyeUp_{side}", upper, (0.022,0.022,0.022), MAT["silver"], col, segments=24, rings=12)
    # lower mounting bracket on frame
    add_box(f"LowerShockMount_{side}", (1.030, y_sign*0.090, 0.250), (0.080, 0.030, 0.070),
            MAT["frame"], col, bevel=0.005)

build_rear_suspension("L", +1, COLS["RearSusp_L"])
build_rear_suspension("R", -1, COLS["RearSusp_R"])

# -----------------------------------------------------------------------------
# Wheelie bar / tail roller
# -----------------------------------------------------------------------------
add_box("WheelieBracket", (1.235, 0.0, 0.190), (0.050, 0.120, 0.070), MAT["frame"], COLS["WheelieBar"], rot=(0, 0.25, 0), bevel=0.006)
for side, y in [("L", 0.040), ("R", -0.040)]:
    p1 = (1.250, y, 0.185)
    p2 = (1.365, y, 0.060)
    add_cylinder(f"WheelieArm_{side}", p1, p2, 0.008, MAT["frame"], COLS["WheelieBar"], vertices=16)
    # roller
    add_cylinder(f"WheelieRoller_{side}", (1.380, y-0.020, 0.045), (1.380, y+0.020, 0.045), 0.025,
                 MAT["rim_white"], COLS["WheelieBar"], vertices=32)
    add_cylinder(f"WheelieAxle_{side}", (1.380, y-0.032, 0.045), (1.380, y+0.032, 0.045), 0.006,
                 MAT["silver"], COLS["WheelieBar"], vertices=16)

# -----------------------------------------------------------------------------
# Render-only details: brand text and cables
# -----------------------------------------------------------------------------
# Text on both sides of the beam
def add_text(name, body, loc, size, rot, mat):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.data.body = body
    obj.data.size = size
    obj.data.extrude = 0.0008
    obj.data.align_x = 'CENTER'
    obj.data.materials.append(mat)
    link_to(obj, COLS["RenderDetails"])
    return obj

add_text("Text_R", "PROPELEV", (0.590, -0.0645, 0.565), 0.050,
         (math.radians(90), beam_angle, 0), MAT["rim_white"])

# brake hoses and display cables (render only)
add_cable("BrakeHose", [(0.095, -0.270, 1.020), (0.220, -0.220, 0.860),
                        (0.260, -0.130, 0.650), (0.210, -0.085, 0.400), (0.120, -0.078, 0.350)],
          0.004, MAT["cable"], COLS["RenderDetails"])
add_cable("DisplayCable", [(0.100, 0.020, 1.090), (0.140, 0.015, 0.950),
                           (0.180, 0.000, 0.850)], 0.0035, MAT["cable"], COLS["RenderDetails"])
add_cable("ThrottleCable", [(0.070, -0.220, 1.045), (0.130, -0.160, 0.920),
                            (0.180, -0.070, 0.800)], 0.0035, MAT["cable"], COLS["RenderDetails"])

# -----------------------------------------------------------------------------
# Studio: ground, lights, cameras
# -----------------------------------------------------------------------------
# ground plane
bpy.ops.mesh.primitive_plane_add(size=12, location=(0,0,-0.002))
ground = bpy.context.object
ground.name = "Ground"
ground.data.materials.append(MAT["ground"])
link_to(ground, COLS["Studio"])

# world
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.035, 0.035, 0.038, 1)
bg.inputs[1].default_value = 0.40

# lights
def add_area(name, loc, target, power, size, color=(1,1,1)):
    light_data = bpy.data.lights.new(name, type='AREA')
    light_data.energy = power
    light_data.shape = 'DISK'
    light_data.size = size
    light_data.color = color
    obj = bpy.data.objects.new(name, light_data)
    scene.collection.objects.link(obj)
    obj.location = loc
    direction = Vector(target) - Vector(loc)
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    link_to(obj, COLS["Studio"])
    return obj

add_area("Key", (-2.4, -3.2, 3.2), (0.5, 0, 0.5), 900, 3.0, (1.0, 0.96, 0.90))
add_area("Fill", (2.8, -2.4, 2.2), (0.8, 0, 0.5), 400, 3.5, (0.85, 0.92, 1.0))
add_area("Rim", (0.2, 3.2, 2.8), (0.6, 0, 0.6), 700, 2.5, (1.0, 1.0, 1.0))
add_area("Top", (0.6, 0, 4.5), (0.6, 0, 0.5), 250, 3.0, (1.0, 1.0, 1.0))

# camera helper
def add_camera(name, loc, target, lens=55, ortho=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    if ortho is not None:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = loc
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    link_to(cam, COLS["Studio"])
    return cam

cam_front34 = add_camera("Camera_Front34", (-2.0, -2.9, 1.65), (0.55, 0, 0.55), lens=62)
cam_side = add_camera("Camera_Side", (0.64, -4.0, 0.64), (0.64, 0, 0.62), ortho=2.00)
cam_rear34 = add_camera("Camera_Rear34", (2.9, -2.5, 1.55), (0.80, 0, 0.50), lens=62)
cam_top = add_camera("Camera_Top", (0.64, 0, 4.0), (0.64, 0.0, 0.0), ortho=2.00)

# Render settings
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

# Save .blend
blend_path = os.path.join(OUT_DIR, "三角兽_概念模型.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print("SAVED", blend_path)

# Render views
views = [
    ("三角兽_渲染_3比4前", cam_front34),
    ("三角兽_渲染_侧视", cam_side),
    ("三角兽_渲染_后3比4", cam_rear34),
    ("三角兽_渲染_顶视", cam_top),
]
for fname, cam in views:
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT_DIR, fname + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath)

# -----------------------------------------------------------------------------
# STL export: 1:8 display model, units = mm
# -----------------------------------------------------------------------------
# Convert curves in model collections to meshes first
model_cols = ["FrontWheel", "RearWheel_L", "RearWheel_R", "FrontFork", "Handlebar",
              "Frame", "Seat", "RearSusp_L", "RearSusp_R", "WheelieBar"]
for cname in model_cols:
    col = COLS[cname]
    for obj in list(col.objects):
        if obj.type == 'CURVE':
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.convert(target='MESH')

# Apply modifiers and transforms on all model objects
for cname in model_cols:
    for obj in COLS[cname].objects:
        if obj.type != 'MESH':
            continue
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        for m in list(obj.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=m.name)
            except Exception:
                pass
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# Export function: duplicate a set of objects, join, scale 1:8 to mm, export
def export_stl(objs, filename, scale_factor=125.0):
    bpy.ops.object.select_all(action='DESELECT')
    dups = []
    for obj in objs:
        if obj.type != 'MESH':
            continue
        dup = obj.copy()
        dup.data = obj.data.copy()
        scene.collection.objects.link(dup)
        dup.select_set(True)
        dups.append(dup)
    if not dups:
        print("NO OBJECTS FOR", filename)
        return
    bpy.context.view_layer.objects.active = dups[0]
    bpy.ops.object.join()
    joined = bpy.context.object
    joined.name = "STL_" + filename
    joined.scale = (scale_factor, scale_factor, scale_factor)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.select_all(action='DESELECT')
    joined.select_set(True)
    bpy.context.view_layer.objects.active = joined
    path = os.path.join(OUT_DIR, filename)
    try:
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0)
    except Exception:
        bpy.ops.export_mesh.stl(filepath=path, use_selection=True, global_scale=1.0)
    print("EXPORTED", path)
    # remove dup
    bpy.data.objects.remove(joined, do_unlink=True)

# Per-part exports
part_specs = [
    ("FrontWheel", "三角兽_1比8_前轮.stl"),
    ("RearWheel_L", "三角兽_1比8_后轮_L.stl"),
    ("RearWheel_R", "三角兽_1比8_后轮_R.stl"),
    ("FrontFork", "三角兽_1比8_前叉.stl"),
    ("Handlebar", "三角兽_1比8_车把仪表.stl"),
    ("Frame", "三角兽_1比8_车架.stl"),
    ("Seat", "三角兽_1比8_座椅.stl"),
    ("RearSusp_L", "三角兽_1比8_后悬挂_L.stl"),
    ("RearSusp_R", "三角兽_1比8_后悬挂_R.stl"),
    ("WheelieBar", "三角兽_1比8_防翻尾轮.stl"),
]
for cname, fname in part_specs:
    export_stl(list(COLS[cname].all_objects), "三角兽_1比8_分件/" + fname)

# Full assembly
all_objs = []
for cname in model_cols:
    all_objs.extend(list(COLS[cname].all_objects))
export_stl(all_objs, "三角兽_1比8_展示模型.stl")

print("DONE")
