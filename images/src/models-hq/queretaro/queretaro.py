# Querétaro, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the aqueduct (1726-38)
# running in a long straight diagonal across the town on its tall slender arches of pink cantera stone, each
# pier solid from its plinth to the deck, the impost mouldings, the deck's cornice and the channel's parapets,
# its far end running into a wooded rise; at its near end the church and convent of the Santa Cruz on a low
# rise: the stone front with its carved portal, pilasters, saints in their niches, choir window and curved
# crest, the bell tower with its belfry, bells and cupola, the yellow-tiled dome on its windowed drum, the
# convent's arcaded porteria, the atrium with its cross; packed rows of colonial houses under and beside the
# arches, their parapets in their own colours, framed doors and windows, balconies; a lane passing under one
# arch; jacaranda and laurel groups; people.
# Laid out with x across the picture and y away from it, then turned to the camera.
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
PL = Plan(0.026, origin=(0.0, 0.0))
S = PL.S
M['qtStone'] = cavity(material('qtStone', '#d1a287', 0.9, vary='#c4967c', vary_scale=10, bump=0.35, bump_scale=170), 0.05, 0.45)
M['qtTrim'] = cavity(material('qtTrim', '#e0bba0', 0.88, vary='#d5b095', vary_scale=10, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtChurch'] = cavity(material('qtChurch', '#d8ad86', 0.9, vary='#cda27c', vary_scale=12, bump=0.3, bump_scale=170), 0.04, 0.5)
M['qtCream'] = cavity(material('qtCream', '#eed8b8', 0.86, vary='#e4cdac', vary_scale=12, bump=0.2, bump_scale=170), 0.04, 0.5)
M['qtDome'] = cavity(material('qtDome', '#e6bf4e', 0.45, vary='#dab345', vary_scale=14, coat=0.3), 0.03, 0.5)
M['qtRoof'] = material('qtRoof', '#ddd0bb', 0.92, vary='#d2c5b0', vary_scale=20, bump=0.2, bump_scale=200)
M['qtConvent'] = cavity(material('qtConvent', '#e8d2b0', 0.9, vary='#ddc7a5', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtDark'] = material('qtDark', '#2b241e', 0.95)
M['qtDoor'] = material('qtDoor', '#5a3a22', 0.7)
M['qtShade'] = material('qtShade', '#8a6a55', 0.9)
M['qtBronze'] = material('qtBronze', '#5c4a2c', 0.45, metallic=0.6)
M['qtRoad'] = material('qtRoad', '#9a958c', 0.92, vary='#918c83', vary_scale=60, bump=0.2, bump_scale=800)
M['qtPave'] = material('qtPave', '#cdb89c', 0.95, vary='#c2ad91', vary_scale=60, bump=0.25, bump_scale=700)
HOUSE_COLOURS = ['#ead3ad', '#dcb064', '#cc8558', '#e09a4f', '#9fb4c2', '#efe6d6']
HOUSE_ROLES = []
for k, c in enumerate(HOUSE_COLOURS):
    M[f'qtHouse{k}'] = cavity(material(f'qtHouse{k}', c, 0.9, vary=c, vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
    HOUSE_ROLES.append(f'house{k}')

# ------------------------------------------------------------------ the aqueduct's line: s along it, t across (to the back)
TH = math.radians(30.0)
DX, DY = math.cos(TH), math.sin(TH)
C0 = (0.0, 6.0)
YA_T = 2.0                                            # the aqueduct's thickness
ZC = 19.5                                             # the channel's top
ZD = ZC - 1.0                                         # the deck's underside
BAY, PW = 4.8, 1.2                                    # pier spacing and a pier's width: slim, tall arches
SPAN = BAY - PW
ZS = ZD - SPAN / 2                                    # the arches' springing
XS, HW = 4.0, 1.5                                     # the lane, under one arch
S_LANE = (XS - C0[0]) / DX
PIERS = [S_LANE - BAY / 2 + BAY * k for k in range(-6, 8)]
DS0, DS1 = -30.0, 40.0                                # the deck's ends: in the water house, in the rise
RISE = 20.5


def at(s, t):
    return C0[0] + s * DX - t * DY, C0[1] + s * DY + t * DX


def st(x, y):
    return (x - C0[0]) * DX + (y - C0[1]) * DY, -(x - C0[0]) * DY + (y - C0[1]) * DX


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def rim_blend(xm, ym):
    return sst(44.0, 56.0, math.hypot(xm - PL.ox, ym - PL.oy))


def ground_m(xm, ym):
    s, t = st(xm, ym)
    ridge = RISE * sst(14.0, 38.0, s) * (1.0 - sst(5.0, 26.0, abs(t)))           # the rise the far end runs into
    knoll = 3.0 * (1.0 - sst(12.0, 26.0, math.hypot(xm + 28.0, ym + 22.0)))     # the Santa Cruz's low rise
    rough = sst(2.0, 4.0, abs(xm - XS))
    return (ridge + knoll) * (1.0 - rim_blend(xm, ym)) + 0.1 * rough * mnoise.noise(Vector((xm * 0.08, ym * 0.08, 0.4)))


# ------------------------------------------------------------------ the plan of the Santa Cruz
NX0, NX1, NY0, NY1 = -38.0, -20.0, -34.0, -12.0      # the nave, its front at NY0
NCX = (NX0 + NX1) / 2
TX0, TX1, TY0, TY1 = NX1, NX1 + 7.5, NY0 - 0.45, NY0 + 7.05   # the tower, right of the front
VX0, VX1, VY0, VY1 = TX1, -1.5, -30.0, -18.0         # the convent's porteria wing
WX0, WX1, WY0, WY1 = -27.0, -21.0, -11.0, -3.0       # the water house the aqueduct ends in, behind the nave
AX0, AX1, AY0, AY1 = NX0, TX1, -44.0, NY0            # the atrium


def lane_half(ym):
    return HW * (1.0 - sst(36.0, 48.0, abs(ym)))


def on_rise(xm, ym):
    s, t = st(xm, ym)
    return sst(14.0, 38.0, s) * (1.0 - sst(5.0, 26.0, abs(t))) > 0.12


class Town(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            if abs(xm - XS) < lane_half(ym):
                return IROAD
            if AX0 < xm < AX1 and AY0 < ym < AY1 + 0.5:
                return IPAVE
            if on_rise(xm, ym) and mnoise.noise(Vector((xm * 0.16, ym * 0.16, 2.3))) > 0.05:
                return IGRASS2                        # the rise's grass in two tones
        return Land.pick(self, z, nzv, x, y)


land = Town(base=lambda x, y: ground_m(*to_m(x, y)) * S, grass=('#879b4f', '#94a659'), earth='#80934c', cut='#7d6a4c')
IROAD = land.mat(M['qtRoad'])
IPAVE = land.mat(M['qtPave'])
IGRASS2 = land.mat(material('qtGrass2', '#7a9045', 0.95, vary='#83984a', vary_scale=40, bump=0.3, bump_scale=300))
land.build()
K = Kit(PL)


def hz(xm, ym):
    return land.z(*PL.xy(xm, ym)) / S


def low(x0, y0, x1, y1):
    return min(hz(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1))


def low_st(s0, s1, t0, t1):
    return min(hz(*at(s, t)) for s in (s0, (s0 + s1) / 2, s1) for t in (t0, t1))


def half_round(span, zs, n=12):
    return [(-span / 2 * math.cos(math.pi * k / n), zs + span / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]


def statue(x, y, z, h, name):
    prof = [(0.0, 0.0), (0.3, 0.0), (0.32, 0.55), (0.24, 0.8), (0.12, 0.84), (0.15, 0.9), (0.13, 1.0), (0.0, 1.0)]
    lathe(name, M['qtCream'], [(r * h / 1.8 * S, (z + h * t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


def urn(x, y, z, s, name):
    prof = [(0.32, 0.0), (0.32, 0.12), (0.18, 0.2), (0.34, 0.45), (0.3, 0.62), (0.12, 0.72), (0.18, 0.82), (0.0, 1.05)]
    lathe(name, M['qtCream'], [(r * s * S, (z + s * t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


def bell(x, y, z, k, name):
    prof = [(0.0, 0.0), (0.55, 0.0), (0.5, 0.15), (0.36, 0.5), (0.3, 0.85), (0.15, 0.95), (0.0, 0.95)]
    lathe(name, M['qtBronze'], [(r * k * S, (z + t * k) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


# ------------------------------------------------------------------ the aqueduct: piers solid to the deck, arches, deck, parapets
for s in PIERS:
    if s < DS0 + 1.0 or s > DS1 + 1.0:
        continue
    x, y = at(s, 0.0)
    z0 = low_st(s - PW / 2 - 0.3, s + PW / 2 + 0.3, -YA_T / 2 - 0.3, YA_T / 2 + 0.3) - 0.6
    K.turned_box('stone', x, y, PW, YA_T, ZS - 0.5, ZD + 0.3, TH)
    if z0 >= ZS - 0.05:
        continue
    K.turned_box('stone', x, y, PW, YA_T, z0, ZS, TH)
    K.turned_box('trim', x, y, PW + 0.3, YA_T + 0.3, ZS - 0.4, ZS, TH)
    K.turned_box('stone', x, y, PW + 0.5, YA_T + 0.5, z0, z0 + 1.3, TH)
NX_, NY_ = DY, -DX                                   # the arcade's front face's normal
for a, b in zip(PIERS, PIERS[1:]):
    if b > DS1 or a < DS0:
        continue
    x, y = at((a + b) / 2, YA_T / 2)
    K.relief('stone', x, y, NX_, NY_, 0.0, YA_T, half_round(SPAN + 0.02, ZS) + [(SPAN / 2 + 0.01, ZD + 0.3), (-SPAN / 2 - 0.01, ZD + 0.3)])
x, y = at((DS0 + DS1) / 2, 0.0)
K.turned_box('stone', x, y, DS1 - DS0, YA_T, ZD, ZC, TH)
K.turned_box('trim', x, y, DS1 - DS0, YA_T + 0.4, ZD - 0.1, ZD + 0.3, TH)
for side in (-1, 1):
    x, y = at((DS0 + DS1) / 2, side * (YA_T / 2 - 0.175))
    K.turned_box('trim', x, y, DS1 - DS0, 0.35, ZC, ZC + 0.6, TH)

# ------------------------------------------------------------------ the water house the aqueduct ends in, hidden behind the nave
ZW = low(WX0, WY0, WX1, WY1)
K.box('convent', WX0, WY0, WX1, WY1, ZW - 1.5, ZC + 1.6)
K.band('cream', [(WX0, WY0), (WX1, WY0), (WX1, WY1), (WX0, WY1)], ZC + 1.2, ZC + 1.6, 0.2)

# ------------------------------------------------------------------ the church's front: portal, pilasters, niches, choir window, crest
ZP = low(NX0, AY1 - 0.5, TX1, NY1)
NH, FH, FD = 19.5, 21.75, 2.4                         # the nave's walls, the front's cornice, the front's depth
Z1 = ZP + FH
K.box('church', NX0, NY0, NX1, NY0 + FD, ZP - 1.5, Z1)
K.box('cream', NX0 - 0.6, NY0 - 0.6, NX1, NY0 + FD, Z1 - 0.6, Z1)
K.box('cream', NX0 - 0.3, NY0 - 0.5, NX1, NY0, ZP + 10.5, ZP + 11.2)
for x in (NX0 + 0.9, NCX - 4.5, NCX + 4.5, NX1 - 0.9):
    K.box('cream', x - 0.6, NY0 - 0.45, x + 0.6, NY0, ZP - 0.4, Z1 - 0.6)
K.portal(NCX, NY0, ZP, 4.2, 7.8, 0.0, -1.0, orders=2, shape='round', frame='cream', inner='shade', door='door', step=0.45)
for sd in (-1, 1):
    x = NCX + sd * 6.75
    K.opening('shade', x, NY0, ZP + 2.4, 1.5, 3.9, 0.0, -1.0, 'round', 0.4)
    statue(x, NY0 - 0.1, ZP + 2.45, 3.0, f'qtSaintL{sd}')
    K.opening('shade', x, NY0, ZP + 12.9, 1.5, 3.6, 0.0, -1.0, 'round', 0.4)
    statue(x, NY0 - 0.1, ZP + 12.95, 2.7, f'qtSaintU{sd}')
K.window(NCX, NY0, ZP + 12.6, 3.0, 4.2, 0.0, -1.0, shape='round', frame='cream', glass='dark', sill=False, bars=False, depth=0.4)
half = [(9.0, 1.05), (7.2, 1.35), (5.55, 2.85), (3.6, 3.45), (2.85, 4.8), (1.35, 5.25)]
crest = [(-9.0, Z1 - 0.15), (9.0, Z1 - 0.15)] + [(u, Z1 + z) for u, z in half] + [(0.0, Z1 + 6.45)] + [(-u, Z1 + z) for u, z in reversed(half)]
K.relief('church', NCX, NY0 + 1.95, 0.0, -1.0, 0.0, 1.95, crest)
K.opening('shade', NCX, NY0, Z1 + 1.35, 1.65, 2.4, 0.0, -1.0, 'round', 0.4)
statue(NCX, NY0 + 0.1, Z1 + 1.4, 2.1, 'qtSaintTop')
for x0, x1, z0, z1 in ((NCX - 0.21, NCX + 0.21, Z1 + 6.3, Z1 + 9.3), (NCX - 1.05, NCX + 1.05, Z1 + 7.95, Z1 + 8.37)):
    K.box('cream', x0, NY0 + 0.75, x1, NY0 + 1.2, z0, z1)
urn(NX0 - 0.1, NY0 + 0.9, Z1, 1.95, 'qtUrnL')

# ------------------------------------------------------------------ the bell tower
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
TO = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('church', TX0, TY0, TX1, TY1, ZP - 1.5, ZP + 25.5)
K.band('cream', TO, ZP + 24.6, ZP + 25.5, 0.38)
K.band('cream', TO, ZP + 10.5, ZP + 11.2, 0.22)
K.opening('dark', TCX, TY0, ZP + 16.5, 1.35, 2.7, 0.0, -1.0, 'round', 0.4)
K.opening('dark', TX1, TCY, ZP + 16.5, 1.35, 2.7, 1.0, 0.0, 'round', 0.4)
BX0, BX1, BY0, BY1 = TX0 + 0.75, TX1 - 0.75, TY0 + 0.75, TY1 - 0.75
BO = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
K.box('church', BX0, BY0, BX1, BY1, ZP + 25.5, ZP + 33.9)
for (x, y), (nx, ny) in (((TCX, BY0), (0.0, -1.0)), ((BX0, TCY), (-1.0, 0.0)), ((TCX, BY1), (0.0, 1.0)), ((BX1, TCY), (1.0, 0.0))):
    K.opening('dark', x, y, ZP + 26.7, 2.7, 5.25, nx, ny, 'round', 0.5)
for x, y in BO:
    K.box('cream', x - 0.52, y - 0.52, x + 0.52, y + 0.52, ZP + 25.5, ZP + 33.9)
    urn(x, y, ZP + 34.05, 1.65, f'qtUrnT{int(abs(x) * 10)}{int(abs(y) * 10)}')
K.band('cream', BO, ZP + 33.0, ZP + 34.05, 0.45)
bell(TCX, BY0 + 0.5, ZP + 28.2, 1.5, 'qtBellS')
bell(BX1 - 0.5, TCY, ZP + 28.2, 1.5, 'qtBellE')
K.dome(TCX, TCY, ZP + 34.05, 3.0, 3.6, M['qtDome'], ribs=8, rib_mat=M['qtCream'], drum=0.9, drum_mat=M['qtChurch'], cornice_mat=M['qtCream'],
       lantern_mat=M['qtCream'], finial_mat=M['qtCream'], name='qtCupola')

# ------------------------------------------------------------------ the nave, its vault, the crossing and its dome
NO = [(NX0, NY0 + FD), (NX1, NY0 + FD), (NX1, NY1), (NX0, NY1)]
K.box('church', NX0, NY0 + FD, NX1, NY1, ZP - 1.5, ZP + NH)
K.band('cream', NO, ZP + NH - 0.75, ZP + NH, 0.33)
K.prism_y('roof', NY0 + FD, NY1, [(NCX - (NX1 - NX0 + 0.6) / 2 * math.cos(math.pi * k / 12), ZP + NH + 2.7 * math.sin(math.pi * k / 12))
                                  for k in range(13)])
for y in (TY1 + 2.6, NY1 - 1.4):
    K.box('church', NX1, y - 1.0, NX1 + 2.2, y + 1.0, ZP - 1.5, ZP + 15.5)
    K.box('cream', NX1, y - 1.15, NX1 + 2.4, y + 1.15, ZP + 15.5, ZP + 16.1)
K.window(NX1, (TY1 + 2.6 + NY1 - 1.4) / 2, ZP + 11.5, 1.8, 3.4, 1.0, 0.0, shape='round', frame='cream', glass='dark', sill=False, bars=False,
         depth=0.35)
DCY = NY1 - 6.0
CO = [(NCX - 7.8, DCY - 5.4), (NCX + 7.8, DCY - 5.4), (NCX + 7.8, DCY + 5.4), (NCX - 7.8, DCY + 5.4)]
K.box('church', NCX - 7.8, DCY - 5.4, NCX + 7.8, DCY + 5.4, ZP + NH - 0.5, ZP + NH + 3.0)
K.band('cream', CO, ZP + NH + 2.4, ZP + NH + 3.0, 0.3)
K.dome(NCX, DCY, ZP + NH + 3.0, 5.0, 5.4, M['qtDome'], ribs=8, rib_mat=M['qtCream'], drum=3.0, drum_mat=M['qtChurch'], cornice_mat=M['qtCream'],
       drum_windows=8, frame='cream', glass='dark', lantern_mat=M['qtCream'], finial_mat=M['qtCream'], name='qtDome')

# ------------------------------------------------------------------ the convent's porteria wing, right of the tower
ZV = low(VX0, VY0, VX1, VY1)
VO = [(VX0, VY0), (VX1, VY0), (VX1, VY1), (VX0, VY1)]
K.box('convent', VX0, VY0, VX1, VY1, ZV - 1.5, ZV + 10.5)
K.band('cream', VO, ZV + 10.0, ZV + 10.5, 0.25)
K.band('convent', VO, ZV + 10.4, ZV + 11.1, 0.12)
K.box('roof', VX0 + 0.12, VY0 + 0.12, VX1 - 0.12, VY1 - 0.12, ZV + 10.47, ZV + 10.56)
K.box('cream', VX0, VY0 - 0.3, VX1, VY0, ZV + 5.0, ZV + 5.45)
for k in range(4):
    x = VX0 + 1.6 + 2.6 * k
    K.opening('shade', x, VY0, ZV, 2.1, 4.0, 0.0, -1.0, 'round', 0.9)
    K.window(x, VY0, ZV + 6.4, 1.1, 1.9, 0.0, -1.0, shape='rect', frame='cream', glass='dark', sill=True, bars=False, depth=0.3)
for y in (VY0 + 3.0, VY1 - 3.0):
    K.window(VX1, y, ZV + 6.4, 1.1, 1.9, 1.0, 0.0, shape='rect', frame='cream', glass='dark', sill=True, bars=False, depth=0.3)

# ------------------------------------------------------------------ the atrial cross
CXY = AY0 + 4.5
for x0, y0, x1, y1, z0, z1 in ((-1.6, -1.6, 1.6, 1.6, -0.4, 0.5), (-1.1, -1.1, 1.1, 1.1, 0.5, 1.1), (-0.6, -0.6, 0.6, 0.6, 1.1, 2.3),
                               (-0.18, -0.18, 0.18, 0.18, 2.3, 5.6), (-1.0, -0.15, 1.0, 0.15, 4.5, 4.85)):
    K.box('cream', NCX + x0, CXY + y0, NCX + x1, CXY + y1, ZP + z0, ZP + z1)


# ------------------------------------------------------------------ packed rows of houses, their fronts to the picture
def house(x0, x1, y0, y1, h, role, balcony):
    zb = low(x0, y0, x1, y1)
    K.box(role, x0, y0, x1, y1, zb - 1.0, zb + h)
    K.band(role, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], zb + h - 0.05, zb + h + 0.55, 0.1)
    K.box('roof', x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, zb + h - 0.03, zb + h + 0.06)
    w = x1 - x0
    dx = x0 + (1.3 if w > 4.6 else w / 2)
    K.opening('cream', dx, y0, zb, 1.7, 2.95, 0.0, -1.0, 'rect', 0.24)
    K.opening('door', dx, y0, zb, 1.15, 2.6, 0.0, -1.0, 'rect', 0.14)
    if w > 4.6:
        K.window(x1 - 1.4, y0, zb + 0.9, 1.0, 1.6, 0.0, -1.0, shape='rect', frame='cream', glass='dark', sill=True, bars=False, depth=0.25)
    if h > 6.2:
        ups = [x0 + w / 2] if w < 5.2 else [x0 + 1.4, x1 - 1.4]
        for k, wx in enumerate(ups):
            if balcony and k == 0:
                K.window(wx, y0, zb + 3.75, 1.0, 2.1, 0.0, -1.0, shape='rect', frame='cream', glass='dark', sill=False, bars=False, depth=0.25)
                K.box('cream', wx - 0.85, y0 - 0.7, wx + 0.85, y0, zb + 3.55, zb + 3.75)
                K.box('dark', wx - 0.85, y0 - 0.72, wx + 0.85, y0 - 0.62, zb + 3.75, zb + 4.6)
            else:
                K.window(wx, y0, zb + 4.1, 1.0, 1.6, 0.0, -1.0, shape='rect', frame='cream', glass='dark', sill=True, bars=False, depth=0.25)
    return x0, y0, x1, y1


def row(x_from, x_to, y_front, depth, seed):
    r = random.Random(seed)
    out, x = [], x_from
    while x_to - x > 3.2:
        w = min(x_to - x, r.uniform(4.4, 6.6))
        if x_to - x - w < 3.2:
            w = x_to - x
        y0 = y_front + r.uniform(-0.25, 0.25)
        out.append(house(x, x + w, y0, y0 + depth + r.uniform(-1.0, 1.0), r.uniform(5.4, 8.4), r.choice(HOUSE_ROLES), r.random() < 0.4))
        x += w
    return out


LANE_L, LANE_R = XS - HW - 0.35, XS + HW + 0.35
HOUSES = []
HOUSES += row(-0.6, LANE_L, -24.0, 7.5, 11) + row(LANE_R, 19.0, -24.0, 7.5, 12)           # in front, either side of the lane
HOUSES += row(0.2, LANE_L, -38.0, 7.0, 13) + row(LANE_R, 20.0, -38.0, 7.0, 14)
HOUSES += row(-12.0, LANE_L, -9.5, 6.0, 15) + row(LANE_R, 12.5, -6.5, 6.0, 16)            # under the arches
HOUSES += row(23.0, 37.0, -10.0, 7.0, 17) + row(24.0, 38.0, -24.0, 7.0, 18)               # on the rise's foot, to the right
HOUSES += row(23.0, 36.0, -37.0, 6.5, 21) + row(14.0, 24.0, 2.0, 5.5, 22)
HOUSES += row(-6.0, LANE_L, -51.0, 6.0, 19) + row(LANE_R, 16.0, -51.0, 6.0, 20)          # the front row

# ------------------------------------------------------------------ jacaranda and laurel groups, drifts, people
BUILT = [(NX0 - 1.0, TY0 - 1.0, VX1 + 1.0, NY1 + 1.0), (WX0 - 1.0, WY0 - 1.0, WX1 + 1.0, WY1 + 1.0)]
BUILT += [(x0 - 0.8, y0 - 1.5, x1 + 0.8, y1 + 0.8) for x0, y0, x1, y1 in HOUSES]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.6
    if any(p - m < xm < q + m and s_ - m < ym < t_ + m for p, s_, q, t_ in BUILT):
        return True
    s, t = st(xm, ym)
    if DS0 - m < s < DS1 + m and abs(t) < YA_T / 2 + 2.5 + m:
        return True
    if AX0 - m < xm < AX1 + m and AY0 - m < ym < AY1 + m:
        return True
    return abs(xm - XS) < lane_half(ym) + 1.0 + m


JACARANDA = ('#8466b0', '#9479c0', '#735a9e')
LAUREL = ('#3f6a30', '#4c7a37', '#365e2b')
for (gx, gy, gr), seed, cols in (((41.0, -32.0, 6.0), 91, JACARANDA), ((15.5, -12.5, 5.0), 92, JACARANDA), ((-31.0, 16.0, 10.0), 93, LAUREL),
                                 ((38.0, 13.0, 8.0), 94, LAUREL), ((6.0, 32.0, 10.0), 95, LAUREL), ((-14.0, 34.0, 7.0), 96, JACARANDA), ((-45.0, -26.0, 5.0), 97, JACARANDA)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.1, density=2.0, cap=40, seed=seed, gaps=0.05, edge=0.12, colours=cols,
         avoid=keep_clear)
grass_drifts(land, area=None, size=0.022, density=2.6, cap=760, seed=98, colours=('#7a9142', '#8aa04c', '#6a8238'), avoid=keep_clear)


def corners(x, y):
    xm, ym = to_m(x, y)
    front_left = (xm < AX0 + 2.0 and ym < -12.0) or (ym < AY0 + 1.0 and xm < 0.0)
    right_edge = xm * 0.978 + ym * 0.208 > 36.0 and not on_rise(xm, ym)
    return 1.0 if front_left or right_edge else -1.0


def rise(x, y):
    return 1.0 if on_rise(*to_m(x, y)) else -1.0


grass_drifts(land, area=corners, size=0.024, density=4.0, cap=360, seed=101, colours=('#738c3e', '#87a04a', '#9aa85a'), avoid=keep_clear)
grass_drifts(land, area=rise, size=0.026, density=3.6, cap=420, seed=102, colours=('#6b8538', '#819a45', '#97a656'), avoid=keep_clear)
spots = [(XS - 0.5, -30.0), (XS + 0.6, -20.0), (XS - 0.4, -12.0), (XS + 0.5, 2.0), (XS - 0.6, 16.0), (9.0, -40.0), (-3.0, -26.5), (14.0, -27.0),
         (28.0, -27.0), (1.0, -42.0), (11.0, -44.5), (29.0, -40.0)]
spots += [(x, y, hz(x, y)) for x, y in ((NCX - 2.0, -37.0), (NCX + 3.5, -40.5), (NCX - 7.0, -41.0), (NCX + 9.0, -36.5), (-9.0, -33.0))]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1726)

K.build(dict({'stone': M['qtStone'], 'trim': M['qtTrim'], 'church': M['qtChurch'], 'cream': M['qtCream'], 'roof': M['qtRoof'],
              'convent': M['qtConvent'], 'dark': M['qtDark'], 'door': M['qtDoor'], 'shade': M['qtShade']},
             **{role: M[f'qtHouse{k}'] for k, role in enumerate(HOUSE_ROLES)}))

R = Matrix.Rotation(math.radians(-44.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('queretaro')
