# Paphos Archaeological Park in the high-quality look (hq.py, parts.py), laid out in metres: the Roman
# Odeon of Nea Paphos with its twelve restored rows of limestone seats in a half circle, cut by four
# stairways, the walls closing its ends and its back, the paved orchestra and the low walls left of the
# stage building; before it the agora's north colonnade, its marble bases and broken granite shafts, the
# footings of the stoa's back wall; behind it, on the rise the odeon backs on to, the white Paphos
# lighthouse of 1888 with its corbelled gallery, railing and dark glazed lantern, and the keeper's house
# beside it. Dry grass, limestone breaking through on the rise, gravel paths, carob trees, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P paphos.py -- paphos-1024.png 1024 paphos.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1888)
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
OX, OY = 0.0, -4.0                                     # the orchestra's centre
R0, RD, RH, ROWS = 7.5, 0.85, 0.42, 12                 # the first row's radius, a row's depth and rise, the rows
RB = R0 + RD * ROWS                                    # the back of the top row
CY = -17.0                                             # the agora's north colonnade
LX, LY = 6.0, 23.0                                     # the lighthouse

M['paSeat'] = cavity(ashlar('paSeat', '#ddcca8', '#b9a782', '#d4c29c', 1.2, RH, S), 0.03, 0.45)
M['paOld'] = cavity(rubble('paOld', '#cdb790', '#9f8a66', 0.5, 0.3, S, vary='#bea57c'), 0.03, 0.5)
M['paMarble'] = cavity(material('paMarble', '#ece6d8', 0.5, vary='#ddd5c4', vary_scale=18, bump=0.1, bump_scale=120), 0.02, 0.5)
M['paGranite'] = cavity(material('paGranite', '#8f8b86', 0.6, vary='#a39e97', vary_scale=60, bump=0.15, bump_scale=220), 0.02, 0.5)
M['paWhite'] = cavity(material('paWhite', '#f4f1ea', 0.6, vary='#e9e5da', vary_scale=20, bump=0.04, bump_scale=90), 0.02, 0.6)
M['paHouse'] = cavity(ashlar('paHouse', '#e3d6bb', '#c4b597', '#dacba9', 0.9, 0.4, S), 0.02, 0.55)
M['paIron'] = material('paIron', '#2e3236', 0.45, metallic=0.6)
M['paGlass'] = material('paGlass', '#3f5160', 0.08, metallic=0.4, coat=0.6)
M['paShutter'] = material('paShutter', '#5b7686', 0.6)
M['paShade'] = material('paShade', '#3a3129', 0.85)
M['paGrass'] = material('paGrass', '#cdb978', 0.95, vary='#bfa96a', vary_scale=12, bump=0.35, bump_scale=200)
M['paGreen'] = material('paGreen', '#aaa463', 0.95, vary='#9a955a', vary_scale=12, bump=0.35, bump_scale=200)
M['paPave'] = ashlar('paPave', '#dacdb0', '#b8aa8c', '#d1c3a4', 1.1, 0.8, S)
M['paRock'] = material('paRock', '#d8cfb8', 0.9, vary='#c4b99d', vary_scale=25, bump=0.6, bump_scale=90)
M['paPath'] = material('paPath', '#d6c7a3', 0.95, vary='#cab996', vary_scale=60, bump=0.3, bump_scale=300)
M['paCarob'] = material('paCarob', '#4f6a3c', 0.8, vary='#5e7a47', vary_scale=30, bump=0.4, bump_scale=200)


# ------------------------------------------------------------------ the ground: dry grass, the rise behind the odeon, the paving, the paths
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def height_m(X, Y):
    """Flat before the odeon, rising behind it to the low rise the lighthouse stands on."""
    return 5.5 * smooth((Y + 2.0) / 26.0) * smooth((math.hypot(X - OX, Y - OY) - (RB + 0.9)) / 6.0)


def seg_dist(X, Y, a, b):
    (ax, ay), (bx, by) = a, b
    t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay))


PATHS = [((-40.0, -12.0), (30.0, -12.0)), ((-20.0, -12.0), (-20.5, -2.0)), ((-20.5, -2.0), (-12.0, 15.0)), ((-12.0, 15.0), (-5.0, 20.0)),
         ((14.0, -12.0), (21.0, 2.0))]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = math.hypot(X - OX, Y - OY)
    if d < R0 + 0.2 and Y > OY - 0.5 or abs(X) < 14.5 and OY - 7.0 < Y < OY + 0.5:
        return 1
    if any(seg_dist(X, Y, a, b) < 1.0 for a, b in PATHS):
        return 3
    if -21.5 < X < 20.0 and Y < CY + 1.2 and math.sin(X * 0.5) + math.sin(Y * 0.6 + X * 0.2) > -1.3:
        return 1                                                          # the agora's paving, grass breaking through it
    if nz < 0.96:
        return 2
    return 4 if math.sin(X * 0.21) + math.sin(Y * 0.17 + X * 0.07) > 1.2 else 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['paGrass'], M['paPave'], M['paRock'], M['paPath'], M['paGreen']], pick,
                   rings=320, segs=960, side=lambda z, x, y: 3 if pick(z, 1.0, x, y) == 1 else pick(z, 1.0, x, y))   # the paving's edge shows the earth under it
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def arc_wall(role, r0, r1, a0, a1, n, z0, height):
    """A curved wall or a row of seats between radii r0 and r1 round the orchestra's centre, from angle a0
    to a1, z0 up to height(t) (t 0 to 1 along it)."""
    bm, ring = K.bm(role), []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        h = height(i / n)
        c, s_ = math.cos(a), math.sin(a)
        ring.append([bm.verts.new(PL.p(OX + r * c, OY + r * s_, z)) for r, z in ((r0, z0), (r1, z0), (r1, h), (r0, h))])
    for i in range(n):
        for j in range(4):
            bm.faces.new((ring[i][j], ring[i][(j + 1) % 4], ring[i + 1][(j + 1) % 4], ring[i + 1][j]))
    bm.faces.new(ring[0])
    bm.faces.new(ring[-1][::-1])


def ruin(ax, ay, bx, by, thick, low, high, gaps=(), role='old'):
    """A wall standing to a ragged line between low and high, in one piece from a to b; open where a gap
    (from, to metres along it) is."""
    length = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    n = max(2, round(length / 0.7))
    phase = rng.uniform(0.0, 6.0)
    tops = []
    for k in range(n + 1):
        wave = 0.5 + 0.35 * math.sin(phase + k * 0.45) + 0.15 * math.sin(phase * 2.0 + k * 1.3)
        tops.append((length * k / n, low + (high - low) * wave + rng.uniform(-0.15, 0.15)))

    def top_at(u):
        k = min(n - 1, int(u / length * n))
        (u0, h0), (u1, h1) = tops[k], tops[k + 1]
        return h0 + (h1 - h0) * (u - u0) / (u1 - u0)

    cuts = [0.0] + [g for gap in gaps for g in gap] + [length]
    for u0, u1 in zip(cuts[::2], cuts[1::2]):
        top = [(u0, top_at(u0))]
        for u, h in tops:
            if u0 < u < u1:
                top += [(max(u0, u - 0.22), top[-1][1]), (u, h)]
        top.append((u1, top_at(u1)))
        K.relief(role, ax, ay, dy, -dx, -thick / 2, thick / 2, [(u0, -0.3), (u1, -0.3)] + top[::-1])


# ------------------------------------------------------------------ the odeon: the rows of seats, the stairways, the walls at its ends and back
STAIRS = [math.radians(a) for a in (36.0, 72.0, 108.0, 144.0)]
for k in range(ROWS):
    arc_wall('seat', R0 + RD * k, R0 + RD * (k + 1), 0.0, math.pi, 64, -0.3, lambda t, k=k: 0.45 + RH * k)
    for a in STAIRS:                                                      # each row's stairway step, half a row up in the row's back half
        r = R0 + RD * k + RD * 0.75
        K.turned_box('seat', OX + r * math.cos(a), OY + r * math.sin(a), RD * 0.5 + 0.02, 0.95, 0.3 + RH * k, 0.45 + RH * (k + 0.5), a)
arc_wall('seat', RB - 0.02, RB + 0.8, 0.0, math.pi, 64, -0.3, lambda t: 5.55)               # the back wall above the top row
arc_wall('old', RB + 0.8, RB + 1.5, 0.0, math.pi, 64, -0.3, lambda t: 4.6 + 0.5 * math.sin(t * 23.0) * math.sin(t * 7.0))   # its older footing behind
arc_wall('seat', R0 - 0.45, R0, 0.0, math.pi, 64, -0.3, lambda t: 0.1)                     # the kerb round the orchestra
for s in (-1, 1):                                                        # the walls closing its two ends
    u0, u1 = sorted((s * (R0 - 0.5), s * (RB + 1.6)))
    lo, hi = (u0, u1) if s > 0 else (u1, u0)
    K.relief('seat', OX, OY, 0.0, -1.0, -0.03, 0.9, [(lo, -0.3), (hi, -0.3), (hi, 6.0), (lo, 0.85)])
    K.relief('seat', OX, OY, 0.0, -1.0, -0.03, 1.05, [(lo, 0.75), (hi, 5.9), (hi, 6.15), (lo, 1.0)])         # its coping

# ------------------------------------------------------------------ the stage building's walls, left low
ruin(-14.0, OY - 1.0, 14.0, OY - 1.0, 0.9, 0.6, 1.3, gaps=((12.4, 15.6),))           # the stage's front, its middle steps
ruin(-14.0, OY - 6.5, 14.0, OY - 6.5, 1.0, 0.8, 1.8, gaps=((5.0, 6.6), (21.4, 23.0)))
for x in (-14.0, -5.0, 5.0, 14.0):
    ruin(x, OY - 1.0, x, OY - 6.5, 0.8, 0.5, 1.4)
for j in range(3):
    K.box('seat', -1.6, OY - 1.5 + 0.4 * j, 1.6, OY - 1.1 + 0.4 * j, -0.3, 0.75 - 0.25 * j)

# ------------------------------------------------------------------ the agora's north colonnade: bases, broken granite shafts, the stoa's back wall
K.box('marble', -20.5, CY - 1.0, 19.0, CY + 1.0, -0.3, 0.3)              # the stylobate
STUMP = {1: 2.8, 3: 1.4, 4: 3.6, 6: 2.1, 9: 3.2, 10: 1.1, 12: 2.5}
for k in range(13):
    x = -19.2 + 3.1 * k
    K.box('marble', x - 0.55, CY - 0.55, x + 0.55, CY + 0.55, 0.2, 0.7)
    if k in STUMP:
        h = STUMP[k]
        bmesh.ops.create_cone(K.bm('granite'), cap_ends=True, segments=16, radius1=0.33 * S, radius2=0.31 * S, depth=h * S, matrix=Matrix.Translation(PL.p(x, CY, 0.7 + h / 2)))
ruin(-20.5, CY + 3.5, 19.0, CY + 3.5, 0.9, 0.3, 1.0, gaps=((10.0, 12.5), (26.0, 28.0)))
for k, (x, y, a) in enumerate(((-12.0, -21.5, 0.3), (6.0, -23.0, 1.2), (14.0, -20.5, 2.0))):          # shafts lying where they fell
    bmesh.ops.create_cone(K.bm('granite'), cap_ends=True, segments=14, radius1=0.33 * S, radius2=0.3 * S, depth=3.8 * S,
                          matrix=Matrix.Translation(PL.p(x, y, 0.3)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
for x, y, a in ((-3.0, -21.0, 0.6), (-16.0, -22.0, 0.2)):                # capitals in the grass
    K.turned_box('marble', x, y, 0.9, 0.9, 0.0, 0.7, a)
    K.turned_box('marble', x, y, 1.2, 1.2, 0.65, 0.9, a)

# ------------------------------------------------------------------ the lighthouse: the tower, its gallery and railing, the lantern
GZ = height_m(LX, LY)
lathe('lightTower', M['paWhite'], [(2.6 * S, -0.4 * S), (2.6 * S, 0.7 * S), (2.3 * S, 0.9 * S), (1.8 * S, 15.4 * S), (0.0, 15.4 * S)], PL.p(LX, LY, GZ), segs=40)
lathe('lightCorbel', M['paWhite'], [(1.78 * S, 14.6 * S), (2.0 * S, 15.0 * S), (2.35 * S, 15.6 * S), (2.55 * S, 15.75 * S), (2.55 * S, 16.1 * S), (0.0, 16.1 * S)],
      PL.p(LX, LY, GZ), segs=40)
lathe('lightLanternBase', M['paWhite'], [(1.45 * S, 15.9 * S), (1.45 * S, 16.8 * S), (0.0, 16.8 * S)], PL.p(LX, LY, GZ), segs=10)
lathe('lightGlass', M['paGlass'], [(1.32 * S, 16.7 * S), (1.32 * S, 18.7 * S), (0.0, 18.7 * S)], PL.p(LX, LY, GZ), segs=10)
lathe('lightRoof', M['paIron'], [(1.6 * S, 18.6 * S), (1.6 * S, 18.85 * S), (1.2 * S, 19.4 * S), (0.55 * S, 19.85 * S), (0.0, 19.95 * S)], PL.p(LX, LY, GZ), segs=24, smooth=True)
lathe('lightVent', M['paIron'], [(0.0, 19.9 * S), (0.32 * S, 20.05 * S), (0.32 * S, 20.35 * S), (0.0, 20.55 * S)], PL.p(LX, LY, GZ), segs=12, smooth=True)
cylinder('lightRod', M['paIron'], 0.05 * S, 1.2 * S, PL.p(LX, LY, GZ + 20.5), segs=6)
for i in range(10):                                                       # the lantern's mullions
    a = 2 * math.pi * i / 10
    cylinder(f'lightMullion{i}', M['paIron'], 0.07 * S, 2.0 * S, PL.p(LX + 1.34 * math.cos(a), LY + 1.34 * math.sin(a), GZ + 16.7), segs=6)
for i in range(28):                                                       # the gallery's railing
    a = 2 * math.pi * i / 28
    cylinder(f'lightPost{i}', M['paIron'], 0.045 * S, 1.0 * S, PL.p(LX + 2.42 * math.cos(a), LY + 2.42 * math.sin(a), GZ + 16.1), segs=5)
K.band('iron', [(LX + 2.36 * math.cos(2 * math.pi * i / 28), LY + 2.36 * math.sin(2 * math.pi * i / 28)) for i in range(28)], GZ + 17.0, GZ + 17.1, 0.1)
K.band('iron', [(LX + 2.36 * math.cos(2 * math.pi * i / 28), LY + 2.36 * math.sin(2 * math.pi * i / 28)) for i in range(28)], GZ + 16.55, GZ + 16.6, 0.1)
for z, a in ((4.0, 205.0), (8.5, 235.0), (12.5, 205.0), (8.5, 175.0)):   # the stair's little windows up the tower
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    r = 2.3 - 0.5 * z / 15.4
    K.opening('shade', LX + r * c, LY + r * s_, GZ + z, 0.55, 1.0, c, s_, 'round', 0.3)
K.box('house', LX - 1.0, LY - 2.9, LX + 1.0, LY - 2.0, GZ - 0.4, GZ + 3.0)                # the door's porch towards the odeon
K.box('white', LX - 1.15, LY - 3.0, LX + 1.15, LY - 1.9, GZ + 3.0, GZ + 3.3)
K.opening('door', LX, LY - 2.9, GZ, 1.0, 2.3, 0.0, -1.0, 'round', 0.2)

# ------------------------------------------------------------------ the keeper's house beside it
HX0, HX1, HY0, HY1 = -5.5, 3.6, 21.0, 26.0
house = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
HZ = min(height_m(x, y) for x, y in house) - 0.4
HF = max(height_m(x, y) for x, y in house) + 0.3                         # its floor
HH = HF + 4.0
K.box('house', HX0, HY0, HX1, HY1, HZ, HH)
K.band('white', house, HZ, HF, 0.15)                                      # its plinth, its cornice and the parapet round its flat roof
K.band('white', house, HH - 0.4, HH, 0.25)
K.band('white', house, HH, HH + 0.7, -0.3)
for x in (HX0 + 1.5, HX1 - 2.4):
    K.window(x, HY0, HF + 1.0, 1.0, 1.5, 0.0, -1.0, frame='white', glass='glass', sill=True, bars=False)
    for u in (-1.0, 1.0):
        K.box('shutter', x + u * 0.7, HY0 - 0.12, x + u * 1.3, HY0 - 0.03, HF + 0.9, HF + 2.6)
K.window(HX0, HY0 + 2.5, HF + 1.0, 1.0, 1.5, -1.0, 0.0, frame='white', glass='glass', sill=True, bars=False)
K.opening('door', HX0 + 4.1, HY0, HF - 0.3, 1.0, 2.6, 0.0, -1.0, 'rect', 0.25)
K.opening('white', HX0 + 4.1, HY0, HF - 0.45, 1.5, 2.95, 0.0, -1.0, 'rect', 0.18)
cx, cy = HX0 + 1.2, HY1 - 1.0                                              # the chimney, its cap and its flue
K.box('white', cx - 0.4, cy - 0.4, cx + 0.4, cy + 0.4, HH, HH + 1.3)
K.box('white', cx - 0.52, cy - 0.52, cx + 0.52, cy + 0.52, HH + 1.05, HH + 1.35)
K.box('white', cx - 0.12, cy - 0.12, cx + 0.12, cy + 0.12, HH + 1.3, HH + 1.7)

# ------------------------------------------------------------------ carob trees, shrubs; visitors
for k, (x, y) in enumerate(((-23.5, 7.0), (22.5, 6.0), (-15.0, 19.0), (16.0, 17.0))):
    if PL.r(x, y) < PL.reach - 3.5:
        c = PL.p(x, y, height_m(x, y))
        tree(f'carob{k}', c.x, c.y, h=6.5 * S, r=3.4 * S, mat='paCarob', z=c.z)
for k, (x, y) in enumerate(((-24.0, 12.0), (14.0, 12.5), (24.0, -9.0), (-24.0, -6.0), (21.0, -14.0), (-12.0, 23.0))):
    if PL.r(x, y) < PL.reach - 2.0:
        c = PL.p(x, y, height_m(x, y))
        tree(f'shrub{k}', c.x, c.y, h=1.6 * S, r=1.2 * S, mat='paCarob', z=c.z)
spots = []
for k in range(9):                                                        # visitors sitting about the rows
    row, a = rng.randrange(1, ROWS), rng.uniform(0.25, math.pi - 0.25)
    r = R0 + RD * (row + 0.5)
    if min(abs(a - b) for b in STAIRS) > 0.06:
        spots.append((OX + r * math.cos(a), OY + r * math.sin(a), 0.45 + RH * row))
spots += [(rng.uniform(-5.0, 5.0), rng.uniform(OY + 0.5, OY + 6.0)) for _ in range(4)] + [(rng.uniform(-22.0, 18.0), rng.uniform(-12.6, -11.4)) for _ in range(6)]
spots += [(-19.5, 4.0, height_m(-19.5, 4.0)), (-13.0, 14.0, height_m(-13.0, 14.0)), (1.0, LY - 4.0, height_m(1.0, LY - 4.0)), (9.5, LY - 3.0, height_m(9.5, LY - 3.0))]
spots += [(rng.uniform(-18.0, 16.0), rng.uniform(-25.0, -19.5)) for _ in range(5)]
K.people(spots, PL.people_scale(), seed=1889)
K.build({'seat': M['paSeat'], 'old': M['paOld'], 'marble': M['paMarble'], 'granite': M['paGranite'], 'white': M['paWhite'], 'house': M['paHouse'],
         'iron': M['paIron'], 'glass': M['paGlass'], 'shutter': M['paShutter'], 'door': M['paShutter'], 'shade': M['paShade']})

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('paphos')
