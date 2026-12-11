# The Basilica of Bom Jesus in Old Goa in the high-quality look (hq.py), laid out in metres (the Se
# Cathedral brought nearer and drawn smaller than it is): the church's front of bare red-brown laterite
# in three storeys, its grey basalt pilasters, columns and cornices, the great round-arched main door
# between paired columns and the two lesser doors, the framed windows above and the three round ones in
# the top storey, the carved crown with the Jesuits' IHS in its sunburst between great scrolls; the long
# nave behind under its tiled roof, the Professed House beside it and the square bell tower at the back;
# the white Se Cathedral across the road with its one tower; the lawns with their laterite paths,
# coconut palms, people.
# Run: blender -b --factory-startup -P bom-jesus-goa.py -- bom-jesus-goa-1024.png 1024 bom-jesus-goa.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1605)
S = 0.024
TURN = math.radians(-12.0)

M['laterite'] = cavity(banded(material('laterite', '#83442e', 0.93, vary='#6a3525', vary_scale=9, bump=0.45, bump_scale=260), 'Z', 1 / (0.55 * S), 0.12), 0.02, 0.6)
M['basalt'] = material('goaBasalt', '#b6b1a8', 0.75, vary='#9a948b', vary_scale=18, bump=0.08, bump_scale=240)
M['basaltDark'] = material('goaBasaltDark', '#7f7a73', 0.75, vary='#726d66', vary_scale=18, bump=0.08, bump_scale=240)
M['seWhite'] = material('seWhite', '#f2efe6', 0.62, vary='#e8e4d8', vary_scale=25, bump=0.04, bump_scale=300)
M['seTrim'] = material('seTrim', '#bdb8ad', 0.6)
M['tiles'] = banded(material('goaTiles', '#b85a38', 0.7, vary='#a34e30', vary_scale=40, bump=0.2, bump_scale=300), 'X', 1 / (0.3 * S), 0.3)
M['tilesY'] = banded(material('goaTilesY', '#b85a38', 0.7, vary='#a34e30', vary_scale=40, bump=0.2, bump_scale=300), 'Y', 1 / (0.3 * S), 0.3)
M['path'] = material('lateritePath', '#b0674a', 0.9, vary='#a05b40', vary_scale=40, bump=0.15, bump_scale=300)
M['road'] = material('goaRoad', '#54524f', 0.85, vary='#4b4946', vary_scale=30, bump=0.05, bump_scale=300)
M['line'] = material('goaRoadLine', '#e8e2cf', 0.6)
M['recess'] = material('goaRecess', '#2f2925', 0.85)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
M['bell'] = material('goaBell', '#8a6a3a', 0.35, metallic=0.8)
M['hedge'] = material('goaHedge', '#2f6a30', 0.8, vary='#3a7a36', vary_scale=30, bump=0.4, bump_scale=150)
M['flowerRed'] = material('flowerRed', '#d8443a', 0.7, vary='#e86a4a', vary_scale=40, sss=0.1)
M['flowerYellow'] = material('flowerYellow', '#f0c23a', 0.7, vary='#f4d65a', vary_scale=40, sss=0.1)
M['busWhite'] = material('tourBus', '#f2f2ee', 0.35, coat=0.5)
M['busStripe'] = material('tourBusStripe', '#2a63b5', 0.4, coat=0.5)
M['tyre'] = material('tyre', '#1d1d1f', 0.8)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def xy(x, y):
    p = P(x, y, 0)
    return (p.x, p.y)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


BEFORE = set(bpy.data.objects)
WIN, OPEN, DOOR, BLIND = [], [], [], []


def win(x, y, z, w, h, normal, shape='rect', kind=None):
    (WIN if kind is None else kind).append((*xy(x, y), G + z * S, w * S, h * S, normal, shape))


TRIM = bmesh.new()                                     # every basalt moulding, pilaster and frame, one mesh
COLS = []


def trim(x0, x1, y0, y1, z0, z1):
    cube(TRIM, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0)


def frame_rect(x, y, z, w, h, t=0.35, d=0.25):
    """A basalt frame round an opening in a front facing -y at y."""
    trim(x - w / 2 - t, x + w / 2 + t, y - d, y, z - t, z)
    trim(x - w / 2 - t, x + w / 2 + t, y - d, y, z + h, z + h + t)
    for s in (-1, 1):
        trim(*sorted((x + s * w / 2, x + s * (w / 2 + t))), y - d, y, z, z + h)


def frame_arch(x, y, z, w, h, t=0.4, d=0.3):
    """A basalt frame round a round-headed opening (jambs and archivolt) in a front facing -y at y."""
    r = w / 2
    spring = z + h - r
    for s in (-1, 1):
        trim(*sorted((x + s * r, x + s * (r + t))), y - d, y, z, spring)
    steps = 14
    for k in range(steps):
        a0, a1 = math.pi * k / steps, math.pi * (k + 1) / steps
        quad = [(x + r * math.cos(a0), spring + r * math.sin(a0)), (x + (r + t) * math.cos(a0), spring + (r + t) * math.sin(a0)),
                (x + (r + t) * math.cos(a1), spring + (r + t) * math.sin(a1)), (x + r * math.cos(a1), spring + r * math.sin(a1))]
        add_prism(TRIM, [TRIM.verts.new(P(u, y - d, v)) for u, v in quad], [TRIM.verts.new(P(u, y, v)) for u, v in quad])


def frame_round(x, y, z, r, t=0.35, d=0.25, steps=24):
    """A basalt ring round a round window in a front facing -y at y."""
    for k in range(steps):
        a0, a1 = 2 * math.pi * k / steps, 2 * math.pi * (k + 1) / steps
        quad = [(x + r * math.cos(a0), z + r * math.sin(a0)), (x + (r + t) * math.cos(a0), z + (r + t) * math.sin(a0)),
                (x + (r + t) * math.cos(a1), z + (r + t) * math.sin(a1)), (x + r * math.cos(a1), z + r * math.sin(a1))]
        add_prism(TRIM, [TRIM.verts.new(P(u, y - d, v)) for u, v in quad], [TRIM.verts.new(P(u, y, v)) for u, v in quad])


# ------------------------------------------------------------------ the ground: lawns, the road, laterite paths
RY0, RY1 = -54.0, -47.0                               # the road along the front
RX0, RX1 = -28.0, -22.0                               # the road between Bom Jesus and the Se
slab('roadFront', M['road'], [xy(-90, RY0), xy(90, RY0), xy(90, RY1), xy(-90, RY1)], G, G + 0.08 * S, margin=0.012)
slab('roadSide', M['road'], [xy(RX0, RY1), xy(RX1, RY1), xy(RX1, 90), xy(RX0, 90)], G, G + 0.08 * S, margin=0.012)
for k in range(-12, 12):
    x = k * 7.0 + 2.0
    if not (RX0 - 1 < x < RX1 + 1) and math.hypot(x, (RY0 + RY1) / 2) < 57.0:
        slab(f'roadLine{k}', M['line'], [xy(x, -50.7), xy(x + 3.0, -50.7), xy(x + 3.0, -50.3), xy(x, -50.3)], G + 0.08 * S, G + 0.1 * S, margin=0.012)
FY = -16.0                                            # the basilica's front
PATHS = [[(-2.6, RY1), (2.6, RY1), (2.6, FY - 5.0), (-2.6, FY - 5.0)],                 # to the main door
         [(-14.0, FY - 0.5), (14.0, FY - 0.5), (14.0, FY - 5.0), (-14.0, FY - 5.0)],     # along the front
         [(RX1, -34.5), (-2.6, -34.5), (-2.6, -31.5), (RX1, -31.5)],                     # across from the road
         [(2.6, -34.5), (40.0, -34.5), (40.0, -31.5), (2.6, -31.5)],
         [(14.0, FY - 5.0), (17.0, FY - 5.0), (17.0, -10.0), (14.0, -10.0)]]               # to the Professed House
for k, pts in enumerate(PATHS):
    slab(f'path{k}', M['path'], [xy(x, y) for x, y in pts], G, G + 0.1 * S, margin=0.012)
slab('seForecourt', M['path'], [xy(-62, -19), xy(RX0, -19), xy(RX0, -14), xy(-62, -14)], G, G + 0.1 * S, margin=0.012)

# ------------------------------------------------------------------ the basilica's front: three storeys of laterite, basalt orders
FX = 12.0                                             # half the front's width
Z1, Z2, Z3, ZC = 9.0, 16.0, 21.5, 22.4                # the storeys' tops and the cornice's
FD = 1.2                                              # the front wall's thickness
block('front', M['laterite'], -FX, FX, FY, FY + FD, 0.0, ZC)
trim(-FX - 0.4, FX + 0.4, FY - 0.5, FY + FD, 0.0, 0.8)                       # the plinth
for z0, z1, out in ((Z1, Z1 + 1.0, 0.7), (Z2, Z2 + 0.8, 0.6), (Z3, ZC, 0.8)):  # the entablatures
    trim(-FX - out * 0.6, FX + out * 0.6, FY - out, FY + FD, z0, z1)
    trim(-FX - out * 0.6 - 0.2, FX + out * 0.6 + 0.2, FY - out - 0.2, FY + FD, z1 - 0.25, z1)
PIL = (-FX + 0.5, -6.6, -3.6, 3.6, 6.6, FX - 0.5)     # the pilasters' lines
for k, x in enumerate(PIL):
    w = 1.0 if abs(x) > 4 else 0.8
    for z0, z1 in ((0.8, Z1), (Z1 + 1.0, Z2), (Z2 + 0.8, Z3)):
        trim(x - w / 2, x + w / 2, FY - 0.35, FY, z0, z1)
        trim(x - w / 2 - 0.2, x + w / 2 + 0.2, FY - 0.5, FY, z1 - 0.5, z1)        # the capitals
        trim(x - w / 2 - 0.15, x + w / 2 + 0.15, FY - 0.45, FY, z0, z0 + 0.4)     # the bases
# the ground storey: the great door between paired columns, the two lesser doors
win(0.0, FY, 0.8, 3.6, 6.6, (0, -1), 'round', DOOR)
frame_arch(0.0, FY, 0.8, 3.6, 6.6, t=0.5)
for x in (-2.75, -2.05, 2.05, 2.75):
    COLS.append((x, FY - 0.6, 0.8, Z1 - 0.8 - 0.8, 0.3))
trim(-3.3, 3.3, FY - 1.0, FY, Z1 - 0.8, Z1)                                   # the columns' entablature
for s in (-1, 1):
    win(s * 9.3, FY, 0.8, 2.4, 5.0, (0, -1), 'round', DOOR)
    frame_arch(s * 9.3, FY, 0.8, 2.4, 5.0, t=0.4)
    trim(s * 9.3 - 2.0, s * 9.3 + 2.0, FY - 0.45, FY, 6.4, 6.8)              # the cornice over each lesser door
    win(s * 9.3, FY, 7.0, 1.1, 1.3, (0, -1), 'rect', OPEN)                    # the little window over it
# the second storey: the framed windows, the middle one larger with its balcony
win(0.0, FY, Z1 + 1.9, 2.4, 3.6, (0, -1), 'rect')
frame_rect(0.0, FY, Z1 + 1.9, 2.4, 3.6, t=0.45)
trim(-2.2, 2.2, FY - 0.6, FY + 0.1, Z1 + 5.95, Z1 + 6.35)                     # the pediment's lintel
for s in (-1, 1):
    COLS.append((s * 1.75, FY - 0.55, Z1 + 1.6, 4.3, 0.2))
    win(s * 9.3, FY, Z1 + 2.2, 1.8, 3.0, (0, -1), 'rect')
    frame_rect(s * 9.3, FY, Z1 + 2.2, 1.8, 3.0)
    trim(s * 9.3 - 1.6, s * 9.3 + 1.6, FY - 0.5, FY, Z1 + 5.4, Z1 + 5.75)
    win(s * 5.1, FY, Z1 + 2.6, 1.0, 2.0, (0, -1), 'rect', OPEN)              # the narrow windows beside the middle bay
trim(-2.0, 2.0, FY - 1.4, FY, Z1 + 1.0, Z1 + 1.5)                             # the balcony
for k in range(9):
    COLS.append((-1.8 + k * 0.45, FY - 1.2, Z1 + 1.5, 0.9, 0.09))
trim(-2.0, 2.0, FY - 1.4, FY, Z1 + 2.4, Z1 + 2.6)
# the third storey: three round windows in their basalt rings
for x, r in ((0.0, 1.5), (-9.3, 1.05), (9.3, 1.05)):
    cylinder(f'roundGlass{x:.0f}', M['window'], r * S, 0.1 * S, (0, 0, 0), segs=24,
             matrix=Matrix.Translation(P(x, FY - 0.02, (Z2 + Z3) / 2 + 0.4)) @ Matrix.Rotation(math.radians(90.0), 4, 'X'))
    frame_round(x, FY, (Z2 + Z3) / 2 + 0.4, r * 1.02, t=0.4)
for s in (-1, 1):
    win(s * 5.1, FY, Z2 + 1.8, 0.9, 1.8, (0, -1), 'rect', OPEN)

# ------------------------------------------------------------------ the crown: the carved panel with the IHS between great scrolls
CW, CZ = 5.8, ZC + 5.6                                # its half width and the height of its top
block('crown', M['laterite'], -CW, CW, FY + 0.1, FY + FD, ZC, CZ)
trim(-CW - 0.3, CW + 0.3, FY - 0.3, FY + FD, CZ - 0.5, CZ)
trim(-CW - 0.5, CW + 0.5, FY - 0.45, FY + FD, CZ - 0.15, CZ + 0.15)
for x in (-CW + 0.4, CW - 0.4):
    trim(x - 0.45, x + 0.45, FY - 0.25, FY + 0.1, ZC, CZ - 0.5)
for x in (-3.9, 3.9):                                  # the carved side panels
    for z in (ZC + 1.0, ZC + 3.0):
        trim(x - 1.0, x + 1.0, FY - 0.15, FY + 0.1, z, z + 1.4)
        trim(x - 0.6, x + 0.6, FY - 0.3, FY - 0.1, z + 0.3, z + 1.1)
# the IHS: a sunburst in a ring, the letters in relief
IZ = ZC + 2.8
frame_round(0.0, FY + 0.1, IZ, 1.7, t=0.45, d=0.45)
cylinder('ihsDisc', M['basaltDark'], 1.72 * S, 0.3 * S, (0, 0, 0), segs=32,
         matrix=Matrix.Translation(P(0.0, FY - 0.05, IZ)) @ Matrix.Rotation(math.radians(90.0), 4, 'X'))
for k in range(16):
    a = 2 * math.pi * k / 16
    r1 = 2.6 if k % 2 == 0 else 2.25
    p0, p1 = (2.15 * math.cos(a), 2.15 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a))
    bar(f'ray{k}', M['basalt'], P(p0[0], FY - 0.2, IZ + p0[1]), P(p1[0], FY - 0.2, IZ + p1[1]), 0.22 * S)
for x0 in (-0.95, 0.65):                               # I and S as bars, H between
    trim(x0 - 0.13, x0 + 0.13, FY - 0.45, FY - 0.2, IZ - 0.55, IZ + 0.55)
for x in (-0.35, 0.05):
    trim(x - 0.11, x + 0.11, FY - 0.45, FY - 0.2, IZ - 0.55, IZ + 0.55)
trim(-0.3, 0.0, FY - 0.45, FY - 0.2, IZ - 0.08, IZ + 0.08)
trim(-0.2, 0.2, FY - 0.45, FY - 0.2, IZ + 0.75, IZ + 0.95)                     # the cross over the H
trim(-0.06, 0.06, FY - 0.45, FY - 0.2, IZ + 0.55, IZ + 1.25)
# the great scrolls down either side of the crown, and the pinnacles at the front's corners
for s in (-1, 1):
    bm = bmesh.new()
    pts = []
    for k in range(25):
        t = k / 24
        u = CW + 3.6 * t                                # out from the crown
        v = CZ - 1.0 - (CZ - 1.0 - ZC) * (t ** 0.7)     # down to the cornice
        pts.append((s * u, v))
    for k in range(24):
        (u0, v0), (u1, v1) = pts[k], pts[k + 1]
        quad = [(u0, ZC), (u0, v0), (u1, v1), (u1, ZC)]
        add_prism(bm, [bm.verts.new(P(u, FY + 0.15, v)) for u, v in quad], [bm.verts.new(P(u, FY + FD - 0.15, v)) for u, v in quad])
    finish(f'scrollWall{s}', bm, M['laterite'], smooth_sides=False)
    for k in range(24):
        (u0, v0), (u1, v1) = pts[k], pts[k + 1]
        bar(f'scrollEdge{s}{k}', M['basalt'], P(u0, FY - 0.05, v0 + 0.15), P(u1, FY - 0.05, v1 + 0.15), 0.5 * S)
    cylinder(f'volute{s}', M['basalt'], 0.85 * S, 0.6 * S, (0, 0, 0), segs=20,
             matrix=Matrix.Translation(P(s * (CW + 3.5), FY - 0.4, ZC + 0.85)) @ Matrix.Rotation(math.radians(90.0), 4, 'X'))
    cylinder(f'voluteTop{s}', M['basalt'], 0.65 * S, 0.6 * S, (0, 0, 0), segs=20,
             matrix=Matrix.Translation(P(s * (CW + 0.4), FY - 0.4, CZ - 1.0)) @ Matrix.Rotation(math.radians(90.0), 4, 'X'))
    for x in (s * (FX - 0.5), s * 6.6):
        cube(TRIM, x, FY + 0.3, ZC + 0.5, 1.3, 1.3, 1.0)
        lathe(f'pinnacle{x:.1f}', M['basalt'], [(0.5 * S, 0), (0.42 * S, 0.5 * S), (0.18 * S, 1.4 * S), (0.3 * S, 1.7 * S), (0.0, 2.6 * S)],
              P(x, FY + 0.3, ZC + 1.0), segs=8)
for z0, z1, w in ((CZ + 0.15, CZ + 1.1, 1.4), (CZ + 1.1, CZ + 1.5, 0.9)):     # the little pedestal and the cross on top
    trim(-w, w, FY + 0.1, FY + FD, z0, z1)
bar('crossV', M['basalt'], P(0.0, FY + 0.6, CZ + 1.5), P(0.0, FY + 0.6, CZ + 4.0), 0.3 * S)
bar('crossH', M['basalt'], P(-0.8, FY + 0.6, CZ + 3.2), P(0.8, FY + 0.6, CZ + 3.2), 0.3 * S)

# ------------------------------------------------------------------ the nave, its side doors and windows, the chancel; the tiled roofs
NX, NY1, NH = 8.6, 24.0, 17.5
block('nave', M['laterite'], -NX, NX, FY + FD, NY1, 0.0, NH)
for s in (-1, 1):
    trim(*sorted((s * NX, s * (NX + 0.35))), FY + FD, NY1, NH - 0.9, NH)
    trim(*sorted((s * NX, s * (NX + 0.3))), FY + FD, NY1, 0.0, 0.8)
    for y in (FY + 7.0, FY + 15.0, FY + 23.0, FY + 31.0, FY + 39.0, FY + 47.0):
        if y > NY1 - 2:
            continue
        trim(*sorted((s * NX, s * (NX + 0.7))), y - 0.6, y + 0.6, 0.0, NH - 0.9)     # the buttresses
    for y in (FY + 11.0, FY + 19.0, FY + 27.0, FY + 35.0, FY + 43.0):
        if y > NY1 - 3:
            continue
        win(s * NX, y, 11.0, 1.6, 3.4, (s, 0), 'round')
gable_roof('naveRoof', M['tilesY'], -(NX + 0.6) * S, (NX + 0.6) * S, (FY + FD - 0.2) * S, (NY1 + 0.6) * S, G + NH * S, 5.2 * S, over=0.0, along='y')
win(-NX, FY + 19.0, 0.8, 2.2, 4.6, (-1, 0), 'round', DOOR)                       # the north door
block('chancel', M['laterite'], -6.6, 6.6, NY1, NY1 + 9.0, 0.0, 15.0)
gable_roof('chancelRoof', M['tilesY'], -7.1 * S, 7.1 * S, (NY1 - 0.2) * S, (NY1 + 9.5) * S, G + 15.0 * S, 4.2 * S, over=0.0, along='y')
block('sacristy', M['laterite'], -NX - 6.0, -NX, NY1 - 8.0, NY1 + 5.0, 0.0, 8.5)
hip_roof('sacristyRoof', M['tiles'], (-NX - 3.0) * S, (NY1 - 1.5) * S, G + 8.5 * S, 7.0 * S, 14.0 * S, 2.6 * S, over=0.01)
win(-NX - 6.0, NY1 - 4.0, 2.8, 1.4, 2.4, (-1, 0))
win(-NX - 6.0, NY1 + 2.0, 2.8, 1.4, 2.4, (-1, 0))

# ------------------------------------------------------------------ the Professed House beside it and the bell tower at the back
HX0, HX1, HY0, HY1, HH = NX, 32.0, -10.0, 24.0, 12.5
block('casaProfessa', M['laterite'], HX0, HX1, HY0, HY1, 0.0, HH)
trim(HX0, HX1, HY0 - 0.35, HY0, 0.0, 0.7)
trim(HX0, HX1, HY0 - 0.5, HY0, 6.2, 6.6)
trim(HX0, HX1, HY0 - 0.6, HY0, HH - 0.8, HH)
hip_roof('casaRoof', M['tiles'], (HX0 + HX1) / 2 * S, (HY0 + HY1) / 2 * S, G + HH * S, (HX1 - HX0 + 1.4) * S, (HY1 - HY0 + 1.4) * S, 4.6 * S, over=0.0)
for k in range(7):
    x = HX0 + 2.6 + k * (HX1 - HX0 - 5.2) / 6
    if k == 3:
        win(x, HY0, 0.7, 2.4, 4.2, (0, -1), 'round', DOOR)
        frame_arch(x, HY0, 0.7, 2.4, 4.2, t=0.35)
    else:
        win(x, HY0, 1.6, 1.4, 2.8, (0, -1))
        frame_rect(x, HY0, 1.6, 1.4, 2.8, t=0.3)
    win(x, HY0, 7.6, 1.4, 2.8, (0, -1))
    frame_rect(x, HY0, 7.6, 1.4, 2.8, t=0.3)
for k in range(6):                                     # the side towards the camera's right, its windows
    y = HY0 + 3.0 + k * (HY1 - HY0 - 6.0) / 5
    win(HX1, y, 1.6, 1.4, 2.8, (1, 0))
    win(HX1, y, 7.6, 1.4, 2.8, (1, 0))
TX0, TX1, TY0, TY1 = 10.0, 17.5, NY1 + 1.0, NY1 + 8.5
block('bellTower', M['laterite'], TX0, TX1, TY0, TY1, 0.0, 27.0)
for z in (HH, 20.0, 27.0):
    trim(TX0 - 0.4, TX1 + 0.4, TY0 - 0.4, TY1 + 0.4, z - 0.7, z)
for x in (TX0 + 0.3, TX1 - 0.3):
    trim(x - 0.35, x + 0.35, TY0 - 0.25, TY0, HH, 27.0)
for y in (TY0 + 0.3, TY1 - 0.3):
    trim(TX1, TX1 + 0.25, y - 0.35, y + 0.35, HH, 27.0)
for n, (x, y) in (((0, -1), ((TX0 + TX1) / 2, TY0)), ((1, 0), (TX1, (TY0 + TY1) / 2)), ((-1, 0), (TX0, (TY0 + TY1) / 2))):
    win(x, y, 21.0, 2.6, 4.6, n, 'round', OPEN)
    win(x, y, 14.0, 1.2, 3.0, n, 'round', OPEN)
cylinder('bell', M['bell'], 0.9 * S, 1.4 * S, P((TX0 + TX1) / 2, (TY0 + TY1) / 2, 22.6), segs=16, r2=0.4 * S)
pyramid('towerCap', M['tiles'], (TX0 + TX1) / 2 * S, (TY0 + TY1) / 2 * S, G + 27.0 * S, (TX1 - TX0 + 1.0) * S, 4.2 * S)
lathe('towerFinial', M['basalt'], [(0.3 * S, 0), (0.0, 1.6 * S)], P((TX0 + TX1) / 2, (TY0 + TY1) / 2, 31.0), segs=8)

# ------------------------------------------------------------------ the Se Cathedral across the road, its one tower, white
SX0, SX1, SY0, SY1, SH = -56.0, -33.0, -12.0, 18.0, 15.0
block('se', M['seWhite'], SX0, SX1, SY0, SY1, 0.0, SH)
block('seFront', M['seWhite'], SX0, SX1 - 7.0, SY0 - 1.0, SY0, 0.0, SH + 4.0)
gable_roof('seRoof', M['tilesY'], (SX0 - 0.5) * S, (SX1 + 0.5) * S, (SY0 + 0.5) * S, (SY1 + 0.6) * S, G + SH * S, 5.0 * S, over=0.0, along='y')
SE = bmesh.new()
for z0, z1 in ((0.0, 0.7), (7.0, 7.6), (SH - 0.7, SH), (SH + 3.4, SH + 4.0)):
    cube(SE, (SX0 + SX1 - 7.0) / 2, SY0 - 1.25, (z0 + z1) / 2, SX1 - 7.0 - SX0 + 0.6, 0.5, z1 - z0)
for x in (SX0 + 0.4, SX0 + 5.6, SX0 + 10.4, SX1 - 7.4):
    cube(SE, x, SY0 - 1.15, (SH + 4.0) / 2, 0.8, 0.3, SH + 4.0)
for x in (SX0 + 3.0, SX0 + 8.0, SX0 + 13.0):
    w, h = (2.6, 5.0) if abs(x - (SX0 + 8.0)) < 1 else (2.0, 4.2)
    win(x, SY0 - 1.0, 0.7, w, h, (0, -1), 'round', DOOR)
    win(x, SY0 - 1.0, 9.0, 1.4, 2.6, (0, -1), 'round')
win(SX0 + 8.0, SY0 - 1.0, SH + 0.6, 1.4, 1.4, (0, -1), 'round', OPEN)
for k in range(5):                                     # the long side towards the camera
    y = SY0 + 3.0 + k * 6.0
    cube(SE, SX0 - 0.25, y, (SH - 0.7) / 2, 0.5, 0.9, SH - 0.7)
    win(SX0, y + 3.0, 9.0, 1.4, 2.8, (-1, 0), 'round')
    win(SX0, y + 3.0, 2.0, 1.2, 2.6, (-1, 0))
QX0, QX1, QY0, QY1 = SX1 - 7.0, SX1, SY0 - 1.0, SY0 + 6.0   # the tower on the front's south corner
block('seTower', M['seWhite'], QX0, QX1, QY0, QY1, 0.0, 30.0)
for z in (SH, 23.0, 30.0):
    cube(SE, (QX0 + QX1) / 2, (QY0 + QY1) / 2, z - 0.35, QX1 - QX0 + 0.6, QY1 - QY0 + 0.6, 0.7)
for n, (x, y) in (((0, -1), ((QX0 + QX1) / 2, QY0)), ((1, 0), (QX1, (QY0 + QY1) / 2)), ((-1, 0), (QX0, (QY0 + QY1) / 2))):
    win(x, y, 24.2, 2.6, 4.4, n, 'round', OPEN)
    win(x, y, 17.0, 1.4, 3.2, n, 'round', OPEN)
cylinder('seBell', M['bell'], 1.0 * S, 1.6 * S, P((QX0 + QX1) / 2, (QY0 + QY1) / 2, 25.6), segs=16, r2=0.45 * S)
pyramid('seTowerCap', M['tiles'], (QX0 + QX1) / 2 * S, (QY0 + QY1) / 2 * S, G + 30.0 * S, (QX1 - QX0 + 0.8) * S, 3.4 * S)
finish('seTrim', SE, M['seTrim'], smooth_sides=False)

# ------------------------------------------------------------------ the gardens: hedges along the path, flower beds; the car park and its buses; stalls
HEDGE = bmesh.new()
for s in (-1, 1):
    for y0, y1 in ((RY1 + 1.0, -34.5 - 0.6), (-31.5 + 0.6, FY - 5.0 - 0.6)):
        cube(HEDGE, s * 3.3, (y0 + y1) / 2, 0.45, 0.8, y1 - y0, 0.9)
finish('hedges', HEDGE, M['hedge'], smooth_sides=False)
BEDS = {'flowerRed': [], 'flowerYellow': [], 'hedge': []}
for s in (-1, 1):
    for x0, x1, y0, y1 in ((s * 6.0, s * 13.0, -29.5, -22.5), (s * 6.0, s * 13.0, -44.0, -37.5)):
        x0, x1 = sorted((x0, x1))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for k in range(70):
            a, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random())
            x, y = cx + r * (x1 - x0) / 2 * math.cos(a), cy + r * (y1 - y0) / 2 * math.sin(a)
            kind = 'hedge' if r > 0.85 else ('flowerRed' if (k + (s > 0)) % 3 else 'flowerYellow')
            BEDS[kind].append((P(x, y, 0.3), rng.uniform(0.35, 0.5) * S, 0.8))
for kind, blobs in BEDS.items():
    blob_cloud(f'beds{kind}', M[kind], blobs, subdivisions=2)
slab('carPark', M['road'], [xy(16.0, -45.0), xy(44.0, -45.0), xy(44.0, -37.0), xy(16.0, -37.0)], G, G + 0.08 * S, margin=0.012)
for k, x0 in enumerate((17.0, 29.5)):                  # two tour buses, nose to the east
    y0, L, Wd = -40.5, 11.0, 1.25
    block(f'tour{k}', M['busWhite'], x0, x0 + L, y0 - Wd, y0 + Wd, 0.5, 3.4)
    block(f'tourStripe{k}', M['busStripe'], x0 - 0.02, x0 + L + 0.02, y0 - Wd - 0.02, y0 + Wd + 0.02, 1.2, 1.5)
    block(f'tourGlass{k}', M['window'], x0 + 0.3, x0 + L + 0.03, y0 - Wd - 0.03, y0 + Wd + 0.03, 1.9, 3.0)
    for wx in (x0 + 2.0, x0 + L - 2.4):
        for sd in (-1, 1):
            cylinder(f'tourWheel{k}{wx:.0f}{sd}', M['tyre'], 0.5 * S, 0.3 * S, (0, 0, 0), segs=16,
                     matrix=Matrix.Translation(P(wx, y0 + sd * (Wd - 0.1), 0.5)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, -0.15 * S)))
for k, (x, c) in enumerate(((20.0, 'red'), (24.5, 'white'), (29.0, 'blue'), (33.5, 'yellow'), (38.0, 'white'))):   # cars
    y = -43.4
    block(f'car{k}', M[c], x - 2.1, x + 2.1, y - 0.9, y + 0.9, 0.3, 1.0)
    block(f'carCab{k}', M['window'], x - 1.2, x + 0.9, y - 0.8, y + 0.8, 1.0, 1.5)
    block(f'carTop{k}', M[c], x - 1.1, x + 0.8, y - 0.75, y + 0.75, 1.5, 1.6)
for k, (x, c) in enumerate(((-19.0, 'red'), (-14.5, 'yellow'), (-10.0, 'blue'))):  # souvenir stalls by the road
    y = -44.5
    block(f'stall{k}', M['door'], x - 1.5, x + 1.5, y - 0.8, y + 0.8, 0.0, 1.0)
    for sx in (-1, 1):
        block(f'stallPost{k}{sx}', M['door'], x + sx * 1.45 - 0.06, x + sx * 1.45 + 0.06, y - 0.06, y + 0.06, 1.0, 2.4)
    gable_roof(f'stallRoof{k}', M[c], (x - 1.8) * S, (x + 1.8) * S, (y - 1.2) * S, (y + 1.2) * S, G + 2.4 * S, 0.7 * S, over=0.0, along='x')
for k, (x, y) in enumerate(((-16.0, 46.0), (24.0, 44.0), (42.0, 30.0), (-30.0, 40.0), (6.0, 50.0))):   # rain trees behind
    if math.hypot(x, y) < 56.0:
        tree(f'rainTree{k}', *xy(x, y), h=rng.uniform(10.0, 13.0) * S, r=rng.uniform(5.0, 6.5) * S, mat='leaf', z=G)

# ------------------------------------------------------------------ coconut palms, people
finish('basaltTrim', TRIM, M['basalt'], smooth_sides=False)
for k, (x, y, z0, h, r) in enumerate(COLS):
    column(f'col{k}', M['basalt'], *xy(x, y), G + z0 * S, h * S, r * S, segs=12)


def palm(name, x, y, h, lean):
    pts = [P(x, y, 0), P(x + lean * 0.3, y, h * 0.35), P(x + lean * 0.75, y + lean * 0.1, h * 0.7), P(x + lean, y + lean * 0.15, h)]
    tube(name + 'Trunk', M['palm'], pts, 0.26 * S)
    top = pts[-1]
    bm = bmesh.new()
    for kk in range(9):
        a = 2 * math.pi * kk / 9 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for q in range(5):
            t = q / 4
            r = 3.8 * t
            dz = 0.9 * t - 2.4 * t * t
            w = 0.65 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12))
            c = Vector((top.x + ca * r * S, top.y + sa * r * S, top.z + dz * S))
            side = Vector((-sa * w * S, ca * w * S, 0))
            pair = (bm.verts.new(c - side), bm.verts.new(c + side))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


FRONTS = [(-FX, FX, FY), (SX0, SX1, SY0 - 1.0), (HX0, HX1, HY0)]
RESERVED = [(15.0, 45.0, -46.0, -36.0), (-21.0, -8.0, -46.0, -43.0), (-14.0, 14.0, -45.0, -21.0), (-NX - 7, HX1 + 2, FY - 6, NY1 + 12), (SX0 - 2, SX1 + 2, SY0 - 4, SY1 + 2), (RX0 - 1, RX1 + 1, RY1 - 1, 90), (-90, 90, RY0 - 1, RY1 + 1)]
PALMS = []
for _ in range(1500):
    x, y = rng.uniform(-60, 60), rng.uniform(-60, 60)
    if math.hypot(x, y) > 57 or any(a <= x <= b and c <= y <= d for a, b, c, d in RESERVED):
        continue
    if any(math.hypot(x - u, y - v) < 5.2 for u, v in PALMS):
        continue
    if any(min(xx for xx, _ in pts) - 1.5 <= x <= max(xx for xx, _ in pts) + 1.5 and min(yy for _, yy in pts) - 1.5 <= y <= max(yy for _, yy in pts) + 1.5 for pts in PATHS):
        continue
    if any(0 < fy - y < 32 and x0 - 4 < x + 0.36 * (fy - y) < x1 + 4 for x0, x1, fy in FRONTS):
        continue                                       # keep the fronts in view
    PALMS.append((x, y))
for k, (x, y) in enumerate(PALMS[:46]):
    palm(f'palm{k}', x, y, rng.uniform(11.0, 15.0), rng.uniform(-1.5, 1.5))

SPOTS = [(-1.0, -44.0), (1.2, -40.0), (-0.6, -30.0), (1.5, -24.0), (-6.0, -19.5), (5.0, -19.0), (10.0, -19.5), (-10.5, -20.0), (-15.0, -33.0),
         (12.0, -33.0), (24.0, -32.8), (15.5, -12.0), (-0.5, -18.5), (-50.0, -16.5), (-44.0, -17.0), (-36.0, -16.0)]
for k, (x, y) in enumerate(SPOTS):
    c = P(x, y, 0.1)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.68)

glazed('windows', WIN, M['basaltDark'], glass=M['window'], depth=0.08 * S)
windows('openings', M['recess'], OPEN, depth=0.12 * S)
glazed('doors', DOOR, M['basaltDark'], glass=M['door'], depth=0.12 * S, bars=False)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('bom-jesus-goa')
