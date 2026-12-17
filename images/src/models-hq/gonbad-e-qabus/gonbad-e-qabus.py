# Gonbad-e Qabus in the high-quality look (hq.py, parts.py), laid out in metres: the tomb tower of 1006 for
# Qabus ibn Wushmgir, the tallest tower of plain brick ever built, on its mound in the park of the town of
# Gonbad. Its shaft of golden brick in ten sharp flanges running up its whole height, tapering a little;
# the two bands of Kufic writing round it, at its foot and under the top; the cornice of stalactite courses
# stepping out under the cone; the conical roof of brick with its little east window; the tall pointed
# doorway between two flanges, its stalactite hood; the grassed mound, the stair up its face, the paved
# ring at the tower's foot; the park's paths, lawns, trees and people.
# Run: blender -b --factory-startup -P gonbad-e-qabus.py -- gonbad-e-qabus-1024.png 1024 gonbad-e-qabus.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(1006)
PL = Plan(0.0315, origin=(0.0, -2.0))
S = PL.S
M['gqBrick'] = cavity(banded(material('gqBrick', '#c99a62', 0.85, vary='#ba8b55', vary_scale=30, bump=0.25, bump_scale=300), 'Z', 1.0 / (0.1 * S), 0.22), 0.03, 0.45)
M['gqCone'] = cavity(banded(material('gqCone', '#b88a58', 0.88, vary='#a97d4e', vary_scale=30, bump=0.25, bump_scale=300), 'Z', 1.0 / (0.1 * S), 0.25), 0.03, 0.5)
M['gqTrim'] = cavity(material('gqTrim', '#d7ad78', 0.82, vary='#ca9f6b', vary_scale=30, bump=0.15, bump_scale=400), 0.03, 0.45)
M['gqRecess'] = material('gqRecess', '#7a5634', 0.9)
M['gqMound'] = material('gqMound', '#79a845', 0.85, vary='#86b552', vary_scale=9, bump=0.3, bump_scale=200)
M['gqPave'] = masonry('gqPave', '#d6c8ab', '#b5a78b', scale=1.0 / (1.0 * S), vary='#ccbda0')
M['gqPath'] = material('gqPath', '#d9c9a6', 0.9, vary='#cdbb96', vary_scale=40, bump=0.2, bump_scale=400)
M['gqTree'] = material('gqTree', '#4f8f3a', 0.8, vary='#417f31', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

MZ = 10.0                                          # the mound's top
R0, R1, SH, TAPER = 7.4, 9.0, 37.0, 0.93           # the core's radius, the flanges' tips, the shaft's height, its taper to the top
NF = 10
DOOR_A = -math.pi / 2                              # the doorway faces the stair (-y), between two flanges


def star(scale, extra=0.0):
    """The shaft's outline: ten triangular flanges on the round core, the core's arcs between them."""
    pts = []
    for k in range(NF):
        a = DOOR_A + math.pi / NF + 2 * math.pi * k / NF
        half = math.radians(7.0)
        for j in range(4):                                                                         # the core's arc up to this flange
            t = a - 2 * math.pi / NF + half + (2 * math.pi / NF - 2 * half) * (j + 1) / 5
            pts.append(((R0 + extra) * scale * math.cos(t), (R0 + extra) * scale * math.sin(t)))
        pts.append(((R0 + extra) * scale * math.cos(a - half), (R0 + extra) * scale * math.sin(a - half)))
        pts.append(((R1 + extra) * scale * math.cos(a), (R1 + extra) * scale * math.sin(a)))
        pts.append(((R0 + extra) * scale * math.cos(a + half), (R0 + extra) * scale * math.sin(a + half)))
    return pts


def shaft(role, z0, z1, extra=0.0):
    """The flanged shaft (or a band round it, with extra) from z0 to z1, tapering with the tower."""
    f0, f1 = 1.0 - (1.0 - TAPER) * (z0 - MZ) / SH, 1.0 - (1.0 - TAPER) * (z1 - MZ) / SH
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in star(f0, extra)], [bm.verts.new(PL.p(x, y, z1)) for x, y in star(f1, extra)])


def inscription(z0, z1):
    """A band of Kufic writing: a raised band round the shaft and the letters' tall and short strokes standing on it."""
    shaft('trim', z0, z1, 0.18)
    shaft('trim', z0 - 0.25, z0, 0.32)
    shaft('trim', z1, z1 + 0.25, 0.32)
    f = 1.0 - (1.0 - TAPER) * ((z0 + z1) / 2 - MZ) / SH
    for k in range(NF):
        a0 = DOOR_A + math.pi / NF + 2 * math.pi * k / NF
        for j in range(7):
            t = a0 + math.radians(9.0) + math.radians(18.0) * (j + 0.5) / 7
            r = (R0 + 0.2) * f
            hh = (z1 - z0) * (0.8 if j % 3 == 0 else 0.45)
            K.relief('trim', r * math.cos(t), r * math.sin(t), math.cos(t), math.sin(t), -0.05, 0.2, [(-0.16, z0 + 0.2), (0.16, z0 + 0.2), (0.16, z0 + 0.2 + hh),
                                                                                                        (-0.16, z0 + 0.2 + hh)])
        for j in range(3):                                                                         # strokes on the flanges' faces too
            for s in (-1, 1):
                t = a0 + 2 * math.pi / NF / 2 + s * math.radians(2.5)
                r = (R0 + 0.9) * f
                K.blob('trim', r * math.cos(t), r * math.sin(t), z0 + 0.5 + j * (z1 - z0 - 1.0) / 2, 0.22, 1.5)


# ------------------------------------------------------------------ the mound, its stair and the paved ring
MOUND = [(27.0, -0.3), (25.0, 1.6), (20.0, 5.6), (15.0, 8.6), (12.6, MZ)]


def mound_height(r):
    """The mound's surface at radius r, from its profile."""
    if r <= MOUND[-1][0]:
        return MZ
    for (ra, za), (rb, zb) in zip(MOUND, MOUND[1:]):
        if rb <= r <= ra:
            return za + (zb - za) * (ra - r) / (ra - rb)
    return 0.0


lathe('mound', M['gqMound'], [(r * S, z * S) for r, z in MOUND] + [(0.0, MZ * S)], PL.p(0, 0, 0), segs=96, smooth=True)
lathe('ring', M['gqPave'], [(12.4 * S, 0.0), (12.4 * S, 0.15 * S), (0.0, 0.15 * S)], PL.p(0, 0, MZ - 0.05), segs=96)
lathe('ringKerb', M['gqTrim'], [(12.7 * S, 0.0), (12.7 * S, 0.4 * S), (12.2 * S, 0.4 * S), (12.2 * S, 0.0)], PL.p(0, 0, MZ - 0.05), segs=96)
NS = 22
for k in range(NS):                                                                                # the stair up the mound's face, each step just proud of it
    y0, y1 = -28.0 + k * 16.0 / NS, -28.0 + (k + 1) * 16.0 / NS
    top = max(mound_height(-y1) + 0.35, 0.2)
    K.box('stair', -2.6, y0, 2.6, -12.0, -0.3, top)
    for side in (-1, 1):                                                                           # its parapets
        K.box('trim', side * 2.6, y0, side * 3.2, y1 + 0.02, -0.3, top + 0.55)

# ------------------------------------------------------------------ the tower
shaft('brick', MZ - 0.3, MZ + SH)
shaft('trim', MZ - 0.3, MZ + 1.0, 0.35)                                                            # its foot
inscription(MZ + 6.0, MZ + 8.2)
inscription(MZ + SH - 4.6, MZ + SH - 2.4)
for t in range(5):                                                                                 # the stalactite cornice, stepping out course by course
    zz = MZ + SH + t * 0.55
    shaft('trim' if t % 2 == 0 else 'brick', zz - 0.05, zz + 0.55, 0.15 + 0.22 * t)
    if t % 2 == 1:
        f = TAPER - 0.005 * t
        for k in range(40):
            a = 2 * math.pi * (k + 0.5) / 40
            r = (R1 + 0.15 + 0.22 * t) * f * 0.96
            K.opening('recess', r * math.cos(a), r * math.sin(a), zz + 0.05, 0.5, 0.4, math.cos(a), math.sin(a), 'pointed', 0.2)
CZ = MZ + SH + 2.7
CR = (R1 + 1.1) * TAPER
lathe('cone', M['gqCone'], [(CR * S, 0.0), (CR * 0.96 * S, 0.6 * S), (0.0, 17.5 * S)], PL.p(0, 0, CZ), segs=60)
WA = DOOR_A + math.pi / 18                                                                         # the cone's little east window
wr = CR * (1 - 4.2 / 17.5)
K.relief('trim', wr * math.cos(WA), wr * math.sin(WA), math.cos(WA), math.sin(WA), -0.6, 0.5, [(-0.75, CZ + 3.6), (0.75, CZ + 3.6), (0.75, CZ + 5.1), (0.0, CZ + 5.8),
                                                                                                (-0.75, CZ + 5.1)])
K.opening('dark', wr * math.cos(WA) + 0.5 * math.cos(WA), wr * math.sin(WA) + 0.5 * math.sin(WA), CZ + 3.8, 0.7, 1.4, math.cos(WA), math.sin(WA), 'pointed', 0.3)
# the doorway between two flanges, its stalactite hood
DR = R0 * (1.0 - (1.0 - TAPER) * 0.06)
dx, dy, nx, ny = DR * math.cos(DOOR_A), DR * math.sin(DOOR_A), math.cos(DOOR_A), math.sin(DOOR_A)
K.relief('trim', dx, dy, nx, ny, -0.3, 0.55, [(u, MZ + v) for u, v in Kit.arch_band(3.4, 8.2, 2.4, 7.6, 'pointed')])
K.opening('recess', dx, dy, MZ, 2.4, 7.6, nx, ny, 'pointed', 0.5)
K.opening('door', dx, dy, MZ, 1.5, 3.4, nx, ny, 'rect', 0.7)
for t in range(3):
    span = 2.2 - 0.6 * t
    for k in range(4 - t):
        u = -span / 2 + span * (k + 0.5) / (4 - t)
        K.opening('trim', dx - ny * u, dy + nx * u, MZ + 4.4 + t * 0.7, span / (4 - t) - 0.08, 0.6, nx, ny, 'pointed', 0.55)

# ------------------------------------------------------------------ the park: paths, lawns, trees and people
for a in (0.0, math.pi / 2, math.pi, -math.pi / 2):
    c, s_ = math.cos(a), math.sin(a)
    slab(f'path{a:.1f}', M['gqPath'], [PL.xy(x, y) for x, y in ((26.0 * c - 2.2 * s_, 26.0 * s_ + 2.2 * c), (60.0 * c - 2.2 * s_, 60.0 * s_ + 2.2 * c),
                                                              (60.0 * c + 2.2 * s_, 60.0 * s_ - 2.2 * c), (26.0 * c + 2.2 * s_, 26.0 * s_ - 2.2 * c))],
         G - 0.003, G, margin=0.006)
ringpath = [(29.5 * math.cos(2 * math.pi * k / 64), 29.5 * math.sin(2 * math.pi * k / 64)) for k in range(64)]
inner = [(26.5 * math.cos(2 * math.pi * k / 64), 26.5 * math.sin(2 * math.pi * k / 64)) for k in range(64)]
bm = bmesh.new()
for k in range(64):
    j = (k + 1) % 64
    bm.faces.new([bm.verts.new(PL.p(*p_, 0.03)) for p_ in (inner[k], inner[j], ringpath[j], ringpath[k])])
finish('ringPath', bm, M['gqPath'])
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    for rr, off in ((34.0, 0.0), (41.0, 0.1)):                                                    # two rings of trees, the outer one staggered
        x, y = rr * math.cos(a + off), rr * math.sin(a + off)
        front = abs(math.atan2(y, x) + math.pi / 2) < math.radians(42.0)                         # none on the side facing the camera
        if PL.r(x, y) + 3.0 < PL.reach - 0.3 and not front:
            tree(f'tree{k}{rr:.0f}', *PL.xy(x, y), h=rng.uniform(7.5, 9.5) * S, r=3.0 * S, mat=rng.choice(('gqTree', 'leafDark')))
for k in range(8):                                                                                 # low clipped shrubs along the front path
    for side in (-1, 1):
        K.blob('shrub', side * 3.6, -31.0 - k * 1.9, 0.55, 0.85, 0.75)
K.people([(rng.uniform(-1.6, 1.6), rng.uniform(-44.0, -29.0)) for _ in range(6)] + [(10.5 * math.cos(a), 10.5 * math.sin(a), MZ + 0.1) for a in (-2.3, -1.1, -0.8)], PL.people_scale(), seed=1006)

K.build({'shrub': M['leafDark'], 'brick': M['gqBrick'], 'trim': M['gqTrim'], 'recess': M['gqRecess'], 'dark': M['shadow'], 'door': M['door'], 'stair': M['gqTrim']})

TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('gonbad-e-qabus')
