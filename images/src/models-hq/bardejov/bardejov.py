# Bardejov, Slovakia, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the long
# Town Hall Square of the walled Gothic town. In its middle the Town Hall of 1505-1511, white with stone
# trim, its steep tiled roof between two tall Renaissance gables stepped with pinnacles and blind
# arcades, its framed windows and portal; closing the square's north end the Basilica of St Giles: its
# aisled nave and clerestory, the long chancel with its five-sided apse, buttresses and tracery
# windows, the gabled south portal, and the west tower with its clock, belfry lights, corner pinnacles
# and octagonal spire. Along both sides the burgher houses gable-on to the square in their pastel
# colours, each with its stepped, curved or plain gable, framed windows, door and chimney; a back row
# of houses behind each side, a few trees, lamps and people on the cobbles.
# Run: blender -b --factory-startup -P bardejov.py -- bardejov-1024.png 1024 bardejov.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(top='paving')
M['bjCobble'] = material('bjCobble', '#c9bda6', 0.9, vary='#b9ac93', vary_scale=40, bump=0.4, bump_scale=900)
bpy.data.objects['turf'].data.materials[0] = M['bjCobble']   # hq.py paints the rim as the ground meeting it
rng = random.Random(1505)
PL = Plan(0.031, origin=(0.0, 4.0))
S = PL.S


def tiled(name, colour, dark, period=0.4):
    return cavity(banded(material(name, colour, 0.8, vary=dark, vary_scale=30, bump=0.5, bump_scale=300), 'Z', 1.0 / (period * S), 0.6), 0.02, 0.45)


M['bjTile'] = tiled('bjTile', '#a9563a', '#974a31')
M['bjTile2'] = tiled('bjTile2', '#8f4b33', '#7e412c')
M['bjTile3'] = tiled('bjTile3', '#b7663f', '#a35a37')
M['bjSlate'] = tiled('bjSlate', '#4f5256', '#45484c', 0.5)
M['bjStone'] = cavity(material('bjStone', '#ddd3be', 0.85, vary='#cfc4ad', vary_scale=20, bump=0.2, bump_scale=200), 0.05, 0.45)
M['bjTrim'] = cavity(material('bjTrim', '#cbbd9d', 0.8, vary='#bfb08f', vary_scale=30, bump=0.2, bump_scale=200), 0.03, 0.5)
M['bjWhite'] = cavity(material('bjWhite', '#f1ebdf', 0.85, vary='#e9e1d2', vary_scale=15), 0.04, 0.5)
M['bjRecess'] = material('bjRecess', '#9c9283', 0.9)
M['bjShade'] = material('bjShade', '#8e8474', 0.9)
M['bjDial'] = material('bjDial', '#f4efe2', 0.5)
M['bjBrick'] = material('bjBrick', '#9c5a44', 0.85, vary='#8a4f3c', vary_scale=40)
M['bjLamp'] = material('bjLamp', '#fff2c8', 0.3)
M['bjLouvre'] = material('bjLouvre', '#3a3029', 0.9)
WALLS = ['#e8d9a6', '#e9c7b4', '#cfdcbf', '#c8d6e3', '#efe8da', '#e6c98f', '#dcc4cf', '#d7e3cf', '#f0dcb8']
for k, c in enumerate(WALLS):
    M[f'bjW{k}'] = cavity(material(f'bjW{k}', c, 0.85, vary=c, vary_scale=15), 0.04, 0.5)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
BUILT = []                                           # footprints (x0, y0, x1, y1) the trees keep off

# ------------------------------------------------------------------ the burgher houses round the square


def line_z(u, hw, h, rise, over):
    """The roof's top line over a house's front, at u across it."""
    return h - 0.1 + (rise + 0.3) * (1.0 - abs(u) / (hw + over))


def burgher(xf, ya, yb, side, depth, h, wall, gable, roof, k, end=False):
    """A burgher house gable-on to the square, its front at x=xf (side +1: east of the square, facing
    west; -1: west of it, facing east), from ya to yb along the square."""
    nx = -float(side)
    xb = xf + side * depth
    x0, x1 = min(xf, xb), max(xf, xb)
    ym, hw = (ya + yb) / 2, (yb - ya) / 2
    rise = hw * 1.4
    rr = rise * (0.62 if gable != 'tri' else 1.0)
    over = 0.4 if gable == 'tri' else 0.15
    K.prism_x(wall, x0, x1, [(ya, -0.2), (yb, -0.2), (yb, h), (ym, h + rr - 0.55), (ya, h)])
    BUILT.append((x0, ya, x1, yb))
    front = [(xf, ya), (xf, yb)]
    K.relief('trim', xf, ym, nx, 0.0, -0.1, 0.14, [(-hw, -0.2), (hw, -0.2), (hw, 0.8), (-hw, 0.8)])          # plinth
    K.relief('trim', xf, ym, nx, 0.0, -0.1, 0.28, [(-hw, h - 0.4), (hw, h - 0.4), (hw, h), (-hw, h)])        # cornice under the gable
    K.relief('trim', xf, ym, nx, 0.0, -0.1, 0.12, [(-hw, 4.2), (hw, 4.2), (hw, 4.45), (-hw, 4.45)])          # string course
    for lo, hi in ((-hw, -hw + 0.4), (hw - 0.4, hw)):                                                    # quoin strips
        K.relief('trim', xf, ym, nx, 0.0, -0.1, 0.08, [(lo, 0.8), (hi, 0.8), (hi, h - 0.4), (lo, h - 0.4)])
    n = 3 if hw > 3.6 else 2
    us = [(-1.0 + 2.0 * (i + 0.5) / n) * hw * 0.62 for i in range(n)]
    door_u = us[1] if n == 3 else us[k % 2]
    K.opening('door', xf, ym + door_u, 0.0, 1.3, 2.6, nx, 0.0, 'round', 0.3)
    K.relief('trim', xf, ym + door_u, nx, 0.0, -0.1, 0.22, [(-0.95, 0.0), (0.95, 0.0), (0.95, 2.4), (0.0, 3.25), (-0.95, 2.4)])
    for u in us:
        if abs(u - door_u) > 0.5:
            K.window(xf, ym + u, 1.3, 1.0, 1.7, nx, 0.0, frame='trim', glass='glass', depth=0.2)
        K.window(xf, ym + u, 5.0, 1.0, 1.8, nx, 0.0, frame='trim', glass='glass', hood=('cornice', None, None)[k % 3], depth=0.2)
    xr = xf + side * (0.3 if gable != 'tri' else -over)
    K.prism_x(roof, min(xr, xb + side * 0.3), max(xr, xb + side * 0.3), [(ya - over, h - 0.4), (ya - over, h - 0.1), (ym, h + rr + 0.2), (yb + over, h - 0.1), (yb + over, h - 0.4), (ym, h + rr - 0.28)])
    if gable == 'step':
        K.stepped_gable(wall, xf, ya if side > 0 else yb, xf, yb if side > 0 else ya, h - 0.05, rise, steps=4, d0=-0.6, d1=0.15, coping='trim')
    elif gable == 'curve':
        prof = []
        for i in range(25):
            u = -hw + 2 * hw * i / 24
            t = (hw - abs(u)) / hw
            prof.append((u, line_z(u, hw, h, rr, over) + 0.45 + 1.0 * abs(math.sin(1.5 * math.pi * t)) * (0.4 + 0.6 * t)))
        prof = [(-hw, h - 0.05)] + prof + [(hw, h - 0.05)]
        top = max(z for _, z in prof)
        prof = prof[:13] + [(0.0, top + 0.8)] + prof[13:]
        K.relief(wall, xf, ym, nx, 0.0, -0.6, 0.15, prof)
        K.relief('trim', xf, ym, nx, 0.0, -0.62, 0.22, [(-0.55, top + 0.1), (0.55, top + 0.1), (0.0, top + 1.0)])
    gx = xf + nx * (0.15 if gable != 'tri' else 0.0)
    for u in ((-hw * 0.3, hw * 0.3) if hw > 3.2 else (0.0,)):
        K.window(gx, ym + u, h + 0.9, 0.8, 1.3, nx, 0.0, frame='trim', glass='glass', depth=0.2)
    K.window(gx, ym, h + rr * 0.55 + 0.6, 0.6, 0.9, nx, 0.0, frame='trim', glass='glass', sill=False, bars=False, depth=0.2)
    for u in us:                                     # the back wall's windows
        for z in (1.3, 5.0):
            K.window(xb, ym + u, z, 0.9, 1.5, float(side), 0.0, frame='trim', glass='glass', depth=0.2)
    K.window(xb, ym, h + 0.8, 0.7, 1.1, float(side), 0.0, frame='trim', glass='glass', depth=0.2)
    if end:                                          # the side wall at the row's end
        for t in (0.25, 0.5, 0.75):
            for z in (1.3, 5.0):
                K.window(xf + side * depth * t, ya, z, 0.9, 1.5, 0.0, -1.0, frame='trim', glass='glass', depth=0.2)
    if k % 2 == 0:
        cx = xf + side * depth * 0.7
        K.chimney(cx, ym + hw * 0.35, h + rr * 0.45, rr * 0.75, w=0.8, role='brick', cap='trim')


SQ = 19.0                                            # the square's half-width
WIDTHS = [8.0, 7.0, 9.0, 7.5, 8.5, 7.0, 8.0, 9.0, 7.5]
GABLES = ['step', 'tri', 'curve', 'tri', 'step', 'curve', 'tri', 'step', 'curve']
ROOFS = ['tile', 'tile2', 'tile3']
for side in (-1, 1):
    y, k, first = -32.0, 0 if side > 0 else 4, True
    while y < 24.0:
        w = min(WIDTHS[k % len(WIDTHS)], 25.0 - y)
        if w < 5.0:
            break
        depth = 9.0 + (k % 3) * 0.6
        if PL.r(SQ * side + side * (depth + 0.4), y) < PL.reach - 1.0 and PL.r(SQ * side + side * (depth + 0.4), y + w) < PL.reach - 1.0:
            xf = side * (SQ + (0.12 if k % 2 else 0.0))
            burgher(xf, y - 0.05, y + w + 0.05, side, depth, 7.6 + (k * 7 % 5) * 0.4, f'w{k % len(WALLS)}', GABLES[k % len(GABLES)], ROOFS[k % 3], k, first)
            first = False
        y += w
        k += 1

# ------------------------------------------------------------------ the back rows of houses
for side in (-1, 1):
    for j, (ya, yb) in enumerate(((-17.5, -7.0), (-7.0, 3.0), (3.0, 14.0), (14.0, 24.5))):
        xa, xb = side * 31.5, side * (40.0 - (j % 2) * 0.8)
        x0, x1 = min(xa, xb), max(xa, xb)
        if PL.r(xb, ya) > PL.reach - 1.5 or PL.r(xb, yb) > PL.reach - 1.5:
            continue
        K.house(x0, ya + 0.05, x1, yb - 0.05, 7.2 + (j % 2) * 0.9, f'w{(j * 3 + (side > 0) * 2) % len(WALLS)}', roof=ROOFS[(j + 1) % 3], trim='trim',
                front=(float(side), 0.0), roof_kind='gable')
        BUILT.append((x0, ya, x1, yb))

# ------------------------------------------------------------------ the Town Hall in the middle of the square
HX0, HX1, HY0, HY1, ZH = -6.0, 6.0, -21.0, 5.0, 10.0
HALL = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
K.box('white', HX0, HY0, HX1, HY1, -0.2, ZH)
BUILT.append((HX0, HY0, HX1, HY1))
K.plinth('trim', HALL, h=0.9, out=0.25)
K.string_course('trim', HALL, 4.7, out=0.2)
K.cornice('trim', HALL, ZH, out=0.5, h=0.7)
for cx, cy in HALL:                                  # quoins, long and short in turn round each corner
    sx, sy = (1 if cx > 0 else -1), (1 if cy > 0 else -1)
    for j in range(8):
        z = 1.15 + 1.1 * j
        a, b = (0.6, 1.0) if j % 2 else (1.0, 0.6)
        L = [(0.06, 0.06), (-a, 0.06), (-a, -0.3), (-0.3, -0.3), (-0.3, -b), (0.06, -b)]
        K.solid('trim', [(cx + sx * u, cy + sy * v) for u, v in L], z, z + 0.55)
K.prism_y('tile', HY0 + 0.3, HY1 - 0.3, [(HX0 - 0.5, ZH - 0.15), (HX1 + 0.5, ZH - 0.15), (0.0, ZH + 6.85)])
GR = 10.5
for (ax, ay, bx, by, sgn) in ((HX0, HY0, HX1, HY0, -1), (HX1, HY1, HX0, HY1, 1)):
    K.stepped_gable('white', ax, ay, bx, by, ZH - 0.1, GR, steps=4, d0=-0.6, d1=0.3, coping='trim')
    yg = ay + sgn * 0.3                              # the gable's face
    hw, sw, sh = 6.0, 6.0 / 4.5, GR / 5
    for i in range(4):                               # obelisk pinnacles on the steps
        for s in (-1, 1):
            u = s * (hw - (i + 0.5) * sw)
            K.pinnacle(u, yg - sgn * 0.3, ZH - 0.1 + (i + 1) * sh + 0.25, 1.9, 0.42, shaft='trim', top='trim')
    K.pinnacle(0.0, yg - sgn * 0.3, ZH - 0.1 + GR + 0.25, 2.4, 0.5, shaft='trim', top='trim')
    for z, n, half, w, hgt in ((ZH + 0.8, 5, 5.0, 1.1, 1.75), (ZH + 3.2, 3, 3.3, 1.0, 1.85), (ZH + 5.4, 2, 2.0, 0.9, 1.8), (ZH + 7.6, 1, 0.5, 0.75, 1.6)):
        for i in range(n):
            u = -half + 2 * half * (i + 0.5) / n
            if n == 5 and i == 2 or n == 3 and i == 1:
                K.window(u, yg, z + 0.1, 0.7, 1.2, 0.0, float(sgn), frame='trim', glass='glass', depth=0.2)
            else:
                K.opening('recess', u, yg, z, w, hgt, 0.0, float(sgn), 'round', 0.2)
    for u in (-3.6, 0.0, 3.6):                       # the gable end's windows
        K.window(u, ay, 5.6, 1.2, 2.0, 0.0, float(sgn), frame='trim', glass='glass', hood='pediment', depth=0.25)
        if not (sgn < 0 and u == 0.0):
            K.window(u, ay, 1.6, 1.1, 1.8, 0.0, float(sgn), frame='trim', glass='glass', hood='cornice', depth=0.25)
K.portal(0.0, HY0, 0.0, 1.8, 3.0, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', door='door')
for x, nx in ((HX0, -1.0), (HX1, 1.0)):              # the long sides' windows
    for j in range(6):
        y = HY0 + 2.6 + j * 4.2
        K.window(x, y, 5.6, 1.2, 2.0, nx, 0.0, frame='trim', glass='glass', hood='cornice', depth=0.25)
        if j != 2 or nx > 0:
            K.window(x, y, 1.6, 1.1, 1.8, nx, 0.0, frame='trim', glass='glass', depth=0.25)
K.portal(HX0, HY0 + 2.6 + 2 * 4.2, 0.0, 1.6, 2.8, -1.0, 0.0, orders=2, shape='pointed', frame='trim', inner='shade', door='door')

# ------------------------------------------------------------------ the Basilica of St Giles
NX0, NX1, NY0, NY1 = -15.0, 7.0, 32.5, 39.5         # the nave
AY0, AY1, ZA, ZN = 28.0, 44.0, 9.0, 16.5             # the aisles' outer walls, their top, the nave walls' top
K.box('stone', NX0, AY0, NX1, AY1, -0.2, ZA)
K.box('stone', NX0 + 0.1, NY0, NX1 - 0.05, NY1, ZA - 0.5, ZN)
BUILT.append((-23.0, AY0, 21.5, AY1))
K.plinth('trim', [(NX0, AY0), (NX1, AY0), (NX1, AY1), (NX0, AY1)], h=1.0, out=0.2)
for ya, yb, yt in ((AY0 - 0.6, NY0 + 0.1, AY0), (AY1 + 0.6, NY1 - 0.1, AY1)):
    K.prism_x('slate', NX0 - 0.3, NX1 + 0.4, [(ya, ZA - 0.25), (yb, ZA + 4.4), (yb, ZA - 0.25)])
K.prism_x('slate', NX0 - 0.2, NX1 + 0.5, [(NY0 - 0.6, ZN - 0.2), (NY1 + 0.6, ZN - 0.2), (36.0, ZN + 10.0)])
for x in (-15.0 + 0.7, -9.5, -4.0, 1.5, 7.0 - 0.7):  # the aisles' buttresses
    K.buttress(x, AY0, 0.0, -1.0, 1.1, 1.8, ZA - 0.6, steps=2, role='stone')
    K.buttress(x, AY1, 0.0, 1.0, 1.1, 1.8, ZA - 0.6, steps=2, role='stone')
for x in (-12.25, -1.25, 4.25):
    K.gothic_window(x, AY0, 2.6, 2.0, 5.0, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.portal(-6.75, AY0, 0.0, 2.0, 3.6, 0.0, -1.0, orders=3, shape='pointed', frame='trim', inner='shade', door='door', gable=2.4, crockets='trim')
for x in (-12.25, -6.75, -1.25, 4.25):               # the clerestory
    K.gothic_window(x, NY0, ZA + 5.1, 1.3, 2.1, 0.0, -1.0, lights=2, frame='trim', glass='glass')
K.string_course('trim', [(NX0 + 0.1, NY0), (NX1 - 0.05, NY0), (NX1 - 0.05, NY1), (NX0 + 0.1, NY1)], ZN - 0.4, out=0.25)

CX0, CX1, CY0, CY1, ZC, CR = 7.0, 18.0, 33.0, 39.0, 15.0, 3.0      # the chancel and its apse
APSE = [(CX1 + CR * math.cos(math.radians(a)), 36.0 + CR * math.sin(math.radians(a))) for a in (-90, -45, 0, 45, 90)]
CHANCEL = [(CX0 - 0.3, CY0)] + APSE + [(CX0 - 0.3, CY1)]
K.solid('stone', CHANCEL, -0.2, ZC)
K.plinth('trim', CHANCEL, h=1.0, out=0.2)
K.string_course('trim', CHANCEL, 3.6, out=0.2)
K.prism_x('slate', CX0 - 0.3, CX1, [(CY0 - 0.6, ZC - 0.2), (CY1 + 0.6, ZC - 0.2), (36.0, ZC + 8.5)])
bm = K.bm('slate')
ev = [bm.verts.new(PL.p(CX1 + (CR + 0.6) * math.cos(math.radians(a)), 36.0 + (CR + 0.6) * math.sin(math.radians(a)), ZC - 0.2)) for a in (-90, -45, 0, 45, 90)]
apex = bm.verts.new(PL.p(CX1, 36.0, ZC + 8.5))
for k in range(4):
    bm.faces.new((ev[k], ev[k + 1], apex))
bm.faces.new((ev[4], ev[0], apex))
bm.faces.new(list(reversed(ev)))
for x in (10.0, 14.0):
    K.buttress(x, CY0, 0.0, -1.0, 1.0, 1.7, ZC - 1.5, steps=3, role='stone')
    K.buttress(x, CY1, 0.0, 1.0, 1.0, 1.7, ZC - 1.5, steps=3, role='stone')
for a in (-45, 0, 45):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    K.buttress(CX1 + CR * c, 36.0 + CR * s_, c, s_, 1.0, 1.7, ZC - 1.5, steps=3, role='stone')
for x in (8.5, 12.0, 16.0):
    K.gothic_window(x, CY0, 4.2, 1.8, 8.0, 0.0, -1.0, lights=2, frame='trim', glass='glass')
for a in (-67.5, -22.5, 22.5):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    r = CR * math.cos(math.radians(22.5))
    K.gothic_window(CX1 + r * c, 36.0 + r * s_, 4.2, 1.3, 8.0, c, s_, lights=2, frame='trim', glass='glass')

TX0, TX1, TY0, TY1, ZT = -22.0, -14.7, 32.3, 39.7, 31.0           # the west tower
TCX, TCY = (TX0 + -15.0) / 2, 36.0
TOW = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('stone', TX0, TY0, TX1, TY1, -0.2, ZT)
K.plinth('trim', [(TX0, TY0), (-15.0, TY0), (-15.0, TY1), (TX0, TY1)], h=1.2, out=0.25)
for z in (9.0, 18.0, 24.0):
    K.string_course('trim', [(TX0, TY0), (-15.0, TY0), (-15.0, TY1), (TX0, TY1)], z, out=0.25)
for y, ny in ((TY0, -1.0), (TY1, 1.0)):              # its angle buttresses at the west corners
    K.buttress(TX0 + 0.8, y, 0.0, ny, 1.2, 1.6, 17.5, steps=3, role='stone')
    K.buttress(TX0, y - ny * 0.8, -1.0, 0.0, 1.2, 1.6, 17.5, steps=3, role='stone')
K.portal(TX0, TCY, 0.0, 2.2, 4.0, -1.0, 0.0, orders=3, shape='pointed', frame='trim', inner='shade', door='door', gable=2.6, crockets='trim')
for nx, ny, x, y in ((0.0, -1.0, TCX, TY0), (-1.0, 0.0, TX0, TCY), (0.0, 1.0, TCX, TY1), (1.0, 0.0, TX1, TCY)):
    K.gothic_window(x, y, 25.2, 1.9, 4.0, nx, ny, lights=2, frame='trim', glass='louvre')
    if nx < 0 or ny < 0:
        K.gothic_window(x, y, 12.0, 0.9, 2.6, nx, ny, lights=1, frame='trim', glass='glass')
        K.rose(x, y, 20.8, 1.3, nx, ny, M['gold'], M['bjDial'], spokes=12, name=f'clock{int(nx)}{int(ny)}')
K.band('trim', TOW, ZT - 0.7, ZT, 0.35)
for sx in (TX0 + 0.55, TX1 - 0.85):
    for sy in (TY0 + 0.55, TY1 - 0.55):
        K.pinnacle(sx, sy, ZT, 5.2, 1.0, shaft='stone', top='trim', crockets='trim')
K.spire(TCX, TCY, ZT - 0.1, 3.0, 19.0, M['bjSlate'], sides=8, crockets='trim', finial='cross', finial_mat=M['gold'], bands=(0.3,), band_mat=M['gold'], name='bjSpire')

# ------------------------------------------------------------------ lamps, trees, people
for y in (-28.0, -14.0, 0.0, 14.0):
    for x in (-15.5, 15.5):
        K.lamp(x, y, 4.2, role='iron')


def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 1.0
    return any(x0 - m < xm < x1 + m and y0 - m < ym < y1 + m for x0, y0, x1, y1 in BUILT)


def tile_poly(pts):
    return [PL.xy(x, y) for x, y in pts]


for k, pts in enumerate(([(-46.0, -40.0), (-30.0, -40.0), (-30.0, -20.0), (-46.0, -20.0)], [(30.0, -40.0), (46.0, -40.0), (46.0, -20.0), (30.0, -20.0)],
                         [(-42.0, 26.0), (-23.5, 26.0), (-23.5, 48.0), (-42.0, 48.0)], [(22.5, 26.0), (42.0, 26.0), (42.0, 48.0), (22.5, 48.0)])):
    wood(area=tile_poly(pts), kind='broadleaf', size=0.075, cap=22, seed=40 + k, avoid=keep_clear, gaps=0.1)
spots = [(rng.uniform(-14.0, 14.0), rng.uniform(-38.0, 24.0)) for _ in range(40)]
spots = [p for p in spots if not (HX0 - 1.5 < p[0] < HX1 + 1.5 and HY0 - 1.5 < p[1] < HY1 + 1.5)][:16]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1505)

mats = {'tile': M['bjTile'], 'tile2': M['bjTile2'], 'tile3': M['bjTile3'], 'slate': M['bjSlate'], 'stone': M['bjStone'], 'trim': M['bjTrim'],
        'white': M['bjWhite'], 'recess': M['bjRecess'], 'shade': M['bjShade'], 'glass': M['window'], 'door': M['door'], 'brick': M['bjBrick'],
        'louvre': M['bjLouvre'], 'iron': M['iron'], 'lampGlass': M['bjLamp']}
mats.update({f'w{k}': M[f'bjW{k}'] for k in range(len(WALLS))})
K.build(mats)

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bardejov')
