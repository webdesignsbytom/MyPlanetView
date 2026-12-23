# A decorated farmhouse of Hälsingland, in the high-quality look (hq.py, parts.py), laid out in metres:
# the big two-storey timber house in pale yellow panelling on its granite plinth, its white corner boards,
# window frames and crowned windows, the painted two-storey porch in the middle of its front with its
# carved posts, its blue door and fretwork gable; round the farmyard the dark ochre bakehouse, the grey
# timber barn with its great doors and hay loft, the storehouse on its stilts, the well with its sweep,
# the flagpole, the roundpole fence, birches and people. The ground is one piece with the base.
# Run: blender -b --factory-startup -P halsingland.py -- halsingland-1024.png 1024 halsingland.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1612)
PL = Plan(0.064, origin=(0.0, 0.0))
S = PL.S


def boards(name, hexc, vary, scale=0.22):
    """Timber panelling: horizontal boards, each lap a soft shadow line."""
    return cavity(banded(material(name, hexc, 0.75, vary=vary, vary_scale=18, bump=0.15, bump_scale=160), 'Z', 0.314 / (scale * S), strength=0.3), 0.02, 0.5)


M['hsYellow'] = boards('hsYellow', '#ead8a0', '#e3d097')
M['hsOchre'] = boards('hsOchre', '#b8893f', '#ad7f38')
M['hsGrey'] = boards('hsGrey', '#8f8a7d', '#857f72', 0.3)
M['hsPorch'] = boards('hsPorch', '#b9cfde', '#b0c6d6', 0.18)
M['hsTrim'] = cavity(material('hsTrim', '#f4f1e8', 0.55, vary='#ece8dd', vary_scale=14), 0.02, 0.55)
M['hsGreen'] = cavity(material('hsGreen', '#3f7a5a', 0.5, vary='#38704f', vary_scale=14), 0.02, 0.55)
M['hsBlue'] = cavity(material('hsBlue', '#3c6aa3', 0.45, vary='#365f93', vary_scale=14), 0.02, 0.55)
M['hsDeco'] = material('hsDeco', '#e3b23c', 0.5)
M['hsRoof'] = cavity(banded(material('hsRoof', '#4d5155', 0.6, vary='#45494d', vary_scale=12, bump=0.2, bump_scale=150), 'X', 0.314 / (0.35 * S), strength=0.2), 0.02, 0.5)
M['hsGranite'] = cavity(material('hsGranite', '#a8a49c', 0.85, vary='#97938b', vary_scale=40, bump=0.5, bump_scale=90), 0.03, 0.5)
M['hsGlass'] = material('hsGlass', '#3f4b57', 0.2, vary='#4a5866', vary_scale=4)
M['hsDark'] = material('hsDark', '#2f2b27', 0.8)
M['hsBirch'] = material('hsBirch', '#eeebe2', 0.7, vary='#d9d5ca', vary_scale=60)
M['hsBirchLeaf'] = material('hsBirchLeaf', '#8fbf58', 0.8, vary='#80b04d', vary_scale=14, bump=0.3, bump_scale=160)
M['hsPole'] = material('hsPole', '#8b7c66', 0.85, vary='#7d6f5a', vary_scale=30)
M['hsWood'] = material('hsWood', '#a07a52', 0.8, vary='#8f6c47', vary_scale=30)
M['hsFlagBlue'] = material('hsFlagBlue', '#2f5f9e', 0.6)
M['hsFlagYellow'] = material('hsFlagYellow', '#f0c330', 0.6)
M['hsFlowerW'] = material('hsFlowerW', '#f2f0e8', 0.7)
M['hsFlowerY'] = material('hsFlowerY', '#f1c94a', 0.7)
M['hsFlowerB'] = material('hsFlowerB', '#7d8fd6', 0.7)
M['hsBed'] = material('hsBed', '#4f7d3c', 0.8, vary='#5a8a45', vary_scale=20)

M['hsLawn'] = material('hsLawn', '#78a54d', 0.9, vary='#6b9844', vary_scale=12, bump=0.3, bump_scale=200)
M['hsMeadow'] = material('hsMeadow', '#8aae55', 0.9, vary='#9bb862', vary_scale=8, bump=0.4, bump_scale=200)
M['hsYard'] = material('hsYard', '#cbbb94', 0.95, vary='#c0af88', vary_scale=40, bump=0.3, bump_scale=300)
M['hsTrack'] = material('hsTrack', '#b39a76', 0.95, vary='#a68d6a', vary_scale=30, bump=0.4, bump_scale=250)
M['hsSoil'] = material('hsSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['hsSideSand'] = cavity(banded(material('hsSideSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['hsClay'] = banded(material('hsClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

X0, X1, Y0, Y1 = -9.0, 9.0, 3.75, 12.25          # the main house
EAVE, RIDGE = 7.0, 11.0
PX = 2.2                                         # the porch's half width
PY = 1.2                                         # its front


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: meadow, lawn, the yard and the track
NAMES = ['hsLawn', 'hsMeadow', 'hsYard', 'hsTrack', 'hsSoil', 'hsSideSand', 'hsClay']
LAWN, MEADOW, YARD, TRACK, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if -11.0 < X < 10.5 and -8.5 < Y < 3.8:
        return YARD
    if abs(X - 0.6 * math.sin(Y / 4.0)) < 1.7 and Y < -8.0:
        return TRACK
    if Y < -18.6 or X > 18.5 or Y > 14.0:
        return MEADOW
    return LAWN


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    if z > -0.008:
        return pick(z, 1.0, x, y)
    if z > -0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: 0.0, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SPOTS = []


def chevron(a0, a1, eave, ridge, over=0.5, t=0.28):
    """A gabled roof's section from a0 to a1: its two slopes, t thick, overhanging the walls by `over`."""
    c = (a0 + a1) / 2
    zl = eave - over * (ridge - eave) / (c - a0)
    return [(a0 - over, zl), (c, ridge), (a1 + over, zl), (a1 + over, zl + t), (c, ridge + t), (a0 - over, zl + t)]


def gabled(wall, roof, x0, y0, x1, y1, eave, ridge, along_x=True, plinth=0.6, over=0.5):
    """A timber building: granite plinth, walls to the eaves, flush gables, a roof of two slopes with
    white bargeboards at its ends, and white corner boards."""
    K.box('granite', x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, -0.2, plinth)
    K.box(wall, x0, y0, x1, y1, plinth - 0.05, eave)
    if along_x:
        K.prism_x(wall, x0, x1, [(y0, eave - 0.05), (y1, eave - 0.05), ((y0 + y1) / 2, ridge - 0.06)])
        K.prism_x(roof, x0 - over, x1 + over, chevron(y0, y1, eave, ridge, over))
        for xa in (x0 - over - 0.02, x1 + over - 0.1):
            K.prism_x('trim', xa, xa + 0.12, [(y, z - 0.22) for y, z in chevron(y0, y1, eave, ridge, over, 0.2)])
    else:
        K.prism_y(wall, y0, y1, [(x0, eave - 0.05), (x1, eave - 0.05), ((x0 + x1) / 2, ridge - 0.06)])
        K.prism_y(roof, y0 - over, y1 + over, chevron(x0, x1, eave, ridge, over))
        for ya in (y0 - over - 0.02, y1 + over - 0.1):
            K.prism_y('trim', ya, ya + 0.12, [(x, z - 0.22) for x, z in chevron(x0, x1, eave, ridge, over, 0.2)])
    for cx, cy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        K.box('trim', cx - 0.2, cy - 0.2, cx + 0.2, cy + 0.2, plinth, eave - 0.02)
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], eave - 0.35, eave - 0.02, 0.08)


def crowned(x, y, z, w, h, nx, ny, crown=True):
    """A white-framed window of the house, its crown of a little pediment over it, a panel under its sill."""
    K.window(x, y, z, w, h, nx, ny, frame='trim', glass='glass', sill=True, bars=True, depth=0.2)
    tx, ty = -ny, nx
    if crown:
        K.pediment(x - tx * (w / 2 + 0.3), y - ty * (w / 2 + 0.3), x + tx * (w / 2 + 0.3), y + ty * (w / 2 + 0.3), z + h + 0.12, 0.42, out=0.2, role='trim')
    K.relief('trim', x, y, nx, ny, -0.05, 0.1, [(-w / 2 - 0.1, z - 0.75), (w / 2 + 0.1, z - 0.75), (w / 2 + 0.1, z - 0.2), (-w / 2 - 0.1, z - 0.2)])


# ------------------------------------------------------------------ the main house
gabled('yellow', 'roof', X0, Y0, X1, Y1, EAVE, RIDGE)
K.band('trim', [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], 3.65, 3.95, 0.1)
for x in (-7.4, -5.1, -3.2, 3.2, 5.1, 7.4):
    crowned(x, Y0, 1.35, 1.1, 1.55, 0.0, -1.0)
    crowned(x, Y0, 4.55, 1.1, 1.45, 0.0, -1.0, crown=False)
    K.relief('trim', x, Y0, 0.0, -1.0, -0.05, 0.16, [(-0.75, 6.12), (0.75, 6.12), (0.75, 6.3), (-0.75, 6.3)])
for sx in (-1, 1):
    xe = X1 if sx > 0 else X0
    for y in (6.3, 9.7):
        crowned(xe, y, 1.35, 1.1, 1.55, float(sx), 0.0)
        crowned(xe, y, 4.55, 1.1, 1.45, float(sx), 0.0, crown=False)
    K.window(xe, (Y0 + Y1) / 2, 8.0, 0.9, 1.1, float(sx), 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=True, depth=0.15)
    cx = sx * 4.6
    K.box('trim', cx - 0.5, 7.6, cx + 0.5, 8.6, RIDGE - 1.2, RIDGE + 1.4)
    K.box('dark', cx - 0.6, 7.5, cx + 0.6, 8.7, RIDGE + 1.25, RIDGE + 1.55)

# ------------------------------------------------------------------ the painted porch
K.box('granite', -PX - 0.1, PY - 0.1, PX + 0.1, Y0 + 0.1, -0.2, 0.9)
for k in range(3):
    K.box('granite', -1.2 - 0.15 * k, PY - 0.45 * (k + 1), 1.2 + 0.15 * k, PY - 0.05, -0.2, 0.9 - 0.28 * (k + 1))
for sx in (-1, 1):
    for y in (PY + 0.15, Y0 - 0.15):
        K.box('green', sx * (PX - 0.15) - 0.15, y - 0.15, sx * (PX - 0.15) + 0.15, y + 0.15, 0.9, 3.5)
        K.box('trim', sx * (PX - 0.15) - 0.22, y - 0.22, sx * (PX - 0.15) + 0.22, y + 0.22, 3.2, 3.5)
    K.parapet([(sx * (PX - 0.15), PY + 0.15), (sx * (PX - 0.15), Y0 - 0.15)], 0.9, h=0.95, spacing=0.35, role='trim')
    K.parapet([(sx * (PX - 0.15), PY + 0.15), (sx * 1.0, PY + 0.15)], 0.9, h=0.95, spacing=0.35, role='trim')
K.box('trim', -PX - 0.12, PY - 0.12, PX + 0.12, Y0, 3.45, 3.75)
K.box('porch', -PX, PY, PX, Y0 + 0.05, 3.7, 7.0)
K.prism_y('porch', PY, Y0 + 0.4, [(-PX, 6.98), (PX, 6.98), (0.0, 8.85)])
K.prism_y('roof', PY - 0.45, 6.2, chevron(-PX, PX, 7.0, 8.9, 0.45))
K.prism_y('trim', PY - 0.48, PY - 0.36, [(x, z - 0.22) for x, z in chevron(-PX, PX, 7.0, 8.9, 0.45, 0.2)])
for sx in (-1, 1):
    K.box('trim', sx * PX - 0.18, PY - 0.18, sx * PX + 0.18, PY + 0.18, 3.75, 6.98)
    K.window(sx * PX, (PY + Y0) / 2, 4.7, 0.6, 1.0, float(sx), 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.15)
K.opening('green', 0.0, PY, 3.95, 2.3, 2.75, 0.0, -1.0, 'round', 0.08)            # the painted panel round the porch window
K.window(0.0, PY, 4.2, 1.3, 2.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=True, depth=0.2)
for sx in (-1, 1):
    for k in range(3):
        K.blob('trim', sx * (PX - 0.3 - 0.9 * k), PY - 0.1, 3.3, 0.16, 1.3)                 # carved brackets under the floor band
TEETH = [pt for k in range(11) for pt in ((-PX + 0.4 * k + 0.2, 6.38), (-PX + 0.4 * (k + 1), 6.65))]
K.relief('trim', 0.0, PY, 0.0, -1.0, -0.05, 0.16, [(-PX, 6.98), (-PX, 6.65)] + TEETH + [(PX, 6.98)])        # the fretwork valance
K.relief('green', 0.0, PY, 0.0, -1.0, -0.05, 0.1, [(-1.5, 7.15), (1.5, 7.15), (0.0, 8.35)])
K.blob('deco', 0.0, PY - 0.12, 7.55, 0.32, 0.8)
for sx in (-1, 1):
    K.blob('deco', sx * 0.6, PY - 0.1, 7.3, 0.18, 0.8)
K.opening('blue', 0.0, Y0, 0.9, 1.7, 2.45, 0.0, -1.0, 'round', 0.12)
for sx in (-1, 1):
    K.relief('deco', sx * 0.42, Y0 - 0.12, 0.0, -1.0, -0.02, 0.04, [(-0.25, 1.3), (0.25, 1.3), (0.25, 2.2), (0.0, 2.5), (-0.25, 2.2)])
K.opening('trim', 0.0, Y0, 0.85, 2.1, 2.75, 0.0, -1.0, 'round', 0.08)

# ------------------------------------------------------------------ the bakehouse, the barn, the storehouse on stilts
gabled('ochre', 'roof', -17.0, -7.0, -11.0, 4.0, 3.4, 6.2, along_x=False, plinth=0.4)
K.opening('dark', -11.0, -2.5, 0.4, 1.1, 2.0, 1.0, 0.0, 'rect', 0.15)
K.opening('trim', -11.0, -2.5, 0.35, 1.45, 2.3, 1.0, 0.0, 'rect', 0.1)
for y in (-5.2, 1.6):
    K.window(-11.0, y, 1.3, 0.8, 1.0, 1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.15)
K.box('trim', -16.0, 2.4, -15.0, 3.4, 5.0, 7.4)
K.box('dark', -16.1, 2.3, -14.9, 3.5, 7.3, 7.55)
gabled('grey', 'roof', 10.5, -8.0, 18.0, 6.0, 4.6, 8.4, along_x=False, plinth=0.4)
K.opening('ochre', 10.5, -1.0, 0.4, 3.6, 3.3, -1.0, 0.0, 'rect', 0.18)
for u in (-0.9, 0.9):
    bar(f'brace{u:+.0f}a', M['hsTrim'], PL.p(10.24, -1.0 + u - 0.8, 0.5), PL.p(10.24, -1.0 + u + 0.8, 3.6), 0.12 * S)
    bar(f'brace{u:+.0f}b', M['hsTrim'], PL.p(10.24, -1.0 + u + 0.8, 0.5), PL.p(10.24, -1.0 + u - 0.8, 3.6), 0.12 * S)
K.opening('trim', 10.5, -1.0, 0.35, 4.1, 3.65, -1.0, 0.0, 'rect', 0.12)
K.opening('ochre', 10.5, -1.0, 4.9, 1.6, 1.5, -1.0, 0.0, 'rect', 0.15)
for y in (-6.0, 4.0):
    K.window(10.5, y, 1.6, 0.7, 0.7, -1.0, 0.0, frame='trim', glass='glass', sill=False, bars=True, depth=0.15)
K.box('wood', 11.0, 4.0, 12.6, 6.0, 0.0, 1.3)
for k in range(5):
    cylinder(f'log{k}', M['hsWood'], 0.16 * S, 1.6 * S, PL.p(11.2 + 0.3 * k, 3.95, 0.25 + 0.25 * (k % 4)), segs=8)
HX, HY = -10.0, -14.0
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('granite', HX + sx * 1.5 - 0.3, HY + sy * 1.5 - 0.3, HX + sx * 1.5 + 0.3, HY + sy * 1.5 + 0.3, -0.1, 0.5)
        K.box('grey', HX + sx * 1.5 - 0.2, HY + sy * 1.5 - 0.2, HX + sx * 1.5 + 0.2, HY + sy * 1.5 + 0.2, 0.45, 1.3)
K.box('grey', HX - 1.9, HY - 1.9, HX + 1.9, HY + 1.9, 1.25, 1.45)
gabled('grey', 'roof', HX - 1.8, HY - 1.8, HX + 1.8, HY + 1.8, 3.9, 5.7, plinth=1.45, over=0.55)
K.opening('ochre', HX, HY - 1.8, 1.5, 0.9, 1.7, 0.0, -1.0, 'rect', 0.12)
K.prism_x('wood', HX - 0.5, HX + 0.5, [(HY - 3.2, 0.0), (HY - 1.9, 0.0), (HY - 1.9, 1.45)])

# ------------------------------------------------------------------ the well and its sweep, the flagpole, the fence
WX, WY = 7.5, -13.0
K.box('grey', WX - 0.7, WY - 0.7, WX + 0.7, WY + 0.7, 0.0, 0.85)
K.box('dark', WX - 0.5, WY - 0.5, WX + 0.5, WY + 0.5, 0.0, 0.88)
bar('sweepPost', M['hsPole'], PL.p(WX + 3.0, WY, 0.0), PL.p(WX + 3.0, WY, 3.8), 0.3 * S)
bar('sweepBeam', M['hsPole'], PL.p(WX + 0.1, WY, 6.2), PL.p(WX + 7.2, WY, 0.8), 0.2 * S)
K.blob('granite', WX + 7.0, WY, 0.95, 0.45, 0.9)
bar('sweepRope', M['hsPole'], PL.p(WX + 0.1, WY, 6.2), PL.p(WX + 0.1, WY, 1.5), 0.05 * S)
cylinder('bucket', M['hsWood'], 0.22 * S, 0.35 * S, PL.p(WX + 0.1, WY, 1.2), segs=10)
FX, FY = 5.5, -7.5
cylinder('flagpole', M['hsTrim'], 0.09 * S, 11.0 * S, PL.p(FX, FY, 0.0), segs=10, r2=0.05 * S)
K.blob('trim', FX, FY, 11.05, 0.14, 1.0)
K.box('flagBlue', FX + 0.1, FY - 0.03, FX + 2.5, FY + 0.03, 9.2, 10.7)
K.box('flagYellow', FX + 0.85, FY - 0.05, FX + 1.15, FY + 0.05, 9.2, 10.7)
K.box('flagYellow', FX + 0.1, FY - 0.05, FX + 2.5, FY + 0.05, 9.8, 10.1)
for xa, xb in ((-13.5, -2.2), (2.2, 13.0)):
    n = int((xb - xa) / 1.0)
    for k in range(n + 1):
        x = xa + (xb - xa) * k / n
        for dy in (-0.12, 0.12):
            bar(f'fencePost{x:+.1f}{dy:+.1f}', M['hsPole'], PL.p(x, -18.5 + dy, 0.0), PL.p(x, -18.5 + dy, 1.4), 0.07 * S)
        if k < n:
            bar(f'fenceRail{x:+.1f}', M['hsPole'], PL.p(x + 0.05, -18.5, 0.15), PL.p(x + 1.35, -18.5, 1.25), 0.08 * S)


# ------------------------------------------------------------------ birches, flowers, people
def birch(x, y, h):
    """A birch: its white trunk with dark marks, a light crown of small leaves."""
    cylinder(f'birch{x:+.0f}{y:+.0f}', M['hsBirch'], 0.22 * S, h * 0.75 * S, PL.p(x, y, 0.0), segs=10, r2=0.12 * S)
    for k in range(3):
        K.blob('dark', x + 0.17, y - 0.05, 1.2 + 1.3 * k, 0.11, 0.5)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3)
        rr = rng.uniform(0.9, 1.6)
        K.blob('birchLeaf', x + rr * math.cos(a), y + rr * math.sin(a), h * rng.uniform(0.55, 0.85), rng.uniform(1.1, 1.5), 1.4)
    K.blob('birchLeaf', x, y, h * 0.92, 1.3, 1.3)


for x, y, h in ((-20.0, 7.0, 11.0), (-20.5, -3.0, 10.0), (19.0, 9.0, 11.0), (-6.0, 16.5, 11.5), (12.0, 15.0, 10.5), (16.5, -11.5, 9.0), (-15.5, -11.0, 8.5)):
    if PL.r(x, y) < PL.reach - 2.6:
        birch(x, y, h)
for xa, xb in ((X0 + 0.6, -PX - 0.6), (PX + 0.6, X1 - 0.6)):   # the flower beds along the front
    K.box('bed', xa, Y0 - 1.0, xb, Y0 - 0.15, 0.0, 0.35)
    for k in range(int((xb - xa) / 0.45)):
        K.blob(('flowerW', 'flowerY', 'flowerB')[k % 3], xa + 0.25 + 0.45 * k, Y0 - rng.uniform(0.4, 0.75), 0.45, 0.17, 0.9)
SPOTS += [(1.2, -1.5), (-2.0, -4.0), (8.6, -2.5), (9.2, -11.5), (-9.0, -10.5), (-0.4, -12.5), (-11.8, 1.0)]
K.people(SPOTS, PL.people_scale(1.2), seed=1612)
K.build({'granite': M['hsGranite'], 'yellow': M['hsYellow'], 'ochre': M['hsOchre'], 'grey': M['hsGrey'], 'porch': M['hsPorch'], 'trim': M['hsTrim'],
         'green': M['hsGreen'], 'blue': M['hsBlue'], 'deco': M['hsDeco'], 'roof': M['hsRoof'], 'glass': M['hsGlass'], 'dark': M['hsDark'],
         'birchLeaf': M['hsBirchLeaf'], 'wood': M['hsWood'], 'flagBlue': M['hsFlagBlue'], 'flagYellow': M['hsFlagYellow'],
         'flowerW': M['hsFlowerW'], 'flowerY': M['hsFlowerY'], 'flowerB': M['hsFlowerB'], 'bed': M['hsBed']})
TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('halsingland')
