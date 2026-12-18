# Byblos Castle in the high-quality look (hq.py, parts.py), laid out in metres: the Crusaders' castle of the
# 1100s at Jbeil, built of honey-coloured limestone in great blocks, Roman column drums laid through its walls
# as headers, their round ends showing in rows. The square keep in the middle, battered at its foot, flat
# buttresses at its angles, arrow slits and a few arched windows, its door up a stair and merlons round its
# top; round it the curtain wall with square towers at the corners and the gate's tower, the court inside.
# Outside, the ancient city's remains: a row of six Roman columns on their stylobate, the Obelisk Temple's
# little obelisks on its platform, low walls of older houses; dry grass, two trees and visitors.
# Run: blender -b --factory-startup -P byblos.py -- byblos-1024.png 1024 byblos.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline, wood_material

setup(top='grass')
rng = random.Random(1103)
PL = Plan(0.041, origin=(1.0, 0.5))
S = PL.S
M['byStone'] = cavity(ashlar('byStone', '#d0b17e', '#dcc398', '#c09f6c', 1.7, 0.72, S, rough=0.88), 0.03, 0.45)
M['byStone2'] = cavity(ashlar('byStone2', '#c6a674', '#d3b88c', '#b59462', 1.5, 0.65, S, rough=0.88), 0.03, 0.45)
M['byTrim'] = cavity(material('byTrim', '#dcc49a', 0.85, vary='#cfb68b', vary_scale=18, bump=0.25, bump_scale=200), 0.03, 0.45)
M['byDrum'] = material('byDrum', '#a9a39c', 0.7, vary='#99938c', vary_scale=14, bump=0.1, bump_scale=200)
M['byGranite'] = material('byGranite', '#b4aca4', 0.6, vary='#a39b92', vary_scale=40, bump=0.08, bump_scale=300)
M['byRuin'] = cavity(material('byRuin', '#c4ad86', 0.92, vary='#b39b74', vary_scale=30, bump=0.6, bump_scale=140), 0.03, 0.45)
M['byCourt'] = material('byCourt', '#cbb791', 0.92, vary='#bea983', vary_scale=20, bump=0.25, bump_scale=300)
M['byPath'] = material('byPath', '#d8c7a2', 0.95, vary='#cbb995', vary_scale=40, bump=0.2, bump_scale=400)
M['byGrass'] = material('byGrass', '#a7aa66', 0.9, vary='#979c5b', vary_scale=6, bump=0.2, bump_scale=420)
M['byWood'] = wood_material('byWood', '#76522f', '#54391f')
bpy.data.objects['turf'].data.materials[0] = M['byGrass']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def drums(x0, y0, x1, y1, nx, ny, zs, step=2.2, role='drum'):
    """Roman column drums laid through a wall, their round ends showing in rows along its face."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length / step))
    for z in zs:
        for k in range(n):
            t = (k + 0.5 + 0.5 * ((zs.index(z)) % 2)) / (n + 0.5)
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            K.opening(role, x, y, z, 0.7, 0.7, nx, ny, 'round', 0.32)


def merloned_top(outline, z, role='stone'):
    K.band('trim', outline, z - 0.6, z, 0.25)
    K.merlons([(x, y) for x, y in offset_outline(outline, -0.35)], z, w=1.0, h=1.3, step=1.9, depth=0.8, role=role)


def square_tower(cx, cy, half, h, name):
    out = rect(cx - half, cy - half, cx + half, cy + half)
    K.box('stone2', cx - half, cy - half, cx + half, cy + half, -0.2, h)
    K.band('stone2', out, -0.2, 1.6, 0.4)
    merloned_top(out, h, 'stone2')
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        K.opening('dark', cx + nx * half, cy + ny * half, h - 4.5, 0.3, 1.5, nx, ny, 'rect', 0.3)
        K.opening('dark', cx + nx * half, cy + ny * half, h - 9.0, 0.3, 1.5, nx, ny, 'rect', 0.3)
    drums(cx - half, cy - half, cx + half, cy - half, 0.0, -1.0, [3.0])
    drums(cx - half, cy + half, cx - half, cy - half, -1.0, 0.0, [3.0])


# ------------------------------------------------------------------ the keep
KX0, KY0, KX1, KY1, KH = -5.0, -1.0, 13.0, 15.0, 21.5
KOUT = rect(KX0, KY0, KX1, KY1)
K.box('stone', KX0, KY0, KX1, KY1, -0.2, KH)
bm = K.bm('stone')                                                                                  # its battered foot
add_prism(bm, [bm.verts.new(PL.p(x, y, 3.0)) for x, y in KOUT], [bm.verts.new(PL.p(x, y, -0.2)) for x, y in offset_outline(KOUT, 0.9)])
K.string_course('trim', KOUT, 3.1, out=0.3, h=0.35)
K.string_course('trim', KOUT, 11.5, out=0.25, h=0.3)
merloned_top(KOUT, KH)
for (ax, ay, bx, by), (nx, ny) in (((KX0, KY0, KX1, KY0), (0.0, -1.0)), ((KX0, KY1, KX0, KY0), (-1.0, 0.0)), ((KX1, KY0, KX1, KY1), (1.0, 0.0)),
                                   ((KX1, KY1, KX0, KY1), (0.0, 1.0))):
    length = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / length, (by - ay) / length
    for u in (0.9, length - 0.9):                                                                  # the flat buttresses at its angles
        K.relief('stone2', ax + tx * u, ay + ty * u, nx, ny, -0.2, 0.45, [(-0.9, 3.0), (0.9, 3.0), (0.9, KH - 0.7), (-0.9, KH - 0.7)])
    for j in range(3):                                                                              # arrow slits, and arched windows above
        u = length * (j + 1) / 4
        x, y = ax + tx * u, ay + ty * u
        K.opening('dark', x, y, 6.0, 0.3, 1.8, nx, ny, 'rect', 0.3)
        K.opening('trim', x, y, 13.3, 1.6, 2.6, nx, ny, 'round', 0.15)
        K.opening('dark', x, y, 13.5, 0.9, 2.1, nx, ny, 'round', 0.3)
    drums(ax, ay, bx, by, nx, ny, [4.2, 8.2, 16.5])
K.relief('trim', (KX0 + KX1) / 2, KY0, 0.0, -1.0, -0.2, 0.35, [(u, 5.4 + v) for u, v in Kit.arch_band(3.0, 3.6, 2.0, 3.0, 'round')])
K.opening('door', (KX0 + KX1) / 2, KY0, 5.4, 2.0, 3.0, 0.0, -1.0, 'round', 0.3)
bm = K.bm('stone2')                                                                                 # the stair up to its door
add_prism(bm, [bm.verts.new(PL.p(x, y, z)) for x, y, z in (((KX0 + KX1) / 2 - 7.5, KY0 - 2.4, 0.0), ((KX0 + KX1) / 2 - 1.4, KY0 - 2.4, 5.4),
                                                           ((KX0 + KX1) / 2 - 1.4, KY0 - 0.05, 5.4), ((KX0 + KX1) / 2 - 7.5, KY0 - 0.05, 0.0))],
          [bm.verts.new(PL.p(x, y, -0.2)) for x, y in (((KX0 + KX1) / 2 - 7.5, KY0 - 2.4), ((KX0 + KX1) / 2 - 1.4, KY0 - 2.4), ((KX0 + KX1) / 2 - 1.4, KY0 - 0.05),
                                                       ((KX0 + KX1) / 2 - 7.5, KY0 - 0.05))])
K.box('stone2', (KX0 + KX1) / 2 - 1.5, KY0 - 2.4, (KX0 + KX1) / 2 + 1.4, KY0 - 0.05, -0.2, 5.38)
for j in range(9):                                                                                  # its treads
    t = j / 9
    K.box('trim', (KX0 + KX1) / 2 - 7.5 + 6.1 * t, KY0 - 2.45, (KX0 + KX1) / 2 - 7.5 + 6.1 * t + 0.35, KY0 - 0.05, 5.4 * t - 0.2, 5.4 * t + 0.12)

# ------------------------------------------------------------------ the curtain wall, its corner towers and the gate
CX0, CY0, CX1, CY1, CH = -19.0, -15.0, 22.0, 22.0, 9.0
COUT = rect(CX0, CY0, CX1, CY1)
T = 1.8
for (ax, ay, bx, by) in ((CX0, CY0, CX1, CY0 + T), (CX1 - T, CY0, CX1, CY1), (CX0, CY1 - T, CX1, CY1), (CX0, CY0, CX0 + T, CY1)):
    K.box('stone', ax, ay, bx, by, -0.2, CH)
K.band('stone2', COUT, -0.2, 1.4, 0.35)
K.band('trim', COUT, CH - 0.5, CH, 0.22)
for (ax, ay, bx, by), (nx, ny) in (((CX0, CY0, CX1, CY0), (0.0, -1.0)), ((CX1, CY0, CX1, CY1), (1.0, 0.0)), ((CX1, CY1, CX0, CY1), (0.0, 1.0)),
                                   ((CX0, CY1, CX0, CY0), (-1.0, 0.0))):
    K.merlons([(ax - nx * 0.4, ay - ny * 0.4), (bx - nx * 0.4, by - ny * 0.4)], CH, closed=False, w=1.0, h=1.2, step=1.9, depth=0.8, role='stone')
    length = math.hypot(bx - ax, by - ay)
    for j in range(int(length / 4.5)):
        u = (j + 0.5) / int(length / 4.5)
        K.opening('dark', ax + (bx - ax) * u, ay + (by - ay) * u, 4.0, 0.28, 1.4, nx, ny, 'rect', 0.3)
    drums(ax, ay, bx, by, nx, ny, [2.4, 6.0], step=2.8)
for k, (x, y) in enumerate(((CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1))):
    square_tower(x, y, 3.6, 13.0, f'corner{k}')
GY = 4.0                                                                                            # the gate's tower in the west wall
K.box('stone2', CX0 - 3.0, GY - 4.0, CX0 + 1.5, GY + 4.0, -0.2, 12.0)
merloned_top(rect(CX0 - 3.0, GY - 4.0, CX0 + 1.5, GY + 4.0), 12.0, 'stone2')
K.relief('trim', CX0 - 3.0, GY, -1.0, 0.0, -0.2, 0.4, [(u, v) for u, v in Kit.arch_band(3.6, 5.4, 2.6, 4.8, 'pointed')])
K.opening('door', CX0 - 3.0, GY, 0.0, 2.6, 4.8, -1.0, 0.0, 'pointed', 0.3)
K.opening('dark', CX0 - 3.0, GY, 7.6, 0.4, 1.6, -1.0, 0.0, 'rect', 0.3)
K.box('court', CX0 + T, CY0 + T, CX1 - T, CY1 - T, -0.1, 0.05)
for (x0, y0, x1, y1, h) in ((14.0, -12.0, 19.5, -5.0, 1.6), (-16.0, 12.0, -9.0, 19.5, 2.2), (15.5, 10.0, 19.5, 19.5, 1.2)):   # the ruined halls inside
    for (ax, ay, bx, by) in ((x0, y0, x1, y0 + 0.8), (x0, y1 - 0.8, x1, y1), (x0, y0 + 0.8, x0 + 0.8, y1 - 0.8), (x1 - 0.8, y0 + 0.8, x1, y1 - 0.8)):
        K.box('ruin', ax, ay, bx, by, -0.1, h * rng.uniform(0.6, 1.2))

# ------------------------------------------------------------------ outside: the Roman colonnade, the obelisks, old walls, a path
K.box('trim', 2.0, -27.0, 24.0, -24.4, -0.2, 0.7)                                                   # the colonnade's stylobate
for k in range(6):
    x = 3.8 + k * 3.7
    h = 6.8 - (1.4 if k == 4 else 0.0)
    K.box('trim', x - 0.75, -26.45, x + 0.75, -24.95, 0.6, 1.3)
    column(f'romanCol{k}', M['byGranite'], *PL.xy(x, -25.7), PL.p(0, 0, 1.3).z, h * S, 0.42 * S, cap_mat=M['byTrim'], segs=16)
K.box('trim', -15.0, -27.0, -6.0, -20.0, -0.2, 1.0)                                                 # the Obelisk Temple's platform
K.box('ruin', -13.5, -25.5, -7.5, -21.5, 0.9, 1.6)
for k, (x, y, h) in enumerate(((-12.6, -24.6, 3.2), (-10.8, -24.8, 2.4), (-9.0, -24.2, 3.6), (-12.0, -22.4, 2.8), (-8.6, -22.6, 2.2), (-10.4, -22.0, 3.0))):
    bm = K.bm('obelisk')
    w = 0.32 + h * 0.04
    add_prism(bm, [bm.verts.new(PL.p(x + dx, y + dy, h)) for dx, dy in ((-w * 0.6, -w * 0.6), (w * 0.6, -w * 0.6), (w * 0.6, w * 0.6), (-w * 0.6, w * 0.6))],
              [bm.verts.new(PL.p(x + dx, y + dy, 1.55)) for dx, dy in ((-w, -w), (w, -w), (w, w), (-w, w))])
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=w * 0.85 * S, radius2=0.0, depth=w * 1.2 * S,
                          matrix=Matrix.Translation(PL.p(x, y, h + w * 0.6)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
ROOMS = []
for k in range(40):                                                                                 # the older town's low walls
    cx, cy = rng.uniform(-33.0, -20.0), rng.uniform(-22.0, 12.0)
    w, d = rng.uniform(3.0, 5.0), rng.uniform(3.0, 4.5)
    if PL.r(cx, cy) + max(w, d) * 0.7 > PL.reach - 1.5 or any(abs(cx - ox) < (w + ow) / 2 + 0.6 and abs(cy - oy) < (d + od) / 2 + 0.6 for ox, oy, ow, od in ROOMS) \
            or abs(cy - GY) < 4.5:
        continue
    ROOMS.append((cx, cy, w, d))
    for (ax, ay, bx, by) in ((cx - w / 2, cy - d / 2, cx + w / 2, cy - d / 2 + 0.55), (cx - w / 2, cy + d / 2 - 0.55, cx + w / 2, cy + d / 2),
                             (cx - w / 2, cy - d / 2 + 0.55, cx - w / 2 + 0.55, cy + d / 2 - 0.55), (cx + w / 2 - 0.55, cy - d / 2 + 0.55, cx + w / 2, cy + d / 2 - 0.55)):
        if rng.random() < 0.85:
            K.box('ruin', ax, ay, bx, by, -0.2, rng.uniform(0.4, 1.1))
slab('path', M['byPath'], [PL.xy(x, y) for x, y in ((CX0 - 3.2, GY - 1.6), (CX0 - 3.2, GY + 1.6), (-40.0, GY - 2.0), (-40.0, GY - 5.0))], G - 0.003, G + 0.0004,
     margin=0.006)
slab('pathSouth', M['byPath'], [PL.xy(x, y) for x, y in ((-30.0, GY - 4.4), (-27.5, GY - 4.4), (-4.0, -29.0), (-7.0, -31.0))], G - 0.003, G + 0.0004, margin=0.006)
for k, (x, y, h, r) in enumerate(((27.0, -14.0, 6.5, 2.8), (-26.0, 18.0, 7.0, 3.0))):
    if PL.r(x, y) + r < PL.reach - 1.0:
        tree(f'tree{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='leaf')
K.people([(rng.uniform(-30.0, -23.0), GY - 3.0 + rng.uniform(-0.6, 0.6)) for _ in range(3)] + [(rng.uniform(4.0, 20.0), -22.5) for _ in range(2)]
         + [(rng.uniform(-14.0, 10.0), rng.uniform(-13.0, -4.0)) for _ in range(3)], PL.people_scale(), seed=1103)

K.build({'stone': M['byStone'], 'stone2': M['byStone2'], 'trim': M['byTrim'], 'drum': M['byDrum'], 'dark': M['shadow'], 'door': M['byWood'],
         'ruin': M['byRuin'], 'court': M['byCourt'], 'obelisk': M['byTrim']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('byblos')
