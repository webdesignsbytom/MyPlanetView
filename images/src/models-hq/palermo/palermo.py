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

M['tufa'] = cavity(ashlar('palermoTufa', '#d6ad6a', '#d1b07a', '#dfb978', 1.1, 0.45, S, rough=0.85), 0.02, 0.5)
M['trim'] = cavity(material('palermoTrim', '#e8cd96', 0.75, vary='#dcc086', vary_scale=22, bump=0.08, bump_scale=160), 0.015, 0.5)
M['recess'] = material('palermoRecess', '#a9864f', 0.85, vary='#9c7a45', vary_scale=20, bump=0.1, bump_scale=200)
M['lava'] = material('palermoLava', '#35302d', 0.8, vary='#423c38', vary_scale=24, bump=0.1, bump_scale=200)
M['drum'] = cavity(material('fugaDrum', '#eee4cc', 0.7, vary='#e3d8bd', vary_scale=22, bump=0.06, bump_scale=160), 0.02, 0.45)
M['dome'] = banded(material('fugaDome', '#e4dbc4', 0.55, vary='#d8ceb5', vary_scale=18, bump=0.05, bump_scale=200), 'Z', 0.314 / (0.6 * S), strength=0.25)
M['roof'] = banded(material('palermoRoof', '#a9573b', 0.7, vary='#bb6848', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.35 * S), strength=0.45)
M['terrace'] = material('palermoTerrace', '#d2c4a6', 0.85, vary='#c8b999', vary_scale=24, bump=0.1, bump_scale=200)
M['paving'] = ashlar('cathedralPiazza', '#cbbfa6', '#b3a68d', '#d4c8b0', 1.2, 1.2, S, rough=0.85)
M['cobbles'] = ashlar('palermoBasalt', '#77736d', '#63605b', '#827e78', 0.5, 0.5, S, rough=0.9)
bpy.data.objects['turf'].data.materials[0] = M['cobbles']     # the base's rim in the streets' basalt, not grass
M['balustrade'] = cavity(material('piazzaBalustrade', '#ebe0c8', 0.7, vary='#ded2b6', vary_scale=22, bump=0.08, bump_scale=160), 0.02, 0.5)
M['statueStone'] = material('palermoStatue', '#ebe5d6', 0.7, vary='#ddd6c5', vary_scale=20, bump=0.1, bump_scale=200)
M['palace'] = cavity(material('archbishopsPalace', '#e2c48c', 0.75, vary='#d8b981', vary_scale=22, bump=0.06, bump_scale=160), 0.02, 0.45)
M['cornice'] = material('palermoCornice', '#f1e8d6', 0.6)
M['dark'] = material('palermoOpening', '#272320', 0.85)
M['frame'] = material('palermoFrame', '#f2ecdf', 0.5)
M['glass'] = material('palermoGlass', '#2c3540', 0.22, vary='#38434f', vary_scale=30)
M['shutter'] = material('palermoShutter', '#557458', 0.6, vary='#4c6a50', vary_scale=30)
M['iron'] = material('palermoIron', '#2b2b2c', 0.5, metallic=0.5)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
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


def in_polygon(x, y, poly):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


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


def edges_of(pts, closed):
    return list(zip(pts, pts[1:] + pts[:1])) if closed else list(zip(pts, pts[1:]))


def sides(pts):
    return [Front(a, b) for a, b in edges_of(pts, True)]


def offset(pts, closed, v):
    """The line `pts` moved v to the right of its way, its corners mitred."""
    normals = [Front(a, b).n for a, b in edges_of(pts, closed)]
    last = len(normals) - 1
    out = []
    for i, (x, y) in enumerate(pts):
        n0 = normals[i - 1] if closed else normals[max(i - 1, 0)]
        n1 = normals[i] if closed else normals[min(i, last)]
        d = 1.0 + n0[0] * n1[0] + n0[1] * n1[1]
        out.append((x + v * (n0[0] + n1[0]) / d, y + v * (n0[1] + n1[1]) / d))
    return out


def band(bm, pts, closed, v0, v1, z0, z1):
    """A band along a wall line, from v0 to v1 out of it and z0 to z1 up, its corners mitred."""
    rings = [[bm.verts.new(P(x, y, z)) for x, y in offset(pts, closed, v)] for v, z in ((v1, z0), (v1, z1), (v0, z1), (v0, z0))]
    n = len(pts)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for a, b in zip(rings, rings[1:] + rings[:1]):
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if not closed:
        bm.faces.new([r[0] for r in rings])
        bm.faces.new([r[-1] for r in reversed(rings)])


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


def hip(bm, x0, x1, y0, y1, z, rise, over=0.4):
    """A hipped roof of tiles on a rectangle, its ridge along the longer side."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    w2, d2 = (xb - xa) / 2, (yb - ya) / 2
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    r = abs(w2 - d2)
    ridge = [(mx - r, my - 0.05), (mx + r, my - 0.05), (mx + r, my + 0.05), (mx - r, my + 0.05)] if w2 >= d2 else \
            [(mx - 0.05, my - r), (mx + 0.05, my - r), (mx + 0.05, my + r), (mx - 0.05, my + r)]
    add_prism(bm, [bm.verts.new(P(x, y, z)) for x, y in corners(xa, xb, ya, yb)], [bm.verts.new(P(x, y, z + rise)) for x, y in ridge])


TUFA, TRIM, RECESS, TERRACE, PAL, BAL, PAVE, ROOF, CORN, IRON = (bmesh.new() for _ in range(10))
DARK, RECESSES, WIN, SHUT, DOORS = [], [], [], [], []
LAVA_LINES = []


def merlons(pts, z, closed=True, w=0.8, h=1.4, gap=0.7, t=0.45):
    """Arab-Norman merlons on a wall top over a frieze: blocks w wide and t thick with pointed tops,
    standing on the inner side of each edge (the outer side being an edge's right-hand side)."""
    band(TRIM, pts, closed, -0.15, 0.2, z - 1.0, z - 0.3)
    for a, b in edges_of(pts, closed):
        f = Front(a, b)
        n = max(1, round((f.length + gap) / (w + gap)))
        step = f.length / n
        for k in range(n):
            u = step * (k + 0.5)
            f.outline(TRIM, [(u - w / 2, z), (u + w / 2, z), (u + w / 2, z + h * 0.6), (u, z + h), (u - w / 2, z + h * 0.6)], 0.02, -t)


def curve_lines(name, mat, lines, radius):
    """Many round strips as one curve object: lines of points in the tile's units."""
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
    their legs down to z_leg; `pos(s)` is the wall's face at s from 0 to 1 across it, in metres."""
    for i in range(n - 1):
        s0, s1 = i / n, (i + 2) / n
        LAVA_LINES.append([P(*pos(s0 + (s1 - s0) * k / 16), z_spring + rise * (1.0 - abs(2 * k / 16 - 1)) ** 0.55) for k in range(17)])
    for i in range(n + 1):
        LAVA_LINES.append([P(*pos(i / n), z_leg), P(*pos(i / n), z_spring)])


def along(a, b):
    return lambda s: (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)


def on_apse(cx, cy, r):
    def pos(s):
        a = -math.pi / 2 + math.pi * (0.04 + 0.92 * s)
        return (cx + (r + 0.12) * math.cos(a), cy + (r + 0.12) * math.sin(a))
    return pos


# ------------------------------------------------------------------ the ground: the old town's basalt paving, the raised piazza
slab('streets', M['cobbles'], plan(corners(CX - 120, CX + 120, CY - 120, CY + 120)), G - 0.001, G + 0.06 * S, margin=0.006)
PZ = 0.55               # the piazza's top over the streets
PIAZZA = [(-54.4, -23.9), (-54.4, -79.0), (47.5, -92.6), (47.5, -29.6), (40.0, -29.6), (40.0, -23.9)]
slab('piazza', M['paving'], plan(PIAZZA), G - 0.001, G + PZ * S, margin=0.006)

# ------------------------------------------------------------------ the cathedral: its walls, roofs and parapets
NH, AH, FH, XH = 23.0, 14.0, 25.0, 20.0      # the nave's, the aisles', the west front's and the transept's tops
FRONT = corners(-56.3, -51.0, -12.5, 4.5)
prism(TUFA, corners(-51.0, 40.0, -11.0, 3.0), 0.0, NH)
prism(TUFA, corners(-53.0, 40.0, -24.0, -11.0), 0.0, AH)
prism(TUFA, corners(-53.0, 40.0, 3.0, 16.0), 0.0, AH)
prism(TUFA, FRONT, 0.0, FH)
prism(TUFA, corners(19.0, 33.0, -24.0, 16.0), 0.0, XH)
for y0, y1 in ((-24.0, -11.0), (3.0, 16.0)):
    prism(TERRACE, corners(-52.9, 18.9, y0 + 0.1, y1 - 0.1), AH, AH + 0.25)
    prism(TERRACE, corners(33.1, 39.9, y0 + 0.1, y1 - 0.1), AH, AH + 0.25)
    gable_roof(f'transeptRoof{y0}', M['roof'], (19.5 - CX) * S, (32.5 - CX) * S, (y0 + 0.5 - CY) * S, (y1 - 0.5 - CY) * S, G + XH * S, 2.0 * S, over=0.0, along='y')
for x0, x1 in ((-51.0, 19.0), (33.0, 40.0)):
    gable_roof(f'naveRoof{x0}', M['roof'], (x0 + 0.5 - CX) * S, (x1 - 0.5 - CX) * S, (-10.5 - CY) * S, (2.5 - CY) * S, G + NH * S, 2.4 * S, over=0.0)

merlons([(-51.0, -11.0), (19.0, -11.0)], NH, closed=False)
merlons([(33.0, -11.0), (40.0, -11.0)], NH, closed=False)
merlons([(40.0, 3.0), (33.0, 3.0)], NH, closed=False)
merlons([(19.0, 3.0), (-51.0, 3.0)], NH, closed=False)
merlons([(-43.0, -24.0), (19.0, -24.0)], AH, closed=False)
merlons([(33.0, -24.0), (40.0, -24.0)], AH, closed=False)
merlons([(40.0, 16.0), (33.0, 16.0)], AH, closed=False)
merlons([(19.0, 16.0), (-44.0, 16.0)], AH, closed=False)
merlons(FRONT, FH)
merlons([(19.0, -11.0), (19.0, -24.0), (33.0, -24.0), (33.0, -11.0)], XH, closed=False)
merlons([(33.0, 3.0), (33.0, 16.0), (19.0, 16.0), (19.0, 3.0)], XH, closed=False)

# the windows: the clerestory, the aisles', the transept's ends, the west front's portal
BAYS = [-38.0 + 7.5 * k for k in range(8)] + [36.5]
for k in range(9):
    x = -41.75 + 7.5 * k
    DARK.append(spec(x, -11.0, 16.0, 1.4, 4.6, (0, -1), 'pointed'))
    DARK.append(spec(x, 3.0, 16.0, 1.4, 4.6, (0, 1), 'pointed'))
for x in BAYS:
    if not -41.0 < x < -20.5:
        DARK.append(spec(x, -24.0, 6.0, 1.8, 4.4, (0, -1), 'pointed'))
    DARK.append(spec(x, 16.0, 6.0, 1.8, 4.4, (0, 1), 'pointed'))
for y, n in ((-24.0, (0, -1)), (16.0, (0, 1))):
    DARK.append(spec(26.0, y, 8.5, 3.2, 7.0, n, 'pointed'))
    RECESSES.append(spec(26.0, y, 7.8, 4.4, 8.4, n, 'pointed'))
    DARK.append(spec(26.0, y, PZ, 2.4, 4.6, n, 'pointed'))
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
    k = len(TOWERS)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    prism(TUFA, body, 0.0, H)
    for z in stages:
        band(TRIM, body, True, -0.05, 0.3, z - 0.9, z - 0.4)
    for f in sides(body):
        for z in stages:
            for du in (-0.75, 0.75):
                DARK.append(spec(*f.at(f.length / 2 + du, 0.0), z, 1.0, 3.4, f.n, 'pointed'))
            RECESSES.append(spec(*f.at(f.length / 2, 0.0), z - 0.2, 3.6, 4.6, f.n, 'pointed'))
    merlons(body, H)
    for x, y in body:
        cx, cy = x + math.copysign(0.55, mx - x), y + math.copysign(0.55, my - y)
        cylinder(f'turret{k}{x}{y}', M['trim'], 0.75 * S, 4.4 * S, P(cx, cy, H - 1.0), segs=8)
        cylinder(f'turretCap{k}{x}{y}', M['tufa'], 0.85 * S, 2.6 * S, P(cx, cy, H + 3.4), segs=8, r2=0.0)
    cylinder(f'spireDrum{k}', M['trim'], 1.7 * S, 3.0 * S, P(mx, my, H), segs=8)
    cylinder(f'spire{k}', M['tufa'], 1.9 * S, 6.5 * S, P(mx, my, H + 3.0), segs=8, r2=0.0)
    cylinder(f'spireFinial{k}', M['iron'], 0.12 * S, 1.6 * S, P(mx, my, H + 9.3), segs=6)
    TOWERS.append(body)


tower(-53.0, -44.0, 7.0, 16.5, 40.0, (16.0, 23.0, 30.0, 35.5))
tower(-52.0, -43.0, -25.0, -15.5, 40.0, (16.0, 23.0, 30.0, 35.5))
tower(40.0, 49.0, -29.2, -21.4, 31.0, (17.0, 25.0))
tower(40.0, 49.0, 13.2, 21.0, 31.0, (17.0, 25.0))
for y0, y1 in ((-29.2, -21.4), (13.2, 21.0)):
    interlace(along((49.15, y0 + 0.6), (49.15, y1 - 0.6)), 4, 3.0, 8.0, 4.0)
    interlace(along((40.6, y0 - 0.15), (48.4, y0 - 0.15)), 4, 3.0, 8.0, 4.0)

# ------------------------------------------------------------------ the apses at the east end, their interlaced arches in lava
for (cx, cy), r, h in (((40.0, -4.0), 6.5, 18.0), ((40.0, -17.5), 3.4, 12.0), ((40.0, 9.5), 3.4, 12.0)):
    arc = [(cx + r * math.cos(-math.pi / 2 + math.pi * k / 24), cy + r * math.sin(-math.pi / 2 + math.pi * k / 24)) for k in range(25)]
    prism(TUFA, arc, 0.0, h)
    apex = ROOF.verts.new(P(cx, cy, h + 0.25 * r))
    rim = [ROOF.verts.new(P(cx + 1.02 * (x - cx), cy + 1.02 * (y - cy), h)) for x, y in arc]
    for a, b in zip(rim, rim[1:]):
        ROOF.faces.new((a, b, apex))
    m = max(3, round(math.pi * r / 1.5))
    merlons([(cx + r * math.cos(-math.pi / 2 + math.pi * k / m), cy + r * math.sin(-math.pi / 2 + math.pi * k / m)) for k in range(m + 1)], h, closed=False)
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
for du, h in ((-3.6, 2.0), (-1.8, 3.6), (0.0, 4.6), (1.8, 3.6), (3.6, 2.0)):
    RECESSES.append(spec(*f.at(9.25 + du, 0.0), 13.3, 1.2, h, (0, -1), 'pointed'))
for x in (PX0 + 0.1, PX1 - 0.1):
    cylinder(f'porchTurret{x}', M['trim'], 0.75 * S, 16.5 * S, P(x, PF + 0.1, 0.0), segs=8)
    cylinder(f'porchPinnacle{x}', M['tufa'], 0.85 * S, 3.5 * S, P(x, PF + 0.1, 16.5), segs=8, r2=0.0)
cylinder('porchFinial', M['trim'], 0.35 * S, 1.6 * S, P(-30.75, PF - 0.35, 19.5), segs=8, r2=0.05 * S)
for x in (-39.6, -34.15, -27.35, -21.9):
    column(f'porchColumn{x}', M['trim'], (x - CX) * S, (PF - 0.45 - CY) * S, G + PZ * S, 5.7 * S, 0.32 * S, segs=10)
DARK.append(spec(-30.75, PB, PZ, 3.4, 7.2, (0, -1), 'pointed'))
RECESSES.append(spec(-30.75, PB, PZ, 5.0, 9.0, (0, -1), 'pointed'))

# ------------------------------------------------------------------ Fuga's dome over the crossing, the chapel domes along the aisles
DC = (26.0, -4.0)
DCT = ((DC[0] - CX) * S, (DC[1] - CY) * S)
cylinder('drum', M['drum'], 7.0 * S, 7.6 * S, P(*DC, NH), segs=48)
annulus('drumFoot', M['cornice'], 7.3 * S, 6.0 * S, P(*DC, NH).z, P(*DC, NH + 0.8).z, segs=48, center=DCT)
annulus('drumCornice', M['cornice'], 7.5 * S, 6.0 * S, P(*DC, NH + 7.0).z, P(*DC, NH + 7.8).z, segs=48, center=DCT)
for k in range(12):
    a = 2 * math.pi * k / 12
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(DC[0] + 7.05 * math.cos(a), DC[1] + 7.05 * math.sin(a), NH + 3.9)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.5 * S, 0.9 * S, 6.2 * S, 1)))
    finish(f'pilaster{k}', bm, M['cornice'], smooth_sides=False)
    b = a + math.pi / 12
    DARK.append(spec(DC[0] + 7.0 * math.cos(b), DC[1] + 7.0 * math.sin(b), NH + 1.8, 1.4, 3.8, (math.cos(b), math.sin(b)), 'round'))
DOME_Z = NH + 7.82
PROFILE = [(7.1 * math.cos(t), 8.2 * math.sin(t)) for t in [math.acos(1.6 / 7.1) * k / 12 for k in range(13)]]
lathe('dome', M['dome'], [(r * S, z * S) for r, z in PROFILE], P(*DC, DOME_Z), segs=64, smooth=True)
curve_lines('domeRibs', M['cornice'], [[P(DC[0] + (r + 0.12) * math.cos(2 * math.pi * k / 12), DC[1] + (r + 0.12) * math.sin(2 * math.pi * k / 12), DOME_Z + z) for r, z in PROFILE] for k in range(12)], 0.22 * S)
LZ = DOME_Z + PROFILE[-1][1]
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
for z in (11.0, 20.0, 26.5):
    band(TRIM, BT, True, -0.05, 0.3, z - 0.9, z - 0.4)
for f in sides(BT):
    DARK.append(spec(*f.at(f.length / 2, 0.0), 12.0, 1.1, 3.6, f.n, 'pointed'))
    for du in (-0.8, 0.8):
        DARK.append(spec(*f.at(f.length / 2 + du, 0.0), 21.0, 1.1, 4.0, f.n, 'pointed'))
        DARK.append(spec(*f.at(f.length / 2 + du, 0.0), 27.0, 1.1, 3.6, f.n, 'pointed'))
merlons(BT, 32.0)
BELFRY = corners(-74.5, -68.3, -1.1, 3.7)
prism(TUFA, BELFRY, 32.0, 39.0)
for f in sides(BELFRY):
    for du in (-0.75, 0.75):
        DARK.append(spec(*f.at(f.length / 2 + du, 0.0), 33.4, 1.0, 3.8, f.n, 'pointed'))
merlons(BELFRY, 39.0)
for x, y in BELFRY:
    cylinder(f'belfryTurret{x}{y}', M['trim'], 0.7 * S, 4.0 * S, P(x, y, 38.0), segs=8)
    cylinder(f'belfryPinnacle{x}{y}', M['tufa'], 0.8 * S, 3.0 * S, P(x, y, 42.0), segs=8, r2=0.0)
cylinder('belfrySpireDrum', M['trim'], 1.9 * S, 2.6 * S, P(-71.4, 1.3, 39.0), segs=8)
cylinder('belfrySpire', M['tufa'], 2.1 * S, 8.0 * S, P(-71.4, 1.3, 41.6), segs=8, r2=0.0)
cylinder('belfryFinial', M['iron'], 0.12 * S, 1.8 * S, P(-71.4, 1.3, 49.4), segs=6)
for y0, y1 in ((-2.1, -0.3), (2.7, 4.5)):
    Front((-67.3, y0), (-56.3, y0)).outline(TUFA, arched(0.0, 11.0, 19.0, [(5.5, 4.6, 8.5, 6.8)]), 0.0, y0 - y1)
merlons([(-67.3, -2.1), (-56.3, -2.1)], 19.0, closed=False)
merlons([(-56.3, 4.5), (-67.3, 4.5)], 19.0, closed=False)
prism(TERRACE, corners(-67.3, -56.3, -0.3, 2.7), 17.8, 18.6)

PALACE = corners(-80.0, -68.0, -38.0, -2.1)
PH = 17.5
prism(PAL, PALACE, 0.0, PH)
band(CORN, PALACE, True, -0.1, 0.35, PH - 0.8, PH - 0.2)
band(CORN, PALACE, True, -0.1, 0.15, 4.0, 4.3)
band(PAL, PALACE, True, -0.4, 0.0, PH, PH + 1.0)
prism(TERRACE, corners(-79.6, -68.4, -37.6, -2.5), PH, PH + 0.1)
for f in sides(PALACE):
    if not faces_camera(f.n):
        continue
    n = int(f.length / 3.6)
    for j in range(n):
        u = f.length * (j + 0.5) / n
        x, y = f.at(u, 0.0)
        if f.n[0] > 0.5 and abs(y + 20.0) < 3.0:
            continue
        for z in (5.4, 9.6, 13.6):
            WIN.append(spec(x, y, z, 1.3, 2.5, f.n, 'rect'))
        DOORS.append(spec(x, y, 0.0, 1.3, 2.8, f.n, 'round'))
DARK.append(spec(-68.0, -20.0, 0.0, 3.4, 6.2, (1, 0), 'pointed'))
RECESSES.append(spec(-68.0, -20.0, 0.0, 5.0, 7.8, (1, 0), 'pointed'))


# ------------------------------------------------------------------ the piazza's balustrade, its saints, Santa Rosalia
def scan_mesh(folder, cut, height):
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=0.0, height=height * S, z=0.0, mat=M['statueStone'], report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = {'nepomuk': scan_mesh('nepomuk', 0.2, 1.0), 'madonnina': scan_mesh('madonnina', 0.34, 1.0)}
STATUES = []


def statue(figure, x, y, z, height, facing):
    """A statue `height` metres tall standing at (x, y, z), facing `facing` radians (0 along +x)."""
    ob = bpy.data.objects.new(f'statue{len(STATUES)}', FIGURES[figure])
    hq.COL.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height, 4)
    STATUES.append(ob)


# each side of the balustrade, from corner to corner, with its gates (between two saints) as lengths along it
SIDES = [(Front((-54.4, -27.0), (-54.4, -79.0)), [(13.5, 18.1), (34.0, 38.2)]),
         (Front((-54.4, -79.0), (47.5, -92.6)), [(17.76, 22.5), (48.22, 53.06), (76.57, 81.01)]),
         (Front((47.5, -92.6), (47.5, -31.0)), [(20.9, 25.9), (46.2, 50.5)])]
POSTS = [((-54.4, -79.0), -0.75 * math.pi), ((47.5, -92.6), -0.25 * math.pi)]
for f, gates in SIDES:
    facing = math.atan2(f.n[1], f.n[0])
    POSTS += [(f.at(u, 0.0), facing) for gate in gates for u in gate]
    step = f.length / round(f.length / 0.42)
    for k in range(round(f.length / 0.42)):
        u = step * (k + 0.5)
        x, y = f.at(u, 0.0)
        if inside(x, y, 1.2) and not any(u0 - 0.6 < u < u1 + 0.6 for u0, u1 in gates):
            f.piece(BAL, u - step / 2, u + step / 2, -0.28, 0.28, PZ, PZ + 0.35)
            f.piece(BAL, u - 0.1, u + 0.1, -0.1, 0.1, PZ + 0.35, PZ + 1.05)
            f.piece(BAL, u - step / 2, u + step / 2, -0.26, 0.26, PZ + 1.05, PZ + 1.25)
    for u0, u1 in gates:
        if inside(*f.at((u0 + u1) / 2, 0.0), 4.0):
            f.piece(PAVE, u0 + 0.5, u1 - 0.5, 0.0, 1.2, 0.0, PZ * 0.5)
for k, ((x, y), facing) in enumerate(POSTS):
    if inside(x, y, 2.5):
        prism(BAL, corners(x - 0.6, x + 0.6, y - 0.6, y + 0.6), PZ, PZ + 2.1)
        prism(TRIM, corners(x - 0.75, x + 0.75, y - 0.75, y + 0.75), PZ + 2.1, PZ + 2.4)
        statue(('nepomuk', 'madonnina')[k % 2], x, y, PZ + 2.4, 2.6, facing)

# Santa Rosalia on her pedestal inside its railing
RX, RY = -30.0, -55.0
cylinder('rosaliaStep', M['balustrade'], 2.8 * S, 0.4 * S, P(RX, RY, PZ), segs=8)
prism(TRIM, corners(RX - 1.3, RX + 1.3, RY - 1.3, RY + 1.3), PZ + 0.4, PZ + 1.6)
prism(BAL, corners(RX - 0.8, RX + 0.8, RY - 0.8, RY + 0.8), PZ + 1.6, PZ + 6.0)
prism(TRIM, corners(RX - 1.1, RX + 1.1, RY - 1.1, RY + 1.1), PZ + 6.0, PZ + 6.5)
statue('madonnina', RX, RY, PZ + 6.5, 3.2, -math.pi / 2)
RAIL = [(RX + 2.6 * math.cos(math.pi * k / 4 + math.pi / 8), RY + 2.6 * math.sin(math.pi * k / 4 + math.pi / 8)) for k in range(8)]
curve_lines('rosaliaRail', M['iron'], [[P(x, y, PZ + 1.2) for x, y in RAIL + RAIL[:1]]] + [[P(x, y, PZ + 0.4), P(x, y, PZ + 1.25)] for x, y in RAIL], 0.06 * S)


# ------------------------------------------------------------------ palms in their beds, lamps
def palm(name, x, y, h, lean):
    pts = [P(x, y, PZ), P(x + lean * 0.3, y, PZ + h * 0.35), P(x + lean * 0.75, y + lean * 0.1, PZ + h * 0.7), P(x + lean, y + lean * 0.15, PZ + h)]
    tube(name + 'Trunk', M['palm'], pts, 0.26 * S)
    top = pts[-1]
    bm = bmesh.new()
    for kk in range(9):
        a = 2 * math.pi * kk / 9 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for q in range(5):
            t = q / 4
            r = 3.8 * t
            w = 0.65 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12))
            c = Vector((top.x + ca * r * S, top.y + sa * r * S, top.z + (0.9 * t - 2.4 * t * t) * S))
            side = Vector((-sa * w * S, ca * w * S, 0))
            pair = (bm.verts.new(c - side), bm.verts.new(c + side))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


PALMS = [(-46.0, -74.0), (-30.0, -76.0), (-14.0, -79.0), (40.0, -62.0), (40.0, -44.0), (-47.0, -50.0), (-47.0, -33.0), (8.0, -80.0)]
for k, (x, y) in enumerate(PALMS):
    if inside(x, y, 5.0):
        annulus(f'bedKerb{k}', M['balustrade'], 2.0 * S, 1.75 * S, P(x, y, 0.0).z, P(x, y, PZ + 0.35).z, segs=24, center=((x - CX) * S, (y - CY) * S))
        cylinder(f'bed{k}', M['lawn'], 1.8 * S, (PZ + 0.25) * S, P(x, y, 0.0), segs=24)
        palm(f'palm{k}', x, y, rng.uniform(9.0, 12.0), rng.uniform(-0.8, 0.8))
LAMPS = [(-48.0, -40.0), (-48.0, -62.0), (-20.0, -45.0), (4.0, -45.0), (28.0, -45.0), (42.0, -76.0), (-36.0, -72.0), (-4.0, -76.0)]
for k, (x, y) in enumerate(LAMPS):
    if inside(x, y, 3.0):
        cylinder(f'lampPost{k}', M['iron'], 0.12 * S, 4.6 * S, P(x, y, PZ), segs=8)
        cylinder(f'lampFoot{k}', M['iron'], 0.3 * S, 0.8 * S, P(x, y, PZ), segs=8, r2=0.15 * S)
        for a in (0.0, 2.1, 4.2):
            q = P(x + 0.6 * math.cos(a), y + 0.6 * math.sin(a), PZ + 4.2)
            lathe(f'lampGlobe{k}{a}', M['lamp'], [(r * S, z * S) for r, z in ((0.0, 0.0), (0.3, 0.15), (0.32, 0.45), (0.2, 0.7), (0.0, 0.75))], q, segs=12, smooth=True)
            bar(f'lampArm{k}{a}', M['iron'], P(x, y, PZ + 4.0), q, 0.08 * S)

# ------------------------------------------------------------------ the old town's houses round about
BODIES = [bmesh.new() for _ in HOUSE_MATS]
KEEP_CLEAR = [(-59.0, 50.0, -30.0, 21.0), (-67.0, -59.0, -120.0, 120.0), (-56.0, 56.0, 21.5, 28.5), (49.5, 56.5, -120.0, 22.0),
              (-81.0, -56.0, -50.0, 6.0), (-60.0, 50.0, -100.0, -22.0)]


def fits(x0, x1, y0, y1):
    if not all(inside(x, y, 1.5) for x, y in corners(x0, x1, y0, y1)):
        return False
    return not any(x0 < b and x1 > a and y0 < d and y1 > c for a, b, c, d in KEEP_CLEAR)


def house(x0, x1, y0, y1, storeys, k):
    """A town house: ground-floor doors, shuttered windows and balconies above, under a tiled hipped
    roof or a flat terrace behind a parapet."""
    H = 3.5 * storeys + 0.8
    body = corners(x0, x1, y0, y1)
    prism(BODIES[k], body, 0.0, H)
    band(CORN, body, True, -0.1, 0.3, H - 0.6, H - 0.15)
    band(CORN, body, True, -0.1, 0.12, 3.9, 4.2)
    if rng.random() < 0.55:
        hip(ROOF, x0, x1, y0, y1, H, min(x1 - x0, y1 - y0) * 0.22)
    else:
        band(BODIES[k], body, True, -0.35, 0.0, H, H + 0.9)
        prism(TERRACE, corners(x0 + 0.35, x1 - 0.35, y0 + 0.35, y1 - 0.35), H, H + 0.1)
    for f in sides(body):
        if not faces_camera(f.n):
            continue
        n = max(1, int(f.length / 3.2))
        for j in range(n):
            u = f.length * (j + 0.5) / n
            x, y = f.at(u, 0.0)
            DOORS.append(spec(x, y, 0.0, 1.6, 2.9, f.n, 'round'))
            for s in range(1, storeys):
                z = 0.8 + 3.5 * s
                WIN.append(spec(x, y, z, 1.1, 2.2, f.n, 'rect'))
                for side in (-1, 1):
                    SHUT.append(spec(*f.at(u + side * 0.85, 0.0), z, 0.55, 2.2, f.n, 'rect'))
                if s == 1 or rng.random() < 0.3:
                    f.piece(CORN, u - 0.95, u + 0.95, 0.0, 0.75, z - 0.25, z - 0.08)
                    f.piece(IRON, u - 0.95, u + 0.95, 0.68, 0.75, z - 0.08, z + 0.9)


def row(x_from, x_to, y0, y1):
    """Houses side by side along x, from the street end at x_from."""
    way = math.copysign(1.0, x_to - x_from)
    x = x_from
    while (x_to - x) * way > 0:
        w = rng.uniform(8.5, 13.0)
        a, b = sorted((x, x + way * (w - 0.3)))
        if fits(a, b, y0, y1):
            house(a, b, y0, y1, rng.choice((4, 4, 5)), rng.randrange(len(HOUSE_MATS)))
        x += way * w


def column_of_houses(x0, x1, y_from, y_to):
    """Houses one after another along y, from the street end at y_from."""
    way = math.copysign(1.0, y_to - y_from)
    y = y_from
    while (y_to - y) * way > 0:
        d = rng.uniform(9.0, 13.0)
        a, b = sorted((y, y + way * (d - 0.3)))
        if fits(x0, x1, a, b):
            house(x0, x1, a, b, rng.choice((4, 4, 5)), rng.randrange(len(HOUSE_MATS)))
        y += way * d


for y0, y1 in ((29.5, 41.5), (44.5, 56.5), (59.5, 68.0)):
    row(-57.0, 70.0, y0, y1)
for y0 in (7.0, 22.0, 37.0, 52.0):
    row(-68.0, -100.0, y0, y0 + 12.0)
column_of_houses(57.5, 66.0, 20.5, -40.0)
for k, bm in enumerate(BODIES):
    finish(f'houses{k}', bm, HOUSE_MATS[k], smooth_sides=False)

# ------------------------------------------------------------------ everything gathered by material, the windows, the people
finish('cathedralWalls', TUFA, M['tufa'], smooth_sides=False)
finish('trim', TRIM, M['trim'], smooth_sides=False)
finish('terraces', TERRACE, M['terrace'], smooth_sides=False)
finish('palace', PAL, M['palace'], smooth_sides=False)
finish('balustrade', BAL, M['balustrade'], smooth_sides=False)
finish('steps', PAVE, M['paving'], smooth_sides=False)
finish('roofs', ROOF, M['roof'], smooth_sides=False)
finish('cornices', CORN, M['cornice'], smooth_sides=False)
finish('balconies', IRON, M['iron'], smooth_sides=False)
curve_lines('lavaArches', M['lava'], LAVA_LINES, 0.2 * S)
windows('openings', M['dark'], DARK, depth=0.6 * S)
windows('recesses', M['recess'], RECESSES, depth=0.2 * S)
glazed('windows', WIN, M['frame'], glass=M['glass'], depth=0.25 * S)
windows('shutters', M['shutter'], SHUT, depth=0.3 * S)
windows('doors', M['dark'], DOORS, depth=0.4 * S)

SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
k = 0
while k < 44:
    x, y = rng.uniform(-54.0, 47.0), rng.uniform(-92.0, -26.0)
    if not in_polygon(x, y, PIAZZA) or not inside(x, y, 3.0) or math.hypot(x - RX, y - RY) < 3.5 or any(math.hypot(x - px, y - py) < 2.6 for px, py in PALMS):
        continue
    if -41.0 < x < -20.5 and y > -31.0:
        continue
    person(f'p{k}', (x - CX) * S, (y - CY) * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=G + PZ * S)
    k += 1
for j, (x, y) in enumerate(((-63.0, -30.0), (-62.0, -12.0), (-64.0, 12.0), (-61.0, 30.0), (0.0, 24.5), (20.0, 25.0), (-30.0, 25.5), (53.0, -10.0), (52.5, 8.0), (-63.0, -50.0))):
    if inside(x, y, 3.0):
        person(f'q{j}', (x - CX) * S, (y - CY) * S, rng.random() * 6.28, SHIRTS[j % 5], scale=PS, z=G + 0.06 * S)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('palermo')
