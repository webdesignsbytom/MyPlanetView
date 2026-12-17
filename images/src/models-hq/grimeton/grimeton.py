# Grimeton Radio Station in the high-quality look (hq.py, parts.py), laid out in metres: the long-wave
# transmitter of 1924, the last working Alexanderson alternator; three of its six 127-metre steel lattice
# towers (they stand 380 metres apart; here 50, so three fit the base), each tapering from its four
# concrete footings to its crossarm 46 metres wide; the six antenna wires sagging from crossarm to
# crossarm and the down-lead to the station; the white transmitter building with its hipped roof, its
# portico of columns and pediment; the road to it, a few spruces and people.
# Run: blender -b --factory-startup -P grimeton.py -- grimeton-1024.png 1024 grimeton.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(447)
PL = Plan(0.0162, origin=(-5.0, -5.0))
S = PL.S
M['gSteel'] = material('gSteel', '#6d7479', 0.55, vary='#646b70', vary_scale=20)
M['gConcrete'] = material('gConcrete', '#b9b5ab', 0.9, vary='#aeaa9f', vary_scale=30, bump=0.1, bump_scale=200)
M['gWhite'] = cavity(material('gWhite', '#f1eee7', 0.8, vary='#e9e5dc', vary_scale=12, bump=0.04, bump_scale=220), 0.02, 0.45)
M['gTrim'] = cavity(material('gTrim', '#dcd6ca', 0.8, vary='#d2ccbf', vary_scale=12), 0.02, 0.45)
M['gRoof'] = banded(material('gRoof', '#3f4245', 0.6, vary='#383b3e', vary_scale=14), 'Z', 1.0 / (0.4 * S), strength=0.2)
M['gWire'] = material('gWire', '#3a3d40', 0.5)
M['gRoad'] = material('gRoad', '#c7bfae', 0.9, vary='#bbb3a1', vary_scale=40, bump=0.1, bump_scale=300)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def strut(role, a, b, t):
    """A square steel member t metres thick from point a to point b (x, y, z in metres)."""
    p0, p1 = PL.p(*a), PL.p(*b)
    d = (p1 - p0).normalized()
    u = d.cross(Vector((0.0, 0.0, 1.0))) if abs(d.z) < 0.9 else d.cross(Vector((1.0, 0.0, 0.0)))
    u.normalize()
    v = d.cross(u)
    h = t * S / 2
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(p0 + (u * sx + v * sy) * h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              [bm.verts.new(p1 + (u * sx + v * sy) * h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


# ------------------------------------------------------------------ the three towers and their crossarms
TOP, ARM, BASE, NECK = 127.0, 23.0, 6.0, 1.2
TOWERS = (-45.0, 5.0, 55.0)


def half(z):
    return BASE + (NECK - BASE) * z / (TOP - 6.0)


def tower(cx):
    """A lattice tower tapering from four legs BASE metres out from its middle to NECK under the
    crossarm: the legs, a brace every 8 metres and crossed diagonals in each face; its footings."""
    levels = [0.0] + [8.0 * k for k in range(1, 15)] + [TOP - 6.0]
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        K.box('concrete', cx + sx * BASE - 1.0, sy * BASE - 1.0, cx + sx * BASE + 1.0, sy * BASE + 1.0, -0.2, 1.2)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        for k in range(len(levels) - 1):
            z0, z1 = levels[k], levels[k + 1]
            h0, h1 = half(z0), half(z1)
            strut('steel', (cx + ax * h0, ay * h0, z0), (cx + ax * h1, ay * h1, z1), 0.7)
            strut('steel', (cx + ax * h1, ay * h1, z1), (cx + bx * h1, by * h1, z1), 0.35)
            strut('steel', (cx + ax * h0, ay * h0, z0), (cx + bx * h1, by * h1, z1), 0.22)
            strut('steel', (cx + bx * h0, by * h0, z0), (cx + ax * h1, ay * h1, z1), 0.22)
    strut('steel', (cx, 0.0, TOP - 6.0), (cx, 0.0, TOP), 1.4)                                    # the neck under the crossarm
    for side in (-1, 1):                                                                         # the crossarm: top chord, sloping bottom chord, diagonals
        strut('steel', (cx, 0.0, TOP), (cx, side * ARM, TOP), 0.6)
        strut('steel', (cx, side * 1.0, TOP - 6.0), (cx, side * ARM, TOP - 1.0), 0.5)
        for k in range(6):
            y0, y1 = side * (1.0 + (ARM - 1.0) * k / 6), side * (1.0 + (ARM - 1.0) * (k + 1) / 6)
            z0 = TOP - 6.0 + 5.0 * k / 6
            strut('steel', (cx, y0, z0), (cx, y1, TOP), 0.25)
            strut('steel', (cx, y1, TOP), (cx, y1, TOP - 6.0 + 5.0 * (k + 1) / 6), 0.25)
        for dx in (-0.8, 0.8):
            K.box('steel', cx + dx - 0.25, side * ARM - 0.25, cx + dx + 0.25, side * ARM + 0.25, TOP - 2.0, TOP + 0.3)


for x in TOWERS:
    tower(x)

# ------------------------------------------------------------------ the antenna wires and the down-lead
WIRES = (-20.0, -12.0, -4.0, 4.0, 12.0, 20.0)
for y in WIRES:
    for xa, xb in zip(TOWERS, TOWERS[1:]):
        tube(f'wire{xa:.0f}{y:.0f}', M['gWire'], [PL.p(xa + (xb - xa) * k / 12, y, TOP - 0.4 - 7.0 * math.sin(math.pi * k / 12)) for k in range(13)], 0.22 * S)

# ------------------------------------------------------------------ the transmitter building
BX0, BX1, BY0, BY1 = -62.0, -28.0, -42.0, -28.0
HOUSE = rect(BX0, BY0, BX1, BY1)
K.box('white', BX0, BY0, BX1, BY1, -0.2, 10.0)
K.band('trim', HOUSE, -0.2, 1.0, 0.25)
K.string_course('trim', HOUSE, 4.6, out=0.2, h=0.3)
K.cornice('trim', HOUSE, 10.0, out=0.6, h=0.8)
K.hip('roof', BX0, BY0, BX1, BY1, 9.9, 5.0, over=0.7)
K.pilasters(BX0, BY0, -51.0, BY0, 3, 1.0, 9.4, w=0.7, out=0.2, role='trim')
K.pilasters(-39.0, BY0, BX1, BY0, 3, 1.0, 9.4, w=0.7, out=0.2, role='trim')
K.pilasters(BX0, BY1, BX0, BY0, 3, 1.0, 9.4, w=0.7, out=0.2, role='trim')
for x in [BX0 + 1.83 + 3.67 * k for k in range(3)] + [-39.0 + 1.83 + 3.67 * k for k in range(3)]:
    K.window(x, BY0, 1.6, 1.4, 2.4, 0.0, -1.0)
    K.window(x, BY0, 5.6, 1.4, 3.0, 0.0, -1.0, shape='round')
for y in (-39.67, -35.0, -30.33):
    K.window(BX0, y, 1.6, 1.4, 2.4, -1.0, 0.0)
    K.window(BX0, y, 5.6, 1.4, 3.0, -1.0, 0.0, shape='round')
K.box('white', -50.0, BY0 - 4.0, -40.0, BY0, -0.2, 0.6)                                         # the portico
K.colonnade(-49.2, BY0 - 3.4, -40.8, BY0 - 3.4, 4, 0.6, 8.4, 0.45, M['gTrim'], name='portico')
K.box('trim', -50.4, BY0 - 4.0, -39.6, BY0, 9.0, 10.0)
K.pediment(-50.4, BY0 - 4.0, -39.6, BY0 - 4.0, 10.0, 2.5, out=0.5, role='trim', fill='white')
K.prism_y('roof', BY0 - 4.0, BY0 + 1.0, [(-50.6, 9.95), (-39.4, 9.95), (-45.0, 12.6)])
K.portal(-45.0, BY0, 0.6, 2.4, 3.8, 0.0, -1.0, orders=1, shape='round')
for y in (-20.0, -12.0, -4.0):                                                                  # the down-lead to the station's roof
    tube(f'downLead{y:.0f}', M['gWire'], [PL.p(-45.0, y, TOP - 1.0), PL.p(-45.0, -33.0, 15.2)], 0.22 * S)

# ------------------------------------------------------------------ the road, spruces and people
slab('road', M['gRoad'], [PL.xy(x, y) for x, y in ((-48.0, -120.0), (-42.0, -120.0), (-42.0, BY0 - 4.0), (-48.0, BY0 - 4.0))], G - 0.003, G + 0.0015, margin=0.02)
for x, y in ((40.0, -60.0), (55.0, -45.0), (-75.0, 20.0), (-68.0, 40.0), (30.0, 60.0), (65.0, 35.0), (-72.0, -25.0), (-68.0, -52.0), (-20.0, 55.0)):
    if PL.r(x, y) + 4.0 < PL.reach - 0.5:
        fir(f'spruce{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(13.0, 17.0) * S, r=3.6 * S)
K.people([(rng.uniform(-50.0, -40.0), rng.uniform(-52.0, -48.0)) for _ in range(5)] + [(rng.uniform(-47.0, -43.0), rng.uniform(-80.0, -56.0)) for _ in range(3)],
         PL.people_scale(), seed=447)

K.build({'steel': M['gSteel'], 'concrete': M['gConcrete'], 'white': M['gWhite'], 'trim': M['gTrim'], 'roof': M['gRoof'], 'glass': M['window'],
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door']})

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('grimeton')
