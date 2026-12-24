# Valparaíso in the high-quality look (hq.py), laid out in metres (drawn nearer together): one of the
# port's steep hills crowded with houses clad in corrugated iron painted every colour, their tin roofs
# stepping up the slope, white window frames and balconies, palms and scrub between; an ascensor's twin
# cars on their inclined tracks, carried on a stone ramp from the station in the lower town to the
# upper station with its lookout; a stairway climbing beside it; the lower town's old commercial
# buildings and the Turri clock tower on the street along the quay, a green trolleybus, the harbour
# with its pier and fishing boats; people. The ground is one piece with the base's rim: the sea at the turf's
# top wraps over the edge, matte, down to the wood; the quay and the hill come down to it inside the rim.
# Run: blender -b --factory-startup -P valparaiso.py -- valparaiso-1024.png 1024 valparaiso.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1536)
M['vaEarth'] = material('vaEarth', '#9b8a64', 0.9, vary='#7f8a4c', vary_scale=7, bump=0.35, bump_scale=160)
M['vaPave'] = masonry('vaPave', '#a59d90', '#80796d', scale=110.0, vary='#9a9285')
M['vaQuay'] = masonry('vaQuay', '#a19a8c', '#7a7366', scale=40.0, vary='#958e80')
M['vaConcrete'] = material('vaConcrete', '#b9b4aa', 0.85, vary='#aca79c', vary_scale=30, bump=0.15, bump_scale=200)
M['vaTrim'] = material('vaTrim', '#f3efe6', 0.7)
M['vaRail'] = material('vaRail', '#3a3836', 0.45, metallic=0.6)
M['vaStation'] = material('vaStation', '#d9c28a', 0.8, vary='#cdb67e', vary_scale=20)
M['vaWood'] = material('vaWood', '#8a5a36', 0.8, vary='#7a4e2f', vary_scale=30)
M['vaBus'] = material('vaBus', '#3d7a4e', 0.5, coat=0.3)
M['vaPalm'] = material('vaPalm', '#4f8a3a', 0.8, vary='#3f7a30', vary_scale=14, bump=0.3, bump_scale=90)
M['vaScrub'] = material('vaScrub', '#5d8a3c', 0.85, vary='#4d7a33', vary_scale=14, bump=0.4, bump_scale=90)
WALLS = [banded(material(f'vaWall{k}', c, 0.65, vary=c, vary_scale=12), 'Z', 420.0, 0.35)
         for k, c in enumerate(('#e8c13a', '#3f7fc4', '#e46a9a', '#4fae6a', '#ef8a2f', '#8a5fb5', '#d9433a', '#3fb6b0', '#f2e6c4', '#9fc54a'))]
ROOFS = [banded(material(f'vaRoof{k}', c, 0.5, vary=c, vary_scale=10, metallic=0.25), 'X', 380.0, 0.4)
         for k, c in enumerate(('#8e9399', '#a2593b', '#b6463a', '#7c8a92'))]
BOATS = [material(f'vaBoat{k}', c, 0.55) for k, c in enumerate(('#2f6fb0', '#c8453a', '#f0ece2', '#e0b23a'))]

S = 0.034               # metres to the tile's units
CX0, CY0 = 0.0, 4.0
RC = (PLINTH_R - 0.006) / S
Q, W = 1.5, 0.3          # the lower town's height, the sea's
Y0, Y1 = -8.0, 22.0      # the slope's foot and brow
YQ = -19.5               # the quay's edge


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def softplus(z):
    return math.log1p(math.exp(-abs(z))) + max(z, 0.0)


def hill(x, y):
    hh = 26.0 + 3.0 * math.sin(x / 9.0 + 0.6)
    t = (y - Y0) / (Y1 - Y0)
    k = 14.0
    return hh * (softplus(t * k) - softplus((t - 1) * k)) / k


def H(x, y):
    if y < YQ:
        return W
    return Q + hill(x, y)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + (z - W) * S))   # the sea at the turf's top


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


QW = 0.35                # the quay wall's batter, in metres
YW = YQ - 0.6            # the quay wall's top edge, where the pier meets it


def ground_h(x, y):
    """The ground's height above the sea: the sea, the quay wall, the lower town, the hill fading to the
    town's level by the rim."""
    s = smoothstep(YW - QW, YW, y)
    return s * ((Q - W) + hill(x, y) * (1.0 - smoothstep(1.30, 1.47, rad(x, y) * S)))


def Hg(x, y):
    """The ground's height as drawn (H's heights), the hill's fade by the rim included."""
    return W + ground_h(x, y)


def ground(z, nz, x, y):
    ym = y / S + CY0
    if ym < YW - QW:          # the shoreline: the sea in front of the quay
        return 1
    if nz < 0.55 and ym < YW + 0.2:
        return 3              # the quay wall
    return 2 if ym > Y0 - 1.0 else 0


land = ground_tile(lambda xs, ys: ground_h(xs / S + CX0, ys / S + CY0) * S,
                   [M['vaPave'], M['water'], M['vaEarth'], M['vaQuay']], ground, rings=460, segs=1400)
BEFORE = set(bpy.data.objects)
TRIM, CONC, RAIL, QUAY, STATION, WOOD, TRUNK = (bmesh.new() for _ in range(7))
WALLBM = [bmesh.new() for _ in WALLS]
ROOFBM = [bmesh.new() for _ in ROOFS]
DARK, SCRUB, PALMS = [], [], []


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def dark(x, y, z, w, h, nrm, shape='rect'):
    q = P(x, y, z)
    DARK.append((q.x, q.y, q.z, w * S, h * S, nrm, shape))


def window(x, y, z, w, h, shape='rect'):
    """A window on a front facing -y, in a white frame."""
    box(TRIM, x - w / 2 - 0.18, y - 0.08, x + w / 2 + 0.18, y + 0.05, z - 0.18, z + h + 0.18)
    dark(x, y - 0.08, z, w, h, (0, -1), shape)


# ------------------------------------------------------------------ the quay, the harbour's pier, the boats
box(CONC, -17.0, YQ - 11.0, -13.5, YQ - 0.5, Q - 0.25, Q + 0.05)           # the pier
for k in range(5):
    for sx in (-17.0, -13.5):
        box(CONC, sx - 0.2 + (0.2 if sx < -15 else -0.2), YQ - 10.5 + 2.4 * k, sx + 0.2 + (0.2 if sx < -15 else -0.2), YQ - 10.1 + 2.4 * k, W - 0.6, Q - 0.25)


def boat(name, x, y, ang, k, ln=7.0, bw=2.4):
    m = Matrix.Translation(P(x, y, W - 0.15)) @ Matrix.Rotation(ang, 4, 'Z')
    hull = [(-ln / 2, 0.0), (ln / 2 - 1.2, 0.0), (ln / 2 + 0.3, 1.1), (ln / 2 + 0.5, 1.3), (-ln / 2 - 0.2, 1.3)]
    bm = bmesh.new()
    pts = []
    for s in (-1, 1):
        pts.append([bm.verts.new((u * S, s * (bw / 2) * (0.8 if z < 0.5 else 1.0) * S, z * S)) for u, z in hull])
    add_prism(bm, pts[0], pts[1])
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    finish(name, bm, BOATS[k], smooth_sides=False)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-0.8 * S, 0.0, 1.9 * S)) @ Matrix.Diagonal((1.8 * S, 1.6 * S, 1.3 * S, 1.0)))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    finish(name + 'Cabin', bm, M['vaTrim'], smooth_sides=False)


boat('boat0', -9.0, YQ - 6.0, 0.3, 0)
boat('boat1', -21.5, YQ - 5.0, 1.4, 1)
boat('boat2', 3.0, YQ - 9.0, -0.2, 3)
boat('boat3', 14.0, YQ - 6.5, 0.6, 2, ln=8.5, bw=2.8)

# ------------------------------------------------------------------ the ascensor: its ramp, twin tracks, cars and stations
AX = 6.5                                                                # the tracks' middle
TA, TB = Y0 - 1.0, Y1 + 1.5


def track_z(y):
    za, zb = H(AX, TA) + 0.4, H(AX, TB) + 0.4
    return za + (zb - za) * (y - TA) / (TB - TA)


NT = 30
ramp = []
for i in range(NT + 1):
    y = TA + (TB - TA) * i / NT
    ramp.append((y, track_z(y)))
sec = ramp + [(TB, Q - 1.0), (TA, Q - 1.0)]
add_prism(QUAY, [QUAY.verts.new(P(AX - 2.4, y, z)) for y, z in sec], [QUAY.verts.new(P(AX + 2.4, y, z)) for y, z in sec])
for dx in (-1.1, 1.1):                                                   # the twin tracks
    for r in (-0.55, 0.55):
        for (ya, za), (yb, zb) in zip(ramp, ramp[1:]):
            bar(f'rail{dx}{r}{ya:.1f}', M['vaRail'], P(AX + dx + r, ya, za + 0.12), P(AX + dx + r, yb, zb + 0.12), 0.14 * S)
    for i in range(0, NT, 1):
        y = TA + (TB - TA) * (i + 0.5) / NT
        box(WOOD, AX + dx - 0.8, y - 0.15, AX + dx + 0.8, y + 0.15, track_z(y) - 0.02, track_z(y) + 0.08)
CARS = ((AX - 1.1, TA + (TB - TA) * 0.68, 6), (AX + 1.1, TA + (TB - TA) * 0.22, 0))


def car(name, x, yc, k):
    ln, hh = 4.2, 2.7
    ya, yb = yc - ln / 2, yc + ln / 2
    sec = [(ya, track_z(ya) + 0.2), (yb, track_z(yb) + 0.2), (yb, track_z(yb) + 0.2 + hh), (ya, track_z(ya) + 0.2 + hh)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x - 0.95, y, z)) for y, z in sec], [bm.verts.new(P(x + 0.95, y, z)) for y, z in sec])
    finish(name, bm, WALLS[k], smooth_sides=False)
    roof = [(ya - 0.2, track_z(ya) + 2.95), (yb + 0.2, track_z(yb) + 2.95), (yb + 0.2, track_z(yb) + 3.2), (ya - 0.2, track_z(ya) + 3.2)]
    add_prism(TRIM, [TRIM.verts.new(P(x - 1.1, y, z)) for y, z in roof], [TRIM.verts.new(P(x + 1.1, y, z)) for y, z in roof])
    for j in range(3):
        y = ya + 0.5 + 1.1 * j
        dark(x - 0.96, y + 0.5, track_z(y + 0.5) + 1.3, 0.8, 0.9, (-1, 0))
        dark(x + 0.96, y + 0.5, track_z(y + 0.5) + 1.3, 0.8, 0.9, (1, 0))
    dark(x, ya - 0.01, track_z(ya) + 1.2, 1.0, 1.1, (0, -1))


for k, (x, yc, c) in enumerate(CARS):
    car(f'car{k}', x, yc, c)
box(STATION, AX - 4.0, Y0 - 6.0, AX + 4.0, TA + 0.2, Q - 0.3, Q + 4.6)    # the lower station
prism(ROOFBM[1], [(AX - 4.4, Y0 - 6.4), (AX + 4.4, Y0 - 6.4), (AX + 4.4, TA + 0.6), (AX - 4.4, TA + 0.6)], Q + 4.6, Q + 4.9)
dark(AX, Y0 - 6.02, Q, 2.0, 2.8, (0, -1), 'round')
for dx in (-2.6, 2.6):
    window(AX + dx, Y0 - 6.0, Q + 1.0, 1.1, 1.6)
box(TRIM, AX - 4.1, Y0 - 6.1, AX + 4.1, TA + 0.3, Q + 4.0, Q + 4.6)
ZU = H(AX, TB + 4.0)
box(STATION, AX - 4.0, TB - 0.3, AX + 4.0, TB + 6.0, ZU - 1.0, ZU + 4.6)  # the upper station and its lookout
prism(ROOFBM[1], [(AX - 4.4, TB - 0.6), (AX + 4.4, TB - 0.6), (AX + 4.4, TB + 6.4), (AX - 4.4, TB + 6.4)], ZU + 4.6, ZU + 4.9)
box(TRIM, AX - 4.1, TB - 0.4, AX + 4.1, TB + 6.1, ZU + 4.0, ZU + 4.6)
for dx in (-2.6, 2.6):
    dark(AX - 4.02, TB + 2.8 + dx * 0.6, ZU + 1.0, 1.1, 1.6, (-1, 0))
box(CONC, AX - 9.5, TB - 1.5, AX - 4.0, TB + 4.0, H(AX - 7, TB) - 2.0, ZU + 0.1)
for k in range(8):
    box(RAIL, AX - 9.4 + 0.75 * k, TB - 1.45, AX - 9.3 + 0.75 * k, TB - 1.35, ZU + 0.1, ZU + 1.1)
box(RAIL, AX - 9.5, TB - 1.5, AX - 4.0, TB - 1.3, ZU + 1.05, ZU + 1.2)

# ------------------------------------------------------------------ the stairway beside it
SX = 13.5
n = 0
y = Y0 - 1.0
while y < Y1 + 1.0:
    z = H(SX, y + 0.35)
    box(CONC, SX - 1.1, y, SX + 1.1, y + 0.7, z - 1.2, z + 0.12)
    y += 0.7
for s in (-1, 1):
    pts = []
    for i in range(21):
        yy = Y0 - 1.0 + (Y1 - Y0 + 2.0) * i / 20
        pts.append(P(SX + s * 1.15, yy, H(SX, yy) + 1.0))
    tube(f'handrail{s}', M['vaRail'], pts, 0.06 * S)

# ------------------------------------------------------------------ the houses on the hill
HOUSES = []


def house(x0, x1, y0, y1):
    k = rng.randrange(len(WALLS))
    zf = min(H(x, y0) for x in (x0, x1)) - 0.4
    zb = max(H(x, y1) for x in (x0, x1))
    top = zb + rng.uniform(4.5, 7.5)
    box(WALLBM[k], x0, y0, x1, y1, zf, top)
    rk = rng.randrange(len(ROOFS))
    sec = [(y0 - 0.5, top - 0.2), (y1 + 0.4, top + 1.3), (y1 + 0.4, top + 1.5), (y0 - 0.5, top)]
    add_prism(ROOFBM[rk], [ROOFBM[rk].verts.new(P(x0 - 0.35, y, z)) for y, z in sec], [ROOFBM[rk].verts.new(P(x1 + 0.35, y, z)) for y, z in sec])
    w = x1 - x0
    n = max(1, int(w / 1.9))
    zz = zf + 1.0
    floor = 0
    while zz + 1.6 < top - 0.3:
        for i in range(n):
            xx = x0 + w * (i + 0.5) / n
            if floor == 0 and i == n // 2 and zf > Q - 0.6 and y0 < Y0 + 1.0:
                dark(xx, y0 - 0.02, zf + 0.4, 1.1, 2.2, (0, -1))
            else:
                window(xx, y0, zz, 0.9, 1.4)
        if floor and rng.random() < 0.3:                                 # a balcony
            box(WOOD, x0 + 0.4, y0 - 1.0, x1 - 0.4, y0, zz - 0.35, zz - 0.15)
            box(TRIM, x0 + 0.4, y0 - 1.05, x1 - 0.4, y0 - 0.95, zz - 0.15, zz + 0.7)
        zz += 2.9
        floor += 1
    for i in range(max(1, int((y1 - y0) / 2.4))):                         # windows on the west end
        yy = y0 + 1.2 + 2.4 * i
        dark(x0 - 0.02, yy, H(x0, yy) + 1.2, 0.9, 1.4, (-1, 0))
    HOUSES.append((x0, x1, y0, y1))


ROWS = [-4.0, 1.5, 7.0, 12.5, 18.0, 25.5, 31.5, 37.5]
for yc in ROWS:
    x = -46.0 + rng.uniform(0, 4)
    while x < 46.0:
        w = rng.uniform(4.2, 6.8)
        d = rng.uniform(4.8, 5.8)
        y0, y1 = yc - d / 2 + rng.uniform(-0.6, 0.6), yc + d / 2
        ok = all(rad(xx, yy) < RC - 5.0 for xx in (x, x + w) for yy in (y0, y1))
        ok = ok and not (AX - 3.4 < x + w and x < AX + 3.4) and not (SX - 1.7 < x + w and x < SX + 1.7)
        ok = ok and not (AX - 10.5 < x + w and x < AX + 5.0 and TB - 2.5 < y1 and y0 < TB + 7.0)
        if ok and rng.random() < 0.9:
            house(x, x + w, y0, y1)
        elif rng.random() < 0.7 and rad(x + w / 2, yc) < RC - 4.0 and not (AX - 3.0 < x + w and x < AX + 3.0) and not (SX - 1.5 < x + w and x < SX + 1.5):
            for j in range(3):
                xx, yy = x + rng.uniform(0.5, w - 0.5), yc + rng.uniform(-2.0, 2.0)
                SCRUB.append((P(xx, yy, Hg(xx, yy) + 0.6).to_tuple(), rng.uniform(1.0, 1.6) * S, 0.8))
        x += w + rng.uniform(0.2, 1.4)

# ------------------------------------------------------------------ the lower town: the old commercial buildings, the Turri clock tower
LOW = [(-40.0, -30.0), (-17.5, -9.5), (-9.0, -1.5), (11.5, 21.0), (21.5, 31.0), (31.5, 40.0)]
for k, (x0, x1) in enumerate(LOW):
    y0, y1 = -15.5, -9.0
    if any(rad(x, y) > RC - 5.0 for x in (x0, x1) for y in (y0, y1)):
        continue
    c = (8, 0, 4, 3, 8, 1)[k]
    top = Q + rng.uniform(9.5, 12.5)
    box(WALLBM[c], x0, y0, x1, y1, Q - 0.3, top)
    box(TRIM, x0 - 0.15, y0 - 0.3, x1 + 0.15, y1, top - 0.6, top)
    box(TRIM, x0 - 0.1, y0 - 0.2, x1 + 0.1, y1, Q + 4.0, Q + 4.4)
    prism(ROOFBM[0], [(x0, y0 + 0.3), (x1, y0 + 0.3), (x1, y1), (x0, y1)], top - 0.1, top + 0.4)
    n = max(2, int((x1 - x0) / 2.2))
    for i in range(n):
        xx = x0 + (x1 - x0) * (i + 0.5) / n
        dark(xx, y0 - 0.02, Q, 1.4, 3.0, (0, -1), 'round')
        for zz in (Q + 5.2, Q + 8.0):
            if zz + 1.8 < top - 0.8:
                window(xx, y0, zz, 1.0, 1.8)
TCX, TCY = -23.5, -13.0                                                  # the Turri clock building
box(WALLBM[8], TCX - 5.5, -15.5, TCX + 4.0, -9.0, Q - 0.3, Q + 11.0)
box(TRIM, TCX - 5.65, -15.8, TCX + 4.15, -9.0, Q + 10.4, Q + 11.0)
prism(ROOFBM[0], [(TCX - 5.5, -15.2), (TCX + 4.0, -15.2), (TCX + 4.0, -9.0), (TCX - 5.5, -9.0)], Q + 10.9, Q + 11.4)
for xx in (TCX - 4.0, TCX + 2.5):
    dark(xx, -15.52, Q, 1.4, 3.0, (0, -1), 'round')
    for zz in (Q + 4.8, Q + 7.6):
        window(xx, -15.5, zz, 1.0, 1.8)
box(WALLBM[8], TCX - 2.0, -16.0, TCX + 2.0, -12.0, Q - 0.3, Q + 19.0)    # its tower
for zz in (Q + 4.0, Q + 11.0, Q + 18.5):
    box(TRIM, TCX - 2.15, -16.15, TCX + 2.15, -11.85, zz, zz + 0.5)
dark(TCX, -16.02, Q, 1.8, 3.2, (0, -1), 'round')
window(TCX, -16.0, Q + 6.0, 1.0, 2.6, 'round')
for nrm, (cx, cy) in (((0, -1), (TCX, -16.0)), ((-1, 0), (TCX - 2.0, -14.0))):
    q0 = P(cx, cy, Q + 14.8) - Vector((nrm[0], nrm[1], 0)) * 0.05 * S
    m = Matrix.Translation(q0) @ Matrix.Rotation(math.atan2(nrm[1], nrm[0]), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(f'turriClock{nrm}', M['vaTrim'], 1.45 * S, 0.2 * S, (0, 0, 0), segs=32, matrix=m)
    cylinder(f'turriRim{nrm}', M['vaRail'], 1.65 * S, 0.12 * S, (0, 0, 0), segs=32, matrix=m)
    c = q0 + Vector((nrm[0], nrm[1], 0)) * 0.24 * S
    for a, ln in ((1.4, 1.05), (2.6, 0.75)):
        bar(f'turriHand{nrm}{a}', M['vaRail'], c, c + Vector((-nrm[1] * math.cos(a) * ln * S, nrm[0] * math.cos(a) * ln * S, math.sin(a) * ln * S)), 0.14 * S)
lathe('turriDome', M['vaRail'], [(2.3 * S, 0.0), (2.3 * S, 0.3 * S), (1.9 * S, 1.2 * S), (1.0 * S, 2.2 * S), (0.2 * S, 2.8 * S), (0.1 * S, 4.2 * S), (0.0, 4.3 * S)],
      P(TCX, -14.0, Q + 19.0), segs=8, smooth=False)

# ------------------------------------------------------------------ the street: a trolleybus, palms, people
BY = -17.6
bus = [(-15.0 + 0.3, BY - 1.25), (-5.0, BY - 1.25), (-5.0 + 0.3, BY + 1.25), (-15.0, BY + 1.25)]
box(WALLBM[3], -15.0, BY - 1.25, -5.0, BY + 1.25, Q + 0.6, Q + 3.4)
box(TRIM, -15.05, BY - 1.3, -4.95, BY + 1.3, Q + 2.0, Q + 2.15)
box(TRIM, -15.0, BY - 1.25, -5.0, BY + 1.25, Q + 3.4, Q + 3.6)
for i in range(6):
    dark(-14.2 + 1.6 * i, BY - 1.27, Q + 2.2, 1.2, 0.9, (0, -1))
for xx in (-13.5, -7.0):
    for yy in (BY - 1.0, BY + 1.0):
        cylinder(f'wheel{xx}{yy}', M['vaRail'], 0.5 * S, 0.3 * S, (0, 0, 0), segs=14, matrix=Matrix.Translation(P(xx, yy + (0.15 if yy > BY else -0.45), Q + 0.5)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
for dy in (-0.4, 0.4):
    bar(f'pole{dy}', M['vaRail'], P(-9.0, BY + dy, Q + 3.6), P(-3.0, BY + dy, Q + 6.4), 0.08 * S)
for k, x in enumerate((-32.0, -24.0, 18.0, 27.0)):
    if rad(x, -18.0) > RC - 4.0:
        continue
    q0, q1 = P(x, -18.2, Q), P(x + 0.4, -18.2, Q + 7.5)
    bar(f'palmTrunk{k}', M['trunk'], q0, q1, 0.4 * S)
    for j in range(8):
        a = 2 * math.pi * j / 8
        tip = q1 + Vector((math.cos(a) * 3.0 * S, math.sin(a) * 3.0 * S, -1.2 * S))
        PALMS.append(((q1 + tip) / 2 + Vector((0, 0, 0.4 * S))).to_tuple())
blob_cloud('palmFronds', M['vaPalm'], [(p, 1.1 * S, 0.35) for p in PALMS], subdivisions=2)
for _ in range(120):
    x, y = rng.uniform(-38, 38), rng.uniform(Y0, 42)
    if rad(x, y) > RC - 4.0 or (AX - 3.0 < x < AX + 3.0) or (SX - 1.5 < x < SX + 1.5):
        continue
    if any(a - 0.8 < x < b + 0.8 and c - 1.2 < y < d + 1.2 for a, b, c, d in HOUSES):
        continue
    SCRUB.append((P(x, y, Hg(x, y) + 0.5).to_tuple(), rng.uniform(0.9, 1.5) * S, 0.8))
blob_cloud('scrub', M['vaScrub'], SCRUB, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
for k in range(16):
    x, y = rng.uniform(-30.0, 30.0), rng.uniform(YQ + 0.5, -16.2)
    if rad(x, y) > RC - 5.0 or -15.5 < x < -4.5:
        continue
    q = P(x, y, Q)
    person(f'walker{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)
for k in range(5):
    q = P(AX - 7.5 + 0.9 * k, TB + 1.0, ZU + 0.1)
    person(f'lookout{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow')), scale=SC, z=q.z)

for k, bm in enumerate(WALLBM):
    finish(f'walls{k}', bm, WALLS[k], smooth_sides=False)
for k, bm in enumerate(ROOFBM):
    finish(f'roofs{k}', bm, ROOFS[k], smooth_sides=False)
for bm, name, mat in ((TRIM, 'trim', 'vaTrim'), (CONC, 'concrete', 'vaConcrete'), (RAIL, 'iron', 'vaRail'), (QUAY, 'ramp', 'vaQuay'),
                      (STATION, 'stations', 'vaStation'), (WOOD, 'wood', 'vaWood')):
    finish(name, bm, M[mat], smooth_sides=False)
TRUNK.free()
windows('openings', M['shadow'], DARK, depth=0.25 * S)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('valparaiso')
