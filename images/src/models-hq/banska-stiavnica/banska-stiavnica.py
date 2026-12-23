# Banská Štiavnica, Slovakia, the old mining town, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres: the Old Castle at the head of the town, the Romanesque church turned keep under its
# steep red roof with its apse, the white gate tower with its clocks and pyramid roof, the round bastion
# under a shingle cone, the corner tower and the ranges round the court, its white curtain walls under
# shingle copings; Holy Trinity Square below it with the plague column on its balustraded steps, lined
# with pastel burgher houses under steep red roofs; the New Castle on its green knoll, the tall white
# block with its four corner towers; gardens and trees, lamps, people.
# Run: blender -b --factory-startup -P banska-stiavnica.py -- banska-stiavnica-1024.png 1024 banska-stiavnica.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1564)
PL = Plan(0.0325, origin=(3.0, -4.0))
S = PL.S
M['bsGrass'] = material('bsGrass', '#78a14b', 0.9, vary='#6b9444', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['bsGrass']   # hq.py paints the rim as the ground meeting it


def tiled(name, colour, dark, period=0.4):
    return cavity(banded(material(name, colour, 0.8, vary=dark, vary_scale=30, bump=0.5, bump_scale=300), 'Z', 1.0 / (period * S), 0.6), 0.02, 0.45)


M['bsTile'] = tiled('bsTile', '#b4552f', '#a04a29')
M['bsTile2'] = tiled('bsTile2', '#9a4a2f', '#874129')
M['bsShingle'] = tiled('bsShingle', '#5d5149', '#52473f', 0.35)
M['bsWhite'] = cavity(material('bsWhite', '#f1ece1', 0.85, vary='#e8e2d5', vary_scale=15), 0.04, 0.5)
M['bsStone'] = cavity(material('bsStone', '#cfc6b5', 0.85, vary='#c3b9a7', vary_scale=20, bump=0.2, bump_scale=200), 0.04, 0.45)
M['bsCobble'] = material('bsCobble', '#a59b8b', 0.9, vary='#978d7d', vary_scale=40, bump=0.4, bump_scale=900)
M['bsShade'] = material('bsShade', '#a99f8f', 0.9)
M['bsDark'] = material('bsDark', '#2f2a26', 0.95)
M['bsDoor'] = material('bsDoor', '#5a3f2c', 0.7)
M['bsDial'] = material('bsDial', '#f4efe2', 0.5)
M['bsLamp'] = material('bsLamp', '#fff2c8', 0.3)
M['bsBrick'] = material('bsBrick', '#9c5a44', 0.85, vary='#8a4f3c', vary_scale=40)
PASTEL = ('#ecc65e', '#eba48e', '#b5d3a2', '#a9c6df', '#f0b674', '#dba8c4', '#f3efe4', '#e8d58a')
for k, c in enumerate(PASTEL):
    M[f'bsW{k}'] = cavity(material(f'bsW{k}', c, 0.85, vary=c, vary_scale=15), 0.04, 0.5)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
BUILT = []


def win(x, y, z, nx, ny, w=1.0, h=1.6):
    K.window(x, y, z, w, h, nx, ny, frame='stone', glass='glass', sill=True, bars=True, depth=0.2)


# ------------------------------------------------------------------ the Old Castle: curtain walls, bastion, gate tower
CW = [(-20.0, 4.0), (14.0, 2.0), (22.0, 14.0), (18.0, 32.0), (-6.0, 36.0), (-22.0, 26.0)]
K.band('white', CW, -0.2, 7.0, 1.2)
K.band('shingle', offset_outline(CW, -0.35), 6.95, 7.35, 1.95)
K.band('shingle', offset_outline(CW, 0.15), 7.3, 7.75, 0.9)
for (ax, ay), (bx, by) in zip(CW, CW[1:] + CW[:1]):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    for k in range(max(1, int(L / 4.5))):
        t = (k + 0.5) / max(1, int(L / 4.5))
        K.opening('dark', ax + (bx - ax) * t + nx * 1.2, ay + (by - ay) * t + ny * 1.2, 4.6, 0.35, 0.9, nx, ny, 'rect', 0.25)
BUILT.append((-30.0, 0.0, 24.0, 38.0))
slab('bsCourt', M['bsCobble'], [PL.xy(x, y) for x, y in offset_outline(CW, -0.05)], G - 0.002, G + 0.0015, margin=0.006, ground=False)

BC, BR = (-23.5, 14.5), 5.5                          # the round bastion
lathe('bsBastion', M['bsWhite'], [(BR * S, 0.0), (BR * S, 9.6 * S), (0.0, 9.6 * S)], PL.p(*BC, -0.2), segs=40)
lathe('bsBastionEave', M['bsStone'], [((BR + 0.25) * S, 0.0), ((BR + 0.25) * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(*BC, 9.0), segs=40)
lathe('bsBastionRoof', M['bsShingle'], [((BR + 0.7) * S, 0.0), ((BR + 0.7) * S, 0.3 * S), (0.35 * S, 4.6 * S), (0.0, 4.7 * S)], PL.p(*BC, 9.2), segs=40)
for k in range(9):
    a = math.radians(110 + 20 * k)
    K.opening('dark', BC[0] + BR * math.cos(a), BC[1] + BR * math.sin(a), 5.2, 0.35, 0.9, math.cos(a), math.sin(a), 'rect', 0.3)

GX0, GY0, GX1, GY1 = -1.25, -0.5, 5.25, 6.0          # the gate tower
K.box('white', GX0, GY0, GX1, GY1, -0.2, 17.0)
GT = [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)]
K.plinth('stone', GT, 0.9, 0.2)
K.cornice('stone', GT, 17.0, 0.5, 0.7)
K.hip('tile', GX0, GY0, GX1, GY1, 16.95, 7.0, 0.45)
lathe('bsGateFinial', M['gold'], [(0.12 * S, 0.0), (0.35 * S, 0.4 * S), (0.0, 0.8 * S), (0.05 * S, 1.6 * S), (0.0, 1.7 * S)], PL.p((GX0 + GX1) / 2, (GY0 + GY1) / 2, 24.3), segs=12, smooth=True)
K.opening('dark', (GX0 + GX1) / 2, GY0, 0.0, 2.6, 3.8, 0.0, -1.0, 'round', 0.4)
K.relief('stone', (GX0 + GX1) / 2, GY0, 0.0, -1.0, -0.1, 0.22, [(-1.9, 0.0), (1.9, 0.0), (1.9, 4.9), (-1.9, 4.9)])
K.rose((GX0 + GX1) / 2, GY0, 13.6, 1.0, 0.0, -1.0, M['bsDark'], M['bsDial'], 12, 'bsClockS')
K.rose(GX0, (GY0 + GY1) / 2, 13.6, 1.0, -1.0, 0.0, M['bsDark'], M['bsDial'], 12, 'bsClockW')
for z in (7.0, 10.2):
    win((GX0 + GX1) / 2, GY0, z, 0.0, -1.0, 0.9, 1.4)
    win(GX0, (GY0 + GY1) / 2, z, -1.0, 0.0, 0.9, 1.4)

# the keep, once the Romanesque church: its steep roof, windows and apse
KX0, KX1, KY0, KY1, KH = -9.0, 9.0, 15.0, 26.0, 15.0
KM = (KY0 + KY1) / 2
K.box('white', KX0, KY0, KX1, KY1, -0.2, KH)
KO = [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)]
K.plinth('stone', KO, 1.0, 0.25)
K.band('stone', KO, KH - 0.45, KH, 0.3)
K.prism_x('white', KX0, KX1, [(KY0, KH - 0.05), (KY1, KH - 0.05), (KM, KH + 5.75)])
K.prism_x('tile', KX0 - 0.4, KX1 + 0.4, [(KY0 - 0.4, KH - 0.25), (KM, KH + 6.0), (KY1 + 0.4, KH - 0.25), (KY1 + 0.4, KH + 0.15), (KM, KH + 6.4), (KY0 - 0.4, KH + 0.15)])
for x in (-6.0, -2.0, 2.0, 6.0):
    for z in (4.0, 8.4, 12.0):
        win(x, KY0, z, 0.0, -1.0)
for y in (18.0, 23.0):
    for z in (4.0, 8.4, 12.0):
        win(KX0, y, z, -1.0, 0.0)
K.opening('dark', KX0, KM, KH + 2.0, 0.9, 1.4, -1.0, 0.0, 'round', 0.3)
K.chimney(-4.0, 22.5, KH + 2.0, 5.0, role='white', cap='stone')
K.apse(KX1, KM, 4.0, 11.0, 2.6, 0.0, wall='white', roof='tile', trim='stone', recess='shade', bays=3, windows=(-40, 0, 40), window_w=0.6, window_h=2.2)

# the ranges round the court and the corner tower
K.box('white', -4.0, 28.6, 14.0, 32.2, -0.2, 9.0)
K.hip('tile2', -4.0, 28.6, 14.0, 32.2, 8.95, 2.6, 0.4)
for x in (-1.0, 3.0, 7.0, 11.0):
    for z in (1.2, 5.0):
        win(x, 28.6, z, 0.0, -1.0, 0.9, 1.4)
K.box('white', -19.0, 7.0, -14.0, 22.0, -0.2, 8.0)
K.hip('tile2', -19.0, 7.0, -14.0, 22.0, 7.95, 2.2, 0.4)
for y in (10.0, 14.0, 18.0):
    win(-14.0, y, 4.4, 1.0, 0.0, 0.9, 1.4)
K.box('white', 14.5, 28.0, 20.5, 34.0, -0.2, 13.0)
K.band('stone', [(14.5, 28.0), (20.5, 28.0), (20.5, 34.0), (14.5, 34.0)], 12.6, 13.0, 0.3)
K.hip('tile', 14.5, 28.0, 20.5, 34.0, 12.95, 5.0, 0.4)
for z in (5.0, 9.0):
    win(17.5, 28.0, z, 0.0, -1.0, 0.9, 1.4)

# ------------------------------------------------------------------ Holy Trinity Square and its plague column
slab('bsSquare', M['bsCobble'], [PL.xy(x, y) for x, y in ((-15.2, -38.2), (15.2, -38.2), (15.2, 0.6), (-15.2, 0.6))], G - 0.002, G + 0.0015, margin=0.006, ground=False)
TX, TY = 0.0, -15.0
K.box('stone', TX - 4.5, TY - 4.5, TX + 4.5, TY + 4.5, -0.2, 0.5)
K.box('stone', TX - 3.6, TY - 3.6, TX + 3.6, TY + 3.6, 0.45, 1.3)
K.parapet([(TX - 3.4, TY - 3.4), (TX + 3.4, TY - 3.4), (TX + 3.4, TY + 3.4), (TX - 3.4, TY + 3.4)], 1.3, closed=True, h=0.9, spacing=0.6, role='stone')
K.box('stone', TX - 1.4, TY - 1.4, TX + 1.4, TY + 1.4, 1.25, 4.8)
K.cornice('stone', [(TX - 1.4, TY - 1.4), (TX + 1.4, TY - 1.4), (TX + 1.4, TY + 1.4), (TX - 1.4, TY + 1.4)], 4.8, 0.4, 0.6)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.box('stone', TX + sx * 2.4 - 0.45, TY + sy * 2.4 - 0.45, TX + sx * 2.4 + 0.45, TY + sy * 2.4 + 0.45, 1.25, 2.1)
        K.blob('statue', TX + sx * 2.4, TY + sy * 2.4, 3.0, 0.42, 2.2)
lathe('bsColumn', M['bsStone'], [(0.75 * S, 0.0), (0.55 * S, 8.0 * S), (0.8 * S, 8.3 * S), (0.8 * S, 8.7 * S), (0.0, 8.7 * S)], PL.p(TX, TY, 4.75), segs=20, smooth=True)
K.blob('gold', TX, TY, 14.1, 1.0, 0.7)
for k in range(3):
    a = 2 * math.pi * k / 3
    K.blob('gold', TX + 0.7 * math.cos(a), TY + 0.7 * math.sin(a), 14.8, 0.38, 1.6)
K.blob('gold', TX, TY, 15.6, 0.3, 1.0)


# ------------------------------------------------------------------ the burgher houses round the square
def burgher(x0, y0, x1, y1, h, front):
    wall = f'w{rng.randrange(len(PASTEL))}'
    roof = rng.choice(('tile', 'tile', 'tile2', 'shingle'))
    BUILT.append((x0, y0, x1, y1))
    K.box(wall, x0, y0, x1, y1, -0.2, h)
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('stone', out, -0.2, 0.7, 0.12)
    K.band('stone', out, h - 0.4, h, 0.25)
    xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
    rise = hw * 0.95
    K.prism_y(wall, y0, y1, [(x0, h - 0.05), (x1, h - 0.05), (xm, h + rise - 0.25)])
    K.prism_y(roof, y0 - 0.35, y1 + 0.35, [(x0 - 0.4, h - 0.25), (xm, h + rise), (x1 + 0.4, h - 0.25), (x1 + 0.4, h + 0.15), (xm, h + rise + 0.4), (x0 - 0.4, h + 0.15)])
    n = max(2, int((y1 - y0) / 2.4))
    floors = max(1, int((h - 0.5) / 3.2))
    door = rng.randrange(n)
    for xf, nx in ((x1, 1.0), (x0, -1.0)) if front > 0 else ((x0, -1.0), (x1, 1.0)):
        for f in range(floors):
            for j in range(n):
                y = y0 + (y1 - y0) * (j + 0.5) / n
                if f == 0 and j == door and nx == front:
                    K.opening('door', xf, y, 0.0, 1.3, 2.5, nx, 0.0, 'round', 0.3)
                    continue
                win(xf, y, 1.2 + f * 3.2, nx, 0.0)
    if rng.random() < 0.5:
        K.chimney(xm + rng.uniform(-1.0, 1.0), y0 + (y1 - y0) * rng.uniform(0.25, 0.75), h + rise * 0.4, rise * 0.75, role='brick', cap='stone')


def row(xa, xb, ya, yb, front):
    y = ya
    while y < yb - 4.0:
        w = min(rng.uniform(7.0, 10.0), yb - y)
        j = rng.uniform(-0.3, 0.3)
        if front > 0:
            burgher(xa, y, xb + j, y + w, rng.uniform(7.0, 9.5), front)
        else:
            burgher(xa + j, y, xb, y + w, rng.uniform(7.0, 9.5), front)
        y += w - 0.08


row(-27.0, -15.5, -34.0, -1.0, 1.0)
row(15.5, 27.0, -16.0, -1.0, -1.0)
for x, y in ((-12.5, -30.0), (12.5, -30.0), (-12.5, -6.0), (12.5, -6.0)):
    K.lamp(x, y, 4.2, role='iron')

# ------------------------------------------------------------------ St Catherine's church and the Town Hall at the square's lower end
SX0, SX1, SY0, SY1, SH = -8.0, 6.0, -45.0, -38.0, 9.0
SM = (SY0 + SY1) / 2
K.box('white', SX0, SY0, SX1, SY1, -0.2, SH)
SO = [(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)]
K.plinth('stone', SO, 0.8, 0.2)
K.band('stone', SO, SH - 0.4, SH, 0.25)
K.prism_x('white', SX0, SX1, [(SY0, SH - 0.05), (SY1, SH - 0.05), (SM, SH + 4.6)])
K.prism_x('tile2', SX0 - 0.4, SX1 + 0.4, [(SY0 - 0.4, SH - 0.25), (SM, SH + 5.0), (SY1 + 0.4, SH - 0.25), (SY1 + 0.4, SH + 0.15), (SM, SH + 5.4), (SY0 - 0.4, SH + 0.15)])
for x in (-4.5, -1.0, 2.5):
    K.buttress(x, SY0, 0.0, -1.0, 0.8, 1.2, 6.5, steps=2, role='stone', z0=-0.2)
for x in (-6.2, -2.75, 0.75, 4.25):
    for ny, y in ((-1.0, SY0), (1.0, SY1)):
        K.gothic_window(x, y, 2.6, 1.2, 4.2, 0.0, ny, lights=2, frame='stone', glass='glass', depth=0.35)
K.portal(SX0, SM, 0.0, 1.5, 2.8, -1.0, 0.0, orders=2, shape='pointed', frame='stone', inner='shade', door='door', step=0.35)
K.gothic_window(SX0, SM, 4.3, 1.5, 3.4, -1.0, 0.0, lights=3, frame='stone', glass='glass', depth=0.35)
K.opening('door', -1.0, SY1, 0.0, 1.5, 2.8, 0.0, 1.0, 'pointed', 0.3)
K.apse(SX1, SM, 3.0, 8.5, 2.6, 0.0, wall='white', roof='tile2', trim='stone', recess='shade', sides=3, windows=(-60, 0, 60), window_w=0.6, window_h=2.6)
K.box('white', -1.6, SM - 0.8, 0.0, SM + 0.8, SH + 3.0, SH + 6.8)
K.opening('dark', -0.8, SM - 0.8, SH + 5.3, 0.5, 1.0, 0.0, -1.0, 'round', 0.2)
K.spire(-0.8, SM, SH + 6.75, 1.0, 4.5, M['bsShingle'], sides=8, finial='ball', finial_mat=M['gold'], name='bsCatSpire')
BUILT.append((SX0 - 0.5, SY0 - 1.5, SX1 + 3.5, SY1 + 0.5))

HX0, HX1, HY0, HY1, HH = 10.0, 20.0, -44.0, -37.0, 9.0
K.box('w6', HX0, HY0, HX1, HY1, -0.2, HH)
HO = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
K.plinth('stone', HO, 0.8, 0.2)
K.band('stone', HO, HH - 0.4, HH, 0.3)
K.hip('tile', HX0, HY0, HX1, HY1, HH - 0.05, 3.0, 0.4)
for x in (15.8, 18.4):
    for ny, y in ((-1.0, HY0), (1.0, HY1)):
        for z in (1.3, 5.0):
            win(x, y, z, 0.0, ny)
K.opening('door', 17.1, HY1, 0.0, 1.4, 2.6, 0.0, 1.0, 'round', 0.3)
RX0, RX1, RY0, RY1, RH = 9.8, 14.2, -42.6, -38.2, 21.0     # the Town Hall's clock tower
K.box('w6', RX0, RY0, RX1, RY1, -0.2, RH)
RO = [(RX0, RY0), (RX1, RY0), (RX1, RY1), (RX0, RY1)]
K.string_course('stone', RO, 9.6, 0.25, 0.4)
K.string_course('stone', RO, 15.0, 0.25, 0.4)
K.cornice('stone', RO, RH, 0.45, 0.7)
RCX, RCY = (RX0 + RX1) / 2, (RY0 + RY1) / 2
for nx, ny, fx, fy in ((0.0, -1.0, RCX, RY0), (-1.0, 0.0, RX0, RCY), (0.0, 1.0, RCX, RY1)):
    K.opening('dark', fx, fy, 15.8, 0.9, 1.8, nx, ny, 'round', 0.3)
    win(fx, fy, 11.0, nx, ny, 0.8, 1.4)
K.rose(RCX, RY0, 18.7, 0.9, 0.0, -1.0, M['bsDark'], M['bsDial'], 12, 'bsHallClockS')
K.rose(RX0, RCY, 18.7, 0.9, -1.0, 0.0, M['bsDark'], M['bsDial'], 12, 'bsHallClockW')
K.rose(RCX, RY1, 18.7, 0.9, 0.0, 1.0, M['bsDark'], M['bsDial'], 12, 'bsHallClockN')
cap = [(2.6, 0.0), (2.6, 0.3), (2.15, 0.5), (2.45, 1.6), (1.7, 2.7), (0.65, 3.5), (0.65, 4.6), (1.0, 4.8), (0.85, 5.6), (0.3, 6.2), (0.0, 6.9)]
lathe('bsHallCap', M['bsShingle'], [(a * S, b * S) for a, b in cap], PL.p(RCX, RCY, RH - 0.05), segs=8)
lathe('bsHallFinial', M['gold'], [(0.1 * S, 0.0), (0.3 * S, 0.3 * S), (0.0, 0.6 * S)], PL.p(RCX, RCY, RH + 6.8), segs=12, smooth=True)
BUILT.append((RX0 - 0.5, HY0 - 0.5, HX1 + 0.5, HY1 + 0.5))

# ------------------------------------------------------------------ the New Castle on its knoll
NX, NY, NH, NW = 24.0, -27.0, 17.0, 4.5
K.box('stone', NX - 8.0, NY - 8.0, NX + 8.0, NY + 8.0, -0.2, 1.1)
K.box('white', NX - NW, NY - NW, NX + NW, NY + NW, 0.9, NH)
NO = [(NX - NW, NY - NW), (NX + NW, NY - NW), (NX + NW, NY + NW), (NX - NW, NY + NW)]
K.band('stone', NO, NH - 0.45, NH, 0.3)
K.hip('tile', NX - NW, NY - NW, NX + NW, NY + NW, NH - 0.05, 6.5, 0.4)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
    for z in (3.0, 6.4, 9.8, 13.2):
        win(NX + nx * NW, NY + ny * NW, z, nx, ny, 0.8, 1.3)
K.opening('door', NX, NY - NW, 1.1, 1.4, 2.6, 0.0, -1.0, 'round', 0.3)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        cx, cy = NX + sx * NW, NY + sy * NW
        K.box('white', cx - 2.0, cy - 2.0, cx + 2.0, cy + 2.0, 0.9, NH + 2.5)
        K.band('stone', [(cx - 2.0, cy - 2.0), (cx + 2.0, cy - 2.0), (cx + 2.0, cy + 2.0), (cx - 2.0, cy + 2.0)], NH + 2.05, NH + 2.5, 0.25)
        K.hip('tile', cx - 2.0, cy - 2.0, cx + 2.0, cy + 2.0, NH + 2.45, 4.0, 0.35)
        for z in (5.0, 11.0, 16.0):
            K.opening('dark', cx + sx * 2.0, cy, z, 0.35, 0.9, sx, 0.0, 'rect', 0.25)
            K.opening('dark', cx, cy + sy * 2.0, z, 0.35, 0.9, 0.0, sy, 'rect', 0.25)
BUILT.append((NX - 8.0, NY - 8.0, NX + 8.0, NY + 8.0))
slab('bsLane', M['bsCobble'], [PL.xy(x, y) for x, y in ((15.2, -21.0), (NX - 8.0, -21.0), (NX - 8.0, -19.0), (15.2, -19.0))], G - 0.002, G + 0.0015, margin=0.006, ground=False)

# ------------------------------------------------------------------ gardens, trees, people
def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 0.6
    return any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT) or (-15.5 - m < xm < 15.5 + m and ym < 1.0 + m)


for k, (x, y, r) in enumerate(((-36.0, -14.0, 8.0), (-34.0, 14.0, 7.0), (-14.0, 41.0, 7.0), (14.0, 40.0, 7.0), (33.0, 10.0, 8.0), (38.0, -14.0, 6.0), (10.0, -42.0, 6.0))):
    tx, ty = PL.xy(x, y)
    wood(area=(tx, ty, r * S), kind='broadleaf', size=0.07, cap=16, seed=90 + k, avoid=keep_clear, gaps=0.25)
spots = [(rng.uniform(-12.0, 12.0), rng.uniform(-34.0, -2.0)) for _ in range(30)]
spots = [p for p in spots if abs(p[0] - TX) > 5.5 or abs(p[1] - TY) > 5.5][:12] + [(2.0, -3.0), (6.0, 10.0), (-3.0, 9.5)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1564)

mats = {'white': M['bsWhite'], 'stone': M['bsStone'], 'shade': M['bsShade'], 'dark': M['bsDark'], 'door': M['bsDoor'], 'glass': M['glass'],
        'tile': M['bsTile'], 'tile2': M['bsTile2'], 'shingle': M['bsShingle'], 'brick': M['bsBrick'], 'statue': M['bsStone'], 'gold': M['gold'],
        'iron': M['iron'], 'lampGlass': M['bsLamp']}
mats.update({f'w{k}': M[f'bsW{k}'] for k in range(len(PASTEL))})
K.build(mats)

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('banska-stiavnica')
