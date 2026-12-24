# São Francisco Square, São Cristóvão (Sergipe, Brazil) in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: the great open square of the old capital, paved in setts round four
# lawns, its stone cross on the axis of the church. At its head the white Church and Convent of São
# Francisco: the church's front in grey stone pilasters and cornices, the galilee of three arches, the
# choir windows on their balconies, the scrolled baroque gable with its volutes, oculus and cross; the
# squat bell tower set back beside it under a tiled pyramid; the long two-storey convent wing beside the
# church and the cloister's ranges behind. On the square's east side the Santa Casa de Misericórdia (its
# hospital range and its chapel under a smaller scrolled gable) and the old Provincial Palace in ochre,
# its windows on balconies and a pediment over its middle; low colonial houses in white, ochre and pastels
# under red tiles to the north-east and west; palms and trees in clumps; the streets fraying out into
# earth before the rim; people.
# Liberties: the square drawn smaller than it is, and its south and west sides left open so the church
# shows across it; the Santa Casa and the palace moved together onto the east side.
# Run: blender -b --factory-startup -P sao-francisco-square-sao-cristovao.py -- out-1024.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise
import hq

setup(base=False)
rng = random.Random(1693)
PL = Plan(0.030, origin=(0.0, 10.0))
S = PL.S

M['sfWhite'] = material('sfWhite', '#f2eee6', 0.85, vary='#e7e1d5', vary_scale=20, bump=0.15, bump_scale=200)
M['sfTrim'] = material('sfTrim', '#a8a194', 0.85, vary='#9b9487', vary_scale=30, bump=0.5, bump_scale=400)
M['sfTile'] = cavity(banded(material('sfTile', '#b65a3b', 0.7, vary='#a65035', vary_scale=40), 'X', 0.314 / (0.28 * S), strength=0.3), 0.02, 0.5)
M['sfTile2'] = cavity(banded(material('sfTile2', '#a8533a', 0.7, vary='#9a4a33', vary_scale=40), 'X', 0.314 / (0.28 * S), strength=0.3), 0.02, 0.5)
M['sfTile3'] = cavity(banded(material('sfTile3', '#c26a42', 0.7, vary='#b45f3b', vary_scale=40), 'X', 0.314 / (0.28 * S), strength=0.3), 0.02, 0.5)
M['sfRidge'] = material('sfRidge', '#8f4330', 0.7, vary='#833d2c', vary_scale=40)
for c, hexs in (('Y', '#e9c94a'), ('W', '#f4f1e6'), ('O', '#e7963a'), ('V', '#8d6fc4')):
    M['sfFlower' + c] = material('sfFlower' + c, hexs, 0.8, vary=hexs, vary_scale=60)
M['sfOchre'] = material('sfOchre', '#e1b263', 0.85, vary='#d6a658', vary_scale=24)
M['sfBlue'] = material('sfBlue', '#a3c1d6', 0.85, vary='#97b6cc', vary_scale=24)
M['sfYellow'] = material('sfYellow', '#eed98e', 0.85, vary='#e4ce82', vary_scale=24)
M['sfGreen'] = material('sfGreen', '#b8d0a2', 0.85, vary='#adc697', vary_scale=24)
M['sfShade'] = material('sfShade', '#38322c', 0.9)
M['sfDoor'] = material('sfDoor', '#3f6680', 0.6, vary='#375c75', vary_scale=20)
M['sfWood'] = material('sfWood', '#5a3d2a', 0.6, vary='#4e3524', vary_scale=20)
M['sfGlass'] = material('sfGlass', '#3c4652', 0.2)
M['sfIron'] = material('sfIron', '#3f3d3b', 0.5, metallic=0.4)
M['sfPalm'] = material('sfPalm', '#4f8a3a', 0.8, vary='#5c9642', vary_scale=40)
TREES = ('#3f6b2e', '#4b7a35', '#5a8a3c')


def nz(x, y, s):
    return noise.noise(Vector((x, y, s)))


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the square's setts and lawns, the streets fraying into earth
SQ = (-20.0, -60.0, 22.0, 18.5)                                                       # the square runs on to the rim, fraying out
FORE = (-32.0, 18.0, 14.0, 21.0)                                                      # the pavement before the convent and the church
LAWNS = ((-17.0, -27.0, -1.0, -5.0), (5.0, -27.0, 19.0, -5.0), (-17.0, 0.0, -1.0, 15.5), (5.0, 0.0, 19.0, 15.5))
CROSS = (2.0, 8.0)
ROADS = ((23.5, -70.0, 23.5, 19.0, 3.2), (-22.0, -70.0, -22.0, 20.0, 3.4), (-70.0, -2.3, -22.0, -2.3, 3.4))


def within(box, mx, my, m=0.0):
    return box[0] - m < mx < box[2] + m and box[1] - m < my < box[3] + m


def on_road(mx, my):
    for x0, y0, x1, y1, w in ROADS:
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((mx - x0) * dx + (my - y0) * dy) / (dx * dx + dy * dy)))
        if math.hypot(mx - x0 - t * dx, my - y0 - t * dy) < w / 2 + 0.4 * nz(mx * 0.4, my * 0.4, 2.0):
            return True
    return False


class Ground(Land):
    def pick(self, z, nzv, x, y):
        mx, my = to_m(x, y)
        if any(within(b, mx, my, -0.2) for b in LAWNS):
            return 0
        t = math.hypot(x, y) + 0.07 * nz(mx * 0.15, my * 0.15, 5.0)
        if within(SQ, mx, my) or within(FORE, mx, my):
            if t < 1.26:
                return self.i['pave']
            return self.i['dirt'] if t < 1.37 else 0
        if on_road(mx, my):
            if t < 1.22:
                return self.i['road']
            return self.i['dirt'] if t < 1.36 else 0
        return 0


land = Ground(base=lambda x, y: 0.0, grass=('#7f9f48', '#8aa851'), earth='#b08d64')
land.i = {'pave': land.mat(material('sfPave', '#b9ae9b', 0.9, vary='#aa9f8b', vary_scale=16, bump=0.6, bump_scale=500)),
          'road': land.mat(material('sfRoad', '#a59b8b', 0.9, vary='#988e7f', vary_scale=16, bump=0.6, bump_scale=500)),
          'dirt': land.mat(material('sfDirt', '#b08d64', 0.95, vary='#a4835c', vary_scale=30, bump=0.4, bump_scale=200))}
land.build()
K = Kit(PL)


def face(role, x, y, nx, ny, u0, u1, z0, z1, d):
    """A flat band on a wall about (x, y) facing (nx, ny), from u0 to u1 along it, standing d metres out."""
    K.relief(role, x, y, nx, ny, -0.1, d, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def disc(role, x, y, nx, ny, u, z, r, d0, d1):
    K.relief(role, x, y, nx, ny, d0, d1, [(u + r * math.cos(2 * math.pi * k / 16), z + r * math.sin(2 * math.pi * k / 16)) for k in range(16)])


def scroll_gable(name, x, y, nx, ny, hw, z, rise):
    """A baroque gable on the wall about (x, y): its S-curved sides rolling into volutes, a grey stone
    moulding along its edge, scroll bosses, an oculus and a cross on top."""
    k, r = hw / 7.0, rise / 7.6
    side = [(7.0, 0.0), (7.0, 0.5), (6.6, 0.9), (6.0, 1.15), (5.4, 1.25), (4.8, 1.5), (4.3, 2.1), (4.0, 2.9), (3.8, 3.8), (3.5, 4.6),
            (3.0, 5.1), (2.4, 5.3), (2.1, 5.7), (2.0, 6.3), (1.6, 6.8), (1.0, 7.2), (0.5, 7.5), (0.0, 7.6)]
    pts = [(u * k, z + v * r) for u, v in side]
    K.relief('white', x, y, nx, ny, -0.3, 0.35, pts + [(-u, v) for u, v in reversed(pts[:-1])])
    edge = pts[1:] + [(-u, v) for u, v in reversed(pts[1:-1])]
    tube(name + 'Edge', M['sfTrim'], [PL.p(x - ny * u + nx * 0.38, y + nx * u + ny * 0.38, v) for u, v in edge], 0.2 * S)
    for s in (-1, 1):
        disc('trim', x, y, nx, ny, s * 5.5 * k, z + 1.05 * r, 0.55 * k, 0.2, 0.6)
        disc('trim', x, y, nx, ny, s * 2.3 * k, z + 5.3 * r, 0.45 * k, 0.2, 0.55)
    disc('trim', x, y, nx, ny, 0.0, z + 3.3 * r, 0.95 * k, 0.2, 0.45)
    disc('shade', x, y, nx, ny, 0.0, z + 3.3 * r, 0.62 * k, 0.2, 0.5)
    top = z + 7.6 * r
    face('trim', x, y, nx, ny, -0.45, 0.45, top - 0.3, top + 0.5, 0.3)
    face('trim', x, y, nx, ny, -0.12, 0.12, top + 0.5, top + 2.3, 0.22)
    face('trim', x, y, nx, ny, -0.6, 0.6, top + 1.55, top + 1.8, 0.22)


def side_windows(x, y0, y1, n, floors, nx=-1.0):
    """Windows on a house's side wall at x, n to a floor."""
    for f in range(floors):
        for j in range(n):
            K.window(x, y0 + (y1 - y0) * (j + 0.5) / n, 1.0 + f * 3.3, 1.0, 1.6, nx, 0.0, frame='trim', glass='glass', depth=0.2)


def ridge(name, pts):
    """A ridge of darker capping tiles along a roof's top."""
    tube(name, M['sfRidge'], [PL.p(x, y, z + 0.08) for x, y, z in pts], 0.2 * S)


def hip_lines(name, x0, y0, x1, y1, z, rise, over):
    """The ridge and the four hips of a hipped roof laid with K.hip, in capping tiles."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    cx, cy, r = (xa + xb) / 2, (ya + yb) / 2, abs((xb - xa) - (yb - ya)) / 2
    zt = z + rise
    if xb - xa >= yb - ya:
        e0, e1, ends = (cx - r, cy, zt), (cx + r, cy, zt), (((xa, ya), (xa, yb)), ((xb, ya), (xb, yb)))
    else:
        e0, e1, ends = (cx, cy - r, zt), (cx, cy + r, zt), (((xa, ya), (xb, ya)), ((xa, yb), (xb, yb)))
    if r > 0.3:
        ridge(name + 'Ridge', [e0, e1])
    for e, pair in zip((e0, e1), ends):
        for k, (px, py) in enumerate(pair):
            ridge(f'{name}Hip{e[0]:.0f}{e[1]:.0f}{k}', [(px, py, z), e])


def roof(role, name, x0, y0, x1, y1, z, rise, over):
    K.hip(role, x0, y0, x1, y1, z, rise, over)
    hip_lines(name, x0, y0, x1, y1, z, rise, over)


def flowers(role, x, y, n, seed):
    """A patch of flowers: low rounded clumps in one colour."""
    fr = random.Random(seed)
    for _ in range(n):
        a, d = fr.uniform(0, 2 * math.pi), 1.3 * math.sqrt(fr.random())
        K.blob(role, x + d * math.cos(a), y + d * math.sin(a), 0.22, fr.uniform(0.28, 0.42), 0.6)


# ------------------------------------------------------------------ the church of São Francisco
XC, FY = 2.0, 20.0
NX0, NX1, NY1, NH = XC - 8.75, XC + 8.75, 42.0, 15.0
K.box('white', NX0, FY, NX1, NY1, -0.3, NH)
K.band('trim', [(NX0, FY), (NX1, FY), (NX1, NY1), (NX0, NY1)], -0.3, 0.85, 0.18)
K.prism_y('tile', FY + 0.5, NY1 + 0.4, [(NX0 - 0.5, NH - 0.05), (NX1 + 0.5, NH - 0.05), (XC, NH + 5.0)])
ridge('naveRidge', [(XC, FY + 0.5, NH + 5.0), (XC, NY1 + 0.4, NH + 5.0)])
K.pilasters(XC - 8.2, FY, XC + 8.2, FY, 3, 0.0, 14.1, w=1.1, out=0.38, role='trim')
face('trim', XC, FY, 0.0, -1.0, -8.75, 8.75, 7.5, 8.25, 0.42)                         # the band between the storeys, the cornice
face('trim', XC, FY, 0.0, -1.0, -9.25, 9.25, 14.1, 15.0, 0.68)
for u, w, h in ((-5.75, 3.1, 5.4), (0.0, 3.5, 5.9), (5.75, 3.1, 5.4)):                # the galilee's three arches
    K.portal(XC + u, FY, 0.0, w, h, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='trim', door='shade')
for u in (-5.75, 0.0, 5.75):                                                          # the choir windows on their balconies
    K.window(XC + u, FY, 9.1, 1.6, 3.25, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=False, hood='cornice')
    K.balcony(XC + u, FY, 8.9, 2.4, 0.0, -1.0, depth=0.85, slab='trim', rail='iron')
scroll_gable('churchGable', XC, FY, 0.0, -1.0, 8.75, 14.95, 9.5)
for y in (33.0, 38.0):                                                                # the nave's high windows over the cloister
    K.window(NX0, y, 11.0, 1.3, 2.5, -1.0, 0.0, 'round', frame='trim', glass='glass', sill=False)

TX0, TY0, TH = NX1 - 0.2, FY + 1.5, 21.25                                           # the squat bell tower, set back
TX1, TY1 = TX0 + 6.25, TY0 + 6.25
K.box('white', TX0, TY0, TX1, TY1, -0.3, TH)
T_OUT = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.band('trim', T_OUT, -0.3, 0.85, 0.18)
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
for u in (-2.75, 2.75):
    face('trim', TCX, TY0, 0.0, -1.0, u - 0.38, u + 0.38, 0.0, TH, 0.3)
K.cornice('trim', T_OUT, 16.75, 0.45, 0.7)
K.cornice('trim', T_OUT, TH, 0.62, 0.88)
K.window(TCX, TY0, 9.4, 1.1, 2.0, 0.0, -1.0, 'rect', frame='trim', glass='glass')
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):                    # the belfry's arches on every side
    K.window(TCX + nx * 3.125, TCY + ny * 3.125, 17.4, 1.9, 2.9, nx, ny, 'round', frame='trim', glass='shade', sill=False, bars=False)
K.hip('tile', TX0, TY0, TX1, TY1, TH - 0.05, 4.0, 0.45)
hip_lines('towerCap', TX0, TY0, TX1, TY1, TH - 0.05, 4.0, 0.45)
for cx, cy in T_OUT:
    K.blob('trim', cx, cy, TH + 0.5, 0.44, 1.3)
K.box('trim', TCX - 0.13, TCY - 0.13, TCX + 0.13, TCY + 0.13, TH + 3.75, TH + 6.0)
K.box('trim', TCX - 0.7, TCY - 0.13, TCX + 0.7, TCY + 0.13, TH + 5.0, TH + 5.3)

# ------------------------------------------------------------------ the convent: its long wing beside the church, the cloister's ranges behind
WX0, WY0, WX1, WY1, WH = -30.0, FY + 0.6, NX0 + 0.2, 30.0, 9.5
K.box('white', WX0, WY0, WX1, WY1, -0.3, WH)
W_OUT = [(WX0, WY0), (WX1, WY0), (WX1, WY1), (WX0, WY1)]
K.band('trim', W_OUT, -0.3, 0.7, 0.15)
K.cornice('trim', W_OUT, WH, 0.5, 0.7)
face('trim', WX0, WY0, 0.0, -1.0, -0.2, 0.45, 0.0, WH - 0.5, 0.25)
face('trim', WX0, WY0, -1.0, 0.0, -0.45, 0.2, 0.0, WH - 0.5, 0.25)
roof('tile2', 'conventRoof', WX0, WY0, WX1, WY1, WH - 0.05, 3.0, 0.5)
for k in range(7):
    x = WX0 + 1.7 + 3.15 * k
    if k == 6:
        K.portal(x, WY0, 0.0, 1.6, 3.0, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='trim', door='wood')
    else:
        K.window(x, WY0, 1.1, 1.0, 1.8, 0.0, -1.0, 'rect', frame='trim', glass='glass')
    K.window(x, WY0, 5.4, 1.1, 2.2, 0.0, -1.0, 'rect', frame='trim', glass='glass', hood='cornice')
for y in (23.5, 27.3):
    for z, h in ((1.1, 1.8), (5.4, 2.2)):
        K.window(WX0, y, z, 1.0, h, -1.0, 0.0, 'rect', frame='trim', glass='glass')
for x0, y0, x1, y1 in ((-29.6, 29.8, -24.0, 42.2), (-29.2, 41.8, -7.0, 48.0)):
    K.box('white', x0, y0, x1, y1, -0.3, 7.5)
    K.cornice('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 7.5, 0.4, 0.5)
    roof('tile3', f'cloister{x0:.0f}{y0:.0f}', x0, y0, x1, y1, 7.45, 2.4, 0.45)
for y in (33.0, 37.5):
    K.window(-29.6, y, 4.2, 1.0, 1.8, -1.0, 0.0, 'rect', frame='trim', glass='glass')

# ------------------------------------------------------------------ the lawns' stone kerbs, the cross before the church
for x0, y0, x1, y1 in LAWNS:
    K.clipped('trim', [(x0, y0), (x1, y0), (x1, y0 + 0.35), (x0, y0 + 0.35)], -0.1, 0.22)
    K.clipped('trim', [(x0, y1 - 0.35), (x1, y1 - 0.35), (x1, y1), (x0, y1)], -0.1, 0.22)
    K.clipped('trim', [(x0, y0 + 0.3), (x0 + 0.35, y0 + 0.3), (x0 + 0.35, y1 - 0.3), (x0, y1 - 0.3)], -0.1, 0.2)
    K.clipped('trim', [(x1 - 0.35, y0 + 0.3), (x1, y0 + 0.3), (x1, y1 - 0.3), (x1 - 0.35, y1 - 0.3)], -0.1, 0.2)
cx, cy = CROSS
for h0, h1, r in ((-0.2, 0.4, 2.7), (0.4, 0.8, 2.15), (0.8, 1.2, 1.6), (1.2, 2.5, 1.0)):     # its stepped base and pedestal
    K.box('trim', cx - r, cy - r, cx + r, cy + r, h0, h1)
K.box('trim', cx - 1.15, cy - 1.15, cx + 1.15, cy + 1.15, 2.5, 2.8)
K.box('trim', cx - 0.45, cy - 0.45, cx + 0.45, cy + 0.45, 2.8, 9.4)
K.box('trim', cx - 2.1, cy - 0.42, cx + 2.1, cy + 0.42, 7.1, 7.9)

# ------------------------------------------------------------------ the Santa Casa de Misericórdia: its hospital range and its chapel
EX = 25.0
K.box('white', EX, -3.0, 35.0, 11.0, -0.3, 9.0)
H_OUT = [(EX, -3.0), (35.0, -3.0), (35.0, 11.0), (EX, 11.0)]
K.band('trim', H_OUT, -0.3, 0.7, 0.15)
K.cornice('trim', H_OUT, 9.0, 0.5, 0.7)
roof('tile3', 'casaRoof', EX, -3.0, 35.0, 11.0, 8.95, 2.8, 0.5)
for j in range(5):
    y = -1.6 + 2.8 * j
    if j == 2:
        K.portal(EX, y, 0.0, 1.5, 2.9, -1.0, 0.0, orders=1, shape='round', frame='trim', inner='trim', door='door')
    else:
        K.window(EX, y, 1.1, 1.0, 1.8, -1.0, 0.0, 'rect', frame='trim', glass='glass')
    K.window(EX, y, 5.1, 1.1, 2.1, -1.0, 0.0, 'rect', frame='trim', glass='glass', hood='cornice')
for x in (27.5, 30.5, 33.0):
    for z, h in ((1.1, 1.8), (5.1, 2.1)):
        K.window(x, -3.0, z, 1.0, h, 0.0, -1.0, 'rect', frame='trim', glass='glass')
CY0, CY1, CH = 10.8, 18.5, 10.5
K.box('white', EX, CY0, 35.0, CY1, -0.3, CH)
K.band('trim', [(EX, CY0), (35.0, CY0), (35.0, CY1), (EX, CY1)], -0.3, 0.7, 0.15)
CCY = (CY0 + CY1) / 2
K.pilasters(EX, CY1 - 0.45, EX, CY0 + 0.45, 1, 0.0, CH - 0.6, w=0.8, out=0.3, role='trim')
face('trim', EX, CCY, -1.0, 0.0, -4.2, 4.2, CH - 0.6, CH, 0.5)
K.portal(EX, CCY, 0.0, 1.8, 3.6, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='trim', door='wood')
K.window(EX, CCY, 5.6, 1.2, 2.4, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=False, hood='cornice')
K.balcony(EX, CCY, 5.4, 1.8, -1.0, 0.0, depth=0.6, slab='trim', rail='iron')
scroll_gable('casaGable', EX, CCY, -1.0, 0.0, 3.85, CH - 0.05, 4.4)
K.prism_x('tile', EX + 0.5, 35.4, [(CY0 - 0.4, CH - 0.05), (CY1 + 0.4, CH - 0.05), (CCY, CH + 3.2)])
ridge('chapelRidge', [(EX + 0.5, CCY, CH + 3.2), (35.4, CCY, CH + 3.2)])

# ------------------------------------------------------------------ the old Provincial Palace in ochre, its balconies and pediment
PY0, PY1, PH, PX1 = -23.0, -5.0, 10.5, 34.0
K.box('ochre', EX, PY0, PX1, PY1, -0.3, PH)
P_OUT = [(EX, PY0), (PX1, PY0), (PX1, PY1), (EX, PY1)]
K.band('white', P_OUT, -0.3, 0.8, 0.15)
K.string_course('white', P_OUT, 5.0, 0.2, 0.35)
K.cornice('white', P_OUT, PH, 0.55, 0.75)
roof('tile2', 'palaceRoof', EX, PY0, PX1, PY1, PH - 0.05, 3.0, 0.5)
for y in (PY0 + 0.35, PY1 - 0.35):
    face('white', EX, y, -1.0, 0.0, -0.35, 0.35, 0.0, PH - 0.6, 0.22)
face('white', EX + 0.35, PY0, 0.0, -1.0, -0.35, 0.35, 0.0, PH - 0.6, 0.22)
for j in range(6):
    y = PY0 + 1.5 + 3.0 * j
    if j in (2, 3):
        K.portal(EX, y, 0.0, 1.8, 3.4, -1.0, 0.0, orders=1, shape='round', frame='white', inner='white', door='door')
    else:
        K.window(EX, y, 1.1, 1.1, 2.0, -1.0, 0.0, 'rect', frame='white', glass='glass')
    K.window(EX, y, 5.8, 1.2, 2.6, -1.0, 0.0, 'rect', frame='white', glass='glass', sill=False, hood='cornice')
    K.balcony(EX, y, 5.6, 1.7, -1.0, 0.0, depth=0.6, slab='white', rail='iron')
K.pediment(EX, -9.5, EX, -18.5, PH, 2.0, out=0.5, role='white', fill='ochre')
for x in (27.5, 31.5):
    K.window(x, PY0, 1.1, 1.1, 2.0, 0.0, -1.0, 'rect', frame='white', glass='glass')
    K.window(x, PY0, 5.8, 1.2, 2.6, 0.0, -1.0, 'rect', frame='white', glass='glass', hood='cornice')

# ------------------------------------------------------------------ low colonial houses under red tiles
for j, (x0, y0, x1, y1, h, wall, trim, kind) in enumerate(((TX1 + 0.4, 21.0, 21.4, 28.5, 7.8, 'yellow', 'white', 'hip'),
                                            (21.6, 20.5, 25.2, 28.5, 6.5, 'blue', 'white', 'gable'),
                                            (25.4, 19.6, 32.5, 27.5, 7.8, 'white', 'trim', 'hip'),
                                            (-45.0, 2.0, -39.2, 9.0, 6.0, 'white', 'trim', 'hip'),
                                            (-39.0, 2.0, -33.0, 9.0, 6.5, 'ochre', 'white', 'gable'),
                                            (-32.8, 2.0, -26.5, 9.0, 6.0, 'blue', 'white', 'hip'),
                                            (-38.5, -13.0, -32.5, -6.5, 5.5, 'yellow', 'white', 'hip'),
                                            (-32.3, -13.0, -26.0, -6.5, 5.5, 'green', 'white', 'gable'))):
    K.house(x0, y0, x1, y1, h, wall, roof=('tile', 'tile2', 'tile3')[j % 3], trim=trim, front=(0.0, -1.0), roof_kind=kind, door='door', glass='glass')
side_windows(-45.0, 2.0, 9.0, 2, 1)
side_windows(-38.5, -13.0, -6.5, 2, 1)

# ------------------------------------------------------------------ palms and trees in clumps
for k, (x, y, h) in enumerate(((-23.5, -19.0, 10.0), (-26.0, -16.8, 8.5), (-22.2, -22.0, 9.0), (-25.5, -21.8, 7.5),
                               (20.0, -27.0, 9.5), (22.6, -29.5, 8.0), (19.0, -31.0, 8.8),
                               (-14.0, 34.0, 8.0), (-34.5, 12.0, 9.0), (-39.0, 18.0, 8.0))):
    K.palm(x, y, h, name=f'palm{k}')
for k, (cx, cy, r) in enumerate(((-32.0, -21.0, 4.5), (41.0, -8.0, 4.5), (22.0, 40.0, 6.0), (-40.0, 26.0, 5.0), (42.0, 13.0, 4.5),
                                 (-37.5, 15.0, 3.8), (-42.5, -10.0, 2.8))):
    wood(land, (*PL.xy(cx, cy), r * S), kind='broadleaf', size=0.036, density=1.4, cap=16, seed=41 + k, colours=TREES)

FLOWERS = (('flowerY', -13.0, -9.0), ('flowerW', -5.0, -21.5), ('flowerO', 9.0, -10.0), ('flowerV', 15.0, -22.0), ('flowerW', 14.5, -15.0),
           ('flowerO', -12.5, 4.5), ('flowerY', -5.5, 11.5), ('flowerV', 9.5, 11.0), ('flowerY', 15.5, 4.0))
for k, (role, x, y) in enumerate(FLOWERS):
    flowers(role, x, y, 12, 70 + k)


def lawn_tufts(x, y):
    mx, my = to_m(x, y)
    if not any(within(b, mx, my, -0.9) for b in LAWNS) or any(math.hypot(mx - fx, my - fy) < 1.9 for _, fx, fy in FLOWERS):
        return -1.0
    return 0.3


def outer_tufts(x, y):
    mx, my = to_m(x, y)
    if within(SQ, mx, my, 1.0) or within(FORE, mx, my, 1.0) or on_road(mx, my) or on_road(mx + 1.2, my) or on_road(mx, my + 1.2) or on_road(mx - 1.2, my - 1.2):
        return -1.0
    return 0.3


grass_drifts(land, lawn_tufts, size=0.012, density=1.4, cap=260, seed=19, colours=('#6c923f', '#84a84c', '#5d8738'))
grass_drifts(land, outer_tufts, size=0.016, density=1.3, cap=320, seed=23, colours=('#6a8c3c', '#86a04c', '#5f8236'))

PEOPLE = [(-8.0, -2.5), (-1.0, -14.0), (3.5, -24.0), (10.0, -2.0), (16.0, -3.0), (-12.0, 17.0), (4.0, 15.5), (17.0, 17.0), (-16.0, -2.0),
          (2.0, 2.0), (23.5, -12.0), (-22.0, 6.0), (0.5, -31.0)]
K.people(PEOPLE, PL.people_scale(1.5), seed=1693)
K.build({'white': M['sfWhite'], 'trim': M['sfTrim'], 'tile': M['sfTile'], 'ochre': M['sfOchre'], 'blue': M['sfBlue'], 'yellow': M['sfYellow'],
         'green': M['sfGreen'], 'shade': M['sfShade'], 'door': M['sfDoor'], 'wood': M['sfWood'], 'glass': M['sfGlass'], 'iron': M['sfIron'],
         'palm': M['sfPalm'], 'tile2': M['sfTile2'], 'tile3': M['sfTile3'], 'flowerY': M['sfFlowerY'], 'flowerW': M['sfFlowerW'],
         'flowerO': M['sfFlowerO'], 'flowerV': M['sfFlowerV']}, name='saoFrancisco')
render('sao-francisco-square-sao-cristovao')
