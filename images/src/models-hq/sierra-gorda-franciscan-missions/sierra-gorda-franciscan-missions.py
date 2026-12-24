# Sierra Gorda Franciscan Missions, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# the mission church of Santiago de Jalpan (1751-58). Its carved Baroque front faces the camera: the ochre
# retablo in two stages, the round-arched portal in its mouldings, paired estipite columns, saints in niches,
# the octagonal choir window, the entablatures, the mixtilinear crest with its scrolls, niche and cross,
# urn finials; the bell tower on its left with arched belfry, bells, corner urns and cupola; the nave behind
# with buttresses, its vault roof and the crossing dome with its lantern; the convent's arcaded porteria on
# the right; the walled atrium with its gate, the atrial cross on its stepped base, laurel groups; the
# street in front, people.
# Run: blender -b --factory-startup -P sierra-gorda-franciscan-missions.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1751)
PL = Plan(0.052, origin=(0.0, -1.0))
S = PL.S
REACH_M = PL.reach
M['jpOchre'] = cavity(material('jpOchre', '#e0aa5e', 0.88, vary='#d69f55', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['jpRetablo'] = cavity(material('jpRetablo', '#e39d4d', 0.86, vary='#d89246', vary_scale=12, bump=0.25, bump_scale=170), 0.05, 0.5)
M['jpCream'] = cavity(material('jpCream', '#f1dcae', 0.85, vary='#e8d1a1', vary_scale=12, bump=0.2, bump_scale=170), 0.05, 0.5)
M['jpCarve'] = cavity(material('jpCarve', '#c97f3a', 0.9, vary='#b87234', vary_scale=18, bump=0.8, bump_scale=320), 0.06, 0.45)
M['jpBody'] = cavity(material('jpBody', '#e3b86e', 0.9, vary='#d9ad64', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['jpConvent'] = cavity(material('jpConvent', '#e8c482', 0.9, vary='#dfba78', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['jpRoof'] = material('jpRoof', '#c4a77e', 0.92, vary='#b99c74', vary_scale=20, bump=0.2, bump_scale=200)
M['jpDome'] = cavity(material('jpDome', '#f0dfba', 0.8, vary='#e6d4ad', vary_scale=10), 0.03, 0.5)
M['jpShade'] = material('jpShade', '#8b5d36', 0.9)
M['jpDark'] = material('jpDark', '#2b231c', 0.95)
M['jpDoor'] = material('jpDoor', '#5a3a22', 0.7)
M['jpBronze'] = material('jpBronze', '#5c4a2c', 0.45, metallic=0.6)
M['jpPave'] = material('jpPave', '#cdb994', 0.95, vary='#c2ae8a', vary_scale=60, bump=0.25, bump_scale=700)
M['jpCobble'] = material('jpCobble', '#a99c88', 0.95, vary='#9e917d', vary_scale=200, bump=0.45, bump_scale=900)

YF = -10.0                                            # the front's face
FX, FH = 7.5, 15.0                                    # the front's half-width, its side parts' height
RX = 4.6                                              # the retablo's half-width
YR = YF - 0.45                                        # the retablo's face
NX, NY1, NH = 6.0, 14.0, 13.0                         # the nave: half-width, its east end, its walls' height
TX0, TX1, TY0, TY1 = -13.6, -7.4, YF, YF + 6.2        # the tower
AX, AY = 14.0, -20.0                                  # the atrium wall: half-width, its front


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the atrium's paving, the street, lawns
class Town(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            if abs(xm) < AX and AY < ym < YF + 0.5:
                return IPAVE
            if ym < AY - 0.6 and (xm / 15.0) ** 2 + ((ym - AY + 3.0) / 3.6) ** 2 < 1.0 + 0.12 * mnoise.noise(Vector((xm * 0.3, ym * 0.3, 1.1))):
                return ICOB
        return Land.pick(self, z, nzv, x, y)


land = Town(base=lambda x, y: 0.002 * mnoise.noise(Vector((x * 1.3, y * 1.3, 0.5))), grass=('#7f9a45', '#8fa650'))
IPAVE = land.mat(M['jpPave'])
ICOB = land.mat(M['jpCobble'])
land.build()
K = Kit(PL)


def column(x, y, z0, z1, name):
    """An estipite column: turned, swelling and narrowing in stages, on the role's cream stone."""
    h = z1 - z0
    prof = [(0.36, 0.0), (0.36, 0.06), (0.25, 0.1), (0.25, 0.3), (0.37, 0.36), (0.37, 0.44), (0.22, 0.5), (0.3, 0.66), (0.38, 0.74),
            (0.26, 0.8), (0.3, 0.9), (0.44, 0.95), (0.44, 1.0), (0.0, 1.0)]
    lathe(name, M['jpCream'], [(r * S, (z0 + h * t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=20)


def statue(x, y, z, h, name):
    prof = [(0.0, 0.0), (0.3, 0.0), (0.32, 0.55), (0.24, 0.8), (0.12, 0.84), (0.15, 0.9), (0.13, 1.0), (0.0, 1.0)]
    lathe(name, M['jpCream'], [(r * h / 1.8 * S, (z + h * t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


def urn(x, y, z, s, name):
    prof = [(0.32, 0.0), (0.32, 0.12), (0.18, 0.2), (0.34, 0.45), (0.3, 0.62), (0.12, 0.72), (0.18, 0.82), (0.0, 1.05)]
    lathe(name, M['jpCream'], [(r * s * S, (z + s * t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


def octagon(cx, z, r, rot=math.pi / 8):
    return [(cx + r * math.cos(rot + k * math.pi / 4), z + r * math.sin(rot + k * math.pi / 4)) for k in range(8)]


# ------------------------------------------------------------------ the front: the wall, the retablo, the crest
K.box('ochre', -FX, YF, FX, YF + 1.6, -0.4, FH)
K.box('retablo', -RX, YR, RX, YF + 0.1, -0.4, FH)
crest = [(4.6, FH), (4.5, FH + 0.6), (3.7, FH + 1.0), (3.0, FH + 1.1), (2.6, FH + 1.6), (2.1, FH + 2.6), (1.6, FH + 3.0), (1.3, FH + 3.0),
         (1.3, FH + 3.8), (0.9, FH + 4.1), (0.0, FH + 4.5)]
K.relief('retablo', 0.0, YF + 1.6, 0.0, -1.0, 0.0, 1.6 - (YR - YF), crest[:-1] + [(0.0, FH + 4.5)] + [(-u, z) for u, z in reversed(crest[:-1])])
K.box('cream', -FX - 0.2, YF - 0.25, -RX, YF + 1.6, FH - 0.55, FH)          # the side parts' cornices
K.box('cream', RX, YF - 0.25, FX + 0.2, YF + 1.6, FH - 0.55, FH)
for s in (-1, 1):                                     # the crest's scrolls
    K.blob('cream', s * 3.0, YR - 0.15, FH + 1.05, 0.5, 0.9)
    K.blob('cream', s * 1.45, YR - 0.15, FH + 3.0, 0.32, 0.9)
K.opening('shade', 0.0, YR, FH + 1.0, 1.1, 1.9, 0.0, -1.0, 'round', 0.35)   # the crest's niche, its saint, the cross
statue(0.0, YR + 0.05, FH + 1.05, 1.6, 'jpSaintTop')
K.box('cream', -0.09, YR + 0.9, 0.09, YR + 1.1, FH + 4.4, FH + 6.2)
K.box('cream', -0.55, YR + 0.9, 0.55, YR + 1.1, FH + 5.4, FH + 5.6)

# ------------------------------------------------------------------ the retablo's two stages
K.portal(0.0, YR, 0.0, 2.6, 5.4, 0.0, -1.0, orders=2, shape='round', frame='cream', inner='carve', door='door', step=0.3)
K.relief('carve', 0.0, YR, 0.0, -1.0, -0.05, 0.15, [(-1.6, 6.7), (1.6, 6.7), (1.6, 8.1), (-1.6, 8.1)])   # the Santiago panel
K.blob('cream', 0.0, YR - 0.2, 7.4, 0.45, 0.6)
K.box('cream', -RX - 0.3, YR - 1.05, RX + 0.3, YF + 0.1, 8.3, 9.0)          # the lower entablature
K.box('cream', -RX - 0.25, YR - 0.95, RX + 0.25, YF + 0.1, 14.3, 15.0)      # the upper one, the crest's foot
for s in (-1, 1):
    for cx in (2.35, 4.05):                           # paired estipites on their pedestals
        K.box('cream', s * cx - 0.48, YR - 0.95, s * cx + 0.48, YR, -0.4, 1.0)
        column(s * cx, YR - 0.45, 1.0, 8.3, f'jpColL{s}{int(cx * 10)}')
        K.box('cream', s * cx - 0.45, YR - 0.9, s * cx + 0.45, YR, 9.0, 9.4)
        column(s * cx, YR - 0.45, 9.4, 14.3, f'jpColU{s}{int(cx * 10)}')
    K.opening('shade', s * 3.2, YR, 2.0, 0.8, 2.6, 0.0, -1.0, 'round', 0.3)   # the saints in their niches
    statue(s * 3.2, YR - 0.05, 2.05, 2.0, f'jpSaintL{s}')
    K.opening('shade', s * 3.2, YR, 10.0, 0.8, 2.4, 0.0, -1.0, 'round', 0.3)
    statue(s * 3.2, YR - 0.05, 10.05, 1.8, f'jpSaintU{s}')
    K.relief('carve', s * 4.45, YR, 0.0, -1.0, -0.05, 0.12, [(-0.14, 1.0), (0.14, 1.0), (0.14, 14.3), (-0.14, 14.3)])
K.relief('dark', 0.0, YR, 0.0, -1.0, -0.1, 0.06, octagon(0.0, 11.7, 1.25))   # the octagonal choir window in its frame
for k in range(8):
    a0, a1 = math.pi / 8 + k * math.pi / 4, math.pi / 8 + (k + 1) * math.pi / 4
    K.relief('cream', 0.0, YR, 0.0, -1.0, -0.1, 0.22, [(1.25 * math.cos(a0), 11.7 + 1.25 * math.sin(a0)), (1.7 * math.cos(a0), 11.7 + 1.7 * math.sin(a0)),
                                                       (1.7 * math.cos(a1), 11.7 + 1.7 * math.sin(a1)), (1.25 * math.cos(a1), 11.7 + 1.25 * math.sin(a1))])
K.relief('carve', 0.0, YR, 0.0, -1.0, -0.05, 0.15, octagon(0.0, 13.85, 0.42))
K.relief('carve', 0.0, YR, 0.0, -1.0, -0.05, 0.15, [(-1.4, 9.15), (1.4, 9.15), (1.4, 9.9), (-1.4, 9.9)])
for s in (-1, 1):                                     # the front's side parts: pilasters, a blind niche, an oculus, urns
    K.box('cream', s * 7.0 - 0.3, YF - 0.25, s * 7.0 + 0.3, YF + 0.2, -0.4, FH - 0.55)
    K.opening('shade', s * 5.8, YF, 2.6, 0.9, 2.0, 0.0, -1.0, 'round', 0.3)
    K.opening('dark', s * 5.8, YF, 10.2, 0.9, 1.0, 0.0, -1.0, 'round', 0.3)
    urn(s * 6.0, YF + 0.4, FH, 1.3, f'jpUrnF{s}')
urn(7.3, YF + 0.4, FH, 1.3, 'jpUrnCorner')


# ------------------------------------------------------------------ the bell tower
def bell(x, y, z, name):
    prof = [(0.0, 0.0), (0.55, 0.0), (0.5, 0.15), (0.36, 0.5), (0.3, 0.85), (0.15, 0.95), (0.0, 0.95)]
    lathe(name, M['jpBronze'], [(r * S, (z + t) * S) for r, t in prof], PL.p(x, y, 0.0), segs=16, smooth=True)


TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
TO = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('body', TX0, TY0, TX1, TY1, -0.4, 17.0)
K.band('cream', TO, 16.4, 17.0, 0.25)
K.band('cream', TO, 8.3, 8.8, 0.15)
K.opening('dark', TCX, TY0, 11.5, 1.0, 1.8, 0.0, -1.0, 'round', 0.3)
K.opening('dark', TX0, TCY, 11.5, 1.0, 1.8, -1.0, 0.0, 'round', 0.3)
BX0, BX1, BY0, BY1 = TX0 + 0.6, TX1 - 0.6, TY0 + 0.6, TY1 - 0.6
BO = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
K.box('body', BX0, BY0, BX1, BY1, 17.0, 22.4)
for (x, y), (nx, ny) in (((TCX, BY0), (0.0, -1.0)), ((BX0, TCY), (-1.0, 0.0)), ((TCX, BY1), (0.0, 1.0)), ((BX1, TCY), (1.0, 0.0))):
    K.opening('dark', x, y, 17.8, 1.7, 3.4, nx, ny, 'round', 0.4)
for x, y in BO:
    K.box('cream', x - 0.35, y - 0.35, x + 0.35, y + 0.35, 17.0, 22.4)
    urn(x, y, 22.5, 1.1, f'jpUrnT{int(x * 10)}{int(y * 10)}')
K.band('cream', BO, 21.9, 22.5, 0.3)
bell(TCX, BY0 + 0.35, 18.7, 'jpBellS')
bell(BX0 + 0.35, TCY, 18.7, 'jpBellW')
K.dome(TCX, TCY, 22.5, 2.0, 2.2, M['jpDome'], ribs=8, rib_mat=M['jpCream'], drum=0.6, drum_mat=M['jpBody'], cornice_mat=M['jpCream'],
       lantern_mat=M['jpCream'], finial_mat=M['jpCream'], name='jpCupola')

# ------------------------------------------------------------------ the nave, its buttresses, the crossing dome
K.box('body', -NX, YF + 1.6, NX, NY1, -0.4, NH)
K.band('cream', [(-NX, YF + 1.6), (NX, YF + 1.6), (NX, NY1), (-NX, NY1)], NH - 0.5, NH, 0.2)
K.prism_y('roof', YF + 1.6, NY1, [(-(NX + 0.2) * math.cos(math.pi * k / 12), NH + 1.6 * math.sin(math.pi * k / 12)) for k in range(13)])
for y in (-3.0, 3.5, 10.0):
    K.box('body', -NX - 1.6, y - 0.7, -NX, y + 0.7, -0.4, 10.5)
    K.box('cream', -NX - 1.75, y - 0.8, -NX, y + 0.8, 10.5, 10.9)
K.box('body', NX, 9.3, NX + 1.6, 10.7, -0.4, 10.5)
K.box('cream', NX, 9.2, NX + 1.75, 10.8, 10.5, 10.9)
for y in (0.3, 6.8):
    K.window(-NX, y, 8.4, 1.2, 2.2, -1.0, 0.0, shape='round', frame='cream', glass='dark', sill=False, bars=False, depth=0.25)
K.dome(0.0, 8.5, NH + 0.9, 4.2, 4.3, M['jpDome'], ribs=8, rib_mat=M['jpCream'], drum=2.4, drum_mat=M['jpBody'], cornice_mat=M['jpCream'],
       drum_windows=8, frame='cream', glass='dark', lantern_mat=M['jpCream'], finial_mat=M['jpCream'], name='jpDome')

# ------------------------------------------------------------------ the convent's arcaded porteria on the right
CX0, CX1, CY0, CY1 = FX, 19.0, YF, 6.0
CO = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.box('convent', CX0, CY0, CX1, CY1, -0.4, 9.2)
K.band('cream', CO, 8.7, 9.2, 0.2)
for x0, y0, x1, y1 in ((CX0, CY0, CX1, CY0 + 0.3), (CX0, CY1 - 0.3, CX1, CY1), (CX1 - 0.3, CY0, CX1, CY1)):   # its parapet, its roof
    K.box('carve', x0, y0, x1, y1, 9.2, 9.8)
K.box('roof', CX0, CY0 + 0.3, CX1 - 0.3, CY1 - 0.3, 9.2, 9.26)
K.box('cream', CX0, CY0 - 0.22, CX1, CY0, 4.4, 4.75)
for k in range(4):
    x = CX0 + 1.9 + 2.85 * k
    K.opening('shade', x, CY0, 0.0, 2.2, 3.8, 0.0, -1.0, 'round', 0.7)
    K.opening('dark', x, CY0, 5.6, 0.9, 1.5, 0.0, -1.0, 'rect', 0.3)

# ------------------------------------------------------------------ the atrium: its walls, the gate, the atrial cross
for x0, x1 in ((-AX, -2.2), (2.2, AX)):
    K.box('body', x0, AY - 0.3, x1, AY + 0.3, -0.4, 1.7)
    K.box('cream', x0, AY - 0.4, x1, AY + 0.4, 1.7, 1.95)
K.box('body', -AX - 0.3, AY, -AX + 0.3, YF + 0.5, -0.4, 1.7)
K.box('cream', -AX - 0.4, AY - 0.4, -AX + 0.4, YF + 0.5, 1.7, 1.95)
K.box('body', AX - 0.3, AY, AX + 0.3, YF, -0.4, 1.7)
K.box('cream', AX - 0.4, AY - 0.4, AX + 0.4, YF, 1.7, 1.95)
K.relief('cream', 0.0, AY - 0.35, 0.0, -1.0, 0.0, 0.7, K.arch_band(4.4, 3.9, 3.6, 3.4, 'round'))
for s in (-1, 1):
    urn(s * 2.0, AY, 3.95, 1.0, f'jpUrnG{s}')
for x0, y0, x1, y1, z0, z1 in ((-1.3, -16.3, 1.3, -13.7, -0.3, 0.4), (-0.9, -15.9, 0.9, -14.1, 0.4, 0.9), (-0.5, -15.5, 0.5, -14.5, 0.9, 1.9),
                               (-0.14, -15.14, 0.14, -14.86, 1.9, 4.6), (-0.8, -15.12, 0.8, -14.88, 3.7, 3.98)):
    K.box('cream', x0, y0, x1, y1, z0, z1)

# ------------------------------------------------------------------ laurel groups, lawns, people
BUILT = [(TX0 - 1.0, TY0 - 1.0, CX1 + 1.0, NY1 + 1.0), (-NX - 2.5, YF, NX + 2.5, NY1 + 1.0)]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.6
    if any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT):
        return True
    return abs(xm) < 6.0 + m and ym < YF and ym > AY - 6.0


for (gx, gy, gr), seed in (((10.5, -16.5, 2.8), 81), ((-19.0, -13.0, 3.0), 82)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.11, density=1.8, cap=14, seed=seed, gaps=0.05, edge=0.1,
         colours=('#3f6a30', '#4c7a37', '#365e2b'), avoid=keep_clear)


def lawn_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.3
    return keep_clear(x, y, r) or (abs(xm) < AX + m and AY - m < ym < YF + m) or (xm / (15.0 + m)) ** 2 + ((ym - AY + 3.0) / (3.6 + m)) ** 2 < 1.1




def masses(x, y):
    xm, ym = to_m(x, y)
    for cx, cy, r in ((-21.0, 4.0, 8.5), (-6.0, 22.0, 7.5), (14.0, 22.0, 8.0), (24.0, 4.0, 6.5)):
        if math.hypot(xm - cx, ym - cy) < r:
            return 1.0
    return -1.0


wood(land, area=masses, kind='broadleaf', size=0.1, density=2.2, cap=200, seed=86, gaps=0.05, edge=0.15,
     colours=('#3f6a30', '#4c7a37', '#365e2b'), avoid=keep_clear)
grass_drifts(land, area=None, size=0.022, density=2.6, cap=720, seed=85, colours=('#71913c', '#83a046', '#5f7e33'), avoid=lawn_clear)
spots = [(-3.0, -13.0), (3.5, -12.2), (-6.0, -17.0), (-9.5, -14.5), (6.5, -16.5), (-8.0, -23.0), (6.0, -24.0), (1.0, -22.5), (0.9, -11.3), (10.0, -12.0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1751)

K.build({'ochre': M['jpOchre'], 'retablo': M['jpRetablo'], 'cream': M['jpCream'], 'carve': M['jpCarve'], 'body': M['jpBody'],
         'convent': M['jpConvent'], 'roof': M['jpRoof'], 'shade': M['jpShade'], 'dark': M['jpDark'], 'door': M['jpDoor']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sierra-gorda-franciscan-missions')
