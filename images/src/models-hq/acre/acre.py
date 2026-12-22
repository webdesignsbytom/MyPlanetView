# Acre in the high-quality look (hq.py, parts.py), laid out in metres: the Al-Jazzar Mosque standing for
# the old city, Ottoman, of pale coursed limestone. The square prayer hall with its plinth, string
# course and cornice, iron-grilled windows in marble frames below and pointed windows above; the great
# green dome on its sixteen-sided drum ringed with arched windows between pilasters, the little domed
# turrets at the corners and the gilt finial with its crescent; the portico across the front, its
# pointed arches on grey marble columns under a row of small green domes; the slender pencil minaret
# at its corner, its square foot, the twelve-sided shaft, the corbelled balcony with its parapet and the
# tall green cone with its crescent. Round it the courtyard: the low ranges of domed cells with their
# arcades down the sides, the domed ablution kiosk on its columns, the tomb of al-Jazzar, the paved
# paths between garden beds with date palms and cypresses, lamps and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P acre.py -- acre-1024.png 1024 acre.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1781)
PL = Plan(0.042, origin=(0.0, 2.0))
S = PL.S

M['ajStone'] = cavity(ashlar('ajStone', '#ddcca6', '#b9a681', '#d3c19b', 1.1, 0.45, S), 0.02, 0.5)
M['ajTrim'] = cavity(material('ajTrim', '#ece2c9', 0.6, vary='#e2d6ba', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['ajMarble'] = cavity(material('ajMarble', '#c9c7c2', 0.35, vary='#b9b6b0', vary_scale=18, bump=0.04, bump_scale=200), 0.02, 0.6)
M['ajGreen'] = cavity(material('ajGreen', '#3f915a', 0.45, vary='#378350', vary_scale=10, bump=0.04, bump_scale=200), 0.02, 0.6)
M['ajPlaster'] = cavity(material('ajPlaster', '#e3ddd0', 0.7, vary='#d8d1c2', vary_scale=12, bump=0.08, bump_scale=200), 0.02, 0.55)
M['ajShade'] = material('ajShade', '#4b4136', 0.9)
M['ajDark'] = material('ajDark', '#2c2824', 0.9)
M['ajGlass'] = material('ajGlass', '#41505c', 0.3, vary='#4d5e6b', vary_scale=4)
M['ajDoor'] = material('ajDoor', '#5d3b22', 0.7, vary='#4f321d', vary_scale=30)
M['ajIron'] = material('ajIron', '#2e3134', 0.5, metallic=0.6)
M['ajGold'] = material('ajGold', '#d6a93c', 0.3, metallic=0.9)
M['ajPave'] = ashlar('ajPave', '#bdb6a6', '#9c9586', '#b3ac9c', 0.9, 0.6, S)
M['ajPath'] = ashlar('ajPath', '#e6dfcf', '#c6bfae', '#ddd5c4', 0.7, 0.7, S)
M['ajBed'] = material('ajBed', '#6aa046', 0.9, vary='#5b9139', vary_scale=12, bump=0.3, bump_scale=200)
M['ajWater'] = material('ajWater', '#4f93b5', 0.06, vary='#5ba0c0', vary_scale=4, coat=0.8)
M['ajLampGlass'] = material('ajLampGlass', '#f4e7c4', 0.3)
M['ajTrunk'] = banded(material('ajTrunk', '#9c8466', 0.85, vary='#8a7357', vary_scale=40), 'Z', 0.314 / (0.35 * S), strength=0.5)
M['ajCrown'] = material('ajCrown', '#7d8f4c', 0.7)
M['ajFrond'] = material('ajFrond', '#5c8d3a', 0.75, vary='#6a9a46', vary_scale=20)

HX, HY0, HY1, HH = 11.0, 0.0, 22.0, 13.5           # the prayer hall: half its width, its front and back, its walls' height
DX, DY = 0.0, 11.0                                   # the dome's middle
PY = -7.0                                            # the portico's front
MX, MY = -14.6, 2.3                                  # the minaret
KX, KY = 17.5, -15.0                                 # the ablution kiosk
BEDS = [(-22.0, -24.0, -3.5, -9.5), (3.5, -24.0, 22.0, -9.5)]
PALMS = [(-19.5, -11.5), (-17.5, -20.5), (-22.0, -2.5), (21.0, -3.0), (23.0, -11.0), (14.5, -22.0)]
CYPRESSES = [(-21.0, -16.0), (-14.0, -21.5), (-22.5, -6.5), (19.5, -20.0), (22.5, -16.0), (-23.0, 8.0)]


# ------------------------------------------------------------------ the ground: the courtyard, its paths and garden beds
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    for x0, y0, x1, y1 in BEDS:
        if x0 < X < x1 and y0 < Y < y1:
            return 2
    if abs(X) < 3.0 and Y < PY:
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['ajPave'], M['ajPath'], M['ajBed']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
for x0, y0, x1, y1 in BEDS:                                                  # the beds' kerbs
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.1, 0.3, 0.3)


def outward(pts):
    """Each side of a polygon (counter-clockwise) with its outward normal and length."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        length = math.hypot(bx - ax, by - ay)
        yield (ax, ay), (bx, by), (by - ay) / length, -(bx - ax) / length, length


def alem(name, x, y, z, size):
    """The gilt finial: a rod through three balls and the crescent at its tip."""
    cylinder(name + 'Rod', M['ajGold'], 0.08 * size * S, 2.6 * size * S, PL.p(x, y, z), segs=8)
    for k, (zz, r) in enumerate(((0.35, 0.36), (0.95, 0.3), (1.5, 0.24))):
        lathe(f'{name}Ball{k}', M['ajGold'], [(0.0, 0.0), (r * size * S, r * 0.5 * size * S), (r * size * S, r * 1.3 * size * S), (0.0, r * 1.8 * size * S)],
              PL.p(x, y, z + zz * size), segs=12, smooth=True)
    pts = []
    for k in range(13):
        a = math.radians(60.0 + 240.0 * k / 12)
        pts.append(PL.p(x, y + 0.55 * size * math.sin(a), z + 2.75 * size + 0.55 * size * math.cos(a)))
    tube(name + 'Crescent', M['ajGold'], pts, 0.1 * size * S)


def small_dome(name, x, y, z, r, rise, mat, drum=0.5, sides=8):
    """A little dome on a low drum, with a gilt knob."""
    lathe(name + 'Drum', M['ajTrim'], [(r * 1.04 * S, 0.0), (r * 1.04 * S, drum * S), (r * 1.12 * S, drum * S), (r * 1.12 * S, (drum + 0.25) * S), (0.0, (drum + 0.25) * S)],
          PL.p(x, y, z), segs=sides)
    prof = [(max(r * math.cos(t * math.pi / 2) ** 0.85, 0.12), rise * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(11)]]
    lathe(name, mat, [(rr * S, zz * S) for rr, zz in prof], PL.p(x, y, z + drum + 0.2), segs=32, smooth=True)
    lathe(name + 'Knob', M['ajGold'], [(0.0, 0.0), (0.16 * S, 0.1 * S), (0.16 * S, 0.3 * S), (0.0, 0.45 * S)], PL.p(x, y, z + drum + 0.15 + rise), segs=10, smooth=True)


# ------------------------------------------------------------------ the prayer hall
HALL = [(-HX, HY0), (HX, HY0), (HX, HY1), (-HX, HY1)]
K.box('stone', -HX, HY0, HX, HY1, -0.2, HH)
K.plinth('trim', HALL, h=1.0, out=0.3)
K.string_course('trim', HALL, 6.6, out=0.25, h=0.35)
K.cornice('trim', HALL, HH + 0.6, out=0.8, h=1.0)
K.box('stone', -HX + 0.3, HY0 + 0.3, HX - 0.3, HY1 - 0.3, HH, HH + 1.3)
K.band('trim', [(-HX + 0.3, HY0 + 0.3), (HX - 0.3, HY0 + 0.3), (HX - 0.3, HY1 - 0.3), (-HX + 0.3, HY1 - 0.3)], HH + 1.0, HH + 1.4, 0.25)
for (ax, ay), (bx, by), nx, ny, length in outward(HALL):
    for k in range(4):
        t = (k + 0.5) / 4
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.window(x, y, 9.5, 1.4, 2.8, nx, ny, shape='pointed', frame='trim', glass='glass', sill=True, bars=False)
        if ny < -0.5 and k in (1, 2):
            continue
        K.window(x, y, 1.9, 1.5, 2.6, nx, ny, shape='rect', frame='marble', glass='dark', sill=True, hood='cornice', bars=False)
        for j in range(5):                                                   # the iron grille
            u = -0.6 + 0.3 * j
            K.opening('iron', x - ny * u, y + nx * u, 1.9, 0.07, 2.6, nx, ny, 'rect', 0.42)
        K.opening('iron', x, y, 3.1, 1.5, 0.07, nx, ny, 'rect', 0.42)
for sx in (-1, 1):                                                           # pilaster strips on the corners
    for yy in (HY0, HY1):
        K.box('trim', sx * HX - 0.45, yy - 0.45, sx * HX + 0.45, yy + 0.45, 0.9, HH - 0.3)

# ------------------------------------------------------------------ the drum, the great dome, the corner turrets
DR, DZ, DH = 9.2, HH + 1.3, 3.8
DRUM = [(DX + DR / math.cos(math.pi / 16) * math.cos(2 * math.pi * (k + 0.5) / 16), DY + DR / math.cos(math.pi / 16) * math.sin(2 * math.pi * (k + 0.5) / 16)) for k in range(16)]
K.solid('stone', DRUM, DZ - 0.3, DZ + DH)
K.band('trim', DRUM, DZ - 0.3, DZ + 0.4, 0.25)
K.cornice('trim', DRUM, DZ + DH + 0.5, out=0.6, h=0.8)
for (ax, ay), (bx, by), nx, ny, length in outward(DRUM):
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    K.window(cx, cy, DZ + 0.8, 1.2, 2.3, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False)
    K.relief('trim', ax, ay, nx, ny, -0.2, 0.3, [(-0.3, DZ + 0.4), (0.3, DZ + 0.4), (0.3, DZ + DH - 0.3), (-0.3, DZ + DH - 0.3)])


def dome_profile(r, rise, n=12):
    return [(r * math.cos(t * math.pi / 2) ** 0.85 * S, rise * math.sin(t * math.pi / 2) * S) for t in [k / n for k in range(n)]] + [(0.0, rise * S)]


lathe('dome', M['ajGreen'], dome_profile(DR - 0.15, 7.9), PL.p(DX, DY, DZ + DH + 0.45), segs=64, smooth=True)
lathe('domeFoot', M['ajTrim'], [((DR + 0.05) * S, 0.0), ((DR + 0.05) * S, 0.5 * S), ((DR - 0.4) * S, 0.5 * S)], PL.p(DX, DY, DZ + DH + 0.4), segs=64)
alem('domeAlem', DX, DY, DZ + DH + 8.2, 1.3)
for sx in (-1, 1):
    for yy in (HY0 + 1.3, HY1 - 1.3):
        tx = sx * (HX - 1.3)
        lathe(f'turret{sx}{yy:.0f}', M['ajStone'], [(1.05 * S, 0.0), (1.05 * S, 2.0 * S), (1.3 * S, 2.0 * S), (1.3 * S, 2.35 * S), (0.0, 2.35 * S)], PL.p(tx, yy, HH + 1.2), segs=8)
        small_dome(f'turretDome{sx}{yy:.0f}', tx, yy, HH + 3.55, 1.0, 0.95, M['ajGreen'], drum=0.0)


# ------------------------------------------------------------------ the portico: pointed arches on marble columns under little domes
def pointed(w, rad=0.82, steps=8):
    """A pointed arch's inner curve from its left springing to its right, as (u, z) above the springing."""
    cx = -w / 2 + rad * w
    top = math.acos((w / 2 - rad * w) / (rad * w))
    left = [(cx + rad * w * math.cos(math.pi - (math.pi - top) * k / steps), rad * w * math.sin(math.pi - (math.pi - top) * k / steps)) for k in range(steps + 1)]
    return left + [(-u, z) for u, z in reversed(left[:-1])]


BAY, AW = 4.8, 4.0                       # the bays' spacing, the arches' span
SPRING, PTOP = 5.2, 8.7                  # the columns' tops, the arcade's top
XC = [-2.5 * BAY + BAY * k for k in range(6)]
K.box('trim', -13.4, PY - 1.2, 13.4, HY0 + 0.1, -0.2, 0.45)
K.band('marble', [(-13.4, PY - 1.2), (13.4, PY - 1.2), (13.4, HY0), (-13.4, HY0)], -0.2, 0.47, 0.12)
for k in range(5):                                                           # the spandrels over the arches, front and sides
    xm = (XC[k] + XC[k + 1]) / 2
    curve = [(u, SPRING + z) for u, z in pointed(AW)]
    K.relief('stone', xm, PY + 0.35, 0.0, -1.0, -0.35, 0.35, [(-BAY / 2, PTOP), (-BAY / 2, SPRING)] + curve + [(BAY / 2, SPRING), (BAY / 2, PTOP)])
    K.relief('trim', xm, PY + 0.35, 0.0, -1.0, -0.2, 0.5, [(u * 1.12, SPRING - 0.05 + z * 1.08) for u, z in pointed(AW)] + [(u, SPRING + z) for u, z in reversed(pointed(AW))])
    small_dome(f'porticoDome{k}', xm, (PY + HY0) / 2, PTOP + 0.6, 1.95, 1.6, M['ajGreen'], drum=0.35)
for sx in (-1, 1):
    curve = [(u, SPRING + z) for u, z in pointed(AW)]
    K.relief('stone', sx * (XC[-1] + 0.3), (PY + HY0) / 2, float(sx), 0.0, -0.35, 0.35,
             [(-3.8, PTOP), (-3.8, 0.45), (-AW / 2, 0.45), (-AW / 2, SPRING)] + curve + [(AW / 2, SPRING), (AW / 2, 0.45), (3.8, 0.45), (3.8, PTOP)])
for x in XC:
    col_y = PY + 0.35
    K.box('marble', x - 0.55, col_y - 0.55, x + 0.55, col_y + 0.55, 0.4, 0.85)
    cylinder(f'column{x:+.0f}', M['ajMarble'], 0.36 * S, (SPRING - 1.35) * S, PL.p(x, col_y, 0.85), segs=16, r2=0.32 * S)
    lathe(f'capital{x:+.0f}', M['ajMarble'], [(0.32 * S, 0.0), (0.5 * S, 0.35 * S), (0.62 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(x, col_y, SPRING - 0.5), segs=16)
    K.box('marble', x - 0.62, col_y - 0.62, x + 0.62, col_y + 0.62, SPRING - 0.02, SPRING + 0.25)
ROOF = [(-XC[-1] - 0.75, PY - 0.05), (XC[-1] + 0.75, PY - 0.05), (XC[-1] + 0.75, HY0), (-XC[-1] - 0.75, HY0)]
K.box('stone', -XC[-1] - 0.7, PY, XC[-1] + 0.7, HY0 + 0.2, PTOP - 0.01, PTOP + 0.7)
K.cornice('trim', ROOF, PTOP + 0.75, out=0.6, h=0.7)
K.portal(0.0, HY0, 0.45, 2.3, 4.4, 0.0, -1.0, orders=2, shape='pointed', frame='marble', inner='trim', door='door', step=0.45)
K.relief('marble', 0.0, HY0, 0.0, -1.0, -0.1, 0.2, [(-2.4, 6.2), (2.4, 6.2), (2.4, 7.4), (-2.4, 7.4)])             # the inscription panel

# ------------------------------------------------------------------ the minaret
K.box('stone', MX - 2.3, MY - 2.3, MX + 2.3, MY + 2.3, -0.2, HH + 0.6)
MQ = [(MX - 2.3, MY - 2.3), (MX + 2.3, MY - 2.3), (MX + 2.3, MY + 2.3), (MX - 2.3, MY + 2.3)]
K.plinth('trim', MQ, h=1.0, out=0.25)
K.string_course('trim', MQ, 6.6, out=0.25, h=0.35)
K.cornice('trim', MQ, HH + 0.9, out=0.5, h=0.7)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
    K.window(MX + nx * 2.3, MY + ny * 2.3, 8.4, 0.8, 2.0, nx, ny, shape='pointed', frame='trim', glass='dark', sill=True, bars=False)
lathe('minaretFoot', M['ajStone'], [(2.0 * S, 0.0), (1.7 * S, 2.2 * S), (1.62 * S, 2.2 * S), (0.0, 2.2 * S)], PL.p(MX, MY, HH + 0.85), segs=12)
SH0, SH1 = HH + 3.0, 33.0
lathe('minaretShaft', M['ajStone'], [(1.6 * S, 0.0), (1.52 * S, (SH1 - SH0) * S), (0.0, (SH1 - SH0) * S)], PL.p(MX, MY, SH0), segs=12)
for z in (SH0 + 0.3, 24.0):
    lathe(f'minaretRing{z:.0f}', M['ajTrim'], [(1.72 * S, 0.0), (1.72 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(MX, MY, z), segs=12)
for k in range(4):
    a = math.radians(-90.0 + 90.0 * k + 30.0)
    K.opening('dark', MX + 1.56 * math.cos(a), MY + 1.56 * math.sin(a), 20.5, 0.35, 1.2, math.cos(a), math.sin(a), 'round', 0.25)
lathe('balconyCorbel', M['ajTrim'], [(1.55 * S, 0.0), (1.9 * S, 0.5 * S), (2.45 * S, 1.2 * S), (2.75 * S, 1.45 * S), (2.75 * S, 1.65 * S), (0.0, 1.65 * S)], PL.p(MX, MY, SH1 - 3.4),
      segs=24)
annulus('balconyParapet', M['ajTrim'], 2.72 * S, 2.48 * S, PL.p(0, 0, SH1 - 1.75).z, PL.p(0, 0, SH1 - 0.8).z, segs=24, center=PL.xy(MX, MY))
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    K.opening('dark', MX + 2.72 * math.cos(a), MY + 2.72 * math.sin(a), SH1 - 1.55, 0.35, 0.55, math.cos(a), math.sin(a), 'rect', 0.12)
lathe('minaretTop', M['ajStone'], [(1.35 * S, 0.0), (1.35 * S, 3.4 * S), (1.6 * S, 3.4 * S), (1.6 * S, 3.75 * S), (0.0, 3.75 * S)], PL.p(MX, MY, SH1 - 0.2), segs=12)
lathe('minaretCone', M['ajGreen'], [(1.7 * S, 0.0), (1.2 * S, 2.6 * S), (0.55 * S, 5.6 * S), (0.0, 7.6 * S)], PL.p(MX, MY, SH1 + 3.5), segs=24, smooth=True)
alem('minaretAlem', MX, MY, SH1 + 10.8, 0.9)

# ------------------------------------------------------------------ the ranges of domed cells down the courtyard's sides
RY0, RY1, RH = -12.0, 16.0, 5.0
for sx in (-1, 1):
    xi, xo = sx * 27.0, sx * 32.0
    xa, xb = sorted((xi, xo))
    OUT = [(xa, RY0), (xb, RY0), (xb, RY1), (xa, RY1)]
    K.box('stone', xa, RY0, xb, RY1, -0.2, RH)
    K.band('trim', OUT, -0.2, 0.6, 0.15)
    K.cornice('trim', OUT, RH + 0.4, out=0.45, h=0.6)
    K.box('stone', xa + 0.2, RY0 + 0.2, xb - 0.2, RY1 - 0.2, RH, RH + 0.5)
    n = 6
    for k in range(n):
        y = RY0 + (RY1 - RY0) * (k + 0.5) / n
        K.opening('trim', xi, y, 0.0, 3.5, 4.2, float(-sx), 0.0, 'pointed', 0.4)
        K.opening('shade', xi, y, 0.0, 2.9, 3.85, float(-sx), 0.0, 'pointed', 0.55)
        K.window(xo, y, 2.4, 0.8, 1.2, float(sx), 0.0, shape='rect', frame='trim', glass='dark', sill=True, bars=False)
        small_dome(f'cell{sx}{k}', (xi + xo) / 2, y, RH + 0.5, 1.85, 1.25, M['ajPlaster'], drum=0.25)
    K.opening('shade', (xi + xo) / 2, RY0, 0.0, 2.6, 3.6, 0.0, -1.0, 'pointed', 0.5)

# ------------------------------------------------------------------ the ablution kiosk and the tomb of al-Jazzar
lathe('kioskStep', M['ajTrim'], [(3.9 * S, 0.0), (3.9 * S, 0.55 * S), (0.0, 0.55 * S)], PL.p(KX, KY, -0.2), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    cylinder(f'kioskCol{k}', M['ajMarble'], 0.2 * S, 3.0 * S, PL.p(KX + 3.05 * math.cos(a), KY + 3.05 * math.sin(a), 0.35), segs=10)
OCT = [(KX + 3.3 * math.cos(2 * math.pi * (k + 0.5) / 8), KY + 3.3 * math.sin(2 * math.pi * (k + 0.5) / 8)) for k in range(8)]
K.band('stone', [(KX + 2.7 * math.cos(2 * math.pi * (k + 0.5) / 8), KY + 2.7 * math.sin(2 * math.pi * (k + 0.5) / 8)) for k in range(8)], 3.35, 4.3, 0.85)
for (ax, ay), (bx, by), nx, ny, length in outward(OCT):
    K.relief('stone', (ax + bx) / 2, (ay + by) / 2, nx, ny, -0.3, 0.12, [(-length / 2, 3.45), (length / 2, 3.45), (length / 2, 2.5)]
             + [(length / 2 * math.cos(math.pi * j / 10), 2.5 + 0.75 * math.sin(math.pi * j / 10)) for j in range(1, 10)] + [(-length / 2, 2.5)])
lathe('kioskEave', M['ajGreen'], [(4.3 * S, 0.0), (4.3 * S, 0.2 * S), (2.6 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(KX, KY, 4.25), segs=8)
small_dome('kioskDome', KX, KY, 5.15, 2.3, 2.0, M['ajGreen'], drum=0.7)
lathe('kioskBasin', M['ajMarble'], [(1.4 * S, 0.0), (1.4 * S, 0.9 * S), (1.2 * S, 0.9 * S), (1.2 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(KX, KY, 0.3), segs=16)
lathe('kioskWater', M['ajWater'], [(1.22 * S, 0.0), (1.22 * S, 0.1 * S), (0.0, 0.1 * S)], PL.p(KX, KY, 0.95), segs=16)
TX0, TY0, TX1, TY1 = 15.5, 9.0, 22.0, 15.5
TOMB = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('stone', TX0, TY0, TX1, TY1, -0.2, 6.2)
K.plinth('trim', TOMB, h=0.8, out=0.25)
K.cornice('trim', TOMB, 6.7, out=0.5, h=0.7)
for (ax, ay), (bx, by), nx, ny, length in outward(TOMB):
    K.window((ax + bx) / 2, (ay + by) / 2, 1.6, 1.4, 2.6, nx, ny, shape='pointed', frame='marble', glass='dark', sill=True, bars=False)
    for j in range(4):
        u = -0.45 + 0.3 * j
        K.opening('iron', (ax + bx) / 2 - ny * u, (ay + by) / 2 + nx * u, 1.6, 0.07, 2.3, nx, ny, 'rect', 0.45)
small_dome('tombDome', (TX0 + TX1) / 2, (TY0 + TY1) / 2, 6.1, 2.7, 2.4, M['ajGreen'], drum=1.3)

# ------------------------------------------------------------------ date palms, cypresses, lamps, people
FROND = bmesh.new()


def frond(bm, x, y, z, a, length, lift, droop):
    """A palm's frond: a strip folded down its middle, rising from the crown and arching over and down."""
    rows = []
    ca, sa = math.cos(a), math.sin(a)
    for i in range(9):
        t = i / 8
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = 0.6 * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.05
        rows.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.12 if s == 0 else -0.04))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


for j, (x, y) in enumerate(PALMS):
    h = rng.uniform(10.5, 13.0)
    lean = rng.uniform(-0.5, 0.5)
    tube(f'palm{j}', M['ajTrunk'], [PL.p(x, y, 0.0), PL.p(x + lean * 0.4, y, h * 0.5), PL.p(x + lean, y, h - 0.8)], 0.42 * S)
    lathe(f'crown{j}', M['ajCrown'], [(0.5 * S, 0.0), (0.55 * S, 0.8 * S), (0.0, 1.3 * S)], PL.p(x + lean, y, h - 1.2), segs=12, smooth=True)
    for f in range(14):
        frond(FROND, x + lean, y, h, 2 * math.pi * f / 14 + j, rng.uniform(3.6, 4.4), 0.9, 2.8)
    for f in range(6):
        frond(FROND, x + lean, y, h + 0.1, 2 * math.pi * (f + 0.5) / 6 + j, 2.8, 1.6, 0.9)
finish('fronds', FROND, M['ajFrond'], smooth_all=True)
for k, (x, y) in enumerate(CYPRESSES):
    c = PL.p(x, y, 0.0)
    cypress(f'cypress{k}', c.x, c.y, h=rng.uniform(8.0, 9.5) * S, r=1.2 * S, z=c.z)
for x, y in ((-3.6, -14.0), (3.6, -14.0), (-3.6, -24.0), (3.6, -24.0), (-24.0, -6.0), (24.0, -6.0)):
    K.lamp(x, y, 3.8, 'iron')
spots = [(rng.uniform(-2.2, 2.2), rng.uniform(-32.0, -9.0)) for _ in range(6)] + [(rng.uniform(-24.0, 24.0), rng.uniform(-8.5, -2.0)) for _ in range(9)] + \
        [(rng.uniform(-24.0, -14.0), rng.uniform(0.0, 14.0)) for _ in range(3)] + [(rng.uniform(13.0, 24.0), rng.uniform(-6.0, 6.0)) for _ in range(3)]
K.people([s for s in spots if math.hypot(s[0] - KX, s[1] - KY) > 4.5], PL.people_scale(), seed=1781)
K.build({'stone': M['ajStone'], 'trim': M['ajTrim'], 'marble': M['ajMarble'], 'shade': M['ajShade'], 'dark': M['ajDark'], 'glass': M['ajGlass'],
         'door': M['ajDoor'], 'iron': M['ajIron'], 'lampGlass': M['ajLampGlass']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('acre')
