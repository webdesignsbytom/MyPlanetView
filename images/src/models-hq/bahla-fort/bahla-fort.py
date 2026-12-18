# Bahla Fort in the high-quality look (hq.py, parts.py), laid out in metres: the great mud-brick fort of the
# Banu Nebhan on its outcrop of rock over the oasis, its battered curtain walls of plastered mud brick with
# rounded merlons, round towers and a square one at the angles, the gate with its studded wooden door at the
# head of the ramp; inside, Al-Qasaba, the tall old keep with rows of little shuttered windows, the lower
# halls beside it round their court; wooden spouts and roof beams poking out under the parapets; the rock
# and the dry ground at its foot, a few date palms of the oasis and people on the ramp. The fort is drawn
# more compact than it is, its outer walls brought in round the keep.
# Run: blender -b --factory-startup -P bahla-fort.py -- bahla-fort-1024.png 1024 bahla-fort.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline, wood_material

setup(top='sand')
rng = random.Random(1450)
PL = Plan(0.036, origin=(0.0, 1.0))
S = PL.S
M['bfMud'] = cavity(material('bfMud', '#c99d6e', 0.94, vary='#b98d61', vary_scale=16, bump=0.45, bump_scale=220), 0.03, 0.42)
M['bfMud2'] = cavity(material('bfMud2', '#b98c5f', 0.95, vary='#a87d53', vary_scale=16, bump=0.5, bump_scale=220), 0.03, 0.42)
M['bfPlaster'] = cavity(material('bfPlaster', '#d7b285', 0.9, vary='#c8a274', vary_scale=18, bump=0.3, bump_scale=220), 0.03, 0.42)
M['bfRock'] = cavity(material('bfRock', '#9c8a73', 0.9, vary='#86755f', vary_scale=6, bump=0.6, bump_scale=60), 0.03, 0.4)
M['bfRock2'] = material('bfRock2', '#8a7964', 0.9, vary='#766653', vary_scale=6, bump=0.6, bump_scale=60)
M['bfCourt'] = material('bfCourt', '#cdb08a', 0.95, vary='#bfa07a', vary_scale=20, bump=0.3, bump_scale=300)
M['bfWood'] = wood_material('bfWood', '#7a5434', '#563820')
M['bfPath'] = material('bfPath', '#d4bb93', 0.95, vary='#c7ad85', vary_scale=40, bump=0.2, bump_scale=400)
M['bfPalm'] = material('bfPalm', '#5f8a3b', 0.8, vary='#4f7a32', vary_scale=14, bump=0.3, bump_scale=90)
M['bfShrub'] = material('bfShrub', '#8d9156', 0.9, vary='#7c8049', vary_scale=30)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
TOP = 4.6                                       # the rock's top, where the fort stands


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def blob_ring(cx, cy, rx, ry, n, wobble, seed):
    lr = random.Random(seed)
    return [(cx + rx * math.cos(2 * math.pi * k / n) * (1 + lr.uniform(-wobble, wobble)),
             cy + ry * math.sin(2 * math.pi * k / n) * (1 + lr.uniform(-wobble, wobble))) for k in range(n)]


def tapered(role, bottom, top, z0, z1):
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z1)) for x, y in top], [bm.verts.new(PL.p(x, y, z0)) for x, y in bottom])


def wall(a, b, z0, z1, t=2.2, bat=0.5, role='mud'):
    """A battered curtain wall from a to b, its outer face to the right of a->b."""
    (ax, ay), (bx, by) = a, b
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    nx, ny = uy, -ux
    foot = [(ax + nx * t / 2, ay + ny * t / 2), (bx + nx * t / 2, by + ny * t / 2), (bx - nx * t / 2, by - ny * t / 2), (ax - nx * t / 2, ay - ny * t / 2)]
    head = [(ax + nx * (t / 2 - bat), ay + ny * (t / 2 - bat)), (bx + nx * (t / 2 - bat), by + ny * (t / 2 - bat)),
            (bx - nx * t / 2, by - ny * t / 2), (ax - nx * t / 2, ay - ny * t / 2)]
    tapered(role, list(reversed(foot)), list(reversed(head)), z0, z1)
    return nx, ny, length


def beams(x, y, nx, ny, z, n, length, role='wood'):
    """Wooden roof beams and spouts poking out of a wall in a row along it."""
    tx, ty = -ny, nx
    for k in range(n):
        u = -length / 2 + length * (k + 0.5) / n
        px, py = x + tx * u, y + ty * u
        K.turned_box(role, px + nx * 0.35, py + ny * 0.35, 0.9, 0.22, z, z + 0.22, math.atan2(ny, nx))


def round_tower(name, x, y, r, z0, h):
    lathe(name, M['bfMud'], [((r + 0.7) * S, 0.0), (r * S, h * S), (0.0, h * S)], PL.p(x, y, z0), segs=32)
    lathe(name + 'Band', M['bfPlaster'], [((r + 0.25) * S, 0.0), ((r + 0.25) * S, 0.68 * S), (0.0, 0.68 * S)], PL.p(x, y, z0 + h - 0.6), segs=32)
    K.merlons([(x + (r - 0.3) * math.cos(k * math.pi / 8), y + (r - 0.3) * math.sin(k * math.pi / 8)) for k in range(16)], z0 + h, closed=True,
              w=0.9, h=1.0, step=1.55, depth=0.7, role='plaster', caps='plaster')
    for k in range(16):                                                                           # loopholes and beam ends
        a = (k + 0.5) * math.pi / 8
        c, s_ = math.cos(a), math.sin(a)
        rr = r + 0.7 * (1 - (h - 3.0) / h)
        if k % 2 == 0:
            K.opening('dark', x + rr * c, y + rr * s_, z0 + h - 3.2, 0.32, 1.1, c, s_, 'rect', 0.3)
        K.turned_box('wood', x + (r + 0.35) * c, y + (r + 0.35) * s_, 0.9, 0.2, z0 + h - 1.1, z0 + h - 0.9, a)


# ------------------------------------------------------------------ the rock it stands on, in ledges
ROCK0 = blob_ring(0.0, -1.0, 35.0, 30.0, 40, 0.1, 1)
ROCK1 = blob_ring(0.0, -0.5, 33.0, 28.5, 40, 0.08, 2)
ROCK2 = blob_ring(0.5, 0.0, 31.0, 27.0, 40, 0.05, 3)
tapered('rock', ROCK0, ROCK1, -0.3, 1.8)
tapered('rock2', [(x * 0.985, y * 0.985) for x, y in ROCK1], ROCK2, 1.7, TOP)
for k in range(70):                                                                               # boulders and broken ledges on its slopes
    a = rng.uniform(0, 2 * math.pi)
    t = rng.uniform(0.0, 1.0)
    x, y = (35.5 - 4.0 * t) * math.cos(a), -1.0 + (30.5 - 3.5 * t) * math.sin(a)
    if PL.r(x, y) < PL.reach - 2.0 and not (-3.0 < x < 6.0 and y < -20.0):
        K.blob('rock2' if k % 3 else 'rock', x, y, TOP * t * 0.9, rng.uniform(0.9, 2.0), rng.uniform(0.45, 0.75))

# ------------------------------------------------------------------ the curtain walls, towers and gate
FORT = [(-24.0, -15.0), (-6.0, -20.5), (9.0, -20.5), (23.0, -11.0), (24.5, 9.0), (10.0, 21.0), (-12.0, 20.5), (-26.0, 5.0)]
WH = TOP + 8.0
K.solid('court', FORT, TOP - 0.1, TOP + 0.08)
for k in range(len(FORT)):
    a, b = FORT[k], FORT[(k + 1) % len(FORT)]
    nx, ny, length = wall(a, b, TOP - 0.5, WH)
    mx, my = (a[0] + b[0]) / 2 + nx * 0.75, (a[1] + b[1]) / 2 + ny * 0.75
    K.merlons([(a[0] - nx * 0.3, a[1] - ny * 0.3), (b[0] - nx * 0.3, b[1] - ny * 0.3)], WH, closed=False, w=0.9, h=1.0, step=1.6, depth=0.8,
              role='plaster', caps='plaster')
    K.relief('plaster', mx, my, nx, ny, -0.3, 0.12, [(-length / 2, WH - 0.7), (length / 2, WH - 0.7), (length / 2, WH), (-length / 2, WH)])
    beams(mx, my, nx, ny, WH - 1.4, int(length / 2.4), length - 3.0)
    for j in range(int(length / 5.0)):                                                            # loopholes
        u = -length / 2 + length * (j + 0.5) / int(length / 5.0)
        K.opening('dark', mx - ny * u, my + nx * u, WH - 3.5, 0.3, 1.0, nx, ny, 'rect', 0.3)
round_tower('towerSW', -24.0, -15.0, 4.8, TOP - 0.5, 12.5)
round_tower('towerE', 23.0, -11.0, 5.2, TOP - 0.5, 13.5)
round_tower('towerN', 10.0, 21.0, 4.6, TOP - 0.5, 12.0)
round_tower('towerW', -26.0, 5.0, 4.2, TOP - 0.5, 11.5)
SQX, SQY = 24.5, 9.0                                                                              # the square tower at the north-east angle
tapered('mud', rect(SQX - 4.6, SQY - 4.6, SQX + 4.6, SQY + 4.6), rect(SQX - 3.9, SQY - 3.9, SQX + 3.9, SQY + 3.9), TOP - 0.5, TOP + 13.0)
K.band('plaster', rect(SQX - 3.9, SQY - 3.9, SQX + 3.9, SQY + 3.9), TOP + 12.4, TOP + 13.0, 0.25)
K.merlons(rect(SQX - 3.7, SQY - 3.7, SQX + 3.7, SQY + 3.7), TOP + 13.0, w=0.9, h=1.0, step=1.6, depth=0.7, role='plaster', caps='plaster')
for nx, ny in ((0.0, -1.0), (1.0, 0.0)):
    for z in (TOP + 6.0, TOP + 9.5):
        K.opening('dark', SQX + nx * 4.1, SQY + ny * 4.1, z, 0.5, 1.2, nx, ny, 'rect', 0.3)
GX, GY = 1.5, -20.5                                                                               # the gate, its tower standing out of the south wall
K.box('mud2', GX - 4.0, GY - 3.2, GX + 4.0, GY + 1.0, TOP - 0.5, WH + 2.5)
K.band('plaster', rect(GX - 4.0, GY - 3.2, GX + 4.0, GY + 1.0), WH + 1.9, WH + 2.5, 0.25)
K.merlons([(GX - 3.6, GY - 2.8), (GX + 3.6, GY - 2.8)], WH + 2.5, closed=False, w=0.9, h=1.0, step=1.6, depth=0.7, role='plaster', caps='plaster')
K.relief('plaster', GX, GY - 3.2, 0.0, -1.0, -0.2, 0.35, [(u, TOP + v) for u, v in Kit.arch_band(4.4, 5.4, 3.0, 4.6, 'round')])
K.opening('door', GX, GY - 3.2, TOP, 3.0, 4.6, 0.0, -1.0, 'round', 0.3)
for j in range(5):                                                                                # the door's iron studs in rows
    for i in range(4):
        K.blob('iron', GX - 1.05 + i * 0.7, GY - 3.42, TOP + 0.6 + j * 0.75, 0.08)
K.opening('dark', GX, GY - 3.2, WH - 0.5, 0.9, 1.4, 0.0, -1.0, 'rect', 0.3)                     # the murder hole's window over it
beams(GX, GY - 3.2, 0.0, -1.0, WH + 1.2, 4, 6.0)

# ------------------------------------------------------------------ Al-Qasaba, the old keep, and the halls round the court
QX0, QY0, QX1, QY1 = -16.0, 1.0, -3.0, 13.0
QH = TOP + 21.0
tapered('mud', rect(QX0, QY0, QX1, QY1), rect(QX0 + 0.6, QY0 + 0.6, QX1 - 0.6, QY1 - 0.6), TOP, QH)
QIN = rect(QX0 + 0.6, QY0 + 0.6, QX1 - 0.6, QY1 - 0.6)
for z in (TOP + 7.0, TOP + 14.0):
    K.band('plaster', QIN, z - 0.25, z + 0.25, 0.15 + 0.6 * (1 - (z - TOP) / 21.0))
K.band('plaster', QIN, QH - 0.7, QH, 0.25)
K.merlons(rect(QX0 + 0.9, QY0 + 0.9, QX1 - 0.9, QY1 - 0.9), QH, w=0.9, h=1.1, step=1.6, depth=0.7, role='plaster', caps='plaster')
for (ax, ay, bx, by, nx, ny) in ((QX0, QY0, QX1, QY0, 0.0, -1.0), (QX0, QY1, QX0, QY0, -1.0, 0.0), (QX1, QY0, QX1, QY1, 1.0, 0.0)):
    length = math.hypot(bx - ax, by - ay)
    n = int(length / 2.6)
    for f, z in enumerate((TOP + 2.2, TOP + 9.0, TOP + 16.0)):
        inset = 0.6 * (z - TOP + 1.0) / 21.0
        for j in range(n):
            if f == 0 and j % 2:
                continue
            u = (j + 0.5) / n
            x, y = ax + (bx - ax) * u + nx * (0.15 - inset), ay + (by - ay) * u + ny * (0.15 - inset)
            K.opening('wood', x, y, z, 0.95, 1.5, nx, ny, 'rect', 0.3)                          # the shutters
            K.opening('dark', x, y, z + 1.75, 0.55, 0.55, nx, ny, 'round', 0.3)                 # the vent over each
            K.relief('plaster', x, y, nx, ny, -0.1, 0.3, [(-0.75, z - 0.25), (0.75, z - 0.25), (0.75, z - 0.05), (-0.75, z - 0.05)])
    beams((ax + bx) / 2 + nx * (0.15 - 0.6), (ay + by) / 2 + ny * (0.15 - 0.6), nx, ny, QH - 1.5, n + 1, length - 2.0)
K.box('mud2', QX1 - 0.5, QY0 + 2.0, QX1 + 7.0, QY1 + 2.0, TOP, TOP + 14.0)                         # the hall beside it, lower
K.band('plaster', rect(QX1 - 0.5, QY0 + 2.0, QX1 + 7.0, QY1 + 2.0), TOP + 13.4, TOP + 14.0, 0.25)
K.merlons(rect(QX1 - 0.2, QY0 + 2.3, QX1 + 6.7, QY1 + 1.7), TOP + 14.0, w=0.9, h=1.0, step=1.6, depth=0.7, role='plaster', caps='plaster')
for j in range(3):
    K.opening('wood', QX1 + 1.0 + j * 2.2, QY0 + 2.0, TOP + 8.0, 0.9, 1.4, 0.0, -1.0, 'rect', 0.3)
    K.opening('dark', QX1 + 1.0 + j * 2.2, QY0 + 2.0, TOP + 9.7, 0.5, 0.5, 0.0, -1.0, 'round', 0.3)
for (x0, y0, x1, y1, h) in ((-22.0, -9.0, -10.0, -3.0, 6.5), (4.0, -17.5, 15.0, -11.0, 6.0), (14.0, 4.0, 21.0, 15.0, 7.0), (-21.0, -2.0, -17.0, 3.0, 5.0)):
    K.box('mud2', x0, y0, x1, y1, TOP, TOP + h)                                                   # the halls along the walls, flat roofed
    K.band('plaster', rect(x0, y0, x1, y1), TOP + h - 0.4, TOP + h + 0.6, 0.3)
    K.opening('door', (x0 + x1) / 2, y0 if y0 > -15.0 else y1, TOP, 1.4, 2.4, 0.0, -1.0 if y0 > -15.0 else 1.0, 'round', 0.25)
annulus('wellHead', M['bfPlaster'], 1.6 * S, 1.0 * S, PL.p(0, 0, TOP).z, PL.p(0, 0, TOP + 1.1).z, segs=32, center=PL.xy(-0.4, -7.5))   # the well in the court
lathe('wellWater', M['shadow'], [(1.05 * S, 0.0), (0.0, 0.0)], PL.p(-0.4, -7.5, TOP + 0.6), segs=32)

# ------------------------------------------------------------------ the ramp, the oasis's palms, people
slab('ramp', M['bfPath'], [PL.xy(x, y) for x, y in ((-4.0, -44.0), (3.0, -44.0), (4.5, -26.0), (-1.5, -26.0))], G - 0.003, G + 0.0004, margin=0.006)
bm = K.bm('path')
add_prism(bm, [bm.verts.new(PL.p(x, y, z)) for x, y, z in ((-1.5, -30.5, 0.0), (4.5, -30.5, 0.0), (4.5, GY - 3.2, TOP), (-1.5, GY - 3.2, TOP))],
          [bm.verts.new(PL.p(x, y, -0.3)) for x, y in ((-1.5, -30.5), (4.5, -30.5), (4.5, GY - 3.2), (-1.5, GY - 3.2))])
for k, (x, y, h) in enumerate(((20.0, -29.0, 9.0), (26.0, -24.5, 10.0), (13.0, -32.0, 8.0), (31.0, -19.0, 8.5), (-34.0, -6.0, 9.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        K.palm(x, y, h, name=f'palm{k}')
for k in range(18):
    x, y = rng.uniform(-44.0, 44.0), rng.uniform(-46.0, -30.0)
    if PL.r(x, y) < PL.reach - 2.5 and abs(x - 1.0) > 6.0:
        K.blob('shrub', x, y, 0.5, rng.uniform(0.7, 1.1), 0.7)
K.people([(rng.uniform(-1.0, 3.5), rng.uniform(-40.0, -31.0)) for _ in range(4)] + [(rng.uniform(-6.0, 8.0), rng.uniform(-7.0, 0.0), TOP) for _ in range(3)],
         PL.people_scale(), seed=1450)

K.build({'mud': M['bfMud'], 'mud2': M['bfMud2'], 'plaster': M['bfPlaster'], 'rock': M['bfRock'], 'rock2': M['bfRock2'], 'court': M['bfCourt'],
         'wood': M['bfWood'], 'door': M['bfWood'], 'iron': M['iron'], 'dark': M['shadow'], 'path': M['bfPath'], 'palm': M['bfPalm'], 'shrub': M['bfShrub']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('bahla-fort')
