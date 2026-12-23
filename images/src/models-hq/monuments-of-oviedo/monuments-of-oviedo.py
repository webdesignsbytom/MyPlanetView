# The Monuments of Oviedo in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: Santa
# Maria del Naranco, the king's hall of 848 on the slope of Mount Naranco above the city, the jewel of the
# Asturian pre-Romanesque, drawn big on its meadow. A long two-storey hall of grey-gold rubble under a low
# roof of Roman tiles, its walls held by buttresses carved with vertical flutes; at each end on the upper
# floor the mirador, a triple arcade on twin columns under a little triple window; along the sides round-
# arched windows with the carved medallions over them, the narrow slits of the crypt below, a string
# course at the upper floor and a cornice at the eaves. On the north side, to the viewer, the porch on
# the middle of the hall and the double stair rising to its door, a flight from either side meeting at
# the landing, its parapets sloping with it; the south porch behind. A gravel path comes up the lawn to
# the stair's two feet; woods of oak and chestnut on the hill behind; visitors on the stair and the path.
# The real hall is about 20 m by 6 m; drawn at that size, the people at real size.
# Run: blender -b --factory-startup -P monuments-of-oviedo.py -- monuments-of-oviedo-1024.png 1024 monuments-of-oviedo.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
PL = Plan(0.092, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


# ------------------------------------------------------------------ the plan, in metres
W = 10.0                                          # half the hall's length, along x
YN, YS = -2.2, 3.8                                # its north wall (to the viewer) and south wall
YC = 0.5 * (YN + YS)                              # the ridge
Z1, ZE = 3.8, 9.0                                 # the upper floor's string course, the eaves
ZR = ZE + 1.9                                     # the ridge's height
PN = YN - 2.0                                     # the north porch's face
PS = YS + 1.6                                     # the south porch's face
PW = 2.3                                          # the porches' half width
SY0, SY1 = PN - 1.4, PN                           # the double stair's run, in front of the porch
SX0, SX1 = 1.0, 6.0                               # each flight from the landing's edge out to its foot
FOOT = [(-14.5, -9.8), (-8.2, -7.6), (-6.8, -5.3)]
PATHS = [FOOT, [(-8.2, -7.6), (0.0, -8.0), (6.8, -5.3)]]
SITE = (-11.4, 11.4, SY0 - 0.6, PS + 0.6)         # the hall, its porches and stair, and their gravel strip


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def path_d(X, Y):
    return min(seg_d(X, Y, *a, *b) for p in PATHS for a, b in zip(p, p[1:]))


def on_site(X, Y, m=0.0):
    x0, x1, y0, y1 = SITE
    return x0 - m < X < x1 + m and y0 - m < Y < y1 + m


class Site:
    """The hall's ground: the meadow levelled round it, a gravel strip at its foot and the gravel path
    up the lawn to the stair; nothing grows there."""
    order = 0

    def __init__(self, land):
        self.gravel = land.mat(material('ovGravel', '#cdbf9f', 0.95, vary='#bcae8e', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        X, Y = x / S, y / S
        if on_site(X, Y) or path_d(X, Y) < 0.8 + 0.08 * math.sin(0.9 * X + 1.3 * Y):
            return self.gravel
        return None

    def clear(self, x, y, r):
        X, Y, R = x / S, y / S, r / S
        return not on_site(X, Y, R + 0.6) and path_d(X, Y) > R + 1.1

    def dress(self):
        pass


def slope(x, y):
    """The hillside rising behind the hall (in tile units), level where the hall stands."""
    X, Y = x / S, y / S
    level = sstep(0.0, 1.0, max(abs(X) - 12.0, 0.0) / 3.0 + max(Y - 6.5, 0.0) / 3.0)
    return 0.05 * sstep(-0.3, 1.3, y) * level + 0.004 * math.sin(4.0 * x + 1.0) * math.cos(3.0 * y)


land = Land(base=slope, grass=('#6d9a42', '#78a44a'))
land.add(Site(land))
land.build()


def gz(X, Y):
    return land.z(X * S, Y * S) / S


# ------------------------------------------------------------------ materials
RUBBLE = cavity(rubble('ovRubble', '#b3a283', '#8a7a62', 0.55, 0.32, S, vary='#9d8c70'), 0.02, 0.5)
ASHLAR = cavity(ashlar('ovAshlar', '#cfb88c', '#a8926c', '#c2a97c', 0.9, 0.45, S), 0.02, 0.55)
TRIM = cavity(material('ovTrim', '#d8c49c', 0.8, vary='#ccb68c', vary_scale=1.0 / (0.8 * S), bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5)
ROOF = banded(material('ovRoof', '#b5603a', 0.8, vary='#9c4f30', vary_scale=1.0 / (1.6 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 'X', 0.628 / (0.24 * S), strength=0.5)
SHADE = material('ovShade', '#2c2824', 0.95)
GLASS = material('ovGlass', '#3a3c3e', 0.35)
DOOR = material('ovDoor', '#5a3b26', 0.7, vary='#4b311f', vary_scale=1.0 / (0.3 * S))

# ------------------------------------------------------------------ the hall: walls, mouldings, roof
OUT = [(-W, YN), (W, YN), (W, YS), (-W, YS)]
K.box('wall', -W, YN, W, YS, -0.4, ZE)
K.prism_x('wall', -W, W, [(YN, ZE - 0.05), (YS, ZE - 0.05), (YC, ZR - 0.15)])
K.plinth('ashlar', OUT, h=0.6, out=0.2)
K.string_course('trim', OUT, Z1, out=0.2, h=0.3)
K.cornice('trim', OUT, ZE, out=0.35, h=0.5)
K.prism_x('roof', -W - 0.45, W + 0.45, coursed_profile(YN - 0.55, YS + 0.55, ZE - 0.12, YC, ZR + 0.05, 7, lip=0.08))
K.prism_x('trim', -W - 0.5, W + 0.5, [(YC - 0.2, ZR + 0.05), (YC + 0.2, ZR + 0.05), (YC + 0.12, ZR + 0.25), (YC - 0.12, ZR + 0.25)])
for sx in (-1.0, 1.0):                            # the gable's verge, the roof's edge at each end
    K.relief('trim', sx * (W + 0.45), YC, sx, 0.0, -0.05, 0.08, [(-3.55, ZE - 0.12), (3.55, ZE - 0.12), (0.0, ZR + 0.12)])


def fluted(x, y, nx, ny, w, depth, z0, z1):
    """A buttress carved down its face with vertical flutes, its top sloped back to the wall."""
    K.buttress(x, y, nx, ny, w, depth, z1, steps=1, role='ashlar', z0=z0)
    fx, fy = x + nx * depth, y + ny * depth
    for u in (-0.3, -0.1, 0.1, 0.3):
        K.relief('trim', fx, fy, nx, ny, -0.04, 0.06, [(u - 0.05, z0 + 0.8), (u + 0.05, z0 + 0.8), (u + 0.05, z1 - 1.2), (u - 0.05, z1 - 1.2)])


for sx in (-1.0, 1.0):
    for x in (sx * (W - 0.5), sx * 5.6):          # the long sides' buttresses
        fluted(x, YN, 0.0, -1.0, 1.0, 0.75, -0.3, ZE - 0.3)
        fluted(x, YS, 0.0, 1.0, 1.0, 0.75, -0.3, ZE - 0.3)
    for y in (YN + 0.4, YS - 0.4):                # and the ends'
        fluted(sx * W, y, sx, 0.0, 0.8, 0.6, -0.3, ZE - 0.3)


def medallion(x, y, nx, ny, z, r):
    """The carved disc over a window, a band hanging above it as at Naranco."""
    ring = [(r * math.cos(2 * math.pi * k / 20), z + r * math.sin(2 * math.pi * k / 20)) for k in range(20)]
    K.relief('trim', x, y, nx, ny, -0.05, 0.1, ring)
    K.relief('ashlar', x, y, nx, ny, -0.05, 0.14, [(0.6 * u, z + 0.6 * v - z * 0.6 + z * 0.6) for u, v in [(p[0], p[1] - z) for p in ring]] if False else [(0.55 * p[0], z + 0.55 * (p[1] - z)) for p in ring])
    K.relief('trim', x, y, nx, ny, -0.05, 0.08, [(-0.09, z + r), (0.09, z + r), (0.09, z + r + 0.7), (-0.09, z + r + 0.7)])


# the long sides: round-arched windows with their lattices up in the hall, medallions over them, slits below
for y, ny in ((YN, -1.0), (YS, 1.0)):
    for x in (-7.55, -3.95, 3.95, 7.55):
        K.window(x, y, Z1 + 1.4, 0.55, 1.5, 0.0, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        medallion(x, y, 0.0, ny, ZE - 1.25, 0.42)
        K.opening('shade', x, y, 1.5, 0.22, 1.0, 0.0, ny, 'rect', 0.3)

# ------------------------------------------------------------------ the miradors: a triple arcade at each end, a triple window over it
for sx in (-1.0, 1.0):
    x = sx * W
    for k in (-1, 0, 1):
        y = YC + 1.35 * k
        K.opening('shade', x, y, Z1 + 0.15, 1.1, 3.1, sx, 0.0, 'round', 0.3)
        K.relief('trim', x, y, sx, 0.0, -0.1, 0.24, [(u, Z1 + 0.15 + v) for u, v in K.arch_band(1.45, 3.28, 1.1, 3.1, 'round')])
    K.relief('trim', x, YC, sx, 0.0, -0.1, 0.22, [(-2.1, Z1 + 0.05), (2.1, Z1 + 0.05), (2.1, Z1 + 0.6), (-2.1, Z1 + 0.6)])   # the parapet
    K.colonnade(x + sx * 0.12, YC - 0.675, x + sx * 0.12, YC + 0.675, 2, Z1 + 0.6, 2.05, 0.15, TRIM, cap_mat=TRIM, name=f'ovCol{int(sx)}')
    for k, h in ((-1, 0.9), (0, 1.15), (1, 0.9)):
        K.opening('shade', x, YC + 0.62 * k, ZE - 1.55, 0.36, h, sx, 0.0, 'round', 0.3)
    K.relief('trim', x, YC, sx, 0.0, -0.1, 0.16, [(u, ZE - 1.65 + v) for u, v in K.arch_band(1.9, 1.45, 1.65, 1.3, 'round')])
    K.opening('shade', x, YC, Z1 - 1.0, 0.22, 0.9, sx, 0.0, 'rect', 0.3)
K.opening('door', -W, YC, 0.0, 1.2, 2.3, -1.0, 0.0, 'round', 0.3)     # the crypt's door at the west end
K.relief('trim', -W, YC, -1.0, 0.0, -0.1, 0.2, [(u, v) for u, v in K.arch_band(1.6, 2.5, 1.2, 2.3, 'round')])

# ------------------------------------------------------------------ the porches and the double stair
for face, s in ((PN, -1.0), (PS, 1.0)):
    wall = YN if s < 0 else YS
    K.box('wall', -PW, min(wall, face), PW, max(wall, face), -0.4, 7.6)
    K.prism_y('wall', min(wall, face), max(wall, face), [(-PW, 7.55), (PW, 7.55), (0.0, 8.75)])
    K.prism_y('roof', min(wall, face - s * 0.4), max(wall, face - s * 0.4) if s < 0 else face + 0.4,
              coursed_profile(-PW - 0.4, PW + 0.4, 7.45, 0.0, 8.85, 4, lip=0.08)) if s < 0 else \
        K.prism_y('roof', wall, face + 0.4, coursed_profile(-PW - 0.4, PW + 0.4, 7.45, 0.0, 8.85, 4, lip=0.08))
    K.band('trim', [(-PW, min(wall, face)), (PW, min(wall, face)), (PW, max(wall, face)), (-PW, max(wall, face))], Z1 - 0.15, Z1 + 0.15, 0.2)
    K.window(0.0, face, 6.2, 0.4, 0.9, 0.0, s, shape='round', frame='trim', glass='glass', sill=False, bars=False)
K.opening('door', 0.0, PN, Z1 + 0.05, 1.2, 2.5, 0.0, -1.0, 'round', 0.3)
K.relief('trim', 0.0, PN, 0.0, -1.0, -0.1, 0.24, [(u, Z1 + 0.05 + v) for u, v in K.arch_band(1.65, 2.75, 1.2, 2.5, 'round')])
K.box('ashlar', -SX0 - 0.05, SY0, SX0 + 0.05, SY1, -0.4, Z1)  # the landing
RISE = Z1 / 15
RUN = (SX1 - SX0) / 15
for sx in (-1.0, 1.0):
    for k in range(15):
        xa, xb = SX0 + k * RUN, SX0 + (k + 1) * RUN
        K.box('ashlar', sx * xa, SY0, sx * xb, SY1, -0.4, Z1 - k * RISE)
    K.prism_y('ashlar', SY0 - 0.25, SY0 + 0.05, [(sx * SX0, -0.4), (sx * (SX1 + 0.3), -0.4), (sx * (SX1 + 0.3), 0.9), (sx * SX0, Z1 + 0.9)][::int(sx)])
K.box('ashlar', -SX0 - 0.05, SY0 - 0.25, SX0 + 0.05, SY0 + 0.05, Z1, Z1 + 0.9)    # the landing's parapet

K.build({'wall': RUBBLE, 'ashlar': ASHLAR, 'trim': TRIM, 'roof': ROOF, 'shade': SHADE, 'glass': GLASS, 'door': DOOR}, 'ov')

# ------------------------------------------------------------------ the hillside: woods of oak and chestnut behind, rough grass at the rim
wood(land, (-0.95, 0.95, 0.5), kind='broadleaf', size=0.05, seed=4, cap=120)
wood(land, (0.95, 0.95, 0.48), kind='broadleaf', size=0.05, seed=7, cap=110)
wood(land, (1.12, -0.72, 0.28), kind='broadleaf', size=0.045, seed=9, cap=40)
grass_drifts(land, lambda x, y: (math.hypot(x, y) - 1.12) / 0.3, size=0.022, cap=220, seed=8)

# ------------------------------------------------------------------ the people: on the stair and the landing, on the path
spots = [(0.3, SY0 + 0.7, Z1), (-3.2, SY0 + 0.7, Z1 - 7 * RISE), (4.6, SY0 + 0.7, Z1 - 11 * RISE)]
spots += [(x, y, gz(x, y)) for x, y in ((-9.6, -8.0), (-2.5, -8.3), (3.6, -7.0), (7.4, -5.6), (-12.0, -8.9))]
K.people(spots, PL.people_scale(1.5), seed=10588848)

R = Matrix.Rotation(math.radians(6.0), 4, 'Z')    # the north side and the west mirador to the viewer
for ob in list(bpy.data.objects):
    if ob.type == 'MESH':
        ob.matrix_world = R @ ob.matrix_world
render('monuments-of-oviedo')
