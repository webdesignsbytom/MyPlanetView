# Djémila (Cuicul), Algeria, in the high-quality look (hq.py, parts.py), laid out in metres: the Roman town on
# its ridge in the mountains. The Arch of Caracalla of AD 216, its single great arch between its piers, the
# pairs of Corinthian columns on their tall pedestals before each face, the entablature stepping out over
# them and the attic on top; behind it, across the paved Severan forum, the Septimian temple of AD 229 on
# its high podium, the broad flight of steps up to it, its portico of six columns standing with their
# entablature, the cella's broken walls behind; the paving of the street through the arch, the low
# walls of the houses round about, the green hillside, olive trees and people. The arch and the temple
# are drawn nearer each other than they are.
# Run: blender -b --factory-startup -P djemila.py -- djemila-1024.png 1024 djemila.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(216)
PL = Plan(0.062, origin=(-1.0, 1.0))
S = PL.S
M['djGrass'] = material('djGrass', '#93ad5a', 0.9, vary='#7f9e4e', vary_scale=5, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['djGrass']   # hq.py paints the rim as the ground meeting it
M['djStone'] = cavity(ashlar('djStone', '#d6c4a4', '#c0ab89', '#cbb897', 1.1, 0.55, S, rough=0.85), 0.02, 0.45)
M['djTrim'] = cavity(material('djTrim', '#e3d4b6', 0.75, vary='#d6c6a6', vary_scale=14, bump=0.15, bump_scale=200), 0.015, 0.45)
M['djShaft'] = cavity(material('djShaft', '#dccbab', 0.7, vary='#cfbe9d', vary_scale=10, bump=0.12, bump_scale=160), 0.02, 0.5)
M['djPave'] = ashlar('djPave', '#c9bfa9', '#9c927d', '#bdb39c', 1.6, 1.1, S, rough=0.8)
M['djRuin'] = cavity(masonry('djRuin', '#c8b595', '#978670', scale=26.0, rough=0.9, vary='#b9a688'), 0.02, 0.45)
M['djRubble'] = cavity(masonry('djRubble', '#c2ad8a', '#958267', scale=30.0, rough=0.92, vary='#b39f7e'), 0.02, 0.45)
M['djOlive'] = material('djOlive', '#7f9a62', 0.85, vary='#6f8a55', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def fluted(x, y, z0, z1, r, flutes=20):
    pts = []
    for k in range(flutes * 2):
        a = 2 * math.pi * k / (flutes * 2)
        rr = r if k % 2 == 0 else r * 0.9
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    K.solid('shaft', pts, z0, z1)


def corinthian(x, y, z, r, name, h=1.0):
    lathe(name, M['djTrim'], [(r * S, 0.0), (r * 1.05 * S, 0.35 * h * S), (r * 1.3 * S, 0.75 * h * S), (r * 1.45 * S, 0.95 * h * S), (0.0, 0.95 * h * S)],
          PL.p(x, y, z), segs=20, smooth=True)
    for row, (rr, zz, size) in enumerate(((r * 1.08, 0.2 * h, 0.22), (r * 1.25, 0.52 * h, 0.22))):
        for k in range(8):
            a = 2 * math.pi * (k + 0.5 * row) / 8
            K.blob('trim', x + rr * math.cos(a), y + rr * math.sin(a), z + zz, size, 1.6)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        K.blob('trim', x + r * 1.42 * math.cos(a), y + r * 1.42 * math.sin(a), z + 0.82 * h, 0.18, 1.0)
    ab = r * 1.6
    K.box('trim', x - ab, y - ab, x + ab, y + ab, z + 0.95 * h, z + 1.2 * h)


def column(x, y, z0, z1, r, name):
    """A column on its Attic base up to z1, its capital over it."""
    lathe(name + 'Base', M['djTrim'], [(r * 1.4 * S, 0.0), (r * 1.4 * S, 0.14 * S), (r * 1.15 * S, 0.22 * S), (r * 1.25 * S, 0.34 * S), (r * 1.05 * S, 0.45 * S),
                                        (0.0, 0.45 * S)], PL.p(x, y, z0), segs=20, smooth=True)
    fluted(x, y, z0 + 0.44, z1 - 1.0, r)
    corinthian(x, y, z1 - 1.02, r, name)


# ------------------------------------------------------------------ the street through the arch, the forum, the houses' walls
slab('street', M['djPave'], [PL.xy(x, y) for x, y in ((-15.0, -30.0), (-8.0, -30.0), (-8.0, -4.0), (-15.0, -4.0))], G - 0.002, G + 0.0012, margin=0.006)
slab('forum', M['djPave'], [PL.xy(x, y) for x, y in ((-15.0, -3.9), (16.0, -3.9), (16.0, 3.0), (-15.0, 3.0))], G - 0.002, G + 0.0012, margin=0.006)
for k in range(30):
    x, y = rng.uniform(-22.0, 20.0), rng.uniform(-20.0, 20.0)
    if PL.r(x, y) > PL.reach - 1.6 or (-14.0 < x < 17.0 and -6.0 < y < 5.0) or (-18.0 < x < -5.0 and y < 0.0) or (-2.0 < x < 15.0 and y > -12.0):
        continue
    ang = rng.choice((0.0, math.pi / 2))
    K.turned_box('ruin', x, y, rng.uniform(2.0, 4.5), 0.8, -0.2, rng.uniform(0.4, 1.6), ang)

# ------------------------------------------------------------------ the Arch of Caracalla
AX, AY = -11.5, -10.5
PW, OW, AD = 3.3, 2.1, 1.6                        # a pier's width, the opening's half-width, half the arch's depth
ZSP, ZE, ZA = 5.9, 10.6, 12.8                     # the springing, the entablature's top, the attic's top
for sx in (-1, 1):
    K.box('stone', AX + sx * OW, AY - AD, AX + sx * (OW + PW), AY + AD, -0.2, ZE - 1.4)
arc = [(AX + OW * math.cos(math.pi * j / 14), ZSP + OW * math.sin(math.pi * j / 14)) for j in range(15)]
K.prism_y('stone', AY - AD, AY + AD, arc + [(AX - OW, ZE - 1.4), (AX + OW, ZE - 1.4)])
for ny in (-1, 1):                                                              # the arch's moulded ring and the imposts on each face
    K.relief('trim', AX, AY + ny * AD, 0.0, float(ny), -0.05, 0.16, [(u, ZSP + v) for u, v in Kit.arch_band(2 * OW + 0.9, OW + 0.45, 2 * OW, OW, 'round')])
    for sx in (-1, 1):
        K.relief('trim', AX + sx * (OW + 0.4), AY + ny * AD, 0.0, float(ny), -0.05, 0.2, [(-0.55, ZSP - 0.35), (0.55, ZSP - 0.35), (0.55, ZSP), (-0.55, ZSP)])
OUT = [(AX - OW - PW, AY - AD), (AX + OW + PW, AY - AD), (AX + OW + PW, AY + AD), (AX - OW - PW, AY + AD)]
K.plinth('trim', OUT, h=0.5, out=0.15)
K.box('trim', AX - OW - PW, AY - AD, AX + OW + PW, AY + AD, ZE - 1.4, ZE - 0.75)         # the architrave and frieze
K.cornice('trim', OUT, ZE, out=0.5, h=0.75)
K.box('stone', AX - OW - PW + 0.3, AY - AD + 0.2, AX + OW + PW - 0.3, AY + AD - 0.2, ZE, ZA - 0.45)    # the attic
K.cornice('trim', offset_outline(OUT, -0.3), ZA, out=0.35, h=0.5)
K.relief('trim', AX, AY - AD + 0.2, 0.0, -1.0, -0.05, 0.12, [(-2.6, ZE + 0.35), (2.6, ZE + 0.35), (2.6, ZA - 0.75), (-2.6, ZA - 0.75)])   # the inscription's panel
for ny in (-1, 1):                                                              # the paired columns before each face, their pedestals and ressauts
    for sx in (-1, 1):
        for u in (OW + 0.9, OW + PW - 0.75):
            x, y = AX + sx * u, AY + ny * (AD + 1.0)
            K.box('stone', x - 0.75, y - 0.75, x + 0.75, y + 0.75, -0.2, 2.2)
            K.box('trim', x - 0.85, y - 0.85, x + 0.85, y + 0.85, 2.2, 2.45)
            K.box('trim', x - 0.85, y - 0.85, x + 0.85, y + 0.85, -0.2, 0.35)
            column(x, y, 2.45, ZE - 1.4, 0.46, f'archCol{ny}{sx}{u:.0f}')
        xa, xb = sorted((AX + sx * (OW + 0.15), AX + sx * (OW + PW + 0.1)))
        ya, yb = sorted((AY + ny * AD, AY + ny * (AD + 1.85)))
        K.box('trim', xa, ya, xb, yb, ZE - 1.4, ZE - 0.75)                       # the ressaut over each pair
        K.cornice('trim', [(xa, ya), (xb, ya), (xb, yb), (xa, yb)], ZE + 0.03, out=0.45, h=0.78)
        K.box('stone', xa + 0.15, ya + (0.15 if ny > 0 else 0.0), xb - 0.15, yb - (0.15 if ny < 0 else 0.0), ZE, ZE + 1.3)

# ------------------------------------------------------------------ the Septimian temple on its podium
TX0, TX1, TY0, TY1, ZP = 1.5, 13.5, 3.0, 17.0, 4.2
POD = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.solid('stone', POD, -0.2, ZP)
K.plinth('trim', POD, h=0.6, out=0.25)
K.cornice('trim', POD, ZP + 0.1, out=0.4, h=0.55)
NS = 14
for k in range(NS):                                                             # the broad flight of steps
    y = TY0 - 6.0 + 6.0 * k / NS
    K.box('trim' if k % 2 else 'stone', TX0 + 0.6, y, TX1 - 0.6, TY0 + 0.2, -0.2, ZP * (k + 1) / NS)
ZC = ZP + 9.6
for k in range(6):                                                              # the portico's six columns and the two behind the corners
    x = TX0 + 1.1 + (TX1 - TX0 - 2.2) * k / 5
    column(x, TY0 + 1.0, ZP + 0.1, ZC, 0.52, f'tCol{k}')
for x in (TX0 + 1.1, TX1 - 1.1):
    column(x, TY0 + 3.6, ZP + 0.1, ZC, 0.52, f'tColB{x:.0f}')
EO = [(TX0 + 0.3, TY0 + 0.2), (TX1 - 0.3, TY0 + 0.2), (TX1 - 0.3, TY0 + 4.6), (TX0 + 0.3, TY0 + 4.6)]
K.box('trim', TX0 + 0.3, TY0 + 0.2, TX1 - 0.3, TY0 + 4.6, ZC + 0.18, ZC + 0.95)        # the architrave
K.box('stone', TX0 + 0.35, TY0 + 0.25, TX1 - 0.35, TY0 + 4.55, ZC + 0.95, ZC + 1.6)    # the frieze
K.cornice('trim', EO, ZC + 2.15, out=0.45, h=0.55)
for x0, x1, h in ((TX0 + 0.4, TX0 + 1.4, 6.5), (TX1 - 1.4, TX1 - 0.4, 7.8)):           # the cella: its side walls, broken
    K.box('rubble', x0, TY0 + 5.2, x1, TY1 - 0.4, ZP, ZP + h)
K.box('rubble', TX0 + 0.4, TY1 - 1.4, TX1 - 0.4, TY1 - 0.4, ZP, ZP + 5.6)
for sx in (-1, 1):                                                              # its front wall either side of the door
    xa, xb = sorted((TX0 + 0.4 if sx < 0 else TX1 - 0.4, (TX0 + TX1) / 2 + sx * 1.6))
    K.box('rubble', xa, TY0 + 5.2, xb, TY0 + 6.2, ZP, ZP + 7.2)
K.box('trim', (TX0 + TX1) / 2 - 2.1, TY0 + 5.05, (TX0 + TX1) / 2 + 2.1, TY0 + 6.35, ZP + 6.2, ZP + 7.0)   # the lintel over the door
K.box('stone', TX0 + 1.4, TY0 + 6.2, TX1 - 1.4, TY1 - 1.4, ZP, ZP + 0.25)

# ------------------------------------------------------------------ olive trees and people
LEAVES = []
for k, (x, y) in enumerate(((-17.0, 6.0), (-14.0, 12.0), (17.5, -6.0), (-19.0, -4.0), (8.0, -16.5), (17.0, 4.0))):
    if PL.r(x, y) + 2.6 < PL.reach - 0.6:
        tube(f'olive{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.35, y, 1.6), PL.p(x - 0.3, y + 0.3, 2.8)], 0.36 * S)
        for j in range(12):
            a = rng.uniform(0.0, 6.283)
            dd = rng.uniform(0.0, 1.9)
            LEAVES.append((PL.p(x + dd * math.cos(a), y + dd * math.sin(a), 3.4 + rng.uniform(-0.5, 0.6)).to_tuple(), rng.uniform(0.9, 1.25) * S, 0.75))
blob_cloud('olives', M['djOlive'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-13.5, -9.5), rng.uniform(-20.0, -14.0)) for _ in range(4)] + [(rng.uniform(-6.0, 12.0), rng.uniform(-3.0, 1.0)) for _ in range(5)]
         + [(rng.uniform(4.0, 11.0), TY0 + 2.2, ZP + 0.1) for _ in range(2)], PL.people_scale(), seed=216)

K.build({'stone': M['djStone'], 'trim': M['djTrim'], 'shaft': M['djShaft'], 'ruin': M['djRuin'], 'rubble': M['djRubble']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('djemila')
