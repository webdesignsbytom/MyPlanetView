# Place Stanislas in the high-quality look (hq.py), laid out in metres with north up: Nancy's royal
# square of pale limestone with its dark diagonal bands; Stanislas on his tall pedestal in the middle,
# facing north (the scanned St John of Nepomuk in _sources/nepomuk/, CC0, in bronze, standing in for
# Jacquot's statue); the Hôtel de Ville along the south side, its rusticated arches, the first floor's
# gilded balconies, the giant pilasters and pediment of its middle with the gilded arms, the balustrade
# of urns and the slate roofs; the Opéra and the Hôtel de la Reine on the east, the Musée des Beaux-Arts
# and the Pavillon Jacquet on the west, in the same elevation; the low pavilions along the north, kept
# low so the Arc Héré shows beyond them at the end of the rue Héré (drawn nearer), its gilded Fame on
# top (the scanned Madonnina in _sources/madonnina/, UBICA.srl, CC BY 4.0); Jean Lamour's gilded
# wrought-iron grilles at the corners and across the streets, the fountains of Neptune and Amphitrite
# in the north corners (their lead figures the Nepomuk scan again) with the Pépinière's lawns behind;
# the town's streets and slate-roofed houses round about, the lime trees of the Place de la Carrière,
# and people.
# Run: blender -b --factory-startup -P place-stanislas.py -- place-stanislas-1024.png 1024 place-stanislas.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1755)
S = 0.0125              # metres to the tile's units
OY = 10.0               # the plan's middle, north of the statue, so the Arc Héré fits
TURN = 123.0            # seen from the north-north-west, across the square to the Hôtel de Ville
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale

M['stone'] = cavity(material('nancyStone', '#ecdfc0', 0.62, vary='#dfd0ae', vary_scale=22, bump=0.1, bump_scale=160), 0.02, 0.45)
M['relief'] = cavity(material('nancyRelief', '#f3e9cf', 0.58, vary='#e7dabc', vary_scale=22, bump=0.08, bump_scale=160), 0.015, 0.5)
M['rustic'] = cavity(banded(material('nancyRustic', '#e4d5b3', 0.66, vary='#d8c8a5', vary_scale=22, bump=0.1, bump_scale=160), 'Z', 0.314 / (0.9 * S), strength=0.6), 0.02, 0.45)
M['frame'] = material('nancyFrame', '#f7f0de', 0.5)
M['glass'] = material('nancyGlass', '#2c3743', 0.22, vary='#394553', vary_scale=30)
M['slate'] = cavity(banded(material('nancySlate', '#5d646d', 0.5, vary='#535a63', vary_scale=14, metallic=0.15), 'Z', 0.314 / (0.45 * S), strength=0.35), 0.02, 0.6)
M['gold'] = material('lamourGold', '#e3ae36', 0.28, vary='#f2c65c', vary_scale=40, metallic=0.9)
M['iron'] = material('lamourIron', '#1b1d21', 0.45, metallic=0.5)
M['bronze'] = material('stanislasBronze', '#4a5245', 0.45, vary='#59614f', vary_scale=20, metallic=0.6)
M['lead'] = material('fountainLead', '#6c7273', 0.5, vary='#7a8081', vary_scale=20, metallic=0.4)
M['paving'] = ashlar('stanPaving', '#e7dcc4', '#d2c6ab', '#eee5d1', 1.6, 1.6, S, rough=0.75)
M['band'] = material('stanBand', '#5f5e5c', 0.8, vary='#555452', vary_scale=40, bump=0.1, bump_scale=300)
M['setts'] = material('nancySetts', '#9a948c', 0.85, vary='#8c867e', vary_scale=40, bump=0.2, bump_scale=500)
M['asphalt'] = material('nancyAsphalt', '#5a5b5e', 0.9, vary='#525356', vary_scale=40)
M['gravel'] = material('carriereGravel', '#cdbf9f', 0.92, vary='#c0b190', vary_scale=60, bump=0.3, bump_scale=600)
M['rock'] = material('fountainRock', '#8e8677', 0.9, vary='#7a7264', vary_scale=20, bump=0.5, bump_scale=120)
HOUSE_COLOURS = ['#e9dcc0', '#e3d3b4', '#d8c7a6', '#efe6d2', '#d9d2c4', '#e6d0ad']
HOUSE_MATS = [cavity(material(f'nancyHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=300), 0.02, 0.5) for k, c in enumerate(HOUSE_COLOURS)]


def P(x, y, z):
    return Vector((x * S, (y - OY) * S, G + z * S))


def plan(pts):
    return [(x * S, (y - OY) * S) for x, y in pts]


def rad(x, y):
    return math.hypot(x, y - OY)


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def corners(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def solid(name, mat, pts, z0, z1):
    bm = bmesh.new()
    prism(bm, pts, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def rib(bm, pts, t):
    """Square bars of side t metres joining points (x, y, z) in metres: iron scrolls, arches, rails."""
    for p0, p1 in zip(pts, pts[1:]):
        a, b = P(*p0), P(*p1)
        d = b - a
        up = 'X' if abs(d.normalized().y) > 0.9 else 'Y'
        rot = d.normalized().to_track_quat('Z', up).to_matrix().to_4x4()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ rot @ Matrix.Diagonal((t * S, t * S, d.length + t * S, 1)))


def turned(bm, profile, base, segs=10):
    """A small solid of revolution (an urn, a lantern) from (radius, height) metres, into bm."""
    rings = [[bm.verts.new(base + Vector((r * S * math.cos(2 * math.pi * k / segs), r * S * math.sin(2 * math.pi * k / segs), z * S))) for k in range(segs)] for r, z in profile]
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


URN = [(0.36, 0.0), (0.36, 0.16), (0.2, 0.26), (0.46, 0.62), (0.5, 0.86), (0.3, 1.14), (0.38, 1.24), (0.16, 1.44), (0.06, 1.66)]
LANTERN = [(0.12, 0.0), (0.45, 0.25), (0.5, 0.9), (0.62, 1.05), (0.2, 1.5), (0.06, 1.9)]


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


BEFORE = set(bpy.data.objects)
STONE, REL, RUS, BAL = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
GOLD, IRON, URNS = bmesh.new(), bmesh.new(), bmesh.new()
WIN, ARCHED = [], []
BAY = 4.4

# ------------------------------------------------------------------ the ground: the town's setts, the square's limestone and its bands
C_NE, NICHE = (48.0, 39.0), 14.0         # the north-east corner's niche of grilles, round the fountain


def niche_arc(sx, a0, a1, n=12):
    return [(sx * (C_NE[0] + NICHE * math.cos(math.radians(a0 + (a1 - a0) * k / n))), C_NE[1] + NICHE * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


SQUARE = [(-52.0, -53.0), (52.0, -53.0), (62.0, -45.0)] + niche_arc(1, 0.0, 90.0) + niche_arc(-1, 90.0, 0.0) + [(-62.0, -45.0)]
slab('square', M['paving'], plan(SQUARE), G - 0.001, G + 0.0018, margin=0.01)
slab('rueHere', M['paving'], plan(corners(-9.0, 9.0, 52.0, 93.0)), G - 0.001, G + 0.0018, margin=0.01)
annulus('bandRing', M['band'], 15.0 * S, 12.6 * S, G - 0.001, G + 0.0024, segs=96, center=(0.0, -OY * S))
for k, (x, y) in enumerate(((47.0, 37.0), (-47.0, 37.0), (53.0, -46.0), (-53.0, -46.0))):
    a = math.atan2(y, x)
    d = math.hypot(x, y)
    cs, sn = math.cos(a), math.sin(a)
    pts = [(r * cs - w * sn, r * sn + w * cs) for r, w in ((14.0, -1.3), (d, -1.3), (d, 1.3), (14.0, 1.3))]
    slab(f'band{k}', M['band'], plan(pts), G - 0.001, G + 0.0024, margin=0.01)
# the carriageways of the streets round about
# the town's setts, the streets round about, the Pépinière's lawns behind the north-east grille, a garden behind
# the north-west one, the Carrière's gravel: all one piece with the base, running out over the edge
STREETS = [corners(64.0, 140.0, -3.5, 3.5), corners(-140.0, -64.0, -3.5, 3.5), corners(-140.0, 140.0, -84.0, -78.0),
           corners(88.0, 94.0, -84.0, 40.0), corners(-94.0, -88.0, -84.0, 40.0), corners(62.0, 140.0, 40.0, 44.0)]
LAWNS = [[(26.0, 62.0), (48.0, 62.0)] + niche_arc(1, 90.0, 0.0) + [(62.0, 44.0), (150.0, 44.0), (150.0, 160.0), (26.0, 160.0)],
         [(-48.0, 62.0), (-86.0, 62.0), (-86.0, 39.0)] + niche_arc(-1, 0.0, 90.0)]
CARRIERE = corners(-26.0, 26.0, 93.0, 160.0)


def inside(px, py, poly):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def town_pick(z, nz, x, y):
    mx, my = x / S, y / S + OY
    if any(inside(mx, my, p) for p in STREETS):
        return 1
    if any(inside(mx, my, p) for p in LAWNS):
        return 2
    return 3 if inside(mx, my, CARRIERE) else 0


ground_tile(lambda x, y: 0.0014, [M['setts'], M['asphalt'], M['lawn'], M['gravel']], town_pick, rings=320, segs=900)


# ------------------------------------------------------------------ the square's one elevation
def balustrade(f, u0, u1, p, z):
    f.piece(REL, u0, u1, p + 0.1, p + 0.9, z, z + 0.2)
    n = max(1, int((u1 - u0) / 0.6))
    for k in range(n):
        q = f.at(u0 + (u1 - u0) * (k + 0.5) / n, p + 0.5)
        bmesh.ops.create_cone(BAL, cap_ends=True, segments=6, radius1=0.2 * S, radius2=0.13 * S, depth=0.85 * S, matrix=Matrix.Translation(P(q[0], q[1], z + 0.62)))
    f.piece(REL, u0, u1, p + 0.05, p + 0.95, z + 1.05, z + 1.3)
    m = max(1, round((u1 - u0) / (2 * BAY)))
    for k in range(m + 1):
        u = u0 + (u1 - u0) * k / m
        f.piece(REL, u - 0.5, u + 0.5, p, p + 1.0, z, z + 1.5)
        q = f.at(u, p + 0.5)
        turned(URNS, URN, P(q[0], q[1], z + 1.5))


def pediment(f, u0, u1, p, z):
    um, half = (u0 + u1) / 2, (u1 - u0) / 2 + 0.35
    rise = half * 0.34
    tri = [(um - half, z), (um + half, z), (um, z + rise)]
    add_prism(STONE, [STONE.verts.new(P(*f.at(u, p + 0.9), zz)) for u, zz in tri], [STONE.verts.new(P(*f.at(u, p - 5.0), zz)) for u, zz in tri])
    f.piece(GOLD, um - 1.5, um + 1.5, p + 0.85, p + 1.1, z + 0.6, z + rise * 0.78)        # the gilded arms
    for u, zz in ((um - half, z), (um + half, z), (um, z + rise)):
        f.piece(REL, u - 0.5, u + 0.5, p, p + 1.0, zz, zz + 0.8)
        q = f.at(u, p + 0.5)
        turned(URNS, URN, P(q[0], q[1], zz + 0.8))


def elevation(f, sections, low=False):
    """The square's elevation on front f, in sections (u0, u1, stepped forward p, pilasters, pediment):
    a rusticated ground floor of arches, and over the tall ones a first floor of tall windows on
    gilded balconies and a second of square ones; the entablature, cornice and balustrade of urns."""
    zr = 6.0 if low else 7.0           # the rusticated floor's top
    ze = 6.0 if low else 16.8          # the entablature's foot
    for u0, u1, p, pilasters, pedimented in sections:
        if p:
            f.piece(STONE, u0, u1, -0.01, p, 0.0, ze + 2.0)
        f.piece(RUS, u0, u1, p - 0.01, p + 0.3, 0.0, zr)
        if not low:
            f.piece(REL, u0, u1, p, p + 0.55, zr, zr + 0.55)
        f.piece(REL, u0, u1, p, p + 0.35, ze, ze + 1.2)
        f.piece(REL, u0 - 0.35, u1 + 0.35, p - 0.2, p + 1.0, ze + 1.2, ze + 2.0)
        bays = max(1, round((u1 - u0) / BAY))
        w = (u1 - u0) / bays
        for k in range(bays):
            u = u0 + w * (k + 0.5)
            q = f.at(u, p + 0.3)
            ARCHED.append(spec(q[0], q[1], 0.9, 2.2, 4.4, f.n, 'round'))
            if not low:
                q = f.at(u, p)
                WIN.append(spec(q[0], q[1], 8.3, 2.0, 4.2, f.n))
                WIN.append(spec(q[0], q[1], 13.7, 1.8, 2.4, f.n))
                f.piece(REL, u - 1.4, u + 1.4, p, p + 0.75, 7.9, 8.15)
                f.piece(GOLD, u - 1.3, u + 1.3, p + 0.58, p + 0.7, 8.95, 9.12)
                for j in range(9):
                    f.piece(GOLD, u - 1.24 + 0.31 * j - 0.04, u - 1.24 + 0.31 * j + 0.04, p + 0.6, p + 0.68, 8.15, 8.95)
                f.piece(REL, u - 1.3, u + 1.3, p, p + 0.3, 12.75, 13.05)
        if pilasters:
            for k in range(bays + 1):
                u = u0 + w * k
                f.piece(REL, u - 0.45, u + 0.45, p, p + 0.3, zr + 0.55, ze)
                f.piece(REL, u - 0.6, u + 0.6, p, p + 0.42, ze - 0.55, ze)
        if pedimented:
            pediment(f, u0, u1, p, ze + 2.0)
        else:
            balustrade(f, u0, u1, p, ze + 2.0)


def plain_windows(f, zs, step=4.4, arched=False):
    """The plainer windows of a side street's front: rows at heights zs."""
    rows = ARCHED if arched else WIN
    shape = 'round' if arched else 'rect'
    n = max(1, int(f.length / step))
    for k in range(n):
        q = f.at(f.length * (k + 0.5) / n, 0.0)
        for z, h in zs:
            rows.append(spec(q[0], q[1], z, 1.8, h, f.n, shape))


TALL_ROWS = ((1.2, 3.6), (8.3, 3.8), (13.7, 2.4))

# the Hôtel de Ville along the south side
solid('hotelDeVille', M['stone'], corners(-52.0, 52.0, -74.0, -53.0), 0.0, 18.8)
elevation(Front((52.0, -53.0), (-52.0, -53.0)), ((0.0, 13.2, 0.4, False, False), (13.2, 41.0, 0.0, False, False), (41.0, 63.0, 0.9, True, True),
                                                  (63.0, 90.8, 0.0, False, False), (90.8, 104.0, 0.4, False, False)))
plain_windows(Front((-52.0, -53.0), (-52.0, -74.0)), TALL_ROWS)
hip_roof('hotelDeVilleRoof', M['slate'], 0.0, (-63.5 - OY) * S, G + 18.8 * S, 101.0 * S, 18.0 * S, 6.5 * S, over=0.004)
for x in (-40.0, -24.0, -8.0, 8.0, 24.0, 40.0):
    solid(f'chimney{x}', M['stone'], corners(x - 0.8, x + 0.8, -66.0, -64.0), 18.0, 25.5)

# the four pavilions on the east and west, the Opéra and the Hôtel de la Reine, the Musée and the Pavillon Jacquet
for sx in (1, -1):
    for y0, y1 in ((-45.0, -8.0), (8.0, 39.0)):
        x0, x1 = sorted((62.0 * sx, 86.0 * sx))
        solid(f'pavilion{sx}{y0}', M['stone'], corners(x0, x1, y0, y1), 0.0, 18.8)
        L = y1 - y0
        front = Front((62.0 * sx, y1), (62.0 * sx, y0)) if sx > 0 else Front((-62.0, y0), (-62.0, y1))
        elevation(front, ((0.0, 8.8, 0.4, False, False), (8.8, L - 8.8, 0.0, True, False), (L - 8.8, L, 0.4, False, False)))
        plain_windows(Front((x1, y1), (x0, y1)), TALL_ROWS)
        if sx < 0:
            plain_windows(Front((-86.0, y1), (-86.0, y0)), TALL_ROWS)
        hip_roof(f'pavilionRoof{sx}{y0}', M['slate'], 74.0 * sx * S, ((y0 + y1) / 2 - OY) * S, G + 18.8 * S, 21.0 * S, (L - 3.0) * S, 6.0 * S, over=0.004)

# the low pavilions along the north side, either side of the rue Héré
for sx in (1, -1):
    x0, x1 = sorted((12.0 * sx, 48.0 * sx))
    solid(f'lowPavilion{sx}', M['stone'], corners(x0, x1, 53.0, 62.0), 0.0, 8.0)
    elevation(Front((x0, 53.0), (x1, 53.0)), ((0.0, 36.0, 0.0, False, False),), low=True)
    plain_windows(Front((x1, 62.0), (x0, 62.0)), ((0.9, 4.0),), arched=True)
    hip_roof(f'lowRoof{sx}', M['slate'], (x0 + x1) / 2 * S, (57.5 - OY) * S, G + 8.0 * S, 34.0 * S, 7.0 * S, 2.6 * S, over=0.004)

# the rue Héré's even fronts, up to the arch
for sx in (1, -1):
    x0, x1 = sorted((9.0 * sx, 26.0 * sx))
    solid(f'hereRow{sx}', M['stone'], corners(x0, x1, 63.0, 85.0), 0.0, 13.6)
    f = Front((9.0 * sx, 85.0), (9.0 * sx, 63.0)) if sx > 0 else Front((-9.0, 63.0), (-9.0, 85.0))
    plain_windows(f, ((1.2, 3.4), (5.4, 3.0), (9.6, 2.6)), step=3.7)
    f.piece(REL, 0.0, 22.0, 0.0, 0.5, 4.4, 4.8)
    f.piece(REL, -0.2, 22.2, -0.2, 0.8, 13.0, 13.6)
    plain_windows(Front((x1, 85.0), (x0, 85.0)), ((1.2, 3.4), (5.4, 3.0), (9.6, 2.6)), step=3.7)
    hip_roof(f'hereRoof{sx}', M['slate'], (x0 + x1) / 2 * S, (74.0 - OY) * S, G + 13.6 * S, 15.6 * S, 20.6 * S, 5.0 * S, over=0.004)

# ------------------------------------------------------------------ the Arc Héré: three arches, coupled columns, the attic, Fame
AY0, AY1 = 86.0, 93.0
for x0, x1 in ((-13.0, -9.6), (-6.4, -3.2), (3.2, 6.4), (9.6, 13.0)):
    solid(f'arcPier{x0}', M['stone'], corners(x0, x1, AY0, AY1), 0.0, 15.0)
for x0, x1, spring in ((-9.6, -6.4, 5.4), (-3.2, 3.2, 7.6), (6.4, 9.6, 5.4)):
    half = (x1 - x0) / 2
    arcade_path(f'arcHere{x0}', M['stone'], [(x0 * S, (AY0 - OY) * S), (x1 * S, (AY0 - OY) * S)], (AY1 - AY0) * S, G + spring * S, (15.0 - spring) * S, half * S)
solid('arcEntablature', M['relief'], corners(-13.6, 13.6, AY0 - 0.7, AY1 + 0.7), 15.0, 16.4)
solid('arcAttic', M['stone'], corners(-10.5, 10.5, AY0 + 0.2, AY1 - 0.2), 16.4, 19.6)
solid('arcAtticCornice', M['relief'], corners(-11.0, 11.0, AY0 - 0.1, AY1 + 0.1), 19.2, 19.7)
for y in (AY0 - 0.6, AY1 + 0.6):
    for x in (-5.8, -3.8, 3.8, 5.8):
        solid(f'arcPedestal{x}{y}', M['relief'], corners(x - 0.75, x + 0.75, y - 0.75, y + 0.75), 0.0, 2.2)
        column(f'arcColumn{x}{y}', M['relief'], x * S, (y - OY) * S, G + 2.2 * S, 12.8 * S, 0.48 * S)
    for x in (-11.3, 11.3):
        solid(f'arcCorner{x}{y}', M['relief'], corners(x - 0.6, x + 0.6, y - 0.3, y + 0.3), 0.0, 15.0)
Front((10.5, AY1 - 0.2), (-10.5, AY1 - 0.2)).piece(GOLD, 8.5, 12.5, 0.0, 0.25, 17.0, 19.0)     # the gilded medallions on the attic
Front((-10.5, AY0 + 0.2), (10.5, AY0 + 0.2)).piece(GOLD, 8.5, 12.5, 0.0, 0.25, 17.0, 19.0)
cylinder('fameGlobe', M['gold'], 0.9 * S, 1.2 * S, P(0.0, (AY0 + AY1) / 2, 19.7), segs=24, r2=0.6 * S)
fame = import_model('madonnina', 'fameSource')
stand_sourced(fame, cut=0.34, turn=0.0, height=4.6 * S, z=0.0, mat=M['gold'], report=False)
fame.matrix_world = Matrix.Translation(P(0.0, (AY0 + AY1) / 2, 20.9))

# ------------------------------------------------------------------ Stanislas on his pedestal
solid('statueStep0', M['relief'], corners(-5.2, 5.2, -5.2, 5.2), 0.0, 0.5)
solid('statueStep1', M['relief'], corners(-4.4, 4.4, -4.4, 4.4), 0.5, 1.0)
solid('statuePlinth', M['relief'], corners(-2.7, 2.7, -3.2, 3.2), 1.0, 1.7)
solid('statuePedestal', M['stone'], corners(-2.2, 2.2, -2.7, 2.7), 1.7, 6.0)
solid('statueCornice', M['relief'], corners(-2.6, 2.6, -3.1, 3.1), 6.0, 6.6)
for sy in (-1, 1):
    Front((-1.2 * sy, 2.7 * sy), (1.2 * sy, 2.7 * sy)).piece(GOLD, 0.0, 2.4, -0.02, 0.15, 3.0, 4.6)   # the inscriptions' gilded plaques


def scan_mesh(folder, cut, height, mat):
    """A scanned figure cut from its base, stood `height` metres tall at the origin, as a mesh copies share."""
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=0.0, height=height * S, z=0.0, mat=mat, report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


def place(name, me, x, y, z, facing):
    """A copy of a scanned figure at (x, y, z) metres, facing the compass angle `facing` (degrees, 90 north)."""
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(math.radians(facing + 90.0), 4, 'Z')
    return ob


place('stanislas', scan_mesh('nepomuk', 0.2, 4.6, M['bronze']), 0.0, 0.0, 6.6, 90.0)

# ------------------------------------------------------------------ the fountains of Neptune and Amphitrite
LEAD = scan_mesh('nepomuk', 0.2, 3.6, M['lead'])
ROCKS = bmesh.new()
for sx in (1, -1):
    ux, uy = sx * math.cos(math.radians(45.0)), math.sin(math.radians(45.0))
    cx, cy = sx * C_NE[0] + 8.0 * ux, C_NE[1] + 8.0 * uy
    annulus(f'basin{sx}', M['relief'], 5.6 * S, 5.0 * S, G - 0.001, G + 0.9 * S, segs=64, center=(cx * S, (cy - OY) * S))
    cylinder(f'basinWater{sx}', M['water'], 5.05 * S, 0.6 * S, P(cx, cy, 0.0), segs=64)
    rx, ry = cx + 2.6 * ux, cy + 2.6 * uy
    for du, dv, r, z in ((0.0, 0.0, 2.0, 0.8), (-1.6, 0.6, 1.4, 0.4), (1.6, 0.6, 1.4, 0.4), (0.4, -0.6, 1.3, 2.0), (-1.0, -1.0, 1.0, 0.5)):
        # du along the grille, dv out towards the corner
        bmesh.ops.create_icosphere(ROCKS, subdivisions=2, radius=r * S, matrix=Matrix.Translation(P(rx - du * uy + dv * ux, ry + du * ux + dv * uy, z)) @ Matrix.Diagonal((1.0, 1.0, 0.8, 1)))
    place(f'seaGod{sx}', LEAD, rx, ry, 2.6, math.degrees(math.atan2(-uy, -ux)))
    for k in range(3):
        cylinder(f'jet{sx}{k}', M['water'], 0.18 * S, 1.4 * S, P(cx - 1.2 * ux - (k - 1) * 1.6 * uy, cy - 1.2 * uy + (k - 1) * 1.6 * ux, 0.5), segs=8, r2=0.05 * S)
finish('rocks', ROCKS, M['rock'], smooth_all=True)


# ------------------------------------------------------------------ Jean Lamour's gilded grilles and gates
def grille(pts, heights, crowned):
    """Gilded wrought iron along pts (metres): a gilded pier at each point and between them a screen of
    iron bars under a gilded frieze of rings, crowned by a gilded arch with scrolls at its feet; the
    bays in `crowned` taller, with a cartouche and a lantern on top."""
    for k, ((a, b), h) in enumerate(zip(zip(pts, pts[1:]), heights)):
        f = Front(a, b)
        L = f.length
        f.piece(GOLD, 0.0, L, -0.1, 0.1, 0.0, 0.3)
        f.piece(GOLD, 0.0, L, -0.08, 0.08, h - 1.7, h - 1.45)
        f.piece(GOLD, 0.0, L, -0.08, 0.08, h - 0.28, h)
        n = max(2, int(L / 0.75))
        for j in range(1, n):
            f.piece(IRON, L * j / n - 0.05, L * j / n + 0.05, -0.05, 0.05, 0.3, h - 1.7)
        for j in range(max(1, int(L / 1.1))):
            uc = L * (j + 0.5) / max(1, int(L / 1.1))
            rib(GOLD, [(*f.at(uc + 0.42 * math.cos(2 * math.pi * i / 10), 0.0), h - 0.86 + 0.42 * math.sin(2 * math.pi * i / 10)) for i in range(11)], 0.11)
        rise = min(L * 0.42, 2.6) + (1.4 if k in crowned else 0.0)
        rib(GOLD, [(*f.at(L / 2 - L / 2 * math.cos(math.pi * i / 14), 0.0), h + rise * math.sin(math.pi * i / 14)) for i in range(15)], 0.2)
        for uc in (0.75, L - 0.75):
            rib(GOLD, [(*f.at(uc + 0.5 * math.cos(2 * math.pi * i / 10), 0.0), h + 0.55 + 0.5 * math.sin(2 * math.pi * i / 10)) for i in range(11)], 0.12)
        for j in range(1, 6):
            uu = L * j / 6
            top = h + rise * math.sin(math.pi * uu / L) - 0.1
            f.piece(GOLD, uu - 0.05, uu + 0.05, -0.05, 0.05, h, top)
        if k in crowned:
            f.piece(GOLD, L / 2 - 0.9, L / 2 + 0.9, -0.12, 0.12, h + rise - 0.2, h + rise + 1.5)
            q = f.at(L / 2, 0.0)
            turned(GOLD, LANTERN, P(q[0], q[1], h + rise + 1.5))
    for k, (x, y) in enumerate(pts):
        h = max(heights[max(0, k - 1)], heights[min(len(heights) - 1, k)]) + 0.6
        prism(GOLD, corners(x - 0.32, x + 0.32, y - 0.32, y + 0.32), 0.0, h)
        turned(GOLD, URN, P(x, y, h))


for sx in (1, -1):
    arc = niche_arc(sx, 0.0, 90.0, n=5)
    grille(arc, [7.0, 7.6, 9.4, 7.6, 7.0], {2})                                                   # round the fountain
    grille([(62.0 * sx, -8.0), (62.0 * sx, -3.0), (62.0 * sx, 3.0), (62.0 * sx, 8.0)], [7.0, 8.6, 7.0], {1})   # across the street
    grille([(52.0 * sx + 10.0 * sx * t, -53.0 + 8.0 * t) for t in (0.0, 0.33, 0.67, 1.0)], [6.8, 8.0, 6.8], {1})   # the south corners

# ------------------------------------------------------------------ the town round about: houses under slate roofs
HB = [bmesh.new() for _ in HOUSE_MATS]
ROOFS, HWIN = bmesh.new(), []


def house(x, y, w, d, storeys, rot, k):
    ca, sa = math.cos(rot), math.sin(rot)

    def at(u, v):
        return x + u * ca - v * sa, y + u * sa + v * ca

    zt = 3.4 * storeys + 0.8
    prism(HB[k], [at(u, v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], -0.5, zt)
    o, rise, ridge = 0.4, d * 0.32, (w - d) / 2 + 0.1
    add_prism(ROOFS, [ROOFS.verts.new(P(*at(u, v), zt - 0.1)) for u, v in ((-w / 2 - o, -d / 2 - o), (w / 2 + o, -d / 2 - o), (w / 2 + o, d / 2 + o), (-w / 2 - o, d / 2 + o))],
              [ROOFS.verts.new(P(*at(u, v), zt + rise)) for u, v in ((-ridge, -0.05), (ridge, -0.05), (ridge, 0.05), (-ridge, 0.05))])
    for (u0, v0), (du, dv), length, (nx, ny) in (((0.0, -d / 2), (1, 0), w, (sa, -ca)), ((0.0, d / 2), (1, 0), w, (-sa, ca)),
                                                 ((-w / 2, 0.0), (0, 1), d, (-ca, -sa)), ((w / 2, 0.0), (0, 1), d, (ca, sa))):
        cols = max(1, int(length / 3.4))
        for c in range(cols):
            off = -length / 2 + length * (c + 0.5) / cols
            px, py = at(u0 + du * off, v0 + dv * off)
            for s in range(storeys):
                HWIN.append(spec(px, py, 1.0 + 3.4 * s, 1.2, 1.9, (nx, ny)))


KEEP_OUT = [(-95.0, 95.0, -86.0, 63.0), (-28.0, 28.0, 62.0, 170.0), (26.0, 170.0, 38.0, 170.0), (-88.0, -26.0, 38.0, 64.0),
            (94.0, 170.0, -5.0, 5.0), (-170.0, -94.0, -5.0, 5.0)]


def fits(x, y, w, d):
    """Whether a house of w x d metres at (x, y) stays on the base and off the square, streets and parks."""
    for u in (-w / 2, 0.0, w / 2):
        for v in (-d / 2, 0.0, d / 2):
            if rad(x + u, y + v) > RC - 1.2:
                return False
            if any(r[0] < x + u < r[1] and r[2] < y + v < r[3] for r in KEEP_OUT):
                return False
    return True


for gx in range(-150, 151, 12):
    for gy in range(-150, 171, 11):
        for w, d in ((11.0, 10.0), (9.0, 8.5), (7.0, 7.0)):
            if fits(gx, gy, w, d):
                house(gx, gy, w, d, rng.choice((3, 4, 4, 5)), math.radians(rng.uniform(-1.0, 1.0)), rng.randrange(len(HOUSE_MATS)))
                break
for k, bm in enumerate(HB):
    finish(f'houses{k}', bm, HOUSE_MATS[k], smooth_sides=False)
finish('houseRoofs', ROOFS, M['slate'], smooth_sides=False)

# ------------------------------------------------------------------ the pieces gathered by material, the windows
finish('stoneWork', STONE, M['stone'], smooth_sides=False)
finish('reliefWork', REL, M['relief'], smooth_sides=False)
finish('rustication', RUS, M['rustic'], smooth_sides=False)
finish('balusters', BAL, M['relief'], smooth_all=True)
finish('urns', URNS, M['relief'], smooth_all=True)
finish('gilding', GOLD, M['gold'], smooth_sides=False)
finish('ironwork', IRON, M['iron'], smooth_sides=False)
glazed('windows', WIN, M['frame'], glass=M['glass'], depth=0.3 * S)
glazed('arches', ARCHED, M['frame'], glass=M['glass'], depth=0.3 * S, bars=False)
glazed('houseWindows', HWIN, M['frame'], glass=M['glass'], depth=0.25 * S)

# ------------------------------------------------------------------ trees: the Carrière's limes, the Pépinière, people on the square
for k, x in enumerate((-19.0, -10.0, 10.0, 19.0)):
    for j, y in enumerate(range(108, 170, 8)):
        if rad(x, y) < RC - 6.0:
            tree(f'lime{k}{j}', x * S, (y - OY) * S, 9.0 * S, 3.4 * S, mat=('leaf', 'leafDark')[(k + j) % 2])
for k, (x, y) in enumerate(((48.0, 80.0), (64.0, 72.0), (78.0, 60.0), (40.0, 96.0), (58.0, 94.0), (82.0, 78.0), (96.0, 58.0), (72.0, 88.0), (36.0, 110.0), (98.0, 70.0), (-76.0, 52.0))):
    if rad(x, y) < RC - 7.0:
        tree(f'parkTree{k}', x * S, (y - OY) * S, 12.0 * S, 5.0 * S, mat=('leaf', 'leafDark')[k % 2])
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
k = 0
while k < 34:
    x, y = rng.uniform(-56.0, 56.0), rng.uniform(-48.0, 48.0)
    if math.hypot(x, y) < 9.0 or math.hypot(abs(x) - 54.0, y - 45.0) < 8.0:
        continue
    person(f'p{k}', x * S, (y - OY) * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=G + 0.0018)
    k += 1
for j, (x, y) in enumerate(((2.0, 70.0), (-3.0, 78.0), (1.0, 98.0), (-2.0, 104.0), (4.0, 112.0))):
    person(f'q{j}', x * S, (y - OY) * S, rng.random() * 6.28, SHIRTS[j % 5], scale=PS, z=G + 0.0018)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('place-stanislas')
