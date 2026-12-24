# The Eisinga Planetarium in Franeker, in the high-quality look (hq.py, parts.py), laid out in metres: Eise
# Eisinga's house on the canal, its brick front with white plaster cornice, door and windows and the
# green signboard, cut away above the living room so its ceiling shows from above: the deep blue boards
# with the gilded orrery built into them, the sun in the middle, the planets' gold rings and balls, the
# zodiac band round them and the small dials either side, with the roof's cut section standing behind.
# Either side the neighbouring houses with their crow-stepped and neck gables and a plastered cornice house,
# in muted brown and ochre brick with white windows and green shutters; in front the brick-paved quay
# with its trees and bicycles, and the canal with a moored boat. The ground is one piece with the base.
# Run: blender -b --factory-startup -P eisinga.py -- eisinga-1024.png 1024 eisinga.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1781)
PL = Plan(0.075, origin=(0.0, -4.0))
S = PL.S

BRICKS = {'brickA': ('#a5845a', '#d3c7b2'), 'brickB': ('#77685b', '#cbc1b2'), 'brickE': ('#867262', '#d0c6b6'), 'brickC': ('#6f5848', '#c4b8a6')}
for name, (base, mortar) in BRICKS.items():
    M['ei' + name] = cavity(ashlar('ei' + name, base, mortar, base, 0.5, 0.17, S, rough=0.85), 0.02, 0.5)
M['eiPlaster'] = cavity(material('eiPlaster', '#e9e1cd', 0.75, vary='#e1d8c3', vary_scale=12, bump=0.05, bump_scale=220), 0.02, 0.55)
M['eiWhite'] = cavity(material('eiWhite', '#f4f2ec', 0.55), 0.02, 0.55)
M['eiStone'] = cavity(material('eiStone', '#b9b4aa', 0.75, vary='#aea99f', vary_scale=14), 0.02, 0.5)
M['eiRoof'] = cavity(banded(material('eiRoof', '#3f4448', 0.45, vary='#383d41', vary_scale=10, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['eiGlass'] = material('eiGlass', '#36434f', 0.2, vary='#405060', vary_scale=4)
M['eiShutter'] = material('eiShutter', '#2f5f45', 0.55)
M['eiDoor'] = material('eiDoor', '#2f5f45', 0.5)
M['eiBoard'] = material('eiBoard', '#264a37', 0.5)
M['eiGold'] = material('eiGold', '#d9b13b', 0.3, vary='#e2bd4c', vary_scale=20, metallic=0.7)
M['eiCeiling'] = material('eiCeiling', '#1f3c88', 0.5, vary='#24448f', vary_scale=8)
M['eiCream'] = material('eiCream', '#efe4c4', 0.5)
M['eiTimber'] = material('eiTimber', '#6b4f38', 0.8, vary='#5f4530', vary_scale=12)
M['eiLeaf'] = material('eiLeaf', '#4f8a3f', 0.8, vary='#5b9548', vary_scale=14, bump=0.3, bump_scale=160)
M['eiTrunk'] = material('eiTrunk', '#6b5a48', 0.9)
M['eiIron'] = material('eiIron', '#2b2f31', 0.45, metallic=0.5)
M['eiHull'] = material('eiHull', '#f1f0ea', 0.35, coat=0.5)
M['eiHullTrim'] = material('eiHullTrim', '#2f5f45', 0.5)
M['eiLampGlass'] = material('eiLampGlass', '#f3ecd6', 0.3)
M['eiBike'] = material('eiBike', '#2f4f7a', 0.4, metallic=0.3)

M['eiKlinker'] = ashlar('eiKlinker', '#8f857a', '#7d746a', '#888075', 0.45, 0.22, S)
M['eiQuay'] = ashlar('eiQuay', '#b3aca0', '#a39c90', '#aca599', 1.4, 0.7, S)
M['eiGarden'] = material('eiGarden', '#77a54a', 0.9, vary='#6a9842', vary_scale=8, bump=0.3, bump_scale=200)
M['eiWater'] = material('eiWater', '#466f78', 0.08, vary='#4f7a83', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['eiSoil'] = material('eiSoil', '#7a5f45', 0.95, vary='#86694d', vary_scale=12, bump=0.4, bump_scale=120)
M['eiSideSand'] = cavity(banded(material('eiSideSand', '#c9ac7d', 0.9, vary='#bc9f70', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['eiClay'] = banded(material('eiClay', '#a8825c', 0.92, vary='#9a7552', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

DEPTH = 9.0                                      # the houses' depth from their fronts on y = 0
QUAY0, QUAY1 = -7.0, -15.5                       # the canal's near and far quays
ZW = -1.1                                        # the canal's water
CZ = 4.2                                         # the living room's ceiling


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the quay's brick paving, the canal, gardens behind
def gh(X, Y):
    return ZW if QUAY1 < Y < QUAY0 else 0.0


NAMES = ['eiKlinker', 'eiQuay', 'eiGarden', 'eiWater', 'eiSoil', 'eiSideSand', 'eiClay']
KLINKER, QUAYM, GARDEN, WATER, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if QUAY1 < Y < QUAY0:
        return WATER
    if Y < QUAY1 or -2.0 < Y < 0.5:
        return QUAYM
    if Y > DEPTH + 0.5:
        return GARDEN
    return KLINKER


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def front_window(x, z, w, h, hood=None, shutters=True):
    """A white sash window with small panes and a sill, with green shutters either side when asked."""
    K.window(x, 0.0, z, w, h, 0.0, -1.0, 'rect', frame='white', glass='glass', sill=True, hood=hood, bars=True, depth=0.3)
    for s in ((-1, 1) if shutters else ()):
        u = x + s * (w / 2 + 0.5)
        K.relief('shutter', u, 0.0, 0.0, -1.0, -0.05, 0.1, [(-0.3, z), (0.3, z), (0.3, z + h), (-0.3, z + h)])


def door(x, w=1.2, h=2.5):
    """A green front door in a white surround with its fanlight and a stone step."""
    K.opening('white', x, 0.0, -0.1, w + 0.4, h + 1.0, 0.0, -1.0, 'rect', 0.22)
    K.opening('door', x, 0.0, 0.0, w, h, 0.0, -1.0, 'rect', 0.3)
    K.opening('glass', x, 0.0, h + 0.15, w, 0.6, 0.0, -1.0, 'rect', 0.3)
    K.box('stone', x - w / 2 - 0.3, -0.7, x + w / 2 + 0.3, 0.05, -0.2, 0.18)


def house(x0, x1, eave, wall, kind):
    """A canal house two storeys high: windows on both floors, a door, its gable or cornice, its roof."""
    cx, w = (x0 + x1) / 2, x1 - x0
    K.box(wall, x0, 0.0, x1, DEPTH, -0.3, eave)
    door(x0 + 1.2)
    for x in (cx + 0.2, x1 - 1.4):
        front_window(x, 0.75, 1.3, 2.3, hood='cornice', shutters=False)
    for x in (cx - 1.75, cx + 1.75):
        front_window(x, eave - 3.3, 1.1, 2.1)
    if kind == 'step':
        rise = 5.6
        K.stepped_gable(wall, x0, 0.0, x1, 0.0, eave - 0.3, rise, steps=5, d0=-0.45, d1=0.15, coping='white')
        K.prism_y('roof', 0.35, DEPTH + 0.3, [(x0 - 0.1, eave - 0.25), (x1 + 0.1, eave - 0.25), (cx, eave - 0.3 + 0.85 * rise)])
        K.window(cx, 0.0, eave + 1.2, 0.9, 1.5, 0.0, -1.0, 'rect', frame='white', glass='glass', sill=True, bars=True, depth=0.5)
    elif kind == 'neck':
        e = eave - 0.3
        K.relief(wall, cx, 0.0, 0.0, -1.0, -0.45, 0.15, [(-w / 2, e), (w / 2, e), (w / 2 - 0.3, e + 0.9), (1.7, e + 3.1), (1.7, e + 5.1), (1.1, e + 5.1),
                                                          (0.0, e + 6.0), (-1.1, e + 5.1), (-1.7, e + 5.1), (-1.7, e + 3.1), (-w / 2 + 0.3, e + 0.9)])
        for s in (-1, 1):                                              # the white scrolls on its shoulders and the top's little pediment
            K.relief('white', cx + s * 2.6, 0.0, 0.0, -1.0, -0.1, 0.25, [(-0.55 * s, e + 2.2), (0.55 * s, e + 1.6), (0.55 * s, e + 2.0), (-0.55 * s, e + 2.6)])
        K.relief('white', cx, 0.0, 0.0, -1.0, -0.1, 0.25, [(-1.3, e + 5.0), (1.3, e + 5.0), (0.0, e + 6.15)])
        K.prism_y('roof', 0.35, DEPTH + 0.3, [(x0 - 0.1, eave - 0.25), (x1 + 0.1, eave - 0.25), (cx, e + 5.0)])
        K.window(cx, 0.0, e + 2.6, 1.0, 1.7, 0.0, -1.0, 'rect', frame='white', glass='glass', sill=True, bars=True, depth=0.5)
    else:                                                              # a plastered house under a cornice, its roof's ridge along the street
        K.band('white', [(x0, 0.0), (x1, 0.0), (x1, DEPTH), (x0, DEPTH)], eave - 0.45, eave, 0.35)
        K.prism_x('roof', x0 + 0.05, x1 - 0.05, [(-0.3, eave - 0.05), (DEPTH + 0.3, eave - 0.05), (DEPTH / 2, eave + 4.6)])
        K.dormer(cx, 1.9, eave + 0.9, 1.3, 1.5, 0.0, -1.0, wall='white', roof='roof', glass='glass', out=1.4)


EW = 6.0                                         # Eisinga's house's half-width
house(-14.0, -EW, 7.8, 'brickB', 'neck')
house(EW, 14.0, 7.3, 'brickA', 'step')
K.band('stone', [(-14.0, 0.0), (14.0, 0.0), (14.0, DEPTH), (-14.0, DEPTH)], -0.3, 0.45, 0.06)

# ------------------------------------------------------------------ Eisinga's house: its front, cut away above the living room
K.box('brickE', -EW, 0.0, EW, DEPTH, -0.3, CZ)
K.relief('white', 0.0, 0.0, 0.0, -1.0, -0.1, 0.3, [(-EW, CZ - 0.25), (EW, CZ - 0.25), (EW, CZ + 0.1), (-EW, CZ + 0.1)])
door(4.3)
for x in (-4.4, -1.4):
    front_window(x, 0.7, 1.2, 2.3)
K.relief('board', -2.9, 0.0, 0.0, -1.0, -0.05, 0.1, [(-2.9, 3.3), (2.9, 3.3), (2.9, 3.9), (-2.9, 3.9)])
cu = bpy.data.curves.new('sign', 'FONT')
cu.body = 'PLANETARIUM'
cu.size = 0.46 * S
cu.extrude = 0.02 * S
cu.align_x = 'CENTER'
sign = bpy.data.objects.new('sign', cu)
bpy.context.scene.collection.objects.link(sign)
sign.data.materials.append(M['eiGold'])
sign.rotation_euler = (math.pi / 2, 0.0, 0.0)
sign.location = PL.p(-2.9, -0.12, 3.44)

# the living room's ceiling, seen from above where the roof is cut away, and the orrery built into it
BACK = 7.6                                       # the ceiling's back edge, where the roof is cut
OX, OY, OZ = 0.0, BACK / 2 + 0.05, CZ + 0.05
K.box('ceiling', -EW + 0.02, 0.1, EW - 0.02, BACK, CZ - 0.05, OZ)
RINGS = (0.75, 1.15, 1.55, 2.0, 2.5, 3.0)
for r in RINGS:
    annulus(f'orbit{r}', M['eiGold'], (r + 0.06) * S, (r - 0.06) * S, OZ * S + G, (OZ + 0.05) * S + G, segs=96, center=PL.xy(OX, OY))
Z0, Z1 = 3.22, 3.62                                # the zodiac band
annulus('zodiac', M['eiCream'], Z1 * S, Z0 * S, OZ * S + G, (OZ + 0.04) * S + G, segs=120, center=PL.xy(OX, OY))
for edge in (Z0, Z1):
    annulus(f'zodiacEdge{edge}', M['eiGold'], (edge + 0.05) * S, (edge - 0.05) * S, (OZ + 0.02) * S + G, (OZ + 0.07) * S + G, segs=120, center=PL.xy(OX, OY))
for k in range(12):
    a = 2 * math.pi * k / 12
    K.turned_box('gold', OX + (Z0 + Z1) / 2 * math.cos(a), OY + (Z0 + Z1) / 2 * math.sin(a), Z1 - Z0, 0.07, OZ, OZ + 0.06, a)
for r, a, size in zip(RINGS, (40.0, 160.0, 255.0, 95.0, 320.0, 205.0), (0.14, 0.18, 0.19, 0.16, 0.3, 0.26)):
    K.blob('gold', OX + r * math.cos(math.radians(a)), OY + r * math.sin(math.radians(a)), OZ + 0.08 + size, size, 1.0)
lathe('sun', M['eiGold'], [(0.0, 0.0), (0.42 * S, 0.0), (0.38 * S, 0.15 * S), (0.2 * S, 0.27 * S), (0.0, 0.3 * S)], PL.p(OX, OY, OZ), segs=24, smooth=True)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.solid('gold', [(OX + 0.38 * math.cos(a - 0.12), OY + 0.38 * math.sin(a - 0.12)), (OX + 0.6 * math.cos(a), OY + 0.6 * math.sin(a)),
                     (OX + 0.38 * math.cos(a + 0.12), OY + 0.38 * math.sin(a + 0.12))], OZ - 0.02, OZ + 0.04)
for s in (-1, 1):                                                       # the small dials either side
    DX = OX + s * 4.85
    annulus(f'dial{s}', M['eiGold'], 0.85 * S, 0.72 * S, OZ * S + G, (OZ + 0.05) * S + G, segs=48, center=PL.xy(DX, OY))
    K.turned_box('gold', DX + 0.3, OY + 0.1 * s, 0.6, 0.07, OZ, OZ + 0.06, 0.4 * s)
    K.blob('gold', DX, OY, OZ + 0.08, 0.1, 0.6)
# the roof's back slope, cut where the ceiling ends, its section plastered with the rafters drawn on it
K.prism_x('roof', -EW, EW, [(BACK + 0.08, CZ - 0.05), (DEPTH + 0.3, CZ - 0.05), (DEPTH + 0.3, CZ + 0.9), (BACK + 0.08, CZ + 4.4)])
K.prism_x('plaster', -EW, EW, [(BACK, CZ - 0.05), (BACK + 0.1, CZ - 0.05), (BACK + 0.1, CZ + 4.42), (BACK, CZ + 4.42)])
for x in (-4.5, -1.5, 1.5, 4.5):
    K.relief('timber', x, BACK, 0.0, -1.0, -0.03, 0.06, [(-0.13, CZ + 0.05), (0.13, CZ + 0.05), (0.13, CZ + 4.3), (-0.13, CZ + 4.3)])
K.relief('timber', 0.0, BACK, 0.0, -1.0, -0.03, 0.05, [(-EW + 0.1, CZ + 2.4), (EW - 0.1, CZ + 2.4), (EW - 0.1, CZ + 2.65), (-EW + 0.1, CZ + 2.65)])

# ------------------------------------------------------------------ the quay: its stone edges, trees, bicycles, a boat on the canal
for y0, y1 in ((QUAY0 - 0.4, QUAY0 + 0.35), (QUAY1 - 0.35, QUAY1 + 0.4)):
    K.clipped('stone', [(-60.0, y0), (60.0, y0), (60.0, y1), (-60.0, y1)], ZW - 0.5, 0.18)


def lime_tree(x, y):
    """A pollarded lime on the quay: a straight trunk and a neat round crown."""
    cylinder(f'lime{x:+.0f}', M['eiTrunk'], 0.18 * S, 4.2 * S, PL.p(x, y, -0.1), segs=8)
    K.blob('leaf', x, y, 6.2, 1.5, 0.9)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.4
        K.blob('leaf', x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), 5.2 + 0.3 * (k % 2), 1.25, 0.9)


for x in (-16.8, 16.8):
    lime_tree(x, -3.2)


def bike(x, y, a):
    """A bicycle leaning on its stand: two wheels, the frame, the saddle and handlebars."""
    ca, sa = math.cos(a), math.sin(a)
    for s in (-1, 1):
        annulus(f'wheel{x:+.1f}{s}', M['eiIron'], 0.36 * S, 0.31 * S, -0.03 * S, 0.03 * S, segs=20,
                matrix=Matrix.Translation(PL.p(x + s * 0.55 * ca, y + s * 0.55 * sa, 0.36)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    for p0, p1 in (((-0.55, 0.36), (0.0, 0.85)), ((0.0, 0.85), (0.55, 0.36)), ((-0.55, 0.36), (0.1, 0.4)), ((0.1, 0.4), (0.0, 0.85)), ((0.55, 0.36), (0.45, 1.0))):
        bar(f'frame{x:+.1f}{p0}', M['eiBike'], PL.p(x + p0[0] * ca, y + p0[0] * sa, p0[1]), PL.p(x + p1[0] * ca, y + p1[0] * sa, p1[1]), 0.05 * S)
    K.turned_box('tyre', x - 0.05 * ca, y - 0.05 * sa, 0.25, 0.1, 0.85, 0.95, a)
    K.turned_box('tyre', x + 0.45 * ca, y + 0.45 * sa, 0.08, 0.55, 0.98, 1.04, a)


bike(-9.6, -0.9, 0.0)
bike(8.6, -0.9, 0.0)
bike(1.6, -0.9, 0.0)
K.turned_box('hull', 5.0, -9.2, 6.4, 2.1, ZW - 0.4, ZW + 0.55, 0.0)
K.turned_box('hullTrim', 5.0, -9.2, 6.5, 2.16, ZW + 0.45, ZW + 0.62, 0.0)
K.turned_box('timber', 5.0, -9.2, 5.6, 1.6, ZW + 0.5, ZW + 0.58, 0.0)
K.turned_box('hullTrim', -9.0, -12.6, 4.4, 1.6, ZW - 0.3, ZW + 0.45, 0.0)
K.turned_box('hull', -9.0, -12.6, 3.8, 1.2, ZW + 0.4, ZW + 0.5, 0.0)
for x in (-12.0, 12.0):
    K.lamp(x, QUAY1 - 1.2, 3.8, 'iron')
for x, y in ((-3.5, -18.6), (12.0, -18.2)):
    K.box('timber', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.42, 0.52)
    K.box('timber', x - 1.0, y + 0.2, x + 1.0, y + 0.3, 0.52, 0.95)
    for u in (-0.8, 0.8):
        K.box('iron', x + u - 0.05, y - 0.22, x + u + 0.05, y + 0.25, 0.0, 0.42)
for x in (-10.0, -3.0, 11.0):
    cylinder(f'bollard{x:+.0f}', M['eiIron'], 0.13 * S, 0.7 * S, PL.p(x, QUAY0 + 0.7, -0.1), segs=10)

K.people([(-6.5, -3.5), (1.0, -4.5), (10.0, -3.0), (-13.0, -4.5), (13.5, -5.0), (-2.6, -1.3), (3.0, -17.5), (-8.0, -18.0), (9.0, -19.0)], PL.people_scale(), seed=1781)
K.build({'brickA': M['eibrickA'], 'brickB': M['eibrickB'], 'brickC': M['eibrickC'], 'brickE': M['eibrickE'], 'plaster': M['eiPlaster'],
         'white': M['eiWhite'], 'stone': M['eiStone'], 'roof': M['eiRoof'], 'glass': M['eiGlass'], 'shutter': M['eiShutter'], 'door': M['eiDoor'],
         'board': M['eiBoard'], 'gold': M['eiGold'], 'ceiling': M['eiCeiling'], 'timber': M['eiTimber'], 'leaf': M['eiLeaf'], 'tyre': M['eiIron'], 'iron': M['eiIron'], 'lampGlass': M['eiLampGlass'],
         'hull': M['eiHull'], 'hullTrim': M['eiHullTrim']})
bpy.context.view_layer.update()
TURN = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('eisinga')
