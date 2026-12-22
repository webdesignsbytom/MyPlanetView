# The Jelling mounds, runic stones and church, Denmark, in the high-quality look (hq.py, parts.py), laid out
# in metres: the whitewashed Romanesque church between the two royal mounds. Its nave and lower chancel under
# lead roofs with their standing seams, the west tower with its crow-stepped gables and blind niches, paired
# louvred belfry openings, the south porch with its own stepped gable and round-arched portal, deep-set
# round-headed windows, a granite plinth and eaves cornices; Harald Bluetooth's great rune stone and Gorm's
# smaller one by the south door; the churchyard of hedged Danish grave plots and raked gravel inside its
# whitewashed wall with a tiled coping and gate piers; lime trees, lamps, benches; the north mound rising
# behind, the white markers of the great ship setting in the lawns outside, people.
# The rune stones are drawn larger than they are (Harald's stone 3.7 m, Gorm's 2.2 m) so they read at map size.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P jelling.py -- jelling-1024.png 1024 jelling.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5409)
PL = Plan(0.066, origin=(1.0, 0.0))
S = PL.S
M['jlWhite'] = cavity(material('jlWhite', '#f3f0e9', 0.85, vary='#e6e1d6', vary_scale=9, bump=0.3, bump_scale=160), 0.02, 0.45)
M['jlNiche'] = cavity(material('jlNiche', '#d3cdc0', 0.9, vary='#c9c2b4', vary_scale=9), 0.02, 0.5)
M['jlLeadX'] = cavity(banded(material('jlLeadX', '#73787d', 0.55, vary='#686d73', vary_scale=12, metallic=0.3), 'X', 0.314 / (0.6 * S), strength=0.45), 0.02, 0.5)
M['jlLeadY'] = cavity(banded(material('jlLeadY', '#73787d', 0.55, vary='#686d73', vary_scale=12, metallic=0.3), 'Y', 0.314 / (0.6 * S), strength=0.45), 0.02, 0.5)
M['jlLead'] = material('jlLead', '#6a6f74', 0.5, metallic=0.35)
M['jlTileX'] = cavity(banded(material('jlTileX', '#a8533a', 0.75, vary='#964a34', vary_scale=9, bump=0.2, bump_scale=140), 'X', 0.314 / (0.22 * S), strength=0.45), 0.02, 0.5)
M['jlTileY'] = cavity(banded(material('jlTileY', '#a8533a', 0.75, vary='#964a34', vary_scale=9, bump=0.2, bump_scale=140), 'Y', 0.314 / (0.22 * S), strength=0.45), 0.02, 0.5)
M['jlGranite'] = cavity(rubble('jlGranite', '#8e887f', '#55514b', 0.55, 0.35, S, vary='#a39d93'), 0.02, 0.5)
M['jlRune'] = cavity(material('jlRune', '#8f8b84', 0.85, vary='#a39d94', vary_scale=6, bump=0.8, bump_scale=60), 0.02, 0.5)
M['jlLouvre'] = banded(material('jlLouvre', '#4b3b2f', 0.8), 'Z', 0.314 / (0.16 * S), strength=0.6)
M['jlGlass'] = material('jlGlass', '#2f3a44', 0.3, vary='#3d4a56', vary_scale=20)
M['jlHedge'] = material('jlHedge', '#3d6b30', 0.85, vary='#35602a', vary_scale=14, bump=0.6, bump_scale=220)
M['jlHead'] = material('jlHead', '#3b3c40', 0.3, vary='#4a4b50', vary_scale=10)
M['jlHeadPale'] = material('jlHeadPale', '#bcb7ad', 0.6, vary='#ada89e', vary_scale=10)
M['jlMarker'] = material('jlMarker', '#efede7', 0.7, vary='#e3e0d8', vary_scale=10)
M['jlFlowerR'] = material('jlFlowerR', '#c8443c', 0.7)
M['jlFlowerY'] = material('jlFlowerY', '#e3b93c', 0.7)
M['jlGrass'] = material('jlGrass', '#72a145', 0.9, vary='#679340', vary_scale=8, bump=0.3, bump_scale=240)
M['jlMound'] = material('jlMound', '#6b9a40', 0.9, vary='#62903b', vary_scale=6, bump=0.3, bump_scale=200)
M['jlGravel'] = material('jlGravel', '#cfc6b6', 0.93, vary='#c0b6a4', vary_scale=40, bump=0.6, bump_scale=700)
M['jlLeaf'] = material('jlLeaf', '#4f8236', 0.85, vary='#47752f', vary_scale=10, bump=0.3, bump_scale=90)
Z0 = 0.05


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def gh(mx, my):
    """The ground in metres: the churchyard flat, the north mound rising behind it and the south mound's
    foot in front, both cut straight at the base's edge."""
    north = 8.0 * smooth((34.0 - math.hypot(mx - 4.0, my - 44.0)) / 18.0)
    south = 6.0 * smooth((33.5 - math.hypot(mx + 6.0, my + 46.0)) / 16.0)
    return Z0 + north + south


def on_gravel(mx, my):
    return ((-15.9 < mx < 15.9 and -5.4 < my < 5.4)                       # the apron round the church
            or (abs(my + 9.0) < 0.9 and -15.8 < mx < 18.2)                 # the path along the south side
            or (abs(mx + 1.8) < 1.1 and my < -6.4)                         # the path from the gate to the porch
            or (-0.6 < mx < 7.4 and -12.0 < my < -8.0))                     # round the rune stones


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z > (Z0 + 0.3) * S:
        return 1
    if on_gravel(mx, my) and -12.2 < my:
        return 2
    if abs(mx + 1.8) < 1.1 and my < -12.2:
        return 2
    return 0


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['jlGrass'], M['jlMound'], M['jlGravel']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def plinth_and_eaves(outline, ze):
    """The granite plinth with its chamfer, and the white cornice under the eaves."""
    K.band('granite', outline, Z0 - 0.3, Z0 + 0.65, 0.22)
    K.band('granite', outline, Z0 + 0.64, Z0 + 0.8, 0.1)
    K.band('white', outline, ze - 0.55, ze - 0.28, 0.12)
    K.band('white', outline, ze - 0.29, ze, 0.26)


def lead_roof_x(x0, x1, y0, y1, ze, rise, over=0.45):
    """A lead roof along x, its standing seams down the slopes, the ridge roll and the verges' flashing."""
    cy = (y0 + y1) / 2
    K.prism_x('leadX', x0, x1, [(y0 - over, ze - 0.25), (y1 + over, ze - 0.25), (cy, ze + rise)])
    bar(f'ridge{x0:.0f}', M['jlLead'], PL.p(x0, cy, ze + rise + 0.02), PL.p(x1, cy, ze + rise + 0.02), 0.13 * S)
    for x in (x0, x1):
        for y in (y0 - over, y1 + over):
            bar(f'verge{x:.0f}{y:.0f}', M['jlLead'], PL.p(x, y, ze - 0.2), PL.p(x, cy, ze + rise + 0.05), 0.09 * S)
    n = int((x1 - x0) / 0.75)
    for j in range(1, n):
        x = x0 + (x1 - x0) * j / n
        for y in (y0 - over, y1 + over):
            bar(f'seam{x:.1f}{y:.0f}', M['jlLead'], PL.p(x, y, ze - 0.2), PL.p(x, cy, ze + rise), 0.07 * S)


def window(x, y, z, w, h, nx, ny):
    """A Romanesque window: round-headed, deep in its splayed reveal."""
    K.window(x, y, z, w, h, nx, ny, 'round', frame='niche', glass='glass', sill=False, bars=False, depth=0.5)


# ------------------------------------------------------------------ the nave and the chancel
NX0, NX1, NY = -8.0, 8.0, 4.0
ZN = Z0 + 6.5
K.box('white', NX0, -NY, NX1, NY, Z0 - 0.3, ZN)
plinth_and_eaves(rect(NX0, -NY, NX1, NY), ZN)
lead_roof_x(NX0, NX1 + 0.3, -NY, NY, ZN, 5.0)
K.prism_x('white', NX1 - 0.2, NX1 + 0.1, [(-NY, ZN), (NY, ZN), (0.0, ZN + 5.2)])          # the nave's east gable over the chancel
CX1, CY = 14.5, 3.2
ZC = Z0 + 5.4
K.box('white', NX1, -CY, CX1, CY, Z0 - 0.3, ZC)
plinth_and_eaves(rect(NX1, -CY, CX1, CY), ZC)
lead_roof_x(NX1, CX1 + 0.35, -CY, CY, ZC, 3.8, over=0.4)
K.prism_x('white', CX1 - 0.3, CX1, [(-CY, ZC), (CY, ZC), (0.0, ZC + 3.9)])
for x in (-5.2, 0.9, 5.2):
    for ny in (-1.0, 1.0):
        window(x, ny * NY, Z0 + 3.7, 0.75, 1.7, 0.0, ny)
for ny in (-1.0, 1.0):
    window(11.3, ny * CY, Z0 + 2.9, 0.65, 1.4, 0.0, ny)
window(CX1, 0.0, Z0 + 2.7, 0.7, 1.5, 1.0, 0.0)
K.portal(4.0, NY, Z0, 1.1, 2.2, 0.0, 1.0, orders=1, shape='round', frame='white', inner='niche', door='door')     # the walled-up north door

# ------------------------------------------------------------------ the south porch: its stepped gable, blind niches, the round-arched portal
PX0, PX1, PY = -3.3, -0.3, -NY - 2.6
ZP = Z0 + 3.2
K.box('white', PX0, PY, PX1, -NY + 0.1, Z0 - 0.3, ZP)
plinth_and_eaves(rect(PX0, PY, PX1, -NY), ZP)
K.prism_y('leadY', PY + 0.15, -NY + 0.3, [(PX0 - 0.35, ZP - 0.2), (PX1 + 0.35, ZP - 0.2), ((PX0 + PX1) / 2, ZP + 2.0)])
K.stepped_gable('white', PX0, PY, PX1, PY, ZP - 0.05, 2.3, steps=3, d0=-0.3, d1=0.2, coping='tileX')
for u, h in ((-0.8, 0.7), (0.0, 1.1), (0.8, 0.7)):
    K.opening('niche', (PX0 + PX1) / 2 + u, PY - 0.2, ZP + 0.3, 0.38, h, 0.0, -1.0, 'round', 0.12)
K.portal((PX0 + PX1) / 2, PY, Z0, 1.05, 2.1, 0.0, -1.0, orders=2, shape='round', frame='white', inner='niche', door='door', step=0.3)

# ------------------------------------------------------------------ the west tower: crow-stepped gables north and south, blind niches, belfry openings
TX0, TX1, TY = -14.5, NX0, 3.4
ZT = Z0 + 15.0
TCX = (TX0 + TX1) / 2
K.box('white', TX0, -TY, TX1 + 0.2, TY, Z0 - 0.3, ZT)
plinth_and_eaves(rect(TX0, -TY, TX1, TY), ZT)
K.string_course('white', rect(TX0, -TY, TX1, TY), ZT - 4.2, out=0.14, h=0.25)
K.prism_y('leadY', -TY + 0.25, TY - 0.25, [(TX0 - 0.3, ZT - 0.2), (TX1 + 0.3, ZT - 0.2), (TCX, ZT + 4.4)])
bar('towerRidge', M['jlLead'], PL.p(TCX, -TY + 0.3, ZT + 4.42), PL.p(TCX, TY - 0.3, ZT + 4.42), 0.13 * S)
for j in range(1, 8):
    y = -TY + 0.25 + (2 * TY - 0.5) * j / 8
    for x in (TX0 - 0.3, TX1 + 0.3):
        bar(f'towerSeam{j}{x:.0f}', M['jlLead'], PL.p(x, y, ZT - 0.15), PL.p(TCX, y, ZT + 4.4), 0.07 * S)
for ny in (-1.0, 1.0):
    xa, xb = (TX0, TX1) if ny < 0 else (TX1, TX0)
    K.stepped_gable('white', xa, ny * TY, xb, ny * TY, ZT - 0.05, 4.8, steps=5, d0=-0.4, d1=0.3, coping='tileX')
    for u, h in ((-2.1, 1.2), (-1.05, 2.1), (0.0, 2.9), (1.05, 2.1), (2.1, 1.2)):
        K.opening('niche', TCX + u, ny * (TY + 0.3), ZT + 0.35, 0.5, h, 0.0, ny, 'round', 0.14)


def belfry(cx, cy, nx, ny, z):
    """A pair of round-arched belfry openings with louvres, a colonette between them, in a shallow recess."""
    tx, ty = -ny, nx
    K.opening('niche', cx, cy, z - 0.25, 2.6, 2.05, nx, ny, 'round', 0.3)
    for s in (-1, 1):
        K.opening('louvre', cx + tx * s * 0.62, cy + ty * s * 0.62, z, 0.85, 1.5, nx, ny, 'round', 0.42)
    K.opening('white', cx, cy, z, 0.2, 1.05, nx, ny, 'rect', 0.5)
    K.opening('white', cx, cy, z + 1.05, 0.42, 0.2, nx, ny, 'rect', 0.52)


for nx, ny, cx, cy in ((0.0, -1.0, TCX, -TY), (0.0, 1.0, TCX, TY), (-1.0, 0.0, TX0, 0.0), (1.0, 0.0, TX1 + 0.2, 0.0)):
    belfry(cx, cy, nx, ny, ZT - 3.3)
window(TX0, 0.0, Z0 + 5.2, 0.7, 1.6, -1.0, 0.0)
for ny in (-1.0, 1.0):
    window(TCX, ny * TY, Z0 + 7.6, 0.4, 1.0, 0.0, ny)

# ------------------------------------------------------------------ the rune stones by the south door, each on its granite base
K.box('granite', 0.2, -11.8, 3.4, -8.9, Z0 - 0.2, Z0 + 0.25)
K.box('granite', 4.4, -11.2, 6.4, -9.3, Z0 - 0.2, Z0 + 0.2)
lathe('haraldStone', M['jlRune'], [(1.75 * S, 0.0), (1.68 * S, 1.7 * S), (1.2 * S, 3.1 * S), (0.42 * S, 3.6 * S), (0.0, 3.7 * S)], PL.p(1.8, -10.35, Z0 + 0.2), segs=3, smooth=False)
lathe('gormStone', M['jlRune'], [(0.8 * S, 0.0), (0.72 * S, 1.3 * S), (0.42 * S, 2.05 * S), (0.0, 2.2 * S)], PL.p(5.4, -10.25, Z0 + 0.15), segs=5, smooth=False)


# ------------------------------------------------------------------ the churchyard: hedged grave plots, headstones, flowers
def plot(x, yf, s, k):
    """A grave plot: its clipped hedge round three sides, raked gravel, the headstone and flowers; its open
    front at yf on the path, running back the way s points (1 north, -1 south)."""
    w, d = 2.0, 2.2
    yb = yf + s * d
    ya, yz = min(yf, yb), max(yf, yb)
    K.box('hedge', x - w / 2, yb - 0.15, x + w / 2, yb + 0.15, Z0 - 0.1, Z0 + 0.55)
    for sx in (-1, 1):
        K.box('hedge', x + sx * w / 2 - 0.15, ya, x + sx * w / 2 + 0.15, yz, Z0 - 0.1, Z0 + 0.55)
    K.box('gravel', x - w / 2 + 0.15, ya, x + w / 2 - 0.15, yz, Z0 - 0.1, Z0 + 0.04)
    hy = yb - s * 0.45
    hw, hh = rng.uniform(0.32, 0.42), rng.uniform(0.65, 0.95)
    K.box('head' if k % 3 else 'headPale', x - hw, hy - 0.08, x + hw, hy + 0.08, Z0, Z0 + hh)
    K.blob('flowerR' if k % 2 else 'flowerY', x - 0.4, hy - s * 0.5, Z0 + 0.1, 0.22, 0.6)
    K.blob('hedge', x + 0.45, hy - s * 0.55, Z0 + 0.1, 0.25, 0.7)


k = 0
for xs, yf, s in (((-14.5, -12.3, -10.1, -7.9, -5.7), -8.1, 1), ((1.2, 3.4, 5.6, 7.8, 10.0, 12.2, 14.4, 16.6), -8.1, 1),
                  ((-14.5, -12.3, -10.1, -7.9, -5.7), -9.9, -1), ((8.6, 10.8, 13.0, 15.2), -9.9, -1),
                  ([-14.5 + 2.2 * j for j in range(15)], 5.6, 1)):
    for x in xs:
        plot(x, yf, s, k)
        k += 1

# ------------------------------------------------------------------ the churchyard wall: whitewashed, its tiled coping, the gate piers
WALL = [(-16.0, -12.5), (18.5, -12.5), (18.5, 10.0), (-16.0, 10.0)]
GATE = -1.8
for (x0, y0), (x1, y1) in zip(WALL, WALL[1:] + WALL[:1]):
    if abs(y1 - y0) < 0.1:
        spans = [(min(x0, x1), GATE - 1.6), (GATE + 1.6, max(x0, x1))] if y0 < 0 else [(min(x0, x1), max(x0, x1))]
        for a, b in spans:
            K.box('white', a - 0.3, y0 - 0.3, b + 0.3, y0 + 0.3, Z0 - 0.3, Z0 + 1.25)
            K.prism_x('tileX', a - 0.35, b + 0.35, [(y0 - 0.42, Z0 + 1.2), (y0 + 0.42, Z0 + 1.2), (y0, Z0 + 1.55)])
    else:
        a, b = min(y0, y1), max(y0, y1)
        K.box('white', x0 - 0.3, a - 0.3, x0 + 0.3, b + 0.3, Z0 - 0.3, Z0 + 1.25)
        K.prism_y('tileY', a - 0.35, b + 0.35, [(x0 - 0.42, Z0 + 1.2), (x0 + 0.42, Z0 + 1.2), (x0, Z0 + 1.55)])
for sx in (-1, 1):
    gx = GATE + sx * 1.6
    K.box('white', gx - 0.45, -12.95, gx + 0.45, -12.05, Z0 - 0.3, Z0 + 2.0)
    K.box('white', gx - 0.55, -13.05, gx + 0.55, -11.95, Z0 + 2.0, Z0 + 2.15)
    K.hip('tileX', gx - 0.55, -13.05, gx + 0.55, -11.95, Z0 + 2.15, 0.55, over=0.0)

# ------------------------------------------------------------------ the ship setting's white markers in the lawns outside, trees, lamps, benches, people
for xc, bend in ((-19.0, 0.004), (20.3, -0.004)):
    for j in range(-4, 5):
        y = j * 2.6
        x = xc + bend * y * y
        if math.hypot(x - PL.ox, y - PL.oy) < 21.8:
            K.box('marker', x - 0.25, y - 0.35, x + 0.25, y + 0.35, gh(x, y) - 0.2, gh(x, y) + 0.55)
for j, (x, y, h, r) in enumerate(((16.0, -6.6, 0.6, 0.23), (-13.4, 7.8, 0.6, 0.24), (16.2, 7.6, 0.62, 0.24),
                                  (6.0, 13.5, 0.5, 0.2))):
    p = PL.p(x, y, gh(x, y))
    tree(f'lime{j}', p.x, p.y, h=h, r=r, z=p.z, mat='jlLeaf')
for x in (-3.2, -0.4):
    K.lamp(x, -11.0, 3.4)
for x0 in (-11.0, 10.0):
    K.box('wood', x0, -9.75, x0 + 1.8, -9.35, Z0 + 0.42, Z0 + 0.5)
    K.box('wood', x0, -9.4, x0 + 1.8, -9.32, Z0 + 0.5, Z0 + 0.95)
    for x in (x0 + 0.15, x0 + 1.55):
        K.box('iron', x, -9.7, x + 0.1, -9.35, Z0, Z0 + 0.42)
K.people([(-1.4, -14.8, Z0), (-2.3, -10.5, Z0), (2.9, -8.6, Z0), (6.4, -8.4, Z0), (-6.0, -9.0, Z0), (11.6, -9.0, Z0), (-1.6, -7.4, Z0),
          (5.0, 15.5, gh(5.0, 15.5))], PL.people_scale() * 0.8, seed=5409)
K.build({'white': M['jlWhite'], 'niche': M['jlNiche'], 'leadX': M['jlLeadX'], 'leadY': M['jlLeadY'], 'tileX': M['jlTileX'], 'tileY': M['jlTileY'],
         'granite': M['jlGranite'], 'louvre': M['jlLouvre'], 'glass': M['jlGlass'], 'gravel': M['jlGravel'], 'hedge': M['jlHedge'],
         'head': M['jlHead'], 'headPale': M['jlHeadPale'], 'flowerR': M['jlFlowerR'], 'flowerY': M['jlFlowerY'], 'marker': M['jlMarker'],
         'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white'], 'wood': M['wood'], 'shade': M['shadow'], 'trim': M['jlWhite']})

# turned so the south side, its porch and the rune stones face the camera, the tower to the left
R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('jelling')
