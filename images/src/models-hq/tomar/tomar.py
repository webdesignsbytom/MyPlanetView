# The Convent of Christ at Tomar in the high-quality look (hq.py, parts.py), laid out in metres (the
# buildings drawn closer together than they are): the Templars' Charola, the round church of sixteen
# sides in warm limestone ashlar on its battered footing, a buttress at every corner, its round-arched
# windows, string course and cornice, its merlons, the tiled roof inside them and the higher crenellated
# central drum under its own tiled cone; the square bell tower beside it; King Manuel's nave, its
# buttresses crowned with pinnacles, the balustrade along its top and its tiled roof, the south portal in
# its orders of arches between niched piers with their statues, the Virgin's niche and the crowning
# pinnacle; on the west front the Chapter House window between its two columns wound with ropes, the
# armillary spheres on top, the shield and the cross of the Order, and the round window over it; the
# little Santa Barbara cloister in front of it with its terrace; the great Renaissance cloister of
# João III, two storeys of arches between paired columns round its court and fountain, its terraces
# with balustrades; the white convent range behind the nave under red tiles; the castle wall along the
# front with its merlons, the gate tower and a corner tower; the garden of box hedges and orange trees,
# the paved courts, the cypresses and holm oaks of the Seven Hills wood behind, olive trees on the slope
# below the wall, and people. Turned a little towards the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P tomar.py -- tomar-1024.png 1024 tomar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1160)
PL = Plan(0.032, origin=(-2.0, -3.0))
S = PL.S

def dressed(name, base, mortar, vary, w, h, squash=0.72):
    """Big limestone blocks in uneven courses: ashlar with its joints near the stone's colour, the blocks
    shortened on every third course and the courses set off unevenly, so they never read as brick."""
    mat = ashlar(name, base, mortar, vary, w, h, S, rough=0.86)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset, node.offset_frequency = 0.37, 2
            node.squash, node.squash_frequency = squash, 3
            node.inputs['Color2'].default_value = (0.95, 0.94, 0.93, 1)
    return cavity(mat, 0.03, 0.5)


M['tmStone'] = dressed('tmStone', '#d4c29a', '#c8b68e', '#cdbb93', 2.6, 1.0)
M['tmWall'] = dressed('tmWall', '#c5b590', '#b9a984', '#bead89', 2.4, 0.95, squash=0.8)
M['tmTrim'] = cavity(material('tmTrim', '#e0d2ad', 0.75, vary='#d3c49e', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.5)
M['tmCarve'] = cavity(material('tmCarve', '#dac99c', 0.7, vary='#c9b78a', vary_scale=40, bump=0.8, bump_scale=60), 0.02, 0.45)
M['tmPlaster'] = cavity(material('tmPlaster', '#eeeae0', 0.75, vary='#e5e0d4', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.55)
M['tmRoof'] = cavity(banded(material('tmRoof', '#b0603e', 0.7, vary='#9f5436', vary_scale=30, bump=0.15, bump_scale=300), 'Z', 0.314 / (0.5 * S), strength=0.9), 0.03, 0.5)
M['tmShade'] = material('tmShade', '#3b342c', 0.9)
M['tmGlass'] = material('tmGlass', '#3d4954', 0.3)
M['tmDoor'] = material('tmDoor', '#5b3a24', 0.7)
M['tmHedge'] = material('tmHedge', '#3f6b35', 0.85, vary='#4a7a3e', vary_scale=20, bump=0.5, bump_scale=200)
M['tmWater'] = material('tmWater', '#4f7f8a', 0.05, coat=0.7)
M['tmOlive'] = material('tmOlive', '#7d9466', 0.85, vary='#8aa073', vary_scale=14, bump=0.3, bump_scale=90)
M['tmFruit'] = material('tmFruit', '#e08a2c', 0.5)
M['tmLawn'] = material('tmLawn', '#6c9a45', 0.9, vary='#5f8c3c', vary_scale=10, bump=0.35, bump_scale=300)
M['tmPave'] = cavity(rubble('tmPave', '#c3b597', '#9f9277', 0.9, 0.9, S, vary='#b7a98b', joint=0.05), 0.02, 0.6)
M['tmCobble'] = cavity(rubble('tmCobble', '#a59a86', '#7f7666', 0.45, 0.45, S, vary='#988d79', joint=0.08), 0.02, 0.6)
M['tmGravel'] = material('tmGravel', '#d2c4a2', 0.95, vary='#c4b694', vary_scale=30, bump=0.4, bump_scale=400)
M['tmDry'] = material('tmDry', '#9c9a5a', 0.95, vary='#8d8b4f', vary_scale=10, bump=0.4, bump_scale=300)
M['tmSoil'] = material('tmSoil', '#7a5c3e', 0.95, vary='#86684a', vary_scale=12, bump=0.4, bump_scale=120)
M['tmSand'] = cavity(banded(material('tmSand', '#c9a873', 0.9, vary='#bc9b66', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['tmClay'] = banded(material('tmClay', '#a5714c', 0.92, vary='#976542', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)


def ngon(cx, cy, r, n, phase):
    return [(cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n)) for k in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


CX, CY, R = 29.0, 0.0, 10.5                       # the Charola
RA = R * math.cos(math.pi / 16)
NX0, NX1, NY, NH = -2.0, 19.4, 7.0, 22.0          # the nave
SB = (-13.8, -7.0, -2.0, 7.0)                     # the Santa Barbara cloister
GC = (-43.5, -15.0, -13.5, 15.0)                  # the great cloister and its court
GCC = (-38.0, -9.5, -19.0, 9.5)
WALL_Y, WALL_H = -28.0, 5.2                       # the castle wall along the front
GATE = (-30.0, -27.0)                             # the gate tower and the corner tower
TOWER = (30.5, -27.5)
GARDEN = (-43.0, -26.0, -4.0, -16.8)
BEDS = [(x0, y0, x0 + 4.2, y1) for x0 in (-41.0, -25.2, -18.4, -11.6) for y0, y1 in ((-25.3, -22.4), (-20.6, -17.6))]


# ------------------------------------------------------------------ the ground: the hilltop inside the walls, the slope below
def gh(X, Y):
    if Y > WALL_Y - 1.0:
        return 0.0
    return -2.4 * min(1.0, (WALL_Y - 1.0 - Y) / 10.0)


NAMES = ['tmLawn', 'tmPave', 'tmCobble', 'tmGravel', 'tmDry', 'tmSoil', 'tmSand', 'tmClay']
LAWN, PAVE, COBBLE, GRAVEL, DRY, SOIL, SAND, CLAY = range(len(NAMES))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def inside(X, Y, box, m=0.0):
    x0, y0, x1, y1 = box
    return x0 - m < X < x1 + m and y0 - m < Y < y1 + m


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < WALL_Y - 1.3:
        if abs(X - GATE[0]) < 2.6:
            return COBBLE
        return DRY
    if abs(X - GATE[0]) < 2.6 and Y < -15.0:
        return COBBLE
    if math.hypot(X - CX, Y - CY) < 16.5 or inside(X, Y, (-2.0, -17.0, 22.0, -6.0)):
        return PAVE
    if inside(X, Y, SB, 0.8) or inside(X, Y, GC, 1.2) or inside(X, Y, (-13.8, 6.7, 12.0, 16.0), 1.0):
        return PAVE
    if inside(X, Y, GARDEN) and not any(inside(X, Y, b) for b in BEDS):
        return GRAVEL
    return LAWN


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then limestone sands and red clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def frustum(role, cx, cy, r0, z0, r1, z1, n, phase):
    """A ring roof: an n-sided cone cut off, from r0 at z0 to r1 at z1."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in ngon(cx, cy, r0, n, phase)], [bm.verts.new(PL.p(x, y, z1)) for x, y in ngon(cx, cy, r1, n, phase)])


# ------------------------------------------------------------------ the Charola
TOPC = 16.0
P16 = ngon(CX, CY, R, 16, math.pi / 16)
K.solid('stone', P16, -0.3, TOPC)
K.band('trim', P16, -0.3, 1.2, 0.8)
K.band('trim', P16, 1.19, 1.6, 0.4)
K.band('trim', P16, 6.8, 7.25, 0.3)
K.band('trim', P16, TOPC - 0.9, TOPC - 0.45, 0.3)
K.band('trim', P16, TOPC - 0.46, TOPC, 0.55)
for k in range(16):
    a = math.pi / 16 + 2 * math.pi * k / 16
    K.buttress(CX + R * math.cos(a), CY + R * math.sin(a), math.cos(a), math.sin(a), 1.5, 2.2, 13.8, steps=2, role='stone', z0=-0.3)
    t = 2 * math.pi * k / 16
    nx, ny = math.cos(t), math.sin(t)
    if k % 2 == 0:
        K.window(CX + RA * nx, CY + RA * ny, 8.6, 1.5, 3.6, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.45)
    else:
        K.window(CX + RA * nx, CY + RA * ny, 2.6, 0.8, 1.6, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.4)
K.merlons(ngon(CX, CY, R - 0.4, 16, math.pi / 16), TOPC, closed=True, w=1.05, h=1.6, step=1.9, depth=0.75, role='stone')
frustum('roof', CX, CY, 9.3, TOPC - 0.3, 5.3, TOPC + 2.4, 16, math.pi / 16)
D16 = ngon(CX, CY, 5.6, 16, math.pi / 16)
K.solid('stone', D16, TOPC - 0.6, 24.4)
K.band('trim', D16, 20.6, 21.0, 0.25)
K.band('trim', D16, 23.9, 24.4, 0.4)
for k in range(0, 16, 2):
    t = 2 * math.pi * k / 16
    K.window(CX + 5.6 * math.cos(math.pi / 16) * math.cos(t), CY + 5.6 * math.cos(math.pi / 16) * math.sin(t), 21.4, 0.8, 1.8, math.cos(t), math.sin(t),
             shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.35)
K.merlons(ngon(CX, CY, 5.3, 16, math.pi / 16), 24.4, closed=True, w=0.8, h=1.3, step=1.0, depth=0.55, role='stone')
K.polygon_roof('roof', ngon(CX, CY, 4.9, 16, math.pi / 16), (CX, CY, 27.4), 24.2)
K.blob('trim', CX, CY, 27.6, 0.45)


# ------------------------------------------------------------------ the bell tower
BT = (12.5, -13.0, 18.5, -6.8)
K.box('stone', *BT, -0.3, 25.0)
K.band('trim', rect(*BT), -0.3, 1.0, 0.4)
for z in (11.5, 18.4):
    K.band('trim', rect(*BT), z, z + 0.4, 0.3)
K.band('trim', rect(*BT), 24.4, 25.0, 0.45)
for x in (14.2, 16.8):
    K.window(x, BT[1], 19.4, 1.5, 3.2, 0.0, -1.0, shape='round', frame='trim', glass='shade', sill=True, bars=False, depth=0.45)
    K.window(x, BT[1], 13.0, 0.7, 1.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.4)
for y in (-11.4, -8.6):
    for x, nx in ((BT[0], -1.0), (BT[2], 1.0)):
        K.window(x, y, 19.4, 1.5, 3.2, nx, 0.0, shape='round', frame='trim', glass='shade', sill=True, bars=False, depth=0.45)
K.merlons(rect(BT[0] + 0.35, BT[1] + 0.35, BT[2] - 0.35, BT[3] - 0.35), 25.0, closed=True, w=0.9, h=1.3, step=1.6, depth=0.6, role='stone')
K.polygon_roof('roof', rect(BT[0] + 1.0, BT[1] + 1.0, BT[2] - 1.0, BT[3] - 1.0), ((BT[0] + BT[2]) / 2, (BT[1] + BT[3]) / 2, 29.0), 24.9)
K.blob('trim', (BT[0] + BT[2]) / 2, (BT[1] + BT[3]) / 2, 29.2, 0.35)


# ------------------------------------------------------------------ the Manueline nave
NAVE = rect(NX0, -NY, NX1, NY)
K.box('stone', NX0, -NY, NX1, NY, -0.3, NH)
K.box('stone', NX1 - 0.1, -NY + 0.1, 22.5, NY - 0.1, -0.3, 15.8)
K.band('trim', NAVE, -0.3, 1.0, 0.45)
K.band('trim', NAVE, 0.99, 1.35, 0.22)
K.band('carve', NAVE, NH - 1.0, NH - 0.5, 0.3)
K.band('trim', NAVE, NH - 0.51, NH, 0.55)
K.parapet([(NX0 + 0.2, -NY + 0.15), (BT[0] - 0.2, -NY + 0.15)], NH, h=1.2, spacing=0.8, role='trim')
K.parapet([(NX0 + 0.15, -NY + 0.2), (NX0 + 0.15, NY - 0.2), (18.6, NY - 0.2)], NH, h=1.2, spacing=0.8, role='trim')
K.hip('roof', NX0 + 0.8, -NY + 0.8, NX1 + 0.5, NY - 0.8, NH - 0.1, 3.6, over=0.0)
for x in (NX0 + 0.9, 11.6):                                                   # the south buttresses and their pinnacles
    K.buttress(x, -NY, 0.0, -1.0, 2.0, 2.6, NH - 2.0, steps=3, role='stone', z0=-0.3)
    K.pinnacle(x, -NY - 0.4, NH - 0.6, 5.2, 1.1, shaft='carve', top='carve', crockets='carve')
for y in (-NY + 0.9, NY - 0.9):                                               # the west front's corner buttresses
    K.buttress(NX0, y, -1.0, 0.0, 2.0, 2.4, NH - 2.0, steps=3, role='stone', z0=-0.3)
    K.pinnacle(NX0 - 0.4, y, NH - 0.6, 5.2, 1.1, shaft='carve', top='carve', crockets='carve')
for y in (-3.6, 3.6):
    K.pinnacle(NX0 - 0.1, y, NH - 0.3, 4.0, 0.7, shaft='carve', top='carve')
for x in (2.0, 8.8):
    K.pinnacle(x, -NY - 0.1, NH - 0.3, 4.0, 0.7, shaft='carve', top='carve')

# the south portal: its orders of arches, the niched piers with their saints, the Virgin's niche and the crowning pinnacle
PX = 5.25
K.portal(PX, -NY, 0.0, 2.8, 5.6, 0.0, -1.0, orders=3, shape='round', frame='carve', inner='trim', door='door', step=0.55)
for s in (-1, 1):
    u = s * 3.75
    K.relief('carve', PX + u, -NY, 0.0, -1.0, -0.2, 1.2, [(-0.75, 0.0), (0.75, 0.0), (0.75, 12.6), (-0.75, 12.6)])
    for z in (2.2, 6.4):
        K.opening('shade', PX + u, -NY - 1.2, z, 1.0, 2.6, 0.0, -1.0, 'round', 0.12)
        K.blob('trim', PX + u, -NY - 1.25, z + 0.9, 0.38, 2.0)
        K.box('carve', PX + u - 0.65, -NY - 1.45, PX + u + 0.65, -NY - 0.8, z + 2.75, z + 3.15)
    K.pinnacle(PX + u, -NY - 0.6, 12.55, 3.6, 0.9, shaft='carve', top='carve', crockets='carve')
K.relief('carve', PX, -NY, 0.0, -1.0, -0.2, 0.6, [(-3.0, 7.6), (3.0, 7.6), (3.0, 12.0), (0.9, 12.0), (0.0, 13.2), (-0.9, 12.0), (-3.0, 12.0)])
K.opening('shade', PX, -NY - 0.6, 8.3, 1.4, 3.0, 0.0, -1.0, 'round', 0.12)
K.blob('trim', PX, -NY - 0.7, 9.4, 0.45, 2.2)
K.box('carve', PX - 1.0, -NY - 1.0, PX + 1.0, -NY - 0.5, 11.3, 11.7)
K.pinnacle(PX, -NY - 0.45, 13.0, 2.8, 0.8, shaft='carve', top='carve', crockets='carve')
K.window(PX, -NY, 16.1, 2.2, 3.6, 0.0, -1.0, shape='round', frame='carve', glass='glass', sill=True, bars=True, depth=0.45)

# the west front: the Chapter House window between its rope-wound columns, the spheres, the shield, the cross, the round window
WZ = 9.2                                                                      # the window's sill, over the cloister's terrace
SB_H = 6.4
K.relief('carve', NX0, 0.0, -1.0, 0.0, -0.2, 0.35, [(-3.2, WZ - 1.6), (3.2, WZ - 1.6), (3.2, WZ + 6.6), (-3.2, WZ + 6.6)])
K.relief('carve', NX0, 0.0, -1.0, 0.0, -0.2, 0.75, [(u, WZ + v) for u, v in K.arch_band(4.2, 6.0, 3.0, 5.0, 'round')])
K.opening('glass', NX0 - 0.35, 0.0, WZ, 3.0, 5.0, -1.0, 0.0, 'round', 0.3)
K.box('carve', NX0 - 0.6, -0.07, NX0 + 0.2, 0.07, WZ, WZ + 4.4)
K.box('carve', NX0 - 0.6, -1.5, NX0 + 0.2, 1.5, WZ + 2.5, WZ + 2.66)
K.relief('carve', NX0, 0.0, -1.0, 0.0, -0.2, 1.1, [(-2.0, WZ - 0.4), (2.0, WZ - 0.4), (1.3, WZ - 1.6), (-1.3, WZ - 1.6)])
K.blob('carve', NX0 - 1.0, 0.0, WZ - 2.2, 0.7, 1.2)
for s in (-1, 1):
    y = s * 2.75
    cylinder(f'ropeCol{s:+d}', M['tmCarve'], 0.42 * S, (WZ + 7.6 - SB_H) * S, PL.p(NX0 - 0.75, y, SB_H), segs=14)
    for ph in (0.0, math.pi):
        tube(f'rope{s:+d}{ph:.0f}', M['tmCarve'], [tuple(PL.p(NX0 - 0.75 + 0.48 * math.cos(ph + 0.9 * j), y + 0.48 * math.sin(ph + 0.9 * j), SB_H + 0.3 * j))
                                                   for j in range(35)], 0.17 * S, resolution=1)
    c = PL.p(NX0 - 0.75, y, WZ + 8.6)
    for k, (rx, ry) in enumerate(((0.0, 0.0), (math.pi / 2, 0.0), (math.pi / 2, math.pi / 2), (0.4, 0.0))):
        annulus(f'sphere{s:+d}{k}', M['tmCarve'], 0.95 * S, 0.8 * S, -0.07 * S, 0.07 * S, segs=28,
                matrix=Matrix.Translation(c) @ Matrix.Rotation(ry, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X'))
    K.blob('carve', NX0 - 0.75, y, WZ + 7.6, 0.35)
K.relief('carve', NX0, 0.0, -1.0, 0.0, -0.2, 0.6, [(-1.1, WZ + 6.6), (1.1, WZ + 6.6), (1.1, WZ + 8.0), (0.0, WZ + 8.6), (-1.1, WZ + 8.0)])
a_, b_, L_ = 0.18, 0.5, 1.1
CROSS = [(a_, a_), (b_, L_), (-b_, L_), (-a_, a_), (-L_, b_), (-L_, -b_), (-a_, -a_), (-b_, -L_), (b_, -L_), (a_, -a_), (L_, -b_), (L_, b_)]
K.relief('carve', NX0, 0.0, -1.0, 0.0, -0.2, 0.85, [(u, WZ + 9.9 + v) for u, v in CROSS])


# ------------------------------------------------------------------ the Santa Barbara cloister and its terrace
SBC = (SB[0] + 2.8, SB[1] + 2.8, SB[2] - 2.8, SB[3] - 2.8)
for x0, y0, x1, y1 in ((SB[0], SB[1], SB[2], SBC[1]), (SB[0], SBC[3], SB[2], SB[3]), (SB[0], SBC[1], SBC[0], SBC[3]), (SBC[2], SBC[1], SB[2], SBC[3])):
    K.box('stone', x0, y0, x1, y1, -0.3, SB_H)
K.band('trim', rect(*SB), SB_H - 0.4, SB_H, 0.3)
K.band('trim', rect(*SBC), SB_H - 0.4, SB_H, -0.3)
K.row('shade', SBC[0], SBC[3], SBC[2], SBC[3], 2, 0.0, 2.2, 4.0, 'round', 0.5)
K.row('shade', SBC[2], SBC[1], SBC[0], SBC[1], 2, 0.0, 2.2, 4.0, 'round', 0.5)
K.row('shade', SBC[0], SBC[1], SBC[0], SBC[3], 3, 0.0, 2.2, 4.0, 'round', 0.5)
K.row('shade', SBC[2], SBC[3], SBC[2], SBC[1], 3, 0.0, 2.2, 4.0, 'round', 0.5)
K.row('shade', SB[0], SB[1], SB[2], SB[1], 3, 2.2, 0.9, 1.6, 'round', 0.4)
K.parapet([(SB[0] + 0.2, SB[1] + 0.2), (SB[2] - 0.2, SB[1] + 0.2)], SB_H, h=1.0, spacing=0.8, role='trim')
K.parapet([(SBC[0] - 0.2, SBC[1] - 0.2), (SBC[2] + 0.2, SBC[1] - 0.2), (SBC[2] + 0.2, SBC[3] + 0.2), (SBC[0] - 0.2, SBC[3] + 0.2)], SB_H, closed=True, h=1.0, spacing=0.8, role='trim')


# ------------------------------------------------------------------ the great cloister of João III
GC_H, GC_MID = 13.0, 6.6
for x0, y0, x1, y1 in ((GC[0], GC[1], GC[2], GCC[1]), (GC[0], GCC[3], GC[2], GC[3]), (GC[0], GCC[1], GCC[0], GCC[3]), (GCC[2], GCC[1], GC[2], GCC[3])):
    K.box('stone', x0, y0, x1, y1, -0.3, GC_H)
K.band('trim', rect(*GC), -0.3, 0.9, 0.35)
K.band('trim', rect(*GC), GC_MID - 0.3, GC_MID + 0.15, 0.3)
K.band('trim', rect(*GC), GC_H - 0.6, GC_H, 0.5)
K.band('trim', rect(*GCC), GC_MID - 0.45, GC_MID + 0.3, -0.55)
K.band('trim', rect(*GCC), GC_H - 0.7, GC_H, -0.6)
CORNERS = [(GCC[0], GCC[1]), (GCC[2], GCC[1]), (GCC[2], GCC[3]), (GCC[0], GCC[3])]
for k in range(4):                                                            # each court face: four bays of arches between paired columns
    (ax, ay), (bx, by) = CORNERS[(k + 1) % 4], CORNERS[k]
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = uy, -ux
    for j in range(4):
        t = (j + 0.5) / 4
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.opening('shade', x, y, 0.0, 2.9, 4.6, nx, ny, 'round', 0.3)
        K.opening('shade', x, y, GC_MID + 0.5, 2.6, 4.0, nx, ny, 'round', 0.3)
        K.relief('trim', x, y, nx, ny, -0.2, 0.3, [(u, v) for u, v in K.arch_band(3.5, 4.9, 2.9, 4.6, 'round')])
        K.relief('trim', x, y, nx, ny, -0.2, 0.3, [(u, GC_MID + 0.5 + v) for u, v in K.arch_band(3.2, 4.3, 2.6, 4.0, 'round')])
    for j in range(5):
        t = j / 4
        for du in (-0.55, 0.55):
            if 0 < j < 4 or du * (1 if j == 0 else -1) > 0:
                x, y = ax + (bx - ax) * t + ux * du + nx * 0.55, ay + (by - ay) * t + uy * du + ny * 0.55
                column(f'gcCol{k}{j}{du:+.1f}', M['tmTrim'], *PL.xy(x, y), PL.p(0, 0, 0).z, (GC_MID - 0.45) * S, 0.32 * S, cap_mat=M['tmTrim'], segs=12)
                column(f'gcColU{k}{j}{du:+.1f}', M['tmTrim'], *PL.xy(x, y), PL.p(0, 0, GC_MID + 0.3).z, (GC_H - 0.7 - GC_MID - 0.3) * S, 0.27 * S, cap_mat=M['tmTrim'], segs=12)
for ax, ay, bx, by, nx, ny in ((GC[0], GC[1], GC[2], GC[1], 0.0, -1.0), (GC[0], GC[1], GC[0], GC[3], -1.0, 0.0)):    # the outer faces' windows
    n = int(math.hypot(bx - ax, by - ay) / 4.2)
    for j in range(n):
        t = (j + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        K.window(x, y, 2.2, 1.2, 2.0, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)
        K.window(x, y, 8.6, 1.2, 2.2, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)
K.opening('door', -30.65, GC[1], 0.0, 2.0, 3.6, 0.0, -1.0, 'round', 0.3)                   # the door to the garden
K.relief('trim', -30.65, GC[1], 0.0, -1.0, -0.2, 0.35, [(u, v) for u, v in K.arch_band(2.8, 4.1, 2.0, 3.6, 'round')])
K.parapet([(GC[0] + 0.2, GC[1] + 0.2), (GC[2] - 0.2, GC[1] + 0.2), (GC[2] - 0.2, GC[3] - 0.2), (GC[0] + 0.2, GC[3] - 0.2)], GC_H, closed=True, h=1.0, spacing=0.9, role='trim')
K.parapet([(GCC[0] - 0.2, GCC[1] - 0.2), (GCC[2] + 0.2, GCC[1] - 0.2), (GCC[2] + 0.2, GCC[3] + 0.2), (GCC[0] - 0.2, GCC[3] + 0.2)], GC_H, closed=True, h=1.0, spacing=0.9, role='trim')
for x, y in ((GC[0] + 2.6, GC[1] + 2.6), (GC[2] - 2.6, GC[1] + 2.6), (GC[2] - 2.6, GC[3] - 2.6), (GC[0] + 2.6, GC[3] - 2.6)):   # the stair turrets on the terrace
    K.solid('stone', ngon(x, y, 1.6, 12, 0.0), GC_H - 0.2, GC_H + 2.6)
    K.band('trim', ngon(x, y, 1.6, 12, 0.0), GC_H + 2.3, GC_H + 2.65, 0.2)
    K.polygon_roof('trim', ngon(x, y, 1.75, 12, 0.0), (x, y, GC_H + 4.2), GC_H + 2.64)
    K.opening('shade', x, y - 1.55, GC_H + 0.1, 0.8, 1.7, 0.0, -1.0, 'round', 0.2)
FX, FY = (GCC[0] + GCC[2]) / 2, (GCC[1] + GCC[3]) / 2                        # the fountain
K.band('trim', ngon(FX, FY, 2.25, 16, 0.0), -0.2, 0.8, 0.4)
K.solid('water', ngon(FX, FY, 2.2, 16, 0.0), -0.1, 0.6)
cylinder('fountainShaft', M['tmTrim'], 0.35 * S, 2.2 * S, PL.p(FX, FY, 0.6), segs=12)
lathe('fountainBowl', M['tmTrim'], [(0.2 * S, 0.0), (1.1 * S, 0.35 * S), (1.2 * S, 0.55 * S)], PL.p(FX, FY, 2.6), segs=24)
for k in range(4):                                                            # box hedges in the court
    a = math.pi / 4 + k * math.pi / 2
    hx, hy = FX + 5.5 * math.cos(a), FY + 5.5 * math.sin(a)
    K.box('hedge', hx - 2.4, hy - 2.4, hx + 2.4, hy + 2.4, -0.1, 0.7)


# ------------------------------------------------------------------ the convent range behind the nave
CR = (-13.8, 6.7, 12.0, 16.0)
K.box('plaster', *CR, -0.3, 12.0)
K.band('trim', rect(*CR), -0.3, 0.8, 0.3)
K.band('trim', rect(*CR), 11.5, 12.0, 0.45)
for x in (-11.8, -8.6, -5.4):
    K.window(x, CR[1], 8.4, 1.1, 2.0, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
K.hip('roof', *CR, 11.95, 3.8, over=0.6)


# ------------------------------------------------------------------ the castle wall, its gate tower and corner tower
WY0, WY1 = WALL_Y - 1.25, WALL_Y + 1.25
HALF = math.sqrt(PL.reach ** 2 - (WY0 - PL.oy) ** 2)                        # the half chord along the wall's face
for x0, x1 in ((-48.0, GATE[0] - 3.4), (GATE[0] + 3.4, TOWER[0] - 2.9), (TOWER[0] + 2.9, 48.0)):
    K.clipped('wall', [(x0, WY0), (x1, WY0), (x1, WY1), (x0, WY1)], -2.4, WALL_H, margin=0.02)
    K.clipped('wall', [(x0, WY0 - 0.6), (x1, WY0 - 0.6), (x1, WY0 + 0.01), (x0, WY0 + 0.01)], -2.4, 1.2, margin=0.02)
    xa, xb = max(x0, PL.ox - HALF + 1.6), min(x1, PL.ox + HALF - 1.6)
    K.merlons([(xa, WY0 + 0.35), (xb, WY0 + 0.35)], WALL_H, closed=False, w=1.0, h=1.4, step=1.9, depth=0.7, role='wall')
for (tx, ty), (w, h) in ((GATE, (6.8, 10.0)), (TOWER, (5.8, 9.0))):
    K.box('wall', tx - w / 2, ty - w / 2, tx + w / 2, ty + w / 2, -2.4, h)
    K.band('trim', rect(tx - w / 2, ty - w / 2, tx + w / 2, ty + w / 2), -2.4, 0.6, 0.4)
    K.merlons(rect(tx - w / 2 + 0.35, ty - w / 2 + 0.35, tx + w / 2 - 0.35, ty + w / 2 - 0.35), h, closed=True, w=0.95, h=1.4, step=1.7, depth=0.65, role='wall')
    K.window(tx, ty - w / 2, h - 3.8, 0.4, 1.4, 0.0, -1.0, shape='rect', frame='trim', glass='shade', sill=False, bars=False, depth=0.35)
K.opening('shade', GATE[0], GATE[1] - 3.4, -0.6, 3.6, 5.4, 0.0, -1.0, 'round', 0.3)
K.opening('shade', GATE[0], GATE[1] + 3.4, 0.0, 3.6, 4.8, 0.0, 1.0, 'round', 0.3)
K.relief('trim', GATE[0], GATE[1] - 3.4, 0.0, -1.0, -0.2, 0.25, [(u, -0.6 + v) for u, v in K.arch_band(4.6, 5.9, 3.6, 5.4, 'round')])


# ------------------------------------------------------------------ the garden: box-hedged beds with orange trees
for k, (x0, y0, x1, y1) in enumerate(BEDS):
    for a, b, c, d in ((x0, y0, x1, y0 + 0.5), (x0, y1 - 0.5, x1, y1), (x0, y0, x0 + 0.5, y1), (x1 - 0.5, y0, x1, y1)):
        K.box('hedge', a, b, c, d, -0.1, 0.75)
    K.orange_tree((x0 + x1) / 2, (y0 + y1) / 2, h=3.8, r=1.4, name=f'orange{k}')


# ------------------------------------------------------------------ trees: the wood behind, cypresses, olives on the slope; people
def clear_of_buildings(x, y, m):
    return (math.hypot(x - CX, y - CY) > R + 3.0 + m and not inside(x, y, GC, m + 0.8) and not inside(x, y, CR, m + 0.8)
            and not inside(x, y, (NX0, -NY, NX1, NY), m + 2.6) and not inside(x, y, SB, m + 0.6) and not inside(x, y, BT, m + 0.6))


trees = []
for _ in range(1400):
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    rr = rng.uniform(2.2, 3.0)
    if (y > 17.0 and PL.r(x, y) < PL.reach - rr - 0.6 and clear_of_buildings(x, y, rr)
            and all(math.hypot(x - ox, y - oy) > rr + orr + 0.3 for ox, oy, orr in trees)):
        trees.append((x, y, rr))
for k, (x, y, rr) in enumerate(trees):
    if k % 3 == 0:
        cypress(f'cypress{k}', *PL.xy(x, y), h=rr * 4.4 * S, r=rr * 0.5 * S, z=PL.p(0, 0, 0).z)
    else:
        tree(f'oak{k}', *PL.xy(x, y), h=rr * 2.4 * S, r=rr * S, mat='leafDark', z=PL.p(0, 0, 0).z)
for k, (x, y) in enumerate(((CX + 14.0, CY - 12.5), (CX - 2.0, 15.0), (-6.0, -16.5), (22.5, -16.0))):
    if clear_of_buildings(x, y, 1.0) and PL.r(x, y) < PL.reach - 2.5:
        cypress(f'courtCypress{k}', *PL.xy(x, y), h=8.0 * S, r=1.1 * S, z=PL.p(0, 0, 0).z)
olives = []
for _ in range(600):
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(WALL_Y - 20.0, WALL_Y - 3.2)
    rr = rng.uniform(1.8, 2.4)
    if (PL.r(x, y) < PL.reach - rr - 0.8 and abs(x - GATE[0]) > 4.5 + rr
            and all(math.hypot(x - ox, y - oy) > rr + orr + 0.8 for ox, oy, orr in olives)):
        olives.append((x, y, rr))
for k, (x, y, rr) in enumerate(olives):
    tree(f'olive{k}', *PL.xy(x, y), h=rr * 2.0 * S, r=rr * S, mat='tmOlive', z=PL.p(0, 0, gh(x, y) - 0.1).z)
K.people([(rng.uniform(1.0, 10.0), rng.uniform(-16.0, -10.5)) for _ in range(7)]
         + [(rng.uniform(16.0, 26.0), rng.uniform(-17.0, -13.5)) for _ in range(4)]
         + [(-34.0, -7.0), (-24.0, 6.5), (-21.0, -6.0)]
         + [(GATE[0] + rng.uniform(-1.2, 1.2), rng.uniform(-24.0, -17.0)) for _ in range(3)] + [(GATE[0] + 0.5, -38.0, gh(GATE[0], -38.0))]
         + [(-8.0, -5.6, SB_H), (-6.0, -5.4, SB_H), (-30.0, -13.5, GC_H), (-41.0, 0.0, GC_H)]
         + [(-15.0, -21.5), (-27.0, -21.4), (-33.0, -21.6)], PL.people_scale(), seed=1160)

K.build({'stone': M['tmStone'], 'wall': M['tmWall'], 'trim': M['tmTrim'], 'carve': M['tmCarve'], 'plaster': M['tmPlaster'], 'roof': M['tmRoof'],
         'shade': M['tmShade'], 'glass': M['tmGlass'], 'door': M['tmDoor'], 'hedge': M['tmHedge'], 'water': M['tmWater'], 'fruit': M['tmFruit']})
TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('tomar')
