# The theatre of Leptis Magna in the high-quality look (hq.py), laid out in metres: the half-round cavea
# of golden limestone, its rows of seats rising in two flights with the walkway and its parapet between,
# the stairways splitting it into wedges, the end walls with the side passages, and the re-erected
# colonnade at the top; the orchestra and the stage, and the scaenae frons's two tiers of re-erected
# columns of grey granite and green-veined cipollino on their podium; behind the stage the garden of
# the portico with its columns, then the beach, palms, and the Mediterranean; visitors on the seats.
# Run: blender -b --factory-startup -P leptis-magna.py -- leptis-magna-1024.png 1024 leptis-magna.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1912)
M['lmGrass'] = material('lmGrass', '#b7b072', 0.9, vary='#a3a361', vary_scale=6, bump=0.25, bump_scale=300)
M['lmSand'] = material('lmSand', '#ead2a0', 0.9, vary='#dcc08b', vary_scale=4, bump=0.2, bump_scale=300)
M['lmStone'] = masonry('lmStone', '#d8bf8f', '#b39d74', scale=70.0, vary='#ccb282')
M['lmSeat'] = material('lmSeat', '#e2cda4', 0.78, vary='#d4bd92', vary_scale=9, bump=0.25, bump_scale=160)
M['lmRiser'] = material('lmRiser', '#b99d6e', 0.82, vary='#a98d60', vary_scale=9, bump=0.3, bump_scale=160)
M['lmLight'] = material('lmLight', '#e8d8b6', 0.75, vary='#dccaa5', vary_scale=9, bump=0.2, bump_scale=160)
M['lmPave'] = material('lmPave', '#e6ddc9', 0.55, vary='#d8cdb6', vary_scale=12, bump=0.1, bump_scale=220)
M['lmGranite'] = material('lmGranite', '#b39f98', 0.5, vary='#9f8a83', vary_scale=60, bump=0.08, bump_scale=300)
M['lmCipollino'] = material('lmCipollino', '#b8c2b0', 0.4, vary='#9eab98', vary_scale=22, bump=0.05, bump_scale=200)
M['lmMarble'] = material('lmMarble', '#eee8dc', 0.4, vary='#e0d8c8', vary_scale=14, bump=0.05)
M['lmPalm'] = material('lmPalm', '#5d8c3c', 0.8, vary='#4e7c33', vary_scale=14, bump=0.3, bump_scale=90)
M['lmSea'] = material('lmSea', '#1c6a99', 0.3, vary='#2683b3', vary_scale=3, bump=0.05, bump_scale=40)
M['lmGarden'] = material('lmGarden', '#8fa858', 0.9, vary='#7f9a4c', vary_scale=6, bump=0.25, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['lmGrass']

S = 0.0285              # metres to the tile's units
CX0, CY0 = 0.0, 1.0
RC = (PLINTH_R - 0.006) / S
YO = 7.0                # the orchestra's middle
R0, R1 = 15.0, 46.0     # the orchestra's edge, the cavea's back


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
ST, LT, PV, GR, CI, MB = (bmesh.new() for _ in range(6))


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def obox(bm, cx, cy, ang, w, d, z0, z1):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def column(x, y, z0, h, r, shaft):
    """A Corinthian column: its base, a tapering shaft, the bell of its capital and the abacus."""
    q = P(x, y, z0)
    bmesh.ops.create_cone(MB, cap_ends=True, cap_tris=False, segments=16, radius1=r * 1.35 * S, radius2=r * 1.2 * S, depth=0.45 * S,
                          matrix=Matrix.Translation((q.x, q.y, q.z + 0.225 * S)))
    hs = h - 1.6
    bmesh.ops.create_cone(shaft, cap_ends=True, cap_tris=False, segments=16, radius1=r * S, radius2=r * 0.86 * S, depth=hs * S,
                          matrix=Matrix.Translation((q.x, q.y, q.z + (0.45 + hs / 2) * S)))
    bmesh.ops.create_cone(MB, cap_ends=True, cap_tris=False, segments=16, radius1=r * 0.9 * S, radius2=r * 1.3 * S, depth=0.9 * S,
                          matrix=Matrix.Translation((q.x, q.y, q.z + (0.45 + hs + 0.45) * S)))
    box3(MB, x - r * 1.45, y - r * 1.45, x + r * 1.45, y + r * 1.45, z0 + h - 0.25, z0 + h)


# ------------------------------------------------------------------ the cavea: rows of seats in two flights
LOW, UP = 18, 13
prof = [(R0 + 0.6, 0.0), (R0 + 0.6, 1.0)]
rows = []                       # (r_front, r_back, z_top) of each row
r, z = R0 + 1.4, 1.0
prof.append((r, z))
for i in range(LOW):
    z += 0.45
    prof += [(r, z)]
    rows.append((r, r + 0.85, z, 'low'))
    r += 0.85 if i < LOW - 1 else 2.0
    prof += [(r, z)]
ZB = z
prof += [(r, z + 1.15), (r + 0.5, z + 1.15), (r + 0.5, z + 0.45)]               # the parapet at the walkway
r += 0.5
z += 0.45
for i in range(UP):
    z += 0.45
    prof += [(r, z)]
    rows.append((r, r + 0.82, z, 'up'))
    r += 0.82
    prof += [(r, z)]
ZT = z
prof += [(R1, ZT), (R1, 0.0)]
N = 96
bm = bmesh.new()
V = [[bm.verts.new(P(rr * math.cos(math.pi * k / N), YO + rr * math.sin(math.pi * k / N), zz)) for k in range(N + 1)] for rr, zz in prof]
for a, b in zip(V, V[1:]):
    for k in range(N):
        bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
for k in (0, N):
    face = [V[i][k] for i in range(len(prof))]
    bm.faces.new(face if k == 0 else list(reversed(face)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:
    f.material_index = 0 if abs(f.normal.z) > 0.7 else 1
multi('cavea', bm, [M['lmSeat'], M['lmRiser']], smooth=False)
# the stairways: a half step in front of every row
for ri, (rf, rb, zt, part) in enumerate(rows):
    if ri == 0 or ri == LOW:
        continue
    n = 8 if part == 'low' else 16
    for j in range(1, n):
        a = math.pi * j / n
        rr = rf - 0.21
        obox(LT, rr * math.cos(a), YO + rr * math.sin(a), a + math.pi / 2, 1.3, 0.42, zt - 0.9, zt - 0.225)
# the end walls (analemmata), their arched side passages, and the outer wall's arches
END = [(R0 + 0.6, 0.0), (R1, 0.0), (R1, ZT + 0.6), (R1 - 3.0, ZT + 0.6), (R0 + 3.0, 3.2), (R0 + 0.6, 3.2)]
for sx in (-1, 1):
    out = [(sx * u, z) for u, z in END]
    add_prism(ST, [ST.verts.new(P(x, YO - 1.2, z)) for x, z in out], [ST.verts.new(P(x, YO + 0.01, z)) for x, z in out])
WIN = []


def win(x, y, z0, w, h, nx, ny, shape='rect'):
    q = P(x, y, z0)
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


for sx in (-1, 1):
    win(sx * (R0 + 8.0), YO - 1.22, 0.0, 3.0, 4.4, 0.0, -1.0, 'round')
    for x, z in ((R0 + 15.0, 1.2), (R0 + 21.0, 5.0), (R0 + 27.0, 9.0)):
        win(sx * x, YO - 1.22, z, 2.4, 3.6, 0.0, -1.0, 'round')

for k in range(1, 22):
    a = math.pi * (k - 0.5) / 22
    win(R1 * 1.002 * math.cos(a), YO + R1 * 1.002 * math.sin(a), 1.0, 3.0, 5.0, math.cos(a), math.sin(a), 'round')
    win(R1 * 1.002 * math.cos(a), YO + R1 * 1.002 * math.sin(a), 8.5, 2.6, 4.2, math.cos(a), math.sin(a), 'round')
# the colonnade re-erected at the top of the cavea
for k in range(-5, 6):
    a = math.pi / 2 + k * 0.05
    column(44.6 * math.cos(a), YO + 44.6 * math.sin(a), ZT, 6.2, 0.36, GR if k % 2 else CI)
ARC = [(44.6 * math.cos(math.pi / 2 + k * 0.05 / 2), YO + 44.6 * math.sin(math.pi / 2 + k * 0.05 / 2)) for k in range(-10, 11)]
for (ax, ay), (bx, by) in zip(ARC, ARC[1:]):
    obox(MB, (ax + bx) / 2, (ay + by) / 2, math.atan2(by - ay, bx - ax), math.hypot(bx - ax, by - ay) + 0.05, 1.2, ZT + 6.2, ZT + 7.0)

# ------------------------------------------------------------------ the orchestra, the stage and the scaenae frons
bm = bmesh.new()
bm.faces.new([bm.verts.new(P(R0 * math.cos(math.pi * k / 48), YO + R0 * math.sin(math.pi * k / 48), 0.25)) for k in range(49)])
finish('orchestra', bm, M['lmPave'], smooth_sides=False)
for k in range(48):                                                              # the steps round it for the magistrates' seats
    a0, a1 = math.pi * k / 48, math.pi * (k + 1) / 48
    for rr, zz in ((R0 + 0.3, 0.55), (R0 + 0.95, 0.8)):
        pts = [(rr - 0.3, a0), (rr + 0.35, a0), (rr + 0.35, a1), (rr - 0.3, a1)]
        add_prism(LT, [LT.verts.new(P(r_ * math.cos(a), YO + r_ * math.sin(a), 0.0)) for r_, a in pts],
                  [LT.verts.new(P(r_ * math.cos(a), YO + r_ * math.sin(a), zz)) for r_, a in pts])
YS0, YS1 = YO - 1.0, YO - 9.0                                                     # the stage: its front and back
box3(PV, -42.0, YS1, 42.0, YS0, 0.0, 1.6)
for i in range(-7, 8):                                                           # the pulpitum's niches
    win(i * 5.0, YS0 + 0.02, 0.2, 2.2 if i % 2 else 1.6, 1.1, 0.0, 1.0, 'round' if i % 2 else 'rect')
YF = YS1 - 1.5
box3(ST, -42.0, YF, 42.0, YS1 + 2.8, 0.0, 4.2)                                   # the frons's podium
for xc in (0.0, -19.0, 19.0):                                                    # its three doors
    win(xc, YS1 + 2.82, 1.6, 2.6 if xc == 0 else 2.0, 2.6, 0.0, 1.0)
FRONT = [(-40.0, 1), (-35.0, 1), (-30.0, 2), (-24.5, 2), (-13.5, 2), (-8.0, 2), (-4.2, 2), (4.2, 2), (8.0, 2), (13.5, 2), (24.5, 2), (30.0, 2), (35.0, 1), (40.0, 1)]
ZC1, HC1, HC2 = 4.2, 8.2, 6.0
for i, (x, tiers) in enumerate(FRONT):
    for dy in (-0.2, 2.0):
        column(x, YS1 + dy, ZC1, HC1, 0.42, GR if i % 3 else CI)
        if tiers == 2:
            column(x, YS1 + dy, ZC1 + HC1 + 1.2, HC2, 0.34, CI if i % 3 else GR)
for x0, x1 in ((-41.0, -33.6), (-31.4, -22.8), (-15.0, -2.8), (2.8, 15.0), (22.8, 31.4), (33.6, 41.0)):
    box3(MB, x0, YS1 - 0.9, x1, YS1 + 2.5, ZC1 + HC1, ZC1 + HC1 + 1.2)
for x0, x1 in ((-31.4, -22.8), (-15.0, -2.8), (2.8, 15.0), (22.8, 31.4)):
    box3(MB, x0, YS1 - 0.7, x1, YS1 + 2.3, ZC1 + HC1 + 1.2 + HC2, ZC1 + HC1 + 1.2 + HC2 + 0.9)
add_prism
(MB, [MB.verts.new(P(x, YS1 - 0.6, z)) for x, z in ((-6.2, 20.3), (6.2, 20.3), (0.0, 22.6))],
          [MB.verts.new(P(x, YS1 + 2.2, z)) for x, z in ((-6.2, 20.3), (6.2, 20.3), (0.0, 22.6))])

# ------------------------------------------------------------------ the portico garden behind the stage, the beach and the sea
box3(PV, -38.0, -22.0, 38.0, -19.6, 0.0, 0.18)
slab('garden', M['lmGarden'], [P(x, y, 0)[:2] for x, y in ((-38.0, -19.6), (38.0, -19.6), (38.0, YF), (-38.0, YF))], G - 0.004, G + 0.001)
for k, x in enumerate(range(-36, 38, 6)):
    if k in (3, 8):
        continue
    column(x, -21.0, 0.18, 6.4 if k % 4 else 3.2, 0.38, GR if k % 2 else CI)
for x0, x1 in ((-30.4, -23.6), (-6.4, 6.4), (17.6, 30.4)):
    box3(MB, x0, -21.7, x1, -20.3, 6.58, 7.3)
for k, (x, y) in enumerate(((-30.0, -13.0), (-18.0, -16.0), (16.0, -14.5), (28.0, -12.0), (-4.0, -15.0))):
    q = P(x, y, 0.0)
    tree(f'garden{k}', q.x, q.y, h=5.5 * S, r=2.6 * S, z=q.z)



def shore(x):
    return -29.0 + 2.4 * math.sin(x * 0.09 + 0.6) + 1.2 * math.sin(x * 0.23)


beach = [(x, shore(x) + 7.0) for x in range(-60, 61, 4)] + [(60.0, -70.0), (-60.0, -70.0)]
slab('beach', M['lmSand'], [P(x, y, 0)[:2] for x, y in beach], G - 0.004, G + 0.0009)
sea = [(x, shore(x)) for x in range(-60, 61, 3)] + [(60.0, -70.0), (-60.0, -70.0)]
slab('sea', M['lmSea'], [P(x, y, 0)[:2] for x, y in sea], G - 0.004, G + 0.0018)

PALMS = [(-44.0, -12.0), (-48.0, -2.0), (44.0, -12.0), (47.0, -3.0), (-40.0, -19.0), (41.0, -19.0), (-26.0, -26.0), (24.0, -25.5), (-50.0, 16.0), (50.0, 14.0)]
FRONDS = []
for k, (x, y) in enumerate(PALMS):
    if rad(x, y) > RC - 3.5:
        continue
    h = rng.uniform(9.0, 12.0)
    lean = Vector((rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), 0.0))
    tube(f'palm{k}', M['trunk'], [P(x, y, 0.0), P(x + lean.x * 0.4, y + lean.y * 0.4, h * 0.5), P(x + lean.x, y + lean.y, h)], 0.32 * S)
    top = P(x + lean.x, y + lean.y, h)
    for j in range(9):
        a = 2 * math.pi * j / 9 + rng.uniform(-0.2, 0.2)
        for t in (0.35, 0.7, 1.0):
            FRONDS.append(((top.x + math.cos(a) * 3.2 * t * S, top.y + math.sin(a) * 3.2 * t * S, top.z - (1.6 * t * t - 0.3) * S), (0.9 - 0.35 * t) * S, 0.45))
blob_cloud('fronds', M['lmPalm'], FRONDS, subdivisions=1)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = []
for _ in range(26):
    rf, rb, zt, part = rows[rng.randrange(len(rows))]
    a = rng.uniform(0.15, math.pi - 0.15)
    rr = (rf + rb) / 2
    SPOTS.append((rr * math.cos(a), YO + rr * math.sin(a), zt))
SPOTS += [(rng.uniform(-10.0, 10.0), YO + rng.uniform(1.0, 9.0), 0.25) for _ in range(5)]
SPOTS += [(rng.uniform(-30.0, 30.0), rng.uniform(YS1 + 3.0, YS0 - 1.0), 1.6) for _ in range(4)]
for k, (x, y, z) in enumerate(SPOTS):
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('openings', M['shadow'], WIN, depth=0.004)
finish('stone', ST, M['lmStone'], smooth_sides=False)
finish('stairs', LT, M['lmLight'], smooth_sides=False)
finish('stage', PV, M['lmPave'], smooth_sides=False)
finish('granite', GR, M['lmGranite'], smooth_sides=True)
finish('cipollino', CI, M['lmCipollino'], smooth_sides=True)
finish('marble', MB, M['lmMarble'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('leptis-magna')
