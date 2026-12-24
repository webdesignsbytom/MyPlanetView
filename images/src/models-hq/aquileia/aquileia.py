# Aquileia in the high-quality look (hq.py, parts.py, scenery.py): the Patriarchal Basilica and the Roman town.
# The basilica's long Romanesque nave and aisles of coursed warm stone under terracotta roofs, their walls divided
# by lesenes, a Lombard band of little arches under every eave, round-arched windows in pale stone frames; the west
# gable with its rose window and the little arches stepping up its rake; the transept and the apse with its
# colonnettes and frieze. Before the west front the porch, open in round arches on columns, joining it to the
# two-storey Chiesa dei Pagani, and beyond it the broken octagon of the baptistery's walls round its sunken font.
# Beside it the campanile, 73 metres of big pale blocks from the Roman amphitheatre: quoins at its corners, string
# courses over Lombard bands dividing its stages, slit windows, the belfry's paired arches on colonnettes in their
# recessed arch, an octagonal drum and the stone cone laid in courses with its cross. In front, sunk a little in
# the lawn behind grassy banks, the Roman forum's paving and its re-erected columns with their bases and leafy
# capitals, a stretch of architrave on them, fallen drums and the stumps of the far colonnade; to the west the low
# walls of excavated houses with a mosaic floor laid bare. The cypress alley behind the basilica, groves of trees
# beyond and at the sides, the lawn rolling a little with drifts; visitors on the piazza, in the forum and the ruins.
# Run: blender -b --factory-startup -P aquileia.py -- aquileia-1024.png 1024 aquileia.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.024
PA = Plan(S)
TH = math.radians(-20.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.38, 0.2                      # the basilica's frame origin on the tile
CAMP = (-38.0, 17.0)                    # the campanile's centre
BAPT = (-53.0, 0.0)                     # the baptistery's octagon
FORUM_Y = -34.0
STUMPS = (-21.0, -12.0, -3.0, 6.0, 15.0, 24.0)
rng = random.Random(3575761)


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


def N(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


APRONS = [(-61.0, 36.0, -16.0, 18.0), (CAMP[0] - 8.0, CAMP[0] + 8.0, 12.0, 26.0)]   # paving round the buildings
FORUM = (-30.0, 30.0, FORUM_Y - 14.0, FORUM_Y + 4.0)                                   # the sunken forum
HOUSES = (-62.0, -36.0, -40.0, -22.0)                                                  # the excavated houses, sunk too
SINK = 0.9                                                                             # metres below the lawn


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def sd_rect(u, v, r):
    """Signed distance from a rectangle's edge (metres, negative inside)."""
    dx = max(r[0] - u, u - r[1])
    dy = max(r[2] - v, v - r[3])
    if dx < 0 and dy < 0:
        return max(dx, dy)
    return math.hypot(max(dx, 0.0), max(dy, 0.0))


def lawn(x, y):
    """The lawn rolling a little, rising behind the basilica, down to the base's top at the rim."""
    u, v = to_local(x, y)
    z = 0.6 * N(x * 2.2, y * 2.2, 1.0) + 0.25 * N(x * 5.0, y * 5.0, 2.0) + 1.2 * sst(30.0, 55.0, v)
    return S * z * (1.0 - sst(1.15, 1.45, math.hypot(x, y)))


class Site:
    """The piazza's paving round the buildings, the forum's great slabs and the houses' floors, both sunk behind
    grassy banks."""
    order = 0

    def __init__(self, land):
        self.pave = land.mat(ashlar('aqPaving', '#bcb5a6', '#a39c8e', '#c6bfb0', 1.0, 0.7, S))
        self.slabs = land.mat(ashlar('aqSlabs', '#cfc8b8', '#aca596', '#d8d1c2', 2.4, 1.6, S))
        self.dirt = land.mat(material('aqDig', '#a69a83', 0.95, vary='#998d76', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.1 * S)))

    def sink(self, u, v):
        d = min(sd_rect(u, v, FORUM), sd_rect(u, v, HOUSES))
        return SINK * (1.0 - sst(-1.0, 1.6, d))

    def shape(self, x, y, z):
        u, v = to_local(x, y)
        return z - S * self.sink(u, v)

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if sd_rect(u, v, FORUM) < -1.2:
            if abs(v - FORUM_Y) < 4.2 + 1.3 * N(u * 0.25, 1.0, 3.0) and abs(u) < 27.0 + 2.0 * N(v * 0.3, 2.0, 3.0):
                return self.slabs                                                 # the paving left round the colonnade
            if any(math.hypot(u - sx, v - (FORUM_Y - 12.0)) < 1.9 + 0.5 * N(u, v, 4.0) for sx in STUMPS):
                return self.slabs
            return None
        if sd_rect(u, v, HOUSES) < -1.2:
            if abs(v + 29.0) < 1.1 or (-56.4 < u < -46.6 and -37.4 < v < -30.6):
                return self.dirt                                                  # the gravel walk through the dig, round the mosaic
            return None
        if any(in_rect(u, v, r) for r in APRONS):
            return self.pave
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.5
        return not (in_rect(u, v, FORUM, m) or in_rect(u, v, HOUSES, m) or any(in_rect(u, v, q, m) for q in APRONS))

    def dress(self):
        pass


land = Land(base=lawn, grass=('#6f9443', '#80a14f'), earth='#7d6a4f')
site = land.add(Site(land))
land.build(rings=320, segs=1000)
ZC = land.z(OX, OY)


def zl(u, v):
    """The ground's height in metres at a local spot, from the basilica's own level."""
    return (land.z(*to_tile(u, v)) - ZC) / S


# ------------------------------------------------------------------ materials
STONE = cavity(rubble('aqStone', '#cdb995', '#8a7a60', 0.9, 0.38, S, vary='#dccaa6'), 0.03, 0.55)
STONE2 = cavity(rubble('aqStone2', '#c4ad88', '#83735a', 0.45, 0.22, S, vary='#d3bd97'), 0.03, 0.55)
TOWER = cavity(rubble('aqTower', '#dcd4c3', '#a09784', 1.1, 0.5, S, vary='#e9e2d3', joint=0.06), 0.03, 0.55)
RUIN = cavity(rubble('aqRuin', '#bdb099', '#7f735f', 0.5, 0.25, S, vary='#cbbfa8'), 0.03, 0.55)
TRIM = cavity(material('aqTrim', '#e4dac6', 0.8, vary='#d9cfba', vary_scale=1.0 / (1.0 * S), bump=0.2, bump_scale=1.0 / (0.05 * S)), 0.025, 0.55)
BRICK = cavity(rubble('aqBrick', '#b26a4c', '#6f4433', 0.26, 0.07, S, vary='#c07a5a', joint=0.12), 0.02, 0.5)
ROOF_U = cavity(banded(material('aqRoofU', '#ad603e', 0.7, vary='#9b5234', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)),
                       'X', 1.0 / (0.42 * S), strength=0.5), 0.03, 0.6)
ROOF_V = cavity(banded(material('aqRoofV', '#ad603e', 0.7, vary='#9b5234', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)),
                       'Y', 1.0 / (0.42 * S), strength=0.5), 0.03, 0.6)
RIDGE = cavity(material('aqRidge', '#9a5235', 0.7, vary='#8a4930', vary_scale=1.0 / (0.6 * S)), 0.02, 0.5)
ROMAN = cavity(material('aqRoman', '#e2dbcd', 0.75, vary='#d0c8b8', vary_scale=1.0 / (0.6 * S), bump=0.35, bump_scale=1.0 / (0.06 * S)), 0.03, 0.5)
ACANTHUS = cavity(material('aqAcanthus', '#d8d0bf', 0.8, vary='#c9c0ae', vary_scale=1.0 / (0.3 * S), bump=0.5, bump_scale=1.0 / (0.04 * S)), 0.04, 0.5)
MOSAIC = mosaic('aqMosaic', ((0.34, '#e8e0cc'), (0.22, '#2f2d2a'), (0.18, '#b4553a'), (0.14, '#c9a35a'), (0.12, '#7f8f86')), scale=1.0 / (0.25 * S), mortar='#cfc6b4', rough=0.6)
SHADE = material('aqShade', '#2b2724', 0.95)
RECESS = cavity(material('aqRecess', '#9c8a6e', 0.9, vary='#917f64', vary_scale=1.0 / (0.6 * S)), 0.03, 0.5)
GLASS = material('aqGlass', '#3a3a3c', 0.35)
WATER = material('aqWater', '#6f8c92', 0.12, vary='#7f9a9c', vary_scale=1.0 / (0.8 * S))
DOOR = material('aqDoor', '#5b4230', 0.8, vary='#4f3a2a', vary_scale=1.0 / (0.4 * S))
IRON = material('aqIron', '#3b3a38', 0.5, metallic=0.6)
MATS = {'stone': STONE, 'stone2': STONE2, 'tower': TOWER, 'ruin': RUIN, 'trim': TRIM, 'brick': BRICK, 'roofU': ROOF_U, 'roofV': ROOF_V,
        'ridge': RIDGE, 'roman': ROMAN, 'acanthus': ACANTHUS, 'mosaic': MOSAIC, 'shade': SHADE, 'water': WATER, 'recess': RECESS, 'dark': SHADE,
        'glass': GLASS, 'door': DOOR, 'iron': IRON}


def rect(r):
    u0, u1, v0, v1 = r
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def gable_frieze(K, u, v0, v1, z0, rise, nx, n, role='trim'):
    """Little arches stepping up a gable's rake on the end wall at u (facing nx), from each eave to the apex."""
    half = (v1 - v0) / 2
    w = half / n
    for s in (-1.0, 1.0):
        for j in range(n):
            vc = (v0 + v1) / 2 + s * (half - w * (j + 0.5))
            zc = z0 + rise * (j + 0.5) / n - 0.55
            K.relief(role, u, vc, nx, 0.0, -0.1, 0.3, [(a, zc + b) for a, b in K.arch_band(w, 0.7, w - 0.28, 0.54, 'round')])


def lesenes(K, u0, v0, u1, v1, n, z0, z1, role='stone2'):
    """Flat pilaster strips dividing a wall into bays (the wall's normal to the right of the line)."""
    K.pilasters(u0, v0, u1, v1, n, z0, z1, w=0.85, out=0.35, role=role, capitals=False)


def rwin(K, u, v, z, w, h, nx, ny, glass='glass'):
    """A round-headed window: its pale stone frame standing 0.32 m proud of the wall, the glass set back 0.17 m
    behind the frame, a sill under it."""
    m = max(0.18, w * 0.2)
    K.relief('trim', u, v, nx, ny, -0.1, 0.32, [(a, z + b) for a, b in K.arch_band(w + 2 * m, h + m, w + 0.04, h + 0.02, 'round')])
    K.opening(glass, u, v, z, w, h, nx, ny, 'round', 0.3)
    K.relief('trim', u, v, nx, ny, -0.1, 0.42, [(-w / 2 - m - 0.1, z - 0.22), (w / 2 + m + 0.1, z - 0.22), (w / 2 + m + 0.1, z + 0.02), (-w / 2 - m - 0.1, z + 0.02)])


def frieze(K, u0, v0, u1, v1, z, n, role='brick', h=0.8):
    """A Lombard band hanging under z along a wall (its normal to the right of the line): little arches standing
    0.3 m proud, the corbel course over them standing 0.4 m proud."""
    L = math.hypot(u1 - u0, v1 - v0)
    tu, tv = (u1 - u0) / L, (v1 - v0) / L
    nx, ny = tv, -tu
    w = L / n
    for j in range(n):
        x, y = u0 + tu * w * (j + 0.5), v0 + tv * w * (j + 0.5)
        K.relief(role, x, y, nx, ny, -0.1, 0.3, [(a, z - h + b) for a, b in K.arch_band(w, h, w - 0.3, h - 0.18, 'round')])
    K.relief(role, (u0 + u1) / 2, (v0 + v1) / 2, nx, ny, -0.1, 0.4, [(-L / 2, z), (L / 2, z), (L / 2, z + 0.3), (-L / 2, z + 0.3)])


def frieze_round(K, outline, z, size, role='brick', h=0.8, skip=()):
    for k in range(len(outline)):
        if k in skip:
            continue
        (a, b), (c, d) = outline[k], outline[(k + 1) % len(outline)]
        frieze(K, a, b, c, d, z, max(2, round(math.hypot(c - a, d - b) / size)), role, h)


def ridge(K, u0, u1, v, z, along='u'):
    if along == 'u':
        K.box('ridge', u0, v - 0.28, u1, v + 0.28, z - 0.2, z + 0.22)
    else:
        K.box('ridge', v - 0.28, u0, v + 0.28, u1, z - 0.2, z + 0.22)


def spire(name, mat, cx, cy, z0, z1, R0, course, lip=0.12, segs=16):
    """A stone cone laid in courses, each course's foot a lip proud of the one above."""
    n = max(4, int(round((z1 - z0) / course)))
    prof = []
    for j in range(n):
        za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        prof += [(R0 * (1.0 - j / n) + lip * (1.0 - j / n), za), (R0 * (1.0 - (j + 1) / n) + 0.02, zb)]
    prof.append((0.0, z1))
    lathe(name, mat, [(r * S, z * S) for r, z in prof], PA.p(cx, cy, 0.0), segs=segs)


# ------------------------------------------------------------------ the basilica
def basilica(K):
    NAVE, AS, AN = (-26.0, 20.0, -5.5, 5.5), (-26.0, 20.0, -11.0, -5.5), (-26.0, 20.0, 5.5, 11.0)
    TR = (20.0, 30.0, -16.0, 16.0)
    for r, z1 in ((NAVE, 19.5), (AS, 10.5), (AN, 10.5), (TR, 17.5)):
        K.box('stone', r[0], r[2], r[1], r[3], -1.0, z1)
    body = [(-26.0, -11.0), (20.0, -11.0), (20.0, -16.0), (30.0, -16.0), (30.0, 16.0), (20.0, 16.0), (20.0, 11.0), (-26.0, 11.0)]
    K.band('stone2', body, -0.2, 0.9, 0.28)
    # aisles: lesenes, a Lombard band under the eaves, windows framed, the lean-to roofs tiled with their ridges
    for s in (-1.0, 1.0):
        vw = 11.0 * s
        a, b = ((-26.0, 20.0) if s < 0 else (20.0, -26.0))
        lesenes(K, a, vw, b, vw, 10, 0.9, 9.6)
        frieze(K, a, vw, b, vw, 10.2, 40)
        vc = 5.5 * s
        lesenes(K, a, vc, b, vc, 10, 10.6, 18.7)
        frieze(K, a, vc, b, vc, 19.2, 40)
        for i in range(10):
            u = -23.7 + 4.6 * i
            rwin(K, u, vw, 3.6, 1.0, 2.6, 0.0, s)
            rwin(K, u, vc, 13.2, 1.2, 2.8, 0.0, s)
    K.prism_x('roofU', -26.2, 20.0, [(-11.7, 10.3), (-5.4, 10.3), (-5.4, 13.1)])
    K.prism_x('roofU', -26.2, 20.0, [(5.4, 10.3), (11.7, 10.3), (5.4, 13.1)])
    K.prism_x('roofU', -26.4, 20.0, [(-6.3, 19.3), (6.3, 19.3), (0.0, 23.6)])
    ridge(K, -26.4, 20.0, 0.0, 23.6)
    # the west gable: its raking cornice, little arches up the rake, the rose window and two windows
    K.prism_x('stone', -26.3, -25.9, [(-5.5, 19.3), (5.5, 19.3), (0.0, 23.0)])
    K.prism_x('trim', -26.6, -26.0, [(-6.1, 19.15), (6.1, 19.15), (6.1, 19.55), (0.0, 23.75), (-6.1, 19.55)])
    gable_frieze(K, -26.3, -5.5, 5.5, 19.3, 3.7, -1.0, 4, 'brick')
    lesenes(K, -26.0, 5.5, -26.0, -5.5, 2, 10.6, 18.7)
    K.rose(-26.0, 0.0, 15.4, 1.7, -1.0, 0.0, TRIM, GLASS, spokes=12, name='aqRose')
    for s in (-1.0, 1.0):
        rwin(K, -26.0, 3.3 * s, 12.4, 0.9, 2.4, -1.0, 0.0)
    # the transept: lesenes, its big windows and oculi, little arches under its eaves and up its gables
    for s in (-1.0, 1.0):
        vt = 16.0 * s
        a, b = ((20.0, 30.0) if s < 0 else (30.0, 20.0))
        lesenes(K, a, vt, b, vt, 1, 0.9, 16.6)
        frieze(K, a, vt, b, vt, 17.2, 9)
        y0, y1 = sorted((15.7 * s, 16.3 * s))
        K.prism_y('stone', y0, y1, [(20.0, 17.3), (30.0, 17.3), (25.0, 21.3)])
        rwin(K, 25.0, vt, 7.0, 1.7, 4.4, 0.0, s)
        K.rose(25.0, vt, 18.6, 0.9, 0.0, s, TRIM, GLASS, spokes=8, name=f'aqTrRose{int(s)}')
        rwin(K, 30.0, 11.5 * s, 7.6, 1.3, 3.4, 1.0, 0.0)
    K.prism_y('roofV', -16.4, 16.4, [(19.4, 17.3), (30.6, 17.3), (25.0, 21.7)])
    ridge(K, -16.4, 16.4, 25.0, 21.7, along='v')
    K.apse(30.0, 0.0, 6.5, 13.5, 3.8, 0.0, wall='stone', roof='roofU', trim='trim', recess='shade', sides=7, frieze=2,
           windows=(-38.0, 0.0, 38.0), window_w=1.1, window_h=3.2)


def porch_and_pagani(K):
    # the porch before the west front: an open arcade on columns to the south, tiled lean-to, dark within
    K.box('shade', -31.6, -8.4, -26.2, 8.6, -0.5, 7.6)
    for u in (-32.0, -26.6):
        K.box('stone2', u, -9.0, u + 0.6, -8.4, -1.0, 4.2)
    column('aqPorchCol', ROMAN, *PA.xy(-29.3, -8.7), PA.p(0, 0, -0.2).z, 4.4 * S, 0.32 * S, cap_mat=TRIM, segs=14)
    arcade_path('aqPorchArcade', STONE2, [(-32.0 * S, -9.0 * S), (-29.3 * S, -9.0 * S), (-26.4 * S, -9.0 * S)], 0.6 * S, G + 4.2 * S, 3.6 * S, 1.25 * S)
    K.box('trim', -32.3, -9.3, -26.1, -8.4, 7.5, 7.9)
    K.prism_y('roofV', -9.4, 9.4, [(-32.4, 7.8), (-25.95, 7.8), (-25.95, 10.6)])
    # the Chiesa dei Pagani: two storeys of stone, a brick band between, its windows, door and gable
    CP = (-44.0, -32.0, -7.0, 7.0)
    K.box('stone2', -44.0, -7.0, -32.0, 7.0, -1.0, 10.0)
    K.plinth('trim', rect(CP), h=0.8, out=0.25)
    K.band('brick', rect(CP), 4.6, 5.3, 0.12)
    K.string_course('trim', rect(CP), 5.45, out=0.25, h=0.3)
    frieze_round(K, rect(CP), 9.7, 1.2, skip=(1, 3))
    K.prism_x('roofU', -44.5, -31.6, [(-7.7, 9.8), (7.7, 9.8), (0.0, 13.0)])
    ridge(K, -44.5, -31.6, 0.0, 13.0)
    K.prism_x('trim', -44.7, -44.1, [(-7.6, 9.75), (7.6, 9.75), (7.6, 10.15), (0.0, 13.35), (-7.6, 10.15)])
    gable_frieze(K, -44.0, -7.0, 7.0, 10.0, 3.0, -1.0, 5, 'brick')
    K.portal(-38.0, -7.0, -0.2, 1.8, 3.0, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='stone', door='door')
    for u in (-41.8, -34.2):
        rwin(K, u, -7.0, 1.6, 0.8, 1.8, 0.0, -1.0)
    for u in (-41.0, -38.0, -35.0):
        rwin(K, u, -7.0, 6.4, 1.0, 2.2, 0.0, -1.0)
    for v in (-3.5, 3.5):
        rwin(K, -44.0, v, 6.4, 0.9, 2.1, -1.0, 0.0)
    rwin(K, -44.0, 0.0, 10.6, 0.6, 1.2, -1.0, 0.0)
    rwin(K, -44.0, 0.0, 1.6, 0.8, 1.8, -1.0, 0.0)


def baptistery(K):
    bx, by = BAPT
    R = 8.0
    ap = R * math.cos(math.radians(22.5))
    L = 2 * R * math.sin(math.radians(22.5))
    r2 = random.Random(825)
    for k in range(8):
        a = math.radians(45 * k)
        h = r2.uniform(1.0, 3.0) if k != 0 else 0.6
        K.turned_box('ruin', bx + ap * math.cos(a), by + ap * math.sin(a), L * r2.uniform(0.72, 0.96), 1.1, -1.0, h, a + math.pi / 2)
        ca, sa = math.cos(a + math.radians(22.5)), math.sin(a + math.radians(22.5))
        K.box('trim', bx + R * ca - 0.45, by + R * sa - 0.45, bx + R * ca + 0.45, by + R * sa + 0.45, -1.0, h + 0.3)   # the corner piers
    hexa = [(bx + 2.6 * math.cos(math.radians(60 * k)), by + 2.6 * math.sin(math.radians(60 * k))) for k in range(6)]
    step = [(bx + 3.08 * math.cos(math.radians(60 * k)), by + 3.08 * math.sin(math.radians(60 * k))) for k in range(6)]
    K.band('roman', step, -1.0, 0.16, 0.55)                                    # the font's low stone step
    K.band('trim', hexa, -1.0, 0.45, 0.45)                                     # its stone rim
    inner = [(bx + 2.56 * math.cos(math.radians(60 * k)), by + 2.56 * math.sin(math.radians(60 * k))) for k in range(6)]
    K.solid('water', inner, -0.6, 0.22)                                        # a little water inside


def belfry(K, cx, cy, hw):
    """The belfry stage, 55.2 to 62 m: on each face a wall 0.9 m thick pierced right through by two round arches on
    a slender pier, framed in pale stone standing proud, an impost at the springing, dark within."""
    floor, top, t = 55.2, 62.0, 0.9
    spring, r = 58.6, 1.0
    for nx, ny in ((0.0, -1.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 0.0)):
        tx, ty = -ny, nx
        half = hw if ny else hw - t                                       # the east and west walls between the others
        prof = [(-half, floor)]
        for c in (-1.25, 1.25):
            prof += [(c - r, floor), (c - r, spring)]
            prof += [(c - r * math.cos(math.pi * k / 16), spring + r * math.sin(math.pi * k / 16)) for k in range(1, 16)]
            prof += [(c + r, spring), (c + r, floor)]
        prof += [(half, floor), (half, top), (-half, top)]
        bm = K.bm('tower')
        front = [bm.verts.new(PA.p(cx + nx * hw + tx * a, cy + ny * hw + ty * a, z)) for a, z in prof]
        back = [bm.verts.new(PA.p(cx + nx * (hw - t) + tx * a, cy + ny * (hw - t) + ty * a, z)) for a, z in prof]
        add_prism(bm, front, back)
        fx, fy = cx + nx * hw, cy + ny * hw
        for c in (-1.25, 1.25):
            K.relief('trim', fx + tx * c, fy + ty * c, nx, ny, -0.1, 0.3,
                     [(a, floor + b) for a, b in K.arch_band(2.5, 4.65, 2.06, 4.43, 'round')])
        K.relief('trim', fx, fy, nx, ny, -0.1, 0.35, [(-0.42, spring - 0.3), (0.42, spring - 0.3), (0.42, spring), (-0.42, spring)])
        K.relief('trim', fx, fy, nx, ny, -0.1, 0.4, [(-hw, floor - 0.05), (hw, floor - 0.05), (hw, floor + 0.55), (-hw, floor + 0.55)])
    K.box('shade', cx - hw + 2.0, cy - hw + 2.0, cx + hw - 2.0, cy + hw - 2.0, floor, top - 0.1)
    K.box('tower', cx - hw, cy - hw, cx + hw, cy + hw, top - 0.1, top + 0.6)


def campanile(K):
    cx, cy = CAMP
    hw = 4.75
    sq = rect((cx - hw, cx + hw, cy - hw, cy + hw))
    K.box('tower', cx - hw, cy - hw, cx + hw, cy + hw, -1.0, 55.2)
    K.plinth('trim', sq, h=1.4, out=0.35)
    belfry(K, cx, cy, hw)
    for k in range(53):                                                             # quoins: long and short blocks by turns
        z = 1.6 + k * 1.0
        if any(sc - 1.4 < z < sc + 0.5 for sc in (13.0, 27.0, 41.0)):
            continue                                                                # clear of the Lombard bands
        lx, ly = (1.2, 0.6) if k % 2 else (0.6, 1.2)
        for qx, qy in ((cx - hw, cy - hw), (cx + hw, cy - hw), (cx + hw, cy + hw), (cx - hw, cy + hw)):
            sx, sy = (1.0 if qx > cx else -1.0), (1.0 if qy > cy else -1.0)
            xa, xb = sorted((qx - sx * lx, qx + sx * 0.08))
            ya, yb = sorted((qy - sy * ly, qy + sy * 0.08))
            K.box('trim', xa, ya, xb, yb, z, z + 0.92)
    for z in (13.0, 27.0, 41.0):
        frieze_round(K, sq, z - 0.25, 1.6, role='trim', h=0.85)
        K.string_course('trim', sq, z + 0.1, out=0.45, h=0.42)
    for nx, ny in ((0.0, -1.0), (0.0, 1.0), (1.0, 0.0), (-1.0, 0.0)):
        fx, fy = cx + hw * nx, cy + hw * ny
        for z in (7.0, 20.0, 34.0, 47.5):
            rwin(K, fx, fy, z, 0.42, 2.4, nx, ny, glass='shade')
    K.string_course('trim', sq, 55.2, out=0.45, h=0.5)
    frieze_round(K, sq, 61.7, 1.3, role='trim', h=0.7)
    K.cornice('trim', sq, 62.8, out=0.6, h=0.9)
    # the octagonal drum with little arched openings and the stone cone with its cross
    m = Matrix.Translation(PA.p(cx, cy, 0.0)) @ Matrix.Rotation(math.radians(22.5), 4, 'Z') @ Matrix.Translation(-PA.p(cx, cy, 0.0))
    lathe('aqDrum', TOWER, [(3.9 * S, 62.6 * S), (3.9 * S, 65.4 * S), (0.0, 65.4 * S)], PA.p(cx, cy, 0.0), segs=8, matrix=m)
    lathe('aqDrumCornice', TRIM, [(4.25 * S, 65.1 * S), (4.25 * S, 65.6 * S), (0.0, 65.6 * S)], PA.p(cx, cy, 0.0), segs=8, matrix=m)
    for k in range(8):
        a = math.radians(45 * k)
        ap = 3.9 * math.cos(math.radians(22.5))
        rwin(K, cx + ap * math.cos(a), cy + ap * math.sin(a), 63.2, 0.6, 1.4, math.cos(a), math.sin(a), glass='shade')
    spire('aqCone', TOWER, cx, cy, 65.5, 72.0, 3.7, 0.4, segs=16)
    cylinder('aqCrossPost', IRON, 0.08 * S, 2.2 * S, PA.p(cx, cy, 71.8), segs=6)
    bar('aqCrossBar', IRON, PA.p(cx - 0.6, cy, 73.4), PA.p(cx + 0.6, cy, 73.4), 0.12 * S)


def forum(K):
    """The forum's columns re-erected on their stylobate with leafy capitals, architrave on some, fallen drums, the far
    colonnade's stumps."""
    K.box('roman', -26.0, FORUM_Y - 2.2, 26.0, FORUM_Y + 2.2, -SINK - 1.0, -SINK + 0.25)
    K.box('roman', -25.4, FORUM_Y - 1.6, 25.4, FORUM_Y + 1.6, -SINK + 0.25, -SINK + 0.6)
    xs = [-24.0 + 6.0 * k for k in range(9)]
    for k, x in enumerate(xs):
        column(f'aqForumCol{k}', ROMAN, *PA.xy(x, FORUM_Y), PA.p(0, 0, -SINK + 0.6).z, 8.0 * S, 0.5 * S, cap_mat=ROMAN, segs=16)
        for j in range(7):                                                             # the Corinthian capital's leaves
            a = 2 * math.pi * j / 7
            K.blob('acanthus', x + 0.62 * math.cos(a), FORUM_Y + 0.62 * math.sin(a), -SINK + 0.6 + 7.35, 0.36, 1.3)
    for x0, x1 in ((-24.6, -11.4), (5.4, 18.6)):
        K.box('roman', x0, FORUM_Y - 0.85, x1, FORUM_Y + 0.85, -SINK + 8.75, -SINK + 9.7)
        K.box('roman', x0 - 0.15, FORUM_Y - 1.0, x1 + 0.15, FORUM_Y + 1.0, -SINK + 9.7, -SINK + 10.1)
    for x in STUMPS:                                                                     # the far colonnade's stumps
        h = rng.uniform(0.6, 1.8)
        K.box('roman', x - 0.75, FORUM_Y - 12.75, x + 0.75, FORUM_Y - 11.25, -SINK - 0.3, -SINK + 0.25)
        column(f'aqStump{x:.0f}', ROMAN, *PA.xy(x, FORUM_Y - 12.0), PA.p(0, 0, -SINK + 0.25).z, h * S, 0.45 * S, cap_mat=ROMAN, segs=14)
    for x, y, a in ((-15.0, FORUM_Y - 4.2, 0.3), (-13.2, FORUM_Y - 5.0, 1.1), (9.0, FORUM_Y - 4.6, -0.4), (20.0, FORUM_Y - 7.5, 1.2),
                    (2.0, FORUM_Y - 8.0, 0.7)):                                                    # fallen drums and a capital
        cylinder(f'aqDrumFallen{x:.0f}', ROMAN, 0.5 * S, 2.4 * S, PA.p(0, 0, 0), segs=14,
                 matrix=Matrix.Translation(PA.p(x, y, -SINK + 0.5)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -1.2 * S)))
    K.box('roman', 12.5, FORUM_Y - 6.4, 13.9, FORUM_Y - 5.0, -SINK, -SINK + 0.9)
    for j in range(7):
        a = 2 * math.pi * j / 7
        K.blob('acanthus', 13.2 + 0.55 * math.cos(a), FORUM_Y - 5.7 + 0.55 * math.sin(a), -SINK + 1.2, 0.34, 1.3)


def houses(K):
    """The excavated houses' low walls in rooms, their thresholds, and a mosaic floor laid bare in one."""
    u0, u1, v0, v1 = HOUSES
    z0 = -SINK
    walls = [((u0 + 2, v0 + 2), (u1 - 2, v0 + 2)), ((u0 + 2, v1 - 2), (u1 - 2, v1 - 2)), ((u0 + 2, v0 + 2), (u0 + 2, v1 - 2)),
             ((u1 - 2, v0 + 2), (u1 - 2, v1 - 2)), ((-56.0, v0 + 2), (-56.0, v1 - 2)), ((-47.0, v0 + 2), (-47.0, v1 - 2)),
             ((u0 + 2, -31.0), (-56.0, -31.0)), ((-47.0, -30.0), (u1 - 2, -30.0))]
    for (a, b), (c, d) in walls:
        L = math.hypot(c - a, d - b)
        n = max(1, int(L / 2.5))
        for j in range(n):                                                             # broken heights along each wall, gaps for doorways
            if rng.random() < 0.12:
                continue
            t0, t1 = j / n, (j + 1) / n
            h = rng.uniform(0.35, 1.2)
            xa, ya, xb, yb = a + (c - a) * t0, b + (d - b) * t0, a + (c - a) * t1, b + (d - b) * t1
            if abs(c - a) > abs(d - b):
                K.box('ruin', min(xa, xb), ya - 0.35, max(xa, xb) + 0.02, ya + 0.35, z0 - 0.3, z0 + h)
            else:
                K.box('ruin', xa - 0.35, min(ya, yb), xa + 0.35, max(ya, yb) + 0.02, z0 - 0.3, z0 + h)
    K.box('mosaic', -55.6, -36.6, -47.4, -31.4, z0 - 0.2, z0 + 0.04)
    K.box('trim', -47.0 + 0.4, -27.0, -36.0 - 2.4, -26.2, z0 - 0.2, z0 + 0.12)


def buildings():
    K = Kit(Plan(S))
    basilica(K)
    porch_and_pagani(K)
    baptistery(K)
    campanile(K)
    forum(K)
    houses(K)
    K.build(MATS, 'aq')


before = set(bpy.data.objects)
buildings()
MW = Matrix.Translation((OX, OY, ZC)) @ Matrix.Rotation(TH, 4, 'Z')
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = MW @ ob.matrix_world


# ------------------------------------------------------------------ the cypress alley, groves, the lawn's drifts, visitors
ALLEY = (-22.0, 20.0, 29.5, 34.5)              # the cypress alley's two rows behind the basilica: u from, u to, row, row


def cypress_rows(x, y):
    u, v = to_local(x, y)
    if not ALLEY[0] < u < ALLEY[1]:
        return -1.0
    return max((1.3 - abs(v - ALLEY[2])) / 0.5, (1.3 - abs(v - ALLEY[3])) / 0.5)


def groves(groups):
    pts = [(*to_tile(u, v), r * S) for u, v, r in groups]

    def mask(x, y):
        return max(1.0 - math.hypot(x - cx, y - cy) / r for cx, cy, r in pts) + 0.25 * N(x * 2.4, y * 2.4, 6.6)
    return mask


BACK = [(-60.0, 34.0, 11.0), (44.0, 30.0, 10.0), (8.0, 47.0, 9.0)]
SIDES = [(52.0, 8.0, 8.0), (-74.0, 14.0, 7.0), (44.0, -26.0, 6.0)]
FRONT = [(-26.0, -58.0, 6.0), (20.0, -55.0, 5.0)]
wood(land, cypress_rows, kind='conifer', size=0.038, density=2.6, cap=60, seed=13, colours=('#2f4f2c', '#365a32', '#2a4728'), gaps=0.1, edge=0.0)
wood(land, groves(BACK), kind='broadleaf', size=0.07, density=2.2, cap=150, seed=29, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.05, edge=0.0)
wood(land, groves(SIDES), kind='broadleaf', size=0.06, density=2.4, cap=90, seed=30, colours=('#567f38', '#628c40', '#4a7431'), gaps=0.05, edge=0.0)
wood(land, groves(FRONT), kind='broadleaf', size=0.05, density=2.6, cap=50, seed=31, colours=('#567f38', '#628c40', '#4a7431'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.02, density=2.0, cap=900, seed=5, colours=('#668a3c', '#7c9a48', '#5c8036'))

KP = Kit(PA)
spots = []
for u, v in ((-30.0, -13.0), (-28.5, -14.0), (-12.0, -14.5), (8.0, -14.0), (-48.0, -10.0), (-36.0, 10.5), (2.0, FORUM_Y - 5.0),
             (-6.0, FORUM_Y - 7.0), (14.0, FORUM_Y - 9.0), (-51.0, -28.0), (-42.0, -34.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PA.people_scale(1.5), seed=3575761)
KP.build({'dark': SHADE}, 'aqPeople')

render('aquileia')
