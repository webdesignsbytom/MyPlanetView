# Ōura Church (Ōura Tenshudō), Nagasaki, Japan, in the high-quality look (hq.py, parts.py), laid out in
# metres, close round the church: the white Gothic church of 1864 on its hillside terrace, its nave with
# lower aisles under grey Japanese tiles, the front tower with the pointed portal, the rose and the
# octagonal belfry with pointed openings under the octagonal spire and its cross, pinnacles at the aisles'
# corners, pointed windows and buttresses down the sides, clerestory windows above; the white statue of
# the Virgin on her pedestal in the paved forecourt. The stone stairs climbing to it from the street in
# two flights through the stone retaining walls (ishigaki) of the terraces, with their parapets. On the
# terrace below, two Glover-style colonial bungalows on stone bases under big hipped tile roofs: one with a
# veranda of slender white posts, railings and green-shuttered French windows, the other with a veranda
# of Tuscan stone columns; their chimneys. Garden planting all round: clipped azaleas, some in flower,
# stone lanterns, Japanese black pines in groups with their layered crowns; paved terraces, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P oura-church.py -- oura-church-1024.png 1024 oura-church.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.053, origin=(0.0, -3.0))
S = PL.S

M['ocWhite'] = material('ocWhite', '#f3f1ec', 0.7, vary='#e8e5de', vary_scale=40, bump=0.08, bump_scale=200)
M['ocTrim'] = material('ocTrim', '#d9d6cf', 0.6)
M['ocCream'] = material('ocCream', '#efe6cf', 0.75, vary='#e5dbc2', vary_scale=40)
M['ocStoneHouse'] = material('ocStoneHouse', '#cbbfa6', 0.8, vary='#bfb39a', vary_scale=40, bump=0.25, bump_scale=300)
M['ocGlass'] = material('ocGlass', '#3b4a6b', 0.3, vary='#4b3d66', vary_scale=6)
M['ocDoor'] = material('ocDoor', '#5a3f2c', 0.6)
M['ocShutter'] = material('ocShutter', '#4f7a5a', 0.6)
M['ocDark'] = material('ocDark', '#2a2c30', 0.8)
M['ocTile'] = banded(material('ocTile', '#4a4d52', 0.6, vary='#43464b', vary_scale=20), 'Y', 1.0 / (0.3 * S), strength=0.3)
M['ocTileX'] = banded(material('ocTileX', '#4a4d52', 0.6, vary='#43464b', vary_scale=20), 'X', 1.0 / (0.3 * S), strength=0.3)
M['ocSpire'] = material('ocSpire', '#55595e', 0.55)
M['ocWall'] = material('ocWall', '#8c877e', 0.9, vary='#77726a', vary_scale=120, bump=0.6, bump_scale=380)
M['ocStep'] = material('ocStep', '#aaa498', 0.85, vary='#9d978b', vary_scale=40, bump=0.2, bump_scale=300)
M['ocLantern'] = material('ocLantern', '#9b968c', 0.9, vary='#8a857b', vary_scale=40, bump=0.4, bump_scale=300)
M['ocDeck'] = banded(material('ocDeck', '#9a7c5a', 0.75), 'X', 1.0 / (0.2 * S), strength=0.25)
M['ocLawn'] = material('ocLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['ocMoss'] = material('ocMoss', '#5f8a43', 0.95, vary='#6c9a4b', vary_scale=20, bump=0.3, bump_scale=200)
M['ocPaving'] = material('ocPaving', '#b3aca0', 0.85, vary='#a69f93', vary_scale=60, bump=0.2, bump_scale=400)
M['ocGravel'] = material('ocGravel', '#cfc8b8', 0.9, vary='#c3bcac', vary_scale=200, bump=0.3, bump_scale=600)
M['ocRoad'] = material('ocRoad', '#6f6d69', 0.9, vary='#67655f', vary_scale=60, bump=0.2, bump_scale=400)
M['ocPine'] = material('ocPine', '#3e5d34', 0.85, vary='#4a6b3d', vary_scale=14, bump=0.5, bump_scale=120)
M['ocAzalea'] = material('ocAzalea', '#3d6a38', 0.8, vary='#477742', vary_scale=14, bump=0.35, bump_scale=160)
M['ocAzaleaPink'] = material('ocAzaleaPink', '#d98cb5', 0.75, vary='#e3a2c4', vary_scale=14, bump=0.35, bump_scale=160)
M['ocAzaleaWhite'] = material('ocAzaleaWhite', '#eeeadf', 0.75, vary='#e2ddd0', vary_scale=14, bump=0.35, bump_scale=160)
M['ocLamp'] = material('ocLamp', '#f3e2b0', 0.3)

ZF, Z1 = 6.0, 3.0                              # the church's terrace and the one below
WALL1, WALL2 = (-19.6, -18.0), (-8.0, -6.4)    # the retaining walls, front and back faces
STAIR = 2.8                                    # the flights' half-width
STREET = (-30.0, -25.0)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def side(X):
    return smooth((24.0 - abs(X)) / 4.0)


def ground(X, Y):
    """The hillside in two terraces behind their retaining walls, eased down at the sides and the rim."""
    terr = Z1 * smooth((Y - WALL1[0] - 0.2) / 1.2) + (ZF - Z1) * smooth((Y - WALL2[0] - 0.2) / 1.2)
    return terr * side(X) * smooth((PL.reach - 1.0 - PL.r(X, Y)) / 5.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if STREET[0] < Y < STREET[1]:
        return 2
    if (STREET[1] <= Y < STREET[1] + 1.0 or (abs(X) < STAIR + 0.6 and STREET[1] <= Y < WALL2[1]) or (abs(X) < 9.0 and WALL2[1] <= Y < 2.0)
            or (abs(X) < 9.6 and 2.0 <= Y < 23.0) or (abs(X) < 21.5 and WALL1[1] <= Y < -16.9)):
        return 1
    if abs(X) < 20.0 and (WALL2[1] <= Y < 23.0 or WALL1[1] <= Y < WALL2[0]):
        return 3
    return 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['ocLawn'], M['ocPaving'], M['ocRoad'], M['ocMoss']], pick, rings=340, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def roof_y(roof, wall, y0, y1, xa, xb, eave, rise, over=0.4):
    """A gabled roof with its ridge along y: a slab of tiles over the eaves, the gables walled."""
    mid, top = (xa + xb) / 2, eave + rise
    K.prism_y(roof, y0 - over, y1 + over, [(xa - 0.5, eave - 0.15), (mid, top), (xb + 0.5, eave - 0.15), (xb + 0.5, eave - 0.45), (mid, top - 0.3), (xa - 0.5, eave - 0.45)])
    K.prism_y(wall, y0, y1, [(xa, eave), (xb, eave), (mid, top - 0.4)])


# ------------------------------------------------------------------ the retaining walls and the stairs
def retaining(y0, y1):
    """A stone retaining wall from the stair out to the sides, its top following the ground behind it as
    it eases down, stopping short of the rim."""
    for sgn in (-1.0, 1.0):
        xs = [sgn * (STAIR + 0.6 + 0.5 * k) for k in range(int((26.0 - STAIR) / 0.5))]
        xs = [x for x in xs if PL.r(x, y0) < PL.reach - 1.2 and PL.r(x, y1) < PL.reach - 1.2]
        prof = [(xs[0], -0.6), (xs[-1], -0.6)] + [(x, ground(x, y1 + 0.3) + 0.3) for x in reversed(xs)]
        if sgn < 0:
            prof = list(reversed(prof))
        K.prism_y('wall', y0, y1, prof)
        K.box('step', xs[0] - 0.3, y0 - 0.1, xs[0] + 0.3, y1 + 0.1, -0.6, ground(xs[0], y1 + 0.3) + 0.45)   # the pier at the stair


retaining(*WALL1)
retaining(*WALL2)


def flight(y0, y1, z0, z1, n):
    """A flight of stone steps between low parapets."""
    for k in range(n):
        y = y0 + (y1 - y0) * k / n
        K.box('step', -STAIR, y, STAIR, y1, -0.6, z0 + (z1 - z0) * (k + 1) / n)
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * STAIR, sgn * (STAIR + 0.6)))
        K.prism_x('wall', x0, x1, [(y0, -0.6), (y1, -0.6), (y1, z1 + 0.9), (y0, z0 + 0.9)])
        K.prism_x('step', x0 - 0.05, x1 + 0.05, [(y0, z0 + 0.9), (y1, z1 + 0.9), (y1, z1 + 1.05), (y0, z0 + 1.05)])


flight(-24.0, WALL1[1], 0.0, Z1, 17)
flight(-13.0, WALL2[1], Z1, ZF, 17)

# ------------------------------------------------------------------ the church
NX, AX, Y0, Y1 = 4.0, 7.0, 2.0, 22.0
NEAVE, AEAVE = ZF + 10.0, ZF + 5.6
K.box('wall', -AX - 0.3, Y0 - 0.3, AX + 0.3, Y1 + 0.3, ZF - 4.0, ZF + 0.5)
K.box('white', -NX, Y0, NX, Y1, ZF, NEAVE)
roof_y('tileY', 'white', Y0, Y1, -NX, NX, NEAVE, 3.6)
K.band('trim', [(-NX, Y0), (NX, Y0), (NX, Y1), (-NX, Y1)], NEAVE - 0.45, NEAVE, 0.15)
for sgn in (-1.0, 1.0):
    x0, x1 = sorted((sgn * NX, sgn * AX))
    K.box('white', x0, Y0, x1, Y1, ZF, AEAVE)
    outer = sgn * AX
    K.prism_y('tileY', Y0 - 0.4, Y1 + 0.4, [(outer + sgn * 0.5, AEAVE - 0.15), (sgn * NX, AEAVE + 1.8), (sgn * NX, AEAVE + 1.5), (outer + sgn * 0.5, AEAVE - 0.45)])
    K.band('trim', [(x0, Y0), (x1, Y0), (x1, Y1), (x0, Y1)], AEAVE - 0.4, AEAVE, 0.12)
    for y in (5.0, 8.5, 12.0, 15.5, 19.0):
        K.window(outer, y, ZF + 1.3, 1.1, 3.0, sgn, 0.0, shape='pointed', frame='trim', glass='glass', depth=0.3)
        K.window(sgn * NX, y, ZF + 7.7, 0.8, 1.6, sgn, 0.0, shape='pointed', frame='trim', glass='glass', depth=0.3)
    for y in (3.3, 6.75, 10.25, 13.75, 17.25, 20.7):
        K.buttress(outer, y, sgn, 0.0, 0.7, 0.9, 7.6, steps=2, role='white', z0=ZF - 3.0)
    xc = sgn * (NX + AX) / 2                                                     # the aisle's front, its window and pinnacles
    K.window(xc, Y0, ZF + 1.3, 1.1, 3.0, 0.0, -1.0, shape='pointed', frame='trim', glass='glass', depth=0.3)
    K.pinnacle(outer, Y0, AEAVE, 3.0, 0.7, shaft='white', top='white')
    K.relief('white', xc, Y0, 0.0, -1.0, -0.05, 0.15, [(-(AX - NX) / 2 - 0.1, AEAVE - 0.1), ((AX - NX) / 2 + 0.1, AEAVE - 0.1), (-sgn * ((AX - NX) / 2 + 0.1), AEAVE + 1.75)])
for sgn in (-1.0, 1.0):
    K.pinnacle(sgn * NX, Y0, NEAVE, 2.6, 0.6, shaft='white', top='white')

TX, TY0, TY1 = 2.4, -0.6, 3.0                                                    # the tower
TYC = (TY0 + TY1) / 2
TTOP = ZF + 12.5
K.box('white', -TX, TY0, TX, TY1, ZF, TTOP)
K.box('wall', -TX - 0.3, TY0 - 0.3, TX + 0.3, TY1, ZF - 0.6, ZF + 0.5)
for z in (ZF + 5.4, ZF + 10.0):
    K.band('trim', [(-TX, TY0), (TX, TY0), (TX, TY1), (-TX, TY1)], z, z + 0.3, 0.12)
K.band('trim', [(-TX, TY0), (TX, TY0), (TX, TY1), (-TX, TY1)], TTOP - 0.4, TTOP, 0.2)
K.portal(0.0, TY0, ZF + 0.5, 2.0, 3.8, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='white', door='door')
K.rose(0.0, TY0, ZF + 7.7, 0.9, 0.0, -1.0, M['ocTrim'], M['ocGlass'], spokes=8, name='ouraRose')
for sgn in (-1.0, 1.0):
    K.window(sgn * TX, TYC, ZF + 6.0, 0.7, 2.2, sgn, 0.0, shape='pointed', frame='trim', glass='glass', depth=0.3)
    for sy in (-1.0, 1.0):
        K.pinnacle(sgn * (TX - 0.3), TYC + sy * 1.5, TTOP, 2.0, 0.45, shaft='white', top='white')
OCT_AT = PL.p(0.0, TYC, 0.0)                                                     # turned 22.5 degrees about the tower's axis
OCT = Matrix.Translation(OCT_AT) @ Matrix.Rotation(math.radians(22.5), 4, 'Z') @ Matrix.Translation(-OCT_AT)
BR = 1.85
BRV = BR / math.cos(math.radians(22.5))
lathe('belfry', M['ocWhite'], [(BRV * S, 0.0), (BRV * S, 4.2 * S), (0.0, 4.2 * S)], PL.p(0.0, TYC, TTOP), segs=8, matrix=OCT)
lathe('belfryCornice', M['ocTrim'], [((BRV + 0.38) * S, 0.0), ((BRV + 0.38) * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(0.0, TYC, TTOP + 4.2), segs=8, matrix=OCT)
for a in range(8):
    ang = math.radians(45.0 * a)
    nx, ny = math.cos(ang), math.sin(ang)
    K.opening('trim', BR * nx, TYC + BR * ny, TTOP + 0.6, 1.05, 2.9, nx, ny, 'pointed', 0.3)
    K.opening('dark', BR * nx, TYC + BR * ny, TTOP + 0.75, 0.75, 2.5, nx, ny, 'pointed', 0.36)
K.spire(0.0, TYC, TTOP + 4.55, 1.75, 9.5, M['ocSpire'], sides=8, finial='cross', finial_mat=M['gold'], name='ouraSpire')

# the white statue of the Virgin on her pedestal in the forecourt
VX, VY = 5.4, -3.8
K.box('trim', VX - 0.7, VY - 0.7, VX + 0.7, VY + 0.7, ZF - 0.2, ZF + 1.8)
K.box('white', VX - 0.85, VY - 0.85, VX + 0.85, VY + 0.85, ZF + 1.8, ZF + 2.0)
lathe('virginRobe', M['ocWhite'], [(0.42 * S, 0.0), (0.36 * S, 1.0 * S), (0.26 * S, 1.45 * S), (0.0, 1.5 * S)], PL.p(VX, VY, ZF + 2.0), segs=14)
lathe('virginHead', M['ocWhite'], [(0.0, 0.0), (0.13 * S, 0.05 * S), (0.15 * S, 0.17 * S), (0.0, 0.32 * S)], PL.p(VX, VY, ZF + 3.48), segs=12)


# ------------------------------------------------------------------ the Glover-style bungalows on the terrace below
def bungalow(x0, y0, x1, y1, wall, columns):
    """A colonial bungalow on its stone base under a big hipped tile roof over its front veranda: French
    windows with green shutters, a veranda of white posts and railing or of Tuscan columns, chimneys."""
    vy = y0 - 2.6
    K.box('wall', x0 - 0.3, vy - 0.3, x1 + 0.3, y1 + 0.3, Z1 - 1.5, Z1 + 0.7)
    K.box(wall, x0, y0, x1, y1, Z1 + 0.6, Z1 + 4.4)
    K.box('deck', x0, vy, x1, y0, Z1 + 0.6, Z1 + 0.75)
    rise = (y1 - vy) * 0.32
    K.hip('tileX', x0, vy, x1, y1, Z1 + 4.4, rise, over=0.7)
    K.box('trim', x0 - 0.15, vy - 0.15, x1 + 0.15, vy + 0.15, Z1 + 4.0, Z1 + 4.45)
    n = int((x1 - x0) / 2.6)
    for k in range(n + 1):
        px = x0 + 0.2 + (x1 - x0 - 0.4) * k / n
        if columns:
            K.box('trim', px - 0.4, vy - 0.15, px + 0.4, vy + 0.65, Z1 + 0.75, Z1 + 1.1)
            cylinder(f'tuscan{x0:+.0f}_{k}', M['ocTrim'], 0.26 * S, 2.8 * S, PL.p(px, vy + 0.25, Z1 + 1.1), segs=12, r2=0.22 * S)
            K.box('trim', px - 0.38, vy - 0.13, px + 0.38, vy + 0.63, Z1 + 3.9, Z1 + 4.1)
        else:
            K.box('trim', px - 0.1, vy + 0.15, px + 0.1, vy + 0.35, Z1 + 0.75, Z1 + 4.0)
            for sgn in (-1.0, 1.0):
                bar(f'bracket{x0:+.0f}_{k}{sgn:+.0f}', M['ocTrim'], PL.p(px, vy + 0.25, Z1 + 3.3), PL.p(px + sgn * 0.6, vy + 0.25, Z1 + 3.95), 0.08 * S)
    if not columns:
        K.box('trim', x0, vy + 0.2, x1, vy + 0.3, Z1 + 1.55, Z1 + 1.7)
        for k in range(int((x1 - x0) / 0.3)):
            x = x0 + 0.15 + k * 0.3
            K.box('trim', x - 0.03, vy + 0.22, x + 0.03, vy + 0.28, Z1 + 0.75, Z1 + 1.55)
    for k in range(n):
        px = x0 + (x1 - x0) * (k + 0.5) / n
        K.window(px, y0, Z1 + 0.85, 1.2, 2.4, 0.0, -1.0, frame='trim', glass='glass', sill=False, depth=0.25)
        for sgn in (-1.0, 1.0):
            K.opening('shutter', px + sgn * 0.95, y0, Z1 + 0.85, 0.6, 2.4, 0.0, -1.0, 'rect', 0.2)
    for y in (y0 + 1.4, y1 - 1.4):
        for x, nx in ((x0, -1.0), (x1, 1.0)):
            K.window(x, y, Z1 + 1.2, 1.0, 1.9, nx, 0.0, frame='trim', glass='glass', depth=0.25)
            for sgn in (-1.0, 1.0):
                K.opening('shutter', x, y + sgn * 0.8, Z1 + 1.2, 0.45, 1.9, nx, 0.0, 'rect', 0.2)
    for x in (x0 + 2.5, x1 - 2.5):
        K.chimney(x, (vy + y1) / 2 + 1.2, Z1 + 4.4 + rise * 0.55, 2.4, 0.8, role='wall', cap='dark')


bungalow(-20.5, -14.0, -9.0, -8.7, 'stoneHouse', True)                          # Alt-style, its Tuscan veranda
bungalow(9.0, -14.0, 20.5, -8.7, 'cream', False)                                # Glover-style, its posts and railing


# ------------------------------------------------------------------ the garden: black pines, clipped azaleas, stone lanterns
def pine(j, x, y, h, lean):
    """A Japanese black pine: a leaning trunk and flat, layered crowns, each a cloud of pads."""
    z = ground(x, y)
    dx, dy = lean
    bar(f'pineTrunk{j}', M['trunk'], PL.p(x, y, z), PL.p(x + dx, y + dy, z + h * 0.9), 0.4 * S)
    for f, r, ox, oy in ((0.5, 1.7, -1.1, 0.4), (0.7, 2.0, 0.9, -0.3), (0.92, 1.6, 0.2, 0.2)):
        cx, cy = x + dx * f + ox, y + dy * f + oy
        bar(f'pineBranch{j}_{f}', M['trunk'], PL.p(x + dx * f, y + dy * f, z + h * f - 0.5), PL.p(cx, cy, z + h * f), 0.16 * S)
        for a in range(5):
            ang = 2 * math.pi * a / 5 + j
            K.blob('pine', cx + 0.55 * r * math.cos(ang), cy + 0.55 * r * math.sin(ang), z + h * f + 0.12 * (a % 2), r * 0.6, 0.5)
        K.blob('pine', cx, cy, z + h * f + 0.2, r * 0.65, 0.55)


def lantern(x, y, scale=1.0):
    """A stone lantern (tōrō): its base, post, light box with openings, wide roof and finial."""
    z, s = ground(x, y), scale
    K.box('lantern', x - 0.5 * s, y - 0.5 * s, x + 0.5 * s, y + 0.5 * s, z - 0.2, z + 0.3 * s)
    K.box('lantern', x - 0.18 * s, y - 0.18 * s, x + 0.18 * s, y + 0.18 * s, z + 0.3 * s, z + 1.2 * s)
    K.box('lantern', x - 0.4 * s, y - 0.4 * s, x + 0.4 * s, y + 0.4 * s, z + 1.2 * s, z + 1.32 * s)
    K.box('lantern', x - 0.3 * s, y - 0.3 * s, x + 0.3 * s, y + 0.3 * s, z + 1.32 * s, z + 1.8 * s)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0)):
        K.opening('dark', x + nx * 0.3 * s, y + ny * 0.3 * s, z + 1.42 * s, 0.3 * s, 0.3 * s, nx, ny, 'rect', 0.1)
    K.polygon_roof('lantern', [(x - 0.65 * s, y - 0.65 * s), (x + 0.65 * s, y - 0.65 * s), (x + 0.65 * s, y + 0.65 * s), (x - 0.65 * s, y + 0.65 * s)],
                   (x, y, z + 2.2 * s), z + 1.8 * s)
    K.blob('lantern', x, y, z + 2.25 * s, 0.13 * s, 1.0)


PINES = ((-12.5, -3.0, 6.5, (0.8, 0.5)), (-15.0, 2.0, 7.5, (1.0, 0.2)), (-12.0, 8.5, 6.0, (0.6, 0.4)),
         (12.5, -2.5, 7.0, (-0.9, 0.5)), (15.5, 4.0, 6.5, (-0.7, 0.3)), (-10.0, 17.5, 7.5, (0.6, 0.2)), (11.0, 16.5, 7.0, (-0.6, 0.3)),
         (-11.5, -22.5, 6.0, (1.2, 0.4)), (12.0, -22.8, 5.5, (-1.1, 0.4)), (-21.5, 5.0, 6.0, (0.9, 0.3)), (21.0, -2.0, 6.0, (-0.9, 0.3)),
         (18.5, 13.5, 6.5, (-0.6, 0.2)), (-18.0, 13.0, 6.0, (0.6, 0.2)))
for j, (x, y, h, lean) in enumerate(PINES):
    if PL.r(x, y) + 2.6 < PL.reach - 0.6:
        pine(j, x, y, h, lean)


def azaleas(j, x, y, r):
    """A clipped azalea mound (karikomi): three rounded pads run together, every other one in flower."""
    role = ('azaleaPink', 'azalea', 'azalea', 'azaleaWhite', 'azalea', 'azaleaPink')[j % 6]
    for pad, ox, oy, f in (('azalea', 0.0, 0.0, 1.0), (role, 0.8 * r, 0.3 * r, 0.75), (role, -0.7 * r, 0.4 * r, 0.7)):
        ang = 1.3 * j
        px, py = x + ox * math.cos(ang) - oy * math.sin(ang), y + ox * math.sin(ang) + oy * math.cos(ang)
        if PL.r(px, py) + r * f < PL.reach - 0.9:
            K.blob(pad, px, py, ground(px, py) + 0.35 * r * f, r * f, 0.6)


AZALEAS = [(-5.6, -16.0, 1.1), (5.8, -16.0, 1.1), (-6.0, -10.8, 1.0), (6.2, -11.0, 1.0), (-9.8, -4.8, 1.0), (-7.6, -1.0, 0.8),
           (9.8, -4.6, 1.0), (8.0, -0.8, 0.8), (-17.0, -4.0, 1.4), (-18.6, 1.0, 1.2), (-16.2, 6.5, 1.3), (-14.4, 11.6, 1.2),
           (17.4, -3.4, 1.3), (18.2, 1.8, 1.3), (17.4, 8.2, 1.4), (14.6, 11.4, 1.2), (-13.5, 15.2, 1.0), (13.8, 15.0, 1.0),
           (-8.6, 22.6, 1.1), (8.8, 22.4, 1.1), (-6.0, 25.0, 1.0), (6.4, 24.8, 1.0), (-15.5, 20.0, 1.2), (15.6, 19.6, 1.2),
           (-22.8, -1.0, 1.3), (-23.0, 10.0, 1.2), (23.0, 4.0, 1.3), (22.6, 10.0, 1.2), (-22.5, -12.0, 1.2), (22.5, -12.0, 1.2),
           (-21.0, -20.5, 1.2), (21.0, -20.5, 1.2), (-16.5, -23.0, 1.0), (16.5, -23.0, 1.0), (-11.5, 2.5, 0.9), (11.0, 7.5, 0.9),
           (-25.0, -7.5, 1.2), (25.0, -7.5, 1.2), (-23.6, -13.6, 1.0), (23.6, -13.6, 1.0), (-25.5, 3.0, 1.1), (25.5, 1.0, 1.1)]
for j, (x, y, r) in enumerate(AZALEAS):
    azaleas(j, x, y, r)
for sgn in (-1.0, 1.0):                                                          # clipped hedges along the street and the stair's foot
    x0, x1 = sorted((sgn * (STAIR + 1.0), sgn * 27.0))
    K.clipped('azalea', [(x0, -24.0), (x1, -24.0), (x1, -23.1), (x0, -23.1)], -0.2, 0.9)
    xa, xb = sorted((sgn * (STAIR + 1.0), sgn * 21.5))
    K.clipped('azalea', [(xa, WALL2[1] + 0.2), (xb, WALL2[1] + 0.2), (xb, WALL2[1] + 0.9), (xa, WALL2[1] + 0.9)], ZF - 0.2, ZF + 0.7)
for x, y in ((-4.6, -5.6), (4.6, -5.6), (-4.6, -17.2), (4.6, -17.2), (-16.0, -1.6), (16.4, 6.4), (-9.0, 19.5), (9.0, 19.5),
             (-19.0, 8.5), (19.6, -6.0), (-8.5, -22.6), (8.5, -22.6)):
    lantern(x, y)
SPOTS = [(-1.2, -21.0, 1.6), (1.0, -16.0, Z1), (-0.8, -9.0, 4.8), (-2.5, -4.0, ZF), (2.0, -1.8, ZF), (-8.0, -27.5, 0.0), (10.0, -27.0, 0.0),
         (-14.0, -17.6, Z1), (14.0, -17.4, Z1), (8.4, 6.0, ZF), (-8.6, 12.0, ZF)]
K.people(SPOTS, PL.people_scale(), seed=1865)
K.build({'white': M['ocWhite'], 'trim': M['ocTrim'], 'cream': M['ocCream'], 'stoneHouse': M['ocStoneHouse'], 'glass': M['ocGlass'],
         'door': M['ocDoor'], 'shutter': M['ocShutter'], 'dark': M['ocDark'], 'tileY': M['ocTile'], 'tileX': M['ocTileX'], 'wall': M['ocWall'],
         'step': M['ocStep'], 'deck': M['ocDeck'], 'pine': M['ocPine'], 'azalea': M['ocAzalea'], 'azaleaPink': M['ocAzaleaPink'],
         'azaleaWhite': M['ocAzaleaWhite'], 'lantern': M['ocLantern'], 'lampGlass': M['ocLamp']})

# turned a little so the church's front and the stairs face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('oura-church')
