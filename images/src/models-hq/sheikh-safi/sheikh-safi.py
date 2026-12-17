# Sheikh Safi al-Din's shrine at Ardabil in the high-quality look (hq.py, parts.py), laid out in metres: the
# great court of the Safavids' family shrine, its paving and pool, the arcaded brick walls round it with
# tiled spandrels, and the entrance portal from the garden, its tall frame of tiles round a stalactite
# niche; on the court's far side the tiled front of the Dar al-Huffaz, two storeys of arched niches either
# side of its high portal; behind it the Allah-Allah tower over the sheikh's tomb, its drum worked all over
# in turquoise bricks spelling Allah under its tiled dome, and Shah Ismail's smaller tomb beside it; the
# garden before the gate, its long pool and channel, plane trees, benches and people.
# Run: blender -b --factory-startup -P sheikh-safi.py -- sheikh-safi-1024.png 1024 sheikh-safi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='paving')
rng = random.Random(1334)
PL = Plan(0.0465, origin=(0.0, -3.0))
S = PL.S
M['ssBrick'] = cavity(banded(material('ssBrick', '#cfa878', 0.86, vary='#c19a6b', vary_scale=24, bump=0.2, bump_scale=260), 'Z', 1.0 / (0.12 * S), 0.18), 0.03, 0.45)
M['ssBrick2'] = cavity(banded(material('ssBrick2', '#bf9666', 0.88, vary='#b0895a', vary_scale=24, bump=0.25, bump_scale=260), 'Z', 1.0 / (0.12 * S), 0.22), 0.03, 0.45)
M['ssTile'] = mosaic('ssTile', [(5, '#2b56a3'), (4, '#2aa3b6'), (0.5, '#f0ead8'), (0.6, '#e4b54a')], scale=1.0 / (0.22 * S), mortar='#24467f', rough=0.3)
M['ssPanel'] = mosaic('ssPanel', [(4, '#e4b54a'), (3, '#2aa3b6'), (2, '#f0ead8'), (2, '#2b56a3'), (1, '#c8453a')], scale=1.0 / (0.16 * S), mortar='#2b56a3', rough=0.3)
M['ssBannai'] = chequer('ssBannai', '#25a0b4', '#c69a68', scale=1.0 / (0.55 * S), rough=0.4)
M['ssTurq'] = mosaic('ssTurq', [(6, '#2aa3b6'), (3, '#35b4c2'), (2, '#2290a2')], scale=1.0 / (0.4 * S), mortar='#1f8796', rough=0.3)
M['ssRecess'] = material('ssRecess', '#7d5f42', 0.9)
M['ssCourt'] = masonry('ssCourt', '#ddd0b6', '#bcae92', scale=1.0 / (0.9 * S), vary='#d2c4a8')
M['ssPool'] = material('ssPool', '#3f9cb8', 0.05, vary='#4aa8c2', vary_scale=6, coat=0.8)
M['ssLawn'] = material('ssLawn', '#6aa443', 0.85, vary='#76b04e', vary_scale=12, bump=0.3, bump_scale=200)
M['ssPlane'] = material('ssPlane', '#4f8a36', 0.85, vary='#5d9a40', vary_scale=14, bump=0.4, bump_scale=90)
M['ssTop'] = material('ssTop', '#c4a77f', 0.9, vary='#b89a72', vary_scale=20, bump=0.15, bump_scale=300)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def pishtaq(x, y, nx, ny, W, H, iw, ih, depth=1.4, z0=0.0, door=True):
    """A portal: piers and a spandrel standing out `depth` from the wall round a pointed niche, the whole
    framed in tiled bands, stalactite tiers in the niche's head and a door at its foot."""
    for side in (-1, 1):
        K.relief('brick', x, y, nx, ny, -0.1, depth, [(side * iw / 2, z0 - 0.2), (side * W / 2, z0 - 0.2), (side * W / 2, z0 + H), (side * iw / 2, z0 + H)])
    arch = [(u, z0 + v) for u, v in reversed(window_outline(iw, ih, 'pointed')[2:])]
    K.relief('brick', x, y, nx, ny, -0.1, depth, arch + [(iw / 2, z0 + H), (-iw / 2, z0 + H)])
    fx, fy = x + nx * depth, y + ny * depth
    band = 0.55
    K.relief('tile', fx, fy, nx, ny, -0.05, 0.1, [(-W / 2 + 0.2, z0), (-W / 2 + 0.2 + band, z0), (-W / 2 + 0.2 + band, z0 + H - 0.2 - band),
                                                    (W / 2 - 0.2 - band, z0 + H - 0.2 - band), (W / 2 - 0.2 - band, z0), (W / 2 - 0.2, z0),
                                                    (W / 2 - 0.2, z0 + H - 0.2), (-W / 2 + 0.2, z0 + H - 0.2)])
    K.relief('tile', fx, fy, nx, ny, -0.05, 0.1, [(u, z0 + v) for u, v in Kit.arch_band(iw + 0.8, ih + 0.4, iw, ih, 'pointed')])
    for side in (-1, 1):                                                                           # the spandrels' tiled panels
        u = side * (iw / 2 + (W - iw) / 4 + 0.1)
        K.opening('panel', fx - ny * u, fy + nx * u, z0 + ih - 1.6, (W - iw) / 2 - 1.6, 2.4, nx, ny, 'rect', 0.12)
    K.opening('panel', x, y, z0 + ih * 0.55, iw - 1.2, ih * 0.22, nx, ny, 'rect', 0.15)               # the niche's back: a tiled panel and stalactites
    for t in range(4):
        n = 6 - t
        zt = z0 + ih - iw * 0.62 - 0.6 + t * 0.62
        span = iw * (0.92 - t * 0.2)
        for k in range(n):
            u = -span / 2 + span * (k + 0.5) / n
            K.opening('tile', x + nx * 0.2 - ny * u, y + ny * 0.2 + nx * u, zt, span / n - 0.1, 0.55, nx, ny, 'pointed', 0.4)
    if door:
        K.opening('door', x, y, z0, min(2.4, iw * 0.45), min(3.8, ih * 0.4), nx, ny, 'pointed', 0.3)


def arcade_wall(x0, y0, x1, y1, n, h, role='brick'):
    """A line of arched niches along a wall's face from (x0, y0) to (x1, y1) (its normal to the right),
    each framed in brick with a tiled spandrel."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    w = length / n
    for k in range(n):
        px, py = x0 + ux * w * (k + 0.5), y0 + uy * w * (k + 0.5)
        K.opening('recess', px, py, 0.0, w - 1.1, h - 1.4, nx, ny, 'pointed', 0.12)
        K.relief('brick2', px, py, nx, ny, -0.1, 0.3, [(u, zz) for u, zz in Kit.arch_band(w - 0.4, h - 0.9, w - 1.1, h - 1.4, 'pointed')])
        K.opening('panel', px, py, h - 1.0, w - 0.6, 0.6, nx, ny, 'rect', 0.22)


# ------------------------------------------------------------------ the court and its arcaded walls
CX, CY0, CY1, CH = 15.0, -16.0, 6.0, 6.5
for x0, y0, x1, y1 in ((-CX - 1.6, CY0 - 1.6, CX + 1.6, CY0), (-CX - 1.6, CY0, -CX, CY1), (CX, CY0, CX + 1.6, CY1)):
    K.box('brick', x0, y0, x1, y1, -0.2, CH)
K.cornice('tile', rect(-CX - 1.6, CY0 - 1.6, CX + 1.6, CY1), CH, out=0.35, h=0.5)
arcade_wall(CX, CY0, -CX, CY0, 8, CH)                                                              # the court's inside faces (each line runs with its face to its right)
arcade_wall(CX, CY1, CX, CY0, 6, CH)
arcade_wall(-CX, CY0, -CX, CY1, 6, CH)
arcade_wall(CX + 1.6, CY0 - 1.6, CX + 1.6, CY1, 7, CH)                                              # and their outer faces
arcade_wall(-CX - 1.6, CY1, -CX - 1.6, CY0 - 1.6, 7, CH)
for x0, x1 in ((-CX - 1.6, -5.2), (5.2, CX + 1.6)):
    arcade_wall(x0, CY0 - 1.6, x1, CY0 - 1.6, 3, CH)
slab('court', M['ssCourt'], [PL.xy(x, y) for x, y in rect(-CX, CY0, CX, CY1 + 2.0)], G - 0.003, G + 0.0005, margin=0.004)
slab('courtPool', M['ssPool'], [PL.xy(x, y) for x, y in rect(-3.0, -8.5, 3.0, -2.5)], PL.p(0, 0, 0.05).z, PL.p(0, 0, 0.12).z, margin=0.004, ground=False)
K.band('trim', rect(-3.0, -8.5, 3.0, -2.5), 0.0, 0.45, 0.35)
# the entrance portal from the garden
K.box('brick', -5.2, CY0 - 2.6, 5.2, CY0, -0.2, 11.0)
K.cornice('tile', rect(-5.2, CY0 - 2.6, 5.2, CY0), 11.0, out=0.3, h=0.5)
pishtaq(0.0, CY0 - 2.6, 0.0, -1.0, 9.6, 10.6, 4.4, 8.0, depth=1.3)

# ------------------------------------------------------------------ the Dar al-Huffaz: its tiled front and high portal
FX, FY0, FY1, FH = 13.0, CY1, CY1 + 9.0, 10.5
K.box('brick', -FX, FY0, FX, FY1, -0.2, FH)
K.cornice('tile', rect(-FX, FY0, FX, FY1), FH, out=0.35, h=0.55)
K.box('brick', -5.0, FY0, 5.0, FY1, -0.2, 14.5)
K.cornice('tile', rect(-5.0, FY0, 5.0, FY1), 14.5, out=0.35, h=0.55)
pishtaq(0.0, FY0, 0.0, -1.0, 10.0, 14.0, 5.0, 11.0, depth=1.5)
for side in (-1, 1):                                                                               # two storeys of niches either side
    for k in range(2):
        u = side * (6.6 + k * 3.3)
        for z0, h in ((0.0, 4.6), (5.2, 4.4)):
            K.opening('recess', u, FY0, z0, 2.4, h, 0.0, -1.0, 'pointed', 0.15)
            K.relief('tile', u, FY0, 0.0, -1.0, -0.1, 0.3, [(uu, z0 + zz) for uu, zz in Kit.arch_band(3.0, h + 0.35, 2.4, h, 'pointed')])
            K.opening('panel', u, FY0, z0 + h * 0.45, 1.5, h * 0.3, 0.0, -1.0, 'rect', 0.22)
    K.relief('tile', side * 8.25, FY0, 0.0, -1.0, -0.1, 0.25, [(-4.2, 4.75), (4.2, 4.75), (4.2, 5.1), (-4.2, 5.1)])
slab('frontRoof', M['ssTop'], [PL.xy(x, y) for x, y in rect(-FX + 0.1, FY0 + 0.1, FX - 0.1, FY1 - 0.1)], PL.p(0, 0, FH - 0.02).z, PL.p(0, 0, FH + 0.1).z,
     margin=0.004, ground=False)

# ------------------------------------------------------------------ the Allah-Allah tower and Shah Ismail's tomb
TX, TY = -3.5, FY1 + 3.0
K.box('brick', TX - 5.0, FY1 - 0.5, TX + 5.0, TY + 5.0, -0.2, FH + 1.0)
K.cornice('tile', rect(TX - 5.0, FY1 - 0.5, TX + 5.0, TY + 5.0), FH + 1.0, out=0.3, h=0.45)
lathe('allahDrum', M['ssBannai'], [(4.2 * S, 0.0), (4.2 * S, 9.0 * S), (0.0, 9.0 * S)], PL.p(TX, TY, FH + 0.9), segs=48)
for zz in (FH + 0.9, FH + 9.4):
    lathe(f'allahBand{zz:.0f}', M['ssTile'], [(4.45 * S, 0.0), (4.45 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(TX, TY, zz), segs=48)
for k in range(8):                                                                                 # the drum's little windows
    a = 2 * math.pi * (k + 0.5) / 8
    K.opening('dark', TX + 4.2 * math.cos(a), TY + 4.2 * math.sin(a), FH + 6.6, 0.6, 1.5, math.cos(a), math.sin(a), 'pointed', 0.3)
RHO, DRR = 4.3 * 1.25, 4.3
TOP = math.acos((RHO - DRR) / RHO)
prof = [((DRR - RHO + RHO * math.cos(t)) * S, RHO * math.sin(t) * S) for t in [TOP * k / 16 for k in range(17)]]
prof[-1] = (0.0, prof[-1][1])
lathe('allahDome', M['ssTurq'], prof, PL.p(TX, TY, FH + 10.05), segs=48, smooth=True)
DTOP = FH + 10.05 + RHO * math.sin(TOP)
K.spire(TX, TY, DTOP - 0.2, 0.25, 2.2, M['gold'], sides=8, finial='ball', finial_mat=M['gold'], name='allahFinial')
IX, IY = TX + 7.5, TY + 1.0                                                                        # Shah Ismail's tomb, smaller
lathe('ismailDrum', M['ssBrick2'], [(2.6 * S, 0.0), (2.6 * S, 5.0 * S), (0.0, 5.0 * S)], PL.p(IX, IY, FH + 0.9), segs=36)
lathe('ismailBand', M['ssTile'], [(2.75 * S, 0.0), (2.75 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(IX, IY, FH + 4.4), segs=36)
K.box('brick', IX - 3.2, IY - 3.2, IX + 3.2, IY + 3.2, -0.2, FH + 1.0)
K.cornice('tile', rect(IX - 3.2, IY - 3.2, IX + 3.2, IY + 3.2), FH + 1.0, out=0.3, h=0.45)
K.dome(IX, IY, FH + 5.8, 2.75, 2.8, M['ssTurq'], name='ismailDome')
K.spire(IX, IY, FH + 8.4, 0.18, 1.4, M['gold'], sides=8, finial='ball', finial_mat=M['gold'], name='ismailFinial')

# ------------------------------------------------------------------ the garden before the gate, plane trees, benches and people
slab('lawnL', M['ssLawn'], [PL.xy(x, y) for x, y in rect(-CX - 1.6, -40.0, -3.4, CY0 - 3.8)], G - 0.003, G + 0.0005, margin=0.008)
slab('lawnR', M['ssLawn'], [PL.xy(x, y) for x, y in rect(3.4, -40.0, CX + 1.6, CY0 - 3.8)], G - 0.003, G + 0.0005, margin=0.008)
slab('channel', M['ssPool'], [PL.xy(x, y) for x, y in rect(-0.8, -34.0, 0.8, CY0 - 5.0)], PL.p(0, 0, 0.05).z, PL.p(0, 0, 0.1).z, margin=0.004, ground=False)
K.band('trim', rect(-0.8, -34.0, 0.8, CY0 - 5.0), 0.0, 0.35, 0.3)
for x, y in ((9.0, -27.0), (14.0, -22.5)):                                                        # plane trees on the right lawn, clear of the gate
    if PL.r(x, y) + 4.0 < PL.reach - 0.3:
        tree(f'plane{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(9.0, 11.0) * S, r=3.4 * S, mat='ssPlane')
for k in range(6):                                                                                 # low shrubs on the left lawn, which faces the camera
    for x in (-6.0, -11.0):
        K.blob('shrub', x, -21.5 - k * 2.0, 0.55, 0.8, 0.75)
for side in (-1, 1):
    for y in (-22.5, -28.0):
        K.box('trim', side * 2.6 - 0.3, y - 0.9, side * 2.6 + 0.3, y + 0.9, 0.0, 0.45)
for x, y in ((-22.0, 2.0), (-20.0, 12.0), (21.0, 2.0), (19.0, 13.0)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=8.5 * S, r=3.0 * S, mat='ssPlane')
K.people([(rng.uniform(-2.2, 2.2), rng.uniform(-36.0, -20.0)) for _ in range(5)] + [(rng.uniform(-10.0, 10.0), rng.uniform(-14.0, 3.0)) for _ in range(6)],
         PL.people_scale(), seed=1334)

K.build({'shrub': M['leafDark'], 'brick': M['ssBrick'], 'brick2': M['ssBrick2'], 'tile': M['ssTile'], 'panel': M['ssPanel'], 'recess': M['ssRecess'], 'trim': M['ssBrick2'],
         'dark': M['shadow'], 'door': M['door']})

TURN = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('sheikh-safi')
