# The Eram Garden in Shiraz, in the high-quality look (hq.py, parts.py), laid out in metres: the Qajar
# palace on its terrace, its two storeys of pointed windows in tiled panels, the friezes of painted tiles
# and the white cornice, the columned porch in the middle of its front, and above the roof the tall
# gable faced in painted tiles; before it the great pool with its jets, then the long stone water channel
# running down the garden between avenues of tall cypresses, with sour-orange trees, rose beds and lawns
# either side. The ground is one piece with the base.
# Run: blender -b --factory-startup -P eram-garden.py -- eram-garden-1024.png 1024 eram-garden.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1730)
PL = Plan(0.056, origin=(0.0, 3.0))
S = PL.S


M['erCobalt'] = cavity(material('erCobalt', '#284f9e', 0.3, vary='#2c57a8', vary_scale=30, coat=0.4), 0.02, 0.6)     # the glazed tiles
M['erTurq'] = cavity(material('erTurq', '#2f9eaa', 0.3, vary='#35a7b2', vary_scale=30, coat=0.4), 0.02, 0.6)
M['erYellow'] = cavity(material('erYellow', '#efc04a', 0.3, coat=0.4), 0.02, 0.6)
M['erPink'] = cavity(material('erPink', '#e79bbb', 0.3, coat=0.4), 0.02, 0.6)
M['erCream'] = cavity(material('erCream', '#f6f0de', 0.3, coat=0.4), 0.02, 0.6)
M['erPlaster'] = cavity(material('erPlaster', '#e9dfc9', 0.75, vary='#e1d6be', vary_scale=12, bump=0.06, bump_scale=200), 0.02, 0.55)
M['erTrim'] = cavity(material('erTrim', '#f4f0e6', 0.55, vary='#ede8dc', vary_scale=14), 0.02, 0.55)
M['erStone'] = cavity(ashlar('erStone', '#d5cdbd', '#c3bba9', '#cec6b5', 2.4, 0.8, S), 0.03, 0.5)
M['erGlass'] = material('erGlass', '#33495a', 0.2, vary='#3d5568', vary_scale=4)
M['erShade'] = material('erShade', '#4a4640', 0.8)
M['erColumn'] = cavity(material('erColumn', '#efe8d8', 0.5), 0.02, 0.55)
M['erWater'] = material('erWater', '#4f8fa8', 0.08, vary='#5c9db5', vary_scale=4, coat=0.9, bump=0.04, bump_scale=40)
M['erJet'] = material('erJet', '#e8f1f4', 0.2, coat=0.6)
M['erCypress'] = material('erCypress', '#2f5a37', 0.85, vary='#29502f', vary_scale=10, bump=0.4, bump_scale=160)
M['erLeaf'] = material('erLeaf', '#3f7a3c', 0.8, vary='#4a8645', vary_scale=14, bump=0.3, bump_scale=160)
M['erOrange'] = material('erOrange', '#f09a1f', 0.5)
M['erRose'] = material('erRose', '#ec9cc0', 0.6)
M['erRoseW'] = material('erRoseW', '#f5f0ea', 0.6)
M['erBed'] = material('erBed', '#4c7a3a', 0.8, vary='#568645', vary_scale=20)

M['erLawn'] = material('erLawn', '#79a74d', 0.9, vary='#6c9a45', vary_scale=12, bump=0.3, bump_scale=200)
M['erPath'] = material('erPath', '#dcc9a5', 0.95, vary='#d1bd98', vary_scale=40, bump=0.3, bump_scale=300)
M['erPave'] = ashlar('erPave', '#d9d0bd', '#bfb5a0', '#d2c9b5', 1.2, 1.2, S)
M['erSoil'] = material('erSoil', '#7a5f45', 0.95, vary='#86694d', vary_scale=12, bump=0.4, bump_scale=120)
M['erSideSand'] = cavity(banded(material('erSideSand', '#c9ac7d', 0.9, vary='#bc9f70', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['erClay'] = banded(material('erClay', '#a8825c', 0.92, vary='#9a7552', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

WZ = -0.35                                       # the water
POOL = (-8.0, -7.0, 8.0, 3.0)                    # the great pool
CH = 1.2                                         # the channel's half width
TZ = 1.2                                         # the palace's terrace
PY0 = 9.0                                        # the palace's front
CYP = 7.2                                        # the cypress avenues' distance from the axis


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def in_water(X, Y):
    return POOL[0] < X < POOL[2] and POOL[1] < Y < POOL[3] or abs(X) < CH and Y < POOL[1] + 0.5


# ------------------------------------------------------------------ the ground: pool and channel, paving, walks, lawns
def gh(X, Y):
    return WZ if in_water(X, Y) else 0.0


NAMES = ['erLawn', 'erPath', 'erPave', 'erWater', 'erSoil', 'erSideSand', 'erClay']
LAWN, PATH, PAVE, WATER, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if in_water(X, Y):
        return WATER
    if POOL[0] - 2.6 < X < POOL[2] + 2.6 and POOL[1] - 2.6 < Y < PY0 or abs(X) < CH + 2.6 and Y < POOL[1]:
        return PAVE
    if abs(abs(X) - CYP) < 1.3 or abs(abs(X) - 16.0) < 1.2 or abs(Y + 17.0) < 1.2 or Y > 6.5:
        return PATH
    return LAWN


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SPOTS = []

# ------------------------------------------------------------------ the pool, its jets, the channel
pool = [(POOL[0], POOL[1]), (POOL[2], POOL[1]), (POOL[2], POOL[3]), (POOL[0], POOL[3])]
K.band('stone', pool, WZ - 0.4, 0.3, 0.55)
for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
    K.blob('jet', x, -2.0, WZ + 0.9, 0.12, 9.0)
    K.blob('jet', x, -2.0, WZ + 0.05, 0.35, 0.2)
for sx in (-1, 1):                               # the channel's stone kerbs, running off down the garden
    xa, xb = sorted((sx * CH, sx * (CH + 0.45)))
    K.clipped('stone', [(xa, -60.0), (xb, -60.0), (xb, POOL[1] - 0.5), (xa, POOL[1] - 0.5)], WZ - 0.4, 0.25)
for y in (-12.0, -17.0, -22.0):
    K.blob('jet', 0.0, y, WZ + 0.55, 0.1, 6.0)
    K.blob('jet', 0.0, y, WZ + 0.03, 0.28, 0.2)
K.box('stone', -2.2, -18.2, 2.2, -15.8, WZ - 0.3, 0.3)
K.box('water', -1.7, -17.7, 1.7, -16.3, 0.0, 0.32)
K.blob('jet', 0.0, -17.0, 1.2, 0.12, 6.0)

# ------------------------------------------------------------------ the painted tiles: framed panels, spandrels, friezes
def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def lozenge(cu, cz, a, c):
    return [(cu, cz - c), (cu + a, cz), (cu, cz + c), (cu - a, cz)]


def disc(cu, cz, r, n=28):
    return [(cu + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def star(cu, cz, r0, r1, n=8):
    return [(cu + (r0, r1)[k % 2] * math.cos(math.pi * k / n + math.pi / 2), cz + (r0, r1)[k % 2] * math.sin(math.pi * k / n + math.pi / 2))
            for k in range(2 * n)]


def tiles(x, y, nx, ny, layers, d0=-0.03):
    """Tile pieces set into a wall: (role, how far out of the wall, outline as (u, z)) each, every layer
    standing a little further out than the one it lies on, so no two faces share a plane."""
    for role, d, outline in layers:
        K.relief(role, x, y, nx, ny, d0, d, outline)


def framed(u0, z0, u1, z1, ground, medal, heart, piece, b=0.07):
    """One framed panel's pieces inside its yellow border: the ground, a lozenge medallion with its heart
    and a corner piece in each corner, all symmetric."""
    gu0, gz0, gu1, gz1 = u0 + b, z0 + b, u1 - b, z1 - b
    cu, cz = (u0 + u1) / 2, (z0 + z1) / 2
    a, c = 0.36 * (gu1 - gu0), 0.36 * (gz1 - gz0)
    k = 0.3 * min(gu1 - gu0, gz1 - gz0)
    out = [(ground, 0.05, rect(gu0, gz0, gu1, gz1)), (medal, 0.07, lozenge(cu, cz, a, c)), (heart, 0.09, lozenge(cu, cz, a * 0.42, c * 0.42))]
    for su, sz, du, dz in ((gu0 + 0.02, gz0 + 0.02, k, k), (gu1 - 0.02, gz0 + 0.02, -k, k), (gu1 - 0.02, gz1 - 0.02, -k, -k), (gu0 + 0.02, gz1 - 0.02, k, -k)):
        out.append((piece, 0.065, [(su, sz), (su + du, sz), (su, sz + dz)]))
    return out


def frieze(x, y, nx, ny, u0, u1, z0, z1, n, ground='cobalt', medal='yellow', heart='pink', piece='turq'):
    """A frieze of n framed panels in a row under one yellow border."""
    w = (u1 - u0) / n
    layers = [('yellow', 0.03, rect(u0, z0, u1, z1))]
    for k in range(n):
        layers += framed(u0 + k * w + (0.035 if k else 0.0), z0, u0 + (k + 1) * w - (0.035 if k < n - 1 else 0.0), z1, ground, medal, heart, piece)
    tiles(x, y, nx, ny, layers)


def arch_panel(x, y, nx, ny, z0, hw, top, ft, a, sill=True):
    """The tiled panel round a pointed window or door: a yellow border, the cobalt ground, a yellow lozenge
    with a pink heart in each spandrel, a cream one with a turquoise heart over the apex (ft, the top of
    the frame) and a turquoise line under the sill."""
    b = 0.09
    room = top - b - ft
    c, cz, su = room * 0.6 - 0.04, ft + room * 0.4, hw - b - a - 0.04
    c2, cz2 = room * 0.45 - 0.04, ft + room * 0.55
    layers = [('yellow', 0.03, rect(-hw, z0, hw, top)), ('cobalt', 0.05, rect(-hw + b, z0 + b, hw - b, top - b)),
              ('cream', 0.07, lozenge(0.0, cz2, c2 * 0.6, c2)), ('turq', 0.09, lozenge(0.0, cz2, c2 * 0.25, c2 * 0.42))]
    for s in (-1, 1):
        layers += [('yellow', 0.07, lozenge(s * su, cz, a, c)), ('pink', 0.09, lozenge(s * su, cz, a * 0.42, c * 0.42))]
    if sill:
        layers.append(('turq', 0.07, rect(-hw + b + 0.1, z0 + b + 0.08, hw - b - 0.1, z0 + b + 0.2)))
    tiles(x, y, nx, ny, layers)


def tiled_window(x, y, nx, ny, z, w, h, top):
    """A pointed window with its bars in its tiled panel."""
    m = max(0.18, min(w, h) * 0.14)
    arch_panel(x, y, nx, ny, z - 0.5, w / 2 + m + 0.32, top, z + h + m, 0.21)
    K.window(x, y, z, w, h, nx, ny, shape='pointed', frame='trim', glass='glass', sill=False, bars=True, depth=0.24)


# ------------------------------------------------------------------ the palace: terrace, block, windows in tiled panels, friezes
K.box('stone', -16.5, 6.4, 16.5, 20.0, -0.2, TZ)
for k in range(4):
    K.box('stone', -5.5 - 0.3 * k, 6.4 - 0.4 * (k + 1), 5.5 + 0.3 * k, 6.45, -0.2, TZ - 0.3 * (k + 1) + 0.02)
K.box('plaster', -15.0, PY0, 15.0, 19.0, TZ - 0.1, 13.0)
K.box('plaster', -5.6, 7.6, 5.6, PY0 + 0.1, TZ - 0.1, 13.0)
K.band('trim', [(-15.0, PY0), (15.0, PY0), (15.0, 19.0), (-15.0, 19.0)], 12.4, 13.0, 0.35)
K.band('trim', [(-15.0, PY0), (15.0, PY0), (15.0, 19.0), (-15.0, 19.0)], 13.0, 13.7, 0.05)
K.band('trim', [(-5.6, 7.6), (5.6, 7.6), (5.6, PY0), (-5.6, PY0)], 12.4, 13.0, 0.35)
K.band('trim', [(-15.0, PY0), (15.0, PY0), (15.0, 19.0), (-15.0, 19.0)], TZ - 0.1, TZ + 0.5, 0.12)
FLOORS = ((2.4, 3.2, 6.4), (8.0, 2.7, 11.45))     # each storey's windows: sill, height, the top of their panels
for sx in (-1, 1):
    xa, xb = sorted((sx * 5.62, sx * 14.95))
    frieze(0.0, PY0, 0.0, -1.0, xa, xb, 11.5, 12.35, 7)
    frieze(0.0, PY0, 0.0, -1.0, xa, xb, 6.55, 7.15, 7, ground='turq', medal='cobalt', heart='yellow', piece='cobalt')
    frieze(sx * 15.0, 14.0, float(sx), 0.0, -4.95, 4.95, 11.5, 12.35, 4)
    frieze(sx * 15.0, 14.0, float(sx), 0.0, -4.95, 4.95, 6.55, 7.15, 4, ground='turq', medal='cobalt', heart='yellow', piece='cobalt')
    for x in (sx * 7.4, sx * 10.0, sx * 12.6):
        for z, h, top in FLOORS:
            tiled_window(x, PY0, 0.0, -1.0, z, 1.3, h, top)
    for y in (11.6, 16.4):
        for z, h, top in FLOORS:
            tiled_window(sx * 15.0, y, float(sx), 0.0, z, 1.3, h, top)
frieze(0.0, 7.6, 0.0, -1.0, -5.58, 5.58, 11.5, 12.35, 8)

# ------------------------------------------------------------------ the columned porch and the iwan behind it
for x in (-4.6, -2.75, -0.92, 0.92, 2.75, 4.6):
    cylinder(f'column{x:+.1f}', M['erColumn'], 0.28 * S, (8.0 - TZ) * S, PL.p(x, 6.9, TZ), segs=16, r2=0.22 * S)
    K.box('trim', x - 0.42, 6.48, x + 0.42, 7.32, TZ, TZ + 0.5)
    lathe(f'capital{x:+.1f}', M['erColumn'], [(0.22 * S, 0.0), (0.5 * S, 0.45 * S), (0.55 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(x, 6.9, 7.95), segs=12)
K.box('trim', -5.4, 6.3, 5.4, 7.7, 8.5, 9.3)
frieze(0.0, 6.3, 0.0, -1.0, -5.2, 5.2, 8.55, 9.25, 7)
K.parapet([(-5.3, 6.45), (5.3, 6.45)], 9.3, h=0.9, spacing=0.45, role='trim')
arch_panel(0.0, 7.6, 0.0, -1.0, TZ + 0.3, 2.3, 7.9, TZ + 4.9, 0.42, sill=False)
K.opening('trim', 0.0, 7.6, TZ + 0.3, 2.6, 4.6, 0.0, -1.0, 'pointed', 0.18)
K.opening('shade', 0.0, 7.6, TZ + 0.4, 2.2, 4.4, 0.0, -1.0, 'pointed', 0.24)
for x in (-3.4, 3.4):
    m = 0.18
    arch_panel(x, 7.6, 0.0, -1.0, 2.1, 0.55 + m + 0.25, 6.5, 2.6 + 3.0 + m, 0.17)
    K.window(x, 7.6, 2.6, 1.1, 3.0, 0.0, -1.0, shape='pointed', frame='trim', glass='glass', sill=False, bars=True, depth=0.24)
for x in (-2.6, 0.0, 2.6):
    tiled_window(x, 7.6, 0.0, -1.0, 9.4, 1.3, 1.5, 11.45)

# ------------------------------------------------------------------ the tiled gable over the roof: one framed composition
GZ, GT = 13.0, 21.5
K.prism_y('plaster', 7.7, 9.6, [(-6.4, GZ - 0.1), (6.4, GZ - 0.1), (0.0, GT)])
K.relief('trim', 0.0, 7.7, 0.0, -1.0, -0.02, 0.35, [(-6.6, GZ - 0.1), (6.6, GZ - 0.1), (0.0, GT + 0.25)])
BORDER = [(-5.75, GZ + 0.4), (5.75, GZ + 0.4), (0.0, GT - 0.85)]
GABLE = [('yellow', 0.38, BORDER), ('cobalt', 0.41, offset_outline(BORDER, -0.16)),
         ('yellow', 0.44, disc(0.0, 16.1, 1.5)), ('turq', 0.47, disc(0.0, 16.1, 1.28)), ('cream', 0.5, star(0.0, 16.1, 1.08, 0.62)),
         ('pink', 0.53, disc(0.0, 16.1, 0.42)), ('yellow', 0.56, disc(0.0, 16.1, 0.18)),
         ('yellow', 0.44, lozenge(0.0, 18.6, 0.3, 0.5)), ('pink', 0.47, lozenge(0.0, 18.6, 0.12, 0.2))]
for s in (-1, 1):
    u, z = s * 3.3, 14.55
    GABLE += [('pink', 0.44, lozenge(u - 0.38, z, 0.32, 0.16)), ('pink', 0.44, lozenge(u + 0.38, z, 0.32, 0.16)),
              ('pink', 0.44, lozenge(u, z - 0.38, 0.16, 0.32)), ('pink', 0.44, lozenge(u, z + 0.38, 0.16, 0.32)),
              ('yellow', 0.47, disc(u, z, 0.17, 16))]
    GABLE += [('turq', 0.44, lozenge(u + du, z + dz, 0.14, 0.14)) for du in (-0.45, 0.45) for dz in (-0.45, 0.45)]
    GABLE += [('turq', 0.44, lozenge(s * 2.0, 17.4, 0.15, 0.32)), ('pink', 0.44, lozenge(s * 1.9, 14.0, 0.15, 0.28))]
tiles(0.0, 7.7, 0.0, -1.0, GABLE, d0=-0.02)
K.relief('trim', 0.0, 7.7, 0.0, -1.0, -0.02, 0.5, [(-5.5, GZ + 0.3), (5.5, GZ + 0.3), (5.5, GZ + 0.55), (-5.5, GZ + 0.55)])
K.blob('trim', 0.0, 7.5, GT + 0.5, 0.45, 1.2)

# ------------------------------------------------------------------ cypress avenues, orange trees, rose beds, the trees behind
def cypress(x, y, h):
    """A cypress of Shiraz: a short trunk and a tall, narrow flame of dark green."""
    cylinder(f'cyp{x:+.0f}{y:+.0f}', M['trunk'], 0.2 * S, 1.6 * S, PL.p(x, y, 0.0), segs=8)
    K.blob('cypress', x, y, h * 0.42, 0.85, h * 0.42 / 0.85)
    K.blob('cypress', x, y, h * 0.8, 0.5, h * 0.24 / 0.5)


def orange(x, y):
    """A sour-orange tree: a round, dense crown hung with fruit."""
    cylinder(f'orange{x:+.0f}{y:+.0f}', M['trunk'], 0.16 * S, 1.6 * S, PL.p(x, y, 0.0), segs=8)
    K.blob('leaf', x, y, 2.9, 1.6, 0.95)
    for k in range(7):
        a, b = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3), rng.uniform(-0.5, 0.8)
        K.blob('orange', x + 1.45 * math.cos(a) * math.cos(b * 0.6), y + 1.45 * math.sin(a) * math.cos(b * 0.6), 2.9 + 1.2 * b, 0.17)


for y in [-9.0 - 4.6 * k for k in range(5)]:
    for sx in (-1, 1):
        if PL.r(sx * CYP, y) < PL.reach - 1.6:
            cypress(sx * CYP, y, rng.uniform(9.5, 10.5))
for sx in (-1, 1):
    for x, y in ((11.0, -10.0), (11.0, -14.5), (11.0, -21.5), (21.0, -10.0), (21.0, -14.5), (21.0, -3.5), (11.0, -3.5), (20.0, 3.0)):
        if PL.r(sx * x, y) < PL.reach - 2.2:
            orange(sx * x, y)
    for x0, x1, y0, y1 in ((8.6, 14.0, -6.5, -5.2), (8.6, 14.0, -13.0, -11.6), (17.6, 23.0, -6.5, -5.2), (8.6, 14.0, -20.0, -18.6)):
        xa, xb = sorted((sx * x0, sx * x1))
        if PL.r(xb if sx > 0 else xa, y0) < PL.reach - 1.0:
            K.box('bed', xa, y0, xb, y1, 0.0, 0.35)
            for k in range(int((x1 - x0) / 0.5)):
                K.blob('rose' if k % 3 else 'roseW', xa + 0.25 + 0.5 * k, (y0 + y1) / 2 + rng.uniform(-0.3, 0.3), 0.5, 0.24, 0.9)
for x, y in ((-20.0, 15.0), (20.0, 15.0), (-12.0, 23.5), (12.0, 23.5), (0.0, 25.5), (-24.0, 6.0), (24.0, 6.0)):
    if PL.r(x, y) < PL.reach - 1.6:
        cypress(x, y, rng.uniform(13.0, 15.0))
SPOTS += [(2.6, -9.0), (-2.8, -13.5), (3.0, -20.0), (-3.0, -24.0), (-8.5, 4.5), (7.5, 4.8), (1.5, 5.2), (-16.0, -8.0), (16.0, -16.0), (-3.0, 7.0, TZ),
          (4.0, 7.2, TZ)]
K.people(SPOTS, PL.people_scale(), seed=1730)
K.build({'stone': M['erStone'], 'plaster': M['erPlaster'], 'trim': M['erTrim'], 'cobalt': M['erCobalt'], 'turq': M['erTurq'], 'yellow': M['erYellow'], 'pink': M['erPink'],
         'cream': M['erCream'], 'glass': M['erGlass'],
         'shade': M['erShade'], 'jet': M['erJet'], 'water': M['erWater'], 'cypress': M['erCypress'], 'leaf': M['erLeaf'], 'orange': M['erOrange'],
         'rose': M['erRose'], 'roseW': M['erRoseW'], 'bed': M['erBed']})
TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('eram-garden')
