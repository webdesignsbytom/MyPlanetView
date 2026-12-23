# Al-Ahsa Oasis, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: Qasr Ibrahim in
# Hofuf, the Ottoman fort of the oasis: its plastered mud-brick walls with pointed merlons and wooden
# spouts, round towers at the corners and half-round towers between, the gatehouse; inside, the domed
# al-Qubba mosque with its arcaded porch, the square keep, the barracks along the walls, the sandy court;
# round it the date-palm groves of the oasis (palms in hundreds), the road to the gate, people.
# Run: blender -b --factory-startup -P al-ahsa-oasis.py -- al-ahsa-oasis-1024.png 1024 al-ahsa-oasis.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1555)
PL = Plan(0.022, origin=(0.0, -4.0))
S = PL.S
M['ahPlaster'] = cavity(material('ahPlaster', '#e3cfac', 0.9, vary='#d9c4a0', vary_scale=12, bump=0.25, bump_scale=160), 0.04, 0.5)
M['ahMud'] = cavity(material('ahMud', '#c8ad85', 0.92, vary='#bea27a', vary_scale=12, bump=0.3, bump_scale=160), 0.04, 0.5)
M['ahDome'] = cavity(material('ahDome', '#efe9dc', 0.85, vary='#e6dfd0', vary_scale=10), 0.03, 0.5)
M['ahWood'] = material('ahWood', '#6b4a2e', 0.8)
M['ahDoor'] = material('ahDoor', '#5b3c24', 0.7)
M['ahDark'] = material('ahDark', '#2c2620', 0.95)
M['ahShade'] = material('ahShade', '#8a7a62', 0.9)
M['ahPalm'] = material('ahPalm', '#5f7f35', 0.75, vary='#52702e', vary_scale=20)
M['ahSand'] = material('ahSand', '#cdb489', 0.95, vary='#c3a97e', vary_scale=40, bump=0.3, bump_scale=600)
M['ahRoad'] = material('ahRoad', '#cbb58e', 0.95, vary='#c0aa83', vary_scale=40, bump=0.25, bump_scale=600)

FX, FY, T, HW = 38.0, 30.0, 2.4, 8.0                  # the walls: half-width, half-depth, thickness, height


# ------------------------------------------------------------------ the ground: the court's sand, the road, the groves
def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


class Oasis(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            if abs(xm) < FX and abs(ym) < FY:
                return IS
            if abs(xm) < 4.0 + 0.6 * math.sin(ym / 5.0) and ym < -FY:
                return IR
        return Land.pick(self, z, nzv, x, y)


land = Oasis(base=lambda x, y: 0.004 * mnoise.noise(Vector((x * 1.4, y * 1.4, 0.2))), grass=('#858e47', '#a8a565'))
IS = land.mat(M['ahSand'])
IR = land.mat(M['ahRoad'])
land.build()
K = Kit(PL)


def merlons_on(ax, ay, bx, by, nx, ny, z, skip=()):
    """Pointed merlons along a wall's outer face from a to b (outward normal n), clear of the towers."""
    L = math.hypot(bx - ax, by - ay)
    n = max(1, round(L / 1.9))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if any(math.hypot(x - cx, y - cy) < r + 0.8 for cx, cy, r in skip):
            continue
        K.relief('plaster', x, y, nx, ny, -0.75, 0.05, [(-0.7, z - 0.05), (0.7, z - 0.05), (0.0, z + 1.3)])


def spouts(ax, ay, bx, by, nx, ny, z, skip=()):
    L = math.hypot(bx - ax, by - ay)
    n = max(1, round(L / 7.0))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if any(math.hypot(x - cx, y - cy) < r + 0.8 for cx, cy, r in skip):
            continue
        K.box('wood', x - 0.14 + min(nx, 0.0) * 0.9, y - 0.14 + min(ny, 0.0) * 0.9, x + 0.14 + max(nx, 0.0) * 0.9, y + 0.14 + max(ny, 0.0) * 0.9, z, z + 0.28)


def round_tower(name, cx, cy, r, h):
    lathe(name, M['ahPlaster'], [((r + 0.5) * S, -0.5 * S), (r * S, h * S), (0.0, h * S)], PL.p(cx, cy, 0.0), segs=40)
    lathe(name + 'Band', M['ahMud'], [((r + 0.25) * S, (h - 1.6) * S), ((r + 0.25) * S, (h - 1.2) * S), (0.0, (h - 1.2) * S)], PL.p(cx, cy, 0.0), segs=40)
    n = max(8, round(2 * math.pi * r / 1.9))
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c, s_ = math.cos(a), math.sin(a)
        K.relief('plaster', cx + r * c, cy + r * s_, c, s_, -0.75, 0.05, [(-0.65, h - 0.05), (0.65, h - 0.05), (0.0, h + 1.2)])
    for a in (math.radians(-120.0), math.radians(-60.0), math.radians(-165.0)):
        c, s_ = math.cos(a), math.sin(a)
        rr = r + 0.5 * (1.0 - 4.5 / h)
        K.opening('dark', cx + rr * c, cy + rr * s_, 4.5, 0.45, 1.5, c, s_, 'rect', 0.4)


# ------------------------------------------------------------------ Qasr Ibrahim: walls, towers, gate
TOWERS = [(-FX, -FY, 5.5), (FX, -FY, 5.5), (-FX, FY, 5.5), (FX, FY, 5.5),
          (-17.0, -FY - 1.0, 3.8), (17.0, -FY - 1.0, 3.8), (-17.0, FY + 1.0, 3.8), (17.0, FY + 1.0, 3.8),
          (-FX - 1.0, 0.0, 3.8), (FX + 1.0, 0.0, 3.8)]
GX = 6.0                                              # the gatehouse's half-width
K.box('plaster', -FX, -FY, -GX, -FY + T, -0.5, HW)
K.box('plaster', GX, -FY, FX, -FY + T, -0.5, HW)
K.box('plaster', -FX, FY - T, FX, FY, -0.5, HW)
K.box('plaster', -FX, -FY, -FX + T, FY, -0.5, HW)
K.box('plaster', FX - T, -FY, FX, FY, -0.5, HW)
SK = [(x, y, r) for x, y, r in TOWERS] + [(0.0, -FY, GX + 0.5)]
for (ax, ay), (bx, by), (nx, ny) in (((-FX, -FY), (FX, -FY), (0.0, -1.0)), ((FX, -FY), (FX, FY), (1.0, 0.0)),
                                     ((FX, FY), (-FX, FY), (0.0, 1.0)), ((-FX, FY), (-FX, -FY), (-1.0, 0.0))):
    merlons_on(ax, ay, bx, by, nx, ny, HW, SK)
    spouts(ax, ay, bx, by, nx, ny, HW - 0.7, SK)
for k, (cx, cy, r) in enumerate(TOWERS):
    round_tower(f'ahTower{k}', cx, cy, r, 11.0 if r > 5.0 else 10.0)

K.box('plaster', -GX, -FY - 3.5, GX, -FY + T + 1.0, -0.5, 11.0)
GO = [(-GX, -FY - 3.5), (GX, -FY - 3.5), (GX, -FY + T + 1.0), (-GX, -FY + T + 1.0)]
K.band('mud', GO, 9.4, 9.8, 0.08)
merlons_on(-GX, -FY - 3.5, GX, -FY - 3.5, 0.0, -1.0, 11.0)
merlons_on(GX, -FY - 3.5, GX, -FY + T + 1.0, 1.0, 0.0, 11.0)
merlons_on(-GX, -FY + T + 1.0, -GX, -FY - 3.5, -1.0, 0.0, 11.0)
merlons_on(GX, -FY + T + 1.0, -GX, -FY + T + 1.0, 0.0, 1.0, 11.0)
K.portal(0.0, -FY - 3.5, 0.0, 3.4, 5.8, 0.0, -1.0, orders=2, shape='pointed', frame='mud', inner='shade', door='door', step=0.5)
K.opening('dark', 0.0, -FY + T + 1.0, 0.0, 3.4, 5.8, 0.0, 1.0, 'pointed', 0.6)
for x in (-3.6, 3.6):
    K.opening('dark', x, -FY - 3.5, 7.2, 0.5, 1.4, 0.0, -1.0, 'rect', 0.4)
spouts(-GX, -FY - 3.5, GX, -FY - 3.5, 0.0, -1.0, 10.3)

# ------------------------------------------------------------------ the al-Qubba mosque, the keep, the barracks
MX0, MX1, MY0, MY1, MH = -25.0, -7.0, -3.0, 15.0, 9.0
MCX, MCY = (MX0 + MX1) / 2, (MY0 + MY1) / 2
K.box('dome', MX0, MY0, MX1, MY1, -0.3, MH)
MO = [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)]
K.band('mud', MO, MH - 0.6, MH, 0.2)
for (ax, ay), (bx, by), (nx, ny) in ((MO[0], MO[1], (0.0, -1.0)), (MO[1], MO[2], (1.0, 0.0)), (MO[2], MO[3], (0.0, 1.0)), (MO[3], MO[0], (-1.0, 0.0))):
    for k in range(9):
        t = (k + 0.5) / 9
        K.relief('dome', ax + (bx - ax) * t, ay + (by - ay) * t, nx, ny, -0.5, 0.25, [(-0.55, MH - 0.05), (0.55, MH - 0.05), (0.0, MH + 0.9)])
    if ny > -0.5:                                     # none behind the porch
        for t in (0.2, 0.5, 0.8):
            K.window(ax + (bx - ax) * t, ay + (by - ay) * t, 4.6, 1.2, 2.2, nx, ny, shape='pointed', frame='mud', glass='dark', sill=False, bars=False, depth=0.25)
K.dome(MCX, MCY, MH, 7.4, 7.6, M['ahDome'], drum=2.2, drum_mat=M['ahDome'], cornice_mat=M['ahMud'], drum_windows=8, frame='mud', glass='dark', name='ahQubba')
K.box('gold', MCX - 0.09, MCY - 0.09, MCX + 0.09, MCY + 0.09, MH + 2.2 + 7.4, MH + 2.2 + 9.6)
K.blob('gold', MCX, MCY, MH + 2.2 + 9.0, 0.35)
PY0 = MY0 - 4.5                                       # the porch on the court side
K.box('dome', MX0, PY0, MX1, MY0 + 0.2, -0.3, 6.0)
K.band('mud', [(MX0, PY0), (MX1, PY0), (MX1, MY0 + 0.2), (MX0, MY0 + 0.2)], 5.5, 6.0, 0.2)
for k in range(5):
    K.opening('shade', MX0 + (MX1 - MX0) * (k + 0.5) / 5, PY0, 0.0, 2.6, 4.4, 0.0, -1.0, 'pointed', 0.8)
for k in range(7):
    K.relief('dome', MX0 + (MX1 - MX0) * (k + 0.5) / 7, PY0, 0.0, -1.0, -0.5, 0.25, [(-0.5, 5.95), (0.5, 5.95), (0.0, 6.8)])

KX0, KX1, KY0, KY1, KH = 13.0, 23.0, 6.0, 16.0, 15.0     # the keep
K.box('plaster', KX0, KY0, KX1, KY1, -0.3, KH)
KO = [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)]
K.band('mud', KO, KH - 1.7, KH - 1.3, 0.1)
for (ax, ay), (bx, by), (nx, ny) in ((KO[0], KO[1], (0.0, -1.0)), (KO[1], KO[2], (1.0, 0.0)), (KO[2], KO[3], (0.0, 1.0)), (KO[3], KO[0], (-1.0, 0.0))):
    merlons_on(ax, ay, bx, by, nx, ny, KH)
    spouts(ax, ay, bx, by, nx, ny, KH - 0.7)
    for z in (4.0, 9.0):
        K.opening('dark', (ax + bx) / 2, (ay + by) / 2, z, 0.55, 1.6, nx, ny, 'rect', 0.4)
K.opening('door', (KX0 + KX1) / 2, KY0, 0.0, 1.6, 2.6, 0.0, -1.0, 'pointed', 0.4)

for x0, y0, x1, y1, fx, fy in ((-FX + T, FY - T - 5.5, FX - T, FY - T, 0.0, -1.0), (-FX + T, -FY + T, -FX + T + 5.5, FY - T - 5.5, 1.0, 0.0)):
    K.box('mud', x0, y0, x1, y1, -0.3, 4.4)
    K.band('plaster', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 4.0, 4.4, 0.12)
    L = (x1 - x0) if fy else (y1 - y0)
    n = int(L / 4.6)
    for k in range(n):
        t = (k + 0.5) / n
        px = x0 + (x1 - x0) * t if fy else x1
        py = y0 if fy else y0 + (y1 - y0) * t
        if fy and abs(px - (KX0 + KX1) / 2) < 7.0:
            continue
        K.opening('door', px, py, 0.0, 1.2, 2.3, fx, fy, 'rect', 0.3)
        K.opening('dark', px + (1.6 if fy else 0.0), py + (0.0 if fy else 1.6), 1.3, 0.5, 0.7, fx, fy, 'rect', 0.3)
lathe('ahWell', M['ahMud'], [(1.4 * S, 0.0), (1.4 * S, 0.9 * S), (1.0 * S, 0.9 * S), (1.0 * S, 0.2 * S)], PL.p(4.0, -8.0, -0.1), segs=32)
BUILT = [(-FX - 6.5, -FY - 6.5, FX + 6.5, FY + 6.5)]

# ------------------------------------------------------------------ the date-palm groves, the court's palms, people
REACH_M = PL.reach


def free(x, y, r):
    if PL.r(x, y) > REACH_M - r - 1.0:
        return False
    if any(p < x < q and s < y < t for p, s, q, t in BUILT):
        return False
    if y < -FY and abs(x) < 10.0:
        return False
    return not (y < -FY - 4.0 and abs(x) < 26.0 and y > -FY - 15.0)


def date_palm(x, y, h, lx, ly, name):
    """A date palm: its trunk leaning (lx, ly) metres at the top, a full crown of drooping fronds round a
    tuft of rising ones (the role 'palm')."""
    bx, by = PL.xy(x, y)
    z0 = PL.p(0.0, 0.0, 0.0).z
    tube(name + 'Trunk', M['trunk'], [(bx, by, z0), (bx + 0.4 * lx * S, by + 0.4 * ly * S, z0 + h * 0.5 * S), (bx + lx * S, by + ly * S, z0 + h * S)], 0.32 * S)
    bm = K.bm('palm')
    top = Vector((bx + lx * S, by + ly * S, z0 + h * S))
    for j in range(16):
        a = 2 * math.pi * (j + 0.3 * (j % 2)) / 16
        droop = (0.55 + 0.35 * (j % 3) / 2) * S
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(top + Vector((1.55 * S * math.cos(a), 1.55 * S * math.sin(a), -droop)))
                                   @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(0.25, 4, 'Y') @ Matrix.Diagonal((2.1 * S, 0.55 * S, 0.32 * S, 1)))
    for j in range(7):
        a = 2 * math.pi * (j + 0.5) / 7
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(top + Vector((0.7 * S * math.cos(a), 0.7 * S * math.sin(a), 0.45 * S)))
                                   @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-0.55, 4, 'Y') @ Matrix.Diagonal((1.3 * S, 0.45 * S, 0.3 * S, 1)))


def thinned(x, y):
    """The front-left, in front of the south-west tower: only every third clump."""
    return x < -16.0 and y < -FY + 6.0 and rng.random() < 0.67


k = 0
for i in range(-10, 11):
    for j in range(-10, 11):
        cx = i * 7.8 + (j % 2) * 3.9 + rng.uniform(-1.5, 1.5)
        cy = j * 7.0 + rng.uniform(-1.4, 1.4)
        if not free(cx, cy, 5.5) or thinned(cx, cy):
            continue
        n = rng.choice((2, 2, 3))
        a0 = rng.uniform(0.0, 2 * math.pi)
        for q in range(n):
            a = a0 + 2 * math.pi * q / n
            px, py = cx + 1.3 * math.cos(a), cy + 1.3 * math.sin(a)
            lean = rng.uniform(0.5, 1.1)
            date_palm(px, py, rng.uniform(5.5, 8.5), lean * math.cos(a), lean * math.sin(a), f'ahPalm{k}')
            k += 1
for x, y, h in ((-26.0, -20.0, 7.0), (-30.0, 19.0, 7.5), (30.0, -2.0, 6.5), (28.0, -20.0, 7.5), (2.0, 20.0, 6.5)):
    date_palm(x, y, h, 0.5, 0.2, f'ahPalmIn{k}')
    k += 1


def drift_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.5
    return (abs(xm) < FX + 6.5 + m and abs(ym) < FY + 6.5 + m) or (ym < -FY and abs(xm) < 6.0 + m)


grass_drifts(land, area=None, size=0.024, density=1.3, cap=520, seed=41, colours=('#8e8f48', '#a8a35a', '#76803e'), avoid=drift_clear)
spots = [(0.0, -36.0), (1.5, -44.0), (-1.0, -52.0), (-2.0, -20.0), (6.0, -14.0), (-12.0, -12.0), (10.0, 4.0), (-4.0, 20.0), (20.0, -20.0), (-27.0, -8.0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1555)

K.build({'plaster': M['ahPlaster'], 'mud': M['ahMud'], 'dome': M['ahDome'], 'wood': M['ahWood'], 'door': M['ahDoor'], 'dark': M['ahDark'],
         'shade': M['ahShade'], 'palm': M['ahPalm'], 'gold': M['gold']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('al-ahsa-oasis')
