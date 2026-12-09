# Reims Cathedral in the high-quality look (hq.py), laid out in metres, from its parvis: the coronation
# cathedral's west front, its three deep portals under their pointed gables, the great rose, the gallery of
# kings stretched across the front, and the two square towers without spires, their tall open lancets and
# corner turrets; the long nave under its slate roof, the flying buttresses with the angels' tabernacles on
# their piers, the short transept and its rose windows, the apse ringed by its chapels and the little
# angel's spire on the roof; the Palais du Tau beside it, the town round the close, an equestrian statue on
# the parvis (Joan of Arc's), lime trees, and people.
# Run: blender -b --factory-startup -P reims.py -- reims-1024.png 1024 reims.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1211)
M['rStone'] = material('rStone', '#ddd5c4', 0.7, vary='#cec5b2', vary_scale=22, bump=0.08, bump_scale=180)
M['rShade'] = material('rStoneShade', '#c9bfac', 0.74, vary='#bbb19d', vary_scale=22, bump=0.1, bump_scale=180)
M['rSlate'] = banded(material('rSlate', '#4d5866', 0.55, vary='#45505d', vary_scale=14, bump=0.12, bump_scale=200), 'Y', 300.0, strength=0.25)
M['rSlateX'] = banded(material('rSlateX', '#4d5866', 0.55, vary='#45505d', vary_scale=14, bump=0.12, bump_scale=200), 'X', 300.0, strength=0.25)
M['rGlass'] = material('rGlass', '#33507e', 0.35, vary='#5b3f78', vary_scale=60)
M['rShadow'] = material('rShadow', '#47413a', 0.9)
M['rBronze'] = material('rBronze', '#5d5a4c', 0.4, vary='#4c5246', vary_scale=12, metallic=0.8)
M['parvis'] = masonry('reimsParvis', '#d6cfc0', '#b5ad9e', scale=120, rough=0.85, vary='#ccc4b4')
M['lime'] = material('reimsLime', '#6fa04a', 0.85, vary='#7cae55', vary_scale=14, bump=0.3, bump_scale=90)
WALLS = [material(f'rTown{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200) for k, c in enumerate(('#eadfca', '#dfcdac', '#f1e9d8', '#d9c6a8', '#e5d4ba'))]
ROOFS = [M['slate'], banded(material('rTile', '#9a5a40', 0.7, vary='#8a4f38', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25)]
bpy.data.objects['turf'].data.materials[0] = M['parvis']

S = 0.0175             # metres to the tile's units
Z0 = G + 0.004
YO = 1.5               # the cathedral's middle, set back from the tile's middle


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
WIN, DARK, PIN = [], [], bmesh.new()


def win(x, y, z, w, h, nrm, shape='pointed', dark=False):
    c = P(x, y, 0)
    (DARK if dark else WIN).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def pinnacle(x, y, z, r, h):
    """A stone pinnacle: a square shaft and its pointed top (all in one mesh)."""
    cubes(PIN, P(x, y, z + h * 0.25 - 0.1), (2 * r * S, 2 * r * S, (h * 0.5 + 0.2) * S))
    bmesh.ops.create_cone(PIN, cap_ends=True, segments=4, radius1=r * 1.3 * S, radius2=0.0, depth=h * 0.55 * S,
                          matrix=Matrix.Translation(P(x, y, z + h * 0.5 + h * 0.275)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


def gable(name, x0, x1, y_front, y_back, z0, rise, mat=None):
    """A pointed gable over a portal: a stone triangle as deep as the porch."""
    bm = bmesh.new()
    tri = [(x0, z0), (x1, z0), ((x0 + x1) / 2, z0 + rise)]
    add_prism(bm, [bm.verts.new(P(x, y_front, z)) for x, z in tri], [bm.verts.new(P(x, y_back, z)) for x, z in tri])
    return finish(name, bm, mat or M['rStone'], smooth_sides=False)


def rose(name, cx, cy, cz, radius, nrm, spokes=12):
    """A rose window on a wall facing nrm: blue glass, a stone ring, spokes and an inner ring."""
    n = Vector((nrm[0], nrm[1], 0))
    rot = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    base = Matrix.Translation(P(cx, cy, cz))
    cylinder(name + 'Glass', M['rGlass'], radius * S, 0.3 * S, (0, 0, 0), segs=48, matrix=base @ rot)
    annulus(name + 'Ring', M['rStone'], radius * 1.08 * S, radius * 0.94 * S, 0.0, 0.55 * S, segs=48, matrix=base @ rot)
    annulus(name + 'Inner', M['rStone'], radius * 0.3 * S, radius * 0.22 * S, 0.0, 0.55 * S, segs=32, matrix=base @ rot)
    bm = bmesh.new()
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        mid = (radius * 0.62) * S
        bmesh.ops.create_cube(bm, size=1.0, matrix=base @ rot @ Matrix.Translation((mid * math.cos(a), mid * math.sin(a), 0.25 * S)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((radius * 0.66 * S, 0.3 * S, 0.5 * S, 1)))
    for k in range(spokes):
        a = 2 * math.pi * (k + 0.5) / spokes
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=radius * 0.14 * S, radius2=radius * 0.14 * S, depth=0.5 * S,
                              matrix=base @ rot @ Matrix.Translation((radius * 0.78 * S * math.cos(a), radius * 0.78 * S * math.sin(a), 0.25 * S)))
    finish(name + 'Tracery', bm, M['rStone'], smooth_sides=False)


# ------------------------------------------------------------------ the nave, its aisles and clerestory, under the slate
FY = -62.0                  # the front's face
NY0, NY1 = FY + 12.0, 40.0  # the nave from the towers to the apse
NH, AH = 38.0, 17.0
TY0, TY1 = -6.0, 8.0        # the transept
block('nave', M['rStone'], -7.5, 7.5, NY0, NY1, 0.0, NH)
gable_roof('naveRoof', M['rSlate'], -8.1 * S, 8.1 * S, (NY0 + YO) * S, (NY1 + YO) * S, Z0 + (NH - 0.1) * S, 16.0 * S, over=0.0, along='y')
for sx in (-1, 1):
    for y0, y1 in ((NY0 + 0.5, TY0), (TY1, NY1)):
        block(f'aisle{sx}{y0:.0f}', M['rStone'], *sorted((sx * 7.4, sx * 16.0)), y0, y1, 0.0, AH)
        bm = bmesh.new()
        sec = [(sx * 16.4, AH - 0.2), (sx * 7.4, AH + 5.5), (sx * 7.4, AH - 0.2)]
        add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in sec], [bm.verts.new(P(x, y1, z)) for x, z in sec])
        finish(f'aisleRoof{sx}{y0:.0f}', bm, M['rSlate'], smooth_sides=False)
block('transept', M['rStone'], -30.0, 30.0, TY0, TY1, 0.0, NH)
gable_roof('transeptRoof', M['rSlateX'], -30.6 * S, 30.6 * S, (TY0 - 0.6 + YO) * S, (TY1 + 0.6 + YO) * S, Z0 + (NH - 0.1) * S, 16.0 * S, over=0.0, along='x')
for sx in (-1, 1):
    rose(f'transeptRose{sx}', sx * 30.1, (TY0 + TY1) / 2, 26.0, 5.0, (sx, 0))
    for k in range(3):
        win(sx * 30.05, TY0 + 3.0 + 4.0 * k, 0.0, 2.6, 9.0, (sx, 0), dark=k == 1)
    for yy in (TY0 - 6.0, TY1):
        block(f'transeptTower{sx}{yy:.0f}', M['rShade'], *sorted((sx * 25.0, sx * 31.0)), yy, yy + 6.0, 0.0, 46.0)
        win(sx * 31.05, yy + 3.0, 32.0, 1.8, 10.0, (sx, 0), dark=True)
        for cy in (yy, yy + 6.0):
            pinnacle(sx * 31.0, cy, 45.9, 0.6, 6.0)

# ------------------------------------------------------------------ the apse and its chapels, the angel's spire
cylinder('apse', M['rStone'], 7.5 * S, NH * S, P(0.0, NY1, 0.0), segs=24)
lathe('apseRoof', M['rSlate'], [(8.1 * S, 0.0), (0.0, 16.0 * S)], P(0.0, NY1, NH - 0.1), segs=24)
cylinder('ambulatory', M['rStone'], 16.0 * S, AH * S, P(0.0, NY1, 0.0), segs=32)
lathe('ambulatoryRoof', M['rSlate'], [(16.4 * S, 0.0), (7.4 * S, 5.5 * S)], P(0.0, NY1, AH - 0.2), segs=32)
for k in range(5):
    a = math.radians(20 + 35 * k)
    cx, cy = 17.5 * math.cos(a), NY1 + 17.5 * math.sin(a)
    cylinder(f'chapel{k}', M['rStone'], 4.2 * S, 13.0 * S, P(cx, cy, 0.0), segs=16)
    lathe(f'chapelRoof{k}', M['rSlate'], [(4.6 * S, 0.0), (0.0, 5.0 * S)], P(cx, cy, 12.9), segs=16)
    for j in (-1, 1):
        aa = a + j * 0.45
        win(cx + 4.25 * math.cos(aa), cy + 4.25 * math.sin(aa), 3.0, 1.4, 7.0, (math.cos(aa), math.sin(aa)))
lathe('angelSpire', M['rSlate'], [(1.0 * S, 0.0), (1.0 * S, 4.0 * S), (0.7 * S, 4.0 * S), (0.0, 11.0 * S)], P(0.0, NY1 - 6.0, NH + 13.0), segs=8)
lathe('angelSpireBall', M['gold'], [(0.0, 0.0), (0.5 * S, 0.5 * S), (0.0, 1.2 * S)], P(0.0, NY1 - 6.0, NH + 23.8), segs=8)

# ------------------------------------------------------------------ the flying buttresses and the angels' tabernacles on their piers
FLY = bmesh.new()


def flyer(x_pier, x_wall, y, z_pier, z_wall, thick=1.3):
    """A flying buttress's arch from a pier's top to the wall: a straight top and a curved underside."""
    top = [(x_pier, z_pier + 2.4), (x_wall, z_wall + 2.0)]
    under = [(x_pier + (x_wall - x_pier) * t, z_pier + (z_wall - z_pier) * t - 2.4 * math.sin(math.pi * t)) for t in [j / 8 for j in range(8, -1, -1)]]
    outline = top + under
    add_prism(FLY, [FLY.verts.new(P(u, y - thick / 2, z)) for u, z in outline], [FLY.verts.new(P(u, y + thick / 2, z)) for u, z in outline])


for sx in (-1, 1):
    for y in [NY0 + 4.0 + 7.0 * k for k in range(7)] + [TY1 + 4.0 + 7.0 * k for k in range(4)]:
        if y > TY0 - 2.0 and y < TY1 + 2.0:
            continue
        cubes(PIN, P(sx * 21.0, y, 15.0), (2.6 * S, 2.2 * S, 30.0 * S))
        block(f'tabernacle{sx}{y:.0f}', M['rShade'], sx * 21.0 - 1.6, sx * 21.0 + 1.6, y - 1.5, y + 1.5, 29.9, 35.0)
        win(sx * 21.0, y - 1.55, 30.6, 1.6, 3.6, (0, -1), dark=True)
        win(sx * (21.0 + 1.65), y, 30.6, 1.6, 3.6, (sx, 0), dark=True)
        pinnacle(sx * 21.0, y, 34.9, 1.2, 10.0)
        flyer(sx * 21.0, sx * 7.5, y, 24.0, 28.0)
        flyer(sx * 21.0, sx * 7.5, y, 30.5, 34.5)
        for dy in (-1.6, 1.6):
            win(sx * 7.55, y + 3.5 + dy, 21.0, 1.9, 12.0, (sx, 0))
            win(sx * 16.05, y + 3.5 + dy * 0.6, 3.5, 1.5, 9.0, (sx, 0))
        c = P(sx * 7.6, y + 3.5, 34.6)
        WIN.append((c.x, c.y, c.z - 1.3 * S, 2.6 * S, 2.6 * S, (sx, 0), 'round'))
for k in range(6):
    a = math.radians(10 + 32 * k)
    dx, dy = math.cos(a), math.sin(a)
    cubes(PIN, P(21.0 * dx, NY1 + 21.0 * dy, 15.0), (2.4 * S, 2.4 * S, 30.0 * S), a)
    pinnacle(21.0 * dx, NY1 + 21.0 * dy, 29.9, 1.1, 9.0)
    tmp = bmesh.new()
    for zp, zw in ((24.0, 28.0), (30.5, 34.5)):
        outline = [(21.0, zp + 2.4), (7.5, zw + 2.0)] + [(21.0 + (7.5 - 21.0) * t, zp + (zw - zp) * t - 2.0 * math.sin(math.pi * t)) for t in [j / 8 for j in range(8, -1, -1)]]
        m = Matrix.Translation(P(0.0, NY1, 0.0) - Vector((0, 0, Z0))) @ Matrix.Rotation(a, 4, 'Z')
        f = [tmp.verts.new(m @ Vector((u * S, -0.6 * S, Z0 + z * S))) for u, z in outline]
        b = [tmp.verts.new(m @ Vector((u * S, 0.6 * S, Z0 + z * S))) for u, z in outline]
        add_prism(tmp, f, b)
    finish(f'apseFlyers{k}', tmp, M['rStone'], smooth_sides=False)
    win(16.05 * math.cos(a + 0.28), NY1 + 16.05 * math.sin(a + 0.28), 3.0, 1.4, 8.0, (math.cos(a + 0.28), math.sin(a + 0.28)))
    win(7.55 * math.cos(a + 0.2), NY1 + 7.55 * math.sin(a + 0.2), 21.0, 1.6, 11.0, (math.cos(a + 0.2), math.sin(a + 0.2)))
finish('flyers', FLY, M['rStone'], smooth_sides=False)

# ------------------------------------------------------------------ the west front: portals and their gables, the rose, the gallery of kings
TX, TW_ = 17.5, 6.5       # the towers' middles and half widths
block('westFront', M['rStone'], -11.5, 11.5, FY, NY0 + 1.0, 0.0, 52.0)
for k, (x, w, h, rise) in enumerate(((0.0, 11.0, 16.0, 13.0), (-TX, 9.0, 13.0, 11.0), (TX, 9.0, 13.0, 11.0))):
    block(f'porch{k}', M['rShade'], x - w / 2, x + w / 2, FY - 7.0, FY + 0.5, 0.0, h)
    win(x, FY - 7.05, 0.0, w * 0.62, h * 0.78, (0, -1), dark=True)
    for u in (-w * 0.36, w * 0.36):
        win(x + u, FY - 7.05, 1.5, 0.9, 4.0, (0, -1), shape='round', dark=True)
    gable(f'portalGable{k}', x - w / 2 - 0.3, x + w / 2 + 0.3, FY - 7.2, FY - 1.0, h - 0.1, rise)
    win(x, FY - 7.25, h + rise * 0.22, w * 0.22, rise * 0.4, (0, -1), shape='pointed', dark=True)
    pinnacle(x, FY - 4.0, h + rise - 0.6, 0.35, 3.6)
for x in (-23.5, -11.5, 11.5, 23.5):            # the buttresses between the portals
    block(f'frontButtress{x:.0f}', M['rStone'], x - 1.6, x + 1.6, FY - 8.0, FY + 0.5, 0.0, 34.0)
    pinnacle(x, FY - 6.4, 33.9, 1.3, 11.0)
rose('westRose', 0.0, FY - 0.05, 38.0, 6.6, (0, -1))
win(0.0, FY - 0.05, 24.0, 7.0, 6.0, (0, -1))
for sx in (-1, 1):
    win(sx * 8.6, FY - 0.05, 26.0, 2.2, 18.0, (0, -1))
    for u in (-2.2, 2.2):
        win(sx * TX + u, FY - 0.05, 22.0, 2.4, 20.0, (0, -1), dark=True)
block('galleryKings', M['rShade'], -24.5, 24.5, FY - 1.2, FY + 1.0, 52.0, 60.0, bevel=0)
for k in range(15):
    x = -22.0 + 44.0 * k / 14
    win(x, FY - 1.25, 53.0, 1.6, 5.6, (0, -1), shape='pointed', dark=True)
    if k < 14:
        pinnacle(x + 1.57, FY - 0.6, 59.9, 0.3, 2.4)
gable('westGable', -9.0, 9.0, FY + 1.5, FY + 8.0, 59.9, 12.0)
win(0.0, FY + 1.45, 61.0, 3.0, 5.0, (0, -1), dark=True)

# ------------------------------------------------------------------ the two towers: tall open lancets and corner turrets, no spires
for sx in (-1, 1):
    tx = sx * TX
    block(f'tower{sx}', M['rStone'], tx - TW_, tx + TW_, FY, FY + 13.0, 0.0, 60.0)
    block(f'belfry{sx}', M['rStone'], tx - TW_ + 1.2, tx + TW_ - 1.2, FY + 1.2, FY + 11.8, 59.9, 84.0)
    for nx, ny in ((0, -1), (sx, 0), (-sx, 0), (0, 1)):
        for u in (-2.1, 2.1):
            x, y = (tx + nx * (TW_ - 1.15), FY + 6.5 + u) if nx else (tx + u, FY + 6.5 + ny * 5.35)
            win(x, y, 61.5, 2.4, 19.5, (nx, ny), dark=True)
    block(f'belfryCornice{sx}', M['rShade'], tx - TW_ + 0.8, tx + TW_ - 0.8, FY + 0.8, FY + 12.2, 83.9, 84.9, bevel=0)
    for cx in (tx - TW_ + 1.2, tx + TW_ - 1.2):
        for cy in (FY + 1.2, FY + 11.8):
            lathe(f'turret{sx}{cx:.0f}{cy:.0f}', M['rStone'], [(1.2 * S, 0.0), (1.2 * S, 25.0 * S), (1.45 * S, 25.0 * S), (1.45 * S, 25.8 * S),
                                                             (0.0, 32.0 * S)], P(cx, cy, 59.9), segs=8)
    for k in range(4):
        x = tx - TW_ + 2.6 + (2 * TW_ - 5.2) * k / 3
        pinnacle(x, FY + 0.9, 84.8, 0.35, 3.0)

finish('pinnacles', PIN, M['rStone'], smooth_sides=False)
glazed('windows', WIN, M['rStone'], glass=M['rGlass'], depth=0.35 * S)
windows('openings', M['rShadow'], DARK, depth=0.3 * S)

# ------------------------------------------------------------------ the Palais du Tau, the town round the close
WIN, DARK = [], []
block('palaisTau', M['rShade'], 34.0, 56.0, -44.0, -8.0, 0.0, 15.0)
gable_roof('palaisTauRoof', M['slate'], 33.6 * S, 56.4 * S, (-44.4 + YO) * S, (-7.6 + YO) * S, Z0 + 14.9 * S, 9.0 * S, over=0.0, along='y')
for k in range(6):
    win(33.95, -41.0 + 6.0 * k, 3.0, 1.8, 4.0, (-1, 0), shape='rect')
    win(33.95, -41.0 + 6.0 * k, 9.0, 1.8, 3.6, (-1, 0), shape='rect')
for k in range(3):
    win(38.0 + 7.0 * k, -44.05, 3.0, 2.0, 4.0, (0, -1), shape='rect')
    win(38.0 + 7.0 * k, -44.05, 9.0, 2.0, 3.6, (0, -1), shape='rect')
glazed('tauWindows', WIN, M['rShade'], glass=M['window'], depth=0.25 * S)
R_MAX = (PLINTH_R - 0.05) / S
FOOT = [(-32.0, 32.0, FY - 9.0, NY1 + 24.0), (32.0, 58.0, -46.0, -6.0)]
k = 0
for ring_r, step in ((75.0, 9.4),):
    n = int(2 * math.pi * ring_r / step)
    for j in range(n):
        a = 2 * math.pi * j / n
        x, y = ring_r * math.cos(a), ring_r * math.sin(a) - YO
        if y < -50.0 and abs(x) < 55.0:            # the parvis before the front stays open
            continue
        if any(x0 - 6.0 < x < x1 + 6.0 and y0 - 6.0 < y < y1 + 6.0 for x0, x1, y0, y1 in FOOT):
            continue
        w, d, h = rng.uniform(7.0, 9.0), rng.uniform(9.0, 11.0), rng.uniform(9.0, 13.0)
        if math.hypot(x, y + YO) + math.hypot(w, d) / 2 > R_MAX:
            continue
        mat, roof = WALLS[k % len(WALLS)], ROOFS[(k // 2) % 2]
        bm = bmesh.new()
        cubes(bm, Vector((0, 0, Z0 + h / 2 * S)), (w * S, d * S, h * S))
        house = finish(f'house{k}', bm, mat, smooth_sides=False)
        rf = gable_roof(f'houseRoof{k}', roof, -w / 2 * S, w / 2 * S, -d / 2 * S, d / 2 * S, Z0 + (h - 0.05) * S, rng.uniform(5.0, 7.0) * S, over=0.3 * S, along='x')
        wins = []
        for row in range(int(h / 3.2)):
            for u in (-w * 0.25, w * 0.25):
                wins.append((u * S, (-d / 2 - 0.02) * S, Z0 + (1.0 + 3.2 * row) * S, 1.0 * S, 1.7 * S, (0, -1), 'rect'))
        gw = windows(f'houseWin{k}', M['window'], wins, depth=0.25 * S)
        m = Matrix.Translation(P(x, y, 0) - Vector((0, 0, Z0))) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
        for ob in (house, rf, gw):
            ob.matrix_world = m
        k += 1
for sx in (-1, 1):
    slab(f'lawn{sx}', M['lawn'], rect(sx * 44.0 * S, (34.0 + YO) * S, 16.0 * S, 40.0 * S), Z0 - 0.002, Z0 + 0.2 * S)
for j, (x, y) in enumerate(((-44.0, 26.0), (-46.0, 44.0), (-40.0, 58.0), (40.0, 18.0), (46.0, 36.0), (-44.0, -16.0), (-48.0, -34.0))):
    cylinder(f'limeTrunk{j}', M['trunk'], 0.4 * S, 5.0 * S, P(x, y, 0.0), segs=8)
    blob_cloud(f'lime{j}', M['lime'], [(P(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0), 7.5 + rng.uniform(-1.0, 1.5)).to_tuple(), rng.uniform(2.6, 3.4) * S, 1.0) for _ in range(6)])
# Joan of Arc on her horse, on the parvis (a sourced equestrian statue standing in)
block('joanPedestal', M['rShade'], -40.0, -32.0, -71.0, -65.0, 0.0, 6.0)
block('joanPedestalCap', M['rStone'], -40.5, -31.5, -71.5, -64.5, 6.0, 6.8)
joan = import_model('equestrian-napoleon', 'joanSource')
if joan is not None:
    stand_sourced(joan, cut=0.02, turn=-90.0, height=9.0 * S, z=Z0 + 6.8 * S, mat=M['rBronze'], report=False)
    joan.data.transform(Matrix.Translation(P(-36.0, -68.0, 0) - Vector((0, 0, Z0))))
for j in range(22):
    while True:
        x, y = rng.uniform(-40.0, 40.0), rng.uniform(-80.0, -71.0)
        if math.hypot(x, y + YO) < R_MAX - 3.0 and not (-42.0 < x < -30.0 and y > -73.0):
            break
    c = P(x, y, 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[j % 5], z=c.z, scale=1.4)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('reims')
