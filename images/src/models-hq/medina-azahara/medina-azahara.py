# Medina Azahara in the high-quality look (hq.py, parts.py), laid out in metres: Madinat al-Zahra, the
# palace-city of the caliphs of Córdoba, on its terraces. On the upper terrace the Salón Rico, the
# hall of Abd al-Rahman III, of golden calcarenite in big blocks under its tiled roofs, the hall's
# three naves behind the lower portico across its front; the portico's five horseshoe arches on its
# podium, each ringed by its voussoirs in cream and ochre in turn and framed in its alfiz, the
# spandrels carved, springing from columns of grey and cream marble with their capitals and impost
# blocks, under a carved frieze and cornice. Before it the upper garden: the central pavilion's
# platform with its column bases and broken walls, ringed by its four pools within their stone
# curbs, the sunken parterres of orange trees and hedges on either side, the paved walks. Beside
# the hall the ruined walls of the houses, one front rebuilt with its three horseshoe arches. The
# terrace's retaining wall with its buttresses, the stair down it to the lower terrace and the low
# ruined walls of the rooms there; visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P medina-azahara.py -- medina-azahara-1024.png 1024 medina-azahara.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(0.0, 2.0))
S = PL.S
FL = 2.0                                               # the upper terrace's level
TER = -9.5                                             # its edge, the retaining wall's back
HX0, HX1, HY0, HY1 = -10.0, 10.0, 4.5, 17.5            # the Salón Rico; its portico to PY
PY = 7.5
SX = -7.5                                              # the stair down the retaining wall
POOLS = [(-7.0, -0.4, 7.0, 2.2), (-9.6, -7.2, -4.6, -1.6), (4.6, -7.2, 9.6, -1.6), (-3.4, -8.6, 3.4, -7.0)]
BEDS = [(-16.5, -8.4, -10.6, 3.4), (10.6, -8.4, 16.5, 3.4)]
rng = random.Random(936)

M['maStone'] = cavity(ashlar('maStone', '#d2b079', '#f1e9db', '#c9a670', 2.1, 0.85, S), 0.03, 0.45)
for nd in M['maStone'].node_tree.nodes:                # big blocks a little varied, their joints fine and near the stone's colour
    if nd.bl_idname == 'ShaderNodeTexBrick':
        nd.inputs['Color2'].default_value = (0.92, 0.91, 0.9, 1.0)
        nd.inputs['Mortar Size'].default_value = 0.04 * S
M['maCream'] = cavity(material('maCream', '#efe4cc', 0.8, vary='#e7dbc0', vary_scale=12), 0.02, 0.5)
M['maOchre'] = cavity(material('maOchre', '#cf9a55', 0.8, vary='#c58f4c', vary_scale=12), 0.02, 0.5)
M['maCarved'] = cavity(material('maCarved', '#e2cda3', 0.9, vary='#d6c093', vary_scale=60, bump=1.0, bump_scale=900), 0.02, 0.4)
M['maTrim'] = cavity(material('maTrim', '#eadcbf', 0.8, vary='#e1d2b2', vary_scale=14), 0.02, 0.5)
M['maVoid'] = material('maVoid', '#3d3128', 0.9)
M['maGrey'] = material('maGrey', '#9ea8ae', 0.4, vary='#a9b2b7', vary_scale=20)
M['maMarble'] = material('maMarble', '#e6d9c0', 0.4, vary='#ddd0b5', vary_scale=20)
M['maTile'] = cavity(material('maTile', '#b8774c', 0.85, vary='#a96d45', vary_scale=10, bump=0.5, bump_scale=300), 0.03, 0.5)
M['maPave'] = material('maPave', '#d9c9a6', 0.95, vary='#cfbe99', vary_scale=40, bump=0.25, bump_scale=400)
M['maGarden'] = material('maGarden', '#7c9a4a', 0.92, vary='#89a654', vary_scale=30, bump=0.4, bump_scale=500)
M['maLower'] = material('maLower', '#b7ad7c', 0.95, vary='#aba170', vary_scale=30, bump=0.4, bump_scale=500)
M['maEarth'] = material('maEarth', '#a68d67', 0.95)
M['maHedge'] = material('maHedge', '#4f7a37', 0.85, vary='#5b8640', vary_scale=40, bump=0.5, bump_scale=600)
M['maLeaf'] = material('maLeaf', '#55823a', 0.8, vary='#629044', vary_scale=20)


# ------------------------------------------------------------------ the ground: the terraces, the sunken pools and parterres
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def inside(X, Y, rect, grow):
    x0, y0, x1, y1 = rect
    return x0 - grow < X < x1 + grow and y0 - grow < Y < y1 + grow


def height_m(X, Y):
    if Y < TER:
        return FL * smooth((Y - (TER - 0.6)) / 0.6)
    for rect in POOLS:
        if inside(X, Y, rect, 0.15):
            return FL - 0.95
    for rect in BEDS:
        if inside(X, Y, rect, 0.0):
            return FL - 0.7
    return FL


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < TER - 0.3:
        return 2
    for rect in BEDS:
        if inside(X, Y, rect, 0.0):
            return 1
    return 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['maPave'], M['maGarden'], M['maLower'], M['maEarth']], pick,
                   rings=320, segs=960, side=lambda z, x, y: 3)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def clipped(poly):
    """A plan outline cut to the base's circle, so a wall runs out to the rim and no further."""
    cut = clip_to_plinth([((x - PL.ox) * S, (y - PL.oy) * S) for x, y in poly], margin=0.008)
    return [(x / S + PL.ox, y / S + PL.oy) for x, y in cut]


def ruined(x0, y0, x1, y1, lo, hi, piece=1.8):
    """A stone wall along x or along y, broken along its top into lengths of different heights."""
    along_x = (x1 - x0) >= (y1 - y0)
    length = (x1 - x0) if along_x else (y1 - y0)
    n = max(1, round(length / piece))
    for k in range(n):
        a, b = k / n, (k + 1) / n
        top = rng.uniform(lo, hi) + 0.02 * k
        if along_x:
            K.box('stone', x0 + (x1 - x0) * a, y0 - 0.02 * (k % 2), x0 + (x1 - x0) * b, y1 + 0.02 * (k % 2), -0.3, top)
        else:
            K.box('stone', x0 - 0.02 * (k % 2), y0 + (y1 - y0) * a, x1 + 0.02 * (k % 2), y0 + (y1 - y0) * b, -0.3, top)


# ------------------------------------------------------------------ the horseshoe arch
def horseshoe(cx, yf, floor, zc, R, ring):
    """On a front facing -y at yf: the dark of a horseshoe-arched opening, the arc's centre at zc,
    down to the floor; the ring of voussoirs round it, cream and ochre in turn; the alfiz framing
    it and its carved spandrels; the columns at its sides with their capitals and impost blocks."""
    t0 = math.radians(30.0)
    ro = R + ring
    A = ro + 0.1
    zt = zc + ro + 0.15
    arc = [(R * math.cos(a), zc + R * math.sin(a)) for a in (-t0 + (math.pi + 2 * t0) * k / 28 for k in range(29))]
    K.relief('void', cx, yf, 0.0, -1.0, -0.05, 0.03, [(arc[0][0], floor)] + arc + [(arc[-1][0], floor)])
    n = 15
    for k in range(n):                                                     # the voussoirs
        a0, a1 = -t0 + (math.pi + 2 * t0) * k / n, -t0 + (math.pi + 2 * t0) * (k + 1) / n
        am = (a0 + a1) / 2
        pts = [(R * math.cos(a0), zc + R * math.sin(a0)), (ro * math.cos(a0), zc + ro * math.sin(a0)), (ro * math.cos(am), zc + ro * math.sin(am)),
               (ro * math.cos(a1), zc + ro * math.sin(a1)), (R * math.cos(a1), zc + R * math.sin(a1)), (R * math.cos(am), zc + R * math.sin(am))]
        K.relief('cream' if k % 2 == 0 else 'ochre', cx, yf, 0.0, -1.0, -0.05, 0.09, pts)
    for sd in (-1, 1):                                                     # the spandrels, carved, within the alfiz
        quarter = [(sd * ro * math.cos(a), zc + ro * math.sin(a)) for a in (math.pi / 2 * k / 8 for k in range(9))]
        K.relief('carved', cx, yf, 0.0, -1.0, -0.05, 0.05, [(sd * A, zc), (sd * A, zt), (0.0, zt)] + quarter[::-1])
    K.relief('trim', cx, yf, 0.0, -1.0, -0.05, 0.13, [(-A - 0.16, zt), (A + 0.16, zt), (A + 0.16, zt + 0.2), (-A - 0.16, zt + 0.2)])   # the alfiz
    zi = zc - R * math.sin(t0)                                             # the impost
    for sd in (-1, 1):
        K.relief('trim', cx + sd * (A + 0.08), yf, 0.0, -1.0, -0.05, 0.13, [(-0.08, zi), (0.08, zi), (0.08, zt), (-0.08, zt)])
        x = cx + sd * (R * math.cos(t0) + 0.08)
        shaft = 'maGrey' if (round(cx) + sd) % 2 else 'maMarble'
        lathe('maColumn', M[shaft], [(r * S, z * S) for r, z in ((0.3, 0.0), (0.3, 0.18), (0.2, 0.26), (0.19, zi - floor - 0.5), (0.02, zi - floor - 0.48))],
              PL.p(x, yf - 0.28, floor), segs=20)
        K.box('trim', x - 0.27, yf - 0.55, x + 0.27, yf + 0.02, zi - 0.5, zi - 0.12)          # the capital
        K.box('cream', x - 0.34, yf - 0.62, x + 0.34, yf + 0.02, zi - 0.12, zi + 0.12)        # the impost block


# ------------------------------------------------------------------ the Salón Rico
K.box('stone', HX0, PY, HX1, HY1, -0.3, FL + 8.5)                          # the hall
K.box('stone', HX0, HY0, HX1, PY + 0.1, -0.3, FL + 6.5)                    # the portico
K.band('trim', [(HX0, PY), (HX1, PY), (HX1, HY1), (HX0, HY1)], FL + 8.05, FL + 8.4, 0.16)
K.band('trim', [(HX0, HY0), (HX1, HY0), (HX1, PY), (HX0, PY)], FL + 6.05, FL + 6.4, 0.16)
K.band('stone', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], -0.3, FL + 0.45, 0.2)   # the plinth it stands on
K.box('stone', HX0 - 0.2, HY0 - 1.2, HX1 + 0.2, HY0 + 0.1, -0.3, FL + 0.45)   # the portico's podium
K.box('stone', -2.4, HY0 - 1.7, 2.4, HY0 - 1.1, -0.3, FL + 0.22)              # its step
for x0, x1 in ((HX0, -4.0), (-4.0, 4.0), (4.0, HX1)):                       # the roofs over its three naves
    K.hip('tile', x0 + 0.02, PY + 0.02, x1 - 0.02, HY1 - 0.02, FL + 8.45, 2.6 if x0 == -4.0 else 2.1, over=0.45)
K.hip('tile', HX0 + 0.02, HY0 + 0.02, HX1 - 0.02, PY + 0.4, FL + 6.45, 1.4, over=0.45)
for x in (-8.0, -4.0, 0.0, 4.0, 8.0):                                      # the portico's five arches
    horseshoe(x, HY0, FL + 0.45, FL + 3.4, 1.2, 0.5)
K.relief('carved', 0.0, HY0, 0.0, -1.0, -0.05, 0.06, [(-9.8, FL + 5.55), (9.8, FL + 5.55), (9.8, FL + 5.95), (-9.8, FL + 5.95)])   # the frieze
for y in (10.0, 14.0):                                                     # the buttresses down its sides
    for x in (HX0, HX1):
        xa, xb = sorted((x, x + math.copysign(0.5, x)))
        K.box('stone', xa, y - 0.6, xb, y + 0.6, -0.3, FL + 7.9)
for y in (8.6, 12.0, 15.8):                                                # and its high windows
    K.relief('void', HX0, y, -1.0, 0.0, -0.05, 0.05, [(-0.45, FL + 5.0), (0.45, FL + 5.0), (0.45, FL + 6.2), (0.0, FL + 6.7), (-0.45, FL + 6.2)])

# ------------------------------------------------------------------ the upper garden: the pavilion, its pools, the parterres
K.box('stone', -3.6, -6.3, 3.6, -1.2, -0.3, FL + 0.6)                      # the central pavilion's platform
K.band('trim', [(-3.6, -6.3), (3.6, -6.3), (3.6, -1.2), (-3.6, -1.2)], FL + 0.45, FL + 0.62, 0.1)
for x in (-2.4, -0.8, 0.8, 2.4):                                           # its column bases
    for y in (-5.5, -2.0):
        h = rng.uniform(0.5, 1.4)
        lathe('maBase', M['maMarble'], [(r * S, z * S) for r, z in ((0.32, 0.0), (0.32, 0.2), (0.2, 0.28), (0.19, h), (0.02, h + 0.02))],
              PL.p(x, y, FL + 0.6), segs=16)
ruined(-3.4, -6.1, -2.9, -1.4, FL + 1.0, FL + 1.8, 1.4)
ruined(2.9, -6.1, 3.4, -1.4, FL + 1.0, FL + 1.8, 1.4)
for x0, y0, x1, y1 in POOLS:                                               # the pools in their curbs
    K.box('water', x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, FL - 1.0, FL - 0.25)
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], FL - 1.0, FL + 0.15, 0.35)
for x0, y0, x1, y1 in BEDS:                                                # the sunken parterres: their walls, hedges and orange trees
    K.band('stone', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], FL - 0.9, FL + 0.12, 0.3)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    K.box('hedge', xm - 0.3, y0 + 0.4, xm + 0.3, y1 - 0.4, FL - 0.75, FL - 0.15)
    K.box('hedge', x0 + 0.4, ym - 0.3, x1 - 0.4, ym + 0.3, FL - 0.73, FL - 0.17)
    for tx in (x0 + 1.4, x1 - 1.4):
        for ty in (y0 + 1.6, ym - 1.9, ym + 1.9, y1 - 1.6):
            tree('maOrange', *PL.xy(tx, ty), 3.0 * S, 1.15 * S, mat='maLeaf', z=G + (FL - 0.72) * S)

# ------------------------------------------------------------------ the houses beside the hall: ruined walls, one front rebuilt with three horseshoe arches
K.box('stone', -19.6, 6.0, -11.4, 6.8, -0.3, FL + 4.4)
K.band('trim', [(-19.6, 6.0), (-11.4, 6.0), (-11.4, 6.8), (-19.6, 6.8)], FL + 4.05, FL + 4.35, 0.12)
for x in (-18.2, -15.5, -12.8):
    horseshoe(x, 6.0, FL, FL + 2.2, 0.75, 0.33)
ruined(-19.6, 6.8, -18.9, 14.0, FL + 1.2, FL + 3.0)
ruined(-12.1, 6.8, -11.4, 14.0, FL + 1.0, FL + 2.6)
ruined(-19.6, 14.0, -11.4, 14.7, FL + 1.6, FL + 3.2)
ruined(-18.9, 10.2, -12.1, 10.8, FL + 0.8, FL + 2.0)
ruined(-15.9, 10.8, -15.3, 14.0, FL + 0.8, FL + 2.0)
for x0, y0, x1, y1 in ((12.0, 5.2, 19.6, 5.8), (12.0, 5.8, 12.6, 13.2), (19.0, 5.8, 19.6, 11.2), (12.6, 9.4, 19.0, 10.0), (15.6, 10.0, 16.2, 13.2),
                       (12.0, 13.2, 17.6, 13.8)):                         # and the walls of another, lower
    ruined(x0, y0, x1, y1, FL + 0.6, FL + 2.2)

# ------------------------------------------------------------------ the retaining wall, its buttresses and stair, the lower terrace's rooms
for x0, x1 in ((-30.0, SX - 1.25), (SX + 1.25, 30.0)):
    K.solid('stone', clipped([(x0, TER - 0.8), (x1, TER - 0.8), (x1, TER + 0.15), (x0, TER + 0.15)]), -0.3, FL + 0.55)
for x in (-15.5, -2.5, 3.5, 9.5, 15.0):                                    # its buttresses
    K.box('stone', x - 0.7, TER - 1.5, x + 0.7, TER - 0.75, -0.3, FL + 0.3)
prof = [(TER + 0.2, -0.3), (TER + 0.2, FL + 0.03), (TER - 0.8, FL + 0.03)]
y = TER - 0.8
for k in range(1, 7):                                                      # the stair down to the lower terrace
    z = FL * (7 - k) / 7 + 0.03
    prof += [(y, z), (y - 0.42, z)]
    y -= 0.42
prof += [(y, -0.3)]
K.prism_x('stone', SX - 1.2, SX + 1.2, prof)
for sd in (-1, 1):
    xa, xb = sorted((SX + sd * 1.2, SX + sd * 1.55))
    K.prism_x('stone', xa, xb, [(TER + 0.15, -0.3), (TER + 0.15, FL + 0.67), (TER - 0.8, FL + 0.67), (y, 0.5), (y, -0.3)])
for x0, y0, x1, y1 in ((-11.5, -14.6, SX - 1.5, -14.0), (SX + 1.5, -14.6, 11.5, -14.0), (-11.0, -18.4, 11.0, -17.8), (-11.5, -17.8, -10.9, -14.6),
                       (-4.6, -17.8, -4.0, -14.6), (1.5, -17.8, 2.1, -14.6), (7.0, -17.8, 7.6, -14.6), (10.9, -17.8, 11.5, -14.6)):
    ruined(x0, y0, x1, y1, 0.4, 1.1)                                       # the rooms of the lower terrace

K.people([(-4.0, -8.6, FL), (4.2, -8.4, FL), (-11.8, 4.6, FL), (11.6, 4.0, FL), (-2.0, -15.8, 0.0), (3.6, -12.4, 0.0), (0.0, 3.0, FL + 0.22)],
         PL.people_scale(), seed=936)
K.build({'stone': M['maStone'], 'cream': M['maCream'], 'ochre': M['maOchre'], 'carved': M['maCarved'], 'trim': M['maTrim'], 'void': M['maVoid'],
         'tile': M['maTile'], 'water': M['water'], 'hedge': M['maHedge']})
render('medina-azahara')
