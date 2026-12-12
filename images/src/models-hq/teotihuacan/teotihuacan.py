# Teotihuacan in the high-quality look (hq.py), laid out in metres and seen from the south-west: the
# Pyramid of the Sun in its sloping terraces, the stairway up its west face and the platform at its
# foot; the Avenue of the Dead running north past it between the low stepped platforms; the Pyramid of
# the Moon at the avenue's end (brought nearer than it is, so both stand on the base), its own front
# platform and stair; the dry grass and agaves of the valley, Cerro Gordo rising behind, and people.
# Run: blender -b --factory-startup -P teotihuacan.py -- teotihuacan-1024.png 1024 teotihuacan.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(100)
M['tezontle'] = cavity(masonry('teotihuacanStone', '#6d6157', '#463d36', scale=70, rough=0.9, vary='#62564c'), 0.03, 0.4)
M['tezontleLight'] = cavity(material('teotihuacanLight', '#9c8f80', 0.9, vary='#8f8272', vary_scale=40, bump=0.3, bump_scale=200), 0.03, 0.5)
M['tezontleDark'] = material('teotihuacanDark', '#3e3630', 0.9, vary='#463d36', vary_scale=40)
M['dryGrassT'] = material('dryGrassT', '#a29d57', 0.9, vary='#878546', vary_scale=7, bump=0.3, bump_scale=200)
M['pirul'] = material('pirul', '#5f7f3a', 0.85, vary='#6e8d45', vary_scale=18, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['dryGrassT']
M['avenue'] = material('avenueOfTheDead', '#c9bfae', 0.9, vary='#bdb2a0', vary_scale=40, bump=0.2, bump_scale=300)
M['agave'] = material('agave', '#6f9a8a', 0.7, vary='#7aa596', vary_scale=20)
M['cerro'] = material('cerroGordo', '#8f8a5c', 0.9, vary='#7f7a50', vary_scale=12, bump=0.4, bump_scale=120)

S = 0.0058              # metres to the tile's units


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ground(x, y):
    return 30.0 * smooth((y - 205.0) / 50.0) * smooth((1.0 - abs(x + 60.0) / 220.0) * 2.0)


def H(x, y):
    rim = smooth((1.48 - math.hypot(x, y)) / 0.1)
    return (ground(x / S, y / S) + 0.6) * S * rim


AV = (-95.0, 20.0)      # the avenue's middle line (x) and half width


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    if abs(mx - AV[0]) < AV[1] and my < 95.0:
        return 1
    return 2 if ground(mx, my) > 4.0 else 0


land = terrain('valley', H, [M['dryGrassT'], M['avenue'], M['cerro']], pick, rings=200, segs=500)
Z0 = G + 0.6 * S
BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def tiers(name, cx, cy, half_x, half_y, levels, mat):
    """A stepped pyramid: its terraces as sloping frustums, each `levels` entry (its top's height, how far its
    sides slope in), from the ground up; returns the top's half widths and height."""
    z0 = -0.5
    hx, hy = half_x, half_y
    for k, (z1, slope) in enumerate(levels):
        top_x, top_y = hx - slope, hy - slope
        bm_ = bmesh.new()
        lo = [bm_.verts.new(P(cx + sx * hx, cy + sy * hy, z0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [bm_.verts.new(P(cx + sx * top_x, cy + sy * top_y, z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        add_prism(bm_, lo, hi)
        finish(f'{name}Tier{k}', bm_, mat, smooth_sides=False)
        bm_ = bmesh.new()                            # the light stone ledge round the terrace's top
        lo = [bm_.verts.new(P(cx + sx * (top_x + 0.9), cy + sy * (top_y + 0.9), z1 - 1.3)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [bm_.verts.new(P(cx + sx * (top_x + 0.9), cy + sy * (top_y + 0.9), z1 + 0.15)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        add_prism(bm_, lo, hi)
        finish(f'{name}Ledge{k}', bm_, M['tezontleLight'], smooth_sides=False)
        hx, hy = top_x - 4.0, top_y - 4.0          # each terrace set back from the one below
        z0 = z1 - 0.2
    return hx + 4.0, hy + 4.0, z0 + 0.2


def stair(name, x0, x1, y0, y1, z0, z1, axis):
    """A straight stairway from (x0|y0, z0) to (x1|y1, z1), its steps along `axis` ('x' or 'y')."""
    n = max(4, int(abs(z1 - z0) / 1.2))
    bm_ = bmesh.new()
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        if axis == 'x':
            xa, xb = x0 + (x1 - x0) * t0, x1
            q = (min(xa, xb), max(xa, xb), y0, y1)
        else:
            ya, yb = y0 + (y1 - y0) * t0, y1
            q = (x0, x1, min(ya, yb), max(ya, yb))
        zt = z0 + (z1 - z0) * t1
        bmesh.ops.create_cube(bm_, size=1.0, matrix=Matrix.Translation(P((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, (z0 + zt) / 2)) @ Matrix.Diagonal(((q[1] - q[0]) * S, (q[3] - q[2]) * S, (zt - z0) * S, 1)))
    finish(name, bm_, M['tezontleLight'], smooth_sides=False)
    bm_ = bmesh.new()                                # the balustrades (alfardas) either side, a step higher
    w = 1.4
    for side in (0, 1):
        if axis == 'x':
            ya, yb = (y0 - w, y0) if side == 0 else (y1, y1 + w)
            sec = [(x0, z0), (x1, z1 + 0.9), (x1, z0), (x0, z0)]
            f = [bm_.verts.new(P(x0, ya, z0)), bm_.verts.new(P(x1, ya, z0)), bm_.verts.new(P(x1, ya, z1 + 1.0)), bm_.verts.new(P(x0, ya, z0 + 1.0))]
            g = [bm_.verts.new(P(x0, yb, z0)), bm_.verts.new(P(x1, yb, z0)), bm_.verts.new(P(x1, yb, z1 + 1.0)), bm_.verts.new(P(x0, yb, z0 + 1.0))]
        else:
            xa, xb = (x0 - w, x0) if side == 0 else (x1, x1 + w)
            f = [bm_.verts.new(P(xa, y0, z0)), bm_.verts.new(P(xa, y1, z0)), bm_.verts.new(P(xa, y1, z1 + 1.0)), bm_.verts.new(P(xa, y0, z0 + 1.0))]
            g = [bm_.verts.new(P(xb, y0, z0)), bm_.verts.new(P(xb, y1, z0)), bm_.verts.new(P(xb, y1, z1 + 1.0)), bm_.verts.new(P(xb, y0, z0 + 1.0))]
        add_prism(bm_, f, g)
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    finish(name + 'Alfardas', bm_, M['tezontle'], smooth_sides=False)


def taltab(name, cx, cy, hx, hy, levels):
    """A platform in the talud-tablero: each level a sloping talud, then over it the upright tablero,
    a dark sunk panel in a light stone frame, standing a little proud of the slope."""
    z0 = -0.5
    for k, (tal, tab, inset) in enumerate(levels):
        bm_ = bmesh.new()
        lo = [bm_.verts.new(P(cx + sx * hx, cy + sy * hy, z0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hi = [bm_.verts.new(P(cx + sx * (hx - inset), cy + sy * (hy - inset), z0 + tal)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        add_prism(bm_, lo, hi)
        finish(f'{name}Talud{k}', bm_, M['tezontle'], smooth_sides=False)
        za, zb = z0 + tal, z0 + tal + tab
        ox, oy = hx - inset + 0.6, hy - inset + 0.6
        one = bmesh.new()
        for z_lo, z_hi in ((za, za + 0.5), (zb - 0.6, zb)):
            bmesh.ops.create_cube(one, size=1.0, matrix=Matrix.Translation(P(cx, cy, (z_lo + z_hi) / 2)) @ Matrix.Diagonal((2 * ox * S, 2 * oy * S, (z_hi - z_lo) * S, 1)))
        for sx in (-1, 1):
            for sy in (-1, 1):
                bmesh.ops.create_cube(one, size=1.0, matrix=Matrix.Translation(P(cx + sx * (ox - 0.4), cy + sy * (oy - 0.4), (za + zb) / 2)) @ Matrix.Diagonal((0.8 * S, 0.8 * S, (zb - za) * S, 1)))
        finish(f'{name}Frame{k}', one, M['tezontleLight'], smooth_sides=False)
        box(f'{name}Panel{k}', M['tezontleDark'], P(cx, cy, (za + zb) / 2), (2 * (ox - 0.35) * S, 2 * (oy - 0.35) * S, (zb - za - 0.2) * S), bevel=0)
        hx, hy = ox - 1.6, oy - 1.6
        z0 = zb - 0.05
    return z0


# ------------------------------------------------------------------ the Pyramid of the Sun, its stairway up the west face, the platform at its foot
SX, SY = 25.0, -35.0
hx, hy, ztop = tiers('sun', SX, SY, 112.0, 112.0, ((20.0, 22.0), (38.0, 18.0), (50.0, 14.0), (60.0, 10.0), (65.0, 4.0)), M['tezontle'])
box('sunSummit', M['tezontleLight'], P(SX, SY, ztop + 0.5), (2 * hx * S, 2 * hy * S, 1.0 * S), bevel=0)
# the stairway climbs the west face in flights, terrace by terrace
FLIGHTS = ((-112.0, -90.0, -0.5, 20.0), (-86.0, -68.0, 19.8, 38.0), (-64.0, -50.0, 37.8, 50.0), (-46.0, -36.0, 49.8, 60.0), (-32.0, -28.0, 59.8, 65.0))
for k, (xa, xb, za, zb) in enumerate(FLIGHTS):
    stair(f'sunStair{k}', SX + xa, SX + xb, SY - 9.0, SY + 9.0, za, zb, 'x')
taltab('sunAdosada', SX - 132.0, SY, 20.0, 62.0, ((3.4, 4.6, 1.5), (3.0, 4.0, 1.2)))
stair('adosadaStair', SX - 152.0, SX - 140.0, SY - 7.0, SY + 7.0, -0.5, 16.0, 'x')

# ------------------------------------------------------------------ the Avenue of the Dead and the low platforms along it
for k, y in enumerate(range(-200, 95, 42)):
    for side in (-1, 1):
        x = AV[0] + side * (AV[1] + 14.0)
        if side > 0 and SY - 150.0 < y < SY + 120.0:
            continue
        if math.hypot(x, y) * S > 1.34:
            continue
        ztop_p = taltab(f'platform{k}{side}', x, float(y), 11.0, 15.0, ((2.2, 3.0, 1.2), (2.0, 2.6, 1.0)))
        stair(f'platformStair{k}{side}', x - side * 13.5, x - side * 10.0, y - 3.0, y + 3.0, -0.5, ztop_p, 'x')

# ------------------------------------------------------------------ the Pyramid of the Moon at the avenue's end
MX, MY = AV[0], 150.0
tiers('moon', MX, MY, 52.0, 48.0, ((14.0, 9.0), (25.0, 8.0), (34.0, 6.0), (40.0, 4.0)), M['tezontle'])
taltab('moonPlatform', MX, MY - 60.0, 26.0, 14.0, ((3.0, 4.0, 1.5), (2.6, 3.4, 1.2)))
stair('moonPlatformStair', MX - 7.0, MX + 7.0, MY - 76.0, MY - 66.0, -0.5, 15.0, 'y')
for k, (ya, yb, za, zb) in enumerate(((-48.0, -36.0, -0.5, 14.0), (-34.0, -26.0, 13.8, 25.0), (-24.0, -18.0, 24.8, 34.0), (-16.0, -12.0, 33.8, 40.0))):
    stair(f'moonStair{k}', MX - 6.0, MX + 6.0, MY + ya, MY + yb, za, zb, 'y')

# ------------------------------------------------------------------ agaves in the dry grass, people on the avenue and the pyramid
AG = bmesh.new()
for p in range(260):
    x, y = rng.uniform(-240.0, 240.0), rng.uniform(-240.0, 200.0)
    if math.hypot(x, y) * S > 1.36 or abs(x - AV[0]) < AV[1] + 30.0 or (abs(x - SX) < 125.0 and abs(y - SY) < 125.0) or (abs(x - MX) < 60.0 and y > MY - 80.0):
        continue
    for k in range(7):
        a = 2 * math.pi * k / 7 + p
        bmesh.ops.create_cone(AG, cap_ends=True, segments=4, radius1=0.5 * S, radius2=0.0, depth=3.2 * S,
                              matrix=Matrix.Translation(P(x, y, ground(x, y) + 1.2)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(0.7, 4, 'Y'))
finish('agaves', AG, M['agave'], smooth_sides=False)
TREES = []
for t in range(3000):
    x, y = rng.uniform(-240.0, 240.0), rng.uniform(-240.0, 200.0)
    if math.hypot(x, y) * S > 1.3 or abs(x - AV[0]) < AV[1] + 32.0 or (abs(x - SX) < 135.0 and abs(y - SY) < 130.0) or (abs(x - MX) < 66.0 and y > MY - 90.0):
        continue
    if (abs(x - (SX - 132.0)) < 36.0 and abs(y - SY) < 74.0) or any(math.hypot(x - a, y - b) < 26.0 for a, b in TREES):
        continue
    TREES.append((x, y))
    if len(TREES) >= 22:
        break
for k, (x, y) in enumerate(TREES):
    c = P(x, y, ground(x, y) - 0.3)
    tree(f'pirul{k}', c.x, c.y, h=rng.uniform(9.0, 12.0) * S, r=rng.uniform(6.0, 8.0) * S, mat='pirul', z=c.z)
for k, (x, y, z) in enumerate(((AV[0] - 5.0, -120.0, 0.0), (AV[0] + 6.0, -60.0, 0.0), (AV[0] - 3.0, 20.0, 0.0), (SX - 50.0, SY + 2.0, 50.0), (SX - 30.0, SY - 3.0, 65.0), (SX, SY + 10.0, 65.5))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green')[k % 4], z=c.z, scale=0.9)

R = Matrix.Rotation(math.radians(-32.0 + 30.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('teotihuacan')
