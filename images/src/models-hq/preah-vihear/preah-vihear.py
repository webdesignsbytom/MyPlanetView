# Prasat Preah Vihear, Cambodia, in the high-quality look (hq.py, parts.py), laid out in metres: the Khmer
# temple to Shiva built from the 9th to the 12th century along the Dângrêk escarpment, a single axis of
# causeways and stairways climbing the ridge through its gopuras to the sanctuary at the cliff's edge. The
# great stairway at the foot between its naga balustrades; gopura V, the paved causeway with its lotus-bud
# boundary posts and nagas, gopura IV, gopura III with its two palace halls, then the galleries round the
# sanctuary's court and the ruined tower in it; their cross-shaped plans, sandstone walls, doorways and
# barred windows, the stone gables and their pediments with naga ends; the sandstone ledges of the ridge,
# the forest along it and people. Here the axis runs from left (the foot) to right (the cliff), and its
# causeways are drawn far shorter than they are (the whole is some 800 metres).
# Run: blender -b --factory-startup -P preah-vihear.py -- preah-vihear-1024.png 1024 preah-vihear.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1100)
PL = Plan(0.06, origin=(-1.0, 1.0))
S = PL.S
M['pvGrass'] = material('pvGrass', '#8aa04e', 0.9, vary='#78903f', vary_scale=6, bump=0.3, bump_scale=380)
bpy.data.objects['turf'].data.materials[0] = M['pvGrass']   # hq.py paints the rim as the ground meeting it
M['pvStone'] = cavity(ashlar('pvStone', '#b9a688', '#a39176', '#ad9a7c', 1.0, 0.5, S, rough=0.88), 0.025, 0.42)
M['pvOld'] = cavity(ashlar('pvOld', '#9b917c', '#867d69', '#a29680', 1.0, 0.5, S, rough=0.9), 0.025, 0.42)
M['pvTrim'] = cavity(material('pvTrim', '#cbb894', 0.8, vary='#bba783', vary_scale=12, bump=0.25, bump_scale=200), 0.02, 0.45)
M['pvCarve'] = cavity(material('pvCarve', '#8e7f66', 0.9, vary='#7d705a', vary_scale=40, bump=0.8, bump_scale=300), 0.02, 0.4)
M['pvRock'] = cavity(layered('pvRock', ['#a08f74', '#b4a385', '#8e7f68', '#a89678'], scale=9.0, distortion=1.6, rough=0.92, bump=0.7, bump_scale=70), 0.04, 0.4)
M['pvPave'] = ashlar('pvPave', '#b3a58a', '#958871', '#a99b80', 1.2, 0.8, S, rough=0.85)
M['pvDark'] = material('pvDark', '#221c16', 0.95)
M['pvForest'] = material('pvForest', '#4e7a34', 0.85, vary='#3f6a2a', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rock(outline, z0, z1, flare=1.6, steps=6):
    """A sandstone ledge of the ridge: its outline pushed out from its middle as it goes down, every
    point jittered, so its sides break into rough facets."""
    pts = []
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 2.2))
        pts += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
    mx, my = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    rings = []
    for j in range(steps + 1):
        t = j / steps
        out = flare * (1.0 - t) ** 1.3
        ring = []
        for x, y in pts:
            d = math.hypot(x - mx, y - my) or 1.0
            o = out + (rng.uniform(-0.35, 0.35) if 0 < j < steps else 0.0)
            ring.append(PL.p(x + (x - mx) / d * o, y + (y - my) / d * o, z0 + (z1 - z0) * t + (rng.uniform(-0.2, 0.2) if 0 < j < steps else 0.0)).to_tuple())
        rings.append(ring)
    loft(f'rock{len(bpy.data.objects)}', M['pvRock'], rings, cap=True, smooth=False)


def cross(cx, cy, a, b, c):
    """A cross-shaped plan: a core a metres from its middle, arms b wide each side, c long, on x and y."""
    return [(cx - a, cy - a), (cx - b, cy - a), (cx - b, cy - a - c), (cx + b, cy - a - c), (cx + b, cy - a), (cx + a, cy - a), (cx + a, cy - b), (cx + a + c, cy - b),
            (cx + a + c, cy + b), (cx + a, cy + b), (cx + a, cy + a), (cx + b, cy + a), (cx + b, cy + a + c), (cx - b, cy + a + c), (cx - b, cy + a), (cx - a, cy + a),
            (cx - a, cy + b), (cx - a - c, cy + b), (cx - a - c, cy - b), (cx - a, cy - b)]


def pediment(x, y, nx, ny, half, z, rise, role='trim'):
    """A pediment on a gable's end: its frame with the naga heads curling up at its foot, its carved
    panel, the flame at its top."""
    K.relief(role, x, y, nx, ny, 0.0, 0.32, [(-half - 0.55, z), (half + 0.55, z), (half + 0.35, z + 0.35), (0.0, z + rise + 0.45), (-half - 0.35, z + 0.35)])
    K.relief('carve', x, y, nx, ny, 0.3, 0.4, [(-half + 0.2, z + 0.25), (half - 0.2, z + 0.25), (0.0, z + rise - 0.1)])
    for u in (-half - 0.6, half + 0.6):
        K.blob('trim', x - ny * u + nx * 0.25, y + nx * u + ny * 0.25, z + 0.35, 0.32, 1.2)
    K.blob('trim', x + nx * 0.2, y + ny * 0.2, z + rise + 0.55, 0.24, 1.8)


def gopura(cx, cy, z, a, b, c, hc, hp, name, old=False):
    """A gopura: its cross-shaped plinth and walls, taller over the core; the stone gables over core
    and arms with pediments on their ends; the doorways through it on its axis (x), their lintels;
    the barred windows in its sides."""
    wall = 'old' if old else 'stone'
    K.solid('trim', offset_outline(cross(cx, cy, a, b, c), 0.45), z - 0.3, z + 0.7)
    K.solid(wall, cross(cx, cy, a, b, c), z + 0.68, z + hp)
    K.box(wall, cx - a, cy - a, cx + a, cy + a, z + hp - 0.02, z + hc)
    K.band('trim', cross(cx, cy, a, b, c), z + hp - 0.4, z + hp - 0.05, 0.18)
    K.band('trim', [(cx - a, cy - a), (cx + a, cy - a), (cx + a, cy + a), (cx - a, cy + a)], z + hc - 0.35, z + hc, 0.2)
    rc, rp = a * 0.75, b * 0.95                                                # the gables' rise over the core and over the arms
    K.prism_x(wall, cx - a - 0.25, cx + a + 0.25, [(cy - a - 0.2, z + hc), (cy + a + 0.2, z + hc), (cy, z + hc + rc)])
    K.prism_y(wall, cy - a - 0.25, cy + a + 0.25, [(cx - a - 0.2, z + hc), (cx + a + 0.2, z + hc), (cx, z + hc + rc)])
    for sx in (-1, 1):
        K.prism_x(wall, cx + sx * (a - 0.3), cx + sx * (a + c + 0.15), [(cy - b - 0.2, z + hp), (cy + b + 0.2, z + hp), (cy, z + hp + rp)])
        K.prism_y(wall, cy + sx * (a - 0.3), cy + sx * (a + c + 0.15), [(cx - b - 0.2, z + hp), (cx + b + 0.2, z + hp), (cx, z + hp + rp)])
        pediment(cx + sx * (a + c + 0.15), cy, sx, 0.0, b, z + hp, rp)                       # the arms' ends on the axis
        pediment(cx, cy + sx * (a + c + 0.15), 0.0, sx, b, z + hp, rp)                       # the side arms' ends
        pediment(cx + sx * (a + 0.25), cy, sx, 0.0, a - 0.2, z + hc, rc)                     # the core's gables, over the arms
        pediment(cx, cy + sx * (a + 0.25), 0.0, sx, a - 0.2, z + hc, rc)
        K.opening('dark', cx + sx * (a + c), cy, z + 0.7, min(1.6, b * 1.1), min(3.0, hp - 1.6), sx, 0.0, 'rect', 0.5)      # the doorways on the axis
        K.relief('trim', cx + sx * (a + c), cy, sx, 0.0, 0.0, 0.18, [(-1.2, z + 0.7 + min(3.0, hp - 1.6)), (1.2, z + 0.7 + min(3.0, hp - 1.6)),
                                                                     (1.2, z + 1.25 + min(3.0, hp - 1.6)), (-1.2, z + 1.25 + min(3.0, hp - 1.6))])
        for u in (-0.5, 0.5):                                                    # the barred windows in the side arms' ends
            wx, wy = cx + u * b, cy + sx * (a + c)
            K.opening('dark', wx, wy, z + 1.6, 0.6 * b, 1.4, 0.0, sx, 'rect', 0.4)
        for k in range(4):
            K.box('trim', cx - 0.75 * b + 0.5 * b * k - 0.07, cy + sx * (a + c) - 0.12, cx - 0.75 * b + 0.5 * b * k + 0.07, cy + sx * (a + c) + 0.12, z + 1.6, z + 3.0)


def naga_rail(x0, x1, y, z0, z1, fan=True):
    """A naga balustrade: the serpent's body on its little posts along the causeway, its fan of heads
    reared at the foot."""
    n = max(2, int(abs(x1 - x0) / 1.6))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        z = z0 + (z1 - z0) * k / n
        K.box('trim', x - 0.18, y - 0.18, x + 0.18, y + 0.18, z - 0.1, z + 0.7)
    tube(f'naga{x0:.0f}{y:.0f}', M['pvTrim'], [PL.p(x0, y, z0 + 0.85), PL.p(x1, y, z1 + 0.85)], 0.26 * S)
    if fan:
        K.relief('trim', x0, y, -1.0, 0.0, -0.2, 0.2, [(-0.9, z0 - 0.1), (0.9, z0 - 0.1), (1.1, z0 + 1.4), (0.6, z0 + 2.1), (0.0, z0 + 2.4), (-0.6, z0 + 2.1), (-1.1, z0 + 1.4)])
        for k in range(7):
            ang = math.pi * (0.15 + 0.7 * k / 6)
            K.blob('trim', x0 - 0.25, y + 1.0 * math.cos(ang), z0 + 1.35 + 0.9 * math.sin(ang), 0.24, 1.0)


# ------------------------------------------------------------------ the ridge's sandstone ledges, stepping up to the cliff at the right
LEVELS = [(-17.0, 3.6), (-7.0, 5.6), (2.5, 7.4), (9.5, 9.0)]          # each ledge's left edge and its top
for k, (x0, zt) in enumerate(LEVELS):
    w = 9.5 + 0.8 * k
    rock([(x0, -w), (17.8, -w), (20.6, -w + 4.0), (20.6, w - 4.0), (17.8, w), (x0, w)], -0.2, zt, flare=1.6 if k == 0 else 1.0)
    slab_out = [(x0 + 0.8, -w + 0.8), (17.4, -w + 0.8), (19.8, -w + 4.2), (19.8, w - 4.2), (17.4, w - 0.8), (x0 + 0.8, w - 0.8)]
    K.solid('grass', slab_out, zt - 0.1, zt + 0.06)
# the paved causeways along the axis, their boundary posts
for k, (x0, zt) in enumerate(LEVELS):
    x1 = LEVELS[k + 1][0] if k + 1 < len(LEVELS) else 19.6
    K.box('pave', x0 + 0.3, -2.4, x1 - 0.2, 2.4, zt - 0.1, zt + 0.12)
    for x in [x0 + 1.5 + 3.0 * i for i in range(int((x1 - x0 - 2.0) / 3.0))]:
        for sy in (-1, 1):
            lathe(f'post{x:.0f}{sy}', M['pvTrim'], [(0.22 * S, 0.0), (0.22 * S, 0.7 * S), (0.3 * S, 0.95 * S), (0.18 * S, 1.3 * S), (0.0, 1.45 * S)],
                  PL.p(x, sy * 3.1, zt + 0.1), segs=10, smooth=True)
# the great stairway up to the first ledge, its naga balustrades; the stairs between the ledges
SX0, SX1 = -24.0, LEVELS[0][0] + 0.3
NS = 14
for k in range(NS):
    x = SX0 + (SX1 - SX0) * k / NS
    K.box('stone' if k % 2 else 'trim', x, -2.6, SX1, 2.6, -0.2, LEVELS[0][1] * (k + 1) / NS + 0.12)
for sy in (-1, 1):
    K.box('stone', SX0 + 0.3, sy * 2.6, SX1, sy * 3.3, -0.2, 0.3)
    naga_rail(SX0 + 0.6, SX1, sy * 2.95, 0.3, LEVELS[0][1] + 0.12)
for k in range(1, len(LEVELS)):
    x0, z0 = LEVELS[k - 1][0], LEVELS[k - 1][1]
    xs, z1 = LEVELS[k][0], LEVELS[k][1]
    n = 7
    for j in range(n):
        x = xs - 2.8 + 2.8 * j / n
        K.box('stone', x, -2.2, xs + 0.4, 2.2, z0, z0 + (z1 - z0) * (j + 1) / n + 0.12)

# ------------------------------------------------------------------ the gopuras, the palace halls, the sanctuary
gopura(-13.0, 0.0, LEVELS[0][1] + 0.1, 2.2, 1.3, 1.5, 5.4, 4.2, 'g5', old=True)
gopura(-1.5, 0.0, LEVELS[1][1] + 0.1, 2.8, 1.6, 1.9, 6.6, 5.0, 'g4')
gopura(6.0, 0.0, LEVELS[2][1] + 0.1, 3.0, 1.7, 1.8, 7.0, 5.2, 'g3')
for sy in (-1, 1):                                                              # gopura III's palace halls
    y0, y1 = sy * 4.8, sy * 8.6
    z = LEVELS[2][1] + 0.1
    K.box('trim', 3.2, min(y0, y1) - 0.3, 9.0, max(y0, y1) + 0.3, z - 0.3, z + 0.6)
    K.box('stone', 3.5, min(y0, y1), 8.7, max(y0, y1), z + 0.58, z + 3.6)
    K.prism_x('stone', 3.3, 8.9, [(min(y0, y1) - 0.25, z + 3.6), (max(y0, y1) + 0.25, z + 3.6), ((y0 + y1) / 2, z + 5.2)])
    for u in (4.6, 6.1, 7.6):
        K.opening('dark', u, sy * 8.6, z + 1.2, 0.7, 1.4, 0.0, sy, 'rect', 0.4)
    pediment(3.3, (y0 + y1) / 2, -1.0, 0.0, 1.6, z + 3.6, 1.6)
# the sanctuary: its galleries round the court, the ruined tower and the mandapa in it
ZS = LEVELS[3][1] + 0.1
GX0, GX1, GY = 11.5, 18.6, 6.5
for (x0, y0, x1, y1, along) in ((GX0, -GY, GX1, -GY + 1.8, 'x'), (GX0, GY - 1.8, GX1, GY, 'x'), (GX1 - 1.8, -GY, GX1, GY, 'y')):
    K.box('stone', x0, y0, x1, y1, ZS - 0.2, ZS + 3.0)
    if along == 'x':
        K.prism_x('stone', x0 - 0.2, x1 + 0.2, [(y0 - 0.25, ZS + 3.0), (y1 + 0.25, ZS + 3.0), ((y0 + y1) / 2, ZS + 4.0)])
        if y0 < 0:                                                               # the windows in the galleries' outer walls
            K.row('dark', x0 + 0.6, y0, x1 - 0.6, y0, 5, ZS + 0.9, 0.7, 1.4, 'rect', 0.35)
        else:
            K.row('dark', x1 - 0.6, y1, x0 + 0.6, y1, 5, ZS + 0.9, 0.7, 1.4, 'rect', 0.35)
    else:
        K.prism_y('stone', y0 - 0.2, y1 + 0.2, [(x0 - 0.25, ZS + 3.0), (x1 + 0.25, ZS + 3.0), ((x0 + x1) / 2, ZS + 4.0)])
gopura(GX0, 0.0, ZS, 2.4, 1.4, 1.4, 6.0, 4.6, 'g2')                              # gopura II, the court's gate
for sy in (-1, 1):
    K.box('stone', GX0 - 0.6, sy * 3.8, GX0 + 0.6, sy * GY, ZS - 0.2, ZS + 3.0)
TX, TY = 15.6, 0.0                                                              # the sanctuary's tower, fallen to its base and lower storey
K.solid('trim', offset_outline(cross(TX, TY, 1.8, 1.1, 0.9), 0.4), ZS - 0.2, ZS + 1.2)
K.solid('old', cross(TX, TY, 1.8, 1.1, 0.9), ZS + 1.18, ZS + 4.6)
for k in range(18):                                                             # the tower's fallen blocks
    a = rng.uniform(0, 2 * math.pi)
    d = rng.uniform(3.2, 4.4)
    x, y = TX + d * math.cos(a), TY + d * math.sin(a) * 0.8
    if GX0 + 2.6 < x < GX1 - 2.0 and abs(y) < GY - 2.2:
        K.turned_box('old', x, y, rng.uniform(0.8, 1.4), rng.uniform(0.5, 0.8), ZS - 0.1, ZS + rng.uniform(0.4, 0.8), rng.uniform(0, 3))

# ------------------------------------------------------------------ the forest along the ridge, people
CROWNS = []
for k in range(40):                                                             # the forest behind the temple, on the ridge and below it
    x, y = rng.uniform(-24.0, 20.0), rng.uniform(9.0, 24.0)
    if PL.r(x, y) > PL.reach - 3.2:
        continue
    zt = 0.0
    for j, (x0, z) in enumerate(LEVELS):
        if x > x0 + 1.0 and y < 9.5 + 0.8 * j - 1.5:
            zt = z
    if any(math.hypot(x - cx, y - cy) < 3.0 for cx, cy, _ in CROWNS):
        continue
    h = rng.uniform(4.5, 7.0)
    CROWNS.append((x, y, zt))
    tube(f'trunk{k}', M['trunk'], [PL.p(x, y, zt - 0.2), PL.p(x + rng.uniform(-0.3, 0.3), y, zt + h * 0.55), PL.p(x, y + rng.uniform(-0.3, 0.3), zt + h * 0.8)], 0.3 * S)
for x, y, zt in CROWNS:
    h = rng.uniform(5.0, 7.0)
    TREES = [(PL.p(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6), zt + h + rng.uniform(-0.6, 0.8)).to_tuple(), rng.uniform(1.1, 1.6) * S, 0.8) for _ in range(9)]
    blob_cloud(f'crown{x:.0f}{y:.0f}', M['pvForest'], TREES, subdivisions=2)
for k, (x, y) in enumerate(((-22.0, -8.0), (-9.0, -15.0), (6.0, -16.0))):         # a few trees below the ridge in front
    if PL.r(x, y) < PL.reach - 3.2:
        tube(f'frontTrunk{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.2, y, 3.0), PL.p(x, y, 4.0)], 0.28 * S)
        blob_cloud(f'frontCrown{k}', M['pvForest'], [(PL.p(x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), 4.6 + rng.uniform(-0.5, 0.6)).to_tuple(),
                                                       rng.uniform(0.9, 1.3) * S, 0.8) for _ in range(8)], subdivisions=2)
K.people([(rng.uniform(-9.0, -3.0), rng.uniform(-2.0, 2.0), LEVELS[1][1] + 0.12) for _ in range(3)]
         + [(rng.uniform(-24.0, -19.0), rng.uniform(-4.0, 4.0)) for _ in range(3)] + [(rng.uniform(1.0, 2.5), rng.uniform(-2.0, 2.0), LEVELS[2][1] + 0.12) for _ in range(2)],
         PL.people_scale(), seed=1100)

K.build({'stone': M['pvStone'], 'old': M['pvOld'], 'trim': M['pvTrim'], 'carve': M['pvCarve'], 'pave': M['pvPave'], 'grass': M['pvGrass'], 'dark': M['pvDark']})

R = Matrix.Rotation(math.radians(-30.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('preah-vihear')
