# Historic Willemstad in the high-quality look (hq.py), laid out in metres (St Anna Bay drawn
# narrower than it is, the Queen Emma Bridge shorter): the Handelskade, Punda's row of Dutch colonial
# merchants' houses along the quay, each painted its own bright colour, their curved, stepped and
# necked gables trimmed in white over red-tiled roofs, green shutters, the arcades at the waterfront,
# the yellow Penha building at the corner; the Queen Emma Bridge floating across the bay on its
# pontoons under its strings of lamp arches; a tugboat in the bay; Punda's houses and trees behind,
# Otrobanda's quay in front with palms, lamps and market umbrellas; people.
# Run: blender -b --factory-startup -P willemstad.py -- willemstad-1024.png 1024 willemstad.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup(top='paving')
rng = random.Random(1634)
S = 0.03
TURN = math.radians(-10.0)

M['bay'] = material('annaBay', '#1f86a8', 0.06, vary='#2a98ba', vary_scale=3, coat=0.8, bump=0.04, bump_scale=40)
M['setts'] = masonry('punda', '#bcb2a3', '#91887b', scale=1 / (0.7 * S), rough=0.85, vary='#bdb6aa')
M['quayStone'] = masonry('quayStone', '#a8a097', '#7c756c', scale=1 / (0.9 * S), rough=0.88, vary='#9b938a')
M['tiles'] = banded(material('willemTiles', '#c4563a', 0.7, vary='#b44c32', vary_scale=40, bump=0.2, bump_scale=300), 'Y', 1 / (0.3 * S), 0.3)
M['tilesX'] = banded(material('willemTilesX', '#c4563a', 0.7, vary='#b44c32', vary_scale=40, bump=0.2, bump_scale=300), 'X', 1 / (0.3 * S), 0.3)
M['white'] = material('willemWhite', '#f6f3ec', 0.55)
M['shutter'] = material('willemShutter', '#2f6b4f', 0.6)
M['recess'] = material('willemRecess', '#3d3a36', 0.8)
M['steel'] = material('bridgeSteel', '#e9e6df', 0.45, metallic=0.3)
M['pontoon'] = material('pontoon', '#4c5257', 0.6, metallic=0.2)
M['bulb'] = material('lampBulb', '#fff2c4', 0.3, emission=('#ffe08a', 3.0))
M['deck'] = material('bridgeDeck', '#86745e', 0.8, vary='#77654f', vary_scale=60)
M['tugRed'] = material('tugRed', '#b8332a', 0.5)
M['tugBlack'] = material('tugBlack', '#2b2d30', 0.5)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
COLOURS = ['#f2c94c', '#e8798f', '#5aa6d6', '#7cc49a', '#f29b50', '#b8d86b', '#e95a4f', '#8fd0e3', '#c99ae0', '#f4a6b8']
WALL = [material(f'willemWall{k}', c, 0.75, vary=c, vary_scale=30, bump=0.06, bump_scale=300) for k, c in enumerate(COLOURS)]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the quays and the bay: land a quay's height above the water, the water to the base's edge
ZL = 1.6                                              # the quays above the water
YB0, YB1 = -24.0, 0.0                                 # the bay between the quays
WL = 0.3                                              # the water's level


def land_m(x, y):
    return -1.4 if YB0 + 0.5 < y < YB1 - 0.5 else ZL


def rim_at(x, y):
    return smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.1)


def ground(x, y):
    return land_m(x, y) * rim_at(x, y)


def H(x, y):
    return ground(x / S, y / S) * S - 0.0005


terrain('ground', H, [M['setts'], M['quayStone']], lambda z, nz, x, y: 0 if nz > 0.8 else 1, rings=240, segs=720)
slab('bay', M['bay'], [(-2.0, YB0 * S), (2.0, YB0 * S), (2.0, YB1 * S), (-2.0, YB1 * S)], G - 0.002, G + WL * S, margin=0.008)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['setts'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['bay'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    my = sum(q.y for q in rim) / len(rim)
    poly.material_index = 1 if YB0 * S < my < YB1 * S else 0
RC = PLINTH_R - 0.012


def quay_wall(name, y_face, inward, n=160):
    """The quay's stone face along y = y_face, its top following the ground down at the base's edge."""
    lim = math.sqrt(max(RC ** 2 - (max(abs(y_face), abs(y_face + inward)) * S) ** 2, 0.0)) / S
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        x = -lim + 2 * lim * i / n
        top = ZL * rim_at(x, y_face + inward * 0.5) + 0.12 * rim_at(x, y_face)
        rows.append([bm.verts.new(P(x, y_face, -1.6)), bm.verts.new(P(x, y_face, top)),
                     bm.verts.new(P(x, y_face + inward * 1.0, top)), bm.verts.new(P(x, y_face + inward * 1.0, -1.6))])
    for A, B in zip(rows, rows[1:]):
        for k in range(3):
            bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    return finish(name, bm, M['quayStone'], smooth_sides=False)


quay_wall('quayPunda', YB1, 1.0)
quay_wall('quayOtrobanda', YB0, -1.0)
for x in range(-40, 30, 8):                           # bollards along the Handelskade
    if abs(x - 31) > 6:
        cylinder(f'bollard{x}', M['pontoon'], 0.22 * S, 0.7 * S, P(x, YB1 + 0.6, ZL + 0.12), segs=10)

# ------------------------------------------------------------------ the Handelskade: the merchants' houses, each its own colour and gable
YF = 4.0                                              # the houses' fronts, set back from the quay


def bell(w, gh):
    r = [(w / 2, 0.0), (w / 2, 0.15 * gh), (0.47 * w, 0.25 * gh), (0.38 * w, 0.34 * gh), (0.28 * w, 0.42 * gh), (0.24 * w, 0.5 * gh), (0.24 * w, 0.78 * gh)]
    arc = [(0.24 * w * math.cos(math.pi * k / 10), 0.78 * gh + 0.22 * gh * math.sin(math.pi * k / 10)) for k in range(1, 10)]
    return r + arc + [(-u, z) for u, z in reversed(r)]


def stepped(w, gh):
    r = [(w / 2, 0.0), (w / 2, 0.25 * gh), (0.34 * w, 0.25 * gh), (0.34 * w, 0.5 * gh), (0.18 * w, 0.5 * gh), (0.18 * w, 0.75 * gh), (0.12 * w, 0.75 * gh), (0.12 * w, gh)]
    return r + [(-u, z) for u, z in reversed(r)]


def necked(w, gh):
    r = [(w / 2, 0.0), (w / 2, 0.12 * gh), (0.42 * w, 0.24 * gh), (0.3 * w, 0.34 * gh), (0.22 * w, 0.44 * gh), (0.22 * w, 0.78 * gh), (0.3 * w, 0.8 * gh)]
    return r + [(0.0, gh)] + [(-u, z) for u, z in reversed(r)]


def outline_prism(name, mat, pts, xc, y0, y1, z0):
    bm = bmesh.new()
    front = [bm.verts.new(P(xc + u, y0, z0 + z)) for u, z in pts]
    back = [bm.verts.new(P(xc + u, y1, z0 + z)) for u, z in pts]
    add_prism(bm, front, back)
    return finish(name, bm, mat, smooth_sides=False)


WIN, ARCH, DOOR, SHUT = [], [], [], bmesh.new()


def house(k, x0, w, storeys, gable, colour, arcade=False, d=13.0):
    xc = x0 + w / 2
    h = 4.4 + 3.5 * (storeys - 1)
    gh = w * 0.95
    wall = WALL[colour]
    block(f'house{k}', wall, x0, x0 + w, YF, YF + d, ZL - 0.3, ZL + h)
    block(f'houseBase{k}', M['white'], x0 - 0.05, x0 + w + 0.05, YF - 0.12, YF + 0.5, ZL - 0.3, ZL + 0.5)
    block(f'houseCornice{k}', M['white'], x0 - 0.15, x0 + w + 0.15, YF - 0.35, YF + 0.5, ZL + h - 0.45, ZL + h)
    for f in range(1, storeys):
        block(f'houseBand{k}{f}', M['white'], x0, x0 + w, YF - 0.12, YF + 0.5, ZL + 4.4 + 3.5 * (f - 1) - 0.25, ZL + 4.4 + 3.5 * (f - 1))
    for s in (0, 1):
        block(f'housePilaster{k}{s}', M['white'], x0 + s * (w - 0.45), x0 + s * (w - 0.45) + 0.45, YF - 0.15, YF + 0.5, ZL, ZL + h)
    if gable == 'flat':
        block(f'houseAttic{k}', wall, x0, x0 + w, YF, YF + 1.0, ZL + h, ZL + h + 1.4)
        block(f'houseAtticCap{k}', M['white'], x0 - 0.15, x0 + w + 0.15, YF - 0.2, YF + 1.1, ZL + h + 1.4, ZL + h + 1.7)
        hip_roof(f'houseRoof{k}', M['tiles'], xc * S, (YF + d / 2 + 0.3) * S, G + (ZL + h) * S, (w - 0.2) * S, (d - 1.2) * S, 3.0 * S, over=0.0)
    else:
        shape = {'bell': bell, 'step': stepped, 'neck': necked}[gable](w, gh)
        outline_prism(f'gableTrim{k}', M['white'], shape, xc, YF - 0.25, YF + 0.6, ZL + h - 0.01)
        kx, kz = (w - 0.7) / w, (gh - 0.4) / gh
        outline_prism(f'gable{k}', wall, [(u * kx, z * kz) for u, z in shape], xc, YF - 0.32, YF + 0.55, ZL + h - 0.01)
        gable_roof(f'houseRoof{k}', M['tiles'], x0 * S, (x0 + w) * S, (YF + 0.55) * S, (YF + d) * S, G + (ZL + h) * S, 0.74 * gh * S, over=0.0, along='y')
        c = P(xc, YF - 0.33, 0)
        WIN.append((c.x, c.y, G + (ZL + h + 0.3 * gh) * S, 0.9 * S, 1.5 * S, (0, -1), 'round'))
    n = 3 if w >= 7.0 else 2
    for f in range(storeys):
        z = ZL + (0.0 if f == 0 else 4.4 + 3.5 * (f - 1)) + (1.0 if f > 0 else 0.0)
        for j in range(n):
            u = x0 + w * (j + 0.5) / n
            c = P(u, YF - 0.02, 0)
            if f == 0:
                if arcade:
                    ARCH.append((c.x, c.y, G + ZL * S, (w / n - 0.9) * S, 3.6 * S, (0, -1), 'round'))
                elif j == n // 2:
                    DOOR.append((c.x, c.y, G + ZL * S, 1.4 * S, 2.8 * S, (0, -1), 'round'))
                else:
                    WIN.append((c.x, c.y, G + (ZL + 0.9) * S, 1.3 * S, 2.3 * S, (0, -1), 'rect'))
            else:
                WIN.append((c.x, c.y, G + z * S, 1.05 * S, 1.9 * S, (0, -1), 'rect'))
                for s in (-1, 1):
                    bmesh.ops.create_cube(SHUT, size=1.0, matrix=Matrix.Translation(P(u + s * 0.85, YF - 0.12, z + 0.95)) @ Matrix.Diagonal((0.5 * S, 0.12 * S, 1.95 * S, 1)))
    return h


ROW = [(7.0, 4, 'bell', 0, True), (6.0, 3, 'step', 1, False), (7.5, 4, 'neck', 2, True), (6.0, 3, 'bell', 3, False), (6.5, 4, 'flat', 4, True),
       (5.6, 3, 'step', 5, False), (7.5, 4, 'bell', 6, True), (6.0, 3, 'neck', 7, False), (6.5, 4, 'step', 9, False), (6.0, 3, 'bell', 8, True)]
x = -43.5
for k, (w, n, g, col, arc) in enumerate(ROW):
    house(k, x, w, n, g, col, arc)
    x += w
# the Penha building at the corner by the bridge: yellow, its curved gable and balconies trimmed in white
PX0, PW = x, 8.4
hp = house(len(ROW), PX0, PW, 4, 'bell', 0, True, d=16.0)
for f in (1, 2):
    z = ZL + 4.4 + 3.5 * (f - 1)
    block(f'penhaBalcony{f}', M['white'], PX0 + 0.6, PX0 + PW - 0.6, YF - 1.3, YF, z - 0.2, z + 0.05)
    block(f'penhaRail{f}', M['white'], PX0 + 0.6, PX0 + PW - 0.6, YF - 1.3, YF - 1.15, z, z + 1.0)
windows('arcades', M['recess'], ARCH, depth=0.3 * S)
glazed('houseWindows', WIN, M['white'], depth=0.25 * S, bars=True)
glazed('houseDoors', DOOR, M['white'], glass=M['shutter'], depth=0.3 * S, bars=False)
finish('shutters', SHUT, M['shutter'], smooth_sides=False)

# ------------------------------------------------------------------ Punda behind: lower houses, red roofs, a few trees
placed = []
for k in range(80):
    bx, by = rng.uniform(-44.0, 40.0), rng.uniform(YF + 17.0, 46.0)
    bw, bd = rng.uniform(6.0, 9.0), rng.uniform(6.0, 9.0)
    if max(math.hypot(bx + sx * bw / 2, by + sy * bd / 2) for sx in (-1, 1) for sy in (-1, 1)) > 44.0:
        continue
    if any(abs(bx - ox) < (bw + ow) / 2 + 1.5 and abs(by - oy) < (bd + od) / 2 + 1.5 for ox, oy, ow, od in placed):
        continue
    placed.append((bx, by, bw, bd))
for k, (bx, by, bw, bd) in enumerate(placed):
    bh = rng.uniform(5.0, 7.5)
    block(f'back{k}', WALL[rng.randrange(len(WALL))], bx - bw / 2, bx + bw / 2, by - bd / 2, by + bd / 2, ZL - 0.3, ZL + bh)
    gable_roof(f'backRoof{k}', M['tilesX'] if k % 2 else M['tiles'], (bx - bw / 2 - 0.3) * S, (bx + bw / 2 + 0.3) * S, (by - bd / 2 - 0.3) * S, (by + bd / 2 + 0.3) * S,
               G + (ZL + bh) * S, 2.8 * S, over=0.0, along='x' if k % 2 else 'y')
for k in range(14):
    tx, ty = rng.uniform(-40.0, 36.0), rng.uniform(YF + 15.0, 42.0)
    if math.hypot(tx, ty) > 42.0 or any(abs(tx - bx) < bw / 2 + 1.5 and abs(ty - by) < bd / 2 + 1.5 for bx, by, bw, bd in placed):
        continue
    c = P(tx, ty, ZL)
    tree(f'tree{k}', c.x, c.y, h=rng.uniform(6.0, 8.0) * S, r=rng.uniform(2.2, 3.0) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)

# ------------------------------------------------------------------ the Queen Emma Bridge on its pontoons, under its lamp arches
BX0, BX1 = PX0 + PW + 3.0, PX0 + PW + 10.0
BW = BX1 - BX0
for k in range(9):                                    # the pontoons
    y = YB1 - 2.0 - k * (YB1 - YB0 - 4.0) / 8
    block(f'pontoon{k}', M['pontoon'], BX0 + 0.3, BX1 - 0.3, y - 1.6, y + 1.6, -0.8, ZL - 0.4)
block('deck', M['deck'], BX0, BX1, YB0 - 1.2, YB1 + 1.2, ZL - 0.4, ZL + 0.05)
for s in (0, 1):
    xr = BX0 + 0.15 + s * (BW - 0.3)
    bar(f'rail{s}', M['steel'], P(xr, YB0 - 1.2, ZL + 1.1), P(xr, YB1 + 1.2, ZL + 1.1), 0.08 * S)
    for k in range(18):
        y = YB0 - 1.0 + k * (YB1 - YB0 + 2.0) / 17
        cylinder(f'railPost{s}{k}', M['steel'], 0.05 * S, 1.1 * S, P(xr, y, ZL + 0.05), segs=6)
BULBS = bmesh.new()
for k in range(11):
    y = YB0 + 0.5 + k * (YB1 - YB0 - 1.0) / 10
    pts = [P(BX0 + BW / 2 - BW / 2 * math.cos(math.pi * j / 12), y, ZL + 0.05 + 4.2 * math.sin(math.pi * j / 12)) for j in range(13)]
    tube(f'lampArch{k}', M['steel'], pts, 0.07 * S)
    for j in range(1, 12, 2):
        bmesh.ops.create_icosphere(BULBS, subdivisions=1, radius=0.18 * S, matrix=Matrix.Translation(pts[j]))
finish('bulbs', BULBS, M['bulb'], smooth_all=True)
block('bridgeHouse', M['white'], BX0 + 1.5, BX1 - 1.5, YB0 + 3.0, YB0 + 6.0, ZL, ZL + 2.6)
block('bridgeHouseRoof', M['pontoon'], BX0 + 1.3, BX1 - 1.3, YB0 + 2.8, YB0 + 6.2, ZL + 2.6, ZL + 2.9)

# ------------------------------------------------------------------ a tugboat in the bay
TX, TY = -20.0, -12.0
bm = bmesh.new()
rows = []
for i in range(9):
    t = i / 8
    u = -6.0 + 12.0 * t
    w = 2.2 * (1.0 - max(0.0, (t - 0.65) / 0.35) ** 1.7) + 0.05
    rows.append([bm.verts.new(P(TX + u, TY - w, 1.6)), bm.verts.new(P(TX + u, TY - w * 0.9, -0.5)), bm.verts.new(P(TX + u, TY + w * 0.9, -0.5)), bm.verts.new(P(TX + u, TY + w, 1.6))])
for A, B in zip(rows, rows[1:]):
    for k in range(3):
        bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    bm.faces.new((A[3], A[0], B[0], B[3]))
bm.faces.new(list(reversed(rows[0])))
bm.faces.new(rows[-1])
finish('tugHull', bm, M['tugRed'], smooth_sides=False)
block('tugCabin', M['white'], TX - 2.5, TX + 1.5, TY - 1.4, TY + 1.4, 1.5, 3.8)
block('tugWheelhouse', M['white'], TX - 1.0, TX + 1.5, TY - 1.1, TY + 1.1, 3.8, 5.4)
block('tugRoof', M['tugBlack'], TX - 1.2, TX + 1.7, TY - 1.3, TY + 1.3, 5.4, 5.6)
cylinder('tugFunnel', M['tugBlack'], 0.5 * S, 2.0 * S, P(TX - 1.8, TY, 3.8), segs=12)
TW = [(P(TX + u, TY - 1.12, 0).x, P(TX + u, TY - 1.12, 0).y, G + 4.3 * S, 0.7 * S, 0.7 * S, (0, -1), 'rect') for u in (-0.5, 0.6)]
windows('tugWindows', M['window'], TW, depth=0.1 * S)

# ------------------------------------------------------------------ Otrobanda's quay: palms, lamps, market umbrellas, benches


def palm(name, x, y, z, h, lean):
    pts = [P(x, y, z), P(x + lean * 0.3, y, z + h * 0.35), P(x + lean * 0.75, y + lean * 0.1, z + h * 0.7), P(x + lean, y + lean * 0.15, z + h)]
    tube(name + 'Trunk', M['palm'], pts, 0.3 * S)
    top = pts[-1]
    bm = bmesh.new()
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for q in range(5):
            t = q / 4
            r = 3.8 * t
            dz = 0.9 * t - 2.4 * t * t
            w = 0.7 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12))
            c = Vector((top.x + ca * r * S, top.y + sa * r * S, top.z + dz * S))
            side = Vector((-sa * w * S, ca * w * S, 0))
            pair = (bm.verts.new(c - side), bm.verts.new(c + side))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


for k, x in enumerate((-34.0, -21.0, -8.0, 5.0, 18.0)):
    y = YB0 - 4.5
    if math.hypot(x, y) < 42.0:
        palm(f'palm{k}', x, y, ZL, rng.uniform(7.5, 9.0), rng.uniform(-1.2, 1.2))
for k, x in enumerate((-27.5, -14.5, -1.5, 11.5, 24.5)):
    y = YB0 - 2.5
    cylinder(f'lampPost{k}', M['pontoon'], 0.1 * S, 4.0 * S, P(x, y, ZL), segs=8)
    bmesh_lamp = bmesh.new()
    bmesh.ops.create_icosphere(bmesh_lamp, subdivisions=2, radius=0.35 * S, matrix=Matrix.Translation(P(x, y, ZL + 4.2)))
    finish(f'lamp{k}', bmesh_lamp, M['bulb'], smooth_all=True)
UMB = ['#e95a4f', '#f2c94c', '#5aa6d6', '#7cc49a']
for k, (x, y) in enumerate(((-26.0, -33.0), (-18.0, -35.0), (-10.0, -34.0), (-2.0, -36.0), (10.0, -33.0), (18.0, -31.5))):
    if math.hypot(x, y) > 42.0:
        continue
    cylinder(f'umbPole{k}', M['white'], 0.06 * S, 2.6 * S, P(x, y, ZL), segs=6)
    lathe(f'umbrella{k}', material(f'umb{k}', UMB[k % 4], 0.6), [(1.9 * S, 0.0), (1.0 * S, 0.35 * S), (0.0, 0.6 * S)], P(x, y, ZL + 2.2), segs=8)
    block(f'stall{k}', M['deck'], x - 1.0, x + 1.0, y - 0.6, y + 0.6, ZL, ZL + 0.9)

for k, (x0, x1, y0, y1) in enumerate(((-12.0, -4.0, -41.0, -38.0), (2.0, 10.0, -41.0, -38.0), (14.0, 20.0, -38.0, -35.0), (-22.0, -17.0, -39.5, -37.0))):
    if max(math.hypot(xx, yy) for xx in (x0, x1) for yy in (y0, y1)) > 43.0:
        continue
    block(f'bedKerb{k}', M['white'], x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, ZL - 0.2, ZL + 0.35)
    block(f'bed{k}', M['lawn'], x0, x1, y0, y1, ZL - 0.2, ZL + 0.42)
    for j in range(3):
        c = P(x0 + (x1 - x0) * (j + 0.5) / 3, (y0 + y1) / 2, ZL + 0.4)
        tree(f'bush{k}{j}', c.x, c.y, h=rng.uniform(1.6, 2.4) * S, r=rng.uniform(0.9, 1.2) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)

# ------------------------------------------------------------------ people on the quays and the bridge
SPOTS = [(-40.0, 2.0), (-33.0, 1.5), (-28.0, 2.5), (-18.0, 1.8), (-8.0, 2.2), (2.0, 1.6), (10.0, 2.4), (18.0, 1.8), (BX0 + 2.0, -8.0), (BX0 + 5.0, -20.0),
         (BX0 + 3.0, -20.0), (-30.0, -28.0), (-16.0, -30.0), (-5.0, -29.0), (6.0, -31.0), (14.0, -28.5), (-22.0, -33.0)]
for k, (x, y) in enumerate(SPOTS):
    c = P(x, y, ZL + (0.05 if BX0 < x < BX1 else 0.0))
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.85)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('willemstad')
