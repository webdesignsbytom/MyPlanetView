# Port Arthur in the high-quality look (hq.py, parts.py), laid out in metres: the convict settlement on
# Tasmania's Tasman Peninsula. The Penitentiary, built as a flour mill and granary in 1844: its roofless shell of
# sandstone, four storeys of empty windows the sky shows through, arched below and square above, its gable ends,
# the wall tops broken off unevenly, a cross wall and the stubs of the cells inside, the lawn grown over its
# floor; the convict-built church, roofless too, its buttresses and pointed windows, the east gable's great
# window, and its square tower with the doorway, the belfry's lancets and a pinnacle at each corner; the lawns
# and paths, the shore and the bay with its jetty, tall gum trees and people. The church stands far
# nearer the Penitentiary than it does, and the Penitentiary is drawn much shorter than it is.
# Run: blender -b --factory-startup -P port-arthur.py -- port-arthur-1024.png 1024 port-arthur.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material, window_outline

setup(top='grass')
rng = random.Random(1830)
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
M['paSand'] = cavity(ashlar('paSand', '#c9a47a', '#bc9a70', '#bf9b72', 1.6, 0.55, S, rough=0.9), 0.04, 0.4)
M['paSandDark'] = cavity(material('paSandDark', '#a98660', 0.9, vary='#8a7052', vary_scale=8, bump=0.35, bump_scale=200), 0.04, 0.35)
M['paTrim'] = cavity(material('paTrim', '#d6b88f', 0.8, vary='#c5a57b', vary_scale=10, bump=0.2, bump_scale=200), 0.03, 0.4)
M['paPath'] = material('paPath', '#d1c4a6', 0.9, vary='#c2b495', vary_scale=60, bump=0.4, bump_scale=600)
M['paSea'] = material('paSea', '#2f6f8a', 0.06, vary='#3b8098', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['paShore'] = material('paShore', '#b6a98a', 0.95, vary='#9c9076', vary_scale=40, bump=0.5, bump_scale=400)
M['paGum'] = material('paGum', '#76906a', 0.85, vary='#5f7a55', vary_scale=14, bump=0.4, bump_scale=90)
M['paBark'] = material('paBark', '#dcd5c6', 0.7, vary='#b7ae9c', vary_scale=20, bump=0.2, bump_scale=120)
M['paWood'] = wood_material('paWood', '#8a6a48', '#5f4630')
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def wall(role, x, y, nx, ny, L, zs, top, wins, t):
    """A stretch of wall `t` thick along its line from (x, y), its face to (nx, ny), from zs up to the
    `top` line of (u, z) points; each of `wins` (u, w, h, shape, sill) an opening rising from zs, open to the sky."""
    pts = [(-L / 2, zs)] + top + [(L / 2, zs)]
    for u, w, h, shape, sill in sorted(wins, reverse=True):
        ol = window_outline(w, h, shape)
        pts += [(u + a, zs + b) for a, b in ol[1:] + ol[:1]]
    K.relief(role, x, y, nx, ny, -t / 2, t / 2, pts)
    for u, w, h, shape, sill in wins:
        if sill:
            K.relief('trim', x, y, nx, ny, t / 2 - 0.05, t / 2 + 0.16, [(u - w / 2 - 0.16, zs - 0.16), (u + w / 2 + 0.16, zs - 0.16),
                                                                       (u + w / 2 + 0.16, zs + 0.05), (u - w / 2 - 0.16, zs + 0.05)])


def broken(L, z, dips):
    """A wall's top from end to end at z, broken down in places by up to `dips` metres."""
    n = int(L / 1.4)
    return [(-L / 2 + L * k / n, z - (rng.uniform(0.0, dips) if 0 < k < n and rng.random() < 0.45 else 0.0)) for k in range(n + 1)]


def gable(L, z, apex):
    return [(-L / 2, z), (-L / 2 + 0.5, z), (0.0, apex), (L / 2 - 0.5, z), (L / 2, z)]


def coping(x, y, nx, ny, L, z, apex, t):
    """The coping up both slopes of a gable."""
    slope = (apex - z) / (L / 2 - 0.5)
    for s in (-1, 1):
        K.relief('trim', x, y, nx, ny, -t / 2 - 0.12, t / 2 + 0.12, [(s * (L / 2 + 0.12), z - 0.08), (s * (L / 2 + 0.12), z + 0.3), (s * (L / 2 - 0.62), z + 0.3),
                                                                     (0.0, apex + 0.3 + 0.12 * slope), (0.0, apex - 0.1), (s * (L / 2 - 0.5), z - 0.08)])


# ------------------------------------------------------------------ the bay, the shore, the paths
SH = [(-40.0, -14.5), (-12.0, -16.5), (8.0, -16.0), (24.0, -13.5), (40.0, -11.0)]
slab('sea', M['paSea'], [PL.xy(x, y) for x, y in SH + [(40.0, -40.0), (-40.0, -40.0)]], G - 0.003, G + 0.0006, margin=0.006)
slab('shore', M['paShore'], [PL.xy(x, y) for x, y in SH + [(x, y + 2.6) for x, y in reversed(SH)]], G - 0.002, G + 0.0009, margin=0.006)
slab('path', M['paPath'], [PL.xy(x, y) for x, y in ((-40.0, -13.4), (40.0, -10.0), (40.0, -8.6), (-40.0, -12.0))], G - 0.002, G + 0.001, margin=0.006, ground=False)
slab('churchPath', M['paPath'], [PL.xy(x, y) for x, y in ((-17.2, -12.4), (-14.8, -12.5), (-14.8, -1.2), (-17.2, -1.2))], G - 0.002, G + 0.0011, margin=0.006, ground=False)

# ------------------------------------------------------------------ the Penitentiary: four storeys of empty windows
X0, X1, Y0, Y1, T = -10.0, 20.0, -9.0, 1.0, 0.9
STOREYS = [(0.9, 4.4, 2.5, 'round'), (4.38, 7.4, 2.0, 'rect'), (7.38, 10.4, 2.0, 'rect'), (10.38, 12.8, 1.6, 'rect')]
LF = X1 - X0 - 2 * T
BAYS = [-LF / 2 + LF * (k + 0.5) / 9 for k in range(9)]
for ny, yc in ((-1.0, Y0 + T / 2), (1.0, Y1 - T / 2)):                                            # the front to the bay, the back
    xc = (X0 + X1) / 2
    for a, b in ((-LF / 2, -0.7), (0.7, LF / 2)):                                                 # the plinth, the doorway in its middle
        K.relief('sand', xc, yc, 0.0, ny, -T / 2, T / 2, [(a, -0.2), (b, -0.2), (b, 0.92), (a, 0.92)])
    K.relief('trim', xc, yc, 0.0, ny, T / 2 - 0.05, T / 2 + 0.2, [(-LF / 2, 0.72), (-0.7, 0.72), (-0.7, 0.92), (-LF / 2, 0.92)])
    K.relief('trim', xc, yc, 0.0, ny, T / 2 - 0.05, T / 2 + 0.2, [(0.7, 0.72), (LF / 2, 0.72), (LF / 2, 0.92), (0.7, 0.92)])
    for k, (zs, zt, h, shape) in enumerate(STOREYS):
        top = broken(LF, zt, 0.7) if k == 3 else [(-LF / 2, zt), (LF / 2, zt)]
        wins = [(u, 1.4 if k == 0 else 1.3, h, shape, k > 0 or abs(u) > 0.1) for u in BAYS]
        wall('sand', xc, yc, 0.0, ny, LF, zs - (0.02 if k else 0.0), top, wins, T)
LE = Y1 - Y0
for nx, xc in ((-1.0, X0 + T / 2), (1.0, X1 - T / 2)):                                            # the gable ends
    yc = (Y0 + Y1) / 2
    K.relief('sand', xc, yc, nx, 0.0, -T / 2, T / 2, [(-LE / 2, -0.2), (LE / 2, -0.2), (LE / 2, 0.92), (-LE / 2, 0.92)])
    for k, (zs, zt, h, shape) in enumerate(STOREYS):
        top = gable(LE, zt, 16.4) if k == 3 else [(-LE / 2, zt), (LE / 2, zt)]
        wins = [(u, 1.3, h + (1.4 if k == 3 and u == 0.0 else 0.0), shape, True) for u in (-3.0, 0.0, 3.0)]
        wall('sand', xc, yc, nx, 0.0, LE, zs - (0.02 if k else 0.0), top, wins, T)
    coping(xc, yc, nx, 0.0, LE, 12.8, 16.4, T)
WX = 5.0                                                                                           # the cross wall inside, broken down
LX = LE - 2 * T + 0.04
wall('sand', WX, (Y0 + Y1) / 2, 1.0, 0.0, LX, -0.2, broken(LX, 7.0, 2.4), [(0.0, 1.6, 2.9, 'round', False)], 0.8)
for k in range(5):                                                                                 # the stubs of the cells
    for x in (X0 + T + 1.2 + k * 2.6, WX + 1.6 + k * 2.6):
        if x < X1 - T - 0.6 and abs(x - WX) > 0.8:
            K.box('sandDark', x - 0.25, Y0 + T - 0.05, x + 0.25, Y0 + T + 3.2, -0.2, rng.uniform(0.6, 1.4))
            K.box('sandDark', x - 0.25, Y1 - T - 3.2, x + 0.25, Y1 - T + 0.05, -0.2, rng.uniform(0.6, 1.4))

# ------------------------------------------------------------------ the church: its nave roofless, buttresses, pointed windows
CX0, CX1, CY0, CY1, CT = -20.0, -12.0, 4.0, 17.0, 0.8
CW, CXM = CX1 - CX0, (CX0 + CX1) / 2
LS = CY1 - CY0 - 2 * CT
CBAYS = [-LS / 2 + LS * (k + 0.5) / 4 for k in range(4)]
for nx, xc in ((-1.0, CX0 + CT / 2), (1.0, CX1 - CT / 2)):
    yc = (CY0 + CY1) / 2
    K.relief('sand', xc, yc, nx, 0.0, -CT / 2, CT / 2, [(-LS / 2, -0.2), (LS / 2, -0.2), (LS / 2, 1.42), (-LS / 2, 1.42)])
    wall('sand', xc, yc, nx, 0.0, LS, 1.4, broken(LS, 7.4, 0.8), [(u, 1.7, 3.9, 'pointed', True) for u in CBAYS], CT)
    for u in CBAYS:                                                                                # a mullion in each window
        K.relief('trim', xc, yc, nx, 0.0, -0.12, 0.12, [(u - 0.08, 1.4), (u + 0.08, 1.4), (u + 0.08, 4.25), (u - 0.08, 4.25)])
    for k in range(5):                                                                             # the buttresses between them
        u = -LS / 2 + LS * k / 4
        K.buttress(xc + nx * CT / 2, yc + nx * u, nx, 0.0, 0.8, 1.3, 6.6, 2, 'sand')
wall('sand', CXM, CY0 + CT / 2, 0.0, -1.0, CW, -0.2, gable(CW, 7.4, 11.0), [], CT)                  # the west front, behind the tower
coping(CXM, CY0 + CT / 2, 0.0, -1.0, CW, 7.4, 11.0, CT)
K.relief('sand', CXM, CY1 - CT / 2, 0.0, 1.0, -CT / 2, CT / 2, [(-CW / 2, -0.2), (CW / 2, -0.2), (CW / 2, 1.62), (-CW / 2, 1.62)])
wall('sand', CXM, CY1 - CT / 2, 0.0, 1.0, CW, 1.6, gable(CW, 7.4, 11.0), [(0.0, 3.0, 5.6, 'pointed', True)], CT)   # the east gable's great window
coping(CXM, CY1 - CT / 2, 0.0, 1.0, CW, 7.4, 11.0, CT)
for u in (-0.5, 0.5):
    K.relief('trim', CXM, CY1 - CT / 2, 0.0, 1.0, -0.12, 0.12, [(u - 0.08, 1.6), (u + 0.08, 1.6), (u + 0.08, 5.34), (u - 0.08, 5.34)])

# ------------------------------------------------------------------ the tower: doorway, lancets, belfry, a pinnacle at each corner
TX0, TX1, TY0, TY1 = -18.5, -13.5, -1.0, 4.3
TXM, TOP = (TX0 + TX1) / 2, 15.0
TOUT = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('sand', TX0, TY0, TX1, TY1, -0.2, TOP)
for z in (5.0, 10.0):
    K.band('trim', TOUT, z, z + 0.35, 0.22)
K.band('trim', TOUT, TOP - 0.4, TOP, 0.3)
for x in (TX0 + 0.5, TX1 - 0.5):
    K.buttress(x, TY0, 0.0, -1.0, 0.9, 1.1, 11.5, 3, 'sand')
for nx, x in ((-1.0, TX0), (1.0, TX1)):
    K.buttress(x, TY0 + 0.5, nx, 0.0, 0.9, 1.1, 11.5, 3, 'sand')
K.portal(TXM, TY0, 0.0, 1.6, 3.2, 0.0, -1.0, orders=2, shape='pointed', frame='trim', inner='sandDark', door='dark', step=0.4)
for x, y, nx, ny in ((TXM, TY0, 0.0, -1.0), (TX0, (TY0 + TY1) / 2, -1.0, 0.0), (TX1, (TY0 + TY1) / 2, 1.0, 0.0)):
    if ny == 0.0:
        K.opening('dark', x, y, 1.6, 0.7, 2.0, nx, ny, 'pointed', 0.25)
    K.opening('dark', x, y, 6.4, 0.7, 2.2, nx, ny, 'pointed', 0.25)
    K.gothic_window(x, y, 10.9, 1.5, 3.0, nx, ny, lights=2, frame='trim', glass='dark')
for x0, y0, x1, y1 in ((TX0 + 0.45, TY0, TX1 - 0.45, TY0 + 0.35), (TX0 + 0.45, TY1 - 0.35, TX1 - 0.45, TY1),
                       (TX0, TY0 + 0.45, TX0 + 0.35, TY1 - 0.45), (TX1 - 0.35, TY0 + 0.45, TX1, TY1 - 0.45)):
    K.box('sand', x0, y0, x1, y1, TOP - 0.02, TOP + 0.9)
for x, y in TOUT:
    K.pinnacle(x, y, TOP - 0.02, 3.8, 0.9, shaft='sand', top='trim')

# ------------------------------------------------------------------ the jetty
K.box('wood', 10.0, -24.0, 12.4, -13.4, 0.25, 0.45)
for y in (-23.6, -20.6, -17.6):
    for x0 in (10.05, 12.1):
        K.box('wood', x0, y - 0.12, x0 + 0.25, y + 0.12, -0.2, 0.7)

# ------------------------------------------------------------------ gum trees and people
LEAVES = []
for seed, (x, y, h) in enumerate(((8.0, 13.0, 17.0), (17.0, 9.0, 15.0), (4.0, 22.0, 18.0), (23.0, -1.0, 14.0))):
    r = random.Random(seed + 40)
    top = (x + r.uniform(-0.8, 0.8), y + r.uniform(-0.8, 0.8), h * 0.55)
    tube(f'gum{seed}', M['paBark'], [PL.p(x, y, -0.2), PL.p(x + r.uniform(-0.4, 0.4), y + r.uniform(-0.4, 0.4), h * 0.3), PL.p(*top)], 0.4 * S)
    for b in range(4):
        a = b * 1.57 + r.uniform(-0.4, 0.4)
        d = r.uniform(2.0, 3.2)
        end = (top[0] + d * math.cos(a), top[1] + d * math.sin(a), h * r.uniform(0.75, 0.88))
        tube(f'gum{seed}b{b}', M['paBark'], [PL.p(*top), PL.p(top[0] + d * 0.45 * math.cos(a), top[1] + d * 0.45 * math.sin(a), h * 0.68), PL.p(*end)], 0.17 * S)
        for j in range(16):
            lx, ly, lr = end[0] + r.uniform(-1.9, 1.9), end[1] + r.uniform(-1.9, 1.9), r.uniform(0.8, 1.2)
            if PL.r(lx, ly) + lr < PL.reach - 0.4:
                LEAVES.append((PL.p(lx, ly, end[2] + r.uniform(-0.8, 1.0)).to_tuple(), lr * S, 0.8))
blob_cloud('gums', M['paGum'], LEAVES, subdivisions=3)
K.people([(x, -12.7 + 0.0425 * (x + 40.0) + rng.uniform(-0.4, 0.4)) for x in (-21.0, -16.0, -6.0, -1.0, 9.0, 16.0)] + [(-16.0, -5.0)], PL.people_scale(), seed=1830)

K.build({'sand': M['paSand'], 'sandDark': M['paSandDark'], 'trim': M['paTrim'], 'wood': M['paWood'], 'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('port-arthur')
