# Morelia's cathedral and the Plaza de Armas, in the high-quality look (hq.py, parts.py), laid out in metres
# (the cathedral drawn shorter than it is, its towers lower): the front of warm rose trachyte between its
# two towers, three portals in their arched orders, the relief panel and the choir window over the middle
# one, paired pilasters and the entablatures between the storeys, the crest with its cross; the towers'
# bases, their two belfry stages of arched openings between columns, the balustrades and finials, the
# cupolas and lanterns; the nave behind with its buttresses, windows and balustrade, the vault, the
# transept, and the dome over the crossing on its windowed drum, its tiles glazed blue and white, its
# lantern and cross; the atrium on its platform with its steps and railing. In front, the street and the
# Plaza de Armas with its lawns, paths, laurels, kiosk, lamps and benches, and the arcades of the portal
# on its east side, two storeys of rose stone with their round arches on columns and iron balconies.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P morelia.py -- morelia-1024.png 1024 morelia.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1744)
PL = Plan(0.031, origin=(0.0, -2.0))
S = PL.S


def dressed(name, base, mortar, vary, w, h, squash=0.72):
    """Big dressed blocks in uneven courses: ashlar with its joints near the stone's colour, the blocks
    shortened on every third course and the courses set off unevenly, so they never read as brick."""
    mat = ashlar(name, base, mortar, vary, w, h, S, rough=0.88)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset, node.offset_frequency = 0.37, 2
            node.squash, node.squash_frequency = squash, 3
            node.inputs['Color2'].default_value = (0.95, 0.94, 0.93, 1)
        if node.bl_idname == 'ShaderNodeBump':
            node.inputs['Strength'].default_value = 0.22                # shallow joints: dressed stone, not brick
    return cavity(mat, 0.03, 0.5)


M['mrStone'] = dressed('mrStone', '#cfae97', '#ae907b', '#cbaa94', 2.6, 0.9)
M['mrPortal'] = dressed('mrPortal', '#d4b59f', '#b39580', '#d0b19b', 2.2, 0.8)
M['mrTrim'] = cavity(material('mrTrim', '#dbc1ab', 0.62, vary='#d3b8a2', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['mrVault'] = cavity(material('mrVault', '#cdb09b', 0.8, vary='#c4a791', vary_scale=10, bump=0.1, bump_scale=200), 0.02, 0.5)
M['mrDome'] = material('mrDome', '#5e84ab', 0.3, vary='#e6e2d6', vary_scale=40, bump=0.06, bump_scale=300, coat=0.4)
M['mrShade'] = material('mrShade', '#5e5048', 0.9)
M['mrDark'] = material('mrDark', '#2f2a27', 0.9)
M['mrDoor'] = material('mrDoor', '#5b3a24', 0.7, vary='#4d3020', vary_scale=30)
M['mrGlass'] = material('mrGlass', '#44515d', 0.3, vary='#4f5e6b', vary_scale=4)
M['mrIron'] = material('mrIron', '#2e3134', 0.5, metallic=0.6)
M['mrWood'] = material('mrWood', '#6b4a2e', 0.75)
M['mrLampGlass'] = material('mrLampGlass', '#f4e7c4', 0.3)
M['mrKiosk'] = material('mrKiosk', '#3f5a4e', 0.5, metallic=0.4)
M['mrAtrium'] = dressed('mrAtrium', '#cbb8a5', '#bba895', '#c4b19e', 1.2, 1.2, squash=0.9)
M['mrPave'] = ashlar('mrPave', '#c9c1b2', '#ada596', '#c0b8a9', 1.0, 0.8, S)
M['mrPath'] = material('mrPath', '#d8ccb6', 0.9, vary='#cec1aa', vary_scale=40, bump=0.2, bump_scale=300)
M['mrLawn'] = material('mrLawn', '#68a043', 0.9, vary='#5b9139', vary_scale=12, bump=0.3, bump_scale=200)
M['mrStreet'] = material('mrStreet', '#8f8b84', 0.9, vary='#86827b', vary_scale=30, bump=0.2, bump_scale=300)
M['mrSoil'] = material('mrSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)

FY = -4.0                                # the front of the cathedral between its towers
Z0 = 1.2                                 # the atrium's floor
LOW, MID, TOP = 11.0, 20.0, 28.0         # the entablatures and the front's cornice
BX, BY = 16.0, 38.0                      # the body's half width and its back
TX0, TX1 = 10.5, 20.5                    # the towers' inner and outer sides
TY0, TY1 = FY - 1.5, FY + 8.5            # the towers' front and back
ATRIUM = (-27.0, -12.0, 27.0, 46.0)
PLAZA = (-40.0, -52.0, 18.5, -19.0)
PORTAL = (24.5, -32.0, 32.0, -9.0)       # the arcaded portal on the plaza's east side
KIOSK = (-9.0, -34.0)
LAURELS = [(-34.0, -23.5), (-27.0, -22.5), (-20.0, -23.0), (11.5, -24.0), (-33.0, -30.0), (-28.0, -36.0), (-19.0, -41.0), (13.0, -33.0), (5.0, -42.5),
           (-38.5, -3.0), (-36.5, 5.0)]
COLS = bmesh.new()


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def inside(X, Y, box):
    x0, y0, x1, y1 = box
    return x0 < X < x1 and y0 < Y < y1


# ------------------------------------------------------------------ the ground: the streets, the plaza's lawns and paths, the gardens
def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if inside(X, Y, PLAZA):
        dx, dy = X - KIOSK[0], Y - KIOSK[1]
        d = math.hypot(dx, dy)
        if d < 9.0 or abs(dx) < 1.8 or abs(dy) < 1.8 or abs(abs(dx) - abs(dy)) < 1.4 or X > PLAZA[2] - 2.0 or Y > PLAZA[3] - 2.0 or 14.0 < d < 16.0:
            return 1
        return 2
    if X < -28.0 and Y > -17.0:
        return 2 if (X + 34.0) ** 2 + (Y - 2.0) ** 2 > 16.0 else 1
    return 3 if (PLAZA[3] < Y < ATRIUM[1] - 1.8 or PLAZA[2] < X < PORTAL[0] or X > PORTAL[2]) else 0


land = ground_tile(lambda x, y: 0.0, [M['mrPave'], M['mrPath'], M['mrLawn'], M['mrStreet']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def col(x, y, z0, h, r, role='trim'):
    """A column: its base, the shaft tapering a little, the bell of its capital and the abacus."""
    K.box(role, x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35, z0 - 0.02, z0 + h * 0.08)
    bmesh.ops.create_cone(COLS, cap_ends=True, segments=16, radius1=r * S, radius2=r * 0.86 * S, depth=h * 0.76 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.46)))
    bmesh.ops.create_cone(COLS, cap_ends=True, segments=16, radius1=r * 0.86 * S, radius2=r * 1.32 * S, depth=h * 0.09 * S,
                          matrix=Matrix.Translation(PL.p(x, y, z0 + h * 0.885)))
    K.box(role, x - r * 1.45, y - r * 1.45, x + r * 1.45, y + r * 1.45, z0 + h * 0.93, z0 + h)


def cross(x, y, z, h=3.0, name='cross'):
    cylinder(name, M['mrIron'], 0.1 * S, h * S, PL.p(x, y, z), segs=6)
    bar(name + 'Bar', M['mrIron'], PL.p(x - 0.8, y, z + h * 0.72), PL.p(x + 0.8, y, z + h * 0.72), 0.17 * S)


def finial(x, y, z, size=1.0):
    """A stone finial on a balustrade: a little pedestal, a ball and its point."""
    K.box('trim', x - 0.4 * size, y - 0.4 * size, x + 0.4 * size, y + 0.4 * size, z - 0.05, z + 0.8 * size)
    lathe(f'finial{x:+.1f}{y:+.1f}{z:.0f}', M['mrTrim'], [(0.0, 0.0), (0.34 * size * S, 0.0), (0.42 * size * S, 0.45 * size * S), (0.22 * size * S, 0.9 * size * S),
                                                         (0.08 * size * S, 1.6 * size * S), (0.0, 1.7 * size * S)], PL.p(x, y, z + 0.8 * size), segs=10, smooth=True)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the atrium: its platform, steps and railing
K.clipped('atrium', rect(*ATRIUM), -0.2, Z0)
for k, (d, z) in enumerate(((0.95, 0.8), (1.9, 0.4))):
    K.box('trim', ATRIUM[0] + 0.2 * (k + 1), ATRIUM[1] - d, ATRIUM[2] - 0.2 * (k + 1), ATRIUM[1] + 0.05, -0.2, z)
for x in [ATRIUM[0] + 0.6 + 4.1 * k for k in range(14)]:
    if abs(x) > 5.0:
        K.box('trim', x - 0.35, ATRIUM[1] + 0.25, x + 0.35, ATRIUM[1] + 0.95, Z0 - 0.05, Z0 + 1.5)
for x0, x1 in ((ATRIUM[0] + 0.6, -4.6), (4.6, ATRIUM[2] - 0.6)):
    K.box('iron', x0, ATRIUM[1] + 0.55, x1, ATRIUM[1] + 0.65, Z0 + 1.15, Z0 + 1.25)
    K.box('iron', x0, ATRIUM[1] + 0.55, x1, ATRIUM[1] + 0.65, Z0 + 0.15, Z0 + 0.22)
    for k in range(int((x1 - x0) / 0.3)):
        x = x0 + 0.15 + 0.3 * k
        K.box('iron', x - 0.03, ATRIUM[1] + 0.57, x + 0.03, ATRIUM[1] + 0.63, Z0, Z0 + 1.2)


# ------------------------------------------------------------------ the front between the towers
FRONT = rect(-TX0, FY, TX0, FY + 4.0)
K.box('stone', -TX0, FY, TX0, FY + 4.0, Z0 - 0.4, TOP)
K.box('stone', -TX0, FY + 3.9, TX0, BY, Z0 - 0.4, 19.0)
K.band('trim', FRONT, Z0 - 0.4, Z0 + 0.9, 0.25)
K.band('trim', FRONT, LOW - 1.6, LOW - 0.9, 0.3)
K.cornice('trim', FRONT, LOW, out=1.2, h=0.8)
K.band('trim', FRONT, MID - 1.6, MID - 0.9, 0.3)
K.cornice('trim', FRONT, MID, out=1.15, h=0.8)
K.band('trim', FRONT, TOP - 1.8, TOP - 1.0, 0.3)
K.cornice('trim', FRONT, TOP, out=1.2, h=0.9)
for s in (-1, 1):
    for xp in (3.8, 5.0, 9.6):
        x = s * xp
        K.pilasters(x - 0.3, FY, x + 0.3, FY, 1, Z0 + 0.9, LOW - 0.85, w=0.7, out=0.35, role='trim')
        K.pilasters(x - 0.3, FY, x + 0.3, FY, 1, LOW + 0.1, MID - 0.85, w=0.65, out=0.3, role='trim')
        K.pilasters(x - 0.3, FY, x + 0.3, FY, 1, MID + 0.1, TOP - 0.95, w=0.6, out=0.3, role='trim')
    xs = s * 7.3                                                       # the side portals, the niches and windows over them
    K.portal(xs, FY, Z0, 2.2, 5.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='stone', door='door', step=0.4)
    K.opening('trim', xs, FY, LOW + 1.4, 2.1, 4.6, 0.0, -1.0, 'round', 0.4)
    K.opening('shade', xs, FY, LOW + 1.7, 1.5, 3.9, 0.0, -1.0, 'round', 0.55)
    K.window(xs, FY, MID + 1.8, 1.5, 3.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.portal(0.0, FY, Z0, 3.6, 7.4, 0.0, -1.0, orders=3, shape='round', frame='trim', inner='stone', door='door', step=0.5)
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.1, 0.3, [(-2.9, LOW + 0.5), (2.9, LOW + 0.5), (2.9, MID - 1.3), (-2.9, MID - 1.3)])     # the relief panel
K.relief('stone', 0.0, FY, 0.0, -1.0, -0.1, 0.42, [(-2.4, LOW + 0.9), (2.4, LOW + 0.9), (2.4, MID - 1.7), (-2.4, MID - 1.7)])
K.opening('shade', 0.0, FY, LOW + 1.4, 1.8, 5.0, 0.0, -1.0, 'round', 0.95)
for u in (-1.6, 1.6):
    K.opening('trim', u, FY, LOW + 1.3, 0.8, 3.6, 0.0, -1.0, 'round', 0.9)
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.1, 0.25, [(-2.1, MID + 0.6), (2.1, MID + 0.6), (2.1, MID + 5.7), (-2.1, MID + 5.7)])
K.window(0.0, FY, MID + 1.2, 2.6, 3.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=True, depth=0.6)
CREST = [(-6.4, TOP - 0.2), (6.4, TOP - 0.2), (6.4, TOP + 2.4)] + [(6.4 * math.cos(math.pi * k / 12), TOP + 2.4 + 3.6 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(-6.4, TOP + 2.4)]
K.relief('stone', 0.0, FY + 0.7, 0.0, -1.0, -0.6, 0.75, CREST)
K.relief('trim', 0.0, FY + 0.7, 0.0, -1.0, -0.65, 0.95, [(-6.9, TOP + 2.2), (6.9, TOP + 2.2), (6.9, TOP + 2.8), (-6.9, TOP + 2.8)])
K.opening('trim', 0.0, FY + 0.7, TOP + 3.0, 1.8, 2.2, 0.0, -1.0, 'round', 1.6)
K.opening('shade', 0.0, FY + 0.7, TOP + 3.2, 1.2, 1.8, 0.0, -1.0, 'round', 1.7)
cross(0.0, FY + 0.7, TOP + 6.0, 3.2, 'frontCross')
for s in (-1, 1):
    K.parapet([(s * 6.6, FY + 0.6), (s * (TX0 - 0.1), FY + 0.6)], TOP, h=1.1, spacing=0.45, role='trim')
    finial(s * 6.9, FY + 0.6, TOP + 0.1, 1.0)


# ------------------------------------------------------------------ the towers
for s in (-1, 1):
    tx, ty = s * (TX0 + TX1) / 2, (TY0 + TY1) / 2
    x0, x1 = min(s * TX0, s * TX1), max(s * TX0, s * TX1)
    T0 = rect(x0, TY0, x1, TY1)
    K.box('stone', x0, TY0, x1, TY1, Z0 - 0.4, TOP + 0.6)
    K.band('trim', T0, Z0 - 0.4, Z0 + 0.9, 0.3)
    for z, out in ((LOW, 1.25), (MID, 1.2), (TOP + 0.6, 1.25)):
        K.band('trim', T0, z - 1.6, z - 0.9, 0.3)
        K.cornice('trim', T0, z, out=out, h=0.8)
    xo = x1 if s > 0 else x0
    for u in (-4.2, 4.2):                                              # pilasters on the front and the outer side
        for za, zb in ((Z0 + 0.9, LOW - 0.85), (LOW + 0.1, MID - 0.85), (MID + 0.1, TOP - 0.25)):
            K.pilasters(tx + u - 0.35, TY0, tx + u + 0.35, TY0, 1, za, zb, w=0.8, out=0.35, role='trim')
            yy = ty + u
            if s > 0:
                K.pilasters(xo, yy - 0.35, xo, yy + 0.35, 1, za, zb, w=0.8, out=0.35, role='trim')
            else:
                K.pilasters(xo, yy + 0.35, xo, yy - 0.35, 1, za, zb, w=0.8, out=0.35, role='trim')
    K.window(tx, TY0, Z0 + 3.4, 1.3, 2.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(tx, TY0, LOW + 2.0, 1.3, 2.6, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, hood='pediment', bars=True)
    K.window(tx, TY0, MID + 2.2, 1.8, 2.8, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(xo, ty, LOW + 2.0, 1.3, 2.6, float(s), 0.0, shape='rect', frame='trim', glass='glass', sill=True, hood='pediment', bars=True)
    K.window(xo, ty, MID + 2.2, 1.8, 2.8, float(s), 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    for k, (hw, za, zb, ow, oh) in enumerate(((4.2, TOP + 0.6, 37.6, 2.4, 5.4), (3.3, 38.8, 45.6, 1.9, 4.2))):
        Q = rect(tx - hw, ty - hw, tx + hw, ty + hw)
        K.box('stone', tx - hw, ty - hw, tx + hw, ty + hw, za - 0.1, zb)
        K.band('trim', Q, za - 0.1, za + 0.7, 0.2)
        K.cornice('trim', Q, zb + 0.9, out=0.9, h=0.9)
        for (ax, ay), (bx, by), nx, ny in (((tx - hw, ty - hw), (tx + hw, ty - hw), 0.0, -1.0), ((tx + hw, ty - hw), (tx + hw, ty + hw), 1.0, 0.0),
                                           ((tx + hw, ty + hw), (tx - hw, ty + hw), 0.0, 1.0), ((tx - hw, ty + hw), (tx - hw, ty - hw), -1.0, 0.0)):
            cx, cy = (ax + bx) / 2, (ay + by) / 2
            K.opening('trim', cx, cy, za + 0.9, ow + 0.9, oh + 0.6, nx, ny, 'round', 0.45)
            K.opening('dark', cx, cy, za + 1.2, ow, oh, nx, ny, 'round', 0.6)
            K.relief('trim', cx, cy, nx, ny, -0.1, 0.35, [(-ow / 2 - 0.5, za + 0.9), (ow / 2 + 0.5, za + 0.9), (ow / 2 + 0.5, za + 1.2), (-ow / 2 - 0.5, za + 1.2)])
        for cxx, cyy in Q:                                            # columns on its corners
            col(cxx + math.copysign(0.45, cxx - tx), cyy + math.copysign(0.45, cyy - ty), za + 0.7, zb - za - 0.7, 0.4 - 0.06 * k)
        K.parapet(Q, zb + 0.9, closed=True, h=1.0, spacing=0.45, role='trim')
        for cxx, cyy in Q:
            finial(cxx, cyy, zb + 0.85, 0.9 - 0.1 * k)
    K.dome(tx, ty, 46.4, 2.7, 3.2, M['mrVault'], ribs=8, rib_mat=M['mrTrim'], drum=1.8, drum_mat=M['mrStone'], cornice_mat=M['mrTrim'], drum_windows=4,
           frame='trim', glass='dark', lantern_mat=M['mrTrim'], finial='cross', finial_mat=M['mrIron'], name=f'cupola{s:+d}')


# ------------------------------------------------------------------ the body: the aisles, the nave's vault, the transept, the dome
TR0, TR1, TRX = 20.0, 30.0, 22.0                                        # the transept
BUTTS = (TY1 + 2.0, 12.0, 17.0, TR1 + 2.6)                              # the buttresses along the aisles
for s in (-1, 1):
    K.box('stone', min(s * TX0, s * BX), TY1 - 0.5, max(s * TX0, s * BX), BY, Z0 - 0.4, 19.0)
    K.box('stone', min(s * BX, s * TRX), TR0, max(s * BX, s * TRX), TR1, Z0 - 0.4, 19.0)
BODY = [(-BX, TY1 - 0.5), (BX, TY1 - 0.5), (BX, TR0), (TRX, TR0), (TRX, TR1), (BX, TR1), (BX, BY), (-BX, BY), (-BX, TR1), (-TRX, TR1), (-TRX, TR0), (-BX, TR0)]
K.band('trim', BODY, Z0 - 0.4, Z0 + 0.9, 0.25)
K.cornice('trim', BODY, 19.0, out=0.9, h=0.8)
for s in (-1, 1):
    x = s * BX
    for y in BUTTS:
        K.buttress(x, y, float(s), 0.0, 1.6, 1.8, 17.8, steps=2, role='stone', z0=Z0 - 0.4)
    for y in (TY1 + 4.5, 14.5):
        K.window(x, y, 8.6, 1.6, 4.2, float(s), 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(x, TR1 + 5.2, 8.6, 1.6, 4.2, float(s), 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(s * TRX, (TR0 + TR1) / 2, 7.0, 2.6, 6.0, float(s), 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    ya, yb = (TR0 + 0.4, TR1 - 0.4) if s > 0 else (TR1 - 0.4, TR0 + 0.4)
    K.pediment(s * TRX, ya, s * TRX, yb, 19.0, 3.2, out=0.8, role='trim', fill='stone')
    K.parapet([(s * (BX - 0.5), TY1 + 0.3), (s * (BX - 0.5), TR0 - 0.3)], 19.0, h=1.0, spacing=0.45, role='trim')
    K.parapet([(s * (BX - 0.5), TR1 + 0.3), (s * (BX - 0.5), BY - 0.5)], 19.0, h=1.0, spacing=0.45, role='trim')
    for y in BUTTS:
        finial(s * (BX + 0.4), y, 18.95, 0.8)
VAULT = [(7.2 * math.cos(math.pi * k / 12), 18.6 + 6.4 * math.sin(math.pi * k / 12)) for k in range(13)]
K.prism_y('vault', FY + 4.0, BY - 0.6, VAULT)
TVAULT = [((TR0 + TR1) / 2 + 5.0 * math.cos(math.pi * k / 12), 18.6 + 5.4 * math.sin(math.pi * k / 12)) for k in range(13)]
K.prism_x('vault', -TRX + 0.6, TRX - 0.6, TVAULT)
for y in (8.0, 14.0, TR1 + 4.0):                                       # the transverse arches over the nave's vault
    K.prism_y('trim', y - 0.4, y + 0.4, [(x * 1.03, z + 0.15) for x, z in VAULT])
DC = (0.0, (TR0 + TR1) / 2)
K.box('stone', DC[0] - 7.4, DC[1] - 7.4, DC[0] + 7.4, DC[1] + 7.4, 18.0, 25.6)
K.cornice('trim', rect(DC[0] - 7.4, DC[1] - 7.4, DC[0] + 7.4, DC[1] + 7.4), 25.6, out=0.8, h=0.8)
for cx, cy in rect(DC[0] - 7.4, DC[1] - 7.4, DC[0] + 7.4, DC[1] + 7.4):
    finial(cx, cy, 25.55, 1.0)
K.dome(DC[0], DC[1], 25.6, 6.0, 7.2, M['mrDome'], ribs=8, rib_mat=M['mrTrim'], drum=5.2, drum_mat=M['mrStone'], cornice_mat=M['mrTrim'], drum_windows=8,
       frame='trim', glass='dark', lantern_mat=M['mrTrim'], finial='cross', finial_mat=M['mrIron'], name='dome')
APSE = [(-BX + 2.0, BY - 0.5), (BX - 2.0, BY - 0.5), (BX - 6.0, BY + 5.0), (-BX + 6.0, BY + 5.0)]
K.solid('stone', APSE, Z0 - 0.4, 17.0)
K.band('trim', APSE, 16.2, 17.0, 0.6)
K.polygon_roof('vault', [(-BX + 1.6, BY - 0.6), (BX - 1.6, BY - 0.6), (BX - 5.8, BY + 5.6), (-BX + 5.8, BY + 5.6)], (0.0, BY - 0.6, 22.0), 16.9)


# ------------------------------------------------------------------ the arcaded portal on the plaza's east side
px0, py0, px1, py1 = PORTAL
K.box('portal', px0 + 3.6, py0 + 0.05, px1, py1 - 0.05, -0.2, 5.65)
K.box('portal', px0, py0, px1, py1, 5.6, 12.0)
K.box('portal', px0 + 0.05, py0 + 0.05, px0 + 0.75, py1 - 0.05, -0.2, 5.62)
BAYS = 7
bay = (py1 - py0) / BAYS
for k in range(BAYS):
    y = py0 + bay * (k + 0.5)
    K.opening('trim', px0 + 0.05, y, -0.05, bay - 0.7, 4.75, -1.0, 0.0, 'round', 0.3)
    K.opening('dark', px0 + 0.05, y, -0.05, bay - 1.3, 4.35, -1.0, 0.0, 'round', 0.42)
    K.window(px0, y, 6.8, 1.2, 2.4, -1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=False, hood='cornice', bars=True)
    K.balcony(px0, y, 6.75, 1.9, -1.0, 0.0, depth=0.8, slab='trim', rail='iron')
for k in range(BAYS + 1):
    col(px0 - 0.25, py0 + bay * k, 0.0, 3.8, 0.32)
K.band('trim', rect(px0, py0, px1, py1), 5.3, 5.9, 0.25)
K.cornice('trim', rect(px0, py0, px1, py1), 12.0, out=0.7, h=0.7)
K.parapet(rect(px0 + 0.3, py0 + 0.3, px1 - 0.3, py1 - 0.3), 12.0, closed=True, h=0.9, spacing=0.45, role='trim')
K.window(px0 + 4.0, py0, 6.8, 1.2, 2.4, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=False, hood='cornice', bars=True)
K.window(px0 + 4.0, py0, 1.6, 1.2, 2.4, 0.0, -1.0, shape='rect', frame='trim', glass='glass', sill=True, bars=True)


# ------------------------------------------------------------------ the plaza: the kiosk, laurels, lamps, benches; the garden on the west; people
kx, ky = KIOSK
K.solid('trim', [(kx + 4.6 * math.cos(math.pi * (k + 0.5) / 4), ky + 4.6 * math.sin(math.pi * (k + 0.5) / 4)) for k in range(8)], -0.2, 1.3)
for k in range(8):
    a = math.pi * (k + 0.5) / 4
    x, y = kx + 4.0 * math.cos(a), ky + 4.0 * math.sin(a)
    K.box('kiosk', x - 0.1, y - 0.1, x + 0.1, y + 0.1, 1.25, 4.8)
K.band('kiosk', [(kx + 4.0 * math.cos(math.pi * (k + 0.5) / 4), ky + 4.0 * math.sin(math.pi * (k + 0.5) / 4)) for k in range(8)], 1.9, 2.0, 0.08)
lathe('kioskRoof', M['mrKiosk'], [(5.0 * S, 0.0), (4.6 * S, 0.5 * S), (2.2 * S, 2.0 * S), (0.5 * S, 2.6 * S), (0.0, 3.2 * S)], PL.p(kx, ky, 4.75), segs=8, smooth=True)
for x, y in LAURELS:
    tree(f'laurel{x:+.0f}{y:+.0f}', *PL.xy(x, y), h=7.6 * S, r=3.2 * S, mat='leafDark')
for x, y in ((-2.0, -20.5), (8.0, -20.5), (-14.0, -20.5), (-26.0, -20.5), (16.5, -27.0), (16.5, -40.0), (-9.0, -24.0), (-9.0, -44.0), (1.0, -34.0), (-19.0, -34.0)):
    K.lamp(x, y, 4.2, 'iron')
for x, y in ((-3.6, -27.5), (-14.4, -27.5), (-3.6, -40.5), (-14.4, -40.5)):
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, 0.4, 0.5)
    K.box('wood', x - 1.0, y + 0.15, x + 1.0, y + 0.25, 0.5, 1.0)
    for u in (-0.8, 0.8):
        K.box('iron', x + u - 0.05, y - 0.2, x + u + 0.05, y + 0.2, 0.0, 0.4)
spots = [(rng.uniform(-30.0, 22.0), rng.uniform(-18.5, -14.5)) for _ in range(10)] + [(rng.uniform(19.5, 23.5), rng.uniform(-36.0, -10.0)) for _ in range(4)]
spots += [(kx + 11.5 * math.cos(a), ky + 11.5 * math.sin(a)) for a in (0.3, 1.6, 2.9, 4.1, 5.4)] + [(rng.uniform(-6.0, 6.0), rng.uniform(-38.0, -22.0)) for _ in range(4)]
spots = [(x, y) for x, y in spots if all(math.hypot(x - lx, y - ly) > 3.6 for lx, ly in LAURELS) and math.hypot(x - kx, y - ky) > 5.5]
K.people(spots + [(rng.uniform(-22.0, 22.0), rng.uniform(-11.0, -7.0), Z0) for _ in range(6)], PL.people_scale(), seed=1744)

finish('columns', COLS, M['mrTrim'])
K.build({'stone': M['mrStone'], 'portal': M['mrPortal'], 'trim': M['mrTrim'], 'vault': M['mrVault'], 'shade': M['mrShade'], 'dark': M['mrDark'],
         'glass': M['mrGlass'], 'door': M['mrDoor'], 'iron': M['mrIron'], 'wood': M['mrWood'], 'lampGlass': M['mrLampGlass'], 'kiosk': M['mrKiosk'],
         'atrium': M['mrAtrium']})
TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('morelia')
