# Bruges in the high-quality look (hq.py, parts.py), laid out in metres (drawn closer together, to fit),
# as from the Rozenhoedkaai: the canal across the front with its humped bridge and a tour boat, the old
# brick houses rising straight from the water, each with its tall pointed relieving panels, white
# cross windows, stepped gable with stone copings and tiled roof running back; behind them the Cloth
# Hall round its courtyard and the Belfry rising from it: two square brick stages with tall blind
# arcades, stone string courses, corner turrets under slate caps, clocks, and the pale octagonal crown
# with its traceried windows, pinnacles and gallery, a little spire and the gilt lion. Beyond, the Markt
# and its coloured guild houses with the statue of Breydel and De Coninck; limes, lamps and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bruges.py -- bruges-1024.png 1024 bruges.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1240)
PL = Plan(0.0205, origin=(0.0, -8.0))
S = PL.S
CY0, CY1 = -58.0, -46.0          # the canal between its quay walls
WL = -1.4                        # the water's surface below the streets

M['bgBrick'] = cavity(material('bgBrick', '#a5553d', 0.82, vary='#934a35', vary_scale=22, bump=0.15, bump_scale=260), 0.02, 0.5)
M['bgBrickDark'] = cavity(material('bgBrickDark', '#88412f', 0.82, vary='#7a3a2a', vary_scale=22, bump=0.15, bump_scale=260), 0.02, 0.5)
M['bgRecess'] = material('bgRecess', '#6c3226', 0.9, vary='#622d22', vary_scale=20)
M['bgStone'] = cavity(material('bgStone', '#d8ccb3', 0.75, vary='#cbbea4', vary_scale=20, bump=0.08, bump_scale=220), 0.02, 0.5)
M['bgSlate'] = cavity(material('bgSlate', '#56606b', 0.5, vary='#4c5560', vary_scale=12, bump=0.1, bump_scale=200), 0.02, 0.5)
M['bgTile'] = cavity(material('bgTile', '#a14b33', 0.72, vary='#8f412c', vary_scale=12, bump=0.12, bump_scale=200), 0.02, 0.5)
M['bgWhite'] = cavity(material('bgWhite', '#f1ede4', 0.6, vary='#e6e1d6', vary_scale=14), 0.02, 0.55)
M['bgGlass'] = material('bgGlass', '#3e4f5e', 0.25, vary='#4a5d6d', vary_scale=4)
M['bgDoor'] = material('bgDoor', '#3f2c22', 0.7, vary='#36251c', vary_scale=10)
M['bgDark'] = material('bgDark', '#2f2a26', 0.9)
M['bgCanal'] = material('bgCanal', '#4b6f64', 0.06, vary='#567b6f', vary_scale=5, coat=0.7, bump=0.06, bump_scale=40)
M['bgCobble'] = ashlar('bgCobble', '#aba295', '#8d8579', '#a0978a', 0.6, 0.4, S)
M['bgQuay'] = ashlar('bgQuay', '#958b7f', '#7a7166', '#8a8175', 1.2, 0.6, S)
M['bgLeaf'] = material('bgLeaf', '#7ea24a', 0.85, vary='#6d9140', vary_scale=14, bump=0.3, bump_scale=90)
M['bgIron'] = material('bgIron', '#2c2f33', 0.5, metallic=0.6)
M['bgLampGlass'] = material('bgLampGlass', '#f4e7c4', 0.3)
M['bgBoat'] = material('bgBoat', '#2f4d6e', 0.5)
M['bgBronze'] = material('bgBronze', '#4f5a4a', 0.5, metallic=0.5)
GUILD = ('#c9543f', '#f2ede2', '#e8c45c', '#d98a6a', '#9bb08a', '#e6d7b8', '#b8c9d6')
for k, c in enumerate(GUILD):
    M[f'bgGuild{k}'] = cavity(material(f'bgGuild{k}', c, 0.75, vary=c, vary_scale=30, bump=0.06, bump_scale=200), 0.02, 0.5)


# ------------------------------------------------------------------ the ground: the canal, its quays, the streets and the Markt
def tile_pick(z, nz, x, y):
    Y = y / S + PL.oy
    if CY0 < Y < CY1:
        return 1
    return 2 if Y < CY0 else 0


land = ground_tile(lambda x, y: WL * S if tile_pick(0.0, 1.0, x, y) == 1 else 0.0, [M['bgCobble'], M['bgCanal'], M['bgQuay']], tile_pick, rings=380, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
for y, s in ((CY0, -1), (CY1, 1)):                                    # the quay walls and their copings, straight down to the water
    half = math.sqrt(max(0.0, (PL.reach - 0.8) ** 2 - (y - PL.oy) ** 2))
    K.box('quay', -half, y - 0.5 if s < 0 else y, half, y if s < 0 else y + 0.5, WL - 0.3, 0.0)
    K.box('stone', -half, y - 0.7 if s < 0 else y - 0.1, half, y + 0.1 if s < 0 else y + 0.7, 0.0, 0.25)


# ------------------------------------------------------------------ a Bruges house: relieving panels, cross windows, the stepped gable, a tiled roof running back
def house(fx, fy, nx, ny, w, d, h, gh, wall, roof='tile', z0=-0.2, steps=5):
    tx, ty = -ny, nx
    K.turned_box(wall, fx - nx * d / 2, fy - ny * d / 2, w, d, z0, h, math.atan2(ty, tx))
    K.stepped_gable(wall, fx - tx * w / 2, fy - ty * w / 2, fx + tx * w / 2, fy + ty * w / 2, h, gh, steps=steps, d0=-0.5, d1=0.12, coping='stone')
    K.relief(roof, fx, fy, nx, ny, -d - 0.3, -0.45, coursed_profile(-w / 2 + 0.1, w / 2 - 0.1, h - 0.05, 0.0, h + gh - 0.6, 7, lip=0.12))
    K.relief('stone', fx, fy, nx, ny, -0.1, 0.2, [(-w / 2, h - 0.25), (w / 2, h - 0.25), (w / 2, h + 0.05), (-w / 2, h + 0.05)])
    cols = (-w * 0.24, w * 0.24) if w > 6.2 else (0.0,)
    floors = max(1, int((h - 3.2) / 3.1))
    for u in cols:
        px, py = fx + tx * u, fy + ty * u
        K.opening('recess', px, py, 3.1, 2.1, floors * 3.1 + 0.4, nx, ny, 'pointed', 0.24)
        for f in range(floors):
            K.window(px, py, 3.5 + 3.1 * f, 1.15, 2.0, nx, ny, frame='white', glass='glass', sill=False, bars=True, depth=0.3)
    K.opening('door', fx + tx * cols[0], fy + ty * cols[0], 0.0, 1.2, 2.4, nx, ny, 'round', 0.3)
    if len(cols) > 1:
        K.window(fx + tx * cols[1], fy + ty * cols[1], 0.8, 1.6, 1.8, nx, ny, frame='white', glass='glass', sill=True, depth=0.3)
    K.window(fx, fy, h + gh * 0.28, 0.8, 1.4, nx, ny, shape='round', frame='white', glass='glass', sill=False, bars=False, depth=0.3)
    K.relief('stone', fx, fy, nx, ny, -0.1, 0.9, [(-0.15, h + gh * 0.62), (0.15, h + gh * 0.62), (0.15, h + gh * 0.62 + 0.3), (-0.15, h + gh * 0.62 + 0.3)])


def row(x0, x1, y, nx, ny, walls, depth=10.0, gap=None, z0=-0.2, along_y=False):
    """Houses side by side along a street or the water, from x0 to x1 (or y0 to y1 along_y)."""
    p = x0
    k = 0
    while p < x1 - 5.0:
        w = min(rng.uniform(6.0, 8.6), x1 - p)
        c = p + w / 2
        fx, fy = (y, c) if along_y else (c, y)
        bx, by = fx - nx * depth, fy - ny * depth
        if (gap is None or not gap[0] < c < gap[1]) and max(PL.r(fx, fy), PL.r(bx, by)) + w / 2 < PL.reach - 3.5:
            house(fx, fy, nx, ny, w - 0.25, depth, rng.uniform(10.0, 14.5), rng.uniform(6.0, 8.0), walls[k % len(walls)], roof='tile' if k % 3 else 'slate', z0=z0)
            k += 1
        p += w


row(-64.0, 64.0, CY1, 0.0, -1.0, ['brick', 'brickDark', 'guild0', 'brick', 'guild5', 'brickDark', 'guild3'], depth=10.0, gap=(-6.0, 6.0), z0=WL - 0.3)
row(-34.0, 34.0, 40.0, 0.0, -1.0, ['guild0', 'guild1', 'guild2', 'guild3', 'guild4', 'guild5', 'guild6'], depth=11.0)
row(4.0, 38.0, 34.0, -1.0, 0.0, ['guild2', 'brick', 'guild6', 'guild1', 'brickDark'], depth=11.0, along_y=True)
row(-2.0, 38.0, -46.0, -1.0, 0.0, ['brickDark', 'guild4', 'brick', 'guild0', 'guild2'], depth=11.0, along_y=True)

# the humped bridge over the canal where the houses part
BR = arch_outline((CY1 - CY0) / 2 + 1.5, 3.3, WL - 0.3, 4.3, steps=16)
bm = bmesh.new()
add_prism(bm, [bm.verts.new(PL.p(-4.0, (CY0 + CY1) / 2 - u, z)) for u, z in BR], [bm.verts.new(PL.p(4.0, (CY0 + CY1) / 2 - u, z)) for u, z in BR])
finish('bridgeArch', bm, M['bgBrick'], smooth_sides=False)
TOP = WL - 0.3 + 4.3
for sx in (-1, 1):                                                       # its stone parapets, and the steps up from the quays
    K.box('stone', sx * 4.0 - 0.35, CY0 - 1.5, sx * 4.0 + 0.35, CY1 + 1.5, TOP, TOP + 1.0)
    K.box('stone', sx * 4.0 - 0.45, CY0 - 1.5, sx * 4.0 + 0.45, CY1 + 1.5, TOP + 1.0, TOP + 1.15)
for y, s in ((CY0 - 1.5, -1), (CY1 + 1.5, 1)):
    for j in range(4):
        K.box('stone', -3.6, y + s * 0.6 * j, 3.6, y + s * 0.6 * (j + 1), -0.2, TOP - 0.65 * (j + 1))

# ------------------------------------------------------------------ the Cloth Hall round its courtyard
HALL = ((-22.0, -34.0, 22.0, -26.0), (-22.0, -26.0, -14.0, -14.0), (14.0, -26.0, 22.0, -14.0), (-22.0, -14.0, 22.0, -4.0))
for k, (x0, y0, x1, y1) in enumerate(HALL):
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('brick', x0, y0, x1, y1, -0.2, 12.0)
    K.band('stone', out, -0.2, 0.8, 0.2)
    K.string_course('stone', out, 6.0, out=0.2, h=0.3)
    K.band('stone', out, 11.6, 12.0, 0.35)
    if k == 0:
        K.prism_x('slate', x0 - 0.5, x1 + 0.5, coursed_profile(y0 - 0.5, y1 + 0.5, 11.95, (y0 + y1) / 2, 17.0, 9, lip=0.12))
        for j in range(10):
            x = x0 + (x1 - x0) * (j + 0.5) / 10
            K.window(x, y0, 1.6, 1.4, 2.6, 0.0, -1.0, frame='stone', glass='glass', depth=0.3)
            K.window(x, y0, 7.4, 1.4, 2.8, 0.0, -1.0, frame='stone', glass='glass', depth=0.3)
            if j % 2:
                K.dormer(x, y0 + 2.0, 13.4, 1.3, 1.6, 0.0, -1.0, wall='stone', roof='slate', glass='glass', out=1.6)
        K.portal(0.0, y0, 0.0, 3.0, 4.6, 0.0, -1.0, orders=2, shape='pointed', frame='stone', inner='brickDark', door='door', step=0.4)
    elif k in (1, 2):
        K.prism_y('slate', y0 + 0.5, y1 - 0.5, coursed_profile(x0 - 0.5, x1 + 0.5, 11.95, (x0 + x1) / 2, 16.5, 8, lip=0.12))
        for j in range(3):
            y = y0 + (y1 - y0) * (j + 0.5) / 3
            K.window(x0, y, 1.6, 1.4, 2.6, -1.0, 0.0, frame='stone', glass='glass', depth=0.3)
            K.window(x0, y, 7.4, 1.4, 2.8, -1.0, 0.0, frame='stone', glass='glass', depth=0.3)
    else:
        K.prism_x('slate', x0 - 0.5, x1 + 0.5, coursed_profile(y0 - 0.5, y1 + 0.5, 11.95, (y0 + y1) / 2, 17.0, 9, lip=0.12))
for x0, x1, nx in ((-22.0, -22.0, -1.0), (22.0, 22.0, 1.0)):                   # the ranges' stepped end gables
    K.stepped_gable('brick', x0, -34.5 if nx > 0 else -25.5, x1, -25.5 if nx > 0 else -34.5, 12.0, 5.0, steps=5, d0=-0.4, d1=0.15, coping='stone')
    K.stepped_gable('brick', x0, -14.5 if nx > 0 else -3.5, x1, -3.5 if nx > 0 else -14.5, 12.0, 5.0, steps=5, d0=-0.4, d1=0.15, coping='stone')

# ------------------------------------------------------------------ the Belfry: two square brick stages, corner turrets, clocks, the octagonal crown
BX, BY = 0.0, -6.0


def stage(k, z0, z1, hw):
    out = [(BX - hw, BY - hw), (BX + hw, BY - hw), (BX + hw, BY + hw), (BX - hw, BY + hw)]
    K.box('brick' if k == 0 else 'brickDark', BX - hw, BY - hw, BX + hw, BY + hw, z0, z1)
    K.string_course('stone', out, z1 - 0.4, out=0.45, h=0.8)
    K.string_course('stone', out, z0 + (z1 - z0) * 0.5, out=0.25, h=0.45)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
        fx, fy = BX + nx * hw, BY + ny * hw
        tx, ty = -ny, nx
        for u in (-hw * 0.5, 0.0, hw * 0.5):
            K.opening('recess', fx + tx * u, fy + ty * u, z0 + 2.0, hw * 0.36, (z1 - z0) - 4.0, nx, ny, 'pointed', 0.3)
        if k == 0:
            K.gothic_window(fx, fy, z0 + (z1 - z0) * 0.56, 2.4, 7.0, nx, ny, lights=2, frame='stone', glass='glass', depth=0.45)
        else:
            K.gothic_window(fx, fy, z0 + 4.0, 3.0, 8.5, nx, ny, lights=2, frame='stone', glass='dark', depth=0.45)
            clock_face(fx, fy, z0 + 14.6, nx, ny)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tx_, ty_ = BX + sx * (hw - 0.2), BY + sy * (hw - 0.2)
            cylinder(f'turret{k}{sx}{sy}', M['bgStone'], 1.15 * S, 4.4 * S, PL.p(tx_, ty_, z1 - 1.0), segs=16)
            lathe(f'turretCap{k}{sx}{sy}', M['bgSlate'], [(1.35 * S, 0.0), (0.9 * S, 1.2 * S), (0.0, 4.6 * S)], PL.p(tx_, ty_, z1 + 3.4), segs=16, smooth=True)
            lathe(f'turretBall{k}{sx}{sy}', M['gold'], [(0.0, 0.0), (0.25 * S, 0.2 * S), (0.0, 0.5 * S)], PL.p(tx_, ty_, z1 + 7.9), segs=8, smooth=True)
    K.merlons([(BX - hw - 0.3, BY - hw - 0.3), (BX + hw + 0.3, BY - hw - 0.3), (BX + hw + 0.3, BY + hw + 0.3), (BX - hw - 0.3, BY + hw + 0.3)], z1,
              closed=True, w=0.8, h=1.0, step=1.5, depth=0.45, role='stone')


def clock_face(x, y, z, nx, ny, r=1.9):
    n = Vector((nx, ny, 0))
    c = PL.p(x + nx * 0.3, y + ny * 0.3, z)
    q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'clockRing{x:.0f}{y:.0f}', M['gold'], (r + 0.3) * S, 0.12 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(c) @ q)
    cylinder(f'clock{x:.0f}{y:.0f}', M['bgSlate'], r * S, 0.2 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(c) @ q)
    tx, ty = -ny, nx
    bar(f'clockHandA{x:.0f}{y:.0f}', M['gold'], PL.p(x + nx * 0.55, y + ny * 0.55, z), PL.p(x + nx * 0.55 + tx * r * 0.6, y + ny * 0.55 + ty * r * 0.6, z + r * 0.3), 0.2 * S)
    bar(f'clockHandB{x:.0f}{y:.0f}', M['gold'], PL.p(x + nx * 0.55, y + ny * 0.55, z), PL.p(x + nx * 0.55, y + ny * 0.55, z + r * 0.85), 0.2 * S)


stage(0, -0.2, 32.0, 8.5)
stage(1, 32.0, 52.0, 7.6)
OR = 6.6                                                                # the octagon's radius
ORT = Matrix.Rotation(math.pi / 8, 4, 'Z')
lathe('octagon', M['bgStone'], [(OR * S, 0.0), (OR * S, 22.0 * S)], (0, 0, 0), segs=8, matrix=Matrix.Translation(PL.p(BX, BY, 52.0)) @ ORT)
for zz, hh, rr in ((52.0, 1.0, OR + 0.6), (62.6, 0.6, OR + 0.35), (73.4, 0.9, OR + 0.7)):
    lathe(f'octBand{zz:.0f}', M['bgStone'], [(rr * S, 0.0), (rr * S, hh * S), (0.0, hh * S)], (0, 0, 0), segs=8, matrix=Matrix.Translation(PL.p(BX, BY, zz)) @ ORT)
fa = OR * math.cos(math.pi / 8)                                         # the faces' distance from the middle
for j in range(8):
    a = 2 * math.pi * j / 8
    c, s_ = math.cos(a), math.sin(a)
    K.gothic_window(BX + fa * c, BY + fa * s_, 54.0, 2.8, 7.6, c, s_, lights=2, frame='stone', glass='dark', depth=0.5)
    K.gothic_window(BX + fa * c, BY + fa * s_, 64.2, 2.6, 7.2, c, s_, lights=2, frame='stone', glass='dark', depth=0.5)
    ca, sa = math.cos(a + math.pi / 8), math.sin(a + math.pi / 8)
    K.pinnacle(BX + (OR + 0.3) * ca, BY + (OR + 0.3) * sa, 74.3, 5.0, 0.9, shaft='stone', top='stone')
oct_pts = [(BX + (OR + 0.6) * math.cos(2 * math.pi * (j + 0.5) / 8), BY + (OR + 0.6) * math.sin(2 * math.pi * (j + 0.5) / 8)) for j in range(8)]
K.parapet(oct_pts, 74.3, closed=True, h=1.1, spacing=0.7, role='stone')
lathe('crownSpire', M['bgSlate'], [(3.2 * S, 0.0), (2.4 * S, 1.6 * S), (0.0, 8.0 * S)], PL.p(BX, BY, 74.3), segs=8, smooth=True)
lathe('crownBall', M['gold'], [(0.0, 0.0), (0.45 * S, 0.3 * S), (0.0, 0.8 * S)], PL.p(BX, BY, 82.2), segs=10, smooth=True)
K.blob('lion', BX, BY, 83.6, 0.6, 1.4)

# ------------------------------------------------------------------ the Markt: the statue of Breydel and De Coninck, limes, lamps, people
K.box('stone', -3.0, 18.0, 3.0, 24.0, -0.2, 0.6)
K.box('stone', -1.8, 19.2, 1.8, 22.8, 0.6, 4.2)
K.box('stone', -2.1, 18.9, 2.1, 23.1, 4.0, 4.4)
for u in (-0.7, 0.7):
    K.blob('bronze', u, 21.0, 5.6, 0.55, 2.2)
for k in range(-8, 9):
    x = 8.5 * k + 4.0
    y = CY0 - 6.0
    if PL.r(x, y) > PL.reach - 4.5 or abs(x) < 6.0:
        continue
    c = PL.p(x, y, 0.0)
    tree(f'lime{k}', c.x, c.y, h=7.6 * S, r=2.8 * S, mat='leaf', z=c.z)
    K.lamp(x + 4.2, CY0 - 1.6, h=3.8, role='iron')
for x, y in ((-28.0, 6.0), (28.0, 6.0), (-28.0, 30.0), (28.0, 30.0)):
    K.lamp(x, y, h=4.2, role='iron')
K.boat(-22.0, (CY0 + CY1) / 2, 0.0, length=13.0, hull='boat', cabin='white')
K.people([(-6.0, -64.0), (5.0, -66.0), (-14.0, -62.0), (18.0, -63.0), (-10.0, 12.0), (12.0, 20.0), (-20.0, 28.0), (6.0, 30.0), (20.0, 10.0), (-4.0, 8.0),
          (0.0, (CY0 + CY1) / 2, 2.6), (-24.0, (CY0 + CY1) / 2 + 0.6, WL + 0.9), (-20.0, (CY0 + CY1) / 2 - 0.6, WL + 0.9), (-17.5, (CY0 + CY1) / 2 + 0.5, WL + 0.9)],
         PL.people_scale(), seed=1240)
K.build({'brick': M['bgBrick'], 'brickDark': M['bgBrickDark'], 'recess': M['bgRecess'], 'stone': M['bgStone'], 'slate': M['bgSlate'], 'tile': M['bgTile'],
         'white': M['bgWhite'], 'glass': M['bgGlass'], 'door': M['bgDoor'], 'dark': M['bgDark'], 'quay': M['bgQuay'], 'iron': M['bgIron'],
         'lampGlass': M['bgLampGlass'], 'boat': M['bgBoat'], 'bronze': M['bgBronze'], 'lion': M['gold'],
         **{f'guild{k}': M[f'bgGuild{k}'] for k in range(len(GUILD))}})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bruges')
