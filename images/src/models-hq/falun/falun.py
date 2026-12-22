# The Great Copper Mountain, Falun, Sweden, in the high-quality look (hq.py, parts.py), laid out in metres:
# the mine's shaft house standing for the site. The Falu red board hall on its stone foundation, white
# corner boards, fascias and cornices, framed windows with their glazing bars, the braced double doors and
# the rails running out of them with a mine tub; the tall shaft tower rising through its slate roof in
# storeys of windows to the louvred wheel house, its cornice, flared slate spire and vane; the covered
# gallery sloping down on braced timber trestles to the winding shed; a miner's cottage; the rim of the
# Great Pit behind with its rock ledges, fence and viewing platform; the dark slag heaps and a heap of the
# red ochre the Falu paint is made from; birches, lamps, people.
# The pit is only its rim here: the base is too shallow for its depth.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P falun.py -- falun-1024.png 1024 falun.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mathutils import noise
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5504)
PL = Plan(0.056, origin=(0.0, 0.0))
S = PL.S
M['flRed'] = cavity(boarded(material('flRed', '#8e2c22', 0.85, vary='#7f271e', vary_scale=12, bump=0.15, bump_scale=200), 0.24 * S, strength=0.4, gap=0.35), 0.02, 0.45)
M['flWhite'] = material('flWhite', '#f0ede5', 0.6)
M['flSlate'] = cavity(banded(material('flSlate', '#36373b', 0.6, vary='#2f3034', vary_scale=12, bump=0.2, bump_scale=200), 'Z', 0.314 / (0.25 * S), strength=0.5), 0.02, 0.5)
M['flStone'] = cavity(rubble('flStone', '#7f7a72', '#4f4b46', 0.6, 0.4, S, vary='#958f86'), 0.02, 0.5)
M['flGlass'] = material('flGlass', '#2e3943', 0.3, vary='#3b4854', vary_scale=20)
M['flTimber'] = material('flTimber', '#5b4636', 0.85, vary='#4f3c2e', vary_scale=20)
M['flLouvre'] = banded(material('flLouvre', '#5e231a', 0.8), 'Z', 0.314 / (0.16 * S), strength=0.6)
M['flDoor'] = cavity(boarded(material('flDoor', '#6a241b', 0.8), 0.18 * S, strength=0.4, gap=0.4), 0.02, 0.5)
M['flIron'] = material('flIron', '#3f3b38', 0.5, metallic=0.6)
M['flGround'] = material('flGround', '#80685a', 0.93, vary='#715c50', vary_scale=40, bump=0.6, bump_scale=600)
M['flSlag'] = material('flSlag', '#3f2d29', 0.9, vary='#4d3630', vary_scale=12, bump=0.7, bump_scale=260)
M['flOchre'] = material('flOchre', '#9a4632', 0.92, vary='#8a3e2c', vary_scale=12, bump=0.6, bump_scale=260)
M['flRock'] = layered('flRock', ['#5a524b', '#665d55', '#4d4640', '#735a4a'], scale=3.0, distortion=3.0, rough=0.9, bump=0.6, bump_scale=60)
M['flGrass'] = material('flGrass', '#7c9a4c', 0.9, vary='#708e45', vary_scale=8, bump=0.3, bump_scale=240)
M['flBirch'] = material('flBirch', '#7aa548', 0.85, vary='#6e973f', vary_scale=10, bump=0.3, bump_scale=90)
M['flBark'] = material('flBark', '#ece9e2', 0.7, vary='#3a3634', vary_scale=40)
Z0 = 0.8
PIT_Y = 12.0                    # where the Great Pit's rim begins


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def pit_edge(mx):
    return PIT_Y + 2.5 * math.sin(mx / 7.0 + 0.4)


def gh(mx, my):
    """The ground (m): the mine's yard, the pit falling away behind its rim, as deep as the base allows."""
    d = my - pit_edge(mx)
    return Z0 - (Z0 + 0.06 / S) * smooth(d / 4.0) + 0.3 * noise.noise(Vector((mx * 0.15, my * 0.15, 0.2)))


def in_pit(mx, my):
    return my > pit_edge(mx) + 0.5


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if in_pit(mx, my):
        return 1
    if my < -15.0 or abs(mx) > 19.0:
        return 2
    return 0


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['flGround'], M['flRock'], M['flGrass']], pick, rings=320, segs=900,
                   side=lambda z, x, y: 1 if in_pit(x / S + PL.ox, y / S + PL.oy) else 0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def corners(x0, y0, x1, y1, z0, z1):
    for cx in (x0, x1):
        for cy in (y0, y1):
            K.box('white', cx - 0.2, cy - 0.2, cx + 0.2, cy + 0.2, z0, z1)


def win(x, y, z, w, h, nx, ny):
    K.window(x, y, z, w, h, nx, ny, 'rect', frame='white', glass='glass', sill=True, bars=True, depth=0.28)


# ------------------------------------------------------------------ the shaft house: the board hall on its foundation, windows, the braced doors
HX0, HX1, HY0, HY1 = -6.0, 6.0, -4.0, 5.0
ZH = Z0 + 8.0
K.box('stone', HX0 - 0.15, HY0 - 0.15, HX1 + 0.15, HY1 + 0.15, Z0 - 0.5, Z0 + 0.7)
K.box('red', HX0, HY0, HX1, HY1, Z0 + 0.6, ZH)
corners(HX0, HY0, HX1, HY1, Z0 + 0.6, ZH)
K.band('white', rect(HX0, HY0, HX1, HY1), ZH - 0.75, ZH - 0.55, 0.06)
K.band('white', rect(HX0, HY0, HX1, HY1), ZH - 0.35, ZH, 0.4)
K.hip('slate', HX0 - 0.7, HY0 - 0.7, HX1 + 0.7, HY1 + 0.7, ZH - 0.05, 3.4, over=0.0)
K.opening('white', 0.0, HY0, Z0 + 0.6, 3.1, 4.0, 0.0, -1.0, 'rect', 0.3)
K.opening('doorRed', 0.0, HY0, Z0 + 0.6, 2.7, 3.7, 0.0, -1.0, 'rect', 0.36)
for sx in (-1, 1):                                       # the leaves' white Z-braces
    bar(f'brace{sx}', M['flWhite'], PL.p(sx * 1.25, HY0 - 0.2, Z0 + 0.8), PL.p(sx * 0.15, HY0 - 0.2, Z0 + 4.1), 0.13 * S)
    for z in (Z0 + 0.8, Z0 + 4.1):
        bar(f'rail{sx}{z:.0f}', M['flWhite'], PL.p(sx * 1.3, HY0 - 0.2, z), PL.p(sx * 0.1, HY0 - 0.2, z), 0.13 * S)
K.opening('white', 0.0, HY0, Z0 + 2.4, 0.08, 1.9, 0.0, -1.0, 'rect', 0.42)
win(0.0, HY0, Z0 + 4.9, 2.2, 0.8, 0.0, -1.0)
for x in (-4.3, 4.3):
    win(x, HY0, Z0 + 1.6, 1.1, 1.5, 0.0, -1.0)
for x in (-4.3, -1.9, 1.9, 4.3):
    win(x, HY0, Z0 + 5.3, 1.0, 1.4, 0.0, -1.0)
for y in (-1.9, 0.5, 2.9):
    win(HX0, y, Z0 + 1.6, 1.1, 1.5, -1.0, 0.0)
    win(HX0, y, Z0 + 5.3, 1.0, 1.4, -1.0, 0.0)
win(HX1, 3.2, Z0 + 1.6, 1.1, 1.5, 1.0, 0.0)

# ------------------------------------------------------------------ the shaft tower: storeys of windows, the louvred wheel house, cornice, flared spire, vane
TW = 3.0
TC = (0.0, 0.5)
ZT1 = Z0 + 24.0
tx0, ty0, tx1, ty1 = TC[0] - TW, TC[1] - TW, TC[0] + TW, TC[1] + TW
K.box('red', tx0, ty0, tx1, ty1, ZH - 0.5, ZT1)
corners(tx0, ty0, tx1, ty1, ZH + 0.4, ZT1)
for z in (ZH + 1.6, Z0 + 14.6, Z0 + 19.4):
    K.string_course('white', rect(tx0, ty0, tx1, ty1), z, out=0.18, h=0.28)
K.cornice('white', rect(tx0, ty0, tx1, ty1), ZT1 + 0.1, out=0.55, h=0.75)
for nx, ny in ((0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    fx, fy = TC[0] + nx * TW, TC[1] + ny * TW
    for z in (Z0 + 11.4, Z0 + 16.2):
        for u in (-1.0, 1.0):
            win(fx - ny * u, fy + nx * u, z, 0.8, 1.3, nx, ny)
    K.opening('white', fx, fy, Z0 + 20.0, 2.2, 3.0, nx, ny, 'round', 0.3)
    K.opening('louvre', fx, fy, Z0 + 20.2, 1.8, 2.6, nx, ny, 'round', 0.4)
K.hip('slate', tx0 - 0.75, ty0 - 0.75, tx1 + 0.75, ty1 + 0.75, ZT1 + 0.1, 1.5, over=0.0)
K.hip('slate', tx0 + 0.15, ty0 + 0.15, tx1 - 0.15, ty1 - 0.15, ZT1 + 0.6, 7.8, over=0.0)
lathe('towerBall', M['flIron'], [(0.0, 0.0), (0.25 * S, 0.12 * S), (0.27 * S, 0.32 * S), (0.0, 0.55 * S)], PL.p(TC[0], TC[1], ZT1 + 8.3), segs=12, smooth=True)
bar('towerRod', M['flIron'], PL.p(TC[0], TC[1], ZT1 + 8.0), PL.p(TC[0], TC[1], ZT1 + 10.4), 0.06 * S)
bar('towerVane', M['flIron'], PL.p(TC[0], TC[1], ZT1 + 9.9), PL.p(TC[0] + 1.1, TC[1], ZT1 + 9.9), 0.16 * S)

# ------------------------------------------------------------------ the covered gallery sloping to the winding shed on braced trestles
GX0, GX1, GY = HX1, 16.0, -1.0
ZG0, ZG1 = ZH - 2.6, Z0 + 3.0                           # the gallery's floor at either end


def gallery_z(x):
    return ZG0 + (ZG1 - ZG0) * (x - GX0) / (GX1 - GX0)


def slope_prism(role, prof):
    """A solid along the gallery: its cross-section prof as (across, up) points, carried down the slope."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(GX1 + 0.3, GY + a, gallery_z(GX1 + 0.3) + b)) for a, b in prof],
              [bm.verts.new(PL.p(GX0 - 0.2, GY + a, gallery_z(GX0 - 0.2) + b)) for a, b in prof])


slope_prism('red', [(-1.3, 0.0), (1.3, 0.0), (1.3, 2.6), (-1.3, 2.6)])
slope_prism('white', [(-1.4, -0.35), (1.4, -0.35), (1.4, 0.05), (-1.4, 0.05)])
slope_prism('slate', [(-1.75, 2.45), (1.75, 2.45), (0.0, 3.5)])
for x in (8.6, 11.0, 13.4):
    win(x, GY - 1.3, gallery_z(x) + 1.0, 0.7, 0.8, 0.0, -1.0)
for k, x in enumerate((8.4, 11.2, 14.0)):
    zt = gallery_z(x) - 0.35
    for sy in (-1.0, 1.0):
        bar(f'leg{k}{sy}', M['flTimber'], PL.p(x, GY + sy * 1.1, gh(x, GY + sy * 1.1) - 0.2), PL.p(x, GY + sy * 1.1, zt), 0.3 * S)
    zb = gh(x, GY) + 0.4
    bar(f'braceA{k}', M['flTimber'], PL.p(x, GY - 1.1, zb), PL.p(x, GY + 1.1, zt - 0.3), 0.18 * S)
    bar(f'braceB{k}', M['flTimber'], PL.p(x, GY + 1.1, zb), PL.p(x, GY - 1.1, zt - 0.3), 0.18 * S)
    bar(f'beam{k}', M['flTimber'], PL.p(x, GY - 1.4, zt - 0.1), PL.p(x, GY + 1.4, zt - 0.1), 0.25 * S)

# ------------------------------------------------------------------ the winding shed, the miner's cottage
WX0, WX1, WY0, WY1 = 16.0, 21.2, -4.2, 1.8
ZW = Z0 + 4.3
K.box('stone', WX0 - 0.12, WY0 - 0.12, WX1 + 0.12, WY1 + 0.12, Z0 - 0.5, Z0 + 0.5)
K.box('red', WX0, WY0, WX1, WY1, Z0 + 0.45, ZW)
corners(WX0, WY0, WX1, WY1, Z0 + 0.45, ZW)
K.prism_x('red', WX0, WX1, [(WY0, ZW), (WY1, ZW), ((WY0 + WY1) / 2, ZW + 2.4)])
K.prism_x('slate', WX0 - 0.4, WX1 + 0.4, [(WY0 - 0.5, ZW - 0.12), (WY1 + 0.5, ZW - 0.12), ((WY0 + WY1) / 2, ZW + 2.65)])
K.box('white', WX0 - 0.4, WY0 - 0.55, WX1 + 0.4, WY0 - 0.05, ZW - 0.35, ZW - 0.1)
for x in (17.4, 19.8):
    win(x, WY0, Z0 + 1.6, 1.0, 1.3, 0.0, -1.0)
K.opening('white', WX1, -1.2, Z0 + 0.45, 1.3, 2.4, 1.0, 0.0, 'rect', 0.26)
K.opening('doorRed', WX1, -1.2, Z0 + 0.45, 1.0, 2.2, 1.0, 0.0, 'rect', 0.32)
K.chimney(19.6, (WY0 + WY1) / 2, ZW + 1.4, 2.0, w=0.8, role='brick', cap='slate')

CX0, CX1, CY0, CY1 = -16.5, -10.5, -9.0, -4.6
ZC = Z0 + 2.9
K.box('stone', CX0 - 0.12, CY0 - 0.12, CX1 + 0.12, CY1 + 0.12, Z0 - 0.5, Z0 + 0.45)
K.box('red', CX0, CY0, CX1, CY1, Z0 + 0.4, ZC)
corners(CX0, CY0, CX1, CY1, Z0 + 0.4, ZC)
K.prism_x('red', CX0, CX1, [(CY0, ZC), (CY1, ZC), ((CY0 + CY1) / 2, ZC + 1.85)])
K.prism_x('slate', CX0 - 0.35, CX1 + 0.35, [(CY0 - 0.45, ZC - 0.12), (CY1 + 0.45, ZC - 0.12), ((CY0 + CY1) / 2, ZC + 2.1)])
K.box('white', CX0 - 0.35, CY0 - 0.5, CX1 + 0.35, CY0 - 0.05, ZC - 0.32, ZC - 0.1)
for x in (-15.2, -13.6):
    win(x, CY0, Z0 + 1.2, 0.8, 1.0, 0.0, -1.0)
K.opening('white', -11.8, CY0, Z0 + 0.4, 1.1, 2.1, 0.0, -1.0, 'rect', 0.24)
K.opening('door', -11.8, CY0, Z0 + 0.4, 0.85, 1.9, 0.0, -1.0, 'rect', 0.3)
win(CX0, (CY0 + CY1) / 2, ZC + 0.3, 0.55, 0.6, -1.0, 0.0)
K.chimney(-12.6, (CY0 + CY1) / 2, ZC + 0.9, 1.6, w=0.7, role='white', cap='slate')

# ------------------------------------------------------------------ the rails out of the shaft house and a mine tub on them
for sx in (-0.5, 0.5):
    bar(f'rail{sx}', M['flIron'], PL.p(sx, HY0 + 0.2, Z0 + 0.12), PL.p(sx, -14.5, gh(sx, -14.5) + 0.12), 0.09 * S)
y = HY0 - 0.4
while y > -14.5:
    K.box('timber', -0.85, y - 0.12, 0.85, y + 0.12, gh(0.0, y) - 0.1, gh(0.0, y) + 0.06)
    y -= 0.8
K.box('iron', -0.75, -9.4, 0.75, -7.6, Z0 + 0.35, Z0 + 1.25)
K.box('ochre', -0.62, -9.25, 0.62, -7.75, Z0 + 1.2, Z0 + 1.35)
for wy in (-9.1, -7.9):
    for sx in (-0.5, 0.5):
        K.box('iron', sx - 0.08, wy - 0.22, sx + 0.08, wy + 0.22, Z0 + 0.1, Z0 + 0.5)

# ------------------------------------------------------------------ the pit's rim: rock ledges, the fence, the viewing platform
for k in range(11):
    x = -20.0 + k * 3.9 + rng.uniform(-0.8, 0.8)
    y = pit_edge(x) + rng.uniform(1.0, 3.2)
    if math.hypot(x, y) < 23.5:
        K.blob('rock', x, y, gh(x, y) + 0.1, rng.uniform(1.0, 1.8), rng.uniform(0.55, 0.8))
for k in range(30):
    x = -21.0 + k * 1.45
    y = pit_edge(x) - 0.6
    if math.hypot(x, y) < 25.5 and not -5.4 < x < -0.6:
        z = gh(x, y)
        cylinder(f'post{k}', M['flWhite'], 0.08 * S, 1.2 * S, PL.p(x, y, z - 0.1), segs=6)
        x1 = x + 1.45
        y1 = pit_edge(x1) - 0.6
        if math.hypot(x1, y1) < 25.5 and not -5.4 < x1 < -0.6:
            for zr in (0.55, 1.05):
                bar(f'fence{k}{zr}', M['flWhite'], PL.p(x, y, z + zr), PL.p(x1, y1, gh(x1, y1) + zr), 0.06 * S)
PX0, PX1 = -5.0, -1.0
PY0 = pit_edge(-3.0) - 1.0
PY1 = PY0 + 4.5
K.box('timber', PX0, PY0, PX1, PY1, Z0 + 0.15, Z0 + 0.4)
for x in (PX0 + 0.15, PX1 - 0.15):
    for y in (PY0 + 1.5, PY1 - 0.15):
        K.box('timber', x - 0.12, y - 0.12, x + 0.12, y + 0.12, gh(x, y) - 0.3, Z0 + 0.15)
    bar(f'deckRail{x:.0f}', M['flWhite'], PL.p(x, PY0, Z0 + 1.4), PL.p(x, PY1, Z0 + 1.4), 0.08 * S)
    for y in (PY0, PY0 + 1.5, PY0 + 3.0, PY1):
        K.box('white', x - 0.05, y - 0.05, x + 0.05, y + 0.05, Z0 + 0.4, Z0 + 1.4)
bar('deckRailEnd', M['flWhite'], PL.p(PX0, PY1, Z0 + 1.4), PL.p(PX1, PY1, Z0 + 1.4), 0.08 * S)

# ------------------------------------------------------------------ the slag heaps and the ochre, birches, lamps, people
heaps = []
for x, y, r in ((-17.0, 4.0, 4.0), (-12.0, 8.0, 3.2), (12.5, -11.5, 2.6)):
    heaps.append((PL.p(x, y, gh(x, y) - r * 0.08), r * S, 0.6))
blob_cloud('slag', M['flSlag'], heaps, subdivisions=3)
blob_cloud('ochre', M['flOchre'], [(PL.p(14.0, 8.0, gh(14.0, 8.0) - 0.3), 3.6 * S, 0.55)], subdivisions=3)
for j, (x, y) in enumerate(((-19.0, -10.0), (-8.0, -16.0), (8.0, -16.5), (21.0, 5.0))):
    p = PL.p(x, y, gh(x, y))
    tree(f'birch{j}', p.x, p.y, h=0.5, r=0.15, z=p.z, mat='flBirch')
    cylinder(f'birch{j}Bark', M['flBark'], 0.15 * 0.16, 0.5 * 0.5, (p.x, p.y, p.z), segs=10, r2=0.15 * 0.1)
for x, y in ((-3.0, -6.5), (5.5, -9.5)):
    K.lamp(x, y, 3.6)
K.people([(-1.6, -6.0, Z0), (2.2, -7.0, Z0), (-3.6, PY0 + 2.0, Z0 + 0.4), (-2.2, PY0 + 3.4, Z0 + 0.4), (7.0, -4.8, Z0), (-9.0, -7.2, Z0)],
         PL.people_scale() * 0.8, seed=5504)
K.build({'red': M['flRed'], 'white': M['flWhite'], 'slate': M['flSlate'], 'stone': M['flStone'], 'glass': M['flGlass'], 'timber': M['flTimber'],
         'louvre': M['flLouvre'], 'doorRed': M['flDoor'], 'door': M['door'], 'iron': M['flIron'], 'ochre': M['flOchre'], 'rock': M['flRock'],
         'brick': M['brick'], 'lampGlass': M['white'], 'shade': M['shadow'], 'trim': M['flWhite']})

# turned so the shaft house's doors and the gallery face the camera, the pit's rim behind
R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('falun')
