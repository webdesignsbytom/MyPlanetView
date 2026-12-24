# The Dolmen of Menga at Antequera in the high-quality look (hq.py, parts.py), laid out in metres, drawn
# smaller than it is. The great grassy round mound with its front cut away, as in a model in a museum, so
# the long chamber shows inside: the huge rough upright slabs of its back wall, each its own size and
# leaning a little, the three tapering stone pillars standing down its middle and the enormous lumpy
# capstones lying across them, all of pitted, mottled calcarenite; the earth of the mound in bands on the
# cut faces; the entrance passage at the mound's edge, of smaller slabs roofed with two capstones, its
# mouth facing out and its outer side bared by the cut; the trench of the cut floored in gravel, behind
# a low bank left of the mound's front with a gap for the path; a few visitors, one inside, and a few
# olive trees round the foot.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P antequera-dolmens.py -- antequera-dolmens-1024.png 1024 antequera-dolmens.blend [samples]
import math, os, random, sys
import bmesh
from mathutils import Matrix, Vector, noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.075, origin=(0.0, 0.0))
S = PL.S
M['adLawn'] = material('adLawn', '#b9bd72', 0.92, vary='#aab067', vary_scale=20, bump=0.5, bump_scale=400)
M['adMound'] = material('adMound', '#86ad4c', 0.9, vary='#9db45a', vary_scale=9, bump=0.6, bump_scale=300)
M['adSteep'] = material('adSteep', '#749a43', 0.9, vary='#6a8f3d', vary_scale=24, bump=0.5, bump_scale=300)
M['adGravel'] = material('adGravel', '#d6c7a4', 0.95, vary='#c9b994', vary_scale=40, bump=0.6, bump_scale=700)
M['adPath'] = material('adPath', '#e2d5b6', 0.95, vary='#d8caa8', vary_scale=40, bump=0.4, bump_scale=600)
M['adFloor'] = material('adFloor', '#a38c6a', 0.95, vary='#957e5e', vary_scale=30, bump=0.6, bump_scale=500)
M['adSoil'] = material('adSoil', '#8c6f51', 0.95, vary='#7f6449', vary_scale=30, bump=0.5, bump_scale=300)


def pitted(mat, scale, dark):
    """Scatters darker pits and hollows over a stone's face (noise `scale` in the tile's units)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = scale
    tex.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.33
    ramp.color_ramp.elements[0].color = lin(dark)
    ramp.color_ramp.elements[1].position = 0.41
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    base = n['Principled BSDF'].inputs['Base Color']
    l.new(base.links[0].from_socket, mix.inputs[6])
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], base)
    return mat


M['adSlab'] = cavity(pitted(material('adSlab', '#c4ae88', 0.95, vary='#957f60', vary_scale=5, bump=2.4, bump_scale=24), 90.0, '#8a775c'), 0.1, 0.3)
M['adCap'] = cavity(pitted(material('adCap', '#baa483', 0.95, vary='#8c785b', vary_scale=4, bump=2.4, bump_scale=22), 90.0, '#837157'), 0.1, 0.3)
M['adOlive'] = material('adOlive', '#8b9c5e', 0.85, vary='#7e8f55', vary_scale=12, bump=0.3, bump_scale=120)
MCX, MCY, MR, MH = 1.5, 3.0, 15.5, 9.6             # the mound: its middle, radius and height
AXY = -2.0                                         # the chamber's axis, along x
XE, XP, XB = -15.7, -9.6, 7.6                      # the passage's mouth, where the chamber starts, its head slab
YS = AXY - 0.65                                    # the section, just in front of the pillars
XC = 10.6                                          # where the cut ends on the right
BANK = 1.0                                         # the height of the bank left of the mound's front
TRENCH = 3.5                                       # the trench's width in front of the section
GAPX = 2.0                                         # the gap in the bank
CAP_LOW = 3.75                                     # the chamber's capstones' undersides
PASS_LOW = 2.65                                    # the passage's
PILLARS = (-5.3, -1.0, 3.3)
PATHS = [((GAPX, -21.0), (GAPX, YS - 1.2)), ((-21.0, -6.0), (XE - 0.8, AXY))]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hw(mx):
    """The half width of the passage, then of the chamber, at mx: the chamber swelling in the middle."""
    if mx < XP:
        return 1.35
    return 1.95 + 1.35 * math.sin(math.pi * min(1.0, (mx - XP) / (XB - XP)))


def dome(mx, my):
    """The mound as it was built."""
    t = math.hypot(mx - MCX, my - MCY) / MR
    return MH * (1.0 - t * t) ** 0.9 if t < 1.0 else 0.0


def ground(mx, my):
    """The mound with its front cut away down to the bank and the trench, and the inside of the chamber
    and of the passage dug out down to their floor."""
    h = dome(mx, my)
    inx = smooth((mx - XE + 1.0) / 0.2) * smooth((XC - mx) / 0.2) * smooth((YS - my) / 0.2)
    cap = BANK * (1.0 - max(smooth((my - YS + TRENCH) / 0.2), smooth((1.5 - abs(mx - GAPX)) / 0.2)))
    h += inx * (min(h, cap) - h)
    w = hw(mx) + 0.3
    inside = smooth((mx - XE + 2.0) / 0.2) * smooth((XB + 0.6 - mx) / 0.2) * smooth((my - AXY + w) / 0.2) * smooth((AXY + w - my) / 0.2)
    return 0.05 + h * (1.0 - inside)


def on_path(mx, my):
    for (x0, y0), (x1, y1) in PATHS:
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((mx - x0) * dx + (my - y0) * dy) / (dx * dx + dy * dy)))
        if math.hypot(mx - x0 - t * dx, my - y0 - t * dy) < 0.9:
            return True
    return False


BEDS = []
bed_rnd = random.Random(7140)
top = 0.0
while top < 10.0:
    colour = bed_rnd.choice([c for c in ('#8b6d4c', '#a5865f', '#7a5f43', '#b39770', '#93775a') if not BEDS or c != BEDS[-1][1]])
    BEDS.append((top, colour))
    top += bed_rnd.uniform(0.3, 0.8)


def earth(name):
    """The mound's fill where it is cut: beds of earth, clay and stones by height (each bed's foot in
    BEDS, metres), a little wavy, coloured per point so they run level across every face."""
    mat = material(name, '#8b6d4c', 0.95, bump=0.8, bump_scale=160)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    wave = n.new('ShaderNodeTexNoise')
    wave.inputs['Scale'].default_value = 5.0
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    height = n.new('ShaderNodeMath')
    height.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], height.inputs[0])
    height.inputs[1].default_value = 1.0 / (10.0 * S)
    height.inputs[2].default_value = -G / (10.0 * S) - 0.01
    wavy = n.new('ShaderNodeMath')
    wavy.operation = 'MULTIPLY_ADD'
    l.new(wave.outputs['Fac'], wavy.inputs[0])
    wavy.inputs[1].default_value = 0.02
    l.new(height.outputs['Value'], wavy.inputs[2])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = lin(BEDS[0][1])
    ramp.color_ramp.elements[1].position = BEDS[1][0] / 10.0
    ramp.color_ramp.elements[1].color = lin(BEDS[1][1])
    for bed, colour in BEDS[2:]:
        ramp.color_ramp.elements.new(bed / 10.0).color = lin(colour)
    l.new(wavy.outputs['Value'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['adEarth'] = cavity(earth('adEarth'), 0.04, 0.6)
NAMES = ['adLawn', 'adMound', 'adEarth', 'adGravel', 'adPath', 'adSteep', 'adFloor', 'adSoil']


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if nz < 0.55:
        return 2 if dome(mx, my) - ground(mx, my) > 0.1 else 5
    if z / S < 0.3 and dome(mx, my) > 0.3:
        return 6 if abs(my - AXY) < hw(mx) + 0.3 and XE - 0.5 < mx < XB + 0.6 else 3
    if z / S < 0.3 and on_path(mx, my):
        return 4
    return 1 if dome(mx, my) > 0.05 else 0


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=7)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(7140)


def megalith(role, cx, cy, w, d, z0, z1, a, lean=(0.0, 0.0), dome=0.0, slope=0.0, taper=1.0, rough=0.1, seed=0):
    """A rough quarried stone, w metres along the angle a by d across and standing from z0 to z1: its
    edges rounded and chipped, its faces lumpy, leaning by lean (radians about its own length and
    width), its top domed by `dome` metres and tilted by `slope`, narrowed upwards to `taper`."""
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=2.0)
    bmesh.ops.subdivide_edges(tmp, edges=tmp.edges[:], cuts=4, use_grid_fill=True)
    off = Vector((seed * 7.31, seed * 3.17, seed * 5.53))
    tilt = Matrix.Rotation(lean[0], 3, 'X') @ Matrix.Rotation(lean[1], 3, 'Y')
    ca, sa = math.cos(a), math.sin(a)
    bm = K.bm(role)
    made = {}
    for v in tmp.verts:
        q = v.co * (max(abs(c) for c in v.co) / sum(abs(c) ** 6 for c in v.co) ** (1.0 / 6.0))
        q = q * (1.0 + rough * (noise.noise(q * 1.6 + off) + 0.5 * noise.noise(q * 4.0 + off)))
        up = (q.z + 1.0) / 2
        narrow = 1.0 + (taper - 1.0) * up
        top = max(0.0, q.z) * (dome * (1.0 - min(1.0, q.x * q.x)) * (1.0 - min(1.0, q.y * q.y)) + slope * q.x)
        p = tilt @ Vector((q.x * w / 2 * narrow, q.y * d / 2 * narrow, up * (z1 - z0) + top))
        made[v] = bm.verts.new(PL.p(cx + p.x * ca - p.y * sa, cy + p.x * sa + p.y * ca, z0 + p.z))
    for f in tmp.faces:
        bm.faces.new([made[v] for v in f.verts])
    tmp.free()


def wall(x0, x1, n, side, z1, th):
    """One row of upright slabs from x0 to x1, n of them, standing on the line hw() out from the axis
    (side: 1 behind it, -1 in front), each its own size, leaning a little, its top uneven."""
    for k in range(n):
        xa, xb = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        xc = (xa + xb) / 2 + rnd.uniform(-0.08, 0.08)
        a = math.atan2(side * (hw(xb - 0.01) - hw(xa + 0.01)), xb - xa)
        t = th * rnd.uniform(0.8, 1.2)
        megalith('slab', xc, AXY + side * (hw(xc) + t / 2), xb - xa - rnd.uniform(0.08, 0.25), t, -0.3, z1 + rnd.uniform(-0.25, 0.15),
                 a + rnd.uniform(-0.04, 0.04), lean=(rnd.uniform(-0.05, 0.05), rnd.uniform(-0.03, 0.03)), dome=rnd.uniform(0.05, 0.2),
                 slope=rnd.uniform(-0.25, 0.25), taper=rnd.uniform(0.88, 0.97), rough=0.11, seed=rnd.randrange(1000))


# ------------------------------------------------------------------ the chamber: its back wall, head slab, pillars and capstones
wall(XP, XB, 7, 1, CAP_LOW + 0.1, 1.1)
megalith('slab', XB + 0.6, (YS - 0.4 + AXY + hw(XB) + 1.1) / 2, AXY + hw(XB) + 1.5 - YS, 1.15, -0.3, CAP_LOW + 0.2, math.pi / 2,
         lean=(0.03, 0.0), dome=0.15, slope=0.2, taper=0.94, rough=0.1, seed=11)
for k, x in enumerate(PILLARS):
    megalith('slab', x, AXY, rnd.uniform(0.95, 1.1), rnd.uniform(0.75, 0.85), -0.3, CAP_LOW + 0.35, rnd.uniform(-0.08, 0.08),
             lean=(rnd.uniform(-0.025, 0.025), rnd.uniform(-0.025, 0.025)), taper=0.82, rough=0.08, seed=20 + k)
EDGES = (XP - 0.3,) + PILLARS + (XB + 1.2,)
for k, (x0, x1) in enumerate(zip(EDGES, EDGES[1:])):
    back = AXY + max(hw(x0), hw(x1), hw((x0 + x1) / 2)) + 1.4
    th = rnd.uniform(1.3, 1.8)
    megalith('cap', (x0 + x1) / 2, (YS - 0.5 + back) / 2, x1 - x0 + rnd.uniform(0.1, 0.35), back - YS + 0.5, CAP_LOW, CAP_LOW + th,
             rnd.uniform(-0.05, 0.05), lean=(rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02)), dome=rnd.uniform(0.3, 0.5),
             slope=rnd.uniform(-0.12, 0.12), rough=0.1, seed=40 + k)

# ------------------------------------------------------------------ the entrance passage
for side in (-1, 1):
    wall(XE, XP, 3, side, PASS_LOW + 0.1, 0.85)
for k, (x0, x1) in enumerate(((XE - 0.2, (XE + XP) / 2), ((XE + XP) / 2, XP + 0.2))):
    megalith('cap', (x0 + x1) / 2, AXY, x1 - x0 + rnd.uniform(0.1, 0.3), 2 * hw(XE) + 2.2, PASS_LOW, PASS_LOW + rnd.uniform(1.0, 1.2),
             rnd.uniform(-0.05, 0.05), dome=rnd.uniform(0.25, 0.4), slope=rnd.uniform(-0.1, 0.1), rough=0.1, seed=60 + k)

# ------------------------------------------------------------------ olive trees round the foot, visitors
for k, (x, y) in enumerate(((-12.0, -12.0), (14.0, -10.0), (15.0, 9.0), (-13.0, 9.0))):
    tree(f'olive{k}', *PL.xy(x, y), h=rnd.uniform(2.8, 3.3) * S, r=rnd.uniform(1.4, 1.6) * S, mat='adOlive', z=PL.p(0, 0, ground(x, y)).z)
SPOTS = [(x, y, ground(x, y)) for x, y in ((XE - 1.6, AXY - 0.6), (-3.2, YS - 1.4), (GAPX + 0.4, YS - 2.6), (GAPX - 0.3, -12.5))]
SPOTS.append((-2.9, AXY + 0.9, 0.05))
K.people(SPOTS, PL.people_scale(1.0), seed=7140)
K.build({'slab': M['adSlab'], 'cap': M['adCap']})

# turned so the cut looks towards the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('antequera-dolmens')
