# The Coffee Cultural Landscape of Colombia, Salento, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres: the old coffee town on its plateau above the Quindío valley. The Plaza de Bolívar in
# front, its lawns and paths ringed by young wax palms, the Willys jeeps that run up the Cocora valley parked
# along it; the church of Nuestra Señora del Carmen at its head, white, with its one tower; the Calle Real
# running off from the plaza, lined with two-storey bahareque houses, white with their doors, windows, dados
# and balconies painted in strong colours, under deep clay-tile eaves; at its end the stair of the Stations
# of the Cross climbing to the Alto de la Cruz and its guadua lookout. Round the town the coffee groves under
# their shade trees, a farmhouse among them, and green pasture with tall wax palms standing over it; people.
# Liberties: the town drawn smaller and closer together, the valley's drop left out.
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
PL = Plan(0.016, origin=(0.0, 0.0))
S = PL.S
HILL = (64.0, 52.0, 34.0, 15.0)                 # the Alto de la Cruz: centre, radius and height (metres)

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
COLS = {'cBlue': '#2f6fb5', 'cGreen': '#3f9a4a', 'cYellow': '#e7b52c', 'cTeal': '#1f9e9a', 'cOrange': '#e07b28', 'cViolet': '#6b4fa0'}
for k, c in COLS.items():
    M['sl' + k] = material('sl' + k, c, 0.55, vary=c, vary_scale=30)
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
    return -78.0 < mx < 60.0 and -50.0 < my < 48.0


def base(x, y):
    """The ground (tile units): the town flat on its plateau, the Alto de la Cruz rising behind the Calle
    Real's end, rolling pasture and groves round about."""
    mx, my = to_m(x, y)
    hx, hy, hr, hh = HILL
    hill = hh * S * smooth(1.0 - math.hypot(mx - hx, my - hy) / hr) ** 0.8
    flat = smooth(min(mx + 78.0, 60.0 - mx, my + 50.0, 48.0 - my) / 10.0)
    roll = 0.035 * (0.5 + 0.5 * nz(x * 1.4, y * 1.4, 3.3)) * (1.0 - flat)
    return max(hill, roll)


# ------------------------------------------------------------------ the ground: streets, the plaza's paths, lawns, pasture
PLAZA = (-58.0, -40.0, -12.0, 4.0)


def street(mx, my):
    px0, py0, px1, py1 = PLAZA
    ring = px0 - 6.0 < mx < px1 + 6.0 and py0 - 6.0 < my < py1 + 6.0 and not (px0 < mx < px1 and py0 < my < py1)
    return ring or (-12.0 < mx < 62.0 and -6.0 < my < 2.0)


def plaza_path(mx, my):
    px0, py0, px1, py1 = PLAZA
    if not (px0 < mx < px1 and py0 < my < py1):
        return False
    cx, cy = (px0 + px1) / 2, (py0 + py1) / 2
    edge = min(mx - px0, px1 - mx, my - py0, py1 - my) < 2.5
    return edge or abs(mx - cx) < 1.6 or abs(my - cy) < 1.6 or math.hypot(mx - cx, my - cy) < 6.0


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
ROLES = list(COLS)


# ------------------------------------------------------------------ the bahareque houses: white, their joinery and balconies in colour
def casa(x0, y0, x1, y1, front, col, H, floors=2):
    fx, fy = front
    K.box('white', x0, y0, x1, y1, -0.3, H)
    K.band(col, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.3, 0.9, 0.06)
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
            K.opening(col, px, py, 0.0, 1.5, 2.55, fx, fy, 'rect', 0.2)
            K.opening('wood', px, py, 0.0, 1.15, 2.35, fx, fy, 'rect', 0.26)
        else:
            K.opening(col, px, py, 0.85, 1.35, 1.65, fx, fy, 'rect', 0.2)
            K.opening('wood', px, py, 0.95, 1.05, 1.45, fx, fy, 'rect', 0.26)
        if floors > 1:
            K.opening(col, px, py, 3.35, 1.15, 2.2, fx, fy, 'rect', 0.2)
            K.opening('glass', px, py, 3.45, 0.85, 1.95, fx, fy, 'rect', 0.26)
    if floors > 1:
        cx, cy = at(L / 2)
        K.balcony(cx, cy, 3.25, L - 0.8, fx, fy, depth=1.0, slab='wood', rail=col)
    if fy:
        K.prism_x('roof', x0 - 0.3, x1 + 0.3, [(y0 - 1.1, H - 0.1), (y1 + 1.1, H - 0.1), ((y0 + y1) / 2, H + (y1 - y0) * 0.33)])
    else:
        K.prism_y('roof', y0 - 0.3, y1 + 0.3, [(x0 - 1.1, H - 0.1), (x1 + 1.1, H - 0.1), ((x0 + x1) / 2, H + (x1 - x0) * 0.33)])


def row(a0, a1, fixed0, fixed1, front, seed):
    """Houses side by side along a street, from a0 to a1 (along x when the front faces ±y, else along y)."""
    r = random.Random(seed)
    a, k, lift = a0, 0, 0.0
    while a1 - a > 6.0:
        w = min(r.uniform(7.0, 10.0), a1 - a)
        lift = (lift + r.choice((0.7, 1.4))) % 2.1
        col = ROLES[(seed + k) % len(ROLES)]
        if front[1]:
            casa(a, fixed0, a + w, fixed1, front, col, 6.4 + lift)
        else:
            casa(fixed0, a, fixed1, a + w, front, col, 6.4 + lift)
        a += w + 0.4
        k += 1


row(-6.0, 56.0, 4.5, 13.5, (0.0, -1.0), 1)            # the Calle Real, its far side facing the street
row(6.0, 56.0, -17.5, -8.5, (0.0, 1.0), 4)            # and its near side
row(-40.0, -8.5, -6.0, 3.5, (-1.0, 0.0), 2)           # the plaza's right-hand side
row(-44.0, 6.0, -75.0, -65.5, (1.0, 0.0), 5)          # the plaza's left-hand side
row(-68.0, -46.5, 11.0, 20.0, (0.0, -1.0), 3)         # beside the church

# ------------------------------------------------------------------ the church of Nuestra Señora del Carmen, its one tower over the door
CX, CY0, CY1, CW = -35.0, 12.0, 44.0, 14.0
K.box('stone', CX - CW / 2 - 0.4, CY0, CX + CW / 2 + 0.4, CY1 + 0.4, -0.3, 0.8)
K.box('white', CX - CW / 2, CY0, CX + CW / 2, CY1, 0.8, 10.0)
K.prism_y('roof', CY0 - 0.3, CY1 + 0.8, [(CX - CW / 2 - 0.8, 9.9), (CX + CW / 2 + 0.8, 9.9), (CX, 14.6)])
K.prism_y('white', CY0 - 0.5, CY0 + 0.4, [(CX - CW / 2 - 0.3, 9.8), (CX + CW / 2 + 0.3, 9.8), (CX, 15.2)])                 # the front's gable
for sx in (-1.0, 1.0):
    K.box('white', CX + sx * CW / 2 - 0.6, CY0 - 0.6, CX + sx * CW / 2 + 0.6, CY0 + 0.6, 0.0, 10.6)
    for k in range(5):
        K.opening('glass', CX + sx * CW / 2, CY0 + 7.0 + k * 6.5, 3.5, 1.3, 3.6, sx, 0.0, 'round', 0.22)
K.box('white', CX - 3.0, CY0 - 1.2, CX + 3.0, CY0 + 4.0, 0.0, 24.0)                 # the tower
K.band('stone', [(CX - 3.0, CY0 - 1.2), (CX + 3.0, CY0 - 1.2), (CX + 3.0, CY0 + 4.0), (CX - 3.0, CY0 + 4.0)], 15.2, 15.6, 0.25)
K.band('stone', [(CX - 3.0, CY0 - 1.2), (CX + 3.0, CY0 - 1.2), (CX + 3.0, CY0 + 4.0), (CX - 3.0, CY0 + 4.0)], 23.6, 24.1, 0.3)
K.portal(CX, CY0 - 1.2, 0.0, 2.6, 5.2, 0.0, -1.0, orders=2, shape='round', frame='stone', inner='dark', door='wood')
K.opening('glass', CX, CY0 - 1.2, 8.0, 1.6, 2.8, 0.0, -1.0, 'round', 0.22)
for nx, ny, x, y in ((0.0, -1.0, CX, CY0 - 1.2), (1.0, 0.0, CX + 3.0, CY0 + 1.4), (-1.0, 0.0, CX - 3.0, CY0 + 1.4), (0.0, 1.0, CX, CY0 + 4.0)):
    K.opening('dark', x, y, 18.2, 1.7, 3.4, nx, ny, 'round', 0.3)
for sx in (-1.0, 1.0):
    K.opening('wood', CX + sx * 4.6, CY0, 0.8, 1.5, 3.0, 0.0, -1.0, 'round', 0.22)
K.hip('slate', CX - 3.0, CY0 - 1.2, CX + 3.0, CY0 + 4.0, 24.1, 7.5, over=0.3)                     # the tower's spire and its cross
cylinder('towerCross', M['slGold'], 0.09 * S, 2.6 * S, PL.p(CX, CY0 + 1.4, 31.4), segs=6)
bar('towerCrossBar', M['slGold'], PL.p(CX - 0.7, CY0 + 1.4, 33.2), PL.p(CX + 0.7, CY0 + 1.4, 33.2), 0.16 * S)
disc_m = Matrix.Translation(PL.p(CX, CY0 - 1.25, 13.0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
cylinder('clock', M['slWhite'], 1.1 * S, 0.2 * S, (0, 0, 0), segs=32, matrix=disc_m)
cylinder('clockRim', M['slSlate'], 1.25 * S, 0.12 * S, (0, 0, 0), segs=32, matrix=disc_m)

# ------------------------------------------------------------------ the plaza: wax palms round it, benches, the jeeps along its front
px0, py0, px1, py1 = PLAZA
P = Kit(PL)
k = 0
for t in range(14):
    u = t / 14.0
    for x, y in (((px0 + 1.2) + (px1 - px0 - 2.4) * u, py0 + 1.2), ((px0 + 1.2) + (px1 - px0 - 2.4) * u, py1 - 1.2)):
        if t % 2 == 0:
            P.palm(x, y, rng.uniform(11.0, 15.0), name=f'plazaPalm{k}')
            k += 1
for t in range(1, 6):
    for x in (px0 + 1.2, px1 - 1.2):
        y = py0 + (py1 - py0) * t / 6
        P.palm(x, y, rng.uniform(11.0, 15.0), name=f'plazaPalm{k}')
        k += 1
cxp, cyp = (px0 + px1) / 2, (py0 + py1) / 2
for a in range(4):
    for s in (-1.0, 1.0):
        bx, by = cxp + math.cos(a * math.pi / 2) * 10.0 - math.sin(a * math.pi / 2) * s * 3.2, cyp + math.sin(a * math.pi / 2) * 10.0 + math.cos(a * math.pi / 2) * s * 3.2
        K.turned_box('wood', bx, by, 1.8, 0.5, 0.0, 0.45, a * math.pi / 2 + math.pi / 2)
K.box('stone', cxp - 1.6, cyp - 1.6, cxp + 1.6, cyp + 1.6, -0.2, 0.5)                 # the plaques' stone in the middle
for j, (x, col) in enumerate(zip((-54.0, -47.5, -41.0, -34.5, -28.0, -21.5), ('cGreen', 'cYellow', 'cBlue', 'cOrange', 'cTeal', 'cGreen'))):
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
SX0, SY0, SY1 = 59.0, 2.5, hy - 6.0
n = int(SY1 - SY0)
for k in range(n):
    y = SY0 + k + 0.5
    z = gz(SX0, y)
    K.box('stone', SX0 - 1.6, y - 0.55, SX0 + 1.6, y + 0.55, z - 1.2, z + 0.18)
    if k % 5 == 4:
        K.box('white', SX0 + 2.0, y - 0.3, SX0 + 2.6, y + 0.3, z - 0.5, z + 1.4)      # a station's shrine
        K.box('roof', SX0 + 1.9, y - 0.4, SX0 + 2.7, y + 0.4, z + 1.4, z + 1.6)
for sx in (-1.0, 1.0):
    for k in range(0, n, 2):
        y = SY0 + k + 0.5
        K.box('guadua', SX0 + sx * 1.75 - 0.06, y - 0.06, SX0 + sx * 1.75 + 0.06, y + 0.06, gz(SX0, y), gz(SX0, y) + 1.0)
MZ = gz(hx, hy)
for px in (-2.4, 2.4):
    for py in (-2.4, 2.4):
        K.box('guadua', hx + px - 0.18, hy + py - 0.18, hx + px + 0.18, hy + py + 0.18, MZ - 0.5, MZ + 7.2)
for z in (MZ + 0.3, MZ + 3.6):
    K.box('wood', hx - 2.8, hy - 2.8, hx + 2.8, hy + 2.8, z, z + 0.25)
    K.band('guadua', [(hx - 2.6, hy - 2.6), (hx + 2.6, hy - 2.6), (hx + 2.6, hy + 2.6), (hx - 2.6, hy + 2.6)], z + 0.95, z + 1.08, 0.08)
K.hip('roof', hx - 3.0, hy - 3.0, hx + 3.0, hy + 3.0, MZ + 7.2, 2.4, over=0.6)
K.box('white', hx + 4.5, hy - 0.12, hx + 4.74, hy + 0.12, MZ - 0.3, MZ + 5.5)              # the cross
K.box('white', hx + 3.6, hy - 0.12, hx + 5.64, hy + 0.12, MZ + 3.9, MZ + 4.14)

# ------------------------------------------------------------------ a coffee farmhouse among the groves
FX, FY = 14.0, 42.0
FZ = gz(FX, FY)
K.box('white', FX - 7.0, FY - 4.5, FX + 7.0, FY + 4.5, FZ - 1.0, FZ + 6.6)
K.band('cBlue', [(FX - 7.0, FY - 4.5), (FX + 7.0, FY - 4.5), (FX + 7.0, FY + 4.5), (FX - 7.0, FY + 4.5)], FZ - 1.0, FZ + 0.9, 0.06)
for k in range(5):
    x = FX - 5.6 + k * 2.8
    K.opening('cBlue', x, FY - 4.5, FZ + 0.85, 1.3, 1.6, 0.0, -1.0, 'rect', 0.2)
    K.opening('wood', x, FY - 4.5, FZ + 0.95, 1.0, 1.4, 0.0, -1.0, 'rect', 0.26)
    K.opening('cBlue', x, FY - 4.5, FZ + 3.4, 1.1, 2.1, 0.0, -1.0, 'rect', 0.2)
    K.opening('glass', x, FY - 4.5, FZ + 3.5, 0.85, 1.9, 0.0, -1.0, 'rect', 0.26)
K.balcony(FX, FY - 4.5, FZ + 3.3, 13.0, 0.0, -1.0, depth=1.2, slab='wood', rail='cBlue')
K.hip('roof', FX - 7.0, FY - 4.5, FX + 7.0, FY + 4.5, FZ + 6.5, 3.2, over=1.2)
K.box('pave', FX - 7.0, FY - 13.0, FX + 7.0, FY - 6.0, FZ - 0.6, FZ + 0.15)              # the drying floor in front

PEOPLE = [(-40.0, -20.0), (-30.0, -16.5), (-24.0, -30.0), (-49.0, -8.0), (-15.0, -42.0), (-3.0, -2.0), (10.0, 0.0), (22.0, -3.5), (35.0, -1.0),
          (47.0, 0.5), (-35.0, 6.5), (SX0 + 0.4, SY0 + 12.5, gz(SX0, SY0 + 12.5) + 0.2), (hx, hy - 1.0, MZ + 0.55), (FX + 3.0, FY - 9.0, FZ + 0.15)]
K.people(PEOPLE, PL.people_scale(1.5), seed=1842)
mats = {'white': M['slWhite'], 'roof': M['slRoof'], 'wood': M['slWood'], 'glass': M['slGlass'], 'stone': M['slStone'], 'dark': M['slDark'],
        'slate': M['slSlate'], 'guadua': M['slGuadua'], 'tyre': M['slTyre'], 'pave': M['slPave']}
mats.update({k: M['sl' + k] for k in COLS})
K.build(mats, name='salento')
P.build({'palm': M['slPalm']}, name='palms')

# ------------------------------------------------------------------ the coffee groves under shade trees, and tall wax palms over the pasture
BLD = [(-78.0, -50.0, 6.0, 22.0), (-12.0, -20.0, 60.0, 16.0), (-46.0, 8.0, -22.0, 46.0), (5.0, 26.0, 23.0, 48.0), (55.0, 0.0, 70.0, hy + 5.0)]


def keep_clear(x, y, r):
    mx, my = to_m(x, y)
    rm = r / S
    return any(a - rm < mx < c + rm and b - rm < my < d + rm for a, b, c, d in BLD) or street(mx, my)


GROVES = [(-62.0, 42.0, 20.0), (-12.0, 46.0, 16.0), (36.0, 40.0, 13.0), (30.0, -52.0, 18.0), (62.0, -30.0, 14.0), (-38.0, -66.0, 12.0)]


def groves(x, y):
    mx, my = to_m(x, y)
    return max(1.0 - math.hypot(mx - gx, my - gy) / gr for gx, gy, gr in GROVES) + 0.25 * nz(x * 4.0, y * 4.0, 5.5)


wood(land, area=groves, kind='broadleaf', size=0.05, density=0.35, cap=40, seed=12, colours=SHADE, edge=0.1, gaps=0.2, avoid=keep_clear)
wood(land, area=groves, kind='broadleaf', size=0.022, density=2.4, cap=900, seed=11, colours=COFFEE, edge=0.15, gaps=0.15, avoid=keep_clear)
W = Kit(PL)
k = 0
for _ in range(400):
    if k >= 16:
        break
    a, r = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.35, 1.3)
    x, y = r * math.cos(a), r * math.sin(a)
    mx, my = to_m(x, y)
    if in_town(mx, my) or not land.clear(x, y, 0.02) or keep_clear(x, y, 0.03):
        continue
    W.palm(mx, my, rng.uniform(20.0, 30.0), z=gz(mx, my), name=f'waxPalm{k}')
    land.occupy(x, y, 0.03)
    k += 1
W.build({'palm': M['slPalm']}, name='waxPalms')
render('coffee-cultural-landscape-salento')
