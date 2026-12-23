# Trinidad, Cuba, in the high-quality look (hq.py, parts.py), laid out in metres: the Plaza Mayor. In the
# middle its four railed gardens under royal palms, white iron railings round them, flowering shrubs, urns on
# their pedestals, benches and lamps, and the two bronze greyhounds on their plinths by the church steps;
# round it the cobbled streets. Across the top the Iglesia Parroquial de la Santísima Trinidad, its pale front
# with pilasters, three doors and a curved gable, red-tiled roofs over its naves; down the left side the
# Palacio Brunet with its long wooden balcony; behind, the yellow bell tower of San Francisco rising over the
# roofs; at the near corner the Palacio Cantero and its lookout tower. Every side lined with pastel colonial
# houses, their tall windows behind turned wooden grilles (rejas), panelled doors, cornices and textured red
# tile roofs. People about, a horse and cart, and vintage cars.
# Run: blender -b --factory-startup -P trinidad-cuba.py -- trinidad-cuba-1024.png 1024 trinidad-cuba.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1514)
PL = Plan(0.037, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


TH = math.radians(25.0)
CT, SN = math.cos(TH), math.sin(TH)
S0, D0 = 0.0, -3.0


def P2(u, v):
    """The plan's frame (u along the church's front, v back towards it) to the tile, in metres."""
    return xy(S0 + u * CT + v * SN, D0 - u * SN + v * CT)


def N2(nu, nv):
    return xy(nu * CT + nv * SN, -nu * SN + nv * CT)


def local(x, y):
    s, d = x * 0.848 - y * 0.53, x * 0.53 + y * 0.848
    ds, dd = s - S0, d - D0
    return ds * CT - dd * SN, ds * SN + dd * CT


def inside(u, v, margin=2.0):
    return math.hypot(*P2(u, v)) < PL.reach - margin


# ------------------------------------------------------------------ materials
M['trCobble'] = rubble('trCobble', '#958b7c', '#6d655a', 0.32, 0.24, S, vary='#857b6d')
M['trPave'] = material('trPave', '#c9a27a', 0.9, vary='#ba936c', vary_scale=1.0 / (0.8 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['trGrass'] = material('trGrass', '#6f9a42', 0.9, vary='#5f8a38', vary_scale=1.0 / (1.5 * S), bump=0.6, bump_scale=1.0 / (0.08 * S))
M['trCut'] = material('trCut', '#8f7658', 0.95, vary='#80684d', vary_scale=1.0 / (1.0 * S))
M['trTrim'] = material('trTrim', '#f3efe4', 0.8, vary='#e8e2d4', vary_scale=1.0 / (1.5 * S))
M['trPlinth'] = material('trPlinth', '#9a9286', 0.85, vary='#8c8478', vary_scale=1.0 / (0.6 * S))
M['trWood'] = material('trWood', '#6b4a2f', 0.75, vary='#5b3d25', vary_scale=1.0 / (0.3 * S))
M['trDoor'] = material('trDoor', '#5c3d26', 0.7, vary='#4d3220', vary_scale=1.0 / (0.25 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
M['trDark'] = material('trDark', '#2f2b28', 0.9)
M['trGlass'] = material('trGlass', '#3a3f43', 0.4)
M['trTile'] = material('trTile', '#b5603a', 0.85, vary='#9e5232', vary_scale=1.0 / (1.2 * S), bump=0.5, bump_scale=1.0 / (0.12 * S))
M['trTile2'] = material('trTile2', '#a8583a', 0.85, vary='#c06c44', vary_scale=1.0 / (0.9 * S), bump=0.5, bump_scale=1.0 / (0.12 * S))
M['trChurch'] = material('trChurch', '#ede3c8', 0.85, vary='#e3d8bb', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.2 * S))
M['trTower'] = material('trTower', '#e8c24a', 0.8, vary='#ddb540', vary_scale=1.0 / (2.0 * S), bump=0.1, bump_scale=1.0 / (0.2 * S))
M['trRail'] = material('trRail', '#f2f2ee', 0.5, metallic=0.3)
M['trIron'] = material('trIron', '#2c2c2a', 0.5, metallic=0.6)
M['trLampGlass'] = material('trLampGlass', '#f1e8c8', 0.4)
M['trBronze'] = material('trBronze', '#5e4a32', 0.4, vary='#6e5a3c', vary_scale=1.0 / (0.3 * S), metallic=0.8)
M['trUrn'] = material('trUrn', '#b0683e', 0.6)
M['trPalm'] = material('trPalm', '#b9b3a7', 0.8, vary='#aaa498', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.1 * S))
M['trShaft'] = material('trShaft', '#6f9a3c', 0.6)
M['trFrond'] = material('trFrond', '#4e8a34', 0.75, vary='#5e9a3c', vary_scale=1.0 / (1.0 * S))
M['trCrown'] = material('trCrown', '#3f7a32', 0.85, vary='#4f8a3a', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.3 * S))
M['trShrub'] = material('trShrub', '#4d7d33', 0.85, vary='#426e2c', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.15 * S))
M['trBloom'] = material('trBloom', '#c8418f', 0.8, vary='#b5367f', vary_scale=1.0 / (0.4 * S))
M['trHorse'] = material('trHorse', '#6b4a33', 0.7)
M['trCar'] = material('trCar', '#5cc0b5', 0.3, coat=0.6)
M['trCar2'] = material('trCar2', '#e9d37a', 0.3, coat=0.6)
M['trChrome'] = material('trChrome', '#d9dcdf', 0.2, metallic=0.9)
M['trTyre'] = material('trTyre', '#2a2928', 0.8)
PASTELS = ['#f0c443', '#5fb0dc', '#79c27f', '#f0907a', '#e9973a', '#3fbcac', '#f3d77e', '#a68ad6']
for k, c in enumerate(PASTELS):
    M[f'trWall{k}'] = material(f'trWall{k}', c, 0.85, vary=c, vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.2 * S))


# ------------------------------------------------------------------ the ground: cobbled streets, the plaza's brick walks, its garden beds
BEDS = [(sa * 2.5, sa * 17.0, sb * 2.5, sb * 11.0) for sa in (-1, 1) for sb in (-1, 1)]


def in_bed(u, v, grow=0.0):
    return any(min(a0, a1) - grow < u < max(a0, a1) + grow and min(b0, b1) - grow < v < max(b0, b1) + grow for a0, a1, b0, b1 in BEDS)


def kind(u, v):
    if in_bed(u, v):
        return 'grass'
    if abs(u) < 19.0 and abs(v) < 13.0:
        return 'pave'
    return 'cobble'


KINDS = ['cobble', 'pave', 'grass', 'cut']
MATS = [M['trCobble'], M['trPave'], M['trGrass'], M['trCut']]
ground_tile(lambda x, y: (0.15 if in_bed(*local(x / S, y / S)) else 0.0) * S, MATS, lambda z, nzv, x, y: KINDS.index(kind(*local(x / S, y / S))),
            rings=200, segs=700, side=lambda z, x, y: KINDS.index('cut'), side_rows=3)


# ------------------------------------------------------------------ helpers in the plan's frame
def lb(role, u0, u1, v0, v1, z0, z1):
    K.solid(role, [P2(u0, v0), P2(u1, v0), P2(u1, v1), P2(u0, v1)], z0, z1)


def roof(role, u0, u1, v0, v1, z0, along_u, over=0.5, pitch=0.42, courses=9):
    """A gabled roof of red tiles laid in courses, its ridge along u or v."""
    bm = K.bm(role)
    if along_u:
        a0, a1 = v0 - over, v1 + over
        prof = coursed_profile(a0, a1, z0 - 0.15, 0.5 * (a0 + a1), z0 + pitch * (a1 - a0) / 2, courses, lip=0.09)
        add_prism(bm, [bm.verts.new(PL.p(*P2(u0 - over, a), z)) for a, z in prof], [bm.verts.new(PL.p(*P2(u1 + over, a), z)) for a, z in prof])
    else:
        a0, a1 = u0 - over, u1 + over
        prof = coursed_profile(a0, a1, z0 - 0.15, 0.5 * (a0 + a1), z0 + pitch * (a1 - a0) / 2, courses, lip=0.09)
        add_prism(bm, [bm.verts.new(PL.p(*P2(a, v0 - over), z)) for a, z in prof], [bm.verts.new(PL.p(*P2(a, v1 + over), z)) for a, z in prof])


def reja_window(x, y, z, w, h, nx, ny):
    """A tall window behind a turned wooden grille: its frame, the dark opening, the grille's rails and balusters standing proud."""
    K.window(x, y, z, w, h, nx, ny, shape='rect', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)
    for zz in (z + 0.05, z + h - 0.12):
        K.relief('wood', x, y, nx, ny, -0.1, 0.42, [(-w / 2, zz), (w / 2, zz), (w / 2, zz + 0.12), (-w / 2, zz + 0.12)])
    for k in range(6):
        u = -w / 2 + (k + 0.5) * w / 6
        K.relief('wood', x, y, nx, ny, -0.1, 0.4, [(u - 0.045, z + 0.05), (u + 0.045, z + 0.05), (u + 0.045, z + h - 0.05), (u - 0.045, z + h - 0.05)])
    K.relief('wood', x, y, nx, ny, -0.1, 0.5, [(-w / 2 - 0.15, z + h), (w / 2 + 0.15, z + h), (w / 2 + 0.1, z + h + 0.25), (-w / 2 - 0.1, z + h + 0.25)])


FACES = {'-v': (0.0, -1.0), '+v': (0.0, 1.0), '-u': (-1.0, 0.0), '+u': (1.0, 0.0)}
HOUSES = []


def house(u0, u1, v0, v1, h, wall, face, storeys=1, balcony=False):
    """A colonial house: walls in a pastel wash on a grey plinth, a white cornice, tall windows with rejas and
    a panelled door on its street front, plain windows on a back turned to the camera, a tiled roof."""
    lb(wall, u0, u1, v0, v1, -0.3, h)
    pts = [P2(u0, v0), P2(u1, v0), P2(u1, v1), P2(u0, v1)]
    K.band('plinth', pts, -0.3, 0.6, 0.08)
    K.band('trim', pts, h - 0.55, h, 0.3)
    HOUSES.append((u0, u1, v0, v1))
    sides = [face] + [f for f in ('-v', '+u') if f != face]          # its street front, and every side turned to the camera
    for f in sides:
        nu, nv = FACES[f]
        if nv:
            va = v0 if nv < 0 else v1
            a, b = P2(u0, va), P2(u1, va)
        else:
            ua = u0 if nu < 0 else u1
            a, b = P2(ua, v0), P2(ua, v1)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(L / 3.6))
        nx, ny = N2(nu, nv)
        for st_ in range(storeys):
            z = 0.7 + st_ * 3.9
            for k in range(n):
                t = (k + 0.5) / n
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                if f == face and st_ == 0 and k == n // 2:
                    K.opening('door', x, y, 0.0, 1.5, 3.0, nx, ny, 'rect', 0.3)
                    K.relief('trim', x, y, nx, ny, -0.1, 0.3, [(-1.0, 0.0), (1.0, 0.0), (1.0, 3.4), (-1.0, 3.4)])
                elif f == face:
                    reja_window(x, y, z, 1.2, 2.3, nx, ny)
                else:
                    K.window(x, y, z + 0.3, 0.9, 1.5, nx, ny, shape='rect', frame='trim', glass='dark', sill=True, bars=False)
        if f == face and balcony:                                     # a long wooden balcony along the upper floor
            p0 = (a[0] + (b[0] - a[0]) * 0.05, a[1] + (b[1] - a[1]) * 0.05)
            p1 = (a[0] + (b[0] - a[0]) * 0.95, a[1] + (b[1] - a[1]) * 0.95)
            K.solid('wood', [p0, p1, (p1[0] + nx * 1.1, p1[1] + ny * 1.1), (p0[0] + nx * 1.1, p0[1] + ny * 1.1)], 4.3, 4.5)
            K.parapet([(p0[0] + nx * 1.05, p0[1] + ny * 1.05), (p1[0] + nx * 1.05, p1[1] + ny * 1.05)], 4.5, h=1.0, spacing=0.35, role='wood')
    roof('tile' if rng.random() < 0.5 else 'tile2', u0, u1, v0, v1, h, along_u=bool(FACES[face][1]), pitch=rng.uniform(0.36, 0.46))


RESERVED = [(-4.5, 17.5, 17.5, 35.5), (-32.0, -24.0, 19.0, 27.0), (-36.5, -23.5, -4.5, 18.5), (23.5, 34.5, -12.5, 4.5)]


def free(u0, u1, v0, v1):
    return all(inside(u, v, 1.6) for u in (u0, u1) for v in (v0, v1)) and not any(
        u0 < b1 and u1 > b0 and v0 < c1 and v1 > c0 for b0, b1, c0, c1 in RESERVED)


def fill(u0, u1, v0, v1, face, tall=0.35):
    """A block of houses out to the rim: rows of lots of varied width and height back from the street on its
    face, each in its own wash, a shallower house where a full one would not fit."""
    along_u = face in ('-v', '+v')
    a0, a1 = (u0, u1) if along_u else (v0, v1)
    b0, b1 = (v0, v1) if along_u else (u0, u1)
    forward = face in ('-v', '-u')                                    # rows run back from the street at b0, else from b1
    b = b0 if forward else b1

    def lot(a, w, depth):
        dd = depth
        while dd >= 3.0:                                              # as deep as fits inside the rim
            c0, c1 = (b, b + dd) if forward else (b - dd, b)
            box = (a, a + w, c0, c1) if along_u else (c0, c1, a, a + w)
            if free(*box):
                two = dd > 8.0 and rng.random() < tall
                house(*box, rng.uniform(8.6, 9.4) if two else rng.uniform(5.6, 6.6), f'wall{rng.randrange(len(PASTELS))}', face,
                      storeys=2 if two else 1)
                return True
            dd -= 0.5
        return False

    while (b1 - b if forward else b - b0) > 4.0:
        depth = min(rng.uniform(10.0, 13.0), b1 - b if forward else b - b0)
        a = a0
        while a < a1 - 3.0:
            w = min(a1 - a, rng.uniform(7.5, 12.0))
            if not lot(a, w, depth):                                  # near the rim, two narrower houses
                lot(a, w / 2, depth)
                lot(a + w / 2, w / 2, depth)
            a += w
        b = b + depth if forward else b - depth


# ------------------------------------------------------------------ the Iglesia Parroquial de la Santísima Trinidad across the top of the plaza
u0, u1, v0, v1 = -4.0, 17.0, 18.0, 35.0
lb('church', u0, u1, v0, v1, -0.3, 12.0)
lb('church', u0 + 6.5, u1 - 6.5, v0, v1, 12.0, 15.0)                  # the nave rising over the aisles
fn = N2(0.0, -1.0)
mid = 0.5 * (u0 + u1)
for k in range(4):                                                    # pilasters up the front
    u = u0 + 0.6 + k * (u1 - u0 - 1.2) / 3
    K.relief('trim', *P2(u, v0), *fn, -0.1, 0.45, [(-0.55, 0.0), (0.55, 0.0), (0.55, 12.0), (-0.55, 12.0)])
K.relief('trim', *P2(mid, v0), *fn, -0.1, 0.55, [(-(u1 - u0) / 2 - 0.2, 11.4), ((u1 - u0) / 2 + 0.2, 11.4), ((u1 - u0) / 2 + 0.2, 12.2), (-(u1 - u0) / 2 - 0.2, 12.2)])
gable = [(-6.5, 12.0)] + [(-6.5 + 13.0 * q / 16, 12.0 + 3.4 + 1.6 * math.sin(math.pi * q / 16)) for q in range(17)] + [(6.5, 12.0)]
K.relief('church', *P2(mid, v0), *fn, -0.6, 0.3, gable)              # the curved gable
K.relief('trim', *P2(mid, v0), *fn, -0.7, 0.2, gable[1:-1] + [(u, z - 0.35) for u, z in reversed(gable[1:-1])])
K.relief('trim', *P2(mid, v0), *fn, -0.1, 0.3, [(-0.35, 16.7), (0.35, 16.7), (0.35, 18.6), (-0.35, 18.6)])
K.relief('trim', *P2(mid, v0), *fn, -0.1, 0.3, [(-1.0, 17.7), (1.0, 17.7), (1.0, 18.1), (-1.0, 18.1)])   # the cross
for u, w, h in ((mid, 3.2, 6.0), (mid - 7.2, 2.2, 4.6), (mid + 7.2, 2.2, 4.6)):
    K.portal(*P2(u, v0), 0.0, w, h, *fn, orders=1, shape='round', frame='trim', inner='church', door='door', step=0.45)
for u in (mid - 7.2, mid + 7.2):
    K.window(*P2(u, v0), 7.0, 1.4, 2.6, *fn, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.window(*P2(mid, v0), 8.0, 2.0, 2.6, *fn, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for k in range(6):                                                    # the steps up from the plaza
    lb('plinth', u0 - 1.0, u1 + 1.0, v0 - 3.6 + 0.6 * k, v0, -0.3, 0.18 * (k + 1))
roof('tile', u0 + 6.5, u1 - 6.5, v0 + 0.4, v1, 15.0, along_u=False, over=0.4, pitch=0.42, courses=10)
for lo, hi in ((u0 - 0.4, u0 + 6.5), (u1 + 0.4, u1 - 6.5)):          # lean-to roofs over the aisles
    bm = K.bm('tile2')
    prof = [(lo, 11.9), (hi, 13.6), (hi, 13.3), (lo, 11.6)]
    add_prism(bm, [bm.verts.new(PL.p(*P2(u, v0 + 0.4), z)) for u, z in prof], [bm.verts.new(PL.p(*P2(u, v1), z)) for u, z in prof])
bx, bv = u1 - 2.5, v0 + 2.5                                           # the little belfry on its corner
lb('church', bx - 1.8, bx + 1.8, bv - 1.8, bv + 1.8, 12.0, 17.5)
K.opening('dark', *P2(bx, bv - 1.8), 14.0, 1.4, 2.6, *fn, 'round', 0.3)
lb('trim', bx - 2.0, bx + 2.0, bv - 2.0, bv + 2.0, 17.5, 17.9)
K.dome(*P2(bx, bv), 17.9, 1.8, 1.4, M['trTile'], finial='cross', finial_mat=M['trIron'], name='belfryCap')

# ------------------------------------------------------------------ the Palacio Brunet down the left side, its long balcony; the houses all round
house(-36.0, -24.0, -4.0, 18.0, 10.0, 'wall0', '+u', storeys=2, balcony=True)
fill(-19.0, -4.0, 18.0, 44.0, '-v')
fill(24.0, 44.0, 18.0, 44.0, '-v')
fill(-44.0, -24.0, 18.0, 44.0, '-v')
fill(24.0, 44.0, -13.0, 13.0, '-u')
fill(-44.0, -24.0, -13.0, 13.0, '+u')
fill(-19.0, 19.0, -44.0, -18.0, '+v', tall=0.15)
fill(24.0, 44.0, -44.0, -18.0, '+v')
fill(-44.0, -24.0, -44.0, -18.0, '+v')



def street(u, v):
    return (abs(u) < 24.0 and abs(v) < 18.0) or 19.0 < abs(u) < 24.0 or 13.0 < abs(v) < 18.0


for gu in range(-44, 45, 4):                                         # patio trees in the corners the houses leave by the rim
    for gv in range(-44, 45, 4):
        u, v = gu + rng.uniform(-1.2, 1.2), gv + rng.uniform(-1.2, 1.2)
        if not inside(u, v, 4.5) or inside(u, v, 10.0) or street(u, v) or rng.random() < 0.3:
            continue
        if any(a0 - 1.5 < u < a1 + 1.5 and b0 - 1.5 < v < b1 + 1.5 for a0, a1, b0, b1 in HOUSES + RESERVED):
            continue
        for _ in range(3):
            K.blob('crown', *P2(u + rng.uniform(-1.4, 1.4), v + rng.uniform(-1.4, 1.4)), rng.uniform(3.4, 4.6), rng.uniform(1.9, 2.6), 0.8)

# the Palacio Cantero at the near corner, its lookout tower
house(24.0, 34.0, -12.0, 4.0, 9.6, 'wall6', '-u', storeys=2)
lb('wall6', 27.0, 31.0, -6.0, -2.0, 9.6, 15.5)
for nu, nv in ((0.0, -1.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0)):
    K.opening('dark', *P2(29.0 + 2.0 * nu, -4.0 + 2.0 * nv), 12.3, 1.4, 2.4, *N2(nu, nv), 'round', 0.3)
lb('trim', 26.7, 31.3, -6.3, -1.7, 15.5, 15.9)
roof('tile', 27.0, 31.0, -6.0, -2.0, 15.9, along_u=True, over=0.4, pitch=0.5, courses=4)

# ------------------------------------------------------------------ the yellow bell tower of San Francisco, rising over the roofs behind
TX, TV = -28.0, 23.0
for k, (z0, z1, w) in enumerate(((0.0, 11.0, 7.0), (11.0, 18.0, 6.2), (18.0, 24.5, 5.4), (24.5, 29.5, 4.6))):
    lb('tower', TX - w / 2, TX + w / 2, TV - w / 2, TV + w / 2, z0 - 0.3, z1)
    lb('trim', TX - w / 2 - 0.25, TX + w / 2 + 0.25, TV - w / 2 - 0.25, TV + w / 2 + 0.25, z1 - 0.5, z1)
    for nu, nv in ((0.0, -1.0), (1.0, 0.0)):
        x, y = P2(TX + nu * w / 2, TV + nv * w / 2)
        nx, ny = N2(nu, nv)
        if k:
            K.opening('dark', x, y, z0 + 1.0, w * 0.4, z1 - z0 - 2.4, nx, ny, 'round', 0.4)
            K.relief('trim', x, y, nx, ny, -0.1, 0.3, [(-w / 2, z0), (-w / 2 + 0.5, z0), (-w / 2 + 0.5, z1), (-w / 2, z1)])
            K.relief('trim', x, y, nx, ny, -0.1, 0.3, [(w / 2 - 0.5, z0), (w / 2, z0), (w / 2, z1), (w / 2 - 0.5, z1)])
        else:
            K.window(x, y, 6.0, 1.0, 1.8, nx, ny, shape='round', frame='trim', glass='dark', sill=True, bars=False)
K.dome(*P2(TX, TV), 29.5, 2.3, 2.6, M['trTower'], finial='cross', finial_mat=M['trIron'], name='sfCap')
for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    K.blob('trim', *P2(TX + su * 2.1, TV + sv * 2.1), 29.9, 0.35, 1.3)

# ------------------------------------------------------------------ the plaza: railings round its gardens, royal palms, shrubs in flower, urns, benches, lamps and the greyhounds
for a0, a1, b0, b1 in BEDS:
    ua, ub, va, vb = min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1)
    K.parapet([P2(ua, va), P2(ub, va), P2(ub, vb), P2(ua, vb)], 0.15, closed=True, h=0.85, spacing=0.45, role='rail')
    for cu, cv in ((ua + 2.6, va + 2.2), (ub - 2.6, vb - 2.2), (0.5 * (ua + ub), 0.5 * (va + vb))):   # shrubs in clumps, bougainvillea on top
        for j in range(6):
            K.blob('bloom' if j > 3 else 'shrub', *P2(cu + rng.uniform(-1.6, 1.6), cv + rng.uniform(-1.1, 1.1)), 0.85 if j > 3 else 0.5,
                   rng.uniform(0.8, 1.2), 0.75)


def royal_palm(k, u, v, h):
    """A royal palm: a smooth pale grey trunk swelling a little below its middle, the bright green crownshaft, a crown of arching fronds."""
    x, y = P2(u, v)
    lathe(f'royalTrunk{k}', M['trPalm'], [(p * S, q * S) for p, q in ((0.0, 0.0), (0.38, 0.0), (0.42, h * 0.3), (0.33, h * 0.7), (0.3, h * 0.82), (0.0, h * 0.82))],
          PL.p(x, y, 0.15), segs=12)
    cylinder(f'royalShaft{k}', M['trShaft'], 0.34 * S, h * 0.15 * S, PL.p(x, y, 0.15 + h * 0.82), segs=12, r2=0.3 * S)
    bm = bmesh.new()
    top = Vector(PL.p(x, y, 0.15 + h * 0.97))
    for j in range(11):
        a = 2 * math.pi * j / 11 + rng.uniform(-0.15, 0.15)
        tilt = rng.uniform(-0.2, 0.55)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0,
                                   matrix=Matrix.Translation(top + Vector((1.9 * S * math.cos(a), 1.9 * S * math.sin(a), -tilt * 1.4 * S)))
                                   @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Diagonal((2.4 * S, 0.45 * S, 0.22 * S, 1)))
    finish(f'royalFronds{k}', bm, M['trFrond'], smooth_all=True)


PALMS = [(-14.5, 8.5, 16.0), (-5.0, 9.5, 14.0), (6.0, 4.5, 15.5), (15.0, 9.0, 13.5), (-12.0, -5.0, 15.0), (-4.5, -9.5, 13.0), (9.0, -8.5, 16.5), (16.0, -4.0, 14.0)]
for k, (u, v, h) in enumerate(PALMS):
    royal_palm(k, u, v, h)
for su in (-1, 1):                                                    # urns on their pedestals at the gardens' inner corners
    for sv in (-1, 1):
        x, y = P2(su * 2.0, sv * 2.0)
        K.box('trim', x - 0.35, y - 0.35, x + 0.35, y + 0.35, 0.0, 0.9)
        lathe(f'urn{su}{sv}', M['trUrn'], [(p * S, q * S) for p, q in ((0.0, 0.0), (0.2, 0.0), (0.45, 0.35), (0.42, 0.7), (0.3, 0.85), (0.38, 0.95), (0.0, 0.95))],
              PL.p(x, y, 0.9), segs=14)
for u, v in ((-10.0, 1.6), (10.0, 1.6), (-10.0, -1.6), (10.0, -1.6), (-1.6, 7.0), (1.6, -7.0)):
    K.solid('wood', [P2(u - 0.9, v - 0.25), P2(u + 0.9, v - 0.25), P2(u + 0.9, v + 0.25), P2(u - 0.9, v + 0.25)], 0.4, 0.5)
for u, v in ((-18.5, 12.5), (18.5, 12.5), (-18.5, -12.5), (18.5, -12.5), (0.0, 12.5)):
    K.lamp(*P2(u, v), h=4.0, role='iron')


def place(role, bm, matrix):
    bmesh.ops.transform(bm, matrix=matrix, verts=bm.verts)
    me = bpy.data.meshes.new('tmp')
    bm.to_mesh(me)
    bm.free()
    K.bm(role).from_mesh(me)
    bpy.data.meshes.remove(me)


def at(u, v, z, yaw):
    """Stands a piece built in metres at (u, v), its +x along yaw in the plan."""
    x, y = P2(u, v)
    ex, ey = N2(math.cos(yaw), math.sin(yaw))
    return Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.atan2(ey, ex), 4, 'Z') @ Matrix.Scale(S, 4)


def ellipsoid(bm, c, r):
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((r[0], r[1], r[2], 1)))


def limb(bm, p0, p1, r0, r1):
    a, b = Vector(p0), Vector(p1)
    dv = b - a
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r0, radius2=r1, depth=dv.length,
                          matrix=Matrix.Translation((a + b) / 2) @ dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4())


def greyhound(u, v, yaw):
    """A bronze greyhound lying alert on its plinth, its long neck raised."""
    stone, dog = bmesh.new(), bmesh.new()
    add_prism(stone, [stone.verts.new(p) for p in ((-1.2, -0.5, 0.0), (1.2, -0.5, 0.0), (1.2, 0.5, 0.0), (-1.2, 0.5, 0.0))],
              [stone.verts.new(p) for p in ((-1.2, -0.5, 1.1), (1.2, -0.5, 1.1), (1.2, 0.5, 1.1), (-1.2, 0.5, 1.1))])
    ellipsoid(dog, (0.0, 0.0, 1.45), (0.75, 0.22, 0.3))
    ellipsoid(dog, (-0.55, 0.0, 1.35), (0.3, 0.26, 0.26))
    limb(dog, (0.55, 0.0, 1.5), (0.8, 0.0, 2.05), 0.13, 0.09)
    ellipsoid(dog, (0.92, 0.0, 2.1), (0.25, 0.08, 0.09))
    for side in (-0.14, 0.14):
        limb(dog, (0.5, side, 1.3), (1.05, side, 1.15), 0.06, 0.04)
        limb(dog, (-0.6, side, 1.3), (-0.2, side, 1.15), 0.08, 0.05)
    limb(dog, (-0.8, 0.0, 1.4), (-1.15, 0.12, 1.2), 0.04, 0.02)
    place('trim', stone, at(u, v, 0.0, yaw))
    place('bronze', dog, at(u, v, 0.0, yaw))


greyhound(-6.0, 12.3, math.pi)
greyhound(6.0, 12.3, 0.0)


def horse_cart(u, v, yaw):
    """A horse between the shafts of a two-wheeled cart."""
    horse, cart, wheel = bmesh.new(), bmesh.new(), bmesh.new()
    ellipsoid(horse, (1.2, 0.0, 1.3), (0.85, 0.3, 0.35))
    limb(horse, (1.85, 0.0, 1.45), (2.25, 0.0, 2.0), 0.2, 0.13)
    ellipsoid(horse, (2.42, 0.0, 1.95), (0.32, 0.12, 0.14))
    for du in (0.6, 1.8):
        for side in (-0.16, 0.16):
            limb(horse, (du, side, 1.2), (du + 0.05, side, 0.0), 0.08, 0.05)
    limb(horse, (0.4, 0.0, 1.4), (0.2, 0.0, 0.8), 0.06, 0.03)
    add_prism(cart, [cart.verts.new(p) for p in ((-1.9, -0.75, 0.9), (0.0, -0.75, 0.9), (0.0, 0.75, 0.9), (-1.9, 0.75, 0.9))],
              [cart.verts.new(p) for p in ((-1.9, -0.75, 1.5), (0.0, -0.75, 1.5), (0.0, 0.75, 1.5), (-1.9, 0.75, 1.5))])
    for side in (-0.45, 0.45):
        limb(cart, (0.0, side, 1.0), (1.9, side * 0.7, 1.25), 0.04, 0.04)
    for side in (-0.85, 0.85):
        bmesh.ops.create_cone(wheel, cap_ends=True, segments=16, radius1=0.65, radius2=0.65, depth=0.08,
                              matrix=Matrix.Translation((-1.0, side, 0.65)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    m = at(u, v, 0.0, yaw)
    place('horse', horse, m)
    place('wood', cart, m)
    place('iron', wheel, m)


def vintage_car(u, v, yaw, paint):
    """A fifties American car: a long body with fins, the glasshouse on top, chrome bumpers, its tyres."""
    body, glass, chrome, tyres = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    prof = [(-2.6, 0.35), (2.6, 0.35), (2.7, 0.75), (2.4, 0.95), (1.0, 1.0), (-2.2, 1.0), (-2.65, 1.1), (-2.7, 0.7)]
    add_prism(body, [body.verts.new((x, -0.95, z)) for x, z in prof], [body.verts.new((x, 0.95, z)) for x, z in prof])
    cab = [(-1.4, 1.0), (0.9, 1.0), (0.4, 1.55), (-1.1, 1.55)]
    add_prism(glass, [glass.verts.new((x, -0.8, z)) for x, z in cab], [glass.verts.new((x, 0.8, z)) for x, z in cab])
    top = [(-1.05, 1.55), (0.35, 1.55), (0.3, 1.62), (-1.0, 1.62)]
    add_prism(body, [body.verts.new((x, -0.78, z)) for x, z in top], [body.verts.new((x, 0.78, z)) for x, z in top])
    for x0 in (-2.85, 2.65):
        bar = [(x0, 0.35), (x0 + 0.2, 0.35), (x0 + 0.2, 0.55), (x0, 0.55)]
        add_prism(chrome, [chrome.verts.new((x, -0.95, z)) for x, z in bar], [chrome.verts.new((x, 0.95, z)) for x, z in bar])
    for x in (-1.7, 1.6):
        for side in (-0.9, 0.9):
            bmesh.ops.create_cone(tyres, cap_ends=True, segments=14, radius1=0.38, radius2=0.38, depth=0.25,
                                  matrix=Matrix.Translation((x, side, 0.38)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    m = at(u, v, 0.0, yaw)
    for role, bm in ((paint, body), ('glass', glass), ('chrome', chrome), ('tyre', tyres)):
        place(role, bm, m)


horse_cart(-21.5, -6.0, math.pi / 2)
vintage_car(9.0, -15.5, 0.0, 'car')
vintage_car(21.5, 9.0, -math.pi / 2, 'car2')

# ------------------------------------------------------------------ people about the plaza and the streets
SPOTS = []
for _ in range(500):
    if len(SPOTS) >= 44:
        break
    u, v = rng.uniform(-23.0, 23.0), rng.uniform(-17.0, 17.0)
    if in_bed(u, v, 0.6) or (abs(u - 9.0) < 3.5 and abs(v + 15.5) < 1.6) or (abs(u + 21.5) < 1.5 and abs(v + 6.0) < 3.5) or (abs(u - 21.5) < 1.6 and abs(v - 9.0) < 3.5):
        continue
    if abs(v - 12.3) < 1.2 and abs(abs(u) - 6.0) < 1.8 or v > 14.0 and -5.0 < u < 18.0 or any(math.hypot(u - a, v - b) < 1.4 for a, b in SPOTS):
        continue
    SPOTS.append((u, v))
K.people([(*P2(u, v), 0.0) for u, v in SPOTS], PL.people_scale(1.5), seed=1514)

mats = {'trim': M['trTrim'], 'plinth': M['trPlinth'], 'wood': M['trWood'], 'door': M['trDoor'], 'dark': M['trDark'], 'glass': M['trGlass'],
        'tile': M['trTile'], 'tile2': M['trTile2'], 'church': M['trChurch'], 'tower': M['trTower'], 'rail': M['trRail'], 'iron': M['trIron'],
        'lampGlass': M['trLampGlass'], 'bronze': M['trBronze'], 'shrub': M['trShrub'], 'crown': M['trCrown'], 'bloom': M['trBloom'], 'horse': M['trHorse'],
        'car': M['trCar'], 'car2': M['trCar2'], 'chrome': M['trChrome'], 'tyre': M['trTyre'], 'shade': M['trDark']}
mats.update({f'wall{k}': M[f'trWall{k}'] for k in range(len(PASTELS))})
K.build(mats)
render('trinidad-cuba')
