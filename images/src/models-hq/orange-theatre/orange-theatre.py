# The Roman Theatre of Orange (Arausio), France, in the high-quality look (hq.py, parts.py), laid out in
# metres with the orchestra's centre at the origin, the stage wall to the north, the seats to the south
# against the hill of Saint-Eutrope. The great stage wall in golden limestone, the best kept in the Roman
# world: on its inner face the podium, the royal door in its frame between re-erected columns and the two
# guests' doors, rows of rectangular and round-headed niches, its ledges, column stubs of the lost orders
# on their bases, the statue of Augustus in his high niche above the royal door, the rows of holes that
# held the marble facing; the two side wings with their doors and passages, the arcade of the outer
# facade carried round the wall's east end; the wooden stage on its pulpitum with niches, and the modern
# steel-and-glass canopy over it, shown simply. The orchestra, the three low steps of the dignitaries'
# seats, and the semicircle of stone seats in three tiers with their stairs, walkways, vomitoria and
# outer wall with its arches, set into the hill; cypresses and pines, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P orange-theatre.py -- orange-theatre-1024.png 1024 orange-theatre.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.026, origin=(0.0, -6.0))
S = PL.S

M['otStone'] = banded(material('otStone', '#c2ab83', 0.85, vary='#b09873', vary_scale=60, bump=0.35, bump_scale=300), 'Z', 1.0 / (0.6 * S), strength=0.1)
M['otStone2'] = material('otStone2', '#cdb991', 0.8, vary='#bfab83', vary_scale=40, bump=0.2, bump_scale=300)
M['otSeat'] = material('otSeat', '#cfbd9a', 0.85, vary='#bcaa87', vary_scale=60, bump=0.3, bump_scale=300)
M['otStair'] = material('otStair', '#ddd1b5', 0.8)
M['otMarble'] = material('otMarble', '#e9e5dc', 0.4, vary='#dcd7cc', vary_scale=20)
M['otColumn'] = material('otColumn', '#b8b2a6', 0.5, vary='#aca69a', vary_scale=20)
M['otDark'] = material('otDark', '#2e2925', 0.9)
M['otTimber'] = banded(material('otTimber', '#7a5d42', 0.7, vary='#6d5339', vary_scale=40), 'Y', 1.0 / (0.25 * S), strength=0.25)
M['otCanopy'] = material('otCanopy', '#9aaab2', 0.25, vary='#a7b6bd', vary_scale=10)
M['otSteel'] = material('otSteel', '#5d666c', 0.4)
M['otFloor'] = material('otFloor', '#d6ccb8', 0.7, vary='#cbc0ab', vary_scale=40, bump=0.15, bump_scale=300)
M['otGrass'] = material('otGrass', '#8fa055', 0.95, vary='#9dab60', vary_scale=14, bump=0.3, bump_scale=200)
M['otPaving'] = material('otPaving', '#b8ad98', 0.9, vary='#aca18c', vary_scale=60, bump=0.2, bump_scale=400)
M['otLeaf'] = material('otLeaf', '#55723a', 0.85, vary='#647f42', vary_scale=16, bump=0.45, bump_scale=120)
M['otCypress'] = material('otCypress', '#3d5530', 0.85, vary='#47613a', vary_scale=16, bump=0.4, bump_scale=120)

WALL_Y0, WALL_Y1, WALL_X, WALL_H = 13.0, 17.0, 50.0, 37.0     # the stage wall
WING_X, WING_Y0 = 33.0, 1.0                                    # the side wings from x 33 to 50
OUTER = 51.6                                                   # the cavea's outer wall


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ground(X, Y):
    """The hill of Saint-Eutrope rising against the seats' outer wall, eased down at the rim."""
    r0 = math.hypot(X, Y)
    if Y > 0.0 or r0 < OUTER - 0.3:
        return 0.0
    return 11.0 * smooth((r0 - OUTER + 0.3) / 2.0) * smooth(-Y / 26.0) * smooth((PL.reach - 1.0 - PL.r(X, Y)) / 7.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > WALL_Y1 + 0.5 or (Y > -1.0 and abs(X) > WALL_X + 0.5):
        return 1
    return 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['otGrass'], M['otPaving']], pick, rings=340, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def sector(role, r0, r1, z0, z1, a0, a1):
    """A block of the cavea between two radii and two angles, as a ring of boxes."""
    bm = K.bm(role)
    n = max(2, int(abs(a1 - a0) * r1 / 1.6))
    rings = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        c, s = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(PL.p(r * c, r * s, z)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    for a, b in zip(rings, rings[1:]):
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


# ------------------------------------------------------------------ the orchestra and the seats
HALF = (math.pi, 2.0 * math.pi)
sector('floor', 0.0, 11.0, -0.2, 0.05, *HALF)
for j, z in enumerate((0.2, 0.4, 0.6)):                                         # the dignitaries' three low steps
    sector('marble', 11.0 + j, 12.0 + j, -0.2, z, *HALF)
sector('stone2', 14.0, 14.6, -0.2, 1.6, *HALF)                                   # the balteus round the orchestra


def tier(r_start, z_start, rows, stairs):
    """Rows of seats from r_start, each 0.8 m deep and 0.42 m high, with stairs at the given angles."""
    for k in range(rows):
        r, z = r_start + 0.8 * k, z_start + 0.42 * (k + 1)
        sector('seat', r, r + 0.8, -0.2, z, *HALF)
        for a in stairs:
            d = 0.6 / r
            sector('stair', r + 0.4, r + 0.8, z, z + 0.21, a - d, a + d)
    return r_start + 0.8 * rows, z_start + 0.42 * rows


ANGLES_LOW = [math.pi + math.pi * j / 6 for j in range(1, 6)]
ANGLES_HIGH = [math.pi + math.pi * (j + 0.5) / 12 for j in range(12)]
r_end, z_end = tier(14.6, 1.6, 18, ANGLES_LOW)                                   # the ima cavea
sector('seat', r_end, 30.6, -0.2, z_end + 0.05, *HALF)                           # the first walkway and its wall
sector('stone2', 30.6, 31.2, -0.2, 11.4, *HALF)
sector('stair', 30.5, 31.3, 11.4, 11.6, *HALF)
r_end, z_end = tier(31.2, 11.4, 14, ANGLES_HIGH)                                 # the media cavea
sector('seat', r_end, 44.0, -0.2, z_end + 0.05, *HALF)
sector('stone2', 44.0, 44.6, -0.2, 19.5, *HALF)
sector('stair', 43.9, 44.7, 19.5, 19.7, *HALF)
r_end, z_end = tier(44.6, 19.5, 7, ANGLES_HIGH)                                  # the summa cavea
sector('stone', r_end, OUTER, -0.2, 24.0, *HALF)                                 # the outer wall and its cornice
sector('stone2', r_end - 0.1, OUTER + 0.3, 23.4, 24.15, *HALF)
for wall_r, z0, angles in ((30.6, 9.2, ANGLES_HIGH), (44.0, 17.3, ANGLES_LOW)):
    for a in angles:                                                               # the vomitoria opening on the walkways
        mid = a + math.pi / 24
        K.opening('dark', wall_r * math.cos(mid), wall_r * math.sin(mid), z0, 1.5, 2.0, -math.cos(mid), -math.sin(mid), 'round', 0.3)
for j in range(19):                                                               # the arches round the outer wall
    a = math.pi + math.pi * (j + 0.5) / 19
    x, y = (OUTER + 0.02) * math.cos(a), (OUTER + 0.02) * math.sin(a)
    zg = ground(x * 1.02, y * 1.02)
    K.opening('dark', x, y, zg, 3.2, 5.0, math.cos(a), math.sin(a), 'round', 0.5)
    K.opening('stone2', x, y, zg + 7.5, 2.0, 3.0, math.cos(a), math.sin(a), 'round', 0.4)
for a0, a1 in ((math.pi, math.pi + 0.02), (2.0 * math.pi - 0.02, 2.0 * math.pi)):  # the cavea's end walls
    sector('stone', 14.0, OUTER, -0.2, 24.0, a0, a1)

# ------------------------------------------------------------------ the stage and the pulpitum
K.box('timber', -WING_X, WING_Y0, WING_X, WALL_Y0, 0.9, 1.4)
K.box('stone2', -WING_X, WING_Y0, WING_X, WING_Y0 + 0.6, -0.2, 1.3)
for j in range(11):                                                               # the pulpitum's niches, square and curved by turns
    x = -WING_X + 3.0 + j * (2 * WING_X - 6.0) / 10
    K.opening('dark', x, WING_Y0, 0.15, 1.3, 0.9, 0.0, -1.0, ('rect', 'round')[j % 2], 0.25)

# ------------------------------------------------------------------ the stage wall
K.box('stone', -WALL_X, WALL_Y0, WALL_X, WALL_Y1, -0.2, WALL_H)
K.box('stone2', -WALL_X - 0.2, WALL_Y0 - 0.2, WALL_X + 0.2, WALL_Y1 + 0.2, WALL_H - 0.8, WALL_H + 0.15)
K.box('stone2', -WING_X, WALL_Y0 - 0.8, WING_X, WALL_Y0, 1.4, 3.4)              # the podium the columns stood on
for z in (11.6, 21.8, 31.0):                                                      # the ledges across it
    K.box('stone2', -WING_X, WALL_Y0 - 0.6, WING_X, WALL_Y0, z, z + 0.6)

FACE = WALL_Y0


def niche(x, z, w, h, shape):
    K.opening('stone2', x, FACE, z - 0.3, w + 0.8, h + 0.6, 0.0, -1.0, shape, 0.35)
    K.opening('dark', x, FACE, z, w, h, 0.0, -1.0, shape, 0.5)


K.opening('stone2', 0.0, FACE, 1.4, 9.0, 11.6, 0.0, -1.0, 'rect', 0.5)          # the royal door in its frame
K.opening('dark', 0.0, FACE, 1.4, 5.6, 9.4, 0.0, -1.0, 'round', 0.7)
for x in (-17.0, 17.0):                                                          # the guests' doors
    K.opening('stone2', x, FACE, 1.4, 5.6, 8.6, 0.0, -1.0, 'rect', 0.4)
    K.opening('dark', x, FACE, 1.4, 3.6, 7.2, 0.0, -1.0, 'round', 0.6)
for x, shape in ((-26.0, 'rect'), (-8.5, 'round'), (8.5, 'round'), (26.0, 'rect')):
    niche(x, 4.6, 2.4, 4.8, shape)
for x in (-26.0, -17.0, -8.5, 8.5, 17.0, 26.0):
    niche(x, 13.6, 2.4, 5.2, ('rect', 'round')[int(abs(x)) % 2])
niche(0.0, 12.8, 4.4, 8.2, 'round')                                              # the high niche of Augustus
for j in range(11):
    niche(-27.5 + j * 5.5, 23.6, 1.7, 3.6, 'round')
for row, z in enumerate((33.0, 35.0)):                                           # holes that held the marble facing
    for j in range(22):
        x = -31.5 + j * 3.0 + row * 1.5
        if abs(x) < WING_X - 0.6:
            K.opening('dark', x, FACE, z, 0.5, 0.5, 0.0, -1.0, 'rect', 0.3)
for j in range(12):
    x = -30.0 + j * 5.45
    K.opening('dark', x, FACE, 9.4, 0.6, 0.6, 0.0, -1.0, 'rect', 0.3)


def column(x, y, z0, h, r=0.55, capital=True):
    """A column of the lost orders on its base: grey marble shaft, its base and, when whole, a capital."""
    K.box('marble', x - r - 0.25, y - r - 0.25, x + r + 0.25, y + r + 0.25, z0, z0 + 0.6)
    cylinder(f'col{x:+.1f}_{y:+.1f}', M['otColumn'], r * S, (h - 0.6) * S, PL.p(x, y, z0 + 0.6), segs=14, r2=r * 0.88 * S)
    if capital:
        K.box('marble', x - r - 0.2, y - r - 0.2, x + r + 0.2, y + r + 0.2, z0 + h, z0 + h + 0.7)


CY = WALL_Y0 - 1.6
for sx in (-1.0, 1.0):                                                           # the re-erected columns round the royal door
    for x in (5.6, 7.2):
        column(sx * x, CY, 3.4, 8.2)
    x0, x1 = sorted((sx * 4.8, sx * 8.0))
    K.box('marble', x0, CY - 0.9, x1, WALL_Y0, 12.3, 13.3)                       # the piece of entablature they carry
STUBS = ((-30.6, 3.0), (-29.0, 1.6), (-22.6, 2.6), (-21.0, 4.4), (-13.6, 1.9), (-12.0, 3.2),
         (12.0, 3.8), (13.6, 2.2), (21.0, 4.9), (22.6, 2.0), (29.0, 2.6), (30.6, 4.0))
for x, h in STUBS:
    column(x, CY, 3.4, h, capital=False)

# the statue of Augustus in his niche: a plinth, his robe, body, raised arm and head, in white marble
AX, AY, AZ = 0.0, FACE - 0.9, 12.8
K.box('marble', AX - 0.8, AY - 0.6, AX + 0.8, AY + 0.6, AZ, AZ + 0.6)
lathe('augustusRobe', M['otMarble'], [(0.62 * S, 0.0), (0.55 * S, 1.6 * S), (0.42 * S, 2.6 * S), (0.3 * S, 2.9 * S), (0.0, 2.95 * S)], PL.p(AX, AY, AZ + 0.6), segs=16)
lathe('augustusHead', M['otMarble'], [(0.0, 0.0), (0.2 * S, 0.06 * S), (0.24 * S, 0.25 * S), (0.18 * S, 0.45 * S), (0.0, 0.52 * S)], PL.p(AX, AY, AZ + 3.5), segs=12)
bar('augustusArm', M['otMarble'], PL.p(AX + 0.35, AY - 0.1, AZ + 3.1), PL.p(AX + 0.75, AY - 0.45, AZ + 4.1), 0.18 * S)

# ------------------------------------------------------------------ the side wings, and the outer facade's arcade round the east end
for sx in (-1.0, 1.0):
    x0, x1 = sorted((sx * WING_X, sx * WALL_X))
    K.box('stone', x0, WING_Y0, x1, WALL_Y0, -0.2, 27.0)
    K.box('stone2', x0 - 0.2, WING_Y0 - 0.2, x1 + 0.2, WALL_Y0, 26.4, 27.15)
    inner = sx * WING_X
    K.opening('stone2', inner, 7.0, 1.4, 5.6, 9.6, -sx, 0.0, 'rect', 0.4)        # the wing's door onto the stage
    K.opening('dark', inner, 7.0, 1.4, 3.8, 8.0, -sx, 0.0, 'round', 0.6)
    K.opening('dark', inner, 7.0, 14.0, 2.2, 4.0, -sx, 0.0, 'round', 0.5)
    K.opening('stone2', sx * 41.5, WING_Y0, -0.2, 8.0, 9.6, 0.0, -1.0, 'round', 0.4)  # the passage beside the seats' end
    K.opening('dark', sx * 41.5, WING_Y0, -0.2, 6.2, 8.6, 0.0, -1.0, 'round', 0.6)
    K.opening('dark', sx * 41.5, WING_Y0, 13.0, 2.4, 4.4, 0.0, -1.0, 'round', 0.5)
for j in range(4):                                                               # the outer facade's arcade, round the east end
    y = WING_Y0 + 2.0 + j * 4.0
    K.opening('stone2', WALL_X, y, -0.2, 3.4, 7.4, 1.0, 0.0, 'round', 0.35)
    K.opening('dark', WALL_X, y, -0.2, 2.6, 6.8, 1.0, 0.0, 'round', 0.5)
    K.opening('stone2', WALL_X, y, 11.0, 2.0, 4.0, 1.0, 0.0, 'round', 0.3)
for z in (8.6, 20.0):
    K.box('stone2', WALL_X, WING_Y0, WALL_X + 0.5, WALL_Y1, z, z + 0.5)
for j in range(8):                                                               # the corbels that held the awning's masts
    y = WING_Y0 + 1.0 + j * 2.1
    for z in (31.5, 34.8):
        K.box('stone2', WALL_X, y - 0.3, WALL_X + 0.7, y + 0.3, z, z + 0.6)

# ------------------------------------------------------------------ the modern canopy over the stage, shown simply
CZ0, CZ1, CY0, CY1 = 35.0, 33.2, WALL_Y0, 4.0
bm = K.bm('canopy')
pts = [(-30.0, CY0, CZ0), (30.0, CY0, CZ0), (30.0, CY1, CZ1), (-30.0, CY1, CZ1)]
top = [bm.verts.new(PL.p(x, y, z + 0.25)) for x, y, z in pts]
bot = [bm.verts.new(PL.p(x, y, z - 0.25)) for x, y, z in pts]
bm.faces.new(top)
bm.faces.new(list(reversed(bot)))
for i in range(4):
    j = (i + 1) % 4
    bm.faces.new((top[i], top[j], bot[j], bot[i]))
for j in range(11):
    x = -30.0 + j * 6.0
    bar(f'canopyRib{j}', M['otSteel'], PL.p(x, CY0, CZ0 + 0.3), PL.p(x, CY1, CZ1 + 0.3), 0.35 * S)
bar('canopyEdge', M['otSteel'], PL.p(-30.0, CY1, CZ1), PL.p(30.0, CY1, CZ1), 0.5 * S)

# ------------------------------------------------------------------ cypresses and pines on the hill, and people
for j, (x, y, h) in enumerate(((-46.0, -30.0, 12.0), (-43.0, -36.0, 10.0), (46.0, -28.0, 12.0), (52.0, -18.0, 10.5), (-54.0, -12.0, 11.0))):
    if PL.r(x, y) + 1.6 < PL.reach - 0.6:
        lathe(f'cypress{j}', M['otCypress'], [(0.0, 0.0), (1.5 * S, 0.4 * S), (1.6 * S, h * 0.3 * S), (1.0 * S, h * 0.75 * S), (0.0, h * S)],
              PL.p(x, y, ground(x, y)), segs=12, smooth=True)
for j, (x, y, h, rr) in enumerate(((-30.0, -48.0, 9.0, 3.6), (36.0, -42.0, 9.5, 3.8), (55.0, 6.0, 8.5, 3.2), (-55.0, 6.0, 8.5, 3.2))):
    if PL.r(x, y) + rr < PL.reach - 0.6:
        c = PL.p(x, y, ground(x, y))
        tree(f'pine{j}', c.x, c.y, h=h * S, r=rr * S, mat='otLeaf', z=c.z)
def seat_z(r):
    """The height of the seat row at radius r."""
    for r_start, z_start, rows in ((44.6, 19.5, 7), (31.2, 11.4, 14), (14.6, 1.6, 18)):
        if r >= r_start:
            return z_start + 0.42 * (min(int((r - r_start) / 0.8), rows - 1) + 1)
    return 0.0


SPOTS = [(-3.0, -4.0, 0.0), (4.0, -6.0, 0.0), (-6.0, 4.0, 1.4), (8.0, 8.0, 1.4), (-20.0, 6.0, 1.4)]
for r, a in ((16.2, 200.0), (20.2, 205.0), (24.2, 195.0), (33.6, 210.0), (37.6, 198.0), (46.2, 203.0), (18.6, 300.0), (26.0, 250.0)):
    SPOTS.append((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), seat_z(r)))
K.people(SPOTS, PL.people_scale(), seed=40)
K.build({'stone': M['otStone'], 'stone2': M['otStone2'], 'seat': M['otSeat'], 'stair': M['otStair'], 'marble': M['otMarble'],
         'dark': M['otDark'], 'timber': M['otTimber'], 'canopy': M['otCanopy'], 'floor': M['otFloor']})

# turned so the seats' far side and the stage wall's face are seen from high on the seats' south-east
R = Matrix.Rotation(math.radians(-77.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('orange-theatre')
