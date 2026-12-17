# Zollverein's Shaft XII in the high-quality look (hq.py, parts.py), laid out in metres: Schupp and
# Kremmer's colliery of 1932 in Essen; the double-trestle headframe of red-painted box girders, its
# four legs leaning in to the top with girders tying them round at each level, the guide frame over
# the shaft inside them, the deck with its railings, the two winding wheels side by side with their
# spokes, hubs and bearings, and the ropes down to the engine houses and into the shaft; the shaft
# hall under it and an engine house either side, each a steel frame with brick between and steel
# windows in every bay, a steel edge round the roof, and the openings the ropes run in by; the
# cobbled forecourt with the railway across it and a coal wagon on it, lamps, birches and people.
# Run: blender -b --factory-startup -P zollverein.py -- zollverein-1024.png 1024 zollverein.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1932)
PL = Plan(0.037, origin=(0.0, -6.0))
S = PL.S
M['zvCobble'] = masonry('zvCobble', '#a8a198', '#8a8379', scale=230.0, vary='#9d968c')
bpy.data.objects['turf'].data.materials[0] = M['zvCobble']
M['zvSteel'] = material('zvSteel', '#8a3224', 0.45, vary='#7a2b1f', vary_scale=20, metallic=0.3, bump=0.03)
M['zvBrick'] = cavity(ashlar('zvBrick', '#b8623f', '#8d4a31', '#a9583a', 0.6, 0.22, S), 0.02, 0.45)
M['zvGlass'] = material('zvGlass', '#3e4c58', 0.2, vary='#4b5b68', vary_scale=6, coat=0.4)
M['zvBallast'] = material('zvBallast', '#8d877e', 0.9, vary='#7b766e', vary_scale=60, bump=0.3, bump_scale=600)
M['zvRoof'] = material('zvRoof', '#62605b', 0.85, vary='#575550', vary_scale=30, bump=0.1, bump_scale=300)
M['zvWagon'] = material('zvWagon', '#3b3a38', 0.6, vary='#454340', vary_scale=20, metallic=0.4)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def framed(x0, y0, x1, y1, h, floors, bay=4.5):
    """A steel-framed building with brick between: its frame's posts and rails on every face, a steel
    window in each panel, a steel edge round its roof and its foot."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('brick', x0, y0, x1, y1, -0.2, h)
    K.box('roof', x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, h - 0.3, h + 0.1)                  # the flat roof inside its steel edge
    K.band('steel', out, h - 0.8, h + 0.35, 0.28)
    K.band('steel', out, -0.2, 0.7, 0.18)
    levels = list(floors) + [h - 0.8]
    for (ax, ay), (bx, by) in zip(out, out[1:] + out[:1]):
        length = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / length, -(bx - ax) / length
        n = max(1, round(length / bay))
        for k in range(n + 1):
            t = k / n
            K.relief('steel', ax + (bx - ax) * t, ay + (by - ay) * t, nx, ny, -0.1, 0.32, [(-0.32, -0.2), (0.32, -0.2), (0.32, h - 0.8), (-0.32, h - 0.8)])
        mx, my = (ax + bx) / 2, (ay + by) / 2
        for z in floors[1:]:
            K.relief('steel', mx, my, nx, ny, -0.1, 0.3, [(-length / 2, z - 0.28), (length / 2, z - 0.28), (length / 2, z + 0.28), (-length / 2, z + 0.28)])
        for f in range(len(levels) - 1):
            za, zb = levels[f], levels[f + 1]
            for k in range(n):
                t = (k + 0.5) / n
                K.window(ax + (bx - ax) * t, ay + (by - ay) * t, za + 1.1, length / n - 1.8, zb - za - 2.0, nx, ny, frame='steel', glass='glass',
                         sill=False, depth=0.28)
    return out


# ------------------------------------------------------------------ the shaft hall and the two engine houses
framed(-9.0, -7.0, 9.0, 7.0, 15.0, (0.0, 7.5))
for sx in (-1, 1):
    xa, xb = sorted((sx * 16.0, sx * 34.0))
    framed(xa, -9.0, xb, 9.0, 18.0, (0.0, 5.0))
    xf = sx * 16.0
    K.opening('dark', xf, 0.0, 13.0, 2.4, 2.4, -float(sx), 0.0, 'rect', 0.5)                 # where the rope runs in
K.opening('door', 0.0, -7.0, 0.0, 4.0, 4.4, 0.0, -1.0, 'rect', 0.45)

# ------------------------------------------------------------------ the headframe: legs, girders, guide frame, deck
LEGS = {(sx, sy): ((sx * 13.0, sy * 9.0), (sx * 5.0, sy * 3.5)) for sx in (-1, 1) for sy in (-1, 1)}
TOP = 50.0


def leg_at(key, z):
    (bx, by), (tx, ty) = LEGS[key]
    t = z / TOP
    return bx + (tx - bx) * t, by + (ty - by) * t


for key, ((bx, by), (tx, ty)) in LEGS.items():
    bar(f'leg{key[0]}{key[1]}', M['zvSteel'], PL.p(bx, by, -0.2), PL.p(tx, ty, TOP + 0.4), 1.5 * S)
    K.box('steel', bx - 1.3, by - 1.3, bx + 1.3, by + 1.3, -0.2, 0.9)                         # its foot
for z in (15.5, 28.0, 39.5):
    for a, b in (((-1, -1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))):
        bar(f'girder{a}{b}{z:.0f}', M['zvSteel'], PL.p(*leg_at(a, z), z), PL.p(*leg_at(b, z), z), 1.0 * S)
for x in (-2.4, 2.4):                                                                          # the guide frame over the shaft
    for y in (-2.2, 2.2):
        K.box('steel', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 14.8, TOP)
for z in range(20, 50, 5):
    for x0, y0, x1, y1 in ((-2.7, -2.5, 2.7, -1.9), (-2.7, 1.9, 2.7, 2.5), (-2.7, -2.5, -2.1, 2.5), (2.1, -2.5, 2.7, 2.5)):
        K.box('steel', x0, y0, x1, y1, z - 0.25, z + 0.25)
K.box('steel', -9.5, -4.2, 9.5, 4.2, TOP - 0.6, TOP + 0.4)
K.parapet([(-9.3, -4.0), (9.3, -4.0), (9.3, 4.0), (-9.3, 4.0)], TOP + 0.4, closed=True, h=1.1, spacing=1.2, role='steel')
K.box('steel', -9.6, -0.3, 9.6, 0.3, TOP + 9.4, TOP + 10.0)                                     # the crane beam over the wheels
for x in (-9.0, 9.0):
    K.box('steel', x - 0.3, -0.3, x + 0.3, 0.3, TOP + 0.4, TOP + 9.4)

# the two winding wheels, their bearings and the ropes
WR, WZ = 3.7, TOP + 4.6
for sx in (-1, 1):
    wx = sx * 4.4
    rot = Matrix.Translation(PL.p(wx, 0.0, WZ)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    annulus(f'wheelRim{sx}', M['zvSteel'], WR * S, (WR - 0.45) * S, -0.22 * S, 0.22 * S, segs=48, matrix=rot)
    annulus(f'wheelGroove{sx}', M['zvWagon'], (WR + 0.08) * S, (WR - 0.08) * S, -0.08 * S, 0.08 * S, segs=48, matrix=rot)
    cylinder(f'wheelHub{sx}', M['zvSteel'], 0.55 * S, 1.6 * S, (0, 0, -0.8 * S), segs=16, matrix=rot)
    for k in range(10):
        a = 2 * math.pi * k / 10
        bar(f'spoke{sx}{k}', M['zvSteel'], PL.p(wx + 0.5 * math.cos(a), 0.0, WZ + 0.5 * math.sin(a)), PL.p(wx + (WR - 0.4) * math.cos(a), 0.0, WZ + (WR - 0.4) * math.sin(a)), 0.18 * S)
    for y in (-1.0, 1.0):
        K.box('steel', wx - 0.6, y - 0.35, wx + 0.6, y + 0.35, TOP + 0.4, WZ + 0.3)
    tube(f'ropeOut{sx}', M['zvWagon'], [PL.p(wx + sx * WR, 0.0, WZ), PL.p(sx * 15.8, 0.0, 14.2)], 0.09 * S)
    tube(f'ropeIn{sx}', M['zvWagon'], [PL.p(wx - sx * WR, 0.0, WZ), PL.p(wx - sx * WR, 0.0, 15.2)], 0.09 * S)

# ------------------------------------------------------------------ the forecourt: railway, a coal wagon, lamps, birches, people
K.railway(-80.0, -22.0, 80.0, -22.0, M['zvBallast'], sleeper='wood', rail='rail')
K.box('wagon', -17.0, -23.6, -8.0, -20.4, 1.1, 3.9)
for x in (-16.0, -9.0):
    K.box('iron', x - 0.9, -23.2, x + 0.9, -20.8, 0.5, 1.1)
for x in range(-16, -8, 2):
    K.relief('wagon', x + 0.5, -23.6, 0.0, -1.0, -0.1, 0.18, [(-0.12, 1.1), (0.12, 1.1), (0.12, 3.9), (-0.12, 3.9)])
for x, y in ((-24.0, -13.0), (-8.0, -13.0), (8.0, -13.0), (24.0, -13.0)):
    K.lamp(x, y, 4.5)
for x, y in ((-30.0, 13.0), (-22.0, 16.0), (26.0, 14.0), (-34.0, -15.0), (32.0, -15.0)):
    if PL.r(x, y) < PL.reach - 3.5:
        tree(f'birch{x:.0f}{y:.0f}', *PL.xy(x, y), h=10.0 * S, r=2.8 * S, mat='leaf')
K.people([(rng.uniform(-28.0, 28.0), rng.uniform(-19.0, -10.0)) for _ in range(12)] + [(rng.uniform(-26.0, 26.0), rng.uniform(-32.0, -27.0)) for _ in range(6)],
         PL.people_scale(), seed=1932)

K.build({'roof': M['zvRoof'], 'brick': M['zvBrick'], 'steel': M['zvSteel'], 'glass': M['zvGlass'], 'dark': M['shadow'], 'door': M['door'], 'wagon': M['zvWagon'],
         'iron': M['iron'], 'wood': M['wood'], 'rail': M['steel'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('zollverein')
