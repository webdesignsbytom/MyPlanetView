# The Eremitage in Jægersborg Dyrehave in the high-quality look (hq.py, parts.py), laid out in metres:
# Lauritz de Thurah's Baroque hunting lodge standing alone on the top of its open hill, two storeys of
# cream plaster over a sandstone plinth, rusticated quoins at the corners, a string course and a deep
# cornice; on the front and back the three-bay centre stands forward between giant pilasters under a
# pediment with the gilded crowned monogram, a flight of steps up to the arched door; tall windows with
# little cornices below, plainer ones above; the high hipped roof of green copper with its dormers and four
# white chimneys. Round about the grass of the deer park sloping away, straight gravel rides running out
# from the lodge's gravel apron, red deer grazing and resting on the grass (stags with antlers), oaks kept
# to the far edge behind, a few walkers. The ground is one piece with the base, cut straight at its edge.
# Run: blender -b --factory-startup -P eremitage.py -- eremitage-1024.png 1024 eremitage.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.045, origin=(0.0, -3.0))
S = PL.S
rng = random.Random(1736)

M['erWall'] = material('erWall', '#eee2c4', 0.85, vary='#e6d8b8', vary_scale=25, bump=0.1, bump_scale=300)
M['erTrim'] = material('erTrim', '#f7f3ea', 0.7, vary='#efe9dc', vary_scale=30, bump=0.08, bump_scale=300)
M['erStone'] = material('erStone', '#d6c39b', 0.85, vary='#cbb68c', vary_scale=20, bump=0.25, bump_scale=200)
M['erRoof'] = material('erRoof', '#6da690', 0.5, vary='#7db59f', vary_scale=12, bump=0.12, bump_scale=160, metallic=0.2)
M['erGlass'] = material('erGlass', '#36434c', 0.1, vary='#43525c', vary_scale=4, coat=0.5)
M['erDoor'] = material('erDoor', '#4a5a4e', 0.6)
M['erGold'] = material('erGold', '#d9a93a', 0.3, metallic=0.7)
M['erGrass'] = material('erGrass', '#76a24a', 0.95, vary='#87af55', vary_scale=9, bump=0.35, bump_scale=220)
M['erGravel'] = material('erGravel', '#d7c9aa', 0.9, vary='#cbbb98', vary_scale=200, bump=0.35, bump_scale=600)
M['erOak'] = material('erOak', '#46752f', 0.85, vary='#548439', vary_scale=12, bump=0.5, bump_scale=120)
M['erDeer'] = material('erDeer', '#8e5733', 0.8, vary='#9b6440', vary_scale=40)
M['erRump'] = material('erRump', '#eadcc2', 0.8)
M['erAntler'] = material('erAntler', '#d8c6a2', 0.7)

HT = 2.4                                                   # the hilltop the lodge stands on
RIDES = [math.radians(a) for a in (-90.0, -30.0, 30.0, 90.0, 150.0, 210.0)]


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def from_lodge(X, Y):
    return math.hypot(max(abs(X) - 14.0, 0.0), max(abs(Y) - 12.0, 0.0))


def hill(X, Y):
    return HT - (HT - 0.6) * sst(3.0, 17.0, from_lodge(X, Y))


def on_ride(X, Y):
    for a in RIDES:
        c, s_ = math.cos(a), math.sin(a)
        if X * c + Y * s_ > 0.0 and abs(Y * c - X * s_) < 2.0:
            return True
    return False


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if from_lodge(X, Y) < 2.8 or on_ride(X, Y):
        return 1
    return 0


land = ground_tile(lambda x, y: hill(*plan_of(x, y)) * S, [M['erGrass'], M['erGravel']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the lodge, built on its floor (lifted onto the hill below)
X0, Y0, X1, Y1 = -14.0, -12.0, 14.0, 12.0
BODY = ring(X0, Y0, X1, Y1)
K.box('wall', X0, Y0, X1, Y1, -1.0, 12.2)
K.band('stone', BODY, -1.0, 1.15, 0.3)
K.band('stone', BODY, 1.1, 1.35, 0.42)
K.band('trim', BODY, 6.3, 6.6, 0.18)
K.cornice('trim', BODY, 11.2, out=0.7, h=1.0)
for sy in (-1.0, 1.0):                                                                     # the centre bays standing forward, front and back
    ya, yb = sy * 12.8, sy * 11.9
    RIS = ring(-5.4, min(ya, yb), 5.4, max(ya, yb))
    K.box('wall', -5.4, min(ya, yb), 5.4, max(ya, yb), -1.0, 12.2)
    K.band('stone', RIS, -1.0, 1.18, 0.3)
    K.band('stone', RIS, 1.12, 1.38, 0.42)
    K.band('trim', RIS, 6.32, 6.63, 0.18)
    K.cornice('trim', RIS, 11.23, out=0.7, h=1.0)
    xa, xb = 5.0 * sy, -5.0 * sy                                                          # drawn so the wall's normal points out
    K.pilasters(xa, ya, xb, ya, 3, 1.38, 11.2, w=0.8, out=0.25, role='trim')
    K.pediment(5.6 * sy, ya, -5.6 * sy, ya, 12.25, 3.2, out=0.6, role='trim', fill='wall')
    K.prism_y('roof', min(ya, 0.0), max(ya, 0.0), [(-5.9, 12.2), (5.9, 12.2), (0.0, 15.9)])
    K.relief('wall', 0.0, ya, 0.0, sy, -0.3, 0.64, [(-4.9, 12.8), (4.9, 12.8), (0.0, 15.3)])                          # the tympanum
    K.relief('gold', 0.0, ya, 0.0, sy, -0.3, 0.7, [(0.75 * math.sin(2 * math.pi * k / 24), 13.55 + 0.75 * math.cos(2 * math.pi * k / 24)) for k in range(24)])
    K.relief('trim', 0.0, ya, 0.0, sy, -0.3, 0.76, [(0.5 * math.sin(2 * math.pi * k / 24), 13.55 + 0.55 * math.cos(2 * math.pi * k / 24)) for k in range(24)])
    K.relief('gold', 0.0, ya, 0.0, sy, -0.3, 0.82, [(-0.26, 13.25), (0.26, 13.25), (0.1, 13.85), (-0.1, 13.85)])          # the monogram's stroke
    K.relief('gold', 0.0, ya, 0.0, sy, -0.3, 0.74, [(-0.5, 14.38), (0.5, 14.38), (0.55, 14.75), (0.28, 14.6), (0.0, 14.9), (-0.28, 14.6), (-0.55, 14.75)])

# the rusticated quoins: an L of stone at each corner, long and short in turn
for cx, sx in ((X0, -1.0), (X1, 1.0)):
    for cy, sy in ((Y0, -1.0), (Y1, 1.0)):
        for k in range(13):
            z = 1.4 + 0.75 * k
            la, lb = (1.4, 0.9), (0.9, 1.4)
            ax, ay = la[k % 2], lb[k % 2]
            K.solid('stone', [(cx + sx * 0.12, cy + sy * 0.12), (cx - sx * ax, cy + sy * 0.12), (cx - sx * ax, cy), (cx, cy), (cx, cy - sy * ay),
                              (cx + sx * 0.12, cy - sy * ay)], z, z + 0.69)

# the windows and doors on every side; (point on the wall, its normal, positions along it)
SIDES = (((0.0, Y0), (0.0, -1.0), (-10.6, -7.6, 7.6, 10.6)), ((0.0, -12.8), (0.0, -1.0), (-3.35, 0.0, 3.35)),
         ((0.0, Y1), (0.0, 1.0), (-10.6, -7.6, 7.6, 10.6)), ((0.0, 12.8), (0.0, 1.0), (-3.35, 0.0, 3.35)),
         ((X0, 0.0), (-1.0, 0.0), (-8.0, -4.0, 0.0, 4.0, 8.0)), ((X1, 0.0), (1.0, 0.0), (-8.0, -4.0, 0.0, 4.0, 8.0)))
for (px, py), (nx, ny), spots in SIDES:
    for u in spots:
        x, y = px - ny * u, py + nx * u
        centre_door = abs(u) < 0.1 and abs(px) < 0.1
        if centre_door:
            K.window(x, y, 1.38, 2.0, 3.7, nx, ny, shape='round', frame='trim', glass='door', sill=False, bars=False)
            K.window(x, y, 7.3, 1.4, 2.9, nx, ny, frame='trim', hood='pediment')
        else:
            K.window(x, y, 2.1, 1.5, 3.3, nx, ny, frame='trim', hood='cornice')
            K.window(x, y, 7.3, 1.4, 2.9, nx, ny, frame='trim')

# the front steps to the door
STEPS = [(-12.8, -1.0), (-12.8, 1.25), (-13.7, 1.25)]
for k in range(5):
    y = -13.7 - 0.45 * k
    STEPS += [(y, 1.05 - 0.2 * k), (y - 0.45, 1.05 - 0.2 * k)]
STEPS.append((-15.95, -1.0))
K.prism_x('stone', -2.6, 2.6, STEPS)
for x in (-3.1, 2.6):
    K.relief('stone', x, -12.8, -1.0, 0.0, -0.5, 0.0, [(0.0, -1.0), (3.6, -1.0), (3.6, 0.3), (0.9, 1.6), (0.0, 1.6)])

# the roof: a high hip of copper, its dormers and chimneys
K.hip('roof', X0, Y0, X1, Y1, 12.18, 7.5, over=0.45)
for x, y, nx, ny in ((-8.6, -9.4, 0.0, -1.0), (8.6, -9.4, 0.0, -1.0), (-8.6, 9.4, 0.0, 1.0), (8.6, 9.4, 0.0, 1.0),
                     (-11.4, 0.0, -1.0, 0.0), (11.4, 0.0, 1.0, 0.0)):
    K.dormer(x, y, 13.6, 1.3, 1.6, nx, ny, wall='trim', roof='roof', glass='glass', out=1.2)
for x in (-5.5, 5.5):
    for y in (-2.5, 2.5):
        K.chimney(x, y, 16.8, 4.5, w=1.0, role='wall', cap='trim')
K.build({'wall': M['erWall'], 'trim': M['erTrim'], 'stone': M['erStone'], 'roof': M['erRoof'], 'glass': M['erGlass'], 'door': M['erDoor'],
         'gold': M['erGold']}, name='lodge')
LIFT = Matrix.Translation((0.0, 0.0, HT * S))
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = LIFT @ ob.matrix_world

# ------------------------------------------------------------------ the deer park: oaks at the far edge, deer, walkers
K2 = Kit(PL)


def oak(j, x, y, h):
    z = hill(x, y)
    bar(f'oakTrunk{j}', M['trunk'], PL.p(x, y, z - 0.3), PL.p(x, y, z + h - 4.0), 0.55 * S)
    K2.blob('oak', x, y, z + h - 2.6, 3.6, 0.75)
    for a in range(7):
        ang = 2 * math.pi * a / 7 + j
        K2.blob('oak', x + 3.0 * math.cos(ang), y + 3.0 * math.sin(ang), z + h - 3.6 + 0.5 * (a % 2), 2.5, 0.7)


for j, a in enumerate((10.0, 50.0, 70.0, 110.0, 130.0, 160.0)):
    oak(j, 26.8 * math.cos(math.radians(a)), -3.0 + 26.8 * math.sin(math.radians(a)), 13.0)


def deer(name, x, y, rot, stag, lying):
    """A red deer, drawn a little larger so it reads: grazing on its legs, or lying with its head up."""
    z = hill(x, y)
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((1.4 * S, 1.4 * S, 1.4 * S, 1))
    lift = 0.55
    if lying:
        lift = 0.0
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1.0, matrix=m @ Matrix.Translation((0, 0, 0.5 + lift)) @ Matrix.Diagonal((0.95, 0.36, 0.42, 1)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.17, radius2=0.12, depth=0.8,
                          matrix=m @ Matrix.Translation((0.78, 0, 0.92 + lift)) @ Matrix.Rotation(0.55, 4, 'Y'))
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0, matrix=m @ Matrix.Translation((1.05, 0, 1.3 + lift)) @ Matrix.Diagonal((0.32, 0.15, 0.16, 1)))
    for ey in (-0.1, 0.1):
        bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=1.0, matrix=m @ Matrix.Translation((0.95, ey * 1.6, 1.46 + lift)) @ Matrix.Diagonal((0.05, 0.12, 0.06, 1)))
    if not lying:
        for lx in (-0.62, 0.62):
            for ly in (-0.17, 0.17):
                bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.08, radius2=0.06, depth=1.0, matrix=m @ Matrix.Translation((lx, ly, 0.5)))
    finish(name, bm, M['erDeer'], smooth_all=True)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1.0, matrix=m @ Matrix.Translation((-0.92, 0, 0.58 + lift)) @ Matrix.Diagonal((0.1, 0.22, 0.22, 1)))
    finish(name + 'Rump', bm, M['erRump'], smooth_all=True)
    if stag:
        for side in (-1.0, 1.0):
            beam = [m @ Vector(p) for p in ((1.0, side * 0.08, 1.42 + lift), (0.92, side * 0.3, 1.9 + lift), (0.78, side * 0.42, 2.35 + lift), (0.62, side * 0.36, 2.7 + lift))]
            tube(f'{name}Antler{side}', M['erAntler'], beam, 0.035 * 1.4 * S)
            for t0, t1 in (((0.92, side * 0.3, 1.9 + lift), (1.18, side * 0.4, 2.12 + lift)), ((0.78, side * 0.42, 2.35 + lift), (0.98, side * 0.56, 2.6 + lift))):
                tube(f'{name}Tine{side}{t0[2]}', M['erAntler'], [m @ Vector(t0), m @ Vector(t1)], 0.028 * 1.4 * S)


HERD = ((-9.0, -22.0, 0.4, True, False), (-13.0, -18.5, 2.2, False, False), (-6.0, -27.0, 1.2, False, True), (10.0, -21.0, 2.8, True, False),
        (14.0, -24.5, 0.9, False, False), (7.0, -28.0, 3.6, False, True), (-24.0, -4.0, 5.2, False, False), (-22.5, -0.5, 4.6, True, True),
        (24.0, -6.0, 4.0, False, False))
for k, (x, y, rot, stag, lying) in enumerate(HERD):
    deer(f'deer{k}', x, y, rot, stag, lying)
SPOTS = [(x, y, hill(x, y)) for x, y in ((0.8, -18.0), (-0.8, -24.0), (16.0, -10.5), (-17.0, -9.0), (-4.5, -14.0), (4.5, -14.4))]
K2.people(SPOTS, PL.people_scale(), seed=1734)
K2.build({'oak': M['erOak']}, name='park')

render('eremitage')
