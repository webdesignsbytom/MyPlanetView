# Kronborg in the high-quality look (hq.py), laid out in metres (its outworks drawn smaller, to fit):
# Hamlet's castle at Helsingør, its four Renaissance wings round the courtyard in pale sandstone under
# green copper roofs, the scrolled sandstone gables standing up from their eaves, the tall Trumpeters'
# Tower with its stacked lanterns, the two smaller spired towers and the squat Cannon Tower flying the
# Dannebrog; the castle on its star of grassy ramparts with their stone scarps and cannon on the
# bastions, in its moat, the bridge to the gate; the town's green to the south and west, the Øresund to
# the north and east with a three-masted ship under sail.
# Run: blender -b --factory-startup -P kronborg.py -- kronborg-1024.png 1024 kronborg.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1840)
M['kStone'] = material('kStone', '#d8cdb3', 0.7, vary='#cbbfa3', vary_scale=22, bump=0.07, bump_scale=200)
M['kStoneDark'] = material('kStoneDark', '#bfb397', 0.72, vary='#b1a588', vary_scale=22, bump=0.08, bump_scale=200)
M['kCopper'] = banded(material('kCopper', '#5c9d86', 0.5, vary='#6aab93', vary_scale=10, metallic=0.2), 'X', 300.0, strength=0.25)
M['kCopperY'] = banded(material('kCopperY', '#5c9d86', 0.5, vary='#6aab93', vary_scale=10, metallic=0.2), 'Y', 300.0, strength=0.25)
M['kCopperR'] = material('kCopperR', '#5c9d86', 0.48, vary='#6aab93', vary_scale=10, metallic=0.25)
M['scarp'] = masonry('kScarp', '#a49a88', '#827a6c', scale=90, rough=0.85, vary='#988e7c')
M['sound'] = material('oresund', '#2e6f9e', 0.07, vary='#3b82b0', vary_scale=3, bump=0.05, bump_scale=40, coat=0.8)
M['moat'] = material('kMoat', '#3f7a7a', 0.07, vary='#4a8686', vary_scale=4, coat=0.8)
M['court'] = masonry('kCourt', '#b8ae9c', '#978e7e', scale=150, rough=0.85, vary='#aca290')
M['cannon'] = material('kCannon', '#2f3133', 0.4, metallic=0.7)
M['sail'] = material('kSail', '#f3efe4', 0.7, sss=0.05)
M['hull'] = material('kHull', '#4a3424', 0.6, vary='#3e2b1d', vary_scale=40)
M['flagRed'] = material('dannebrog', '#c8102e', 0.6)
M['kShadow'] = material('kShadow', '#262b2e', 0.85)

S = 0.0215              # metres to the tile's units (the bastions and moat drawn tighter than they are)
Z0 = G + 0.004
YARD = 5.2              # the ramparts' top, where the castle stands
LAND = 2.4              # the land round the moat


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def prism(name, mat, pts, z0, z1):
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])
    return finish(name, bm, mat, smooth_sides=False)


BEFORE = set(bpy.data.objects)
WIN = []

# ------------------------------------------------------------------ the water: the whole base the Øresund, a strip of shore in front
bpy.data.objects['turf'].data.materials[0] = M['sound']
SHORE = -47.0
slab('shore', M['lawn'], [(-120.0 * S, (SHORE - 0.6) * S), (120.0 * S, (SHORE - 0.6) * S), (120.0 * S, -120.0 * S), (-120.0 * S, -120.0 * S)],
     Z0 - 0.006, Z0 + LAND * S, margin=0.03)
slab('quay', M['scarp'], [(-120.0 * S, (SHORE + 0.4) * S), (120.0 * S, (SHORE + 0.4) * S), (120.0 * S, (SHORE - 1.0) * S), (-120.0 * S, (SHORE - 1.0) * S)],
     Z0 - 0.006, Z0 + (LAND + 0.1) * S, margin=0.034)
slab('road', M['gravel'], rect(0.0, (SHORE - 14.0) * S, 7.0 * S, 26.0 * S), Z0 + LAND * S - 0.001, Z0 + (LAND + 0.06) * S, margin=0.034)

# ------------------------------------------------------------------ the star of ramparts: stone scarps from the water, grass on top
CORNER = [(34.0, 21.0), (40.0, 23.0), (44.0, 44.0), (23.0, 40.0), (21.0, 34.0)]
STAR = []
for q in range(4):
    c, s_ = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
    STAR += [(c * x - s_ * y, s_ * x + c * y) for x, y in CORNER]
prism('scarp', M['scarp'], STAR, -0.5, YARD)
prism('rampartTop', M['lawn'], [(x * 0.985, y * 0.985) for x, y in STAR], YARD - 0.05, YARD + 0.25)
# the grassy parapet along the ramparts' outer rim, open where the bridge comes in
bm = bmesh.new()
n = len(STAR)
for k in range(n):
    a, b = Vector(STAR[k]), Vector(STAR[(k + 1) % n])
    spans = [(0.0, 1.0)]
    if abs(a.y + 34.0) < 0.1 and abs(b.y + 34.0) < 0.1:
        spans = [(0.0, 0.405), (0.595, 1.0)]
    for t0, t1 in spans:
        secs = []
        for t in (t0, t1):
            c = a + (b - a) * t
            secs.append([bm.verts.new(P(c.x * f, c.y * f, YARD + z)) for f, z in ((0.985, 0.2), (0.975, 2.0), (0.93, 2.0), (0.9, 0.2))])
        add_prism(bm, secs[0], secs[1])
finish('parapet', bm, M['grass'], smooth_sides=False)
# cannon on the bastions' points
for q in range(4):
    for x, y in ((36.0, 33.0), (33.0, 36.0)):
        c, s_ = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
        cx, cy = c * x - s_ * y, s_ * x + c * y
        a = math.atan2(cy, cx)
        cylinder(f'cannon{q}{x:.0f}', M['cannon'], 0.35 * S, 4.0 * S, (0, 0, 0), segs=10, r2=0.25 * S,
                 matrix=Matrix.Translation(P(cx, cy, YARD + 2.3)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2 - 0.05, 4, 'Y'))
        box(f'carriage{q}{x:.0f}', M['wood'], P(cx, cy, YARD + 1.4), (2.0 * S, 1.6 * S, 1.2 * S), rot_z=a, bevel=0.0002)

# ------------------------------------------------------------------ the bridge from the shore to the gap in the south curtain
bm = bmesh.new()
sec = [(-3.0, 0.0), (3.0, 0.0), (3.0, 0.7), (-3.0, 0.7)]
v0 = [bm.verts.new(P(x, SHORE - 0.5, LAND - 0.5 + z)) for x, z in sec]
v1 = [bm.verts.new(P(x, -33.0, YARD - 0.4 + z)) for x, z in sec]
add_prism(bm, v0, v1)
finish('bridge', bm, M['wood'], smooth_sides=False)
for k in range(3):
    y = -36.5 - 3.6 * k
    z = LAND - 0.5 + (YARD - LAND + 0.1) * (y - SHORE + 0.5) / (SHORE - 0.5 + 33.0) * -1
    for x in (-2.6, 2.6):
        cylinder(f'bridgePost{k}{x:.0f}', M['trunk'], 0.35 * S, (z + 0.9) * S, P(x, y, -0.6), segs=8)
for x in (-2.9, 2.9):
    bar(f'rail{x:.0f}', M['wood'], P(x, SHORE - 0.5, LAND + 1.2), P(x, -33.0, YARD + 1.0), 0.25 * S)

# ------------------------------------------------------------------ the castle: four wings round the courtyard
CW, WD, WH = 26.0, 11.0, 15.5         # half the castle's width, a wing's depth, its walls' height
Z1 = YARD + 0.2
block('courtyard', M['court'], -CW + WD, CW - WD, -CW + WD, CW - WD, Z1 - 0.1, Z1 + 0.15, bevel=0)
GABLES = bmesh.new()


def scroll_gable(cx, cy, nrm, w, h):
    """A Dutch Renaissance gable: a stepped outline with curls at each step, a ball on top."""
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    steps = 3
    for k in range(steps):
        u0 = w / 2 - (w / 2 - 0.8) * k / steps
        u1 = w / 2 - (w / 2 - 0.8) * (k + 1) / steps
        z0 = h * k / steps
        z1 = h * (k + 1) / steps
        pts += [(u0, z0 + (z1 - z0) * 0.5), (u0 - 0.5, z0 + (z1 - z0) * 0.85), (u1, z1)]
    left = [(-u, z) for u, z in reversed(pts[2:])]
    outline = [(-w / 2, 0.0), (w / 2, 0.0)] + pts[2:] + [(0.0, h + 0.6)] + left
    n = Vector((nrm[0], nrm[1], 0))
    t = Vector((-n.y, n.x, 0))
    base = P(cx, cy, Z1 + WH)
    front = [GABLES.verts.new(base + t * u * S + Vector((0, 0, z * S)) + n * 0.3 * S) for u, z in outline]
    back = [GABLES.verts.new(base + t * u * S + Vector((0, 0, z * S)) - n * 2.4 * S) for u, z in outline]
    add_prism(GABLES, front, back)
    bmesh.ops.create_uvsphere(GABLES, u_segments=8, v_segments=6, radius=0.45 * S, matrix=Matrix.Translation(base + Vector((0, 0, (h + 1.0) * S)) + n * -0.9 * S))
    WIN.append(((base + n * 0.35 * S).x, (base + n * 0.35 * S).y, base.z + h * 0.25 * S, 1.2 * S, 2.2 * S, nrm, 'rect'))


for e, (nx, ny) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
    # each wing, built along its outer face
    # the north and south wings run the castle's whole width; the east and west fit between them
    if ny:
        x0, x1, y0, y1 = -CW, CW, *sorted((ny * CW, ny * (CW - WD)))
        block(f'wing{e}', M['kStone'], x0, x1, y0, y1, Z1 - 0.1, Z1 + WH)
        gable_roof(f'wingRoof{e}', M['kCopper'], x0 * S, x1 * S, (y0 - 0.6) * S, (y1 + 0.6) * S, Z0 + (Z1 + WH - 0.1) * S, 9.5 * S, over=0.0, along='x')
        block(f'cornice{e}', M['kStoneDark'], x0 - 0.4, x1 + 0.4, y0 - 0.4, y1 + 0.4, Z1 + WH - 0.9, Z1 + WH, bevel=0)
        block(f'plinth{e}', M['kStoneDark'], x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, Z1 - 0.1, Z1 + 1.2, bevel=0)
    else:
        x0, x1 = sorted((nx * CW, nx * (CW - WD)))
        y0, y1 = -CW + WD, CW - WD
        block(f'wing{e}', M['kStone'], x0, x1, y0, y1, Z1 - 0.1, Z1 + WH)
        gable_roof(f'wingRoof{e}', M['kCopperY'], (x0 - 0.6) * S, (x1 + 0.6) * S, (y0 - WD / 2) * S, (y1 + WD / 2) * S, Z0 + (Z1 + WH - 0.1) * S, 9.5 * S, over=0.0, along='y')
        block(f'cornice{e}', M['kStoneDark'], x0 - 0.4, x1 + 0.4, y0 + 0.4, y1 - 0.4, Z1 + WH - 0.9, Z1 + WH, bevel=0)
        block(f'plinth{e}', M['kStoneDark'], x0 - 0.3, x1 + 0.3, y0 + 0.3, y1 - 0.3, Z1 - 0.1, Z1 + 1.2, bevel=0)
    # three storeys of windows on the outer face and the courtyard's, the gables over them
    for side, d in ((1, CW + 0.03), (-1, CW - WD - 0.03)):
        for k in range(8 if ny else 5):
            u = (-CW + 6.5 + (2 * CW - 13.0) * k / 7) if ny else (-CW + WD + 2.5 + (2 * (CW - WD) - 5.0) * k / 4)
            for row, z in enumerate((2.0, 7.0, 11.6)):
                x, y = (u, ny * d) if ny else (nx * d, u)
                WIN.append((x * S, y * S, Z0 + (Z1 + z) * S, 1.5 * S, 2.6 * S, (nx * side, ny * side), 'rect'))
        for k in range(3):
            u = -12.0 + 12.0 * k
            x, y = (u, ny * d) if ny else (nx * d, u)
            if side > 0:
                scroll_gable(x, y, (nx, ny), 6.0, 7.0)
finish('gables', GABLES, M['kStone'], smooth_sides=False)
# the gatehouse's portal in the south wing, facing the bridge
block('portal', M['kStoneDark'], -3.4, 3.4, -CW - 0.8, -CW + 0.2, Z1, Z1 + 8.0)
WIN.append((0.0, (-CW - 0.85) * S, Z0 + Z1 * S, 3.4 * S, 5.6 * S, (0, -1), 'round'))


def lantern_spire(name, x, y, z, r, profile, lantern=None):
    """A copper spire of stacked lanterns and bulbs (radii and heights as shares of r), a gilt ball on
    top; `lantern` (z, radius, height as shares of r) cuts eight dark openings round its open stage."""
    lathe(name, M['kCopperR'], [(a * r * S, b * r * S) for a, b in profile], P(x, y, z), segs=16, smooth=False)
    top = z + profile[-1][1] * r
    lathe(name + 'Ball', M['gold'], [(0.0, 0.0), (0.35 * S, 0.3 * S), (0.4 * S, 0.7 * S), (0.0, 1.0 * S)], P(x, y, top - 0.2), segs=12, smooth=True)
    if lantern:
        lz, lr, lh = lantern
        specs = []
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            c = P(x + lr * r * 0.95 * math.cos(a), y + lr * r * 0.95 * math.sin(a), z + lz * r)
            specs.append((c.x, c.y, c.z, 0.22 * lr * r * S, lh * r * S, (math.cos(a), math.sin(a)), 'round'))
        windows(name + 'Openings', M['kShadow'], specs, depth=0.12 * r * S)


# ------------------------------------------------------------------ the towers
# the Trumpeters' Tower, tallest, at the south-west corner
TX, TY = -CW + 1.0, -CW + 1.0
block('trumpeters', M['kStone'], TX - 5.5, TX + 5.5, TY - 5.5, TY + 5.5, Z1 - 0.1, Z1 + 32.0)
block('trumpetersCornice', M['kStoneDark'], TX - 6.0, TX + 6.0, TY - 6.0, TY + 6.0, Z1 + 31.0, Z1 + 32.6, bevel=0)
for z in (20.0, 26.0):
    for nx, ny in ((0, -1), (-1, 0)):
        WIN.append(((TX + nx * 5.53) * S, (TY + ny * 5.53) * S, Z0 + (Z1 + z) * S, 1.6 * S, 3.0 * S, (nx, ny), 'round'))
lantern_spire('trumpetersSpire', TX, TY, Z1 + 32.5, 5.2, ((1.0, 0.0), (0.98, 0.2), (0.5, 0.75), (0.56, 0.95), (0.34, 1.3), (0.34, 2.05), (0.48, 2.15), (0.2, 2.75),
                                                         (0.25, 3.0), (0.14, 3.3), (0.14, 3.85), (0.21, 3.95), (0.05, 5.3), (0.0, 5.8)), lantern=(1.38, 0.34, 0.55))
# the smaller spired tower at the north-west corner
block('flagTower', M['kStone'], -CW - 4.0, -CW + 6.0, CW - 6.0, CW + 4.0, Z1 - 0.1, Z1 + 25.0)
block('flagTowerCornice', M['kStoneDark'], -CW - 4.5, -CW + 6.5, CW - 6.5, CW + 4.5, Z1 + 24.0, Z1 + 25.6, bevel=0)
lantern_spire('flagTowerSpire', -CW + 1.0, CW - 1.0, Z1 + 25.5, 5.0, ((1.0, 0.0), (0.95, 0.2), (0.48, 0.8), (0.54, 1.0), (0.3, 1.35), (0.3, 1.95), (0.42, 2.05), (0.17, 2.55),
                                                                (0.21, 2.75), (0.04, 3.9), (0.0, 4.3)), lantern=(1.4, 0.3, 0.45))
# the octagonal stair tower at the south-east corner
cylinder('stairTower', M['kStone'], 4.6 * S, 26.0 * S, P(CW - 1.0, -CW + 1.0, Z1 - 0.1), segs=8)
lathe('stairTowerCornice', M['kStoneDark'], [(5.0 * S, 0.0), (5.0 * S, 1.2 * S), (0.0, 1.2 * S)], P(CW - 1.0, -CW + 1.0, Z1 + 25.0), segs=8)
lantern_spire('stairTowerSpire', CW - 1.0, -CW + 1.0, Z1 + 26.0, 4.2, ((1.0, 0.0), (0.55, 0.8), (0.62, 1.0), (0.3, 1.4), (0.3, 1.9), (0.4, 2.0), (0.04, 3.7), (0.0, 4.0)), lantern=(1.45, 0.3, 0.4))
for k in range(3):
    a = -math.pi / 2 + (k - 1) * math.pi / 4
    WIN.append(((CW - 1.0 + 4.3 * math.cos(a)) * S, (-CW + 1.0 + 4.3 * math.sin(a)) * S, Z0 + (Z1 + 6.0 + 7.0 * k) * S, 1.2 * S, 2.4 * S, (math.cos(a), math.sin(a)), 'round'))
# the squat Cannon Tower at the north-east corner, flying the Dannebrog
block('cannonTower', M['kStoneDark'], CW - 9.0, CW + 5.0, CW - 9.0, CW + 5.0, Z1 - 0.1, Z1 + 21.0)
block('cannonTowerParapet', M['kStone'], CW - 9.6, CW + 5.6, CW - 9.6, CW + 5.6, Z1 + 21.0, Z1 + 22.8, bevel=0)
block('cannonTowerRoof', M['court'], CW - 8.6, CW + 4.6, CW - 8.6, CW + 4.6, Z1 + 21.5, Z1 + 22.2, bevel=0)
for nx, ny in ((1, 0), (0, 1), (-1, 0), (0, -1)):
    for u in (-4.0, 4.0):
        x, y = (CW - 2.0 + nx * 7.03 + (u if ny else 0), CW - 2.0 + ny * 7.03 + (u if nx else 0))
        WIN.append((x * S, y * S, Z0 + (Z1 + 14.0) * S, 1.4 * S, 2.4 * S, (nx, ny), 'round'))
cylinder('flagpole', M['white'], 0.15 * S, 12.0 * S, P(CW - 2.0, CW - 2.0, Z1 + 22.0), segs=8)
FX, FY_, FZ = CW - 2.0, CW - 2.0, Z1 + 30.0
block('flag', M['flagRed'], FX + 0.1, FX + 7.0, FY_ - 0.06, FY_ + 0.06, FZ, FZ + 4.4, bevel=0)
block('flagCrossV', M['white'], FX + 2.0, FX + 2.7, FY_ - 0.09, FY_ + 0.09, FZ, FZ + 4.4, bevel=0)
block('flagCrossH', M['white'], FX + 0.1, FX + 7.0, FY_ - 0.09, FY_ + 0.09, FZ + 1.85, FZ + 2.55, bevel=0)
glazed('windows', WIN, M['kStoneDark'], depth=0.3 * S)

# ------------------------------------------------------------------ a three-masted ship under sail on the Øresund
SX, SY, SA, SK = 55.0, 4.0, math.radians(-90), 0.6
ship = []
hull = [(-16.0, 0.0), (-14.0, -3.2), (12.0, -3.4), (17.0, 0.0), (12.0, 3.4), (-14.0, 3.2)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(Vector((x * S, y * S * 0.85, -0.6 * S))) for x, y in hull], [bm.verts.new(Vector((x * S * 1.04, y * S, 3.4 * S))) for x, y in hull])
ship.append(finish('shipHull', bm, M['hull'], smooth_sides=False))
ship.append(box('shipDeck', M['wood'], Vector((0, 0, 3.4 * S)), (26.0 * S, 5.6 * S, 0.3 * S), bevel=0))
ship.append(box('shipStern', M['hull'], Vector((-12.5 * S, 0, 5.0 * S)), (5.0 * S, 6.0 * S, 3.4 * S), bevel=0.0003))
for k, (mx, mh) in enumerate(((-7.0, 22.0), (2.0, 26.0), (10.0, 20.0))):
    ship.append(cylinder(f'mast{k}', M['wood'], 0.35 * S, mh * S, (mx * S, 0, 3.4 * S), segs=8, r2=0.22 * S))
    for j, (z, w, h) in enumerate(((7.0, 10.0, 5.0), (13.0, 8.0, 4.5), (18.5, 6.0, 3.0))):
        if z + h > mh:
            continue
        sail = bmesh.new()
        pts = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2 * 0.85, h), (-w / 2 * 0.85, h)]
        f = [sail.verts.new(Vector(((mx + 0.6) * S, u * S, (3.4 + z + v) * S))) for u, v in pts]
        b = [sail.verts.new(Vector(((mx + 1.4) * S, u * S * 0.98, (3.4 + z + v) * S))) for u, v in pts]
        add_prism(sail, f, b)
        ship.append(finish(f'sail{k}{j}', sail, M['sail'], smooth_sides=False))
    ship.append(box(f'pennant{k}', M['flagRed'], Vector(((mx - 1.2) * S, 0, (3.4 + mh - 0.6) * S)), (2.4 * S, 0.08 * S, 0.8 * S), bevel=0))
for ob in ship:
    ob.matrix_world = Matrix.Translation(P(SX, SY, 0.0)) @ Matrix.Rotation(SA, 4, 'Z') @ Matrix.Scale(SK, 4) @ ob.matrix_world

# ------------------------------------------------------------------ trees on the shore, people
for k, (x, y) in enumerate(((-36.0, -51.0), (-46.0, -52.0), (38.0, -51.0), (47.0, -53.0), (-28.0, -58.0), (29.0, -59.0))):
    if math.hypot(x * S, y * S) + 4.4 * S > PLINTH_R - 0.04:
        continue
    tree(f'tree{k}', x * S, y * S, h=11.0 * S, r=4.4 * S, mat='leaf', z=Z0 + LAND * S)
for k, (x, y, z) in enumerate(((-1.0, -40.0, 4.2), (1.2, -37.0, 4.6), (-1.5, -52.0, LAND + 0.06), (1.8, -57.0, LAND + 0.06), (-14.0, -52.0, LAND), (12.0, -54.0, LAND),
                               (-4.0, -8.0, Z1 + 0.2), (5.0, 4.0, Z1 + 0.2), (30.0, -30.0, YARD + 0.3), (-31.0, 30.0, YARD + 0.3), (34.0, 30.0, YARD + 0.3))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green')[k % 4], z=c.z, scale=1.4)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('kronborg')
