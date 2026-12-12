# Regensburg's Stone Bridge in the high-quality look (hq.py), laid out in metres with north up, then
# turned so the camera looks downstream from the west: the twelfth-century bridge striding across the
# Danube on its low arches, its piers standing on the great pointed stone islands (the Beschlächte)
# that break the current, the Jahninsel's trees under its northern arches; at its town end the bridge
# tower with its gate and steep roof, the Salzstadel's huge hipped roof with its rows of dormers and the
# little Wurstkuchl by the water; the old town's coloured houses and its tall medieval tower houses,
# and St Peter's Cathedral behind with its two openwork Gothic spires (brought a little nearer the
# bridge than it stands); Stadtamhof's houses on the north bank, a river cruiser at the quay, people.
# Run: blender -b --factory-startup -P regensburg.py -- regensburg-1024.png 1024 regensburg.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1146)
S = 0.0092              # metres to the tile's units
TURN = math.radians(76.0)
QZ = 5.0                # the banks above the water

M['bridgeStone'] = cavity(ashlar('steinerneBruecke', '#b9ae94', '#8c836e', '#a9a085', 1.1, 0.55, S, rough=0.85), 0.02, 0.4)
M['cutwater'] = ashlar('beschlaecht', '#9a9585', '#77725f', '#8d8877', 1.3, 0.6, S, rough=0.9)
M['towerStone'] = ashlar('brueckturm', '#c8bc9e', '#9c9078', '#bbae8f', 1.0, 0.5, S, rough=0.85)
M['cathedral'] = cavity(ashlar('domStPeter', '#a9a491', '#7c7867', '#9a9582', 1.2, 0.6, S, rough=0.85), 0.03, 0.35)
M['spireStone'] = material('domSpire', '#b3ae9b', 0.8, vary='#a39e8b', vary_scale=40, bump=0.2, bump_scale=300)
M['danube'] = material('danube', '#4f7c79', 0.2, vary='#5b8a85', vary_scale=5, bump=0.06, bump_scale=40, coat=0.3)
M['cobbles'] = masonry('altstadtPflaster', '#bdb4a3', '#968d7c', scale=120, rough=0.9, vary='#b0a796')
M['islandLawn'] = material('jahninsel', '#6fa448', 0.85, vary='#629a40', vary_scale=20, bump=0.15, bump_scale=200)
M['roofTile'] = banded(material('regensburgTile', '#b55a3c', 0.7, vary='#a24e33', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.5 * S), strength=0.3)
M['domRoof'] = banded(material('domRoof', '#5e6064', 0.6, vary='#54565a', vary_scale=14, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.6 * S), strength=0.3)
M['plaster'] = material('salzstadelPlaster', '#efe8d6', 0.85, vary='#e3dcc9', vary_scale=16, bump=0.06, bump_scale=200)
M['frame'] = material('windowFrame', '#f4f1e8', 0.45)
M['shipHull'] = material('shipHull', '#f2f2f0', 0.4)
M['shipBand'] = material('shipBand', '#2c4f7a', 0.45)
HOUSE = [material(f'regensburgHouse{k}', c, 0.85, vary=v, vary_scale=16, bump=0.08, bump_scale=200) for k, (c, v) in enumerate((
    ('#efe3c2', '#e3d6b4'), ('#e8c47e', '#dcb771'), ('#d99b84', '#cc8e77'), ('#f2eee4', '#e5e1d6'), ('#c9d3a6', '#bcc699'), ('#e9b9a3', '#dcac96'), ('#d7c3a2', '#cab695'), ('#b9cdd6', '#acc0c9')))]
bpy.data.objects['turf'].data.materials[0] = M['cobbles']

YT = -60.0              # the town's quay
YI0, YI1 = 46.0, 78.0  # the Jahninsel under the bridge's northern arches
YN = 100.0              # the north bank, Stadtamhof


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the Danube, the banks, the Jahninsel
slab('danube', M['danube'], [(-2.0, YT * S), (2.0, YT * S), (2.0, YN * S), (-2.0, YN * S)], G - 0.08, G + 0.002, margin=-0.0015)
slab('town', M['cobbles'], [(-2.0, -2.0), (2.0, -2.0), (2.0, YT * S), (-2.0, YT * S)], G - 0.08, G + QZ * S, margin=-0.0015)
slab('stadtamhof', M['cobbles'], [(-2.0, YN * S), (2.0, YN * S), (2.0, 2.0), (-2.0, 2.0)], G - 0.08, G + QZ * S, margin=-0.0015)
isl = [(-230.0, 91.0), (-150.0, YI0), (120.0, YI0 + 2.0), (230.0, 91.0), (120.0, YI1 - 2.0), (-150.0, YI1)]
slab('jahninsel', M['islandLawn'], [(x * S, y * S) for x, y in isl], G - 0.08, G + 2.6 * S, bevel=0.004, margin=0.004)
for sy, y0, y1 in ((-1, YT - 2.0, YT), (1, YN, YN + 2.0)):          # the quays' walls along the water
    slab(f'quayEdge{sy}', M['cutwater'], [(-2.0, y0 * S), (2.0, y0 * S), (2.0, y1 * S), (-2.0, y1 * S)], G - 0.08, G + QZ * S + 0.0015, margin=0.003)

# ------------------------------------------------------------------ the Stone Bridge: piers on their Beschlächte, the arches, the parapets
N = 11
Y0, Y1 = YT, YN
SPAN = (Y1 - Y0) / N
PIER = 6.4
W2 = 4.2                # half the bridge's width
SPRING = 2.0
YC, LEN = (Y0 + Y1) / 2, (Y1 - Y0)


def deck(y):
    t = (y - YC) / (LEN / 2)
    return 9.0 + 2.6 * (1.0 - t * t)


bm = bmesh.new()
for k in range(N):
    ya, yb = Y0 + k * SPAN, Y0 + (k + 1) * SPAN
    pa = ya + (PIER / 2 if k > 0 else 0.0)
    pb = yb - (PIER / 2 if k < N - 1 else 0.0)
    r = (pb - pa) / 2
    ym = (pa + pb) / 2
    outline = [(ya, deck(ya)), (ya, -1.0), (pa, -1.0), (pa, SPRING)]
    for i in range(1, 16):
        a = math.pi - math.pi * i / 16
        outline.append((ym + r * math.cos(a), SPRING + r * math.sin(a)))
    outline += [(pb, SPRING), (pb, -1.0), (yb, -1.0), (yb, deck(yb))]
    for i in range(1, 6):
        y = yb - (yb - ya) * i / 6
        outline.append((y, deck(y)))
    front = [bm.verts.new(P(-W2, y, z)) for y, z in outline]
    back = [bm.verts.new(P(W2, y, z)) for y, z in outline]
    add_prism(bm, front, back)
finish('bridge', bm, M['bridgeStone'], smooth_sides=False)
PAR = bmesh.new()
for k in range(N * 3):
    ya, yb = Y0 + LEN * k / (N * 3), Y0 + LEN * (k + 1) / (N * 3)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * W2, sx * (W2 - 0.6)))
        pts = [(ya, deck(ya)), (yb, deck(yb)), (yb, deck(yb) + 1.2), (ya, deck(ya) + 1.2)]
        add_prism(PAR, [PAR.verts.new(P(x0, y, z)) for y, z in pts], [PAR.verts.new(P(x1, y, z)) for y, z in pts])
finish('parapets', PAR, M['bridgeStone'], smooth_sides=False)
CUT = bmesh.new()
BES = bmesh.new()
for k in range(1, N):
    y = Y0 + k * SPAN
    on_island = YI0 - 2.0 < y < YI1 + 2.0
    # the cutwaters: pointed upstream (west), rounded off downstream
    for sx, length in ((-1, 6.0), (1, 3.2)):
        prof = [(-PIER / 2, 0.0), (PIER / 2, 0.0), (0.0, length)]
        z1 = SPRING + 1.4
        add_prism(CUT, [CUT.verts.new(P(sx * (W2 + d), y + u, -1.0)) for u, d in prof], [CUT.verts.new(P(sx * (W2 + d), y + u, z1)) for u, d in prof])
        tri = [CUT.verts.new(P(sx * (W2 + d), y + u, z1)) for u, d in prof]
        apex = CUT.verts.new(P(sx * (W2 + 0.2), y, z1 + 3.0))
        CUT.faces.new(list(reversed(tri)))
        for i in range(3):
            CUT.faces.new((tri[i], tri[(i + 1) % 3], apex))
    if on_island:
        continue
    # the Beschlächt: the great flat stone island round the pier, pointed into the current
    bes = [(-W2 - 22.0, 0.0), (-W2 - 8.0, -6.6), (W2 + 6.0, -6.6), (W2 + 12.0, 0.0), (W2 + 6.0, 6.6), (-W2 - 8.0, 6.6)]
    add_prism(BES, [BES.verts.new(P(x, y + u, -1.0)) for x, u in bes], [BES.verts.new(P(x, y + u, 1.3)) for x, u in bes])
finish('cutwaters', CUT, M['bridgeStone'], smooth_sides=False)
finish('beschlaechte', BES, M['cutwater'], smooth_sides=False)
for k in range(16):                                      # people crossing
    y = rng.uniform(Y0 + 6.0, Y1 - 6.0)
    c = P(rng.uniform(-2.6, 2.6), y, deck(y))
    person(f'bridgePerson{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.38)

# ------------------------------------------------------------------ the bridge tower and its gate, at the town end
TY0, TY1 = YT - 13.0, YT - 2.0
block('bridgeTower', M['towerStone'], -6.5, 6.5, TY0, TY1, QZ - 0.5, QZ + 26.0)
block('bridgeTowerCourse', M['bridgeStone'], -6.9, 6.9, TY0 - 0.4, TY1 + 0.4, QZ + 25.4, QZ + 26.4)
hip_roof('bridgeTowerRoof', M['roofTile'], 0.0, P(0, (TY0 + TY1) / 2, 0).y, G + (QZ + 26.4) * S, 14.4 * S, 12.2 * S, 12.0 * S, over=0.0)
GATE = []
for sy, yy in ((1, TY1), (-1, TY0)):
    c = P(0.0, yy + sy * 0.02, 0)
    GATE.append((c.x, c.y, G + (QZ - 0.4) * S, 5.4 * S, 7.6 * S, (0, sy), 'round'))
glazed('bridgeGate', GATE, M['bridgeStone'], glass=M['shadow'], depth=0.6 * S, bars=False)
TW = []
for z in (QZ + 11.0, QZ + 17.0):
    for u in (-2.6, 2.6):
        c = P(-6.52, (TY0 + TY1) / 2 + u, 0)
        TW.append((c.x, c.y, G + z * S, 1.2 * S, 2.2 * S, (-1, 0), 'rect'))
    c = P(0.0, TY1 + 0.02, 0)
    TW.append((c.x, c.y, G + (z + 2.0) * S, 1.2 * S, 2.0 * S, (0, 1), 'rect'))
glazed('bridgeTowerWindows', TW, M['frame'], depth=0.3 * S)
c = P(-6.55, (TY0 + TY1) / 2, QZ + 21.5)                 # the clock
cylinder('towerClock', M['frame'], 1.7 * S, 0.2 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
cylinder('towerClockFace', M['shadow'], 1.3 * S, 0.24 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
cylinder('towerClockDial', M['gold'], 1.1 * S, 0.28 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))

# ------------------------------------------------------------------ the Salzstadel and the Wurstkuchl
SX0, SX1, SY0, SY1 = -58.0, -10.0, YT - 30.0, YT - 4.0
block('salzstadel', M['plaster'], SX0, SX1, SY0, SY1, QZ - 0.5, QZ + 11.0)
block('salzstadelSocle', M['towerStone'], SX0 - 0.2, SX1 + 0.2, SY0 - 0.2, SY1 + 0.2, QZ - 0.5, QZ + 1.4)
c = P((SX0 + SX1) / 2, (SY0 + SY1) / 2, QZ + 11.0)
hip_roof('salzstadelRoof', M['roofTile'], c.x, c.y, c.z, (SX1 - SX0 + 1.0) * S, (SY1 - SY0 + 1.0) * S, 22.0 * S, over=0.0)
SW = []
for i in range(9):
    x = SX0 + 3.0 + i * (SX1 - SX0 - 6.0) / 8
    for z in (QZ + 3.0, QZ + 7.2):
        c = P(x, SY1 + 0.02, 0)
        SW.append((c.x, c.y, G + z * S, 1.4 * S, 2.0 * S, (0, 1), 'rect'))
        c = P(x, SY0 - 0.02, 0)
        SW.append((c.x, c.y, G + z * S, 1.4 * S, 2.0 * S, (0, -1), 'rect'))
for j in range(5):
    y = SY0 + 3.0 + j * (SY1 - SY0 - 6.0) / 4
    for z in (QZ + 3.0, QZ + 7.2):
        c = P(SX0 - 0.02, y, 0)
        SW.append((c.x, c.y, G + z * S, 1.4 * S, 2.0 * S, (-1, 0), 'rect'))
glazed('salzstadelWindows', SW, M['frame'], depth=0.3 * S)
DORM = bmesh.new()                                       # the roof's rows of little dormers on its slopes
for row, (inset, z) in enumerate(((3.2, QZ + 14.0), (6.4, QZ + 18.0), (9.4, QZ + 22.0))):
    n = 8 - row * 2
    for i in range(n):
        x = SX0 + inset + 2.0 + i * (SX1 - SX0 - 2 * inset - 4.0) / max(1, n - 1)
        for sy, yy in ((1, SY1 - inset), (-1, SY0 + inset)):
            bmesh.ops.create_cube(DORM, size=1.0, matrix=Matrix.Translation(P(x, yy + sy * 0.6, z)) @ Matrix.Diagonal((1.6 * S, 1.6 * S, 1.6 * S, 1)))
finish('salzstadelDormers', DORM, M['roofTile'], smooth_sides=False)
DW = []
for row, (inset, z) in enumerate(((3.2, QZ + 14.0), (6.4, QZ + 18.0), (9.4, QZ + 22.0))):
    n = 8 - row * 2
    for i in range(n):
        x = SX0 + inset + 2.0 + i * (SX1 - SX0 - 2 * inset - 4.0) / max(1, n - 1)
        for sy, yy in ((1, SY1 - inset), (-1, SY0 + inset)):
            c = P(x, yy + sy * 1.42, 0)
            DW.append((c.x, c.y, G + (z - 0.6) * S, 0.9 * S, 0.9 * S, (0, sy), 'rect'))
glazed('dormerWindows', DW, M['frame'], depth=0.12 * S, bars=False)
block('wurstkuchl', M['plaster'], -13.0, -6.6, YT - 3.4, YT - 0.4, QZ - 0.5, QZ + 3.2)
gable_roof('wurstkuchlRoof', M['roofTile'], -13.0 * S, -6.6 * S, (YT - 3.4) * S, (YT - 0.4) * S, G + (QZ + 3.2) * S, 2.2 * S, over=0.4 * S, along='x')
block('wurstkuchlChimney', M['towerStone'], -11.6, -10.6, YT - 2.4, YT - 1.4, QZ + 3.2, QZ + 6.6)

# ------------------------------------------------------------------ St Peter's Cathedral: the west towers and their openwork spires, the nave, the choir
WX, DY = 22.0, -117.0   # the west front, the axis
NAVE_W, AISLE_W = 13.0, 7.5
XE = 72.0               # the choir's end
block('nave', M['cathedral'], WX + 12.0, XE, DY - NAVE_W / 2, DY + NAVE_W / 2, QZ - 0.5, QZ + 32.0)
for sy in (-1, 1):
    y0, y1 = sorted((sy * NAVE_W / 2, sy * (NAVE_W / 2 + AISLE_W)))
    block(f'aisle{sy}', M['cathedral'], WX + 12.0, XE - 14.0, DY + y0, DY + y1, QZ - 0.5, QZ + 17.0)
    c0, c1 = P(WX + 12.0, DY + y0, 0), P(XE - 14.0, DY + y1, 0)
    bm = bmesh.new()
    yo, yi = DY + sy * (NAVE_W / 2 + AISLE_W + 0.4), DY + sy * NAVE_W / 2
    prof = [(yo, QZ + 17.0), (yi, QZ + 17.0), (yi, QZ + 22.0)]
    add_prism(bm, [bm.verts.new(P(WX + 12.0, y, z)) for y, z in prof], [bm.verts.new(P(XE - 14.0, y, z)) for y, z in prof])
    finish(f'aisleRoof{sy}', bm, M['domRoof'], smooth_sides=False)
    for i in range(5):                                   # the buttresses and their pinnacles, the flyers
        x = WX + 15.0 + i * 6.8
        yb = DY + sy * (NAVE_W / 2 + AISLE_W + 1.2)
        block(f'buttress{sy}{i}', M['cathedral'], x - 0.9, x + 0.9, yb - 1.2, yb + 1.2, QZ - 0.5, QZ + 22.0)
        c = P(x, yb, QZ + 22.0)
        cylinder(f'pinnacle{sy}{i}', M['spireStone'], 1.0 * S, 5.0 * S, c, segs=4, r2=0.0)
        bar(f'flyer{sy}{i}', M['cathedral'], P(x, yb - sy * 0.4, QZ + 20.0), P(x, DY + sy * NAVE_W / 2, QZ + 28.0), 0.9 * S)
gable_roof('naveRoof', M['domRoof'], (WX + 12.0) * S, XE * S, (DY - NAVE_W / 2 - 0.5) * S, (DY + NAVE_W / 2 + 0.5) * S, G + (QZ + 32.0) * S, 15.0 * S, over=0.0, along='x')
block('transept', M['cathedral'], XE - 26.0, XE - 16.0, DY - 19.0, DY + 19.0, QZ - 0.5, QZ + 31.0)
gable_roof('transeptRoof', M['domRoof'], (XE - 26.0) * S, (XE - 16.0) * S, (DY - 19.5) * S, (DY + 19.5) * S, G + (QZ + 31.0) * S, 9.0 * S, over=0.0, along='y')
for sy in (-1, 1):
    bm = bmesh.new()
    tri = [(XE - 26.0, QZ + 30.8), (XE - 16.0, QZ + 30.8), (XE - 21.0, QZ + 40.0)]
    yy = DY + sy * 19.0
    add_prism(bm, [bm.verts.new(P(x, yy, z)) for x, z in tri], [bm.verts.new(P(x, yy - sy * 0.6, z)) for x, z in tri])
    finish(f'transeptGable{sy}', bm, M['cathedral'], smooth_sides=False)
lathe('apse', M['cathedral'], [(NAVE_W / 2 * S, 0.0), (NAVE_W / 2 * S, 32.5 * S)], P(XE, DY, QZ - 0.5), segs=8)
lathe('apseRoof', M['domRoof'], [(NAVE_W / 2 * S + 0.002, 0.0), (0.0, 13.0 * S)], P(XE, DY, QZ + 32.0), segs=8)
CW = []
for sy in (-1, 1):
    for i in range(4):
        x = WX + 18.5 + i * 6.8
        c = P(x, DY + sy * (NAVE_W / 2 + AISLE_W) + sy * 0.02, 0)
        CW.append((c.x, c.y, G + (QZ + 4.0) * S, 3.0 * S, 10.0 * S, (0, sy), 'pointed'))
        c = P(x, DY + sy * NAVE_W / 2 + sy * 0.02, 0)
        CW.append((c.x, c.y, G + (QZ + 19.5) * S, 3.2 * S, 10.5 * S, (0, sy), 'pointed'))
for k in range(5):
    a = -math.pi / 2 + math.pi * (k + 0.5) / 5
    c = P(XE + NAVE_W / 2 * 0.92 * math.cos(a), DY + NAVE_W / 2 * 0.92 * math.sin(a), 0)
    CW.append((c.x, c.y, G + (QZ + 8.0) * S, 2.4 * S, 18.0 * S, (math.cos(a), math.sin(a)), 'pointed'))
glazed('cathedralWindows', CW, M['spireStone'], depth=0.4 * S, bars=False)

TWR = 12.0
TOWER_Y = (DY - 11.0, DY + 11.0)
SPIRE_WIN = []
for ty in TOWER_Y:
    block(f'westTower{ty}', M['cathedral'], WX, WX + TWR, ty - TWR / 2, ty + TWR / 2, QZ - 0.5, QZ + 54.0)
    for ex in (-1, 1):                                   # the corner buttresses stepping in
        for ey in (-1, 1):
            block(f'towerButtress{ty}{ex}{ey}', M['cathedral'], WX + TWR / 2 + ex * TWR / 2 - 1.0, WX + TWR / 2 + ex * TWR / 2 + 1.0, ty + ey * TWR / 2 - 1.0, ty + ey * TWR / 2 + 1.0, QZ - 0.5, QZ + 48.0)
            c = P(WX + TWR / 2 + ex * TWR / 2, ty + ey * TWR / 2, QZ + 48.0)
            cylinder(f'towerPinnacle{ty}{ex}{ey}', M['spireStone'], 1.3 * S, 9.0 * S, c, segs=4, r2=0.0)
    cx = WX + TWR / 2
    lathe(f'belfry{ty}', M['cathedral'], [(TWR * 0.47 * S, 0.0), (TWR * 0.47 * S, 10.0 * S), (TWR * 0.5 * S, 10.6 * S), (TWR * 0.5 * S, 11.4 * S)], P(cx, ty, QZ + 54.0), segs=8, matrix=None)
    lathe(f'spire{ty}', M['spireStone'], [(TWR * 0.44 * S, 0.0), (0.4 * S, 38.0 * S), (0.0, 39.0 * S)], P(cx, ty, QZ + 65.4), segs=8)
    lathe(f'spireFinial{ty}', M['spireStone'], [(0.0, 0.0), (1.1 * S, 0.8 * S), (0.9 * S, 2.0 * S), (0.0, 3.2 * S)], P(cx, ty, QZ + 104.0), segs=8, smooth=True)
    for f in range(8):                                   # the belfry's tall openings, the spire's tracery
        a = 2 * math.pi * (f + 0.5) / 8
        n = (math.cos(a), math.sin(a))
        rr = TWR * 0.47 * math.cos(math.pi / 8)
        c = P(cx + n[0] * rr, ty + n[1] * rr, 0)
        SPIRE_WIN.append((c.x, c.y, G + (QZ + 55.5) * S, 2.2 * S, 7.6 * S, n, 'pointed'))
        for level, (z, w, h) in enumerate(((6.0, 2.4, 6.0), (15.0, 1.7, 5.0), (23.5, 1.1, 4.0), (30.5, 0.6, 3.0))):
            rr2 = (TWR * 0.44 - (TWR * 0.44 - 0.4) * (z + h * 0.4) / 38.0) * math.cos(math.pi / 8)
            c = P(cx + n[0] * rr2, ty + n[1] * rr2, 0)
            SPIRE_WIN.append((c.x, c.y, G + (QZ + 65.4 + z) * S, w * S, h * S, n, 'pointed'))
    for k in range(9):                                   # crockets up the spire's edges
        z = 3.0 + k * 3.8
        rr = TWR * 0.44 - (TWR * 0.44 - 0.4) * z / 38.0
        for f in range(8):
            a = 2 * math.pi * f / 8
            c = P(cx + math.cos(a) * rr, ty + math.sin(a) * rr, QZ + 65.4 + z)
            lathe(f'crocket{ty}{k}{f}', M['spireStone'], [(0.0, 0.0), (0.45 * S, 0.3 * S), (0.0, 0.9 * S)], c, segs=6)
    for f in range(4):                                   # the tower's own tall windows below
        a = math.pi / 2 * f
        n = (round(math.cos(a)), round(math.sin(a)))
        if n == (1, 0):
            continue
        c = P(cx + n[0] * (TWR / 2 + 0.02), ty + n[1] * (TWR / 2 + 0.02), 0)
        for z, h in ((QZ + 22.0, 10.0), (QZ + 38.0, 9.0)):
            SPIRE_WIN.append((c.x, c.y, G + z * S, 2.6 * S, h * S, n, 'pointed'))
glazed('spireOpenings', SPIRE_WIN, M['spireStone'], glass=M['shadow'], depth=0.4 * S, bars=False)
block('westCentre', M['cathedral'], WX, WX + TWR, DY - 5.0, DY + 5.0, QZ - 0.5, QZ + 33.0)
bm = bmesh.new()
tri = [(DY - 5.0, QZ + 32.8), (DY + 5.0, QZ + 32.8), (DY, QZ + 40.0)]
add_prism(bm, [bm.verts.new(P(WX - 0.1, y, z)) for y, z in tri], [bm.verts.new(P(WX + 1.0, y, z)) for y, z in tri])
finish('westGable', bm, M['cathedral'], smooth_sides=False)
bm = bmesh.new()                                         # the triangular porch before the portal
porch = [(DY - 4.6, 0.0), (DY + 4.6, 0.0), (DY, -4.2)]
add_prism(bm, [bm.verts.new(P(WX + d, y, QZ - 0.5)) for y, d in porch], [bm.verts.new(P(WX + d, y, QZ + 10.0)) for y, d in porch])
finish('porch', bm, M['cathedral'], smooth_sides=False)
lathe('porchRoof', M['spireStone'], [(3.6 * S, 0.0), (0.0, 6.0 * S)], P(WX - 1.6, DY, QZ + 10.0), segs=3, matrix=None)
WF = []
c = P(WX - 0.03, DY, 0)
WF.append((c.x, c.y, G + (QZ + 14.0) * S, 6.0 * S, 14.0 * S, (-1, 0), 'pointed'))
for u in (-2.2, 2.2):
    c = P(WX - 4.2 * (1 - abs(u) / 4.6) - 0.02, DY + u, 0)
glazed('westWindow', WF, M['spireStone'], depth=0.4 * S, bars=False)
c = P(WX - 2.2, DY - 2.3, 0)
c2 = P(WX - 2.2, DY + 2.3, 0)
glazed('porchDoors', [(c.x, c.y, G + QZ * S, 2.4 * S, 5.6 * S, (-0.88, -0.48), 'pointed'), (c2.x, c2.y, G + QZ * S, 2.4 * S, 5.6 * S, (-0.88, 0.48), 'pointed')], M['spireStone'], glass=M['door'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ the old town: coloured houses, the tower houses; Stadtamhof across the river
R_EDGE = 1.43
TAKEN = [(SX0 - 3.0, SX1 + 3.0, SY0 - 3.0, SY1 + 3.0), (-9.0, 9.0, TY0 - 3.0, YT), (WX - 7.0, XE + 9.0, DY - 23.0, DY + 23.0),
         (-14.0, -6.0, YT - 4.0, YT)]
WIN, DOORS = [], []


def house(k, x0, x1, y0, y1, h, mat, roof_rise=5.0, tower=False):
    c = P((x0 + x1) / 2, (y0 + y1) / 2, QZ)
    box(f'house{k}', mat, (c.x, c.y, c.z - 0.25 * S + h * S / 2), ((x1 - x0) * S, (y1 - y0) * S, (h + 0.5) * S), bevel=0.0015)
    if tower:
        hip_roof(f'houseRoof{k}', M['roofTile'], c.x, c.y, c.z + h * S, (x1 - x0 + 0.6) * S, (y1 - y0 + 0.6) * S, 2.4 * S, over=0.0)
        box(f'houseBattlement{k}', mat, (c.x, c.y, c.z + (h + 0.5) * S), ((x1 - x0 + 0.3) * S, (y1 - y0 + 0.3) * S, 1.0 * S), bevel=0.0)
    elif (x1 - x0) > (y1 - y0):
        gable_roof(f'houseRoof{k}', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, c.z + h * S, roof_rise * S, over=0.5 * S, along='x')
    else:
        gable_roof(f'houseRoof{k}', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, c.z + h * S, roof_rise * S, over=0.5 * S, along='y')
    floors = max(2, int((h - 1.0) / 3.2))
    for side, (nx, ny) in enumerate(((-1, 0), (0, 1), (0, -1))):
        if nx:
            length, fixed, lo = y1 - y0, x0 if nx < 0 else x1, y0
        else:
            length, fixed, lo = x1 - x0, y1 if ny > 0 else y0, x0
        n = max(1, int(length / 3.4))
        for f in range(floors):
            for i in range(n):
                u = lo + length * (i + 0.5) / n
                xx, yy = (fixed + nx * 0.03, u) if nx else (u, fixed + ny * 0.03)
                c2 = P(xx, yy, 0)
                if f == 0 and i == n // 2 and side == 0:
                    DOORS.append((c2.x, c2.y, G + QZ * S, 1.4 * S, 2.4 * S, (nx, ny), 'rect'))
                elif f > 0 or tower is False:
                    WIN.append((c2.x, c2.y, G + (QZ + 1.0 + f * 3.2 + 0.4) * S, 1.1 * S, 1.6 * S, (nx, ny), 'rect'))


k = 0
for x0, x1, y0, y1, h in ((-30.0, -22.0, -108.0, -100.0, 38.0), (-66.0, -59.0, -126.0, -119.0, 28.0), (2.0, 9.0, -132.0, -125.0, 25.0)):
    house(k, x0, x1, y0, y1, h, HOUSE[k % len(HOUSE)], tower=True)
    TAKEN.append((x0 - 1.0, x1 + 1.0, y0 - 1.0, y1 + 1.0))
    k += 1
for row, (y0, y1) in enumerate(((-63.0, -75.0), (-79.0, -92.0), (-96.0, -109.0), (-113.0, -126.0), (-130.0, -143.0), (-147.0, -160.0))):
    y0, y1 = sorted((y0, y1))
    x = -230.0 + rng.uniform(0.0, 6.0)
    while x < 230.0:
        w = rng.uniform(8.0, 14.0)
        x0, x1 = x, x + w - 0.8
        x += w
        if (row % 2 == 0 and rng.random() < 0.12):
            x += 6.0                                     # a lane
        corners = [(xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)]
        if max(math.hypot(*c) for c in corners) > R_EDGE - 0.02:
            continue
        if any(not (x1 < a or x0 > b or y1 < c_ or y0 > d) for a, b, c_, d in TAKEN):
            continue
        if row == 0 and x0 < 10.0 and x1 > -10.0:
            continue
        h = rng.choice((10.0, 12.0, 13.0, 15.0, 16.0))
        house(k, x0, x1, y0, y1, h, HOUSE[k % len(HOUSE)], roof_rise=rng.uniform(4.0, 6.5))
        k += 1
for row, (y0, y1) in enumerate(((YN + 7.0, YN + 18.0), (YN + 22.0, YN + 33.0), (YN + 37.0, YN + 48.0), (YN + 52.0, YN + 63.0))):
    x = -230.0 + rng.uniform(0.0, 6.0)
    while x < 230.0:
        w = rng.uniform(8.0, 13.0)
        x0, x1 = x, x + w - 0.8
        x += w
        corners = [(xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)]
        if max(math.hypot(*c) for c in corners) > R_EDGE - 0.02 or (x0 < 8.0 and x1 > -8.0):
            continue
        h = rng.choice((9.0, 10.0, 12.0, 13.0))
        house(k, x0, x1, y0, y1, h, HOUSE[(k * 3) % len(HOUSE)], roof_rise=rng.uniform(4.0, 6.0))
        k += 1
glazed('houseWindows', WIN, M['frame'], depth=0.25 * S)
glazed('houseDoors', DOORS, M['frame'], glass=M['door'], depth=0.3 * S, bars=False)

# ------------------------------------------------------------------ the island's trees, a river cruiser at the quay, people on the quays
blobs, blobs2 = [], []
for k in range(3000):
    x, y = rng.uniform(-200.0, 200.0), rng.uniform(YI0 + 3.0, YI1 - 3.0)
    if abs(x) < W2 + 7.0 or math.hypot(x * S, y * S) > 1.38 or rng.random() > 0.5:
        continue
    t = abs(y - (YI0 + YI1) / 2) / ((YI1 - YI0) / 2)
    if abs(x) > 140.0 - 60.0 * t * t:
        continue
    r = rng.uniform(3.4, 5.0)
    (blobs if rng.random() < 0.6 else blobs2).append(((x * S, y * S, G + (2.6 + r * 0.9) * S), r * S, 0.95))
for k in range(30):                                      # the trees along Stadtamhof's quay and the town's
    x = -150.0 + k * 10.0
    for y in (YN + 3.2,):
        if abs(x) < 12.0 or math.hypot(x * S, y * S) > 1.37:
            continue
        r = rng.uniform(2.6, 3.4)
        (blobs if k % 3 else blobs2).append(((x * S, y * S, G + (QZ + 2.4 + r * 0.9) * S), r * S, 0.95))
blob_cloud('islandTrees', M['leaf'], blobs)
blob_cloud('islandTreesDark', M['leafDark'], blobs2)
SH0, SH1, SHY = 30.0, 106.0, YT + 6.5                    # the river cruiser moored below the bridge
bm = bmesh.new()
hull = [(SH0, SHY - 5.0), (SH1 - 6.0, SHY - 5.0), (SH1, SHY), (SH1 - 6.0, SHY + 5.0), (SH0, SHY + 5.0)]
add_prism(bm, [bm.verts.new(P(x, y, -0.6)) for x, y in hull], [bm.verts.new(P(x, y, 2.6)) for x, y in hull])
finish('cruiserHull', bm, M['shipHull'], smooth_sides=False)
block('cruiserBand', M['shipBand'], SH0 - 0.05, SH1 - 6.0, SHY - 5.06, SHY + 5.06, 0.6, 1.4)
block('cruiserDeck', M['shipHull'], SH0 + 2.0, SH1 - 10.0, SHY - 4.4, SHY + 4.4, 2.6, 5.4)
block('cruiserSun', M['shipBand'], SH0 + 4.0, SH1 - 22.0, SHY - 4.0, SHY + 4.0, 5.4, 5.8)
block('cruiserBridge', M['shipHull'], SH1 - 18.0, SH1 - 12.0, SHY - 4.0, SHY + 4.0, 5.4, 7.6)
CRW = []
for i in range(14):
    x = SH0 + 4.0 + i * 4.6
    for sy in (-1, 1):
        c = P(x, SHY + sy * 4.42, 0)
        CRW.append((c.x, c.y, G + 3.3 * S, 3.0 * S, 1.4 * S, (0, sy), 'rect'))
        c = P(x, SHY + sy * 5.02, 0)
        CRW.append((c.x, c.y, G + 0.0 * S, 0.8 * S, 0.5 * S, (0, sy), 'rect'))
glazed('cruiserWindows', CRW, M['shipBand'], glass=M['glass'], depth=0.12 * S, bars=False)
for k in range(24):
    y = rng.uniform(YT - 3.0, YT - 0.8) if k < 14 else rng.uniform(YN + 1.0, YN + 5.0)
    x = rng.uniform(-150.0, 150.0)
    if math.hypot(x * S, y * S) > 1.36 or (abs(x) < 12.0) or (SX0 - 2.0 < x < SX1 + 2.0 and y < YT):
        continue
    c = P(x, y, QZ)
    person(f'quayPerson{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.38)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('regensburg')
