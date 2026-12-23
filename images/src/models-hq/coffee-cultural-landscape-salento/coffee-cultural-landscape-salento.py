# The Coffee Cultural Landscape of Colombia, Salento, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres: the old coffee town on its plateau above the Quindío valley. The Plaza de Bolívar in
# front, its lawns and paths ringed by young wax palms, the Willys jeeps that run up the Cocora valley parked
# along it; the church of Nuestra Señora del Carmen at its head, white, with its one tower; the Calle Real
# running off from the plaza, lined with two-storey bahareque houses painted in strong colours, their doors,
# shutters and balconies in a second colour, under deep clay-tile eaves; at its end the stair of the
# Stations of the Cross climbing to the Alto de la Cruz and its guadua lookout. Round the town the coffee:
# blocks of rows over the hill and the open ground, each block's rows running its own way, shade trees in
# clumps, a farmhouse with its drying floor; tall wax palms in groups on the pasture between; people.
# Liberties: the town drawn smaller and closer together, the church a little larger, the valley's drop left out.
# Run: blender -b --factory-startup -P coffee-cultural-landscape-salento.py -- out-1024.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise

setup(base=False)
rng = random.Random(1842)
PL = Plan(0.022, origin=(0.0, 0.0))
S = PL.S
HILL = (44.0, 38.0, 24.0, 11.0)                 # the Alto de la Cruz: centre, radius and height (metres)
PLAZA = (-38.0, -30.0, -6.0, 0.0)

M['slWhite'] = material('slWhite', '#f2efe6', 0.85, vary='#e9e5da', vary_scale=18, bump=0.1, bump_scale=200)
M['slRoof'] = material('slRoof', '#a95a3a', 0.8, vary='#97502f', vary_scale=30, bump=0.25, bump_scale=200)
M['slWood'] = material('slWood', '#5a3b26', 0.7, vary='#4c3120', vary_scale=20)
M['slGlass'] = material('slGlass', '#33414f', 0.3)
M['slStone'] = material('slStone', '#a7a196', 0.85, vary='#99938a', vary_scale=20, bump=0.25, bump_scale=200)
M['slDark'] = material('slDark', '#2b2a2a', 0.8)
M['slSlate'] = material('slSlate', '#4a4f57', 0.6, vary='#41454c', vary_scale=20)
M['slStreet'] = material('slStreet', '#8a8781', 0.9, vary='#7f7c76', vary_scale=12, bump=0.25, bump_scale=300)
M['slPave'] = material('slPave', '#c9b89a', 0.9, vary='#bcab8d', vary_scale=12, bump=0.2, bump_scale=300)
M['slGuadua'] = material('slGuadua', '#b49a55', 0.6, vary='#a58c4a', vary_scale=20)
M['slTyre'] = material('slTyre', '#232323', 0.8)
M['slGold'] = material('slGold', '#c9a24a', 0.35, metallic=0.8)
M['slPalm'] = material('slPalm', '#4f7f38', 0.8, vary='#5c8c40', vary_scale=40)
M['slWaxTrunk'] = material('slWaxTrunk', '#b8b2a4', 0.8, vary='#a9a395', vary_scale=60, bump=0.2, bump_scale=200)
FACADES = {'fYellow': '#f0c64a', 'fBlue': '#5d9bd3', 'fGreen': '#79b95a', 'fOrange': '#ef9a4b', 'fTeal': '#45b3a8', 'fViolet': '#9b86c9'}
TRIMS = {'cBlue': '#235fa8', 'cYellow': '#e9b21f', 'cOrange': '#df6e1d', 'cGreen': '#2e8a3e', 'cTeal': '#17847f'}
for k, c in list(FACADES.items()) + list(TRIMS.items()):
    M['sl' + k] = material('sl' + k, c, 0.6, vary=c, vary_scale=30, bump=0.08, bump_scale=200)
PAIRS = [('fYellow', 'cBlue'), ('fBlue', 'cYellow'), ('fGreen', 'cOrange'), ('white', 'cBlue'), ('fOrange', 'cGreen'), ('fTeal', 'cYellow'),
         ('fViolet', 'cYellow'), ('white', 'cGreen'), ('fYellow', 'cTeal'), ('fBlue', 'cOrange')]
COFFEE = ('#2c5a2a', '#356630', '#274f26')
SHADE = ('#3f7233', '#4a7d38', '#37652d')


def nz(x, y, s):
    return noise.noise(Vector((x, y, s)))


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def in_town(mx, my):
    return -60.0 < mx < 50.0 and -40.0 < my < 50.0


def base(x, y):
    """The ground (tile units): the town flat on its plateau, the Alto de la Cruz rising behind the Calle
    Real's end, rolling ground round about."""
    mx, my = to_m(x, y)
    hx, hy, hr, hh = HILL
    hill = hh * S * smooth(1.0 - math.hypot(mx - hx, my - hy) / hr) ** 0.8
    flat = smooth(min(mx + 60.0, 52.0 - mx, my + 40.0, 50.0 - my) / 8.0)
    roll = 0.03 * (0.5 + 0.5 * nz(x * 1.4, y * 1.4, 3.3)) * (1.0 - flat)
    return max(hill, roll)


# ------------------------------------------------------------------ the ground: streets, the plaza's paths, lawns, pasture
def street(mx, my):
    px0, py0, px1, py1 = PLAZA
    ring = px0 - 6.0 < mx < px1 + 6.0 and py0 - 6.0 < my < py1 + 6.0 and not (px0 < mx < px1 and py0 < my < py1)
    return ring or (-6.0 < mx < 48.0 and -6.0 < my < 2.0)


def plaza_path(mx, my):
    px0, py0, px1, py1 = PLAZA
    if not (px0 < mx < px1 and py0 < my < py1):
        return False
    cx, cy = (px0 + px1) / 2, (py0 + py1) / 2
    edge = min(mx - px0, px1 - mx, my - py0, py1 - my) < 2.5
    return edge or abs(mx - cx) < 1.6 or abs(my - cy) < 1.6 or math.hypot(mx - cx, my - cy) < 5.5


class Ground(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > PLINTH_R - 0.03:
            return 0
        mx, my = to_m(x, y)
        if street(mx, my):
            return self.i['street']
        if plaza_path(mx, my):
            return self.i['pave']
        return 0


land = Ground(base=base, grass=('#6f9f45', '#79a94c'), earth='#7a6446')
land.i = {'street': land.mat(M['slStreet']), 'pave': land.mat(M['slPave'])}
land.build(rings=320, segs=1000)


def gz(mx, my):
    """The ground's height at a spot, in metres."""
    return land.z(*PL.xy(mx, my)) / S


K = Kit(PL)


# ------------------------------------------------------------------ the bahareque houses: painted whole, their joinery and balconies in a second colour
def casa(x0, y0, x1, y1, front, wall, col, H):
    fx, fy = front
    K.box(wall, x0, y0, x1, y1, -0.3, H)
    K.band(col, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.3, 0.8, 0.06)
    if fy:
        ya = y0 if fy < 0 else y1
        L, at = x1 - x0, (lambda u: (x0 + u, ya))
    else:
        xa = x0 if fx < 0 else x1
        L, at = y1 - y0, (lambda u: (xa, y0 + u))
    n = max(2, int(L / 2.6))
    for k in range(n):
        px, py = at((k + 0.5) * L / n)
        if k == n // 2:
            K.opening(col, px, py, 0.0, 1.3, 2.45, fx, fy, 'rect', 0.24)                # the door, painted
        else:
            K.opening(col, px, py, 0.9, 1.3, 1.55, fx, fy, 'rect', 0.24)                # the shutters, closed and painted
        K.opening(col, px, py, 3.35, 1.1, 2.15, fx, fy, 'rect', 0.24)                   # the upper doors onto the balcony
        K.opening('glass', px, py, 3.55, 0.7, 1.15, fx, fy, 'rect', 0.3)
    cx, cy = at(L / 2)
    K.balcony(cx, cy, 3.25, L - 0.8, fx, fy, depth=1.0, slab=col, rail=col)
    if fy:
        K.prism_x('roof', x0 - 0.3, x1 + 0.3, [(y0 - 1.1, H - 0.1), (y1 + 1.1, H - 0.1), ((y0 + y1) / 2, H + (y1 - y0) * 0.33)])
    else:
        K.prism_y('roof', y0 - 0.3, y1 + 0.3, [(x0 - 1.1, H - 0.1), (x1 + 1.1, H - 0.1), ((x0 + x1) / 2, H + (x1 - x0) * 0.33)])


def row(a0, a1, fixed0, fixed1, front, seed):
    """Houses side by side along a street, from a0 to a1 (along x when the front faces ±y, else along y)."""
    r = random.Random(seed)
    a, k, lift = a0, 0, 0.0
    while a1 - a > 6.0:
        w = min(r.uniform(7.0, 9.5), a1 - a)
        lift = (lift + r.choice((0.7, 1.4))) % 2.1
        wall, col = PAIRS[(seed * 3 + k) % len(PAIRS)]
        if front[1]:
            casa(a, fixed0, a + w, fixed1, front, wall, col, 6.4 + lift)
        else:
            casa(fixed0, a, fixed1, a + w, front, wall, col, 6.4 + lift)
        a += w + 0.4
        k += 1


row(0.0, 42.0, 4.5, 13.5, (0.0, -1.0), 1)             # the Calle Real, its far side facing the street
row(11.0, 42.0, -17.5, -8.5, (0.0, 1.0), 4)           # and its near side
row(-30.0, -9.0, 0.0, 9.0, (-1.0, 0.0), 2)            # the plaza's right-hand side
row(-30.0, 0.5, -56.0, -47.0, (1.0, 0.0), 5)          # the plaza's left-hand side
row(-50.0, -33.5, 9.0, 18.0, (0.0, -1.0), 3)          # beside the church

# ------------------------------------------------------------------ the church of Nuestra Señora del Carmen, its one tower over the door
CX, CY0, CY1, CW = -22.0, 10.0, 46.0, 18.0
TX0, TX1, TY0, TY1 = CX - 3.9, CX + 3.9, CY0 - 1.6, CY0 + 5.2
K.box('stone', CX - CW / 2 - 0.5, CY0, CX + CW / 2 + 0.5, CY1 + 0.5, -0.3, 1.0)
K.box('white', CX - CW / 2, CY0, CX + CW / 2, CY1, 1.0, 13.0)
K.prism_y('roof', CY0 - 0.3, CY1 + 1.0, [(CX - CW / 2 - 1.0, 12.9), (CX + CW / 2 + 1.0, 12.9), (CX, 18.8)])
K.prism_y('white', CY0 - 0.65, CY0 + 0.5, [(CX - CW / 2 - 0.4, 12.7), (CX + CW / 2 + 0.4, 12.7), (CX, 19.5)])         # the front's gable
for sx in (-1.0, 1.0):
    K.box('white', CX + sx * CW / 2 - 0.8, CY0 - 0.8, CX + sx * CW / 2 + 0.8, CY0 + 0.8, 0.0, 13.8)
    for k in range(5):
        K.opening('glass', CX + sx * CW / 2, CY0 + 8.0 + k * 7.5, 4.5, 1.7, 4.6, sx, 0.0, 'round', 0.26)
    K.opening('wood', CX + sx * 6.0, CY0, 1.0, 2.0, 3.9, 0.0, -1.0, 'round', 0.26)
K.box('white', TX0, TY0, TX1, TY1, 0.0, 31.0)                                              # the tower
for z0, z1, out in ((19.8, 20.3, 0.3), (30.6, 31.3, 0.4)):
    K.band('stone', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], z0, z1, out)
K.portal(CX, TY0, 0.0, 3.4, 6.8, 0.0, -1.0, orders=2, shape='round', frame='stone', inner='dark', door='wood')
K.opening('glass', CX, TY0, 10.4, 2.1, 3.6, 0.0, -1.0, 'round', 0.26)
for nx, ny, x, y in ((0.0, -1.0, CX, TY0), (1.0, 0.0, TX1, (TY0 + TY1) / 2), (-1.0, 0.0, TX0, (TY0 + TY1) / 2), (0.0, 1.0, CX, TY1)):
    K.opening('dark', x, y, 23.6, 2.2, 4.4, nx, ny, 'round', 0.34)
K.hip('slate', TX0, TY0, TX1, TY1, 31.3, 9.75, over=0.4)                                  # the spire, and its cross
cylinder('towerCross', M['slGold'], 0.12 * S, 3.2 * S, PL.p(CX, (TY0 + TY1) / 2, 40.8), segs=6)
bar('towerCrossBar', M['slGold'], PL.p(CX - 0.9, (TY0 + TY1) / 2, 43.0), PL.p(CX + 0.9, (TY0 + TY1) / 2, 43.0), 0.2 * S)
disc_m = Matrix.Translation(PL.p(CX, TY0 - 0.05, 16.9)) @ Matrix.Rotation(math.radians(90), 4, 'X')
cylinder('clock', M['slWhite'], 1.4 * S, 0.24 * S, (0, 0, 0), segs=32, matrix=disc_m)
cylinder('clockRim', M['slSlate'], 1.6 * S, 0.14 * S, (0, 0, 0), segs=32, matrix=disc_m)

# ------------------------------------------------------------------ the plaza: young wax palms round it, benches, the jeeps along its front
px0, py0, px1, py1 = PLAZA
cxp, cyp = (px0 + px1) / 2, (py0 + py1) / 2
PALMS = [(x, y) for x in (px0 + 1.2, px1 - 1.2) for y in (py0 + 1.2, py1 - 1.2)]                # at the corners and the middles of the sides
PALMS += [(cxp, py0 + 1.2), (cxp, py1 - 1.2), (px0 + 1.2, cyp), (px1 - 1.2, cyp)]
for a in range(4):
    ca, sa = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
    for s in (-1.0, 1.0):
        K.turned_box('wood', cxp + ca * 8.0 - sa * s * 3.0, cyp + sa * 8.0 + ca * s * 3.0, 1.8, 0.5, 0.0, 0.45, a * math.pi / 2 + math.pi / 2)
K.box('stone', cxp - 1.6, cyp - 1.6, cxp + 1.6, cyp + 1.6, -0.2, 0.5)
for x, col in zip((-35.0, -30.0, -25.0, -20.0, -15.0, -10.0), ('cGreen', 'cYellow', 'cBlue', 'cOrange', 'cTeal', 'cGreen')):
    y = py0 - 3.6
    K.box(col, x - 0.85, y - 1.9, x + 0.85, y + 1.6, 0.45, 1.25)                      # the jeep's body
    K.box(col, x - 0.8, y - 1.9, x + 0.8, y - 0.6, 1.25, 1.5)                         # its bonnet
    K.box('dark', x - 0.8, y - 0.55, x + 0.8, y - 0.45, 1.25, 2.1)                    # the windscreen
    K.box('slate', x - 0.85, y - 0.5, x + 0.85, y + 1.6, 2.05, 2.15)                  # the canopy
    for sx in (-1.0, 1.0):
        for wy in (y - 1.2, y + 0.9):
            K.box('tyre', x + sx * 0.95 - 0.15, wy - 0.35, x + sx * 0.95 + 0.15, wy + 0.35, 0.0, 0.7)

# ------------------------------------------------------------------ the stair of the Stations of the Cross and the guadua lookout on the Alto de la Cruz
hx, hy, hr, hh = HILL
SX0, SY0, SY1 = 45.0, 2.5, hy - 5.0
n = int(SY1 - SY0)
for k in range(n):
    y = SY0 + k + 0.5
    z = gz(SX0, y)
    K.box('stone', SX0 - 1.6, y - 0.55, SX0 + 1.6, y + 0.55, z - 1.2, z + 0.18)
    if k % 5 == 4:
        K.box('white', SX0 + 2.0, y - 0.3, SX0 + 2.6, y + 0.3, z - 0.5, z + 1.4)      # a station's shrine
        K.box('roof', SX0 + 1.9, y - 0.4, SX0 + 2.7, y + 0.4, z + 1.4, z + 1.6)
    if k % 2 == 0:
        for sx in (-1.0, 1.0):
            K.box('guadua', SX0 + sx * 1.75 - 0.06, y - 0.06, SX0 + sx * 1.75 + 0.06, y + 0.06, z, z + 1.0)
MZ = gz(hx, hy)
for px in (-2.4, 2.4):
    for py in (-2.4, 2.4):
        K.box('guadua', hx + px - 0.18, hy + py - 0.18, hx + px + 0.18, hy + py + 0.18, MZ - 0.5, MZ + 7.2)
for z in (MZ + 0.3, MZ + 3.6):
    K.box('wood', hx - 2.8, hy - 2.8, hx + 2.8, hy + 2.8, z, z + 0.25)
    K.band('guadua', [(hx - 2.6, hy - 2.6), (hx + 2.6, hy - 2.6), (hx + 2.6, hy + 2.6), (hx - 2.6, hy + 2.6)], z + 0.95, z + 1.08, 0.08)
K.hip('roof', hx - 3.0, hy - 3.0, hx + 3.0, hy + 3.0, MZ + 7.2, 2.4, over=0.6)
K.box('white', hx - 4.62, hy - 0.12, hx - 4.38, hy + 0.12, MZ - 0.3, MZ + 5.5)              # the cross
K.box('white', hx - 5.52, hy - 0.12, hx - 3.48, hy + 0.12, MZ + 3.9, MZ + 4.14)

# ------------------------------------------------------------------ a coffee farmhouse with its drying floor
FX, FY = 8.0, 34.0
FZ = gz(FX, FY)
K.box('fYellow', FX - 7.0, FY - 4.5, FX + 7.0, FY + 4.5, FZ - 1.0, FZ + 6.6)
for k in range(5):
    x = FX - 5.6 + k * 2.8
    K.opening('cBlue', x, FY - 4.5, FZ + (0.0 if k == 2 else 0.9), 1.3, 2.45 if k == 2 else 1.55, 0.0, -1.0, 'rect', 0.24)
    K.opening('cBlue', x, FY - 4.5, FZ + 3.35, 1.1, 2.15, 0.0, -1.0, 'rect', 0.24)
K.balcony(FX, FY - 4.5, FZ + 3.25, 13.0, 0.0, -1.0, depth=1.2, slab='cBlue', rail='cBlue')
K.hip('roof', FX - 7.0, FY - 4.5, FX + 7.0, FY + 4.5, FZ + 6.5, 3.2, over=1.2)
K.box('pave', FX - 7.0, FY - 12.0, FX + 7.0, FY - 6.0, FZ - 0.6, FZ + 0.15)

PEOPLE = [(-28.0, -16.0), (-18.0, -12.5), (-14.0, -24.0), (-33.0, -6.0), (-8.0, -34.0), (-3.0, -2.0), (8.0, -1.0), (18.0, -3.5), (30.0, -1.0),
          (40.0, 0.5), (-22.0, 5.5), (SX0 + 0.4, SY0 + 12.5, gz(SX0, SY0 + 12.5) + 0.2), (hx, hy - 1.0, MZ + 0.55), (FX + 3.0, FY - 9.0, FZ + 0.15)]
K.people(PEOPLE, PL.people_scale(1.5), seed=1842)
mats = {'white': M['slWhite'], 'roof': M['slRoof'], 'wood': M['slWood'], 'glass': M['slGlass'], 'stone': M['slStone'], 'dark': M['slDark'],
        'slate': M['slSlate'], 'guadua': M['slGuadua'], 'tyre': M['slTyre'], 'pave': M['slPave']}
mats.update({k: M['sl' + k] for k in list(FACADES) + list(TRIMS)})
K.build(mats, name='salento')

# ------------------------------------------------------------------ the coffee: blocks of rows, each its own way, over the hill and the open ground
BLD = [(-60.0, -38.0, 10.0, 20.0), (-6.0, -20.0, 48.0, 16.0), (-33.0, 7.0, -10.0, 48.0), (0.0, 21.0, 16.0, 40.0), (40.0, 0.0, 50.0, hy + 5.0)]


def keep_clear(x, y, r):
    mx, my = to_m(x, y)
    rm = r / S
    return any(a - rm < mx < c + rm and b - rm < my < d + rm for a, b, c, d in BLD) or street(mx, my)


BLOCKS = [(-14.0, -50.0, 13.0, 0.3), (17.0, -44.0, 12.0, -0.5), (44.0, -28.0, 11.0, 1.1), (58.0, 4.0, 8.0, 0.2), (-48.0, 34.0, 13.0, 0.9),
          (-2.0, 52.0, 10.0, 1.4), (27.0, 52.0, 10.0, -0.8), (27.0, 24.0, 8.0, 0.6), (-42.0, -50.0, 8.0, -0.2), (58.0, 26.0, 7.0, 1.3),
          (33.0, 38.0, 9.0, 0.4), (55.0, 30.0, 7.0, -0.6), (52.0, 16.0, 7.0, 0.9), (-58.0, 20.0, 6.0, 0.3), (-32.0, -46.0, 8.0, 0.8)]


def coffee_rows(x, y):
    """Inside a block (an uneven blob), the rows: stripes 3.2 m apart, each block's at its own angle."""
    mx, my = to_m(x, y)
    best = -1.0
    for k, (bx, by, br, ang) in enumerate(BLOCKS):
        dx, dy = mx - bx, my - by
        blob = 1.0 - math.hypot(dx, dy) / (br * (1.0 + 0.25 * nz(dx / br * 1.5, dy / br * 1.5, 30.0 + k)))
        if blob <= 0.0:
            continue
        u = (dx * math.cos(ang) + dy * math.sin(ang)) / 3.2
        stripe = 0.15 - abs(u - math.floor(u) - 0.5)
        best = max(best, min(blob, stripe))
    return best


SHADES = [(-24.0, -47.0, 4.0), (8.0, -52.0, 4.0), (34.0, -36.0, 4.0), (-58.0, 24.0, 5.0), (8.0, 52.0, 4.0), (36.0, 56.0, 4.0), (56.0, 14.0, 4.0),
          (-36.0, 40.0, 4.0), (22.0, -58.0, 3.5)]


def shade(x, y):
    mx, my = to_m(x, y)
    return max(1.0 - math.hypot(mx - gx, my - gy) / gr for gx, gy, gr in SHADES)


wood(land, area=shade, kind='broadleaf', size=0.06, density=1.3, cap=60, seed=12, colours=SHADE, edge=0.1, gaps=0.0, avoid=keep_clear)
wood(land, area=coffee_rows, kind='broadleaf', size=0.016, density=3.0, cap=5500, seed=11, colours=COFFEE, edge=0.0, gaps=0.0, trunks=False,
     avoid=keep_clear)

# ------------------------------------------------------------------ the wax palms: young ones round the plaza, tall ones in groups on the pasture
kept = M['trunk']
M['trunk'] = M['slWaxTrunk']                                              # wax palms' pale trunks
W = Kit(PL)
for k, (x, y) in enumerate(PALMS):
    W.palm(x, y, rng.uniform(11.0, 15.0), name=f'plazaPalm{k}')
k = 0
for gx, gy in ((2.0, -58.0), (54.0, -14.0), (-56.0, 6.0), (-26.0, 52.0), (16.0, 55.0), (-28.0, -52.0)):
    for _ in range(rng.randint(3, 5)):
        for _ in range(40):
            mx, my = gx + rng.uniform(-6.0, 6.0), gy + rng.uniform(-6.0, 6.0)
            x, y = PL.xy(mx, my)
            if math.hypot(x, y) < PLINTH_R - 0.14 and land.clear(x, y, 0.02) and not keep_clear(x, y, 0.03):
                W.palm(mx, my, rng.uniform(18.0, 28.0), z=gz(mx, my), name=f'waxPalm{k}')
                land.occupy(x, y, 0.025)
                k += 1
                break
W.build({'palm': M['slPalm']}, name='waxPalms')
M['trunk'] = kept
render('coffee-cultural-landscape-salento')
