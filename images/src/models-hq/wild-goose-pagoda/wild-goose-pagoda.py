# Xi'an's Giant Wild Goose Pagoda in the high-quality look (hq.py), laid out in metres: the great square
# brick platform with its stair; the pagoda's seven storeys, each set in from the one below, their
# faces divided into bays by shallow brick pilasters (nine bays on the lowest two, seven, then five),
# an arched doorway in the middle of every side, and over each storey the corbelled brick cornice
# stepping out under the eave and back in to the next; the stepped cap and the pearl finial on top; in
# front the Da Ci'en Temple's main hall on its terrace, red columns under a grey tiled roof with turned-up
# corners, the bell and drum towers either side; paved courts, trees and visitors.
# Run: blender -b --factory-startup -P wild-goose-pagoda.py -- wild-goose-pagoda-1024.png 1024 wild-goose-pagoda.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2314)
M['wgBrick'] = material('gooseBrick', '#c4a983', 0.85, vary='#b39871', vary_scale=40, bump=0.35, bump_scale=300)
M['wgBase'] = material('gooseBase', '#a8916f', 0.88, vary='#9a8363', vary_scale=30, bump=0.35, bump_scale=260)
M['wgDark'] = material('gooseDark', '#2f2620', 0.9)
M['wgStone'] = material('gooseStone', '#b9b3a6', 0.85, vary='#aca598', vary_scale=24, bump=0.25, bump_scale=200)
M['wgRed'] = material('gooseRed', '#9b2d22', 0.6, vary='#8a271d', vary_scale=40)
M['wgWall'] = material('gooseWall', '#8e3b2c', 0.8)
M['wgRoof'] = banded(material('gooseRoof', '#585c60', 0.7, vary='#4e5256', vary_scale=40), 'Z', 40.0, 0.6)
M['wgPaving'] = material('goosePaving', '#c7c0b2', 0.88, vary='#bbb4a5', vary_scale=24, bump=0.2, bump_scale=160)
M['wgLawn'] = material('gooseLawn', '#6aa843', 0.85, vary='#79b650', vary_scale=12)
bpy.data.objects['turf'].data.materials[0] = M['wgPaving']

S = 0.023               # metres to the tile's units
XO, YO = 0.0, -2.0
Z0 = G + 0.004
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def sq(bm, cx, cy, a, z0, z1):
    mbox(bm, cx - a, cx + a, cy - a, cy + a, z0, z1)


bk, bs, st, dk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
DOORS = []
BEFORE = set(bpy.data.objects)
FACES = ((0, -1), (1, 0), (0, 1), (-1, 0))

# ------------------------------------------------------------------ the platform and its stair
PC = (0.0, 10.0)
PA, PZ = 24.0, 4.2
sq(bs, PC[0], PC[1], PA, -0.2, PZ - 0.3)
sq(st, PC[0], PC[1], PA + 0.15, PZ - 0.35, PZ)
for i in range(12):                                                   # each tread its own block
    v0 = PC[1] - PA - 6.6 + 0.55 * i
    mbox(st, -5.0, 5.0, v0, v0 + 0.55 if i < 11 else PC[1] - PA + 0.4, -0.1, PZ * (i + 1) / 12.5)
for s in (-1, 1):
    add_prism(st, [st.verts.new(P(s * 5.0, v, z)) for v, z in ((PC[1] - PA - 6.9, -0.1), (PC[1] - PA + 0.1, -0.1), (PC[1] - PA + 0.1, PZ + 0.5), (PC[1] - PA - 0.6, PZ + 0.5), (PC[1] - PA - 6.9, 0.6))],
              [st.verts.new(P(s * 5.7, v, z)) for v, z in ((PC[1] - PA - 6.9, -0.1), (PC[1] - PA + 0.1, -0.1), (PC[1] - PA + 0.1, PZ + 0.5), (PC[1] - PA - 0.6, PZ + 0.5), (PC[1] - PA - 6.9, 0.6))])

# ------------------------------------------------------------------ the pagoda: seven storeys, each with pilasters, doorways and its corbelled cornice
STOREYS = [(12.5, 10.0, 9), (11.3, 8.0, 9), (10.2, 7.4, 7), (9.2, 6.9, 7), (8.2, 6.4, 5), (7.2, 6.0, 5), (6.2, 5.6, 5)]
cx, cy = PC
z = PZ
sq(st, cx, cy, 13.6, PZ - 0.1, PZ + 1.0)                              # the pagoda's own base
z = PZ + 1.0
for k, (a, H, nb) in enumerate(STOREYS):
    wall = H - 1.88
    sq(bk, cx, cy, a, z - 0.05, z + wall)
    for nx, ny in FACES:                                              # the pilasters
        for i in range(nb + 1):
            s = -a + 2 * a * i / nb
            s = max(-a + 0.28, min(a - 0.28, s))
            px, py = cx + nx * a - ny * s, cy + ny * a + nx * s
            hw = 0.28
            x0, x1 = sorted((px - abs(ny) * hw - nx * 0.05, px + abs(ny) * hw + nx * 0.18))
            y0, y1 = sorted((py - abs(nx) * hw - ny * 0.05, py + abs(nx) * hw + ny * 0.18))
            mbox(bk, x0, x1, y0, y1, z, z + wall - 0.55)
        q = P(cx + nx * a, cy + ny * a, z + (0.4 if k else 0.0))
        dw = 2.6 if k == 0 else 1.8 * (1 - 0.05 * k)
        dh = 5.2 if k == 0 else min(3.4, wall * 0.62)
        DOORS.append((q.x, q.y, q.z, dw * S, dh * S, (nx, ny), 'arch'))
    sq(bk, cx, cy, a + 0.12, z + wall - 0.6, z + wall)                # the architrave band
    zt = z + wall
    for j in range(4):                                                # corbelled out under the eave
        sq(bk, cx, cy, a + 0.12 + 0.22 * (j + 1), zt + 0.22 * j - 0.02, zt + 0.22 * (j + 1))
    nxt = STOREYS[k + 1][0] if k + 1 < len(STOREYS) else 2.2
    top = a + 0.12 + 0.88
    for j in range(5):                                                # and stepped back in to the next storey
        sq(bk, cx, cy, top - (top - nxt) * (j + 1) / 5.5, zt + 0.88 + 0.2 * j - 0.02, zt + 0.88 + 0.2 * (j + 1))
    z = zt + 1.88
for j in range(6):                                                    # the cap
    sq(bk, cx, cy, 2.2 - 0.25 * j, z + 0.3 * j - 0.02, z + 0.3 * (j + 1))
z += 1.8
lathe('finial', M['wgBrick'], [(r * S, q * S) for r, q in ((1.3, 0.0), (1.7, 0.45), (1.1, 0.95), (1.35, 1.6), (1.35, 2.2), (0.85, 2.85), (0.5, 3.5), (0.62, 3.9),
                                                            (0.3, 4.5), (0.4, 4.8), (0.12, 5.4), (0.0, 6.0))], P(cx, cy, z), segs=32, smooth=True)

finish('pagoda', bk, M['wgBrick'], smooth_sides=False)
finish('platform', bs, M['wgBase'], smooth_sides=False)
windows('doorways', M['wgDark'], DOORS, depth=0.5 * S)

# ------------------------------------------------------------------ the Da Ci'en Temple's halls in front
rf, red, wl = bmesh.new(), bmesh.new(), bmesh.new()


def roof(cx, cy, hx, hy, ze, rise1, rise2, up=0.7):
    """A hip-and-gable roof with turned-up corners: the eave ring (its corners raised), the hips up to the
    gable's foot, the gable up to the ridge; the ridge beam on top."""
    def ring(ax, ay, z, lift):
        pts = []
        for sx, sy, ex, ey in ((-1, -1, 1, 0), (1, -1, 0, 1), (1, 1, -1, 0), (-1, 1, 0, -1)):
            for f in (0.0, 0.2, 0.5, 0.8):
                x = sx * ax + ex * 2 * ax * f
                y = sy * ay + ey * 2 * ay * f
                cz = lift * (abs(0.5 - f) * 2) ** 2.5
                pts.append((x, y, z + cz))
        return pts
    rings = [ring(hx + 1.8, hy + 1.8, ze - 0.35, up), ring(hx + 1.8, hy + 1.8, ze, up), ring(hx * 0.72, hy * 0.42, ze + rise1, 0.0), ring(hx * 0.72, 0.15, ze + rise1 + rise2, 0.0)]
    vs = [[rf.verts.new(P(cx + x, cy + y, zz)) for x, y, zz in r] for r in rings]
    n = len(vs[0])
    for a_, b_ in zip(vs, vs[1:]):
        for k in range(n):
            rf.faces.new((a_[k], a_[(k + 1) % n], b_[(k + 1) % n], b_[k]))
    rf.faces.new(list(reversed(vs[0])))
    rf.faces.new(vs[-1])
    mbox(rf, cx - hx * 0.72 - 0.3, cx + hx * 0.72 + 0.3, cy - 0.35, cy + 0.35, ze + rise1 + rise2 - 0.2, ze + rise1 + rise2 + 0.55)
    for s in (-1, 1):
        mbox(rf, cx + s * (hx * 0.72 + 0.3) - 0.35, cx + s * (hx * 0.72 + 0.3) + 0.35, cy - 0.4, cy + 0.4, ze + rise1 + rise2 - 0.2, ze + rise1 + rise2 + 1.1)


def hall(cx, cy, hx, hy, colh, rise1, rise2, terrace=1.2, storeys=1):
    """A hall on its stone terrace: red columns round its walls, the tiled roof over them."""
    mbox(st, cx - hx - 2.6, cx + hx + 2.6, cy - hy - 2.6, cy + hy + 2.6, -0.2, terrace)
    for i in range(5):
        mbox(st, cx - 3.0, cx + 3.0, cy - hy - 2.6 - 0.5 * (i + 1), cy - hy - 2.6 - 0.5 * i + (0.05 if i == 0 else 0.0), -0.2, terrace * (4 - i) / 5 + 0.02)
    z = terrace
    for k in range(storeys):
        h = colh if k == 0 else colh * 0.7
        mbox(wl, cx - hx + 1.0, cx + hx - 1.0, cy - hy + 1.0, cy + hy - 1.0, z - 0.05, z + h)
        n_x, n_y = max(2, round(2 * hx / 3.2)), max(2, round(2 * hy / 3.2))
        for i in range(n_x + 1):
            for sy in (-1, 1):
                x = cx - hx + 2 * hx * i / n_x
                bmesh.ops.create_cone(red, cap_ends=True, cap_tris=False, segments=12, radius1=0.3 * S, radius2=0.3 * S, depth=h * S, matrix=Matrix.Translation(P(x, cy + sy * hy, z + h / 2)))
        for j in range(1, n_y):
            for sx in (-1, 1):
                y = cy - hy + 2 * hy * j / n_y
                bmesh.ops.create_cone(red, cap_ends=True, cap_tris=False, segments=12, radius1=0.3 * S, radius2=0.3 * S, depth=h * S, matrix=Matrix.Translation(P(cx + sx * hx, y, z + h / 2)))
        mbox(red, cx - hx - 0.35, cx + hx + 0.35, cy - hy - 0.35, cy + hy + 0.35, z + h - 0.7, z + h)
        if k < storeys - 1:
            roof_z = z + h + 0.1
            add_prism(rf, [rf.verts.new(P(cx + sx * (hx + 1.6), cy + sy * (hy + 1.6), roof_z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                      [rf.verts.new(P(cx + sx * (hx * 0.85 - 0.6), cy + sy * (hy * 0.85 - 0.6), roof_z + 1.3)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            z = roof_z + 1.0
            hx, hy = hx * 0.85, hy * 0.85
        else:
            roof(cx, cy, hx, hy, z + h + 0.1, rise1, rise2)


hall(0.0, -31.0, 13.0, 7.0, 6.0, 3.0, 2.6)                           # the main hall
for s in (-1, 1):                                                     # the bell and drum towers
    hall(s * 24.0, -44.0, 4.2, 4.2, 4.2, 2.0, 1.6, terrace=3.0, storeys=2)
finish('roofs', rf, M['wgRoof'], smooth_sides=False)
finish('columns', red, M['wgRed'], smooth_sides=False)
finish('hallWalls', wl, M['wgWall'], smooth_sides=False)
finish('stonework', st, M['wgStone'], smooth_sides=False)

# ------------------------------------------------------------------ lawns, trees, visitors
for i, (x0, x1, y0, y1) in enumerate(((-34.0, -12.0, -40.0, -20.0), (12.0, 34.0, -40.0, -20.0), (-50.0, -30.0, -8.0, 30.0), (30.0, 50.0, -8.0, 30.0))):
    slab(f'lawn{i}', M['wgLawn'], [Q(x0, y0), Q(x1, y0), Q(x1, y1), Q(x0, y1)], Z0, Z0 + 0.15 * S, margin=0.03)
crowns, dark, trunks = [], [], bmesh.new()
placed = tries = 0
cam = math.radians(-122.0)
while placed < 40 and tries < 5000:
    tries += 1
    a = rng.uniform(0.0, 2 * math.pi)
    rad = rng.uniform(3.0, 4.2)
    r = rng.uniform(34.0, RC - rad - 0.5)
    u, v = r * math.cos(a) - XO, r * math.sin(a) - YO
    if math.cos(a - cam) > 0.6:
        continue
    if abs(u - PC[0]) < PA + 2 + rad and abs(v - PC[1]) < PA + 2 + rad:
        continue
    if abs(u) < 18 + rad and -46 < v < -18 or abs(abs(u) - 24) < 9 + rad and -52 < v < -36 or abs(u) < 6 + rad and v < -20:
        continue
    if any(math.hypot(u - c[3], v - c[4]) < rad + c[5] - 1.0 for c in crowns + dark):
        continue
    h = rng.uniform(7.0, 10.0)
    q = P(u, v, h)
    (crowns if rng.random() < 0.5 else dark).append(((q.x, q.y, q.z), rad * S, rng.uniform(0.85, 1.0), u, v, rad))
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.4 * S, radius2=0.28 * S, depth=(h + 0.2) * S,
                          matrix=Matrix.Translation(P(u, v, h / 2 - 0.1)))
    placed += 1
finish('trunks', trunks, M['trunk'])
blob_cloud('trees', M['leaf'], [c[:3] for c in crowns], subdivisions=2)
blob_cloud('treesDark', M['leafDark'], [c[:3] for c in dark], subdivisions=2)
for i, (u, v, z, rot, shirt) in enumerate(((-2.0, -48.0, 0.0, 1.4, 'red'), (3.0, -50.0, 0.0, 4.6, 'yellow'), (-8.0, -17.0, 0.0, 0.8, 'white'),
                                           (9.0, -16.0, 0.0, 2.0, 'blue'), (-14.0, -8.0, PZ, 1.2, 'green'), (15.0, -9.0, PZ, 3.4, 'denim'),
                                           (0.0, -15.0, PZ, 1.6, 'red'), (-8.0, -39.6, 1.2, 4.8, 'yellow'))):
    q = P(u, v, z)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('wild-goose-pagoda')
