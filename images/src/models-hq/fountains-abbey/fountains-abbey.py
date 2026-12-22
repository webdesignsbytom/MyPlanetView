# Fountains Abbey in the high-quality look (hq.py), laid out in metres (the church and its ranges drawn
# a little shorter than they are): the great roofless Cistercian ruin in the Skell valley, seen from
# the east: the Chapel of Nine Altars with its tall empty east window and corner turrets, the
# presbytery and the transepts, the crossing's arches, Abbot Huby's tall tower at the north transept
# with its buttresses, belfry windows, battlements and pinnacles; the nave's round piers and pointed
# arcades, its clerestory and aisle walls, the west front; the cloister's lawn, the chapter house's
# arched doorways, the refectory's walls and the cellarium's long range; the River Skell past the
# abbey with a little stone bridge, mown lawns and gravel paths, the valley's trees, visitors.
# Run: blender -b --factory-startup -P fountains-abbey.py -- fountains-abbey-1024.png 1024 fountains-abbey.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1132)
S = 0.023
TURN = math.radians(-20.0)
LAWN = 1.0                                            # the lawns over the turf, in metres
WL = 0.35                                             # the river's surface
RC = PLINTH_R * 0.995 / S

M['abbey'] = cavity(ashlar('fountainsStone', '#bfae8e', '#a3937a', '#b09f80', 1.6, 0.6, S, rough=0.88), 0.02, 0.5)
M['abbeyDark'] = cavity(ashlar('hubyStone', '#ad9c7e', '#918268', '#9f8e70', 1.6, 0.6, S, rough=0.88), 0.02, 0.5)
M['lawn'] = banded(material('abbeyLawn', '#5f9c3e', 0.85, vary='#6aa846', vary_scale=10, bump=0.3, bump_scale=240), 'Y', 1 / (5.0 * S), 0.12)
M['garth'] = material('cloisterGarth', '#69a845', 0.85, vary='#74b14d', vary_scale=10, bump=0.3, bump_scale=240)
M['gravel'] = material('abbeyGravel', '#c9b99a', 0.9, vary='#b9a98a', vary_scale=40, bump=0.3, bump_scale=400)
M['skell'] = material('riverSkell', '#4f6d5c', 0.15, vary='#5a7a66', vary_scale=6, bump=0.06, bump_scale=60, coat=0.4)
M['mudBank'] = material('skellBank', '#6f6146', 0.95, vary='#625539', vary_scale=30, bump=0.4, bump_scale=500)
M['floor'] = cavity(masonry('cellarFloor', '#a69779', '#7a6d55', scale=1 / (0.6 * S), rough=0.9), 0.01, 0.7)
M['woods'] = material('valleyWoods', '#3f6e2e', 0.8, vary='#4b7c35', vary_scale=30, bump=0.4, bump_scale=300)
M['recessA'] = material('abbeyRecess', '#2c2823', 0.9)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def Z(z):
    return G + z * S


def xy(x, y):
    return (x * S, y * S)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def box3(bm, x0, y0, x1, y1, z0, z1):
    cube(bm, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the plan, east (the camera's side) at -y, north at +x
E0, E1 = -44.0, -35.0                                 # the Chapel of Nine Altars: its east and west walls
NX0, NX1 = -12.0, 24.0                                # its south and north ends
AX0, AX1, CX0, CX1 = -4.0, 16.0, 1.0, 11.0            # the aisles' outer walls, the central vessel's arcades
CR0, CR1 = -16.0, -6.0                                # the crossing and the transepts
ST0, NT1 = -16.0, 28.0                                # the south transept's end, the north transept's end
TX0, TX1 = 28.0, 38.0                                 # Huby's tower
NW = 28.0                                             # the west front
GX0, GX1, GY0, GY1 = -30.0, -8.0, -2.0, 24.0          # the cloister's lawn
RF0, RF1 = -42.0, -33.0                               # the refectory's range
CE0, CE1 = 27.0, 34.0                                 # the cellarium

# ------------------------------------------------------------------ the ground: lawns, the river on the left, the valley's sides
def river_x(y):
    return -52.0 + 1.5 * math.sin(y / 11.0)


def rect_d(x, y, x0, y0, x1, y1):
    """How far outside a rectangle (negative inside)."""
    qx, qy = max(x0 - x, x - x1), max(y0 - y, y - y1)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)


def height(x, y):
    d = x - river_x(y)
    if abs(d) < 3.2:
        h = WL
    elif abs(d) < 5.0:
        h = WL + (LAWN - WL) * smooth((abs(d) - 3.2) / 1.8)
    else:
        h = LAWN
    if x > 44.0:                                      # the valley side rising on the right
        h += 6.0 * smooth((x - 44.0) / 12.0)
    if y > 44.0:
        h += 4.0 * smooth((y - 44.0) / 12.0)
    return WL + (h - WL) * (1.0 - smooth((math.hypot(x, y) - (RC - 5.0)) / 4.6))


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    d = abs(xm - river_x(ym))
    if d < 3.0 and z / S < WL + 0.15:
        return 1
    if d < 4.6:
        return 2
    if GX0 < xm < GX1 and GY0 < ym < GY1:
        return 4 if abs(xm - (GX0 + GX1) / 2) < 1.0 or abs(ym - (GY0 + GY1) / 2) < 1.0 else 3
    if ((abs(xm - 6.0) < 1.8 and ym < E0 - 1.0) or (abs(ym + 52.0) < 1.8 and xm > -46.0) or (abs(xm + 45.5) < 1.3 and ym < 30.0)
            or (abs(ym) < 1.2 and river_x(ym) + 4.0 < xm < -44.0)):
        return 4
    return 0


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['lawn'], M['skell'], M['mudBank'], M['garth'], M['gravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
STONE, DARKSTONE, RECESS = bmesh.new(), bmesh.new(), []


def turret(name, x, y, r, z0, h, mat):
    lathe(name, mat, [(r * S, 0.0), (r * S, h * S), ((r + 0.25) * S, (h + 0.2) * S), ((r + 0.25) * S, (h + 0.8) * S), (0.0, (h + 0.8) * S)],
          P(x, y, z0), segs=8)




def ruin_wall(a, b, bays, thick, z0, sill, spring, top, half, pointed=0.7, ragged=1.2, bm=None, mat=None, name='wall'):
    """A ruined wall from a to b (metres, its thickness to the left of a-b): solid up to the sill, piers
    between `bays` see-through openings of half width `half`, their arches springing at `spring`, the
    wall on up to `top`, its top left broken."""
    bm = STONE if bm is None else bm
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = -ty, tx
    rot = math.atan2(ty, tx)
    if sill > z0:
        cube(bm, (ax + bx) / 2 + nx * thick / 2, (ay + by) / 2 + ny * thick / 2, (z0 + sill) / 2, L, thick, sill - z0, rot)
    bay = L / bays
    pier = bay - 2.0 * half
    for k in range(bays + 1):
        if k == 0:
            w, u = pier / 2, pier / 4
        elif k == bays:
            w, u = pier / 2, L - pier / 4
        else:
            w, u = pier, k * bay
        cube(bm, ax + tx * u + nx * thick / 2, ay + ty * u + ny * thick / 2, (sill + spring) / 2, w, thick, spring - sill, rot)
    pts = [xy(ax + tx * bay * k, ay + ty * bay * k) for k in range(bays + 1)]
    arcade_path(name, M['abbey'] if mat is None else mat, pts, thick * S, Z(spring), (top - spring) * S, half * S, pointed=pointed, normal_side=1)
    lr = random.Random(int(abs(ax * 7 + ay * 13 + bx * 17 + by * 19)))
    u = 0.0
    while u < L - 0.5:
        w = min(lr.uniform(1.0, 3.5), L)
        h = lr.uniform(0.0, ragged)
        if h > 0.25:
            uu = min(u + w / 2, L - w / 2)
            cube(bm, ax + tx * uu + nx * thick / 2, ay + ty * uu + ny * thick / 2, top + h / 2 - 0.05, w, thick * 0.92, h + 0.1, rot)
        u += w


def tiers(a, b, bays, thick, half, levels, pointed=0.7, name='tiers'):
    """A wall of several storeys of openings: levels of (z0, sill, spring, top)."""
    for k, (z0, sill, spring, top) in enumerate(levels):
        ruin_wall(a, b, bays, thick, z0, sill, spring, top, half, pointed=pointed, ragged=1.4 if k == len(levels) - 1 else 0.0, name=f'{name}{k}')


def lump(bm, x0, y0, x1, y1, z0, z1):
    box3(bm, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z0, z1)


L0 = LAWN - 0.3
# ------------------------------------------------------------------ the Chapel of Nine Altars, the east end
FLANK = [(L0, LAWN + 2.5, LAWN + 9.0, LAWN + 13.0), (LAWN + 13.0, LAWN + 15.0, LAWN + 20.5, LAWN + 24.0)]
tiers((NX0, E0), (0.4, E0), 3, 1.6, 0.85, FLANK, name='nineAltarsS')
tiers((11.6, E0), (NX1, E0), 3, 1.6, 0.85, FLANK, name='nineAltarsN')
ruin_wall((0.4, E0), (11.6, E0), 1, 1.6, L0, LAWN + 4.0, LAWN + 17.5, LAWN + 25.5, 3.3, pointed=0.9, ragged=1.6, name='eastWindow')
tiers((NX0, E1), (NX0, E0), 2, 1.4, 1.0, FLANK, name='nineAltarsSouthEnd')
tiers((NX1, E0), (NX1, E1), 2, 1.4, 1.0, FLANK, name='nineAltarsNorthEnd')
tiers((AX0, E1), (NX0, E1), 1, 1.2, 1.2, FLANK, name='nineAltarsWestS')
tiers((NX1, E1), (AX1, E1), 1, 1.2, 1.2, FLANK, name='nineAltarsWestN')
for k, x in enumerate((NX0, 0.4, 11.6, NX1)):          # the buttress turrets on the east front
    turret(f'eastTurret{k}', x, E0 - 0.2, 1.3, L0, 25.5 + (1.5 if 0 < k < 3 else 0.0), M['abbey'])
# the great window's tracery stubs: a mullion and the springing of its arches
lump(STONE, 5.7, E0 + 0.5, 6.3, E0 + 1.1, LAWN + 4.0, LAWN + 13.0)
lump(STONE, 2.9, E0 + 0.5, 9.1, E0 + 1.1, LAWN + 4.0, LAWN + 4.6)

# ------------------------------------------------------------------ the presbytery, the crossing and the transepts
PRES = [(L0, LAWN + 3.0, LAWN + 7.5, LAWN + 9.0), (LAWN + 9.0, LAWN + 10.5, LAWN + 15.5, LAWN + 18.0)]
tiers((AX0, CR0), (AX0, E1), 4, 1.3, 1.1, PRES, name='presbyteryS')
tiers((AX1, E1), (AX1, CR0), 4, 1.3, 1.1, PRES, name='presbyteryN')
for x in (CX0, CX1):                                  # the crossing's four great piers and its arches
    for y in (CR0, CR1):
        lump(STONE, x - 1.3, y - 1.3, x + 1.3, y + 1.3, L0, LAWN + 14.0)
ruin_wall((CX0 - 1.3, CR1 - 1.0), (CX1 + 1.3, CR1 - 1.0), 1, 2.0, LAWN + 13.0, LAWN + 13.0, LAWN + 13.0, LAWN + 21.0, 4.6, pointed=0.6, ragged=1.0, name='crossingWest')
ruin_wall((CX0 - 1.3, CR0 - 1.0), (CX1 + 1.3, CR0 - 1.0), 1, 2.0, LAWN + 13.0, LAWN + 13.0, LAWN + 13.0, LAWN + 20.0, 4.6, pointed=0.6, ragged=1.0, name='crossingEast')
ruin_wall((CX0 + 1.0, CR0 - 1.3), (CX0 + 1.0, CR1 + 1.3), 1, 2.0, LAWN + 13.0, LAWN + 13.0, LAWN + 13.0, LAWN + 19.0, 4.4, pointed=0.6, ragged=0.8, name='crossingSouth')
TR = [(L0, L0, LAWN + 6.5, LAWN + 11.0), (LAWN + 11.0, LAWN + 12.5, LAWN + 16.5, LAWN + 18.5)]
TRW = [(L0, LAWN + 3.0, LAWN + 7.5, LAWN + 11.0), (LAWN + 11.0, LAWN + 12.5, LAWN + 16.5, LAWN + 18.5)]
tiers((ST0, CR0), (AX0, CR0), 2, 1.3, 2.0, TR, name='southTranseptE')
tiers((AX0, CR1), (ST0, CR1), 2, 1.3, 1.0, TRW, name='southTranseptW')
ruin_wall((ST0, CR1), (ST0, CR0), 1, 1.4, L0, LAWN + 4.5, LAWN + 13.0, LAWN + 19.5, 2.5, pointed=0.8, ragged=1.5, name='southTranseptEnd')
tiers((AX1, CR0), (NT1, CR0), 2, 1.3, 2.0, TR, name='northTranseptE')
tiers((NT1, CR1), (AX1, CR1), 2, 1.3, 1.0, TRW, name='northTranseptW')

# ------------------------------------------------------------------ Abbot Huby's tower
TH = 42.0
TCY = (CR0 + CR1) / 2
lump(DARKSTONE, TX0, CR0, TX1, CR1, L0, LAWN + TH)
for cx, sx in ((TX0, -1.0), (TX1, 1.0)):              # stepped buttresses at its corners
    for cy, sy in ((CR0, -1.0), (CR1, 1.0)):
        for z0, z1, p in ((L0, 15.0, 1.7), (15.0, 29.0, 1.25), (29.0, 38.5, 0.8)):
            lump(DARKSTONE, cx - sx * 1.5, cy, cx, cy + sy * p, z0, LAWN + z1)
            lump(DARKSTONE, cx, cy - sy * 1.5, cx + sx * p, cy, z0, LAWN + z1)
            lump(DARKSTONE, cx - sx * 1.6, cy + sy * (p - 0.15), cx + 0.1 * sx, cy + sy * (p + 0.2), LAWN + z1 - 0.6, LAWN + z1)
for z in (14.0, 28.0, 37.5):
    lump(DARKSTONE, TX0 - 0.3, CR0 - 0.3, TX1 + 0.3, CR1 + 0.3, LAWN + z, LAWN + z + 0.5)
lump(DARKSTONE, TX0 - 0.35, CR0 - 0.35, TX1 + 0.35, CR1 + 0.35, LAWN + TH - 0.3, LAWN + TH + 0.6)
for k in range(7):                                    # the battlements
    t = -4.3 + 8.6 * k / 6
    for x0, y0, x1, y1 in ((TX0 + 5 + t - 0.45, CR0 - 0.35, TX0 + 5 + t + 0.45, CR0 + 0.5), (TX0 + 5 + t - 0.45, CR1 - 0.5, TX0 + 5 + t + 0.45, CR1 + 0.35),
                           (TX0 - 0.35, TCY + t - 0.45, TX0 + 0.5, TCY + t + 0.45), (TX1 - 0.5, TCY + t - 0.45, TX1 + 0.35, TCY + t + 0.45)):
        lump(DARKSTONE, x0, y0, x1, y1, LAWN + TH + 0.6, LAWN + TH + 1.7)
PINS = [(TX0, CR0), (TX1, CR0), (TX0, CR1), (TX1, CR1)]
for k, (x, y) in enumerate(PINS):
    lathe(f'hubyPinnacle{k}', M['abbeyDark'], [(0.75 * S, 0.0), (0.75 * S, 3.4 * S), (0.95 * S, 3.6 * S), (0.95 * S, 3.9 * S), (0.55 * S, 4.0 * S),
                                               (0.0, 7.0 * S)], P(x, y, LAWN + TH + 0.5), segs=8)
for k, (x, y) in enumerate(((TX0 + 5.0, CR0), (TX0 + 5.0, CR1), (TX0, TCY), (TX1, TCY))):
    lathe(f'hubyMidPinnacle{k}', M['abbeyDark'], [(0.5 * S, 0.0), (0.5 * S, 2.2 * S), (0.65 * S, 2.4 * S), (0.0, 4.6 * S)], P(x, y, LAWN + TH + 1.5), segs=8)
MULL = []
for face, (fx, fy, nx, ny) in enumerate(((TX0 + 5.0, CR0 - 0.02, 0, -1), (TX1 + 0.02, TCY, 1, 0), (TX0 + 5.0, CR1 + 0.02, 0, 1), (TX0 - 0.02, TCY, -1, 0))):
    tx, ty = -ny, nx
    stages = [(4.0, 3.4, 8.5, 1)] if face < 3 else []
    stages += [(17.0, 1.3, 8.0, 2), (30.0, 1.5, 6.5, 2)]
    for z0, w, h, n in stages:
        for q in range(n):
            off = 0.0 if n == 1 else (q - 0.5) * 3.4
            RECESS.append((*xy(fx + tx * off, fy + ty * off), Z(LAWN + z0), w * S, h * S, (nx, ny), 'pointed'))
            MULL.append((*xy(fx + tx * off, fy + ty * off), Z(LAWN + z0), 0.22 * S, (h - w * 0.5) * S, (nx, ny), 'rect'))
            MULL.append((*xy(fx + tx * off, fy + ty * off), Z(LAWN + z0 + h * 0.55), w * S, 0.22 * S, (nx, ny), 'rect'))

# ------------------------------------------------------------------ the nave: round piers, pointed arcades, the clerestory, the aisles, the west front
BAYS = 8
for x in (CX0, CX1):
    for k in range(1, BAYS):
        y = CR1 + (NW - CR1) * k / BAYS
        cylinder(f'pierBase{x}{k}', M['abbey'], 1.2 * S, 0.6 * S, P(x, y, L0), segs=16)
        cylinder(f'pier{x}{k}', M['abbey'], 0.95 * S, 7.2 * S, P(x, y, L0), segs=20)
        cylinder(f'pierCap{x}{k}', M['abbey'], 1.2 * S, 0.5 * S, P(x, y, LAWN + 6.7), segs=16, r2=1.0 * S)
for x in (CX0 + 0.6, CX1 + 0.6):
    ruin_wall((x, CR1 + 1.3), (x, NW), BAYS, 1.2, LAWN + 7.2, LAWN + 7.2, LAWN + 7.2, LAWN + 12.0, 1.35, pointed=0.55, ragged=0.0, name=f'arcade{x}')
    ruin_wall((x, CR1 + 1.3), (x, NW), BAYS, 1.2, LAWN + 12.0, LAWN + 13.2, LAWN + 15.8, LAWN + 18.0, 0.55, pointed=0.0, ragged=1.3, name=f'clerestory{x}')
AISLE = (L0, LAWN + 2.5, LAWN + 5.6, LAWN + 7.6)
ruin_wall((AX0 + 1.2, CR1), (AX0 + 1.2, NW), BAYS, 1.2, *AISLE, 0.75, pointed=0.0, ragged=0.9, name='southAisle')
ruin_wall((AX1, CR1), (AX1, NW), BAYS, 1.2, *AISLE, 0.75, pointed=0.0, ragged=0.9, name='northAisle')
ruin_wall((CX0 - 0.6, NW), (CX1 + 0.6, NW), 1, 1.6, L0, LAWN + 9.0, LAWN + 16.0, LAWN + 22.0, 2.6, pointed=0.8, ragged=1.6, name='westFront')
ruin_wall((AX0, NW), (CX0 - 0.6, NW), 1, 1.5, L0, LAWN + 2.5, LAWN + 5.8, LAWN + 8.5, 0.8, pointed=0.0, ragged=0.6, name='westFrontS')
ruin_wall((CX1 + 0.6, NW), (AX1, NW), 1, 1.5, L0, LAWN + 2.5, LAWN + 5.8, LAWN + 8.5, 0.8, pointed=0.0, ragged=0.6, name='westFrontN')
for x0, x1, y0, y1 in ((AX0, AX0 + 0.8, NW + 1.6, NW + 6.3), (AX1 - 0.8, AX1, NW + 1.6, NW + 6.3), (AX0, AX1, NW + 5.5, NW + 6.3)):  # the Galilee porch's footings
    lump(STONE, x0, y0, x1, y1, L0, LAWN + 0.9)

# ------------------------------------------------------------------ the cloister: its lawn, the chapter house, the refectory, the cellarium
for x0, y0, x1, y1 in ((GX0 - 0.6, GY0 - 0.6, GX1 + 0.6, GY0), (GX0 - 0.6, GY1, GX1 + 0.6, GY1 + 0.6), (GX0 - 0.6, GY0, GX0, GY1), (GX1, GY0, GX1 + 0.6, GY1)):
    lump(STONE, x0, y0, x1, y1, L0, LAWN + 0.7)
ruin_wall((-20.0, CR1 + 1.0), (-32.0, CR1 + 1.0), 3, 1.2, L0, L0, LAWN + 4.0, LAWN + 6.5, 1.4, pointed=0.0, ragged=0.8, name='chapterHouseDoors')
ruin_wall((RF0, CR0), (ST0, CR0), 6, 1.1, L0, LAWN + 1.8, LAWN + 4.6, LAWN + 6.0, 0.7, pointed=0.0, ragged=1.0, name='eastRange')
lump(STONE, RF0, CR0, RF0 + 1.1, CR1 + 1.0, L0, LAWN + 4.5)
for x in (-30.0, -26.0, -22.0):                       # the chapter house's column stumps
    for y in (-13.0, -9.5):
        cylinder(f'chapterColumn{x}{y}', M['abbey'], 0.45 * S, 1.4 * S, P(x, y, L0), segs=12)
ruin_wall((RF0, CE0), (RF0, CR1 + 1.0), 6, 1.2, L0, LAWN + 3.0, LAWN + 8.0, LAWN + 11.0, 1.0, pointed=0.6, ragged=1.2, name='refectoryOuter')
ruin_wall((RF1, CR1 + 1.0), (RF1, CE0), 6, 1.2, L0, LAWN + 2.5, LAWN + 6.0, LAWN + 9.0, 1.1, pointed=0.6, ragged=1.0, name='refectoryInner')
lump(STONE, RF0, CE0 - 1.0, RF1, CE0, L0, LAWN + 9.0)
lump(STONE, RF0, CE0, AX0, CE1, L0, LAWN + 6.0)        # the cellarium: its vaulted undercroft, still roofed
lump(STONE, RF0 - 0.3, CE0 - 0.3, AX0 + 0.3, CE1 + 0.3, LAWN + 5.7, LAWN + 6.1)
for k in range(10):
    x = RF0 + 1.5 + (AX0 - RF0 - 3.0) * k / 9
    for y0, y1 in ((CE0 - 1.0, CE0), (CE1, CE1 + 1.0)):
        lump(STONE, x - 0.5, y0, x + 0.5, y1, L0, LAWN + 5.0)
    if k < 9:
        RECESS.append((*xy(x + 1.9, CE0 - 0.02), Z(LAWN + 1.6), 0.8 * S, 2.2 * S, (0, -1), 'round'))
ruin_wall((AX0, CE0), (RF0, CE0), 9, 1.0, LAWN + 6.1, LAWN + 7.4, LAWN + 10.0, LAWN + 12.0, 0.6, pointed=0.0, ragged=1.0, name='cellariumUpperE')
ruin_wall((RF0, CE1 - 1.0), (AX0, CE1 - 1.0), 9, 1.0, LAWN + 6.1, LAWN + 7.4, LAWN + 10.0, LAWN + 12.0, 0.6, pointed=0.0, ragged=1.0, name='cellariumUpperW')
slab('cellariumTop', M['garth'], [xy(RF0 + 0.3, CE0 - 1.0), xy(AX0 - 0.3, CE0 - 1.0), xy(AX0 - 0.3, CE1 - 1.0), xy(RF0 + 0.3, CE1 - 1.0)], Z(LAWN + 6.1), Z(LAWN + 6.2))
RECESS.append((*xy(AX0 + 0.02, (CE0 + CE1) / 2), Z(LAWN), 2.4 * S, 3.8 * S, (1, 0), 'round'))

finish('abbeyStone', STONE, M['abbey'], smooth_sides=False)
finish('hubyTower', DARKSTONE, M['abbeyDark'], smooth_sides=False)
windows('openings', M['recessA'], RECESS, depth=0.3 * S)
windows('towerMullions', M['abbeyDark'], MULL, depth=0.36 * S)

# ------------------------------------------------------------------ the River Skell's bridge
BR = bmesh.new()
rx = river_x(0.0)
arcade_path('skellBridge', M['abbey'], [xy(rx - 5.0, -1.6), xy(rx + 5.0, -1.6)], 3.2 * S, Z(WL - 0.6), (LAWN + 0.6 - WL + 0.6) * S, 3.4 * S, pointed=0.0)
for y0 in (-1.9, 1.3):
    lump(BR, rx - 5.0, y0, rx + 5.0, y0 + 0.6, LAWN + 0.5, LAWN + 1.4)
finish('skellBridgeParapets', BR, M['abbey'], smooth_sides=False)
slab('skellBridgeDeck', M['gravel'], [xy(rx - 5.0, -1.3), xy(rx + 5.0, -1.3), xy(rx + 5.0, 1.3), xy(rx - 5.0, 1.3)], Z(LAWN + 0.55), Z(LAWN + 0.62))

# ------------------------------------------------------------------ the valley's trees, kept well back from the ruins
TREES = []
for _ in range(2000):
    x, y = rng.uniform(-64, 64), rng.uniform(-64, 64)
    r = math.hypot(x, y)
    if (r > RC - 7.5 or rect_d(x, y, RF0 - 1.0, E0 - 2.0, TX1 + 1.0, CE1 + 1.0) < 9.0 or abs(x - river_x(y)) < 6.0 or (y < E0 and -30.0 < x < 50.0)
            or abs(x - 6.0) < 6.0 and y < E0 or abs(y + 52.0) < 4.0 or abs(x + 45.5) < 3.5 or any(math.hypot(x - a, y - b) < 5.5 for a, b, _ in TREES)):
        continue
    if x > 40.0 or y > 38.0 or x < river_x(y) or rng.random() < 0.12:
        TREES.append((x, y, height(x, y)))
for k, (x, y, hz) in enumerate(TREES[:34]):
    big = rng.uniform(0.85, 1.25)
    tree(f'tree{k}', *xy(x, y), h=9.0 * big * S, r=4.2 * big * S, mat=('leaf', 'leafDark', 'woods')[k % 3], z=Z(hz) - 0.2 * S)

# ------------------------------------------------------------------ visitors
SPOTS = [(6.0, -50.0), (4.5, -47.0), (-10.0, -52.0), (20.0, -51.5), (-45.5, -20.0), (-45.0, 10.0), (6.0, 5.0), (8.0, 15.0), (-19.0, 10.0), (-25.0, 20.0),
         (20.0, -25.0), (-30.0, -10.0), (32.0, -22.0), (-8.0, -40.0)]
for k, (x, y) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'yellow', 'blue', 'green', 'white', 'denim')[k % 6], scale=0.75, z=Z(height(x, y)) + 0.0004)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('fountains-abbey')
