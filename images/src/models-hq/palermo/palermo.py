# Palermo Cathedral in the high-quality look (hq.py), laid out in metres along the cathedral's own axis
# (x along it, the east end at +x; y across it, the north side at +y) and turned at the end: the long
# golden-stone church with its parapets of pointed Arab-Norman merlons all round; the two tall towers at
# the west front and the two at the east end, each with its stages of paired pointed windows, corner
# turrets and middle spire; the Catalan Gothic porch on the south side, three pointed arches under a
# gable between pinnacled turrets; Ferdinando Fuga's dome over the crossing on its drum and lantern, and
# the row of small chapel domes along both aisles; the three apses at the east end with their interlaced
# arches in black lava stone; across Via Matteo Bonello the bell tower, joined to the west front by two
# great pointed arches over the street, and the Archbishop's palace beside it; the raised piazza on the
# south side behind its balustrade, saints on its posts, Santa Rosalia on her pedestal, palms, lamps and
# people; the old town's houses round about. The statues are the scanned St John of Nepomuk in
# _sources/nepomuk/ (CC0) and the scanned Madonnina in _sources/madonnina/ (UBICA.srl, CC BY 4.0), in
# white stone, standing in for the piazza's own saints. The layout follows OpenStreetMap
# (© OpenStreetMap contributors, ODbL); Via dell'Incoronazione is drawn 3 metres further north.
# Run: blender -b --factory-startup -P palermo.py -- palermo-1024.png 1024 palermo.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq

setup()
rng = random.Random(1185)
S = 0.0185              # metres to the tile's units
CX, CY = -10.0, -10.0   # the tile's middle, in the cathedral's frame
TURN = -57.0            # seen from the south-south-east, across the piazza to the porch and the dome
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
CAM = (math.cos(math.radians(-122.0 - TURN)), math.sin(math.radians(-122.0 - TURN)))   # towards the camera, in this frame

M['tufa'] = cavity(ashlar('palermoTufa', '#d6ad6a', '#c9a873', '#e0ba7a', 1.1, 0.45, S, rough=0.85), 0.02, 0.5)
M['trim'] = cavity(material('palermoTrim', '#e8cd96', 0.75, vary='#dcc086', vary_scale=22, bump=0.08, bump_scale=160), 0.015, 0.5)
M['recess'] = material('palermoRecess', '#a9864f', 0.85, vary='#9c7a45', vary_scale=20, bump=0.1, bump_scale=200)
M['lava'] = material('palermoLava', '#35302d', 0.8, vary='#423c38', vary_scale=24, bump=0.1, bump_scale=200)
M['drum'] = cavity(material('fugaDrum', '#eee4cc', 0.7, vary='#e3d8bd', vary_scale=22, bump=0.06, bump_scale=160), 0.02, 0.45)
M['dome'] = banded(material('fugaDome', '#e4dbc4', 0.55, vary='#d8ceb5', vary_scale=18, bump=0.05, bump_scale=200), 'Z', 0.314 / (0.6 * S), strength=0.25)
M['roof'] = banded(material('palermoRoof', '#a9573b', 0.7, vary='#bb6848', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.35 * S), strength=0.45)
M['terrace'] = material('palermoTerrace', '#d2c4a6', 0.85, vary='#c8b999', vary_scale=24, bump=0.1, bump_scale=200)
M['paving'] = ashlar('cathedralPiazza', '#d9cfbb', '#c0b4a0', '#e2d8c5', 1.2, 1.2, S, rough=0.85)
M['cobbles'] = ashlar('palermoBasalt', '#77736d', '#63605b', '#827e78', 0.5, 0.5, S, rough=0.9)
M['balustrade'] = cavity(material('piazzaBalustrade', '#ebe0c8', 0.7, vary='#ded2b6', vary_scale=22, bump=0.08, bump_scale=160), 0.02, 0.5)
M['statueStone'] = material('palermoStatue', '#ebe5d6', 0.7, vary='#ddd6c5', vary_scale=20, bump=0.1, bump_scale=200)
M['palace'] = cavity(material('archbishopsPalace', '#e6d4ae', 0.75, vary='#dccaa2', vary_scale=22, bump=0.06, bump_scale=160), 0.02, 0.45)
M['cornice'] = material('palermoCornice', '#f1e8d6', 0.6)
M['dark'] = material('palermoOpening', '#272320', 0.85)
M['frame'] = material('palermoFrame', '#f2ecdf', 0.5)
M['glass'] = material('palermoGlass', '#2c3540', 0.22, vary='#38434f', vary_scale=30)
M['shutter'] = material('palermoShutter', '#557458', 0.6, vary='#4c6a50', vary_scale=30)
M['iron'] = material('palermoIron', '#2b2b2c', 0.5, metallic=0.5)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
M['flowers'] = material('piazzaFlowers', '#c0457a', 0.7, vary='#d8658f', vary_scale=60)
M['lamp'] = material('lampGlass', '#f4ecd0', 0.3)
HOUSE_COLOURS = ['#e8c27a', '#d9a066', '#efe1c2', '#e3b591', '#cf8f62', '#f2d9a6', '#dcc6a0', '#e9cfa4', '#c9a27a', '#f1e7d2']
HOUSE_MATS = [cavity(material(f'palermoHouse{k}', c, 0.75, vary=c, vary_scale=30, bump=0.06, bump_scale=300), 0.02, 0.5) for k, c in enumerate(HOUSE_COLOURS)]

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector(((x - CX) * S, (y - CY) * S, G + z * S))


def plan(pts):
    return [((x - CX) * S, (y - CY) * S) for x, y in pts]


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def corners(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def inside(x, y, margin=1.5):
    return math.hypot(x - CX, y - CY) < RC - margin


def faces_camera(normal):
    return normal[0] * CAM[0] + normal[1] * CAM[1] > -0.35


class Front:
    """A façade's line from a to b (metres): u along it, v out of it on its right-hand side, z up."""

    def __init__(self, a, b):
        self.a = a
        self.length = math.hypot(b[0] - a[0], b[1] - a[1])
        self.t = ((b[0] - a[0]) / self.length, (b[1] - a[1]) / self.length)
        self.n = (self.t[1], -self.t[0])

    def at(self, u, v):
        return (self.a[0] + self.t[0] * u + self.n[0] * v, self.a[1] + self.t[1] * u + self.n[1] * v)

    def piece(self, bm, u0, u1, v0, v1, z0, z1):
        prism(bm, [self.at(u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], z0, z1)

    def outline(self, bm, pts, v0, v1):
        """A wall of the outline `pts` (u, z), from v0 to v1 out of the façade."""
        add_prism(bm, [bm.verts.new(P(*self.at(u, v0), z)) for u, z in pts], [bm.verts.new(P(*self.at(u, v1), z)) for u, z in pts])


def sides(pts):
    return [Front(a, b) for a, b in zip(pts, pts[1:] + pts[:1])]


def pointed(a, spring, rise, steps=9):
    """A pointed arch's edge in (u, z), from (-a, spring) over the point (0, spring + rise) to (a, spring)."""
    c = (rise * rise - a * a) / (2 * a)
    r = c + a
    top = math.atan2(rise, -c)
    left = [(c + r * math.cos(math.pi - (math.pi - top) * k / steps), spring + r * math.sin(math.pi - (math.pi - top) * k / steps)) for k in range(steps + 1)]
    return left + [(-u, z) for u, z in reversed(left[:-1])]


def arched(u0, u1, height, bays):
    """A wall's outline in (u, z) from u0 to u1, `height` tall, with pointed openings from the ground:
    bays of (middle, half-width, springing, rise)."""
    pts = [(u0, 0.0)]
    for m, a, spring, rise in bays:
        pts += [(m - a, 0.0)] + [(m + u, z) for u, z in pointed(a, spring, rise)] + [(m + a, 0.0)]
    return pts + [(u1, 0.0), (u1, height), (u0, height)]


TUFA, TRIM, RECESS, ROOF, TERRACE, PAL, BAL, PAVE = (bmesh.new() for _ in range(8))
DARK, RECESSES, WIN, SHUT, DOORS = [], [], [], [], []
LAVA_LINES = []


def merlons(pts, z, closed=True, w=0.8, h=1.4, gap=0.7, t=0.45):
    """Arab-Norman merlons on a wall top: blocks w wide and t thick with pointed tops, standing on the
    inner side of each edge (the outer side being an edge's right-hand side)."""
    for a, b in (zip(pts, pts[1:] + pts[:1]) if closed else zip(pts, pts[1:])):
        f = Front(a, b)
        n = max(1, round((f.length + gap) / (w + gap)))
        step = f.length / n
        f.piece(TRIM, -0.1, f.length + 0.1, -0.15, 0.2, z - 1.0, z - 0.3)
        for k in range(n):
            u = step * (k + 0.5)
            f.outline(TRIM, [(u - w / 2, z), (u + w / 2, z), (u + w / 2, z + h * 0.6), (u, z + h), (u - w / 2, z + h * 0.6)], 0.02, -t)


def curve_lines(name, mat, lines, radius):
    """Many round strips as one curve object: lines of (x, y, z) points in the tile's units."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 1
    for pts in lines:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for i, q in enumerate(pts):
            sp.points[i].co = (*q, 1)
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    hq.COL.objects.link(ob)
    return ob


def interlace(pos, n, z_leg, z_spring, rise):
    """Interlaced pointed arches in lava on a wall: n bays across it, each arch spanning two bays,
    its legs down to z_leg; `pos(s)` is the wall's face at s from 0 to 1 across it, in metres."""
    for i in range(n - 1):
        s0, s1 = i / n, (i + 2) / n
        pts = []
        for k in range(17):
            t = k / 16
            pts.append(P(*pos(s0 + (s1 - s0) * t), z_spring + rise * (1.0 - abs(2 * t - 1)) ** 0.55))
        LAVA_LINES.append(pts)
    for i in range(n + 1):
        LAVA_LINES.append([P(*pos(i / n), z_leg), P(*pos(i / n), z_spring)])


# ------------------------------------------------------------------ the ground: the old town's basalt paving, the raised piazza
slab('streets', M['cobbles'], plan(corners(CX - 120, CX + 120, CY - 120, CY + 120)), G - 0.001, G + 0.06 * S, margin=0.006)
PZ = 0.55               # the piazza's top over the streets
PIAZZA = [(-54.4, -24.5), (-54.4, -79.0), (47.5, -92.6), (47.5, -29.6), (40.0, -29.6), (40.0, -24.5)]
slab('piazza', M['paving'], plan(PIAZZA), G - 0.001, G + PZ * S, margin=0.006)


def south_line(u):
    """The piazza's south edge along the Corso."""
    return -79.0 - (u + 54.4) * 13.6 / 101.9


# ------------------------------------------------------------------ the cathedral: its walls
NH, AH, FH, XH = 23.0, 14.0, 25.0, 20.0      # the nave's, the aisles', the west front's and the transept's tops
NAVE = corners(-51.0, 40.0, -11.0, 3.0)
SOUTH_AISLE = corners(-53.0, 40.0, -24.0, -11.0)
NORTH_AISLE = corners(-53.0, 40.0, 3.0, 16.0)
FRONT = corners(-56.3, -51.0, -12.5, 4.5)
TRANSEPT = corners(19.0, 33.0, -24.0, 16.0)
prism(TUFA, NAVE, 0.0, NH)
prism(TUFA, SOUTH_AISLE, 0.0, AH)
prism(TUFA, NORTH_AISLE, 0.0, AH)
prism(TUFA, FRONT, 0.0, FH)
prism(TUFA, TRANSEPT, 0.0, XH)
prism(TUFA, corners(-56.8, -50.5, -13.0, 5.0), 0.0, 1.2)       # the west front's plinth
for y0, y1 in ((-24.0, -11.0), (3.0, 16.0)):
    prism(TERRACE, corners(-52.9, 18.9, y0 + 0.1, y1 - 0.1), AH, AH + 0.25)
    prism(TERRACE, corners(33.1, 39.9, y0 + 0.1, y1 - 0.1), AH, AH + 0.25)
for x0, x1 in ((-51.0, 19.0), (33.0, 40.0)):
    gable_roof(f'naveRoof{x0}', M['roof'], (x0 + 0.5 - CX) * S, (x1 - 0.5 - CX) * S, (-10.5 - CY) * S, (2.5 - CY) * S, G + NH * S, 2.4 * S, over=0.0)
for y0, y1 in ((-24.0, -11.0), (3.0, 16.0)):
    gable_roof(f'transeptRoof{y0}', M['roof'], (19.5 - CX) * S, (32.5 - CX) * S, (y0 + 0.5 - CY) * S, (y1 - 0.5 - CY) * S, G + XH * S, 2.0 * S, over=0.0, along='y')

merlons([(-51.0, -11.0), (19.0, -11.0)], NH, closed=False)
merlons([(33.0, -11.0), (40.0, -11.0)], NH, closed=False)
merlons([(40.0, 3.0), (33.0, 3.0)], NH, closed=False)
merlons([(19.0, 3.0), (-51.0, 3.0)], NH, closed=False)
merlons([(-43.0, -24.0), (19.0, -24.0)], AH, closed=False)
merlons([(33.0, -24.0), (40.0, -24.0)], AH, closed=False)
merlons([(40.0, 16.0), (33.0, 16.0)], AH, closed=False)
merlons([(19.0, 16.0), (-44.0, 16.0)], AH, closed=False)
merlons(FRONT, FH)
merlons([(19.0, -24.0), (33.0, -24.0), (33.0, -11.0)], XH, closed=False)
merlons([(19.0, -11.0), (19.0, -24.0)], XH, closed=False)
merlons([(33.0, 16.0), (19.0, 16.0), (19.0, 3.0)], XH, closed=False)
merlons([(33.0, 3.0), (33.0, 16.0)], XH, closed=False)

# the windows: the clerestory, the aisles', the transept's ends
BAYS = [-38.0 + 7.5 * k for k in range(8)] + [36.5]
for x in BAYS[:-1]:
    for xx in (x - 3.75, x + 3.75):
        if xx < 19.0:
            DARK.append(spec(xx, -11.0, 16.0, 1.4, 4.6, (0, -1), 'pointed'))
            DARK.append(spec(xx, 3.0, 16.0, 1.4, 4.6, (0, 1), 'pointed'))
for x in BAYS:
    if not -41.0 < x < -20.5:
        DARK.append(spec(x, -24.0, 6.0, 1.8, 4.4, (0, -1), 'pointed'))
    DARK.append(spec(x, 16.0, 6.0, 1.8, 4.4, (0, 1), 'pointed'))
for y, n in ((-24.0, (0, -1)), (16.0, (0, 1))):
    DARK.append(spec(26.0, y, 8.5, 3.2, 7.0, n, 'pointed'))
    RECESSES.append(spec(26.0, y, 7.8, 4.4, 8.4, n, 'pointed'))
    DARK.append(spec(26.0, y, 0.0, 2.4, 4.6, n, 'pointed'))
# the west front: its Gothic portal under a gabled frame, the window over it
RECESSES.append(spec(-56.3, -4.0, 0.0, 7.0, 12.0, (-1, 0), 'pointed'))
DARK.append(spec(-56.3, -4.0, 0.0, 4.2, 8.6, (-1, 0), 'pointed'))
DARK.append(spec(-56.3, -4.0, 14.0, 2.6, 5.6, (-1, 0), 'pointed'))
for y in (-10.0, 2.0):
    DARK.append(spec(-56.3, y, 15.0, 1.2, 4.0, (-1, 0), 'pointed'))

# ------------------------------------------------------------------ the four towers
TOWERS = []


def tower(x0, x1, y0, y1, H, stages):
    """A square tower to H with string courses, paired pointed windows on each stage, merlons, a
    pinnacled turret at each corner and a spire in the middle."""
    body = corners(x0, x1, y0, y1)
    prism(TUFA, body, 0.0, H)
    for f in sides(body):
        L = f.length
        for z in stages:
            f.piece(TRIM, -0.25, L + 0.25, -0.05, 0.3, z - 0.9, z - 0.4)
            for du in (-0.75, 0.75):
                DARK.append(spec(*f.at(L / 2 + du, 0.0), z, 1.0, 3.4, f.n, 'pointed'))
            RECESSES.append(spec(*f.at(L / 2, 0.0), z - 0.2, 3.6, 4.6, f.n, 'pointed'))
    merlons(body, H)
    for x, y in body:
        cx, cy = x + 0.55 * (1 if x < (x0 + x1) / 2 else -1), y + 0.55 * (1 if y < (y0 + y1) / 2 else -1)
        cylinder(f'turret{len(TOWERS)}{x}{y}', M['trim'], 0.75 * S, 4.4 * S, P(cx, cy, H - 1.0), segs=8)
        cylinder(f'turretCap{len(TOWERS)}{x}{y}', M['tufa'], 0.85 * S, 2.6 * S, P(cx, cy, H + 3.4), segs=8, r2=0.0)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    cylinder(f'spireDrum{len(TOWERS)}', M['trim'], 1.7 * S, 3.0 * S, P(mx, my, H), segs=8)
    cylinder(f'spire{len(TOWERS)}', M['tufa'], 1.9 * S, 6.5 * S, P(mx, my, H + 3.0), segs=8, r2=0.0)
    cylinder(f'spireBall{len(TOWERS)}', M['iron'], 0.12 * S, 1.6 * S, P(mx, my, H + 9.3), segs=6)
    TOWERS.append(body)


tower(-53.0, -44.0, 7.0, 16.5, 40.0, (16.0, 23.0, 30.0, 35.5))
tower(-52.0, -43.0, -25.0, -15.5, 40.0, (16.0, 23.0, 30.0, 35.5))
tower(40.0, 49.0, -29.2, -21.4, 31.0, (17.0, 25.0))
tower(40.0, 49.0, 13.2, 21.0, 31.0, (17.0, 25.0))
for y0, y1 in ((-29.2, -21.4), (13.2, 21.0)):
    interlace(lambda s, y0=y0, y1=y1: (49.15, y0 + 0.6 + (y1 - y0 - 1.2) * s), 4, 3.0, 8.0, 4.0)
    interlace(lambda s, y0=y0: (40.6 + 7.8 * s, y0 - 0.15), 4, 3.0, 8.0, 4.0)

# ------------------------------------------------------------------ the apses at the east end, their interlaced arches in lava
APSES = [((40.0, -4.0), 6.5, 18.0), ((40.0, -17.5), 3.4, 12.0), ((40.0, 9.5), 3.4, 12.0)]
for (cx, cy), r, h in APSES:
    arc = [(cx + r * math.cos(-math.pi / 2 + math.pi * k / 24), cy + r * math.sin(-math.pi / 2 + math.pi * k / 24)) for k in range(25)]
    prism(TUFA, arc, 0.0, h)
    bm = bmesh.new()
    apex = bm.verts.new(P(cx, cy, h + 0.25 * r))
    rim = [bm.verts.new(P(cx + 1.02 * (x - cx), cy + 1.02 * (y - cy), h)) for x, y in arc]
    for a, b in zip(rim, rim[1:]):
        bm.faces.new((a, b, apex))
    finish(f'apseRoof{cy}', bm, M['roof'], smooth_sides=False)
    merlons(list(reversed(arc)), h, closed=False)


def on_apse(cx, cy, r):
    def pos(s):
        a = -math.pi / 2 + math.pi * (0.04 + 0.92 * s)
        return (cx + (r + 0.12) * math.cos(a), cy + (r + 0.12) * math.sin(a))
    return pos


interlace(on_apse(40.0, -4.0, 6.5), 10, 1.5, 4.5, 4.0)
interlace(on_apse(40.0, -4.0, 6.5), 10, 9.5, 11.5, 4.2)
for cy in (-17.5, 9.5):
    interlace(on_apse(40.0, cy, 3.4), 6, 1.5, 4.5, 3.6)
for a in (-0.55, 0.0, 0.55):
    DARK.append(spec(40.0 + 6.5 * math.cos(a), -4.0 + 6.5 * math.sin(a), 10.0, 1.2, 4.6, (math.cos(a), math.sin(a)), 'pointed'))

# ------------------------------------------------------------------ the south porch: three pointed arches, the gable, its turrets
PF, PB, PX0, PX1 = -29.9, -24.0, -40.0, -21.5
f = Front((PX0, PF), (PX1, PF))
f.outline(TUFA, arched(0.0, PX1 - PX0, 12.0, [(3.1, 2.35, 6.2, 4.4), (9.25, 3.0, 6.2, 5.2), (15.4, 2.35, 6.2, 4.4)]), 0.0, -1.0)
for x in (PX0, PX1 - 1.0):
    Front((x, PB), (x, PF + 1.0)).outline(TUFA, arched(0.0, PB - PF - 1.0, 12.0, [((PB - PF - 1.0) / 2, 1.7, 5.4, 3.4)]), 0.0, -1.0)
prism(TRIM, corners(PX0 - 0.2, PX1 + 0.2, PF - 0.2, PB), 12.0, 12.8)
f.outline(TUFA, [(2.5, 12.8), (16.0, 12.8), (9.25, 19.5)], 0.0, -0.7)
f.outline(TRIM, [(2.1, 12.8), (2.5, 12.8), (9.25, 19.5), (16.0, 12.8), (16.4, 12.8), (9.25, 19.9)], 0.15, -0.8)
for du, h in ((-3.6, 2.6), (-1.8, 4.0), (0.0, 4.8), (1.8, 4.0), (3.6, 2.6)):
    RECESSES.append(spec(*f.at(9.25 + du, 0.0), 13.3, 1.2, h, (0, -1), 'pointed'))
for x in (PX0 + 0.1, PX1 - 0.1):
    cylinder(f'porchTurret{x}', M['trim'], 0.75 * S, 16.5 * S, P(x, PF + 0.1, 0.0), segs=8)
    cylinder(f'porchPinnacle{x}', M['tufa'], 0.85 * S, 3.5 * S, P(x, PF + 0.1, 16.5), segs=8, r2=0.0)
cylinder('porchFinial', M['trim'], 0.35 * S, 1.6 * S, P(-30.75, PF - 0.35, 19.5), segs=8, r2=0.05 * S)
for x in (PX0 + 1.0, -33.8, -27.7, PX1 - 1.0):
    column(f'porchColumn{x}', M['trim'], (x - CX) * S, (PF - 0.45 - CY) * S, G + PZ * S, 5.7 * S, 0.32 * S, segs=10)
DARK.append(spec(-30.75, PB, PZ, 3.4, 7.2, (0, -1), 'pointed'))
RECESSES.append(spec(-30.75, PB, PZ, 5.0, 9.0, (0, -1), 'pointed'))

# ------------------------------------------------------------------ Fuga's dome over the crossing, the chapel domes along the aisles
DC = (26.0, -4.0)
cylinder('drum', M['drum'], 7.0 * S, 7.6 * S, P(*DC, NH), segs=48)
annulus('drumFoot', M['cornice'], 7.3 * S, 6.0 * S, P(*DC, NH).z, P(*DC, NH + 0.8).z, segs=48, center=((DC[0] - CX) * S, (DC[1] - CY) * S))
annulus('drumCornice', M['cornice'], 7.5 * S, 6.0 * S, P(*DC, NH + 7.0).z, P(*DC, NH + 7.8).z, segs=48, center=((DC[0] - CX) * S, (DC[1] - CY) * S))
for k in range(12):
    a = 2 * math.pi * k / 12
    pc = (DC[0] + 7.05 * math.cos(a), DC[1] + 7.05 * math.sin(a))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(pc[0], pc[1], NH + 3.9)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.5 * S, 0.9 * S, 6.2 * S, 1)))
    finish(f'pilaster{k}', bm, M['cornice'], smooth_sides=False)
    b = a + math.pi / 12
    DARK.append(spec(DC[0] + 7.0 * math.cos(b), DC[1] + 7.0 * math.sin(b), NH + 1.8, 1.4, 3.8, (math.cos(b), math.sin(b)), 'round'))
DOME_Z = NH + 7.8
profile = [(7.1 * math.cos(t), 8.2 * math.sin(t)) for t in [math.acos(1.6 / 7.1) * k / 12 for k in range(13)]]
lathe('dome', M['dome'], [(r * S, z * S) for r, z in profile], P(*DC, DOME_Z), segs=64, smooth=True)
LAVA_RIBS = []
for k in range(12):
    a = 2 * math.pi * k / 12
    LAVA_RIBS.append([P(DC[0] + (r + 0.12) * math.cos(a), DC[1] + (r + 0.12) * math.sin(a), DOME_Z + z) for r, z in profile])
curve_lines('domeRibs', M['cornice'], LAVA_RIBS, 0.22 * S)
LZ = DOME_Z + profile[-1][1]
cylinder('lantern', M['drum'], 1.6 * S, 3.2 * S, P(*DC, LZ), segs=16)
for k in range(8):
    a = 2 * math.pi * k / 8
    DARK.append(spec(DC[0] + 1.6 * math.cos(a), DC[1] + 1.6 * math.sin(a), LZ + 0.7, 0.5, 1.7, (math.cos(a), math.sin(a)), 'round'))
lathe('lanternCap', M['dome'], [(r * S, z * S) for r, z in ((1.9, 0.0), (1.8, 0.4), (1.2, 1.1), (0.3, 1.6))], P(*DC, LZ + 3.2), segs=24, smooth=True)
cylinder('crossFoot', M['iron'], 0.12 * S, 2.6 * S, P(*DC, LZ + 4.7), segs=6)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(*DC, LZ + 6.6)) @ Matrix.Diagonal((0.2 * S, 1.3 * S, 0.2 * S, 1)))
finish('crossArm', bm, M['iron'], smooth_sides=False)
for y in (-17.5, 9.5):
    for k, x in enumerate(BAYS):
        cylinder(f'chapelDrum{y}{k}', M['drum'], 2.4 * S, 1.7 * S, P(x, y, AH), segs=24)
        lathe(f'chapelDome{y}{k}', M['dome'], [(r * S, z * S) for r, z in ((2.55, 0.0), (2.45, 0.7), (2.0, 1.6), (1.2, 2.3), (0.45, 2.6))], P(x, y, AH + 1.7), segs=32, smooth=True)
        cylinder(f'chapelLantern{y}{k}', M['drum'], 0.45 * S, 0.8 * S, P(x, y, AH + 4.2), segs=8)
        cylinder(f'chapelLanternCap{y}{k}', M['dome'], 0.6 * S, 0.6 * S, P(x, y, AH + 5.0), segs=8, r2=0.0)

# ------------------------------------------------------------------ across Via Matteo Bonello: the bell tower, the two arches, the palace
BT = corners(-75.5, -67.3, -2.1, 4.7)
prism(TUFA, BT, 0.0, 32.0)
for f in sides(BT):
    L = f.length
    for z in (11.0, 20.0, 26.5):
        f.piece(TRIM, -0.25, L + 0.25, -0.05, 0.3, z - 0.9, z - 0.4)
    DARK.append(spec(*f.at(L / 2, 0.0), 12.0, 1.1, 3.6, f.n, 'pointed'))
    for du in (-0.8, 0.8):
        DARK.append(spec(*f.at(L / 2 + du, 0.0), 21.0, 1.1, 4.0, f.n, 'pointed'))
        DARK.append(spec(*f.at(L / 2 + du, 0.0), 27.0, 1.1, 3.6, f.n, 'pointed'))
merlons(BT, 32.0)
BT2 = corners(-74.5, -68.3, -1.1, 3.7)
prism(TUFA, BT2, 32.0, 39.0)
for f in sides(BT2):
    for du in (-0.75, 0.75):
        DARK.append(spec(*f.at(f.length / 2 + du, 0.0), 33.4, 1.0, 3.8, f.n, 'pointed'))
merlons(BT2, 39.0)
for x, y in BT2:
    cylinder(f'belfryTurret{x}{y}', M['trim'], 0.7 * S, 4.0 * S, P(x, y, 38.0), segs=8)
    cylinder(f'belfryPinnacle{x}{y}', M['tufa'], 0.8 * S, 3.0 * S, P(x, y, 42.0), segs=8, r2=0.0)
cylinder('belfrySpireDrum', M['trim'], 1.9 * S, 2.6 * S, P(-71.4, 1.3, 39.0), segs=8)
cylinder('belfrySpire', M['tufa'], 2.1 * S, 8.0 * S, P(-71.4, 1.3, 41.6), segs=8, r2=0.0)
cylinder('belfryFinial', M['iron'], 0.12 * S, 1.8 * S, P(-71.4, 1.3, 49.4), segs=6)
for y0, y1 in ((-2.1, -0.3), (2.7, 4.5)):
    a = Front((-67.3, y0), (-56.3, y0))
    a.outline(TUFA, arched(0.0, 11.0, 19.0, [(5.5, 4.6, 8.5, 6.8)]), 0.0, y0 - y1)
merlons([(-67.3, -2.1), (-56.3, -2.1)], 19.0, closed=False)
merlons([(-56.3, 4.5), (-67.3, 4.5)], 19.0, closed=False)
prism(TERRACE, corners(-67.3, -56.3, -0.3, 2.7), 17.8, 18.6)

PALACE = clip_to_plinth(plan(corners(-96.0, -68.0, -48.0, -2.1)), margin=0.03)
PH = 17.5
add_prism(PAL, [PAL.verts.new((x, y, G)) for x, y in PALACE], [PAL.verts.new((x, y, G + PH * S)) for x, y in PALACE])
prism(TRIM, [(-68.0, -2.1), (-68.0, -48.0), (-67.6, -48.0), (-67.6, -2.1)], PH - 0.8, PH)
for z in (5.0, 9.5, 13.8):
    for y in range(-46, -4, 4):
        if inside(-68.0, y + 0.5, 2.0):
            WIN.append(spec(-68.0, y + 0.5, z, 1.3, 2.4, (1, 0), 'rect'))
DARK.append(spec(-68.0, -22.0, 0.0, 3.4, 6.0, (1, 0), 'pointed'))
RECESSES.append(spec(-68.0, -22.0, 0.0, 5.0, 7.6, (1, 0), 'pointed'))
for y in range(-46, -4, 4):
    if inside(-68.0, y + 0.5, 2.0) and abs(y + 0.5 + 22.0) > 4.0:
        DOORS.append(spec(-68.0, y + 0.5, 0.4, 1.2, 2.6, (1, 0), 'round'))

# ------------------------------------------------------------------ the piazza's balustrade, its saints, Santa Rosalia
SAINTS = [(-54.4, -40.5), (-54.3, -45.1), (-54.5, -61.0), (-54.4, -65.2), (-54.3, -79.0),
          (-36.8, south_line(-36.8)), (-32.1, south_line(-32.1)), (-6.6, south_line(-6.6)), (-1.8, south_line(-1.8)),
          (21.5, south_line(21.5)), (25.9, south_line(25.9)), (47.5, south_line(47.5)),
          (47.5, -71.7), (47.5, -66.7), (47.5, -46.4), (47.5, -42.1)]
LINES = [((-54.4, -27.0), (-54.4, -79.0), math.pi), ((-54.4, -79.0), (47.5, -92.6), -math.pi / 2), ((47.5, -92.6), (47.5, -31.0), 0.0)]
GAPS = [((-54.4, -40.5), (-54.3, -45.1)), ((-54.5, -61.0), (-54.4, -65.2)), ((-36.8, 0), (-32.1, 0)), ((-6.6, 0), (-1.8, 0)),
        ((21.5, 0), (25.9, 0)), ((47.5, -71.7), (47.5, -66.7)), ((47.5, -46.4), (47.5, -42.1))]


def in_gap(x, y):
    for (ax, ay), (bx, by) in GAPS:
        if ax == bx or abs(ax - bx) < 0.5:
            if abs(x - ax) < 1.0 and min(ay, by) + 0.6 < y < max(ay, by) - 0.6:
                return True
        elif min(ax, bx) + 0.6 < x < max(ax, bx) - 0.6 and abs(y - south_line(x)) < 1.0:
            return True
    return False


def near_saint(x, y):
    return any(math.hypot(x - sx, y - sy) < 0.75 for sx, sy in SAINTS)


for a, b, facing in LINES:
    f = Front(a, b)
    n = int(f.length / 0.42)
    for k in range(n):
        u = (k + 0.5) * f.length / n
        x, y = f.at(u, 0.0)
        if not inside(x, y, 1.2) or in_gap(x, y):
            continue
        if not near_saint(x, y):
            f.piece(BAL, u - 0.12, u + 0.12, -0.12, 0.12, PZ + 0.35, PZ + 1.05)
        f.piece(BAL, u - 0.22, u + 0.22, -0.28, 0.28, PZ, PZ + 0.35)
        f.piece(BAL, u - 0.22, u + 0.22, -0.26, 0.26, PZ + 1.05, PZ + 1.25)
for k, (x, y) in enumerate(SAINTS):
    if not inside(x, y, 2.0):
        continue
    prism(BAL, corners(x - 0.6, x + 0.6, y - 0.6, y + 0.6), PZ, PZ + 2.1)
    prism(TRIM, corners(x - 0.75, x + 0.75, y - 0.75, y + 0.75), PZ + 2.1, PZ + 2.4)
    facing = math.pi if x < -50 else (0.0 if x > 45 else -math.pi / 2)
    hq_statue = ('nepomuk', 'madonnina')[k % 2]
for (ax, ay), (bx, by) in GAPS:
    mx, my = (ax + bx) / 2, (ay + by) / 2
    if ax == bx or abs(ax - bx) < 0.5:
        out = -1.0 if ax < 0 else 1.0
        for s, z in ((0.0, PZ * 0.5),):
            prism(PAVE, corners(min(ax, mx + out * 2.2), max(ax, mx + out * 2.2), min(ay, by) + 0.4, max(ay, by) - 0.4), 0.0, z)
    else:
        sy = south_line(mx)
        prism(PAVE, corners(min(ax, bx) + 0.4, max(ax, bx) - 0.4, sy - 2.2, sy), 0.0, PZ * 0.5)
