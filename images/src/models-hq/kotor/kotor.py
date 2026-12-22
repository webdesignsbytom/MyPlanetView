# Kotor in the high-quality look (hq.py), laid out in metres (the mountain drawn lower and nearer): the
# walled old town in its triangle between the bay and St John's hill: the pale stone houses and their
# terracotta roofs packed along the lanes; the cathedral of St Tryphon with its two west towers and the
# rose window between them, St Nicholas with its two copper-green towers, the clock tower by the Sea
# Gate; the sea walls with the round Citadela bastion and the Škurda running past the north wall; then
# the walls climbing the bare grey mountainside on both sides to St John's fortress at the top, the
# zigzag path between them and the little church of Our Lady of Remedy half way up; the bay with its
# promenade, palms and boats.
# Run: blender -b --factory-startup -P kotor.py -- kotor-1024.png 1024 kotor.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1166)
M['ktBay'] = material('bokaBay', '#2c6f8f', 0.06, vary='#357d9c', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['ktStone'] = material('ktStone', '#d9d0bd', 0.85, vary='#cbc1ac', vary_scale=18, bump=0.25, bump_scale=150)
M['ktWall'] = material('ktWall', '#c9bea6', 0.85, vary='#b9ad93', vary_scale=18, bump=0.3, bump_scale=150)
M['ktRock'] = material('ktRock', '#6f7d45', 0.9, vary='#62703c', vary_scale=12, bump=0.5, bump_scale=60)
M['ktScrub'] = material('ktScrub', '#6f8048', 0.9, vary='#5f703d', vary_scale=12, bump=0.4, bump_scale=160)
M['ktPave'] = material('ktPave', '#e2dacb', 0.7, vary='#d5ccbb', vary_scale=30, bump=0.15, bump_scale=300)
M['ktPath'] = material('ktPath', '#b9b19f', 0.8, vary='#aca492', vary_scale=40)
M['ktCopper'] = material('ktCopper', '#6ea58e', 0.5, vary='#5f927c', vary_scale=10, metallic=0.2)
M['ktDark'] = material('ktDark', '#3b3530', 0.7)
M['ktShutter'] = material('ktShutter', '#5d4a37', 0.6)
M['ktPalm'] = material('ktPalm', '#4f8a3a', 0.8, vary='#437a31', vary_scale=14)
TILES = [banded(material(f'ktTiles{k}', c, 0.7, vary=c, vary_scale=12, bump=0.12, bump_scale=200), 'Z', 260.0, strength=0.25)
         for k, c in enumerate(('#c1653d', '#b5572f', '#cf7444', '#a9532f', '#c4704a'))]
STONES = [material(f'ktHouse{k}', c, 0.85, vary=c, vary_scale=20, bump=0.2, bump_scale=150) for k, c in enumerate(('#e0d7c4', '#d4c9b3', '#e8dfcc', '#cdbfa5'))]

S = 0.0062              # metres to the tile's units
CX0, CY0 = 100.0, 5.0
SEA = G + 0.002
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def to_m(xs, ys):
    return xs / S + CX0, ys / S + CY0


def height_rock(mat, colour, z0, z1):
    """Turns the scrub into bare grey rock with height, patchy and uneven where they meet."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    low = bsdf.inputs['Base Color'].links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], sep.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 9.0
    tex.inputs['Detail'].default_value = 4.0
    l.new(geo.outputs['Position'], tex.inputs['Vector'])
    wob = n.new('ShaderNodeMath')
    wob.operation = 'MULTIPLY_ADD'
    l.new(tex.outputs['Fac'], wob.inputs[0])
    wob.inputs[1].default_value = 0.25
    l.new(sep.outputs['Z'], wob.inputs[2])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = z0 + 0.125
    mr.inputs['From Max'].default_value = z1 + 0.125
    l.new(wob.outputs[0], mr.inputs['Value'])
    rock = n.new('ShaderNodeTexNoise')
    rock.inputs['Scale'].default_value = 40.0
    l.new(geo.outputs['Position'], rock.inputs['Vector'])
    shade = n.new('ShaderNodeMix')
    shade.data_type = 'RGBA'
    l.new(rock.outputs['Fac'], shade.inputs['Factor'])
    shade.inputs[6].default_value = lin(colour)
    shade.inputs[7].default_value = lin('#696459')
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(mr.outputs['Result'], mix.inputs['Factor'])
    l.new(low, mix.inputs[6])
    l.new(shade.outputs[2], mix.inputs[7])
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


TOWN = [(0.0, -140.0), (0.0, 148.0), (160.0, 122.0), (192.0, 30.0), (150.0, -112.0)]
EDGES = list(zip(TOWN, TOWN[1:] + TOWN[:1]))


def outside(px, py):
    inside = False
    best = 1e9
    for (ax, ay), (bx, by) in EDGES:
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            inside = not inside
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return -best if inside else best


SUMMIT = (268.0, 12.0)
TOWN_Z = 2.4


def shore(y):
    return -16.0 + 5.0 * math.sin(y / 70.0) - 0.002 * max(0.0, abs(y) - 160.0) ** 2


def river(x, y):
    """The Škurda along the north wall: how far into its channel (1 in the middle)."""
    yc = 160.0 + 0.04 * x
    return smooth((7.0 - abs(y - yc)) / 3.0) * smooth((150.0 - x) / 10.0)


def mountain(x, y):
    foot = 150.0 - 0.45 * max(0.0, abs(y - 5.0) - 120.0)
    h = 112.0 * smooth((x - foot) / 150.0) ** 1.15
    sx, sy = SUMMIT
    h += 26.0 * math.exp(-((x - sx) ** 2 + (y - sy) ** 2) / 50.0 ** 2)
    h += (7.0 * math.sin(0.045 * x + 0.03 * y) + 5.0 * math.sin(0.08 * y - 0.02 * x) + 2.5 * math.sin(0.17 * x + 0.13 * y)) * smooth((x - foot - 15.0) / 40.0)
    return max(0.0, h)


def Hm(x, y):
    d = x - shore(y)
    if d <= 0.0:
        return 0.0
    if outside(x, y) <= 0.0:
        return TOWN_Z
    land = TOWN_Z * smooth(d / 4.0)
    h = max(land, mountain(x, y))
    return h * (1.0 - river(x, y)) if x < 160.0 else h


def Hs(xs, ys):
    r = math.hypot(xs, ys)
    rim = smooth((PLINTH_R * 0.995 - r) / 0.16)
    return Hm(*to_m(xs, ys)) * S * rim


def pick(z, nz, xs, ys):
    x, y = to_m(xs, ys)
    zm = z / S
    if zm < 0.4:
        return 0
    if outside(x, y) <= 2.0:
        return 3
    return 1


height_rock(M['ktRock'], '#878175', G + 26.0 * S, G + 60.0 * S)
WATER_TOP = SEA - G + 0.004                           # the bay's surface over the base


def bay_pick(z, nz, xs, ys):
    """The bay only where the bay is; the land easing down at the edge stays scrub, never water."""
    if Hm(*to_m(xs, ys)) < 0.4:
        return 0
    if z <= WATER_TOP + 0.0005:
        return 2
    return pick(z, nz, xs, ys)


ground = ground_tile(lambda xs, ys: max(Hs(xs, ys), WATER_TOP), [M['ktBay'], M['ktRock'], M['ktScrub'], M['ktPave']], bay_pick, rings=340, segs=960)


def GZ(x, y):
    xs, ys = (x - CX0) * S, (y - CY0) * S
    return Hs(xs, ys) / S


BEFORE = set(bpy.data.objects)
WALLBM, MERLONS = bmesh.new(), bmesh.new()


def wall_line(pts, thick=3.0, height=7.0, step=6.0, sea=False):
    """A wall following the ground along a polyline, crenellated."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(L / step))
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = -uy * thick / 2, ux * thick / 2
        for j in range(n):
            x0, y0 = ax + (bx - ax) * j / n, ay + (by - ay) * j / n
            x1, y1 = ax + (bx - ax) * (j + 1) / n + ux * 0.3, ay + (by - ay) * (j + 1) / n + uy * 0.3
            g0, g1 = GZ(x0, y0), GZ(x1, y1)
            b0, b1 = (-1.0, -1.0) if sea else (min(g0, g1) - 3.0, min(g0, g1) - 3.0)
            t0, t1 = max(g0, TOWN_Z) + height, max(g1, TOWN_Z) + height
            quad = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
            tops = [t0, t1, t1, t0]
            bots = [b0, b1, b1, b0]
            add_prism(WALLBM, [WALLBM.verts.new(P(qx, qy, bz)) for (qx, qy), bz in zip(quad, bots)],
                      [WALLBM.verts.new(P(qx, qy, tz)) for (qx, qy), tz in zip(quad, tops)])
            if j % 2 == 0:
                mx, my = (x0 + x1) / 2 - nx * 0.6, (y0 + y1) / 2 - ny * 0.6
                mz = (t0 + t1) / 2
                bmesh.ops.create_cube(MERLONS, size=1.0, matrix=Matrix.Translation(P(mx, my, mz + 0.8)) @ Matrix.Rotation(math.atan2(uy, ux), 4, 'Z') @ Matrix.Diagonal((2.2 * S, 0.9 * S, 1.6 * S, 1)))


def round_tower(name, x, y, r, h, base=None):
    z0 = -1.0 if base is None else base
    top = max(GZ(x, y), TOWN_Z) + h
    cylinder(name, M['ktWall'], r * S, (top - z0) * S, P(x, y, z0), segs=32)
    n = int(2 * math.pi * r / 3.0)
    for k in range(n):
        a = 2 * math.pi * k / n
        bmesh.ops.create_cube(MERLONS, size=1.0, matrix=Matrix.Translation(P(x + (r - 0.5) * math.cos(a), y + (r - 0.5) * math.sin(a), top + 0.8)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.9 * S, 1.6 * S, 1.6 * S, 1)))


# ------------------------------------------------------------------ the town walls, then the walls up the mountain
wall_line([(0.0, -140.0), (0.0, 148.0)], thick=4.0, height=8.0, sea=True)
wall_line([(0.0, 148.0), (160.0, 122.0)], thick=3.5, height=8.0, sea=True)
wall_line([(0.0, -140.0), (150.0, -112.0)], thick=3.5, height=7.0)
NORTH = [(160.0, 122.0), (190.0, 124.0), (214.0, 102.0), (236.0, 80.0), (252.0, 52.0), (262.0, 30.0)]
SOUTH = [(150.0, -112.0), (180.0, -98.0), (206.0, -74.0), (228.0, -50.0), (246.0, -26.0), (260.0, -4.0)]
wall_line(NORTH, thick=3.2, height=5.0, step=5.0)
wall_line(SOUTH, thick=3.2, height=5.0, step=5.0)
round_tower('citadela', 4.0, 146.0, 15.0, 9.0)
round_tower('kampana', 3.0, -138.0, 9.0, 10.0)
for k, (x, y) in enumerate(NORTH[1:-1] + SOUTH[1:-1]):
    box(f'wallTower{k}', M['ktWall'], P(x, y, (GZ(x, y) + 3.0) * 0.5 + 0.0), (6.0 * S, 6.0 * S, (GZ(x, y) + 9.0) * S), bevel=0.0004)
# St John's fortress on the summit
sx, sy = SUMMIT
FORT = [(sx - 22.0, sy - 20.0), (sx + 14.0, sy - 26.0), (sx + 26.0, sy + 4.0), (sx + 8.0, sy + 28.0), (sx - 20.0, sy + 22.0)]
wall_line(FORT + FORT[:1], thick=3.5, height=7.0, step=4.0)
fz = GZ(sx, sy)
box('keep', M['ktWall'], P(sx + 2.0, sy + 2.0, fz + 3.0), (14.0 * S, 12.0 * S, 16.0 * S), bevel=0.0004)
cylinder('flagpole', M['steel'], 0.25 * S, 9.0 * S, P(sx + 2.0, sy + 2.0, fz + 11.0), segs=8)
box('flag', M['red'], P(sx + 3.8, sy + 2.0, fz + 18.6), (3.6 * S, 0.2 * S, 2.2 * S), bevel=0.0)
finish('walls', WALLBM, M['ktWall'], smooth_sides=False)

# Our Lady of Remedy, half way up, and the zigzag path between the walls
cx, cy = 200.0, -28.0
cz = GZ(cx, cy) - 2.0
box('remedy', M['whiteStone'], P(cx, cy, cz + 5.0), (8.0 * S, 12.0 * S, 14.0 * S), bevel=0.0004)
gable_roof('remedyRoof', TILES[1], P(cx - 4.5, 0, 0).x, P(cx + 4.5, 0, 0).x, P(0, cy - 6.5, 0).y, P(0, cy + 6.5, 0).y, G + (cz + 12.0) * S, 3.0 * S, over=0.2 * S, along='y')
PATH = [(168.0, 10.0)]
for k in range(17):
    x = 176.0 + k * 4.6
    half = 32.0 - k * 1.3
    PATH.append((x, (half if k % 2 else -half) + 4.0))
PATH.append((sx - 20.0, sy))
pb = bmesh.new()
for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / 4.0))
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = -uy * 0.6, ux * 0.6
    for j in range(n):
        x0, y0 = ax + (bx - ax) * j / n, ay + (by - ay) * j / n
        x1, y1 = ax + (bx - ax) * (j + 1) / n, ay + (by - ay) * (j + 1) / n
        quad = [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)]
        zs = [GZ(qx, qy) for qx, qy in quad]
        add_prism(pb, [pb.verts.new(P(qx, qy, z - 0.8)) for (qx, qy), z in zip(quad, zs)], [pb.verts.new(P(qx, qy, z + 0.5)) for (qx, qy), z in zip(quad, zs)])
finish('ladder', pb, M['ktPath'], smooth_sides=False)

# ------------------------------------------------------------------ the old town: houses along the lanes, squares, churches
CATH = (96.0, -46.0)
NICK = (118.0, 72.0)
CLOCK = (22.0, 12.0)
OPEN = [(CATH[0] - 34.0, CATH[1] - 14.0, CATH[0] + 16.0, CATH[1] + 14.0),        # the cathedral and its square
        (6.0, -6.0, 44.0, 32.0),                                                   # the Square of Arms
        (NICK[0] - 26.0, NICK[1] - 12.0, NICK[0] + 14.0, NICK[1] + 12.0),
        (60.0, 20.0, 78.0, 36.0)]
HOUSES = {k: bmesh.new() for k in range(len(STONES))}
ROOFB = [bmesh.new() for _ in TILES]
WIN = []
for gx in range(0, 24):
    for gy in range(-18, 18):
        if (gx + (gy // 5)) % 4 == 3 or (gy + (gx // 4)) % 5 == 2 or rng.random() < 0.06:
            continue
        x, y = 8.0 + gx * 8.2 + rng.uniform(-1.2, 1.2), gy * 8.2 + rng.uniform(-1.2, 1.2)
        if outside(x, y) > -7.0:
            continue
        if any(x0 - 3 < x < x1 + 3 and y0 - 3 < y < y1 + 3 for x0, y0, x1, y1 in OPEN):
            continue
        w, d, h = rng.uniform(6.6, 8.4), rng.uniform(6.6, 8.4), rng.uniform(9.0, 16.0)
        k = rng.randrange(len(STONES))
        b = HOUSES[k]
        add_prism(b, [b.verts.new(P(x + u * w / 2, y + v * d / 2, 0.0)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [b.verts.new(P(x + u * w / 2, y + v * d / 2, TOWN_Z + h)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        rb = ROOFB[rng.randrange(len(TILES))]
        top = G + (TOWN_Z + h) * S
        cx_, cy_ = P(x, y, 0).x, P(x, y, 0).y
        hw, hd, rise = (w / 2 + 0.4) * S, (d / 2 + 0.4) * S, 2.6 * S
        if rng.random() < 0.5:
            v_ = [rb.verts.new(p) for p in ((cx_ - hw, cy_ - hd, top), (cx_ + hw, cy_ - hd, top), (cx_ + hw, cy_ + hd, top), (cx_ - hw, cy_ + hd, top), (cx_, cy_, top + rise))]
            for f in ((v_[0], v_[1], v_[4]), (v_[1], v_[2], v_[4]), (v_[2], v_[3], v_[4]), (v_[3], v_[0], v_[4]), (v_[3], v_[2], v_[1], v_[0])):
                rb.faces.new(f)
        else:
            v_ = [rb.verts.new(p) for p in ((cx_ - hw, cy_ - hd, top), (cx_ + hw, cy_ - hd, top), (cx_ + hw, cy_ + hd, top), (cx_ - hw, cy_ + hd, top),
                                            (cx_ - hw, cy_, top + rise), (cx_ + hw, cy_, top + rise))]
            for f in ((v_[0], v_[1], v_[5], v_[4]), (v_[3], v_[4], v_[5], v_[2]), (v_[0], v_[4], v_[3]), (v_[1], v_[2], v_[5]), (v_[3], v_[2], v_[1], v_[0])):
                rb.faces.new(f)
        for z in (TOWN_Z + 3.0, TOWN_Z + 6.0, TOWN_Z + 9.0):
            if z + 2.0 < TOWN_Z + h:
                for u in (-0.25, 0.25):
                    q = P(x - w / 2, y + u * d, z)
                    WIN.append((q.x, q.y, q.z, 0.9 * S, 1.5 * S, (-1, 0), 'rect'))
                    q = P(x + u * w, y - d / 2, z)
                    WIN.append((q.x, q.y, q.z, 0.9 * S, 1.5 * S, (0, -1), 'rect'))
for k, b in HOUSES.items():
    finish(f'houses{k}', b, STONES[k], smooth_sides=False)
for k, rb in enumerate(ROOFB):
    finish(f'roofs{k}', rb, TILES[k], smooth_sides=False)
windows('houseWindows', M['ktShutter'], WIN, depth=0.3 * S)

# St Tryphon: the nave, the two west towers and the rose window between them
cx, cy = CATH
box('nave', M['ktStone'], P(cx + 8.0, cy, TOWN_Z + 8.0), (34.0 * S, 18.0 * S, 18.0 * S), bevel=0.0003)
gable_roof('naveRoof', TILES[0], P(cx - 9.0, 0, 0).x, P(cx + 25.0, 0, 0).x, P(0, cy - 9.4, 0).y, P(0, cy + 9.4, 0).y, G + (TOWN_Z + 17.0) * S, 5.0 * S, over=0.2 * S, along='x')
box('westfront', M['ktStone'], P(cx - 9.0, cy, TOWN_Z + 9.0), (4.0 * S, 12.0 * S, 18.0 * S), bevel=0.0003)
for s_ in (-1, 1):
    ty = cy + s_ * 9.0
    box(f'cathTower{s_}', M['ktStone'], P(cx - 9.0, ty, TOWN_Z + 15.0), (7.0 * S, 7.0 * S, 30.0 * S), bevel=0.0003)
    pyramid(f'cathSpire{s_}', M['ktStone'], P(cx - 9.0, ty, 0).x, P(cx - 9.0, ty, 0).y, G + (TOWN_Z + 30.0) * S, 6.0 * S, 5.0 * S)
    windows(f'cathBelfry{s_}', M['ktDark'], [(*P(cx - 12.6, ty, 0).to_tuple()[:2], G + (TOWN_Z + 22.0) * S, 1.6 * S, 4.2 * S, (-1, 0), 'round'),
                                              (*P(cx - 9.0, ty - 3.6, 0).to_tuple()[:2], G + (TOWN_Z + 22.0) * S, 1.6 * S, 4.2 * S, (0, -1), 'round')], depth=0.3 * S)
cylinder('rose', M['ktDark'], 2.0 * S, 0.4 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(P(cx - 11.1, cy, TOWN_Z + 12.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
cylinder('roseRim', M['whiteStone'], 2.6 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(P(cx - 11.05, cy, TOWN_Z + 12.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
windows('cathDoor', M['door'], [(*P(cx - 11.05, cy, 0).to_tuple()[:2], G + TOWN_Z * S, 3.0 * S, 6.0 * S, (-1, 0), 'round')], depth=0.3 * S)
# St Nicholas: a plain nave and two towers with green pyramid tops
cx, cy = NICK
box('nickNave', M['ktStone'], P(cx + 4.0, cy, TOWN_Z + 7.0), (24.0 * S, 13.0 * S, 14.0 * S), bevel=0.0003)
gable_roof('nickRoof', TILES[2], P(cx - 8.0, 0, 0).x, P(cx + 16.0, 0, 0).x, P(0, cy - 6.9, 0).y, P(0, cy + 6.9, 0).y, G + (TOWN_Z + 14.0) * S, 4.0 * S, over=0.2 * S, along='x')
cylinder('nickDome', M['ktCopper'], 4.0 * S, 3.5 * S, P(cx + 6.0, cy, TOWN_Z + 17.0), segs=24, r2=1.0 * S)
for s_ in (-1, 1):
    ty = cy + s_ * 5.0
    box(f'nickTower{s_}', M['ktStone'], P(cx - 8.5, ty, TOWN_Z + 11.0), (5.0 * S, 5.0 * S, 22.0 * S), bevel=0.0003)
    pyramid(f'nickTop{s_}', M['ktCopper'], P(cx - 8.5, ty, 0).x, P(cx - 8.5, ty, 0).y, G + (TOWN_Z + 22.0) * S, 5.4 * S, 6.0 * S)
# the clock tower on the Square of Arms, and the Sea Gate
cx, cy = CLOCK
box('clockTower', M['ktStone'], P(cx + 18.0, cy + 18.0, TOWN_Z + 8.0), (6.0 * S, 6.0 * S, 16.0 * S), bevel=0.0003)
pyramid('clockTop', TILES[3], P(cx + 18.0, cy + 18.0, 0).x, P(cx + 18.0, cy + 18.0, 0).y, G + (TOWN_Z + 16.0) * S, 6.6 * S, 3.0 * S)
cylinder('clockFace', M['white'], 1.4 * S, 0.3 * S, (0, 0, 0), segs=20, matrix=Matrix.Translation(P(cx + 14.9, cy + 18.0, TOWN_Z + 12.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
box('seaGate', M['ktWall'], P(-1.0, 12.0, 5.5), (6.0 * S, 14.0 * S, 13.0 * S), bevel=0.0003)
windows('seaGateArch', M['ktDark'], [(*P(-4.05, 12.0, 0).to_tuple()[:2], G + TOWN_Z * S, 4.0 * S, 6.0 * S, (-1, 0), 'round')], depth=0.3 * S)
finish('merlons', MERLONS, M['ktWall'], smooth_sides=False)

# ------------------------------------------------------------------ the promenade, palms, boats, people
slab('riva', M['ktPave'], [P(x, y, 0).to_2d() for x, y in ((-14.0, -150.0), (-1.0, -150.0), (-1.0, 152.0), (-14.0, 160.0))], G - 0.002, G + (TOWN_Z + 0.2) * S, margin=0.06)
FRONDS = []
for k, y in enumerate(range(-130, 150, 22)):
    x = -8.0
    cylinder(f'palm{k}', M['trunk'], 0.35 * S, 8.0 * S, P(x, y, TOWN_Z), segs=8, r2=0.25 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7
        q = P(x + 2.0 * math.cos(a), y + 2.0 * math.sin(a), TOWN_Z + 8.2)
        FRONDS.append(((q.x, q.y, q.z), 1.9 * S, 0.35))
blob_cloud('fronds', M['ktPalm'], FRONDS, subdivisions=2)
HULLS = ('white', 'blue', 'red', 'white', 'yellow', 'white')
for k, (x, y, a, L) in enumerate(((-26.0, 30.0, 10, 9.0), (-34.0, -10.0, -20, 12.0), (-30.0, 70.0, 30, 8.0), (-48.0, -60.0, 5, 14.0), (-70.0, 40.0, 70, 10.0), (-90.0, -100.0, -30, 9.0))):
    if math.hypot(x - CX0, y - CY0) > RC - 10.0:
        continue
    m = Matrix.Translation(P(x, y, -0.4)) @ Matrix.Rotation(math.radians(a + 90), 4, 'Z')
    lathe(f'boat{k}', M[HULLS[k]], [(0.0, 0.0), (0.5 * S, 0.3 * S), (1.0 * S, 1.3 * S), (1.05 * S, 1.8 * S)], (0, 0, 0), segs=24, matrix=m, sx=L / 2, sy=1.4, smooth=True)
    box_m(f'cabin{k}', M['white'], m @ Matrix.Translation((0, 0, 2.4 * S)), (L * 0.3 * S, 1.8 * S, 1.4 * S))
# gardens and trees on the low ground outside the walls
LEAF = []
for k in range(260):
    x, y = rng.uniform(0.0, 200.0), rng.uniform(-240.0, 240.0)
    if outside(x, y) < 10.0 or river(x, y) > 0.05 or math.hypot(x - CX0, y - CY0) > RC - 8.0 or GZ(x, y) > 26.0 or x < shore(y) + 6.0:
        continue
    q = P(x, y, GZ(x, y) + 3.0)
    LEAF.append(((q.x, q.y, q.z), rng.uniform(2.4, 3.6) * S, 0.85))
blob_cloud('trees', M['leafDark'], LEAF, subdivisions=2)
shrubs = [((p.x, p.y, p.z + 0.8 * S), rng.uniform(1.2, 2.2) * S, 0.7)
          for p in scatter_on(ground, 6000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: m == 1 and G + 30.0 * S < p.z < G + 125.0 * S and math.hypot(p.x, p.y) < 1.42 and outside(*to_m(p.x, p.y)) > 6.0, seed=5)]
blob_cloud('shrubs', material('ktShrub', '#5c6b38', 0.9, vary='#4f5d30', vary_scale=20, bump=0.4, bump_scale=90), shrubs, subdivisions=1)
SC = 1.75 * S / 0.075 * 1.5
for k in range(10):
    y = rng.uniform(-130.0, 140.0)
    q = P(rng.uniform(-12.0, -3.0), y, TOWN_Z)
    person(f'walker{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(45.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE | {ground}:
    ob.matrix_world = R @ ob.matrix_world
for ob in bpy.data.objects:
    if ob.name.startswith('bay'):
        ob.matrix_world = R @ ob.matrix_world
render('kotor')
