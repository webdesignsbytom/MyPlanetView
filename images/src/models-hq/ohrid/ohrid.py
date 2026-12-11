# Ohrid in the high-quality look (hq.py), laid out in metres: the little Byzantine Church of Saint John at
# Kaneo on its rocky headland above Lake Ohrid, a cross-in-square of stone courses banded with brick,
# its red tiled roofs stepping up to the octagonal drum and its dome, the many-sided apse towards the
# lake, the narthex; the limestone cliff dropping into the clear blue-green water, the path along its
# top, pines; Kaneo's houses, white with red roofs, by their pebble beach and wooden pier at the foot
# of the slope; a rowing boat and a little tour boat on the lake.
# Run: blender -b --factory-startup -P ohrid.py -- ohrid-1024.png 1024 ohrid.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='water')
rng = random.Random(1280)
S = 0.036
TURN = math.radians(-26.0)
SEA = 0.6                                             # the lake's surface over the turf, in metres
RC = PLINTH_R * 0.995 / S
R2 = math.sqrt(2.0)

M['lake'] = material('lakeOhrid', '#2f8fa0', 0.05, vary='#3a9cab', vary_scale=6, bump=0.04, bump_scale=40, coat=0.8)
M['lakebed'] = material('lakeBed', '#6f8f86', 0.9)
M['limestone'] = layered('kaneoLimestone', ['#9a917f', '#837a69', '#a89f8b', '#8c8371'], scale=14.0, distortion=3.5, rough=0.9, bump=0.9, bump_scale=110)
M['grassO'] = material('kaneoGrass', '#6f9440', 0.88, vary='#7ea24a', vary_scale=10, bump=0.4, bump_scale=240)
M['dryGrass'] = material('kaneoDryGrass', '#9a9a58', 0.9, vary='#a8a463', vary_scale=10, bump=0.4, bump_scale=240)
M['pathO'] = material('kaneoPath', '#c9bb9c', 0.9, vary='#b9ab8c', vary_scale=40, bump=0.3, bump_scale=400)
M['pebbles'] = material('kaneoPebbles', '#d4cbb6', 0.9, vary='#c2b8a2', vary_scale=60, bump=0.6, bump_scale=600)
M['cloisonne'] = cavity(striped('kaneoCourses', ['#cdb594', '#c4aa88', '#cdb594', '#c4aa88', '#ddd0b9', '#a95a3d'], 'Z', 0.314 / (1.2 * S), rough=0.85), 0.02, 0.6)
M['brickO'] = cavity(material('kaneoBrick', '#a95a3d', 0.8, vary='#9b5036', vary_scale=60, bump=0.3, bump_scale=500), 0.02, 0.6)
M['tilesO'] = banded(material('kaneoTiles', '#b4553a', 0.7, vary='#a44b33', vary_scale=40, bump=0.25, bump_scale=300), 'Z', 1 / (0.25 * S), 0.32)
M['whiteO'] = material('kaneoWhite', '#efe9dd', 0.7, vary='#e5ddcf', vary_scale=30)
M['woodO'] = material('kaneoWood', '#7a5a3e', 0.8, vary='#6b4d34', vary_scale=30, bump=0.2, bump_scale=300)
M['boatWhite'] = material('boatWhite', '#f2f0ea', 0.5, coat=0.3)
M['boatBlueO'] = material('boatBlue', '#2c6aa6', 0.5, coat=0.3)
M['canopy'] = material('boatCanopy', '#c94c3a', 0.7)
M['recessO'] = material('kaneoRecess', '#2b2723', 0.9)
M['pineO'] = material('kaneoPine', '#355a30', 0.8, vary='#40683a', vary_scale=20, bump=0.4, bump_scale=200)


def P(x, y, z):
    return Vector((x * S, y * S, G + (z + SEA) * S))


def Z(z):
    return G + (z + SEA) * S


def xy(x, y):
    return (x * S, y * S)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


# ------------------------------------------------------------------ the shore: the lake in front and to the left, the headland behind and right
C0 = -2.8                                             # the shoreline's offset


def frame(x, y):
    """(s, d): along the shore (towards the front right) and inland from it."""
    s = (x - y) / R2
    return s, (x + y) / R2 - C0 - 3.0 * math.sin(s / 9.0) - 1.2 * math.sin(s / 3.7 + 1.0)


def at(s, d):
    """The point s along the shore and d inland."""
    dd = d + C0 + 3.0 * math.sin(s / 9.0) + 1.2 * math.sin(s / 3.7 + 1.0)
    return (s + dd) / R2, (dd - s) / R2


def plateau(s):
    return 3.0 + 19.0 * smooth((s + 12.0) / 22.0) * (1.0 - 0.7 * smooth((s - 14.0) / 14.0))


def slope_w(s):
    """How wide the slope up from the water is: a cliff under the church, gentler either side."""
    return 3.0 + 9.0 * (1.0 - smooth((s + 12.0) / 22.0)) + 8.0 * smooth((s - 18.0) / 12.0)


def height(x, y):
    s, d = frame(x, y)
    top = plateau(s)
    if d < 0.0:
        h = -3.0 + 2.6 * smooth((d + 6.0) / 6.0)
    else:
        w = slope_w(s)
        h = top * smooth(d / w) ** (0.6 if top > 10.0 else 1.0) + 4.0 * smooth((d - 24.0) / 18.0) + 0.6 * math.sin(x / 4.0) * math.cos(y / 5.0) * smooth(d / 6.0)
    return h * (1.0 - smooth((math.hypot(x, y) - (RC - 7.0)) / 6.6)) if h > 0.0 else h


CH_S, CH_D = 8.0, 12.5                                # the church
CHX, CHY = at(CH_S, CH_D)
CHZ = height(CHX, CHY)
VILLAGE = -22.0


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    s, d = frame(xm, ym)
    if d < 0.0:
        return 1
    if nz < 0.5 and z / S > SEA + 1.0:
        return 2
    if d < 3.5 and s < -8.0:
        return 5
    if (abs(d - (6.0 + 0.25 * (s + 22.0))) < 0.9 and -26.0 < s < CH_S - 1.0) or math.hypot(xm - CHX, ym - CHY) < 9.0:
        return 4
    return 3 if math.sin(xm * 0.4 + math.sin(ym * 0.3)) > 0.4 else 0


land = terrain('ground', lambda x, y: max(-0.004, (height(x / S, y / S) + SEA) * S),
               [M['grassO'], M['lakebed'], M['limestone'], M['dryGrass'], M['pathO'], M['pebbles']], pick, rings=210, segs=630)
slab('lake', M['lake'], [(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], G - 0.003, G + SEA * S, margin=0.015)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the Church of Saint John at Kaneo: e along its axis towards the apse (the lake), w across
AX, AY = -1.0 / R2, -1.0 / R2
BX, BY = -AY, AX
ANG = math.atan2(AY, AX)


def cw(e, w):
    return CHX + e * AX + w * BX, CHY + e * AY + w * BY


def cp(e, w, z):
    return P(*cw(e, w), CHZ + z)


def cbox(bm, e0, w0, e1, w1, z0, z1):
    cube(bm, *cw((e0 + e1) / 2, (w0 + w1) / 2), CHZ + (z0 + z1) / 2, e1 - e0, w1 - w0, z1 - z0, rot=ANG)


def gable_wall(bm, e0, e1, w0, w1, z0, rise, along):
    """A gable's triangle of wall: its ridge along e (or along w)."""
    if along == 'e':
        wm = (w0 + w1) / 2
        add_prism(bm, [bm.verts.new(cp(e0, w, z)) for w, z in ((w0, z0), (w1, z0), (wm, z0 + rise))], [bm.verts.new(cp(e1, w, z)) for w, z in ((w0, z0), (w1, z0), (wm, z0 + rise))])
    else:
        em = (e0 + e1) / 2
        add_prism(bm, [bm.verts.new(cp(e, w0, z)) for e, z in ((e0, z0), (e1, z0), (em, z0 + rise))], [bm.verts.new(cp(e, w1, z)) for e, z in ((e0, z0), (e1, z0), (em, z0 + rise))])


def roof(bm, e0, e1, w0, w1, z0, rise, along, over=0.35, t=0.22):
    """A pitched roof of two tiled slabs over the gable, overhanging by `over`."""
    if along == 'e':
        a0, a1, half, mid = e0 - over, e1 + over, (w1 - w0) / 2 + over, (w0 + w1) / 2
        pt = lambda a, c, z: cp(a, mid + c, z)
    else:
        a0, a1, half, mid = w0 - over, w1 + over, (e1 - e0) / 2 + over, (e0 + e1) / 2
        pt = lambda a, c, z: cp(mid + c, a, z)
    slope = rise / (half - over)
    for side in (-1, 1):
        ze = z0 - over * slope
        top = [bm.verts.new(pt(a, c, z)) for a, c, z in ((a0, 0.0, z0 + rise + t), (a1, 0.0, z0 + rise + t), (a1, side * half, ze + t), (a0, side * half, ze + t))]
        low = [bm.verts.new(pt(a, c, z)) for a, c, z in ((a0, 0.0, z0 + rise), (a1, 0.0, z0 + rise), (a1, side * half, ze), (a0, side * half, ze))]
        add_prism(bm, top, low)


def hip(bm, e0, w0, e1, w1, z0, rise, over=0.4):
    em, wm = (e0 + e1) / 2, (w0 + w1) / 2
    base = [bm.verts.new(cp(e, w, z0 - 0.2)) for e, w in ((e0 - over, w0 - over), (e1 + over, w0 - over), (e1 + over, w1 + over), (e0 - over, w1 + over))]
    top = [bm.verts.new(cp(e, w, z0 + rise)) for e, w in ((em - 0.2, wm - 0.2), (em + 0.2, wm - 0.2), (em + 0.2, wm + 0.2), (em - 0.2, wm + 0.2))]
    add_prism(bm, base, top)


WALL, ROOF, BRICK, OPEN = bmesh.new(), bmesh.new(), bmesh.new(), []
cbox(WALL, -5.0, -5.0, 5.0, 5.0, -0.6, 6.0)                       # the square's corner bays
cbox(WALL, -5.0, -2.6, 5.0, 2.6, -0.6, 8.0)                       # the cross's arms, higher
cbox(WALL, -2.6, -5.0, 2.6, 5.0, -0.6, 8.0)
gable_wall(WALL, -5.0, 5.0, -2.6, 2.6, 8.0, 2.2, 'e')
gable_wall(WALL, -2.6, 2.6, -5.0, 5.0, 8.0, 2.2, 'w')
cbox(WALL, -8.6, -4.0, -5.0, 4.0, -0.6, 5.0)                      # the narthex at the west end
hip(ROOF, -5.0, -5.0, 5.0, 5.0, 6.0, 1.5)
roof(ROOF, -5.0, 5.0, -2.6, 2.6, 8.0, 2.2, 'e')
roof(ROOF, -2.6, 2.6, -5.0, 5.0, 8.0, 2.2, 'w')
roof(ROOF, -8.6, -5.0, -4.0, 4.0, 5.0, 1.6, 'w', over=0.3)
for z in (2.8, 5.6):                                              # brick courses round the walls
    cbox(BRICK, -5.06, -5.06, 5.06, 5.06, z, z + 0.22)
for e in (-5.06, 5.06):                                           # brick arches framing the gable windows
    for w in (-0.85, 0.85):
        cbox(BRICK, e - 0.04, w - 0.12, e + 0.04, w + 0.12, 6.2, 8.2)
finish('kaneoWalls', WALL, M['cloisonne'], smooth_sides=False)
finish('kaneoRoofs', ROOF, M['tilesO'], smooth_sides=False)
# the drum and its dome on the crossing
DX, DY = cw(0.0, 0.0)
lathe('kaneoDrum', M['cloisonne'], [(2.15 * S, 0.0), (2.15 * S, 4.2 * S), (2.45 * S, 4.4 * S), (2.45 * S, 4.7 * S), (0.0, 4.7 * S)], P(DX, DY, CHZ + 8.8), segs=8)
lathe('kaneoDome', M['tilesO'], [(2.55 * S, 0.0), (2.4 * S, 0.6 * S), (1.9 * S, 1.4 * S), (1.0 * S, 2.0 * S), (0.0, 2.3 * S)], P(DX, DY, CHZ + 13.45), segs=8, smooth=False)
CROSS = bmesh.new()
cube(CROSS, DX, DY, CHZ + 16.4, 0.14, 0.14, 1.6)
cube(CROSS, DX, DY, CHZ + 16.7, 0.8, 0.12, 0.12, ANG + math.pi / 2)
finish('kaneoCross', CROSS, M['woodO'], smooth_sides=False)
for k in range(8):
    a = (k + 0.5) * 2 * math.pi / 8
    r = 2.15 * math.cos(math.pi / 8) + 0.02
    OPEN.append((*xy(DX + r * math.cos(a), DY + r * math.sin(a)), Z(CHZ + 10.1), 0.55 * S, 1.7 * S, (math.cos(a), math.sin(a)), 'round'))
    cube(BRICK, DX + (r + 0.02) * math.cos(a), DY + (r + 0.02) * math.sin(a), CHZ + 11.95, 0.9, 0.08, 0.18, a + math.pi / 2)
# the apse towards the lake, many-sided
PX, PY = cw(5.0, 0.0)
lathe('kaneoApse', M['cloisonne'], [(2.7 * S, 0.0), (2.7 * S, 6.6 * S), (0.0, 6.6 * S)], P(PX, PY, CHZ - 0.6), segs=8)
lathe('kaneoApseRoof', M['tilesO'], [(3.0 * S, 0.0), (2.3 * S, 0.7 * S), (0.4 * S, 1.8 * S), (0.0, 1.9 * S)], P(PX, PY, CHZ + 5.85), segs=8)
lathe('kaneoApseBricks', M['brickO'], [(2.76 * S, 0.0), (2.76 * S, 0.9 * S), (0.0, 0.9 * S)], P(PX, PY, CHZ + 4.4), segs=8)
for k in range(8):
    a = (k + 0.5) * 2 * math.pi / 8
    if math.cos(a - ANG) < 0.3:
        continue
    r = 2.7 * math.cos(math.pi / 8) + 0.02
    OPEN.append((*xy(PX + r * math.cos(a), PY + r * math.sin(a)), Z(CHZ + 1.9), 0.5 * S, 2.0 * S, (math.cos(a), math.sin(a)), 'round'))
    for q in range(3):                                            # the brick niches of the apse's band
        u = (q - 1) * 0.6
        OPEN.append((*xy(PX + (r + 0.12) * math.cos(a) - u * math.sin(a), PY + (r + 0.12) * math.sin(a) + u * math.cos(a)), Z(CHZ + 4.5), 0.3 * S, 0.7 * S,
                     (math.cos(a), math.sin(a)), 'round'))
for e, w, n in ((-5.02, 0.0, (-AX, -AY)), (5.02, 1.8, (AX, AY)), (0.0, 5.02, (BX, BY)), (0.0, -5.02, (-BX, -BY))):
    OPEN.append((*xy(*cw(e, w)), Z(CHZ + 6.3), 0.7 * S, 1.8 * S, n, 'round'))
for e in (-3.8, 3.8):
    for w, n in ((5.02, (BX, BY)), (-5.02, (-BX, -BY))):
        OPEN.append((*xy(*cw(e, w)), Z(CHZ + 2.2), 0.5 * S, 1.5 * S, n, 'round'))
OPEN.append((*xy(*cw(-6.8, -4.02)), Z(CHZ), 1.2 * S, 2.4 * S, (-BX, -BY), 'round'))
finish('kaneoBricks', BRICK, M['brickO'], smooth_sides=False)
windows('kaneoOpenings', M['recessO'], OPEN, depth=0.16 * S)

# ------------------------------------------------------------------ Kaneo's houses by the beach, the pier
UANG = math.atan2(-1.0, 1.0)
HOUSE_SPOTS = [(-29.0, 7.5, 5.5), (-24.0, 6.0, 5.0), (-18.5, 6.5, 5.5), (-25.5, 12.5, 5.0)]
HW, HR = bmesh.new(), bmesh.new()
SH = []
for k, (hs, hd, hl) in enumerate(HOUSE_SPOTS):
    x, y = at(hs, hd)
    z = height(x, y)
    m = Matrix.Translation(P(x, y, z - 0.8)) @ Matrix.Rotation(UANG, 4, 'Z')
    bmesh.ops.create_cube(HW, size=1.0, matrix=m @ Matrix.Translation((0, 0, 3.0 * S)) @ Matrix.Diagonal((hl * S, 4.2 * S, 6.0 * S, 1)))
    base = [HR.verts.new(m @ Vector((sx * (hl / 2 + 0.45) * S, sy * 2.55 * S, 5.9 * S))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = [HR.verts.new(m @ Vector((sx * (hl / 2 - 1.6) * S, sy * 0.12 * S, 7.9 * S))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    add_prism(HR, base, top)
    face = m.to_3x3() @ Vector((0, -1, 0))
    for q in range(2):
        for zz in (1.6, 4.1):
            u = (q - 0.5) * hl * 0.45
            pw = m @ Vector((u * S, -2.12 * S, 0.0))
            SH.append((pw.x, pw.y, Z(z - 0.8 + zz), 0.9 * S, 1.2 * S, (face.x, face.y), 'rect'))
    bal = m @ Vector((0.0, -2.6 * S, 3.5 * S))                    # a wooden balcony towards the lake
    bmesh.ops.create_cube(HW, size=1.0, matrix=Matrix.Translation(bal) @ Matrix.Rotation(UANG, 4, 'Z') @ Matrix.Diagonal((hl * 0.8 * S, 1.0 * S, 0.2 * S, 1)))
finish('kaneoHouses', HW, M['whiteO'], smooth_sides=False)
finish('kaneoHouseRoofs', HR, M['tilesO'], smooth_sides=False)
glazed('kaneoHouseWindows', SH, M['woodO'], depth=0.12 * S)
PIER = bmesh.new()
for q in range(9):
    x, y = at(-19.5, 1.0 - 1.3 * q)
    cube(PIER, x, y, 0.75, 1.5, 1.3, 0.15, UANG + math.pi / 2)
    if q % 2 == 0:
        for side in (-0.6, 0.6):
            px, py = x + side / R2, y - side / R2
            cube(PIER, px, py, -0.8, 0.18, 0.18, 3.2)
finish('kaneoPier', PIER, M['woodO'], smooth_sides=False)

# ------------------------------------------------------------------ boats on the lake
def boat(name, x, y, ang, L, W, hull, canopy=None):
    m = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(ang, 4, 'Z')
    bm = bmesh.new()
    outline = [(-L / 2, -W / 2), (L * 0.3, -W / 2), (L / 2, 0.0), (L * 0.3, W / 2), (-L / 2, W / 2)]
    add_prism(bm, [bm.verts.new(m @ Vector((u * S, v * S, 0.55 * S))) for u, v in outline],
              [bm.verts.new(m @ Vector((u * 0.85 * S, v * 0.7 * S, -0.35 * S))) for u, v in outline])
    finish(name, bm, M[hull], smooth_sides=False)
    if canopy:
        cb = bmesh.new()
        bmesh.ops.create_cube(cb, size=1.0, matrix=m @ Matrix.Translation((-L * 0.1 * S, 0, 2.0 * S)) @ Matrix.Diagonal((L * 0.6 * S, W * 0.95 * S, 0.12 * S, 1)))
        for u in (-L * 0.38, L * 0.18):
            for v in (-W * 0.4, W * 0.4):
                bmesh.ops.create_cube(cb, size=1.0, matrix=m @ Matrix.Translation((u * S, v * S, 1.25 * S)) @ Matrix.Diagonal((0.08 * S, 0.08 * S, 1.5 * S, 1)))
        finish(name + 'Canopy', cb, M[canopy], smooth_sides=False)


boat('rowingBoat', -15.0, -12.0, 0.6, 4.2, 1.5, 'boatBlueO')
for side in (-1, 1):
    a = 0.6 + side * 1.3
    tube(f'oar{side}', M['woodO'], [P(-15.0, -12.0, 0.6), P(-15.0 + 2.2 * math.cos(a), -12.0 + 2.2 * math.sin(a), -0.1)], 0.05 * S)
person('rower', *xy(-15.2, -12.1), 0.6, 'red', scale=0.55, z=Z(0.1))
boat('tourBoat', -5.0, -24.0, 2.4, 9.0, 2.8, 'boatWhite', canopy='canopy')
for k, u in enumerate((-1.6, 0.4)):
    person(f'tourist{k}', *xy(-5.0 + u * math.cos(2.4), -24.0 + u * math.sin(2.4)), 2.4, ('yellow', 'blue')[k], scale=0.55, z=Z(0.3))
for k in range(3):                                                  # boats drawn up on the beach
    x, y = at(-27.0 + 3.0 * k, 1.6)
    boat(f'beached{k}', x, y, UANG + 1.4 + 0.2 * k, 4.0, 1.4, ('boatBlueO', 'boatWhite', 'boatBlueO')[k])

# ------------------------------------------------------------------ pines on the headland, kept off the church's front
CROWNS = []
SPOTS = []
for _ in range(2500):
    x, y = rng.uniform(-41, 41), rng.uniform(-41, 41)
    s, d = frame(x, y)
    w = slope_w(s)
    if (d < w + 1.5 or math.hypot(x, y) > RC - 8.0 or math.hypot(x - CHX, y - CHY) < 10.0 or (d < CH_D + 2.0 and abs(s - CH_S) < 12.0)
            or (s < -10.0 and d < 17.0) or abs(d - (6.0 + 0.25 * (s + 22.0))) < 2.5 or any(math.hypot(x - a, y - b) < 4.5 for a, b in SPOTS)):
        continue
    SPOTS.append((x, y))
for k, (x, y) in enumerate(SPOTS[:24]):
    z = height(x, y)
    h = rng.uniform(8.0, 12.0)
    tube(f'pineTrunk{k}', M['trunk'], [P(x, y, z - 0.3), P(x + 0.3, y, z + h * 0.6), P(x + 0.5, y + 0.2, z + h)], 0.25 * S)
    for q in range(6):
        b = 2 * math.pi * q / 6 + rng.random()
        r = rng.uniform(1.0, 2.4)
        CROWNS.append((P(x + 0.5 + math.cos(b) * r, y + 0.2 + math.sin(b) * r, z + h + rng.uniform(-1.0, 0.5)).to_tuple(), rng.uniform(1.5, 2.2) * S, 0.7))
    CROWNS.append((P(x + 0.5, y + 0.2, z + h + 0.8).to_tuple(), 2.0 * S, 0.7))
blob_cloud('pineCrowns', M['pineO'], CROWNS, subdivisions=2)
BUSH = []
for _ in range(1500):
    x, y = rng.uniform(-41, 41), rng.uniform(-41, 41)
    s, d = frame(x, y)
    if d < slope_w(s) + 0.5 or math.hypot(x, y) > RC - 4.0 or math.hypot(x - CHX, y - CHY) < 8.5 or abs(d - (6.0 + 0.25 * (s + 22.0))) < 1.6 or (s < -10.0 and d < 13.0):
        continue
    BUSH.append((P(x, y, height(x, y) + 0.2).to_tuple(), rng.uniform(0.6, 1.2) * S, 0.7))
blob_cloud('scrub', M['leafDark'], BUSH[:140], subdivisions=1)
LEDGE = []                                                          # bushes clinging to the cliff
for _ in range(3000):
    x, y = rng.uniform(-41, 41), rng.uniform(-41, 41)
    s, d = frame(x, y)
    if 0.6 < d < slope_w(s) and height(x, y) > 2.5 and math.hypot(x, y) < RC - 5.0 and rng.random() < 0.35:
        LEDGE.append((P(x, y, height(x, y) - 0.15).to_tuple(), rng.uniform(0.5, 0.9) * S, 0.8))
blob_cloud('cliffScrub', M['pineO'], LEDGE[:110], subdivisions=1)

# ------------------------------------------------------------------ people
for k, (ps, pd) in enumerate(((-6.0, 10.5), (2.0, 12.6), (CH_S - 2.0, CH_D - 6.5), (CH_S + 2.5, CH_D - 7.0), (-21.0, 2.5), (-25.0, 3.0))):
    x, y = at(ps, pd)
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'yellow', 'blue', 'green', 'white', 'denim')[k % 6], scale=0.55, z=Z(height(x, y)) + 0.0004)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('ohrid')
