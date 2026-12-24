# Robben Island in Table Bay, in the high-quality look (hq.py, parts.py), laid out in metres: the Maximum
# Security Prison and the shore by its harbour, not the whole island. Behind a mesh fence with coils of
# razor wire and concrete watchtowers at its corners, the prison's long single-storey blocks of grey
# rubble stone under low corrugated-iron roofs, rows of small barred windows high in their walls, joined
# by the flat-roofed spine corridor: B-Section with its courtyard in front, where the prisoners broke
# stones and kept a garden along the wall, the other sections and the administration block; the gatehouse
# with its welcome board over the gate. On the rise beside it the lighthouse, a white tower with its
# gallery and lantern, the keepers' cottages below. In front the low rocky shore with surf, the harbour
# pier with the ferry tied up, the road up to the gate, scrub and sand, visitors.
# Run: blender -b --factory-startup -P robben-island.py -- robben-island-1024.png 1024 robben-island.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1964)
PL = Plan(0.040, origin=(0.0, 0.0))
S = PL.S


def iron(name, axis):
    """Corrugated iron roofing, weathered grey, its ridges running down the slope (spaced along `axis`)."""
    mat = material(name, '#8f9496', 0.5, vary='#848a8c', vary_scale=8, metallic=0.35)
    return banded(mat, axis, 2 * math.pi / (20.0 * 0.15 * S), strength=0.35, profile='SIN')


M['rbScrub'] = material('rbScrub', '#8a9467', 0.95, vary='#7a8559', vary_scale=10, bump=0.4, bump_scale=200)
M['rbGravel'] = material('rbGravel', '#bdb5a4', 0.95, vary='#b0a895', vary_scale=40, bump=0.3, bump_scale=300)
M['rbSand'] = material('rbSand', '#d9ccaa', 0.95, vary='#cdbf9c', vary_scale=30, bump=0.25, bump_scale=300)
M['rbRock'] = material('rbRock', '#5f5c57', 0.9, vary='#6d6a64', vary_scale=30, bump=0.5, bump_scale=120)
M['rbTar'] = material('rbTar', '#5a5b5c', 0.85, vary='#626364', vary_scale=20)
M['rbWater'] = material('rbWater', '#2f6f86', 0.06, vary='#3a7d93', vary_scale=3, bump=0.06, bump_scale=40, coat=0.8)
M['rbFoam'] = material('rbFoam', '#eef2f2', 0.5)
M['rbStone'] = rubble('rbStone', '#7d7b76', '#b3b0aa', 0.45, 0.3, S, vary='#6e6c67', joint=0.06)
M['rbRender'] = material('rbRender', '#d6d2c8', 0.85, vary='#ccc8bd', vary_scale=8, bump=0.1, bump_scale=160)
M['rbConcrete'] = material('rbConcrete', '#a9a69f', 0.85, vary='#9e9b93', vary_scale=30, bump=0.2, bump_scale=200)
M['rbIronX'] = iron('rbIronX', 'X')
M['rbIronY'] = iron('rbIronY', 'Y')
M['rbDark'] = material('rbDark', '#26282a', 0.9)
M['rbBar'] = material('rbBar', '#9a9c9e', 0.5, metallic=0.5)
M['rbWire'] = material('rbWire', '#4a4d50', 0.4, metallic=0.7)
M['rbMesh'] = material('rbMesh', '#9a9c9e', 0.6, metallic=0.4)
M['rbMesh'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.3
M['rbWhite'] = material('rbWhite', '#f1f0ec', 0.6)
M['rbGlass'] = material('rbGlass', '#2c3539', 0.1, coat=0.6)
M['rbDome'] = material('rbDome', '#55605f', 0.45, metallic=0.5)
M['rbSoil'] = material('rbSoil', '#6b5340', 0.95)
M['rbPlant'] = material('rbPlant', '#5f8a3a', 0.85, vary='#709a45', vary_scale=20)
M['rbBush'] = material('rbBush', '#6f7d4f', 0.9, vary='#7c8a5a', vary_scale=14)
M['rbHull'] = material('rbHull', '#f0f0ec', 0.5)
M['rbStripe'] = material('rbStripe', '#2f6f9a', 0.5)
M['rbRoofT'] = material('rbRoofT', '#5c6166', 0.7)


# ------------------------------------------------------------------ the ground: the sea, the rocky shore, the low island, the lighthouse's rise
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


ZI = 1.5                                          # the island's level
LHX, LHY = 31.0, -1.0                             # the lighthouse
P0, P1 = (-19.0, -21.0), (-1.0, -17.0)            # the road from the pier to the gate


def shore(X):
    return -21.0 + 2.0 * math.sin(X / 6.5 + 0.4) + 1.2 * math.sin(X / 2.9)


def H(X, Y):
    d = Y - shore(X)
    if d < -3.0:
        return -2.0
    if d < 0.0:
        return -2.0 + 2.6 * smooth((d + 3.0) / 3.0)
    h = 0.6 + (ZI - 0.6) * smooth(d / 4.0)
    return h + 3.2 * math.exp(-((X - LHX) ** 2 + (Y - LHY) ** 2) / 98.0)


def road_dist(X, Y):
    (ax, ay), (bx, by) = P0, P1
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(X - ax - t * dx, Y - ay - t * dy)


FX0, FX1, FY0, FY1 = -26.5, 22.0, -15.0, 20.5     # the prison's fence


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = Y - shore(X)
    if d < 0.8:
        return 3
    if road_dist(X, Y) < 2.4:
        return 4
    if FX0 < X < FX1 and FY0 < Y < FY1:
        return 1
    if d < 3.5:
        return 2
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['rbScrub'], M['rbGravel'], M['rbSand'], M['rbRock'], M['rbTar']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
XS = [-60.0 + 2.0 * k for k in range(61)]
K.clipped('water', [(x, shore(x) - 0.4) for x in XS] + [(60.0, -60.0), (-60.0, -60.0)], -2.1, -0.15)
for k in range(150):                              # rocks along the shore, surf breaking on them
    x = rng.uniform(-42.0, 42.0)
    y = shore(x) + rng.uniform(-1.6, 1.4)
    if PL.r(x, y) > PL.reach - 1.2 or abs(x + 19.0) < 3.5:
        continue
    K.blob('rock', x, y, H(x, y) + 0.1, rng.uniform(0.5, 1.1), 0.55)
    if rng.random() < 0.35:
        K.blob('foam', x + rng.uniform(-0.6, 0.6), y - 1.2, -0.15, rng.uniform(0.6, 1.0), 0.12)

# ------------------------------------------------------------------ the harbour pier, the ferry, the road
PX0, PX1, PY0 = -21.0, -17.0, -29.5
K.box('concrete', PX0, PY0, PX1, shore(-19.0) + 2.0, -2.2, 0.9)
K.box('concrete', PX0 - 0.2, PY0 - 0.2, PX1 + 0.2, shore(-19.0) + 2.0, 0.9, 1.05)
for y in (-28.4, -25.6):                   # bollards
    lathe(f'bollard{y:.0f}', M['rbDome'], [(0.22 * S, 0.0), (0.18 * S, 0.45 * S), (0.26 * S, 0.55 * S), (0.0, 0.6 * S)], PL.p(PX1 - 0.4, y, 1.05), segs=14, smooth=True)
BX0, BX1, BY, BW = 4.0, 16.5, -27.6, 5.6         # the ferry coming in, a white catamaran, its bows to the pier
for hy in (BY - BW * 0.32, BY + BW * 0.32):
    K.solid('hull', [(BX0 + 1.8, hy - 0.9), (BX1, hy - 0.9), (BX1, hy + 0.9), (BX0 + 1.8, hy + 0.9), (BX0, hy)], -0.8, 0.9)
K.solid('hull', [(BX0 + 1.0, BY - BW / 2), (BX1 - 0.2, BY - BW / 2), (BX1 - 0.2, BY + BW / 2), (BX0 + 1.0, BY + BW / 2), (BX0 + 0.2, BY)], 0.9, 1.5)
K.solid('stripe', [(BX0 + 1.0, BY - BW / 2 - 0.03), (BX1 - 0.17, BY - BW / 2 - 0.03), (BX1 - 0.17, BY + BW / 2 + 0.03), (BX0 + 1.0, BY + BW / 2 + 0.03), (BX0 + 0.15, BY)], 0.9, 1.2)
K.box('hull', BX0 + 2.4, BY - BW / 2 + 0.4, BX1 - 1.4, BY + BW / 2 - 0.4, 1.5, 3.6)
K.box('glass', BX0 + 2.8, BY - BW / 2 + 0.36, BX1 - 1.8, BY + BW / 2 - 0.36, 2.3, 3.1)
K.box('hull', BX0 + 3.0, BY - 1.6, BX0 + 6.6, BY + 1.6, 3.6, 5.2)                  # the wheelhouse
K.box('glass', BX0 + 2.96, BY - 1.64, BX0 + 5.0, BY + 1.64, 4.3, 4.9)
K.box('dark', BX0 + 2.8, BY - 1.8, BX0 + 6.8, BY + 1.8, 5.2, 5.35)
K.box('dark', BX0 + 8.0, BY - 0.15, BX0 + 8.3, BY + 0.15, 3.6, 6.4)              # the mast
for k in range(14):                               # its wake
    x, y = BX1 + 0.6 + 0.75 * k + rng.uniform(-0.2, 0.2), BY + rng.choice((-1, 1)) * (1.2 + 0.18 * k)
    if PL.r(x, y) < PL.reach - 1.5:
        K.blob('foam', x, y, -0.15, 0.7 - 0.025 * k, 0.12)

# ------------------------------------------------------------------ the prison
def iron_roof(x0, y0, x1, y1, h, rise, along):
    """A low gabled roof of corrugated iron over a block, its ridge along x or y, a capping on the ridge."""
    o = 0.5
    if along == 'x':
        ym = (y0 + y1) / 2
        K.prism_x('ironX', x0 - o, x1 + o, [(y0 - o, h - 0.2), (y1 + o, h - 0.2), (y1 + o, h - 0.05), (ym, h + rise), (y0 - o, h - 0.05)])
        K.box('rcap', x0 - o, ym - 0.25, x1 + o, ym + 0.25, h + rise - 0.25, h + rise + 0.08)
    else:
        xm = (x0 + x1) / 2
        K.prism_y('ironY', y0 - o, y1 + o, [(x0 - o, h - 0.2), (x1 + o, h - 0.2), (x1 + o, h - 0.05), (xm, h + rise), (x0 - o, h - 0.05)])
        K.box('rcap', xm - 0.25, y0 - o, xm + 0.25, y1 + o, h + rise - 0.25, h + rise + 0.08)


def cell_block(x0, y0, x1, y1, h, along, k, faces=('front',), doors=()):
    """A long single-storey block of grey rubble stone: its concrete footing and eaves band, a row of small
    barred windows high in the walls named in faces, doors, and its low corrugated-iron roof."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone', x0, y0, x1, y1, ZI - 0.3, ZI + h)
    K.band('concrete', out, ZI - 0.3, ZI + 0.5 + 0.01 * k, 0.1)
    K.band('render', out, ZI + h - 0.35, ZI + h, 0.08)
    sides = {'front': (x0, y0, x1, y0), 'back': (x1, y1, x0, y1), 'left': (x0, y1, x0, y0), 'right': (x1, y0, x1, y1)}
    for face in faces:
        ax, ay, bx, by = sides[face]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        n = int(L / 2.4)
        for j in range(n):
            t = (j + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            K.opening('render', x, y, ZI + 2.0, 1.2, 1.1, nx, ny, 'rect', 0.24)
            K.opening('dark', x, y, ZI + 2.1, 0.9, 0.9, nx, ny, 'rect', 0.3)
            for b in (-0.3, 0.0, 0.3):
                K.opening('bar', x - ny * b, y + nx * b, ZI + 2.1, 0.07, 0.9, nx, ny, 'rect', 0.34)
    for face, u in doors:
        ax, ay, bx, by = sides[face]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        K.opening('render', ax + (bx - ax) * u, ay + (by - ay) * u, ZI, 1.5, 2.4, nx, ny, 'rect', 0.24)
        K.opening('dark', ax + (bx - ax) * u, ay + (by - ay) * u, ZI, 1.1, 2.2, nx, ny, 'rect', 0.3)
        for b in (-0.35, 0.0, 0.35):
            K.opening('bar', ax + (bx - ax) * u - ny * b, ay + (by - ay) * u + nx * b, ZI, 0.08, 2.2, nx, ny, 'rect', 0.36)
    iron_roof(x0, y0, x1, y1, ZI + h, 1.3, along)


cell_block(-24.0, -3.0, -7.0, 3.0, 4.2, 'x', 0, faces=('front', 'left'), doors=(('front', 0.5),))      # B-Section
cell_block(-24.0, 8.0, -7.0, 14.0, 4.2, 'x', 1, faces=('front', 'left'), doors=(('front', 0.3),))      # C-Section
cell_block(-2.0, 0.0, 18.0, 6.0, 4.2, 'x', 2, faces=('front',), doors=(('front', 0.15),))              # A-Section
cell_block(-2.0, 10.0, 18.0, 16.0, 4.2, 'x', 3, faces=('front',))                                     # D-Section
cell_block(-24.0, 16.0, -10.0, 19.0, 3.6, 'x', 4)                                                       # the kitchens
SP = [(-7.0, -3.0), (-2.0, -3.0), (-2.0, 17.0), (-7.0, 17.0)]                                          # the spine corridor, flat-roofed
K.box('render', -7.0, -3.0, -2.0, 17.0, ZI - 0.3, ZI + 3.8)
K.band('render', SP, ZI + 3.5, ZI + 4.25, 0.15)
K.box('rcap', -6.85, -2.85, -2.15, 16.85, ZI + 3.75, ZI + 3.95)
for y in (-0.5, 5.0, 9.0, 14.0):
    K.opening('dark', -7.0, y, ZI + 2.0, 1.0, 0.9, -1.0, 0.0, 'rect', 0.3)
AD = [(3.0, -11.0), (18.0, -11.0), (18.0, -5.0), (3.0, -5.0)]                                          # the administration block, rendered
K.box('render', 3.0, -11.0, 18.0, -5.0, ZI - 0.3, ZI + 4.0)
K.band('concrete', AD, ZI - 0.3, ZI + 0.5, 0.1)
K.hip('ironY', 3.0, -11.0, 18.0, -5.0, ZI + 4.0, 1.6, over=0.6)
for x in (5.0, 7.6, 12.8, 15.4):
    K.window(x, -11.0, ZI + 1.2, 1.4, 1.4, 0.0, -1.0, frame='render', glass='glass', sill=True, depth=0.25)
K.opening('dark', 10.2, -11.0, ZI, 1.6, 2.4, 0.0, -1.0, 'rect', 0.3)

# B-Section's courtyard: its high side walls, the mesh in front, the garden along the cell block
for x in (-24.3, -7.0):
    K.box('stone', x, -12.0, x + 0.3, -3.0, ZI - 0.3, ZI + 3.6)
    K.box('concrete', x - 0.05, -12.0, x + 0.35, -3.0, ZI + 3.6, ZI + 3.75)
K.box('soil', -22.6, -4.8, -8.6, -3.4, ZI - 0.1, ZI + 0.25)
K.box('concrete', -22.8, -5.0, -8.4, -4.8, ZI - 0.1, ZI + 0.35)
for k in range(19):
    K.blob('plant', -22.0 + 0.72 * k, -4.1 + rng.uniform(-0.2, 0.2), ZI + 0.5, rng.uniform(0.3, 0.45), 0.9)
for k in range(9):                                # heaps of broken stone in the yard
    K.blob('rock', -21.0 + 1.6 * k, -9.0 + rng.uniform(-0.5, 0.5), ZI, rng.uniform(0.4, 0.6), 0.5)


def fence(points, h=4.0, wire=True, name='fence'):
    """A mesh fence on concrete posts along the points, a coil of razor wire along its top."""
    for k, ((ax, ay), (bx, by)) in enumerate(zip(points, points[1:])):
        L = math.hypot(bx - ax, by - ay)
        a = math.atan2(by - ay, bx - ax)
        K.turned_box('mesh', (ax + bx) / 2, (ay + by) / 2, L, 0.06, ZI - 0.1, ZI + h, a)
        for j in range(int(L / 3.0) + 1):
            t = j / max(1, int(L / 3.0))
            K.box('post', ax + (bx - ax) * t - 0.13, ay + (by - ay) * t - 0.13, ax + (bx - ax) * t + 0.13, ay + (by - ay) * t + 0.13, ZI - 0.3, ZI + h + 0.3)
        if wire:
            n = int(L / 0.55)
            ux, uy = math.cos(a), math.sin(a)
            pts = []
            for i in range(n * 6 + 1):
                u = L * i / (n * 6)
                ph = 2 * math.pi * i / 6
                pts.append(PL.p(ax + ux * u - uy * 0.35 * math.cos(ph), ay + uy * u + ux * 0.35 * math.cos(ph), ZI + h + 0.45 + 0.35 * math.sin(ph)))
            tube(f'{name}Wire{k}', M['rbWire'], pts, 0.03 * S)


fence([(-5.0, FY0), (FX0, FY0), (FX0, FY1), (FX1, FY1), (FX1, FY0), (3.0, FY0)])
fence([(-24.3, -12.0), (-7.0, -12.0)], h=3.6, wire=False, name='yard')


def watchtower(x, y, k):
    """A concrete watchtower: its shaft, the guards' cabin with a band of windows, the flat roof."""
    K.box('concrete', x - 1.1, y - 1.1, x + 1.1, y + 1.1, ZI - 0.3, ZI + 6.5)
    K.box('concrete', x - 1.8, y - 1.8, x + 1.8, y + 1.8, ZI + 6.5, ZI + 9.2 + 0.01 * k)
    K.box('glass', x - 1.84, y - 1.84, x + 1.84, y + 1.84, ZI + 7.4, ZI + 8.6)
    K.box('rcap', x - 2.3, y - 2.3, x + 2.3, y + 2.3, ZI + 9.2 + 0.01 * k, ZI + 9.5 + 0.01 * k)


for k, (x, y) in enumerate(((FX0, FY0), (FX1, FY0), (FX0, FY1), (FX1, FY1))):
    watchtower(x, y, k)

GX0, GX1, GY0, GY1 = -5.0, 3.0, -17.5, -13.0      # the gatehouse, its gate and welcome board
GO = [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)]
K.box('stone', GX0, GY0, GX1, GY1, ZI - 0.3, ZI + 4.8)
K.band('concrete', GO, ZI - 0.3, ZI + 0.5, 0.1)
K.band('render', GO, ZI + 4.4, ZI + 5.3, 0.2)
K.box('rcap', GX0 + 0.1, GY0 + 0.1, GX1 - 0.1, GY1 - 0.1, ZI + 4.75, ZI + 4.95)
K.opening('render', -1.0, GY0, ZI, 3.8, 3.2, 0.0, -1.0, 'rect', 0.3)
K.opening('dark', -1.0, GY0, ZI, 3.2, 2.9, 0.0, -1.0, 'rect', 0.36)
for b in range(-3, 4):
    K.opening('bar', -1.0 + 0.45 * b, GY0, ZI, 0.08, 2.9, 0.0, -1.0, 'rect', 0.42)
K.opening('white', -1.0, GY0, ZI + 3.35, 5.6, 0.95, 0.0, -1.0, 'rect', 0.34)
for z, w in ((ZI + 3.9, 4.6), (ZI + 3.55, 3.6)):
    K.opening('dark', -1.0, GY0, z, w, 0.14, 0.0, -1.0, 'rect', 0.38)

# ------------------------------------------------------------------ the lighthouse and the keepers' cottages
zl = H(LHX, LHY)
lathe('lhTower', M['rbWhite'], [(0.0, 0.0), (2.6 * S, 0.0), (2.6 * S, 0.8 * S), (2.35 * S, 1.0 * S), (2.0 * S, 17.6 * S), (2.5 * S, 17.9 * S), (2.5 * S, 18.3 * S), (0.0, 18.3 * S)],
      PL.p(LHX, LHY, zl - 0.4), segs=40)
lathe('lhLantern', M['rbGlass'], [(0.0, 0.0), (1.55 * S, 0.0), (1.55 * S, 2.4 * S), (0.0, 2.4 * S)], PL.p(LHX, LHY, zl - 0.4 + 18.3), segs=24)
lathe('lhDome', M['rbDome'], [(0.0, 0.0), (1.8 * S, 0.0), (1.75 * S, 0.3 * S), (1.3 * S, 1.1 * S), (0.5 * S, 1.6 * S), (0.15 * S, 1.75 * S), (0.12 * S, 2.6 * S), (0.0, 2.6 * S)],
      PL.p(LHX, LHY, zl - 0.4 + 20.7), segs=24, smooth=True)
tube('lhRail', M['rbDome'], [PL.p(LHX + 2.45 * math.cos(2 * math.pi * j / 32), LHY + 2.45 * math.sin(2 * math.pi * j / 32), zl - 0.4 + 19.3) for j in range(33)], 0.05 * S)
for j in range(4):                                # the lantern's glazing bars
    a = math.pi / 4 * (2 * j + 1)
    K.box('dark', LHX + 1.5 * math.cos(a) - 0.08, LHY + 1.5 * math.sin(a) - 0.08, LHX + 1.5 * math.cos(a) + 0.08, LHY + 1.5 * math.sin(a) + 0.08, zl - 0.4 + 18.3, zl - 0.4 + 20.7)
K.opening('dark', LHX - 0.8, LHY - 2.45, zl, 1.0, 2.2, -0.34, -0.94, 'arch', 0.4)
for z in (6.0, 11.0, 15.0):
    K.opening('dark', LHX - 0.6, LHY - 2.1, zl + z, 0.6, 0.9, -0.28, -0.96, 'rect', 0.4)
for x0, y0, x1, y1 in ((27.0, 5.5, 32.0, 10.0), (26.5, 11.5, 30.5, 15.5)):  # the keepers' cottages, on the slope of the rise
    z0 = min(H(x0, y0), H(x1, y0), H(x0, y1), H(x1, y1))
    K.box('white', x0, y0, x1, y1, z0 - 0.4, z0 + 3.4)
    K.band('render', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0 - 0.4, z0 + 0.5, 0.1)
    for y in (y0 + 1.1, y1 - 1.1):
        K.window(x0, y, z0 + 1.0, 0.9, 1.3, -1.0, 0.0, frame='render', glass='glass', depth=0.2)
    K.opening('dark', x0, (y0 + y1) / 2, z0, 1.0, 2.2, -1.0, 0.0, 'rect', 0.25)
    K.window((x0 + x1) / 2, y0, z0 + 1.0, 0.9, 1.3, 0.0, -1.0, frame='render', glass='glass', depth=0.2)
    K.prism_y('roofT', y0 - 0.4, y1 + 0.4, [(x0 - 0.4, z0 + 3.3), (x1 + 0.4, z0 + 3.3), (x1 + 0.4, z0 + 3.45), ((x0 + x1) / 2, z0 + 3.45 + (x1 - x0) * 0.4), (x0 - 0.4, z0 + 3.45)])
    K.chimney((x0 + x1) / 2, y1 - 1.0, z0 + 3.4 + (x1 - x0) * 0.2, (x1 - x0) * 0.3, 0.7, 'white', 'render')
print('ZL', round(zl, 2))

# ------------------------------------------------------------------ scrub, visitors
for k in range(220):
    x, y = rng.uniform(-40.0, 40.0), rng.uniform(-30.0, 40.0)
    if PL.r(x, y) > PL.reach - 1.2 or y - shore(x) < 4.0 or road_dist(x, y) < 3.2 or (FX0 - 2.5 < x < FX1 + 2.5 and FY0 - 3.5 < y < FY1 + 2.5):
        continue
    if math.hypot(x - LHX, y - LHY) < 4.5 or (25.5 < x < 33.0 and 4.5 < y < 16.5):
        continue
    K.blob('bush', x, y, H(x, y) + 0.2, rng.uniform(0.5, 1.0), 0.6)

spots = [(-14.0, -8.0, ZI), (-12.5, -9.5, ZI), (-16.0, -7.0, ZI), (-1.0, -19.5, H(-1.0, -19.5)), (1.0, -20.0, H(1.0, -20.0)), (-10.0, -19.5, H(-10.0, -19.5)),
         (-19.0, -27.0, 1.05), (-18.6, -24.0, 1.05), (28.5, -3.0, H(28.5, -3.0)), (8.0, -13.0, ZI)]
K.people(spots, PL.people_scale(1.0), seed=1964)

K.build({'stone': M['rbStone'], 'render': M['rbRender'], 'concrete': M['rbConcrete'], 'ironX': M['rbIronX'], 'ironY': M['rbIronY'], 'rcap': M['rbRoofT'],
         'dark': M['rbDark'], 'bar': M['rbBar'], 'mesh': M['rbMesh'], 'post': M['rbConcrete'], 'glass': M['rbGlass'], 'white': M['rbWhite'],
         'soil': M['rbSoil'], 'plant': M['rbPlant'], 'rock': M['rbRock'], 'foam': M['rbFoam'], 'water': M['rbWater'], 'hull': M['rbHull'],
         'stripe': M['rbStripe'], 'roofT': M['rbRoofT'], 'bush': M['rbBush']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the prison's front turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('robben-island')
