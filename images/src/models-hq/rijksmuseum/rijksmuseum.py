# The Rijksmuseum in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and seen from the
# Museumplein: Cuypers' great red-brick museum. Its walls of brick banded in pale stone, every band, plinth, sill and
# cornice standing proud; tall windows set deep in stone surrounds and brick reveals under round arched heads, stone
# mullions and transoms standing out of the glass; the frieze of tile tableaux under the cornice, each panel in its
# stone frame. The two towers either side of the central block: louvred belfry openings, round corner turrets with
# their caps, the tall slate spires flaring at their feet with a gabled dormer on every face, open lanterns, spirelets
# and gilt vanes. The central block over the arched passage cyclists ride through, its ring of voussoirs, the bays
# of arches down its sides; the three tall windows over it, the great arched window, the crow-stepped gable with its
# coping and round window. The long wings under steep slate roofs with their dormers and iron cresting, the corner
# pavilions under their high roofs with dormers, corner pinnacles and finials. The Museumplein in front: the long
# pool on the axis in its stone kerb, gravel walks, lawns either side, plane trees grouped at the sides; bicycles
# by the passage, visitors.
# Run: blender -b --factory-startup -P rijksmuseum.py -- rijksmuseum-1024.png 1024 rijksmuseum.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
from scenery import *
import scenery

setup(base=False)
rng = random.Random(1885)
S = 0.019                                           # metres to the tile's units
FY = 0.33                                           # the wings' front on the tile, before the turn
PL = Plan(S, origin=(0.0, -FY / S))
POND = (-10.0, 10.0, -81.0, -17.0)
LAWNS = [(14.0, 70.0, -94.0, -14.0), (-70.0, -14.0, -94.0, -14.0)]
BUILDING = [(-66.6, -3.6, 66.6, 18.6)]


def in_rect(x, y, r, m=0.0):
    return r[0] - m < x < r[1] + m and r[2] - m < y < r[3] + m


class Site:
    """The Museumplein's gravel before the museum and round the pool, its lawns either side."""
    order = 0

    def __init__(self, land_):
        self.gravel = land_.mat(material('rkGravel', '#dcd2bd', 0.95, vary='#cfc4ad', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.05 * S)))
        self.flags = land_.mat(ashlar('rkFlags', '#bdb5a6', '#99918a', '#c8c0b1', 1.2, 0.8, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, xs, ys):
        if math.hypot(xs, ys) > 1.38 + 0.03 * scenery._nz(xs * 3.0, ys * 3.0, 2.2):
            return None                                               # grass all round the rim, the walks stopping short of it
        x, y = xs / S, ys / S - FY / S
        if any(in_rect(x, y, r) for r in LAWNS):
            return None
        if -5.0 < x < 5.0 and -3.0 < y < 18.0:
            return self.flags
        if -69.0 < x < 69.0 and -14.0 < y < 20.5:
            return self.gravel                                        # the forecourt along the museum and round its ends
        if abs(x) < 14.0 and -87.0 < y <= -14.0:
            return self.gravel                                        # the walks round the pool
        return None

    def clear(self, xs, ys, r):
        x, y, rr = xs / S, ys / S - FY / S, r / S
        if not any(in_rect(x, y, q, -rr - 1.5) for q in LAWNS):
            return False
        return not any(in_rect(x, y, q, rr + 3.0) for q in BUILDING)

    def dress(self):
        """Nothing to lay: the gravel and lawns are their colour."""


BEFORE = set(bpy.data.objects)
land = Land(base=lambda xs, ys: 0.004 + 0.0008 * scenery._nz(xs * 2.0, ys * 2.0, 1.3), grass=('#64a043', '#70ab4b'))
land.add(Site(land))
land.build(rings=320, segs=1000)
Z0 = land.z(0.0, FY) / S                             # the ground's height at the museum, in metres
CB = set(bpy.data.objects)

# ------------------------------------------------------------------ materials
BRICK = cavity(rubble('rkBrick', '#9a4a31', '#c4ae94', 0.36, 0.12, S, vary='#a8563b', joint=0.1), 0.02, 0.5)
REVEAL = cavity(material('rkReveal', '#6f3423', 0.85, vary='#653020', vary_scale=1.0 / S), 0.02, 0.5)
STONE = cavity(material('rkStone', '#e7dfcc', 0.72, vary='#dbd2bd', vary_scale=1.0 / S, bump=0.2, bump_scale=1.0 / (0.08 * S)), 0.015, 0.5)
SLATE = cavity(banded(material('rkSlate', '#4a535e', 0.5, vary='#424a54', vary_scale=1.0 / (2.0 * S), metallic=0.15, bump=0.2, bump_scale=1.0 / (0.2 * S)),
                      'Z', 1.0 / (0.36 * S), strength=0.3), 0.015, 0.6)
GLASS = material('rkGlass', '#2e3741', 0.25)
LOUVRE = material('rkLouvre', '#3c4650', 0.6)
SHADE = material('rkShade', '#2a2724', 0.95)
DOOR = material('rkDoor', '#4a3426', 0.7, vary='#3e2b20', vary_scale=1.0 / (0.3 * S))
TABLEAU = mosaic('rkTableau', ((0.3, '#c99a3e'), (0.26, '#2f5f8f'), (0.2, '#e6dabd'), (0.14, '#8a3b2c'), (0.1, '#3f6b45')), scale=1.0 / (0.35 * S),
                 mortar='#d6c9ab', rough=0.45)
WATER = material('rkWater', '#5d8da3', 0.06, vary='#6b9ab0', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (1.5 * S))
GILT = material('rkGilt', '#c29b4a', 0.35, metallic=0.65)
IRON = material('rkIron', '#2c2f33', 0.45, metallic=0.6)
PAVE = ashlar('rkPassage', '#a59d90', '#837b70', '#b0a89b', 0.9, 0.6, S)
ROLES = {'brick': BRICK, 'reveal': REVEAL, 'stone': STONE, 'slate': SLATE, 'glass': GLASS, 'louvre': LOUVRE, 'shade': SHADE, 'dark': SHADE,
         'door': DOOR, 'tableau': TABLEAU, 'water': WATER, 'gilt': GILT, 'iron': IRON, 'pave': PAVE}
K = Kit(PL)
FIN = []


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rwin(x, y, z, w, h, nx, ny, lights=2, transom=0.6, shape='round', m=0.34):
    """A window set deep: its stone surround standing 0.45 m proud, the brick reveal stepping in, the glass well back
    behind them, stone mullions and a transom standing out of the glass, a sill, a keystone in the arch."""
    K.relief('stone', x, y, nx, ny, -0.1, 0.45, [(a, z + b) for a, b in K.arch_band(w + 2 * m, h + m, w + 0.32, h + 0.16, shape)])
    K.relief('reveal', x, y, nx, ny, -0.1, 0.26, [(a, z + b) for a, b in K.arch_band(w + 0.32, h + 0.16, w, h, shape)])
    K.opening('glass', x, y, z, w, h, nx, ny, shape, 0.1)
    spring = h - w / 2 if shape == 'round' else h
    for k in range(1, lights):
        u = -w / 2 + w * k / lights
        K.relief('stone', x, y, nx, ny, -0.05, 0.3, quad(u - 0.11, z, u + 0.11, z + spring + (w / 2 * 0.8 if shape == 'round' and lights == 2 else 0.0)))
    if transom:
        K.relief('stone', x, y, nx, ny, -0.05, 0.3, quad(-w / 2, z + spring * transom - 0.1, w / 2, z + spring * transom + 0.1))
    hw = w / 2 + m + 0.14
    K.relief('stone', x, y, nx, ny, -0.1, 0.55, quad(-hw, z - 0.3, hw, z + 0.01))
    if shape == 'round':
        K.relief('stone', x, y, nx, ny, -0.1, 0.56, [(-0.22, z + h - 0.05), (0.22, z + h - 0.05), (0.3, z + h + m + 0.1), (-0.3, z + h + m + 0.1)])


def tableau(x, y, z, w, h, nx, ny):
    """A tile tableau in its stone frame: the frame standing 0.4 m proud, the coloured tiles set in it, proud of the brick."""
    K.relief('stone', x, y, nx, ny, -0.1, 0.4, [(a, z + b) for a, b in K.arch_band(w + 0.5, h + 0.25, w, h, 'round')])
    K.relief('stone', x, y, nx, ny, -0.1, 0.46, quad(-w / 2 - 0.35, z - 0.22, w / 2 + 0.35, z + 0.02))
    K.relief('tableau', x, y, nx, ny, -0.1, 0.16, [(a, z + b) for a, b in window_outline(w, h, 'round')])


def bands(outline, levels, cornice=None):
    """The pale stone bands round a brick block, standing proud: (height, depth) pairs, and the cornice at the top."""
    K.plinth('stone', outline, h=1.4, out=0.35)
    for zz, hh in levels:
        K.string_course('stone', outline, zz, out=0.28, h=hh)
    if cornice:
        K.cornice('stone', outline, cornice, out=0.75, h=0.9)


def crest(x0, y0, x1, y1, z):
    """Iron cresting along a ridge: a rail, little posts with balls, a finial at each end."""
    K.box('iron', min(x0, x1) - 0.06, min(y0, y1) - 0.06, max(x0, x1) + 0.06, max(y0, y1) + 0.06, z - 0.1, z + 0.22)
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(L / 0.8))
    for k in range(n + 1):
        px, py = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
        K.box('iron', px - 0.05, py - 0.05, px + 0.05, py + 0.05, z, z + 0.85)
        K.blob('iron', px, py, z + 0.9, 0.11)


def row_windows(xa, xb, y, step, rows, ny=-1.0, panels=None):
    n = max(1, int((xb - xa) / step))
    for k in range(n):
        x = xa + (xb - xa) * (k + 0.5) / n
        for z, w, h, lights in rows:
            rwin(x, y, z, w, h, 0.0, ny, lights=lights)
        if panels:
            tableau(x, y, panels[0], 2.4, panels[1], 0.0, ny)
    return n


# ------------------------------------------------------------------ the wings: bands, windows, tableaux, roofs, dormers, cresting
for side in (-1, 1):
    xa, xb = sorted((side * 18.5, side * 52.0))
    K.box('brick', xa, 0.0, xb, 16.0, -0.3, 21.0)
    bands(rect(xa, 0.0, xb, 16.0), ((7.9, 0.4), (17.2, 0.45)), cornice=21.0)
    n = row_windows(xa, xb, 0.0, 4.2, ((2.4, 1.6, 4.0, 2), (9.0, 2.0, 7.4, 2)), panels=(17.8, 2.1))
    K.prism_x('slate', xa, xb, coursed_profile(-0.5, 16.5, 21.05, 8.0, 31.6, 7, lip=0.12))
    crest(xa + 0.5, 8.0, xb - 0.5, 8.0, 31.6)
    for k in range(int((xb - xa) / 6.6)):
        x = xa + 3.3 + 6.6 * k
        K.dormer(x, 1.6, 21.5, 1.6, 2.6, 0.0, -1.0, wall='stone', roof='slate', glass='glass', out=1.65)

# ------------------------------------------------------------------ the corner pavilions under their high roofs
for side in (-1, 1):
    xa, xb = sorted((side * 52.0, side * 66.0))
    K.box('brick', xa, -3.0, xb, 13.0, -0.3, 24.0)
    bands(rect(xa, -3.0, xb, 13.0), ((7.9, 0.4), (17.2, 0.45)), cornice=24.0)
    row_windows(xa + 0.8, xb - 0.8, -3.0, 4.0, ((2.4, 1.6, 4.0, 2), (9.0, 2.0, 7.4, 2), (19.0, 1.4, 3.0, 0)))
    xo = xa if side < 0 else xb                                         # the outer side, seen from the plein on the left
    for yy in (1.0, 5.0, 9.0):
        for z, w, h, lights in ((2.4, 1.6, 4.0, 2), (9.0, 2.0, 7.4, 2), (19.0, 1.4, 3.0, 0)):
            rwin(xo, yy, z, w, h, float(side), 0.0, lights=lights)
    K.hip('slate', xa, -3.0, xb, 13.0, 24.05, 14.0, over=0.5)
    cx = (xa + xb) / 2
    K.dormer(cx, -1.6, 24.6, 1.8, 2.8, 0.0, -1.0, wall='stone', roof='slate', glass='glass', out=2.0)
    K.dormer(xo - side * 1.6, 5.0, 24.6, 1.8, 2.8, float(side), 0.0, wall='stone', roof='slate', glass='glass', out=2.0)
    for px, py in ((xa, -3.0), (xb, -3.0), (xa, 13.0), (xb, 13.0)):
        K.pinnacle(px, py, 24.0, 4.2, 0.9, shaft='stone', top='stone')
    K.box('iron', cx - 0.08, 4.92, cx + 0.08, 5.08, 37.6, 40.6)
    FIN.append((PL.p(cx, 5.0, 38.6), 0.4 * S, 1.2))
    FIN.append((PL.p(cx, 5.0, 40.7), 0.22 * S, 1.0))

# ------------------------------------------------------------------ the central block over the passage
CY0, CY1 = -2.0, 18.0
prof = [(-9.5, -0.3), (-4.4, -0.3), (-4.4, 5.5)] + [(4.4 * math.cos(t), 5.5 + 4.4 * math.sin(t)) for t in (math.pi * (1 - k / 16) for k in range(17))] + \
       [(4.4, -0.3), (9.5, -0.3), (9.5, 26.0), (-9.5, 26.0)]
K.prism_y('brick', CY0, CY1, prof)
K.box('pave', -4.38, CY0 - 0.5, 4.38, CY1 + 0.5, -0.3, 0.03)
for s in (-1, 1):                                                       # the bays of arches down the passage's sides
    for yy in (1.5, 6.0, 10.5, 15.0):
        K.relief('stone', s * 4.4, yy, -float(s), 0.0, -0.1, 0.3, [(a, 0.6 + b) for a, b in K.arch_band(3.4, 4.6, 2.7, 4.25, 'round')])
        K.relief('reveal', s * 4.4, yy, -float(s), 0.0, -0.1, 0.08, [(a, 0.6 + b) for a, b in window_outline(2.7, 4.25, 'round')])
K.relief('stone', 0.0, CY0, 0.0, -1.0, -0.1, 0.6, [(a, -0.3 + b) for a, b in K.arch_band(10.6, 11.4, 8.8, 10.2, 'round')])
for k in range(15):                                                     # its ring of voussoirs, stone and brick by turns
    t0, t1 = math.pi * (1 - (k + 0.05) / 15), math.pi * (1 - (k + 0.95) / 15)
    r1 = 5.5 if k != 7 else 6.0
    pts = [(4.42 * math.cos(t0), 5.5 + 4.42 * math.sin(t0)), (r1 * math.cos(t0), 5.5 + r1 * math.sin(t0)), (r1 * math.cos(t1), 5.5 + r1 * math.sin(t1)),
           (4.42 * math.cos(t1), 5.5 + 4.42 * math.sin(t1))]
    K.relief('stone' if k % 2 == 0 else 'brick', 0.0, CY0, 0.0, -1.0, 0.4, 0.78 if k == 7 else 0.7, pts[::-1])
bands(rect(-9.5, CY0, 9.5, CY1), ((7.9, 0.4), (17.2, 0.45)), cornice=26.0)
for x in (-5.0, 0.0, 5.0):
    rwin(x, CY0, 11.4, 2.4, 5.4, 0.0, -1.0, lights=2)
rwin(0.0, CY0, 18.6, 6.0, 5.4, 0.0, -1.0, lights=4, transom=0.55)
for x in (-7.4, 7.4):
    tableau(x, CY0, 18.9, 1.9, 4.6, 0.0, -1.0)
K.stepped_gable('brick', -9.5, CY0, 9.5, CY0, 26.0, 13.6, steps=5, d0=-0.4, d1=1.4, coping='stone')
K.prism_y('slate', CY0 + 1.0, CY1, coursed_profile(-9.9, 9.9, 26.05, 0.0, 38.4, 7, lip=0.12))
K.relief('stone', 0.0, CY0 - 1.4, 0.0, -1.0, -0.1, 0.45, [(a, 28.0 + b) for a, b in K.arch_band(4.2, 4.8, 3.2, 4.3, 'round')])
K.opening('glass', 0.0, CY0 - 1.4, 28.0, 3.2, 4.3, 0.0, -1.0, 'round', 0.1)
K.relief('stone', 0.0, CY0 - 1.4, 0.0, -1.0, -0.05, 0.3, quad(-0.11, 28.0, 0.11, 30.8))
crest(0.0, CY0 + 2.0, 0.0, CY1 - 0.5, 38.4)

# ------------------------------------------------------------------ the two towers: belfries, corner turrets, spires with dormers, lanterns
for side in (-1, 1):
    tx = side * 14.0
    x0, x1, y0, y1 = tx - 4.5, tx + 4.5, CY0 - 1.0, CY0 + 8.0
    ty = (y0 + y1) / 2
    K.box('brick', x0, y0, x1, y1, -0.3, 40.0)
    bands(rect(x0, y0, x1, y1), ((7.9, 0.4), (17.2, 0.45), (26.0, 0.45), (31.6, 0.5)), cornice=40.0)
    xo = x0 if side < 0 else x1
    for fx, fy, nx, ny in ((tx, y0, 0.0, -1.0), (xo, ty, float(side), 0.0)):
        if ny:
            rwin(fx, fy, 1.0, 2.6, 4.6, nx, ny, lights=0, transom=0.0)
            K.opening('door', fx, fy, 1.0, 2.6, 3.4, nx, ny, 'rect', 0.16)
            rwin(fx, fy, 9.0, 1.9, 7.4, nx, ny, lights=2)
        rwin(fx, fy, 19.8, 1.9, 4.8, nx, ny, lights=2)
        for u in (-1.6, 1.6):                                           # the belfry's louvred openings
            bx, by = fx - ny * u, fy + nx * u
            K.relief('stone', bx, by, nx, ny, -0.1, 0.45, [(a, 32.6 + b) for a, b in K.arch_band(2.5, 6.0, 1.8, 5.6, 'round')])
            K.opening('shade', bx, by, 32.6, 1.8, 5.6, nx, ny, 'round', 0.1)
            for j in range(6):
                K.relief('louvre', bx, by, nx, ny, -0.05, 0.22, quad(-0.9, 33.0 + 0.72 * j, 0.9, 33.18 + 0.72 * j))
        tableau(fx, fy, 27.0, 3.0, 3.6, nx, ny)
    for sx in (-1, 1):                                                  # round corner turrets with their caps
        for sy in (-1, 1):
            px, py = tx + sx * 4.3, ty + sy * 4.3
            cylinder(f'rkTurret{side}{sx}{sy}', BRICK, 0.85 * S, 5.6 * S, PL.p(px, py, 37.0), segs=12)
            lathe(f'rkTurretRing{side}{sx}{sy}', STONE, [(1.05 * S, 0.0), (1.05 * S, 0.4 * S)], PL.p(px, py, 42.2), segs=12)
            lathe(f'rkTurretCap{side}{sx}{sy}', SLATE, [(1.1 * S, 0.0), (0.0, 4.2 * S)], PL.p(px, py, 42.6), segs=12)
            FIN.append((PL.p(px, py, 47.0), 0.22 * S, 1.2))
    # the spire: a tall slate pyramid flaring at its foot, a gabled dormer on each face, the open lantern, spirelet, vane
    lathe(f'rkSpire{side}', SLATE, [(6.6 * S, 0.0), (5.0 * S, 1.6 * S), (2.0 * S, 14.0 * S), (1.2 * S, 18.0 * S)], (0, 0, 0), segs=4,
          matrix=Matrix.Translation(PL.p(tx, ty, 40.2)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        hs = (5.0 - 3.0 * (46.2 - 41.8) / 12.4) / 2 ** 0.5
        K.dormer(tx + nx * hs, ty + ny * hs, 43.6, 1.3, 2.6, nx, ny, wall='stone', roof='slate', glass='shade', out=1.35)
    for j in range(8):                                                  # the open lantern: its posts between rings
        a = math.pi / 8 + 2 * math.pi * j / 8
        K.box('stone', tx + 1.0 * math.cos(a) - 0.13, ty + 1.0 * math.sin(a) - 0.13, tx + 1.0 * math.cos(a) + 0.13, ty + 1.0 * math.sin(a) + 0.13, 58.4, 60.6)
    lathe(f'rkLanternBase{side}', STONE, [(1.35 * S, 0.0), (1.35 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(tx, ty, 58.1), segs=8)
    lathe(f'rkLanternCore{side}', SHADE, [(0.75 * S, 0.0), (0.75 * S, 2.2 * S), (0.0, 2.2 * S)], PL.p(tx, ty, 58.4), segs=8)
    lathe(f'rkLanternTop{side}', STONE, [(1.4 * S, 0.0), (1.4 * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(tx, ty, 60.6), segs=8)
    lathe(f'rkSpirelet{side}', SLATE, [(1.2 * S, 0.0), (0.0, 6.0 * S)], PL.p(tx, ty, 60.95), segs=8)
    K.box('gilt', tx - 0.07, ty - 0.07, tx + 0.07, ty + 0.07, 66.5, 69.4)
    K.box('gilt', tx - 0.05, ty - 0.9, tx + 0.05, ty + 0.3, 68.0, 68.8)
    FIN.append((PL.p(tx, ty, 67.2), 0.34 * S, 1.0))

K.build(ROLES, 'rk')
blob_cloud('rkGiltBalls', GILT, FIN, subdivisions=2)

# ------------------------------------------------------------------ the pool in its stone kerb
KP = Kit(PL)
KP.band('stone', rect(POND[0], POND[2], POND[1], POND[3]), -0.4, 0.5, 0.7)
KP.band('stone', rect(POND[0] - 0.7, POND[2] - 0.7, POND[1] + 0.7, POND[3] + 0.7), -0.4, 0.18, 0.3)
KP.box('water', POND[0] + 0.02, POND[2] + 0.02, POND[1] - 0.02, POND[3] - 0.02, -0.4, 0.28)
KP.build(ROLES, 'rkPool')

MT = Matrix.Translation(Vector((0.0, 0.0, Z0 * S)))
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = MT @ ob.matrix_world


# ------------------------------------------------------------------ plane trees grouped at the sides, bicycles, visitors
def groves(groups):
    pts = [(*PL.xy(x, y), r * S) for x, y, r in groups]

    def mask(xs, ys):
        return max(1.0 - math.hypot(xs - cx, ys - cy) / r for cx, cy, r in pts) + 0.22 * scenery._nz(xs * 2.4, ys * 2.4, 6.6)
    return mask


TREES = [(-44.0, -34.0, 10.0), (-50.0, -62.0, 9.0), (44.0, -34.0, 10.0), (50.0, -62.0, 9.0), (-30.0, -82.0, 6.0), (30.0, -82.0, 6.0)]
wood(land, groves(TREES), kind='broadleaf', size=0.06, density=2.2, cap=110, seed=29, colours=('#4f8236', '#5b8f3e', '#467530'), gaps=0.06, edge=0.0)
grass_drifts(land, None, size=0.02, density=1.2, cap=500, seed=5, colours=('#5f9a3c', '#74a648', '#558f36'))

BIKES = {}


def wires(name, mat, lines, radius):
    """Many thin round rods as one curve: bicycles."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 1
    for pts in lines:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for i, q in enumerate(pts):
            sp.points[i].co = (*q, 1)
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bicycle(x, y, ang, colour):
    """A city bike standing at (x, y) metres, pointing along ang (radians)."""
    d = Vector((math.cos(ang), math.sin(ang), 0.0))

    def at(u, v):
        return PL.p(x + d.x * u, y + d.y * u, Z0 + v)
    rw = 0.55
    lines = BIKES.setdefault(colour, [])
    for cu in (-0.85, 0.85):
        lines.append([at(cu + rw * math.cos(2 * math.pi * k / 14), rw + rw * math.sin(2 * math.pi * k / 14)) for k in range(15)])
    lines.append([at(-0.85, rw), at(-0.1, rw), at(0.55, 1.25), at(-0.25, 1.25), at(-0.1, rw)])
    lines.append([at(0.55, 1.25), at(0.85, rw)])
    lines.append([at(0.5, 1.25), at(0.62, 1.55), at(0.45, 1.62)])
    lines.append([at(-0.35, 1.45), at(-0.05, 1.45)])


COLOURS = ('black', 'red', 'black', 'blue', 'black', 'green', 'black', 'yellow', 'black')
for side in (-1, 1):
    for k in range(9):
        bicycle(side * (22.0 + 1.2 * k), -5.5, math.pi / 2, COLOURS[(k + (side > 0) * 4) % len(COLOURS)])
bicycle(-1.6, 3.0, math.pi / 2, 'red')
bicycle(1.8, -9.0, -math.pi / 2, 'black')
for colour, lines in BIKES.items():
    wires('rkBikes' + colour.title(), IRON if colour == 'black' else M[colour], lines, 0.05 * S)
SPOTS = [(-15.0, -12.0), (-1.5, 1.5), (16.0, -10.0), (-12.5, -30.0), (12.6, -45.0), (-12.8, -55.0), (12.4, -24.0), (-26.0, -20.0), (30.0, -18.0),
         (24.0, -48.0), (-3.0, -11.0), (3.5, -13.5)]
KQ = Kit(PL)
KQ.people([(x, y, Z0) for x, y in SPOTS], PL.people_scale(1.5), seed=1885)
KQ.build({'dark': SHADE}, 'rkPeople')

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('rijksmuseum')
