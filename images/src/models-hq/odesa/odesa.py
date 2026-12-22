# Odesa in the high-quality look (hq.py, parts.py), laid out in metres: the Opera and Ballet Theatre
# standing for the historic centre, Fellner and Helmer's Viennese Baroque house of 1887 in cream stone
# and white trim. Its horseshoe front round the auditorium: the rusticated ground floor with its arched
# windows, the piano nobile's tall arched windows on little balustraded balconies between paired
# columns, the entablature and cornice, the attic with its round-headed windows and the balustrade along
# its top; the entrance pavilion in the middle with three arched doors, the great loggia arch between
# its columns and the arched attic over it. The auditorium's dome of green copper on its drum ringed
# with windows between pilasters, its ribs and lantern; the stage house behind with its pilasters,
# framed windows and hipped copper roof, the lower block behind it; the porte-cochères on the sides on
# their paired columns with balustraded terraces. Theatre Square round it: paving, lawns with flower
# beds, chestnut trees, lamps and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P odesa.py -- odesa-1024.png 1024 odesa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1887)
PL = Plan(0.029, origin=(0.0, 10.0))
S = PL.S
R0 = 24.0                      # the horseshoe front's radius
YB = 20.0                      # where its straight sides meet the stage house
H1, H2, H3 = 6.4, 16.6, 20.6   # the rusticated ground floor's top, the main cornice, the attic's top

M['odWall'] = cavity(material('odWall', '#ead8ac', 0.75, vary='#e0cc9d', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.5)
M['odRust'] = cavity(banded(material('odRust', '#dfca9c', 0.8, vary='#d4bf8f', vary_scale=14, bump=0.08, bump_scale=200), 'Z', 0.314 / (0.55 * S), strength=0.45), 0.02, 0.5)
M['odTrim'] = cavity(material('odTrim', '#f6f1e4', 0.6, vary='#ede5d2', vary_scale=14, bump=0.04, bump_scale=220), 0.02, 0.55)
M['odCopper'] = cavity(material('odCopper', '#6f9a8b', 0.55, vary='#5f8a7b', vary_scale=10, metallic=0.15, bump=0.06, bump_scale=160), 0.02, 0.5)
M['odSeams'] = cavity(banded(material('odSeams', '#6f9a8b', 0.55, vary='#5f8a7b', vary_scale=10, metallic=0.15), 'Z', 0.314 / (0.45 * S), strength=0.3), 0.02, 0.5)
M['odLead'] = material('odLead', '#8a8d8c', 0.6, vary='#7d807f', vary_scale=20)
M['odShade'] = material('odShade', '#3a3228', 0.85)
M['odDoor'] = material('odDoor', '#5b3d24', 0.7, vary='#4e3420', vary_scale=30)
M['odGlass'] = material('odGlass', '#41505c', 0.3, vary='#4d5e6b', vary_scale=4)
M['odIron'] = material('odIron', '#2e3134', 0.5, metallic=0.6)
M['odLampGlass'] = material('odLampGlass', '#f4e7c4', 0.3)
M['odPave'] = ashlar('odPave', '#d6cdbd', '#b4aa98', '#ccc2b0', 1.2, 0.8, S)
M['odLawn'] = material('odLawn', '#6fa04a', 0.9, vary='#61913f', vary_scale=12, bump=0.3, bump_scale=200)
M['odBed'] = material('odBed', '#c8453f', 0.8, vary='#e07a3a', vary_scale=60, bump=0.4, bump_scale=300)
M['odKerb'] = material('odKerb', '#bdb5a6', 0.7)


# ------------------------------------------------------------------ the ground: Theatre Square, its lawns and flower beds
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


LAWNS = [(-38.0, -20.0, -27.0, -4.0), (27.0, -20.0, 38.0, -4.0), (-45.0, 6.0, -35.0, 28.0), (35.0, 6.0, 45.0, 28.0)]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    for x0, y0, x1, y1 in LAWNS:
        if x0 < X < x1 and y0 < Y < y1:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            return 2 if abs(X - cx) < (x1 - x0) * 0.3 and abs(Y - cy) < (y1 - y0) * 0.3 else 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['odPave'], M['odLawn'], M['odBed']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
for x0, y0, x1, y1 in LAWNS:                                              # the lawns' kerbs
    K.band('kerb', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.1, 0.2, 0.25)


def pillar(role, x, y, z0, h, r):
    """A column: its base, its shaft tapering a little, its capital."""
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, segments=16, radius1=r * S, radius2=r * 0.88 * S, depth=h * 0.86 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.5)))
    K.box(role, x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35, z0, z0 + h * 0.07)
    K.box(role, x - r * 1.45, y - r * 1.45, x + r * 1.45, y + r * 1.45, z0 + h * 0.93, z0 + h)


# ------------------------------------------------------------------ the horseshoe front round the auditorium
N = 44
FRONT = [(R0 * math.cos(math.pi + math.pi * k / N), R0 * math.sin(math.pi + math.pi * k / N)) for k in range(N + 1)]
OUT = FRONT + [(R0, YB), (-R0, YB)]
K.solid('wall', OUT, -0.2, H3)
K.band('trim', OUT, -0.2, 0.9, 0.35)
K.band('rust', OUT, 0.8, H1, 0.15)
K.string_course('trim', OUT, H1, out=0.35, h=0.4)
K.band('trim', OUT, H1 + 0.15, H1 + 0.9, 0.25)
K.band('trim', OUT, H2 - 1.7, H2 - 0.9, 0.7)
K.cornice('trim', OUT, H2, out=2.0, h=0.9)
K.cornice('trim', OUT, H3, out=0.6, h=0.7)
K.parapet(offset_outline(OUT, 0.25), H3, closed=True, h=1.1, spacing=0.5, role='trim')
K.solid('lead', offset_outline(OUT, -0.4), H3 - 0.6, H3 + 0.25)

BAY = math.pi / 11


def bay(x, y, nx, ny):
    """One bay of the front: an arched ground-floor window, the piano nobile's tall arched window on its
    balustraded balcony, a round-headed attic window."""
    K.window(x, y, 1.6, 1.8, 3.2, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.relief('trim', x, y, nx, ny, -0.1, 0.35, [(-0.35, 4.6), (0.35, 4.6), (0.45, 5.6), (-0.45, 5.6)])          # its keystone
    K.window(x, y, H1 + 1.4, 2.0, 4.6, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False)
    K.relief('trim', x, y, nx, ny, -0.1, 0.4, [(-1.7, H1 + 6.6), (1.7, H1 + 6.6), (0.0, H1 + 7.6)])            # its pediment
    K.side_prism('trim', x, y, nx, ny, 3.0, [(-0.1, H1 + 0.9), (1.0, H1 + 0.9), (1.0, H1 + 1.15), (-0.1, H1 + 1.15)])
    tx, ty = -ny, nx
    K.parapet([(x + nx * 0.9 - tx * 1.4, y + ny * 0.9 - ty * 1.4), (x + nx * 0.9 + tx * 1.4, y + ny * 0.9 + ty * 1.4)], H1 + 1.15, h=0.9, spacing=0.3, role='trim')
    K.window(x, y, H2 + 1.0, 1.3, 1.6, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False)


def pair(x, y, nx, ny):
    """The paired columns between two bays, and the pilaster strip over them in the attic."""
    tx, ty = -ny, nx
    for s in (-0.6, 0.6):
        pillar('trim', x + nx * 0.3 + tx * s, y + ny * 0.3 + ty * s, H1 + 0.9, H2 - 1.7 - H1 - 0.9, 0.36)
    K.relief('trim', x, y, nx, ny, -0.2, 0.3, [(-1.0, H2), (1.0, H2), (1.0, H3 - 0.7), (-1.0, H3 - 0.7)])


for k in range(2, 6):
    for s in (-1, 1):
        a = 1.5 * math.pi + s * k * BAY
        bay(R0 * math.cos(a), R0 * math.sin(a), math.cos(a), math.sin(a))
for k in range(2, 6):
    for s in (-1, 1):
        a = 1.5 * math.pi + s * (k - 0.5) * BAY
        pair(R0 * math.cos(a), R0 * math.sin(a), math.cos(a), math.sin(a))
for sx in (-1, 1):                                                          # the straight sides
    for y in (3.5, 16.5):
        bay(sx * R0, y, sx, 0.0)
    for y in (0.6, 6.5, 13.5, 19.4):
        pair(sx * R0, y, sx, 0.0)

# ------------------------------------------------------------------ the entrance pavilion: three arched doors, the loggia arch, the arched attic
PX, PY0, PY1 = 8.0, -27.5, -20.0
PAV = [(-PX, PY0), (PX, PY0), (PX, PY1), (-PX, PY1)]
K.box('wall', -PX, PY0, PX, PY1, -0.2, H3)
K.band('trim', PAV, -0.2, 0.95, 0.35)                                     # its mouldings a hair off the front's, so no two faces lie on each other
K.band('rust', PAV, 0.85, H1, 0.15)
K.string_course('trim', PAV, H1 + 0.06, out=0.35, h=0.4)
K.band('trim', PAV, H2 - 1.64, H2 - 0.84, 0.7)
K.cornice('trim', PAV, H2 + 0.06, out=2.0, h=0.9)
K.cornice('trim', PAV, H3 + 0.06, out=0.6, h=0.7)
for x in (-4.6, 0.0, 4.6):
    K.portal(x, PY0 - 0.15, 0.0, 2.6 if x else 3.0, 4.4 if x else 4.9, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='rust', door='door', step=0.35)
K.relief('trim', 0.0, PY0, 0.0, -1.0, -0.2, 0.55, [(u, H1 + 0.9 + v) for u, v in Kit.arch_band(8.4, 9.0, 6.6, 8.2, 'round')])
K.window(0.0, PY0, H1 + 1.5, 4.8, 6.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False)
for u in (-1.2, 1.2):
    K.opening('trim', u, PY0, H1 + 1.5, 0.22, 4.8, 0.0, -1.0, 'rect', 0.42)
K.opening('trim', 0.0, PY0, H1 + 5.0, 4.8, 0.22, 0.0, -1.0, 'rect', 0.42)
K.side_prism('trim', 0.0, PY0, 0.0, -1.0, 7.4, [(-0.1, H1 + 0.9), (1.2, H1 + 0.9), (1.2, H1 + 1.15), (-0.1, H1 + 1.15)])
K.parapet([(-3.6, PY0 - 1.1), (3.6, PY0 - 1.1)], H1 + 1.15, h=1.0, spacing=0.32, role='trim')
for x in (-6.9, -5.6, 5.6, 6.9):
    pillar('trim', x, PY0 - 0.5, H1 + 0.9, H2 - 1.7 - H1 - 0.9, 0.42)
for sx in (-1, 1):                                                         # the balustrade on its corners
    K.parapet([(sx * PX, PY0 + 0.2), (sx * 6.0, PY0 + 0.2)], H3, h=1.1, spacing=0.5, role='trim')
K.box('wall', -6.0, PY0 + 0.4, 6.0, PY1 - 1.0, H3 - 0.5, H3 + 3.0)        # the arched attic over the loggia
K.cornice('trim', [(-6.0, PY0 + 0.4), (6.0, PY0 + 0.4), (6.0, PY1 - 1.0), (-6.0, PY1 - 1.0)], H3 + 3.0, out=0.45, h=0.6)
ARC = [math.pi * k / 16 for k in range(17)]
K.relief('trim', 0.0, PY0 + 0.4, 0.0, -1.0, -0.3, 0.5, [(6.4 * math.cos(a), H3 + 2.9 + 2.6 * math.sin(a)) for a in ARC]
         + [(5.6 * math.cos(a), H3 + 2.9 + 2.0 * math.sin(a)) for a in reversed(ARC)])
K.relief('wall', 0.0, PY0 + 0.4, 0.0, -1.0, -0.3, 0.3, [(5.7 * math.cos(a), H3 + 2.9 + 2.1 * math.sin(a)) for a in ARC])
K.relief('trim', 0.0, PY0 + 0.4, 0.0, -1.0, -0.1, 0.45, [(-2.2, H3 - 0.2), (2.2, H3 - 0.2), (2.2, H3 + 2.2), (-2.2, H3 + 2.2)])   # the name panel

# ------------------------------------------------------------------ the auditorium's dome on its windowed drum
K.dome(0.0, 1.5, H3 + 0.2, 18.5, 10.5, M['odCopper'], ribs=16, rib_mat=M['odTrim'], drum=5.0, drum_mat=M['odWall'], cornice_mat=M['odTrim'], drum_windows=14,
       frame='trim', glass='glass', lantern_mat=M['odTrim'], finial='ball', finial_mat=M['gold'], name='dome')

# ------------------------------------------------------------------ the stage house and the block behind it
SX, SY0, SY1, SH = 21.0, 19.0, 46.0, 25.0
STAGE = [(-SX, SY0), (SX, SY0), (SX, SY1), (-SX, SY1)]
K.box('wall', -SX, SY0, SX, SY1, -0.2, SH)
K.band('trim', STAGE, -0.2, 0.85, 0.35)
K.band('rust', STAGE, 0.75, H1, 0.15)
K.string_course('trim', STAGE, H1 - 0.06, out=0.35, h=0.4)
K.string_course('trim', STAGE, H2 - 1.0, out=0.3, h=0.4)
K.cornice('trim', STAGE, SH, out=1.0, h=0.9)
K.prism_x('seams', -SX - 0.6, SX + 0.6, coursed_profile(SY0 - 0.9, SY1 + 0.9, SH - 0.1, (SY0 + SY1) / 2, SH + 7.5, 9, lip=0.1))
K.prism_x('wall', -SX + 0.1, SX - 0.1, [(SY0 + 0.1, SH - 0.1), (SY1 - 0.1, SH - 0.1), ((SY0 + SY1) / 2, SH + 7.2)])
for sx in (-1, 1):
    xa = sx * SX
    ya, yb = (SY1, SY0) if sx < 0 else (SY0, SY1)
    K.pilasters(xa, ya, xa, yb, 6, H1 + 0.2, SH - 0.9, w=1.0, out=0.3, role='trim')
    for k in range(6):
        y = SY0 + (SY1 - SY0) * (k + 0.5) / 6
        K.window(xa, y, 1.8, 1.6, 2.8, sx, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        K.window(xa, y, H1 + 1.6, 1.8, 3.6, sx, 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='cornice')
        K.window(xa, y, H2 + 0.6, 1.8, 3.4, sx, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(xa, (SY0 + SY1) / 2, SH + 0.8, 2.6, 3.4, sx, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for sx in (-1, 1):                                                          # the stage house's front gable over the dome
    K.window(sx * 11.0, SY0, H3 + 1.0, 1.6, 2.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
BX, BY1, BH = 18.0, 55.0, 18.0
BACK = [(-BX, SY1 - 0.5), (BX, SY1 - 0.5), (BX, BY1), (-BX, BY1)]
K.box('wall', -BX, SY1 - 0.5, BX, BY1, -0.2, BH)
K.band('trim', BACK, -0.2, 0.9, 0.35)
K.band('rust', BACK, 0.8, H1, 0.15)
K.string_course('trim', BACK, H1, out=0.35, h=0.4)
K.cornice('trim', BACK, BH, out=0.8, h=0.8)
K.hip('seams', -BX, SY1 - 0.5, BX, BY1, BH - 0.05, 4.0, over=0.7)
for k in range(4):
    y = SY1 + 1.5 + (BY1 - SY1 - 3.0) * k / 3
    for z, shape in ((1.8, 'round'), (H1 + 1.6, 'rect'), (H1 + 6.0, 'rect')):
        K.window(-BX, y, z, 1.5, 2.6, -1.0, 0.0, shape=shape, frame='trim', glass='glass', sill=True, bars=shape == 'rect')

# ------------------------------------------------------------------ the porte-cochères on the sides
for sx in (-1, 1):
    x0, x1 = sorted((sx * R0, sx * (R0 + 7.0)))
    y0, y1 = 4.0, 15.0
    xo = sx * (R0 + 6.2)
    for y in (y0 + 0.8, y1 - 0.8):
        for d in (-0.6, 0.6):
            pillar('trim', xo, y + d, 0.0, 7.4, 0.42)
    K.box('trim', x0, y0, x1, y1, 7.4, 8.6)
    K.cornice('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 9.0, out=0.4, h=0.5)
    K.parapet([(xo + sx * 0.4, y0 + 0.2), (xo + sx * 0.4, y1 - 0.2)], 9.0, h=1.0, spacing=0.4, role='trim')
    K.parapet([(xo + sx * 0.4, y0 + 0.2), (sx * R0, y0 + 0.2)], 9.0, h=1.0, spacing=0.4, role='trim')
    K.parapet([(xo + sx * 0.4, y1 - 0.2), (sx * R0, y1 - 0.2)], 9.0, h=1.0, spacing=0.4, role='trim')
    K.portal(sx * R0, 9.5, 0.0, 2.8, 4.6, sx, 0.0, orders=2, shape='round', frame='trim', inner='rust', door='door', step=0.35)

# ------------------------------------------------------------------ the square: chestnuts, lamps, benches, people
for k, (x, y) in enumerate(((-40.0, 10.0), (-40.0, 22.0), (40.0, 10.0), (40.0, 22.0), (-30.0, 44.0), (30.0, 44.0), (-29.0, 34.0), (29.0, 34.0))):
    if PL.r(x, y) < PL.reach - 4.5:
        c = PL.p(x, y, 0.0)
        tree(f'chestnut{k}', c.x, c.y, h=11.0 * S, r=4.2 * S, mat='leaf', z=c.z)
for x in (-21.0, -12.0, 12.0, 21.0):
    K.lamp(x, -31.5, 4.2, 'iron')
for x in (-30.0, 30.0):
    for y in (-10.0, 2.0):
        K.lamp(x, y, 4.2, 'iron')
for x, y in ((-35.5, -12.0), (35.5, -12.0)):
    K.box('door', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.4, 0.5)
    K.box('door', x - 1.0, y + 0.15, x + 1.0, y + 0.25, 0.5, 1.0)
    for u in (-0.8, 0.8):
        K.box('iron', x + u - 0.05, y - 0.2, x + u + 0.05, y + 0.2, 0.0, 0.4)
spots = [(rng.uniform(-24.0, 24.0), rng.uniform(-38.0, -30.0)) for _ in range(14)] + [(rng.choice((-1, 1)) * rng.uniform(26.0, 34.0), rng.uniform(-8.0, 30.0)) for _ in range(8)]
K.people(spots, PL.people_scale(), seed=1887)
K.build({'wall': M['odWall'], 'rust': M['odRust'], 'trim': M['odTrim'], 'seams': M['odSeams'], 'lead': M['odLead'], 'shade': M['odShade'], 'dark': M['odShade'],
         'door': M['odDoor'], 'glass': M['odGlass'], 'iron': M['odIron'], 'lampGlass': M['odLampGlass'], 'kerb': M['odKerb']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('odesa')
