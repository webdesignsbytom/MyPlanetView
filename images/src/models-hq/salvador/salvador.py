# Salvador's Lacerda Elevator in the high-quality look (hq.py), laid out in metres (the escarpment and
# the tower drawn lower than they are, the bay narrower, Forte São Marcelo nearer the shore): the white
# Art Deco tower standing in front of the green escarpment, its corner piers and bands of windows, its
# stepped crown, the enclosed walkway across to the upper station on the Praça Tomé de Souza, the lower
# station's arches on the Praça Cairu; the Palácio Rio Branco with its dome on the square above, the
# Pelourinho's colonial houses in bright colours along the cliff top, and a white baroque church with
# twin towers capped in blue-and-white tiles; the Mercado Modelo below with its rotunda facing the Bay of
# All Saints; the lower city's old offices; the round fort in the bay, a saveiro under sail; palms, people.
# Run: blender -b --factory-startup -P salvador.py -- salvador-1024.png 1024 salvador.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup(top='paving')
rng = random.Random(1873)
S = 0.016
TURN = math.radians(6.0)

M['bay'] = material('allSaints', '#2a86b0', 0.06, vary='#3597bf', vary_scale=3, coat=0.8, bump=0.04, bump_scale=40)
M['setts'] = masonry('salvadorSetts', '#bdb4a6', '#938a7d', scale=1 / (0.8 * S), rough=0.85, vary='#c2bbaf')
M['quayStone'] = masonry('salvadorQuay', '#a69c8f', '#7a7166', scale=1 / (1.0 * S), rough=0.88, vary='#9a9184')
M['wallStone'] = masonry('contorno', '#a89a86', '#7d725f', scale=1 / (0.9 * S), rough=0.88, vary='#9b8d78')
M['fortStone'] = masonry('saoMarcelo', '#9d8f7c', '#6f6555', scale=1 / (0.9 * S), rough=0.88, vary='#8f826f')
M['jungle'] = material('escarpment', '#4f8f3a', 0.85, vary='#3e7a2d', vary_scale=8, bump=0.35, bump_scale=120)
M['earth'] = material('escarpmentRock', '#8d7558', 0.88, vary='#6f5c45', vary_scale=5, bump=0.45, bump_scale=40)
M['deco'] = material('lacerda', '#ebe5d6', 0.6, vary='#e2dccb', vary_scale=20, bump=0.04, bump_scale=200)
M['decoTrim'] = material('lacerdaTrim', '#f8f6f0', 0.5)
M['recess'] = material('salvadorRecess', '#3b3834', 0.8)
M['tiles'] = banded(material('salvadorTiles', '#c25e3c', 0.7, vary='#b0502f', vary_scale=40, bump=0.2, bump_scale=300), 'Y', 1 / (0.3 * S), 0.3)
M['white'] = material('salvadorWhite', '#f6f3ec', 0.55)
M['trim'] = material('cantaria', '#9c8d77', 0.7, vary='#8c7d67', vary_scale=30, bump=0.08, bump_scale=200)
M['market'] = material('mercadoModelo', '#ecd59c', 0.72, vary='#e2c98d', vary_scale=25, bump=0.05, bump_scale=300)
M['palace'] = material('rioBranco', '#f0e1bb', 0.68, vary='#e6d5ab', vary_scale=25, bump=0.05, bump_scale=300)
M['roofFlat'] = material('flatRoof', '#a49d92', 0.85, vary='#968f83', vary_scale=30)
M['azulejo'] = mosaic('azulejo', [(0.55, '#f2f4f6'), (0.3, '#2f5f9e'), (0.15, '#7fa6d4')], scale=1 / (0.35 * S), mortar='#dfe3e6', rough=0.25)
M['iron'] = material('salvadorIron', '#2e2f31', 0.5, metallic=0.3)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
M['hull'] = material('saveiroHull', '#2f5f8f', 0.55)
M['sail'] = material('saveiroSail', '#c9653a', 0.8, sss=0.1)
M['bulb'] = material('lampBulb', '#fff2c4', 0.3, emission=('#ffe08a', 3.0))
COLOURS = ['#f2c94c', '#e8798f', '#5aa6d6', '#7cc49a', '#f29b50', '#c99ae0', '#e95a4f', '#8fd0e3', '#f4e4a0', '#9fd3b0', '#f6b26b', '#d36b8c']
WALL = [material(f'pelourinho{k}', c, 0.75, vary=c, vary_scale=30, bump=0.06, bump_scale=300) for k, c in enumerate(COLOURS)]
OFFICE = [material(f'comercio{k}', c, 0.75, vary=c, vary_scale=30, bump=0.05, bump_scale=300) for k, c in enumerate(('#d9cfbf', '#e3d3b0', '#c9d3d6', '#e6c7b0', '#d6d9c4'))]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the ground: the bay, the lower city a quay's height above it, the escarpment up to the upper city
ZL = 2.6                                              # the lower city above the bay's floor line
WL = 0.4                                              # the water's level
YQ = -42.0                                            # the quay's face
ZU = 48.0                                             # the upper city
RISE = 13.0                                           # the escarpment's depth, foot to top


def yf(x):
    """The escarpment's foot."""
    return -3.0 + 1.6 * math.sin(x / 11.0) + 1.0 * math.sin(x / 5.3 + 2.0)


def r_m(x, y):
    return math.hypot(x * S, y * S)


def rim_lo(x, y):
    return smooth((PLINTH_R * 0.985 - r_m(x, y)) / 0.1)


def rim_hi(x, y):
    return smooth((PLINTH_R * 0.985 - r_m(x, y)) / 0.42)


def cliff(x, y):
    t = (y - yf(x)) / RISE
    s = smooth(t)
    bumps = 1.1 * math.sin(x * 0.9 + y * 0.4) * math.sin(y * 0.7 + x * 0.2) * 4 * s * (1 - s)
    return (ZU - ZL) * s + bumps


def ground(x, y):
    if y < YQ + 0.5:
        return -1.4 * rim_lo(x, y)
    return ZL * rim_lo(x, y) + cliff(x, y) * rim_hi(x, y)


def H(x, y):
    return ground(x / S, y / S) * S - 0.0005


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    r = math.hypot(x, y)
    if r > PLINTH_R * 0.985 - 0.42 and z > 6 * S and Y > yf(X) + 4:
        return 1                                      # the upper city's edge: a green hillside down to the base
    if nz > 0.88:
        return 0
    if nz < 0.5 and math.sin(X * 0.37 + Y * 0.11) * math.sin(Y * 0.29 - X * 0.13 + z / S * 0.15) > 0.8:
        return 2
    return 1


GROUND = terrain('ground', H, [M['setts'], M['jungle'], M['earth']], pick, rings=240, segs=720)
slab('bay', M['bay'], [(-2.0, -2.0), (2.0, -2.0), (2.0, YQ * S), (-2.0, YQ * S)], G - 0.002, G + WL * S, margin=0.008)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['setts'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['bay'])
turf.data.materials.append(M['jungle'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim) / len(rim), sum(q.y for q in rim) / len(rim)
    poly.material_index = 1 if my < YQ * S else (2 if my / S > yf(mx / S) + 3 else 0)
RC = PLINTH_R - 0.012


def quay_wall(name, y_face, inward, n=160):
    """The quay's stone face along y = y_face, its top following the ground down at the base's edge."""
    lim = math.sqrt(max(RC ** 2 - (max(abs(y_face), abs(y_face + inward)) * S) ** 2, 0.0)) / S
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        x = -lim + 2 * lim * i / n
        top = ZL * rim_lo(x, y_face + inward * 0.5) + 0.12 * rim_lo(x, y_face)
        rows.append([bm.verts.new(P(x, y_face, -1.6)), bm.verts.new(P(x, y_face, top)),
                     bm.verts.new(P(x, y_face + inward * 1.0, top)), bm.verts.new(P(x, y_face + inward * 1.0, -1.6))])
    for A, B in zip(rows, rows[1:]):
        for k in range(3):
            bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    return finish(name, bm, M['quayStone'], smooth_sides=False)


quay_wall('quay', YQ, 1.0)


def edge_wall(name, mat, xa, xb, off, h, th=0.5, base=None):
    """A wall following the escarpment at y = foot + off, its foot on the ground (or at `base`)."""
    bm = bmesh.new()
    rows = []
    n = max(2, int((xb - xa) / 0.8))
    for i in range(n + 1):
        x = xa + (xb - xa) * i / n
        y = yf(x) + off
        z0 = (ground(x, y) if base is None else base) - 0.4
        z1 = (ground(x, y) if base is None else base) + h
        rows.append([bm.verts.new(P(x, y - th / 2, z0)), bm.verts.new(P(x, y - th / 2, z1)), bm.verts.new(P(x, y + th / 2, z1)), bm.verts.new(P(x, y + th / 2, z0))])
    for A, B in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    return finish(name, bm, mat, smooth_sides=False)


edge_wall('footWallL', M['wallStone'], -70.0, 0.5, -0.6, 3.0, th=0.8, base=ZL)   # the retaining wall at the escarpment's foot
edge_wall('footWallR', M['wallStone'], 22.0, 70.0, -0.6, 3.0, th=0.8, base=ZL)
edge_wall('railL', M['white'], -12.0, 3.6, RISE - 0.6, 1.1, th=0.4, base=ZU)        # the square's balustrade on the cliff edge
edge_wall('railR', M['white'], 19.4, 25.5, RISE - 0.6, 1.1, th=0.4, base=ZU)

WIN, ARCH, DOOR = [], [], []


def win(x, y, z, w, h, normal, shape='rect', kind=None):
    (WIN if kind is None else kind).append((P(x, y, 0).x, P(x, y, 0).y, G + z * S, w * S, h * S, normal, shape))


# ------------------------------------------------------------------ the Lacerda Elevator: the lower station, the tower, its crown, the walkway and the upper station
TX0, TX1, TY0, TY1 = 6.0, 17.0, -14.0, -6.0
ZT = ZU + 8.0                                         # the tower's top
block('lowerStation', M['deco'], 3.0, 20.0, -17.0, -5.0, ZL - 0.3, ZL + 7.5)
block('lowerCornice', M['decoTrim'], 2.7, 20.3, -17.3, -5.0, ZL + 7.0, ZL + 7.7)
block('lowerPlinth', M['trim'], 2.9, 20.1, -17.15, -5.0, ZL - 0.3, ZL + 0.6)
for k, x in enumerate((6.5, 11.5, 16.5)):
    win(x, -17.0, ZL, 3.0, 5.0, (0, -1), 'round', ARCH)
    if k < 2:
        block(f'lowerPier{k}', M['decoTrim'], x + 2.15, x + 2.85, -17.4, -16.9, ZL, ZL + 7.0)
for y in (-13.5, -9.0):
    win(3.0, y, ZL + 1.6, 2.2, 3.4, (-1, 0))
block('shaft', M['deco'], TX0, TX1, TY0, TY1, ZL + 7.5, ZU)
for sx in (TX0, TX1):                                 # the corner piers, standing proud on both faces
    for sy in (TY0, TY1):
        if (sx, sy) == (TX1, TY1):
            continue
        block(f'pier{sx}{sy}', M['decoTrim'], sx - 0.55, sx + 0.55, sy - 0.55, sy + 0.55, ZL + 7.5, ZU + 0.3)
for k, x in enumerate((8.75, 11.5, 14.25)):           # the front's ribs
    block(f'ribF{k}', M['decoTrim'], x - 0.28, x + 0.28, TY0 - 0.4, TY0 + 0.1, ZL + 7.5, ZU + 0.3)
block('ribS', M['decoTrim'], TX0 - 0.4, TX0 + 0.1, -10.28, -9.72, ZL + 7.5, ZU + 0.3)
z = ZL + 9.0
while z < ZU - 3.0:                                   # the bands of windows between the ribs, a floor at a time
    for x in (7.38, 10.13, 12.88, 15.63):
        win(x, TY0, z, 1.85, 2.3, (0, -1))
    for y in (-12.1, -7.9):
        win(TX0, y, z, 2.9, 2.3, (-1, 0))
    z += 3.1
block('shaftBand', M['decoTrim'], TX0 - 0.6, TX1 + 0.6, TY0 - 0.6, TY1 + 0.6, ZU - 0.6, ZU + 0.4)
block('head', M['deco'], TX0 - 0.3, TX1 + 0.3, TY0 - 0.3, TY1 + 0.3, ZU + 0.4, ZT)
for k, x in enumerate((TX0 - 0.3, 9.4, 13.6, TX1 + 0.3)):
    block(f'headRib{k}', M['decoTrim'], x - 0.4, x + 0.4, TY0 - 0.6, TY0 - 0.1, ZU + 0.4, ZT + 0.3)
block('headRibS', M['decoTrim'], TX0 - 0.6, TX0 - 0.1, TY0 - 0.6, TY1 + 0.3, ZT - 0.8, ZT + 0.3)
for x in (7.6, 11.5, 15.4):
    win(x, TY0 - 0.3, ZU + 2.2, 2.4, 3.6, (0, -1))
for y in (-11.8, -8.2):
    win(TX0 - 0.3, y, ZU + 2.2, 2.4, 3.6, (-1, 0))
block('crown1', M['decoTrim'], TX0 + 0.6, TX1 - 0.6, TY0 + 0.6, TY1 - 0.6, ZT, ZT + 1.7)
block('crown2', M['deco'], TX0 + 2.0, TX1 - 2.0, TY0 + 1.8, TY1 - 1.8, ZT + 1.7, ZT + 3.0)
block('crown3', M['decoTrim'], TX0 + 3.3, TX1 - 3.3, TY0 + 2.8, TY1 - 2.8, ZT + 3.0, ZT + 3.7)
cylinder('mast', M['iron'], 0.09 * S, 4.5 * S, P(11.5, -10.0, ZT + 3.7), segs=8)
# the walkway across to the upper station, enclosed, its windows on the side the bay sees
WX0, WX1 = 9.6, 13.4
block('walkway', M['deco'], WX0, WX1, TY1, 9.0, ZU - 0.9, ZU + 3.6)
block('walkwayRoof', M['decoTrim'], WX0 - 0.3, WX1 + 0.3, TY1, 9.0, ZU + 3.6, ZU + 4.1)
block('walkwayBand', M['decoTrim'], WX0 - 0.2, WX1 + 0.2, TY1, 9.0, ZU - 1.2, ZU - 0.6)
y = TY1 + 1.2
while y < 8.2:
    win(WX0, y, ZU + 0.6, 1.3, 2.0, (-1, 0))
    y += 2.0
# the upper station on the square, its front wall standing down into the cliff
block('upperStation', M['deco'], 4.0, 19.0, 8.6, 16.0, ZU - 9.0, ZU + 6.5)
block('upperCornice', M['decoTrim'], 3.7, 19.3, 8.3, 16.0, ZU + 6.0, ZU + 7.0)
for k, x in enumerate((4.0, 7.75, 15.25, 19.0)):
    block(f'upperRib{k}', M['decoTrim'], x - 0.4, x + 0.4, 8.2, 8.7, ZU - 9.0, ZU + 6.6)
for x in (5.9, 17.1):
    for zz in (ZU - 6.0, ZU - 2.5, ZU + 1.0):
        win(x, 8.6, zz, 2.2, 2.4, (0, -1))
for y in (11.0, 14.0):
    win(4.0, y, ZU + 1.0, 1.8, 3.6, (-1, 0))

# ------------------------------------------------------------------ the Mercado Modelo: the old customs house, its rotunda to the bay
MX0, MX1, MY0, MY1 = -38.0, -18.0, -28.0, -12.0
MC, MR = (-28.0, -28.0), 10.0
MH = 12.0
block('market', M['market'], MX0, MX1, MY0, MY1, ZL - 0.3, ZL + MH)
cylinder('marketRotunda', M['market'], MR * S, (MH + 0.3) * S, P(MC[0], MC[1], ZL - 0.3), segs=64)
cylinder('rotundaPlinth', M['white'], (MR + 0.15) * S, 1.0 * S, P(MC[0], MC[1], ZL - 0.3), segs=64)
block('marketPlinth', M['white'], MX0 - 0.15, MX1 + 0.15, MY0, MY1 + 0.15, ZL - 0.3, ZL + 0.7)
for zz, hh in ((ZL + 5.4, 0.5), (ZL + MH - 0.6, 0.7)):  # the band between floors and the cornice
    annulus(f'rotundaBand{zz}', M['white'], (MR + 0.3) * S, (MR - 0.6) * S, G + zz * S, G + (zz + hh) * S, segs=64, center=(P(*MC, 0).x, P(*MC, 0).y))
    for kk, (xa, xb, ya, yb) in enumerate(((MX0 - 0.3, MX0 + 0.6, MY0, MY1 + 0.3), (MX0 - 0.3, MX1 + 0.3, MY1 - 0.6, MY1 + 0.3), (MX1 - 0.6, MX1 + 0.3, MY0, MY1 + 0.3))):
        block(f'marketBand{zz}{kk}', M['white'], xa, xb, ya, yb, zz, zz + hh)
annulus('rotundaParapet', M['white'], (MR + 0.1) * S, (MR - 0.3) * S, G + (ZL + MH + 0.2) * S, G + (ZL + MH + 1.3) * S, segs=64, center=(P(*MC, 0).x, P(*MC, 0).y))
for k, (xa, xb, ya, yb) in enumerate(((MX0 - 0.1, MX0 + 0.3, MY0, MY1 + 0.1), (MX0 - 0.1, MX1 + 0.1, MY1 - 0.3, MY1 + 0.1), (MX1 - 0.3, MX1 + 0.1, MY0, MY1 + 0.1))):
    block(f'marketParapet{k}', M['white'], xa, xb, ya, yb, ZL + MH + 0.2, ZL + MH + 1.3)
block('marketRoof', M['roofFlat'], MX0 + 0.3, MX1 - 0.3, MY0, MY1 - 0.3, ZL + MH, ZL + MH + 0.25)
cylinder('rotundaRoof', M['roofFlat'], (MR - 0.3) * S, 0.2 * S, P(MC[0], MC[1], ZL + MH), segs=64)
block('marketLantern', M['white'], -31.0, -25.0, -24.0, -15.0, ZL + MH, ZL + MH + 2.2)
gable_roof('marketLanternRoof', M['tiles'], -31.3 * S, -24.7 * S, -24.3 * S, -14.7 * S, G + (ZL + MH + 2.2) * S, 1.6 * S, over=0.0, along='y')
for k in range(11):                                    # the rotunda's arches and windows, its pilasters between
    a = math.pi + math.pi * (k + 0.5) / 11
    ca, sa = math.cos(a), math.sin(a)
    x, y = MC[0] + MR * ca, MC[1] + MR * sa
    win(x, y, ZL + 0.6, 2.0, 4.2, (ca, sa), 'round', ARCH)
    win(x, y, ZL + 7.0, 1.4, 2.8, (ca, sa), 'round')
    b = math.pi + math.pi * (k + 1) / 11
    if k < 10:
        box(f'rotundaPilaster{k}', M['white'], P(MC[0] + (MR + 0.1) * math.cos(b), MC[1] + (MR + 0.1) * math.sin(b), ZL + MH / 2), (0.6 * S, 0.6 * S, MH * S), rot_z=b)
for k, y in enumerate((-25.5, -21.5, -17.5, -13.5)):  # the side's arches and windows
    win(MX0, y, ZL + 0.6, 2.2, 4.2, (-1, 0), 'round', ARCH)
    win(MX0, y, ZL + 7.0, 1.4, 2.8, (-1, 0), 'round')
    if k < 3:
        block(f'marketPilaster{k}', M['white'], MX0 - 0.3, MX0 + 0.1, y + 1.7, y + 2.3, ZL, ZL + MH)
block('marketCorner', M['white'], MX0 - 0.35, MX0 + 0.25, MY1 - 0.6, MY1 + 0.2, ZL, ZL + MH)

# ------------------------------------------------------------------ the lower city's old offices along the escarpment's foot
OFFICES = [(-74.0, -64.0, 16.0), (-64.0, -55.0, 21.0), (-55.0, -47.5, 13.0), (-47.5, -42.0, 18.0),
           (24.0, 32.0, 14.0), (32.0, 41.0, 20.0), (41.0, 48.0, 12.0), (48.0, 57.0, 17.0), (57.0, 64.0, 13.0)]
for k, (x0, x1, h) in enumerate(OFFICES):
    y1 = yf((x0 + x1) / 2) - 1.4
    y0 = y1 - 12.0
    if max(math.hypot(xx, yy) for xx in (x0, x1) for yy in (y0, y1)) > 82.0:
        continue
    mat = OFFICE[k % len(OFFICE)]
    block(f'office{k}', mat, x0 + 0.1, x1 - 0.1, y0, y1, ZL - 0.3, ZL + h)
    block(f'officeCornice{k}', M['white'], x0, x1, y0 - 0.3, y1, ZL + h - 0.5, ZL + h + 0.3)
    block(f'officeBase{k}', M['trim'], x0 + 0.05, x1 - 0.05, y0 - 0.15, y1, ZL - 0.3, ZL + 3.6)
    block(f'officeRoof{k}', M['roofFlat'], x0 + 0.4, x1 - 0.4, y0 + 0.3, y1 - 0.3, ZL + h + 0.3, ZL + h + 0.45)
    n = max(2, int((x1 - x0) / 2.6))
    for j in range(n):
        u = x0 + (x1 - x0) * (j + 0.5) / n
        if j == n // 2:
            win(u, y0, ZL + 0.3, 1.6, 2.8, (0, -1), 'round', DOOR)
        else:
            win(u, y0, ZL + 0.3, 1.9, 2.9, (0, -1), 'rect', ARCH)
        zz = ZL + 4.6
        while zz < ZL + h - 2.6:
            win(u, y0, zz, 1.2, 1.9, (0, -1))
            zz += 3.3
    if x1 < 0:
        zz = ZL + 4.6
        while zz < ZL + h - 2.6:
            for yy in (y0 + 3.0, y0 + 7.0, y0 + 11.0):
                win(x0 + 0.1, yy, zz, 1.2, 1.9, (-1, 0))
            zz += 3.3

# ------------------------------------------------------------------ the upper city: the Palácio Rio Branco with its dome on the square
PX0, PX1, PY0, PY1 = 26.0, 44.0, 16.0, 34.0
PH = 14.0
block('palace', M['palace'], PX0, PX1, PY0, PY1, ZU - 0.4, ZU + PH)
block('palacePlinth', M['trim'], PX0 - 0.15, PX1, PY0 - 0.15, PY1, ZU - 0.4, ZU + 1.0)
for zz, hh in ((ZU + 4.6, 0.45), (ZU + PH - 0.7, 0.9)):
    block(f'palaceBand{zz}', M['white'], PX0 - 0.3, PX1, PY0 - 0.3, PY1, zz, zz + hh)
block('palaceParapet', M['white'], PX0 - 0.2, PX1, PY0 - 0.2, PY1, ZU + PH + 0.2, ZU + PH + 1.3)
block('palaceRoof', M['roofFlat'], PX0 + 0.3, PX1 - 0.3, PY0 + 0.3, PY1 - 0.3, ZU + PH + 0.2, ZU + PH + 0.5)
block('palacePortico', M['white'], PX0 - 1.6, PX0, 21.5, 28.5, ZU - 0.4, ZU + PH + 0.2)
outline = [(-3.8, 0.0), (3.8, 0.0), (0.0, 2.2)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(PX0 - 1.7, 25.0 + u, ZU + PH + 0.2 + v)) for u, v in outline], [bm.verts.new(P(PX0 + 1.0, 25.0 + u, ZU + PH + 0.2 + v)) for u, v in outline])
finish('palacePediment', bm, M['white'], smooth_sides=False)
for k, y in enumerate((22.4, 24.0, 26.0, 27.6)):
    column(f'palaceColumn{k}', M['white'], P(PX0 - 2.2, y, 0).x, P(PX0 - 2.2, y, 0).y, G + (ZU + 4.9) * S, (PH - 5.6) * S, 0.35 * S)
DX, DY = PX0 + 6.0, 25.0
cylinder('palaceDrum', M['palace'], 3.4 * S, 3.0 * S, P(DX, DY, ZU + PH + 0.3), segs=40)
cylinder('palaceDrumBand', M['white'], 3.6 * S, 0.5 * S, P(DX, DY, ZU + PH + 3.0), segs=40)
lathe('palaceDome', M['lead'], [(3.5 * S, 0), (3.3 * S, 1.6 * S), (2.6 * S, 3.4 * S), (1.4 * S, 4.6 * S), (0.0, 5.0 * S)], P(DX, DY, ZU + PH + 3.4), segs=40, smooth=True)
cylinder('palaceLantern', M['white'], 0.8 * S, 1.6 * S, P(DX, DY, ZU + PH + 8.2), segs=16)
lathe('palaceLanternCap', M['lead'], [(0.95 * S, 0), (0.0, 1.0 * S)], P(DX, DY, ZU + PH + 9.8), segs=16)
for j in range(5):
    y = PY0 + (PY1 - PY0) * (j + 0.5) / 5
    if 21.0 < y < 29.0:
        continue
    win(PX0, y, ZU + 1.4, 1.5, 2.8, (-1, 0), 'round')
    win(PX0, y, ZU + 6.0, 1.4, 2.6, (-1, 0))
    win(PX0, y, ZU + 9.8, 1.4, 2.4, (-1, 0))
for j in range(5):
    x = PX0 + (PX1 - PX0) * (j + 0.5) / 5
    win(x, PY0, ZU + 1.4, 1.5, 2.8, (0, -1), 'round')
    win(x, PY0, ZU + 6.0, 1.4, 2.6, (0, -1))
    win(x, PY0, ZU + 9.8, 1.4, 2.4, (0, -1))
win(PX0 - 1.6, 25.0, ZU + 0.2, 2.2, 3.8, (-1, 0), 'round', DOOR)
win(PX0 - 1.6, 25.0, ZU + 6.0, 1.6, 2.8, (-1, 0))

# ------------------------------------------------------------------ the white baroque church on its largo, twin towers capped in tiles
CX, CF = -26.0, 32.0                                  # the front's middle and its face
CW, CT = 16.0, 4.2                                    # the front's width, a tower's
block('nave', M['white'], CX - 6.0, CX + 6.0, CF, CF + 22.0, ZU - 0.4, ZU + 14.0)
gable_roof('naveRoof', M['tiles'], (CX - 6.4) * S, (CX + 6.4) * S, (CF + 1.0) * S, (CF + 22.4) * S, G + (ZU + 14.0) * S, 4.2 * S, over=0.0, along='y')
block('front', M['white'], CX - CW / 2 + CT, CX + CW / 2 - CT, CF - 0.6, CF + 1.0, ZU - 0.4, ZU + 15.0)
for s in (-1, 1):
    tx = CX + s * (CW / 2 - CT / 2)
    block(f'tower{s}', M['white'], tx - CT / 2, tx + CT / 2, CF - 0.9, CF + CT - 0.9, ZU - 0.4, ZU + 20.5)
    for zz in (ZU + 6.8, ZU + 15.0):
        block(f'towerCornice{s}{zz}', M['trim'], tx - CT / 2 - 0.25, tx + CT / 2 + 0.25, CF - 1.15, CF + CT - 0.65, zz, zz + 0.6)
    block(f'towerTop{s}', M['trim'], tx - CT / 2 - 0.3, tx + CT / 2 + 0.3, CF - 1.2, CF + CT - 0.6, ZU + 20.5, ZU + 21.2)
    for cx_ in (tx - CT / 2 - 0.1, tx + CT / 2 - 0.3):
        block(f'towerPilaster{s}{cx_}', M['trim'], cx_, cx_ + 0.4, CF - 1.05, CF - 0.75, ZU, ZU + 20.5)
    win(tx, CF - 0.9, ZU + 16.2, 1.5, 3.2, (0, -1), 'round', ARCH)
    win(tx - CT / 2, CF + CT / 2 - 0.9, ZU + 16.2, 1.5, 3.2, (-1, 0), 'round', ARCH)
    win(tx, CF - 0.9, ZU + 9.0, 1.0, 1.8, (0, -1), 'round')
    pyramid(f'towerCap{s}', M['azulejo'], P(tx, CF + CT / 2 - 0.9, 0).x, P(tx, CF + CT / 2 - 0.9, 0).y, G + (ZU + 21.2) * S, (CT + 0.2) * S, 4.6 * S)
    lathe(f'towerBall{s}', M['white'], [(0.0, 0), (0.45 * S, 0.3 * S), (0.0, 0.8 * S)], P(tx, CF + CT / 2 - 0.9, ZU + 25.7), segs=12, smooth=True)
    bar(f'towerCrossV{s}', M['iron'], P(tx, CF + CT / 2 - 0.9, ZU + 26.4), P(tx, CF + CT / 2 - 0.9, ZU + 28.0), 0.15 * S)
    bar(f'towerCrossH{s}', M['iron'], P(tx - 0.5, CF + CT / 2 - 0.9, ZU + 27.4), P(tx + 0.5, CF + CT / 2 - 0.9, ZU + 27.4), 0.15 * S)
# the curved gable between the towers, framed in stone
fw = CW - 2 * CT
gable = [(fw / 2, 0.0), (fw / 2, 0.6), (0.42 * fw, 1.4), (0.3 * fw, 1.9)] + \
        [(0.3 * fw * math.cos(math.pi * k / 10), 1.9 + 2.6 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(-0.3 * fw, 1.9), (-0.42 * fw, 1.4), (-fw / 2, 0.6), (-fw / 2, 0.0)]
for nm, mat, k, d0, d1 in (('gableTrim', M['trim'], 1.0, CF - 0.85, CF + 0.6), ('gable', M['white'], 0.9, CF - 0.95, CF + 0.5)):
    bm = bmesh.new()
    pts = [(u * k, v * k + (1 - k) * 0.6) for u, v in gable]
    add_prism(bm, [bm.verts.new(P(CX + u, d0, ZU + 15.0 + v)) for u, v in pts], [bm.verts.new(P(CX + u, d1, ZU + 15.0 + v)) for u, v in pts])
    finish('church' + nm, bm, mat, smooth_sides=False)
block('frontCornice', M['trim'], CX - fw / 2 - 0.2, CX + fw / 2 + 0.2, CF - 1.1, CF + 0.6, ZU + 14.6, ZU + 15.2)
block('frontBand', M['trim'], CX - fw / 2, CX + fw / 2, CF - 0.9, CF + 0.6, ZU + 6.8, ZU + 7.3)
win(CX, CF - 0.6, ZU, 2.6, 5.0, (0, -1), 'round', DOOR)
for s in (-1, 1):
    win(CX + s * 2.6, CF - 0.6, ZU + 8.4, 1.1, 2.6, (0, -1), 'round')
win(CX, CF - 0.95, ZU + 16.4, 1.4, 1.4, (0, -1), 'round')
block('doorFrame', M['trim'], CX - 2.0, CX + 2.0, CF - 0.9, CF - 0.55, ZU, ZU + 6.0)
for y in (CF + 6.0, CF + 11.0, CF + 16.0, CF + 20.0):
    win(CX - 6.0, y, ZU + 7.5, 1.2, 3.2, (-1, 0), 'round')
block('largo', M['paving'], CX - 11.0, CX + 11.0, 18.5, CF - 0.6, ZU - 0.3, ZU + 0.12)

# ------------------------------------------------------------------ the Pelourinho's colonial houses in their colours
RESERVED = [(-38.0, -14.0, 17.0, 60.0), (-9.0, 25.5, 9.0, 36.0), (25.5, 45.0, 14.0, 35.0)]


def free(x0, x1, y0, y1):
    return not any(x0 < b and x1 > a and y0 < d and y1 > c for a, b, c, d in RESERVED)


def casa(k, x0, x1, yfront, depth, storeys, col):
    h = 3.6 * storeys + 0.8
    wall = WALL[col]
    block(f'casa{k}', wall, x0, x1, yfront, yfront + depth, ZU - 0.4, ZU + h)
    for sx in (x0, x1 - 0.35):
        block(f'casaPilaster{k}{sx}', M['white'], sx, sx + 0.35, yfront - 0.15, yfront + 0.3, ZU, ZU + h)
    block(f'casaCornice{k}', M['white'], x0 - 0.1, x1 + 0.1, yfront - 0.35, yfront + 0.4, ZU + h - 0.4, ZU + h + 0.1)
    block(f'casaBase{k}', M['trim'], x0, x1, yfront - 0.1, yfront + 0.3, ZU - 0.4, ZU + 0.7)
    gable_roof(f'casaRoof{k}', M['tiles'], (x0 - 0.2) * S, (x1 + 0.2) * S, (yfront - 0.5) * S, (yfront + depth + 0.2) * S, G + (ZU + h + 0.1) * S, depth * 0.27 * S, over=0.0, along='x')
    n = max(2, int((x1 - x0) / 2.4))
    for f in range(storeys):
        z0 = ZU + 0.9 + 3.6 * f
        for j in range(n):
            u = x0 + (x1 - x0) * (j + 0.5) / n
            if f == 0 and j == n // 2:
                win(u, yfront, ZU, 1.4, 2.9, (0, -1), 'round', DOOR)
            elif f == 0:
                win(u, yfront, z0 + 0.3, 1.1, 1.9, (0, -1))
            else:
                win(u, yfront, z0, 1.05, 2.3, (0, -1))
                block(f'balcony{k}{f}{j}', M['iron'], u - 0.85, u + 0.85, yfront - 0.75, yfront, z0 - 0.12, z0 + 0.05)
                block(f'balconyRail{k}{f}{j}', M['iron'], u - 0.85, u + 0.85, yfront - 0.78, yfront - 0.68, z0, z0 + 0.95)


ROWS = [(15.0, 10.0, -64.0, -38.0), (15.0, 9.0, -14.0, -9.0), (30.0, 9.0, -66.0, -38.0), (38.0, 9.0, -12.0, 25.0), (48.0, 9.0, -14.0, 24.0),
        (40.0, 9.0, 26.0, 52.0), (16.0, 8.0, 46.0, 60.0), (44.0, 10.0, -52.0, -36.0), (58.0, 8.0, -36.0, 8.0)]
k = 0
for yfront, depth, xa, xb in ROWS:
    x = xa
    while x < xb - 3.0:
        w = min(rng.uniform(5.5, 8.5), xb - x)
        x0, x1 = x, x + w
        corners = [math.hypot(xx, yy) for xx in (x0, x1) for yy in (yfront, yfront + depth)]
        if max(corners) < 64.0 and free(x0, x1, yfront, yfront + depth):
            casa(k, x0 + 0.05, x1 - 0.05, yfront, depth, rng.choice((2, 2, 3, 3, 3, 4)), k % len(COLOURS))
            k += 1
        x += w

# ------------------------------------------------------------------ the bay: Forte São Marcelo and a saveiro
FX, FY = 36.0, -66.0
fc = (P(FX, FY, 0).x, P(FX, FY, 0).y)
annulus('fortRocks', M['rock'], 10.6 * S, 0.1 * S, G + (WL - 0.8) * S, G + (WL + 0.5) * S, segs=48, center=fc)
cylinder('fortBattery', M['fortStone'], 9.6 * S, 3.6 * S, P(FX, FY, WL), segs=64)
annulus('fortParapet', M['fortStone'], 9.8 * S, 9.0 * S, G + (WL + 3.6) * S, G + (WL + 4.6) * S, segs=64, center=fc)
cylinder('fortTower', M['fortStone'], 5.6 * S, 8.6 * S, P(FX, FY, WL), segs=48)
annulus('fortTowerParapet', M['fortStone'], 5.8 * S, 5.1 * S, G + (WL + 8.6) * S, G + (WL + 9.6) * S, segs=48, center=fc)
cylinder('fortTowerTop', M['paving'], 5.1 * S, 0.2 * S, P(FX, FY, WL + 8.5), segs=48)
cylinder('fortSentry', M['white'], 0.9 * S, 2.0 * S, P(FX - 3.6, FY - 3.6, WL + 8.6), segs=16)
lathe('fortSentryDome', M['white'], [(1.0 * S, 0), (0.7 * S, 0.6 * S), (0.0, 1.0 * S)], P(FX - 3.6, FY - 3.6, WL + 10.6), segs=16, smooth=True)
cylinder('fortFlagpole', M['iron'], 0.08 * S, 5.0 * S, P(FX + 1.0, FY + 1.0, WL + 8.7), segs=6)
block('fortFlag', material('flagGreen', '#2e8b3a', 0.7), FX + 1.0, FX + 3.4, FY + 0.98, FY + 1.02, WL + 12.0, WL + 13.6)
for k in range(14):
    a = 2 * math.pi * k / 14
    win(FX + 9.7 * math.cos(a), FY + 9.7 * math.sin(a), WL + 3.7, 0.9, 0.75, (math.cos(a), math.sin(a)), 'rect', ARCH)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    win(FX + 5.6 * math.cos(a), FY + 5.6 * math.sin(a), WL + 5.0, 0.8, 1.3, (math.cos(a), math.sin(a)), 'round', ARCH)

BX, BY = -24.0, -62.0                                 # the saveiro, its hull and gaff sail


def hull(name, x, y, L, W, h, mat):
    bm = bmesh.new()
    rows = []
    for i in range(13):
        t = i / 12
        u = -L / 2 + L * t
        w = W / 2 * math.sin(math.pi * (0.1 + 0.85 * t)) ** 0.6 + 0.05
        rows.append([bm.verts.new(P(x + u, y - w, WL + h)), bm.verts.new(P(x + u, y - w * 0.7, WL - 0.5)), bm.verts.new(P(x + u, y + w * 0.7, WL - 0.5)), bm.verts.new(P(x + u, y + w, WL + h))])
    for A, B in zip(rows, rows[1:]):
        for kk in range(3):
            bm.faces.new((A[kk], A[kk + 1], B[kk + 1], B[kk]))
        bm.faces.new((A[3], A[0], B[0], B[3]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    return finish(name, bm, mat, smooth_sides=False)


hull('saveiroHull', BX, BY, 10.0, 3.0, 1.1, M['hull'])
block('saveiroDeck', M['wood'], BX - 3.8, BX + 3.4, BY - 1.0, BY + 1.0, WL + 0.9, WL + 1.15)
cylinder('saveiroMast', M['wood'], 0.14 * S, 10.5 * S, P(BX + 1.6, BY, WL + 1.0), segs=8)
bm = bmesh.new()
sail = [P(BX + 1.75, BY, WL + 2.2), P(BX - 4.2, BY, WL + 2.6), P(BX - 3.0, BY, WL + 8.6), P(BX + 1.75, BY, WL + 11.0)]
vs = [bm.verts.new(q + Vector((0, 0.05 * S, 0))) for q in sail]
vb = [bm.verts.new(q - Vector((0, 0.05 * S, 0))) for q in sail]
add_prism(bm, vs, vb)
finish('saveiroSail', bm, M['sail'], smooth_sides=False)
bar('saveiroBoom', M['wood'], P(BX + 1.6, BY, WL + 2.2), P(BX - 4.4, BY, WL + 2.6), 0.18 * S)
bar('saveiroGaff', M['wood'], P(BX + 1.6, BY, WL + 11.0), P(BX - 3.2, BY, WL + 8.6), 0.15 * S)
hull('dinghy', -50.0, -50.0, 4.4, 1.6, 0.6, material('dinghyRed', '#c8453a', 0.55))

# ------------------------------------------------------------------ palms, lamps, trees and the green on the escarpment


def palm(name, x, y, z, h, lean):
    pts = [P(x, y, z), P(x + lean * 0.3, y, z + h * 0.35), P(x + lean * 0.75, y + lean * 0.1, z + h * 0.7), P(x + lean, y + lean * 0.15, z + h)]
    tube(name + 'Trunk', M['palm'], pts, 0.28 * S)
    top = pts[-1]
    bm = bmesh.new()
    for kk in range(9):
        a = 2 * math.pi * kk / 9 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for q in range(5):
            t = q / 4
            r = 3.6 * t
            dz = 0.9 * t - 2.3 * t * t
            w = 0.65 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12))
            c = Vector((top.x + ca * r * S, top.y + sa * r * S, top.z + dz * S))
            side = Vector((-sa * w * S, ca * w * S, 0))
            pair = (bm.verts.new(c - side), bm.verts.new(c + side))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


for k, (x, y) in enumerate(((-12.0, -20.0), (-12.0, -33.0), (24.0, -28.0), (36.0, -31.0), (50.0, -27.0), (-46.0, -32.0), (-58.0, -30.0))):
    palm(f'palmLow{k}', x, y, ZL, rng.uniform(8.0, 10.0), rng.uniform(-1.0, 1.0))
for k, (x, y) in enumerate(((-4.0, 24.0), (21.0, 32.0), (-6.0, 33.0))):
    palm(f'palmHigh{k}', x, y, ZU, rng.uniform(8.0, 9.5), rng.uniform(-1.0, 1.0))
for k, x in enumerate((-60.0, -44.0, -8.0, 8.0, 24.0, 40.0, 56.0)):
    y = YQ + 2.0
    cylinder(f'lampPost{k}', M['iron'], 0.1 * S, 4.2 * S, P(x, y, ZL), segs=8)
    lb = bmesh.new()
    bmesh.ops.create_icosphere(lb, subdivisions=2, radius=0.35 * S, matrix=Matrix.Translation(P(x, y, ZL + 4.4)))
    finish(f'lamp{k}', lb, M['bulb'], smooth_all=True)
for k, x in enumerate(range(-70, 72, 7)):
    if math.hypot(x, YQ) < 80.0:
        cylinder(f'bollard{k}', M['iron'], 0.22 * S, 0.7 * S, P(x + 3.5, YQ + 0.6, ZL + 0.12), segs=10)

blobs = {'leaf': [], 'leafDark': []}
for i in range(-80, 81):
    x = i * 1.0 + rng.uniform(-0.4, 0.4)
    if -1.0 < x < 22.0:
        continue
    for t in (0.12, 0.3, 0.48, 0.66, 0.84):
        if rng.random() < 0.45:
            continue
        y = yf(x) + RISE * (t + rng.uniform(-0.06, 0.06))
        if math.hypot(x, y) > 80.0:
            continue
        r = rng.uniform(1.3, 2.4)
        blobs[rng.choice(('leaf', 'leafDark'))].append((P(x, y - r * 0.3, ground(x, y) - r * 0.2), r * S, 0.75))
for k in range(900):                                  # the hillside round the upper city's edge
    a = rng.uniform(0, 2 * math.pi)
    rr = rng.uniform(67.0, 84.0)
    x, y = rr * math.cos(a), rr * math.sin(a)
    if y < yf(x) + RISE + 2 or ground(x, y) < 6.0 or rng.random() < 0.35:
        continue
    r = rng.uniform(1.4, 2.6)
    blobs[rng.choice(('leaf', 'leafDark'))].append((P(x, y, ground(x, y) - r * 0.25), r * S, 0.75))
for name, b in blobs.items():
    blob_cloud('escarpment' + name, M[name], b)
TREES = [(-74.0, 2.0), (-70.0, 12.0), (-68.0, 26.0), (64.0, 12.0), (70.0, 4.0), (62.0, 30.0), (-56.0, 52.0), (40.0, 52.0), (54.0, 44.0), (-66.0, 40.0)]
for k, (x, y) in enumerate(TREES):
    if math.hypot(x, y) > 80.0:
        continue
    tree(f'mango{k}', P(x, y, 0).x, P(x, y, 0).y, h=rng.uniform(8.0, 11.0) * S, r=rng.uniform(3.4, 4.4) * S, mat=rng.choice(('leaf', 'leafDark')), z=G + (ground(x, y) - 0.3) * S)

glazed('windows', WIN, M['white'], depth=0.08 * S)
windows('arches', M['recess'], ARCH, depth=0.1 * S)
glazed('doors', DOOR, M['white'], glass=M['door'], depth=0.1 * S, bars=False)

# ------------------------------------------------------------------ people: queueing at the lower station, on the squares, the walkway and the quay
SPOTS = [(5.0, -19.5, ZL), (7.0, -20.5, ZL), (9.5, -19.0, ZL), (14.0, -21.0, ZL), (17.5, -19.6, ZL), (-6.0, -24.0, ZL), (-2.0, -30.0, ZL), (4.0, -34.0, ZL),
         (-15.0, -38.0, ZL), (18.0, -38.0, ZL), (30.0, -36.0, ZL), (-42.0, -26.0, ZL), (44.0, -24.0, ZL),
         (0.0, 14.0, ZU), (2.0, 20.0, ZU), (8.0, 25.0, ZU), (14.0, 19.0, ZU), (18.0, 28.0, ZU), (-20.0, 24.0, ZU), (-28.0, 21.0, ZU), (-32.0, 26.0, ZU), (-46.0, 27.0, ZU)]
for k, (x, y, zz) in enumerate(SPOTS):
    c = P(x, y, zz)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.46)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('salvador')
