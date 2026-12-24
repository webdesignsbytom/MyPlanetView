# Chinchorro Settlements and Mummies, Arica, Chile, in the high-quality look (hq.py, parts.py, scenery.py), laid
# out in metres and kept low, as a museum model of the world's oldest artificial mummies at the foot of the Morro de
# Arica: the headland's bare grey-brown cliff across the back, talus at its foot; before it, on the Atacama's pale
# sand, an excavation opened in the hillside's foot with six Chinchorro mummies laid out on reed mats in two rows,
# the black ones coated in manganese paste and the red ones in ochre, each under its dark clay mask with slits for
# the eyes and mouth and a wig of dark hair, one of them a child; archaeologists at work in and round the pit,
# spoil heaps beside it, a sieve on its stand before it, and a shade over the finds table with its sieve and buckets.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P chinchorro-settlements-and-mummies.py -- chinchorro-settlements-and-mummies-1024.png 1024 chinchorro-settlements-and-mummies.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import Quaternion

setup(base=False)
PL = Plan(0.075)
S = PL.S
PIT = (0.0, -0.5, 0.86, 0.4, 0.05)                    # the excavation: middle, half length, half width and depth, tile units
CLIFF = [(-1.3, 0.52), (-0.7, 0.3), (-0.05, 0.24), (0.6, 0.3), (1.2, 0.5)]   # the Morro's foot, left to right: its face looks to the camera
HEAPS = [(-1.1, -0.5, 0.16, 0.07), (1.1, -0.35, 0.15, 0.06)]                  # the spoil heaps: middle, radius and height, tile units


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def pit_edge(x, y):
    """How far (x, y) is outside the pit's rounded rectangle, negative inside it, tile units."""
    px, py, hx, hy, _ = PIT
    qx, qy = abs(x - px) - hx + 0.08, abs(y - py) - hy + 0.08
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - 0.08


def ground(x, y):
    """The desert before any feature: a faint swell of sand, the spoil heaps, the pit dug into it."""
    z = 0.005 * math.sin(3.1 * x + 1.3 * y) * math.cos(2.3 * y - 0.7 * x)
    for hx, hy, hr, hh in HEAPS:
        z += hh * math.exp(-(math.hypot(x - hx, y - hy) / hr) ** 2 * 2.2)
    return z - PIT[4] * (1.0 - ease((pit_edge(x, y) + 0.022) / 0.022))


# ------------------------------------------------------------------ materials
BLACK = material('chBlackMummy', '#221f1d', 0.7, vary='#2b2724', vary_scale=200, bump=0.3, bump_scale=700)
RED = material('chRedMummy', '#7a4a31', 0.8, vary='#6c412c', vary_scale=200, bump=0.3, bump_scale=700)
MASK = material('chMask', '#302c29', 0.55, vary='#383330', vary_scale=150, coat=0.2)
HAIR = material('chHair', '#3a2a1e', 0.9, vary='#2c2018', vary_scale=600, bump=0.6, bump_scale=1500)
REED = material('chReedMat', '#b89c63', 0.9, vary='#a88d57', vary_scale=900, bump=0.4, bump_scale=1200)
SLIT = material('chSlit', '#0e0c0b', 0.9)
TARP = material('chShade', '#e9e3d4', 0.8, vary='#ded7c6', vary_scale=60)
POLE = material('chPole', '#8a7355', 0.7)
TABLE = material('chTable', '#9c8160', 0.75, vary='#8c7253', vary_scale=300)
SIEVE = material('chSieve', '#6f6c66', 0.5, metallic=0.4)
BUCKET = material('chBucket', '#2f3a44', 0.5)

# ------------------------------------------------------------------ the ground: the desert, the Morro's cliff, the pit
land = Land(base=ground, grass=('#d4b88b', '#c9ab7d'), earth='#a3825a', cut='#a5875f')
cliff(land, CLIFF, height=0.4, seed=17, colours=('#9b8a74', '#a3917b', '#93826d', '#a08e78'), talus='#a8977f', fade=0.3, back=None)
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    """The ground's height in metres under (x, y) metres, the lowest under a footprint of radius r metres."""
    return land.ground(x * S, y * S, r * S) / S


# ------------------------------------------------------------------ the mummies: metaball bodies on reed mats
BODIES = {}


def ball(mat, x, y, z, r, size=(1.0, 1.0, 1.0), yaw=0.0):
    BODIES.setdefault(mat, []).append((PL.p(x, y, z), r * S, size, Quaternion((0.0, 0.0, 1.0), yaw)))


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def mummy(x0, y0, a, s, skin):
    """A Chinchorro mummy, s of its size, lying on its back on a reed mat with its head along a (0 or pi): the stiff
    straight body packed and coated in paste, the arms along its sides, the legs together, the face under a clay
    mask with slits for the eyes and the mouth, a wig of dark hair over the crown."""
    z0 = gz(x0, y0, 0.9 * s)
    hu = abs(math.cos(a))
    K.box('reed', x0 - (1.08 * hu + 0.34 * (1 - hu)) * s, y0 - (0.34 * hu + 1.08 * (1 - hu)) * s,
          x0 + (1.08 * hu + 0.34 * (1 - hu)) * s, y0 + (0.34 * hu + 1.08 * (1 - hu)) * s, z0 - 0.3, z0 + 0.05 * s)

    def b(u, v, w, r, size=(1.0, 1.0, 1.0), mat=skin):
        x, y = local(x0, y0, a, u * s, v * s)
        ball(mat, x, y, z0 + w * s, r * s, size, a)
    b(0.2, 0.0, 0.15, 0.17, (1.6, 1.15, 0.6))                          # the chest
    b(-0.2, 0.0, 0.14, 0.16, (1.5, 1.05, 0.6))                         # the belly and hips
    b(0.45, 0.0, 0.14, 0.07)                                           # the neck
    b(0.62, 0.0, 0.17, 0.13, (1.1, 1.0, 0.95))                         # the head
    b(0.73, 0.0, 0.18, 0.12, (0.9, 1.1, 0.95), HAIR)                   # the wig over the crown
    b(0.6, 0.0, 0.26, 0.1, (1.15, 0.95, 0.4), MASK)                    # the mask over the face
    for v in (-1.0, 1.0):
        b(0.1, 0.2 * v, 0.13, 0.055, (4.0, 1.0, 1.0))                  # the arms along the sides
        b(-0.6, 0.07 * v, 0.12, 0.08, (3.2, 1.0, 0.85))                # the legs, bound together
        b(-0.95, 0.06 * v, 0.16, 0.045, (0.8, 1.0, 1.6))               # the feet, toes up
    for u, v, du, dv in ((0.65, 0.04, 0.018, 0.03), (0.65, -0.04, 0.018, 0.03), (0.54, 0.0, 0.014, 0.05)):
        x, y = local(x0, y0, a, u * s, v * s)
        ex, ey = (du * hu + dv * (1 - hu)) * s, (dv * hu + du * (1 - hu)) * s
        K.box('slit', x - ex, y - ey, x + ex, y + ey, z0 + 0.29 * s, z0 + 0.325 * s)


px, py = PIT[:2]
ROWS = [((px - 0.5, py + 0.18), 0.0, 2.6, BLACK), ((px, py + 0.18), math.pi, 1.6, BLACK), ((px + 0.5, py + 0.18), 0.0, 2.6, RED),
        ((px - 0.5, py - 0.18), math.pi, 2.6, RED), ((px, py - 0.18), 0.0, 2.6, BLACK), ((px + 0.5, py - 0.18), math.pi, 2.6, BLACK)]
for (x, y), a, s, skin in ROWS:
    mummy(x / S, y / S, a, s, skin)

# ------------------------------------------------------------------ the finds shade: a tarp on four poles over the table, the sieves, the buckets
def sieve(x, y, z):
    """A sieve on its stand: a mesh in a wooden frame on four legs, waist high."""
    K.box('sieve', x - 0.7, y - 0.55, x + 0.7, y + 0.55, z + 1.0, z + 1.04)
    for dx, dy, w, d in ((0.0, -0.55, 0.75, 0.06), (0.0, 0.55, 0.75, 0.06), (-0.7, 0.0, 0.06, 0.6), (0.7, 0.0, 0.06, 0.6)):
        K.box('table', x + dx - w, y + dy - d, x + dx + w, y + dy + d, z + 1.0, z + 1.18)
    for lx in (-0.6, 0.6):
        for ly in (-0.45, 0.45):
            K.box('table', x + lx - 0.05, y + ly - 0.05, x + lx + 0.05, y + ly + 0.05, z - 0.3, z + 1.0)


def bucket(k, x, y):
    cylinder(f'chBucket{k}', BUCKET, 0.35 * S, 0.7 * S, PL.p(x, y, gz(x, y, 0.4) - 0.05), segs=24, r2=0.42 * S)


TX, TY, TW, TD = 0.55 / S, -1.07 / S, 2.2, 1.6                       # its middle, metres, and its half width and depth
tz = gz(TX, TY, TW)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.box('pole', TX + sx * TW - 0.09, TY + sy * TD - 0.09, TX + sx * TW + 0.09, TY + sy * TD + 0.09, tz - 0.3, tz + 3.6)
K.box('tarp', TX - TW - 0.2, TY - TD - 0.2, TX + TW + 0.2, TY + TD + 0.2, tz + 3.6, tz + 3.72)
K.box('table', TX - 1.9, TY - 0.8, TX + 0.6, TY + 0.8, tz + 1.25, tz + 1.37)
for lx in (-1.8, 0.5):
    for ly in (-0.7, 0.7):
        K.box('table', TX + lx - 0.06, TY + ly - 0.06, TX + lx + 0.06, TY + ly + 0.06, tz - 0.3, tz + 1.25)
sieve(TX + 1.5, TY + 0.2, tz)
FX, FY = -0.3 / S, -1.17 / S                                          # a second sieve out in the open before the pit
sieve(FX, FY, gz(FX, FY, 1.0))
for k, (bx, by) in enumerate(((TX - 1.2, TY - 1.3), (TX - 0.4, TY - 1.4), (TX + 1.4, TY - 1.1), (FX - 1.3, FY - 0.3), (FX + 1.2, FY - 0.5))):
    bucket(k, bx, by)
K.build({'reed': REED, 'slit': SLIT, 'pole': POLE, 'tarp': TARP, 'table': TABLE, 'sieve': SIEVE}, 'ch')

for mat_, els in BODIES.items():
    mb = bpy.data.metaballs.new(f'{mat_.name}Body')
    mb.resolution = mb.render_resolution = 0.0012
    for c, r, size, q in els:
        el = mb.elements.new(type='ELLIPSOID')
        el.co = c
        el.radius = 1.6 * r
        el.size_x, el.size_y, el.size_z = size
        el.rotation = q
    mb.materials.append(mat_)
    bpy.context.collection.objects.link(bpy.data.objects.new(f'{mat_.name}Body', mb))

# ------------------------------------------------------------------ the archaeologists: in the pit between the rows, on its edges, at the finds table
DIG = [(px - 0.78, py + 0.05), (px + 0.78, py - 0.1), (px + 0.25, py), (0.3, -0.06), (-0.85, -0.98), (0.5, -0.97), (0.66, -0.98), (-0.3, -1.1)]
SPOTS = [(x / S, y / S, gz(x / S, y / S)) for x, y in DIG]
K.people(SPOTS, PL.people_scale(1.5), seed=1983)
render('chinchorro-settlements-and-mummies')
