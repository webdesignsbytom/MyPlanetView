# The Palm House at Kew in the high-quality look (hq.py), laid out in metres: Decimus Burton and
# Richard Turner's Victorian glasshouse, its tall middle in two curved tiers (the lower roof swelling
# up to the gallery, the clerestory, the upper roof) and the two long lower wings with their curved
# roofs and rounded ends; the whole a grid of white iron ribs and purlins over pale green glass, with
# the palms showing through; on its low stone plinth, in a gravel walk, the pond before it with its
# fountain, the lawns, the rose garden's beds behind, a few trees at the sides, and people.
# Run: blender -b --factory-startup -P kew-gardens.py -- kew-gardens-1024.png 1024 kew-gardens.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1848)
S = 0.0228              # metres to the tile's units
RC = 1.48 / S

M['pgGlass'] = material('pgGlass', '#c4e2d0', 0.04, transmission=0.93, coat=0.3)
M['pgIron'] = material('pgIron', '#f4f3ef', 0.4)
M['pgStone'] = ashlar('pgStone', '#ece6d8', '#c4bcab', '#e0d9c9', 1.2, 0.5, S)
M['pgSoil'] = material('pgSoil', '#3f4a2c', 0.9, vary='#344023', vary_scale=20)
M['pgPalm'] = material('pgPalm', '#3f7d35', 0.8, vary='#4a8a3c', vary_scale=14, bump=0.4, bump_scale=90)
M['pgGravel'] = material('pgGravel', '#e2d6bc', 0.9, vary='#d3c6aa', vary_scale=60, bump=0.3, bump_scale=600)
M['pgPond'] = material('pgPond', '#3c7f9c', 0.1, vary='#4a8eaa', vary_scale=3, bump=0.03, bump_scale=40, coat=0.6)
ROSES = [material(f'rose{k}', c, 0.7, vary=v, vary_scale=900, bump=0.3, bump_scale=200) for k, (c, v) in enumerate((('#d8475c', '#3f7d35'), ('#f0c24a', '#4a8a3c'), ('#f2a0b4', '#3f7d35'), ('#e9e3dc', '#4a8a3c')))]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)

# the half cross-sections (y, z), outside to the ridge
WING = [(7.5, 0.0), (7.5, 2.2)] + [(7.5 * math.cos(t), 2.2 + 8.3 * math.sin(t) ** 0.85) for t in [math.pi / 2 * k / 12 for k in range(1, 13)]]
LOWER = [(15.0, 0.0), (15.0, 2.4)] + [(9.6 + 5.4 * math.cos(t), 2.4 + 10.0 * math.sin(t) ** 0.8) for t in [math.pi / 2 * k / 10 for k in range(1, 11)]]
UPPER = [(9.0, 12.2), (9.0, 14.0)] + [(9.0 * math.cos(t), 14.0 + 5.8 * math.sin(t) ** 0.85) for t in [math.pi / 2 * k / 10 for k in range(1, 11)]]


def barrel(bm, prof, x0, x1, cap0=None, cap1=None):
    """A curved roof along x from x0 to x1: the profile and its mirror; each end either left open
    (None), closed by a flat glass end ('flat'), or rounded into a half dome ('apse')."""
    full = [(-y, z) for y, z in reversed(prof)] + [(y, z) for y, z in prof[1:]] if prof[-1][0] < 0.01 else None
    full = [(-y, z) for y, z in reversed(prof[1:])] + [(y, z) for y, z in prof]
    full = full[:len(prof) - 1] + full[len(prof):]       # the ridge point once
    a = [bm.verts.new(P(x0, y, z)) for y, z in full]
    b = [bm.verts.new(P(x1, y, z)) for y, z in full]
    for i in range(len(full) - 1):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    for cap, ring, xc, sgn in ((cap0, a, x0, -1), (cap1, b, x1, 1)):
        if cap == 'flat':
            bm.faces.new(ring)
        elif cap == 'apse':
            n = 12
            rings = []
            for k in range(n + 1):
                phi = -math.pi / 2 + math.pi * k / n
                rings.append([bm.verts.new(P(xc + sgn * y * math.cos(phi), y * math.sin(phi), z)) for y, z in prof])
            for r0, r1 in zip(rings, rings[1:]):
                for i in range(len(prof) - 1):
                    bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))


def ribs(prefix, prof, x0, x1, step, apse0=False, apse1=False, off=0.12):
    """The white iron: a rib over the profile every `step`, purlins along each joint, the apses'
    radiating ribs and their rings."""
    full = [(-y, z) for y, z in reversed(prof[1:])] + [(y, z) for y, z in prof]
    n = max(1, int(round((x1 - x0) / step)))
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        tube(f'{prefix}Rib{k}', M['pgIron'], [P(x, y * (1 + off / max(abs(y), 1.0)), z + off) for y, z in full], 0.11 * S, resolution=1)
    for j, (y, z) in enumerate(prof):
        if j % 2 or j == 0:
            continue
        for sy in (-1, 1):
            tube(f'{prefix}Purlin{j}{sy}', M['pgIron'], [P(x0, sy * (y + off), z + off * 0.6), P(x1, sy * (y + off), z + off * 0.6)], 0.08 * S, resolution=1)
    for flag, xc, sgn in ((apse0, x0, -1), (apse1, x1, 1)):
        if not flag:
            continue
        for k in range(1, 9):
            phi = -math.pi / 2 + math.pi * k / 9
            tube(f'{prefix}ApseRib{xc:.0f}{k}', M['pgIron'], [P(xc + sgn * (y + off) * math.cos(phi), (y + off) * math.sin(phi), z + off) for y, z in prof], 0.1 * S, resolution=1)
        for j, (y, z) in enumerate(prof):
            if j % 3 or j == 0:
                continue
            tube(f'{prefix}ApseRing{xc:.0f}{j}', M['pgIron'], [P(xc + sgn * (y + off) * math.cos(-math.pi / 2 + math.pi * k / 16), (y + off) * math.sin(-math.pi / 2 + math.pi * k / 16), z + off * 0.6) for k in range(17)], 0.08 * S, resolution=1)


# ------------------------------------------------------------------ the glass
GLASS = bmesh.new()
XC, XW = 21.0, 48.0     # the middle's ends; where the wings' rounded ends begin
barrel(GLASS, WING, -XW, -XC + 0.5, cap0='apse')
barrel(GLASS, WING, XC - 0.5, XW, cap1='apse')
barrel(GLASS, LOWER, -XC, XC, cap0='flat', cap1='flat')
barrel(GLASS, UPPER, -13.0, 13.0, cap0='apse', cap1='apse')
finish('glass', GLASS, M['pgGlass'], smooth_sides=False)
ribs('wingW', WING, -XW, -XC, 1.8, apse0=True)
ribs('wingE', WING, XC, XW, 1.8, apse1=True)
ribs('lower', LOWER, -XC, XC, 2.1)
ribs('upper', UPPER, -13.0, 13.0, 2.2, apse0=True, apse1=True)
for sx in (-1, 1):                                      # the gallery's rail round the clerestory's foot
    tube(f'gallery{sx}', M['pgIron'], [P(-13.0, sx * 9.7, 12.9), P(13.0, sx * 9.7, 12.9)], 0.15 * S)
    for z in (6.0, 10.5):
        tube(f'lowerEnd{sx}{z}', M['pgIron'], [P(sx * XC, -15.0, z), P(sx * XC, 15.0, z)], 0.09 * S)
# the low stone plinth round it all, the doors in the middle of each side
PL = bmesh.new()
for x0, x1, w in ((-XW, -XC, 7.5), (-XC, XC, 15.0), (XC, XW, 7.5)):
    add_prism(PL, [PL.verts.new(P(x, y, -0.2)) for x, y in ((x0, -w - 0.3), (x1, -w - 0.3), (x1, w + 0.3), (x0, w + 0.3))],
              [PL.verts.new(P(x, y, 1.1)) for x, y in ((x0, -w - 0.3), (x1, -w - 0.3), (x1, w + 0.3), (x0, w + 0.3))])
for sx in (-1, 1):
    ring = []
    for k in range(13):
        phi = -math.pi / 2 + math.pi * k / 12
        ring.append((sx * XW + sx * 7.8 * math.cos(phi), 7.8 * math.sin(phi)))
    if sx < 0:
        ring = list(reversed(ring))
    add_prism(PL, [PL.verts.new(P(x, y, -0.2)) for x, y in ring], [PL.verts.new(P(x, y, 1.1)) for x, y in ring])
finish('plinth', PL, M['pgStone'], smooth_sides=False)
for sy in (-1, 1):
    box(f'porch{sy}', M['pgIron'], P(0.0, sy * 16.2, 1.8), (6.0 * S, 2.4 * S, 3.6 * S), bevel=0.001)
    box(f'porchGlass{sy}', M['pgGlass'], P(0.0, sy * 16.25, 1.9), (5.4 * S, 2.5 * S, 3.2 * S), bevel=0.0)
    box(f'porchDoor{sy}', M['door'], P(0.0, sy * 17.45, 1.45), (2.0 * S, 0.12 * S, 2.6 * S), bevel=0.0)

# ------------------------------------------------------------------ the palms inside
slab('soil', M['pgSoil'], [(x * S, y * S) for x, y in ((-XW - 6.0, -7.0), (-XC, -7.0), (-XC, -14.5), (XC, -14.5), (XC, -7.0), (XW + 6.0, -7.0), (XW + 6.0, 7.0), (XC, 7.0), (XC, 14.5), (-XC, 14.5), (-XC, 7.0), (-XW - 6.0, 7.0))],
     G - 0.002, G + 0.6 * S, margin=0.05)
CROWNS = []
for k in range(70):
    x = rng.uniform(-XW - 3.0, XW + 3.0)
    lim = 12.0 if abs(x) < XC else 5.0
    y = rng.uniform(-lim, lim)
    top = (rng.uniform(9.0, 15.0) if abs(x) < 9.0 and abs(y) < 7.0 else rng.uniform(5.0, 9.5)) if abs(x) < XC else rng.uniform(3.5, 6.5)
    cylinder(f'palmTrunk{k}', M['trunk'], 0.3 * S, top * S, P(x, y, 0.8), segs=6, r2=0.22 * S)
    for j in range(6):
        a = 2 * math.pi * j / 6 + k
        CROWNS.append((P(x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), top + 0.3).to_tuple(), 1.5 * S, 0.35))
    CROWNS.append((P(x, y, top + 0.6).to_tuple(), 1.2 * S, 0.6))
blob_cloud('palms', M['pgPalm'], CROWNS)

# ------------------------------------------------------------------ the gardens: the gravel walk, the pond and fountain, the rose beds, trees
slab('walk', M['pgGravel'], [(x * S, y * S) for x, y in ((-60.0, -21.0), (60.0, -21.0), (60.0, 19.0), (-60.0, 19.0))], G - 0.003, G + 0.003, margin=0.06)
slab('axis', M['pgGravel'], [(x * S, y * S) for x, y in ((-4.0, -80.0), (4.0, -80.0), (4.0, 80.0), (-4.0, 80.0))], G - 0.003, G + 0.0042, margin=0.04)
POND = [(28.0 * math.cos(2 * math.pi * k / 64), -44.0 + 13.0 * math.sin(2 * math.pi * k / 64)) for k in range(64)]
slab('pondEdge', M['pgStone'], [(x * S * 1.04, (-44.0 + (y + 44.0) * 1.1) * S) for x, y in POND], G - 0.003, G + 0.5 * S, margin=0.04)
slab('pond', M['pgPond'], [(x * S, y * S) for x, y in POND], G - 0.003, G + 0.62 * S, margin=0.05)
cylinder('fountainBowl', M['pgStone'], 1.6 * S, 0.8 * S, P(0.0, -44.0, 0.5), segs=24)
cylinder('fountainJet', M['white'], 0.25 * S, 3.2 * S, P(0.0, -44.0, 1.2), segs=10, r2=0.05 * S)
lathe('fountainSpray', M['white'], [(0.0, 0.0), (0.9 * S, 0.3 * S), (1.3 * S, 1.0 * S), (0.0, 1.4 * S)], P(0.0, -44.0, 3.4), segs=16, smooth=True)
FLOWERS = [[] for _ in ROSES]                          # the rose garden's beds behind the house: mounds of roses
for k in range(14):
    i, j = k % 7, k // 7
    x0 = -41.0 + 12.0 * i
    y0 = 27.0 + 10.0 * j
    if abs(x0 + 4.0) < 5.0 or math.hypot(x0 + 4.0 + (4.5 if x0 > 0 else -4.5), y0 + 8.0) * S > 1.36:
        continue
    slab(f'bed{k}', M['pgSoil'], [(x * S, y * S) for x, y in ((x0, y0), (x0 + 8.0, y0), (x0 + 8.0, y0 + 6.5), (x0, y0 + 6.5))], G - 0.003, G + 0.25 * S, margin=0.06)
    for a in range(6):
        for b in range(5):
            FLOWERS[(i + j) % 4].append((P(x0 + 0.8 + a * 1.28 + rng.uniform(-0.2, 0.2), y0 + 0.8 + b * 1.22 + rng.uniform(-0.2, 0.2), 0.55).to_tuple(), 0.78 * S, 0.8))
for k, blobs in enumerate(FLOWERS):
    if blobs:
        blob_cloud(f'roses{k}', ROSES[k], blobs, subdivisions=1)
for k, (x, y) in enumerate(((-50.0, 30.0), (50.0, 30.0), (-30.0, 52.0), (30.0, 52.0), (-14.0, 58.0), (14.0, 58.0))):
    if math.hypot(x, y) < RC - 4.0:
        q = P(x, y, 0.0)
        tree(f'tree{k}', q.x, q.y, h=12.0 * S, r=5.0 * S)
SC = 1.75 * S / 0.075 * 1.5
for k in range(30):
    x, y = rng.uniform(-58.0, 58.0), rng.choice((rng.uniform(-21.0, -17.5), rng.uniform(17.5, 19.5), rng.uniform(-75.0, -20.0)))
    if math.hypot(x, y) > RC - 3.0 or (abs(x) > 4.0 and y < -22.0) or math.hypot(x / 29.0, (y + 44.0) / 14.0) < 1.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('kew-gardens')
