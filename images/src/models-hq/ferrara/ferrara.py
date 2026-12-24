# The Castello Estense, Ferrara, Italy, in the high-quality look (hq.py, parts.py), laid out in metres: the
# Este family's moated castle, begun in 1385, its terracotta walls rising straight out of the green water
# of its moat. The four ranges round the courtyard: their battered bases under a white stone cordon, rows of
# windows in white frames, the machicolations of brick corbels carrying the upper storey of the 1500s,
# its white marble balconies, the white cornice and the ring of tiled roofs with tall chimneys. The four
# great corner towers: battered, corbelled out at their tops, their terraces ringed with white marble
# balustrades round the little upper storeys under pyramid roofs. On the west and north the ravelins,
# little battlemented gatehouses in the moat, the fixed bridges to the castle gates and the drawbridges to
# the bank, down, with their lifting beams and chains. The moat's brick walls under white stone parapets,
# the paved streets round it; Savonarola's statue on its pedestal in the square on the west, the covered
# passage over the moat to the Palazzo Municipale with its battlements, the houses round about, street
# lamps along the moat and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ferrara.py -- ferrara-1024.png 1024 ferrara.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1385)
PL = Plan(0.0245, origin=(0.0, 0.0))
S = PL.S

M['feBrick'] = cavity(material('feBrick', '#ad5b3e', 0.85, vary='#a05238', vary_scale=24, bump=0.22, bump_scale=260), 0.02, 0.45)
M['feWhite'] = material('feWhite', '#eee8dc', 0.6, vary='#e2dccf', vary_scale=20, bump=0.12, bump_scale=240)
M['feTile'] = material('feTile', '#8e5236', 0.8, vary='#7f4a31', vary_scale=18, bump=0.25, bump_scale=220)
M['feDark'] = material('feDark', '#2f2b28', 0.8, vary='#26231f', vary_scale=30)
M['feGlass'] = material('feGlass', '#2f3a4c', 0.3, vary='#3a4458', vary_scale=8)
M['feLamp'] = material('feLamp', '#f4ecd0', 0.4)
M['feWood'] = material('feWood', '#6b4a32', 0.8, vary='#5c3f2a', vary_scale=40, bump=0.2, bump_scale=200)
M['feIron'] = material('feIron', '#2e2e31', 0.5)
M['feBronze'] = material('feBronze', '#4b4238', 0.45, vary='#5a5044', vary_scale=10)
M['feWater'] = material('feWater', '#587c5b', 0.12, vary='#4f7253', vary_scale=8)
M['fePaving'] = material('fePaving', '#a8a093', 0.9, vary='#9b9386', vary_scale=60, bump=0.3, bump_scale=400)
M['feCourt'] = material('feCourt', '#c2b8a6', 0.9, vary='#b5ab99', vary_scale=50, bump=0.25, bump_scale=380)
M['feOchre'] = material('feOchre', '#d8a865', 0.85, vary='#cd9d5a', vary_scale=20, bump=0.1, bump_scale=200)
M['feCream'] = material('feCream', '#e8d8b8', 0.85, vary='#ddcdad', vary_scale=20, bump=0.1, bump_scale=200)
M['feShutter'] = material('feShutter', '#5b6e4c', 0.7, vary='#506342', vary_scale=30)

BX, BY = 24.0, 22.0                        # the ranges' outer walls
CX, CY = 14.0, 12.0                        # the courtyard
TX, TY, TH = 25.5, 23.5, 6.5               # the towers: their middles and half width
MX, MY = 42.0, 40.0                        # the moat's outer edge
ZB = -2.4                                  # the foot of the walls, under the water


# ------------------------------------------------------------------ the ground: the moat, the streets, the courtyard
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def in_moat(X, Y):
    return abs(X) < MX + 0.4 and abs(Y) < MY + 0.4 and not (abs(X) < CX - 0.4 and abs(Y) < CY - 0.4)


def height(x, y):
    return -2.0 * S if in_moat(*plan_of(x, y)) else 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if z < -1.0 * S:
        return 2
    if abs(X) < CX and abs(Y) < CY:
        return 1
    return 0


land = ground_tile(height, [M['fePaving'], M['feCourt'], M['feWater']], pick, rings=340, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ccw(pts):
    """The points in anticlockwise order."""
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else list(reversed(pts))


def scarp(outline, z0, z1, out):
    """A battered base: a solid from the outline (anticlockwise) at z1 flaring out by `out` at z0."""
    bm = K.bm('brick')
    top = [bm.verts.new(PL.p(x, y, z1)) for x, y in outline]
    bot = [bm.verts.new(PL.p(x, y, z0)) for x, y in offset_outline(outline, out)]
    n = len(outline)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((bot[k], bot[j], top[j], top[k]))
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))


def corbels(x0, y0, x1, y1, nx, ny, z0, z1, out, step=1.3):
    """Brick corbels along a wall from (x0, y0) to (x1, y1) facing (nx, ny), stepping out to `out` at z1."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, round(length / step))
    for k in range(n):
        t = (k + 0.5) / n
        K.side_prism('brick', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, nx, ny, 0.5, [(-0.1, z0), (0.15, z0), (out, z1), (-0.1, z1)])


def balcony(x, y, z, w, nx, ny, depth=1.1):
    """A white marble balcony on brackets, its balustrade round it, a door behind."""
    K.side_prism('white', x, y, nx, ny, w, [(-0.1, z - 0.3), (depth, z - 0.3), (depth, z), (-0.1, z)])
    for s in (-1.0, 1.0):
        u = s * (w / 2 - 0.35)
        K.side_prism('white', x - ny * u, y + nx * u, nx, ny, 0.3, [(-0.1, z - 1.1), (0.15, z - 1.1), (depth * 0.85, z - 0.3), (-0.1, z - 0.3)])
    hw = w / 2 - 0.25
    K.parapet([(x - ny * -hw + nx * 0.1, y + nx * -hw + ny * 0.1), (x - ny * -hw + nx * (depth - 0.25), y + nx * -hw + ny * (depth - 0.25)),
               (x - ny * hw + nx * (depth - 0.25), y + nx * hw + ny * (depth - 0.25)), (x - ny * hw + nx * 0.1, y + nx * hw + ny * 0.1)],
              z, h=1.0, spacing=0.4, role='white')
    K.window(x, y, z, 1.1, 2.3, nx, ny, frame='white', glass='glass', sill=False, depth=0.3)


def side_points(x0, y0, x1, y1, n):
    """n points spread along a wall, at the middles of n equal parts."""
    return [(x0 + (x1 - x0) * (k + 0.5) / n, y0 + (y1 - y0) * (k + 0.5) / n) for k in range(n)]


# ------------------------------------------------------------------ the four ranges round the courtyard
OUTER = rect(-BX, -BY, BX, BY)
UPPER = rect(-BX - 0.7, -BY - 0.7, BX + 0.7, BY + 0.7)
for x0, y0, x1, y1 in ((-BX, -BY, -CX, BY), (CX, -BY, BX, BY), (-CX, CY, CX, BY), (-CX, -BY, CX, -CY)):
    K.box('brick', x0, y0, x1, y1, ZB, 15.4)
for x0, y0, x1, y1 in ((-BX - 0.7, -BY - 0.7, -CX, BY + 0.7), (CX, -BY - 0.7, BX + 0.7, BY + 0.7), (-CX, CY, CX, BY + 0.7), (-CX, -BY - 0.7, CX, -CY)):
    K.box('brick', x0, y0, x1, y1, 15.4, 20.0)
scarp(OUTER, ZB, 2.5, 1.4)
K.band('white', OUTER, 2.5, 2.9, 0.35)
K.band('white', UPPER, 19.6, 20.0, 0.3)
K.band('white', UPPER, 15.4, 15.6, 0.12)
SIDES = ((-BX, -TY + TH, -BX, TY - TH, -1.0, 0.0), (BX, TY - TH, BX, -TY + TH, 1.0, 0.0),
         (TX - TH, BY, -TX + TH, BY, 0.0, 1.0), (-TX + TH, -BY, TX - TH, -BY, 0.0, -1.0))
for x0, y0, x1, y1, nx, ny in SIDES:
    corbels(x0, y0, x1, y1, nx, ny, 13.6, 15.4, 0.7)
    pts = side_points(x0, y0, x1, y1, 8)
    for j, (x, y) in enumerate(pts):
        if j in (3, 4):
            continue
        K.window(x, y, 4.6, 1.0, 1.6, nx, ny, frame='white', glass='glass', depth=0.3)
        K.window(x, y, 8.8, 1.3, 2.6, nx, ny, frame='white', glass='glass', depth=0.3)
    for j, (x, y) in enumerate(pts):
        if j in (1, 6):
            balcony(x + nx * 0.7, y + ny * 0.7, 16.5, 3.0, nx, ny)
        else:
            K.window(x + nx * 0.7, y + ny * 0.7, 16.6, 1.0, 1.7, nx, ny, frame='white', glass='glass', depth=0.3)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2                                         # windows over the gates
    K.window(mx, my, 8.8, 1.3, 2.6, nx, ny, frame='white', glass='glass', depth=0.3)
for x0, y0, x1, y1, nx, ny in ((-CX, -CY + 2.0, -CX, CY - 2.0, 1.0, 0.0), (CX, CY - 2.0, CX, -CY + 2.0, -1.0, 0.0),
                               (CX - 2.0, CY, -CX + 2.0, CY, 0.0, -1.0), (-CX + 2.0, -CY, CX - 2.0, -CY, 0.0, 1.0)):
    for x, y in side_points(x0, y0, x1, y1, 5):                                   # the courtyard's windows
        for z in (4.0, 9.0, 16.6):
            K.window(x, y, z, 1.1, 2.0, nx, ny, frame='white', glass='glass', depth=0.3)

bm = K.bm('tile')                                                                 # the ring of roofs
rings = []
for hx, hy, z in ((BX + 1.3, BY + 1.3, 19.9), ((BX + CX) / 2, (BY + CY) / 2, 25.0), (CX - 0.6, CY - 0.6, 19.9)):
    rings.append([bm.verts.new(PL.p(x, y, z)) for x, y in rect(-hx, -hy, hx, hy)])
    rings.append([bm.verts.new(PL.p(x, y, z - 0.4)) for x, y in rect(-hx, -hy, hx, hy)])
(ot, ob), (rt, rb), (it, ib) = (rings[0], rings[1]), (rings[2], rings[3]), (rings[4], rings[5])
for k in range(4):
    j = (k + 1) % 4
    bm.faces.new((ot[k], ot[j], rt[j], rt[k]))
    bm.faces.new((rt[k], rt[j], it[j], it[k]))
    bm.faces.new((ob[k], rb[k], rb[j], ob[j]))
    bm.faces.new((rb[k], ib[k], ib[j], rb[j]))
    bm.faces.new((ot[k], ob[k], ob[j], ot[j]))
    bm.faces.new((it[k], it[j], ib[j], ib[k]))
for x, y in ((-19.0, -6.0), (19.0, 6.0), (-6.0, 17.0), (6.0, -17.0), (-19.0, 9.0), (19.0, -9.0)):     # the chimneys
    K.chimney(x, y, 21.0, 6.5, w=1.1, role='brick', cap='white')


# ------------------------------------------------------------------ the corner towers
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        cx, cy = sx * TX, sy * TY
        x0, y0, x1, y1 = cx - TH, cy - TH, cx + TH, cy + TH
        K.box('brick', x0, y0, x1, y1, ZB, 22.0)
        scarp(rect(x0, y0, x1, y1), ZB, 2.5, 1.6)
        K.band('white', rect(x0, y0, x1, y1), 2.5, 2.9, 0.35)
        for fx, fy, nx, ny in ((cx, y0, 0.0, -1.0), (x1, cy, 1.0, 0.0), (cx, y1, 0.0, 1.0), (x0, cy, -1.0, 0.0)):
            corbels(fx + ny * TH, fy - nx * TH, fx - ny * TH, fy + nx * TH, nx, ny, 20.4, 22.0, 0.8)
            if nx == sx or ny == sy:                                              # the faces looking out
                for z in (6.5, 12.5, 17.0):
                    K.window(fx, fy, z, 1.2, 2.2, nx, ny, frame='white', glass='glass', depth=0.3)
                for u in (-3.2, 3.2):
                    K.window(fx + nx * 0.8 - ny * u, fy + ny * 0.8 + nx * u, 23.0, 0.8, 1.5, nx, ny, frame='white', glass='glass', depth=0.3)
        K.box('brick', x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8, 22.0, 25.5)
        K.band('white', rect(x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8), 25.1, 25.5, 0.15)
        K.parapet(rect(x0 - 0.45, y0 - 0.45, x1 + 0.45, y1 + 0.45), 25.5, closed=True, h=1.1, spacing=0.75, role='white')
        K.box('brick', cx - 4.2, cy - 4.2, cx + 4.2, cy + 4.2, 25.5, 30.5)
        K.cornice('white', rect(cx - 4.2, cy - 4.2, cx + 4.2, cy + 4.2), 30.6, out=0.5, h=0.6)
        K.hip('tile', cx - 4.2, cy - 4.2, cx + 4.2, cy + 4.2, 30.55, 4.4, over=0.7)
        for fx, fy, nx, ny in ((cx, cy - 4.2, 0.0, -1.0), (cx + 4.2, cy, 1.0, 0.0), (cx, cy + 4.2, 0.0, 1.0), (cx - 4.2, cy, -1.0, 0.0)):
            K.window(fx, fy, 26.8, 1.0, 2.0, nx, ny, frame='white', glass='glass', depth=0.3)
        lathe(f'towerKnob{sx:+.0f}{sy:+.0f}', M['feWhite'], [(0.0, 0.0), (0.35 * S, 0.2 * S), (0.35 * S, 0.6 * S), (0.0, 0.85 * S)], PL.p(cx, cy, 34.9), segs=12, smooth=True)


# ------------------------------------------------------------------ the gates: bridges, ravelins, drawbridges
def gate(name, wx, wy, nx, ny):
    """The gate in the wall at (wx, wy) facing (nx, ny): its block, the fixed bridge to the ravelin in the
    moat, the ravelin with its battlements, and the drawbridge to the bank, down, on its beams and chains.
    u runs along the wall, v out from it."""
    def at(u, v):
        return wx + nx * v - ny * u, wy + ny * v + nx * u

    def lbox(role, u0, v0, u1, v1, z0, z1):
        K.solid(role, ccw([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]), z0, z1)

    lbox('brick', -2.6, 0.0, 2.6, 1.5, ZB, 6.2)
    lbox('white', -2.75, 0.0, 2.75, 1.65, 6.2, 6.5)
    gx, gy = at(0.0, 1.5)
    K.opening('white', gx, gy, 0.0, 3.8, 5.4, nx, ny, 'round', 0.3)
    K.opening('dark', gx, gy, 0.3, 2.8, 4.6, nx, ny, 'round', 0.4)
    lbox('brick', -2.2, 1.5, 2.2, 4.0, ZB, 0.3)                                   # the fixed bridge
    for s in (-1.0, 1.0):
        lbox('white', s * 1.7, 1.5, s * 2.3, 4.0, 0.3, 1.4)
        ax, ay = at(s * 2.2, 2.75)
        K.opening('dark', ax, ay, -2.0, 1.4, 1.7, -ny * s, nx * s, 'round', 0.2)
    outline = ccw([at(-5.5, 4.0), at(5.5, 4.0), at(5.5, 11.0), at(-5.5, 11.0)])  # the ravelin
    K.solid('brick', outline, ZB, 5.5)
    scarp(outline, ZB, 1.8, 1.0)
    K.band('white', outline, 1.8, 2.1, 0.3)
    K.band('white', outline, 5.2, 5.5, 0.15)
    K.merlons(outline, 5.5, closed=True, w=0.9, h=1.2, step=1.8, depth=0.6, role='brick')
    for v, f in ((11.0, 1.0), (4.0, -1.0)):
        ox, oy = at(0.0, v)
        K.opening('white', ox, oy, 0.0, 3.4, 4.4, nx * f, ny * f, 'round', 0.3)
        K.opening('dark', ox, oy, 0.3, 2.6, 3.7, nx * f, ny * f, 'round', 0.4)
    lbox('wood', -2.0, 11.0, 2.0, 18.8, 0.05, 0.4)                               # the drawbridge
    for s in (-1.0, 1.0):
        sx_, sy_ = at(s * 1.9, 11.0)
        K.opening('dark', sx_, sy_, 1.0, 0.35, 4.0, nx, ny, 'rect', 0.3)
        bar(f'{name}Beam{s:+.0f}', M['feWood'], PL.p(*at(s * 1.9, 10.6), 4.6), PL.p(*at(s * 1.9, 17.9), 4.6), 0.2 * S)
        bar(f'{name}Chain{s:+.0f}', M['feIron'], PL.p(*at(s * 1.9, 17.8), 4.5), PL.p(*at(s * 1.9, 17.8), 0.45), 0.06 * S)


gate('west', -BX, 0.0, -1.0, 0.0)
gate('north', 0.0, BY, 0.0, 1.0)

# the moat's brick walls and the white stone parapets on them, open where the drawbridges land
for y0, y1 in ((-MY, -2.6), (2.6, MY)):
    K.box('brick', -MX - 0.8, y0, -MX, y1, ZB, 0.0)
K.box('brick', -MX - 0.8, -2.6, -MX, 2.6, ZB, -0.05)
K.box('brick', MX, -MY, MX + 0.8, MY, ZB, 0.0)
K.box('brick', -MX - 0.8, -MY - 0.8, MX + 0.8, -MY, ZB, 0.0)
for x0, x1 in ((-MX - 0.8, -2.6), (2.6, MX + 0.8)):
    K.box('brick', x0, MY, x1, MY + 0.8, ZB, 0.0)
K.box('brick', -2.6, MY, 2.6, MY + 0.8, ZB, -0.05)
for y0, y1 in ((-MY + 0.1, -2.6), (2.6, MY - 0.1)):
    K.box('white', -MX - 0.9, y0, -MX + 0.1, y1, 0.0, 1.15)
K.box('white', MX - 0.1, -MY + 0.1, MX + 0.9, MY - 0.1, 0.0, 1.15)
K.box('white', -MX - 0.9, -MY - 0.9, MX + 0.9, -MY + 0.1, 0.0, 1.15)
for x0, x1 in ((-MX - 0.9, -2.6), (2.6, MX + 0.9)):
    K.box('white', x0, MY - 0.1, x1, MY + 0.9, 0.0, 1.15)


# ------------------------------------------------------------------ the town: the Palazzo Municipale and its passage, houses
PM = (-14.0, -55.0, 8.0, -47.0)
K.box('brick', PM[0], PM[1], PM[2], PM[3], -0.2, 16.0)
K.band('white', rect(*PM), 5.0, 5.3, 0.2)
K.band('white', rect(*PM), 15.6, 16.0, 0.15)
K.merlons(rect(*PM), 16.0, closed=True, w=1.0, h=1.4, step=1.9, depth=0.6, role='brick')
K.hip('tile', PM[0] + 0.8, PM[1] + 0.8, PM[2] - 0.8, PM[3] - 0.8, 15.95, 2.6, over=0.0)
for x, y in side_points(PM[2], PM[3], PM[0], PM[3], 6):
    K.opening('dark', x, y, 0.0, 2.0, 3.6, 0.0, 1.0, 'round', 0.3)
    for z in (6.6, 11.0):
        K.window(x, y, z, 1.2, 2.4, 0.0, 1.0, frame='white', glass='glass', depth=0.3)
for x, y in side_points(PM[0], PM[3], PM[0], PM[1], 2):
    for z in (6.6, 11.0):
        K.window(x, y, z, 1.2, 2.4, -1.0, 0.0, frame='white', glass='glass', depth=0.3)
K.box('brick', -10.0, PM[3], -6.0, -BY - 0.7, 7.0, 12.0)                          # the covered passage over the moat
K.band('white', rect(-10.0, PM[3], -6.0, -BY - 0.7), 7.0, 7.3, 0.12)
K.prism_y('tile', PM[3], -BY - 0.7, [(-10.5, 11.7), (-8.0, 14.4), (-5.5, 11.7), (-6.0, 11.7), (-8.0, 14.0), (-10.0, 11.7)])
for y in (-28.0, -34.0, -40.4):
    K.box('brick', -10.2, y - 0.7, -5.8, y + 0.7, ZB, 7.0)
for x, y in side_points(-10.0, -BY - 2.0, -10.0, PM[3] + 1.0, 6):
    K.window(x, y, 8.6, 0.8, 1.6, -1.0, 0.0, frame='white', glass='glass', depth=0.3)


def fits(x0, y0, x1, y1, margin=2.5):
    return all(PL.r(x, y) < PL.reach - margin for x, y in rect(x0, y0, x1, y1))


HOUSES = [(46.0, -18.0, 55.0, -7.0, 13.0, 'ochre', (-1.0, 0.0)), (46.0, -5.0, 55.0, 6.0, 15.0, 'cream', (-1.0, 0.0)),
          (46.0, 8.0, 55.0, 18.0, 12.0, 'ochre', (-1.0, 0.0)), (-30.0, -56.0, -18.0, -47.0, 13.0, 'cream', (0.0, 1.0)),
          (12.0, -56.0, 24.0, -47.0, 14.0, 'ochre', (0.0, 1.0))]
for x0, y0, x1, y1, h, wall, front in HOUSES:
    if fits(x0, y0, x1, y1):
        K.house(x0, y0, x1, y1, h, wall, roof='tile', trim='white', front=front, shutters='shutter', door='dark', glass='glass')

# Savonarola on his pedestal in the square on the west
K.box('white', -52.6, -15.6, -49.4, -12.4, -0.2, 0.6)
K.box('white', -52.0, -15.0, -50.0, -13.0, 0.6, 3.6)
K.box('white', -52.2, -15.2, -49.8, -12.8, 3.6, 3.85)
lathe('savonarola', M['feBronze'], [(0.62 * S, 0.0), (0.5 * S, 1.4 * S), (0.38 * S, 2.1 * S), (0.0, 2.15 * S)], PL.p(-51.0, -14.0, 3.85), segs=12)
K.blob('bronze', -51.0, -14.0, 6.25, 0.3, 1.1)
bar('savonarolaArm', M['feBronze'], PL.p(-51.0, -14.0, 5.5), PL.p(-51.0, -14.9, 6.3), 0.12 * S)

for k in range(-2, 3):                                                            # lamps along the moat
    K.lamp(-MX - 2.2, k * 14.0 + 7.0, h=4.5, role='iron')
    K.lamp(k * 15.0 + 7.5, MY + 2.2, h=4.5, role='iron')
SPOTS = [(-56.0, 2.0), (-45.5, 13.0), (-58.0, -6.0), (-12.0, 52.0), (10.0, 54.0), (-34.0, 46.0), (22.0, 50.0), (-47.0, 4.0), (-50.0, -4.0), (-53.0, 10.0), (-46.0, -24.0), (-48.0, 20.0), (-12.0, 45.0), (6.0, 47.0), (16.0, 44.0), (-24.0, 46.0),
         (3.0, 43.5), (-47.0, -10.0), (-54.0, -18.0), (-20.0, -45.0), (30.0, -44.0), (44.0, -28.0), (-44.5, 32.0), (28.0, 46.0), (-35.0, 44.0)]
K.people(SPOTS, PL.people_scale(), seed=1471)
K.build({'brick': M['feBrick'], 'white': M['feWhite'], 'tile': M['feTile'], 'dark': M['feDark'], 'glass': M['feGlass'], 'wood': M['feWood'],
         'bronze': M['feBronze'], 'iron': M['feIron'], 'lampGlass': M['feLamp'], 'ochre': M['feOchre'], 'cream': M['feCream'], 'shutter': M['feShutter']})

# turned so the west front with its ravelin faces the camera, the north side beside it
R = Matrix.Rotation(math.radians(88.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('ferrara')
