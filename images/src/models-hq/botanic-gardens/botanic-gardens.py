# Singapore Botanic Gardens in the high-quality look (hq.py, parts.py), laid out in metres: the Bandstand
# of 1930 standing for the gardens. The white octagonal gazebo on its knoll, its raised floor and steps,
# eight slender columns and their arches under a cornice, the octagonal roof and its little lantern; the
# ring of Yellow Rain Trees round the hill with their wide umbrella crowns, the lawns and the paths, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P botanic-gardens.py -- botanic-gardens-1024.png 1024 botanic-gardens.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5507)
PL = Plan(0.098, origin=(0.0, 1.0))
S = PL.S
M['sbWhite'] = material('sbWhite', '#f3f1ec', 0.6, vary='#ebe8e2', vary_scale=9, bump=0.1, bump_scale=160)
M['sbRoof'] = banded(material('sbRoof', '#b8bcbf', 0.6, vary='#aeb2b5', vary_scale=10, bump=0.2, bump_scale=120), 'Z', 1.0 / (0.3 * S), strength=0.25)
M['sbFloor'] = material('sbFloor', '#c9c3b8', 0.7, vary='#bfb9ae', vary_scale=14)
M['sbLawn'] = material('sbLawn', '#6fa543', 0.9, vary='#64983d', vary_scale=8, bump=0.3, bump_scale=240)
M['sbPath'] = material('sbPath', '#c7b79a', 0.93, vary='#bbab8e', vary_scale=24, bump=0.45, bump_scale=380)
M['sbYellow'] = material('sbYellow', '#b9c94a', 0.85, vary='#a6bb3f', vary_scale=10, bump=0.3, bump_scale=90)
M['sbBark'] = material('sbBark', '#6a5a4a', 0.9, vary='#5e4f41', vary_scale=12, bump=0.4, bump_scale=140)
Z0 = 0.05


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def gh(mx, my):
    """The ground (m): the lawn, the knoll the Bandstand stands on."""
    return Z0 + 1.4 * smooth((9.5 - math.hypot(mx, my)) / 5.0)


def on_path(mx, my):
    r = math.hypot(mx, my)
    a = math.degrees(math.atan2(my, mx)) % 360.0
    if 4.6 < r < 6.6:
        return True
    return r > 6.0 and min(abs(a - 270.0), abs(a - 30.0), abs(a - 150.0)) * math.pi / 180.0 * r < 1.2


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['sbLawn'], M['sbPath']],
                   lambda z, nz, x, y: 1 if on_path(x / S + PL.ox, y / S + PL.oy) else 0, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the Bandstand: the octagonal floor and steps, columns and arches, the roof
ZF = gh(0.0, 0.0)
R8 = 4.2


def octagon(r, rot=math.pi / 8):
    return [(r * math.cos(rot + math.pi / 4 * k), r * math.sin(rot + math.pi / 4 * k)) for k in range(8)]


K.solid('floor', octagon(R8 + 0.3), ZF - 0.6, ZF + 0.9)
K.solid('white', octagon(R8 + 0.45), ZF + 0.75, ZF + 0.95)
for k in range(3):
    K.solid('floor', octagon(R8 + 1.3 - 0.3 * k), ZF - 0.6, ZF + 0.3 * (k + 1) - 0.3)
ZC = ZF + 0.95 + 3.6                                      # the columns' tops
cols = octagon(R8)
for k, (x, y) in enumerate(cols):
    cylinder(f'column{k}', M['sbWhite'], 0.17 * S, 3.6 * S, PL.p(x, y, ZF + 0.95), segs=12)
    lathe(f'columnBase{k}', M['sbWhite'], [(0.3 * S, 0.0), (0.3 * S, 0.25 * S), (0.18 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(x, y, ZF + 0.95), segs=12)
    lathe(f'columnCap{k}', M['sbWhite'], [(0.18 * S, 0.0), (0.32 * S, 0.25 * S), (0.32 * S, 0.38 * S), (0.0, 0.38 * S)], PL.p(x, y, ZC - 0.38), segs=12)
for k in range(8):                                        # the arched brackets between the columns, and the railing
    (x0, y0), (x1, y1) = cols[k], cols[(k + 1) % 8]
    pts = []
    for j in range(9):
        t = j / 8
        pts.append(PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, ZC - 0.9 + 0.75 * math.sin(math.pi * t) ** 0.5))
    for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
        bar(f'arch{k}_{j}', M['sbWhite'], p0, p1, 0.12 * S)
    if k != 5:                                            # open on the side to the camera
        bar(f'rail{k}', M['sbWhite'], PL.p(x0, y0, ZF + 1.85), PL.p(x1, y1, ZF + 1.85), 0.1 * S)
        for j in range(1, 8):
            t = j / 8
            bar(f'baluster{k}_{j}', M['sbWhite'], PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, ZF + 0.95), PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, ZF + 1.85), 0.07 * S)
K.solid('white', octagon(R8 + 0.35), ZC, ZC + 0.6)
K.solid('white', octagon(R8 + 0.6), ZC + 0.6, ZC + 0.8)
lathe('roof', M['sbRoof'], [((R8 + 0.75) * 1.08 * S, 0.0), ((R8 * 0.55) * 1.08 * S, 1.8 * S), (1.2 * S, 2.6 * S), (0.0, 2.7 * S)], PL.p(0.0, 0.0, ZC + 0.8), segs=8)
bpy.data.objects['roof'].data.transform(Matrix.Translation(PL.p(0.0, 0.0, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(0.0, 0.0, 0.0)))
ZL = ZC + 0.8 + 2.4
K.solid('white', octagon(1.0), ZL, ZL + 1.0)
lathe('lanternRoof', M['sbRoof'], [(1.35 * 1.08 * S, 0.0), (0.0, 1.0 * S)], PL.p(0.0, 0.0, ZL + 1.0), segs=8)
bpy.data.objects['lanternRoof'].data.transform(Matrix.Translation(PL.p(0.0, 0.0, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(0.0, 0.0, 0.0)))
cylinder('finial', M['sbWhite'], 0.08 * S, 1.0 * S, PL.p(0.0, 0.0, ZL + 1.9), segs=8)

# ------------------------------------------------------------------ the ring of Yellow Rain Trees round the knoll, behind and to the sides
for k, a in enumerate((20, 55, 90, 125, 160, 200, 340)):
    tx, ty = 10.2 * math.cos(math.radians(a)), 10.2 * math.sin(math.radians(a)) + 0.5
    z = gh(tx, ty)
    p0 = PL.p(tx, ty, z - 0.2)
    p1 = PL.p(tx, ty, z + 3.4)
    bar(f'rainTrunk{k}', M['sbBark'], p0, p1, 0.6 * S)
    crown = []
    for j in range(5):
        b = 2 * math.pi * j / 5 + k
        q = PL.p(tx + 2.2 * math.cos(b), ty + 2.2 * math.sin(b), z + 5.6)
        bar(f'rainBough{k}_{j}', M['sbBark'], p1, q, 0.3 * S)
        crown.append((q + Vector((0, 0, 0.5 * S)), 2.1 * S, 0.42))
    crown.append((PL.p(tx, ty, z + 6.4), 2.4 * S, 0.42))
    blob_cloud(f'rainCrown{k}', M['sbYellow'], crown, subdivisions=2)
K.people([(1.5, -6.0, gh(1.5, -6.0)), (-2.0, -7.5, gh(-2.0, -7.5)), (3.5, -9.5, gh(3.5, -9.5)), (-1.0, 1.0, ZF + 0.95), (1.2, -0.5, ZF + 0.95)], PL.people_scale() * 0.8, seed=5507)
K.build({'white': M['sbWhite'], 'floor': M['sbFloor'], 'shade': M['shadow'], 'glass': M['shadow'], 'trim': M['sbWhite']})

# turned so the open side and its steps face the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('botanic-gardens')
