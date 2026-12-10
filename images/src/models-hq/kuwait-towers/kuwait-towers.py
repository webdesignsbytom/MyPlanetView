# The Kuwait Towers in the high-quality look (hq.py), laid out in metres: the three white needles on
# their point of land on the Gulf: the tallest, 187 m, with its great sphere (the restaurant's band of
# windows round its upper half, the water tank below) and the little observation sphere above it under
# the spire; the second, 147 m, with its one sphere; the third bare, carrying the lights; the spheres
# studded all over with discs of blue, green and silver; the round podiums at their feet, the promenade
# with its palms and lawns round the point, the Gulf's water to the edge and a dhow out on it.
# Run: blender -b --factory-startup -P kuwait-towers.py -- kuwait-towers-1024.png 1024 kuwait-towers.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1979)
M['ktNeedle'] = material('ktNeedle', '#eef0f1', 0.45, vary='#e1e4e6', vary_scale=20, bump=0.05, bump_scale=200)
M['ktDiscs'] = mosaic('ktDiscs', ((0.42, '#2b5fa6'), (0.22, '#4f86c6'), (0.2, '#3f8f63'), (0.16, '#aab6bf')), scale=62.0, mortar='#4b6584', rough=0.25)
M['ktGlass'] = material('ktGlass', '#2f3e4c', 0.12, metallic=0.4, coat=0.6)
M['ktSea'] = material('ktSea', '#3f97c4', 0.1, vary='#4ea6cf', vary_scale=14, bump=0.2, bump_scale=90, coat=0.5)
M['ktPave'] = material('ktPave', '#e4d8bf', 0.75, vary='#d6c8ac', vary_scale=50, bump=0.2, bump_scale=300)
M['ktRock'] = material('ktRock', '#b9ab90', 0.9, vary='#a69878', vary_scale=24, bump=0.7, bump_scale=120)
M['ktSand'] = material('ktSand', '#e6d3a8', 0.9, vary='#d8c393', vary_scale=40, bump=0.25, bump_scale=300)
M['ktDhow'] = material('ktDhow', '#8a5a34', 0.6, vary='#764a2a', vary_scale=30, bump=0.2, bump_scale=200)
bpy.data.objects['turf'].data.materials[0] = M['ktSea']

S = 3.0 / 187.0         # metres to the tile's units: the tallest tip 3 units up
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
LAND = 2.0


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def coast(u):
    return -40.0 + 0.011 * u * u


BEFORE = set(bpy.data.objects)


def needle(name, x, y, profile):
    lathe(name, M['ktNeedle'], [(r * S, z * S) for r, z in profile], P(x, y, LAND), segs=40, smooth=True)


def sphere(name, x, y, zc, R, band=None):
    prof = [(R * math.sin(math.pi * k / 32) * S, (R - R * math.cos(math.pi * k / 32)) * S) for k in range(33)]
    lathe(name, M['ktDiscs'], prof, P(x, y, LAND + zc - R), segs=64, smooth=True)
    if band:
        a0, a1 = band
        prof = [((R + 0.2) * math.cos(math.radians(a)) * S, (R + R * math.sin(math.radians(a))) * S) for a in (a0, (a0 + a1) / 2, a1)]
        lathe(name + 'Windows', M['ktGlass'], prof, P(x, y, LAND + zc - R), segs=64, smooth=True)
        for a in (a0, a1):
            prof = [((R + 0.45) * math.cos(math.radians(a)) * S, (R + R * math.sin(math.radians(a)) - 0.25) * S),
                    ((R + 0.45) * math.cos(math.radians(a)) * S, (R + R * math.sin(math.radians(a)) + 0.25) * S)]
            lathe(name + f'Rim{a}', M['ktNeedle'], prof, P(x, y, LAND + zc - R), segs=64)


# ------------------------------------------------------------------ the three towers
T1, T2, T3 = (0.0, -6.0), (-27.0, 14.0), (15.0, 12.0)
needle('mainNeedle', *T1, [(3.8, 0.0), (3.4, 30.0), (2.8, 66.0), (2.4, 100.0), (1.9, 123.0), (1.2, 150.0), (0.55, 172.0), (0.15, 186.5), (0.0, 187.0 - LAND)])
sphere('mainSphere', *T1, 82.0, 16.0, band=(12.0, 26.0))
sphere('viewSphere', *T1, 123.0, 9.5, band=(-12.0, 10.0))
needle('secondNeedle', *T2, [(3.2, 0.0), (2.8, 30.0), (2.3, 62.0), (1.6, 100.0), (0.8, 128.0), (0.12, 146.5), (0.0, 147.0 - LAND)])
sphere('secondSphere', *T2, 70.0, 13.0)
needle('thirdNeedle', *T3, [(2.6, 0.0), (2.2, 30.0), (1.5, 66.0), (0.8, 96.0), (0.1, 112.5), (0.0, 113.0 - LAND)])
for k, z in enumerate((72.0, 84.0, 96.0)):
    r = 1.5 - 0.3 * k
    lathe(f'lights{k}', M['steel'], [((r + 1.0) * S, 0.0), ((r + 1.2) * S, 0.6 * S), ((r + 1.0) * S, 1.2 * S)], P(*T3, LAND + z), segs=24)
    LAMPS = []
    for j in range(8):
        a = 2 * math.pi * j / 8
        q = P(T3[0] + (r + 1.4) * math.cos(a), T3[1] + (r + 1.4) * math.sin(a), LAND + z + 0.6)
        LAMPS.append(((q.x, q.y, q.z), 0.45 * S, 1.0))
    blob_cloud(f'lamps{k}', M['white'], LAMPS, subdivisions=1)
for (x, y), r in ((T1, 9.0), (T2, 7.5), (T3, 6.5)):
    lathe(f'podium{x:.0f}', M['ktNeedle'], [((r + 1.0) * S, 0.0), (r * S, 1.0 * S), (r * S, 3.2 * S), ((r - 1.2) * S, 3.6 * S), (0.0, 3.6 * S)], P(x, y, LAND - 0.3), segs=48)
    WIN = []
    for j in range(12):
        a = 2 * math.pi * j / 12
        q = P(x + r * math.cos(a), y + r * math.sin(a), LAND + 0.8)
        WIN.append((q.x, q.y, q.z, 1.6 * S, 2.0 * S, (math.cos(a), math.sin(a)), 'rect'))
    windows(f'podiumglass{x:.0f}', M['ktGlass'], WIN, depth=0.3 * S)


# ------------------------------------------------------------------ the point of land and the Gulf
def hgt(u, v):
    d = v - coast(u)
    h = LAND * sst(-2.5, 0.5, d)
    return h * (1.0 - sst(RC - 2.6, RC - 0.4, math.hypot(u, v)))


def ground(x, y):
    return hgt(x / S, y / S) * S


def pick(z, nz, x, y):
    u, v = x / S, y / S
    d = v - coast(u)
    if z / S < 0.3:
        return 0
    if d < 1.0:
        return 1
    if d < 9.0:
        return 2
    if math.hypot(u + 4.0, v - 6.0) < 44.0:
        return 2 if (math.hypot(u + 4.0, v - 6.0) < 38.0 or abs(u + 4.0) < 3.0) else 4
    if abs(u * 0.2 - v + 52.0) < 4.0:
        return 2
    return 3


terrain('ground', ground, [M['ktSea'], M['ktRock'], M['ktPave'], M['lawn'], M['ktSand']], pick, rings=220, segs=820)
ROCKS = []
for k in range(260):
    u = rng.uniform(-90.0, 90.0)
    v = coast(u) - rng.uniform(0.5, 2.5)
    if math.hypot(u, v) > RC - 3.0:
        continue
    q = P(u, v, 0.4)
    ROCKS.append(((q.x, q.y, q.z), rng.uniform(0.8, 1.6) * S, 0.7))
blob_cloud('rocks', M['ktRock'], ROCKS, subdivisions=1)

PALMS = []
u = -84.0
while u < 84.0:
    v = coast(u) + 5.5
    if math.hypot(u, v) < RC - 6.0 and math.hypot(u + 4.0, v - 6.0) > 40.0:
        PALMS.append((u, v))
    u += 8.5
for k, (x, y) in enumerate(PALMS + [(-48.0, 30.0), (40.0, 30.0), (-20.0, 52.0), (22.0, 54.0)]):
    if math.hypot(x, y) > RC - 6.0:
        continue
    q = P(x, y, LAND)
    h = rng.uniform(8.0, 10.5)
    cylinder(f'palmtrunk{k}', M['trunk'], 0.35 * S, h * S, (q.x, q.y, q.z), segs=8, r2=0.25 * S)
    blob_cloud(f'palmcrown{k}', M['leaf'], [((q.x + 2.2 * S * math.cos(t), q.y + 2.2 * S * math.sin(t), q.z + (h - 0.6) * S), 2.2 * S, 0.42)
                                             for t in [2 * math.pi * j / 7 + k for j in range(7)]] + [((q.x, q.y, q.z + (h + 0.2) * S), 1.5 * S, 0.7)], subdivisions=2)

dhow = bmesh.new()
DX, DY = -30.0, -52.0
prism_pts = [(DX - 2.6, DY - 10.0), (DX + 2.6, DY - 10.0), (DX + 3.0, DY + 4.0), (DX, DY + 11.0), (DX - 3.0, DY + 4.0)]
add_prism(dhow, [dhow.verts.new(P(x, y, -0.4)) for x, y in prism_pts], [dhow.verts.new(P(x, y, 2.2)) for x, y in prism_pts])
finish('dhow', dhow, M['ktDhow'], smooth_sides=False)
bar('mast', M['trunk'], P(DX, DY + 2.0, 2.2), P(DX, DY + 2.0, 14.0), 0.35 * S)
sail = bmesh.new()
sv = [sail.verts.new(P(x, y, z)) for x, y, z in ((DX + 0.3, DY - 6.0, 3.6), (DX + 0.3, DY + 8.0, 13.5), (DX + 0.3, DY + 3.0, 3.0))]
sail.faces.new(sv)
finish('sail', sail, M['white'], smooth_sides=False)
WAKE = []
for k in range(24):
    t = k / 24.0
    for side in (-1, 1):
        q = P(DX + side * (2.6 + t * 6.0), DY - 10.5 - t * 14.0, 0.1)
        WAKE.append(((q.x, q.y, q.z), (0.9 - 0.4 * t) * S, 0.08))
blob_cloud('wake', M['white'], WAKE, subdivisions=1)

SC = 1.75 * S / 0.075 * 1.5
for k in range(16):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(12.0, 36.0)
    x, y = -4.0 + r * math.cos(a), 6.0 + r * math.sin(a)
    if any(math.hypot(x - tx, y - ty) < 10.0 for tx, ty in (T1, T2, T3)) or y - coast(x) < 3.0:
        continue
    q = P(x, y, LAND)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('kuwait-towers')
