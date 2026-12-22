# Ġgantija on Gozo, Malta, in the high-quality look (hq.py, parts.py), laid out in metres: the two megalithic
# temples built about 3600 BC, older than Stonehenge and the pyramids. Their common outer wall of huge blocks of
# coralline limestone, some taller than two men, standing on edge and face by turns, highest at the back; the
# concave front facing the forecourt, the doorway of each temple a trilithon with its threshold slab; inside,
# each temple's corridor and its lobed apses, two pairs and one at the end, lined with upright slabs of the
# softer globigerina stone, their floors of torba, the altars of stone slabs in the apses; between the inner
# and outer walls the rubble fill, grown over; the paved forecourt and its terrace wall; the scrub, carob
# trees and people.
# Run: blender -b --factory-startup -P ggantija.py -- ggantija-1024.png 1024 ggantija.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(3600)
PL = Plan(0.056, origin=(0.0, -2.5))
S = PL.S
M['ggScrub'] = material('ggScrub', '#93ad57', 0.88, vary='#a7a463', vary_scale=6, bump=0.3, bump_scale=360)
bpy.data.objects['turf'].data.materials[0] = M['ggScrub']   # hq.py paints the rim as the ground meeting it
M['ggCoral'] = cavity(material('ggCoral', '#b9ae96', 0.95, vary='#9d927c', vary_scale=9, bump=0.9, bump_scale=110), 0.04, 0.4)
M['ggGlob'] = cavity(material('ggGlob', '#dcc390', 0.85, vary='#cdb17c', vary_scale=12, bump=0.4, bump_scale=160), 0.03, 0.45)
M['ggFill'] = cavity(material('ggFill', '#9a8f66', 0.95, vary='#7f9150', vary_scale=7, bump=0.7, bump_scale=200), 0.04, 0.5)
M['ggTorba'] = material('ggTorba', '#dccaa4', 0.9, vary='#cfba92', vary_scale=10, bump=0.2, bump_scale=200)
M['ggPave'] = masonry('ggPave', '#cdc2a9', '#a1977f', scale=40.0, vary='#c0b49a')
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def facade_y(x):
    return -12.0 - 0.0055 * x * x


TEMPLES = [((-9.5, 0.0), [(-14.3, -3.0, 4.3), (-4.7, -3.0, 4.3), (-13.7, 4.8, 3.9), (-5.3, 4.8, 3.9), (-9.5, 9.6, 3.2)], 1.5, 8.0),
           ((9.0, 1.0), [(5.2, -1.6, 3.5), (12.8, -1.6, 3.5), (5.8, 4.8, 3.1), (12.2, 4.8, 3.1), (9.0, 8.2, 2.1)], 1.3, 7.0)]


def inside(t, x, y):
    (cx, cy), lobes, half, back = TEMPLES[t]
    if any(math.hypot(x - lx, y - ly) < r for lx, ly, r in lobes):
        return True
    if ((x - cx) / (half + 3.0)) ** 2 + ((y - cy - 1.0) / 5.2) ** 2 < 1.0:          # the court the apses open off
        return True
    return abs(x - cx) < half and facade_y(x) - 0.5 < y < cy + back


def ray(t, a, start=0.0, step=0.08, limit=30.0):
    """How far from the temple's middle its inside reaches along the angle a."""
    (cx, cy), _, _, _ = TEMPLES[t]
    r = start
    while r < limit and inside(t, cx + r * math.cos(a), cy + r * math.sin(a)):
        r += step
    return r


def stone(role, x, y, ang, w, d, h, z0=-0.2, taper=0.82):
    """A rough block: its outline a jittered rectangle, narrowing a little to its top."""
    c, s_ = math.cos(ang), math.sin(ang)
    out = []
    for u, v in ((-0.5, -0.5), (0.0, -0.55), (0.5, -0.5), (0.55, 0.0), (0.5, 0.5), (0.0, 0.55), (-0.5, 0.5), (-0.55, 0.0)):
        uu, vv = u * w + rng.uniform(-0.12, 0.12), v * d + rng.uniform(-0.1, 0.1)
        out.append((uu, vv))
    bm = K.bm(role)
    bottom = [bm.verts.new(PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z0)) for u, v in out]
    tilt = rng.uniform(-0.15, 0.15)
    top = [bm.verts.new(PL.p(x + c * u * taper - s_ * v * taper, y + s_ * u * taper + c * v * taper, h + tilt * u + rng.uniform(-0.08, 0.08))) for u, v in out]
    add_prism(bm, bottom, top)


# ------------------------------------------------------------------ the forecourt and its terrace wall
FC = [(x, facade_y(x) + 0.3) for x in [-22.0 + 2.0 * k for k in range(23)]] + [(22.0 - 2.0 * k, -21.0 + 0.004 * (22.0 - 2.0 * k) ** 2) for k in range(23)]
slab('forecourt', M['ggPave'], [PL.xy(x, y) for x, y in FC], G - 0.002, G + 0.5 * S, margin=0.006)
for k in range(22):
    x = -21.0 + 2.0 * k
    y = -21.0 + 0.004 * x * x
    if PL.r(x, y) < PL.reach - 1.4:
        stone('coral', x, y - 0.4, math.atan2(0.008 * x, 1.0), 1.9, 0.9, rng.uniform(0.6, 1.0))

# ------------------------------------------------------------------ each temple: floor, fill, the inner slabs, the outer wall
N = 160
for t, ((cx, cy), lobes, half, back) in enumerate(TEMPLES):
    angles = [2 * math.pi * k / N for k in range(N)]
    r_in = [ray(t, a) for a in angles]
    floor = [(cx + r * math.cos(a), cy + r * math.sin(a)) for r, a in zip(r_in, angles)]
    floor = [(x, max(y, facade_y(x) - 0.3)) for x, y in floor]
    K.solid('torba', floor, -0.2, 0.15 + 0.01 * t)
    outer = []
    for a, ri in zip(angles, r_in):
        thick = 3.4 + (0.9 if math.sin(a) > 0.2 else 0.0)
        r = ri
        while r < ri + thick and not inside(1 - t, cx + r * math.cos(a), cy + r * math.sin(a)):
            r += 0.1
        outer.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    outer = [(x, max(y, facade_y(x))) for x, y in outer]
    for k in range(N):                                                             # the rubble fill between the walls
        j = (k + 1) % N
        pts = [floor[k], floor[j], outer[j], outer[k]]
        if min(y for _, y in pts) <= facade_y(pts[0][0]) + 0.05 and max(y for _, y in pts) <= facade_y(pts[0][0]) + 0.6:
            continue
        K.solid('fill', pts, -0.2, 1.9 + 0.012 * t + 0.003 * (k % 3))
    # the inner slabs round the apses (not along the corridor)
    acc = 0.0
    for k in range(N):
        j = (k + 1) % N
        (xa, ya), (xb, yb) = floor[k], floor[j]
        seg = math.hypot(xb - xa, yb - ya)
        acc += seg
        if acc < 1.25 or abs(xa - cx) < half + 0.2 and ya < cy - 1.0:
            continue
        acc = 0.0
        ang = math.atan2(yb - ya, xb - xa)
        nx, ny = -(yb - ya) / max(seg, 1e-6), (xb - xa) / max(seg, 1e-6)
        stone('glob', xa - nx * 0.25, ya - ny * 0.25, ang, rng.uniform(1.0, 1.5), 0.45, rng.uniform(1.7, 2.8), taper=0.93)
    # the outer wall: great blocks on edge and on face by turns, highest at the back
    acc, edge = 0.0, False
    for k in range(N):
        j = (k + 1) % N
        (xa, ya), (xb, yb) = outer[k], outer[j]
        seg = math.hypot(xb - xa, yb - ya)
        acc += seg
        if acc < 1.7 or ya <= facade_y(xa) + 0.4 or inside(1 - t, xa, ya + 0.5) or inside(1 - t, xa + 0.5, ya):
            continue
        acc = 0.0
        a = math.atan2(ya - cy, xa - cx)
        back_side = max(0.0, math.sin(a))
        h = 2.8 + 3.2 * back_side + rng.uniform(-0.5, 0.7)
        ang = math.atan2(yb - ya, xb - xa)
        nx, ny = math.cos(a), math.sin(a)
        if PL.r(xa, ya) < PL.reach - 1.4:
            if edge:
                stone('coral', xa - nx * 0.6, ya - ny * 0.6, ang + math.pi / 2, 2.4, 1.1, h)
            else:
                stone('coral', xa - nx * 0.45, ya - ny * 0.45, ang, 2.5, 1.0, h)
                if rng.random() < 0.45:
                    stone('coral', xa - nx * 0.5, ya - ny * 0.5, ang, 2.2, 0.9, h + rng.uniform(0.6, 1.1), z0=h - 0.15, taper=0.9)
        edge = not edge
    # the altars in the end apse and the side apses
    for lx, ly, r in lobes[2:]:
        stone('glob', lx + (lx - cx) * 0.25, ly + (ly - cy) * 0.15, 0.0, 1.6, 0.7, 1.0, taper=0.95)
        stone('glob', lx + (lx - cx) * 0.25, ly + (ly - cy) * 0.15, 0.0, 2.0, 0.9, 1.2, z0=0.95, taper=0.98)

# ------------------------------------------------------------------ the concave front and the trilithon doorways
DOORS = [(-9.5, 1.5), (9.0, 1.3)]
x = -21.5
while x < 21.5:
    w = rng.uniform(1.6, 2.4)
    xm = x + w / 2
    if not any(abs(xm - dx) < hw + 1.2 for dx, hw in DOORS):
        slope = -0.011 * xm
        h = 3.4 + 1.6 * (1.0 - abs(xm) / 22.0) + rng.uniform(-0.6, 0.5)
        if PL.r(xm, facade_y(xm)) < PL.reach - 1.2:
            stone('coral', xm, facade_y(xm) + 0.55, math.atan(slope), w, 1.1, h)
    x += w + 0.08
for dx, hw in DOORS:
    y = facade_y(dx) + 0.5
    for s in (-1, 1):
        stone('coral', dx + s * (hw + 0.6), y, 0.0, 1.1, 1.3, 3.4, taper=0.95)
        stone('coral', dx + s * (hw + 1.7), y, 0.0, 1.1, 1.1, 4.4, taper=0.9)
    stone('coral', dx, y, 0.0, 2 * hw + 2.6, 1.3, 4.2, z0=3.35, taper=0.97)                    # the lintel
    stone('glob', dx, y - 0.9, 0.0, 2 * hw + 0.6, 1.4, 0.32, taper=0.98)                       # the threshold slab

# ------------------------------------------------------------------ carob trees and people
LEAVES = []
for k, (x, y, h, r) in enumerate(((-21.0, 13.0, 6.5, 3.4), (20.0, 14.0, 6.0, 3.2), (-24.0, -6.0, 5.5, 2.6), (24.0, -8.0, 5.5, 2.6))):
    if PL.r(x, y) + r < PL.reach - 0.6:
        tube(f'carob{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.3, y, h * 0.45), PL.p(x - 0.2, y + 0.3, h * 0.7)], 0.4 * S)
        for j in range(22):
            a = rng.uniform(0.0, 6.283)
            dd = rng.uniform(0.0, r * 0.85)
            LEAVES.append((PL.p(x + dd * math.cos(a), y + dd * math.sin(a), h * 0.74 + rng.uniform(-0.9, 1.1)).to_tuple(), rng.uniform(1.2, 1.7) * S, 0.8))
blob_cloud('carobs', M['leafDark'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-14.0, 14.0), rng.uniform(-19.0, -15.0), 0.5) for _ in range(8)] + [(-9.5, -3.0, 0.15), (-8.0, 3.0, 0.15), (9.0, 1.0, 0.16)],
         PL.people_scale(), seed=3600)

K.build({'coral': M['ggCoral'], 'glob': M['ggGlob'], 'fill': M['ggFill'], 'torba': M['ggTorba']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ggantija')
