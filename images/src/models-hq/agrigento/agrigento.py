# The Temple of Concordia in the Valley of the Temples at Agrigento in the high-quality look (hq.py),
# laid out in metres: the Doric temple of golden limestone on its four steps, six columns by thirteen,
# every one fluted and swelling, their capitals and square abaci; the architrave, the frieze of triglyphs
# and the cornice all round; both pediments whole; roofless inside, the cella's walls with the round
# arches cut when it became a church, the two columns of each porch between their antae; round about the
# dry grass of the ridge, the path of the Via Sacra, fallen column drums, old olive trees, and visitors.
# Run: blender -b --factory-startup -P agrigento.py -- agrigento-1024.png 1024 agrigento.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(430)
M['agGrass'] = material('agGrass', '#b8b46a', 0.9, vary='#a3a85a', vary_scale=6, bump=0.25, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['agGrass']
M['agStone'] = material('agStone', '#dcae6c', 0.82, vary='#c59354', vary_scale=9, bump=0.35, bump_scale=140)
M['agStoneDark'] = material('agStoneDark', '#c79a5c', 0.85, vary='#b68749', vary_scale=9, bump=0.35, bump_scale=140)
M['agPath'] = material('agPath', '#e3d4b2', 0.9, vary='#d6c49c', vary_scale=30, bump=0.25, bump_scale=400)
M['agOlive'] = material('agOlive', '#7f9361', 0.85, vary='#94a473', vary_scale=14, bump=0.4, bump_scale=90)
M['agBlossom'] = material('agBlossom', '#eab9c8', 0.8, vary='#f4d6df', vary_scale=14, bump=0.4, bump_scale=90)
M['agBark'] = material('agBark', '#6b604f', 0.85, vary='#5a503f', vary_scale=30, bump=0.3, bump_scale=120)

S = 0.05                # metres to the tile's units
CX0, CY0 = 0.0, -1.0
RC = (PLINTH_R - 0.006) / S
HX, HY = 19.7, 8.45     # the stylobate's half length and width
ZS = 2.0                # its top


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
STONE, DARKST, COLS = bmesh.new(), bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism_x(bm, x0, x1, prof):
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in prof], [bm.verts.new(P(x1, y, z)) for y, z in prof])


def doric(x, y, z0, h, r0):
    """A fluted Doric column with its swelling shaft, the echinus and the square abacus."""
    rings = []
    for t in (0.0, 0.12, 0.3, 0.5, 0.7, 0.88, 1.0):
        r = r0 * (1.0 - 0.2 * t + 0.035 * math.sin(math.pi * t))
        ring = []
        for k in range(40):
            a = 2 * math.pi * k / 40
            rr = r * (1.0 if k % 2 == 0 else 0.93)
            ring.append(COLS.verts.new(P(x + rr * math.cos(a), y + rr * math.sin(a), z0 + h * t)))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(40):
            j = (k + 1) % 40
            COLS.faces.new((a_[k], a_[j], b_[j], b_[k]))
    COLS.faces.new(list(reversed(rings[0])))
    COLS.faces.new(rings[-1])
    top = z0 + h
    q = P(x, y, top)
    bmesh.ops.create_cone(STONE, cap_ends=True, cap_tris=False, segments=24, radius1=r0 * 0.82 * S, radius2=r0 * 1.32 * S, depth=0.5 * S,
                          matrix=Matrix.Translation((q.x, q.y, q.z + 0.25 * S)))
    box3(STONE, x - r0 * 1.36, y - r0 * 1.36, x + r0 * 1.36, y + r0 * 1.36, top + 0.5, top + 0.8)


# ------------------------------------------------------------------ the steps and the peristyle
for i in range(4):
    e = 0.55 * (4 - i)
    box3(STONE, -HX - e, -HY - e, HX + e, HY + e, 0.5 * i - (0.3 if i == 0 else 0.0), 0.5 * (i + 1))
CH = 6.0
for i in range(13):
    x = -HX + 0.95 + (2 * HX - 1.9) * i / 12
    for y in (-HY + 0.95, HY - 0.95):
        doric(x, y, ZS, CH, 0.72)
for k in range(1, 5):
    y = -HY + 0.95 + (2 * HY - 1.9) * k / 5
    for x in (-HX + 0.95, HX - 0.95):
        doric(x, y, ZS, CH, 0.72)
ZA = ZS + CH + 0.8                                                               # the entablature
ZF, ZC, ZT = ZA + 1.35, ZA + 2.6, ZA + 3.15
for z0, z1, e in ((ZA, ZF, 0.05), (ZF, ZC, 0.0), (ZC, ZT, 0.55)):
    w = 1.5 + e
    box3(STONE, -HX - e, -HY - e, HX + e, -HY - e + w, z0, z1)
    box3(STONE, -HX - e, HY + e - w, HX + e, HY + e, z0, z1)
    box3(STONE, -HX - e, -HY - e + w, -HX - e + w, HY + e - w, z0, z1)
    box3(STONE, HX + e - w, -HY - e + w, HX + e, HY + e - w, z0, z1)
TRI = []
for i in range(25):                                                              # the triglyphs
    x = -HX + 0.95 + (2 * HX - 1.9) * i / 24
    TRI += [(x, -HY, 0.0, -1.0), (x, HY, 0.0, 1.0)]
for i in range(11):
    y = -HY + 0.95 + (2 * HY - 1.9) * i / 10
    TRI += [(-HX, y, -1.0, 0.0), (HX, y, 1.0, 0.0)]
for x, y, nx, ny in TRI:
    w, t = 0.38, 0.1
    if nx == 0.0:
        box3(DARKST, x - w, y + min(0, ny * t), x + w, y + max(0, ny * t), ZF, ZC)
    else:
        box3(DARKST, x + min(0, nx * t), y - w, x + max(0, nx * t), y + w, ZF, ZC)
for sx in (-1, 1):                                                               # the pediments
    xf = sx * HX
    prism_x(STONE, xf - sx * 0.3, xf - sx * 1.4, [(-HY + 0.2, ZT - 0.1), (HY - 0.2, ZT - 0.1), (0.0, ZT + 3.7)])
    prism_x(STONE, xf + sx * 0.55, xf - sx * 1.6, [(-HY - 0.6, ZT - 0.05), (0.0, ZT + 3.45), (HY + 0.6, ZT - 0.05), (HY + 0.6, ZT + 0.55), (0.0, ZT + 4.05), (-HY - 0.6, ZT + 0.55)])

# ------------------------------------------------------------------ the cella and its porches
CY = 5.2
for sy in (-1, 1):
    ya, yb = sorted((sy * CY, sy * (CY - 1.0)))
    for x0, x1 in ((-16.6, -13.5), (13.5, 16.6)):                                # the antae and the walls' ends
        box3(STONE, x0, ya, x1, yb, ZS - 0.1, ZA + 0.2)
    box3(STONE, -13.5, ya, 13.5, yb, ZS - 0.1, ZS + 0.8)
    pts = [(-13.5 + 4.5 * k, sy * CY if sy < 0 else sy * (CY - 1.0)) for k in range(7)]
    for x, _ in pts:
        box3(STONE, x - 0.85, ya, x + 0.85, yb, ZS + 0.8, ZS + 3.2)
    arcade_path(f'cellaArches{sy}', M['agStone'], [P(x, y, 0)[:2] for x, y in pts], 1.0 * S, P(0, 0, ZS + 3.2).z, (ZA + 0.2 - ZS - 3.2) * S, 1.4 * S, normal_side=1)
for sx in (-1, 1):
    xa, xb = sorted((sx * 13.5, sx * 14.5))
    for y0, y1 in ((-CY + 1.0, -1.3), (1.3, CY - 1.0)):
        box3(STONE, xa, y0, xb, y1, ZS - 0.1, ZA + 0.2)
    box3(STONE, xa, -1.3, xb, 1.3, ZS + 5.4, ZA + 0.2)
    for y in (-1.9, 1.9):
        doric(sx * 16.0, y, ZS, CH - 0.6, 0.6)

# ------------------------------------------------------------------ the ground: the Via Sacra, fallen drums, olive trees
path = [(-40.0, -16.5), (40.0, -14.0), (40.0, -11.5), (-40.0, -14.0)]
slab('viaSacra', M['agPath'], [P(x, y, 0)[:2] for x, y in path], G - 0.004, G + 0.0015)
slab('apron', M['agPath'], [P(x, y, 0)[:2] for x, y in ((-24.0, -12.8), (24.0, -12.8), (24.0, 12.6), (-24.0, 12.6))], G - 0.004, G + 0.001)
for k, (x, y, a) in enumerate(((14.0, -19.0, 0.3), (16.4, -18.4, 1.2), (18.6, -19.6, 2.1), (-17.0, -19.5, 0.8), (21.0, -17.0, 1.7))):
    if rad(x, y) < RC - 2.0:                                                     # fluted, lying on their sides
        u = Vector((math.cos(a), math.sin(a), 0.0))
        v1, v2 = Vector((-math.sin(a), math.cos(a), 0.0)), Vector((0.0, 0.0, 1.0))
        rings = []
        for t in (-0.55, 0.55):
            c = Vector((x, y, 0.72)) + u * t
            rings.append([P(*(c + (v1 * math.cos(2 * math.pi * j / 40) + v2 * math.sin(2 * math.pi * j / 40)) * 0.72 * (1.0 if j % 2 == 0 else 0.93))) for j in range(40)])
        loft(f'drum{k}', M['agStone'], rings, smooth=False)
BARK = bmesh.new()
CROWNS = []
TREES = []
for _ in range(3000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 4.2 or len(TREES) >= 26:
        continue
    if abs(x) < 24.0 and abs(y) < 12.8 or -17.6 < y < -10.0:
        continue
    if y < -10.0 or x < -22.0 and y < 9.0:
        continue
    if any(math.hypot(x - a, y - b) < 4.6 for a, b in TREES):
        continue
    TREES.append((x, y))
for x, y in TREES:
    h = rng.uniform(2.4, 3.2)
    lean = Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), 0.0))
    q0, q1 = P(x, y, -0.1), P(x + lean.x, y + lean.y, h)
    bar(f'olive{x:.0f}{y:.0f}', M['agBark'], q0, q1, 0.55 * S)
    for j in range(2):
        a = rng.uniform(0, 2 * math.pi)
        q2 = P(x + lean.x + 1.6 * math.cos(a), y + lean.y + 1.6 * math.sin(a), h + 1.3)
        bar(f'olive{x:.0f}{y:.0f}b{j}', M['agBark'], q1, q2, 0.3 * S)
    for j in range(9):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 2.0)
        CROWNS.append((P(x + lean.x + d * math.cos(a), y + lean.y + d * math.sin(a), h + rng.uniform(1.0, 2.6)).to_tuple(), rng.uniform(1.3, 1.9) * S, 0.75))
BLOSSOM = [c for i, c in enumerate(CROWNS) if (i // 9) % 5 == 2]
blob_cloud('olives', M['agOlive'], [c for i, c in enumerate(CROWNS) if (i // 9) % 5 != 2], subdivisions=2)
blob_cloud('almonds', M['agBlossom'], BLOSSOM, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-30.0, 30.0), rng.uniform(-15.5, -12.5)) for _ in range(12)] + [(rng.uniform(-21.0, 21.0), rng.uniform(-12.4, -11.4)) for _ in range(5)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

finish('stone', STONE, M['agStone'], smooth_sides=False)
finish('triglyphs', DARKST, M['agStoneDark'], smooth_sides=False)
finish('columns', COLS, M['agStone'], smooth_sides=False)

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('agrigento')
