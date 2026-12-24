# Tel Megiddo in the high-quality look (hq.py, parts.py), laid out in metres, drawn much smaller than it
# is. The flat top of the low tell, built up of twenty cities: the great excavated pit of the sacred area,
# its sheer sides showing the tell's layers in bands of mudbrick, ash and fill, with the walls of older
# cities sticking out of them, broad steps down at its front, and at its bottom the round Canaanite altar of fieldstones with
# its steps and the walls of a temple beside it; the six-chambered city gate at the top of the ascent,
# its dressed-stone piers and walls, and the city wall running off along the edge; the pillared stables
# with their rows of rough stone pillars, a few of them broken, and the troughs between; the shaft of the
# water system with its stone lining and the stair winding down inside; the low walls of the palace; the
# visitors' paths and the railing along the pit; four visitors, the short grassy slopes and a few trees.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P megiddo.py -- megiddo-1024.png 1024 megiddo.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0845, origin=(0.0, 0.0))
S = PL.S
M['mgGrass'] = material('mgGrass', '#8aa957', 0.9, vary='#7c9a4c', vary_scale=20, bump=0.4, bump_scale=300)
M['mgSlope'] = material('mgSlope', '#9aae62', 0.92, vary='#8ea257', vary_scale=24, bump=0.5, bump_scale=400)
M['mgTop'] = material('mgTop', '#b99f76', 0.95, vary='#ad936b', vary_scale=24, bump=0.5, bump_scale=400)
M['mgDryGrass'] = material('mgDryGrass', '#b2a96e', 0.95, vary='#a69d63', vary_scale=24, bump=0.5, bump_scale=400)
M['mgPath'] = material('mgPath', '#e6dcc0', 0.95, vary='#dbcfb0', vary_scale=40, bump=0.4, bump_scale=600)
M['mgFloor'] = material('mgFloor', '#d2bf98', 0.95, vary='#c7b38c', vary_scale=30, bump=0.4, bump_scale=500)
M['mgSoil'] = material('mgSoil', '#8f7454', 0.95, vary='#836a4c', vary_scale=30, bump=0.5, bump_scale=300)
M['mgAshlar'] = cavity(ashlar('mgAshlar', '#ddd0b0', '#f1ebdc', '#d0c29f', 1.4, 0.6, S), 0.03, 0.5)
M['mgRubble'] = cavity(rubble('mgRubble', '#cdbb97', '#a8977a', 0.55, 0.38, S, vary='#baa781'), 0.03, 0.5)
M['mgPillar'] = cavity(material('mgPillar', '#d8c49c', 0.92, vary='#b39d76', vary_scale=22, bump=1.4, bump_scale=55), 0.05, 0.38)
M['mgField'] = cavity(rubble('mgField', '#a89878', '#7d6f5a', 0.6, 0.4, S, vary='#97876a'), 0.03, 0.45)
M['mgStone'] = material('mgStone', '#c2b08e', 0.9, vary='#ae9c7d', vary_scale=10, bump=0.6, bump_scale=80)
M['mgTimber'] = material('mgTimber', '#7b5b3f', 0.8, vary='#6e5037', vary_scale=20)
M['mgSteel'] = material('mgSteel', '#555a60', 0.45, metallic=0.6)
M['mgDark'] = material('mgDark', '#1f1c19', 0.95)
M['mgTree'] = material('mgTree', '#5f8240', 0.85, vary='#6c8f4a', vary_scale=12, bump=0.3, bump_scale=120)
TOP = 4.8                                          # the tell's top above the valley
PIT = (-3.8, 0.4, 8.2, 11.0)                       # the sacred area's excavation
DEEP = 2.4                                         # its depth
FLOOR = TOP - DEEP                                 # its floor
AX, AY, AR = 1.2, 6.95, 3.4                        # the round altar
SX, SY, RS = -8.3, 6.2, 2.8                        # the water shaft
STEPS, RISE = 15, 0.33                             # its stair
A0 = -82.0                                         # the angle (degrees) where the stair starts, under the parapet's opening
GX, GY0, GY1 = -4.6, -10.4, -1.4                   # the gate's middle line, its outer and inner ends
ROWS = (-6.3, -4.1, -1.9)                          # the stables' rows of pillars
BROKEN = ((0, 3), (1, 1), (2, 4))                  # the broken pillars: (row, place in the row)
PATHS = [((GX, -24.0), (GX, -0.9)), ((GX, -0.7), (11.6, -0.7)), ((11.6, -0.7), (10.6, 6.0)), ((10.6, 6.0), (9.4, 9.8)),
         ((GX - 0.4, -0.5), (-7.9, 2.3))]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def pit_depth(mx, my):
    """How far the sacred area's excavation is cut down at (mx, my): a sheer cut at the back and sides,
    three broad steps down at the front."""
    side = min(mx - PIT[0], PIT[2] - mx, PIT[3] - my)
    front = my - PIT[1]
    return min(DEEP * smooth(side / 0.35), sum(DEEP / 3 * smooth((front - 1.0 * k) / 0.25) for k in range(3)))


def ground(mx, my):
    """The low tell, flat on top and falling in a short grassy slope to the valley round its foot, with
    the sacred area's pit and the water shaft cut into it."""
    r, a = PL.r(mx, my), math.atan2(my, mx)
    tell = TOP * smooth((PL.reach - 0.8 - r) / (2.5 + 0.3 * math.sin(3.0 * a + 0.7)))
    shaft = (TOP + 1.2) * smooth((RS + 0.3 - math.hypot(mx - SX, my - SY)) / 0.3)
    return 0.05 + tell - pit_depth(mx, my) - shaft


def on_path(mx, my):
    for (x0, y0), (x1, y1) in PATHS:
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((mx - x0) * dx + (my - y0) * dy) / (dx * dx + dy * dy)))
        if math.hypot(mx - x0 - t * dx, my - y0 - t * dy) < 0.9:
            return True
    return False


STRATA = []
strata_rnd = random.Random(379)
top = 0.0
while top < 7.0:
    colour = strata_rnd.choice([c for c in ('#c2a87c', '#6f6355', '#d2bf98', '#9c8566') if not STRATA or c != STRATA[-1][1]])
    STRATA.append((top, colour))
    top += strata_rnd.uniform(0.25, 0.7)


def strata(name):
    """The tell's layers where it is cut: beds of mudbrick, ash, fill and brown earth by height (each
    bed's foot in STRATA, metres), a little wavy, coloured per point so they run level across each face."""
    mat = material(name, '#c2a87c', 0.92, bump=0.6, bump_scale=200)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    wave = n.new('ShaderNodeTexNoise')
    wave.inputs['Scale'].default_value = 6.0
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    height = n.new('ShaderNodeMath')
    height.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], height.inputs[0])
    height.inputs[1].default_value = 1.0 / (7.0 * S)
    height.inputs[2].default_value = -G / (7.0 * S) - 0.01
    wavy = n.new('ShaderNodeMath')
    wavy.operation = 'MULTIPLY_ADD'
    l.new(wave.outputs['Fac'], wavy.inputs[0])
    wavy.inputs[1].default_value = 0.02
    l.new(height.outputs['Value'], wavy.inputs[2])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = lin(STRATA[0][1])
    ramp.color_ramp.elements[1].position = STRATA[1][0] / 7.0
    ramp.color_ramp.elements[1].color = lin(STRATA[1][1])
    for foot, colour in STRATA[2:]:
        ramp.color_ramp.elements.new(foot / 7.0).color = lin(colour)
    l.new(wavy.outputs['Value'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['mgStrata'] = strata('mgStrata')
NAMES = ['mgGrass', 'mgSlope', 'mgTop', 'mgPath', 'mgFloor', 'mgStrata', 'mgSoil', 'mgDryGrass']
PATCHES = {}
patch_rnd = random.Random(208)
for k in range(150):
    px, py = patch_rnd.uniform(-20.0, 20.0), patch_rnd.uniform(-20.0, 20.0)
    PATCHES.setdefault((int(px // 4), int(py // 4)), []).append((px, py, patch_rnd.uniform(0.7, 1.7), 2.4 * k))


def in_patch(mx, my):
    """Whether a point of the tell's top lies in one of its ragged patches of dry grass."""
    cx, cy = int(mx // 4), int(my // 4)
    for i in (cx - 1, cx, cx + 1):
        for j in (cy - 1, cy, cy + 1):
            for px, py, r, ph in PATCHES.get((i, j), ()):
                dx, dy = mx - px, my - py
                if dx * dx + dy * dy < (r * (1.0 + 0.28 * math.sin(3.0 * math.atan2(dy, dx) + ph))) ** 2:
                    return True
    return False


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    cut = pit_depth(mx, my) > 0.1 or math.hypot(mx - SX, my - SY) < RS + 1.0
    if nz < 0.55 and cut:
        return 5
    if zm > 0.15 and on_path(mx, my):
        return 3
    if nz < 0.55:
        return 1
    if pit_depth(mx, my) > 0.6 or zm < -0.5 or (1.9 < mx < 10.3 and -7.4 < my < -1.4):
        return 4
    if zm < 0.3:
        return 0
    if zm < TOP - 0.5 and pit_depth(mx, my) < 0.2:
        return 1
    return 7 if in_patch(mx, my) else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=6)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(208379)


def line_wall(role, pts, thick, z0, heights):
    """A ruined wall along the line through pts, in pieces about 1.4 m long, each its own height above z0
    (heights: (low, high), metres)."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 1.4))
        for k in range(n):
            t = (k + 0.5) / n
            K.turned_box(role, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, math.hypot(x1 - x0, y1 - y0) / n, thick, z0, z0 + rnd.uniform(*heights),
                         math.atan2(y1 - y0, x1 - x0))


def room(role, x0, y0, x1, y1, thick, z0, heights):
    """The low walls of a room from (x0, y0) to (x1, y1), each wall its own height."""
    K.box(role, x0, y0, x1, y0 + thick, z0, z0 + rnd.uniform(*heights))
    K.box(role, x0, y1 - thick, x1, y1, z0, z0 + rnd.uniform(*heights))
    K.box(role, x0, y0 + thick, x0 + thick, y1 - thick, z0, z0 + rnd.uniform(*heights))
    K.box(role, x1 - thick, y0 + thick, x1, y1 - thick, z0, z0 + rnd.uniform(*heights))


# ------------------------------------------------------------------ the six-chambered gate and the city wall
for x0, x1 in ((GX - 4.8, GX - 3.6), (GX + 3.6, GX + 4.8)):
    for k in range(5):
        ya = GY0 + 1.8 + (GY1 - GY0 - 1.8) * k / 5
        K.box('ashlar', x0, ya, x1, ya + (GY1 - GY0 - 1.8) / 5, TOP - 0.8, TOP + rnd.uniform(1.2, 2.0))
for k in range(4):
    ya = GY0 + k * (GY1 - GY0 - 1.4) / 3
    for s in (-1, 1):
        wide = 3.0 if k == 0 else 1.8
        thick = 1.8 if k == 0 else 1.4
        xa, xb = GX + s * 1.8, GX + s * (1.8 + wide)
        h = rnd.uniform(1.6, 2.3)
        K.box('ashlar', xa, ya, xb, ya + thick, TOP - 1.5, TOP + h)
        K.box('ashlar', xa + s * 0.25, ya + 0.2, xb - s * 0.45, ya + thick - 0.2, TOP + h, TOP + h + 0.5)
line_wall('rubble', ((GX - 4.8, GY0 + 0.9), (-11.6, -6.0), (-12.8, -1.6)), 1.6, TOP - 0.8, (1.0, 1.5))

# ------------------------------------------------------------------ the sacred area: the round altar, a temple, older walls
lathe('altar', M['mgField'], [(0.0, 0.0), (AR * S, 0.0), ((AR - 0.05) * S, 0.9 * S), ((AR - 0.2) * S, 1.4 * S), (0.0, 1.45 * S)],
      PL.p(AX, AY, FLOOR - 0.2).to_tuple(), segs=48)
for k in range(24):
    a = 2 * math.pi * k / 24
    K.blob('field', AX + (AR - 0.45) * math.cos(a), AY + (AR - 0.45) * math.sin(a), FLOOR + 1.45, rnd.uniform(0.32, 0.4), 0.75)
for k in range(4):
    K.box('ashlar', AX - 0.9, AY - AR + 0.3 - 0.3 * (k + 1), AX + 0.9, AY - AR + 0.3 - 0.3 * k, FLOOR - 0.2, FLOOR + 1.2 - 0.3 * k)
room('rubble', 5.2, 2.8, 7.8, 8.4, 0.7, FLOOR - 0.2, (1.0, 1.4))
K.box('rubble', 6.0, 4.4, 6.6, 5.1, FLOOR - 0.2, FLOOR + 0.9)
K.box('rubble', 6.0, 6.0, 6.6, 6.7, FLOOR - 0.2, FLOOR + 0.9)
K.box('rubble', -3.4, 2.7, -1.6, 3.3, FLOOR - 0.2, FLOOR + 0.8)
for c in (-2.8, 5.6, 7.6):
    K.box('rubble', c - 0.45, PIT[3] - 1.1, c + 0.45, PIT[3] + 0.2, FLOOR - 0.1, FLOOR + rnd.uniform(0.8, 1.2))
for c in (4.5, 8.5):
    K.box('rubble', PIT[0] - 0.2, c - 0.45, PIT[0] + 1.1, c + 0.45, FLOOR - 0.1, FLOOR + rnd.uniform(0.8, 1.2))
for k in range(9):
    x = PIT[0] + 0.5 + k * (PIT[2] - PIT[0] - 1.0) / 8
    K.box('timber', x - 0.07, PIT[1] - 0.42, x + 0.07, PIT[1] - 0.28, TOP - 0.2, TOP + 1.05)
for z in (0.55, 1.0):
    K.box('timber', PIT[0] + 0.4, PIT[1] - 0.41, PIT[2] - 0.4, PIT[1] - 0.29, TOP + z - 0.06, TOP + z + 0.04)

# ------------------------------------------------------------------ the stables: rows of rough stone pillars, a few broken, troughs between
for row, y in enumerate(ROWS):
    for k in range(5):
        x = 2.55 + 1.8 * k
        h = rnd.uniform(0.6, 1.1) if (row, k) in BROKEN else rnd.uniform(1.75, 2.0)
        K.turned_box('pillar', x, y, rnd.uniform(0.56, 0.62), rnd.uniform(0.54, 0.6), TOP - 0.3, TOP + min(h, rnd.uniform(0.8, 1.0)), rnd.uniform(-0.1, 0.1))
        if h > 1.2:
            K.turned_box('pillar', x + rnd.uniform(-0.03, 0.03), y, rnd.uniform(0.48, 0.54), rnd.uniform(0.48, 0.54), TOP + 0.75, TOP + h,
                         rnd.uniform(-0.15, 0.15))
        if k < 4 and row != 1:
            K.box('stone', x + 0.42, y - 0.25, x + 1.38, y + 0.25, TOP - 0.3, TOP + 0.65)
K.turned_box('pillar', 8.05, -5.35, 0.9, 0.5, TOP - 0.05, TOP + 0.45, 0.4)
K.turned_box('pillar', 5.25, -4.45, 0.9, 0.5, TOP - 0.05, TOP + 0.45, -0.3)
K.box('rubble', 1.2, -8.1, 11.0, -7.4, TOP - 0.8, TOP + 0.7)
K.box('rubble', 1.2, -7.4, 1.9, -1.4, TOP - 0.3, TOP + 0.55)
K.box('rubble', 10.3, -7.4, 11.0, -1.4, TOP - 0.6, TOP + 0.6)

# ------------------------------------------------------------------ the water shaft
annulus('shaftLining', M['mgRubble'], (RS + 0.6) * S, RS * S, PL.p(0, 0, -1.3).z, PL.p(0, 0, TOP).z, segs=64, center=PL.xy(SX, SY))
cylinder('shaftDark', M['mgDark'], RS * S, 0.1 * S, PL.p(SX, SY, -1.2).to_tuple(), segs=48)
for k in range(27):
    a = math.radians(A0 + 14.0 + 12.6 * k)
    K.turned_box('rubble', SX + (RS + 0.35) * math.cos(a), SY + (RS + 0.35) * math.sin(a), 0.68, 0.55, TOP - 0.1, TOP + 0.8 + 0.04 * (k % 2), a + math.pi / 2)
for k in range(STEPS):
    a = math.radians(A0 + 10.0 * k)
    z = TOP - RISE * (k + 1)
    K.turned_box('timber', SX + (RS - 0.5) * math.cos(a), SY + (RS - 0.5) * math.sin(a), 0.95, 0.42, z - 0.06, z, a)
    K.turned_box('steel', SX + (RS - 0.5) * math.cos(a), SY + (RS - 0.5) * math.sin(a), 0.5, 0.12, z - 0.4, z - 0.06, a + math.pi / 2)
for k in range(0, STEPS, 3):
    a = math.radians(A0 + 10.0 * k)
    x, y = SX + (RS - 0.95) * math.cos(a), SY + (RS - 0.95) * math.sin(a)
    bar(f'shaftPost{k}', M['mgSteel'], PL.p(x, y, TOP - RISE * (k + 1)), PL.p(x, y, TOP + 0.9 - RISE * (k + 1)), 0.06 * S)
tube('shaftRail', M['mgSteel'], [PL.p(SX + (RS - 0.95) * math.cos(math.radians(A0 + 10.0 * k)), SY + (RS - 0.95) * math.sin(math.radians(A0 + 10.0 * k)),
                                      TOP + 0.9 - RISE * (k + 1)).to_tuple() for k in range(STEPS)], 0.05 * S)

# ------------------------------------------------------------------ the palace
room('rubble', -13.2, -0.6, -8.8, 2.0, 0.7, TOP - 0.3, (0.6, 1.0))
K.box('rubble', -11.3, -0.1, -10.7, 1.5, TOP - 0.3, TOP + 0.8)
K.box('rubble', -12.5, 0.5, -11.3, 1.1, TOP - 0.3, TOP + 0.6)
K.box('ashlar', -13.5, -0.9, -12.3, 0.3, TOP - 0.3, TOP + 1.3)
K.box('ashlar', -9.7, -0.9, -8.5, 0.3, TOP - 0.3, TOP + 1.2)

# ------------------------------------------------------------------ trees on the slopes, visitors
for k, (x, y) in enumerate(((-11.2, 10.8), (11.8, 9.6), (15.2, -2.0), (-15.4, 2.6))):
    tree(f'tree{k}', *PL.xy(x, y), h=rnd.uniform(3.2, 3.8) * S, r=rnd.uniform(1.2, 1.4) * S, mat='mgTree', z=PL.p(0, 0, ground(x, y)).z)
SPOTS = [(x, y, ground(x, y)) for x, y in ((GX, -12.6), (GX + 0.6, -5.0), (4.2, -0.7), (10.9, 3.4))]
K.people(SPOTS, PL.people_scale(1.0), seed=208379)
K.build({'ashlar': M['mgAshlar'], 'rubble': M['mgRubble'], 'pillar': M['mgPillar'], 'stone': M['mgStone'], 'field': M['mgField'], 'timber': M['mgTimber'],
         'steel': M['mgSteel']})

# turned so the gate looks towards the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('megiddo')
