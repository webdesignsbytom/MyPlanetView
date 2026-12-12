# Jodrell Bank's Lovell Telescope in the high-quality look (hq.py), laid out in metres: the 76 m white
# dish (a true paraboloid, 22.9 m focal length) tilted up towards the camera with the mast and focus cabin
# at its middle, the ring girder round its rim, the two semicircular drive racks at its sides, held on its
# elevation axis 50 m up by the two steel lattice towers, which stand on bogies on the circular railway
# with the girder between their feet; the Mark II dish nearby, the control building, the concrete apron,
# and the Cheshire fields round about with their hedgerows and trees. Turned a little towards the camera.
# Run: blender -b --factory-startup -P jodrell-bank.py -- jodrell-bank-1024.png 1024 jodrell-bank.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1957)
S = 0.0165              # metres to the tile's units
CY0 = 4.0               # the plan's middle
RC = (PLINTH_R - 0.04) / S

M['jbDish'] = material('jbDish', '#f2f2ee', 0.45, vary='#e8e8e3', vary_scale=30)
M['jbSteel'] = material('jbSteel', '#c3c7cb', 0.5, metallic=0.3, vary='#b7bbbf', vary_scale=40)
M['jbDark'] = material('jbDark', '#5d6166', 0.5, metallic=0.5)
M['jbSeam'] = material('jbSeam', '#b3b8be', 0.5, metallic=0.2)
M['jbConcrete'] = material('jbConcrete', '#c2beb5', 0.85, vary='#b6b2a9', vary_scale=40, bump=0.2, bump_scale=300)
M['jbRail'] = material('jbRail', '#6b6560', 0.4, metallic=0.6)
M['jbGrass'] = material('jbGrass', '#75a84c', 0.9, vary='#679b42', vary_scale=8, bump=0.3, bump_scale=300)
M['jbField'] = material('jbField', '#8cb35a', 0.9, vary='#7ea64f', vary_scale=8, bump=0.3, bump_scale=300)
M['jbHedge'] = material('jbHedge', '#3f7a33', 0.85, vary='#4c8a3c', vary_scale=30, bump=0.5, bump_scale=200)
M['jbBuilding'] = cavity(material('jbBuilding', '#e7e3da', 0.8), 0.02, 0.6)
bpy.data.objects['turf'].data.materials[0] = M['jbGrass']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the fields: a lighter field or two, hedgerows, trees
slab('fieldA', M['jbField'], [(x * S, (y - CY0) * S) for x, y in ((-95.0, -95.0), (-30.0, -95.0), (-38.0, -60.0), (-95.0, -55.0))], G - 0.001, G + 0.0006, margin=0.012)
slab('fieldB', M['jbField'], [(x * S, (y - CY0) * S) for x, y in ((50.0, 60.0), (95.0, 40.0), (95.0, 95.0), (40.0, 95.0))], G - 0.001, G + 0.0006, margin=0.012)
HEDGE = bmesh.new()


def hedge(pts):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(bx - ax, by - ay) / 2.4))
        for j in range(n + 1):
            t = j / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if rad(x, y) > RC - 2.0:
                continue
            r = rng.uniform(1.3, 1.8)
            bmesh.ops.create_icosphere(HEDGE, subdivisions=2, radius=r * S, matrix=Matrix.Translation(P(x, y, r * 0.6)) @ Matrix.Diagonal((1, 1, 0.8, 1)))


hedge([(-95.0, -55.0), (-38.0, -60.0), (-30.0, -95.0)])
hedge([(50.0, 60.0), (95.0, 40.0)])
hedge([(40.0, 95.0), (50.0, 60.0)])
hedge([(70.0, -10.0), (74.0, -70.0)])
finish('hedges', HEDGE, M['jbHedge'], smooth_sides=False, smooth_all=True)
for k, (x, y) in enumerate(((-70.0, -40.0), (-82.0, 5.0), (72.0, 22.0), (60.0, -60.0), (-20.0, 80.0), (20.0, -82.0), (80.0, -30.0))):
    if rad(x, y) + 5.0 < RC:
        c = P(x, y, 0.0)
        tree(f'tree{k}', c.x, c.y, h=rng.uniform(9.0, 12.0) * S, r=rng.uniform(4.0, 5.0) * S, z=c.z)

# ------------------------------------------------------------------ the apron and the circular railway
RT = 50.3                     # the track's radius
annulus('apron', M['jbConcrete'], (RT + 4.0) * S, (RT - 4.0) * S, G - 0.001, G + 0.25 * S, segs=160, center=(0.0, -CY0 * S))
for rr in (RT - 0.75, RT + 0.75):
    annulus(f'rail{rr:.0f}', M['jbRail'], (rr + 0.18) * S, (rr - 0.18) * S, G + 0.2 * S, G + 0.55 * S, segs=160, center=(0.0, -CY0 * S))
cylinder('pivot', M['jbConcrete'], 4.5 * S, 2.2 * S, P(0.0, 0.0, 0.0), segs=32)
cylinder('pivotTop', M['jbDark'], 2.4 * S, 1.0 * S, P(0.0, 0.0, 2.2), segs=24)

# ------------------------------------------------------------------ the two lattice towers on their bogies, and the girder between them
TXS = 47.0                    # the towers' x
TF = 18.0                     # their feet each side, in y
ZA = 50.5                     # the elevation axis
LAT = []


def member(p0, p1, t=0.7):
    LAT.append((p0, p1, t))


for s in (-1, 1):
    x = s * TXS
    for dx in (-1.6, 1.6):
        # the two legs of the tower's A, feet on the track, meeting under the bearing
        member((x + dx, -TF, 1.5), (x + dx * 0.6, -1.2, ZA - 2.0), 1.0)
        member((x + dx, TF, 1.5), (x + dx * 0.6, 1.2, ZA - 2.0), 1.0)
        # struts and zigzag bracing up the A
        lev = [1.5 + (ZA - 3.5) * k / 7 for k in range(8)]
        for k, z in enumerate(lev):
            w = TF - (TF - 1.2) * (z - 1.5) / (ZA - 3.5)
            member((x + dx, -w, z), (x + dx, w, z), 0.5)
            if k < len(lev) - 1:
                z2 = lev[k + 1]
                w2 = TF - (TF - 1.2) * (z2 - 1.5) / (ZA - 3.5)
                member((x + dx, -w, z), (x + dx, 0.0, (z + z2) / 2), 0.4)
                member((x + dx, w, z), (x + dx, 0.0, (z + z2) / 2), 0.4)
                member((x + dx, 0.0, (z + z2) / 2), (x + dx, -w2, z2), 0.4)
                member((x + dx, 0.0, (z + z2) / 2), (x + dx, w2, z2), 0.4)
    # ties across the tower's two faces
    for z in [1.5 + (ZA - 3.5) * k / 7 for k in range(0, 8, 2)]:
        w = TF - (TF - 1.2) * (z - 1.5) / (ZA - 3.5)
        for yy in (-w, w):
            member((x - 1.6, yy, z), (x + 1.6, yy, z), 0.4)
    # the bearing housing at the top, the bogies at the feet
    box(f'bearing{s}', M['jbDark'], P(x, 0.0, ZA - 0.5), (4.6 * S, 4.0 * S, 4.0 * S), bevel=0.0003)
    for yy in (-TF, TF):
        box(f'bogie{s}{yy:.0f}', M['jbDark'], P(x, yy, 0.9), (5.0 * S, 7.0 * S, 1.8 * S), bevel=0.0003)
    member((x, -TF, 1.6), (x, TF, 1.6), 1.2)
# the girder from tower to tower through the pivot, and the frames to the bogies
for dy in (-1.4, 1.4):
    member((-TXS, dy, 2.0), (TXS, dy, 2.0), 1.0)
    member((-TXS, dy, 6.5), (TXS, dy, 6.5), 0.8)
    for k in range(17):
        xa = -TXS + 2 * TXS * k / 16
        xb = -TXS + 2 * TXS * (k + 1) / 16
        member((xa, dy, 2.0), (xb, dy, 6.5) if k % 2 == 0 else (xa, dy, 6.5), 0.45)
        if k % 2 == 1:
            member((xa, dy, 6.5), (xb, dy, 2.0), 0.45)
for s in (-1, 1):
    member((s * 6.0, 0.0, 2.0), (s * TXS, -TF, 1.6), 0.8)
    member((s * 6.0, 0.0, 2.0), (s * TXS, TF, 1.6), 0.8)
LB = bmesh.new()
for p0, p1, t in LAT:
    a, b = P(*p0), P(*p1)
    d = b - a
    L = d.length
    if L < 1e-6:
        continue
    m = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((t * S, t * S, L, 1))
    bmesh.ops.create_cube(LB, size=1.0, matrix=m)
finish('lattice', LB, M['jbSteel'], smooth_sides=False)

# ------------------------------------------------------------------ the dish on its elevation axis, tilted up towards the camera
F = 22.9                      # the focal length
RD = 38.1                     # the dish's radius
DEP = RD * RD / (4 * F)       # its depth, vertex to rim
EL = 50.0                     # its elevation
pivot = P(0.0, 0.0, ZA)
MD = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(90.0 - EL), 4, 'X') @ Matrix.Translation((0.0, 0.0, -DEP * S))
prof = [(0.0, -1.4 * S)]
for j in range(1, 25):
    r = RD * j / 24
    prof.append((r * S, (r * r / (4 * F) - 1.4) * S))
prof.append((RD * S, DEP * S))
for j in range(24, -1, -1):
    r = RD * j / 24
    prof.append((r * S, (r * r / (4 * F)) * S))
lathe('dish', M['jbDish'], prof, (0.0, 0.0, 0.0), segs=96, matrix=MD, smooth=True)
# panel seams on the dish: rings and spokes, just proud of its face
SEAM = bmesh.new()
for rr in (9.5, 19.0, 28.5):
    zz = rr * rr / (4 * F) + 0.12
    for j in range(96):
        t0, t1 = 2 * math.pi * j / 96, 2 * math.pi * (j + 1) / 96
        a = Vector((rr * math.cos(t0), rr * math.sin(t0), zz))
        b = Vector((rr * math.cos(t1), rr * math.sin(t1), zz))
        d = b - a
        m = Matrix.Translation((a + b) / 2 * S) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((0.6 * S, 0.5 * S, d.length * S, 1))
        bmesh.ops.create_cube(SEAM, size=1.0, matrix=MD @ m)
for j in range(24):
    t = 2 * math.pi * j / 24
    for k in range(12):
        r0, r1 = 3.0 + (RD - 3.2) * k / 12, 3.0 + (RD - 3.2) * (k + 1) / 12
        a = Vector((r0 * math.cos(t), r0 * math.sin(t), r0 * r0 / (4 * F) + 0.12))
        b = Vector((r1 * math.cos(t), r1 * math.sin(t), r1 * r1 / (4 * F) + 0.12))
        d = b - a
        m = Matrix.Translation((a + b) / 2 * S) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((0.6 * S, 0.5 * S, d.length * S, 1))
        bmesh.ops.create_cube(SEAM, size=1.0, matrix=MD @ m)
finish('seams', SEAM, M['jbSeam'], smooth_sides=False)
# the ring girder round the rim
annulus('rimRing', M['jbSteel'], (RD + 1.4) * S, (RD - 0.1) * S, (DEP - 2.2) * S, (DEP + 0.15) * S, segs=96, matrix=MD)   # a ring: lathe() would cap it into a disc
# the backing cone behind the dish (seen past its edge)
lathe('backCone', M['jbSteel'], [(0.0, -9.0 * S), (14.0 * S, -3.0 * S), (RD * 0.75 * S, ((RD * 0.75) ** 2 / (4 * F) - 1.5) * S), (0.0, -1.5 * S)], (0.0, 0.0, 0.0), segs=24, matrix=MD)
# the mast from the vertex to the focus cabin
lathe('mast', M['jbSteel'], [(1.4 * S, 0.0), (0.7 * S, (F - 2.5) * S), (0.0, (F - 2.5) * S)], (0.0, 0.0, 0.0), segs=12, matrix=MD)
box_m('focusCabin', M['jbDark'], MD @ Matrix.Translation((0.0, 0.0, (F - 1.2) * S)), (3.8 * S, 3.8 * S, 4.4 * S), bevel=0.0003)
# the trunnions from the rim to the towers' bearings, and the semicircular drive racks
for s in (-1, 1):
    bar(f'trunnion{s}', M['jbDark'], pivot + Vector((s * RD * S, 0.0, 0.0)), pivot + Vector((s * (TXS - 2.0) * S, 0.0, 0.0)), 1.6 * S)
    pts = []
    for j in range(25):
        t = math.pi * j / 24
        pts.append(MD @ Vector(((s * (RD + 2.5)) * S, 19.0 * math.cos(t) * S, (DEP - 19.0 * math.sin(t)) * S)))
    tube(f'rack{s}', M['jbSteel'], pts, 0.9 * S)
    for j in (6, 12, 18):
        bar(f'rackSpoke{s}{j}', M['jbSteel'], pivot + Vector((s * (RD + 2.5) * S, 0.0, 0.0)), pts[j], 0.5 * S)

# ------------------------------------------------------------------ the Mark II dish nearby
MX, MY = -60.0, 44.0
cylinder('m2Base', M['jbConcrete'], 8.5 * S, 1.6 * S, P(MX, MY, 0.0), segs=48)
cylinder('m2Turntable', M['jbDark'], 7.0 * S, 1.2 * S, P(MX, MY, 1.6), segs=48)
for s in (-1, 1):
    bm = bmesh.new()
    tri = [(MX + s * 8.0, MY - 5.0, 2.8), (MX + s * 8.0, MY + 5.0, 2.8), (MX + s * 8.0, MY, 17.5)]
    add_prism(bm, [bm.verts.new(P(px - 0.8, py, pz)) for px, py, pz in tri], [bm.verts.new(P(px + 0.8, py, pz)) for px, py, pz in tri])
    finish(f'm2Tower{s}', bm, M['jbSteel'], smooth_sides=False)
F2, R2 = 9.0, 12.5
D2 = R2 * R2 / (4 * F2)
M2 = Matrix.Translation(P(MX, MY, 17.0)) @ Matrix.Rotation(math.radians(90.0 - 58.0), 4, 'X') @ Matrix.Translation((0.0, 0.0, -D2 * S))
prof2 = [(0.0, -0.8 * S)] + [((R2 * j / 12) * S, ((R2 * j / 12) ** 2 / (4 * F2) - 0.8) * S) for j in range(1, 13)] + [(R2 * S, D2 * S)] + [((R2 * j / 12) * S, ((R2 * j / 12) ** 2 / (4 * F2)) * S) for j in range(12, -1, -1)]
lathe('m2Dish', M['jbDish'], prof2, (0.0, 0.0, 0.0), segs=64, matrix=M2, smooth=True)
for j in range(4):
    t = 2 * math.pi * (j + 0.5) / 4
    a = M2 @ Vector((R2 * 0.85 * math.cos(t) * S, R2 * 0.85 * math.sin(t) * S, (R2 * 0.85) ** 2 / (4 * F2) * S))
    b = M2 @ Vector((0.0, 0.0, F2 * S))
    bar(f'm2Leg{j}', M['jbSteel'], a, b, 0.25 * S)
box_m('m2Focus', M['jbDark'], M2 @ Matrix.Translation((0.0, 0.0, F2 * S)), (1.2 * S, 1.2 * S, 1.4 * S), bevel=0.0002)

# ------------------------------------------------------------------ the control building
CBX, CBY = 52.0, -46.0
box('control', M['jbBuilding'], P(CBX, CBY, 2.6), (24.0 * S, 11.0 * S, 5.2 * S), bevel=0.0004)
box('controlRoof', M['jbDark'], P(CBX, CBY, 5.35), (24.6 * S, 11.6 * S, 0.3 * S), bevel=0.0002)
CW = []
for j in range(7):
    c = P(CBX - 10.0 + j * 3.3, CBY - 5.55, 1.6)
    CW.append((c.x, c.y, c.z, 2.2 * S, 1.6 * S, (0, -1), 'rect'))
glazed('controlWindows', CW, M['jbBuilding'], depth=0.1 * S)
slab('controlPath', M['jbConcrete'], [(x * S, (y - CY0) * S) for x, y in ((CBX - 14.0, CBY + 6.0), (CBX + 14.0, CBY + 6.0), (CBX + 14.0, CBY - 9.0), (CBX - 14.0, CBY - 9.0))], G - 0.001, G + 0.2 * S)

# ------------------------------------------------------------------ visitors on the apron's edge and by the building
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(400):
    if rng.random() < 0.6:
        t = rng.uniform(math.pi * 1.1, math.pi * 1.9)
        r = rng.uniform(RT + 5.5, RT + 9.0)
        x, y = r * math.cos(t), r * math.sin(t)
    else:
        x, y = CBX + rng.uniform(-12.0, 12.0), CBY - rng.uniform(6.5, 8.5)
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, 0.2)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 14:
        break

R = Matrix.Rotation(math.radians(14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('jodrell-bank')
