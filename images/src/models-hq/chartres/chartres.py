# Chartres Cathedral in the high-quality look (hq.py), laid out in metres, from its parvis: the west
# front between its two mismatched towers, the plain Romanesque spire to the south (right) and the lacy
# Flamboyant one to the north (left), the Royal Portal's three doorways under its three lancets and the
# great rose window, the gallery of kings and the gable; the long nave and its aisles under the green
# copper roofs, the flying buttresses marching along it, the north transept with its rose, its porch of
# three bays and the stumps of its towers, the choir's apse ringed by its chapels; the old town's houses
# round the close, lime trees, and people.
# Run: blender -b --factory-startup -P chartres.py -- chartres-1024.png 1024 chartres.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1730)
M['cStone'] = material('cStone', '#cdc3b1', 0.72, vary='#bfb5a3', vary_scale=22, bump=0.08, bump_scale=180)
M['cStoneOld'] = material('cStoneOld', '#b3ab9d', 0.75, vary='#a39b8d', vary_scale=22, bump=0.1, bump_scale=180)
M['cCopper'] = banded(material('cCopper', '#5f9e86', 0.5, vary='#6dab92', vary_scale=10, metallic=0.2), 'X', 260.0, strength=0.25)
M['cCopperY'] = banded(material('cCopperY', '#5f9e86', 0.5, vary='#6dab92', vary_scale=10, metallic=0.2), 'Y', 260.0, strength=0.25)
M['cGlass'] = material('cGlass', '#34507e', 0.35, vary='#5b3f78', vary_scale=60)
M['cShadow'] = material('cShadow', '#4a443d', 0.9)
M['cLouvre'] = banded(material('cLouvre', '#5b5148', 0.8), 'Z', 600.0, strength=0.4)
M['spireLace'] = banded(material('spireLace', '#b9b1a3', 0.75, vary='#a9a193', vary_scale=22, bump=0.12, bump_scale=200), 'Z', 300.0, strength=0.45)
M['close'] = masonry('chartresClose', '#bcb4a6', '#9d958a', scale=150, rough=0.85, vary='#b1a99b')
M['lime'] = material('chartresLime', '#6fa04a', 0.85, vary='#7cae55', vary_scale=14, bump=0.3, bump_scale=90)
WALLS = [material(f'townWall{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200) for k, c in enumerate(('#e8dcc4', '#ddcba8', '#efe6d4', '#d8c4a6', '#e6d3b8'))]
ROOFS = [M['slate'], banded(material('townTile', '#9a5a40', 0.7, vary='#8a4f38', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25)]
bpy.data.objects['turf'].data.materials[0] = M['close']

S = 0.018              # metres to the tile's units
Z0 = G + 0.004
YO = 2.0                # the cathedral's middle, set back from the tile's middle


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
    """A little stone pinnacle: a square shaft and its pointed top (all in one mesh)."""
    cubes(PIN, P(x, y, z + h * 0.25), (2 * r * S, 2 * r * S, h * 0.5 * S), math.pi / 4 * 0)
    bmesh.ops.create_cone(PIN, cap_ends=True, segments=4, radius1=r * 1.3 * S, radius2=0.0, depth=h * 0.55 * S,
                          matrix=Matrix.Translation(P(x, y, z + h * 0.5 + h * 0.275)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


def rose(name, cx, cy, cz, radius, nrm, spokes=12):
    """A rose window on a wall facing nrm (a unit axis): blue glass, a stone ring, spokes and an inner ring."""
    n = Vector((nrm[0], nrm[1], 0))
    rot = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    base = Matrix.Translation(P(cx, cy, cz))
    cylinder(name + 'Glass', M['cGlass'], radius * S, 0.3 * S, (0, 0, 0), segs=48, matrix=base @ rot)
    annulus(name + 'Ring', M['cStone'], radius * 1.08 * S, radius * 0.94 * S, 0.0, 0.55 * S, segs=48, matrix=base @ rot)
    annulus(name + 'Inner', M['cStone'], radius * 0.3 * S, radius * 0.22 * S, 0.0, 0.55 * S, segs=32, matrix=base @ rot)
    bm = bmesh.new()
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        mid = (radius * 0.62) * S
        bmesh.ops.create_cube(bm, size=1.0, matrix=base @ rot @ Matrix.Translation((mid * math.cos(a), mid * math.sin(a), 0.25 * S)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((radius * 0.66 * S, 0.3 * S, 0.5 * S, 1)))
    for k in range(spokes):
        a = 2 * math.pi * (k + 0.5) / spokes
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=radius * 0.14 * S, radius2=radius * 0.14 * S, depth=0.5 * S,
                              matrix=base @ rot @ Matrix.Translation((radius * 0.78 * S * math.cos(a), radius * 0.78 * S * math.sin(a), 0.25 * S)))
    finish(name + 'Tracery', bm, M['cStone'], smooth_sides=False)


# ------------------------------------------------------------------ the nave, its aisles and clerestory, under the green copper
NY0, NY1 = -44.0, 40.0      # the nave from the towers to the apse
NH, AH = 37.0, 15.0         # the nave's walls and the aisles'
TY0, TY1 = -2.0, 12.0       # the transept
block('nave', M['cStone'], -8.0, 8.0, NY0, NY1, 0.0, NH)
gable_roof('naveRoof', M['cCopperY'], -8.6 * S, 8.6 * S, (NY0 + YO) * S, (NY1 + YO) * S, Z0 + (NH - 0.1) * S, 15.0 * S, over=0.0, along='y')
for sx in (-1, 1):
    for y0, y1 in ((NY0 + 0.5, TY0), (TY1, NY1)):
        block(f'aisle{sx}{y0:.0f}', M['cStone'], *sorted((sx * 7.9, sx * 16.0)), y0, y1, 0.0, AH)
        bm = bmesh.new()
        sec = [(sx * 16.4, AH - 0.2), (sx * 7.9, AH + 5.2), (sx * 7.9, AH - 0.2)]
        add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in sec], [bm.verts.new(P(x, y1, z)) for x, z in sec])
        finish(f'aisleRoof{sx}{y0:.0f}', bm, M['cCopperY'], smooth_sides=False)
# the transept across, its roof, and its north front
block('transept', M['cStone'], -32.0, 32.0, TY0, TY1, 0.0, NH)
gable_roof('transeptRoof', M['cCopper'], -32.6 * S, 32.6 * S, (TY0 - 0.6 + YO) * S, (TY1 + 0.6 + YO) * S, Z0 + (NH - 0.1) * S, 15.0 * S, over=0.0, along='x')
for sx in (-1, 1):
    rose(f'transeptRose{sx}', sx * 32.1, (TY0 + TY1) / 2, 25.0, 5.3, (sx, 0))
    for k in range(5):
        win(sx * 32.05, TY0 + 2.0 + 2.5 * k, 9.0, 1.6, 9.5, (sx, 0))
    # the unfinished towers flanking it
    for yy in (TY0 - 6.0, TY1):
        block(f'transeptTower{sx}{yy:.0f}', M['cStoneOld'], *sorted((sx * 26.0, sx * 33.0)), yy, yy + 6.0, 0.0, 41.0)
        win(sx * 33.05, yy + 3.0, 28.0, 1.8, 9.0, (sx, 0), dark=True)
    # the porch of three bays before the north (and south) front
    block(f'porch{sx}', M['cStone'], *sorted((sx * 32.0, sx * 39.0)), TY0 - 1.0, TY1 + 1.0, 0.0, 13.0)
    for k, yy in enumerate((TY0 + 1.6, (TY0 + TY1) / 2, TY1 - 1.6)):
        win(sx * 39.05, yy, 0.0, 3.6, 10.0, (sx, 0), dark=True)
        bm = bmesh.new()
        tri = [(yy - 2.4, 13.0), (yy + 2.4, 13.0), (yy, 17.5)]
        add_prism(bm, [bm.verts.new(P(sx * 39.2, y, z)) for y, z in tri], [bm.verts.new(P(sx * 37.0, y, z)) for y, z in tri])
        finish(f'porchGable{sx}{k}', bm, M['cStone'], smooth_sides=False)
    gable_roof(f'porchRoof{sx}', M['cCopper'], *sorted((sx * 32.0 * S, sx * 38.6 * S)), (TY0 - 1.2 + YO) * S, (TY1 + 1.2 + YO) * S, Z0 + 12.9 * S, 3.0 * S, over=0.0, along='x')

# ------------------------------------------------------------------ the apse, its ambulatory and the radiating chapels
cylinder('apse', M['cStone'], 8.0 * S, NH * S, P(0.0, NY1, 0.0), segs=24)
lathe('apseRoof', M['cCopper'], [(8.6 * S, 0.0), (0.0, 15.0 * S)], P(0.0, NY1, NH - 0.1), segs=24)
cylinder('ambulatory', M['cStone'], 16.0 * S, AH * S, P(0.0, NY1, 0.0), segs=32)
lathe('ambulatoryRoof', M['cCopper'], [(16.4 * S, 0.0), (8.0 * S, 5.2 * S)], P(0.0, NY1, AH - 0.2), segs=32)
for k in range(5):
    a = math.radians(20 + 35 * k)
    cx, cy = 17.5 * math.cos(a), NY1 + 17.5 * math.sin(a)
    cylinder(f'chapel{k}', M['cStone'], 4.2 * S, 12.0 * S, P(cx, cy, 0.0), segs=16)
    lathe(f'chapelRoof{k}', M['cCopper'], [(4.6 * S, 0.0), (0.0, 4.5 * S)], P(cx, cy, 11.9), segs=16)
    for j in (-1, 1):
        aa = a + j * 0.45
        win(cx + 4.25 * math.cos(aa), cy + 4.25 * math.sin(aa), 3.0, 1.4, 6.5, (math.cos(aa), math.sin(aa)))

# ------------------------------------------------------------------ the flying buttresses along the nave and round the apse
FLY = bmesh.new()


def flyer(x_pier, x_wall, y, z_pier, z_wall, along='x', thick=1.3):
    """A flying buttress's arch from a pier's top to the wall: a straight top and a curved underside."""
    top0, top1 = (x_pier, z_pier + 2.4), (x_wall, z_wall + 2.0)
    under = []
    for k in range(9):
        t = k / 8
        u = x_pier + (x_wall - x_pier) * t
        z = z_pier + (z_wall - z_pier) * t - 3.2 * math.sin(math.pi * t) * 0.6 + 0.0
        under.append((u, z + 3.2 * (1 - (1 - t) ** 2) * 0.0))
    outline = [top0, top1] + list(reversed(under))
    front = [FLY.verts.new(P(u, y - thick / 2, z) if along == 'x' else P(y - thick / 2, u, z)) for u, z in outline]
    back = [FLY.verts.new(P(u, y + thick / 2, z) if along == 'x' else P(y + thick / 2, u, z)) for u, z in outline]
    add_prism(FLY, front, back)


for sx in (-1, 1):
    for y in [NY0 + 4.0 + 7.0 * k for k in range(6)] + [TY1 + 4.0 + 7.0 * k for k in range(4)]:
        cubes(PIN, P(sx * 20.0, y, 14.0), (2.6 * S, 2.2 * S, 28.0 * S))
        pinnacle(sx * 20.0, y, 28.0, 1.1, 7.0)
        flyer(sx * 20.0, sx * 8.0, y, 22.0, 26.0)
        flyer(sx * 20.0, sx * 8.0, y, 28.5, 32.5)
        # the clerestory's paired lancets and little rose between the buttresses, and the aisle's windows
        for dy in (-1.6, 1.6):
            win(sx * 8.05, y + 3.5 + dy, 21.0, 1.9, 10.5, (sx, 0))
            win(sx * 16.05, y + 3.5 + dy * 0.6, 3.5, 1.5, 8.0, (sx, 0))
        c = P(sx * 8.1, y + 3.5, 33.6)
        WIN.append((c.x, c.y, c.z - 1.3 * S, 2.6 * S, 2.6 * S, (sx, 0), 'round'))
for k in range(6):
    a = math.radians(10 + 32 * k)
    dx, dy = math.cos(a), math.sin(a)
    cubes(PIN, P(21.0 * dx, NY1 + 21.0 * dy, 14.0), (2.4 * S, 2.4 * S, 28.0 * S), a)
    pinnacle(21.0 * dx, NY1 + 21.0 * dy, 28.0, 1.0, 6.5)
    # a radial flyer: built along x, then laid round the apse
    tmp = bmesh.new()
    FLY_ = FLY
    for zp, zw in ((22.0, 26.0), (28.5, 32.5)):
        outline = [(21.0, zp + 2.4), (8.0, zw + 2.0)] + [(21.0 + (8.0 - 21.0) * t, zp + (zw - zp) * t - 1.9 * math.sin(math.pi * t)) for t in [j / 8 for j in range(8, -1, -1)]]
        m = Matrix.Translation(P(0.0, NY1, 0.0) - Vector((0, 0, Z0))) @ Matrix.Rotation(a, 4, 'Z')
        f = [tmp.verts.new(m @ Vector((u * S, -0.6 * S, Z0 + z * S))) for u, z in outline]
        b = [tmp.verts.new(m @ Vector((u * S, 0.6 * S, Z0 + z * S))) for u, z in outline]
        add_prism(tmp, f, b)
    finish(f'apseFlyers{k}', tmp, M['cStone'], smooth_sides=False)
    win(16.05 * math.cos(a + 0.28), NY1 + 16.05 * math.sin(a + 0.28), 3.0, 1.4, 7.5, (math.cos(a + 0.28), math.sin(a + 0.28)))
    win(8.05 * math.cos(a + 0.2), NY1 + 8.05 * math.sin(a + 0.2), 21.0, 1.6, 10.0, (math.cos(a + 0.2), math.sin(a + 0.2)))
finish('flyers', FLY, M['cStone'], smooth_sides=False)

# ------------------------------------------------------------------ the west front: the Royal Portal, the lancets, the rose, the kings, the gable
FY = -60.0                  # the front's face
block('westFront', M['cStone'], -7.6, 7.6, FY, NY0 + 1.0, 0.0, 46.0)
for k, x in enumerate((-4.6, 0.0, 4.6)):
    win(x, FY - 0.05, 0.0, 3.4 if k == 1 else 2.8, 9.5 if k == 1 else 8.0, (0, -1), dark=True)
    win(x, FY - 0.05, 12.0, 2.2, 10.0, (0, -1))
block('portalBand', M['cStoneOld'], -7.4, 7.4, FY - 0.6, FY, 10.4, 11.4, bevel=0)
rose('westRose', 0.0, FY - 0.05, 29.0, 6.7, (0, -1))
block('galleryKings', M['cStoneOld'], -7.6, 7.6, FY - 0.6, FY, 37.0, 40.0, bevel=0)
for k in range(9):
    win(-6.6 + 1.65 * k, FY - 0.62, 37.4, 1.0, 2.3, (0, -1), shape='round', dark=True)
bm = bmesh.new()
tri = [(-7.6, 46.0), (7.6, 46.0), (0.0, 55.0)]
add_prism(bm, [bm.verts.new(P(x, FY, z)) for x, z in tri], [bm.verts.new(P(x, NY0 + 1.0, z)) for x, z in tri])
finish('westGable', bm, M['cStone'], smooth_sides=False)
win(0.0, FY - 0.05, 46.6, 1.6, 4.5, (0, -1), dark=True)

# ------------------------------------------------------------------ the two towers: the plain old spire (south, right) and the lacy new one (north, left)
TW = 16.0
for sx in (-1, 1):
    tx, ty = sx * 15.6, FY + TW / 2
    block(f'tower{sx}', M['cStoneOld'] if sx > 0 else M['cStone'], tx - TW / 2, tx + TW / 2, FY, FY + TW, 0.0, 46.0)
    # buttresses stepping in at the corners
    for cx in (tx - TW / 2, tx + TW / 2):
        for k, (z1, w) in enumerate(((14.0, 3.2), (28.0, 2.6), (42.0, 2.0))):
            block(f'towerButtress{sx}{cx:.0f}{k}', M['cStoneOld'], cx - w / 2, cx + w / 2, FY - w + 0.2, FY + 0.4, 0.0, z1)
    # the belfry's tall louvred openings, and the windows below
    for nx, ny in ((0, -1), (sx, 0)):
        for u in (-3.2, 3.2):
            x, y = (tx + u, FY - 0.05) if ny else (tx + sx * (TW / 2 + 0.05), ty + u)
            win(x, y, 33.0, 2.6, 11.0, (nx, ny), dark=True)
            win(x, y, 16.0, 1.6, 7.0, (nx, ny))
block('northStage', M['cStone'], -15.6 - 6.5, -15.6 + 6.5, FY + TW / 2 - 6.5, FY + TW / 2 + 6.5, 45.9, 47.0)
# the south spire: a plain octagon of stone, its corner turrets and its dormers
sx_, sy_ = 15.6, FY + TW / 2
lathe('southSpire', M['cStoneOld'], [(r * S, z * S) for r, z in ((7.4, 0.0), (7.1, 4.0), (5.4, 20.0), (3.0, 38.0), (0.9, 54.0), (0.0, 58.0))], P(sx_, sy_, 46.0), segs=8, matrix=None)
for j in range(4):
    a = math.pi / 4 + j * math.pi / 2
    x, y = sx_ + 6.6 * math.cos(a), sy_ + 6.6 * math.sin(a)
    cylinder(f'southTurret{j}', M['cStoneOld'], 1.3 * S, 6.0 * S, P(x, y, 46.0), segs=8)
    lathe(f'southTurretTop{j}', M['cStoneOld'], [(1.5 * S, 0.0), (0.0, 6.0 * S)], P(x, y, 52.0), segs=8)
for j in range(4):
    a = j * math.pi / 2
    x, y = sx_ + 6.4 * math.cos(a), sy_ + 6.4 * math.sin(a)
    rot = a
    lucarne = bmesh.new()
    outline = [(-1.4, 0.0), (1.4, 0.0), (1.4, 4.0), (0.0, 6.4), (-1.4, 4.0)]
    m = Matrix.Translation(P(x, y, 49.0) - Vector((0, 0, Z0))) @ Matrix.Rotation(rot - math.pi / 2, 4, 'Z')
    add_prism(lucarne, [lucarne.verts.new(m @ Vector((u * S, -1.2 * S, Z0 + z * S))) for u, z in outline], [lucarne.verts.new(m @ Vector((u * S, 1.4 * S, Z0 + z * S))) for u, z in outline])
    finish(f'southDormer{j}', lucarne, M['cStoneOld'], smooth_sides=False)
    win(x + 1.25 * math.cos(a), y + 1.25 * math.sin(a), 49.6, 1.2, 3.6, (math.cos(a), math.sin(a)), dark=True)
lathe('southCross', M['iron'], [(0.3 * S, 0.0), (0.0, 3.0 * S)], P(sx_, sy_, 104.0), segs=6)
# the north spire: a Flamboyant lantern of two stages ringed by pinnacles, then the open-work spire
nx_, ny_ = -15.6, FY + TW / 2
lathe('northLantern1', M['spireLace'], [(6.2 * S, 0.0), (6.2 * S, 13.0 * S)], P(nx_, ny_, 47.0), segs=8, matrix=None)
lathe('northGallery1', M['cStone'], [(7.0 * S, 0.0), (7.0 * S, 1.0 * S), (0.0, 1.0 * S)], P(nx_, ny_, 59.5), segs=8)
lathe('northLantern2', M['spireLace'], [(4.8 * S, 0.0), (4.8 * S, 11.0 * S)], P(nx_, ny_, 60.5), segs=8)
lathe('northGallery2', M['cStone'], [(5.6 * S, 0.0), (5.6 * S, 0.9 * S), (0.0, 0.9 * S)], P(nx_, ny_, 71.3), segs=8)
lathe('northSpire', M['spireLace'], [(r * S, z * S) for r, z in ((4.6, 0.0), (3.6, 12.0), (2.2, 25.0), (0.8, 37.0), (0.0, 41.0))], P(nx_, ny_, 72.2), segs=8)
for j in range(8):
    a = 2 * math.pi * j / 8
    win(nx_ + 6.0 * math.cos(a + math.pi / 8), ny_ + 6.0 * math.sin(a + math.pi / 8), 49.0, 1.6, 8.5, (math.cos(a + math.pi / 8), math.sin(a + math.pi / 8)), dark=True)
    win(nx_ + 4.65 * math.cos(a + math.pi / 8), ny_ + 4.65 * math.sin(a + math.pi / 8), 62.5, 1.3, 6.5, (math.cos(a + math.pi / 8), math.sin(a + math.pi / 8)), dark=True)
    pinnacle(nx_ + 7.4 * math.cos(a), ny_ + 7.4 * math.sin(a), 46.5, 0.7, 15.0)
    pinnacle(nx_ + 5.8 * math.cos(a), ny_ + 5.8 * math.sin(a), 60.0, 0.55, 13.0)
    pinnacle(nx_ + 4.0 * math.cos(a), ny_ + 4.0 * math.sin(a), 72.0, 0.4, 9.0)
    # crockets climbing the spire's edges
    for k in range(7):
        t = (k + 0.5) / 8
        rr = 4.6 * (1 - t) + 0.2
        cubes(PIN, P(nx_ + rr * math.cos(a), ny_ + rr * math.sin(a), 72.2 + 41.0 * t), (0.8 * S, 0.8 * S, 1.0 * S), a)
lathe('northCross', M['iron'], [(0.3 * S, 0.0), (0.0, 3.0 * S)], P(nx_, ny_, 112.8), segs=6)
finish('pinnacles', PIN, M['cStone'], smooth_sides=False)
glazed('windows', WIN, M['cStone'], glass=M['cGlass'], depth=0.35 * S)
windows('openings', M['cShadow'], DARK, depth=0.3 * S)

# ------------------------------------------------------------------ the old town round the close, its houses facing in
k = 0
for ring_r, step in ((64.0, 9.0), (73.0, 9.6)):
    n = int(2 * math.pi * ring_r / step)
    for j in range(n):
        a = 2 * math.pi * j / n + (0.3 if ring_r > 80 else 0.0)
        x, y = ring_r * math.cos(a), ring_r * math.sin(a) - YO
        if y < -55.0 and abs(x) < 46.0:            # the parvis before the front stays open
            continue
        if ring_r < 70.0 and y > 44.0:              # the apse's chapels
            continue
        w, d, h = rng.uniform(7.0, 9.0), rng.uniform(9.0, 11.0), rng.uniform(8.0, 12.0)
        if math.hypot(x * S, (y + YO) * S) + math.hypot(w, d) / 2 * S > PLINTH_R - 0.05:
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
# lawns along the nave, either side of its buttresses, and lime trees on them
for sx in (-1, 1):
    for y0, y1 in ((-50.0, -8.0), (18.0, 46.0)):
        slab(f'lawn{sx}{y0:.0f}', M['lawn'], rect(sx * 39.0 * S, ((y0 + y1) / 2 + YO) * S, 26.0 * S, (y1 - y0) * S), Z0 - 0.002, Z0 + 0.2 * S)
for j, (x, y) in enumerate(((-46.0, -30.0), (-50.0, -12.0), (46.0, -32.0), (50.0, -14.0), (-44.0, 34.0), (44.0, 40.0), (-28.0, 58.0), (28.0, 62.0))):
    cylinder(f'limeTrunk{j}', M['trunk'], 0.4 * S, 5.0 * S, P(x, y, 0.0), segs=8)
    blob_cloud(f'lime{j}', M['lime'], [(P(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0), 7.0 + rng.uniform(-1.0, 1.5)).to_tuple(), rng.uniform(2.4, 3.2) * S, 1.0) for _ in range(6)])
for j in range(16):
    x, y = rng.uniform(-30.0, 30.0), rng.uniform(-72.0, -62.0)
    c = P(x, y, 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[j % 5], z=c.z, scale=1.5)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('chartres')
