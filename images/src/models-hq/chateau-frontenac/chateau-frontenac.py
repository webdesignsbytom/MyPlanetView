# The Château Frontenac, Québec, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen
# from the St Lawrence. On Cap Diamant's clifftop the château-style hotel of 1893-1924: its wings of orange-red brick
# over a rusticated basement of grey stone, string courses, quoins, stone window surrounds with mullions, transoms,
# sills and hood moulds, machicolated cornices; the steep copper roofs with their hips rolled, ridge crestings,
# finials, two tiers of dormers and tall chimneys; the great round tower at the south-west corner and the round tower
# at the south-east, the bartizans corbelled out at the corners, all under conical copper roofs with finials, small
# dormers in the great tower's; the central pavilion with its arched doorway; the central tower rising behind under
# its tall copper roof, a bartizan at each corner. Dufferin Terrace before it: the boardwalk on its stone retaining
# wall, the cast-iron railing along the cliff's edge, the green-roofed kiosks on their white columns, lamps, benches,
# the Champlain monument, the stair down at its west end, people. Below, Cap Diamant's cliff of grey shale, its hard
# beds standing out as ledges between faces, talus at its foot, dying away inside the rim; the Petit-Champlain
# quarter's stone houses with steep roofs, firewalls, chimneys and dormers among clumps of trees; the quay and its
# promenade; the St Lawrence with the Québec-Lévis ferry and its wake.
# Run: blender -b --factory-startup -P chateau-frontenac.py -- chateau-frontenac-1024.png 1024 chateau-frontenac.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
PL = Plan(0.018, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1893)
UID = [0]


def nm(prefix):
    UID[0] += 1
    return f'{prefix}{UID[0]}'


# ------------------------------------------------------------------ the plan, in metres (x along the river, y inland; the St Lawrence to the south)
CLIFF_H = 0.34                                       # Cap Diamant's height, in the tile's units
Z0 = 1.12 * CLIFF_H / S + 0.6                        # the clifftop where the château stands, a little over the rock's brink
DECK = Z0 + 0.9                                      # Dufferin Terrace's boards
SEA = -0.6                                           # the river under the turf's top
YQ = -58.5                                           # the quay's face
QX = 48.0                                            # the quay's half length
CLIFF = [(-1.48, -0.3), (-1.05, -0.47), (-0.35, -0.47), (0.35, -0.47), (0.9, -0.47), (1.48, -0.3)]
TX_W, TX_E, TY_F, TY_B = -58.0, 47.5, -26.6, -10.9  # the terrace
STAIR = (-20.5, -15.5)                               # the stair down from the terrace's west end

# the château's wings: x0, y0, x1, y1, the walls' height and the roof's rise
FRONT = (-30.0, -11.0, 26.0, 3.0, 24.0, 13.0)
WEST = (-46.0, -11.0, -30.0, 34.0, 22.0, 13.0)
EAST = (26.0, -9.0, 40.0, 26.0, 23.0, 12.0)
BACK = (-30.0, 20.0, 26.0, 34.0, 20.0, 12.0)
PAV = (-9.0, -13.0, 5.0, 1.0, 28.0, 18.0)            # the central pavilion on the terrace front
TWR = (-10.0, 6.0, 8.0, 22.0)                        # the central tower
ZTW, TRISE = 50.0, 22.0
FOOT = [(-46.0, -11.0), (-9.0, -11.0), (-9.0, -13.0), (5.0, -13.0), (5.0, -11.0), (26.0, -11.0), (26.0, -9.0), (40.0, -9.0),
        (40.0, 26.0), (26.0, 26.0), (26.0, 34.0), (-46.0, 34.0)]
# round towers: centre, radius, the walls' top, the cone's rise, the arc (degrees) with windows
ROUNDS = [(-46.0, -11.0, 6.5, 28.0, 17.0, (165.0, 330.0)), (40.0, -9.0, 4.6, 27.0, 13.0, (200.0, 340.0))]
# bartizans: centre, radius, where the corbelling ends, the walls' top, the cone's rise
BARTS = [(-30.0, -11.7, 1.9, 12.0, 27.0, 8.0), (26.0, -11.7, 1.9, 12.0, 27.0, 8.0), (-9.0, -13.0, 1.5, 17.0, 30.5, 7.0),
         (5.0, -13.0, 1.5, 17.0, 30.5, 7.0)] + [(x, y, 2.2, 42.0, 52.5, 9.5) for x, y in ((-10.0, 6.0), (8.0, 6.0), (-10.0, 22.0), (8.0, 22.0))]
OBST = [(x, y, r, -9.0) for x, y, r, _, _, _ in ROUNDS] + [(x, y, r, zb - 2.6) for x, y, r, zb, _, _ in BARTS]
KIOSKS = [-48.0, -30.0, -14.0, 12.0, 30.0]
KY = -22.4
HOUSES = [(-50.0, -42.0, -53.0, 7.5, 8.0, 'hWallA', 'roofR', True), (-42.0, -34.5, -52.6, 7.0, 9.2, 'hWallB', 'roofK', False),
          (-34.5, -26.0, -53.3, 7.8, 7.6, 'hWallC', 'roofG', False), (-10.0, -1.0, -52.8, 7.5, 9.0, 'hWallD', 'roofS', True),
          (-1.0, 7.5, -53.2, 7.2, 7.8, 'hWallA', 'roofR', False), (7.5, 16.0, -52.7, 7.6, 8.6, 'hWallB', 'roofG', False),
          (30.0, 38.5, -53.0, 7.4, 8.4, 'hWallC', 'roofK', True), (38.5, 47.0, -52.5, 7.8, 9.4, 'hWallD', 'roofR', False)]
FERRY = (-4.0, -70.5, 0.05)


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the ground
def ground_m(xm, ym):
    """The river; its bank under the quay (a shingle slope past the quay's ends); the lower town rising gently to the
    cliff's foot, back down to the turf's top at the rim. The cliff adds itself."""
    bw = 0.5 + 2.5 * sst(QX - 3.0, QX + 1.0, abs(xm))
    if ym < YQ - bw:
        return SEA
    land_h = 0.6 + 0.8 * sst(-54.0, -36.0, ym) * (1.0 - sst(-33.0, -27.0, ym)) + 0.25 * scenery._nz(xm * 0.06, ym * 0.06, 1.7) * sst(-56.0, -50.0, ym)
    land_h *= 1.0 - sst(PL.reach - 9.0, PL.reach - 1.0, math.hypot(xm, ym))
    return SEA + (land_h - SEA) * sst(YQ - bw, YQ + bw, ym)


def flat_w(xm, ym, r):
    """How far the ground is levelled to the clifftop: under the terrace (from just inside its wall) and round the
    château, fading out towards the rim and away from the terrace's ends."""
    if TX_W + 0.5 < xm < TX_E - 0.5 and TY_F + 0.3 < ym < TY_B + 2.0:
        return 1.0
    return (sst(-66.0, -58.0, xm) * (1.0 - sst(49.0, 56.0, xm)) * sst(-22.0, -17.0, ym) * (1.0 - sst(48.0, 58.0, ym))
            * (1.0 - sst(1.02, 1.16, r)))


class Site:
    """Levels the clifftop for the terrace and the château; lays the river, the bank, the quay's promenade and the
    walks round the château and down from the terrace's stair."""
    order = 1

    def __init__(self, land_):
        self.sea = land_.mat(material('cfRiver', '#3b6f8e', 0.08, vary='#467b98', vary_scale=1.0 / (8.0 * S), bump=0.04, bump_scale=1.0 / (0.9 * S), coat=0.8))
        self.flags = land_.mat(ashlar('cfFlags', '#bdb6a6', '#958f82', '#b3ac9c', 1.2, 1.2, S))
        self.shingle = land_.mat(material('cfShingle', '#9a9286', 0.9, vary='#8a8377', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.15 * S)))

    def shape(self, x, y, z):
        w = flat_w(x / S, y / S, math.hypot(x, y))
        return z + (Z0 * S - z) * w

    def pick(self, z, nzv, x, y):
        xm, ym = x / S, y / S
        if ym < YQ - 0.4 and abs(xm) < QX - 1.0:
            return self.sea
        bw = 0.5 + 2.5 * sst(QX - 3.0, QX + 1.0, abs(xm))
        if math.hypot(x, y) > scenery.RIM_IN:
            return self.sea if ym < YQ else None
        if ym < YQ - bw + 0.2:
            return self.sea
        edge = PL.reach - 3.5 + 0.8 * scenery._nz(x * 3.0, y * 3.0, 1.3)
        if ym < YQ + bw - 0.2 and abs(xm) > QX - 1.0:
            return self.shingle if PL.r(xm, ym) < edge + 2.0 else None
        if PL.r(xm, ym) > edge:
            return None
        if ym < -53.4:
            return self.flags
        if -49.5 < xm < 43.5 and -11.0 < ym < 37.5:
            return self.flags
        if xm < TX_W and STAIR[0] - 0.3 < ym < STAIR[1] + 0.3 and xm > -74.0 + 3.0 * scenery._nz(x * 3.0, y * 3.0, 4.1):
            return self.flags
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the water, the flags and the shingle are their colours."""


land = Land(base=lambda x, y: ground_m(x / S, y / S) * S, grass=('#6f9a43', '#79a34a'))
ROCK = cliff(land, CLIFF, height=CLIFF_H, seed=1608, colours=('#77746c', '#86827a', '#6c6963', '#7f7b72'), talus='#8b877d', fade=0.15, back=None)
land.add(Site(land))
land.build(rings=320, segs=1000)
K = Kit(PL)


def zg(xm, ym):
    """The finished ground's height in metres."""
    return land.z(*PL.xy(xm, ym)) / S


# ------------------------------------------------------------------ materials
MATS = {
    'brick': cavity(material('cfBrick', '#a65a3d', 0.85, vary='#985136', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.12 * S)), 0.02, 0.55),
    'stone': cavity(ashlar('cfStone', '#cfc6b3', '#a9a191', '#c6bdaa', 1.2, 0.55, S), 0.02, 0.55),
    'copper': cavity(banded(material('cfCopper', '#6ea897', 0.5, vary='#62998a', vary_scale=1.0 / (1.5 * S), metallic=0.2), 'Z', 1.0 / (0.45 * S), strength=0.22), 0.02, 0.5),
    'iron': material('cfIron', '#29312d', 0.45, metallic=0.6),
    'glass': material('cfGlass', '#2c3640', 0.22),
    'door': material('cfDoor', '#5c3a24', 0.55, vary='#4f321f', vary_scale=1.0 / (0.3 * S)),
    'deck': material('cfDeck', '#a88b69', 0.8, vary='#9a7e5e', vary_scale=1.0 / (1.0 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)),
    'white': cavity(material('cfWhite', '#f1eee6', 0.6), 0.015, 0.6),
    'quay': cavity(ashlar('cfQuay', '#a29b8e', '#857f74', '#9a9386', 1.4, 0.7, S), 0.02, 0.55),
    'bronze': material('cfBronze', '#4f5d4f', 0.45, metallic=0.6),
    'lampGlass': material('cfLampGlass', '#f5edcf', 0.3),
    'bench': material('cfBench', '#5d4a33', 0.7),
    'hWallA': cavity(rubble('cfHouseA', '#b9ae9a', '#968c7a', 0.9, 0.5, S), 0.02, 0.55),
    'hWallB': cavity(material('cfHouseB', '#ebe0c8', 0.85, vary='#e2d6bc', vary_scale=1.0 / (1.5 * S)), 0.02, 0.55),
    'hWallC': cavity(ashlar('cfHouseC', '#cdb990', '#a8987a', '#c4b088', 1.0, 0.5, S), 0.02, 0.55),
    'hWallD': cavity(material('cfHouseD', '#f2eee5', 0.85, vary='#e9e4d9', vary_scale=1.0 / (1.5 * S)), 0.02, 0.55),
    'roofR': cavity(banded(material('cfRoofR', '#a8473c', 0.55, vary='#9b4036', vary_scale=1.0 / (1.0 * S), metallic=0.2), 'X', 1.0 / (0.5 * S), strength=0.25), 0.02, 0.5),
    'roofG': cavity(banded(material('cfRoofG', '#4e7d5c', 0.55, vary='#467352', vary_scale=1.0 / (1.0 * S), metallic=0.2), 'X', 1.0 / (0.5 * S), strength=0.25), 0.02, 0.5),
    'roofK': cavity(banded(material('cfRoofK', '#555b62', 0.55, vary='#4d5359', vary_scale=1.0 / (1.0 * S), metallic=0.2), 'X', 1.0 / (0.5 * S), strength=0.25), 0.02, 0.5),
    'roofS': cavity(banded(material('cfRoofS', '#a3aaae', 0.5, vary='#99a0a5', vary_scale=1.0 / (1.0 * S), metallic=0.3), 'X', 1.0 / (0.5 * S), strength=0.25), 0.02, 0.5),
    'hTrim': material('cfHouseTrim', '#f3efe6', 0.6),
    'hullW': cavity(material('cfHullW', '#f3f3ef', 0.45), 0.015, 0.6),
    'hullB': material('cfHullB', '#2e5d98', 0.45),
    'fdeck': material('cfFerryDeck', '#8e979c', 0.75),
    'funnel': material('cfFunnel', '#c23b2e', 0.45),
    'black': material('cfBlack', '#2a2a2a', 0.5),
    'lifeboat': material('cfLifeboat', '#e8872c', 0.5),
    'foam': material('cfFoam', '#eef3f4', 0.7),
}


# ------------------------------------------------------------------ helpers
def lathe_bm(role, x, y, z, prof, segs=10):
    """A turned solid (a column, a finial, a ring round a tower) into a role's mesh: (radius, height) pairs from the foot up."""
    bm = K.bm(role)
    rings = []
    for r, h in prof:
        if r < 1e-4:
            rings.append([bm.verts.new(PL.p(x, y, z + h))])
        else:
            rings.append([bm.verts.new(PL.p(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z + h)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            if len(a) == 1:
                bm.faces.new((a[0], b[k], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[k], a[j], b[0]))
            else:
                bm.faces.new((a[k], a[j], b[j], b[k]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])


def rod(role, a, b, t):
    """A square bar t thick from a to b, (x, y, z) in metres."""
    ax, ay, az = a
    bx, by, bz = b
    d = Vector((bx - ax, by - ay, bz - az)).normalized()
    u = d.cross(Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.9 else Vector((1.0, 0.0, 0.0))).normalized() * (t / 2)
    v = d.cross(u).normalized() * (t / 2)
    bm = K.bm(role)
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    r0 = [bm.verts.new(PL.p(ax + u.x * i + v.x * j, ay + u.y * i + v.y * j, az + u.z * i + v.z * j)) for i, j in ring]
    r1 = [bm.verts.new(PL.p(bx + u.x * i + v.x * j, by + u.y * i + v.y * j, bz + u.z * i + v.z * j)) for i, j in ring]
    add_prism(bm, r0, r1)


def floors(zw):
    """The window rows' sills over the basement, up to a wall's top."""
    return [4.6 + 3.1 * f for f in range(16) if 4.6 + 3.1 * f + 1.95 < zw - 2.8]


def blocked(x, y, z, w):
    """Whether a window would run into a round tower or a bartizan."""
    return any(math.hypot(x - cx, y - cy) < r + w / 2 + 0.7 and z + 2.3 > zb for cx, cy, r, zb in OBST)


def fwin(x, y, nx, ny, z, w=1.15, h=1.95, hood=False, gd=0.1):
    """A window set in the brick: its stone surround standing proud, the glass set back behind it with a mullion and a
    transom, the sill on the wall, and on the main floor a hood mould with its drops."""
    m = 0.28
    K.relief('stone', x, y, nx, ny, -0.12, 0.36, [(a, z + b) for a, b in K.arch_band(w + 2 * m, h + m, w, h, 'rect')])
    K.opening('glass', x, y, z, w, h, nx, ny, 'rect', gd)
    K.relief('stone', x, y, nx, ny, -0.05, 0.16, quad(-0.06, z, 0.06, z + h))
    K.relief('stone', x, y, nx, ny, -0.05, 0.16, quad(-w / 2, z + h * 0.68 - 0.06, w / 2, z + h * 0.68 + 0.06))
    hw = w / 2 + m + 0.12
    K.relief('stone', x, y, nx, ny, -0.12, 0.5, quad(-hw, z - 0.24, hw, z + 0.02))
    if hood:
        top = z + h + m
        K.relief('stone', x, y, nx, ny, -0.12, 0.52, quad(-hw - 0.1, top + 0.02, hw + 0.1, top + 0.28))
        for s in (-1, 1):
            u0, u1 = sorted((s * (hw + 0.1), s * (hw - 0.18)))
            K.relief('stone', x, y, nx, ny, -0.12, 0.52, quad(u0, top - 0.5, u1, top + 0.02))


def cellar(x, y, nx, ny, z):
    """A basement window: its round-headed stone surround standing proud of the rustication, the glass set in it."""
    K.relief('stone', x, y, nx, ny, -0.12, 0.62, [(a, z + b) for a, b in K.arch_band(1.5, 1.75, 1.0, 1.5, 'round')])
    K.opening('glass', x, y, z, 1.0, 1.5, nx, ny, 'round', 0.3)
    K.relief('stone', x, y, nx, ny, -0.12, 0.7, quad(-0.85, z - 0.2, 0.85, z + 0.02))


def face(ax, ay, bx, by, nx, ny, zw, bay=3.5, zmin=0.0, base=True, skip=()):
    """The windows of one wall: a basement window and a window on each floor in every bay, the main floor's hooded;
    returns the bays' middles (for the dormers over them)."""
    n = max(1, int(math.hypot(bx - ax, by - ay) / bay))
    mids = []
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        mids.append((x, y))
        if any(abs(x - sx) + abs(y - sy) < 1.0 for sx, sy in skip):
            continue
        if base and not blocked(x, y, 1.0, 1.5):
            cellar(x, y, nx, ny, Z0 + 1.35)
        for f, z in enumerate(floors(zw)):
            if z >= zmin and not blocked(x, y, z, 1.15):
                fwin(x, y, nx, ny, Z0 + z, hood=(f == 1))
    return mids


def quoins(px, py, sx, sy, z0, z1):
    """Quoins up a corner, long and short stones in turn, standing 0.2 m proud on both faces."""
    k, z = 0, z0
    while z < z1 - 0.5:
        a, b = (1.15, 0.6) if k % 2 else (0.6, 1.15)
        K.box('stone', px - sx * a, py - sy * b, px + sx * 0.2, py + sy * 0.2, z + 0.05, z + 0.62)
        z += 0.7
        k += 1


def rusticate(outline, z0, z1, out=0.24):
    """The basement's rustication: deep bands with grooves between them, round an outline."""
    z = z0
    while z < z1 - 0.2:
        K.band('stone', outline, z, min(z1, z + 0.56), out)
        z += 0.66


def corbels(x, y, nx, ny, half, z, pitch=0.95):
    """A corbel table under a cornice along a face, `half` either side of (x, y), the corbels' tops at z."""
    n = max(1, int(2 * half / pitch))
    for k in range(n + 1):
        u = -half + 2 * half * k / n
        K.side_prism('stone', x - ny * u, y + nx * u, nx, ny, 0.3, [(-0.1, z - 1.1), (0.2, z - 1.1), (0.75, z - 0.25), (0.75, z), (-0.1, z)])


def hip_z(x, y, x0, y0, x1, y1, z, rise, over=0.5):
    """The height of a hipped roof's surface over (x, y)."""
    run = min(x1 - x0, y1 - y0) / 2 + over
    return z + rise / run * min(x - x0 + over, x1 + over - x, y - y0 + over, y1 + over - y)


def finial(x, y, z, k=1.0):
    """A copper finial: its turned stem and knops, an iron spike."""
    lathe_bm('copper', x, y, z, [(0.3 * k, 0.0), (0.3 * k, 0.5 * k), (0.52 * k, 0.8 * k), (0.52 * k, 1.25 * k), (0.15 * k, 1.6 * k), (0.15 * k, 2.8 * k), (0.32 * k, 3.05 * k), (0.0, 3.7 * k)], segs=10)
    lathe_bm('iron', x, y, z + 3.6 * k, [(0.07, 0.0), (0.0, 1.6 * k)], segs=6)


def hip_roof(x0, y0, x1, y1, z, rise, over=0.5, finials=True):
    """A steep copper hipped roof: its hips and ridge rolled, an iron cresting along the ridge, finials at its ends."""
    K.hip('copper', x0, y0, x1, y1, z, rise, over)
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy, r = (xa + xb) / 2, (ya + yb) / 2, abs((xb - xa) - (yb - ya)) / 2
    ends = [(cx - r, cy), (cx + r, cy)] if xb - xa >= yb - ya else [(cx, cy - r), (cx, cy + r)]
    zt = z + rise
    for px, py in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):
        ex, ey = min(ends, key=lambda q: math.hypot(q[0] - px, q[1] - py))
        rod('copper', (px, py, z + 0.14), (ex, ey, zt + 0.14), 0.32)
    (ax, ay), (bx, by) = ends
    if r > 0.5:
        rod('copper', (ax, ay, zt + 0.14), (bx, by, zt + 0.14), 0.36)
        n = int(2 * r / 0.7)
        for k in range(1, n):
            px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            K.box('iron', px - 0.04, py - 0.04, px + 0.04, py + 0.04, zt + 0.2, zt + 0.9)
            lathe_bm('iron', px, py, zt + 0.9, [(0.12, 0.0), (0.0, 0.3)], segs=4)
        rod('iron', (ax, ay, zt + 0.6), (bx, by, zt + 0.6), 0.07)
    if finials:
        for ex, ey in ends if r > 0.5 else ends[:1]:
            finial(ex, ey, zt - 0.1)


def dormer_at(px, py, nx, ny, zE, k, t, w, h, over=0.5, out=1.4):
    """A dormer on a roof's slope over the wall point (px, py) whose outward normal is (nx, ny): its front t metres up
    the slope from the eaves (k the slope's rise to the metre)."""
    fx, fy = px + nx * (over - t), py + ny * (over - t)
    K.dormer(fx - nx * out, fy - ny * out, zE + t * k + 0.1, w, h, nx, ny, wall='stone', roof='copper', glass='glass', out=out)


def chimney(x, y, z0, z1, wx=2.4, wy=1.2):
    """A tall brick chimney stack: its stone band and cap, the pots on top."""
    K.box('brick', x - wx / 2, y - wy / 2, x + wx / 2, y + wy / 2, z0, z1)
    K.box('stone', x - wx / 2 - 0.12, y - wy / 2 - 0.12, x + wx / 2 + 0.12, y + wy / 2 + 0.12, z1 - 1.7, z1 - 1.4)
    K.box('stone', x - wx / 2 - 0.2, y - wy / 2 - 0.2, x + wx / 2 + 0.2, y + wy / 2 + 0.2, z1 - 0.1, z1 + 0.3)
    for s in (-1, 1):
        lathe_bm('brick', x + s * wx * 0.22, y, z1 + 0.3, [(0.22, 0.0), (0.22, 0.6), (0.28, 0.7), (0.0, 0.7)], segs=8)


def cone(cx, cy, r, z, rise, flare=0.9):
    """A conical copper roof with its eaves flared out and a slight bell."""
    prof = [(0.0, 0.0), ((r + flare) * S, 0.0), ((r + flare * 0.55) * S, 0.4 * S), (r * 0.72 * S, rise * 0.3 * S), (r * 0.38 * S, rise * 0.64 * S),
            (0.13 * S, rise * 0.97 * S), (0.0, rise * S)]
    lathe(nm('cfCone'), MATS['copper'], prof, PL.p(cx, cy, z), segs=48, smooth=True)
    finial(cx, cy, z + rise - 0.5, 0.9 if r > 3.0 else 0.6)


def round_tower(cx, cy, r, z0, zt, rise, arc=None, corbel=False, cone_dormers=()):
    """A round tower from the ground (or, corbelled out from a wall, a bartizan): its stone rustication or stepped
    corbelling, string courses, windows round the arc that shows, a corbel table and a machicolated band under its
    cornice, the cone roof."""
    if corbel:
        lathe_bm('stone', cx, cy, z0 - 2.4, [(0.3, 0.0), (r * 0.5, 0.7), (r * 0.5, 1.0), (r * 0.8, 1.6), (r * 0.8, 1.9), (r + 0.16, 2.4), (r + 0.16, 2.85), (0.0, 2.85)], segs=28)
    else:
        z = Z0 - 0.6
        while z < Z0 + 3.4:
            lathe_bm('stone', cx, cy, z, [(r + 0.24, 0.0), (r + 0.24, 0.56), (0.0, 0.56)], segs=48)
            z += 0.66
    cylinder(nm('cfRound'), MATS['brick'], r * S, (zt - z0) * S, PL.p(cx, cy, z0), segs=48)
    for zc in (Z0 + 3.75, Z0 + 10.2):
        if zc > z0 + 0.6:
            lathe_bm('stone', cx, cy, zc, [(r + 0.32, 0.0), (r + 0.32, 0.4), (0.0, 0.4)], segs=48)
    a0, a1 = arc if arc else (215.0, 275.0)
    for z in floors(zt - Z0):
        zz = Z0 + z
        if zz < z0 + 0.6:
            continue
        n = max(1, int(r * math.radians(a1 - a0) / 3.2)) if arc else 1
        for k in range(n):
            a = math.radians(a0 + (a1 - a0) * (k + 0.5) / n) if arc else math.radians(245.0)
            fwin(cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), zz, w=1.0 if r > 3.0 else 0.8, h=1.9 if r > 3.0 else 1.6, gd=0.16)
    if not corbel and arc:
        n = max(1, int(r * math.radians(a1 - a0) / 3.2))
        for k in range(n):
            a = math.radians(a0 + (a1 - a0) * (k + 0.5) / n)
            cellar(cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), Z0 + 1.35)
    zc = zt
    n = int(2 * math.pi * r / 0.95)
    for k in range(n):
        a = 2 * math.pi * k / n
        K.side_prism('stone', cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), 0.3, [(-0.1, zc - 2.3), (0.2, zc - 2.3), (0.72, zc - 1.35), (-0.1, zc - 1.35)])
    lathe_bm('stone', cx, cy, zc - 1.35, [(r + 0.74, 0.0), (r + 0.74, 1.0), (0.0, 1.0)], segs=48)
    lathe_bm('stone', cx, cy, zc - 0.35, [(r + 0.9, 0.0), (r + 0.9, 0.3), (0.0, 0.3)], segs=48)
    cone(cx, cy, r, zc - 0.08, rise, flare=0.95 if r > 3.0 else 0.6)
    for ang in cone_dormers:
        a = math.radians(ang)
        rr = r * 0.86
        K.dormer(cx + rr * math.cos(a), cy + rr * math.sin(a), zc + 2.0, 1.3, 1.5, math.cos(a), math.sin(a), wall='stone', roof='copper', glass='glass', out=1.0)


# ------------------------------------------------------------------ the château: the wings' walls, basement, string courses and cornices
for x0, y0, x1, y1, zw, _ in (FRONT, WEST, EAST, BACK, PAV):
    K.box('brick', x0, y0, x1, y1, Z0 - 3.0, Z0 + zw)
x0, y0, x1, y1 = TWR
K.box('brick', x0, y0, x1, y1, Z0 - 3.0, Z0 + ZTW)
rusticate(FOOT, Z0 - 0.6, Z0 + 3.6)
for zc in (Z0 + 3.75, Z0 + 10.2):
    K.band('stone', FOOT, zc, zc + 0.4, 0.32)
for x0, y0, x1, y1, zw, _ in (FRONT, WEST, EAST, BACK, PAV):
    K.cornice('stone', rect(x0, y0, x1, y1), Z0 + zw, out=0.95, h=1.35)
    K.band('stone', rect(x0, y0, x1, y1), Z0 + zw - 2.35, Z0 + zw - 1.35, 0.4)
K.cornice('stone', rect(*TWR), Z0 + ZTW, out=0.95, h=1.35)
K.band('stone', rect(*TWR), Z0 + ZTW - 2.35, Z0 + ZTW - 1.35, 0.4)
for zc in (22.4, 31.7, 41.0):
    K.band('stone', rect(*TWR), Z0 + zc, Z0 + zc + 0.4, 0.32)

# the corbel tables under the cornices, on the faces that show
for (ax, ay, bx, by, nx, ny, zw) in ((-30.0, -11.0, -9.0, -11.0, 0, -1, 24.0), (5.0, -11.0, 26.0, -11.0, 0, -1, 24.0), (-9.0, -13.0, 5.0, -13.0, 0, -1, 28.0),
                                     (-46.0, -11.0, -30.0, -11.0, 0, -1, 22.0), (-46.0, -11.0, -46.0, 34.0, -1, 0, 22.0), (26.0, -9.0, 40.0, -9.0, 0, -1, 23.0),
                                     (-10.0, 6.0, 8.0, 6.0, 0, -1, ZTW), (-10.0, 6.0, -10.0, 22.0, -1, 0, ZTW)):
    corbels((ax + bx) / 2, (ay + by) / 2, nx, ny, math.hypot(bx - ax, by - ay) / 2 - 0.3, Z0 + zw - 1.35)

# quoins up the corners that show
quoins(-9.0, -13.0, -1, -1, Z0 + 3.6, Z0 + 14.0)
quoins(5.0, -13.0, 1, -1, Z0 + 3.6, Z0 + 14.0)
quoins(26.0, -11.0, 1, -1, Z0 + 3.6, Z0 + 9.0)
quoins(-46.0, 34.0, -1, 1, Z0 + 3.6, Z0 + 20.6)
quoins(-10.0, 6.0, -1, -1, Z0 + 3.6, Z0 + 39.0)
quoins(8.0, 6.0, 1, -1, Z0 + 3.6, Z0 + 39.0)
quoins(-10.0, 22.0, -1, 1, Z0 + 3.6, Z0 + 39.0)

# ------------------------------------------------------------------ the windows, the doorway
DOOR = (-2.0, -13.0)
BAYS = {
    'frontL': face(-30.0, -11.0, -9.0, -11.0, 0, -1, 24.0),
    'frontR': face(5.0, -11.0, 26.0, -11.0, 0, -1, 24.0),
    'pav': face(-9.0, -13.0, 5.0, -13.0, 0, -1, 28.0, bay=4.6, skip=[DOOR]),
    'westS': face(-39.0, -11.0, -30.0, -11.0, 0, -1, 22.0),
    'westW': face(-46.0, -4.0, -46.0, 34.0, -1, 0, 22.0),
    'eastS': face(26.0, -9.0, 35.0, -9.0, 0, -1, 23.0),
    'towerS': face(-10.0, 6.0, 8.0, 6.0, 0, -1, ZTW, bay=3.6, zmin=24.0, base=False),
    'towerW': face(-10.0, 6.0, -10.0, 22.0, -1, 0, ZTW, bay=3.6, zmin=24.0, base=False),
}
dx, dy = DOOR
for f, z in enumerate(floors(28.0)):
    if f:
        fwin(dx, dy, 0, -1, Z0 + z, hood=(f == 1))
K.portal(dx, dy, DECK, 2.4, 3.3, 0, -1, orders=2, shape='round', frame='stone', inner='stone', door='door', step=0.45)
K.relief('stone', dx, dy, 0, -1, -0.1, 0.5, quad(-1.6, Z0 + 5.6, 1.6, Z0 + 7.3))
K.relief('copper', dx, dy, 0, -1, -0.1, 0.62, quad(-1.2, Z0 + 5.85, 1.2, Z0 + 7.05))

# ------------------------------------------------------------------ the round towers and the bartizans
for cx, cy, r, zt, rise, arc in ROUNDS:
    round_tower(cx, cy, r, Z0 - 3.0, Z0 + zt, rise, arc=arc, cone_dormers=(205.0, 250.0, 295.0) if r > 6.0 else ())
for cx, cy, r, zb, zt, rise in BARTS:
    round_tower(cx, cy, r, Z0 + zb, Z0 + zt, rise, corbel=True)

# ------------------------------------------------------------------ the roofs: hips, dormers, chimneys
for x0, y0, x1, y1, zw, rise in (FRONT, WEST, EAST, BACK, PAV):
    hip_roof(x0, y0, x1, y1, Z0 + zw - 0.1, rise)
hip_roof(*TWR, Z0 + ZTW - 0.1, TRISE, over=0.6)


def slope_k(x0, y0, x1, y1, rise, over=0.5):
    return rise / (min(x1 - x0, y1 - y0) / 2 + over)


def clear_of_cones(x, y, m=3.2):
    return all(math.hypot(x - cx, y - cy) > r + m for cx, cy, r, _, _, _ in ROUNDS + BARTS)


kF = slope_k(*FRONT[:4], FRONT[5])
for key in ('frontL', 'frontR'):
    for k, (x, y) in enumerate(BAYS[key]):
        if not clear_of_cones(x, y) or abs(x + 2.0) < 8.6:
            continue
        if k % 2 == 0:
            dormer_at(x, y, 0, -1, Z0 + 24.0 - 0.1, kF, 1.0, 1.9, 2.1)
        else:
            dormer_at(x, y, 0, -1, Z0 + 24.0 - 0.1, kF, 4.2, 1.3, 1.5)
kW = slope_k(*WEST[:4], WEST[5])
for k, (x, y) in enumerate(BAYS['westW']):
    if not clear_of_cones(x, y) or y > 30.0:
        continue
    if k % 2 == 0:
        dormer_at(x, y, -1, 0, Z0 + 22.0 - 0.1, kW, 1.0, 1.9, 2.1)
    else:
        dormer_at(x, y, -1, 0, Z0 + 22.0 - 0.1, kW, 4.4, 1.3, 1.5)
dormer_at(-35.0, -11.0, 0, -1, Z0 + 22.0 - 0.1, kW, 1.2, 1.7, 1.9)
dormer_at(30.5, -9.0, 0, -1, Z0 + 23.0 - 0.1, slope_k(*EAST[:4], EAST[5]), 1.2, 1.7, 1.9)
kP = slope_k(*PAV[:4], PAV[5])
dormer_at(-2.0, -13.0, 0, -1, Z0 + 28.0 - 0.1, kP, 1.2, 2.0, 2.3)
dormer_at(-2.0, -13.0, 0, -1, Z0 + 28.0 - 0.1, kP, 4.6, 1.3, 1.5)
kT = slope_k(*TWR, TRISE, over=0.6)
for t, w, h, xs in ((1.3, 1.8, 2.2, (-5.5, -1.0, 3.5)), (4.4, 1.3, 1.6, (-3.2, 1.2)), (7.0, 1.0, 1.2, (-1.0,))):
    for x in xs:
        dormer_at(x, 6.0, 0, -1, Z0 + ZTW - 0.1, kT, t, w, h, over=0.6, out=1.2)
for t, w, h, ys in ((1.3, 1.8, 2.2, (10.0, 14.0, 18.0)), (4.4, 1.3, 1.6, (12.0, 16.0)), (7.0, 1.0, 1.2, (14.0,))):
    for y in ys:
        dormer_at(-10.0, y, -1, 0, Z0 + ZTW - 0.1, kT, t, w, h, over=0.6, out=1.2)
for x, y in ((-23.0, -6.2), (-14.5, -6.2), (11.5, -6.2), (19.5, -6.2)):
    chimney(x, y, hip_z(x, y, *FRONT[:4], Z0 + FRONT[4], FRONT[5]) - 1.0, Z0 + FRONT[4] + FRONT[5] + 2.6)
for x, y in ((-38.0, 4.0), (-38.0, 17.0), (-38.0, 29.0)):
    chimney(x, y, hip_z(x, y, *WEST[:4], Z0 + WEST[4], WEST[5]) - 1.5, Z0 + WEST[4] + WEST[5] + 2.4, wx=1.2, wy=2.4)
chimney(33.0, 8.0, hip_z(33.0, 8.0, *EAST[:4], Z0 + EAST[4], EAST[5]) - 1.5, Z0 + EAST[4] + EAST[5] + 2.2, wx=1.2, wy=2.4)

# ------------------------------------------------------------------ Dufferin Terrace: the retaining wall and the boards, the railing, kiosks, lamps, benches
K.box('quay', TX_W, TY_F, TX_E, TY_B, Z0 - 9.0, DECK - 0.25)
K.box('deck', TX_W + 0.3, TY_F + 0.5, TX_E - 0.3, TY_B, DECK - 0.3, DECK)
K.box('stone', TX_W - 0.15, TY_F - 0.3, TX_E + 0.15, TY_F + 0.55, DECK - 0.55, DECK + 0.15)
for ya, yb in ((TY_F + 0.55, STAIR[0] - 0.5), (STAIR[1] + 0.5, TY_B)):
    K.box('stone', TX_W - 0.15, ya, TX_W + 0.35, yb, DECK - 0.55, DECK + 0.14)
K.box('stone', TX_E - 0.35, TY_F + 0.55, TX_E + 0.15, TY_B, DECK - 0.55, DECK + 0.14)
for zc in (Z0 - 3.0, Z0 - 6.0):
    K.box('quay', TX_W - 0.1, TY_F - 0.35, TX_E + 0.1, TY_F + 0.3, zc, zc + 0.45)


def railing(ax, ay, bx, by, z):
    """The cast-iron railing: its posts, the top and bottom rails, the bars between."""
    ln = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    n = max(1, int(ln / 2.2))
    for k in range(n + 1):
        px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        K.turned_box('iron', px, py, 0.2, 0.2, z, z + 1.2, ang)
        lathe_bm('iron', px, py, z + 1.2, [(0.13, 0.0), (0.13, 0.08), (0.0, 0.26)], segs=6)
    K.turned_box('iron', (ax + bx) / 2, (ay + by) / 2, ln, 0.12, z + 1.04, z + 1.16, ang)
    K.turned_box('iron', (ax + bx) / 2, (ay + by) / 2, ln, 0.08, z + 0.14, z + 0.22, ang)
    m = max(1, int(ln / 0.34))
    for k in range(m):
        px, py = ax + (bx - ax) * (k + 0.5) / m, ay + (by - ay) * (k + 0.5) / m
        K.turned_box('iron', px, py, 0.06, 0.06, z + 0.22, z + 1.04, ang)


railing(TX_W + 0.1, TY_F - 0.05, TX_E - 0.1, TY_F - 0.05, DECK + 0.15)
railing(TX_W + 0.1, TY_F + 0.3, TX_W + 0.1, STAIR[0] - 0.6, DECK + 0.14)
railing(TX_W + 0.1, STAIR[1] + 0.6, TX_W + 0.1, TY_B - 1.0, DECK + 0.14)

# the stair down from the west end to the walk
zw_ = zg(TX_W - 4.0, (STAIR[0] + STAIR[1]) / 2)
NST = max(1, int(math.ceil((DECK - zw_) / 0.3)))
RISE = (DECK - zw_) / NST
for i in range(NST):
    K.box('stone', TX_W - 0.42 * (i + 1), STAIR[0], TX_W - 0.42 * i, STAIR[1], zw_ - 1.6, DECK - RISE * (i + 1))
for ya, yb in ((STAIR[0] - 0.5, STAIR[0]), (STAIR[1], STAIR[1] + 0.5)):
    K.prism_y('stone', ya, yb, [(TX_W - 0.42 * NST - 0.2, zw_ - 1.6), (TX_W + 0.35, zw_ - 1.6), (TX_W + 0.35, DECK + 0.75), (TX_W - 0.42 * NST - 0.2, zw_ + 0.45)])


def kiosk(x, y, z):
    """A terrace kiosk: the octagonal stone floor, eight white cast-iron columns, the frieze, the green bell roof and
    its finial."""
    lathe_bm('stone', x, y, z - 0.2, [(3.0, 0.0), (3.0, 0.5), (0.0, 0.5)], segs=8)
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        lathe_bm('white', x + 2.5 * math.cos(a), y + 2.5 * math.sin(a), z + 0.3, [(0.2, 0.0), (0.2, 0.18), (0.12, 0.3), (0.1, 2.55), (0.18, 2.7), (0.24, 2.95), (0.0, 2.95)], segs=8)
        for s in (-1, 1):
            b = a + s * 0.17
            rod('white', (x + 2.45 * math.cos(a), y + 2.45 * math.sin(a), z + 2.5), (x + 2.6 * math.cos(b), y + 2.6 * math.sin(b), z + 3.2), 0.09)
    lathe_bm('white', x, y, z + 3.2, [(2.85, 0.0), (2.85, 0.55), (0.0, 0.55)], segs=8)
    lathe_bm('copper', x, y, z + 3.7, [(3.45, 0.0), (3.2, 0.32), (2.3, 0.95), (1.3, 1.75), (0.5, 2.55), (0.0, 3.0)], segs=8)
    lathe_bm('white', x, y, z + 6.6, [(0.2, 0.0), (0.2, 0.3), (0.34, 0.5), (0.18, 0.78), (0.0, 1.4)], segs=8)


for x in KIOSKS:
    kiosk(x, KY, DECK)


def lamp(x, y, z):
    """A terrace lamp standard: its iron post on a fluted base, three lanterns on scrolled arms and one on top."""
    lathe_bm('iron', x, y, z, [(0.28, 0.0), (0.28, 0.45), (0.14, 0.7), (0.1, 3.5), (0.16, 3.62), (0.0, 3.75)], segs=8)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        rod('iron', (x, y, z + 3.4), (x + 0.6 * math.cos(a), y + 0.6 * math.sin(a), z + 3.65), 0.08)
        K.blob('lampGlass', x + 0.62 * math.cos(a), y + 0.62 * math.sin(a), z + 3.95, 0.3, 1.2)
    K.blob('lampGlass', x, y, z + 4.1, 0.32, 1.2)


for x in (-55.0, -39.0, -22.0, -3.0, 21.0, 38.5):
    lamp(x, TY_F + 1.6, DECK)


def bench(x, y, z):
    """A terrace bench facing the river: its slatted seat and back on iron ends."""
    K.box('bench', x - 1.0, y - 0.25, x + 1.0, y + 0.25, z + 0.42, z + 0.5)
    K.box('bench', x - 1.0, y + 0.22, x + 1.0, y + 0.3, z + 0.55, z + 0.95)
    for s in (-1, 1):
        K.box('iron', x + s * 0.85 - 0.05, y - 0.25, x + s * 0.85 + 0.05, y + 0.3, z, z + 0.95)


for x in (-44.0, -35.0, -25.5, -18.0, -8.5, 3.0, 7.5, 16.5, 25.0, 35.0):
    bench(x, TY_F + 2.5, DECK)

# the Champlain monument at the east end: its stepped base, the pedestal with its bronze panel, the statue
CX, CY = 43.0, -18.0
K.box('stone', CX - 2.7, CY - 2.7, CX + 2.7, CY + 2.7, DECK - 0.1, DECK + 0.45)
K.box('stone', CX - 2.1, CY - 2.1, CX + 2.1, CY + 2.1, DECK + 0.45, DECK + 1.05)
K.box('stone', CX - 1.3, CY - 1.3, CX + 1.3, CY + 1.3, DECK + 1.05, DECK + 7.0)
K.box('stone', CX - 1.55, CY - 1.55, CX + 1.55, CY + 1.55, DECK + 6.55, DECK + 7.0)
K.box('stone', CX - 1.5, CY - 1.5, CX + 1.5, CY + 1.5, DECK + 1.05, DECK + 1.6)
K.relief('bronze', CX, CY - 1.3, 0, -1, -0.1, 0.18, quad(-0.8, DECK + 2.4, 0.8, DECK + 4.6))
lathe_bm('bronze', CX, CY, DECK + 7.0, [(0.6, 0.0), (0.66, 0.3), (0.52, 1.2), (0.4, 2.0), (0.5, 2.45), (0.42, 2.8), (0.2, 3.0), (0.0, 3.05)], segs=12)
K.blob('bronze', CX, CY, DECK + 10.35, 0.34, 1.1)
lathe_bm('bronze', CX, CY, DECK + 10.55, [(0.6, 0.0), (0.6, 0.08), (0.3, 0.12), (0.27, 0.45), (0.0, 0.5)], segs=12)
rod('bronze', (CX + 0.35, CY, DECK + 9.6), (CX + 0.9, CY - 0.4, DECK + 10.7), 0.22)

# ------------------------------------------------------------------ the lower town: the quay and its promenade, the Petit-Champlain houses
K.box('quay', -QX, YQ - 0.8, QX, YQ + 0.8, SEA - 0.8, 0.8)
K.box('stone', -QX - 0.1, YQ - 0.95, QX + 0.1, YQ + 0.8, 0.8, 1.05)
for k in range(11):
    x = -QX + 4.0 + (2 * QX - 8.0) * k / 10
    lathe_bm('iron', x, YQ - 0.3, 1.05, [(0.22, 0.0), (0.22, 0.45), (0.3, 0.55), (0.0, 0.66)], segs=8)


def qhouse(x0, x1, y0, d, h, wall, roof, west):
    """A stone house of the Petit-Champlain quarter: its walls on a plinth, casement windows in white frames, the door,
    the eaves' band, the steep sheet-metal roof with dormers, the firewalls standing over it at the gables with their
    chimneys."""
    y1 = y0 + d
    z0 = min(zg(px, py) for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)))
    zt = z0 + h
    ym_ = (y0 + y1) / 2
    run = d / 2 + 0.5
    pitch = 1.25
    K.box(wall, x0, y0, x1, y1, z0 - 1.2, zt)
    K.band('quay', rect(x0, y0, x1, y1), z0 - 0.4, z0 + 0.45, 0.12)
    K.band('hTrim', rect(x0, y0, x1, y1), zt - 0.35, zt, 0.22)
    n = max(2, int((x1 - x0) / 2.6))
    nf = max(1, int((h - 0.8) / 2.9))
    for f in range(nf):
        z = z0 + 1.0 + 2.9 * f
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            if f == 0 and k == n // 2:
                K.opening('door', x, y0, z0 + 0.45, 1.1, 2.2, 0, -1, 'rect', 0.24)
                K.relief('hTrim', x, y0, 0, -1, -0.1, 0.24, [(a, z0 + 0.45 + b) for a, b in K.arch_band(1.6, 2.5, 1.1, 2.2, 'rect')])
                continue
            K.window(x, y0, z, 0.95, 1.45, 0, -1, frame='hTrim', glass='glass', depth=0.26)
        if west:
            for yy in (y0 + d * 0.3, y0 + d * 0.7):
                K.window(x0, yy, z, 0.9, 1.4, -1, 0, frame='hTrim', glass='glass', depth=0.26)
    K.prism_x(roof, x0 - 0.1, x1 + 0.1, [(y0 - 0.5, zt - 0.1), (y1 + 0.5, zt - 0.1), (ym_, zt - 0.1 + run * pitch)])
    edge = zt - 0.1 + 0.3 * pitch + 0.42
    for xa, xb in ((x0 - 0.42, x0 + 0.34), (x1 - 0.34, x1 + 0.42)):
        K.prism_x(wall, xa, xb, [(y0 - 0.2, zt - 0.4), (y1 + 0.2, zt - 0.4), (y1 + 0.2, edge), (ym_, zt - 0.1 + run * pitch + 0.42), (y0 - 0.2, edge)])
        cxm = (xa + xb) / 2
        ztop = zt + run * pitch + 1.5
        K.box(wall, cxm - 0.55, ym_ - 0.85, cxm + 0.55, ym_ + 0.85, zt + run * pitch - 1.2, ztop)
        K.box('quay', cxm - 0.68, ym_ - 0.98, cxm + 0.68, ym_ + 0.98, ztop - 0.05, ztop + 0.22)
        for s in (-1, 1):
            lathe_bm('quay', cxm, ym_ + s * 0.45, ztop + 0.22, [(0.17, 0.0), (0.17, 0.42), (0.0, 0.42)], segs=8)
    nd = max(1, n - 1)
    for k in range(nd):
        x = x0 + (x1 - x0) * (k + 1) / (nd + 1)
        K.dormer(x, y0 + 1.9, zt - 0.1 + 1.4 * pitch + 0.1, 1.1, 1.25, 0, -1, wall='hTrim', roof=roof, glass='glass', out=1.0)


for args in HOUSES:
    qhouse(*args)

# ------------------------------------------------------------------ the St Lawrence: the Québec-Lévis ferry and its wake
FX, FY, FA = FERRY
CA, SA = math.cos(FA), math.sin(FA)


def fw(u, v):
    return (FX + CA * u - SA * v, FY + SA * u + CA * v)


def fpoly(pts):
    return [fw(u, v) for u, v in pts]


STAR = [(-15.0, -3.6), (-14.7, -4.05), (-14.0, -4.2), (-8.0, -4.2), (-2.0, -4.2), (4.0, -4.2)] + \
       [(4.0 + 11.0 * math.sin(math.pi / 2 * k / 6), -4.2 * math.cos(math.pi / 2 * k / 6)) for k in range(1, 6)] + [(15.0, 0.0)]
HULL = STAR + [(u, -v) for u, v in reversed(STAR[:-1])]
K.solid('hullB', fpoly(HULL), SEA - 0.6, SEA + 1.1)
K.solid('hullW', fpoly(HULL), SEA + 1.1, SEA + 3.0)
K.band('hullB', fpoly(HULL), SEA + 2.0, SEA + 2.45, 0.08)
INNER = offset_outline(HULL, -0.3)
K.band('hullW', fpoly(INNER), SEA + 3.0, SEA + 4.0, 0.3)
K.solid('fdeck', fpoly(INNER), SEA + 2.9, SEA + 3.1)
CAB = [(-11.0, -3.3), (6.5, -3.3), (8.0, -2.6), (8.6, 0.0), (8.0, 2.6), (6.5, 3.3), (-11.0, 3.3)]
UPPER = [(-6.5, -2.8), (5.0, -2.8), (6.2, -2.2), (6.6, 0.0), (6.2, 2.2), (5.0, 2.8), (-6.5, 2.8)]
BRIDGE = [(3.4, -4.0), (6.4, -4.0), (7.0, -3.0), (7.2, 0.0), (7.0, 3.0), (6.4, 4.0), (3.4, 4.0)]
K.solid('hullW', fpoly(CAB), SEA + 3.1, SEA + 5.7)
K.solid('fdeck', fpoly(offset_outline(CAB, 0.15)), SEA + 5.7, SEA + 5.9)
K.solid('hullW', fpoly(UPPER), SEA + 5.9, SEA + 7.8)
K.solid('fdeck', fpoly(offset_outline(UPPER, 0.15)), SEA + 7.8, SEA + 8.0)
K.solid('hullW', fpoly(BRIDGE), SEA + 8.0, SEA + 10.0)
K.solid('glass', fpoly(offset_outline(BRIDGE, 0.06)), SEA + 8.9, SEA + 9.6)
K.solid('black', fpoly(offset_outline(BRIDGE, 0.2)), SEA + 10.0, SEA + 10.2)
for (u0, u1, v, z, step) in ((-10.0, 6.0, -3.3, SEA + 4.0, 1.6), (-6.0, 4.5, -2.8, SEA + 6.5, 1.5)):
    nwin = int((u1 - u0) / step)
    for k in range(nwin + 1):
        px, py = fw(u0 + (u1 - u0) * k / nwin, v)
        K.opening('glass', px, py, z, 1.0, 0.9, SA, -CA, 'rect', 0.12)
FUN = [(-3.0 + 1.4 * math.cos(2 * math.pi * k / 14), 0.95 * math.sin(2 * math.pi * k / 14)) for k in range(14)]
K.solid('funnel', fpoly(FUN), SEA + 8.0, SEA + 10.9)
K.solid('black', fpoly(offset_outline(FUN, 0.06)), SEA + 10.5, SEA + 11.2)
for u in (-9.0, -5.0):
    for s in (-1, 1):
        px, py = fw(u, s * 2.3)
        K.turned_box('lifeboat', px, py, 3.0, 1.1, SEA + 6.0, SEA + 6.75, FA)
        K.turned_box('hullW', px, py, 2.6, 0.8, SEA + 6.75, SEA + 6.95, FA)
mx_, my_ = fw(5.2, 0.0)
K.box('iron', mx_ - 0.1, my_ - 0.1, mx_ + 0.1, my_ + 0.1, SEA + 10.2, SEA + 14.0)
K.turned_box('iron', mx_, my_, 0.2, 2.6, SEA + 13.0, SEA + 13.15, FA)
for outline, z in ((offset_outline(CAB, 0.05), SEA + 5.9), (offset_outline(UPPER, 0.05), SEA + 8.0)):
    pts = fpoly(outline)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        ln = math.hypot(bx - ax, by - ay)
        ang = math.atan2(by - ay, bx - ax)
        K.turned_box('white', (ax + bx) / 2, (ay + by) / 2, ln, 0.07, z + 0.95, z + 1.02, ang)
        for k in range(max(1, int(ln / 1.4)) + 1):
            t = k / max(1, int(ln / 1.4))
            K.box('white', ax + (bx - ax) * t - 0.04, ay + (by - ay) * t - 0.04, ax + (bx - ax) * t + 0.04, ay + (by - ay) * t + 0.04, z, z + 1.0)
for k in range(6):
    for s in (-1, 1):
        px, py = fw(-16.0 - 2.2 * k, s * (1.8 + 0.6 * k))
        K.blob('foam', px, py, SEA + 0.02, 0.9 + 0.15 * k, 0.16)
for s in (-1, 1):
    px, py = fw(14.0, s * 1.6)
    K.blob('foam', px, py, SEA + 0.02, 0.9, 0.18)
    px, py = fw(11.0, s * 4.4)
    K.blob('foam', px, py, SEA + 0.02, 0.8, 0.16)

K.build(MATS, 'cf')

# ------------------------------------------------------------------ the woods: clumps round the lower town's houses, on the slopes beyond the cliff, behind the château
HBOX = [(x0, y0, x1, y0 + d) for x0, x1, y0, d, _, _, _, _ in HOUSES]


def avoid(x, y, r):
    xm, ym, rr = x / S, y / S, r / S + 0.8
    if ym < -52.0 - rr:
        return True
    if -68.0 - rr < xm < 52.0 + rr and -29.0 - rr < ym < 40.0 + rr:
        return True
    if xm < TX_W and STAIR[0] - 3.0 - rr < ym < STAIR[1] + 3.0 + rr:
        return True
    return any(a - rr - 1.5 < xm < c + rr + 1.5 and b - rr - 1.5 < ym < d_ + rr + 1.5 for a, b, c, d_ in HBOX)


wood(land, lambda x, y: min((y / S + 52.0) / 5.0, (-28.0 - y / S) / 5.0), kind='mixed', size=0.06, density=1.0, cap=34, seed=11, edge=0.3, gaps=0.3, avoid=avoid)
wood(land, lambda x, y: (y / S + 26.0) / 6.0, kind='mixed', size=0.065, density=1.0, cap=60, seed=23, edge=0.3, gaps=0.3, avoid=avoid)
grass_drifts(land, None, size=0.018, density=1.1, cap=320, seed=29, colours=('#62833d', '#71904a', '#5a7a38'), avoid=avoid)

# ------------------------------------------------------------------ people: on the terrace, the stair, the promenade, the ferry
TERRACE = [(-52.0, -19.0), (-41.5, -17.0), (-37.0, -23.5), (-33.5, -17.5), (-24.0, -20.0), (-19.5, -15.5), (-10.0, -24.0), (-6.5, -18.5),
           (0.5, -21.0), (2.5, -16.0), (8.0, -19.5), (17.0, -21.5), (21.5, -16.5), (26.5, -23.8), (34.5, -19.0), (39.0, -23.0), (46.0, -22.5)]
PEOPLE = [(x, y, DECK) for x, y in TERRACE]
PEOPLE += [(TX_W - 0.42 * NST * 0.4, -17.5, zw_ + (DECK - zw_) * 0.6), (TX_W - 0.42 * NST - 4.0, -18.5, zg(TX_W - 0.42 * NST - 4.0, -18.5))]
for x, y in ((-44.0, -56.2), (-31.0, -55.0), (-17.0, -56.5), (-5.0, -55.4), (6.0, -57.0), (21.0, -55.8), (28.5, -56.6), (41.0, -55.5)):
    PEOPLE.append((x, y, zg(x, y)))
for u, v, z in ((-13.0, -1.6, SEA + 3.1), (-12.0, 1.4, SEA + 3.1), (-4.0, -2.2, SEA + 8.0), (0.5, 1.8, SEA + 8.0)):
    px, py = fw(u, v)
    PEOPLE.append((px, py, z))
K.people(PEOPLE, PL.people_scale(1.5), seed=1893)

render('chateau-frontenac')
