# The Pyramids of Giza in the high-quality look (hq.py, parts.py), laid out in metres, filling the
# tile: Khafre's pyramid on the left, on its higher ground, the smooth pale casing still on its top
# with its broken lower edge; Khufu's, the Great Pyramid, on the right, its flat top and mast, its
# entrance on the north face; Menkaure's in front of Khafre with its two queens' pyramids, small and
# ruined. Every pyramid is built in weathered limestone courses, each course's edge worn unevenly, the
# corners broken back, the stone sandy beige in shifting tones. Before them the Great Sphinx couches
# in its rock-cut enclosure, a lion's body with its paws stretched out east, its head in the nemes with
# its lappets and its face; the Sphinx Temple and Khafre's Valley Temple stand before it, their granite
# piers inside; the causeway runs from the Valley Temple up between the pyramids to Khafre's mortuary
# temple. Rows of mastabas fill the fields between; fallen blocks lie round the pyramids' feet; tracks
# cross the sand with camels and their riders, and visitors everywhere. The pyramids are set far
# closer together than they are, Khufu beside Khafre rather than to its north-east; the people and
# camels half as large again as life.
# Run: blender -b --factory-startup -P pyramids-of-giza.py -- pyramids-of-giza-1024.png 1024 pyramids-of-giza.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mn
import numpy as np

setup(base=False)
rng = random.Random(2560)
OX, OY = 10.0, 28.0
PL = Plan(0.00543, origin=(OX, OY))
S = PL.S
REACH = PL.reach
K = Kit(PL)

STONE = dict(rough=0.85, bump=0.55, bump_scale=220)
MATS_K = {
    'stoneA': cavity(material('gzStoneA', '#b99a70', vary='#a88b63', vary_scale=14, **STONE), 0.012, 0.55),
    'stoneB': cavity(material('gzStoneB', '#b0916a', vary='#9f8360', vary_scale=14, **STONE), 0.012, 0.55),
    'stoneC': cavity(material('gzStoneC', '#c1a37a', vary='#b0946c', vary_scale=14, **STONE), 0.012, 0.55),
    'casing': material('gzCasing', '#d6c29c', 0.6, vary='#cbb68f', vary_scale=30, bump=0.15, bump_scale=300),
    'sphinx': cavity(material('gzSphinx', '#c8a674', 0.85, vary='#b6935f', vary_scale=20, bump=0.6, bump_scale=160), 0.01, 0.6),
    'mastaba': cavity(material('gzMastaba', '#c9b28a', 0.9, vary='#b9a27b', vary_scale=20, bump=0.4, bump_scale=200), 0.01, 0.6),
    'granite': material('gzGranite', '#6f635b', 0.7, vary='#62574f', vary_scale=40),
    'floor': material('gzFloor', '#e3dacb', 0.6),
    'shade': material('gzShade', '#3a3029', 0.9, emission=('#3a3029', 0.15)),
    'wood': material('gzMast', '#6a5848', 0.8),
    'camel': material('gzCamel', '#a97c52', 0.85, vary='#9a6f48', vary_scale=200),
    'robeA': material('gzRobeA', '#efeadf', 0.8), 'robeB': material('gzRobeB', '#2f4f7a', 0.8),
    'robeC': material('gzRobeC', '#3e5c3a', 0.8), 'skin': material('gzSkin', '#7a5236', 0.8),
}


def ss(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def h0(x, y):
    """The plateau: rising to the west, a little uneven."""
    return 9.0 + 9.0 * ss(60.0, -230.0, x) + 0.8 * math.sin(x / 23.0) * math.sin(y / 19.0) + 0.5 * math.sin(x / 7.3 + y / 9.1)


# name, centre, half base, full height, height it stands to now
PYRS = [('khufu', 135.0, 32.0, 115.15, 146.6, 138.5), ('khafre', -118.0, 40.0, 107.65, 143.5, 136.4),
        ('menkaure', -95.0, -130.0, 51.7, 65.5, 61.0), ('queenA', -180.0, -98.0, 22.0, 28.0, 21.0), ('queenB', -170.0, -140.0, 15.0, 18.0, 13.0)]
PADS = {name: h0(cx, cy) for name, cx, cy, _, _, _ in PYRS}
PIT = (16.0, -145.0, 120.0, -92.0)                             # the Sphinx's enclosure
PF = h0(75.0, -118.0) - 9.0
TRACK = [(-205.0, -120.0), (-150.0, -178.0), (-60.0, -205.0), (40.0, -205.0), (140.0, -192.0), (200.0, -130.0)]
PATHS = [[(40.0, -205.0), (60.0, -176.0), (100.0, -168.0), (165.0, -168.0)], [(140.0, -192.0), (172.0, -150.0), (172.0, -96.0)]]

# ------------------------------------------------------------------ the ground: the plateau, the pyramids' pads, the enclosure, tracks
STEP = 0.75
AXIS = np.arange(-REACH - 1.0, REACH + 1.0 + STEP / 2, STEP)
AXX, AXY = AXIS + OX, AXIS + OY
GX, GY = np.meshgrid(AXX, AXY)


def line_dist(px, py, pts):
    best = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.hypot(px - ax - t * dx, py - ay - t * dy)
        best = d if best is None else np.minimum(best, d)
    return best


H = 9.0 + 9.0 * sstep(60.0, -230.0, GX) + 0.8 * np.sin(GX / 23.0) * np.sin(GY / 19.0) + 0.5 * np.sin(GX / 7.3 + GY / 9.1)
ZONE = np.zeros(GX.shape, np.int8)                             # 0 sand, 1 gravel, 2 tracks, 3 bedrock
for name, cx, cy, half, _, _ in PYRS:
    dd = np.maximum(np.abs(GX - cx), np.abs(GY - cy)) - half
    w = 1.0 - sstep(4.0, 18.0, dd)
    H = H * (1.0 - w) + PADS[name] * w
    ZONE[dd < 9.0 + 3.0 * np.sin(GX / 5.0 + GY / 7.0)] = 1
DPIT = np.maximum(np.maximum(PIT[0] - GX, GX - PIT[2]), np.maximum(PIT[1] - GY, GY - PIT[3]))
H = PF + (H - PF) * sstep(-0.5, 2.5, DPIT)
ZONE[DPIT < 3.0] = 3
DTR = np.minimum(line_dist(GX, GY, TRACK), np.minimum(line_dist(GX, GY, PATHS[0]), line_dist(GX, GY, PATHS[1])))
ZONE[(DTR < 2.6) & (ZONE == 0)] = 2
H = 1.0 + (H - 1.0) * (1.0 - sstep(REACH - 14.0, REACH - 2.0, np.hypot(GX - OX, GY - OY)))


def at(X, Y):
    return (min(len(AXIS) - 1, max(0, int(round((Y - AXY[0]) / STEP)))), min(len(AXIS) - 1, max(0, int(round((X - AXX[0]) / STEP)))))


def ground(X, Y):
    fx = min(max((X - AXX[0]) / STEP, 0.0), len(AXIS) - 1.001)
    fy = min(max((Y - AXY[0]) / STEP, 0.0), len(AXIS) - 1.001)
    i, j = int(fx), int(fy)
    a, b = fx - i, fy - j
    return float(H[j, i] * (1 - a) * (1 - b) + H[j, i + 1] * a * (1 - b) + H[j + 1, i] * (1 - a) * b + H[j + 1, i + 1] * a * b)


GROUND_MATS = [material('gzSand', '#e6cfa2', 0.95, vary='#dcc394', vary_scale=60, bump=0.3, bump_scale=600),
               material('gzGravel', '#c9b08a', 0.92, vary='#b9a07c', vary_scale=120, bump=0.5, bump_scale=900),
               material('gzTrack', '#d6bd94', 0.95, vary='#cbb088', vary_scale=120),
               material('gzBedrock', '#b39875', 0.9, vary='#a2875f', vary_scale=40, bump=0.7, bump_scale=300)]


def pick(z, nz, x, y):
    j, i = at(x / S + OX, y / S + OY)
    zone = int(ZONE[j, i])
    return 3 if nz < 0.8 else zone


land = ground_tile(lambda x, y: ground(x / S + OX, y / S + OY) * S, GROUND_MATS, pick, rings=340, segs=1100)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the pyramids, course by course, their edges worn, their corners broken
SIDES = ((1, 0, 0, -1), (0, 1, 1, 0), (-1, 0, 0, 1), (0, -1, -1, 0))   # along each side, its outward normal: south, east, north, west


def courses(cx, cy, half, height, top, z0, h_lo, h_hi, erode, seed, steps=0):
    """The core from z0 up to `top`, course on course, each a slab a little smaller than the one under
    it, its outline worn back unevenly and its corners broken; `steps` (a count) makes a stepped
    pyramid of so many great steps instead."""
    r = random.Random(seed)
    slope = half / height
    z = 0.0
    while z < top - 0.4:
        h = (top / steps) if steps else min(r.uniform(h_lo, h_hi) * (1.0 - 0.35 * z / height), top - z)
        s = half - slope * (z + h) + 0.15
        wear = erode * (1.0 + 1.5 * ss(0.6 * top, top, z))       # ruined higher up
        n = max(2, int(2.0 * s / r.uniform(3.0, 5.0)))
        pts = []
        for ux, uy, nx, ny in SIDES:
            x0, y0 = cx - ux * s + nx * s, cy - uy * s + ny * s
            for k in range(n):
                t = (k + (r.uniform(-0.4, 0.4) if k else 0.0)) / n
                px, py = x0 + ux * 2.0 * s * t, y0 + uy * 2.0 * s * t
                e = wear * (0.2 + 0.35 * (1.0 + mn.noise(Vector((t * s / 6.0, z / 4.0, seed * 0.37)))))
                dc = min(t, 1.0 - t) * 2.0 * s
                if dc < 8.0:
                    e += wear * r.uniform(0.5, 3.0) * (1.0 - dc / 8.0)
                e = min(e, 0.45 * s)
                if k == 0:
                    pts.append((px + (ux - nx) * e * 0.7, py + (uy - ny) * e * 0.7))
                else:
                    pts.append((px - nx * e, py - ny * e))
        role = r.choice(('stoneA', 'stoneA', 'stoneA', 'stoneB', 'stoneC'))
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(x, y, z0 + z + h)) for x, y in pts], [bm.verts.new(PL.p(x, y, z0 + z - 0.3)) for x, y in pts])
        z += h


def casing_cap(cx, cy, half, height, top, zc, z0):
    """Khafre's casing on its top: the smooth faces from its lower edge, ragged where the stone has been
    stripped, to the cut top, standing a little proud of the courses under them."""
    bm = K.bm('casing')
    hc = half + 0.45
    cols = []
    for f, (ux, uy, nx, ny) in enumerate(SIDES):
        for k in range(24):
            u = -1.0 + 2.0 * k / 24
            par = (f + (u + 1.0) / 2.0) / 4.0 * 2.0 * math.pi
            zl = zc + 3.5 * math.sin(3.0 * par + 1.0) + 2.0 * math.sin(7.0 * par + 2.0) + 1.2 * math.sin(13.0 * par)
            col = []
            for j in range(9):
                z = zl + (top - zl) * j / 8
                s = hc * (1.0 - z / height)
                col.append(bm.verts.new(PL.p(cx + nx * s + ux * u * s, cy + ny * s + uy * u * s, z0 + z)))
            cols.append(col)
    apex = bm.verts.new(PL.p(cx, cy, z0 + height))
    for a, b in zip(cols, cols[1:] + cols[:1]):
        for j in range(8):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
        bm.faces.new((a[-1], b[-1], apex))


Z0 = {}
for name, cx, cy, half, height, top in PYRS:
    z0 = PADS[name]
    Z0[name] = z0
    if name == 'queenB':
        courses(cx, cy, half, height, top, z0, 0.0, 0.0, 1.6, 71, steps=4)
    else:
        big = half > 100.0
        courses(cx, cy, half, height, top, z0, 1.9 if big else 1.4, 3.2 if big else 2.4, 0.9 if big else 1.2, len(name) * 31 + int(half))
KH = PYRS[1]
casing_cap(KH[1], KH[2], KH[3], KH[4], KH[5], 105.0, Z0['khafre'])
KU = PYRS[0]
zt = Z0['khufu'] + KU[5]
K.box('wood', KU[1] - 0.3, KU[2] - 0.3, KU[1] + 0.3, KU[2] + 0.3, zt, zt + 9.0)        # the mast marking its old height
for dz in (2.0, 5.0):
    K.box('wood', KU[1] - 0.2, KU[2] - 1.2, KU[1] + 0.2, KU[2] + 1.2, zt + dz, zt + dz + 0.3)
ye = KU[2] + KU[3] - KU[3] / KU[4] * 17.0                                                  # Khufu's entrance, on its north face
K.relief('casing', KU[1] + 7.0, ye, 0.0, 1.0, -3.0, 1.2, [(-4.0, Z0['khufu'] + 15.0), (4.0, Z0['khufu'] + 15.0), (0.0, Z0['khufu'] + 20.0)])
K.opening('shade', KU[1] + 7.0, ye + 1.2, Z0['khufu'] + 15.2, 2.2, 2.4, 0.0, 1.0, 'rect', 0.5)

# ------------------------------------------------------------------ fallen blocks round the pyramids' feet
for name, cx, cy, half, _, _ in PYRS[:3]:
    for _ in range(26):
        side = rng.choice(SIDES)
        u = rng.uniform(-1.0, 1.0)
        d = half + rng.uniform(0.5, 8.0)
        x, y = cx + side[2] * d + side[0] * u * half, cy + side[3] * d + side[1] * u * half
        b = rng.uniform(1.0, 2.6)
        z = ground(x, y)
        K.turned_box(rng.choice(('stoneA', 'stoneB', 'casing')), x, y, b * rng.uniform(1.0, 1.8), b, z - 0.3, z + b * 0.7, rng.uniform(0.0, 3.1))

# ------------------------------------------------------------------ the Great Sphinx in its enclosure
sy = -118.0
SK = 1.25                                                       # drawn a quarter larger than life, about its face


def sp(x, dy, z):
    """A point of the Sphinx: x along it, dy off its axis, z over the enclosure's floor."""
    return 104.0 - (104.0 - x) * SK, sy + dy * SK, PF + z * SK


mb = bpy.data.metaballs.new('gzSphinxBody')
mb.resolution = mb.render_resolution = 0.0016
for (x, dy, z, rad, kx, ky, kz) in ((70.0, 0.0, 6.0, 8.0, 3.0, 1.0, 0.75), (90.0, 0.0, 7.0, 7.5, 1.0, 1.15, 1.0), (47.0, 0.0, 5.5, 7.0, 1.1, 1.2, 0.85),
                                    (100.0, -6.5, 2.4, 3.0, 4.0, 0.8, 0.75), (100.0, 6.5, 2.4, 3.0, 4.0, 0.8, 0.75),
                                    (52.0, -8.5, 3.0, 4.0, 2.0, 0.6, 0.8), (52.0, 8.5, 3.0, 4.0, 2.0, 0.6, 0.8),
                                    (94.0, 0.0, 13.0, 4.5, 0.9, 1.0, 1.2), (44.0, -9.5, 1.4, 1.6, 3.0, 0.5, 0.5)):
    el = mb.elements.new(type='ELLIPSOID')
    el.co = PL.p(*sp(x, dy, z))
    el.radius = 1.6 * rad * SK * S
    el.size_x, el.size_y, el.size_z = kx, ky, kz
mb.materials.append(MATS_K['sphinx'])
bpy.context.collection.objects.link(bpy.data.objects.new('gzSphinxBody', mb))


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def loft(role, rings):
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y in pts] for pts, z in rings]
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            bm.faces.new((a[k], a[j], b[j], b[k]))


def srect(x0, d0, x1, d1, z):
    """A rectangle of the Sphinx's, and its height, in the enclosure's metres."""
    ax, ay, az = sp(x0, d0, z)
    bx, by, _ = sp(x1, d1, z)
    return rect(ax, ay, bx, by), az


def sbox(role, x0, d0, x1, d1, z0, z1):
    ax, ay, az = sp(x0, d0, z0)
    bx, by, bz = sp(x1, d1, z1)
    K.box(role, ax, ay, bx, by, az, bz)


loft('sphinx', [srect(91.5, -6.6, 99.6, 6.6, 10.5), srect(92.0, -5.6, 99.4, 5.6, 16.5), srect(92.8, -4.0, 99.0, 4.0, 19.6), srect(93.6, -3.0, 98.4, 3.0, 20.6)])   # the nemes
loft('sphinx', [srect(98.6, -3.1, 101.6, 3.1, 12.6), srect(98.6, -3.0, 101.4, 3.0, 19.2)])                                         # the face
sbox('sphinx', 101.4, -0.7, 102.1, 0.7, 15.0, 16.4)                                                                                # what is left of the nose
for side in (-1.0, 1.0):
    sbox('sphinx', 98.0, side * 4.9 - 1.3, 100.6, side * 4.9 + 1.3, 8.0, 16.8)                                                      # the lappets
    sbox('shade', 101.3, side * 1.3 - 0.5, 101.65, side * 1.3 + 0.5, 17.0, 17.6)                                                    # the eyes
sbox('shade', 101.4, -1.1, 101.7, 1.1, 13.6, 14.0)                                                                                 # the mouth

# ------------------------------------------------------------------ the temples: the Sphinx Temple, the Valley Temple, Khafre's mortuary temple; the causeway


def walls(x0, y0, x1, y1, t, h, gaps=(), ruin=0.0):
    """A walled enclosure, roofless: four walls t thick and h high, broken lower here and there."""
    for wx0, wy0, wx1, wy1 in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1, y1 - t)):
        along_x = wx1 - wx0 > wy1 - wy0
        n = max(1, int(max(wx1 - wx0, wy1 - wy0) / 6.0))
        for k in range(n):
            a, b = k / n, (k + 1) / n
            px0, px1 = (wx0 + (wx1 - wx0) * a, wx0 + (wx1 - wx0) * b) if along_x else (wx0, wx1)
            py0, py1 = (wy0, wy1) if along_x else (wy0 + (wy1 - wy0) * a, wy0 + (wy1 - wy0) * b)
            mx, my = (px0 + px1) / 2.0, (py0 + py1) / 2.0
            if any(abs(mx - gx) < gw and abs(my - gy) < gw for gx, gy, gw in gaps):
                continue
            hh = h * (1.0 - ruin * rng.random())
            z = min(ground(px0, py0), ground(px1, py1)) - 0.5
            K.box('mastaba', px0, py0, px1, py1, z, z + 0.5 + hh)


walls(120.0, -178.0, 160.0, -138.0, 6.0, 11.0, gaps=((160.0, -158.0, 3.0), (120.0, -158.0, 3.0)), ruin=0.25)
vz = ground(140.0, -158.0)
K.box('floor', 126.0, -172.0, 154.0, -144.0, vz - 0.4, vz + 0.2)
for px in (130.0, 135.0, 140.0, 145.0, 150.0):
    for py in (-150.0, -166.0):
        K.box('granite', px - 0.8, py - 0.8, px + 0.8, py + 0.8, vz, vz + 7.5)
    K.box('granite', px - 0.9, -166.9, px + 0.9, -149.1, vz + 7.5, vz + 8.6)
walls(124.0, -130.0, 156.0, -94.0, 5.0, 6.0, gaps=((124.0, -112.0, 3.0), (156.0, -112.0, 3.0)), ruin=0.5)
tz = ground(140.0, -112.0)
for px in (131.0, 136.0, 141.0, 146.0, 150.0):
    for py in (-121.0, -103.0):
        K.box('granite', px - 0.7, py - 0.7, px + 0.7, py + 0.7, tz, tz + rng.uniform(1.0, 3.5))
walls(-8.0, 8.0, 17.0, 58.0, 4.0, 5.0, gaps=((4.5, 8.0, 3.0),), ruin=0.5)
for (x0, y0, x1, y1) in ((5.0, -160.5, 120.0, -155.5), (2.0, -160.5, 7.0, 8.0)):                                            # the causeway
    along_x = x1 - x0 > y1 - y0
    n = int(max(x1 - x0, y1 - y0) / 6.0)
    for k in range(n):
        a, b = k / n, (k + 1) / n
        px0, px1 = (x0 + (x1 - x0) * a, x0 + (x1 - x0) * b) if along_x else (x0, x1)
        py0, py1 = (y0, y1) if along_x else (y0 + (y1 - y0) * a, y0 + (y1 - y0) * b)
        z = max(ground(px0, py0), ground(px1, py1), ground(px0, py1), ground(px1, py0))
        K.box('mastaba', px0, py0, px1, py1, z - 2.5, z + 1.2)
        for e in (0, 1):
            if rng.random() < 0.8:
                if along_x:
                    K.box('mastaba', px0, (py0, py1 - 0.8)[e], px1, (py0 + 0.8, py1)[e], z + 1.2, z + 2.0)
                else:
                    K.box('mastaba', (px0, px1 - 0.8)[e], py0, (px0 + 0.8, px1)[e], py1, z + 1.2, z + 2.0)

# ------------------------------------------------------------------ the mastaba fields, in uneven rows
BLOCKED = [(cx - half - 6.0, cy - half - 6.0, cx + half + 6.0, cy + half + 6.0) for _, cx, cy, half, _, _ in PYRS]
BLOCKED += [(PIT[0] - 5.0, PIT[1] - 5.0, PIT[2] + 5.0, PIT[3] + 5.0), (116.0, -182.0, 164.0, -90.0), (-12.0, 4.0, 21.0, 62.0),
            (0.0, -164.0, 124.0, -152.0), (-2.0, -164.0, 11.0, 12.0)]
MASTABAS = []
for fx0, fy0, fx1, fy1 in ((-40.0, -195.0, -4.0, -74.0), (14.0, -240.0, 112.0, -166.0), (166.0, -122.0, 216.0, -88.0), (-250.0, -70.0, -232.0, 60.0),
                           (-160.0, -240.0, -40.0, -186.0), (-255.0, -135.0, -200.0, -72.0), (150.0, -240.0, 230.0, -196.0),
                           (-90.0, 156.0, 20.0, 290.0), (20.0, 160.0, 230.0, 290.0), (-235.0, 160.0, -90.0, 290.0)):
    x = fx0 + rng.uniform(0.0, 3.0)
    while x < fx1 - 6.0:
        w = rng.uniform(7.0, 11.0)
        y = fy0 + rng.uniform(0.0, 4.0)
        while y < fy1 - 8.0:
            ln = rng.uniform(12.0, 24.0)
            box = (x, y, min(x + w, fx1), min(y + ln, fy1))
            ok = all(PL.r(bx, by) < REACH - 8.0 for bx in (box[0], box[2]) for by in (box[1], box[3]))
            ok = ok and not any(box[0] < b[2] and box[2] > b[0] and box[1] < b[3] and box[3] > b[1] for b in BLOCKED)
            ok = ok and float(line_dist((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0, TRACK)) > 4.0 + max(w, ln) / 2.0
            if ok and rng.random() > 0.15:
                MASTABAS.append(box)
            y += ln + rng.uniform(3.0, 6.0)
        x += w + rng.uniform(4.0, 7.0)
for x0, y0, x1, y1 in MASTABAS:
    h = rng.uniform(3.0, 6.0) if rng.random() > 0.3 else rng.uniform(1.4, 2.4)
    z = min(ground(x0, y0), ground(x1, y1), ground(x0, y1), ground(x1, y0)) - 0.4
    bt = 0.18 * h
    loft('mastaba', [(rect(x0, y0, x1, y1), z), (rect(x0 + bt, y0 + bt, x1 - bt, y1 - bt), z + 0.4 + h)])

# ------------------------------------------------------------------ camels and their riders, on the tracks


def camel(x, y, a, rider):
    k = 1.5
    ca, sa = math.cos(a), math.sin(a)

    def P(f, s):
        return x + ca * f - sa * s, y + sa * f + ca * s
    z = ground(x, y)
    for f in (-0.55, 0.55):
        px, py = P(f * k, 0.0)
        K.blob('camel', px, py, z + 2.2 * k, 0.75 * k, 0.8)
    px, py = P(0.0, 0.0)
    K.blob('camel', px, py, z + 2.85 * k, 0.55 * k, 0.9)
    for f, s in ((0.75, 0.3), (0.75, -0.3), (-0.75, 0.3), (-0.75, -0.3)):
        px, py = P(f * k, s * k)
        K.turned_box('camel', px, py, 0.22 * k, 0.22 * k, z, z + 2.0 * k, a)
    for t in (0.0, 0.33, 0.66, 1.0):
        px, py = P((1.15 + 0.55 * t) * k, 0.0)
        K.blob('camel', px, py, z + (2.3 + 0.6 * t) * k, 0.26 * k, 1.0)
    px, py = P(1.95 * k, 0.0)
    K.blob('camel', px, py, z + 3.0 * k, 0.32 * k, 0.8)
    px, py = P(2.3 * k, 0.0)
    K.blob('camel', px, py, z + 2.95 * k, 0.2 * k, 0.9)
    if rider:
        px, py = P(-0.15 * k, 0.0)
        K.turned_box('robeB', px, py, 0.9 * k, 1.1 * k, z + 2.75 * k, z + 2.95 * k, a)
        K.turned_box(rider, px, py, 0.45 * k, 0.5 * k, z + 2.9 * k, z + 3.85 * k, a)
        K.blob('skin', px, py, z + 4.1 * k, 0.2 * k, 1.0)
        K.blob('robeA', px, py, z + 4.25 * k, 0.21 * k, 0.6)


for t in (0.08, 0.12, 0.16, 0.2, 0.24):                                                          # a string of them along the track
    seg = int(t * (len(TRACK) - 1))
    u = t * (len(TRACK) - 1) - seg
    (ax, ay), (bx, by) = TRACK[seg], TRACK[seg + 1]
    camel(ax + (bx - ax) * u, ay + (by - ay) * u, math.atan2(by - ay, bx - ax), rng.choice(('robeA', 'robeB', 'robeC')))
for x, y, a, rider in ((60.0, -194.0, 0.4, 'robeA'), (66.0, -197.0, 0.6, 'robeC'), (176.0, -138.0, 1.7, 'robeA'), (180.0, -128.0, 1.9, ''),
                       (183.0, -132.0, 2.4, 'robeB'), (-150.0, -168.0, -0.9, 'robeA'), (-20.0, -60.0, 3.4, 'robeC'), (40.0, -74.0, 0.2, '')):
    camel(x, y, a, rider)

# ------------------------------------------------------------------ build; visitors round the Sphinx, the temples, the causeway, the pyramids' feet
K.build(MATS_K, 'gz')
spots = []
for _ in range(60):
    x, y = rng.uniform(PIT[0], PIT[2]), rng.choice((PIT[3] + rng.uniform(2.0, 6.0), PIT[1] - rng.uniform(2.0, 6.0)))
    spots.append((x, y, ground(x, y)))
for _ in range(30):
    x, y = rng.uniform(126.0, 154.0), rng.uniform(-172.0, -144.0)
    if abs(y + 150.0) > 1.5 and abs(y + 166.0) > 1.5:
        spots.append((x, y, vz + 0.2))
for _ in range(30):
    x = rng.uniform(5.0, 120.0)
    spots.append((x, -158.0 + rng.uniform(-1.5, 1.5), max(ground(x, -160.5), ground(x, -155.5)) + 1.2))
for name, cx, cy, half, _, _ in PYRS[:3]:
    for _ in range(24):
        x, y = cx + rng.uniform(-half, half), cy - half - rng.uniform(2.0, 9.0)
        if PL.r(x, y) < REACH - 6.0:
            spots.append((x, y, ground(x, y)))
for _ in range(40):
    seg = rng.randrange(len(TRACK) - 1)
    u = rng.random()
    (ax, ay), (bx, by) = TRACK[seg], TRACK[seg + 1]
    x, y = ax + (bx - ax) * u + rng.uniform(-1.5, 1.5), ay + (by - ay) * u + rng.uniform(-1.5, 1.5)
    if PL.r(x, y) < REACH - 6.0:
        spots.append((x, y, ground(x, y)))
K.people(spots, PL.people_scale(1.5), seed=2560)

R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # turned so the south and east faces show
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('pyramids-of-giza')
