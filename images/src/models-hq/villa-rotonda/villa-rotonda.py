# Palladio's Villa La Rotonda outside Vicenza in the high-quality look (hq.py), laid out in metres: the
# square house of pale stucco on its low basement, the same on all four sides: a portico of six white
# Ionic columns under its pediment, arches through its side walls, the broad stair between pedestals
# down to the lawn; the piano nobile's windows with their pediments, the little attic windows under the
# cornice, the low tiled roof rising to the drum and the shallow stepped dome with its lantern; round
# it the hilltop lawn, gravel walks from each stair, old trees at the corners, and visitors.
# Run: blender -b --factory-startup -P villa-rotonda.py -- villa-rotonda-1024.png 1024 villa-rotonda.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1567)
S = 0.05                # metres to the tile's units
RC = 1.48 / S

M['vrStucco'] = cavity(material('vrStucco', '#f1ebdc', 0.8, vary='#e6dfcd', vary_scale=20, bump=0.12, bump_scale=300), 0.02, 0.48)
M['vrStone'] = cavity(material('vrStone', '#f4f0e6', 0.6, vary='#e9e3d6', vary_scale=16, bump=0.1, bump_scale=200), 0.015, 0.42)
M['vrBase'] = cavity(ashlar('vrBase', '#e8e1d0', '#d9d0bd', '#dfd7c4', 1.6, 0.55, S), 0.02, 0.5)
M['vrRoof'] = material('vrRoof', '#b8664b', 0.7, vary='#a45541', vary_scale=10, bump=0.1, bump_scale=200)
M['vrLawn'] = material('vrLawn', '#5fa83c', 0.85, vary='#55993a', vary_scale=8, bump=0.15, bump_scale=400)
M['vrGravel'] = material('vrGravel', '#d8cdb6', 0.92, vary='#c9bca2', vary_scale=60, bump=0.3, bump_scale=600)
M['vrShutter'] = material('vrShutter', '#5d6d55', 0.6, vary='#52614b', vary_scale=40)
bpy.data.objects['turf'].data.materials[0] = M['vrLawn']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
STUCCO, STONE, BASE, ROOF, COLS = (bmesh.new() for _ in range(5))
GLASS, DARK, DOORS = [], [], []


def L(k, u, v):
    """Side k's own frame (k = 0 the front, facing -y): u along the face, v out from the middle."""
    a = -math.pi / 2 + math.pi / 2 * k
    return (u * -math.sin(a) + v * math.cos(a), u * math.cos(a) + v * math.sin(a))


def NRM(k):
    a = -math.pi / 2 + math.pi / 2 * k
    return (round(math.cos(a), 6), round(math.sin(a), 6))


def lbox(bm, k, u0, u1, v0, v1, z0, z1):
    pts = [L(k, u0, v0), L(k, u1, v0), L(k, u1, v1), L(k, u0, v1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def lprism_v(bm, k, v0, v1, prof):
    """An outline in (u, z) pushed out from v0 to v1 (pediments, roof ends)."""
    add_prism(bm, [bm.verts.new(P(*L(k, u, v0), z)) for u, z in prof], [bm.verts.new(P(*L(k, u, v1), z)) for u, z in prof])


def lspec(lst, k, u, v, z, w, h, shape='rect'):
    x, y = L(k, u, v)
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, NRM(k), shape))


def lm(prof):
    return [(r * S, z * S) for r, z in prof]


def lathe_into(bm, x, y, z0, prof, segs=24):
    rings = [[bm.verts.new(P(x + r * math.cos(2 * math.pi * j / segs), y + r * math.sin(2 * math.pi * j / segs), z0 + z)) for j in range(segs)] for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for j in range(segs):
            i = (j + 1) % segs
            bm.faces.new((a[j], a[i], b[i], b[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def ionic(k, u, v, z0, h, r):
    """An Ionic column: square plinth, the Attic base, a smooth swelling shaft, the echinus, the two
    volutes either side, the thin abacus."""
    x, y = L(k, u, v)
    lbox(STONE, k, u - 1.3 * r, u + 1.3 * r, v - 1.3 * r, v + 1.3 * r, z0, z0 + 0.2)
    lathe_into(STONE, x, y, z0 + 0.2, [(1.25 * r, 0.0), (1.27 * r, 0.12), (1.12 * r, 0.22), (1.06 * r, 0.3), (1.0 * r, 0.42)])
    lathe_into(COLS, x, y, z0 + 0.42, [(r * (1.0 - 0.12 * t + 0.03 * math.sin(math.pi * t)), (h - 1.1) * t) for t in (0.0, 0.2, 0.45, 0.7, 0.9, 1.0)])
    zc = z0 + h - 0.68
    lathe_into(STONE, x, y, zc, [(0.9 * r, 0.0), (0.95 * r, 0.06), (1.12 * r, 0.28), (1.16 * r, 0.34)])
    lbox(STONE, k, u - 1.45 * r, u + 1.45 * r, v - 0.78 * r, v + 0.78 * r, zc + 0.28, zc + 0.5)
    for s in (-1, 1):
        cx, cy = L(k, u + s * 1.32 * r, v)
        n = NRM(k)
        m = Matrix.Translation(P(cx, cy, zc + 0.22)) @ Matrix.Rotation(math.atan2(n[1], n[0]), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        bmesh.ops.create_cone(STONE, cap_ends=True, segments=14, radius1=0.3 * r * S * 1.0, radius2=0.3 * r * S, depth=1.6 * r * S, matrix=m)
    lbox(STONE, k, u - 1.5 * r, u + 1.5 * r, v - 1.0 * r, v + 1.0 * r, zc + 0.5, zc + 0.68)


# ------------------------------------------------------------------ the block
B = 11.2                 # the house's half width
ZB, ZN, ZE = 3.8, 13.6, 14.4      # the basement's top, the entablature's foot, the cornice's top
box3pts = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
add_prism(BASE, [BASE.verts.new(P(x, y, -0.2)) for x, y in box3pts(-B, -B, B, B)], [BASE.verts.new(P(x, y, ZB - 0.3)) for x, y in box3pts(-B, -B, B, B)])
add_prism(STONE, [STONE.verts.new(P(x, y, ZB - 0.3)) for x, y in box3pts(-B - 0.15, -B - 0.15, B + 0.15, B + 0.15)], [STONE.verts.new(P(x, y, ZB)) for x, y in box3pts(-B - 0.15, -B - 0.15, B + 0.15, B + 0.15)])
add_prism(STUCCO, [STUCCO.verts.new(P(x, y, ZB)) for x, y in box3pts(-B, -B, B, B)], [STUCCO.verts.new(P(x, y, ZN)) for x, y in box3pts(-B, -B, B, B)])
for (e, z0, z1) in ((0.08, ZN, ZN + 0.45), (0.0, ZN + 0.45, ZN + 0.5), (0.7, ZN + 0.5, ZE)):
    add_prism(STONE, [STONE.verts.new(P(x, y, z0)) for x, y in box3pts(-B - e, -B - e, B + e, B + e)], [STONE.verts.new(P(x, y, z1)) for x, y in box3pts(-B - e, -B - e, B + e, B + e)])

# the low roof rising to the drum, the drum, the stepped dome and its lantern
RD = 7.4
ZD = 18.4
roof = bmesh.new()
segs = 64
lo, hi = [], []
for j in range(segs):
    t = 2 * math.pi * j / segs
    e = (B + 0.6) / max(abs(math.cos(t)), abs(math.sin(t)))
    lo.append(roof.verts.new(P(e * math.cos(t), e * math.sin(t), ZE)))
    hi.append(roof.verts.new(P((RD - 0.1) * math.cos(t), (RD - 0.1) * math.sin(t), ZD - 1.1)))
for j in range(segs):
    i = (j + 1) % segs
    roof.faces.new((lo[j], lo[i], hi[i], hi[j]))
finish('roof', roof, M['vrRoof'], smooth_sides=False)
lathe('drum', M['vrStucco'], lm([(RD, 0.0), (RD, 2.0), (RD + 0.25, 2.1), (RD + 0.25, 2.5), (0.0, 2.5)]), P(0, 0, ZD - 1.6), segs=64)
lathe('domeSteps', M['vrRoof'], lm([(RD - 0.3, -0.3), (RD - 0.3, 0.45), (RD - 0.9, 0.45), (RD - 0.9, 0.9), (RD - 1.5, 0.9), (RD - 1.5, 1.3), (0.0, 1.3)]), P(0, 0, ZD + 0.9), segs=64)
lathe('dome', M['vrRoof'], lm([(0.0, 0.0)] + [((RD - 1.5) * math.cos(t), 2.5 * math.sin(t)) for t in [math.pi / 2 * j / 14 for j in range(15)]]), P(0, 0, ZD + 2.2), segs=64, smooth=True)
lathe('lantern', M['vrStucco'], lm([(1.3, 0.0), (1.3, 1.4), (1.55, 1.5), (1.55, 1.7), (0.0, 1.7)]), P(0, 0, ZD + 4.6), segs=24)
lathe('lanternCap', M['vrRoof'], lm([(1.5, 0.0), (0.8, 0.6), (0.0, 0.9)]), P(0, 0, ZD + 6.3), segs=24, smooth=True)
lathe('finial', M['vrStone'], lm([(0.25, 0.0), (0.3, 0.3), (0.0, 0.6)]), P(0, 0, ZD + 7.2), segs=12, smooth=True)
for j in range(8):
    a = 2 * math.pi * (j + 0.5) / 8
    DARK.append((*P(1.31 * math.cos(a), 1.31 * math.sin(a), ZD + 4.85)[:3], 0.45 * S, 0.8 * S, (math.cos(a), math.sin(a)), 'round'))

# ------------------------------------------------------------------ the four sides: porticoes, stairs, windows
PW, PD = 7.6, 4.8        # the portico's half width and depth
CR = 0.48
for k in range(4):
    v0, v1 = B, B + PD
    lbox(BASE, k, -PW, PW, v0, v1, -0.2, ZB - 0.3)
    lbox(STONE, k, -PW - 0.15, PW + 0.15, v0, v1 + 0.15, ZB - 0.3, ZB)
    for u in (-6.3, -3.78, -1.26, 1.26, 3.78, 6.3):
        ionic(k, u, v1 - 0.7, ZB, ZN - ZB, CR)
    for s in (-1, 1):                                                       # the side walls, an arch through each
        u0, u1 = sorted((s * (PW - 0.7), s * PW))
        lbox(STUCCO, k, u0, u1, v0, v1 - 1.45, ZB, ZN)
        for uu in (u0 - 0.004, u1 + 0.004):
            x, y = L(k, uu, (v0 + v1 - 1.45) / 2)
            q = P(x, y, ZB + 1.0)
            n0 = NRM(k)
            tn = (-n0[1], n0[0]) if (uu > 0) == True else (n0[1], -n0[0])
            DARK.append((q.x, q.y, q.z, 2.2 * S, 5.6 * S, tn, 'round'))
    lbox(STONE, k, -PW - 0.05, PW + 0.05, v0, v1 + 0.05, ZN, ZN + 0.45)
    lbox(STONE, k, -PW, PW, v0, v1, ZN + 0.45, ZN + 0.5)
    lbox(STONE, k, -PW - 0.7, PW + 0.7, v0 + 0.7, v1 + 0.7, ZN + 0.5, ZE)
    RISE = 3.6
    lprism_v(STUCCO, k, v1 - 0.4, v1 + 0.2, [(-PW + 0.3, ZE), (PW - 0.3, ZE), (0.0, ZE + RISE - 0.35)])
    lprism_v(STONE, k, v1 - 0.4, v1 + 0.7, [(-PW - 0.7, ZE - 0.02), (0.0, ZE + RISE + 0.05), (PW + 0.7, ZE - 0.02), (PW + 0.7, ZE + 0.5), (0.0, ZE + RISE + 0.6), (-PW - 0.7, ZE + 0.5)])
    lprism_v(ROOF, k, v0 - 1.0, v1 - 0.4, [(-PW - 0.6, ZE + 0.48), (PW + 0.6, ZE + 0.48), (0.0, ZE + RISE + 0.55)])
    lspec(GLASS, k, 0.0, v1 + 0.16, ZE + RISE * 0.32, 1.6, 1.0, 'round')
    for u, z in ((0.0, ZE + RISE + 0.6), (-PW - 0.4, ZE + 0.5), (PW + 0.4, ZE + 0.5)):     # pedestals at the pediment's corners
        lbox(STONE, k, u - 0.35, u + 0.35, v1 + 0.0, v1 + 0.6, z, z + 0.9)
    # the door and windows behind the columns, the windows beside the portico, the attic's and the basement's
    lspec(DOORS, k, 0.0, B, ZB, 2.2, 4.6, 'round')
    lbox(STONE, k, -1.7, 1.7, B, B + 0.12, ZB + 4.6, ZB + 5.2)
    for u in (-4.0, 4.0):
        lspec(GLASS, k, u, B, ZB + 1.1, 1.5, 3.2)
        lbox(STONE, k, u - 1.05, u + 1.05, B, B + 0.14, ZB + 4.3, ZB + 4.65)
    for u in (-9.4, 9.4):
        lspec(GLASS, k, u, B, ZB + 1.1, 1.5, 3.2)
        lbox(STONE, k, u - 1.05, u + 1.05, B, B + 0.12, ZB + 0.95, ZB + 1.1)
        lbox(STONE, k, u - 1.0, u - 0.8, B, B + 0.1, ZB + 1.1, ZB + 4.3)
        lbox(STONE, k, u + 0.8, u + 1.0, B, B + 0.1, ZB + 1.1, ZB + 4.3)
        lprism_v(STONE, k, B, B + 0.3, [(u - 1.2, ZB + 4.3), (u + 1.2, ZB + 4.3), (u, ZB + 5.0)])
        lspec(GLASS, k, u, B, ZB + 6.9, 1.2, 1.0)
        lspec(DARK, k, u, B, 0.9, 1.0, 1.0)
    # the stair between its cheeks, a pedestal at each end
    VS = v1 + 7.6
    n = 20
    pts = [(v1, 0.0), (VS, 0.0)]
    for i in range(n):
        vv = VS - (VS - v1) * i / n
        pts += [(vv, ZB * (i + 1) / n), (vv - (VS - v1) / n, ZB * (i + 1) / n)]
    add_prism(STONE, [STONE.verts.new(P(*L(k, -5.6, vv), z)) for vv, z in pts], [STONE.verts.new(P(*L(k, 5.6, vv), z)) for vv, z in pts])
    for s in (-1, 1):
        u0, u1 = sorted((s * 5.6, s * 7.0))
        cheek = [(v1, -0.2), (VS, -0.2), (VS, 1.1), (v1 + 0.6, ZB + 0.9), (v1, ZB + 0.9)]
        add_prism(BASE, [BASE.verts.new(P(*L(k, u0, vv), z)) for vv, z in cheek], [BASE.verts.new(P(*L(k, u1, vv), z)) for vv, z in cheek])
        lbox(STONE, k, u0 - 0.1, u1 + 0.1, VS - 1.4, VS + 0.1, -0.2, 1.9)
        lbox(STONE, k, u0 - 0.15, u1 + 0.15, VS - 1.45, VS + 0.15, 1.9, 2.15)
        lbox(STONE, k, u0 - 0.1, u1 + 0.1, v1 - 0.1, v1 + 1.3, ZB + 0.9, ZB + 2.2)

# ------------------------------------------------------------------ the lawn: gravel walks, old trees, visitors
apron = [(x * S, y * S) for x, y in ((-B - 2.0, -B - 2.0), (B + 2.0, -B - 2.0), (B + 2.0, B + 2.0), (-B - 2.0, B + 2.0))]
slab('apron', M['vrGravel'], apron, G - 0.003, G + 0.002)
for k in range(4):
    pts = [L(k, -6.2, B + 4.0), L(k, 6.2, B + 4.0), L(k, 6.2, RC + 5.0), L(k, -6.2, RC + 5.0)]
    slab(f'walk{k}', M['vrGravel'], [(x * S, y * S) for x, y in pts], G - 0.003, G + 0.0021)
CROWNS = []
for k, (x, y) in enumerate(((18.0, 18.5), (-18.5, 17.0), (17.5, -18.5), (-12.0, 23.0), (23.0, -11.5), (23.5, 9.5), (9.0, 23.5))):
    if math.hypot(x, y) > RC - 2.5:
        continue
    h = rng.uniform(7.0, 8.5)
    cylinder(f'trunk{k}', M['trunk'], 0.35 * S, h * 0.7 * S, P(x, y, 0.0), segs=10, r2=0.24 * S)
    for j in range(12):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 2.5)
        CROWNS.append((P(x + d * math.cos(a), y + d * math.sin(a), h * 0.7 + rng.uniform(0.4, 3.0)).to_tuple(), rng.uniform(1.5, 2.2) * S, 0.8))
blob_cloud('trees', M['leaf'], CROWNS)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(120):
    kk = rng.randrange(4)
    if rng.random() < 0.25:
        u, v, z = rng.uniform(-5.0, 5.0), rng.uniform(B + 0.8, B + PD - 1.4), ZB
    else:
        u, v, z = rng.uniform(-5.5, 5.5), rng.uniform(B + PD + 8.4, RC), 0.0
    x, y = L(kk, u, v)
    if math.hypot(x, y) > RC - 2.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)
    k += 1
    if k >= 18:
        break

finish('stucco', STUCCO, M['vrStucco'], smooth_sides=False)
finish('stone', STONE, M['vrStone'], smooth_sides=False)
finish('base', BASE, M['vrBase'], smooth_sides=False)
finish('porticoRoofs', ROOF, M['vrRoof'], smooth_sides=False)
finish('columns', COLS, M['vrStone'], smooth_all=True)
glazed('windows', GLASS, M['vrStone'], depth=0.3 * S)
glazed('doors', DOORS, M['vrStone'], glass=M['door'], depth=0.3 * S)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(13.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('villa-rotonda')
