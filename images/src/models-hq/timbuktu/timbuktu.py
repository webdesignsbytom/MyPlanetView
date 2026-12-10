# Timbuktu in the high-quality look (hq.py), laid out in metres: the Djinguereber Mosque, built of banco
# (sun-dried mud) round its courtyard: the battered outer walls with their buttresses, each crowned by a
# little cone, the flat roofs of the prayer hall and the galleries, the tapering main minaret bristling
# with the toron, the palm-wood beams left in the walls as the scaffolding for the yearly replastering,
# and the smaller mihrab tower on the east wall; around it on the sand, a few of the town's flat-roofed
# mud houses with their carved wooden windows, acacias and people.
# Run: blender -b --factory-startup -P timbuktu.py -- timbuktu-1024.png 1024 timbuktu.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(1327)
M['tbMud'] = material('tbMud', '#a96f3e', 0.95, vary='#9a6436', vary_scale=9, bump=0.35, bump_scale=140)
M['tbMud2'] = material('tbMud2', '#9a6235', 0.95, vary='#8a582f', vary_scale=9, bump=0.35, bump_scale=140)
M['tbRoof'] = material('tbRoof', '#bb8552', 0.95, vary='#ad7849', vary_scale=7, bump=0.3, bump_scale=120)
M['tbCourt'] = material('tbCourt', '#d9b37a', 0.95, vary='#cba66c', vary_scale=4, bump=0.25, bump_scale=300)
M['tbDark'] = material('tbDark', '#3a2618', 0.8)
M['tbHouse'] = material('tbHouse', '#c49169', 0.95, vary='#b5835c', vary_scale=8, bump=0.3, bump_scale=140)
M['tbHouse2'] = material('tbHouse2', '#b37f57', 0.95, vary='#a3714b', vary_scale=8, bump=0.3, bump_scale=140)
M['tbAcacia'] = material('tbAcacia', '#6f8f3c', 0.85, vary='#5e7d31', vary_scale=14, bump=0.4, bump_scale=90)
M['tbSand'] = material('tbSand', '#ebd29e', 0.95, vary='#e0c48b', vary_scale=3, bump=0.2, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['tbSand']

S = 0.0278              # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = 0.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def tbox(bm, x0, y0, x1, y1, z0, z1, inset=0.0):
    """A box whose sides lean in by `inset` at the top, as mud walls are built."""
    lo = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    hi = [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in lo], [bm.verts.new(P(x, y, z1)) for x, y in hi])


BEFORE = set(bpy.data.objects)
mud, mud2, roof, wood = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
CONES = []
WIN = []


def window(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


TORON = []                                  # the palm-wood beams: (x, y, z, the face's outward normal, length)


def toron_row(x0, y0, x1, y1, z, n, step=1.4, length=0.9):
    L = math.hypot(x1 - x0, y1 - y0)
    k = max(1, int(L / step))
    for i in range(k + 1):
        f = i / k
        TORON.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z, n, length))


def pinnacle(x, y, z, r=0.5, h=1.5):
    CONES.append((x, y, z, r, h))


# ------------------------------------------------------------------ the mosque's ranges round the court
X0, X1, Y0, Y1 = -34.0, 34.0, -24.0, 24.0
HX = 6.0                                    # the prayer hall from here east
RH, HH = 4.8, 5.6                           # the galleries' and the hall's roofs
tbox(mud, HX, Y0, X1, Y1, 0.0, HH, 0.35)                                  # the prayer hall
tbox(mud, X0, 14.0, HX + 0.5, Y1, 0.0, RH, 0.3)                          # the north gallery
tbox(mud, X0, Y0, HX + 0.5, -16.0, 0.0, RH, 0.3)                         # the south gallery
tbox(mud, X0, -16.2, -29.0, 14.2, 0.0, RH, 0.3)                          # the west gallery
# the roofs: a slightly raised crust, and the parapets round the outer edges
for x0, y0, x1, y1, z in ((HX + 0.35, Y0 + 0.35, X1 - 0.35, Y1 - 0.35, HH), (X0 + 0.3, 14.3, HX + 0.2, Y1 - 0.3, RH),
                          (X0 + 0.3, Y0 + 0.3, HX + 0.2, -16.3, RH), (X0 + 0.3, -16.0, -29.3, 14.0, RH)):
    tbox(roof, x0, y0, x1, y1, z - 0.05, z + 0.08, 0.0)
PAR = 0.75


def parapet(x0, y0, x1, y1, z, t=0.55):
    if abs(x1 - x0) > abs(y1 - y0):
        tbox(mud2, x0, y0, x1, y0 + t, z - 0.1, z + PAR, 0.08)
    else:
        tbox(mud2, x0, y0, x0 + t, y1, z - 0.1, z + PAR, 0.08)


i = 0.35
parapet(HX + i, Y0 + i, X1 - i, Y0 + i, HH)                    # the hall's south edge
parapet(HX + i, Y1 - i - 0.55, X1 - i, Y1 - i, HH)             # north
parapet(X1 - i - 0.55, Y0 + i, X1 - i, Y1 - i, HH)             # east
parapet(HX + i, Y0 + i, HX + i, -16.0, HH)                     # the hall's west edge, south of the court
parapet(HX + i, 14.0, HX + i, Y1 - i, HH)
parapet(HX + i, -16.0, HX + i, 14.0, HH)                       # above the court's east arcade
i = 0.3
parapet(X0 + i, Y0 + i, HX, Y0 + i, RH)                        # the galleries' outer edges
parapet(X0 + i, Y1 - i - 0.55, HX, Y1 - i, RH)
parapet(X0 + i, Y0 + i, X0 + i, Y1 - i, RH)

# the buttresses on the outer walls, each with its cone
def buttresses(x0, y0, x1, y1, n, top, step=3.6):
    L = math.hypot(x1 - x0, y1 - y0)
    k = int(L / step)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    for j in range(1, k):
        x, y = x0 + ux * L * j / k, y0 + uy * L * j / k
        cx, cy = x + n[0] * 0.35, y + n[1] * 0.35
        w = 0.5
        tbox(mud, cx - (w if n[0] == 0 else 0.4), cy - (w if n[1] == 0 else 0.4), cx + (w if n[0] == 0 else 0.4), cy + (w if n[1] == 0 else 0.4), 0.0, top + 0.6, 0.12)
        pinnacle(cx, cy, top + 0.55, 0.42, 1.3)
        TORON.append((cx + n[0] * 0.4, cy + n[1] * 0.4, top - 1.2, n, 0.6))


buttresses(X0, Y0, HX, Y0, (0, -1), RH)
buttresses(HX, Y0, X1, Y0, (0, -1), HH)
buttresses(X0, Y1, HX, Y1, (0, 1), RH)
buttresses(HX, Y1, X1, Y1, (0, 1), HH)
buttresses(X0, Y0, X0, Y1, (-1, 0), RH)
buttresses(X1, Y0, X1, -4.0, (1, 0), HH)
buttresses(X1, 4.0, X1, Y1, (1, 0), HH)
# pinnacles along the parapets facing the court
for j in range(12):
    pinnacle(HX + 0.6, -15.0 + j * 2.6, HH + 0.65, 0.35, 1.0)
for j in range(13):
    pinnacle(-28.6 + j * 2.8, 14.6, RH + 0.65, 0.32, 0.9)
    pinnacle(-28.6 + j * 2.8, -16.6, RH + 0.65, 0.32, 0.9)

# the court's arcades and the doors
for j in range(11):                                       # the prayer hall's arcade, facing the court
    window(HX + 0.35, -13.5 + j * 2.7, 0.0, 1.5, 3.0, (-1, 0), 'pointed')
for j in range(12):
    x = -27.0 + j * 2.75
    window(x, 14.3, 0.0, 1.4, 2.7, (0, -1), 'pointed')
    window(x, -16.3, 0.0, 1.4, 2.7, (0, 1), 'pointed')
for j in range(10):
    window(-28.7, -13.0 + j * 2.9, 0.0, 1.4, 2.7, (1, 0), 'pointed')
for x in (-22.0, -6.0, 18.0):                              # doors in the south wall
    window(x, Y0 - 0.02, 0.0, 1.7, 3.2, (0, -1), 'pointed')
window(X0 - 0.02, 0.0, 0.0, 1.7, 3.2, (-1, 0), 'pointed')
# the main gate on the south wall: a raised block with its pinnacles
tbox(mud2, -9.0, Y0 - 1.4, -3.0, Y0 + 1.0, 0.0, 7.2, 0.35)
window(-6.0, Y0 - 1.42, 0.0, 2.2, 4.0, (0, -1), 'pointed')
for x in (-8.3, -6.0, -3.7):
    pinnacle(x, Y0 - 0.7, 7.1, 0.45, 1.6)
toron_row(-8.6, Y0 - 1.5, -3.4, Y0 - 1.5, 5.4, (0, -1), 1.3, 0.7)
# the roof's little vents over the prayer hall
for a in range(5):
    for b in range(4):
        x, y = 10.0 + a * 5.4, -18.0 + b * 12.0
        cylinder(f'vent{a}{b}', M['tbRoof'], 0.55 * S, 0.7 * S, P(x, y, HH), segs=12, r2=0.35 * S)
        cylinder(f'ventcap{a}{b}', M['tbMud2'], 0.45 * S, 0.2 * S, P(x, y, HH + 0.7), segs=12)

# ------------------------------------------------------------------ the main minaret
MX, MY = 5.0, 8.0
tbox(mud, MX - 4.2, MY - 4.2, MX + 4.2, MY + 4.2, 0.0, 16.0, 2.5)
tbox(mud2, MX - 2.0, MY - 2.0, MX + 2.0, MY + 2.0, 15.6, 17.4, 0.25)
lathe('minaretcap', M['tbMud'], [(1.9 * S, 0.0), (1.6 * S, 0.8 * S), (0.9 * S, 1.6 * S), (0.0, 2.0 * S)], P(MX, MY, 17.4), segs=24, smooth=True)
pinnacle(MX, MY, 19.2, 0.25, 1.0)
for kx in (-1, 1):                                          # the corner pinnacles on the minaret's top
    for ky in (-1, 1):
        pinnacle(MX + kx * 1.8, MY + ky * 1.8, 17.3, 0.3, 1.1)
for z in (2.6, 5.2, 7.8, 10.4, 13.0, 15.2):
    half = 4.2 - 2.5 * z / 16.0
    for n, (x0, y0, x1, y1) in (((0, -1), (MX - half + 0.6, MY - half, MX + half - 0.6, MY - half)),
                                ((-1, 0), (MX - half, MY - half + 0.6, MX - half, MY + half - 0.6)),
                                ((1, 0), (MX + half, MY - half + 0.6, MX + half, MY + half - 0.6)),
                                ((0, 1), (MX - half + 0.6, MY + half, MX + half - 0.6, MY + half))):
        toron_row(x0, y0, x1, y1, z, n, 1.25, 1.0)
for z, w, h in ((3.6, 0.9, 1.4), (9.0, 0.8, 1.2)):
    half = 4.2 - 2.5 * (z + h / 2) / 16.0
    window(MX, MY - half - 0.05, z, w, h, (0, -1), 'rect')
    window(MX - half - 0.05, MY, z, w, h, (-1, 0), 'rect')

# ------------------------------------------------------------------ the mihrab tower on the east wall
EX = X1 + 0.3
lathe('mihrab', M['tbMud'], [(3.2 * S, 0.0), (2.9 * S, 4.0 * S), (2.2 * S, 8.0 * S), (1.2 * S, 10.6 * S), (0.0, 11.6 * S)], P(EX, 0.0, 0.0), segs=28, sx=0.8)
pinnacle(EX, 0.0, 11.4, 0.22, 0.9)
for z in (2.5, 5.0, 7.5):
    r = 3.2 - 1.4 * z / 10.6
    for k in range(-3, 4):
        a = math.radians(k * 22.0)
        TORON.append((EX + 0.8 * r * math.cos(a), r * math.sin(a), z, (math.cos(a), math.sin(a)), 0.8))

for k, (x, y, z, n, L) in enumerate(TORON):
    q = P(x, y, z)
    d = Vector((n[0], n[1], 0.0))
    p0 = q - d * 0.3 * S
    p1 = q + d * L * S
    ax = d.cross(Vector((0, 0, 1))).normalized() * 0.11 * S
    up = Vector((0, 0, 0.11 * S))
    a0 = [wood.verts.new(p0 + ax * sx + up * sz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    a1 = [wood.verts.new(p1 + ax * sx + up * sz) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    add_prism(wood, a0, a1)

for k, (x, y, z, r, h) in enumerate(CONES):
    bmesh.ops.create_cone(mud2, cap_ends=True, cap_tris=False, segments=10, radius1=r * S, radius2=0.06 * S, depth=h * S,
                          matrix=Matrix.Translation(P(x, y, z) + Vector((0, 0, h * S / 2))))

finish('mud', mud, M['tbMud'], bevel=0.18 * S, segments=2, smooth_sides=False)
finish('mud2', mud2, M['tbMud2'], bevel=0.1 * S, segments=2, smooth_sides=False)
finish('roofs', roof, M['tbRoof'], smooth_sides=False)
finish('toron', wood, M['trunk'], smooth_sides=False)
windows('openings', M['tbDark'], WIN, depth=0.4 * S)
WIN = []

# the court's floor, a shade lighter than the town's sand
slab('court', M['tbCourt'], [P(-29.0, -16.0, 0).to_2d(), P(HX, -16.0, 0).to_2d(), P(HX, 14.0, 0).to_2d(), P(-29.0, 14.0, 0).to_2d()], Z0 - 0.0015, Z0 + 0.0008)

# ------------------------------------------------------------------ the town's houses round the square
HOUSES = [(-24.0, 33.5, 10.0, 8.0, 6.5, 0.0), (-11.0, 34.0, 10.0, 9.0, 6.0, 0.0), (3.0, 34.0, 11.0, 9.0, 7.2, 0.0),
          (18.0, 33.5, 10.0, 8.0, 6.2, 0.0), (43.0, 14.0, 8.0, 10.0, 6.6, 0.0), (44.0, -2.0, 9.0, 10.0, 7.0, 0.0),
          (43.0, -17.0, 8.0, 9.0, 6.0, 0.0), (28.0, -33.0, 10.0, 8.0, 6.4, 0.0)]
hm = [bmesh.new(), bmesh.new()]
for k, (x, y, w, d, h, _) in enumerate(HOUSES):
    corners = [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
    if max(rad(cx, cy) for cx, cy in corners) > RC - 1.5:
        continue
    b = hm[k % 2]
    tbox(b, x - w / 2, y - d / 2, x + w / 2, y + d / 2, 0.0, h, 0.15)
    tbox(b, x - w / 2 + 0.15, y - d / 2 + 0.15, x + w / 2 - 0.15, y - d / 2 + 0.7, h - 0.1, h + 0.8, 0.05)   # the parapets
    tbox(b, x - w / 2 + 0.15, y + d / 2 - 0.7, x + w / 2 - 0.15, y + d / 2 - 0.15, h - 0.1, h + 0.8, 0.05)
    tbox(b, x - w / 2 + 0.15, y - d / 2 + 0.7, x - w / 2 + 0.7, y + d / 2 - 0.7, h - 0.1, h + 0.8, 0.05)
    tbox(b, x + w / 2 - 0.7, y - d / 2 + 0.7, x + w / 2 - 0.15, y + d / 2 - 0.7, h - 0.1, h + 0.8, 0.05)
    # the face towards the mosque: a door and the carved wooden windows
    nx, ny = -x, -y
    if abs(nx) > abs(ny):
        n = (1 if nx > 0 else -1, 0)
        fx = x + n[0] * w / 2
        window(fx, y - 1.6, 0.0, 1.3, 2.4, n, 'rect')
        for u in (-1.0, 1.6):
            window(fx, y + u * 1.4 + 0.4, h - 2.6, 1.0, 1.3, n, 'rect')
    else:
        n = (0, 1 if ny > 0 else -1)
        fy = y + n[1] * d / 2
        window(x - 1.6, fy, 0.0, 1.3, 2.4, n, 'rect')
        for u in (-1.0, 1.6):
            window(x + u * 1.4 + 0.4, fy, h - 2.6, 1.0, 1.3, n, 'rect')
finish('houses', hm[0], M['tbHouse'], bevel=0.12 * S, segments=2, smooth_sides=False)
finish('houses2', hm[1], M['tbHouse2'], bevel=0.12 * S, segments=2, smooth_sides=False)
windows('houseopenings', M['door'], WIN, depth=0.3 * S)

# ------------------------------------------------------------------ a little market on the sand south of the mosque
M['tbMat'] = material('tbMat', '#d8b864', 0.9, vary='#c9a653', vary_scale=40, bump=0.3, bump_scale=500)
GOODS = ('red', 'yellow', 'blue', 'green', 'white', 'tbMud2')
mats_ = bmesh.new()
for k, (x, y, a) in enumerate(((-17.0, -34.0, 8.0), (-9.0, -36.0, -4.0), (-1.0, -34.5, 6.0), (7.0, -36.5, -6.0))):
    if rad(x, y) > RC - 5.0:
        continue
    rot = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(math.radians(a), 4, 'Z')
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(f'pole{k}{sx}{sy}', M['trunk'], 0.08 * S, 2.3 * S, (sx * 1.6 * S, sy * 1.2 * S, 0.0), segs=6, matrix=rot)
    bmesh.ops.create_cube(mats_, size=1.0, matrix=rot @ Matrix.Translation((0, 0, 2.35 * S)) @ Matrix.Rotation(math.radians(4), 4, 'X') @ Matrix.Diagonal((3.8 * S, 3.0 * S, 0.12 * S, 1)))
    for j in range(5):                                               # cloth, calabashes and baskets laid out
        gx, gy = rng.uniform(-1.3, 1.3), rng.uniform(-0.9, 0.9)
        m = M[rng.choice(GOODS)]
        if j % 2:
            cylinder(f'good{k}{j}', m, 0.35 * S, 0.35 * S, (gx * S, gy * S, 0.0), segs=12, r2=0.42 * S, matrix=rot)
        else:
            lathe(f'good{k}{j}', m, [(0.4 * S, 0.0), (0.42 * S, 0.12 * S), (0.3 * S, 0.3 * S), (0.0, 0.34 * S)], (gx * S, gy * S, 0.0), segs=14, matrix=rot, smooth=True)
finish('mats', mats_, M['tbMat'], smooth_sides=False)

# ------------------------------------------------------------------ acacias, people
LEAF = []
for k, (x, y) in enumerate(((-40.0, -26.0), (-42.0, 22.0), (38.0, -30.0), (32.0, 34.0), (-36.0, 36.0), (12.0, -38.0))):
    if rad(x, y) > RC - 6.0:
        continue
    cylinder(f'trunk{k}', M['trunk'], 0.35 * S, 3.6 * S, P(x, y, 0.0), segs=8, r2=0.22 * S)
    for j in range(5):
        q = P(x + rng.uniform(-2.8, 2.8), y + rng.uniform(-2.8, 2.8), 4.6 + rng.uniform(0.0, 0.8))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(2.0, 2.8) * S, 0.45))
blob_cloud('acacias', M['tbAcacia'], LEAF, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
for k in range(24):
    while True:
        x, y = rng.uniform(-44.0, 44.0), rng.uniform(-44.0, 30.0)
        inside = X0 - 2.0 < x < X1 + 4.0 and Y0 - 2.5 < y < Y1 + 1.0
        in_court = -28.0 < x < 4.0 and -15.0 < y < 13.0 and not (MX - 5 < x < MX + 5 and MY - 5 < y < MY + 5)
        if (in_court or not inside) and rad(x, y) < RC - 4.0:
            break
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('white', 'blue', 'white', 'yellow', 'denim', 'green')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(40.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('timbuktu')
