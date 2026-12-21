# Lyoko tower hologram, rendered headless: blender -b --python build_tower.py -- OUTDIR NFRAMES W H
import bpy, bmesh, math, sys, os, random
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "/home/elo/.hermes/cache/scratch/tower/frames"
N = int(argv[1]) if len(argv) > 1 else 48
W = int(argv[2]) if len(argv) > 2 else 360
H = int(argv[3]) if len(argv) > 3 else 640
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
try:
    sc.eevee.taa_render_samples = 32
except Exception:
    pass

world = bpy.data.worlds.new("w"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)

CYAN = (0.02, 0.85, 0.91, 1)      # #05d9e8
PINK = (1.0, 0.16, 0.46, 1)       # #ff2975
VIOLET = (0.45, 0.25, 1.0, 1)
RED = (1.0, 0.12, 0.25, 1)


def holo_mat(name, base, top, strength=4.0, fill=0.08, rim=1.0, zmin=0.0, zmax=8.0):
    """Transparent fresnel emission, colour graded on world height."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    m.use_backface_culling = False
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = zmin; mr.inputs["From Max"].default_value = zmax
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = base
    ramp.color_ramp.elements[1].color = top
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    # alpha = fill + rim * fresnel
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = rim
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; add.inputs[1].default_value = fill
    add.use_clamp = True
    nt.links.new(mul.outputs[0], add.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(add.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def flat_mat(name, color, strength=6.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs["Fac"].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def link(obj, parent=None):
    sc.collection.objects.link(obj)
    if parent:
        obj.parent = parent
    return obj


def mesh_obj(name, bm, mat, parent=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me), parent)


rig = link(bpy.data.objects.new("rig", None))

# --- tower body: tall cylinder, flared foot, rounded crown -------------------
BODY_H, R = 7.0, 1.0
prof = [(1.18, 0.0), (1.18, 0.12), (1.0, 0.32), (1.0, BODY_H), (0.98, BODY_H + 0.18),
        (0.86, BODY_H + 0.42), (0.62, BODY_H + 0.62), (0.3, BODY_H + 0.74), (0.0, BODY_H + 0.78)]


def lathe(profile, seg):
    bm = bmesh.new(); rings = []
    for r, z in profile:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    return bm


body = mesh_obj("body", lathe(prof, 64), holo_mat("body", CYAN, VIOLET, strength=0.9, fill=0.04, rim=0.7, zmax=8), rig)
bpy.context.view_layer.objects.active = body
for p in body.data.polygons:
    p.use_smooth = True

# wire cage: same silhouette, sparse grid, thin wireframe
cage_prof = [(1.012, 0.32 + i * (BODY_H - 0.32) / 14) for i in range(15)] + [(0.87, BODY_H + 0.42), (0.31, BODY_H + 0.74)]
cage = mesh_obj("cage", lathe(cage_prof, 20), holo_mat("cage", CYAN, PINK, strength=1.25, fill=0.55, rim=0.45, zmax=8.2), rig)
wf = cage.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.014; wf.use_replace = True

# horizontal light bands
for z, w in [(0.32, 0.035), (1.6, 0.02), (BODY_H - 0.9, 0.02), (BODY_H, 0.03)]:
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=1.03, segments=96)
    for v in bm.verts:
        v.co.z = z
    ext = bmesh.ops.extrude_edge_only(bm, edges=bm.edges[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += w
    mesh_obj("band", bm, holo_mat("band", CYAN, PINK, strength=2.2, fill=1.0, rim=0.0, zmax=8), rig)

# --- Eye of X.A.N.A. on the shell (own rendition) ----------------------------
def eye_geometry(cx, cz, s):
    bm = bmesh.new()

    def annulus(r_out, r_in, seg=48):
        o = [bm.verts.new((r_out * math.cos(2 * math.pi * i / seg), 0, r_out * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
        n = [bm.verts.new((r_in * math.cos(2 * math.pi * i / seg), 0, r_in * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
        for i in range(seg):
            bm.faces.new((o[i], o[(i + 1) % seg], n[(i + 1) % seg], n[i]))

    def bar(x0, z0, x1, z1, t):
        d = Vector((x1 - x0, 0, z1 - z0)); nrm = Vector((-d.z, 0, d.x)).normalized() * t / 2
        a, b = Vector((x0, 0, z0)), Vector((x1, 0, z1))
        bm.faces.new([bm.verts.new(p) for p in (a - nrm, b - nrm, b + nrm, a + nrm)])

    annulus(0.42, 0.33); annulus(0.13, 0.05)
    bar(0, 0.42, 0, 0.72, 0.09)
    bar(0, -0.42, 0, -0.78, 0.09)
    bar(-0.2, -0.37, -0.42, -0.72, 0.09)
    bar(0.2, -0.37, 0.42, -0.72, 0.09)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * s, 0, cz + v.co.z * s))
    return bm


eye_mat = flat_mat("eye", RED, strength=1.6)
for ang in (0,):
    bm = eye_geometry(0, 4.3, 1.25)
    # wrap the flat emblem onto the cylinder
    for v in bm.verts:
        a = v.co.x / 1.04 + ang - math.pi / 2
        v.co = Vector((1.04 * math.cos(a), 1.04 * math.sin(a), v.co.z))
    mesh_obj("eye", bm, eye_mat, rig)

# --- projector base -----------------------------------------------------------
base_mat = None
for r in (1.5, 1.85, 2.25):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, radius=r, segments=128)
    ext = bmesh.ops.extrude_edge_only(bm, edges=bm.edges[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co *= (r + 0.035) / r
    mesh_obj("ring", bm, flat_mat("ring%s" % r, PINK if r != 1.85 else CYAN, strength=1.6, alpha=0.9))

# light beam: open cone, fades with height
beam = mesh_obj("beam", lathe([(2.25, 0.0), (1.35, 9.2)], 64),
                holo_mat("beam", (0.9, 0.15, 0.5, 1), (0.02, 0.5, 0.9, 1), strength=0.8, fill=0.07, rim=-0.05, zmax=9))

# --- aura particles (X.A.N.A. red, rising, loop-safe) -------------------------
random.seed(7)
parts = []
pm = flat_mat("p", PINK, strength=2.0)
for i in range(46):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(0.025, 0.06))
    o = mesh_obj("p%d" % i, bm, pm)
    parts.append((o, random.uniform(1.25, 2.0), random.uniform(0, 2 * math.pi), random.uniform(0, 8.5),
                  random.choice((1, 1, 2)), random.uniform(-0.6, 0.6)))

# --- camera -------------------------------------------------------------------
cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 45
cam_data.sensor_fit = "VERTICAL"; cam_data.sensor_height = 24
cam = link(bpy.data.objects.new("cam", cam_data)); sc.camera = cam
cam.location = (0, -21.5, 6.2)
target = Vector((0, 0, 4.15))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()

# --- render loop: one full turn, last frame == first frame minus one step ------
for f in range(N):
    t = f / N
    rig.rotation_euler = (0, 0, 2 * math.pi * t)
    for o, r, a0, z0, k, spin in parts:
        z = (z0 + k * 8.5 * t) % 8.5
        a = a0 + spin * 2 * math.pi * t + 2 * math.pi * t
        o.location = (r * math.cos(a), r * math.sin(a), z)
        o.scale = [max(0.05, 1 - z / 8.5)] * 3
    sc.render.filepath = os.path.join(OUT, "f%03d.png" % f)
    bpy.ops.render.render(write_still=True)
print("DONE", N)
