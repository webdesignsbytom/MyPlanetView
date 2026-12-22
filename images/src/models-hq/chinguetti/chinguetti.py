# Chinguetti, Mauritania, in the high-quality look (hq.py, parts.py), laid out in metres: the Friday mosque
# of the old ksar in the Adrar, the seventh holy city of Islam to many. Its square minaret of dry-laid
# stone, the flat red-brown slabs stacked without mortar, tapering a little as it rises, its narrow slit
# openings and its door, the crenellated top with a pinnacle at each corner and one in the middle, each
# crowned with an ostrich egg; beside it the low flat-roofed prayer hall of the same stone, its parapet,
# its wooden spouts, and the walled courtyard before it with its gate; the packed sand round about, a dune
# of the Sahara pressing in behind, a few date palms, and people. The ground is one piece with the base.
# Run: blender -b --factory-startup -P chinguetti.py -- chinguetti-1024.png 1024 chinguetti.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(777)
PL = Plan(0.058, origin=(-1.5, 1.0))
S = PL.S
M['chSand'] = material('chSand', '#e3b47a', 0.95, vary='#d9a86d', vary_scale=5, bump=0.25, bump_scale=300)
M['chPacked'] = material('chPacked', '#d6aa78', 0.95, vary='#c99d6b', vary_scale=18, bump=0.3, bump_scale=400)
M['chDune'] = material('chDune', '#ebbf83', 0.95, vary='#e2b276', vary_scale=4, bump=0.15, bump_scale=300)
M['chStone'] = cavity(masonry('chStone', '#ad7049', '#80543a', scale=54.0, rough=0.92, vary='#9d6340'), 0.02, 0.45)
M['chDark'] = cavity(masonry('chDark', '#93603f', '#6b4630', scale=54.0, rough=0.92, vary='#865739'), 0.02, 0.45)
M['chPlaster'] = material('chPlaster', '#c48e62', 0.9, vary='#b8845a', vary_scale=14, bump=0.3, bump_scale=200)
M['chWood'] = material('chWood', '#6b4a2e', 0.8, vary='#5c3f27', vary_scale=30)
M['chEgg'] = material('chEgg', '#f2ede0', 0.4, vary='#e9e2d2', vary_scale=10)
M['chPalm'] = material('chPalm', '#5d7a37', 0.8, vary='#526d30', vary_scale=14, bump=0.3, bump_scale=90)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def g(x, y):
    """Metres above the base: the packed sand of the town, rippled, and the dune's crescent behind."""
    ripple = 0.12 * math.sin(x * 0.9 + y * 0.35) + 0.08 * math.sin(x * 0.31 - y * 0.77)
    d = math.hypot((x - 14.0) / 1.25, y - 24.0)
    dune = 6.5 * smooth((22.0 - d) / 12.0) * smooth((y - 6.0) / 8.0)
    return 0.25 + ripple * smooth((math.hypot(x + 3.0, y - 1.0) - 16.0) / 6.0) + dune


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


NAMES = ['chSand', 'chPacked', 'chDune']


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z > 1.2 * S:
        return 2
    return 1 if math.hypot(mx + 3.0, my - 1.0) < 17.0 else 0


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the prayer hall: flat-roofed, its parapet and spouts
HX0, HX1, HY0, HY1, ZH = -11.0, 5.0, 0.0, 12.0, 4.2
HALL = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
K.solid('stone', HALL, -0.3, ZH)
K.band('plaster', HALL, ZH - 0.05, ZH + 0.7, 0.0001)                                   # the parapet round the roof
K.solid('plaster', offset_outline(HALL, -0.45), ZH - 0.05, ZH + 0.1)                    # the roof's mud surface
for x0, y0 in HALL:                                                                     # a stepped merlon at each corner
    K.box('plaster', x0 - 0.55, y0 - 0.55, x0 + 0.55, y0 + 0.55, ZH, ZH + 1.4)
    bmesh.ops.create_cone(K.bm('plaster'), cap_ends=True, segments=4, radius1=0.78 * S, radius2=0.0, depth=0.9 * S,
                          matrix=Matrix.Translation(PL.p(x0, y0, ZH + 1.85)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
for k in range(5):                                                                      # the wooden spouts draining the roof
    x = HX0 + 2.0 + (HX1 - HX0 - 4.0) * k / 4
    K.box('wood', x - 0.12, HY0 - 0.9, x + 0.12, HY0 + 0.1, ZH - 0.4, ZH - 0.2)
for k in range(4):                                                                      # its doors onto the courtyard
    x = HX0 + 2.5 + (HX1 - HX0 - 5.0) * k / 3
    K.relief('door', x, HY0, 0.0, -1.0, -0.2, 0.04, [(-0.7, -0.05), (0.7, -0.05), (0.7, 2.2), (-0.7, 2.2)])
    K.relief('wood', x, HY0, 0.0, -1.0, -0.05, 0.08, [(-0.9, 2.2), (0.9, 2.2), (0.9, 2.45), (-0.9, 2.45)])

# ------------------------------------------------------------------ the courtyard's walls and its gate
CY0, ZC = -9.0, 2.6
for x0, y0, x1, y1 in ((HX0, CY0, HX0 + 0.7, HY0), (HX1 - 0.7, CY0, HX1, HY0)):
    K.box('stone', x0, y0, x1, y1, -0.3, ZC)
GX0, GX1 = -4.2, -2.4
for x0, x1 in ((HX0, GX0), (GX1, HX1)):
    K.box('stone', x0, CY0, x1, CY0 + 0.7, -0.3, ZC)
K.box('stone', GX0 - 0.4, CY0 - 0.15, GX1 + 0.4, CY0 + 0.85, ZC - 0.1, ZC + 1.3)             # the gate's head
K.box('wood', GX0 - 0.2, CY0 - 0.2, GX1 + 0.2, CY0 + 0.9, ZC - 0.35, ZC - 0.1)
K.relief('door', (GX0 + GX1) / 2, CY0, 0.0, -1.0, -0.2, 0.03, [(-0.9, -0.05), (0.9, -0.05), (0.9, ZC - 0.35), (-0.9, ZC - 0.35)])
for x0, y0, x1, y1 in ((HX0, CY0, GX0, CY0 + 0.7), (GX1, CY0, HX1, CY0 + 0.7), (HX0, CY0 + 0.7, HX0 + 0.7, HY0), (HX1 - 0.7, CY0 + 0.7, HX1, HY0)):
    K.box('plaster', x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, ZC - 0.01, ZC + 0.2)          # the walls' mud copings

# ------------------------------------------------------------------ the minaret: tapering, its slits, its pinnacles and eggs
MX, MY, B0, B1, ZM = 8.4, -3.0, 5.4, 4.4, 18.5


def ring(half, z):
    return [PL.p(MX + sx * half, MY + sy * half, z).to_tuple() for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


loft('minaret', M['chStone'], [ring(B0 / 2, -0.3), ring(B1 / 2, ZM)], smooth=False)
for k, z in enumerate((ZM * 0.32, ZM * 0.55, ZM * 0.78)):                                   # bands of darker stone
    half = (B0 + (B1 - B0) * z / ZM) / 2
    K.box('dark', MX - half - 0.08, MY - half - 0.08, MX + half + 0.08, MY + half + 0.08, z, z + 0.45)
for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1)):                                            # the slits up each face
    for z in (5.2, 8.6, 12.0):
        half = (B0 + (B1 - B0) * (z + 0.8) / ZM) / 2
        K.relief('shade', MX + nx * half, MY + ny * half, float(nx), float(ny), -0.25, 0.03, [(-0.22, z), (0.22, z), (0.22, z + 1.6), (-0.22, z + 1.6)])
K.relief('door', MX - B0 / 2 + 0.05, MY, -1.0, 0.0, -0.25, 0.03, [(-0.6, -0.05), (0.6, -0.05), (0.6, 2.0), (-0.6, 2.0)])
TOP = [(MX - B1 / 2, MY - B1 / 2), (MX + B1 / 2, MY - B1 / 2), (MX + B1 / 2, MY + B1 / 2), (MX - B1 / 2, MY + B1 / 2)]
K.band('stone', offset_outline(TOP, -0.5), ZM - 0.05, ZM + 1.0, 0.5)                           # the parapet
K.band('dark', TOP, ZM - 0.4, ZM - 0.05, 0.18)
eggs = []
for px, py in TOP + [(MX, MY)]:
    centre = (px, py) == (MX, MY)
    w, h = (1.3, 3.0) if centre else (1.0, 1.8)
    K.box('stone', px - w / 2, py - w / 2, px + w / 2, py + w / 2, ZM, ZM + h)
    bmesh.ops.create_cone(K.bm('stone'), cap_ends=True, segments=4, radius1=w * 0.72 * S, radius2=0.12 * S, depth=1.0 * S,
                          matrix=Matrix.Translation(PL.p(px, py, ZM + h + 0.5)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    eggs.append((PL.p(px, py, ZM + h + 1.3).to_tuple(), 0.33 * S, 1.3))
blob_cloud('ostrichEggs', M['chEgg'], eggs, subdivisions=3)

# ------------------------------------------------------------------ dry-stone walls of the old town's lanes, date palms, people
for (x0, y0), (x1, y1) in (((-22.0, -6.0), (-14.0, -10.0)), ((-20.0, 8.0), (-15.0, 16.0)), ((10.0, -13.0), (16.5, -10.0))):
    n = int(math.hypot(x1 - x0, y1 - y0) / 1.8)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        K.turned_box('stone', x, y, 2.0, 0.6, -0.3, rng.uniform(0.8, 1.6), math.atan2(y1 - y0, x1 - x0))
for k, (x, y, h) in enumerate(((-17.0, 2.0, 8.5), (-15.5, -2.5, 7.0), (-19.0, -1.0, 9.0), (14.5, 4.0, 8.0), (16.5, 1.0, 7.0))):
    if PL.r(x, y) < PL.reach - 3.0:
        K.palm(x, y, h, z=g(x, y) - 0.1, name=f'palm{k}')
K.people([(rng.uniform(-9.0, 3.0), rng.uniform(-7.5, -2.0)) for _ in range(4)] + [(rng.uniform(-6.0, 0.0), rng.uniform(-15.0, -11.0)) for _ in range(3)]
         + [(rng.uniform(6.0, 11.0), rng.uniform(-9.0, -6.5)) for _ in range(2)], PL.people_scale(), seed=777)

K.build({'stone': M['chStone'], 'dark': M['chDark'], 'plaster': M['chPlaster'], 'wood': M['chWood'], 'door': M['door'], 'shade': M['shadow'],
         'palm': M['chPalm']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('chinguetti')
