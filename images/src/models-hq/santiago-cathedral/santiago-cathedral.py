# Santiago de Compostela Cathedral in the high-quality look (hq.py), laid out in metres, from the Praza do
# Obradoiro: the Baroque Obradoiro front in its golden, lichened granite, between its two towers rising in
# tiers of belfries, balustrades and obelisk finials to their lanterns; the great glazed windows, the paired
# columns and the frontispiece's niche and cross; the double stairway up from the square over the crypt's
# door; behind, the nave and transept under their stone terraces, the cimborrio's lantern over the crossing,
# the Clock Tower (the Berenguela); the Pazo de Xelmírez and the cloister wing either side; the square's
# paving, the Hostal and San Xerome at its sides, and pilgrims.
# Run: blender -b --factory-startup -P santiago-cathedral.py -- santiago-cathedral-1024.png 1024 santiago-cathedral.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1750)
M['gr'] = cavity(ashlar('stGranite', '#cdb07c', '#ae9867', '#bfac7c', 1.9, 0.95, 0.019, rough=0.72), 0.02, 0.4)
M['grDark'] = cavity(material('stGraniteDark', '#a68e63', 0.76, vary='#8c8664', vary_scale=9, bump=0.12, bump_scale=160), 0.015, 0.45)
M['grRoof'] = cavity(banded(material('stRoof', '#b8aa8a', 0.8, vary='#9f9a80', vary_scale=9, bump=0.1, bump_scale=160), 'Z', 500.0, strength=0.3), 0.02, 0.5)
M['stGlass'] = material('stGlass', '#2e3842', 0.3, vary='#3a4550', vary_scale=40)
M['stShadow'] = material('stShadow', '#433d33', 0.9)
M['square'] = cavity(ashlar('obradoiro', '#9e9b94', '#85827b', '#a8a59e', 3.2, 2.2, 0.019, rough=0.8), 0.02, 0.6)
M['tile'] = banded(material('stTile', '#b5603f', 0.7, vary='#a35237', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25)
M['whitewash'] = cavity(material('stWall', '#ece4d4', 0.8, vary='#e0d6c2', vary_scale=30, bump=0.06, bump_scale=200), 0.02, 0.5)
bpy.data.objects['turf'].data.materials[0] = M['square']

S = 0.019              # metres to the tile's units
Z0 = G + 0.004
YO = -6.0              # the front's line, set forward of the tile's middle


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
WIN, DARK, FIN, BAL = [], [], bmesh.new(), bmesh.new()


def win(x, y, z, w, h, nrm, shape='round', dark=False):
    c = P(x, y, 0)
    (DARK if dark else WIN).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def obelisk(x, y, z, r, h):
    """A Baroque finial: a plinth, a tapering square shaft and a ball."""
    cubes(FIN, P(x, y, z + 0.3 * r - 0.1), (2.4 * r * S, 2.4 * r * S, (0.6 * r + 0.2) * S))
    bmesh.ops.create_cone(FIN, cap_ends=True, segments=4, radius1=r * 1.2 * S, radius2=r * 0.35 * S, depth=h * S,
                          matrix=Matrix.Translation(P(x, y, z + 0.6 * r + h / 2 - 0.1)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    bmesh.ops.create_icosphere(FIN, subdivisions=1, radius=r * 0.55 * S, matrix=Matrix.Translation(P(x, y, z + 0.6 * r + h + 0.25 * r)))


def balustrade(x0, y0, x1, y1, z, h=1.2, t=0.6):
    """A balustrade along (x0, y0) to (x1, y1): a plinth, a rail, and balusters between them."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a = math.atan2(uy, ux)
    cubes(BAL, P((x0 + x1) / 2, (y0 + y1) / 2, z + 0.15 - 0.1), (L * S, t * S, 0.5 * S), a)
    cubes(BAL, P((x0 + x1) / 2, (y0 + y1) / 2, z + h - 0.15), (L * S, (t + 0.1) * S, 0.3 * S), a)
    n = max(2, int(L / 0.7))
    for k in range(n):
        d = (k + 0.5) * L / n
        cubes(BAL, P(x0 + ux * d, y0 + uy * d, z + h / 2 - 0.05), (0.3 * S, 0.3 * S, (h - 0.5) * S), a)


def ring_balustrade(x0, x1, y0, y1, z):
    for y in (y0, y1):
        balustrade(x0, y, x1, y, z)
    for x in (x0, x1):
        balustrade(x, y0 + 0.35, x, y1 - 0.35, z)


# ------------------------------------------------------------------ the Obradoiro front: its middle, the windows, columns and frontispiece
FY = -8.0                 # the front's face
CW, TW = 9.0, 21.0        # the middle's half width, the towers' outer edge
block('front', M['gr'], -CW - 0.5, CW + 0.5, FY, FY + 14.0, 0.0, 38.0)
block('frontPlinth', M['grDark'], -CW - 0.6, CW + 0.6, FY - 0.45, FY + 13.0, 0.0, 6.9, bevel=0)
block('frontCourse', M['grDark'], -CW - 0.6, CW + 0.6, FY - 1.0, FY + 13.0, 9.2, 10.0, bevel=0)
for k, (z0, h) in enumerate(((11.0, 13.5), (27.0, 9.0))):
    win(0.0, FY - 0.05, z0, 7.4, h, (0, -1))
    for sx in (-1, 1):
        win(sx * 6.4, FY - 0.05, z0 + 1.0, 2.2, h - 3.0, (0, -1))
        for u in (4.4, 8.3):
            column(f'col{k}{sx}{u:.0f}', M['grDark'], P(sx * u, FY - 0.9, 0).x, P(sx * u, FY - 0.9, 0).y, Z0 + (z0 - 1.5) * S, (h + 1.4) * S, 0.55 * S, segs=12)
    block(f'cornice{k}', M['grDark'], -CW - 0.6, CW + 0.6, FY - 1.7, FY + 0.2, z0 + h, z0 + h + 1.1, bevel=0)
win(0.0, FY - 0.05, 0.0, 4.0, 8.0, (0, -1), dark=True)
for sx in (-1, 1):
    block(f'frontPilaster{sx}', M['grDark'], sx * CW - 0.8, sx * CW + 0.8, FY - 1.2, FY + 0.2, 0.0, 37.0, bevel=0)
    win(sx * 6.4, FY - 0.05, 4.0, 1.4, 3.0, (0, -1), dark=True)
balustrade(-CW, FY - 0.6, CW, FY - 0.6, 38.0)
block('frontispiece', M['gr'], -6.0, 6.0, FY + 0.5, FY + 6.0, 37.9, 50.0)
win(0.0, FY + 0.45, 40.0, 3.4, 6.6, (0, -1), dark=True)
for sx in (-1, 1):
    column(f'fCol{sx}', M['grDark'], P(sx * 4.6, FY - 0.1, 0).x, P(sx * 4.6, FY - 0.1, 0).y, Z0 + 38.5 * S, 10.5 * S, 0.5 * S, segs=12)
    bm = bmesh.new()                      # the scrolls stepping down from the frontispiece
    sec = [(sx * 6.0, 37.9), (sx * 6.0, 46.0), (sx * 8.6, 40.0), (sx * 9.4, 37.9)]
    add_prism(bm, [bm.verts.new(P(x, FY + 1.0, z)) for x, z in sec], [bm.verts.new(P(x, FY + 5.0, z)) for x, z in sec])
    finish(f'scroll{sx}', bm, M['gr'], smooth_sides=False)
    obelisk(sx * 8.6, FY + 0.2, 38.0, 0.6, 3.6)
bm = bmesh.new()
sec = [(-6.6, 49.9), (6.6, 49.9), (0.0, 54.0)]
add_prism(bm, [bm.verts.new(P(x, FY + 0.3, z)) for x, z in sec], [bm.verts.new(P(x, FY + 6.0, z)) for x, z in sec])
finish('pediment', bm, M['grDark'], smooth_sides=False)
cylinder('crossShaft', M['grDark'], 0.35 * S, 4.0 * S, P(0.0, FY + 2.5, 53.5), segs=8)
box('crossBar', M['grDark'], P(0.0, FY + 2.5, 56.0), (2.0 * S, 0.6 * S, 0.6 * S), bevel=0)
for sx in (-1, 1):
    obelisk(sx * 5.6, FY + 0.8, 50.0, 0.5, 3.0)

# ------------------------------------------------------------------ the two towers, tier on tier
for sx in (-1, 1):
    tx, ty = sx * (CW + TW) / 2, FY + 5.5
    hw = (TW - CW) / 2 + 0.5
    block(f'tower{sx}', M['gr'], tx - hw, tx + hw, FY - 1.0, FY + 11.0, 0.0, 36.0)
    for u in (-hw, hw):                    # corner pilasters
        block(f'towerPilaster{sx}{u:.0f}', M['grDark'], tx + u - 0.8, tx + u + 0.8, FY - 1.6, FY - 0.6, 0.0, 35.0, bevel=0)
    win(tx, FY - 1.05, 14.0, 3.0, 6.0, (0, -1))
    win(tx, FY - 1.05, 25.0, 2.6, 6.5, (0, -1))
    for zc in (10.6, 22.2):                # string courses between the stages
        block(f'towerCourse{sx}{zc:.0f}', M['grDark'], tx - hw - 0.35, tx + hw + 0.35, FY - 1.45, FY + 11.35, zc, zc + 0.8, bevel=0)
    for z0, h, w in ((14.0, 6.0, 3.0), (25.0, 6.5, 2.6)):            # a hood and a sill to each window
        block(f'towerHood{sx}{z0:.0f}', M['grDark'], tx - w / 2 - 0.9, tx + w / 2 + 0.9, FY - 1.9, FY - 0.9, z0 + h + 0.5, z0 + h + 1.2, bevel=0)
        block(f'towerSill{sx}{z0:.0f}', M['grDark'], tx - w / 2 - 0.6, tx + w / 2 + 0.6, FY - 1.75, FY - 0.9, z0 - 0.55, z0 - 0.05, bevel=0)
        for u in (-1, 1):
            block(f'towerJamb{sx}{z0:.0f}{u}', M['grDark'], tx + u * (w / 2 + 0.55) - 0.35, tx + u * (w / 2 + 0.55) + 0.35, FY - 1.55, FY - 0.9, z0 - 0.05, z0 + h + 0.5, bevel=0)
    block(f'towerPlinth{sx}', M['grDark'], tx - hw - 0.45, tx + hw + 0.45, FY - 1.55, FY + 11.45, 0.0, 2.6, bevel=0)
    win(tx + sx * (hw + 0.05), ty, 22.0, 2.4, 6.0, (sx, 0))
    block(f'towerCornice{sx}', M['grDark'], tx - hw - 0.6, tx + hw + 0.6, FY - 1.7, FY + 11.6, 35.9, 37.0, bevel=0)
    ring_balustrade(tx - hw, tx + hw, FY - 1.3, FY + 11.3, 37.0)
    # the first belfry: a square stage, open arches and columns on each face
    b = 4.3
    block(f'belfry1{sx}', M['gr'], tx - b, tx + b, ty - b, ty + b, 36.9, 51.0)
    for nx, ny in ((0, -1), (sx, 0), (-sx, 0), (0, 1)):
        x, y = (tx + nx * (b + 0.05), ty) if nx else (tx, ty + ny * (b + 0.05))
        win(x, y, 40.0, 3.0, 8.5, (nx, ny), dark=True)
    for cx in (tx - b, tx + b):
        for cy in (ty - b, ty + b):
            column(f'belfryCol{sx}{cx:.0f}{cy:.0f}', M['grDark'], P(cx, cy, 0).x, P(cx, cy, 0).y, Z0 + 37.0 * S, 13.8 * S, 0.55 * S, segs=12)
            obelisk(cx, cy, 51.6, 0.55, 3.6)
    block(f'belfry1Cornice{sx}', M['grDark'], tx - b - 0.8, tx + b + 0.8, ty - b - 0.8, ty + b + 0.8, 50.8, 51.8, bevel=0)
    ring_balustrade(tx - b + 0.2, tx + b - 0.2, ty - b + 0.2, ty + b - 0.2, 51.7)
    # the second belfry: an octagon, its arches, its balustrade
    lathe(f'belfry2{sx}', M['gr'], [(3.4 * S, 0.0), (3.4 * S, 9.6 * S), (3.9 * S, 9.6 * S), (3.9 * S, 10.4 * S), (0.0, 10.4 * S)], P(tx, ty, 51.6), segs=8)
    for j in range(8):
        a = 2 * math.pi * j / 8 + math.pi / 8
        win(tx + 3.18 * math.cos(a), ty + 3.18 * math.sin(a), 53.2, 1.5, 6.0, (math.cos(a), math.sin(a)), dark=True)
    for j in range(8):
        a = 2 * math.pi * j / 8
        obelisk(tx + 3.6 * math.cos(a), ty + 3.6 * math.sin(a), 61.9, 0.32, 2.0)
    # the lantern, its dome, the little lantern on top, the ball and cross
    lathe(f'lantern{sx}', M['gr'], [(2.3 * S, 0.0), (2.3 * S, 5.4 * S), (2.7 * S, 5.4 * S), (2.7 * S, 6.0 * S), (2.2 * S, 6.0 * S),
                                    (1.9 * S, 7.8 * S), (1.0 * S, 9.2 * S), (0.0, 9.7 * S)], P(tx, ty, 61.9), segs=8)
    for j in range(8):
        a = 2 * math.pi * j / 8 + math.pi / 8
        win(tx + 2.1 * math.cos(a), ty + 2.1 * math.sin(a), 62.8, 1.0, 3.8, (math.cos(a), math.sin(a)), dark=True)
    lathe(f'cupolino{sx}', M['grDark'], [(0.9 * S, 0.0), (0.9 * S, 2.0 * S), (0.5 * S, 2.6 * S), (0.0, 3.0 * S)], P(tx, ty, 71.4), segs=8)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.7 * S, matrix=Matrix.Translation(P(tx, ty, 74.8)))
    finish(f'ball{sx}', bm, M['grDark'], smooth_sides=False)
    cylinder(f'towerCross{sx}', M['iron'], 0.16 * S, 2.6 * S, P(tx, ty, 75.4), segs=6)
    box(f'towerCrossBar{sx}', M['iron'], P(tx, ty, 77.0), (1.3 * S, 0.3 * S, 0.3 * S), bevel=0)

# ------------------------------------------------------------------ the double stairway and the crypt's door under it
SY0 = FY - 9.0
block('landing', M['grDark'], -6.0, 6.0, SY0, FY + 0.2, 0.0, 6.6)
win(0.0, SY0 - 0.05, 0.0, 3.0, 3.6, (0, -1), shape='round', dark=True)
balustrade(-6.0, SY0 + 0.3, -2.2, SY0 + 0.3, 6.5)
balustrade(2.2, SY0 + 0.3, 6.0, SY0 + 0.3, 6.5)
for sx in (-1, 1):
    n = 11
    for k in range(n):
        x0 = sx * (6.0 + (n - k) * 1.0)
        block(f'step{sx}{k}', M['grDark'], *sorted((x0, sx * 6.2)), SY0, SY0 + 5.0, 0.0, 0.6 * (k + 1))
    balustrade(sx * 6.2, SY0 + 0.3, sx * 17.0, SY0 + 0.3, 0.0, h=1.0)

# ------------------------------------------------------------------ behind: the nave and transept under their stone terraces, the cimborrio, the Clock Tower
NY1 = 58.0
block('nave', M['gr'], -8.0, 8.0, FY + 13.0, NY1, 0.0, 24.0)
gable_roof('naveRoof', M['grRoof'], -8.4 * S, 8.4 * S, (FY + 13.0 + YO) * S, (NY1 + YO) * S, Z0 + 23.9 * S, 4.5 * S, over=0.0, along='y')
for sx in (-1, 1):
    block(f'aisle{sx}', M['gr'], *sorted((sx * 7.9, sx * 15.0)), FY + 14.0, NY1 - 4.0, 0.0, 14.0)
    bm = bmesh.new()
    sec = [(sx * 15.2, 13.9), (sx * 7.9, 17.5), (sx * 7.9, 13.9)]
    add_prism(bm, [bm.verts.new(P(x, FY + 14.0, z)) for x, z in sec], [bm.verts.new(P(x, NY1 - 4.0, z)) for x, z in sec])
    finish(f'aisleRoof{sx}', bm, M['grRoof'], smooth_sides=False)
TY0, TY1 = 26.0, 38.0
block('transept', M['gr'], -34.0, 34.0, TY0, TY1, 0.0, 24.0)
gable_roof('transeptRoof', M['grRoof'], -34.4 * S, 34.4 * S, (TY0 - 0.4 + YO) * S, (TY1 + 0.4 + YO) * S, Z0 + 23.9 * S, 4.5 * S, over=0.0, along='x')
for sx in (-1, 1):
    win(sx * 34.05, (TY0 + TY1) / 2, 4.0, 3.0, 7.0, (sx, 0), dark=True)
    win(sx * 34.05, (TY0 + TY1) / 2, 14.0, 4.0, 6.0, (sx, 0))
    obelisk(sx * 34.0, TY0, 24.0, 0.5, 3.0)
cylinder('apse', M['gr'], 8.0 * S, 24.0 * S, P(0.0, NY1, 0.0), segs=24)
lathe('apseRoof', M['grRoof'], [(8.4 * S, 0.0), (0.0, 5.0 * S)], P(0.0, NY1, 23.9), segs=24)
CY_ = (TY0 + TY1) / 2
lathe('cimborrio', M['gr'], [(6.0 * S, 0.0), (6.0 * S, 14.0 * S), (6.6 * S, 14.0 * S), (6.6 * S, 15.0 * S), (5.4 * S, 15.0 * S), (4.4 * S, 18.0 * S),
                             (2.2 * S, 20.5 * S), (0.0, 21.2 * S)], P(0.0, CY_, 23.5), segs=8)
for j in range(8):
    a = 2 * math.pi * j / 8 + math.pi / 8
    win(5.6 * math.cos(a), CY_ + 5.6 * math.sin(a), 27.5, 1.8, 6.5, (math.cos(a), math.sin(a)))
    obelisk(6.2 * math.cos(a - math.pi / 8), CY_ + 6.2 * math.sin(a - math.pi / 8), 38.4, 0.35, 2.2)
lathe('cimborrioLantern', M['grDark'], [(1.4 * S, 0.0), (1.4 * S, 3.0 * S), (0.8 * S, 3.8 * S), (0.0, 4.6 * S)], P(0.0, CY_, 44.6), segs=8)
# the Clock Tower: the Berenguela's square shaft, its clock and its Baroque crown
KX, KY = 40.0, 44.0
block('clockTower', M['gr'], KX - 5.0, KX + 5.0, KY - 5.0, KY + 5.0, 0.0, 32.0)
block('clockCornice', M['grDark'], KX - 5.7, KX + 5.7, KY - 5.7, KY + 5.7, 31.9, 33.0, bevel=0)
for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1)):
    x, y = (KX + nx * 5.05, KY) if nx else (KX, KY + ny * 5.05)
    win(x, y, 22.0, 2.0, 5.0, (nx, ny), dark=True)
    n = Vector((nx, ny, 0))
    c = P(x, y, 36.0) + n * 0.3 * S
    rot = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'clockFace{nx}{ny}', M['white'], 1.5 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(c) @ rot)
block('clockStage', M['gr'], KX - 4.2, KX + 4.2, KY - 4.2, KY + 4.2, 32.9, 40.0)
for cx in (KX - 4.6, KX + 4.6):
    for cy in (KY - 4.6, KY + 4.6):
        obelisk(cx, cy, 33.0, 0.5, 3.4)
lathe('clockBelfry', M['gr'], [(3.4 * S, 0.0), (3.4 * S, 9.0 * S), (3.9 * S, 9.0 * S), (3.9 * S, 9.8 * S), (2.8 * S, 9.8 * S), (2.2 * S, 12.6 * S),
                               (1.2 * S, 14.6 * S), (0.0, 15.2 * S)], P(KX, KY, 39.9), segs=8)
for j in range(8):
    a = 2 * math.pi * j / 8 + math.pi / 8
    win(KX + 3.2 * math.cos(a), KY + 3.2 * math.sin(a), 41.0, 1.4, 5.0, (math.cos(a), math.sin(a)), dark=True)
    obelisk(KX + 3.6 * math.cos(a - math.pi / 8), KY + 3.6 * math.sin(a - math.pi / 8), 49.6, 0.3, 1.8)
lathe('clockLantern', M['grDark'], [(0.9 * S, 0.0), (0.9 * S, 2.4 * S), (0.5 * S, 3.2 * S), (0.0, 4.0 * S)], P(KX, KY, 54.9), segs=8)

# ------------------------------------------------------------------ either side of the front: the Pazo de Xelmírez and the cloister wing
block('xelmirez', M['gr'], -40.0, -TW + 0.5, FY + 2.0, FY + 34.0, 0.0, 17.0)
block('xelmirezCornice', M['grDark'], -40.5, -TW + 0.3, FY + 1.5, FY + 34.5, 16.1, 17.0, bevel=0)
block('xelmirezPlinth', M['grDark'], -40.3, -TW + 0.3, FY + 1.7, FY + 34.3, 0.0, 1.4, bevel=0)
block('xelmirezCourse', M['grDark'], -40.25, -TW + 0.3, FY + 1.75, FY + 34.25, 6.9, 7.4, bevel=0)
hip_roof('xelmirezRoof', M['tile'], P(-30.5, FY + 18.0, 0).x, P(-30.5, FY + 18.0, 0).y, Z0 + 16.9 * S, 19.6 * S, 32.6 * S, 4.0 * S, over=0.4 * S)
for k in range(5):
    win(-40.05, FY + 6.0 + 6.0 * k, 9.0, 1.6, 3.4, (-1, 0), shape='rect')
for u in (-37.0, -32.0, -27.0):
    win(u, FY + 1.95, 9.0, 1.6, 3.4, (0, -1), shape='rect')
    win(u, FY + 1.95, 2.0, 1.6, 3.6, (0, -1), shape='rect', dark=True)
block('cloisterWing', M['gr'], TW - 0.5, 52.0, FY + 2.0, FY + 30.0, 0.0, 19.0)
block('cloisterCornice', M['grDark'], TW - 0.3, 52.5, FY + 1.5, FY + 30.5, 18.1, 19.0, bevel=0)
block('cloisterPlinth', M['grDark'], TW - 0.3, 52.3, FY + 1.7, FY + 30.3, 0.0, 1.4, bevel=0)
block('cloisterCourse', M['grDark'], TW - 0.3, 52.25, FY + 1.75, FY + 30.25, 8.4, 8.9, bevel=0)
hip_roof('cloisterRoof', M['tile'], P(36.0, FY + 16.0, 0).x, P(36.0, FY + 16.0, 0).y, Z0 + 18.9 * S, 31.6 * S, 28.6 * S, 4.0 * S, over=0.4 * S)
for k in range(6):
    win(24.0 + 5.0 * k, FY + 1.95, 11.0, 1.6, 3.4, (0, -1), shape='rect')
    win(24.0 + 5.0 * k, FY + 1.95, 2.0, 2.0, 5.0, (0, -1), shape='round')
balustrade(TW, FY + 1.7, 52.0, FY + 1.7, 19.0)
block('treasureTower', M['gr'], 44.0, 51.0, FY + 2.6, FY + 9.6, 0.0, 26.0)
pyramid('treasureTowerRoof', M['grDark'], P(47.5, FY + 6.1, 0).x, P(47.5, FY + 6.1, 0).y, Z0 + 25.9 * S, 7.4 * S, 8.0 * S)
for cx in (44.0, 51.0):
    obelisk(cx, FY + 2.6, 26.0, 0.4, 2.4)

finish('finials', FIN, M['grDark'], smooth_sides=False)
finish('balustrades', BAL, M['gr'], smooth_sides=False)
glazed('windows', WIN, M['grDark'], glass=M['stGlass'], depth=0.3 * S)
windows('openings', M['stShadow'], DARK, depth=0.3 * S)

# ------------------------------------------------------------------ the square: the Hostal and San Xerome at its sides, lamps, pilgrims
R_MAX = (PLINTH_R - 0.06) / S
WIN, DARK = [], []
for name, x0, x1, y0, y1, h in (('hostal', -52.0, -38.0, -50.0, -16.0, 14.0), ('sanXerome', 40.0, 52.0, -46.0, -20.0, 13.0)):
    block(name, M['whitewash'] if name == 'sanXerome' else M['gr'], x0, x1, y0, y1, 0.0, h)
    block(name + 'Cornice', M['grDark'], x0 - 0.45, x1 + 0.45, y0 - 0.45, y1 + 0.45, h - 0.9, h - 0.15, bevel=0)
    block(name + 'Plinth', M['grDark'], x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 0.0, 1.0, bevel=0)
    for cx in (x0, x1):                    # corner quoins
        for cy in (y0, y1):
            block(f'{name}Quoin{cx:.0f}{cy:.0f}', M['grDark'], cx - 0.55, cx + 0.55, cy - 0.55, cy + 0.55, 0.0, h - 0.9, bevel=0)
    hip_roof(name + 'Roof', M['tile'], P((x0 + x1) / 2, (y0 + y1) / 2, 0).x, P((x0 + x1) / 2, (y0 + y1) / 2, 0).y, Z0 + (h - 0.1) * S, (x1 - x0 + 0.6) * S, (y1 - y0 + 0.6) * S, 3.6 * S, over=0.3 * S)
    xf = x1 if x0 < 0 else x0
    nx = 1 if x0 < 0 else -1
    for k in range(int((y1 - y0) / 5.0)):
        win(xf + nx * 0.05, y0 + 3.0 + 5.0 * k, 7.5, 1.5, 3.0, (nx, 0), shape='rect')
        win(xf + nx * 0.05, y0 + 3.0 + 5.0 * k, 1.5, 1.6, 3.4, (nx, 0), shape='round', dark=k % 3 == 1)
    for k in range(int((x1 - x0) / 5.0)):
        win(x0 + 2.5 + 5.0 * k, y0 - 0.05, 7.5, 1.5, 3.0, (0, -1), shape='rect')
glazed('sideWindows', WIN, M['grDark'], glass=M['window'], depth=0.25 * S)
windows('sideDoors', M['stShadow'], DARK, depth=0.3 * S)
for k, (x, y) in enumerate(((-24.0, -30.0), (24.0, -30.0), (-24.0, -52.0), (24.0, -52.0))):
    c = P(x, y, 0.0)
    cylinder(f'lampPost{k}', M['iron'], 0.18 * S, 5.0 * S, c, segs=6)
    lathe(f'lamp{k}', M['iron'], [(0.0, 0.0), (0.6 * S, 0.4 * S), (0.5 * S, 1.3 * S), (0.0, 1.7 * S)], c + Vector((0, 0, 5.0 * S)), segs=6)
for j in range(34):
    while True:
        x, y = rng.uniform(-34.0, 34.0), rng.uniform(-60.0, -19.0)
        if abs(x) < 18.0 and y > -21.0:
            continue
        if math.hypot(x, y + YO) < R_MAX - 4.0:
            break
    c = P(x, y, 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[j % 6], z=c.z, scale=1.3)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('santiago-cathedral')
