# The historic centre of Puebla, Mexico, in the high-quality look (hq.py, parts.py), laid out in metres: the
# cathedral and the zocalo. The cathedral in grey stone ashlar: its long side to the square, with pilasters,
# round-headed windows, cornice and pinnacles, the raised nave with its oculi; the two very tall towers at the
# west end, each on its massive base with two belfry stages of arched openings between engaged columns,
# balustrades, corner pinnacles and a small dome with its lantern and cross; between them the main front, a
# stone retablo in three storeys with its paired columns, portal, niches with statues, relief and window
# under a curved crest and cross; the side portal to the square in the same manner; the great dome on its
# drum with windows, faced in yellow and blue glazed tiles between stone ribs, its lantern; the chapels'
# little tiled domes on the aisles. The atrium round it with its iron railings between stone posts topped
# by angels, its steps. The zocalo: its gardens under round-crowned laurels, the paths, benches and lamps,
# the octagonal fountain of St Michael. Across the street, two town houses faced in blue and white talavera
# tiles with stone frames, string courses and cornices, iron balconies, one over an arcade (portales), and
# an ochre house; water tanks on the roofs; people. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P puebla.py -- puebla-1024.png 1024 puebla.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.028, origin=(-2.0, -6.0))
S = PL.S

M['pbStone'] = ashlar('pbStone', '#8d8a84', '#76736e', '#9a978f', 2.2, 1.0, S)
M['pbTrim'] = material('pbTrim', '#aeaaa1', 0.8, vary='#a19d94', vary_scale=30, bump=0.2, bump_scale=200)
M['pbDome'] = chequer('pbDome', '#e2b33a', '#2f5fa8', scale=1.0 / (0.9 * S))
M['pbTalavera'] = chequer('pbTalavera', '#f2efe6', '#2a58a6', scale=1.0 / (0.6 * S))
M['pbTalavera2'] = chequer('pbTalavera2', '#eef0f2', '#1f4a92', scale=1.0 / (0.4 * S))
M['pbCantera'] = material('pbCantera', '#d6c8ad', 0.8, vary='#cbbca0', vary_scale=30, bump=0.2, bump_scale=200)
M['pbOchre'] = material('pbOchre', '#d9a650', 0.8, vary='#cf9a44', vary_scale=40, bump=0.1, bump_scale=200)
M['pbStucco'] = material('pbStucco', '#efe7d6', 0.8, vary='#e6dcc8', vary_scale=40)
M['pbRoof'] = material('pbRoof', '#9c968c', 0.9, vary='#8f897f', vary_scale=40, bump=0.2, bump_scale=200)
M['pbIron'] = material('pbIron', '#2a2a2d', 0.5)
M['pbGlass'] = material('pbGlass', '#2f3d4f', 0.3)
M['pbDoor'] = material('pbDoor', '#5b3d27', 0.6)
M['pbDark'] = material('pbDark', '#26272b', 0.85)
M['pbStatue'] = material('pbStatue', '#ecebe6', 0.6)
M['pbAsphalt'] = material('pbAsphalt', '#5d5d5f', 0.9, vary='#555557', vary_scale=60, bump=0.15, bump_scale=400)
M['pbPave'] = masonry('pbPave', '#bab3a7', '#958e82', scale=1 / (1.2 * S), rough=0.85, vary='#c5beb2')
M['pbLawn'] = material('pbLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['pbJacaranda'] = material('pbJacaranda', '#8a6fc4', 0.8, vary='#9a80d2', vary_scale=14, bump=0.5, bump_scale=120)
M['pbShrub'] = material('pbShrub', '#4a7a3c', 0.85, vary='#568a45', vary_scale=14, bump=0.4, bump_scale=140)
M['pbFlower'] = material('pbFlower', '#d27fb0', 0.8, vary='#e095c0', vary_scale=14, bump=0.4, bump_scale=140)
M['pbTree'] = material('pbTree', '#3f6d34', 0.85, vary='#4b7a3d', vary_scale=14, bump=0.5, bump_scale=120)
M['pbWater'] = material('pbWater', '#4f8fa6', 0.05, vary='#5d9db3', vary_scale=3, coat=0.7)
M['pbBench'] = material('pbBench', '#3d5a45', 0.6)
M['pbLamp'] = material('pbLamp', '#f3e2b0', 0.3)

FX, FY = -6.0, -30.0                        # the fountain, at the crossing of the zocalo's paths


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < -2.5 and (Y > -8.0 or 24.0 < X < 29.5):
        return 1
    dx, dy = X - FX, Y - FY
    if Y < -11.0 and X < 21.0 and abs(dx) > 4.0 and abs(dy) > 4.0 and abs(dx - dy) > 2.2 and abs(dx + dy) > 2.2 and math.hypot(dx, dy) > 9.0 and PL.r(X, Y) < PL.reach - 3.0:
        return 2
    return 0


land = ground_tile(lambda x, y: 0.0, [M['pbPave'], M['pbAsphalt'], M['pbLawn']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def corners(role, x0, y0, x1, y1, z0, z1, w=0.9, out=0.15):
    """Pilasters at a block's four corners, standing out `out` metres from both faces."""
    for cx, sx in ((x0, 1.0), (x1, -1.0)):
        for cy, sy in ((y0, 1.0), (y1, -1.0)):
            K.box(role, cx - sx * out, cy - sy * out, cx + sx * (w - out), cy + sy * (w - out), z0, z1)


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def statue(j, x, y, z, s=1.0, wings=False):
    """A white stone figure: its robe, head and, for an angel, wings."""
    lathe(f'statue{j}', M['pbStatue'], [(0.36 * s * S, 0.0), (0.3 * s * S, 1.2 * s * S), (0.2 * s * S, 1.7 * s * S), (0.0, 1.75 * s * S)], PL.p(x, y, z), segs=10)
    K.blob('statue', x, y, z + 1.95 * s, 0.2 * s, 1.0)
    if wings:
        for sy in (-1.0, 1.0):
            K.blob('statue', x + 0.25 * s, y + sy * 0.4 * s, z + 1.35 * s, 0.4 * s, 0.45)


# ------------------------------------------------------------------ the cathedral: aisles, nave, the long side to the square
K.box('stone', -23.0, 2.0, 32.0, 32.0, -0.5, 16.0)
K.box('stone', -32.0, 11.0, 32.0, 23.0, -0.5, 22.0)
K.band('trim', ring(-23.0, 2.0, 32.0, 32.0), -0.5, 0.9, 0.2)
K.band('trim', ring(-23.0, 2.0, 32.0, 32.0), 15.2, 16.0, 0.5)
K.band('trim', ring(-32.0, 11.0, 32.0, 23.0), 21.2, 22.0, 0.5)
K.pilasters(-23.0, 2.0, 32.0, 2.0, 10, 0.9, 15.2, w=1.1, out=0.45, role='trim')
K.pilasters(-23.0, 11.0, 32.0, 11.0, 10, 16.0, 21.2, w=0.9, out=0.3, role='trim', capitals=False)
K.pilasters(32.0, 2.0, 32.0, 32.0, 5, 0.9, 15.2, w=1.1, out=0.45, role='trim')
PX = 1.75                                                                      # the side portal's axis
for k in range(10):
    x = -20.25 + 5.5 * k
    if abs(x - PX) > 6.0:
        K.window(x, 2.0, 6.0, 1.6, 4.0, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
        K.pinnacle(x - 2.75, 2.3, 16.0, 1.8, 0.55, shaft='trim', top='trim')
    if x < 5.0 or x > 22.0:
        K.window(x, 11.0, 17.4, 1.6, 1.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
        K.pinnacle(x - 2.75, 11.25, 22.0, 1.6, 0.5, shaft='trim', top='trim')
for y in (8.0, 26.0):                                                          # the east end's windows
    K.window(32.0, y, 6.0, 1.6, 4.0, 1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)

# the great dome over the crossing, the chapels' domes on the aisles
K.box('stone', 7.0, 10.6, 21.0, 23.4, 21.5, 23.6)
K.band('trim', ring(7.0, 10.6, 21.0, 23.4), 23.0, 23.6, 0.35)
K.dome(14.0, 17.0, 23.6, 5.4, 6.4, M['pbDome'], ribs=8, rib_mat=M['pbTrim'], drum=4.2, drum_mat=M['pbStone'], cornice_mat=M['pbTrim'],
       drum_windows=8, frame='trim', glass='glass', lantern_mat=M['pbTrim'], finial='cross', finial_mat=M['pbIron'], name='mainDome')
for j, (x, y) in enumerate(((-17.5, 6.5), (-6.5, 6.5), (15.5, 6.5), (26.5, 6.5), (-12.0, 27.5), (4.5, 27.5), (26.5, 27.5))):
    K.dome(x, y, 16.0, 2.3, 2.3, M['pbDome'], ribs=4, rib_mat=M['pbTrim'], drum=1.3, drum_mat=M['pbStone'], cornice_mat=M['pbTrim'],
           lantern_mat=M['pbTrim'], finial='ball', finial_mat=M['pbTrim'], name=f'chapelDome{j}')


# ------------------------------------------------------------------ the towers
def tower(x0, y0, x1, y1, name):
    """A tower: its massive base, two belfry stages of arched openings between engaged columns, each
    with its cornice, balustrade and corner pinnacles, and the small dome with its lantern and cross."""
    K.box('stone', x0, y0, x1, y1, -0.5, 22.0)
    K.band('trim', ring(x0, y0, x1, y1), -0.5, 0.9, 0.2)
    corners('trim', x0, y0, x1, y1, 0.9, 21.2, w=1.1, out=0.2)
    K.band('trim', ring(x0, y0, x1, y1), 21.2, 22.0, 0.5)
    K.band('trim', ring(x0, y0, x1, y1), 22.0, 23.0, -0.3)
    for fx, fy, nx, ny in (((x0 + x1) / 2, y0, 0.0, -1.0), (x0, (y0 + y1) / 2, -1.0, 0.0)):
        for z in (8.0, 14.5):
            K.window(fx, fy, z, 1.2, 2.4, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    for stage, (inset, z0, z1, ow, oh) in enumerate(((0.8, 22.0, 31.4, 2.0, 5.0), (1.6, 32.0, 40.2, 1.6, 4.2))):
        a0, b0, a1, b1 = x0 + inset, y0 + inset, x1 - inset, y1 - inset
        mx, my = (a0 + a1) / 2, (b0 + b1) / 2
        K.box('stone', a0, b0, a1, b1, z0, z1)
        corners('trim', a0, b0, a1, b1, z0, z1 - 0.6, w=0.7, out=0.12)
        K.band('trim', ring(a0, b0, a1, b1), z1 - 0.6, z1, 0.5)
        for fx, fy, nx, ny in ((mx, b0, 0.0, -1.0), (a0, my, -1.0, 0.0), (mx, b1, 0.0, 1.0), (a1, my, 1.0, 0.0)):
            K.opening('trim', fx, fy, z0 + 1.0, ow + 0.8, oh + 0.5, nx, ny, 'round', 0.3)
            K.opening('dark', fx, fy, z0 + 1.2, ow, oh, nx, ny, 'round', 0.36)
            for su in (-1.0, 1.0):
                u = su * (ow / 2 + 0.85)
                px, py = fx - ny * u + nx * 0.45, fy + nx * u + ny * 0.45
                K.colonnade(px, py, px, py, 1, z0 + 0.4, z1 - z0 - 1.1, 0.3, M['pbTrim'], name=f'{name}Col{stage}{nx:+.0f}{ny:+.0f}{su:+.0f}')
        for px in (a0 + 0.3, a1 - 0.3):
            for py in (b0 + 0.3, b1 - 0.3):
                K.pinnacle(px, py, z1, 2.0 - 0.3 * stage, 0.55, shaft='trim', top='trim')
        K.band('trim', ring(a0, b0, a1, b1), z1, z1 + 0.6, -0.25)
    K.dome((x0 + x1) / 2, (y0 + y1) / 2, 40.8, 2.5, 3.0, M['pbTrim'], ribs=8, rib_mat=M['pbStone'], drum=1.6, drum_mat=M['pbStone'],
           cornice_mat=M['pbTrim'], lantern_mat=M['pbTrim'], finial='cross', finial_mat=M['pbIron'], name=f'{name}Cupola')


tower(-32.0, 2.0, -23.0, 11.0, 'towerS')
tower(-32.0, 23.0, -23.0, 32.0, 'towerN')


# ------------------------------------------------------------------ the main front and the side portal: stone retablos
def crest(half, top, rise):
    """A retablo's outline: its sides up to `top`, then a curved crest rising `rise` to the middle."""
    side = [(-half, top), (-half + 1.0, top + 0.5 * rise), (-half + 2.2, top + 0.6 * rise), (-half + 3.2, top + 0.85 * rise), (-1.2, top + rise)]
    return [(-half, -0.5)] + side + [(0.0, top + rise + 0.2)] + [(-u, z) for u, z in reversed(side)] + [(half, -0.5)]


def retablo(cx, cy, nx, ny, half, storeys, top, rise, name):
    """A stone retablo on a wall at (cx, cy), facing (nx, ny): its slab with a curved crest edged in
    darker stone, then per storey (z0, z1, column offsets, centre piece) its paired columns, entablature
    and centre piece: the portal, a niche with its statue, a relief or a window; a cross on the crest."""
    K.relief('trim', cx, cy, nx, ny, -0.2, 0.9, crest(half, top, rise))
    rim = [(u * 1.05, z + 0.35 * min(1.0, max(0.0, (z - top) / 0.35))) for u, z in crest(half, top, rise)]
    K.relief('stone', cx, cy, nx, ny, -0.1, 0.8, rim)
    fx, fy = cx + nx * 0.9, cy + ny * 0.9
    for j, (z0, z1, cols, piece) in enumerate(storeys):
        for u in cols:
            for su in (-1.0, 1.0):
                px, py = fx - ny * su * u + nx * 0.35, fy + nx * su * u + ny * 0.35
                K.colonnade(px, py, px, py, 1, z0, z1 - z0 - 0.8, 0.36, M['pbStone'], cap_mat=M['pbTrim'], name=f'{name}Col{j}{u:.1f}{su:+.0f}')
        K.relief('trim', fx, fy, nx, ny, -0.1, 0.7, [(-half - 0.2, z1 - 0.8), (half + 0.2, z1 - 0.8), (half + 0.2, z1), (-half - 0.2, z1)])
        K.relief('stone', fx, fy, nx, ny, -0.1, 0.55, [(-half - 0.1, z1 - 0.8), (half + 0.1, z1 - 0.8), (half + 0.1, z1 - 0.55), (-half - 0.1, z1 - 0.55)])
        if piece == 'portal':
            K.portal(fx, fy, z0, 3.2, 5.4, nx, ny, orders=2, shape='round', frame='stone', inner='trim', door='door')
        elif piece == 'niche':
            K.opening('dark', fx, fy, z0 + 0.6, 1.4, 3.4, nx, ny, 'round', 0.3)
            statue(f'{name}{j}', fx + nx * 0.4, fy + ny * 0.4, z0 + 0.7, 1.3)
        elif piece == 'relief':
            K.relief('stone', fx, fy, nx, ny, -0.1, 0.3, [(-1.8, z0 + 0.6), (1.8, z0 + 0.6), (1.8, z1 - 1.4), (-1.8, z1 - 1.4)])
            for su in (-1.0, 1.0):
                u = su * (half - 1.0)
                K.opening('dark', fx - ny * u, fy + nx * u, z0 + 0.8, 1.0, 2.6, nx, ny, 'round', 0.3)
                statue(f'{name}{j}{su:+.0f}', fx - ny * u + nx * 0.3, fy + nx * u + ny * 0.3, z0 + 0.9, 1.0)
        else:
            K.window(fx, fy, z0 + 0.8, 1.6, 2.4, nx, ny, shape='round', frame='stone', glass='glass', sill=False, bars=False, depth=0.3)
    tz = top + rise + 0.2
    K.box('stone', fx - 0.15 - nx * 0.5, fy - 0.15 - ny * 0.5, fx + 0.15 - nx * 0.5, fy + 0.15 - ny * 0.5, tz - 0.2, tz + 2.2)
    K.relief('stone', fx - nx * 0.5, fy - ny * 0.5, nx, ny, -0.15, 0.15, [(-0.7, tz + 1.3), (0.7, tz + 1.3), (0.7, tz + 1.6), (-0.7, tz + 1.6)])


retablo(-32.0, 17.0, -1.0, 0.0, 5.6, ((0.9, 9.4, (3.0, 4.3), 'portal'), (9.4, 16.6, (2.6, 4.7), 'relief'), (16.6, 22.4, (2.4,), 'window')), 22.4, 3.6, 'westFront')
retablo(PX, 2.0, 0.0, -1.0, 4.6, ((0.9, 8.9, (2.7, 3.8), 'portal'), (8.9, 14.3, (2.4,), 'niche')), 14.3, 3.4, 'sidePortal')


# ------------------------------------------------------------------ the atrium: its platform, steps, railings and angels
K.clipped('pave', [(-40.0, -2.0), (34.0, -2.0), (34.0, 34.0), (-40.0, 34.0)], -0.6, 0.9)
K.box('pave', PX - 5.0, -3.2, PX + 5.0, -2.0, -0.6, 0.6)
K.box('pave', PX - 5.0, -4.0, PX + 5.0, -3.2, -0.6, 0.3)
K.box('pave', -41.6, 12.0, -40.0, 22.0, -0.6, 0.6)
K.box('pave', -42.4, 12.0, -41.6, 22.0, -0.6, 0.3)
POSTS = [x for x in [-37.5 + 4.25 * k for k in range(17)] if abs(x - PX) > 6.0]
for j, x in enumerate(POSTS):
    K.box('trim', x - 0.4, -2.0, x + 0.4, -1.2, 0.9, 3.0)
    K.box('trim', x - 0.55, -2.15, x + 0.55, -1.05, 3.0, 3.25)
    statue(f'angel{j}', x, -1.6, 3.25, 0.75, wings=True)
for xa, xb in zip(POSTS, POSTS[1:]):
    if xb - xa < 5.0:
        for z in (1.15, 2.55):
            K.box('iron', xa + 0.4, -1.66, xb - 0.4, -1.54, z, z + 0.1)
        for k in range(int((xb - xa - 0.8) / 0.35)):
            bx = xa + 0.6 + 0.35 * k
            K.box('iron', bx - 0.03, -1.63, bx + 0.03, -1.57, 0.9, 2.65)


# ------------------------------------------------------------------ the town houses across the street
def townhouse(x0, y0, x1, y1, h, wall, fronts, floors, arcade=False):
    """A town house: stone plinth, corner pilasters, string courses, cornice and parapet with finials;
    on its fronts, shop doors below and windows with stone frames and hoods on iron balconies above;
    with `arcade`, the ground floor on its west front set back behind stone arches (portales)."""
    outline = ring(x0, y0, x1, y1)
    if arcade:
        K.box('stucco', x0 + 3.0, y0, x1, y1, -0.5, floors[1])
        K.box(wall, x0, y0, x1, y1, floors[1], h)
        n = int((y1 - y0) / 4.0)
        pw, rr = 0.9, ((y1 - y0) - 0.9 * (n + 1)) / n / 2
        spring = floors[1] - 1.0 - rr
        for k in range(n + 1):
            yk = y0 + pw / 2 + k * (2 * rr + pw)
            prof = [(yk - pw / 2, 0.0), (yk + pw / 2, 0.0)]
            if k < n:
                prof += [(yk + pw / 2 + rr + rr * math.cos(a), spring + rr * math.sin(a)) for a in [math.pi - math.pi / 2 * t / 6 for t in range(7)]]
                prof += [(yk + pw / 2 + rr, floors[1])]
            else:
                prof += [(yk + pw / 2, floors[1])]
            if k > 0:
                prof += [(yk - pw / 2 - rr, floors[1])]
                prof += [(yk - pw / 2 - rr + rr * math.cos(a), spring + rr * math.sin(a)) for a in [math.pi / 2 - math.pi / 2 * t / 6 for t in range(7)]]
            else:
                prof += [(yk - pw / 2, floors[1])]
            K.prism_x('cantera', x0, x0 + 0.8, prof)
        for k in range(n):
            K.window(x0 + 3.0, y0 + pw + rr + k * (2 * rr + pw), 0.0, 1.6, 3.0, -1.0, 0.0, frame='cantera', glass='door', sill=False, bars=False, depth=0.3)
    else:
        K.box(wall, x0, y0, x1, y1, -0.5, h)
    K.band('cantera', outline, -0.5, 1.0, 0.12)
    corners('cantera', x0, y0, x1, y1, 1.0, h - 0.9, w=0.8, out=0.15)
    for z in floors[1:]:
        K.band('cantera', outline, z - 0.2, z + 0.15, 0.2)
    K.band('cantera', outline, h - 0.9, h - 0.4, 0.3)
    K.band('cantera', outline, h - 0.4, h, 0.55)
    K.band('cantera', outline, h, h + 1.0, -0.35)
    K.box('roof', x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, h - 0.3, h + 0.05)
    cylinder(f'tinaco{x0:+.0f}{y0:+.0f}', M['pbDark'], 0.6 * S, 1.3 * S, PL.p(x1 - 2.0, y1 - 2.0, h + 0.05), segs=12)
    for nx, ny in fronts:
        if nx < 0:
            ends = ((x0, y0), (x0, y1))
        else:
            ends = ((x0, y0), (x1, y0))
        (ax, ay), (bx, by) = ends
        n = max(2, int(math.hypot(bx - ax, by - ay) / 3.6))
        for k in range(n):
            t = (k + 0.5) / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            if not (arcade and nx < 0):
                K.window(px, py, 0.0, 1.6, 3.0, nx, ny, frame='cantera', glass='door', sill=False, bars=False, depth=0.3)
            for z in floors[1:]:
                K.window(px, py, z + 0.6, 1.2, 2.5, nx, ny, frame='cantera', glass='glass', sill=False, bars=True, hood='cornice', depth=0.3)
                K.balcony(px, py, z + 0.6, 1.9, nx, ny, depth=0.7, slab='cantera', rail='iron')
    for px, py in ((x0 + 0.4, y0 + 0.4), (x0 + 0.4, y1 - 0.4), (x1 - 0.4, y0 + 0.4)):
        K.pinnacle(px, py, h + 1.0, 1.2, 0.45, shaft='cantera', top='cantera')


W_, S_ = (-1.0, 0.0), (0.0, -1.0)
townhouse(30.0, -22.0, 42.0, -8.0, 14.8, 'talavera', (W_, S_), (0.0, 4.8, 9.6))
townhouse(30.0, -36.0, 40.0, -22.0, 10.6, 'talavera2', (W_, S_), (0.0, 5.4), arcade=True)
townhouse(36.0, 0.0, 45.0, 12.0, 10.0, 'ochre', (W_, S_), (0.0, 5.0))


# ------------------------------------------------------------------ the zocalo: the fountain of St Michael, laurels, benches, lamps, people
lathe('fountainStep', M['pbTrim'], [(6.2 * S, 0.0), (6.2 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(FX, FY, 0.0), segs=8)
lathe('fountainBasin', M['pbTrim'], [(5.2 * S, 0.0), (5.2 * S, 1.0 * S), (4.8 * S, 1.0 * S), (4.8 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(FX, FY, 0.0), segs=8)
lathe('fountainWater', M['pbWater'], [(4.82 * S, 0.0), (4.82 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(FX, FY, 0.0), segs=8)
lathe('fountainColumn', M['pbTrim'], [(1.4 * S, 0.0), (1.4 * S, 1.2 * S), (0.9 * S, 1.5 * S), (0.6 * S, 1.8 * S), (0.6 * S, 4.4 * S), (0.9 * S, 4.7 * S),
                                      (0.9 * S, 5.0 * S), (0.0, 5.0 * S)], PL.p(FX, FY, 0.4), segs=16)
lathe('fountainBowl', M['pbTrim'], [(0.5 * S, 0.0), (2.0 * S, 0.5 * S), (2.0 * S, 0.75 * S), (0.0, 0.75 * S)], PL.p(FX, FY, 2.6), segs=16)
statue('michael', FX, FY, 5.4, 1.2, wings=True)
bar('michaelSword', M['pbIron'], PL.p(FX + 0.2, FY - 0.3, 7.0), PL.p(FX + 0.3, FY - 0.6, 8.6), 0.08 * S)


def laurel(j, x, y, h, role='tree'):
    """An Indian laurel (or a jacaranda in flower): its trunk and dense, rounded crown."""
    bar(f'laurelTrunk{j}', M['trunk'], PL.p(x, y, -0.2), PL.p(x, y, h - 3.0), 0.45 * S)
    K.blob(role, x, y, h - 2.4, 3.3, 0.75)
    for a in range(6):
        ang = 2 * math.pi * a / 6 + j
        K.blob(role, x + 2.4 * math.cos(ang), y + 2.4 * math.sin(ang), h - 3.0 + 0.3 * (a % 2), 2.3, 0.7)
    K.blob(role, x + 0.3, y - 0.2, h - 0.9, 2.3, 0.7)


LAURELS = [(-33.0, -15.0, 9.5, 'tree'), (-24.0, -14.5, 10.0, 'tree'), (-15.0, -15.5, 9.0, 'tree'), (-31.0, -23.0, 9.0, 'tree'),
           (-21.5, -22.5, 9.0, 'jacaranda'), (-14.0, -23.5, 9.5, 'tree'), (2.5, -15.0, 9.5, 'tree'), (11.0, -14.5, 10.0, 'tree'),
           (18.0, -21.5, 9.0, 'tree'), (6.0, -23.0, 9.0, 'jacaranda'), (-22.0, -37.0, 9.5, 'tree'), (3.0, -39.0, 9.5, 'tree'),
           (11.0, -41.0, 9.0, 'jacaranda'), (17.0, -36.0, 8.5, 'tree'), (-3.0, -46.0, 8.5, 'tree')]
for k, a in enumerate(range(191, 290, 14)):                                    # a row of laurels round the square's outer edge
    LAURELS.append((PL.ox + 46.0 * math.cos(math.radians(a)), PL.oy + 46.0 * math.sin(math.radians(a)), 9.0 + 0.5 * (k % 2), ('tree', 'tree', 'jacaranda')[k % 3]))
for j, (x, y, h, role) in enumerate(LAURELS):
    if PL.r(x, y) + 5.0 < PL.reach - 0.6:
        laurel(j, x, y, h, role)
for k in range(8):                                                             # shrubs and flowers round the fountain's circle
    ang = math.radians(22.5 + 45.0 * k)
    for dr, role in ((0.0, 'shrub'), (1.6, 'flower')):
        x, y = FX + (10.0 + dr) * math.cos(ang), FY + (10.0 + dr) * math.sin(ang)
        K.blob(role, x, y, 0.45, 1.1, 0.6)
        K.blob(role, x + 1.3 * math.sin(ang), y - 1.3 * math.cos(ang), 0.4, 0.9, 0.6)
        K.blob(role, x - 1.3 * math.sin(ang), y + 1.3 * math.cos(ang), 0.4, 0.9, 0.6)
for j, (x0, y0, x1, y1) in enumerate(((FX - 4.0, -20.0, FX - 3.4, -16.0), (FX + 3.4, -20.0, FX + 4.0, -16.0), (FX - 4.0, -44.0, FX - 3.4, -40.0),
                                      (FX + 3.4, -44.0, FX + 4.0, -40.0), (-20.0, FY + 3.4, -16.0, FY + 4.0), (6.0, FY + 3.4, 10.0, FY + 4.0),
                                      (-20.0, FY - 4.0, -16.0, FY - 3.4), (6.0, FY - 4.0, 10.0, FY - 3.4))):
    K.box('bench', x0, y0, x1, y1, 0.0, 0.5)
for x, y in ((FX - 3.6, -12.0), (FX + 3.6, -12.0), (FX - 3.6, -24.0), (FX + 3.6, -24.0), (FX - 3.6, -36.0), (FX + 3.6, -36.0),
             (-26.0, FY - 3.6), (14.0, FY - 3.6), (-26.0, FY + 3.6), (14.0, FY + 3.6), (22.5, -10.0), (22.5, -30.0)):
    K.lamp(x, y, h=4.5, role='iron')
SPOTS = [(-4.0, -14.0), (-8.5, -20.0), (-3.0, -24.5), (-10.0, -27.0), (-1.5, -31.5), (-9.0, -35.0), (-5.0, -40.0), (-20.0, -29.0),
         (-28.0, -31.0), (2.0, -30.5), (10.0, -29.0), (18.0, -31.0), (PX - 2.0, -3.0, 0.3), (PX + 3.0, -1.0, 0.9), (-10.0, -0.5, 0.9),
         (-30.0, -0.8, 0.9), (20.0, -0.6, 0.9), (26.5, -14.0), (27.0, -26.0), (25.0, -4.0), (-36.0, -9.5), (-20.0, -9.5), (10.0, -9.8),
         (-38.0, 16.0, 0.9), (-36.5, 20.0, 0.9), (-36.0, -26.0), (-30.0, -48.0), (-6.0, -50.0), (6.0, -55.0), (-44.0, -14.0)]
K.people(SPOTS, PL.people_scale(), seed=1649)
ROLES = {'stone': M['pbStone'], 'trim': M['pbTrim'], 'talavera': M['pbTalavera'], 'talavera2': M['pbTalavera2'], 'cantera': M['pbCantera'],
         'ochre': M['pbOchre'], 'stucco': M['pbStucco'], 'roof': M['pbRoof'], 'iron': M['pbIron'], 'glass': M['pbGlass'], 'door': M['pbDoor'],
         'dark': M['pbDark'], 'statue': M['pbStatue'], 'pave': M['pbPave'], 'tree': M['pbTree'], 'jacaranda': M['pbJacaranda'], 'shrub': M['pbShrub'], 'flower': M['pbFlower'], 'bench': M['pbBench'], 'lampGlass': M['pbLamp']}
K.build(ROLES)

# turned so the towers' front and the long side to the square both face the camera
R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('puebla')
