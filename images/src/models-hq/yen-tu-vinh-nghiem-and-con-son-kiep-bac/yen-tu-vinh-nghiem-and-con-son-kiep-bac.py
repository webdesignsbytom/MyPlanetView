# Yen Tu, Vinh Nghiem and Con Son–Kiep Bac, Vietnam, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres: Vinh Nghiem pagoda at Duc La (Bac Giang), the Truc Lam school's seat and keeper of its
# woodblocks, standing for the serial site. On one axis running back from the gate: the three-way gate (tam
# quan) on its stone platform with dragon balustrades down its steps; the avenue of old pines; the front court
# with its bronze censer, the stele house with the six-faced stele of 1606 on one side and the garden of monks'
# stupas facing it; the main block in its 工 plan (the worship hall, the incense hall, the upper sanctuary); the
# first patriarchs' house behind it in the same plan, smaller and lower; the two-storey bell tower of eight roofs
# at the back, its bronze bell hanging in the open upper storey; the woodblock store and the monks' house either
# side of the inner court. North Vietnamese timber halls: lime-washed walls, lacquered door panels behind a row of
# dark ironwood columns, heavy roofs of old brown tiles curving hollow to the four upturned corners, dragon tails
# at the ridges' ends and the moon between them; brick-tiled courts; the bamboo hedge round the grounds; people.
# Liberties: the axis shortened (the gate stands over 100 m out in life), the side halls placed by the general
# plan of such pagodas, the second patriarchs' house left out.
# Run: blender -b --factory-startup -P yen-tu-vinh-nghiem-and-con-son-kiep-bac.py -- out-1024.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise

setup(base=False)
rng = random.Random(1606)
PL = Plan(0.027, origin=(0.0, 10.0))
S = PL.S
PLN = 0.6                                       # the halls' stone platforms
GY = -36.0                                      # the gate
BY = 56.5                                       # the bell tower

M['vnTile'] = material('vnTile', '#6c5a4c', 0.7, vary='#5d4d41', vary_scale=14, bump=0.12, bump_scale=200)
M['vnRidge'] = material('vnRidge', '#9a8f80', 0.75, vary='#8a7f70', vary_scale=14)
M['vnWall'] = material('vnWall', '#e8dfc9', 0.85, vary='#dcd1b8', vary_scale=18, bump=0.1, bump_scale=200)
M['vnWood'] = material('vnWood', '#4b3426', 0.7, vary='#3f2c20', vary_scale=20)
M['vnDoor'] = material('vnDoor', '#7a4a2e', 0.55, vary='#6d4129', vary_scale=20)
M['vnStone'] = material('vnStone', '#a49d90', 0.85, vary='#968f82', vary_scale=20, bump=0.25, bump_scale=200)
M['vnBrick'] = material('vnBrick', '#9d6a4d', 0.9, vary='#8e5d42', vary_scale=25, bump=0.2, bump_scale=200)
M['vnStupa'] = material('vnStupa', '#a8977a', 0.9, vary='#968568', vary_scale=14, bump=0.3, bump_scale=200)
M['vnPave'] = material('vnPave', '#b5704f', 0.9, vary='#a86549', vary_scale=10, bump=0.2, bump_scale=300)
M['vnGravel'] = material('vnGravel', '#cdbd98', 0.95, vary='#c0b08a', vary_scale=12, bump=0.4, bump_scale=300)
M['vnDark'] = material('vnDark', '#2a221c', 0.9)
M['vnGold'] = material('vnGold', '#c9a24a', 0.35, metallic=0.8)
M['vnBronze'] = material('vnBronze', '#5f4b30', 0.4, metallic=0.7)
PINES = ('#2f5a34', '#3a6a3c', '#284d2e')
BAMBOO = ('#7da744', '#6e9a3e', '#8cb54e')
OLD = ('#3d6b2e', '#4a7a35', '#335c28')
FRANGIPANI = ('#5f8f3c', '#6c9c45', '#557f36')


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def paved(mx, my):
    """The brick-tiled ground: the road through the gate, the courts, the inner court, the bell tower's yard."""
    return ((abs(mx) < 2.4 and my < -13.0) or (abs(mx) < 17.0 and -13.0 <= my < -5.0)
            or (abs(mx) < 16.5 and -5.0 <= my < 15.0) or (abs(mx) < 27.5 and 15.0 <= my < 44.0)
            or (abs(mx) < 16.5 and 44.0 <= my < 51.0) or (abs(mx) < 7.5 and 51.0 <= my < 62.0)
            or (-27.0 < mx < -18.0 and -13.5 < my < -4.5))


def stupa_garden(mx, my):
    return 15.0 < mx < 31.0 and -27.0 < my < -8.0


# ------------------------------------------------------------------ the ground: grass, the brick courts, the stupa garden's gravel
class Grounds(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > PLINTH_R - 0.03:
            return 0
        mx, my = to_m(x, y)
        if paved(mx, my):
            return self.i['pave']
        if stupa_garden(mx, my):
            return self.i['gravel']
        return 0


land = Grounds(base=lambda x, y: 0.0, grass=('#6f9a43', '#78a34b'), earth='#7a6446')
land.i = {'pave': land.mat(M['vnPave']), 'gravel': land.mat(M['vnGravel'])}
land.build(rings=320, segs=1000)

K = Kit(PL)


def moon(name, cx, cy, z):
    """The moon on a ridge's middle, a disc standing on it facing the front."""
    cylinder(name, M['vnRidge'], 0.55 * S, 0.25 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(PL.p(cx, cy + 0.12, z)) @ Matrix.Rotation(math.radians(90), 4, 'X'))


def turned_roof(name, cx, cy, z0, length, depth, ridge, h, kick, **kw):
    """An east_roof with its ridge along y: drawn along x, then turned a quarter about its middle."""
    before = set(bpy.data.objects)
    K.east_roof(name, M['vnTile'], cx, cy, z0, length, depth, ridge, h, kick, **kw)
    piv = PL.p(cx, cy, 0.0)
    turn = Matrix.Translation(piv) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation(-piv)
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = turn @ ob.matrix_world


def hall(name, cx, cy, w, d, wall_h, roof_h, kick, bays, steps=True, plaque=False):
    """A timber hall facing -y on its stone platform: the row of ironwood columns under the eaves, the
    lacquered door panels behind with their mullions, round windows in the ends, the tiled roof."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    zt = PLN + wall_h
    K.box('stone', x0 - 1.0, y0 - 1.4, x1 + 1.0, y1 + 1.0, -0.2, PLN)
    if steps:
        for k in range(3):
            K.box('stone', cx - 3.2, y0 - 1.4 - 0.45 * (k + 1), cx + 3.2, y0 - 1.3 - 0.45 * k, -0.2, PLN * (3 - k) / 4)
    K.box('wall', x0, y0 + 1.3, x1, y1, PLN, zt)
    bw = w / bays
    for k in range(bays + 1):
        x = min(max(x0 + k * bw, x0 + 0.25), x1 - 0.25)
        K.box('wood', x - 0.22, y0 + 0.08, x + 0.22, y0 + 0.52, PLN, zt)
    K.box('wood', x0, y0 + 0.05, x1, y0 + 0.55, zt - 0.45, zt)
    for k in range(bays):
        x = x0 + (k + 0.5) * bw
        K.opening('door', x, y0 + 1.3, PLN + 0.1, bw - 0.8, wall_h - 0.8, 0.0, -1.0, 'rect', 0.16)
        for j in (-1, 0, 1):
            K.opening('wood', x + j * (bw - 0.8) / 3.2, y0 + 1.3, PLN + 0.1, 0.12, wall_h - 0.8, 0.0, -1.0, 'rect', 0.22)
    if plaque:
        K.opening('gold', cx, y0 + 1.3, zt - 0.62, 3.0, 0.48, 0.0, -1.0, 'rect', 0.2)
    for sx, xx in ((-1.0, x0), (1.0, x1)):
        K.opening('dark', xx, cy + 0.6, PLN + 1.2, 1.1, 1.1, sx, 0.0, 'round', 0.2)
    K.east_roof(name + 'Roof', M['vnTile'], cx, cy + 0.2, zt + 0.15, w + 3.6, d + 4.0, max(1.0, w - d - 1.0), roof_h, kick,
                ridge_h=0.9, roll_r=0.13, roll_step=0.75, ends='chiwen', ends_mat=M['vnRidge'])
    moon(name + 'Moon', cx, cy + 0.2, zt + 0.15 + roof_h + 1.2)


def connector(name, cx, y0, y1, w, wall_h, roof_h):
    """The hall joining two halls of a 工 plan, its ridge running between them."""
    K.box('stone', cx - w / 2 - 0.8, y0, cx + w / 2 + 0.8, y1, -0.2, PLN - 0.03)
    K.box('wall', cx - w / 2, y0, cx + w / 2, y1, PLN - 0.03, PLN + wall_h)
    for sx in (-1.0, 1.0):
        K.opening('door', cx + sx * w / 2, (y0 + y1) / 2, PLN + 0.1, 1.6, wall_h - 0.9, sx, 0.0, 'rect', 0.16)
    turned_roof(name + 'Roof', cx, (y0 + y1) / 2, PLN + wall_h + 0.15, y1 - y0 + 2.6, w + 3.2, 2.0, roof_h, 0.5,
                ridge_h=0.6, roll_r=0.12, roll_step=0.75)


def side_hall(name, cx, cy, length, depth, wall_h, roof_h, kick, bays, face):
    """A long hall along y, its front (columns, doors) facing the inner court: +x when face is 1."""
    x0, x1, y0, y1 = cx - depth / 2, cx + depth / 2, cy - length / 2, cy + length / 2
    zt = PLN + wall_h
    xf = x1 if face > 0 else x0
    K.box('stone', x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0, -0.2, PLN)
    K.box('wall', min(xf - face * 1.3, xf - face * depth), y0, max(xf - face * 1.3, xf - face * depth), y1, PLN, zt)
    bw = length / bays
    for k in range(bays + 1):
        y = min(max(y0 + k * bw, y0 + 0.25), y1 - 0.25)
        xc = xf - face * 0.3
        K.box('wood', xc - 0.22, y - 0.22, xc + 0.22, y + 0.22, PLN, zt)
    K.box('wood', xf - face * 0.55, y0, xf - face * 0.05, y1, zt - 0.45, zt)
    for k in range(bays):
        y = y0 + (k + 0.5) * bw
        K.opening('door', xf - face * 1.3, y, PLN + 0.1, bw - 0.8, wall_h - 0.8, face, 0.0, 'rect', 0.16)
        for j in (-1, 0, 1):
            K.opening('wood', xf - face * 1.3, y + j * (bw - 0.8) / 3.2, PLN + 0.1, 0.12, wall_h - 0.8, face, 0.0, 'rect', 0.22)
    turned_roof(name + 'Roof', cx + face * 0.2, cy, zt + 0.15, length + 3.6, depth + 4.0, max(1.0, length - depth - 1.0), roof_h, kick,
                ridge_h=0.8, roll_r=0.13, roll_step=0.75, ends='chiwen', ends_mat=M['vnRidge'])


# ------------------------------------------------------------------ the gate: three ways, the middle one under two tiers of roof
K.box('stone', -7.2, GY - 2.8, 7.2, GY + 2.8, -0.2, 0.9)
for k in range(4):
    z = 0.9 * (4 - k) / 5
    K.box('stone', -2.6, GY - 2.8 - 0.45 * (k + 1), 2.6, GY - 2.7 - 0.45 * k, -0.2, z)
    K.box('stone', -2.6, GY + 2.7 + 0.45 * k, 2.6, GY + 2.8 + 0.45 * (k + 1), -0.2, z)
for sx in (-1.0, 1.0):                                                     # the dragon balustrades down the front steps
    K.prism_x('stone', sx * 2.6 - 0.32, sx * 2.6 + 0.32, [(GY - 4.75, -0.2), (GY - 2.7, -0.2), (GY - 2.7, 1.7), (GY - 3.3, 1.7), (GY - 4.75, 0.55)])
    K.blob('stone', sx * 2.6, GY - 4.55, 0.85, 0.42, 1.1)
K.box('wall', -2.4, GY - 2.0, 2.4, GY + 2.0, 0.9, 4.9)
K.box('wall', -6.6, GY - 1.8, 6.6, GY + 1.8, 0.9, 3.7)
for x in (-6.6, -2.4, 2.4, 6.6):                                           # brick piers at the bays' corners
    for y in (GY - 1.8, GY + 1.8):
        K.box('brick', x - 0.38, y - 0.38, x + 0.38, y + 0.38, 0.9, 3.75 if abs(x) > 3 else 4.95)
for ny in (-1.0, 1.0):
    K.opening('dark', 0.0, GY + ny * 2.0, 0.9, 2.2, 3.0, 0.0, ny, 'round', 0.3)
    for sx in (-1.0, 1.0):
        K.opening('dark', sx * 4.5, GY + ny * 1.8, 0.9, 1.3, 2.2, 0.0, ny, 'round', 0.3)
K.box('wall', -1.9, GY - 1.6, 1.9, GY + 1.6, 4.8, 6.75)                     # the upper storey
K.opening('wood', 0.0, GY - 1.6, 5.5, 2.4, 0.9, 0.0, -1.0, 'rect', 0.2)
K.opening('gold', 0.0, GY - 1.6, 5.62, 2.0, 0.66, 0.0, -1.0, 'rect', 0.26)
for sx in (-1.0, 1.0):
    K.east_roof(f'gateSide{sx:+.0f}', M['vnTile'], sx * 4.6, GY, 3.8, 5.4, 5.6, 1.6, 1.5, 0.75, ridge_h=0.6, roll_r=0.11, roll_step=0.7,
                ends='chiwen', ends_mat=M['vnRidge'])
K.east_roof('gateLow', M['vnTile'], 0.0, GY, 4.95, 7.0, 6.4, 2.0, 1.2, 0.8, ridge_h=0.5, roll_r=0.11, roll_step=0.7)
K.east_roof('gateHigh', M['vnTile'], 0.0, GY, 6.85, 6.2, 5.2, 2.2, 2.0, 1.0, ridge_h=0.7, roll_r=0.11, roll_step=0.7, ends='chiwen', ends_mat=M['vnRidge'])

# ------------------------------------------------------------------ the front court: the censer, the stele house, the monks' stupas
K.box('stone', -0.8, -10.8, 0.8, -9.2, -0.2, 0.9)
lathe('censer', M['vnBronze'], [(0.0, 0.0), (0.5 * S, 0.0), (0.68 * S, 0.35 * S), (0.56 * S, 0.75 * S), (0.64 * S, 0.85 * S), (0.0, 0.85 * S)],
      PL.p(0.0, -10.0, 0.9), segs=16, smooth=True)
SX, SY = -22.5, -9.0
K.box('stone', SX - 2.6, SY - 2.6, SX + 2.6, SY + 2.6, -0.2, 0.4)
for px in (-1.7, 1.7):
    for py in (-1.7, 1.7):
        K.box('brick', SX + px - 0.3, SY + py - 0.3, SX + px + 0.3, SY + py + 0.3, 0.4, 3.15)
K.box('stone', SX - 0.8, SY - 0.8, SX + 0.8, SY + 0.8, 0.4, 0.7)
cylinder('stele', M['vnStone'], 0.5 * S, 2.1 * S, PL.p(SX, SY, 0.7), segs=6)
K.east_roof('steleRoof', M['vnTile'], SX, SY, 3.1, 5.6, 5.6, 0.6, 1.7, 0.7, ridge_h=0.4, roll_r=0.1, roll_step=0.7)
STUPAS = [(19.5, -12.0, 4), (25.5, -11.0, 3), (22.5, -17.5, 5), (28.5, -18.5, 3), (19.5, -23.0, 4)]
for x, y, n in STUPAS:
    w, th = 2.2, 1.3
    K.box('stone', x - 1.6, y - 1.6, x + 1.6, y + 1.6, -0.2, 0.35)
    z = 0.33
    for k in range(n):
        K.box('stupa', x - w / 2, y - w / 2, x + w / 2, y + w / 2, z, z + th)
        K.box('stone', x - w / 2 - 0.22, y - w / 2 - 0.22, x + w / 2 + 0.22, y + w / 2 + 0.22, z + th - 0.02, z + th + 0.18)
        z += th + 0.16
        w *= 0.8
        th *= 0.86
    K.blob('stupa', x, y, z + 0.28, 0.32, 1.3)

# ------------------------------------------------------------------ the main block (工): worship hall, incense hall, upper sanctuary
hall('baiDuong', 0.0, 0.0, 26.0, 10.0, 3.4, 3.8, 1.2, 7, plaque=True)
connector('thieuHuong', 0.0, 4.6, 14.2, 9.0, 3.0, 2.8)
hall('thuongDien', 0.0, 17.0, 22.0, 9.0, 3.6, 3.8, 1.1, 7, steps=False)

# ------------------------------------------------------------------ the first patriarchs' house behind, in the same plan
hall('toNhat', 0.0, 33.0, 18.0, 8.0, 3.0, 3.3, 1.0, 5)
connector('toNhatMid', 0.0, 36.8, 43.1, 7.0, 2.7, 2.4)
hall('toNhatRear', 0.0, 45.0, 16.0, 7.0, 3.0, 3.1, 0.9, 5, steps=False)

# ------------------------------------------------------------------ the woodblock store and the monks' house either side of the inner court
side_hall('mocBan', -22.5, 29.0, 24.0, 7.0, 3.0, 3.2, 0.9, 6, 1.0)
side_hall('tangXa', 22.5, 29.0, 24.0, 7.0, 3.0, 3.2, 0.9, 6, -1.0)

# ------------------------------------------------------------------ the bell tower: brick below, the open upper storey and its bell, eight roofs
K.box('stone', -4.4, BY - 4.4, 4.4, BY + 4.4, -0.2, PLN)
K.box('brick', -3.2, BY - 3.2, 3.2, BY + 3.2, PLN, 4.55)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
    K.opening('dark', nx * 3.2, BY + ny * 3.2, PLN, 1.7, 2.7, nx, ny, 'round', 0.3)
K.east_roof('bellLow', M['vnTile'], 0.0, BY, 4.6, 9.6, 9.6, 0.0, 1.8, 0.9, ridge_h=0.4, roll_r=0.11, roll_step=0.7)
K.box('wood', -2.5, BY - 2.5, 2.5, BY + 2.5, 5.0, 5.35)
for px in (-2.3, 0.0, 2.3):
    for py in (-2.3, 0.0, 2.3):
        if px or py:
            K.box('wood', px - 0.17, BY + py - 0.17, px + 0.17, BY + py + 0.17, 5.35, 8.45)
K.band('wood', [(-2.3, BY - 2.3), (2.3, BY - 2.3), (2.3, BY + 2.3), (-2.3, BY + 2.3)], 5.9, 6.05, 0.1)
K.box('wood', -2.3, BY - 0.12, 2.3, BY + 0.12, 7.95, 8.2)
K.box('bronze', -0.07, BY - 0.07, 0.07, BY + 0.07, 7.75, 7.97)
lathe('bell', M['vnBronze'], [(0.0, 0.0), (0.62 * S, 0.0), (0.6 * S, 0.25 * S), (0.52 * S, 1.3 * S), (0.36 * S, 1.55 * S), (0.0, 1.62 * S)],
      PL.p(0.0, BY, 6.15), segs=24, smooth=True)
K.east_roof('bellHigh', M['vnTile'], 0.0, BY, 8.45, 7.4, 7.4, 1.4, 2.6, 1.1, ridge_h=0.6, roll_r=0.11, roll_step=0.7, ends='chiwen', ends_mat=M['vnRidge'])

K.people([(0.8, -44.5), (-0.6, -29.0), (1.0, -21.0), (-1.2, -16.5), (5.0, -10.5), (-7.0, -8.5), (11.0, -11.5), (-20.0, -12.6), (23.0, -14.5),
          (3.0, 24.5), (-4.0, 25.3), (12.0, 30.0), (-13.0, 38.0), (-1.0, 51.5)], PL.people_scale(1.5), seed=1606)
K.build({'stone': M['vnStone'], 'wall': M['vnWall'], 'wood': M['vnWood'], 'door': M['vnDoor'], 'dark': M['vnDark'], 'brick': M['vnBrick'],
         'stupa': M['vnStupa'], 'gold': M['vnGold'], 'bronze': M['vnBronze']}, name='pagoda')

# ------------------------------------------------------------------ the trees: the pine avenue, the bamboo hedge round the grounds, old trees, frangipani
BLDG = [(-7.5, -41.0, 7.5, -31.0), (-16.5, -8.5, 16.5, 23.8), (-12.0, 26.0, 12.0, 50.8), (-5.5, 50.8, 5.5, 62.0),
        (-28.0, 15.0, -17.0, 43.0), (17.0, 15.0, 28.0, 43.0), (-26.0, -12.5, -19.0, -5.5)]


def keep_clear(x, y, r):
    """True where a tree may not stand: on or over a building, a court or a path."""
    mx, my = to_m(x, y)
    rm = r / S
    if any(a - rm < mx < c + rm and b - rm < my < d + rm for a, b, c, d in BLDG):
        return True
    return any(paved(mx + i * rm * 0.7, my + j * rm * 0.7) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))


def nz(x, y, s):
    return noise.noise(Vector((x, y, s)))


def not_stupas(x, y, r):
    mx, my = to_m(x, y)
    return keep_clear(x, y, r) or stupa_garden(mx, my)


GROUPS = [(-24.0, -27.0, 9.0), (-13.0, -24.0, 5.0), (-38.0, 2.0, 9.0), (-37.0, 30.0, 8.0), (36.0, 8.0, 9.0), (35.0, 34.0, 8.0),
          (-22.0, 54.0, 9.0), (22.0, 55.0, 9.0), (13.0, -35.0, 6.0)]           # the old trees, in a few big groups (metres)


def groups(x, y):
    mx, my = to_m(x, y)
    return max(1.0 - math.hypot(mx - gx, my - gy) / gr for gx, gy, gr in GROUPS)


def border(x, y):
    """The bamboo: an uneven border round the grounds, wandering in and out, thick in places and broken in others."""
    a = math.atan2(y, x)
    c, s = math.cos(a), math.sin(a)
    if nz(c * 2.6, s * 2.6, 11.0) < -0.28:
        return -1.0
    r0 = 1.27 + 0.09 * nz(c * 1.7, s * 1.7, 2.3)
    w = 0.05 + 0.07 * max(0.0, nz(c * 2.4, s * 2.4, 7.1) + 0.35)
    return 1.0 - abs(math.hypot(x, y) - r0) / w


def stupa_gaps(x, y, r):
    mx, my = to_m(x, y)
    return keep_clear(x, y, r) or any(math.hypot(mx - sx, my - sy) < 2.6 + r / S for sx, sy, _ in STUPAS)


for sx in (-1.0, 1.0):                                                     # the avenue of old pines, a row each side of the road
    wood(land, area=[PL.xy(sx * 6.2 + u, v) for u, v in ((-0.9, -30.0), (0.9, -30.0), (0.9, -15.5), (-0.9, -15.5))], kind='conifer', size=0.06,
         density=0.3, cap=8, seed=4 if sx < 0 else 5, colours=PINES, edge=0.0, gaps=0.0, avoid=keep_clear)
wood(land, area=groups, kind='broadleaf', size=0.05, density=1.4, cap=170, seed=17, colours=OLD, edge=0.12, gaps=0.12, avoid=not_stupas)
wood(land, area=border, kind='broadleaf', size=0.03, density=2.0, cap=520, seed=9, colours=BAMBOO, edge=0.2, gaps=0.3, avoid=not_stupas)
wood(land, area=(*PL.xy(27.5, -24.5), 4.5 * S), kind='broadleaf', size=0.028, density=1.2, cap=4, seed=13,
     colours=FRANGIPANI, edge=0.0, gaps=0.0, avoid=stupa_gaps)
render('yen-tu-vinh-nghiem-and-con-son-kiep-bac')
