# Orheiul Vechi in the high-quality look (hq.py, parts.py), laid out in metres, drawn much smaller than
# it is. The low limestone cliff of the promontory curving round the bend of the Răut, in two tiers of
# pale beds with a ledge between, shrubs clinging to it; in its face the cave monastery: the balcony
# on the ledge with its stone parapet and timber rail, the arched door into the rock in its stone frame
# and the little windows of the cells; on the clifftop the white church of the Ascension, its nave
# under a grey roof, the drum and green onion dome over it, the round apse, and the bell tower at the
# west end with its belfry and green dome, gilt crosses on top; the monks' house behind; the old stone
# cross at the cliff's edge; paths, a few trees and visitors. Below, the river winding round the foot
# of the cliff, its green banks, and the strips of field and willows on the far side of the bend.
# The clifftop runs out to the base's edge and is cut straight there.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P orheiul-vechi.py -- orheiul-vechi-1024.png 1024 orheiul-vechi.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.058, origin=(0.0, 0.0))
S = PL.S
M['ovMeadow'] = material('ovMeadow', '#93b35c', 0.9, vary='#86a651', vary_scale=20, bump=0.4, bump_scale=300)
M['ovBank'] = material('ovBank', '#79a050', 0.9, vary='#6d9347', vary_scale=20, bump=0.4, bump_scale=300)
M['ovWater'] = material('ovWater', '#5b97ad', 0.1, vary='#66a2b7', vary_scale=6, bump=0.15, bump_scale=40)
M['ovTop'] = material('ovTop', '#a9b66c', 0.92, vary='#9caa61', vary_scale=24, bump=0.5, bump_scale=400)
M['ovPath'] = material('ovPath', '#ddd3b8', 0.95, vary='#d2c7aa', vary_scale=40, bump=0.4, bump_scale=600)
M['ovHay'] = material('ovHay', '#cdbf74', 0.95, vary='#c2b469', vary_scale=40, bump=0.4, bump_scale=600)
M['ovSoil'] = material('ovSoil', '#8c6f51', 0.95, vary='#7f6449', vary_scale=30, bump=0.5, bump_scale=300)
M['ovPlough'] = material('ovPlough', '#9c7c5a', 0.95, vary='#8f7051', vary_scale=40, bump=0.6, bump_scale=600)
M['ovWhite'] = cavity(material('ovWhite', '#f4f1ea', 0.6, vary='#ebe7dd', vary_scale=10, bump=0.1, bump_scale=200), 0.03, 0.6)
M['ovRoof'] = material('ovRoof', '#6f7a84', 0.45, vary='#77828b', vary_scale=10, metallic=0.3)
M['ovDome'] = material('ovDome', '#3f8f66', 0.35, vary='#48996f', vary_scale=8, metallic=0.4)
M['ovGold'] = material('ovGold', '#d4b04a', 0.25, metallic=0.9)
M['ovGlass'] = material('ovGlass', '#2f3a44', 0.15)
M['ovDark'] = material('ovDark', '#1f1b18', 0.95)
M['ovFrame'] = cavity(material('ovFrame', '#d9cfb8', 0.85, vary='#cbc0a6', vary_scale=12, bump=0.5, bump_scale=150), 0.03, 0.5)
M['ovTimber'] = material('ovTimber', '#6e4e34', 0.8, vary='#7a593d', vary_scale=20)
M['ovShrub'] = material('ovShrub', '#5f8a43', 0.85, vary='#6c964d', vary_scale=12, bump=0.3, bump_scale=150)
M['ovTree'] = material('ovTree', '#4f8a45', 0.85, vary='#5c974f', vary_scale=12, bump=0.3, bump_scale=120)
M['ovWillow'] = material('ovWillow', '#86a85a', 0.85, vary='#93b465', vary_scale=12, bump=0.3, bump_scale=120)
H = 8.0                                            # the clifftop above the valley
LEDGE = 4.0                                        # the ledge between the cliff's two tiers
PC, PA, PB = (0.0, 7.0), 25.0, 14.5                # the promontory's ellipse: its middle and half axes
RA, RB = 31.0, 19.0                                # the river's ellipse round the same middle
CX, CY = -2.0, 4.5                                 # the church's middle
BX = 2.5                                           # the cave monastery's balcony
FIELDS = ((-15.0, -21.0, -7.0, -16.5, 6), (-6.0, -22.0, 3.0, -17.5, 7), (4.5, -21.0, 12.5, -16.5, 6))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def edge(mx, my):
    """About how far (metres) the point lies outside the promontory's foot: negative inside."""
    return (math.hypot((mx - PC[0]) / PA, (my - PC[1]) / PB) - 1.0) * PB + 0.3 * math.sin(0.7 * mx) + 0.15 * math.sin(1.9 * mx + 1.0)


def river(mx, my):
    """How far the point lies from the river's middle line, in metres."""
    return abs(math.hypot((mx - PC[0]) / RA, (my - PC[1]) / RB) - 1.0) * RB


def ground(mx, my):
    """The valley's meadow with the river winding round the promontory, and the cliff rising in two tiers
    to the clifftop, which climbs gently towards the back and runs out to the base's edge."""
    d = -edge(mx, my)
    notch = 0.9 * smooth((3.6 - abs(mx - BX)) / 0.4)
    cliff = LEDGE * smooth(d / 0.6) + (H - LEDGE) * smooth((d - 1.6 - notch) / 0.6)
    rise = 0.8 * smooth((my - 5.0) / 15.0) * smooth((d - 3.0) / 4.0)
    return 0.05 + cliff + rise - 0.9 * smooth((2.6 - river(mx, my)) / 1.0)


def foot(mx, d):
    """Where, along y on the front, the line d metres inside the promontory's foot crosses x = mx."""
    lo, hi = PC[1] - PB - 3.0, PC[1]
    while hi - lo > 0.001:
        mid = (lo + hi) / 2
        if -edge(mx, mid) < d:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


STRATA = []
strata_rnd = random.Random(2382)
top = 0.0
while top < 12.0:
    colour = strata_rnd.choice([c for c in ('#e2d6ba', '#cbbd9b', '#b8a885', '#d8ccae', '#a8987a') if not STRATA or c != STRATA[-1][1]])
    STRATA.append((top, colour))
    top += strata_rnd.uniform(0.4, 1.1)


def strata(name):
    """The limestone where it is cut: pale beds by height (each bed's foot in STRATA, metres), a little
    wavy, coloured per point so they run level across every face."""
    mat = material(name, '#d8ccae', 0.9, bump=0.9, bump_scale=90)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    wave = n.new('ShaderNodeTexNoise')
    wave.inputs['Scale'].default_value = 3.0
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    height = n.new('ShaderNodeMath')
    height.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], height.inputs[0])
    height.inputs[1].default_value = 1.0 / (12.0 * S)
    height.inputs[2].default_value = -G / (12.0 * S) - 0.012
    wavy = n.new('ShaderNodeMath')
    wavy.operation = 'MULTIPLY_ADD'
    l.new(wave.outputs['Fac'], wavy.inputs[0])
    wavy.inputs[1].default_value = 0.024
    l.new(height.outputs['Value'], wavy.inputs[2])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = lin(STRATA[0][1])
    ramp.color_ramp.elements[1].position = STRATA[1][0] / 12.0
    ramp.color_ramp.elements[1].color = lin(STRATA[1][1])
    for bed, colour in STRATA[2:]:
        ramp.color_ramp.elements.new(bed / 12.0).color = lin(colour)
    l.new(wavy.outputs['Value'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['ovRock'] = cavity(strata('ovRock'), 0.04, 0.55)
NAMES = ['ovMeadow', 'ovBank', 'ovWater', 'ovRock', 'ovTop', 'ovPath', 'ovHay', 'ovPlough', 'ovSoil']
TW = (CX - 10.0, CY - 2.3, CX - 5.6, CY + 2.3)     # the bell tower
HOUSE = (8.5, 10.0, 15.5, 14.0)                    # the monks' house
PATHS = [[(x, foot(x, 4.4)) for x in (-20.0, -15.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0)],
         [((TW[0] + TW[2]) / 2, TW[1]), ((TW[0] + TW[2]) / 2, foot((TW[0] + TW[2]) / 2, 4.4))],
         [(12.0, HOUSE[1]), (12.0, foot(12.0, 4.4))]]


def on_path(mx, my):
    for line in PATHS:
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = max(0.0, min(1.0, ((mx - x0) * dx + (my - y0) * dy) / (dx * dx + dy * dy)))
            if math.hypot(mx - x0 - t * dx, my - y0 - t * dy) < 0.75:
                return True
    return False


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    d = river(mx, my)
    if d < 1.9 and z < 0.0:
        return 2
    if nz < 0.55:
        return 3
    if d < 3.4 and z / S < 0.4:
        return 1
    if z / S > 1.0:
        return 5 if z / S > H - 0.5 and on_path(mx, my) else 4
    for k, (x0, y0, x1, y1, stripes) in enumerate(FIELDS):
        if x0 < mx < x1 and y0 < my < y1:
            return 6 if int((mx - x0) / (x1 - x0) * stripes) % 2 == k % 2 else 7
    return 0


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=360, segs=1100,
                   side=lambda z, x, y: 3 if z > S else 8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(523)


def onion(name, x, y, z, r, h):
    """An onion dome of radius r (metres) and height h on a drum top at z, its gilt cross above."""
    prof = [(1.0, 0.0), (1.12, 0.18), (1.08, 0.42), (0.78, 0.66), (0.36, 0.84), (0.1, 0.95), (0.0, 1.0)]
    lathe(name, M['ovDome'], [(a * r * S, b * h * S) for a, b in prof], PL.p(x, y, z).to_tuple(), segs=32, smooth=True)
    K.box('gold', x - 0.07, y - 0.07, x + 0.07, y + 0.07, z + h - 0.1, z + h + 1.6)
    K.box('gold', x - 0.5, y - 0.07, x + 0.5, y + 0.07, z + h + 1.0, z + h + 1.15)
    K.box('gold', x - 0.25, y - 0.07, x + 0.25, y + 0.07, z + h + 1.35, z + h + 1.45)


# ------------------------------------------------------------------ the church of the Ascension
GZ = H + 0.2
NAVE = (CX - 5.6, CY - 3.8, CX + 8.0, CY + 3.8)
WALL = GZ + 7.0
K.box('white', NAVE[0], NAVE[1], NAVE[2], NAVE[3], GZ - 0.6, WALL)
K.box('white', NAVE[0] - 0.15, NAVE[1] - 0.15, NAVE[2] + 0.15, NAVE[3] + 0.15, GZ - 0.6, GZ + 0.5)
K.box('white', NAVE[0] - 0.25, NAVE[1] - 0.25, NAVE[2] + 0.25, NAVE[1] + 0.05, WALL - 0.5, WALL)
K.box('white', NAVE[0] - 0.25, NAVE[3] - 0.05, NAVE[2] + 0.25, NAVE[3] + 0.25, WALL - 0.5, WALL)
K.prism_x('roof', NAVE[0] - 0.4, NAVE[2] + 0.4, [(NAVE[1] - 0.5, WALL - 0.1), (NAVE[3] + 0.5, WALL - 0.1), (CY, WALL + 3.0)])
for x0 in (NAVE[0] - 0.42, NAVE[2] + 0.12):
    K.prism_x('white', x0, x0 + 0.3, [(NAVE[1] + 0.1, WALL - 0.1), (NAVE[3] - 0.1, WALL - 0.1), (CY, WALL + 2.75)])
for k in range(4):
    K.window(NAVE[0] + 2.0 + 3.2 * k, NAVE[1], GZ + 2.2, 1.1, 2.6, 0.0, -1.0, shape='round', frame='white', glass='glass')
K.window(NAVE[0] + 5.2, NAVE[3], GZ + 2.2, 1.1, 2.6, 0.0, 1.0, shape='round', frame='white', glass='glass')
ARC = [(NAVE[2] + 3.2 * math.cos(math.radians(a)), CY + 3.2 * math.sin(math.radians(a))) for a in range(-90, 91, 10)]
K.solid('white', ARC + [(NAVE[2] - 0.4, CY + 3.2), (NAVE[2] - 0.4, CY - 3.2)], GZ - 0.6, WALL - 0.8)
K.polygon_roof('roof', [(NAVE[2] + 3.6 * math.cos(math.radians(a)), CY + 3.6 * math.sin(math.radians(a))) for a in range(-90, 91, 10)],
               (NAVE[2], CY, WALL + 1.0), WALL - 0.85)
for a in (-55.0, 0.0, 55.0):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    K.window(NAVE[2] + 3.2 * c, CY + 3.2 * s_, GZ + 2.2, 0.9, 2.2, c, s_, shape='round', frame='white', glass='glass')
DX = CX + 2.2
cylinder('drum', M['ovWhite'], 2.4 * S, 3.4 * S, PL.p(DX, CY, WALL + 1.6).to_tuple(), segs=32)
annulus('drumCornice', M['ovWhite'], 2.65 * S, 2.2 * S, PL.p(0, 0, WALL + 4.75).z, PL.p(0, 0, WALL + 5.1).z, segs=32, center=PL.xy(DX, CY))
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.window(DX + 2.4 * math.cos(a), CY + 2.4 * math.sin(a), WALL + 2.4, 0.6, 1.5, math.cos(a), math.sin(a), shape='round', frame='white', glass='glass',
             sill=False)
onion('mainDome', DX, CY, WALL + 5.0, 2.3, 4.2)
for z0, z1, inset in ((GZ - 0.6, GZ + 8.6, 0.0), (GZ + 8.6, GZ + 13.4, 0.35)):
    K.box('white', TW[0] + inset, TW[1] + inset, TW[2] - inset, TW[3] - inset, z0, z1)
    K.box('white', TW[0] + inset - 0.25, TW[1] + inset - 0.25, TW[2] - inset + 0.25, TW[3] - inset + 0.25, z1 - 0.45, z1)
TX = (TW[0] + TW[2]) / 2
for x, y, nx, ny in ((TX, TW[1] + 0.35, 0.0, -1.0), (TW[0] + 0.35, CY, -1.0, 0.0), (TX, TW[3] - 0.35, 0.0, 1.0), (TW[2] - 0.35, CY, 1.0, 0.0)):
    K.window(x, y, GZ + 9.6, 1.4, 2.6, nx, ny, shape='round', frame='white', glass='dark', sill=False)
K.window(TX, TW[1], GZ + 0.05, 1.6, 2.9, 0.0, -1.0, shape='round', frame='white', glass='dark', sill=False)
K.window(TX, TW[1], GZ + 4.8, 0.8, 1.8, 0.0, -1.0, shape='round', frame='white', glass='glass')
K.window(TW[0], CY, GZ + 4.8, 0.8, 1.8, -1.0, 0.0, shape='round', frame='white', glass='glass')
K.hip('roof', TW[0] + 0.1, TW[1] + 0.1, TW[2] - 0.1, TW[3] - 0.1, GZ + 13.4, 0.9, 0.2)
cylinder('towerDrum', M['ovWhite'], 1.2 * S, 1.4 * S, PL.p(TX, CY, GZ + 13.8).to_tuple(), segs=24)
onion('towerDome', TX, CY, GZ + 15.2, 1.25, 2.8)

# ------------------------------------------------------------------ the monks' house
K.box('white', HOUSE[0], HOUSE[1], HOUSE[2], HOUSE[3], GZ - 0.4, GZ + 3.2)
K.prism_x('roof', HOUSE[0] - 0.4, HOUSE[2] + 0.4, [(HOUSE[1] - 0.4, GZ + 3.15), (HOUSE[3] + 0.4, GZ + 3.15), ((HOUSE[1] + HOUSE[3]) / 2, GZ + 4.9)])
for k in range(3):
    K.window(HOUSE[0] + 1.4 + 2.1 * k, HOUSE[1], GZ + 0.9, 0.9, 1.3, 0.0, -1.0, frame='white', glass='glass', depth=0.2)

# ------------------------------------------------------------------ the cave monastery: the rock face, the balcony, the door and the cells
FY = foot(BX, 0.0)
FACE = FY + 2.5                                    # the cave's face, at the back of the alcove cut into the upper tier
K.box('rock', BX - 3.4, FACE, BX + 3.4, FACE + 2.5, LEDGE - 0.2, H - 0.05)
K.box('rock', BX - 3.1, FY - 0.3, BX + 3.1, FACE, LEDGE - 0.6, LEDGE + 0.1)
for x0, y0, x1, y1 in ((BX - 3.1, FY - 0.3, BX + 3.1, FY + 0.05), (BX - 3.1, FY + 0.05, BX - 2.75, FACE), (BX + 2.75, FY + 0.05, BX + 3.1, FACE)):
    K.box('rock', x0, y0, x1, y1, LEDGE + 0.1, LEDGE + 0.8)
for k in range(9):
    x = BX - 3.0 + 0.75 * k
    K.box('timber', x - 0.05, FY - 0.2, x + 0.05, FY - 0.1, LEDGE + 0.8, LEDGE + 1.3)
K.box('timber', BX - 3.05, FY - 0.22, BX + 3.05, FY - 0.08, LEDGE + 1.25, LEDGE + 1.37)
ARCH = [(0.7 * math.cos(math.pi * k / 10), LEDGE + 2.0 + 0.7 * math.sin(math.pi * k / 10)) for k in range(11)]
K.relief('frame', BX, FACE, 0.0, -1.0, 0.0, 0.05, [(-1.05, LEDGE + 0.1), (1.05, LEDGE + 0.1)] + [(u * 1.5, z + (z - LEDGE - 2.0) * 0.5) for u, z in ARCH])
K.relief('dark', BX, FACE, 0.0, -1.0, 0.0, 0.08, [(-0.7, LEDGE + 0.1), (0.7, LEDGE + 0.1)] + ARCH)
for dx, z in ((-2.5, LEDGE + 1.4), (-1.6, LEDGE + 1.6), (1.7, LEDGE + 1.6), (2.6, LEDGE + 1.3), (-1.1, LEDGE + 3.1), (1.2, LEDGE + 3.2)):
    K.relief('dark', BX + dx, FACE, 0.0, -1.0, 0.0, 0.08, [(-0.28, z), (0.28, z), (0.28, z + 0.55), (-0.28, z + 0.55)])

# ------------------------------------------------------------------ the old stone cross at the edge
XX = 10.5
XY = foot(XX, 3.0)
K.box('frame', XX - 0.7, XY - 0.7, XX + 0.7, XY + 0.7, H - 0.3, H + 0.5)
K.box('frame', XX - 0.22, XY - 0.18, XX + 0.22, XY + 0.18, H + 0.5, H + 4.2)
K.box('frame', XX - 1.0, XY - 0.17, XX + 1.0, XY + 0.17, H + 3.0, H + 3.4)

# ------------------------------------------------------------------ shrubs on the cliff, trees, willows by the river, visitors
for k in range(30):
    x = rnd.uniform(-22.0, 22.0)
    y = foot(x, rnd.choice((-0.4, 1.1)))
    if abs(x - BX) < 4.4 or PL.r(x, y) > PL.reach - 2.5:
        continue
    K.blob('shrub', x, y, ground(x, y) + 0.3, rnd.uniform(0.5, 0.8), 0.8)
for k, (x, y) in enumerate(((-16.0, 12.0), (-9.0, 15.5), (3.0, 15.0), (18.0, 8.0), (-19.5, 6.0))):
    tree(f'tree{k}', *PL.xy(x, y), h=rnd.uniform(4.2, 5.2) * S, r=rnd.uniform(1.7, 2.1) * S, mat='ovTree', z=PL.p(0, 0, ground(x, y)).z)
for k, (x, y) in enumerate(((-17.0, -12.8), (16.5, -12.6), (-10.5, -15.2))):
    tree(f'willow{k}', *PL.xy(x, y), h=rnd.uniform(3.6, 4.4) * S, r=rnd.uniform(1.8, 2.1) * S, mat='ovWillow', z=PL.p(0, 0, ground(x, y)).z)
SPOTS = [(x, y, ground(x, y)) for x, y in ((TX + 0.4, foot(TX, 4.4)), (6.5, foot(6.5, 4.4)))]
SPOTS += [(BX - 1.6, FY + 0.6, LEDGE + 0.1), (BX + 1.2, FY + 0.8, LEDGE + 0.1)]
K.people(SPOTS, PL.people_scale(1.0), seed=523)
K.build({'white': M['ovWhite'], 'roof': M['ovRoof'], 'glass': M['ovGlass'], 'dark': M['ovDark'], 'gold': M['ovGold'], 'rock': M['ovRock'],
         'timber': M['ovTimber'], 'frame': M['ovFrame'], 'shrub': M['ovShrub']})

# turned so the cliff's face looks towards the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('orheiul-vechi')
