# Qal'at al-Bahrain in the high-quality look (hq.py, parts.py), laid out in metres: the Portuguese fort of
# the 1560s on top of the tell, the mound of earlier cities, by the Gulf. Its curtain walls of sand-coloured
# stone stand on a sloping talus with a rounded cordon, round bastions at three angles with their parapets
# and embrasures, an older square tower at the fourth; the gate on its bridge over the dry moat, the
# counterscarp's low wall round it, the ruined rooms inside. On the tell's top the dig's trenches with the
# walls of the older towns laid bare; date palms at its foot, the beach, and a dhow on the Gulf behind.
# Run: blender -b --factory-startup -P qalat-al-bahrain.py -- qalat-al-bahrain-1024.png 1024 qalat-al-bahrain.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline, wood_material

setup(top='sand')
rng = random.Random(1561)
PL = Plan(0.04, origin=(0.0, 0.5))
S = PL.S
M['qbStone'] = cavity(ashlar('qbStone', '#cdb48c', '#dccaa7', '#bfa57d', 1.3, 0.55, S, rough=0.88), 0.03, 0.45)
M['qbStone2'] = cavity(material('qbStone2', '#c2a87f', 0.9, vary='#b29872', vary_scale=18, bump=0.35, bump_scale=200), 0.03, 0.45)
M['qbTrim'] = cavity(material('qbTrim', '#dac5a0', 0.85, vary='#cdb791', vary_scale=18, bump=0.2, bump_scale=200), 0.03, 0.45)
M['qbTell'] = material('qbTell', '#cfb385', 0.95, vary='#c1a477', vary_scale=10, bump=0.35, bump_scale=200)
M['qbTrench'] = material('qbTrench', '#b9996c', 0.95, vary='#ab8b60', vary_scale=14, bump=0.3, bump_scale=200)
M['qbOld'] = cavity(material('qbOld', '#ad9672', 0.92, vary='#9c8664', vary_scale=30, bump=0.6, bump_scale=140), 0.03, 0.45)
M['qbMoat'] = material('qbMoat', '#c4a677', 0.95, vary='#b69869', vary_scale=14, bump=0.3, bump_scale=200)
M['qbBeach'] = material('qbBeach', '#eadbb5', 0.92, vary='#ddcba2', vary_scale=8, bump=0.2, bump_scale=300)
M['qbSea'] = material('qbSea', '#3f9cb0', 0.08, vary='#52b0c0', vary_scale=4, bump=0.04, bump_scale=40, coat=0.8)
M['qbWood'] = wood_material('qbWood', '#7a5636', '#553a22')
M['qbSail'] = material('qbSail', '#efe6d2', 0.8)
M['qbPalm'] = material('qbPalm', '#5f8a3b', 0.8, vary='#4f7a32', vary_scale=14, bump=0.3, bump_scale=90)
M['qbPath'] = material('qbPath', '#dcc59b', 0.95, vary='#cfb68c', vary_scale=40, bump=0.2, bump_scale=400)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
TOP = 4.5                                        # the tell's top


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the sea, the beach and the tell
slab('sea', M['qbSea'], [PL.xy(x, y) for x, y in ((-60.0, 29.5), (60.0, 25.5), (60.0, 60.0), (-60.0, 60.0))], G - 0.003, G + 0.0004, margin=0.006)
slab('beach', M['qbBeach'], [PL.xy(x, y) for x, y in ((-60.0, 25.5), (60.0, 21.5), (60.0, 25.8), (-60.0, 29.8))], G - 0.003, G + 0.0006, margin=0.006)
TX, TY = 0.0, -1.0
lathe('tell', M['qbTell'], [(34.0 * S, -0.3 * S), (32.8 * S, 1.2 * S), (29.2 * S, 3.7 * S), (27.8 * S, TOP * S), (0.0, TOP * S)], PL.p(TX, TY, 0.0), segs=96,
      sx=1.0, sy=0.8)
for k in range(40):                                                                               # stones and lumps on its slopes
    a = rng.uniform(0, 2 * math.pi)
    rr = rng.uniform(29.0, 33.5)
    x, y = TX + rr * math.cos(a), TY + rr * 0.8 * math.sin(a)
    if PL.r(x, y) < PL.reach - 2.0 and not (-3.0 < x < 4.0 and y < -20.0):
        K.blob('old', x, y, TOP * (33.5 - rr) / 5.0 - 0.3, rng.uniform(0.4, 0.8), 0.6)

# ------------------------------------------------------------------ the fort: talus, cordon, curtain walls and parapets
class Raised(Plan):
    """The plan on the tell's top: heights from there."""

    def p(self, x, y, z=0.0):
        return Vector(((x - self.ox) * self.S, (y - self.oy) * self.S, G + (z + TOP) * self.S))


KT = Kit(Raised(S, origin=(PL.ox, PL.oy)))
FX0, FY0, FX1, FY1 = -12.0, -11.0, 12.0, 10.0
WT, WH = 2.6, 7.2


def curtain(x0, y0, x1, y1, nx, ny):
    """A curtain wall along a line, its outer face (normal nx, ny) on the line: a talus to the cordon, the
    wall, and its rounded parapet."""
    length = math.hypot(x1 - x0, y1 - y0)
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    KT.side_prism('stone', x, y, nx, ny, length, [(-WT, -0.2), (1.2, -0.2), (0.15, 3.0), (0.0, 3.0), (0.0, WH), (-WT, WH)])
    KT.side_prism('trim', x, y, nx, ny, length, [(0.0, 2.85), (0.38, 3.0), (0.38, 3.35), (0.0, 3.5)])
    KT.side_prism('trim', x, y, nx, ny, length, [(0.05, WH - 0.05), (0.05, WH + 1.0), (-0.35, WH + 1.3), (-1.0, WH + 1.3), (-1.3, WH + 1.0), (-1.3, WH - 0.05)])
    for j in range(int(length / 4.0)):                                                            # loopholes along it
        u = -length / 2 + length * (j + 0.5) / int(length / 4.0)
        KT.opening('dark', x - ny * u, y + nx * u, 4.6, 0.3, 0.9, nx, ny, 'rect', 0.3)


def bastion(name, x, y, r):
    lathe(name, M['qbStone'], [((r + 1.1) * S, -0.2 * S), ((r + 0.15) * S, 3.0 * S), (r * S, 3.0 * S), (r * S, WH * S), (0.0, WH * S)], PL.p(x, y, TOP), segs=48)
    annulus(name + 'Cordon', M['qbTrim'], (r + 0.38) * S, (r - 0.05) * S, PL.p(0, 0, TOP + 2.9).z, PL.p(0, 0, TOP + 3.45).z, segs=48, center=PL.xy(x, y))
    annulus(name + 'Parapet', M['qbTrim'], (r + 0.05) * S, (r - 1.3) * S, PL.p(0, 0, TOP + WH - 0.02).z, PL.p(0, 0, TOP + WH + 1.25).z, segs=48, center=PL.xy(x, y))
    for k in range(12):                                                                           # the embrasures, and gunports lower down
        a = (k + 0.5) * math.pi / 6
        c, s_ = math.cos(a), math.sin(a)
        KT.opening('dark', x + (r + 0.05) * c, y + (r + 0.05) * s_, WH + 0.35, 0.9, 1.0, c, s_, 'rect', 0.35)
        if k % 3 == 1:
            KT.opening('dark', x + r * c, y + r * s_, 4.8, 0.35, 0.9, c, s_, 'rect', 0.3)


for (x0, y0, x1, y1, nx, ny) in ((FX0, FY0, FX1, FY0, 0.0, -1.0), (FX1, FY0, FX1, FY1, 1.0, 0.0), (FX1, FY1, FX0, FY1, 0.0, 1.0), (FX0, FY1, FX0, FY0, -1.0, 0.0)):
    curtain(x0, y0, x1, y1, nx, ny)
KT.box('court', FX0, FY0, FX1, FY1, -0.1, 0.08)
bastion('bastionSW', FX0, FY0, 5.0)
bastion('bastionNW', FX0, FY1, 4.8)
bastion('bastionSE', FX1, FY0, 5.0)
QX, QY = FX1, FY1                                                                                 # the older square tower at the north-east angle
KT.box('stone2', QX - 4.2, QY - 4.2, QX + 4.2, QY + 4.2, -0.2, WH + 2.2)
KT.band('trim', rect(QX - 4.2, QY - 4.2, QX + 4.2, QY + 4.2), 2.9, 3.4, 0.3)
KT.band('trim', rect(QX - 4.2, QY - 4.2, QX + 4.2, QY + 4.2), WH + 1.9, WH + 2.25, 0.2)
KT.merlons(rect(QX - 3.9, QY - 3.9, QX + 3.9, QY + 3.9), WH + 2.2, w=1.0, h=1.0, step=1.8, depth=0.7, role='trim')
for nx, ny in ((0.0, -1.0), (1.0, 0.0)):
    KT.opening('dark', QX + nx * 4.2, QY + ny * 4.2, 5.5, 0.4, 1.1, nx, ny, 'rect', 0.3)
GX = -1.0                                                                                          # the gate: its arch in a framed surround
KT.relief('trim', GX, FY0, 0.0, -1.0, -0.2, 0.3, [(-2.8, 3.4), (2.8, 3.4), (2.8, 7.4), (-2.8, 7.4)])
KT.relief('trim', GX, FY0, 0.0, -1.0, -0.2, 0.45, [(u, 3.4 + v) for u, v in Kit.arch_band(3.6, 3.6, 2.6, 3.0, 'round')])
KT.opening('door', GX, FY0, 3.4, 2.6, 3.0, 0.0, -1.0, 'round', 0.3)
KT.relief('trim', GX, FY0, 0.0, -1.0, -0.2, 0.32, [(-1.3, 6.9), (1.3, 6.9), (1.3, 7.3), (-1.3, 7.3)])

# ------------------------------------------------------------------ the dry moat round the bastions, its counterscarp, the bridge
MOAT = [(-15.0, -20.0), (13.0, -20.0), (20.0, -13.0), (21.0, 12.0), (14.0, 19.0), (-14.0, 19.0), (-21.0, 12.0), (-21.0, -14.0)]
KT.solid('moat', MOAT, -0.1, 0.03)
KT.band('stone2', MOAT, -0.2, 1.0, 0.8)
KT.band('trim', MOAT, 0.95, 1.15, 0.9)
YB = -20.9                                                                                         # the bridge, from the counterscarp to the gate
bm = KT.bm('stone2')
add_prism(bm, [bm.verts.new(KT.pl.p(x, y, z)) for x, y, z in ((GX - 1.6, YB, 1.0), (GX + 1.6, YB, 1.0), (GX + 1.6, FY0 - 0.2, 3.4), (GX - 1.6, FY0 - 0.2, 3.4))],
          [bm.verts.new(KT.pl.p(x, y, z)) for x, y, z in ((GX - 1.6, YB, 0.2), (GX + 1.6, YB, 0.2), (GX + 1.6, FY0 - 0.2, 2.6), (GX - 1.6, FY0 - 0.2, 2.6))])
for side in (-1, 1):                                                                              # its low parapets
    bm = KT.bm('trim')
    add_prism(bm, [bm.verts.new(KT.pl.p(GX + side * 1.5 + dx, y, z + 0.7)) for dx, y, z in ((-0.15, YB, 1.0), (0.15, YB, 1.0), (0.15, FY0 - 0.2, 3.4), (-0.15, FY0 - 0.2, 3.4))],
              [bm.verts.new(KT.pl.p(GX + side * 1.5 + dx, y, z - 0.05)) for dx, y, z in ((-0.15, YB, 1.0), (0.15, YB, 1.0), (0.15, FY0 - 0.2, 3.4), (-0.15, FY0 - 0.2, 3.4))])
    for t in (0.0, 0.5, 1.0):                                                                     # and the piers under it
        y = YB + (FY0 - 0.2 - YB) * t
        KT.box('stone2', GX + side * 1.6 - 0.5, y - 0.5, GX + side * 1.6 + 0.5, y + 0.5, -0.1, 1.0 + 2.4 * t - 0.3)

# ------------------------------------------------------------------ inside: the ruined rooms of the courtyard
for (x0, y0, x1, y1) in ((-8.0, 1.5, -2.0, 6.5), (1.0, 2.0, 7.0, 6.5), (-8.0, -7.5, -4.0, -3.0), (3.0, -7.5, 8.0, -3.5)):
    for (ax, ay, bx, by) in ((x0, y0, x1, y0 + 0.7), (x0, y1 - 0.7, x1, y1), (x0, y0 + 0.7, x0 + 0.7, y1 - 0.7), (x1 - 0.7, y0 + 0.7, x1, y1 - 0.7)):
        KT.box('old', ax, ay, bx, by, -0.1, rng.uniform(1.0, 2.4))
annulus('well', M['qbTrim'], 1.3 * S, 0.8 * S, PL.p(0, 0, TOP).z, PL.p(0, 0, TOP + 0.9).z, segs=24, center=PL.xy(-1.0, -1.5))
lathe('wellWater', M['shadow'], [(0.82 * S, 0.0), (0.0, 0.0)], PL.p(-1.0, -1.5, TOP + 0.5), segs=24)

# ------------------------------------------------------------------ the dig on the tell's top: trenches and the old towns' walls laid bare
for (x0, y0, x1, y1) in ((-26.0, -6.0, -22.5, 3.0), (22.5, -7.0, 26.0, 2.0)):
    KT.box('trench', x0, y0, x1, y1, -0.1, 0.04)
    for k in range(int((x1 - x0) / 2.4) + 1):
        KT.box('old', x0 + k * 2.4 + 0.2, y0 + 0.2, x0 + k * 2.4 + 0.75, y1 - 0.2, 0.0, rng.uniform(0.5, 1.2))
    for k in range(int((y1 - y0) / 3.2)):
        KT.box('old', x0 + 0.2, y0 + (k + 0.5) * 3.2, x1 - 0.2, y0 + (k + 0.5) * 3.2 + 0.55, 0.0, rng.uniform(0.4, 1.0) + 0.017)

# ------------------------------------------------------------------ the path up, palms at the foot, people, a dhow on the Gulf
slab('pathFoot', M['qbPath'], [PL.xy(x, y) for x, y in ((GX - 2.0, -46.0), (GX + 2.0, -46.0), (GX + 2.0, -28.5), (GX - 2.0, -28.5))], G - 0.003, G + 0.0004, margin=0.006)
bm = K.bm('path')
add_prism(bm, [bm.verts.new(PL.p(x, y, z)) for x, y, z in ((GX - 2.0, -29.0, 0.03), (GX + 2.0, -29.0, 0.03), (GX + 2.0, -22.6, TOP + 0.05), (GX - 2.0, -22.6, TOP + 0.05))],
          [bm.verts.new(PL.p(x, y, z)) for x, y, z in ((GX - 2.0, -29.0, -0.3), (GX + 2.0, -29.0, -0.3), (GX + 2.0, -22.6, TOP - 1.0), (GX - 2.0, -22.6, TOP - 1.0))])
KT.box('path', GX - 2.0, -22.8, GX + 2.0, YB - 0.4, -0.2, 0.05)
for k, (x, y, h) in enumerate(((-29.0, 18.0, 9.0), (-33.0, 4.0, 10.0), (30.0, 15.0, 9.0), (23.0, 23.0, 8.5))):
    if PL.r(x, y) < PL.reach - 4.0:
        K.palm(x, y, h, name=f'palm{k}')


def dhow(cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)

    def Q(u, v, z):
        return PL.p(cx + u * ca - v * sa, cy + u * sa + v * ca, z)
    L, B = 6.0, 1.8
    bm = bmesh.new()
    rows = []
    for i in range(13):
        t = -1.0 + 2.0 * i / 12
        w = B * max(0.06, (1.0 - t * t)) ** 0.55
        top = 1.2 + 0.8 * max(t, 0.0) ** 2 + 0.4 * max(-t, 0.0) ** 2
        u = L * t
        rows.append([bm.verts.new(Q(u, -w, top)), bm.verts.new(Q(u, -w * 0.85, 0.2)), bm.verts.new(Q(u, 0.0, -0.5)),
                     bm.verts.new(Q(u, w * 0.85, 0.2)), bm.verts.new(Q(u, w, top))])
    for A, C in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((A[k], A[k + 1], C[k + 1], C[k]))
    for row in (rows[0], rows[-1]):
        bm.faces.new(row if row is rows[-1] else list(reversed(row)))
    finish('dhowHull', bm, M['qbWood'], smooth_sides=False)
    tube('dhowMast', M['qbWood'], [Q(0.6, 0, 1.0), Q(1.1, 0, 8.5)], 0.14 * S)
    tube('dhowYard', M['qbWood'], [Q(-5.5, 0.3, 2.5), Q(6.4, 0.3, 10.0)], 0.09 * S)
    bm = bmesh.new()
    rows = []
    for j in range(7):
        s_ = j / 6
        a = Vector((-5.5 + 11.9 * s_, 0.3, 2.5 + 7.5 * s_))
        b = Vector((-4.6 + 4.0 * s_, 0.3, 1.8))
        row = []
        for i in range(6):
            q = i / 5
            pnt = a.lerp(b, q)
            belly = 0.6 * math.sin(math.pi * q) * math.sin(math.pi * min(1.0, s_ * 1.1 + 0.05))
            row.append(bm.verts.new(Q(pnt.x, pnt.y + belly, pnt.z)))
        rows.append(row)
    for A, C in zip(rows, rows[1:]):
        for i in range(5):
            bm.faces.new((A[i], A[i + 1], C[i + 1], C[i]))
    finish('dhowSail', bm, M['qbSail'], smooth_all=True)


dhow(11.0, 31.0, math.radians(-15.0))
K.people([(GX + rng.uniform(-1.2, 1.2), rng.uniform(-34.0, -30.0)) for _ in range(3)] + [(rng.uniform(-27.0, -26.5), rng.uniform(-6.0, 2.0), TOP) for _ in range(2)]
         + [(rng.uniform(-6.0, 4.0), rng.uniform(-1.0, 1.0), TOP + 0.08) for _ in range(3)] + [(GX + 0.5, -23.0, TOP + 0.05)], PL.people_scale(), seed=1561)

KT.build({'stone': M['qbStone'], 'stone2': M['qbStone2'], 'trim': M['qbTrim'], 'old': M['qbOld'], 'trench': M['qbTrench'], 'moat': M['qbMoat'],
          'court': M['qbMoat'], 'door': M['qbWood'], 'dark': M['shadow'], 'path': M['qbPath']}, name='tell')
K.build({'stone': M['qbStone'], 'stone2': M['qbStone2'], 'trim': M['qbTrim'], 'old': M['qbOld'], 'trench': M['qbTrench'], 'moat': M['qbMoat'],
         'court': M['qbMoat'], 'door': M['qbWood'], 'dark': M['shadow'], 'path': M['qbPath'], 'palm': M['qbPalm']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('qalat-al-bahrain')
