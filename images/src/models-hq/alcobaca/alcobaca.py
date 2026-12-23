# Alcobaça Monastery, Portugal, in the high-quality look (hq.py, parts.py), laid out in metres, its long
# front and its church drawn shorter than they are. The church's front: the Gothic portal in its five
# orders of arches on its steps, the rose window over it, the empty niches and pilasters, the string
# course and cornice, the baroque gable curling up in volutes to its niche and cross, urns on its corners;
# the two baroque towers beside it, their quoins, windows and cornices, their belfries open on every
# side, their octagonal stone caps and iron crosses. The monastery's white wings either side, two floors
# of framed windows, quoins and cornices, the taller pavilions at their ends, tiled hipped roofs and
# chimneys. Behind, the church's long nave under its tiled roof, its buttresses and lancets, the
# transept and the apse. To the left a slice of the cloister: its two-storey galleries, Gothic arches in
# threes with an oculus over them below, round arches above, buttresses between the bays, lean-to roofs,
# the hexagonal fountain house, the dormitory range behind; its garden of orange trees, gravel paths and
# a fountain basin, hedged where the cloister is cut away. In front the paved square, lamps, trees and
# people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P alcobaca.py -- alcobaca-1024.png 1024 alcobaca.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.042, origin=(-2.0, 6.0))
S = PL.S
M['acStone'] = cavity(ashlar('acStone', '#ddd3bd', '#f1ede4', '#d1c6ad', 1.8, 0.8, S), 0.03, 0.4)
M['acTrim'] = cavity(material('acTrim', '#ebe3cf', 0.6, vary='#e0d6bf', vary_scale=20, bump=0.1, bump_scale=150), 0.02, 0.4)
M['acRender'] = cavity(material('acRender', '#f1ede4', 0.75, vary='#e8e2d6', vary_scale=12, bump=0.08, bump_scale=200), 0.02, 0.35)
M['acTiles'] = banded(material('acTiles', '#b86a48', 0.7, vary='#c57b58', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.25 * S), strength=0.25)
M['acFruit'] = material('acFruit', '#e8902f', 0.6)
M['acLamp'] = material('acLamp', '#f6eed2', 0.4)
Z0 = 0.05
F = -15.0                                       # the church's front
COURT = (-32.0, -6.0, -15.6, 9.4)               # the cloister's garden
CCX, CCY = (COURT[0] + COURT[2]) / 2, (COURT[1] + COURT[3]) / 2


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if COURT[0] < mx < COURT[2] and COURT[1] < my < COURT[3]:
        on_path = abs(mx - CCX) < 0.8 or abs(my - CCY) < 0.8 or mx - COURT[0] < 1.0 or COURT[2] - mx < 1.2 or COURT[3] - my < 1.2
        return 3 if on_path else 2
    if abs(mx - CCX) < 0.8 and -14.6 < my < COURT[1]:
        return 3
    if (mx < -24.5 and my > -14.6) or (mx > 13.0 and my > -6.0) or my > 9.0:
        return 2
    if my < F + 0.5 and (abs((mx + 0.5) % 6.0 - 3.0) < 0.35 or abs((my + 0.5) % 6.0 - 3.0) < 0.35):
        return 1
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['paving'], M['pavingDark'], M['lawn'], M['gravel']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def strip(role, x, y, nx, ny, w, z0, z1, out):
    """A flat strip standing out from a wall: a pilaster, a quoin, a buttress's face."""
    K.relief(role, x, y, nx, ny, -0.2, out, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])


def urn(name, x, y, z, s=1.0):
    lathe(name, M['acTrim'], [(0.0, 0.0), (0.35 * s * S, 0.0), (0.35 * s * S, 0.2 * s * S), (0.2 * s * S, 0.35 * s * S), (0.45 * s * S, 0.8 * s * S),
                              (0.4 * s * S, 1.1 * s * S), (0.15 * s * S, 1.35 * s * S), (0.2 * s * S, 1.5 * s * S), (0.0, 1.8 * s * S)], PL.p(x, y, z), segs=12, smooth=True)


def iron_cross(name, x, y, z, h=2.6):
    cylinder(name, M['iron'], 0.09 * S, h * S, PL.p(x, y, z), segs=6)
    bar(name + 'Bar', M['iron'], PL.p(x - 0.7, y, z + h * 0.72), PL.p(x + 0.7, y, z + h * 0.72), 0.16 * S)


# ------------------------------------------------------------------ the church's front: portal, rose, niches, pilasters, the volute gable
K.box('stone', -8.0, F, 8.0, -9.0, -0.5, 19.0)
K.box('trim', -4.6, F - 3.0, 4.6, F + 0.2, -0.3, 0.18)                  # the portal's steps
K.box('trim', -4.0, F - 2.3, 4.0, F + 0.2, -0.3, 0.36)
K.portal(0.0, F, 0.35, 3.0, 5.6, 0.0, -1.0, orders=5, shape='pointed', frame='trim', inner='stone', door='door')
K.relief('trim', 0.0, F, 0.0, -1.0, -0.2, 0.3, [(-8.0, -0.2), (8.0, -0.2), (8.0, 0.9), (-8.0, 0.9)])
for u in (-7.4, -4.2, 4.2, 7.4):                                        # the pilasters, two storeys of them
    strip('trim', u, F, 0.0, -1.0, 0.8, 0.9, 8.1, 0.3)
    strip('trim', u, F, 0.0, -1.0, 1.1, 7.6, 8.1, 0.45)
    strip('trim', u, F, 0.0, -1.0, 0.7, 8.6, 18.2, 0.25)
for u in (-5.8, 5.8):                                                   # the niches between them, their statues long gone
    K.opening('trim', u, F, 1.4, 1.8, 4.2, 0.0, -1.0, 'round', 0.45)
    K.opening('shadow', u, F, 1.7, 1.25, 3.6, 0.0, -1.0, 'round', 0.6)
    K.relief('trim', u, F, 0.0, -1.0, -0.2, 0.55, [(-0.8, 1.2), (0.8, 1.2), (0.8, 1.6), (-0.8, 1.6)])
    K.window(u, F, 11.0, 1.0, 2.4, 0.0, -1.0, 'round', frame='trim', glass='glass', hood='cornice')
K.relief('trim', 0.0, F, 0.0, -1.0, -0.2, 0.45, [(-8.0, 8.1), (8.0, 8.1), (8.0, 8.6), (-8.0, 8.6)])
K.rose(0.0, F, 12.2, 2.0, 0.0, -1.0, M['acTrim'], M['glass'], spokes=12, name='rose')
K.window(0.0, F, 15.6, 1.3, 1.9, 0.0, -1.0, 'round', frame='trim', glass='glass')
K.relief('trim', 0.0, F, 0.0, -1.0, -0.2, 0.4, [(-8.4, 18.2), (8.4, 18.2), (8.4, 18.6), (-8.4, 18.6)])
K.relief('trim', 0.0, F, 0.0, -1.0, -0.2, 0.75, [(-8.7, 18.6), (8.7, 18.6), (8.7, 19.1), (-8.7, 19.1)])


def gable_profile(grow):
    """The baroque gable's outline, (u, z), grown by `grow` metres all round but its foot."""
    side = [(8.0 + grow, 19.0)]
    for k in range(7):
        t = k / 6
        side.append((8.0 + grow - 4.8 * t, 19.9 + grow + 2.5 * (0.5 - 0.5 * math.cos(math.pi * t))))
    side += [(2.6 + grow, 23.6 + grow), (1.5 + grow * 0.7, 24.5 + grow)]
    return side + [(0.0, 25.0 + grow)] + [(-u, z) for u, z in reversed(side)]


K.relief('trim', 0.0, F, 0.0, -1.0, -0.9, 0.05, gable_profile(0.3))
K.relief('stone', 0.0, F, 0.0, -1.0, -0.8, 0.2, gable_profile(0.0))
K.opening('trim', 0.0, F - 0.2, 19.8, 1.8, 3.2, 0.0, -1.0, 'round', 0.3)
K.opening('shadow', 0.0, F - 0.2, 20.1, 1.3, 2.6, 0.0, -1.0, 'round', 0.42)
K.box('trim', -0.15, F - 0.35, 0.15, F + 0.05, 25.0, 26.9)              # the cross on its top
K.box('trim', -0.65, F - 0.35, 0.65, F + 0.05, 26.0, 26.3)
for u in (-7.8, 7.8):
    urn(f'gableUrn{u:+.0f}', u, F - 0.1, 19.1)

# ------------------------------------------------------------------ the two towers
TB, BT = 22.5, 27.8                             # the top of a tower's shaft and of its belfry
for side in (-1.0, 1.0):
    xc, y0, y1 = side * 10.5, F - 0.8, F + 4.2
    shaft = rect(xc - 2.5, y0, xc + 2.5, y1)
    K.box('stone', xc - 2.5, y0, xc + 2.5, y1, -0.5, TB)
    K.plinth('trim', shaft, h=0.8, out=0.25)
    K.string_course('trim', shaft, 8.35, out=0.25, h=0.5)
    for x, y, nx, ny in ((xc - 2.2, y0, 0.0, -1.0), (xc + 2.2, y0, 0.0, -1.0), (xc + side * 2.5, y0 + 0.3, side, 0.0), (xc + side * 2.5, y1 - 0.3, side, 0.0),
                         (xc - side * 2.5, y1 - 0.3, -side, 0.0)):
        strip('trim', x, y, nx, ny, 0.6, 0.9, TB - 0.8, 0.22)                 # its quoins
    for x, y, nx, ny in ((xc, y0, 0.0, -1.0), (xc + side * 2.5, (y0 + y1) / 2, side, 0.0)):
        K.window(x, y, 4.2, 0.9, 1.8, nx, ny, 'rect', frame='trim', glass='glass')
        K.window(x, y, 10.6, 1.1, 2.2, nx, ny, 'round', frame='trim', glass='glass', hood='cornice')
        K.window(x, y, 16.0, 1.0, 1.5, nx, ny, 'round', frame='trim', glass='glass')
        K.window(x, y, 19.4, 0.9, 1.3, nx, ny, 'round', frame='trim', glass='glass')
    K.cornice('trim', shaft, TB, out=0.6, h=0.9)
    bel = rect(xc - 2.1, y0 + 0.4, xc + 2.1, y1 - 0.4)
    K.box('stone', xc - 2.1, y0 + 0.4, xc + 2.1, y1 - 0.4, TB - 0.1, BT - 0.3)
    yc = (y0 + y1) / 2
    for x, y, nx, ny in ((xc, y0 + 0.4, 0.0, -1.0), (xc, y1 - 0.4, 0.0, 1.0), (xc - 2.1, yc, -1.0, 0.0), (xc + 2.1, yc, 1.0, 0.0)):
        K.opening('trim', x, y, TB + 0.5, 2.3, 3.9, nx, ny, 'round', 0.3)   # the belfry's openings
        K.opening('shadow', x, y, TB + 0.7, 1.7, 3.4, nx, ny, 'round', 0.42)
        for u in (-1.75, 1.75):
            strip('trim', x - ny * u, y + nx * u, nx, ny, 0.5, TB, BT - 0.7, 0.2)
    K.cornice('trim', bel, BT, out=0.5, h=0.7)
    for dx in (-2.2, 2.2):
        for dy in (-2.2, 2.2):
            urn(f'towerUrn{side:+.0f}{dx:+.0f}{dy:+.0f}', xc + dx, yc + dy, TB)
    lathe(f'towerCap{side:+.0f}', M['acStone'], [(r * S, z * S) for r, z in ((2.25, 0.0), (2.25, 0.4), (2.0, 0.7), (1.75, 1.45), (1.3, 2.3), (0.8, 3.0), (0.45, 3.5),
                                                                         (0.35, 3.85), (0.55, 4.1), (0.55, 4.55), (0.3, 4.8), (0.25, 5.5), (0.0, 6.0))],
          PL.p(xc, yc, BT), segs=8)
    iron_cross(f'towerCross{side:+.0f}', xc, yc, BT + 5.9)


# ------------------------------------------------------------------ the monastery's wings and their end pavilions
def front_windows(x0, x1, y, rows, step=3.0):
    n = int((x1 - x0 - 1.2) / step)
    for k in range(n):
        x = x0 + (x1 - x0) / 2 + (k - (n - 1) / 2) * step
        for z, h, hood in rows:
            K.window(x, y, z, 1.3, h, 0.0, -1.0, 'rect', frame='trim', glass='glass', hood=hood)


def block(x0, x1, y0, y1, h, rows, ends=()):
    out = rect(x0, y0, x1, y1)
    K.box('render', x0, y0, x1, y1, -0.5, h)
    K.plinth('trim', out, h=0.9, out=0.2)
    K.string_course('trim', out, 5.6, out=0.2, h=0.4)
    K.cornice('trim', out, h, out=0.6, h=0.8)
    for x in (x0 + 0.45, x1 - 0.45):
        strip('trim', x, y0, 0.0, -1.0, 0.9, 0.9, h - 0.8, 0.15)
    front_windows(x0, x1, y0, rows)
    for x, nx in ends:                                                  # windows on an end that shows
        for k in (-1.0, 1.0):
            for z, hh, hood in rows:
                K.window(x, (y0 + y1) / 2 + k * 2.0, z, 1.3, hh, nx, 0.0, 'rect', frame='trim', glass='glass', hood=hood)


WING_ROWS = ((1.3, 2.4, None), (6.6, 2.6, 'cornice'))
PAV_ROWS = ((1.3, 2.4, None), (6.6, 2.6, 'pediment'), (10.6, 1.6, None))
for x0, x1, p0, p1, ends in ((-19.0, -13.0, -24.0, -19.0, ((-24.0, -1.0),)), (13.0, 20.5, 20.5, 25.0, ())):
    block(x0, x1, -14.0, -6.0, 11.0, WING_ROWS)
    K.hip('tiles', x0, -14.0, x1, -6.0, 11.0, 2.6, over=0.55)
    block(p0, p1, -14.6, -6.0, 13.5, PAV_ROWS, ends=ends)
    K.hip('tiles', p0, -14.6, p1, -6.0, 13.5, 3.0, over=0.55)
for x in (-16.0, 15.5, 18.5):
    K.chimney(x, -8.5, 12.0, 4.4, w=0.9, role='render', cap='trim')

# ------------------------------------------------------------------ the nave, the transept and the apse behind
K.box('stone', -12.0, -11.0, 12.0, 24.0, -0.5, 16.0)
K.band('trim', rect(-12.0, -11.0, 12.0, 24.0), 15.5, 16.0, 0.35)
K.prism_y('tiles', -10.6, 24.4, [(-12.5, 15.8), (12.5, 15.8), (0.0, 21.0)])
K.prism_y('stone', -11.0, -10.4, [(-12.0, 15.9), (12.0, 15.9), (0.0, 20.7)])
for y in (-7.0, -1.0, 5.0):                                             # the nave's buttresses and lancets over the cloister
    strip('stone', -12.0, y, -1.0, 0.0, 1.0, 0.0, 15.5, 0.7)
for y in (-4.0, 2.0, 8.0):
    K.gothic_window(-12.0, y, 11.4, 1.2, 3.4, -1.0, 0.0, lights=1, frame='trim', glass='glass')
K.box('stone', -20.0, 13.5, 20.0, 21.5, -0.5, 16.0)
K.band('trim', rect(-20.0, 13.5, 20.0, 21.5), 15.5, 16.0, 0.35)
K.prism_x('tiles', -20.0, 20.4, [(13.0, 15.8), (22.0, 15.8), (17.5, 19.6)])
K.prism_x('stone', -20.4, -19.8, [(13.5, 15.9), (21.5, 15.9), (17.5, 19.3)])
K.opening('trim', -20.4, 17.5, 16.6, 1.9, 1.9, -1.0, 0.0, 'round', 0.3)
K.opening('glass', -20.4, 17.5, 16.85, 1.4, 1.4, -1.0, 0.0, 'round', 0.4)
APSE = [(12.0 * math.cos(math.pi * k / 7), 24.0 + 12.0 * math.sin(math.pi * k / 7)) for k in range(8)]
K.solid('stone', APSE, -0.5, 14.0)
K.polygon_roof('tiles', [(x + 0.5 * math.cos(math.pi * k / 7), y + 0.5 * math.sin(math.pi * k / 7)) for k, (x, y) in enumerate(APSE)], (0.0, 24.0, 20.0), 13.8)


# ------------------------------------------------------------------ the cloister: two galleries, the fountain house, the dormitory range
def bay(x, y, nx, ny):
    """One bay of the cloister's arcade: below, three pointed arches and an oculus under a relieving arch;
    above, two round arches."""
    K.relief('trim', x, y, nx, ny, -0.2, 0.25, [(u, 0.3 + v) for u, v in Kit.arch_band(3.5, 4.5, 3.0, 4.15, 'pointed')])
    for u in (-0.95, 0.0, 0.95):
        K.opening('shadow', x - ny * u, y + nx * u, 0.35, 0.72, 2.6, nx, ny, 'pointed', 0.4)
    K.opening('shadow', x, y, 3.0, 0.9, 0.95, nx, ny, 'round', 0.4)
    for u in (-0.8, 0.8):
        K.opening('trim', x - ny * u, y + nx * u, 5.75, 1.45, 2.45, nx, ny, 'round', 0.3)
        K.opening('shadow', x - ny * u, y + nx * u, 5.9, 1.1, 2.15, nx, ny, 'round', 0.42)


K.box('stone', -15.6, -6.0, -12.0, 13.5, -0.5, 9.0)                    # the gallery along the nave
K.box('stone', -32.0, 9.4, -15.0, 13.5, -0.5, 9.0)                      # the gallery along the back
for y in (-4.0, 0.0, 4.0, 8.0):
    bay(-15.6, y, -1.0, 0.0)
for x in (-29.9, -25.65, -21.4, -17.15):
    bay(x, 9.4, 0.0, -1.0)
for y in (-2.0, 2.0, 6.0):
    K.buttress(-15.6, y, -1.0, 0.0, 0.6, 0.8, 5.0, steps=1, role='stone')
    strip('stone', -15.6, y, -1.0, 0.0, 0.5, 5.0, 8.6, 0.3)
for x in (-27.75, -19.25):
    K.buttress(x, 9.4, 0.0, -1.0, 0.6, 0.8, 5.0, steps=1, role='stone')
    strip('stone', x, 9.4, 0.0, -1.0, 0.5, 5.0, 8.6, 0.3)
for x, y, nx, ny, half in ((-15.6, 1.7, -1.0, 0.0, 7.7), (-23.5, 9.4, 0.0, -1.0, 8.5)):
    K.relief('trim', x, y, nx, ny, -0.2, 0.35, [(-half, 5.05), (half, 5.05), (half, 5.45), (-half, 5.45)])
    K.relief('trim', x, y, nx, ny, -0.2, 0.45, [(-half, 8.55), (half, 8.55), (half, 9.0), (-half, 9.0)])
K.prism_y('tiles', -6.0, 13.5, [(-16.0, 8.9), (-12.0, 8.9), (-12.0, 10.8)])
K.prism_x('tiles', -32.4, -15.6, [(9.0, 8.9), (13.5, 8.9), (13.5, 10.8)])
HEX_C, HEX_R = (-23.5, 9.4 - 2.6 * math.sin(math.pi / 3)), 2.6         # the fountain house
HEX = [(HEX_C[0] + HEX_R * math.cos(math.pi * k / 3), HEX_C[1] + HEX_R * math.sin(math.pi * k / 3)) for k in range(6)]
K.solid('stone', HEX, -0.5, 5.6)
K.band('trim', HEX, 5.2, 5.6, 0.3)
for k in (3, 4, 5):
    a = math.pi * (k + 0.5) / 3
    fx, fy = HEX_C[0] + HEX_R * math.cos(math.pi / 6) * math.cos(a), HEX_C[1] + HEX_R * math.cos(math.pi / 6) * math.sin(a)
    K.opening('trim', fx, fy, 0.8, 1.6, 3.4, math.cos(a), math.sin(a), 'pointed', 0.3)
    K.opening('shadow', fx, fy, 0.95, 1.1, 3.0, math.cos(a), math.sin(a), 'pointed', 0.42)
K.polygon_roof('tiles', offset_outline(HEX, 0.45), (HEX_C[0], HEX_C[1], 8.4), 5.5)
K.blob('trim', HEX_C[0], HEX_C[1], 8.5, 0.3)
K.box('stone', -32.0, 13.5, -20.0, 19.5, -0.5, 13.0)                    # the dormitory range
K.band('trim', rect(-32.0, 13.5, -20.0, 19.5), 12.6, 13.0, 0.3)
K.prism_x('tiles', -32.0, -20.0, [(13.0, 12.9), (20.0, 12.9), (16.5, 16.8)])
K.prism_x('stone', -32.4, -31.8, [(13.5, 13.0), (19.5, 13.0), (16.5, 16.5)])
for x in (-30.0, -27.0, -24.0, -21.5):
    K.window(x, 13.5, 11.2, 0.8, 1.0, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=False)
for z in (3.5, 9.0):
    for y in (15.2, 17.8):
        K.gothic_window(-32.0, y, z, 1.0, 2.8, -1.0, 0.0, lights=1, frame='trim', glass='glass')
K.opening('glass', -32.4, 16.5, 13.8, 1.0, 1.0, -1.0, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the cloister's garden: orange trees, a fountain basin, hedges where it is cut away
annulus('basin', M['acTrim'], 1.25 * S, 0.95 * S, PL.p(0, 0, Z0 - 0.1).z, PL.p(0, 0, Z0 + 0.55).z, segs=40, center=PL.xy(CCX, CCY))
cylinder('basinWater', M['water'], 0.97 * S, 0.5 * S, PL.p(CCX, CCY, Z0 - 0.1), segs=40)
for k, (x, y) in enumerate(((CCX - 4.6, CCY - 3.7), (CCX + 4.6, CCY - 3.7), (CCX - 4.6, CCY + 3.7), (CCX + 4.6, CCY + 3.7))):
    K.orange_tree(x, y, h=3.6, r=1.4, name=f'orange{k}')
for x0, y0, x1, y1 in ((-32.6, -6.6, -24.6, -6.0), (-23.0, -6.6, -22.0, -6.0), (-32.6, -6.0, -32.0, CCY - 0.8), (-32.6, CCY + 0.8, -32.0, 9.4)):
    K.box('hedge', x0, y0, x1, y1, -0.2, 1.0)

# ------------------------------------------------------------------ trees, lamps and people
for k, (x, y, h, r) in enumerate(((27.5, -2.5, 7.5, 2.3), (26.0, 6.0, 8.0, 2.5), (20.0, 18.0, 8.0, 2.6), (27.0, 14.0, 7.5, 2.4))):
    tree(f'tree{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='leaf', z=PL.p(0, 0, Z0).z)
for x, y in ((-12.0, -19.0), (12.0, -19.0), (-5.0, -24.0), (5.0, -24.0)):
    K.lamp(x, y, h=4.5, role='iron')
for k, (x, y) in enumerate(((-17.0, -20.0), (16.0, -20.0), (-10.0, -25.5), (9.0, -25.5))):   # orange trees in planters on the square
    K.box('trim', x - 1.1, y - 1.1, x + 1.1, y + 1.1, -0.2, 0.6)
    K.orange_tree(x, y, h=3.4, r=1.3, name=f'squareOrange{k}')
SPOTS = [(-6.0, -20.0, Z0), (-1.0, -18.5, Z0), (3.0, -21.0, Z0), (8.0, -17.5, Z0), (-14.0, -19.5, Z0), (13.0, -22.5, Z0), (1.5, F - 2.0, 0.36),
         (-10.0, -24.5, Z0), (-27.0, -0.5, Z0), (-20.5, 1.2, Z0), (-29.5, 6.0, Z0), (-23.8, -10.0, Z0)]
K.people(SPOTS, PL.people_scale(), seed=900)
K.build({'stone': M['acStone'], 'trim': M['acTrim'], 'render': M['acRender'], 'tiles': M['acTiles'], 'door': M['door'], 'glass': M['glass'],
         'shadow': M['shadow'], 'iron': M['iron'], 'lampGlass': M['acLamp'], 'fruit': M['acFruit'], 'hedge': M['leafDark']})

# turned so the church's front and the cloister's galleries face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('alcobaca')
