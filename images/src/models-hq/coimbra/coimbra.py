# The University of Coimbra in the high-quality look (hq.py), laid out in metres (the hill drawn lower
# than it is, the Paço das Escolas a little smaller): the Paço das Escolas on top of the Alta, its
# courtyard open to the south over the town behind a stone balustrade; the Via Latina's two storeys of
# paired columns along the old royal palace, its great stair rising to the frontispiece with its
# pediment, the royal arms and Wisdom on top; the baroque clock tower at the north-west corner, its corner
# pilasters, clock faces, open belfry with its bell, balustrade, pinnacles and stone cap; the Porta
# Férrea's stone frontispiece in the east wing, two kings in their niches; the Biblioteca Joanina's
# portal under the royal arms at the end of the west wing, whose outer wall drops down the hill; João III
# in bronze in the courtyard, students in black capes; the old town's white houses under orange roofs
# stepping down the slopes in rows along their lanes, gardens and trees between.
# Run: blender -b --factory-startup -P coimbra.py -- coimbra-1024.png 1024 coimbra.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1290)
S = 0.025
TURN = math.radians(-6.0)
RC = PLINTH_R * 0.995 / S
Z0 = 16.0                                             # the hilltop's paving above the turf
DROP = 3.2                                            # the plateau's retaining wall, outside
FALL = 38.0                                           # how far the slopes run out from the plateau
PX0, PX1, PY0, PY1 = -40.0, 40.0, -16.0, 40.0         # the plateau

M['whiteC'] = material('coimbraWhite', '#f4f0e7', 0.62, vary='#ebe5d8', vary_scale=30, bump=0.04, bump_scale=300)
M['cantaria'] = material('ancaStone', '#d6bd8a', 0.7, vary='#c7aa74', vary_scale=25, bump=0.1, bump_scale=200)
M['tilesC'] = banded(material('coimbraTiles', '#c9653d', 0.7, vary='#b5552f', vary_scale=40, bump=0.2, bump_scale=300), 'Z', 1 / (0.3 * S), 0.3)
M['patio'] = ashlar('patioEscolas', '#c2bba9', '#8a8272', '#b6ae9c', 2.0, 1.0, S, rough=0.8)
M['wallStone'] = masonry('altaWall', '#b5a58a', '#7f735f', scale=1 / (0.9 * S), rough=0.88, vary='#a8977b')
M['calcada'] = masonry('calcada', '#c3b9a5', '#8c8270', scale=1 / (0.5 * S), rough=0.85, vary='#b6ac98')
M['stepStone'] = material('stairStone', '#e2d6bb', 0.7, vary='#d4c6a8', vary_scale=30, bump=0.08, bump_scale=200)
M['patina'] = material('joaoPatina', '#5b5240', 0.42, vary='#4b4434', vary_scale=20, metallic=0.7)
M['recess'] = material('coimbraRecess', '#3a3631', 0.85)
M['dial'] = material('clockDial', '#f6f1e2', 0.5)
M['hands'] = material('clockHands', '#1e1c1a', 0.5)
M['cape'] = material('studentCape', '#1d1c1f', 0.8)
HOUSE_COLOURS = ['#f5f1e8', '#f2e8cf', '#e9c877', '#f4ece3', '#e3b49c', '#f6f3ec', '#e8dfc8', '#f1e3b8', '#d99c7e', '#f5f1e8']
HOUSE_MATS = [material(f'altaHouse{k}', c, 0.7, vary=c, vary_scale=30, bump=0.05, bump_scale=300) for k, c in enumerate(HOUSE_COLOURS)]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def cube(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def block(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    cube(bm, x0, x1, y0, y1, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def hip(name, mat, x0, x1, y0, y1, z, rise, over=0.5):
    return hip_roof(name, mat, (x0 + x1) / 2 * S, (y0 + y1) / 2 * S, G + z * S, (x1 - x0) * S, (y1 - y0) * S, rise * S, over * S)


def spec(x, y, z, w, h, normal, shape='rect'):
    return (x * S, y * S, G + z * S, w * S, h * S, normal, shape)


WIN, ARCH, DOOR = [], [], []


def win(x, y, z, w, h, normal, shape='rect', kind=WIN):
    kind.append(spec(x, y, z, w, h, normal, shape))


def facing(nx, ny):
    """The turn that points a thing's front (its -y) along (nx, ny)."""
    return math.atan2(nx, -ny)


# ------------------------------------------------------------------ the hill: the plateau of the Paço das Escolas, the slopes falling to the base's edge
def plateau_d(x, y):
    return math.hypot(max(PX0 - x, 0.0, x - PX1), max(PY0 - y, 0.0, y - PY1))


def height(x, y):
    d = plateau_d(x, y)
    if d <= 0.0:
        return Z0
    t = min(d / FALL, 1.0)
    h = Z0 - DROP * smooth(d / 0.45) - (Z0 - DROP) * (1.0 - (1.0 - t) ** 2) + 0.5 * math.sin(x / 6.3) * math.cos(y / 7.1) * smooth((d - 1.0) / 6.0) * (1.0 - t)
    return max(0.0, h * (1.0 - smooth((math.hypot(x, y) - (RC - 9.0)) / 8.0)))


LANE_RINGS = [1.7] + [11.25 + 9.5 * k for k in range(6)]          # the lanes between the rows of houses, by their distance out
LANES = [((-26.0, -16.5), (-36.0, -70.0)), ((30.0, -16.5), (41.0, -66.0)), ((-40.5, 6.0), (-70.0, -2.0)),
         ((40.5, 12.0), (70.0, 20.0)), ((-4.0, 40.5), (-6.0, 70.0))]   # the stepped streets down the hill


def seg_d(px, py, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy)))
    return math.hypot(px - ax - t * vx, py - ay - t * vy)


def on_lane(x, y):
    d = plateau_d(x, y)
    return any(abs(d - dl) < 1.25 for dl in LANE_RINGS) or any(seg_d(x, y, a, b) < 1.4 for a, b in LANES)


def garden(x, y):
    return math.sin(x * 0.11 + 0.7) * math.cos(y * 0.13 - 0.4) + 0.5 * math.sin(x * 0.29 + y * 0.23) > 0.95


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if plateau_d(xm, ym) <= 0.05:
        return 3
    if nz < 0.55:
        return 2
    if on_lane(xm, ym):
        return 1
    return 0


land = terrain('ground', lambda x, y: height(x / S, y / S) * S, [M['grass'], M['calcada'], M['rock'], M['patio']], pick, rings=230, segs=720)
BEFORE = set(bpy.data.objects)

block('patio', M['patio'], PX0 + 0.4, PX1 - 0.4, PY0 + 0.4, PY1 - 0.4, Z0 - 0.6, Z0 + 0.06)
# the plateau's retaining walls, a parapet on top; the courtyard's balustrade over the town
WALLS = bmesh.new()
cube(WALLS, PX0 - 0.45, -26.0, PY0 - 0.45, PY0 + 0.45, -1.0, Z0 + 0.9)
cube(WALLS, -26.0, 26.0, PY0 - 0.45, PY0 + 0.45, -1.0, Z0 + 0.08)
cube(WALLS, 26.0, PX1 + 0.45, PY0 - 0.45, PY0 + 0.45, -1.0, Z0 + 0.9)
cube(WALLS, PX1 - 0.45, PX1 + 0.45, PY0 - 0.45, PY1 + 0.45, -1.0, Z0 + 0.9)
cube(WALLS, PX0 - 0.45, PX1 + 0.45, PY1 - 0.45, PY1 + 0.45, -1.0, Z0 + 0.9)
cube(WALLS, PX0 - 0.45, PX0 + 0.45, PY0 - 0.45, -13.5, -1.0, Z0 + 0.9)
cube(WALLS, PX0 - 0.45, PX0 + 0.45, 21.5, PY1 + 0.45, -1.0, Z0 + 0.9)
finish('plateauWalls', WALLS, M['wallStone'], smooth_sides=False)


def balustrade(bm, a0, a1, c, z, along, h=1.0, step=0.42):
    """A balustrade along x (or along y) from a0 to a1, c across, standing on z: a plinth, balusters, a rail."""
    def bx(u0, u1, v0, v1, z0, z1):
        if along == 'x':
            cube(bm, u0, u1, v0, v1, z0, z1)
        else:
            cube(bm, v0, v1, u0, u1, z0, z1)
    bx(a0, a1, c - 0.3, c + 0.3, z, z + 0.18)
    bx(a0, a1, c - 0.32, c + 0.32, z + h - 0.16, z + h)
    n = max(1, int((a1 - a0) / step))
    for k in range(n):
        u = a0 + (a1 - a0) * (k + 0.5) / n
        x, y = (u, c) if along == 'x' else (c, u)
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.13 * S, radius2=0.08 * S, depth=(h - 0.34) * S,
                              matrix=Matrix.Translation(P(x, y, z + 0.18 + (h - 0.34) / 2)))


BAL = bmesh.new()
for k in range(13):                                                # the terrace's balustrade, pedestals between its runs
    x0 = -26.0 + 4.0 * k
    cube(BAL, x0 - 0.35, x0 + 0.35, PY0 - 0.35, PY0 + 0.35, Z0 + 0.08, Z0 + 1.25)
    if k < 12:
        balustrade(BAL, x0 + 0.35, x0 + 3.65, PY0, Z0 + 0.08, 'x')


def col_into(bm, x, y, z0, h, r):
    """A column: its shaft, a square base and a capital."""
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=14, radius1=r * S, radius2=r * 0.88 * S, depth=h * 0.88 * S,
                          matrix=Matrix.Translation(P(x, y, z0 + h * 0.5)))
    cube(bm, x - 1.3 * r, x + 1.3 * r, y - 1.3 * r, y + 1.3 * r, z0, z0 + h * 0.06)
    cube(bm, x - 1.45 * r, x + 1.45 * r, y - 1.45 * r, y + 1.45 * r, z0 + h * 0.94, z0 + h)


def urn(name, x, y, z, h=1.6, mat='cantaria'):
    prof = [(0.32, 0.0), (0.32, 0.12), (0.14, 0.2), (0.3, 0.45), (0.24, 0.66), (0.1, 0.75), (0.12, 0.86), (0.0, 1.0)]
    lathe(name, M[mat], [(r * h * S, v * h * S) for r, v in prof], P(x, y, z), segs=12, smooth=True)


def figure(name, mat, x, y, z, h, turn, arm=True):
    """A robed standing figure h tall on (x, y, z), its front turned by `turn`, one arm raised."""
    m = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(turn, 4, 'Z')
    prof = [(0.17, 0.0), (0.17, 0.04), (0.14, 0.25), (0.11, 0.5), (0.115, 0.64), (0.14, 0.73), (0.1, 0.79), (0.045, 0.81), (0.0, 0.815)]
    lathe(name, mat, [(r * h * S, v * h * S) for r, v in prof], (0, 0, 0), segs=16, smooth=True, sy=0.72, matrix=m)
    head = [(0.0, 0.0), (0.04, 0.005), (0.062, 0.04), (0.06, 0.08), (0.035, 0.115), (0.0, 0.125)]
    lathe(name + 'Head', mat, [(r * h * S, (v + 0.8) * h * S) for r, v in head], (0, 0, 0), segs=14, smooth=True, matrix=m)
    if arm:
        pts = [m @ Vector((u * h * S, v * h * S, w * h * S)) for u, v, w in ((0.12, -0.01, 0.72), (0.2, -0.08, 0.6), (0.22, -0.2, 0.68))]
        tube(name + 'Arm', mat, pts, 0.035 * h * S)
        tube(name + 'Staff', mat, [m @ Vector((0.22 * h * S, -0.2 * h * S, 0.45 * h * S)), m @ Vector((0.22 * h * S, -0.2 * h * S, 0.95 * h * S))], 0.016 * h * S)


def arms(name, cx, cy, cz, size, normal):
    """Portugal's royal arms on a wall facing `normal`: the red border with its gold castles, the white
    shield with the five blue escutcheons in a cross, the crown above."""
    n = Vector((normal[0], normal[1], 0.0))
    t = Vector((-n.y, n.x, 0.0))
    bms = {'red': bmesh.new(), 'white': bmesh.new(), 'blue': bmesh.new(), 'gold': bmesh.new()}

    def plate(key, outline, off, depth, du=0.0, dv=0.0):
        def at(u, v, o):
            return P(cx + t.x * (du + u) + n.x * o, cy + t.y * (du + u) + n.y * o, cz + dv + v)
        add_prism(bms[key], [bms[key].verts.new(at(u, v, off + depth)) for u, v in outline], [bms[key].verts.new(at(u, v, off)) for u, v in outline])

    def shield(scale):
        pts = [(-0.5, 0.55), (0.5, 0.55), (0.5, -0.05)] + [(0.5 * math.cos(k * math.pi / 8), -0.05 - 0.55 * math.sin(k * math.pi / 8)) for k in range(1, 8)] + [(-0.5, -0.05)]
        return [(u * size * scale, v * size * scale) for u, v in pts]

    def square(half):
        return [(-half, -half), (half, -half), (half, half), (-half, half)]

    plate('red', shield(1.0), 0.0, 0.2)
    plate('white', shield(0.74), 0.2, 0.08, dv=0.06 * size)
    for u, v in ((0.0, 0.22), (-0.17, 0.04), (0.0, 0.04), (0.17, 0.04), (0.0, -0.14)):
        plate('blue', square(0.065 * size), 0.28, 0.06, u * size, v * size)
    for u, v in ((-0.43, 0.45), (0.43, 0.45), (-0.44, 0.12), (0.44, 0.12), (-0.36, -0.3), (0.36, -0.3), (0.0, -0.53)):
        plate('gold', square(0.045 * size), 0.2, 0.06, u * size, v * size)
    plate('gold', [(-0.42 * size, 0.58 * size), (0.42 * size, 0.58 * size), (0.42 * size, 0.72 * size), (-0.42 * size, 0.72 * size)], 0.0, 0.3)
    for u in (-0.3, 0.0, 0.3):                                       # the crown's arches, its globe on top
        plate('gold', [(u * size - 0.05 * size, 0.72 * size), (u * size + 0.05 * size, 0.72 * size), (u * size * 0.6 + 0.03 * size, 0.92 * size), (u * size * 0.6 - 0.03 * size, 0.92 * size)], 0.05, 0.2)
    plate('gold', square(0.07 * size), 0.05, 0.22, 0.0, 0.98 * size)
    for key, bm in bms.items():
        finish(name + key.title(), bm, M[key], smooth_sides=False)


# ------------------------------------------------------------------ the old royal palace and the Via Latina along its front
VY, WY = 18.4, 22.0                                                # the colonnade's front, the palace's wall
PAIRS = (-17.6, -13.2, -8.8, 8.8, 13.2, 17.6)
block('palace', M['whiteC'], -28.0, 38.0, WY, 36.0, Z0 - 3.0, Z0 + 12.0)
block('palaceCornice', M['cantaria'], -28.0, 38.3, WY - 0.3, 36.3, Z0 + 11.5, Z0 + 12.1)
hip('palaceRoof', M['tilesC'], -28.0, 38.0, WY, 36.0, Z0 + 12.05, 4.5)
COLS, VIA, BAL2 = bmesh.new(), bmesh.new(), bmesh.new()
for xb in PAIRS:
    for dx in (-0.36, 0.36):
        col_into(COLS, xb + dx, VY + 0.5, Z0, 4.6, 0.28)
        col_into(COLS, xb + dx, VY + 0.5, Z0 + 5.3, 5.0, 0.26)
for s in (-1, 1):
    cube(VIA, s * 21.6, s * 22.8, VY, WY, Z0, Z0 + 10.3)          # the colonnade's end piers
cube(VIA, -22.8, 22.8, VY, WY, Z0 + 4.6, Z0 + 5.3)                 # the gallery's floor
cube(VIA, -22.9, 22.9, VY - 0.2, WY, Z0 + 10.3, Z0 + 11.2)          # the entablature
OBST = sorted([(-22.8, -21.6), (21.6, 22.8), (-6.6, 6.6)] + [(xb - 0.7, xb + 0.7) for xb in PAIRS])
for (a0, a1), (b0, b1) in zip(OBST, OBST[1:]):
    balustrade(BAL2, a1, b0, VY + 0.3, Z0 + 5.3, 'x', h=0.95)
for a0, a1 in ((-22.9, -7.2), (7.2, 22.9)):
    balustrade(BAL2, a0, a1, VY + 0.1, Z0 + 11.2, 'x')
for k, x in enumerate((-19.8, -15.4, -11.0, 11.0, 15.4, 19.8)):     # the palace's doors under the colonnade, its windows on the gallery
    win(x, WY, Z0, 1.6, 3.2, (0, -1), 'round', DOOR)
    win(x, WY, Z0 + 5.6, 1.4, 3.0, (0, -1))
for x in (-25.3, 24.3):
    win(x, WY, Z0 + 1.4, 1.3, 2.4, (0, -1))
    win(x, WY, Z0 + 6.3, 1.3, 2.6, (0, -1))
for y in (32.0, 34.5):
    win(-28.0, y, Z0 + 2.0, 1.1, 2.0, (-1, 0))
    win(-28.0, y, Z0 + 7.0, 1.1, 2.2, (-1, 0))
# the great stair up to the gallery, its cheek walls and pedestals with urns
SY0, SY1, STEPS = 9.6, VY, 18
STAIR, CHEEK = bmesh.new(), bmesh.new()
for i in range(STEPS):
    cube(STAIR, -4.5, 4.5, SY0 + (SY1 - SY0) * i / STEPS, SY1 + 1.0, Z0 - 0.2, Z0 + 5.3 * (i + 1) / STEPS)
for x0, x1 in ((-6.6, -4.5), (4.5, 6.6)):
    outline = [(SY0, Z0 - 0.2), (SY1 + 1.0, Z0 - 0.2), (SY1 + 1.0, Z0 + 6.3), (SY0, Z0 + 1.2)]
    add_prism(CHEEK, [CHEEK.verts.new(P(x0, y, z)) for y, z in outline], [CHEEK.verts.new(P(x1, y, z)) for y, z in outline])
    cube(CHEEK, x0, x1, SY0 - 0.9, SY0 + 0.5, Z0 - 0.2, Z0 + 2.0)
    urn(f'stairUrn{x0}', (x0 + x1) / 2, SY0 - 0.2, Z0 + 2.0)
cube(CHEEK, -6.6, 6.6, SY1 + 1.0, WY, Z0 - 0.2, Z0 + 5.3)          # the landing over the colonnade's middle
finish('stairSteps', STAIR, M['stepStone'], smooth_sides=False)
finish('stairCheeks', CHEEK, M['cantaria'], smooth_sides=False)
# the frontispiece over the stair: columns, the entablature, the pediment with the royal arms and Wisdom
FY = SY1 + 1.0
block('frontispiece', M['whiteC'], -6.6, 6.6, FY, WY, Z0 + 5.3, Z0 + 10.4)
win(0.0, FY, Z0 + 5.3, 2.6, 4.3, (0, -1), 'round', DOOR)
for s in (-1, 1):
    win(s * 3.9, FY, Z0 + 6.4, 1.0, 2.6, (0, -1), 'round')
for x in (-5.6, -2.2, 2.2, 5.6):
    col_into(COLS, x, FY - 0.4, Z0 + 5.3, 5.1, 0.34)
block('frontEntablature', M['cantaria'], -7.0, 7.0, FY - 0.9, WY, Z0 + 10.4, Z0 + 11.4)
PED = bmesh.new()
add_prism(PED, [PED.verts.new(P(x, FY - 0.5, z)) for x, z in ((-6.6, Z0 + 11.4), (6.6, Z0 + 11.4), (0.0, Z0 + 14.6))],
          [PED.verts.new(P(x, WY + 1.0, z)) for x, z in ((-6.6, Z0 + 11.4), (6.6, Z0 + 11.4), (0.0, Z0 + 14.6))])
finish('pediment', PED, M['whiteC'], smooth_sides=False)
for s in (-1, 1):
    bar(f'pedimentCornice{s}', M['cantaria'], P(s * 7.3, FY - 0.75, Z0 + 11.4), P(0.0, FY - 0.75, Z0 + 14.95), 0.6 * S)
    urn(f'pedimentUrn{s}', s * 6.5, FY - 0.3, Z0 + 11.4, 1.5)
arms('viaArms', 0.0, FY - 0.5, Z0 + 12.4, 1.7, (0, -1))
block('wisdomPlinth', M['cantaria'], -0.7, 0.7, FY - 0.6, FY + 0.8, Z0 + 14.3, Z0 + 15.0)
figure('wisdom', M['whiteStone'], 0.0, FY + 0.1, Z0 + 15.0, 2.6, 0.0)
finish('viaLatina', VIA, M['cantaria'], smooth_sides=False)
finish('columns', COLS, M['cantaria'], smooth_sides=False)
finish('viaBalustrades', BAL2, M['whiteC'], smooth_sides=False)

# ------------------------------------------------------------------ the clock tower at the north-west corner
TX0, TX1, TY0, TY1 = -36.0, -28.0, WY, WY + 8.0
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
TB = Z0 + 23.0                                        # the shaft's top, under the clock
TWS = bmesh.new()
block('tower', M['whiteC'], TX0, TX1, TY0, TY1, Z0 - 3.0, TB)
for cx in (TX0, TX1):
    for cy in (TY0, TY1):
        cube(TWS, cx - 0.5, cx + 0.5, cy - 0.5, cy + 0.5, Z0 - 3.0, TB)
for z in (Z0 + 12.6, TB):
    cube(TWS, TX0 - 0.6, TX1 + 0.6, TY0 - 0.6, TY1 + 0.6, z, z + 0.7)
block('towerClockStage', M['whiteC'], TX0 + 0.3, TX1 - 0.3, TY0 + 0.3, TY1 - 0.3, TB + 0.7, TB + 5.4)
for cx in (TX0 + 0.3, TX1 - 0.3):
    for cy in (TY0 + 0.3, TY1 - 0.3):
        cube(TWS, cx - 0.45, cx + 0.45, cy - 0.45, cy + 0.45, TB + 0.7, TB + 5.4)
cube(TWS, TX0 - 0.3, TX1 + 0.3, TY0 - 0.3, TY1 + 0.3, TB + 5.4, TB + 6.1)
# the open belfry: corner piers, the arches above them, its bell
BX0, BX1, BY0, BY1 = TX0 + 0.6, TX1 - 0.6, TY0 + 0.6, TY1 - 0.6
for cx, ux in ((BX0, 1), (BX1, -1)):
    for cy, uy in ((BY0, 1), (BY1, -1)):
        cube(TWS, min(cx, cx + ux * 1.7), max(cx, cx + ux * 1.7), min(cy, cy + uy * 1.7), max(cy, cy + uy * 1.7), TB + 6.1, TB + 8.6)
arcade_path('belfryArches', M['whiteC'], [(x * S, y * S) for x, y in ((BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1), (BX0, BY0))], 0.9 * S, G + (TB + 8.6) * S, 2.0 * S, 1.7 * S,
            inward=True, closed_center=(TCX * S, TCY * S))
cube(TWS, TX0 + 0.1, TX1 - 0.1, TY0 + 0.1, TY1 - 0.1, TB + 10.6, TB + 11.3)
lathe('bell', M['bronze'], [(r * S, z * S) for r, z in ((0.0, -0.05), (0.95, 0.0), (0.85, 0.15), (0.62, 0.5), (0.55, 0.95), (0.42, 1.25), (0.0, 1.38))], P(TCX, TCY, TB + 6.9),
      segs=24, smooth=True)
bar('bellBeam', M['wood'], P(BX0 + 0.5, TCY, TB + 8.6), P(BX1 - 0.5, TCY, TB + 8.6), 0.3 * S)
TBAL = bmesh.new()
for c in (TY0 + 0.45, TY1 - 0.45):
    balustrade(TBAL, TX0 + 0.8, TX1 - 0.8, c, TB + 11.3, 'x')
for c in (TX0 + 0.45, TX1 - 0.45):
    balustrade(TBAL, TY0 + 0.8, TY1 - 0.8, c, TB + 11.3, 'y')
finish('towerBalustrade', TBAL, M['whiteC'], smooth_sides=False)
for cx in (TX0 + 0.45, TX1 - 0.45):
    for cy in (TY0 + 0.45, TY1 - 0.45):
        lathe(f'pinnacle{cx}{cy}', M['cantaria'], [(r * S, z * S) for r, z in ((0.4, 0.0), (0.4, 0.35), (0.25, 0.45), (0.3, 0.85), (0.2, 1.25), (0.09, 1.95), (0.0, 2.25))],
              P(cx, cy, TB + 11.3), segs=8)
cap = [(3.0, 0.0), (3.0, 0.4), (2.75, 1.0), (2.1, 1.9), (1.2, 2.7), (0.55, 3.1), (0.55, 3.5), (0.0, 3.6)]
lathe('towerCap', M['cantaria'], [(r * math.sqrt(2) * S, z * S) for r, z in cap], (0, 0, 0), segs=4,
      matrix=Matrix.Translation(P(TCX, TCY, TB + 11.3)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
lathe('towerBall', M['cantaria'], [(r * S, z * S) for r, z in ((0.0, 0.0), (0.35, 0.08), (0.48, 0.45), (0.35, 0.82), (0.0, 0.9))], P(TCX, TCY, TB + 14.9), segs=16, smooth=True)
bar('towerRod', M['iron'], P(TCX, TCY, TB + 15.7), P(TCX, TCY, TB + 17.6), 0.14 * S)
bar('towerVane', M['iron'], P(TCX - 0.7, TCY, TB + 17.0), P(TCX + 0.7, TCY, TB + 17.0), 0.12 * S)
finish('towerStone', TWS, M['cantaria'], smooth_sides=False)
win(TCX, TY0, Z0 + 14.3, 1.0, 2.2, (0, -1), 'round')
win(TCX, TY0, Z0 + 18.8, 1.0, 2.2, (0, -1), 'round')
win(TX0, TCY, Z0, 1.6, 3.0, (-1, 0), 'round', DOOR)
for z in (Z0 + 5.5, Z0 + 10.0, Z0 + 14.3, Z0 + 18.8):
    win(TX0, TCY, z, 1.0, 2.2, (-1, 0), 'round')


def clock(name, cx, cy, cz, normal, hour, minute):
    """A clock face on a wall facing `normal`: its stone rim, the dial, the hour marks and two hands."""
    nx, ny = normal
    rot = Matrix.Rotation(math.pi / 2, 4, 'X') if ny < 0 else Matrix.Rotation(-math.pi / 2, 4, 'Y')
    m = Matrix.Translation(P(cx, cy, cz)) @ rot
    cylinder(name + 'Rim', M['cantaria'], 1.8 * S, 0.25 * S, (0, 0, 0), segs=32, matrix=m)
    cylinder(name + 'Dial', M['dial'], 1.5 * S, 0.35 * S, (0, 0, 0), segs=32, matrix=m)
    tx, ty = -ny, nx
    marks = bmesh.new()
    for k in range(12):
        a = 2 * math.pi * k / 12
        u, v = 1.22 * math.sin(a), 1.22 * math.cos(a)
        bmesh.ops.create_cube(marks, size=1.0, matrix=Matrix.Translation(P(cx + tx * u + nx * 0.36, cy + ty * u + ny * 0.36, cz + v)) @ Matrix.Diagonal((0.2 * S, 0.2 * S, 0.2 * S, 1)))
    finish(name + 'Marks', marks, M['hands'], smooth_sides=False)
    for k, (a, r) in enumerate(((2 * math.pi * hour / 12, 0.75), (2 * math.pi * minute / 60, 1.15))):
        bar(f'{name}Hand{k}', M['hands'], P(cx + nx * 0.4, cy + ny * 0.4, cz), P(cx + tx * r * math.sin(a) + nx * 0.4, cy + ty * r * math.sin(a) + ny * 0.4, cz + r * math.cos(a)), 0.14 * S)


clock('clockSouth', TCX, TY0 + 0.3, TB + 3.0, (0, -1), 10.2, 10)
clock('clockWest', TX0 + 0.3, TCY, TB + 3.0, (-1, 0), 10.2, 10)

# ------------------------------------------------------------------ the west wing: the Biblioteca Joanina at its south end, the Chapel of São Miguel, its outer wall down the hill
block('joanina', M['whiteC'], PX0, -28.0, -14.0, -2.0, -1.0, Z0 + 14.0)
block('chapelWing', M['whiteC'], PX0, -28.0, -2.0, WY, -1.0, Z0 + 12.0)
block('westPlinth', M['wallStone'], PX0 - 0.25, -28.0, -14.25, WY, -1.0, Z0 + 0.6)
block('joaninaCornice', M['cantaria'], PX0 - 0.3, -27.7, -14.3, -2.0, Z0 + 13.5, Z0 + 14.1)
block('chapelCornice', M['cantaria'], PX0 - 0.3, -27.7, -2.0, WY, Z0 + 11.5, Z0 + 12.1)
hip('joaninaRoof', M['tilesC'], PX0, -28.0, -14.0, -2.0, Z0 + 14.05, 4.2)
hip('chapelRoof', M['tilesC'], PX0, -28.0, -2.0, WY, Z0 + 12.05, 4.0)
WST = bmesh.new()
for y in (-8.0, -2.0, 5.0, 11.0, 17.0):                            # buttresses on the outer wall
    cube(WST, PX0 - 1.0, PX0, y - 0.55, y + 0.55, -1.0, Z0 + 9.5)
    cube(WST, PX0 - 1.15, PX0, y - 0.65, y + 0.65, Z0 + 9.5, Z0 + 10.0)
for x, y, top in ((PX0, -14.0, Z0 + 13.5), (-28.0, -14.0, Z0 + 13.5), (26.0, -12.0, Z0 + 10.5)):
    cube(WST, x - 0.4, x + 0.4, y - 0.4, y + 0.4, Z0 + 0.6, top)
for y in (-11.0, -5.0):
    win(PX0, y, Z0 + 1.4, 1.4, 3.0, (-1, 0))
    win(PX0, y, Z0 + 7.6, 1.4, 3.6, (-1, 0), 'round')
for y in (2.0, 8.0, 14.0, 19.5):
    win(PX0, y, Z0 + 1.6, 1.0, 1.8, (-1, 0))
    win(PX0, y, Z0 + 6.0, 1.2, 2.8, (-1, 0), 'round')
# the Joanina's portal: columns on pedestals, the entablature, the royal arms crowned above the door
JX = -34.0
block('joaninaPortal', M['cantaria'], JX - 3.0, JX + 3.0, -14.5, -14.0, Z0, Z0 + 11.0)
win(JX, -14.5, Z0, 2.4, 4.4, (0, -1), 'round', DOOR)
JCOLS = bmesh.new()
for s in (-1, 1):
    cube(JCOLS, JX + s * 2.0 - 0.5, JX + s * 2.0 + 0.5, -15.3, -14.5, Z0, Z0 + 0.9)
    col_into(JCOLS, JX + s * 2.0, -14.9, Z0 + 0.9, 6.0, 0.34)
cube(JCOLS, JX - 3.2, JX + 3.2, -15.5, -14.0, Z0 + 6.9, Z0 + 7.7)
finish('joaninaColumns', JCOLS, M['cantaria'], smooth_sides=False)
arms('joaninaArms', JX, -14.5, Z0 + 8.9, 2.0, (0, -1))
for x in (-38.6, -29.4):
    win(x, -14.0, Z0 + 1.5, 1.2, 2.6, (0, -1))
    win(x, -14.0, Z0 + 7.5, 1.2, 3.0, (0, -1), 'round')
finish('westStone', WST, M['cantaria'], smooth_sides=False)

# ------------------------------------------------------------------ the east wing and the Porta Férrea's frontispiece facing the courtyard
EX = 26.0
block('eastWing', M['whiteC'], EX, 38.0, -12.0, WY, Z0 - 4.0, Z0 + 11.0)
block('eastCornice', M['cantaria'], EX - 0.3, 38.3, -12.3, WY, Z0 + 10.5, Z0 + 11.1)
hip('eastRoof', M['tilesC'], EX, 38.0, -12.0, WY, Z0 + 11.05, 3.8)
for y in (-9.0, -5.0, -1.4, 13.2, 17.0, 20.4):
    win(EX, y, Z0 + 1.2, 1.2, 2.2, (-1, 0))
    win(EX, y, Z0 + 6.0, 1.2, 2.6, (-1, 0))
for x in (29.0, 32.0, 35.0):
    win(x, -12.0, Z0 + 1.2, 1.2, 2.2, (0, -1))
    win(x, -12.0, Z0 + 6.0, 1.2, 2.6, (0, -1))
PF = bmesh.new()
cube(PF, EX - 1.1, EX + 0.1, 1.0, 11.0, Z0, Z0 + 12.0)                # the frontispiece's body
for y0, y1 in ((1.0, 1.5), (3.5, 4.0), (8.0, 8.5), (10.5, 11.0)):     # its pilasters, below and above the entablature
    cube(PF, EX - 1.5, EX - 1.1, y0, y1, Z0, Z0 + 7.0)
    cube(PF, EX - 1.5, EX - 1.1, y0, y1, Z0 + 7.8, Z0 + 12.0)
cube(PF, EX - 1.7, EX + 0.1, 0.7, 11.3, Z0 + 7.0, Z0 + 7.8)
cube(PF, EX - 1.8, EX + 0.1, 0.5, 11.5, Z0 + 12.0, Z0 + 12.7)
for y in (2.5, 9.5):                                                  # ledges in the niches
    cube(PF, EX - 1.6, EX - 1.1, y - 0.6, y + 0.6, Z0 + 7.8, Z0 + 8.1)
add_prism(PF, [PF.verts.new(P(EX - 1.3, y, z)) for y, z in ((1.0, Z0 + 12.7), (11.0, Z0 + 12.7), (6.0, Z0 + 15.2))],
          [PF.verts.new(P(EX + 0.1, y, z)) for y, z in ((1.0, Z0 + 12.7), (11.0, Z0 + 12.7), (6.0, Z0 + 15.2))])
finish('portaFerrea', PF, M['cantaria'], smooth_sides=False)
for s, y in ((-1, 0.6), (1, 11.4)):
    bar(f'portaCornice{s}', M['cantaria'], P(EX - 1.5, y, Z0 + 12.65), P(EX - 1.5, 6.0, Z0 + 15.55), 0.55 * S)
win(EX - 1.1, 6.0, Z0, 3.6, 6.0, (-1, 0), 'round', ARCH)
for y in (2.5, 9.5):
    win(EX - 1.1, y, Z0 + 8.1, 1.3, 3.2, (-1, 0), 'round', ARCH)
    figure(f'king{y}', M['whiteStone'], EX - 1.45, y, Z0 + 8.1, 2.4, facing(-1, 0))
arms('portaArms', EX - 1.1, 6.0, Z0 + 9.6, 2.4, (-1, 0))
figure('sapientia', M['whiteStone'], EX - 0.6, 6.0, Z0 + 15.0, 2.5, facing(-1, 0))

# ------------------------------------------------------------------ chimneys on the university's roofs
UCH = bmesh.new()
for x, y, z0, top in ((-18.0, 26.5, Z0 + 12.0, Z0 + 17.6), (14.0, 26.5, Z0 + 12.0, Z0 + 17.6), (-4.0, 31.5, Z0 + 12.0, Z0 + 17.8), (27.0, 31.5, Z0 + 12.0, Z0 + 17.8),
                      (-37.0, 6.0, Z0 + 12.0, Z0 + 16.4), (-37.0, 16.0, Z0 + 12.0, Z0 + 16.4), (-37.0, -9.0, Z0 + 14.0, Z0 + 18.6),
                      (29.5, -6.0, Z0 + 11.0, Z0 + 15.2), (29.5, 16.0, Z0 + 11.0, Z0 + 15.2)):
    cube(UCH, x - 0.55, x + 0.55, y - 0.55, y + 0.55, z0, top)
    cube(UCH, x - 0.75, x + 0.75, y - 0.75, y + 0.75, top, top + 0.25)
finish('universityChimneys', UCH, M['whiteC'], smooth_sides=False)

# ------------------------------------------------------------------ a small college behind the tower, on the plateau's edge
block('college', M['whiteC'], PX0, -36.4, 30.4, PY1 - 0.4, -1.0, Z0 + 8.0)
hip('collegeRoof', M['tilesC'], PX0, -36.4, 30.4, PY1 - 0.4, Z0 + 8.0, 2.6)
for y in (32.5, 35.2, 37.8):
    win(PX0, y, Z0 + 1.4, 1.1, 2.0, (-1, 0))
    win(PX0, y, Z0 + 5.0, 1.1, 2.0, (-1, 0))
win(-38.2, 30.4, Z0, 1.3, 2.6, (0, -1), 'round', DOOR)
win(-38.2, 30.4, Z0 + 4.6, 1.1, 2.0, (0, -1))

# ------------------------------------------------------------------ João III in bronze in the courtyard
SX, SY = 4.0, -8.0
block('joaoStep', M['cantaria'], SX - 1.3, SX + 1.3, SY - 1.3, SY + 1.3, Z0, Z0 + 0.5)
block('joaoPedestal', M['cantaria'], SX - 0.9, SX + 0.9, SY - 0.9, SY + 0.9, Z0 + 0.5, Z0 + 3.0)
block('joaoCornice', M['cantaria'], SX - 1.05, SX + 1.05, SY - 1.05, SY + 1.05, Z0 + 3.0, Z0 + 3.3)
figure('joaoIII', M['patina'], SX, SY, Z0 + 3.3, 3.0, 0.0)

# ------------------------------------------------------------------ the old town: rows of houses along the slopes, their fronts downhill
def ring_at(d, s):
    """The point s along the plateau's outline pushed out by d, and the outward normal there."""
    pieces = [('line', (PX0, PY0 - d), (PX1, PY0 - d), (0.0, -1.0)), ('arc', (PX1, PY0), -0.5 * math.pi),
              ('line', (PX1 + d, PY0), (PX1 + d, PY1), (1.0, 0.0)), ('arc', (PX1, PY1), 0.0),
              ('line', (PX1, PY1 + d), (PX0, PY1 + d), (0.0, 1.0)), ('arc', (PX0, PY1), 0.5 * math.pi),
              ('line', (PX0 - d, PY1), (PX0 - d, PY0), (-1.0, 0.0)), ('arc', (PX0, PY0), math.pi)]
    for piece in pieces:
        if piece[0] == 'line':
            _, a, b, n = piece
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            if s <= length:
                t = s / length
                return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, n[0], n[1]
        else:
            _, c, a0 = piece
            length = 0.5 * math.pi * d
            if s <= length:
                a = a0 + s / d
                return c[0] + d * math.cos(a), c[1] + d * math.sin(a), math.cos(a), math.sin(a)
        s -= length
    raise ValueError('past the end of the ring')


HOUSE_BMS = [bmesh.new() for _ in HOUSE_MATS]
ROOFS, CHIMNEYS = bmesh.new(), bmesh.new()
HWIN, HDOOR, TREES, HOUSE_SPOTS = [], [], [], []


def house(k, x, y, nx, ny, w, depth, storeys, cap):
    """A house w wide along its row, its front downhill: walls down to the lowest ground, a hipped roof,
    windows a storey on its front and sides, a door. False when it has no room under `cap`."""
    a = facing(nx, ny)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v):
        return x + u * ca - v * sa, y + u * sa + v * ca

    ground = [height(*at(u, v)) for u in (-w / 2, w / 2) for v in (-depth / 2, depth / 2)]
    z0 = min(ground) - 0.8
    zt = min(height(*at(0.0, depth / 2)) + 3.1 * storeys + 0.3, cap)
    if zt - max(ground) < 2.6:
        return False
    HOUSE_SPOTS.append((x, y, math.hypot(w, depth) / 2))
    bmesh.ops.create_cube(HOUSE_BMS[k % len(HOUSE_BMS)], size=1.0,
                          matrix=Matrix.Translation(P(x, y, (z0 + zt) / 2)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((w * S, depth * S, (zt - z0) * S, 1)))
    o, rise, ridge = 0.4, depth * 0.3, max(0.15, (w - depth) / 2)
    base = [ROOFS.verts.new(P(*at(u, v), zt - 0.1)) for u, v in ((-w / 2 - o, -depth / 2 - o), (w / 2 + o, -depth / 2 - o), (w / 2 + o, depth / 2 + o), (-w / 2 - o, depth / 2 + o))]
    top = [ROOFS.verts.new(P(*at(u, v), zt + rise)) for u, v in ((-ridge, -0.06), (ridge, -0.06), (ridge, 0.06), (-ridge, 0.06))]
    add_prism(ROOFS, base, top)
    if k % 3 == 0:
        cx, cy = at(ridge * 0.6, depth * 0.18)
        bmesh.ops.create_cube(CHIMNEYS, size=1.0, matrix=Matrix.Translation(P(cx, cy, zt + rise * 0.5 + 0.7)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.7 * S, 0.7 * S, (rise + 1.4) * S, 1)))
        bmesh.ops.create_cube(CHIMNEYS, size=1.0, matrix=Matrix.Translation(P(cx, cy, zt + rise + 1.45)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.95 * S, 0.95 * S, 0.15 * S, 1)))
    front = height(*at(0.0, -depth / 2))
    cols = max(1, int(w / 2.5))
    f = 0
    while front + 0.9 + 3.1 * f + 1.6 < zt - 0.3:
        for j in range(cols):
            px, py = at(-w / 2 + w * (j + 0.5) / cols, -depth / 2)
            if f == 0 and j == cols // 2:
                HDOOR.append(spec(px, py, front, 1.1, 2.3, (nx, ny)))
            else:
                HWIN.append(spec(px, py, front + 0.9 + 3.1 * f, 1.0, 1.5, (nx, ny)))
        f += 1
    for side in (-1, 1):
        px, py = at(side * w / 2, 0.0)
        zz = height(px, py) + 1.0
        while zz + 1.5 < zt - 0.3:
            HWIN.append(spec(px, py, zz, 0.9, 1.4, (side * ca, side * sa)))
            zz += 3.1
    return True


count = 0
for row in range(6):
    dc = 6.5 + 9.5 * row
    total = 2 * (PX1 - PX0 + PY1 - PY0) + 2 * math.pi * dc
    cap = Z0 - 0.8 if row == 0 else Z0 + 30.0
    s = rng.uniform(0.0, 3.0)
    while s < total - 6.0:
        w = rng.uniform(5.5, 10.0)
        depth = rng.uniform(6.2, 7.4)
        x, y, nx, ny = ring_at(dc + rng.uniform(-0.5, 0.5) + (7.0 - depth) / 2, s + w / 2)
        s += w + rng.uniform(0.3, 1.6)
        a = facing(nx, ny)
        corners = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u in (-w / 2, w / 2) for v in (-depth / 2, depth / 2)]
        if max(math.hypot(cx, cy) for cx, cy in corners) > RC - 1.5 or any(seg_d(x, y, p, q) < 1.6 + w / 2 for p, q in LANES):
            continue
        if garden(x, y):
            TREES.append((x, y))
            continue
        if house(count, x, y, nx, ny, w, depth, rng.choice((1, 2, 2, 3, 3, 3, 4)), cap):
            count += 1
for k, bm in enumerate(HOUSE_BMS):
    finish(f'houses{k}', bm, HOUSE_MATS[k], smooth_sides=False)
finish('houseRoofs', ROOFS, M['tilesC'], smooth_sides=False)
finish('chimneys', CHIMNEYS, M['whiteC'], smooth_sides=False)
glazed('houseWindows', HWIN, M['cantaria'], depth=0.1 * S)
glazed('houseDoors', HDOOR, M['cantaria'], glass=M['door'], depth=0.12 * S, bars=False)

# ------------------------------------------------------------------ trees in the gardens, and on the slopes the town leaves to them
for _ in range(6000):
    if len(TREES) >= 48:
        break
    x, y = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if (math.hypot(x, y) > RC - 4.8 or plateau_d(x, y) < 12.0 or on_lane(x, y) or any(math.hypot(x - hx, y - hy) < hr + 2.5 for hx, hy, hr in HOUSE_SPOTS)
            or any(math.hypot(x - tx, y - ty) < 5.0 for tx, ty in TREES)):
        continue
    TREES.append((x, y))
for k, (x, y) in enumerate(TREES):
    z = height(x, y)
    tree(f'gardenTree{k}', x * S, y * S, h=rng.uniform(5.5, 8.0) * S, r=rng.uniform(2.4, 3.2) * S, mat=('leaf', 'leafDark')[k % 2], z=G + (z - 0.3) * S)

# ------------------------------------------------------------------ windows, doors and the dark of the arches
glazed('windows', WIN, M['cantaria'], depth=0.12 * S)
glazed('doors', DOOR, M['cantaria'], glass=M['door'], depth=0.14 * S, bars=False)
windows('arches', M['recess'], ARCH, depth=0.12 * S)

# ------------------------------------------------------------------ people: students in their capes in the courtyard and on the stair, people in the lanes
SPOTS = [(-16.0, -6.0), (-13.5, -4.5), (-9.0, 2.0), (-18.0, 8.0), (10.0, -2.0), (12.5, 4.0), (16.0, -10.0), (-4.0, -12.0), (-1.0, 6.5), (19.0, 10.0),
         (-21.0, -12.0), (8.0, -13.0)]
for k, (x, y) in enumerate(SPOTS):
    shirt = 'cape' if k % 3 != 2 else ('red', 'blue', 'yellow', 'green')[k % 4]
    person(f'student{k}', x * S, y * S, rng.random() * 6, shirt, scale=0.5, z=G + (Z0 + 0.06) * S)
for k, i in enumerate((4, 9, 13)):
    y = SY0 + (SY1 + 1.0 - SY0) * (i + 0.5) / STEPS
    person(f'onStair{k}', (-2.0 + 1.8 * k) * S, y * S, math.pi, ('cape', 'cape', 'denim')[k], scale=0.5, z=G + (Z0 + 5.3 * (i + 1) / STEPS) * S)
for k in range(12):
    d = LANE_RINGS[1 + k % 4]
    x, y, _, _ = ring_at(d, rng.uniform(0.0, 2 * (PX1 - PX0 + PY1 - PY0)))
    if math.hypot(x, y) < RC - 5.0:
        person(f'walker{k}', x * S, y * S, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], scale=0.5, z=G + (height(x, y) + 0.02) * S)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('coimbra')
