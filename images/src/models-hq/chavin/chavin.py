# Chavín de Huántar, Peru, in the high-quality look (hq.py, parts.py), laid out in metres: the temple of the
# Chavín culture in the Andes, its buildings drawn smaller and nearer each other. The Castillo: its two
# tiers of big grey granite courses between thin dark courses of sandstone, the cornice round each tier,
# the row of tenon heads below the top one, its front-right corner fallen into a slope of blocks, the small
# square mouths of its galleries' air shafts; in its front the Black and White Portal, its jambs, two round
# columns and lintel half of black stone and half of white, on its landing at the top of its stair of black
# and white steps. Before it the square sunken plaza, its stone-lined sides and coping, its two stairs, the
# low platforms beside it; to the left the Old Temple's platform with its stair down to the circular sunken
# plaza, its two rings of wall, the row of carved slabs round its inside, its two stairs. The Castillo's
# grassy top with the stumps of the rooms' walls on it. In front the Mosna river in its stony banks, the
# old slab bridge over it on two piers. Lawns and gravel paths, molle trees, bushes by the river, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P chavin.py -- chavin-1024.png 1024 chavin.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(800)
PL = Plan(0.05, origin=(1.0, 1.0))
S = PL.S
M['chGranite'] = cavity(ashlar('chGranite', '#b9b4a6', '#dcd6c9', '#a5a092', 2.3, 0.95, S), 0.03, 0.45)
M['chHead'] = cavity(material('chHead', '#9a9588', 0.8, vary='#8c877b', vary_scale=30, bump=0.4, bump_scale=200), 0.02, 0.4)
M['chThin'] = cavity(rubble('chThin', '#8f8371', '#6f6456', 0.35, 0.12, S, vary='#a0937e'), 0.02, 0.4)
M['chRubble'] = cavity(rubble('chRubble', '#b0aa9c', '#8a8476', 0.6, 0.4, S, vary='#a39d8f'), 0.03, 0.45)
M['chBlack'] = cavity(material('chBlack', '#3e3c3a', 0.6, vary='#4a4744', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.4)
M['chWhite'] = cavity(material('chWhite', '#ebe7dc', 0.7, vary='#e0dbcd', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.4)
M['chLawn'] = material('chLawn', '#86a552', 0.9, vary='#78964a', vary_scale=7, bump=0.4, bump_scale=300)
M['chGravel'] = material('chGravel', '#cbbd9f', 0.95, vary='#beb091', vary_scale=12, bump=0.6, bump_scale=500)
M['chFloor'] = material('chFloor', '#c4b596', 0.95, vary='#b7a889', vary_scale=10, bump=0.5, bump_scale=420)
M['chWater'] = material('chWater', '#4b8794', 0.06, vary='#56939f', vary_scale=4, bump=0.05, bump_scale=40)
M['chBank'] = cavity(rubble('chBank', '#a39a88', '#7c7464', 0.5, 0.35, S, vary='#8f8774'), 0.02, 0.4)
Z0 = 0.05
CX0, CY0, CX1, CY1 = -8.0, 3.0, 20.0, 20.0    # the Castillo's foot
H1, H2, SET = 6.0, 10.0, 1.5                  # its lower tier's top, its upper tier's top, the set-back between
PX, SILL = 6.0, 1.8                           # the portal's middle and its sill
SQ = (-2.0, -17.0, 14.0, -4.5)                # the square sunken plaza
CC, CR = (-16.0, -5.0), 6.2                   # the circular sunken plaza: its middle and its outer radius
DEEP = 1.4
OX0, OY0, OX1, OY1, OH = -24.0, 6.0, -9.5, 14.0, 4.0   # the Old Temple's platform
PATHS = [((PX, -17.6), (PX, -34.0), 1.2), ((PX - 2.4, -18.6), (CC[0] + 0.5, CC[1] - CR - 0.9), 1.0)]
RW, BANK = 1.9, 3.3                           # the river's half-width and its banks' outer edge


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def river(px, py):
    """How far a point is from the Mosna's middle."""
    return abs(py - (-24.2 - 0.05 * px))


def sunk(px, py):
    return (SQ[0] < px < SQ[2] and SQ[1] < py < SQ[3]) or math.hypot(px - CC[0], py - CC[1]) < CR


def gh(px, py):
    """The ground's height in metres: the lawns, the two plazas sunk into them."""
    if sunk(px, py):
        return -DEEP
    d = river(px, py)
    if d < BANK:
        return -1.25 * (0.5 + 0.5 * math.cos(math.pi * max(0.0, d - RW + 0.3) / (BANK - RW + 0.3)))
    return 0.1 * math.sin(px * 0.21 + 0.3) * math.sin(py * 0.19)


def height(x, y):
    return (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if sunk(mx, my):
        return 2
    if river(mx, my) < BANK - 0.2:
        return 3
    if any(seg_dist(mx, my, *a, *b) < w for a, b, w in PATHS) or (SQ[0] - 1.0 < mx < SQ[2] + 1.0 and SQ[3] < my < CY0 + 0.5):
        return 1
    return 0


land = ground_tile(height, [M['chLawn'], M['chGravel'], M['chFloor'], M['chBank']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sector(cx, cy, ro, ri, a0, a1, n=4):
    outer = [(cx + ro * math.cos(a0 + (a1 - a0) * k / n), cy + ro * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(cx + ri * math.cos(a0 + (a1 - a0) * k / n), cy + ri * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n, -1, -1)]
    return outer + inner


def ring(role, ro, ri, z0, z1, gap, pieces=8, space=0.0):
    """A ring of wall round the circular plaza, open north and south for the stairs (gap: half the opening's
    width), in pieces with `space` (radians) between them."""
    ga = math.asin(gap / ro)
    for a0, a1 in ((-0.5 * math.pi + ga, 0.5 * math.pi - ga), (0.5 * math.pi + ga, 1.5 * math.pi - ga)):
        for k in range(pieces):
            K.solid(role, sector(CC[0], CC[1], ro, ri, a0 + (a1 - a0) * k / pieces + space / 2, a0 + (a1 - a0) * (k + 1) / pieces - space / 2), z0, z1)


def stair(x0, x1, ya, yb, za, zb, n, role='granite', role2=None):
    """A straight flight of n steps between (ya, za) and (yb, zb), between x0 and x1; with role2, its
    right half of that stone. Each step's block runs on to the flight's top end."""
    if za > zb:
        ya, yb, za, zb = yb, ya, zb, za
    for k in range(n):
        y = ya + (yb - ya) * k / n
        z = za + (zb - za) * (k + 1) / n
        halves = ((x0, x1, role),) if role2 is None else ((x0, (x0 + x1) / 2, role), ((x0 + x1) / 2, x1, role2))
        for a, b, r in halves:
            K.box(r, a, min(y, yb), b, max(y, yb), za - 0.3, z)


def courses(outline, z0, z1, every=1.2):
    """The thin dark courses between the big granite ones, round a tier."""
    z = z0 + every - 0.25
    while z < z1 - 0.4:
        K.band('thin', outline, z, z + 0.25, 0.05)
        z += every


def cornice(outline, z):
    K.band('granite', outline, z - 0.45, z - 0.05, 0.5)
    K.band('thin', outline, z - 0.6, z - 0.45, 0.2)


def lining(x0, y0, x1, y1, gaps_x, top=0.35):
    """The square plaza's stone-lined sides and their coping, broken for the stairs (gaps_x: (x0, x1)
    openings in its north and south sides)."""
    for ya, yb in ((y0 - 0.6, y0), (y1, y1 + 0.6)):
        xs = [x0 - 0.6] + [v for g in gaps_x for v in g] + [x1 + 0.6]
        for a, b in zip(xs[::2], xs[1::2]):
            K.box('granite', a, ya, b, yb, -DEEP - 0.3, top)
            K.box('thin', a - 0.05, ya - 0.05, b + 0.05, yb + 0.05, top, top + 0.15)
    for xa, xb in ((x0 - 0.6, x0), (x1, x1 + 0.6)):
        K.box('granite', xa, y0, xb, y1, -DEEP - 0.3, top)
        K.box('thin', xa - 0.05, y0, xb + 0.05, y1, top, top + 0.15)


# ------------------------------------------------------------------ the Castillo: two tiers, courses, cornices, tenon heads, the fallen corner
LOWER = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
NX0, NY1 = CX1 - SET - 4.5, CY0 + SET + 4.5                             # the fallen corner of the upper tier
UPPER = [(CX0 + SET, CY0 + SET), (NX0, CY0 + SET), (NX0, NY1), (CX1 - SET, NY1), (CX1 - SET, CY1 - SET), (CX0 + SET, CY1 - SET)]
K.box('granite', CX0, CY0, CX1, CY1, -0.6, H1)
K.solid('granite', UPPER, H1 - 0.2, H2)
courses(LOWER, 0.0, H1)
courses(UPPER, H1, H2 - 1.2)
cornice(LOWER, H1)
cornice(UPPER, H2)
K.box('rubble', NX0, CY0 + SET, CX1 - SET, NY1, H1 - 0.2, H1 + 1.1)
for x, y, nx, ny, w in ((CX1 - 3.0, CY0, 0.0, -1.0, 6.0), (CX1, CY0 + 3.0, 1.0, 0.0, 6.0)):
    K.side_prism('rubble', x, y, nx, ny, w, [(0.0, -0.3), (2.6, -0.3), (0.0, H1 + 0.6)])
placed = 0
while placed < 26:                                                      # the fallen blocks down the slope
    x, y = rng.uniform(CX1 - 6.0, CX1 + 2.6), rng.uniform(CY0 - 2.6, CY0 + 6.0)
    d = max(CY0 - y, x - CX1)
    if 0.1 < d < 2.4:
        z = (H1 + 0.6) * (1.0 - d / 2.6)
        K.turned_box('block', x, y, rng.uniform(0.7, 1.3), rng.uniform(0.45, 0.8), z - 0.3, z + rng.uniform(0.3, 0.55), rng.uniform(0.0, 180.0))
        placed += 1
for i in range(int((NX0 - CX0 - SET - 1.5) / 2.2)):                    # the tenon heads below the top cornice, some long gone
    if i % 4 != 2:
        x = CX0 + SET + 1.2 + 2.2 * i
        K.box('granite', x - 0.22, CY0 + SET - 0.5, x + 0.22, CY0 + SET, H2 - 1.75, H2 - 1.3)
        K.blob('head', x, CY0 + SET - 0.75, Z0 + H2 - 1.55, 0.42, 0.95)
for i in range(int((CY1 - CY0 - 2 * SET - 1.5) / 2.2)):
    if i % 3 != 1:
        y = CY0 + SET + 1.2 + 2.2 * i
        K.box('granite', CX0 + SET - 0.5, y - 0.22, CX0 + SET, y + 0.22, H2 - 1.75, H2 - 1.3)
        K.blob('head', CX0 + SET - 0.75, y, Z0 + H2 - 1.55, 0.42, 0.95)
TOP = offset_outline(UPPER, -0.7)                                       # the grassy top, the stumps of the rooms' walls
K.solid('turf', TOP, H2 - 0.2, H2 + 0.08)
for x0, y0, x1, y1, h in ((-5.0, 9.0, 4.0, 9.5, 0.7), (-5.0, 9.5, -4.5, 15.0, 0.6), (1.0, 9.5, 1.5, 13.0, 0.5), (-5.0, 15.0, 0.5, 15.5, 0.45),
                          (7.0, 12.5, 15.5, 13.0, 0.65), (11.0, 13.0, 11.5, 17.0, 0.5), (15.0, 13.0, 15.5, 16.0, 0.4), (3.0, 16.5, 8.0, 17.0, 0.55)):
    K.box('rubble', x0, y0, x1, y1, H2 - 0.1, H2 + h)
for x in (-5.0, -1.5, 12.5, 15.5):                                      # the air shafts' mouths
    K.opening('shadow', x, CY0, 2.6, 0.5, 0.5, 0.0, -1.0, 'rect', 0.3)
for y in (6.0, 11.0, 16.0):
    K.opening('shadow', CX0, y, 2.6, 0.5, 0.5, -1.0, 0.0, 'rect', 0.3)
    K.opening('shadow', CX0 + SET, y, H1 + 1.6, 0.5, 0.5, -1.0, 0.0, 'rect', 0.3)

# ------------------------------------------------------------------ the Black and White Portal, its landing and stair
LY = CY0 - 2.2                                                          # the landing's front edge
K.box('granite', PX - 3.0, LY, PX + 3.0, CY0, -0.3, SILL)
K.box('thin', PX - 3.05, LY - 0.05, PX + 3.05, CY0, SILL - 0.15, SILL)
K.opening('shadow', PX, CY0, SILL, 2.6, 3.0, 0.0, -1.0, 'rect', 0.5)
for s, role in ((-1.0, 'black'), (1.0, 'white')):
    xa, xb = sorted((PX + s * 1.3, PX + s * 1.9))
    K.box(role, xa, CY0 - 0.45, xb, CY0 + 0.05, SILL, SILL + 3.0)       # its jamb
    cylinder(f'column{role}', M['chBlack'] if s < 0 else M['chWhite'], 0.4 * S, 3.0 * S, PL.p(PX + s * 1.0, CY0 - 1.0, SILL), segs=24)
    xa, xb = sorted((PX, PX + s * 2.4))
    K.box(role, xa, CY0 - 1.5, xb, CY0 + 0.05, SILL + 3.0, SILL + 3.6)  # its half of the lintel
stair(PX - 2.4, PX + 2.4, LY - 3.3, LY, 0.05, SILL, 6, role='black', role2='white')

# ------------------------------------------------------------------ the square sunken plaza, the low platforms beside it
lining(SQ[0], SQ[1], SQ[2], SQ[3], [(PX - 2.0, PX + 2.0)])
stair(PX - 2.0, PX + 2.0, SQ[3] - 2.4, SQ[3] + 0.6, -DEEP, 0.05, 5)
stair(PX - 2.0, PX + 2.0, SQ[1] + 2.4, SQ[1] - 0.6, -DEEP, 0.05, 5)
for x0, x1 in ((-7.0, -3.2), (15.2, 19.5)):
    outline = [(x0, -17.0), (x1, -17.0), (x1, -5.5), (x0, -5.5)]
    K.box('granite', x0, -17.0, x1, -5.5, -0.5, 1.6)
    K.band('thin', outline, 0.7, 0.9, 0.04)
    K.band('thin', outline, 1.45, 1.6, 0.12)

# ------------------------------------------------------------------ the Old Temple and the circular sunken plaza
OLD = [(OX0, OY0), (OX1, OY0), (OX1, OY1), (OX0, OY1)]
K.box('granite', OX0, OY0, OX1, OY1, -0.6, OH)
courses(OLD, 0.0, OH)
cornice(OLD, OH)
K.solid('turf', offset_outline(OLD, -0.6), OH - 0.2, OH + 0.08)
for x in (-22.0, -20.0, -12.5):
    K.opening('shadow', x, OY0, 1.6, 0.5, 0.5, 0.0, -1.0, 'rect', 0.3)
K.opening('shadow', -11.0, OY0, 0.05, 1.0, 1.7, 0.0, -1.0, 'rect', 0.4)   # the way into its galleries
K.box('granite', -11.7, OY0 - 0.15, -10.3, OY0, 1.75, 2.15)
stair(CC[0] - 1.5, CC[0] + 1.5, CC[1] + CR + 0.3, OY0 + 0.2, 0.05, OH, 12)
ring('granite', CR, CR - 0.6, -DEEP - 0.3, 0.4, 1.5)
ring('thin', CR + 0.05, CR - 0.65, 0.4, 0.55, 1.5)
ring('granite', CR - 0.6, CR - 1.4, -DEEP - 0.3, -DEEP + 0.5, 1.5)
ring('white', CR - 0.58, CR - 0.66, -DEEP + 0.55, -0.15, 1.5, pieces=7, space=0.04)
for s in (1.0, -1.0):
    stair(CC[0] - 1.5, CC[0] + 1.5, CC[1] + s * (CR - 2.6), CC[1] + s * (CR + 0.3), -DEEP, 0.05, 4)


# ------------------------------------------------------------------ the Mosna's water, the slab bridge over it, bushes on its bank
EDGE = PL.reach - 0.15
WATER = []
for i in range(121):                                                    # its near shore, then its far shore cut by the tile's edge
    x = PL.ox - EDGE + 2 * EDGE * i / 120
    bottom = PL.oy - math.sqrt(max(0.0, EDGE * EDGE - (x - PL.ox) ** 2))
    if -24.2 - 0.05 * x + 2.4 > bottom + 0.05:
        WATER.append((x, max(bottom, -24.2 - 0.05 * x - 2.4)))
WATER += [(x, -24.2 - 0.05 * x + 2.4) for x, _ in reversed(WATER)]
K.solid('water', WATER, -1.1, -0.98)
for y0, y1 in ((-21.4, -23.55), (-23.6, -25.45), (-25.5, -27.6)):
    K.box('granite', PX - 1.1, y1, PX + 1.1, y0, -0.15, 0.4)
for y in (-23.6, -25.5):
    K.box('granite', PX - 1.35, y - 0.45, PX + 1.35, y + 0.45, -1.6, -0.15)
    K.box('thin', PX - 1.4, y - 0.5, PX + 1.4, y + 0.5, -1.25, -0.95)
bushes = bmesh.new()
for k, x in enumerate((-15.0, -12.5, -4.0, -1.5, 10.5, 13.0, 19.0)):
    y = -24.2 - 0.05 * x + BANK + 0.5
    for j in range(3):
        q = PL.p(x + 0.5 * (j - 1), y + 0.2 * (j % 2), Z0 + gh(x, y) + 0.25)
        bmesh.ops.create_icosphere(bushes, subdivisions=2, radius=(0.55 + 0.1 * ((k + j) % 3)) * S,
                                   matrix=Matrix.Translation(q) @ Matrix.Diagonal((1.0, 1.0, 0.75, 1.0)))
finish('riverBushes', bushes, M['leafDark'], smooth_all=True)


# ------------------------------------------------------------------ molle trees, people
def molle(name, x, y, h, spread, seed):
    """A molle: a short trunk, drooping branches, a soft round crown."""
    r = random.Random(seed)
    g = gh(x, y)
    fork = PL.p(x, y, Z0 + g + h * 0.4)
    tube(name + 'Trunk', M['trunk'], [PL.p(x, y, Z0 + g - 0.3).to_tuple(), fork.to_tuple()], 0.26 * S)
    crowns = [bmesh.new(), bmesh.new()]
    for j in range(5):
        a = 2 * math.pi * j / 5 + r.uniform(-0.3, 0.3)
        q = PL.p(x + math.cos(a) * spread * 0.55, y + math.sin(a) * spread * 0.55, Z0 + g + h * r.uniform(0.55, 0.68))
        tube(f'{name}Branch{j}', M['trunk'], [fork.to_tuple(), q.to_tuple()], 0.1 * S)
        bmesh.ops.create_icosphere(crowns[j % 2], subdivisions=2, radius=spread * 0.4 * S, matrix=Matrix.Translation(q))
    for i in range(2):
        q = PL.p(x + r.uniform(-0.5, 0.5), y + r.uniform(-0.5, 0.5), Z0 + g + h * (0.8 + 0.08 * i))
        bmesh.ops.create_icosphere(crowns[i], subdivisions=2, radius=spread * 0.45 * S, matrix=Matrix.Translation(q))
    finish(name + 'Leaf', crowns[0], M['leaf'], smooth_all=True)
    finish(name + 'LeafDark', crowns[1], M['leafDark'], smooth_all=True)


for k, (x, y, h, sp) in enumerate(((24.0, -8.0, 6.0, 2.5), (25.0, 5.0, 6.5, 2.5), (-24.0, -6.0, 6.0, 2.5), (-8.0, -19.0, 5.5, 2.4), (17.0, -19.5, 5.0, 2.2))):
    molle(f'molle{k}', x, y, h, sp, 800 + k)
SPOTS = [(PX - 1.2, LY - 1.5, SILL * 4.0 / 6.0), (PX + 1.4, LY - 0.4, SILL), (3.0, -9.0, Z0 - DEEP), (9.5, -13.0, Z0 - DEEP),
         (CC[0] + 2.0, CC[1] - 1.0, Z0 - DEEP), (CC[0] - 2.5, CC[1] + 1.0, Z0 - DEEP), (PX + 0.4, -24.5, 0.4), (-6.0, -19.5, Z0), (2.0, 7.5, H2 + 0.08),
         (9.0, 15.0, H2 + 0.08), (-15.0, OY0 + 3.0, OH + 0.08), (12.0, -19.0, Z0)]
K.people(SPOTS, PL.people_scale() * 0.95, seed=800)
K.build({'granite': M['chGranite'], 'thin': M['chThin'], 'rubble': M['chRubble'], 'block': M['chRubble'], 'head': M['chHead'], 'shadow': M['shadow'],
         'turf': M['chLawn'], 'water': M['chWater'],
         'black': M['chBlack'], 'white': M['chWhite']})

# turned so the Castillo's front, its portal and the plazas face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('chavin')
