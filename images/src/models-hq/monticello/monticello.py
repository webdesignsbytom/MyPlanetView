# Monticello in the high-quality look (hq.py), laid out in metres (its wings drawn closer, to fit), as
# from the West Lawn: Thomas Jefferson's house of red brick, its tall white-framed sash windows with dark
# green louvred shutters, the white Doric entablature and balustrade round its low grey roof, the
# portico of four white columns under the pediment with its round window, and the octagonal dome behind
# with a round window in each face of its drum and the skylight on top; the L-shaped terraces over the
# dependencies running out from the house with their Chinese lattice railings, ending in the two little
# pavilions; the lawn's oval walk edged with flowers, the big trees, and visitors.
# Run: blender -b --factory-startup -P monticello.py -- monticello-1024.png 1024 monticello.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1501)
M['mBrick'] = material('mBrick', '#a5503a', 0.8, vary='#964732', vary_scale=24, bump=0.12, bump_scale=240)
M['mBrickDark'] = material('mBrickDark', '#8f4332', 0.8, vary='#833d2d', vary_scale=24, bump=0.12, bump_scale=240)
M['trim'] = material('mTrim', '#f4f1ea', 0.45, vary='#e9e5dc', vary_scale=14, bump=0.03)
M['tin'] = material('mTin', '#7f878c', 0.45, vary='#767e83', vary_scale=12, bump=0.04, metallic=0.25)
M['shutter'] = banded(material('mShutter', '#2d4a3a', 0.55, vary='#283f32', vary_scale=30), 'Z', 900.0, strength=0.3)
M['deck'] = banded(material('mDeck', '#9a7650', 0.7, vary='#8a6845', vary_scale=40), 'X', 700.0, strength=0.25)
M['walk'] = material('mWalk', '#d8c9a8', 0.9, vary='#c9b994', vary_scale=60, bump=0.25, bump_scale=600)
M['copperBeech'] = material('copperBeech', '#7a3b3a', 0.8, vary='#6a3132', vary_scale=14, bump=0.4, bump_scale=90)
M['poplar'] = material('poplar', '#5a9a3c', 0.8, vary='#4c8a33', vary_scale=14, bump=0.4, bump_scale=90)
FLOWERS = [M['red'], M['yellow'], M['white'], M['blossom'], material('mPurple', '#7b5aa8', 0.7)]

S = 0.036               # metres to the tile's units (the terraces and pavilions drawn closer in)
Z0 = G


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


def beam(bm, p0, p1, thick):
    """A thin square bar from p0 to p1 added to a bmesh (railings' lattice)."""
    d = p1 - p0
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((thick, thick, d.length, 1)))


BEFORE = set(bpy.data.objects)
WIN, SHUT = [], bmesh.new()


def window(x, y, z, w, h, nrm, shape='rect', shutters=True):
    """A white-framed sash window on a wall facing nrm, with its dark green shutters folded back."""
    c = P(x, y, 0)
    WIN.append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))
    if shutters:
        n = Vector((nrm[0], nrm[1], 0))
        t = Vector((-n.y, n.x, 0))
        for s in (-1, 1):
            q = P(x, y, z + h / 2) + t * s * (w / 2 + 0.42) * S + n * 0.1 * S
            cubes(SHUT, q, (0.62 * S, 0.12 * S, h * S), math.atan2(n.y, n.x) + math.pi / 2)


# ------------------------------------------------------------------ the house: the main block, its entablature, balustrade and roof
HX, HY0, HY1, HH = 16.5, -4.0, 14.0, 8.0
box('baseCourse', M['mBrickDark'], P(0.0, (HY0 + HY1) / 2, 0.5), ((2 * HX + 0.5) * S, (HY1 - HY0 + 0.5) * S, 1.0 * S), bevel=0)
box('house', M['mBrick'], P(0.0, (HY0 + HY1) / 2, (HH + 0.02) / 2 + 0.5), (2 * HX * S, (HY1 - HY0) * S, (HH - 0.5 + 0.02) * S), bevel=0.0005)
box('entablature', M['trim'], P(0.0, (HY0 + HY1) / 2, HH + 0.6), ((2 * HX + 0.6) * S, (HY1 - HY0 + 0.6) * S, 1.2 * S), bevel=0.0005)
box('cornice', M['trim'], P(0.0, (HY0 + HY1) / 2, HH + 1.25), ((2 * HX + 1.2) * S, (HY1 - HY0 + 1.2) * S, 0.3 * S), bevel=0.0004)
# the Doric frieze's triglyphs, a little proud of the entablature
TRI = bmesh.new()
for k in range(int(2 * HX / 1.6) + 1):
    x = -HX + 1.6 * k
    if abs(x) > 6.6:
        cubes(TRI, P(x, HY0 - 0.34, HH + 0.7), (0.4 * S, 0.1 * S, 0.7 * S))
for k in range(int((HY1 - HY0) / 1.6) + 1):
    y = HY0 + 1.6 * k
    for sx in (-1, 1):
        cubes(TRI, P(sx * (HX + 0.34), y, HH + 0.7), (0.1 * S, 0.4 * S, 0.7 * S))
finish('triglyphs', TRI, M['trim'], smooth_sides=False)
hip_roof('roof', M['tin'], 0.0, (HY0 + HY1) / 2 * S, Z0 + (HH + 1.35) * S, (2 * HX - 1.2) * S, (HY1 - HY0 - 1.2) * S, 3.2 * S, over=0.0)
# the white balustrade round the roof's edge: posts, rails and turned balusters
BAL = bmesh.new()
z = HH + 1.4
corners = [(-HX - 0.2, HY0 - 0.2), (HX + 0.2, HY0 - 0.2), (HX + 0.2, HY1 + 0.2), (-HX - 0.2, HY1 + 0.2)]
for a, b in zip(corners, corners[1:] + corners[:1]):
    pa, pb = P(a[0], a[1], z + 0.95), P(b[0], b[1], z + 0.95)
    beam(BAL, pa, pb, 0.2 * S)
    beam(BAL, P(a[0], a[1], z + 0.1), P(b[0], b[1], z + 0.1), 0.24 * S)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    for j in range(int(L / 0.42)):
        t = (j + 0.5) / int(L / 0.42)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        if abs(x) < 6.8 and y < HY0 + 0.5:
            continue
        bmesh.ops.create_cone(BAL, cap_ends=True, segments=6, radius1=0.09 * S, radius2=0.07 * S, depth=0.75 * S, matrix=Matrix.Translation(P(x, y, z + 0.5)))
    for j in range(int(L / 4.0) + 1):
        t = j / int(L / 4.0)
        cubes(BAL, P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z + 0.55), (0.32 * S, 0.32 * S, 1.1 * S))
finish('balustrade', BAL, M['trim'], smooth_sides=False)
# chimneys
for k, (x, y) in enumerate(((-10.5, 0.5), (10.5, 0.5), (-10.5, 9.5), (10.5, 9.5))):
    box(f'chimney{k}', M['mBrick'], P(x, y, HH + 3.0), (1.4 * S, 0.9 * S, 4.0 * S), bevel=0.0003)
    box(f'chimneyCap{k}', M['trim'], P(x, y, HH + 5.05), (1.6 * S, 1.1 * S, 0.2 * S), bevel=0.0002)

# the windows: tall sashes with the little half-windows of the upper floor over them, shutters folded back
for x in (-14.0, -10.5, 10.5, 14.0):
    window(x, HY0 - 0.02, 1.6, 1.6, 4.4, (0, -1))
    window(x, HY0 - 0.02, 6.6, 1.3, 1.0, (0, -1), shutters=False)
for sx in (-1, 1):
    for y in (-0.5, 4.5, 9.5):
        window(sx * (HX + 0.02), y, 1.6, 1.6, 4.4, (sx, 0))
        window(sx * (HX + 0.02), y, 6.6, 1.3, 1.0, (sx, 0), shutters=False)
# the west front's middle under the portico: the glass doors and two windows
window(0.0, HY0 - 0.02, 1.2, 2.4, 5.0, (0, -1), shutters=False)
for x in (-4.0, 4.0):
    window(x, HY0 - 0.02, 1.6, 1.5, 4.4, (0, -1))

# ------------------------------------------------------------------ the portico: four white Doric columns, the pediment with its round window
PY0 = HY0 - 9.5
box('porticoFloor', M['mBrickDark'], P(0.0, (PY0 + HY0) / 2, 0.6), (13.0 * S, (HY0 - PY0 + 0.4) * S, 1.2 * S), bevel=0)
box('porticoPaving', M['paving'], P(0.0, (PY0 + HY0) / 2 + 0.1, 1.25), (12.6 * S, (HY0 - PY0) * S, 0.12 * S), bevel=0)
for k in range(4):
    box(f'step{k}', M['trim'], P(0.0, PY0 - 0.4 - 0.55 * k, 0.9 - 0.3 * k), (8.0 * S, 0.6 * S, 0.3 * S), bevel=0.0002)
for k, x in enumerate((-5.4, -1.8, 1.8, 5.4)):
    column(f'column{k}', M['trim'], x * S, (PY0 + 0.6) * S, Z0 + 1.3 * S, (HH - 1.3) * S, 0.42 * S)
box('porticoEntablature', M['trim'], P(0.0, (PY0 + HY0) / 2, HH + 0.6), (12.8 * S, (HY0 - PY0 + 0.4) * S, 1.2 * S), bevel=0.0004)
box('porticoCornice', M['trim'], P(0.0, (PY0 + HY0) / 2, HH + 1.25), (13.4 * S, (HY0 - PY0 + 1.0) * S, 0.3 * S), bevel=0.0003)
gable_roof('pediment', M['trim'], -6.7 * S, 6.7 * S, (PY0 - 0.5) * S, (HY0 + 2.0) * S, Z0 + (HH + 1.38) * S, 3.4 * S, over=0.0, along='y')
gable_roof('porticoRoof', M['tin'], -6.9 * S, 6.9 * S, (PY0 - 0.1) * S, (HY0 + 2.0) * S, Z0 + (HH + 1.5) * S, 3.4 * S, over=0.0, along='y')
# the round window in the pediment
oc = Matrix.Translation(P(0.0, PY0 - 0.56, HH + 2.6)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
cylinder('pedimentOculusFrame', M['trim'], 0.85 * S, 0.12 * S, (0, 0, 0), segs=24, matrix=oc)
cylinder('pedimentOculus', M['window'], 0.62 * S, 0.16 * S, (0, 0, 0), segs=24, matrix=oc)

# ------------------------------------------------------------------ the dome: its octagonal brick drum with round windows, the grey dome, the skylight
DX, DY = 0.0, 2.2
DZ = HH + 1.4
lathe('domeDrum', M['mBrick'], [(6.0 * S, 0.0), (6.0 * S, 4.2 * S)], P(DX, DY, DZ), segs=8)
lathe('domeDrumCornice', M['trim'], [(6.15 * S, 0.0), (6.35 * S, 0.35 * S), (6.35 * S, 0.6 * S), (0.0, 0.6 * S)], P(DX, DY, DZ + 4.05), segs=8)
for j in range(8):
    a = 2 * math.pi * (j + 0.5) / 8
    n = Vector((math.cos(a), math.sin(a), 0))
    rot = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    centre = P(DX, DY, DZ + 2.4) + n * 5.55 * S
    cylinder(f'drumOculusFrame{j}', M['trim'], 0.9 * S, 0.14 * S, (0, 0, 0), segs=20, matrix=Matrix.Translation(centre) @ rot)
    cylinder(f'drumOculus{j}', M['window'], 0.65 * S, 0.2 * S, (0, 0, 0), segs=20, matrix=Matrix.Translation(centre) @ rot)
lathe('dome', M['tin'], [(r * S, z * S) for r, z in ((6.1, 0.0), (5.85, 1.1), (5.1, 2.3), (3.9, 3.3), (2.3, 3.9), (1.5, 4.05))], P(DX, DY, DZ + 4.6), segs=8)
cylinder('skylight', M['glass'], 1.45 * S, 0.7 * S, P(DX, DY, DZ + 8.6), segs=16)
lathe('skylightCap', M['trim'], [(1.6 * S, 0.0), (1.2 * S, 0.35 * S), (0.0, 0.5 * S)], P(DX, DY, DZ + 9.25), segs=16)

# ------------------------------------------------------------------ the L-shaped terraces over the dependencies, their railings, the pavilions
TW = 5.6
TXC, TY0 = 26.0, -18.0      # the terraces' long runs, and where they end
TH = 2.6
DECK, RAIL = bmesh.new(), bmesh.new()


def terrace(name, x0, y0, x1, y1):
    """A run of the terrace: brick walls with the dependencies' doors, the wooden deck, lattice railings."""
    box(name, M['mBrick'], P((x0 + x1) / 2, (y0 + y1) / 2, TH / 2), ((x1 - x0) * S, (y1 - y0) * S, (TH + 0.02) * S), bevel=0.0003)
    cubes(DECK, P((x0 + x1) / 2, (y0 + y1) / 2, TH + 0.1), ((x1 - x0 + 0.3) * S, (y1 - y0 + 0.3) * S, 0.2 * S))
    along_x = (x1 - x0) > (y1 - y0)
    for side in (0, 1):
        if along_x:
            a, b = Vector((x0, (y0, y1)[side])), Vector((x1, (y0, y1)[side]))
        else:
            a, b = Vector(((x0, x1)[side], y0)), Vector(((x0, x1)[side], y1))
        L = (b - a).length
        n = max(1, int(L / 2.0))
        z0, z1 = TH + 0.25, TH + 1.25
        beam(RAIL, P(a.x, a.y, z1), P(b.x, b.y, z1), 0.16 * S)
        beam(RAIL, P(a.x, a.y, z0), P(b.x, b.y, z0), 0.14 * S)
        for j in range(n + 1):
            q = a + (b - a) * (j / n)
            cubes(RAIL, P(q.x, q.y, (z0 + z1) / 2 + 0.05), (0.2 * S, 0.2 * S, 1.15 * S))
            if j < n:
                r_ = a + (b - a) * ((j + 1) / n)
                beam(RAIL, P(q.x, q.y, z0), P(r_.x, r_.y, z1), 0.08 * S)
                beam(RAIL, P(q.x, q.y, z1), P(r_.x, r_.y, z0), 0.08 * S)


for sx in (-1, 1):
    xs = sorted((sx * (HX - 0.3), sx * (TXC + TW / 2)))
    terrace(f'terraceA{sx}', xs[0], 5.0, xs[1], 5.0 + TW)
    xs = sorted((sx * (TXC - TW / 2), sx * (TXC + TW / 2)))
    terrace(f'terraceB{sx}', xs[0], TY0, xs[1], 5.0)
    # the dependencies' doors and windows on the terraces' outer walls
    for y in (-13.0, -6.0, 1.0):
        WIN.append((sx * (TXC + TW / 2 + 0.02) * S, y * S, Z0 + 0.4 * S, 1.1 * S, 1.9 * S, (sx, 0), 'rect'))
    for x in (20.0, 24.5):
        WIN.append((sx * x * S, (5.0 + TW + 0.02) * S, Z0 + 0.4 * S, 1.1 * S, 1.9 * S, (0, 1), 'rect'))
    # the pavilion at the terrace's end: two storeys of brick, white trim, a hipped roof
    px, py = sx * TXC, TY0 - 3.5
    box(f'pavilion{sx}', M['mBrick'], P(px, py, 3.0), (7.0 * S, 7.0 * S, 6.02 * S), bevel=0.0004)
    box(f'pavilionCornice{sx}', M['trim'], P(px, py, 6.2), (7.6 * S, 7.6 * S, 0.45 * S), bevel=0.0003)
    hip_roof(f'pavilionRoof{sx}', M['tin'], px * S, py * S, Z0 + 6.38 * S, 7.4 * S, 7.4 * S, 2.6 * S, over=0.0)
    box(f'pavilionChimney{sx}', M['mBrick'], P(px + sx * 1.5, py + 1.5, 8.0), (0.9 * S, 0.9 * S, 3.0 * S), bevel=0.0002)
    for nx, ny in ((0, -1), (-sx, 0)):
        for u in (-1.6, 1.6):
            wx, wy = (px + u, py - 3.52) if ny else (px - sx * 3.52, py + u)
            window(wx, wy, 0.6, 1.2, 2.2, (nx, ny))
            window(wx, wy, 3.6, 1.2, 1.8, (nx, ny))
finish('decks', DECK, M['deck'], smooth_sides=False)
finish('railings', RAIL, M['trim'], smooth_sides=False)
glazed('windows', WIN, M['trim'], depth=0.25 * S)
finish('shutters', SHUT, M['shutter'], smooth_sides=False)

# ------------------------------------------------------------------ the West Lawn: the walk to the oval, the oval walk and its flowers
OY, OX_R, OY_R = -24.5, 10.5, 5.6     # the oval walk
slab('walkToOval', M['walk'], rect(0.0, (PY0 - 2.6 + OY + OY_R) / 2 * S, 2.6 * S, (PY0 - 2.6 - OY - OY_R) * S), Z0 - 0.002, Z0 + 0.1 * S)
annulus('ovalWalk', M['walk'], 1.0, 0.84, Z0 - 0.002, Z0 + 0.1 * S, segs=96, matrix=Matrix.Translation(P(0.0, OY, 0)) @ Matrix.Diagonal((OX_R * S, OY_R * S, 1.0, 1.0)) @ Matrix.Translation((0, 0, -Z0)))
BEDS = [[] for _ in FLOWERS]
for j in range(140):
    a = 2 * math.pi * j / 140
    for rr in (OX_R + 0.9, OX_R + 1.8):
        x, y = rr * math.cos(a), OY + rr * OY_R / OX_R * math.sin(a)
        if abs(x) < 2.4 and y > OY:
            continue
        BEDS[rng.randrange(len(FLOWERS))].append((P(x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), 0.25).to_tuple(), rng.uniform(0.35, 0.55) * S, 0.8))
for k, blobs in enumerate(BEDS):
    blob_cloud(f'flowers{k}', FLOWERS[k], blobs, subdivisions=1)

# ------------------------------------------------------------------ the big trees behind and beside the house, never in front of it
for k, (x, y, h, r, mat) in enumerate(((-21.0, 18.0, 15.0, 6.5, 'copperBeech'), (19.0, 20.0, 16.0, 6.0, 'poplar'), (-5.0, 24.0, 13.0, 5.5, 'poplar'),
                                     (34.0, -3.0, 11.0, 4.6, 'leaf'), (-34.0, -7.0, 11.0, 4.6, 'poplar'), (8.0, 25.0, 12.0, 5.0, 'leafDark'))):
    tree(f'tree{k}', x * S, y * S, h=h * S, r=r * S, mat=mat)
for k, (x, y, z, shirt) in enumerate(((-2.0, -17.0, 0.0, 'red'), (2.0, -19.0, 0.0, 'blue'), (-8.0, -27.5, 0.0, 'yellow'), (8.0, -22.0, 0.0, 'green'),
                                      (3.5, -11.0, 1.3, 'white'), (-26.0, -8.0, TH + 0.2, 'red'), (26.5, -1.0, TH + 0.2, 'blue'), (-1.0, -31.0, 0.0, 'green'))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, shirt, z=c.z, scale=1.15)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('monticello')
