# Arequipa in the high-quality look (hq.py, parts.py), laid out in metres: the Basilica Cathedral standing
# for the "White City", its long front of white sillar running the whole north side of the Plaza de
# Armas (drawn shorter). Two storeys of paired Corinthian columns on their pedestals, round-headed
# windows in moulded frames between them below, framed windows under pediments above, the entablature
# and cornice between the storeys, the balustrade with its urns along the top; the main portal in its
# projecting frontispiece with its own columns, the deep arched doorway, the arched window over it and
# the pediment with its cross; the two side portals under their pediments; the two bell towers at the
# ends with their open arched belfries in two stages between columns and pilasters, the balustrades and
# urns, and the ribbed cupolas with their lanterns and crosses; the barrel vaults of the naves behind.
# In front, the street and the plaza's lawns with their paths, the fountain in its basin, royal palms,
# lamps, benches and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P arequipa.py -- arequipa-1024.png 1024 arequipa.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1868)
PL = Plan(0.0285, origin=(0.0, -2.0))
S = PL.S

M['arSillar'] = cavity(ashlar('arSillar', '#efebe2', '#cdc6b8', '#e5dfd3', 1.2, 0.5, S), 0.02, 0.5)
M['arTrim'] = cavity(material('arTrim', '#f6f3ec', 0.6, vary='#ece8df', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['arVault'] = cavity(material('arVault', '#e4dfd4', 0.75, vary='#d8d2c5', vary_scale=10, bump=0.1, bump_scale=200), 0.02, 0.5)
M['arShade'] = material('arShade', '#5e554b', 0.9)
M['arDark'] = material('arDark', '#2f2b28', 0.9)
M['arDoor'] = material('arDoor', '#5b3a24', 0.7, vary='#4d3020', vary_scale=30)
M['arGlass'] = material('arGlass', '#44515d', 0.3, vary='#4f5e6b', vary_scale=4)
M['arIron'] = material('arIron', '#2e3134', 0.5, metallic=0.6)
M['arPave'] = ashlar('arPave', '#c9c3b8', '#a8a196', '#bfb9ad', 1.0, 0.7, S)
M['arPath'] = material('arPath', '#d9cfbd', 0.9, vary='#cfc4b0', vary_scale=40, bump=0.2, bump_scale=300)
M['arLawn'] = material('arLawn', '#6aa244', 0.9, vary='#5c933a', vary_scale=12, bump=0.3, bump_scale=200)
M['arWater'] = material('arWater', '#4f93b5', 0.06, vary='#5ba0c0', vary_scale=4, coat=0.8)
M['arBronze'] = material('arBronze', '#5c5a48', 0.45, metallic=0.6)
M['arWood'] = material('arWood', '#6b4a2e', 0.75)
M['arLampGlass'] = material('arLampGlass', '#f4e7c4', 0.3)
M['arTrunk'] = banded(material('arTrunk', '#a89e8a', 0.8, vary='#968c78', vary_scale=40), 'Z', 0.314 / (0.4 * S), strength=0.4)
M['arCrown'] = material('arCrown', '#7aa05a', 0.6)
M['arFrond'] = material('arFrond', '#4f8f36', 0.75, vary='#5c9c40', vary_scale=20)

FY, BY = -8.0, 14.0                     # the front and the back of the cathedral
XE = 45.0                               # its ends
Z0 = 1.0                                # its floor, over the steps
FC = -33.0                              # the fountain's middle
PALMS = [(-13.0, -43.0), (13.0, -43.0), (-25.0, -39.0), (25.0, -39.0), (-35.0, -29.0), (35.0, -29.0), (-5.5, -47.0), (5.5, -47.0)]


# ------------------------------------------------------------------ the ground: the street, the plaza's lawns and paths
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > -16.0:
        return 0
    d = math.hypot(X, Y - FC)
    if d < 9.0 or abs(X) < 2.0 or abs(Y - FC) < 2.0 or abs(abs(X) - abs(Y - FC)) < 1.6 or 15.0 < d < 17.5:
        return 1
    return 2


land = ground_tile(lambda x, y: 0.0, [M['arPave'], M['arPath'], M['arLawn']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
COLS = bmesh.new()


def col(x, y, z0, h, r):
    """A Corinthian column: its base, the shaft tapering a little, the bell of its capital and the abacus."""
    K.box('trim', x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35, z0 - 0.02, z0 + h * 0.08)
    bmesh.ops.create_cone(COLS, cap_ends=True, segments=16, radius1=r * S, radius2=r * 0.86 * S, depth=h * 0.76 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.46)))
    bmesh.ops.create_cone(COLS, cap_ends=True, segments=16, radius1=r * 0.86 * S, radius2=r * 1.32 * S, depth=h * 0.09 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.885)))
    K.box('trim', x - r * 1.45, y - r * 1.45, x + r * 1.45, y + r * 1.45, z0 + h * 0.93, z0 + h)


def urn(x, y, z, size=1.0):
    lathe(f'urn{x:+.1f}{y:+.1f}{z:.0f}', M['arTrim'], [(0.0, 0.0), (0.38 * size * S, 0.0), (0.38 * size * S, 0.25 * size * S), (0.55 * size * S, 0.7 * size * S),
                                                      (0.3 * size * S, 1.1 * size * S), (0.42 * size * S, 1.3 * size * S), (0.0, 1.85 * size * S)],
          PL.p(x, y, z), segs=12, smooth=True)


def cross(x, y, z, h=3.0):
    cylinder(f'cross{x:+.0f}{z:.0f}', M['arIron'], 0.1 * S, h * S, PL.p(x, y, z), segs=6)
    bar(f'crossBar{x:+.0f}{z:.0f}', M['arIron'], PL.p(x - 0.8, y, z + h * 0.72), PL.p(x + 0.8, y, z + h * 0.72), 0.17 * S)


# ------------------------------------------------------------------ the steps and the body, its two storeys of columns
XB = 40.0                               # the body's ends, inside the towers
BODY = [(-XB, FY), (XB, FY), (XB, BY), (-XB, BY)]
for k, (d, z) in enumerate(((3.6, 0.35), (2.4, 0.68), (1.2, Z0))):
    K.box('trim' if k == 2 else 'sillar', -XE - 1.0 + d * 0.2, FY - d, XE + 1.0 - d * 0.2, FY + 0.5, -0.2 - 0.01 * k, z)
K.box('sillar', -XB, FY, XB, BY, Z0 - 0.4, 21.0)
K.band('trim', BODY, Z0 - 0.4, Z0 + 0.9, 0.25)
LOW, UP, TOP = 12.6, 13.8, 21.0          # the lower order's top, the upper order's foot, the top cornice
K.band('trim', BODY, LOW - 0.9, LOW, 1.05)
K.cornice('trim', BODY, UP, out=1.35, h=1.2)
K.band('trim', BODY, TOP - 1.4, TOP - 0.8, 0.85)
K.cornice('trim', BODY, TOP, out=1.25, h=0.9)
PAIRS = [8.8, 14.6, 25.4, 31.2]          # the column pairs, each side of the middle
for s in (-1, 1):
    for xp in PAIRS:
        x = s * xp
        K.box('trim', x - 1.45, FY - 1.15, x + 1.45, FY + 0.1, Z0, Z0 + 2.4)             # the pedestal
        K.band('trim', [(x - 1.45, FY - 1.15), (x + 1.45, FY - 1.15), (x + 1.45, FY), (x - 1.45, FY)], Z0 + 2.1, Z0 + 2.4, 0.15)
        K.box('trim', x - 1.3, FY - 1.0, x + 1.3, FY + 0.1, UP - 0.2, UP + 0.9)          # the upper pedestal
        K.box('trim', x - 1.5, FY - 1.25, x + 1.5, FY + 0.1, LOW - 0.86, LOW + 0.04)       # the entablature broken forward over the pair
        K.box('trim', x - 1.4, FY - 1.1, x + 1.4, FY + 0.1, TOP - 1.36, TOP - 0.84)
        for u in (-0.72, 0.72):
            col(x + u, FY - 0.55, Z0 + 2.4, LOW - 0.9 - Z0 - 2.4, 0.42)
            col(x + u, FY - 0.45, UP + 0.9, TOP - 1.4 - UP - 0.9, 0.33)
    for xa, xb in ((PAIRS[0], PAIRS[1]), (PAIRS[2], PAIRS[3]), (PAIRS[3], 35.0)):     # the bays: arched windows below, pedimented ones above
        xm = s * (xa + xb) / 2
        K.window(xm, FY, 5.2, 1.7, 3.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        K.relief('trim', xm, FY, 0.0, -1.0, -0.1, 0.12, [(-1.4, Z0 + 0.9), (1.4, Z0 + 0.9), (1.4, Z0 + 2.9), (-1.4, Z0 + 2.9)])
        K.window(xm, FY, UP + 1.6, 1.5, 2.4, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, hood='pediment', bars=True)
    xs = s * 20.0                                                         # the side portal
    K.portal(xs, FY, Z0, 3.2, 6.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='sillar', door='door', step=0.5)
    for u in (-3.6, 3.6):
        K.box('trim', xs + u - 0.9, FY - 0.95, xs + u + 0.9, FY + 0.1, Z0, Z0 + 1.6)
        col(xs + u, FY - 0.5, Z0 + 1.6, 7.4, 0.36)
    K.relief('trim', xs, FY, 0.0, -1.0, -0.1, 1.05, [(-4.6, Z0 + 9.0), (4.6, Z0 + 9.0), (4.6, Z0 + 9.6), (-4.6, Z0 + 9.6)])
    K.relief('trim', xs, FY, 0.0, -1.0, -0.1, 1.0, [(-4.6, Z0 + 9.6), (4.6, Z0 + 9.6), (0.0, Z0 + 11.3)])
    K.window(xs, FY, UP + 1.2, 2.0, 3.2, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    for u in (-2.6, 2.6):
        K.pilasters(xs + u - 0.3, FY, xs + u + 0.3, FY, 1, UP + 0.6, TOP - 1.5, w=0.55, out=0.25, role='trim')

# ------------------------------------------------------------------ the main portal's frontispiece
PF = FY - 1.4
FRONT = [(-7.0, PF), (7.0, PF), (7.0, FY + 0.2), (-7.0, FY + 0.2)]
K.box('sillar', -7.0, PF, 7.0, FY + 0.2, Z0 - 0.3, TOP + 1.2)
K.band('trim', FRONT, Z0 - 0.3, Z0 + 0.96, 0.2)
K.band('trim', FRONT, LOW - 0.84, LOW + 0.06, 1.0)
K.cornice('trim', FRONT, UP + 0.08, out=1.3, h=1.2)
K.cornice('trim', FRONT, TOP + 1.2, out=1.1, h=0.9)
K.portal(0.0, PF, Z0, 4.4, 8.6, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='sillar', door='door', step=0.5)
for u in (-5.9, -4.6, 4.6, 5.9):
    K.box('trim', u - 0.75, PF - 1.0, u + 0.75, PF + 0.1, Z0, Z0 + 2.4)
    col(u, PF - 0.5, Z0 + 2.4, LOW - 0.9 - Z0 - 2.4, 0.42)
    K.box('trim', u - 0.65, PF - 0.9, u + 0.65, PF + 0.1, UP - 0.2, UP + 0.9)
    col(u, PF - 0.45, UP + 0.9, TOP + 0.3 - UP - 0.9, 0.34)
K.window(0.0, PF, UP + 1.4, 2.8, 4.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.relief('trim', 0.0, PF, 0.0, -1.0, -0.1, 0.2, [(-1.9, UP + 6.9), (1.9, UP + 6.9), (1.9, UP + 7.3), (-1.9, UP + 7.3)])
K.pediment(-7.0, PF, 7.0, PF, TOP + 1.2, 3.6, out=1.0, role='trim', fill='sillar')
K.prism_x('sillar', -6.9, 6.9, [(PF + 0.1, TOP + 1.1), (FY + 0.1, TOP + 1.1), (FY + 0.1, TOP + 4.0), (PF + 0.1, TOP + 4.4)])
cross(0.0, PF - 0.3, TOP + 5.3, 3.2)
for u in (-6.6, 6.6):
    urn(u, PF - 0.4, TOP + 1.2, 1.1)

# ------------------------------------------------------------------ the balustrade and urns along the top
for s in (-1, 1):
    K.parapet([(s * 7.3, FY - 0.9), (s * 34.6, FY - 0.9)], TOP, h=1.2, spacing=0.5, role='trim')
    for xp in PAIRS:
        K.box('trim', s * xp - 0.5, FY - 1.15, s * xp + 0.5, FY - 0.6, TOP - 0.05, TOP + 1.25)
        urn(s * xp, FY - 0.9, TOP + 1.25, 0.9)
for s in (-1, 1):
    K.parapet([(s * 34.6, FY - 0.9), (s * 34.6, BY - 0.9)], TOP, h=1.2, spacing=0.5, role='trim')
K.parapet([(-34.6, BY - 0.9), (34.6, BY - 0.9)], TOP, h=1.2, spacing=0.5, role='trim')

# ------------------------------------------------------------------ the bell towers at the ends
for s in (-1, 1):
    tx, ty = s * 40.0, FY + 4.0
    x0, x1 = tx - 5.15, tx + 5.15
    y0, y1 = FY - 1.0, FY + 9.0
    T0 = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('sillar', x0, y0, x1, y1, Z0 - 0.4, TOP + 1.2)
    K.band('trim', T0, Z0 - 0.4, Z0 + 0.84, 0.3)
    K.band('trim', T0, LOW - 0.9, LOW - 0.06, 1.1)
    K.cornice('trim', T0, UP - 0.06, out=1.4, h=1.2)
    K.cornice('trim', T0, TOP + 1.2, out=1.1, h=0.9)
    for u in (-4.3, 4.3):                                                 # pilasters on its corners, both storeys
        K.pilasters(tx + u - 0.4, y0, tx + u + 0.4, y0, 1, Z0 + 0.9, LOW - 0.9, w=0.7, out=0.3, role='trim')
        K.pilasters(tx + u - 0.4, y0, tx + u + 0.4, y0, 1, UP, TOP + 0.3, w=0.7, out=0.3, role='trim')
    K.window(tx, y0, 4.8, 1.6, 3.4, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(tx, y0, UP + 1.6, 1.4, 2.6, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, hood='pediment', bars=True)
    xo = x0 if s < 0 else x1
    for yy in (y0 + 2.5, y1 - 2.5):
        K.window(xo, yy, 4.8, 1.6, 3.4, float(s), 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        K.window(xo, yy, UP + 1.6, 1.4, 2.6, float(s), 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='pediment', bars=True)
    for k, (hw, za, zb, ow, oh) in enumerate(((4.3, TOP + 1.2, 31.0, 2.4, 5.4), (3.4, 32.4, 38.6, 1.9, 4.2))):
        Q = [(tx - hw, ty - hw), (tx + hw, ty - hw), (tx + hw, ty + hw), (tx - hw, ty + hw)]
        K.box('sillar', tx - hw, ty - hw, tx + hw, ty + hw, za - 0.1, zb)
        K.band('trim', Q, za - 0.1, za + 0.7, 0.2)
        K.cornice('trim', Q, zb + 0.9, out=0.9, h=0.9)
        for (ax, ay), (bx, by), nx, ny in (((tx - hw, ty - hw), (tx + hw, ty - hw), 0.0, -1.0), ((tx + hw, ty - hw), (tx + hw, ty + hw), 1.0, 0.0),
                                           ((tx + hw, ty + hw), (tx - hw, ty + hw), 0.0, 1.0), ((tx - hw, ty + hw), (tx - hw, ty - hw), -1.0, 0.0)):
            cx, cy = (ax + bx) / 2, (ay + by) / 2
            K.opening('trim', cx, cy, za + 0.9, ow + 0.9, oh + 0.6, nx, ny, 'round', 0.45)
            K.opening('dark', cx, cy, za + 1.2, ow, oh, nx, ny, 'round', 0.6)
            K.relief('trim', cx, cy, nx, ny, -0.1, 0.35, [(-ow / 2 - 0.5, za + 0.9), (ow / 2 + 0.5, za + 0.9), (ow / 2 + 0.5, za + 1.2), (-ow / 2 - 0.5, za + 1.2)])
        for cxx, cyy in Q:                                                # columns on its corners
            col(cxx + math.copysign(0.45, cxx - tx), cyy + math.copysign(0.45, cyy - ty), za + 0.7, zb - za - 0.7, 0.4 - 0.06 * k)
        K.parapet(Q, zb + 0.9, closed=True, h=1.0, spacing=0.45, role='trim')
        for cxx, cyy in Q:
            K.box('trim', cxx - 0.45, cyy - 0.45, cxx + 0.45, cyy + 0.45, zb + 0.85, zb + 2.0)
            urn(cxx, cyy, zb + 2.0, 0.9 - 0.1 * k)
    K.dome(tx, ty, 39.4, 2.9, 3.4, M['arVault'], ribs=8, rib_mat=M['arTrim'], drum=1.6, drum_mat=M['arSillar'], cornice_mat=M['arTrim'], drum_windows=4,
           frame='trim', glass='dark', lantern_mat=M['arTrim'], finial='cross', finial_mat=M['arIron'], name=f'cupola{s:+d}')

for s in (-1, 1):                                                         # the ends behind the towers
    for yy in (4.5, 10.5):
        K.window(s * XB, yy, 5.2, 1.6, 3.6, float(s), 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        K.window(s * XB, yy, UP + 1.6, 1.4, 2.6, float(s), 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='pediment', bars=True)

# ------------------------------------------------------------------ the naves' barrel vaults behind the balustrade
for (ya, yb, crest, xa) in ((-3.0, 9.0, 26.0, 34.4), (-7.0, -3.0, 22.6, 34.4), (9.0, 13.0, 22.6, 34.4)):
    ym, rr = (ya + yb) / 2, (yb - ya) / 2
    prof = [(ym + rr * math.cos(math.pi * k / 12), TOP - 0.3 + (crest - TOP + 0.3) * math.sin(math.pi * k / 12)) for k in range(13)]
    K.prism_x('vault', -xa, xa, prof)
ARCH = [(3.0 + 6.15 * math.cos(math.pi * k / 12), TOP - 0.3 + (26.25 - TOP + 0.3) * math.sin(math.pi * k / 12)) for k in range(13)]
for x in (-24.0, -12.0, 12.0, 24.0):                                     # the transverse arches over the vaults
    K.prism_x('trim', x - 0.4, x + 0.4, ARCH)

# ------------------------------------------------------------------ the plaza: the fountain, palms, lamps, benches, people
lathe('basin', M['arTrim'], [(8.6 * S, 0.0), (8.6 * S, 0.9 * S), (8.0 * S, 0.9 * S), (8.0 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(0.0, FC, -0.2), segs=8)
lathe('basinWater', M['arWater'], [(8.05 * S, 0.0), (8.05 * S, 0.12 * S), (0.0, 0.12 * S)], PL.p(0.0, FC, 0.45), segs=8)
lathe('fountain', M['arBronze'], [(0.0, 0.0), (1.1 * S, 0.0), (0.8 * S, 1.6 * S), (0.5 * S, 2.2 * S), (2.8 * S, 2.9 * S), (2.9 * S, 3.2 * S), (0.5 * S, 3.2 * S),
                                  (0.4 * S, 4.6 * S), (1.6 * S, 5.1 * S), (1.7 * S, 5.35 * S), (0.3 * S, 5.35 * S), (0.25 * S, 6.4 * S), (0.0, 6.6 * S)],
      PL.p(0.0, FC, 0.5), segs=24, smooth=True)
FROND = bmesh.new()


def frond(bm, x, y, z, a, length, lift, droop):
    """A palm's frond: a strip folded down its middle, rising from the crown and arching over and down."""
    rows = []
    ca, sa = math.cos(a), math.sin(a)
    for i in range(9):
        t = i / 8
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = 0.75 * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.05
        rows.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.15 if s == 0 else -0.05))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


for j, (x, y) in enumerate(PALMS):
    h = rng.uniform(13.0, 15.5)
    lathe(f'palm{j}', M['arTrunk'], [(0.62 * S, 0.0), (0.5 * S, 1.5 * S), (0.46 * S, h * 0.5 * S), (0.42 * S, (h - 2.4) * S), (0.0, (h - 2.4) * S)], PL.p(x, y, 0.0),
          segs=12, smooth=True)
    lathe(f'crown{j}', M['arCrown'], [(0.44 * S, 0.0), (0.5 * S, 1.2 * S), (0.36 * S, 2.3 * S), (0.0, 2.6 * S)], PL.p(x, y, h - 2.4), segs=12, smooth=True)
    for f in range(12):
        frond(FROND, x, y, h, 2 * math.pi * f / 12 + j, rng.uniform(4.2, 5.0), 1.0, 3.2)
    for f in range(5):
        frond(FROND, x, y, h + 0.1, 2 * math.pi * (f + 0.5) / 5 + j, 3.2, 1.8, 1.0)
finish('fronds', FROND, M['arFrond'], smooth_all=True)
for x, y in ((-6.0, -19.0), (6.0, -19.0), (-20.0, -18.5), (20.0, -18.5), (-34.0, -18.5), (34.0, -18.5), (-11.0, -33.0), (11.0, -33.0)):
    K.lamp(x, y, 4.2, 'iron')
for x, y in ((-9.6, -27.0), (9.6, -27.0), (-9.6, -39.0), (9.6, -39.0)):
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.4, 0.5)
    K.box('wood', x - 1.0, y + 0.15, x + 1.0, y + 0.25, 0.5, 1.0)
    for u in (-0.8, 0.8):
        K.box('iron', x + u - 0.05, y - 0.2, x + u + 0.05, y + 0.2, 0.0, 0.4)
spots = [(rng.uniform(-40.0, 40.0), rng.uniform(-15.5, -11.0)) for _ in range(14)] + [(rng.uniform(-1.4, 1.4), rng.uniform(-48.0, -18.0)) for _ in range(4)] + \
        [(12.5 * math.cos(a), FC + 12.5 * math.sin(a)) for a in (0.4, 1.9, 3.3, 4.4, 5.6)]
K.people([(x, y) for x, y in spots if all(math.hypot(x - px, y - py) > 2.5 for px, py in PALMS)] + [(rng.uniform(-30.0, 30.0), FY - 2.0, 0.68) for _ in range(5)],
         PL.people_scale(), seed=1868)
finish('columns', COLS, M['arTrim'])
K.build({'sillar': M['arSillar'], 'trim': M['arTrim'], 'vault': M['arVault'], 'shade': M['arShade'], 'dark': M['arDark'], 'glass': M['arGlass'],
         'door': M['arDoor'], 'iron': M['arIron'], 'wood': M['arWood'], 'lampGlass': M['arLampGlass']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('arequipa')
