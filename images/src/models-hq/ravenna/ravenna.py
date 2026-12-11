# Ravenna's Basilica of San Vitale in the high-quality look (hq.py), laid out in metres: the brick octagon
# in its two stages (the ambulatory under its lean-to roof, buttressed at every corner, two tiers of arched
# windows on each face; the drum above with a great window in each face, divided by little marble
# columns, and its low tiled roof); the presbytery and polygonal apse to the east between their two small
# chapels; the narthex set askew against the octagon's western corner, as it is, with its two round stair
# towers, the taller one the bell tower; and on the lawn to the north-west the little cross-shaped
# Mausoleum of Galla Placidia under its square tower. Gravel paths, cypresses, umbrella pines and people.
# Run: blender -b --factory-startup -P ravenna.py -- ravenna-1024.png 1024 ravenna.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(547)
S = 0.029               # metres to the tile's units
M['brickR'] = cavity(ashlar('ravennaBrick', '#a37553', '#cdb99a', '#93684a', 0.9, 0.32, S, rough=0.85), 0.02, 0.42)
M['brickDarkR'] = cavity(material('ravennaBrickDark', '#7a4f37', 0.8, vary='#6c452f', vary_scale=40, bump=0.1, bump_scale=300), 0.02, 0.5)
M['roofR'] = cavity(banded(material('ravennaRoof', '#bb5e3a', 0.7, vary='#a65033', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 430.0, strength=0.35), 0.02, 0.5)
M['marbleR'] = cavity(material('ravennaMarble', '#ece6da', 0.45, vary='#ddd5c6', vary_scale=40), 0.01, 0.6)
M['gravelR'] = material('ravennaGravel', '#d9cdb3', 0.9, vary='#cbbd9f', vary_scale=40, bump=0.15, bump_scale=500)
M['cypressR'] = material('ravennaCypress', '#3b5d33', 0.85, vary='#31512b', vary_scale=14, bump=0.35, bump_scale=110)
M['pineR'] = material('ravennaPine', '#4f7a3a', 0.85, vary='#446d33', vary_scale=14, bump=0.35, bump_scale=90)
M['alabaster'] = material('ravennaAlabaster', '#d9b57a', 0.4, vary='#c99f62', vary_scale=60)

C8 = math.cos(math.pi / 8)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def cubes(bm, c, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


def octo(name, mat, cx, cy, profile, z0, segs=8, smooth=False):
    """An octagonal solid with its faces (not its corners) turned to the axes: profile of (apothem, height)."""
    prof = [(a / C8 * S, h * S) for a, h in profile]
    return lathe(name, mat, prof, (0.0, 0.0, G + z0 * S), segs=segs, smooth=smooth,
                 matrix=Matrix.Translation((cx * S, cy * S, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


def round_tower(name, cx, cy, r, h, z0=-0.3):
    lathe(name, M['brickR'], [(r * S, 0.0), (r * S, (h - z0) * S)], (cx * S, cy * S, G + z0 * S), segs=24)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ San Vitale's octagon
A1, H1 = 17.5, 14.0             # the ambulatory: apothem and eaves
A2, H2 = 10.5, 26.0             # the drum
octo('ambulatory', M['brickR'], 0, 0, [(A1, 0.0), (A1, H1 + 0.3)], -0.3)
octo('ambCornice', M['brickDarkR'], 0, 0, [(A1 + 0.35, 0.0), (A1 + 0.35, 0.8)], H1 - 0.9)
octo('ambCourse', M['brickDarkR'], 0, 0, [(A1 + 0.14, 0.0), (A1 + 0.14, 0.4)], 7.2)
octo('ambPlinth', M['brickDarkR'], 0, 0, [(A1 + 0.2, 0.0), (A1 + 0.2, 1.1)], -0.3)
octo('ambRoof', M['roofR'], 0, 0, [(A1 + 0.75, 0.0), (A1 + 0.75, 0.25), (A2, 4.0), (0.0, 4.0)], H1 - 0.1)
octo('drum', M['brickR'], 0, 0, [(A2, 0.0), (A2, H2 - H1 + 0.5)], H1 - 0.5)
octo('drumCornice', M['brickDarkR'], 0, 0, [(A2 + 0.35, 0.0), (A2 + 0.35, 0.8)], H2 - 0.9)
octo('drumCourse', M['brickDarkR'], 0, 0, [(A2 + 0.12, 0.0), (A2 + 0.12, 0.35)], H1 + 4.4)
octo('drumRoof', M['roofR'], 0, 0, [(A2 + 0.7, 0.0), (A2 + 0.7, 0.25), (0.5, 3.9), (0.0, 4.0)], H2 - 0.1)
BUT = bmesh.new()
for k in range(8):                                      # buttresses at the corners, pilaster strips on the faces
    a = math.pi / 8 + k * math.pi / 4
    for r0, z0, z1, w, d in ((A1 / C8, -0.3, H1 - 0.9, 1.9, 1.3), (A2 / C8, H1 + 2.5, H2 - 0.9, 1.3, 0.9)):
        cubes(BUT, P(r0 * math.cos(a), r0 * math.sin(a), (z0 + z1) / 2), (d * S, w * S, (z1 - z0) * S), a)
OWIN, DWIN, MULL = [], [], bmesh.new()
for k in range(8):
    phi = k * math.pi / 4
    nx, ny = math.cos(phi), math.sin(phi)
    tx, ty = -ny, nx
    for u in (-4.4, 4.4):
        c = P((A1 + 0.12) * nx + u * tx, (A1 + 0.12) * ny + u * ty, (0.8 + H1 - 0.9) / 2)
        cubes(BUT, c, (0.25 * S, 0.9 * S, (H1 - 0.9 - 0.8) * S), phi)
    if k not in (0, 4, 5):                              # the presbytery and the narthex cover these
        for z, w, h in ((2.0, 2.6, 4.4), (8.2, 3.0, 4.9)):
            c = P((A1 + 0.05) * nx, (A1 + 0.05) * ny, 0)
            OWIN.append((c.x, c.y, G + z * S, w * S, h * S, (nx, ny), 'round'))
    elif k in (4, 5):
        c = P((A1 + 0.05) * nx, (A1 + 0.05) * ny, 0)
        OWIN.append((c.x, c.y, G + 8.2 * S, 3.0 * S, 4.9 * S, (nx, ny), 'round'))
    if k != 0:                                          # the drum's great windows, each divided by two columns
        c = P((A2 + 0.05) * nx, (A2 + 0.05) * ny, 0)
        zw, ww, hw = H1 + 5.2, 3.8, 5.4
        DWIN.append((c.x, c.y, G + zw * S, ww * S, hw * S, (nx, ny), 'round'))
        for u in (-0.65, 0.65):
            cc = P((A2 + 0.3) * nx + u * tx, (A2 + 0.3) * ny + u * ty, zw + (hw - ww / 2) / 2)
            cubes(MULL, cc, (0.3 * S, 0.3 * S, (hw - ww / 2) * S), phi)
COR = bmesh.new()                                       # the little brick corbels under both cornices
for k in range(8):
    phi = k * math.pi / 4
    nx, ny = math.cos(phi), math.sin(phi)
    tx, ty = -ny, nx
    for apo, z, step in ((A1, H1 - 1.15, 0.95), (A2, H2 - 1.15, 0.9)):
        half = apo * math.tan(math.pi / 8) - 1.2
        m = int(2 * half / step)
        for j in range(m + 1):
            u = -half + j * 2 * half / m
            cubes(COR, P((apo + 0.15) * nx + u * tx, (apo + 0.15) * ny + u * ty, z), (0.4 * S, 0.42 * S, 0.45 * S), phi)
finish('corbels', COR, M['brickDarkR'], smooth_sides=False)
finish('buttresses', BUT, M['brickDarkR'], smooth_sides=False)
finish('mullions', MULL, M['marbleR'], smooth_sides=False)

# ------------------------------------------------------------------ the presbytery, the apse and its two chapels
PX0, PX1, PY, PH = A2 - 0.5, 29.0, 6.6, 17.0
box('presbytery', M['brickR'], P((PX0 + PX1) / 2, 0.0, (PH - 0.3) / 2), ((PX1 - PX0) * S, 2 * PY * S, (PH + 0.3) * S))
box('presbyCornice', M['brickDarkR'], P((PX0 + PX1) / 2, 0.0, PH - 0.45), ((PX1 - PX0) * S, (2 * PY + 0.7) * S, 0.9 * S))
gable_roof('presbyRoof', M['roofR'], PX0 * S, (PX1 + 0.4) * S, (-PY - 0.6) * S, (PY + 0.6) * S, G + (PH - 0.05) * S, 3.2 * S, over=0.0, along='x')
for ny in (-1, 1):
    for x in (20.5, 25.5):
        c = P(x, ny * (PY + 0.05), 0)
        OWIN.append((c.x, c.y, G + 10.2 * S, 2.2 * S, 4.4 * S, (0, ny), 'round'))
octo('apse', M['brickR'], PX1, 0.0, [(6.2, 0.0), (6.2, 15.3)], -0.3)
octo('apseCornice', M['brickDarkR'], PX1, 0.0, [(6.55, 0.0), (6.55, 0.8)], 14.2)
octo('apseRoof', M['roofR'], PX1, 0.0, [(6.9, 0.0), (6.9, 0.25), (0.0, 2.6)], 14.95)
for phi in (-math.pi / 4, 0.0, math.pi / 4):
    nx, ny = math.cos(phi), math.sin(phi)
    c = P(PX1 + 6.25 * nx, 6.25 * ny, 0)
    OWIN.append((c.x, c.y, G + 6.4 * S, 2.3 * S, 5.0 * S, (nx, ny), 'round'))
for sy in (-1, 1):
    cy = sy * 9.6
    octo(f'chapel{sy}', M['brickR'], 23.2, cy, [(3.1, 0.0), (3.1, 10.3)], -0.3)
    octo(f'chapelCornice{sy}', M['brickDarkR'], 23.2, cy, [(3.4, 0.0), (3.4, 0.6)], 9.4)
    octo(f'chapelRoof{sy}', M['roofR'], 23.2, cy, [(3.7, 0.0), (3.7, 0.2), (0.0, 1.9)], 9.95)
    box(f'sacristy{sy}', M['brickR'], P(17.0, sy * 10.5, 4.3), (6.0 * S, 7.0 * S, 9.2 * S))
    gable_roof(f'sacristyRoof{sy}', M['roofR'], 13.5 * S, 20.2 * S, sy * 6.8 * S if sy > 0 else -14.2 * S, sy * 14.2 * S if sy > 0 else -6.8 * S, G + 8.85 * S, 1.6 * S, over=0.0, along='x')
    c = P(23.2, cy + sy * 3.15, 0)
    OWIN.append((c.x, c.y, G + 4.2 * S, 1.4 * S, 3.0 * S, (0, sy), 'round'))

# ------------------------------------------------------------------ the narthex, askew against the western corner, and its towers
NB = set(bpy.data.objects)
D0, ND, NL, NH = A1 / C8 - 0.9, 7.2, 15.5, 11.2     # built facing -y, then turned onto the corner
yi, yo = -D0, -(D0 + ND)
box('narthex', M['brickR'], P(0.0, (yi + yo) / 2, (NH - 0.3) / 2), (2 * NL * S, ND * S, (NH + 0.3) * S))
box('narthexCornice', M['brickDarkR'], P(0.0, (yi + yo) / 2, NH - 0.4), ((2 * NL + 0.6) * S, (ND + 0.7) * S, 0.8 * S))
box('narthexPlinth', M['brickDarkR'], P(0.0, (yi + yo) / 2, 0.25), ((2 * NL + 0.4) * S, (ND + 0.4) * S, 1.1 * S))
gable_roof('narthexRoof', M['roofR'], -NL * S, NL * S, (yo - 0.6) * S, (yi + 0.6) * S, G + (NH - 0.05) * S, 2.6 * S, over=0.0, along='x')
NW, NBM = [], bmesh.new()
for u in range(-3, 4):                                  # its front: pilaster strips, arched windows, the portal
    x = u * 4.2
    if abs(u) < 3:
        cubes(NBM, P(x + 2.1, yo - 0.12, (0.8 + NH - 0.8) / 2), (0.8 * S, 0.25 * S, (NH - 1.6) * S))
        cubes(NBM, P(x - 2.1, yo - 0.12, (0.8 + NH - 0.8) / 2), (0.8 * S, 0.25 * S, (NH - 1.6) * S))
    if u == 0:
        continue
    if abs(u) <= 3 and abs(x) < NL - 1.5:
        c = P(x, yo - 0.05, 0)
        NW.append((c.x, c.y, G + 6.0 * S, 1.6 * S, 3.0 * S, (0, -1), 'round'))
        NW.append((c.x, c.y, G + 1.6 * S, 1.4 * S, 2.6 * S, (0, -1), 'round'))
finish('narthexStrips', NBM, M['brickDarkR'], smooth_sides=False)
c = P(0.0, yo - 0.1, 0)
windows('portalDark', M['shadow'], [(c.x, c.y, G + 0.0, 3.0 * S, 5.2 * S, (0, -1), 'round')], depth=0.3 * S)
POR = bmesh.new()
for sx in (-1, 1):
    cubes(POR, P(sx * 2.05, yo - 0.35, 2.6), (0.9 * S, 0.5 * S, 5.4 * S))
cubes(POR, P(0.0, yo - 0.35, 5.75), (5.0 * S, 0.5 * S, 0.9 * S))
cubes(POR, P(0.0, yo - 0.45, 6.45), (5.6 * S, 0.7 * S, 0.5 * S))
finish('portal', POR, M['marbleR'], smooth_sides=False)
gable_roof('portalPediment', M['marbleR'], -2.8 * S, 2.8 * S, (yo - 0.8) * S, (yo - 0.1) * S, G + 6.7 * S, 1.3 * S, over=0.0, along='y')
glazed('narthexWindows', NW, M['brickDarkR'], depth=0.25 * S)
TY = (yi + yo) / 2
for sx, h, r in ((-1, 27.0, 3.5), (1, 15.5, 3.2)):     # the bell tower, and the lower stair tower
    tx = sx * (NL + 2.0)
    round_tower(f'tower{sx}', tx, TY, r, h)
    for z in ([7.2, 14.8, 21.6] if h > 20 else [7.2]):
        lathe(f'towerCourse{sx}{z:.0f}', M['brickDarkR'], [((r + 0.15) * S, 0.0), ((r + 0.15) * S, 0.4 * S)], (tx * S, TY * S, G + z * S), segs=24)
    lathe(f'towerCornice{sx}', M['brickDarkR'], [((r + 0.3) * S, 0.0), ((r + 0.3) * S, 0.7 * S)], (tx * S, TY * S, G + (h - 0.75) * S), segs=24)
    lathe(f'towerRoof{sx}', M['roofR'], [((r + 0.6) * S, 0.0), ((r + 0.6) * S, 0.2 * S), (0.0, (2.6 if h > 20 else 2.0) * S)], (tx * S, TY * S, G + (h - 0.1) * S), segs=24)
    TW_ = []
    for j in range(6 if h > 20 else 4):
        a = 2 * math.pi * j / (6 if h > 20 else 4) + 0.3
        c = P(tx + (r + 0.04) * math.cos(a), TY + (r + 0.04) * math.sin(a), 0)
        if h > 20:
            TW_.append((c.x, c.y, G + (h - 4.6) * S, 1.3 * S, 2.8 * S, (math.cos(a), math.sin(a)), 'round'))
            TW_.append((c.x, c.y, G + 17.0 * S, 0.6 * S, 1.6 * S, (math.cos(a), math.sin(a)), 'round'))
        TW_.append((c.x, c.y, G + (9.0 if j % 2 else 3.4) * S, 0.6 * S, 1.6 * S, (math.cos(a), math.sin(a)), 'round'))
    glazed(f'towerWindows{sx}', TW_, M['brickDarkR'], depth=0.25 * S)
TURN = Matrix.Rotation(math.radians(-67.5), 4, 'Z')
for ob in set(bpy.data.objects) - NB:
    ob.matrix_world = TURN @ ob.matrix_world

glazed('octagonWindows', OWIN, M['brickDarkR'], depth=0.25 * S)
glazed('drumWindows', DWIN, M['marbleR'], depth=0.25 * S)

# ------------------------------------------------------------------ the Mausoleum of Galla Placidia
GX, GY = -29.0, -27.0
GA = 7.3
for name, x0, x1, y0, y1, along in (('gArmX', -4.6, 4.6, -2.45, 2.45, 'x'), ('gArmY', -2.45, 2.45, -6.6, 4.6, 'y')):
    box(name, M['brickR'], P(GX + (x0 + x1) / 2, GY + (y0 + y1) / 2, (GA - 0.3) / 2), ((x1 - x0) * S, (y1 - y0) * S, (GA + 0.3) * S))
    box(name + 'Cornice', M['brickDarkR'], P(GX + (x0 + x1) / 2, GY + (y0 + y1) / 2, GA - 0.3), ((x1 - x0 + 0.5) * S, (y1 - y0 + 0.5) * S, 0.6 * S))
    gable_roof(name + 'Roof', M['roofR'], (GX + x0 - 0.3) * S, (GX + x1 + 0.3) * S, (GY + y0 - 0.3) * S, (GY + y1 + 0.3) * S, G + (GA - 0.05) * S, 1.9 * S, over=0.0, along=along)
box('gTower', M['brickR'], P(GX, GY, 5.0), (5.6 * S, 5.6 * S, 10.6 * S))
box('gTowerCornice', M['brickDarkR'], P(GX, GY, 10.05), (6.1 * S, 6.1 * S, 0.6 * S))
pyramid('gTowerRoof', M['roofR'], GX * S, GY * S, G + 10.3 * S, 6.6 * S, 1.6 * S)
GW, GB = [], []
for nx, ny, cx, cy in ((0, -1, 0.0, -6.6), (1, 0, 4.6, 0.0), (-1, 0, -4.6, 0.0), (0, 1, 0.0, 4.6)):
    c = P(GX + cx + nx * 0.05, GY + cy + ny * 0.05, 0)      # a slit window in each arm's end, high up
    GW.append((c.x, c.y, G + 3.8 * S, 0.6 * S, 1.5 * S, (nx, ny), 'round'))
for nx, ny in ((0, -1), (1, 0), (-1, 0), (0, 1)):           # and in each face of the tower
    c = P(GX + nx * 2.85, GY + ny * 2.85, 0)
    GW.append((c.x, c.y, G + 8.0 * S, 0.7 * S, 1.4 * S, (nx, ny), 'round'))
for x0 in (-3.55, 3.55):                                # the blind arches round the walls
    for ny in (-1, 1):
        c = P(GX + x0, GY + ny * 2.49, 0)
        GB.append((c.x, c.y, G + 0.6 * S, 1.5 * S, 5.4 * S, (0, ny), 'round'))
for sx in (-1, 1):
    for y0 in (-4.55, 3.55):
        c = P(GX + sx * 2.49, GY + y0, 0)
        GB.append((c.x, c.y, G + 0.6 * S, (1.5 if y0 > 0 else 2.6) * S, 5.4 * S, (sx, 0), 'round'))
c = P(GX, GY - 6.65, 0)
windows('gDoor', M['shadow'], [(c.x, c.y, G, 1.5 * S, 2.6 * S, (0, -1), 'rect')], depth=0.2 * S)
windows('gBlind', M['brickDarkR'], GB, depth=0.1 * S)
glazed('gWindows', GW, M['brickDarkR'], glass=M['alabaster'], depth=0.2 * S)

# ------------------------------------------------------------------ paths, trees, people
octo('apron', M['gravelR'], 0, 0, [(A1 + 3.0, 0.0), (A1 + 3.0, 0.35)], -0.2)
PX_, PY_ = -23.3, -9.7                                     # the narthex's portal, the path out from it
nx_, ny_, tx_, ty_ = -0.924, -0.383, 0.383, -0.924
slab('pathPortal', M['gravelR'], [((PX_ + 3.2 * tx_) * S, (PY_ + 3.2 * ty_) * S), ((PX_ - 3.2 * tx_) * S, (PY_ - 3.2 * ty_) * S),
                                  ((PX_ - 3.2 * tx_ + 40.0 * nx_) * S, (PY_ - 3.2 * ty_ + 40.0 * ny_) * S), ((PX_ + 3.2 * tx_ + 40.0 * nx_) * S, (PY_ + 3.2 * ty_ + 40.0 * ny_) * S)],
     G - 0.002, G + 0.05 * S, margin=0.04)
slab('pathGalla', M['gravelR'], [(-32.0 * S, -20.0 * S), (-26.0 * S, -20.0 * S), (-27.5 * S, -12.0 * S), (-33.5 * S, -12.0 * S)], G - 0.002, G + 0.1 * S, margin=0.04)
slab('gallaApron', M['gravelR'], [((GX - 7.5) * S, (GY - 9.0) * S), ((GX + 7.5) * S, (GY - 9.0) * S), ((GX + 7.5) * S, (GY + 7.5) * S), ((GX - 7.5) * S, (GY + 7.5) * S)], G - 0.002, G + 0.15 * S, margin=0.04)

FA = math.radians(-62.0)                                # the walk up to the church from the front, its box hedges and benches
fx, fy, gx_, gy_ = math.cos(FA), math.sin(FA), -math.sin(FA), math.cos(FA)
slab('pathWalk', M['gravelR'], [((20.0 * fx + 3.0 * gx_) * S, (20.0 * fy + 3.0 * gy_) * S), ((20.0 * fx - 3.0 * gx_) * S, (20.0 * fy - 3.0 * gy_) * S),
                                ((60.0 * fx - 3.0 * gx_) * S, (60.0 * fy - 3.0 * gy_) * S), ((60.0 * fx + 3.0 * gx_) * S, (60.0 * fy + 3.0 * gy_) * S)], G - 0.002, G + 0.05 * S, margin=0.04)
HEDGE, BEN = bmesh.new(), bmesh.new()
for side in (-1, 1):
    for t0, t1 in ((23.5, 31.0), (34.0, 41.0), (44.0, 47.0)):
        tm = (t0 + t1) / 2
        cubes(HEDGE, P(tm * fx + side * 4.0 * gx_, tm * fy + side * 4.0 * gy_, 0.45), ((t1 - t0) * S, 1.0 * S, 0.95 * S), FA)
    tb = 32.5
    bx, by = tb * fx + side * 4.0 * gx_, tb * fy + side * 4.0 * gy_
    cubes(BEN, P(bx, by, 0.5), (1.8 * S, 0.6 * S, 0.12 * S), FA)
    cubes(BEN, P(bx + side * 0.3 * gx_, by + side * 0.3 * gy_, 0.85), (1.8 * S, 0.1 * S, 0.55 * S), FA)
    for u in (-0.7, 0.7):
        cubes(BEN, P(bx + u * fx, by + u * fy, 0.25), (0.12 * S, 0.6 * S, 0.5 * S), FA)
finish('hedges', HEDGE, M['leafDark'], bevel=0.0004, smooth_sides=False)
finish('benches', BEN, M['wood'], smooth_sides=False)
for j in range(6):
    t, u = rng.uniform(22.0, 44.0), rng.uniform(-2.2, 2.2)
    c = P(t * fx + u * gx_, t * fy + u * gy_, 0.0)
    person(f'walker{j}', c.x, c.y, rng.random() * 6, ('blue', 'white', 'red', 'denim', 'yellow', 'green')[j], scale=0.85)


def cypress(name, x, y, h, r):
    lathe(name, M['cypressR'], [(0.0, 0.0), (r * 0.7 * S, 0.1 * h * S), (r * S, 0.3 * h * S), (r * 0.85 * S, 0.6 * h * S), (r * 0.4 * S, 0.88 * h * S), (0.0, h * S)], (x * S, y * S, G), segs=14, smooth=True)


for k, (x, y) in enumerate(((36.0, -22.0), (40.0, -14.0), (42.0, -6.0), (-41.0, -24.0), (-12.0, 42.0), (-4.0, 44.0), (-42.0, 14.0))):
    if math.hypot(x, y) < 46.5:
        cypress(f'cypress{k}', x, y, rng.uniform(11.0, 14.0), rng.uniform(1.3, 1.6))
PINES = []
for k, (x, y) in enumerate(((10.0, 41.0), (27.0, 33.0), (-40.0, 0.0))):
    if math.hypot(x, y) < 46.0:
        cylinder(f'pineTrunk{k}', M['trunk'], 0.4 * S, 10.0 * S, P(x, y, 0.0), segs=8, r2=0.3 * S)
        for j in range(4):
            a = 2 * math.pi * j / 4 + k
            PINES.append((P(x + 2.6 * math.cos(a), y + 2.6 * math.sin(a), 10.8).to_tuple(), rng.uniform(3.0, 3.6) * S, 0.45))
        PINES.append((P(x, y, 11.4).to_tuple(), 3.6 * S, 0.45))
blob_cloud('pines', M['pineR'], PINES)
for j in range(14):
    t = rng.uniform(4.0, 22.0)
    x, y = rng.choice(((PX_ + t * nx_ + rng.uniform(-2.5, 2.5) * tx_, PY_ + t * ny_ + rng.uniform(-2.5, 2.5) * ty_),
                       (rng.uniform(-8.0, 16.0), -19.5 - rng.uniform(0.0, 0.8)), (rng.uniform(-32.0, -27.0), rng.uniform(-19.0, -13.0))))
    if math.hypot(x, y) > 46.0:
        continue
    c = P(x, y, 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[j % 6], scale=0.85)

R = Matrix.Rotation(math.radians(-60.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('ravenna')
