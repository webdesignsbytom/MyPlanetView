# Querétaro, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the aqueduct (1726-38)
# striding across the valley on its tall slender arches of pink cantera stone, its piers with their impost
# mouldings, the deck and the channel's parapets on top, coming out of the Sangremal hill on the left and
# going back into the rising ground on the right; on the hill the church and convent of the Santa Cruz: its
# stone front with carved portal, pilasters, choir window and curved crest, the bell tower with its belfry,
# bells and cupola, the yellow-tiled dome on its windowed drum, the convent's arcade, the atrium with its
# cross; the street under an arch, jacaranda and laurel groups, colonial houses, people.
# Run: blender -b --factory-startup -P queretaro.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1726)
PL = Plan(0.024, origin=(0.0, 0.0))
S = PL.S
REACH_M = PL.reach
M['qtStone'] = cavity(material('qtStone', '#d1a287', 0.9, vary='#c4967c', vary_scale=10, bump=0.35, bump_scale=170), 0.05, 0.45)
M['qtTrim'] = cavity(material('qtTrim', '#e0bba0', 0.88, vary='#d5b095', vary_scale=10, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtChurch'] = cavity(material('qtChurch', '#d8ad86', 0.9, vary='#cda27c', vary_scale=12, bump=0.3, bump_scale=170), 0.04, 0.5)
M['qtCream'] = cavity(material('qtCream', '#eed8b8', 0.86, vary='#e4cdac', vary_scale=12, bump=0.2, bump_scale=170), 0.04, 0.5)
M['qtDome'] = cavity(material('qtDome', '#e6bf4e', 0.45, vary='#dab345', vary_scale=14, coat=0.3), 0.03, 0.5)
M['qtRoof'] = material('qtRoof', '#ddd0bb', 0.92, vary='#d2c5b0', vary_scale=20, bump=0.2, bump_scale=200)
M['qtHouse'] = cavity(material('qtHouse', '#e6c9a0', 0.9, vary='#dcbe95', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtHouse2'] = cavity(material('qtHouse2', '#d79a6f', 0.9, vary='#cd9066', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtDark'] = material('qtDark', '#2b241e', 0.95)
M['qtDoor'] = material('qtDoor', '#5a3a22', 0.7)
M['qtShade'] = material('qtShade', '#8a6a55', 0.9)
M['qtBronze'] = material('qtBronze', '#5c4a2c', 0.45, metallic=0.6)
M['qtRoad'] = material('qtRoad', '#8e8a82', 0.92, vary='#86827a', vary_scale=60, bump=0.2, bump_scale=800)
M['qtPave'] = material('qtPave', '#cdb89c', 0.95, vary='#c2ad91', vary_scale=60, bump=0.25, bump_scale=700)
M['qtHouse3'] = cavity(material('qtHouse3', '#dcb064', 0.9, vary='#d2a65b', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtConvent'] = cavity(material('qtConvent', '#e8d2b0', 0.9, vary='#ddc7a5', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)


YA, T = 2.0, 2.0                                      # the aqueduct's line and its thickness
ZC = 20.0                                             # the channel's top
ZD = ZC - 1.2                                         # the deck's underside
BAY, PW = 11.0, 1.8                                   # pier spacing and a pier's width: slim, tall arches
PIERS = [-18.0 + BAY * k for k in range(7)]           # -18 ... 48, the end ones buried in the hills
SPAN = BAY - PW
ZS = ZD - SPAN / 2                                    # the arches' springing
DX0, DX1 = -21.0, 47.0                                # the deck's ends, buried in the hills
HH = 21.0                                             # the hills' height
RX = (PIERS[2] + PIERS[3]) / 2                        # the street, under an arch


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def rim_blend(xm, ym):
    return sst(46.0, 60.0, math.hypot(xm - PL.ox, ym - PL.oy))


def ground_m(xm, ym):
    hill = HH * (sst(-2.0, -21.0, xm) * sst(-48.0, -28.0, ym) + sst(24.0, 44.0, xm))
    rough = sst(4.5, 7.5, abs(xm - RX))               # the street's strip lies flat
    return hill * (1.0 - rim_blend(xm, ym)) + 0.12 * rough * mnoise.noise(Vector((xm * 0.08, ym * 0.08, 0.4)))


# ------------------------------------------------------------------ the plan: the Santa Cruz on the Sangremal hill
NX0, NX1, NY0, NY1 = -34.0, -22.0, -12.0, 10.0       # the nave
NCX = (NX0 + NX1) / 2
TX0, TX1, TY0, TY1 = -39.5, -34.0, -12.3, -6.8       # the tower, left of the front
CVX0, CVX1, CVY0, CVY1 = -45.0, -34.0, -4.5, 9.0     # the convent
AX0, AX1, AY0, AY1 = -40.0, -22.0, -21.0, -12.0      # the atrium


class Valley(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            if abs(xm - RX) < 3.2 * (1.0 - sst(42.0, 53.0, abs(ym))):
                return IROAD
            if AX0 < xm < AX1 and AY0 < ym < AY1 + 0.5:
                return IPAVE
        return Land.pick(self, z, nzv, x, y)


land = Valley(base=lambda x, y: ground_m(*to_m(x, y)) * S, grass=('#869a4e', '#93a558'), earth='#7f924b', cut='#7d6a4c')
IROAD = land.mat(M['qtRoad'])
IPAVE = land.mat(M['qtPave'])
land.build()
K = Kit(PL)


def hz(xm, ym):
    return land.z(*PL.xy(xm, ym)) / S


def low(x0, y0, x1, y1):
    return min(hz(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1))


def half_round(span, zs, n=14):
    return [(-span / 2 * math.cos(math.pi * k / n), zs + span / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]


def statue(x, y, z, h, name):
    prof = [(0.0, 0.0), (0.3, 0.0), (0.32, 0.55), (0.24, 0.8), (0.12, 0.84), (0.15, 0.9), (0.13, 1.0), (0.0, 1.0)]
    lathe(name, M['qtCream'], [(r * h / 1.8 * S, (z + h * t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


def urn(x, y, z, s, name):
    prof = [(0.32, 0.0), (0.32, 0.12), (0.18, 0.2), (0.34, 0.45), (0.3, 0.62), (0.12, 0.72), (0.18, 0.82), (0.0, 1.05)]
    lathe(name, M['qtCream'], [(r * s * S, (z + s * t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


def bell(x, y, z, name):
    prof = [(0.0, 0.0), (0.55, 0.0), (0.5, 0.15), (0.36, 0.5), (0.3, 0.85), (0.15, 0.95), (0.0, 0.95)]
    lathe(name, M['qtBronze'], [(r * S, (z + t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


# ------------------------------------------------------------------ the aqueduct: piers, arches, deck, parapets
for x in PIERS:
    z0 = low(x - PW / 2 - 0.3, YA - T / 2 - 0.3, x + PW / 2 + 0.3, YA + T / 2 + 0.3) - 0.6
    K.box('stone', x - PW / 2, YA - T / 2, x + PW / 2, YA + T / 2, ZS - 0.5, ZD + 0.3)   # the pier's head, up into the deck
    if z0 >= ZS - 0.05:
        continue
    K.box('stone', x - PW / 2, YA - T / 2, x + PW / 2, YA + T / 2, z0, ZS)
    K.box('trim', x - PW / 2 - 0.15, YA - T / 2 - 0.15, x + PW / 2 + 0.15, YA + T / 2 + 0.15, ZS - 0.45, ZS)
    K.box('stone', x - PW / 2 - 0.25, YA - T / 2 - 0.25, x + PW / 2 + 0.25, YA + T / 2 + 0.25, z0, z0 + 1.4)
for a, b in zip(PIERS, PIERS[1:]):
    K.relief('stone', (a + b) / 2, YA + T / 2, 0.0, -1.0, 0.0, T,
             half_round(SPAN + 0.02, ZS) + [(SPAN / 2 + 0.01, ZD + 0.3), (-SPAN / 2 - 0.01, ZD + 0.3)])
K.box('stone', DX0, YA - T / 2, DX1, YA + T / 2, ZD, ZC)
K.box('trim', DX0, YA - T / 2 - 0.2, DX1, YA + T / 2 + 0.2, ZD - 0.1, ZD + 0.35)
K.box('trim', DX0, YA - T / 2, DX1, YA - T / 2 + 0.35, ZC, ZC + 0.6)
K.box('trim', DX0, YA + T / 2 - 0.35, DX1, YA + T / 2, ZC, ZC + 0.6)

# ------------------------------------------------------------------ the church's front: portal, pilasters, niches, choir window, crest
ZP = min(low(TX0, TY0, NX1, NY1), low(CVX0, CVY0, CVX1, CVY1))
NH, FH = 13.0, 14.5                                   # the nave's walls, the front's cornice
Z1 = ZP + FH
K.box('church', NX0, NY0, NX1 + 0.4, NY0 + 1.6, ZP - 1.5, Z1)
K.box('cream', NX0, NY0 - 0.5, NX1 + 0.5, NY0 + 1.6, Z1 - 0.5, Z1)
K.box('cream', NX0, NY0 - 0.45, NX1 + 0.4, NY0, ZP + 7.0, ZP + 7.5)
for x in (NX0 + 0.6, NCX - 3.0, NCX + 3.0, NX1 - 0.2):
    K.box('cream', x - 0.4, NY0 - 0.35, x + 0.4, NY0, ZP - 0.4, Z1 - 0.5)
K.portal(NCX, NY0, ZP, 2.8, 5.2, 0.0, -1.0, orders=2, shape='round', frame='cream', inner='shade', door='door', step=0.3)
for s in (-1, 1):
    x = NCX + s * 4.6
    K.opening('shade', x, NY0, ZP + 1.6, 1.0, 2.6, 0.0, -1.0, 'round', 0.3)
    statue(x, NY0 - 0.05, ZP + 1.65, 2.0, f'qtSaintL{s}')
    K.opening('shade', x, NY0, ZP + 8.6, 1.0, 2.4, 0.0, -1.0, 'round', 0.3)
    statue(x, NY0 - 0.05, ZP + 8.65, 1.8, f'qtSaintU{s}')
K.window(NCX, NY0, ZP + 8.4, 2.0, 2.8, 0.0, -1.0, shape='round', frame='cream', glass='dark', sill=False, bars=False, depth=0.3)
crest = [(-6.0, Z1 - 0.1), (6.4, Z1 - 0.1), (6.4, Z1 + 0.7), (4.8, Z1 + 0.9), (3.7, Z1 + 1.9), (2.4, Z1 + 2.3), (1.9, Z1 + 3.2),
         (0.9, Z1 + 3.5), (0.0, Z1 + 4.3), (-0.9, Z1 + 3.5), (-1.9, Z1 + 3.2), (-2.4, Z1 + 2.3), (-3.7, Z1 + 1.9), (-4.8, Z1 + 0.9),
         (-6.0, Z1 + 0.7)]
K.relief('church', NCX, NY0 + 1.3, 0.0, -1.0, 0.0, 1.3, crest)
K.opening('shade', NCX, NY0, Z1 + 0.9, 1.1, 1.6, 0.0, -1.0, 'round', 0.3)
statue(NCX, NY0 + 0.1, Z1 + 0.95, 1.4, 'qtSaintTop')
for x0, x1, z0, z1 in ((NCX - 0.14, NCX + 0.14, Z1 + 4.2, Z1 + 6.2), (NCX - 0.7, NCX + 0.7, Z1 + 5.3, Z1 + 5.58)):
    K.box('cream', x0, NY0 + 0.5, x1, NY0 + 0.8, z0, z1)
urn(NX1 + 0.1, NY0 + 0.6, Z1, 1.3, 'qtUrnR')

# ------------------------------------------------------------------ the bell tower
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
TO = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('church', TX0, TY0, TX1, TY1, ZP - 1.5, ZP + 17.0)
K.band('cream', TO, ZP + 16.4, ZP + 17.0, 0.25)
K.band('cream', TO, ZP + 7.0, ZP + 7.5, 0.15)
K.opening('dark', TCX, TY0, ZP + 11.0, 0.9, 1.8, 0.0, -1.0, 'round', 0.3)
K.opening('dark', TX0, TCY, ZP + 11.0, 0.9, 1.8, -1.0, 0.0, 'round', 0.3)
BX0, BX1, BY0, BY1 = TX0 + 0.5, TX1 - 0.5, TY0 + 0.5, TY1 - 0.5
BO = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
K.box('church', BX0, BY0, BX1, BY1, ZP + 17.0, ZP + 22.6)
for (x, y), (nx, ny) in (((TCX, BY0), (0.0, -1.0)), ((BX0, TCY), (-1.0, 0.0)), ((TCX, BY1), (0.0, 1.0)), ((BX1, TCY), (1.0, 0.0))):
    K.opening('dark', x, y, ZP + 17.8, 1.8, 3.5, nx, ny, 'round', 0.4)
for x, y in BO:
    K.box('cream', x - 0.35, y - 0.35, x + 0.35, y + 0.35, ZP + 17.0, ZP + 22.6)
    urn(x, y, ZP + 22.7, 1.1, f'qtUrnT{int(abs(x) * 10)}{int(abs(y) * 10)}')
K.band('cream', BO, ZP + 22.0, ZP + 22.7, 0.3)
bell(TCX, BY0 + 0.35, ZP + 18.8, 'qtBellS')
bell(BX0 + 0.35, TCY, ZP + 18.8, 'qtBellW')
K.dome(TCX, TCY, ZP + 22.7, 2.0, 2.4, M['qtDome'], ribs=8, rib_mat=M['qtCream'], drum=0.6, drum_mat=M['qtChurch'], cornice_mat=M['qtCream'],
       lantern_mat=M['qtCream'], finial_mat=M['qtCream'], name='qtCupola')

# ------------------------------------------------------------------ the nave, its buttresses and windows, the crossing and its dome
NO = [(NX0, NY0 + 1.6), (NX1, NY0 + 1.6), (NX1, NY1), (NX0, NY1)]
K.box('church', NX0, NY0 + 1.6, NX1, NY1, ZP - 1.5, ZP + NH)
K.band('cream', NO, ZP + NH - 0.5, ZP + NH, 0.22)
K.prism_y('roof', NY0 + 1.6, NY1, [(NCX - (NX1 - NX0 + 0.4) / 2 * math.cos(math.pi * k / 12), ZP + NH + 1.8 * math.sin(math.pi * k / 12))
                                   for k in range(13)])
for y in (-6.0, 8.6):
    K.box('church', NX1, y - 0.7, NX1 + 1.5, y + 0.7, ZP - 1.5, ZP + 10.5)
    K.box('cream', NX1, y - 0.8, NX1 + 1.65, y + 0.8, ZP + 10.5, ZP + 10.9)
for y in (-2.8, 4.2):
    K.window(NX1, y, ZP + 8.0, 1.2, 2.3, 1.0, 0.0, shape='round', frame='cream', glass='dark', sill=False, bars=False, depth=0.25)
DCY = 3.6
CO = [(NCX - 5.4, DCY - 5.4), (NCX + 5.4, DCY - 5.4), (NCX + 5.4, DCY + 5.4), (NCX - 5.4, DCY + 5.4)]
K.box('church', NCX - 5.4, DCY - 5.4, NCX + 5.4, DCY + 5.4, ZP + NH - 0.5, ZP + NH + 2.0)
K.band('cream', CO, ZP + NH + 1.6, ZP + NH + 2.0, 0.2)
K.dome(NCX, DCY, ZP + NH + 2.0, 4.5, 4.6, M['qtDome'], ribs=8, rib_mat=M['qtCream'], drum=2.4, drum_mat=M['qtChurch'], cornice_mat=M['qtCream'],
       drum_windows=8, frame='cream', glass='dark', lantern_mat=M['qtCream'], finial_mat=M['qtCream'], name='qtDome')

# ------------------------------------------------------------------ the convent: its block, roof, the arcaded porteria
CVO = [(CVX0, CVY0), (CVX1, CVY0), (CVX1, CVY1), (CVX0, CVY1)]
K.box('convent', CVX0, CVY0, CVX1, CVY1, ZP - 1.5, ZP + 9.0)
K.band('cream', CVO, ZP + 8.6, ZP + 9.0, 0.2)
K.band('convent', CVO, ZP + 8.9, ZP + 9.5, 0.12)
K.box('roof', CVX0 + 0.1, CVY0 + 0.1, CVX1 - 0.1, CVY1 - 0.1, ZP + 8.95, ZP + 9.05)
K.box('cream', CVX0, CVY0 - 0.22, TX0, CVY0, ZP + 4.3, ZP + 4.65)
for k in range(2):
    x = CVX0 + 1.6 + 2.6 * k
    K.opening('shade', x, CVY0, ZP, 2.0, 3.6, 0.0, -1.0, 'round', 0.7)
    K.opening('dark', x, CVY0, ZP + 5.6, 0.9, 1.5, 0.0, -1.0, 'rect', 0.3)
for y in (-1.5, 2.5, 6.5):
    K.opening('dark', CVX0, y, ZP + 5.6, 0.9, 1.5, -1.0, 0.0, 'rect', 0.3)
    K.opening('dark', CVX0, y, ZP + 1.4, 0.9, 1.6, -1.0, 0.0, 'rect', 0.3)

# ------------------------------------------------------------------ the atrium: its low walls, the gate, the atrial cross
for x0, x1 in ((AX0, NCX - 2.4), (NCX + 2.4, AX1)):
    K.box('church', x0, AY0 - 0.3, x1, AY0 + 0.3, ZP - 1.0, ZP + 1.6)
    K.box('cream', x0, AY0 - 0.4, x1, AY0 + 0.4, ZP + 1.6, ZP + 1.85)
for x in (AX0, AX1):
    K.box('church', x - 0.3, AY0 + 0.3, x + 0.3, AY1 - 0.4, ZP - 1.0, ZP + 1.6)
    K.box('cream', x - 0.4, AY0 + 0.4, x + 0.4, AY1 - 0.4, ZP + 1.6, ZP + 1.85)
K.relief('cream', NCX, AY0 + 0.35, 0.0, -1.0, 0.0, 0.7, [(u, ZP + z) for u, z in K.arch_band(4.8, 4.0, 4.0, 3.5, 'round')])
for s in (-1, 1):
    K.box('church', NCX + s * 2.4 - 0.4, AY0 - 0.4, NCX + s * 2.4 + 0.4, AY0 + 0.4, ZP - 1.0, ZP + 4.0)
    urn(NCX + s * 2.4, AY0, ZP + 4.0, 1.0, f'qtUrnG{s}')
CXY = AY0 + 4.5
for x0, y0, x1, y1, z0, z1 in ((-1.3, -1.3, 1.3, 1.3, -0.3, 0.4), (-0.9, -0.9, 0.9, 0.9, 0.4, 0.9), (-0.5, -0.5, 0.5, 0.5, 0.9, 1.9),
                               (-0.14, -0.14, 0.14, 0.14, 1.9, 4.6), (-0.8, -0.12, 0.8, 0.12, 3.7, 3.98)):
    K.box('cream', NCX + x0, CXY + y0, NCX + x1, CXY + y1, ZP + z0, ZP + z1)


# ------------------------------------------------------------------ colonial houses in the valley, either side of the street
def house(cx, cy, w, d, h, role, face):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    K.box(role, x0, y0, x1, y1, -0.4, h)
    K.band('cream', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h - 0.1, h + 0.45, 0.12)
    K.box('roof', x0 + 0.12, y0 + 0.12, x1 - 0.12, y1 - 0.12, h - 0.03, h + 0.06)
    fx = x1 if face > 0 else x0
    K.opening('door', fx, cy, 0.0, 1.4, 2.6, face, 0.0, 'round', 0.3)
    for dy in (-d / 2 + 1.5, d / 2 - 1.5):
        K.window(fx, cy + dy, 0.9, 1.0, 1.6, face, 0.0, shape='rect', frame='cream', glass='dark', sill=True, bars=False, depth=0.25)
        if h > 6.5:
            K.window(fx, cy + dy, 4.0, 1.0, 1.6, face, 0.0, shape='rect', frame='cream', glass='dark', sill=True, bars=False, depth=0.25)
    for u in (-w / 4, w / 4):
        K.window(cx + u, y0, 4.0 if h > 6.5 else 0.9, 1.0, 1.6, 0.0, -1.0, shape='rect', frame='cream', glass='dark', sill=True, bars=False,
                 depth=0.25)


HOUSES = [(2.4, -18.5, 6.6, 9.0, 7.5, 'house', 1), (2.0, -29.5, 6.0, 8.0, 6.0, 'house2', 1), (16.8, -20.0, 7.0, 10.0, 8.0, 'house3', -1),
          (17.2, -31.0, 6.4, 8.0, 6.0, 'house', -1), (2.0, 15.5, 6.4, 8.0, 7.0, 'house3', 1), (17.0, 14.5, 7.0, 8.0, 7.5, 'house2', -1),
          (2.6, 25.5, 6.0, 7.0, 6.0, 'house', 1), (16.6, 25.0, 6.4, 7.0, 6.0, 'house', -1), (2.4, -40.0, 6.0, 8.0, 6.0, 'house3', 1),
          (17.0, -41.5, 6.4, 8.0, 7.0, 'house2', -1)]
for cx, cy, w, d, h, role, face in HOUSES:
    house(cx, cy, w, d, h, role, face)

# ------------------------------------------------------------------ jacaranda and laurel groups, drifts, people
BUILT = [(TX0 - 1.5, TY0 - 1.5, NX1 + 2.5, NY1 + 1.5), (CVX0 - 1.5, CVY0 - 1.5, CVX1, CVY1 + 1.5), (AX0 - 1.0, AY0 - 1.0, AX1 + 1.0, AY1)]
BUILT += [(cx - w / 2 - 1.0, cy - d / 2 - 1.0, cx + w / 2 + 1.0, cy + d / 2 + 1.0) for cx, cy, w, d, h, role, face in HOUSES]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.6
    if any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT):
        return True
    if DX0 - m < xm < DX1 + m and abs(ym - YA) < T / 2 + 3.0 + m:
        return True
    return abs(xm - RX) < 3.6 + m and abs(ym) < 53.0


def lawn_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.3
    return keep_clear(x, y, r) or (AX0 - m < xm < AX1 + m and AY0 - m < ym < AY1 + m)


JACARANDA = ('#8466b0', '#9479c0', '#735a9e')
LAUREL = ('#3f6a30', '#4c7a37', '#365e2b')
for (gx, gy, gr), seed, cols in (((-10.0, -24.0, 4.0), 91, JACARANDA), ((-5.0, -31.0, 3.6), 92, JACARANDA), ((1.0, -50.0, 3.4), 93, JACARANDA), ((17.0, -52.0, 3.0), 99, JACARANDA),
                                 ((24.0, -24.0, 3.4), 94, JACARANDA), ((-12.0, 22.0, 3.6), 95, JACARANDA), ((-3.5, 34.0, 3.2), 96, JACARANDA)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.1, density=1.8, cap=14, seed=seed, gaps=0.05, edge=0.1, colours=cols,
         avoid=keep_clear)


def masses(x, y):
    xm, ym = to_m(x, y)
    for cx, cy, r in ((-35.0, -27.0, 5.5), (-14.0, -44.0, 6.0), (28.0, -40.0, 5.0), (-34.0, 24.0, 8.0), (-18.0, 36.0, 6.5), (32.0, -16.0, 7.0), (34.0, 22.0, 8.0), (26.0, 38.0, 6.0)):
        if math.hypot(xm - cx, ym - cy) < r:
            return 1.0
    return -1.0


wood(land, area=masses, kind='broadleaf', size=0.1, density=2.2, cap=220, seed=97, gaps=0.05, edge=0.15, colours=LAUREL, avoid=keep_clear)
grass_drifts(land, area=None, size=0.022, density=2.6, cap=760, seed=98, colours=('#7a9142', '#8aa04c', '#6a8238'), avoid=lawn_clear)
spots = [(RX - 1.0, -20.0), (RX + 1.2, -27.0), (RX - 0.8, -9.0), (RX + 0.9, 0.5), (RX - 1.1, 20.0), (RX + 1.4, -15.0), (-1.0, -6.0), (20.0, -6.5)]
spots += [(x, y, hz(x, y)) for x, y in ((NCX - 1.5, -14.5), (NCX + 3.5, -16.0), (NCX - 6.0, -18.5), (NCX + 1.0, -19.6), (-36.0, -15.0))]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1726)

K.build({'stone': M['qtStone'], 'trim': M['qtTrim'], 'church': M['qtChurch'], 'cream': M['qtCream'], 'roof': M['qtRoof'],
         'house': M['qtHouse'], 'house2': M['qtHouse2'], 'house3': M['qtHouse3'], 'convent': M['qtConvent'], 'dark': M['qtDark'],
         'door': M['qtDoor'], 'shade': M['qtShade']})

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('queretaro')
