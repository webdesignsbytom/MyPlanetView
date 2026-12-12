# Antigua Guatemala's Santa Catalina Arch in the high-quality look (hq.py), laid out in metres (the
# Volcán de Agua brought right up behind the town and drawn far smaller than it is, the blocks shorter):
# the yellow arch spanning the cobbled 5a Avenida, its white pilasters and cornices, the row of little
# windows of the nuns' passage over it, its tiled roof and the clock tower with its cupola and lantern;
# the colonial houses along the streets, one storey high, each its own bright colour over a painted base,
# their tall windows behind iron grilles, their great wooden doors in white surrounds, the rafters under
# their tiled eaves, iron lanterns and bougainvillea, and behind each front its patio with a gallery,
# plants, a fountain or a jacaranda; the convent's walls beyond the arch; the coffee rows at the edge of
# town; a painted chicken bus, tuk-tuks, a fruit market; the volcano's green cone behind; people.
# Run: blender -b --factory-startup -P antigua-guatemala.py -- antigua-guatemala-1024.png 1024 antigua-guatemala.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup(top='grass')
rng = random.Random(1543)
S = 0.03
TURN = math.radians(-18.0)

M['arco'] = material('santaCatalina', '#e9b546', 0.72, vary='#e0a93c', vary_scale=25, bump=0.06, bump_scale=300)
M['trim'] = material('antiguaTrim', '#f6f2e8', 0.6)
M['setts'] = masonry('antiguaSetts', '#8c8479', '#5f584f', scale=1 / (0.55 * S), rough=0.88, vary='#9a9285')
M['walk'] = masonry('antiguaWalk', '#c7bba6', '#a39783', scale=1 / (0.9 * S), rough=0.8, vary='#bfb39d')
M['garden'] = material('antiguaGarden', '#6aa447', 0.85, vary='#5e9a3e', vary_scale=8, bump=0.15, bump_scale=300)
M['coffee'] = material('coffeeBush', '#2f6a2c', 0.75, vary='#3a7a32', vary_scale=20, bump=0.4, bump_scale=120)
M['iron'] = material('reja', '#26272a', 0.45, metallic=0.4)
M['beam'] = material('viga', '#5a3a22', 0.7, vary='#4a2f1b', vary_scale=40)
M['clock'] = material('clockFace', '#f4f0e6', 0.5)
M['slope'] = material('aguaSlope', '#6a9c43', 0.88, vary='#5d8e3a', vary_scale=6, bump=0.3, bump_scale=200)
M['forest'] = material('aguaForest', '#3f7434', 0.88, vary='#356a2c', vary_scale=6, bump=0.3, bump_scale=200)
M['ash'] = material('aguaAsh', '#8b7d6a', 0.9, vary='#7a6d5b', vary_scale=5, bump=0.4, bump_scale=60)
M['jacaranda'] = material('jacaranda', '#9a80d4', 0.75, vary='#8b6fc8', vary_scale=14, bump=0.35, bump_scale=90, sss=0.08)
M['bougain'] = material('bougainvillea', '#d2307e', 0.7, vary='#e04a95', vary_scale=40, bump=0.4, bump_scale=120, sss=0.08)
M['recess'] = material('antiguaRecess', '#3a3632', 0.8)
M['fruitO'] = material('fruitOrange', '#ee8a26', 0.5, vary='#f2a33a', vary_scale=80)
M['fruitY'] = material('fruitYellow', '#f0cf3a', 0.5, vary='#e6bf2a', vary_scale=80)
M['fruitG'] = material('fruitGreen', '#7fae3a', 0.5, vary='#6a9a30', vary_scale=80)
M['busBlue'] = material('busBlue', '#2058b8', 0.35, coat=0.6)
M['busRed'] = material('busRed', '#d0302c', 0.35, coat=0.6)
M['busYellow'] = material('busYellow', '#f2c21c', 0.35, coat=0.6)
M['chrome'] = material('chrome', '#d8dadc', 0.15, metallic=1.0)
M['tyre'] = material('tyre', '#1d1d1f', 0.8)
WALL = [material(f'antiguaWall{k}', c, 0.78, vary=c, vary_scale=30, bump=0.06, bump_scale=300)
        for k, c in enumerate(('#e9a94a', '#c34a3e', '#5b8cc2', '#79ad6e', '#e793a6', '#f1ebdd', '#e5833f', '#f2d36b', '#8fc2c9', '#b55d7a'))]
ZOC_COLOURS = ('#7d2f28', '#2f4f74', '#c9a25a', '#3f6a45', '#f1ebdd', '#6b4c8a')
TILE = {}
for k, (c, v) in enumerate((('#b7583a', '#a44c31'), ('#a64a33', '#94402b'), ('#c46a43', '#b25c39'))):
    for ax in ('x', 'y'):
        TILE[(ax, k)] = banded(material(f'antiguaTiles{k}{ax}', c, 0.7, vary=v, vary_scale=40, bump=0.2, bump_scale=300), ax.upper(), 1 / (0.3 * S), 0.3)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def xy(x, y):
    p = P(x, y, 0)
    return (p.x, p.y)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the streets and the ground: cobbles in the streets, gardens, the volcano's cone
SW, PW = 4.0, 1.3                                     # the avenue's half width, a pavement's width
FRONT = (-47.0, -40.0)                                # the street along the front
CROSS = (-24.0, -16.0)                                # the cross street
FACE_F, BACK_F = FRONT[1] + 1.8, CROSS[0] - PW         # the front row's fronts and backs
FACE_M = CROSS[1] + PW                                # the middle row's fronts
AY0, AY1 = -2.0, 2.2                                  # the arch's two faces
VC, VR, VH = (2.0, 42.0), 28.0, 26.0                  # the Volcán de Agua


def on_street(x, y, m=0.0):
    return (abs(x) < SW + PW + m and y < 16.0 + m) or y < FACE_F + m or BACK_F - m < y < FACE_M + m


def cone(x, y):
    d = math.hypot(x - VC[0], y - VC[1])
    if d >= VR:
        return 0.0
    h = VH * (1 - d / VR) ** 1.25
    h -= 3.0 * smooth((3.2 - d) / 3.2)                # the crater
    h += 0.8 * math.sin(math.atan2(y - VC[1], x - VC[0]) * 7.0 + d * 0.3) * smooth((d - 4.0) / 8.0) * (1 - d / VR)
    return h


def ground(x, y):
    return cone(x, y) * smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.2)


def H(x, y):
    return ground(x / S, y / S) * S + 0.0008          # over the turf, so the streets and gardens show


def pick(z, nz, x, y):
    if z < 0.4 * S:
        return 0 if on_street(x / S, y / S) else 1
    zz = z / S
    wob = 1.2 * math.sin(x / S * 0.21 + y / S * 0.13) + 0.8 * math.sin(x / S * 0.47 - y / S * 0.31)
    if zz > VH * 0.8 + wob * 0.6:
        return 4
    if zz > VH * 0.38 + wob:
        return 3
    return 2


terrain('ground', H, [M['setts'], M['garden'], M['slope'], M['forest'], M['ash']], pick, rings=200, segs=600)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['setts'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['garden'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim) / len(rim), sum(q.y for q in rim) / len(rim)
    poly.material_index = 0 if on_street(mx / S, my / S) else 1
WALKS = []                                            # the pavements, laid so that none overlaps another
for s in (-1, 1):
    WALKS += [(s * SW, s * 60.0, FRONT[1], FACE_F), (s * SW, s * 60.0, BACK_F, CROSS[0]), (s * SW, s * 60.0, CROSS[1], FACE_M),
              (s * SW, s * (SW + PW), FACE_F, BACK_F), (s * SW, s * (SW + PW), FACE_M, AY0), (s * SW, s * (SW + PW), AY1, 14.0)]
WALKS.append((-60.0, 60.0, FRONT[0] - PW, FRONT[0]))
WALKS = [(*sorted((x0, x1)), y0, y1) for x0, x1, y0, y1 in WALKS]
for k, (x0, x1, y0, y1) in enumerate(WALKS):
    slab(f'walk{k}', M['walk'], [xy(x0, y0), xy(x1, y0), xy(x1, y1), xy(x0, y1)], G, G + 0.22 * S, margin=0.012)


def on_walk(x, y):
    return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in WALKS)


# ------------------------------------------------------------------ the Santa Catalina Arch: piers, the arch, the passage's windows, roof and clock tower
AX = 9.6
SPRING, AR, AH = 3.8, 3.6, 12.0
for s, (x0, x1) in ((-1, (-AX, -AR)), (1, (AR, AX))):
    block(f'pier{s}', M['arco'], x0, x1, AY0, AY1, -0.3, SPRING)
arcade_path('arch', M['arco'], [xy(-AX, AY0), xy(AX, AY0)], (AY1 - AY0) * S, G + SPRING * S, (AH - SPRING) * S, AR * S)
for s in (-1, 1):                                     # the white pilasters and the archivolt
    for x in (s * 4.1, s * 9.2):
        block(f'pilaster{x}', M['trim'], x - 0.4, x + 0.4, AY0 - 0.25, AY0 + 0.05, 0.0, AH - 0.6)
        block(f'pilasterB{x}', M['trim'], x - 0.4, x + 0.4, AY1 - 0.05, AY1 + 0.25, 0.0, AH - 0.6)
    block(f'impost{s}', M['trim'], *sorted((s * AR, s * (AR + 0.8))), AY0 - 0.3, AY1 + 0.3, SPRING - 0.35, SPRING)
for y_, nm in ((AY0 - 0.15, 'F'), (AY1 + 0.15, 'B')):
    bm = bmesh.new()
    arc_o = [((AR + 0.55) * math.cos(math.pi * k / 16), SPRING + (AR + 0.55) * math.sin(math.pi * k / 16)) for k in range(17)]
    arc_i = [(AR * math.cos(math.pi * k / 16), SPRING + AR * math.sin(math.pi * k / 16)) for k in range(17)]
    for k in range(16):
        quad = [arc_i[k], arc_o[k], arc_o[k + 1], arc_i[k + 1]]
        add_prism(bm, [bm.verts.new(P(u, y_ - 0.15, v)) for u, v in quad], [bm.verts.new(P(u, y_ + 0.15, v)) for u, v in quad])
    finish(f'archivolt{nm}', bm, M['trim'], smooth_sides=False)
    block(f'keystone{nm}', M['trim'], -0.45, 0.45, y_ - 0.3, y_ + 0.3, SPRING + AR - 0.1, SPRING + AR + 0.9)
for z, hh in ((7.9, 0.45), (AH - 0.7, 0.8)):
    block(f'archBand{z}', M['trim'], -AX - 0.25, AX + 0.25, AY0 - 0.3, AY1 + 0.3, z, z + hh)
WIN, OPEN, DOOR = [], [], []


def win(x, y, z, w, h, normal, shape='rect', kind=None):
    (WIN if kind is None else kind).append((*xy(x, y), G + z * S, w * S, h * S, normal, shape))


for x in (-7.2, -5.3, -1.6, 0.0, 1.6, 5.3, 7.2):    # the little windows of the nuns' passage
    win(x, AY0, 9.0, 0.75, 1.1, (0, -1), 'rect', OPEN)
    win(x, AY1, 9.0, 0.75, 1.1, (0, 1), 'rect', OPEN)
hip_roof('archRoof', TILE[('x', 0)], 0.0, ((AY0 + AY1) / 2) * S, G + AH * S, (2 * AX + 1.2) * S, (AY1 - AY0 + 1.2) * S, 1.4 * S, over=0.0)
TW, TD = 2.4, 1.9                                     # the clock tower
block('clockTower', M['arco'], -TW, TW, -TD + 0.1, TD + 0.1, AH - 0.5, AH + 6.2)
for sx in (-1, 1):
    block(f'towerPilaster{sx}', M['trim'], sx * TW - 0.35, sx * TW + 0.35, -TD - 0.1, TD + 0.3, AH - 0.5, AH + 6.2)
block('towerCornice', M['trim'], -TW - 0.4, TW + 0.4, -TD - 0.3, TD + 0.5, AH + 6.2, AH + 6.8)
block('towerAttic', M['arco'], -TW + 0.6, TW - 0.6, -TD + 0.7, TD - 0.5, AH + 6.8, AH + 8.0)
block('towerAtticCap', M['trim'], -TW + 0.4, TW - 0.4, -TD + 0.5, TD - 0.3, AH + 8.0, AH + 8.4)
for sx in (-1, 1):                                     # scrolls at the attic's sides
    lathe(f'scroll{sx}', M['trim'], [(0.0, 0), (0.55 * S, 0.1 * S), (0.6 * S, 0.5 * S), (0.0, 0.9 * S)], P(sx * (TW - 0.2), 0.1, AH + 6.8), segs=12, smooth=True)
TICKS = bmesh.new()
for y_, n in ((-TD + 0.1, (0, -1)), (TD + 0.1, (0, 1))):
    rot = Matrix.Rotation(math.atan2(n[1], n[0]) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(90.0), 4, 'X')
    cylinder(f'clockFace{n[1]}', M['clock'], 1.15 * S, 0.3 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(P(0.0, y_ + n[1] * 0.1, AH + 3.3)) @ rot)
    annulus(f'clockRim{n[1]}', M['iron'], 1.3 * S, 1.15 * S, 0.0, 0.4 * S, segs=32, matrix=Matrix.Translation(P(0.0, y_ + n[1] * 0.05, AH + 3.3)) @ rot)
    for t in range(12):
        a = 2 * math.pi * t / 12
        cube(TICKS, 0.92 * math.cos(a), y_ + n[1] * 0.42, AH + 3.3 + 0.92 * math.sin(a), 0.14, 0.06, 0.14)
    c = P(0.0, y_ + n[1] * 0.45, AH + 3.3)
    bar(f'clockHour{n[1]}', M['iron'], c, c + Vector((0.45 * S, 0, 0.35 * S)), 0.12 * S)
    bar(f'clockMinute{n[1]}', M['iron'], c, c + Vector((-0.2 * S, 0, 0.85 * S)), 0.09 * S)
    win(0.0, y_, AH + 0.6, 0.9, 1.5, n, 'round', OPEN)
finish('clockTicks', TICKS, M['iron'], smooth_sides=False)
cz = AH + 8.4
lathe('cupolaDrum', M['arco'], [(1.25 * S, 0), (1.25 * S, 0.9 * S), (1.4 * S, 1.0 * S), (1.4 * S, 1.2 * S)], P(0.0, 0.1, cz), segs=8)
lathe('cupola', M['arco'], [(r * S, z * S) for r, z in ((1.3, 0.0), (1.22, 0.5), (0.95, 1.1), (0.55, 1.55), (0.0, 1.7))], P(0.0, 0.1, cz + 1.2), segs=8)
for a in range(8):
    aa = 2 * math.pi * a / 8
    tube(f'cupolaRib{a}', M['trim'], [P(r * math.cos(aa), 0.1 + r * math.sin(aa), cz + 1.2 + z) for r, z in ((1.33, 0.0), (1.25, 0.5), (0.98, 1.1), (0.57, 1.55))], 0.07 * S)
cylinder('lantern', M['trim'], 0.38 * S, 0.9 * S, P(0.0, 0.1, cz + 2.8), segs=8)
lathe('lanternCap', M['arco'], [(0.48 * S, 0), (0.0, 0.6 * S)], P(0.0, 0.1, cz + 3.7), segs=8)
bar('crossV', M['iron'], P(0.0, 0.1, cz + 4.2), P(0.0, 0.1, cz + 5.6), 0.12 * S)
bar('crossH', M['iron'], P(-0.45, 0.1, cz + 5.1), P(0.45, 0.1, cz + 5.1), 0.12 * S)

# ------------------------------------------------------------------ the houses: a front under tiled eaves, a patio behind it, a back wing with its gallery
TRIM, REJA, WOOD = bmesh.new(), bmesh.new(), bmesh.new()
ZOC = [bmesh.new() for _ in ZOC_COLOURS]
BOUG, BUSH = [], []
FOOT = [(-AX - 1.0, AX + 1.0, AY0, AY1), (-46.0, 46.0, AY0, 0.5)]   # the arch, the alley behind the middle row


class Face:
    """A house front: the plane x = c or y = c, its outward normal n, and u running along it."""

    def __init__(self, nx, ny, c):
        self.n = (nx, ny)
        self.b, self.t = ((0.0, c), (1.0, 0.0)) if ny else ((c, 0.0), (0.0, 1.0))

    def at(self, u, d):
        return (self.b[0] + d * self.n[0] + u * self.t[0], self.b[1] + d * self.n[1] + u * self.t[1])

    def box(self, u0, u1, d0, d1):
        (ax, ay), (bx, by) = self.at(u0, d0), self.at(u1, d1)
        return min(ax, bx), max(ax, bx), min(ay, by), max(ay, by)


def fcube(bm, F, u0, u1, d0, d1, z0, z1):
    x0, x1, y0, y1 = F.box(u0, u1, d0, d1)
    cube(bm, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0)


def fblock(name, mat, F, u0, u1, d0, d1, z0, z1):
    block(name, mat, *F.box(u0, u1, d0, d1), z0, z1)


def froof(name, F, u0, u1, d0, d1, z0, rise, col, hip=False):
    x0, x1, y0, y1 = F.box(u0, u1, d0, d1)
    axis = 'x' if F.t[0] else 'y'                     # the ridge runs along the front
    if hip:
        hip_roof(name, TILE[(axis, col)], (x0 + x1) / 2 * S, (y0 + y1) / 2 * S, G + z0 * S, (x1 - x0) * S, (y1 - y0) * S, rise * S, over=0.0)
    else:
        gable_roof(name, TILE[(axis, col)], x0 * S, x1 * S, y0 * S, y1 * S, G + z0 * S, rise * S, over=0.0, along=axis)


def dress(F, ua, ub, h, zoc, door=True, rafters=True, lamp=True):
    """A front's paint and stone: the painted base, corner pilasters, cornice, rafters, the door and the grilled windows."""
    L = ub - ua
    fcube(ZOC[zoc], F, ua, ub, 0.0, 0.1, -0.3, 1.0)
    for u in (ua + 0.25, ub - 0.25):
        fcube(TRIM, F, u - 0.25, u + 0.25, 0.0, 0.16, 0.0, h - 0.55)
    fcube(TRIM, F, ua, ub, 0.0, 0.35, h - 0.6, h - 0.15)
    fcube(TRIM, F, ua, ub, 0.0, 0.2, h - 0.95, h - 0.6)
    if rafters:
        u = ua + 0.45
        while u < ub - 0.3:
            fcube(WOOD, F, u - 0.08, u + 0.08, 0.35, 0.72, h - 0.33, h - 0.16)
            u += 0.8
    m = max(1, int(L / 3.3))
    door_j = rng.randrange(m) if door else -1
    for j in range(m):
        u = ua + L * (j + 0.5) / m
        x, y = F.at(u, 0.0)
        if j == door_j:
            shape = 'round' if rng.random() < 0.5 else 'rect'
            win(x, y, 0.0, 2.0, 3.4, F.n, shape, DOOR)
            for s in (-1, 1):
                fcube(TRIM, F, *sorted((u + s * 1.0, u + s * 1.4)), 0.0, 0.14, 0.0, 3.8)
            fcube(TRIM, F, u - 1.4, u + 1.4, 0.0, 0.2, 3.4, 3.8)
            if shape == 'round':
                fcube(TRIM, F, u - 0.22, u + 0.22, 0.0, 0.22, 3.0, 3.5)
        else:
            win(x, y, 0.9, 1.3, 2.5, F.n)
            for s in (-1, 1):
                fcube(TRIM, F, *sorted((u + s * 0.65, u + s * 0.95)), 0.0, 0.12, 0.75, 3.4)
            fcube(TRIM, F, u - 1.0, u + 1.0, 0.0, 0.25, 3.4, 3.75)
            fcube(TRIM, F, u - 0.95, u + 0.95, 0.0, 0.32, 0.72, 0.9)
            for q in range(6):                         # the iron grille standing proud of the window
                uu = u - 0.6 + 1.2 * q / 5
                fcube(REJA, F, uu - 0.03, uu + 0.03, 0.27, 0.33, 0.9, 3.45)
            for zq in (0.92, 2.15, 3.4):
                fcube(REJA, F, u - 0.66, u + 0.66, 0.27, 0.33, zq - 0.03, zq + 0.03)
            for zq in (0.9, 3.42):
                fcube(REJA, F, u - 0.7, u + 0.7, 0.0, 0.33, zq - 0.04, zq + 0.04)
    if lamp and L > 5.0 and rng.random() < 0.4:      # an iron lantern on its bracket
        u = ua + 0.9 if rng.random() < 0.5 else ub - 0.9
        fcube(REJA, F, u - 0.05, u + 0.05, 0.0, 0.6, 4.2, 4.3)
        fcube(REJA, F, u - 0.2, u + 0.2, 0.42, 0.82, 3.55, 4.15)
    if rng.random() < 0.35:                            # bougainvillea over the wall's top
        u0 = ua + 0.6 if rng.random() < 0.5 else ub - 2.4
        for q in range(7):
            u = u0 + rng.uniform(0.0, 1.8)
            z = h - 0.4 - rng.uniform(0.0, 2.6) * (q / 6)
            BOUG.append((F.at(u, rng.uniform(0.25, 0.6)), z, rng.uniform(0.45, 0.8)))


def house(k, F, ua, ub, depth, h, wall, zoc, col, hip=False, end=None, patio=True, lamp=True):
    """A house along a street: its front on F from ua to ub, `depth` deep. end: a Face to dress the end wall on."""
    FOOT.append(F.box(ua, ub, -depth, 0.0))
    has_patio = patio and depth >= 11.5
    WD = 5.6 if has_patio else depth
    fblock(f'casa{k}', wall, F, ua, ub, -WD, 0.0, -0.4, h - 0.15)
    froof(f'roof{k}', F, ua, ub, -WD - 0.25, 0.7, h - 0.15, 0.24 * (WD + 0.95), col, hip)
    dress(F, ua, ub, h, zoc, lamp=lamp)
    if has_patio:
        BW = 3.4
        fblock(f'casaBack{k}', wall, F, ua, ub, -depth, -(depth - BW), -0.4, h - 1.35)
        for u0, u1 in ((ua, ua + 0.45), (ub - 0.45, ub)):
            fblock(f'party{k}{u0:.0f}', wall, F, u0, u1, -(depth - BW), -WD, -0.4, 3.4)
        froof(f'roofBack{k}', F, ua, ub, -depth - 0.05, -(depth - BW) + 1.3, h - 1.35, 1.0, col)
        u = ua + 1.2                                    # the gallery's posts along the back wing
        while u < ub - 1.0:
            x, y = F.at(u, -(depth - BW) + 1.05)
            column(f'gallery{k}{u:.0f}', M['trim'], *xy(x, y), G, (h - 1.35) * S, 0.14 * S, segs=8)
            u += 2.1
        x, y = F.at((ua + ub) / 2, -(WD + depth - BW) / 2)   # the patio itself
        roll = rng.random()
        if roll < 0.3:
            tree(f'patioJacaranda{k}', *xy(x, y), h=rng.uniform(7.5, 9.0) * S, r=rng.uniform(2.6, 3.2) * S, mat='jacaranda', z=G)
        elif roll < 0.6:
            cylinder(f'fountain{k}', M['trim'], 0.9 * S, 0.6 * S, P(x, y, 0.0), segs=8)
            cylinder(f'fountainWater{k}', M['water'], 0.75 * S, 0.05 * S, P(x, y, 0.55), segs=16)
            cylinder(f'fountainStem{k}', M['trim'], 0.15 * S, 1.3 * S, P(x, y, 0.6), segs=8, r2=0.1 * S)
        else:
            tree(f'patioTree{k}', *xy(x, y), h=rng.uniform(5.5, 7.0) * S, r=rng.uniform(1.8, 2.3) * S, mat='leafDark', z=G)
        for _ in range(4):
            BUSH.append((*F.at(rng.uniform(ua + 1.0, ub - 1.0), rng.uniform(-(depth - BW) + 0.9, -WD - 0.9)), rng.uniform(0.6, 1.0)))
    if end is not None:                                 # the end wall towards the camera
        along = 1 if F.t[0] else 0
        a, b = sorted((F.at(ua, 0.0)[along], F.at(ua, -WD)[along]))
        dress(end, a, b, h, zoc, door=False, rafters=False, lamp=False)


def street_row(name, F, u0, u1, depth, side_end=True):
    """Houses along F from u0 to u1, each 7 to 10.5 long; on a row along x, the first gets its end wall dressed."""
    cuts = [u0]
    while cuts[-1] < u1 - 0.1:
        nxt = min(cuts[-1] + rng.uniform(7.0, 10.5), u1)
        if u1 - nxt < 4.5:
            nxt = u1
        cuts.append(nxt)
    for j in range(len(cuts) - 1):
        ua, ub = cuts[j], cuts[j + 1]
        end = Face(-1, 0, F.at(ua, 0.0)[0]) if side_end and j == 0 and F.t[0] else None
        house(f'{name}{j}', F, ua, ub, depth, rng.uniform(5.2, 6.6), WALL[rng.randrange(len(WALL))], rng.randrange(len(ZOC_COLOURS)), rng.randrange(3),
              hip=(j == 0 or j == len(cuts) - 2), end=end)


RL = 47.5                                             # the houses' reach from the middle
reach = math.sqrt(RL * RL - FACE_F * FACE_F)
F = Face(0, -1, FACE_F)                               # the front row, facing the street along the front
street_row('front', F, -reach, -(SW + PW), BACK_F - FACE_F)
street_row('frontR', F, SW + PW, reach, BACK_F - FACE_F)
reach = math.sqrt(RL * RL - FACE_M * FACE_M)
F = Face(0, -1, FACE_M)                               # the middle row, facing the cross street, up to the arch
street_row('mid', F, -reach, -(SW + PW), AY0 - FACE_M)
street_row('midR', F, SW + PW, reach, AY0 - FACE_M)
reach = math.sqrt(RL * RL - 13.0 ** 2)
for s in (-1, 1):                                      # the convent of Santa Catalina beyond the arch, facing the avenue
    house(f'convent{s}', Face(-s, 0, s * (SW + PW)), AY1, 14.0, 15.0, 8.2, M['arco'], 4, 0, lamp=False)
    lo, hi = sorted((s * (SW + PW + 15.0), s * reach))
    street_row(f'back{s}', Face(0, -1, 0.5), lo, hi, 12.5, side_end=False)   # and the houses beside it
finish('trim', TRIM, M['trim'], smooth_sides=False)
finish('rejas', REJA, M['iron'], smooth_sides=False)
finish('rafters', WOOD, M['beam'], smooth_sides=False)
for k, bm in enumerate(ZOC):
    finish(f'zocalo{k}', bm, material(f'zocalo{k}', ZOC_COLOURS[k], 0.75), smooth_sides=False)
blob_cloud('bougainvillea', M['bougain'], [(P(x, y, z), r * S, 0.8) for (x, y), z, r in BOUG], subdivisions=2)
blob_cloud('patioPlants', M['leaf'], [(P(x, y, r * 0.5), r * S, 0.8) for x, y, r in BUSH], subdivisions=2)

# ------------------------------------------------------------------ the coffee rows round the town, woods on the volcano's lower slopes
COFFEE = []
y, row_ = -50.0, 0
while y < 30.0:
    x = -50.0 + (row_ % 2) * 1.1
    while x < 50.0:
        xx, yy = x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.25, 0.25)
        if math.hypot(xx, yy) < 47.6 and ground(xx, yy) < 0.4 and not on_street(xx, yy, 0.9) \
                and not any(a - 0.8 <= xx <= b + 0.8 and c - 0.8 <= yy <= d + 0.8 for a, b, c, d in FOOT):
            COFFEE.append((xx, yy, rng.uniform(0.75, 0.95)))
        x += 2.2
    y += 2.4
    row_ += 1
blob_cloud('coffee', M['coffee'], [(P(x, y, r * 0.55), r * S, 0.85) for x, y, r in COFFEE], subdivisions=2)
for k in range(9):                                     # the shade trees over the coffee
    x, y, r = COFFEE[rng.randrange(len(COFFEE))]
    tree(f'shade{k}', *xy(x, y), h=rng.uniform(7.0, 9.0) * S, r=rng.uniform(2.2, 2.8) * S, mat='leaf', z=G)
CLUMPS = []
for _ in range(700):
    a, d = rng.uniform(0, 2 * math.pi), rng.uniform(6.0, VR - 2.0)
    x, y = VC[0] + d * math.cos(a), VC[1] + d * math.sin(a)
    z = ground(x, y)
    if 1.5 < z < VH * 0.55 and math.hypot(x, y) < 46.0 and y > 15.0 and all(math.hypot(x - u, y - v) > 2.4 for u, v, _r in CLUMPS):
        CLUMPS.append((x, y, rng.uniform(1.2, 1.9)))
blob_cloud('slopeWoods', M['forest'], [(P(x, y, ground(x, y) + r * 0.25), r * S, 0.7) for x, y, r in CLUMPS], subdivisions=2)

# ------------------------------------------------------------------ a chicken bus, tuk-tuks, the fruit market


def tuktuk(name, x, y, along, mat):
    """A three-wheeled taxi: `along` the axis it runs on, its nose towards the lower end."""
    if along == 'y':
        block(name + 'Body', mat, x - 0.75, x + 0.75, y - 1.15, y + 1.15, 0.45, 1.5)
        block(name + 'Roof', mat, x - 0.8, x + 0.8, y - 1.1, y + 1.1, 2.15, 2.3)
        block(name + 'Screen', M['window'], x - 0.6, x + 0.6, y - 1.2, y - 1.1, 1.5, 2.1)
        posts = ((x - 0.72, y - 0.85), (x + 0.72, y - 0.85))
        wheels = ((x, y - 1.0), (x - 0.7, y + 0.7), (x + 0.7, y + 0.7))
        rot = Matrix.Rotation(math.pi / 2, 4, 'Y')
    else:
        block(name + 'Body', mat, x - 1.15, x + 1.15, y - 0.75, y + 0.75, 0.45, 1.5)
        block(name + 'Roof', mat, x - 1.1, x + 1.1, y - 0.8, y + 0.8, 2.15, 2.3)
        block(name + 'Screen', M['window'], x - 1.2, x - 1.1, y - 0.6, y + 0.6, 1.5, 2.1)
        posts = ((x - 0.85, y - 0.72), (x - 0.85, y + 0.72))
        wheels = ((x - 1.0, y), (x + 0.7, y - 0.7), (x + 0.7, y + 0.7))
        rot = Matrix.Rotation(math.pi / 2, 4, 'X')
    for k, (px, py) in enumerate(posts):
        block(f'{name}Post{k}', M['iron'], px - 0.05, px + 0.05, py - 0.05, py + 0.05, 1.5, 2.15)
    for k, (wx, wy) in enumerate(wheels):
        cylinder(f'{name}Wheel{k}', M['tyre'], 0.3 * S, 0.2 * S, (0, 0, 0), segs=12, matrix=Matrix.Translation(P(wx, wy, 0.3)) @ rot @ Matrix.Translation((0, 0, -0.1 * S)))


tuktuk('tukA', 1.6, -30.0, 'y', M['busRed'])
tuktuk('tukB', -20.0, -42.2, 'x', M['busBlue'])

BX0, BY = 7.0, -42.0                                  # the chicken bus, its bonnet to the east
BL, BWd = 10.5, 1.25
block('busSkirt', M['busBlue'], BX0, BX0 + BL, BY - BWd, BY + BWd, 0.55, 1.55)
block('busStripe', M['busYellow'], BX0 - 0.02, BX0 + BL + 0.02, BY - BWd - 0.02, BY + BWd + 0.02, 1.55, 1.8)
block('busGlass', M['window'], BX0 + 0.05, BX0 + BL - 0.05, BY - BWd + 0.05, BY + BWd - 0.05, 1.8, 2.6)
block('busTop', M['busRed'], BX0, BX0 + BL, BY - BWd, BY + BWd, 2.6, 3.0)
block('busRoof', M['white'], BX0 + 0.1, BX0 + BL - 0.1, BY - BWd + 0.1, BY + BWd - 0.1, 3.0, 3.12)
block('busBonnet', M['busYellow'], BX0 + BL, BX0 + BL + 1.6, BY - BWd + 0.15, BY + BWd - 0.15, 0.55, 1.75)
block('busGrille', M['chrome'], BX0 + BL + 1.6, BX0 + BL + 1.7, BY - 0.8, BY + 0.8, 0.7, 1.5)
block('busBumper', M['chrome'], BX0 - 0.15, BX0 + BL + 1.8, BY - BWd - 0.05, BY + BWd + 0.05, 0.45, 0.62)
block('busScreen', M['window'], BX0 + BL - 0.02, BX0 + BL + 0.05, BY - BWd + 0.2, BY + BWd - 0.2, 1.85, 2.55)
BUS = bmesh.new()
for k in range(10):                                    # the window pillars, painted
    x = BX0 + 0.2 + k * (BL - 0.4) / 9
    for s in (-1, 1):
        cube(BUS, x, BY + s * (BWd + 0.02), 2.2, 0.16, 0.06, 0.8)
cube(BUS, BX0 - 0.02, BY, 2.2, 0.06, 0.5, 0.8)        # the back window's middle bar
finish('busPillars', BUS, M['busRed'], smooth_sides=False)
RACK = bmesh.new()                                    # the luggage rack, and the ladder up to it at the back
for s in (-1, 1):
    cube(RACK, BX0 + BL / 2, BY + s * (BWd - 0.15), 3.5, BL - 0.6, 0.07, 0.07)
for k in range(6):
    x = BX0 + 0.3 + k * (BL - 0.6) / 5
    for s in (-1, 1):
        cube(RACK, x, BY + s * (BWd - 0.15), 3.3, 0.07, 0.07, 0.4)
for zq in (0.9, 1.5, 2.1, 2.7, 3.3):
    cube(RACK, BX0 - 0.12, BY - 0.4, zq, 0.06, 0.8, 0.06)
for s in (-0.8, 0.0):
    cube(RACK, BX0 - 0.12, BY + s, 2.1, 0.06, 0.06, 2.6)
finish('busRack', RACK, M['iron'], smooth_sides=False)
for k, (x, c) in enumerate(((BX0 + 1.4, 'red'), (BX0 + 3.0, 'yellow'), (BX0 + 4.5, 'green'), (BX0 + 6.4, 'blue'), (BX0 + 8.3, 'red'))):
    block(f'bundle{k}', M[c], x - 0.6, x + 0.6, BY - 0.7 + 0.2 * (k % 2), BY + 0.5, 3.12, 3.12 + rng.uniform(0.5, 0.9))
for wx in (BX0 + 1.8, BX0 + BL - 0.4):
    for s in (-1, 1):
        cylinder(f'busWheel{wx:.0f}{s}', M['tyre'], 0.55 * S, 0.35 * S, (0, 0, 0), segs=16,
                 matrix=Matrix.Translation(P(wx, BY + s * (BWd - 0.1), 0.55)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, -0.175 * S)))
for s in (-0.85, 0.85):
    cylinder(f'busLamp{s}', M['clock'], 0.18 * S, 0.1 * S, (0, 0, 0), segs=10,
             matrix=Matrix.Translation(P(BX0 + BL + 1.62, BY + s, 1.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))

FRUIT = {'fruitO': [], 'fruitY': [], 'fruitG': [], 'red': []}
for k, (x, c) in enumerate(((-15.5, 'red'), (-11.0, 'yellow'), (-6.8, 'blue'))):   # the market's stalls under umbrellas
    y = -45.1
    block(f'stall{k}', M['beam'], x - 1.2, x + 1.2, y - 0.6, y + 0.6, 0.75, 0.9)
    for sx in (-1, 1):
        for sy in (-1, 1):
            block(f'stallLeg{k}{sx}{sy}', M['beam'], x + sx * 1.1 - 0.05, x + sx * 1.1 + 0.05, y + sy * 0.5 - 0.05, y + sy * 0.5 + 0.05, 0.0, 0.75)
    cylinder(f'umbrellaPole{k}', M['iron'], 0.05 * S, 2.6 * S, P(x, y, 0.0), segs=6)
    lathe(f'umbrella{k}', M[c], [(1.7 * S, 0.0), (0.0, 0.55 * S)], P(x, y, 2.3), segs=8)
    for q in range(10):
        kind = ('fruitO', 'fruitY', 'fruitG', 'red')[(q + k) % 4]
        FRUIT[kind].append((P(x - 0.9 + 0.2 * q, y + rng.uniform(-0.3, 0.3), 1.0), 0.17 * S, 1.0))
for kind, blobs in FRUIT.items():
    blob_cloud(f'fruit{kind}', M[kind], blobs, subdivisions=1)

glazed('windows', WIN, M['trim'], glass=M['window'], depth=0.08 * S)
windows('openings', M['recess'], OPEN, depth=0.12 * S)
glazed('doors', DOOR, M['beam'], glass=M['door'], depth=0.12 * S, bars=False)

# ------------------------------------------------------------------ people
SPOTS = [(-2.0, -46.0), (2.5, -43.0), (-1.5, -36.0), (2.0, -30.5), (-2.6, -20.0), (1.0, -12.0), (-1.5, -6.0), (0.5, 6.0), (-2.0, 10.0),
         (4.6, -34.0), (-4.6, -28.0), (4.7, -10.0), (-4.7, -4.0), (-15.5, -46.3), (-11.0, -46.3), (-6.8, -46.4), (-13.0, -44.0), (-9.0, -43.8),
         (-24.0, -39.1), (-30.0, -39.2), (18.0, -39.1), (24.0, -39.0), (-18.0, -19.0), (14.0, -20.5), (24.0, -15.4), (-30.0, -15.4), (21.0, -44.5)]
for k, (x, y) in enumerate(SPOTS):
    c = P(x, y, 0.22 if on_walk(x, y) else 0.0)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.85)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('antigua-guatemala')
