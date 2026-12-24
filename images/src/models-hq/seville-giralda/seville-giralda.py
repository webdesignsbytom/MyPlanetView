# The Giralda in the high-quality look (hq.py, parts.py), laid out in metres (x to the east, y to the north) and seen
# from the north-east: the old Almohad minaret of pink brick on its stone foot, its column of paired horseshoe windows up
# each face in their raised frames, the raised lattice (sebka) panels either side over their blind arcades; the
# Renaissance stages on top, the belfry with its bells in their arches, the clock and star stages with their
# balustrades, the lily vases, the drum and cupola, and the Giraldillo turning on top (a scanned statue, UBICA.srl, CC BY
# 4.0, in _sources/madonnina/, standing in, in bronze). The Gothic cathedral beside it on its raised platform: its
# stepped roofs over the chapels, aisles and nave, buttresses crowned with pinnacles, flying buttresses, tall traceried
# windows, the raised crossing, the west portals and rose, and the domed Capilla Real at its east end. The Patio de los
# Naranjos: its rows of orange trees along their channels round the fountain, its crenellated wall and the Puerta del
# Perdón. Round them the Plaza Virgen de los Reyes with its lamp fountain, the horse carriages waiting by the cathedral,
# orange trees along the streets, and people.
# Run: blender -b --factory-startup -P seville-giralda.py -- seville-giralda-1024.png 1024 seville-giralda.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
PL = Plan(0.0195, origin=(2.0, -8.0))
S = PL.S
rng = random.Random(1198)
TX0, TX1, TY0, TY1 = 4.0, 17.6, -10.0, 3.6          # the Giralda's square
TX, TY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
HALF = (TX1 - TX0) / 2
FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))
CX0, CX1 = -50.0, 18.0                              # the cathedral's west and east ends
# Its five levels from south to north: y0, y1, the height of its roof.
LEVELS = ((-54.0, -49.0, 17.0), (-49.0, -40.0, 26.0), (-40.0, -24.0, 38.0), (-24.0, -15.0, 26.0), (-15.0, -10.0, 17.0))
PX0, PX1, PY1 = -50.0, 2.0, 26.0                    # the Patio de los Naranjos, from the cathedral's north wall to its own
PCX, PCY = (PX0 + PX1) / 2, 7.0                     # its fountain
GATE = -24.0                                        # the Puerta del Perdón
CS = 1.3                                            # the carriages and horses drawn a little larger, as the people are

M['gBrick'] = cavity(material('gBrick', '#c98d66', 0.85, vary='#bd825c', vary_scale=30, bump=0.25, bump_scale=500), 0.015, 0.55)
M['gStone'] = cavity(ashlar('gStone', '#dccaa4', '#bba887', '#d2be97', 1.6, 0.7, S), 0.015, 0.55)
M['gTrim'] = cavity(material('gTrim', '#ebdfc4', 0.75, vary='#e0d2b5', vary_scale=40), 0.012, 0.5)
M['gBelfry'] = cavity(material('gBelfry', '#e3be82', 0.8, vary='#d8b277', vary_scale=30, bump=0.1, bump_scale=300), 0.012, 0.5)
M['gWhite'] = material('gWhite', '#f3eee3', 0.7)
M['gRoof'] = cavity(material('gRoof', '#cdbd9e', 0.9, vary='#c2b192', vary_scale=20, bump=0.2, bump_scale=300), 0.02, 0.55)
M['gDark'] = material('gDark', '#2b2622', 0.6)
M['gShade'] = material('gShade', '#a8916d', 0.85)
M['gPatio'] = material('gPatio', '#c49c78', 0.9, vary='#b9906c', vary_scale=10, bump=0.2, bump_scale=300)
M['gSett'] = material('gSett', '#aaa398', 0.85, vary='#9e978b', vary_scale=12, bump=0.25, bump_scale=600)
M['gWater'] = material('gWater', '#4f8790', 0.08, vary='#5a939b', vary_scale=4, coat=0.6)
M['gBells'] = material('gBells', '#8a6a3a', 0.35, metallic=0.9)
M['gFruit'] = material('gFruit', '#f08a24', 0.5)
M['gBark'] = material('gBark', '#5e5040', 0.9, vary='#544737', vary_scale=60)
M['gCarriage'] = material('gCarriage', '#2a2826', 0.4, coat=0.5)
M['gWheel'] = material('gWheel', '#e2b235', 0.5)
M['gHorse0'] = material('gHorse0', '#6b4a32', 0.7)
M['gHorse1'] = material('gHorse1', '#e8e2d6', 0.7)
M['gHorse2'] = material('gHorse2', '#8b7f73', 0.7)
M['gIron'] = material('gIron', '#2e3033', 0.45, metallic=0.6)
M['gLamp'] = material('gLamp', '#f6ecca', 0.3)
LEAF = [material('gLeaf0', '#3f6e2e', 0.8, vary='#4a7d36', vary_scale=14, bump=0.3, bump_scale=90, sss=0.05),
        material('gLeaf1', '#4b7a34', 0.8, vary='#55863c', vary_scale=14, bump=0.3, bump_scale=90, sss=0.05)]
CROWNS = ([], [])
TREES, CARTS = [], []
K = Kit(PL)

# ------------------------------------------------------------------ the ground: the streets in setts, the patio's floor
K.clipped('sett', [(-95.0, -95.0), (-55.0, -95.0), (-55.0, 60.0), (-95.0, 60.0)], -0.1, 0.03)
K.clipped('sett', [(-55.0, -95.0), (95.0, -95.0), (95.0, -59.0), (-55.0, -59.0)], -0.1, 0.03)
K.clipped('sett', [(-55.0, 27.0), (4.0, 27.0), (4.0, 35.0), (-55.0, 35.0)], -0.1, 0.03)
K.box('patio', PX0, TY0, PX1, PY1 - 2.0, -0.1, 0.06)


# ------------------------------------------------------------------ the minaret: its stone foot, the brick shaft, its windows, the sebka panels
def sebka(nx, ny, u0, u1, z0, z1):
    """A raised lattice of lozenges on a face of the shaft, from u0 to u1 along it and z0 to z1 up it, in its frame, its
    bars thick enough to read; a blind arcade under it."""
    fx, fy = TX + nx * HALF, TY + ny * HALF
    w = (u1 - u0) / 3
    rows = max(1, int((z1 - z0) / (w * 1.5)))
    h = (z1 - z0) / rows
    t = 0.22
    i = 0
    while i < 3:
        j = 0
        while j < rows:
            ua, ub, za, zb = u0 + w * i, u0 + w * (i + 1), z0 + h * j, z0 + h * (j + 1)
            K.relief('brick', fx, fy, nx, ny, -0.2, 0.32, [(ua - t, za), (ua + t, za), (ub + t, zb), (ub - t, zb)])
            K.relief('brick', fx, fy, nx, ny, -0.2, 0.32, [(ub - t, za), (ub + t, za), (ua + t, zb), (ua - t, zb)])
            j += 1
        i += 1
    for ua, za, ub, zb in ((u0, z0 - 0.4, u1, z0), (u0, z1, u1, z1 + 0.4), (u0 - 0.4, z0 - 0.4, u0, z1 + 0.4), (u1, z0 - 0.4, u1 + 0.4, z1 + 0.4)):
        K.relief('brick', fx, fy, nx, ny, -0.2, 0.4, [(ua, za), (ub, za), (ub, zb), (ua, zb)])
    u = u0 + w / 2
    while u < u1:
        K.opening('shade', fx - ny * u, fy + nx * u, z0 - 2.6, w * 0.7, 1.8, nx, ny, 'round', 0.3)
        u += w


K.box('stone', TX0 - 0.35, TY0 - 0.35, TX1 + 0.35, TY1 + 0.35, -0.2, 3.0)
K.box('brick', TX0, TY0, TX1, TY1, 2.9, 50.5)
for nx, ny in FACES:
    fx, fy = TX + nx * HALF, TY + ny * HALF
    for z in (9.0, 17.0, 25.0, 33.0, 41.0):
        K.relief('brick', fx, fy, nx, ny, -0.2, 0.28, [(-1.7, z - 0.7), (1.7, z - 0.7), (1.7, z + 3.8), (-1.7, z + 3.8)])
        K.relief('trim', fx, fy, nx, ny, -0.2, 0.36, [(-1.8, z - 0.95), (1.8, z - 0.95), (1.8, z - 0.7), (-1.8, z - 0.7)])
        for u in (-0.62, 0.62):
            K.window(fx - ny * u, fy + nx * u, z, 0.9, 2.6, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.6)
    sebka(nx, ny, -6.2, -2.4, 24.0, 47.5)
    sebka(nx, ny, 2.4, 6.2, 24.0, 47.5)
OUTER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.band('trim', OUTER, 48.6, 49.2, 0.25)
K.cornice('trim', OUTER, 50.5, out=0.5, h=0.6)

# ------------------------------------------------------------------ the Renaissance stages: belfry, clock, stars, lilies, cupola, the Giraldillo
B = 5.6                                             # the belfry's half width
K.parapet([(TX - HALF + 0.3, TY - HALF + 0.3), (TX + HALF - 0.3, TY - HALF + 0.3), (TX + HALF - 0.3, TY + HALF - 0.3),
           (TX - HALF + 0.3, TY + HALF - 0.3)], 50.5, closed=True, h=1.0, spacing=0.9, role='white')
K.box('belfry', TX - B + 1.6, TY - B + 1.6, TX + B - 1.6, TY + B - 1.6, 50.5, 58.4)
RING = []
for (ax, ay), (bx, by) in (((-B, -B), (B, -B)), ((B, -B), (B, B)), ((B, B), (-B, B)), ((-B, B), (-B, -B))):
    for k in range(4):
        RING.append((TX + ax + (bx - ax) * k / 4, TY + ay + (by - ay) * k / 4))
arcade_path('belfryArches', M['gBelfry'], [PL.xy(x, y) for x, y in RING + RING[:1]], 0.9 * S, PL.p(0, 0, 54.6).z, 3.8 * S, S, inward=True,
            closed_center=PL.xy(TX, TY))
for x, y in RING:
    px, py = TX + (x - TX) * (B - 0.45) / B, TY + (y - TY) * (B - 0.45) / B
    K.box('white', px - 0.5, py - 0.5, px + 0.5, py + 0.5, 50.5, 54.8)
BELL = [(0.75 * S, 0.0), (0.6 * S, 0.4 * S), (0.45 * S, 1.4 * S), (0.0, 1.6 * S)]
for nx, ny in FACES:
    for u in (-2.1, 2.1):
        lathe(f'bell{nx:+.0f}{ny:+.0f}{u:+.0f}', M['gBells'], BELL, PL.p(TX + nx * (B - 1.2) - ny * u, TY + ny * (B - 1.2) + nx * u, 53.8),
              segs=16, smooth=True)
K.box('white', TX - B - 0.4, TY - B - 0.4, TX + B + 0.4, TY + B + 0.4, 58.4, 59.0)


def stage(half, z0, z1, role='belfry'):
    """A square stage, white pilasters at its corners, its white cornice and the balustrade round its top."""
    K.box(role, TX - half, TY - half, TX + half, TY + half, z0, z1)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            K.box('white', TX + sx * half - 0.5, TY + sy * half - 0.5, TX + sx * half + 0.5, TY + sy * half + 0.5, z0, z1)
    K.box('white', TX - half - 0.4, TY - half - 0.4, TX + half + 0.4, TY + half + 0.4, z1, z1 + 0.5)
    q = half + 0.1
    K.parapet([(TX - q, TY - q), (TX + q, TY - q), (TX + q, TY + q), (TX - q, TY + q)], z1 + 0.5, closed=True, h=0.9, spacing=0.8, role='white')


K.parapet([(TX - B - 0.1, TY - B - 0.1), (TX + B + 0.1, TY - B - 0.1), (TX + B + 0.1, TY + B + 0.1), (TX - B - 0.1, TY + B + 0.1)], 59.0, closed=True,
          h=0.9, spacing=0.9, role='white')
stage(4.4, 59.0, 66.0)
for nx, ny in FACES:
    lathe(f'clock{nx:+.0f}{ny:+.0f}', M['gWhite'], [(0.0, 0.0), (1.3 * S, 0.0), (1.3 * S, 0.15 * S), (0.0, 0.15 * S)], (0, 0, 0), segs=24,
          matrix=Matrix.Translation(PL.p(TX + nx * 4.42, TY + ny * 4.42, 62.6)) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z')
          @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    fx, fy = TX + nx * 4.6, TY + ny * 4.6
    K.relief('dark', fx, fy, nx, ny, 0.0, 0.12, [(-0.09, 62.6), (0.09, 62.6), (0.09, 63.6), (-0.09, 63.6)])
    K.relief('dark', fx, fy, nx, ny, 0.0, 0.12, [(-0.09, 62.5), (0.75, 62.5), (0.75, 62.7), (-0.09, 62.7)])
    for u in (-1.6, 1.6):
        K.opening('dark', fx - ny * u, fy + nx * u, 59.6, 0.8, 1.8, nx, ny, 'round', 0.3)
stage(3.4, 66.5, 72.0)
for nx, ny in FACES:
    for u in (-1.4, 1.4):
        K.opening('dark', TX + nx * 3.4 - ny * u, TY + ny * 3.4 + nx * u, 67.6, 0.9, 2.8, nx, ny, 'round', 0.4)
VASE = [(0.3 * S, 0.0), (0.7 * S, 0.8 * S), (0.5 * S, 1.6 * S), (0.75 * S, 2.0 * S), (0.0, 2.1 * S)]
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        lathe(f'lilyVase{sx:+.0f}{sy:+.0f}', M['gBelfry'], VASE, PL.p(TX + sx * 3.0, TY + sy * 3.0, 72.9), segs=12, smooth=True)
        K.blob('bronze', TX + sx * 3.0, TY + sy * 3.0, 75.8, 0.6, 1.4)
cylinder('drum', M['gBelfry'], 2.4 * S, 5.0 * S, PL.p(TX, TY, 72.5), segs=16)
for k in range(8):
    a = 2 * math.pi * k / 8
    K.opening('dark', TX + 2.42 * math.cos(a), TY + 2.42 * math.sin(a), 73.6, 0.7, 2.2, math.cos(a), math.sin(a), 'round', 0.3)
lathe('cupola', M['gBelfry'], [(2.6 * S, 0.0), (2.4 * S, 1.4 * S), (1.6 * S, 2.8 * S), (0.6 * S, 3.6 * S), (0.0, 3.8 * S)], PL.p(TX, TY, 77.5), segs=24,
      smooth=True)
cylinder('cupolaNeck', M['bronze'], 0.4 * S, 2.2 * S, PL.p(TX, TY, 81.2), segs=8)
lathe('orb', M['bronze'], [(0.0, 0.0), (0.7 * S, 0.5 * S), (0.7 * S, 0.9 * S), (0.0, 1.4 * S)], PL.p(TX, TY, 83.3), segs=12, smooth=True)
src = import_model('madonnina', 'giraldilloSource')
stand_sourced(src, cut=0.34, turn=0.0, height=4.2 * S, z=0.0, mat=M['bronze'], report=False)
src.matrix_world = Matrix.Translation(PL.p(TX, TY, 84.6))

# ------------------------------------------------------------------ the cathedral: its platform, stepped roofs, buttresses, pinnacles, flyers, windows
K.box('stone', CX0 - 3.0, LEVELS[0][0] - 3.0, 33.0, TY0, -0.2, 0.6)
for y0, y1, h in LEVELS:
    K.box('stone', CX0, y0, CX1, y1, 0.4, h)
    K.box('roof', CX0 + 0.4, y0 + 0.4, CX1 - 0.4, y1 - 0.4, h - 0.1, h + 0.12)
    K.parapet([(CX0 + 0.2, y0 + 0.2), (CX1 - 0.2, y0 + 0.2), (CX1 - 0.2, y1 - 0.2), (CX0 + 0.2, y1 - 0.2)], h, closed=True, h=1.0, spacing=1.6, role='trim')
for side, yc, ya, yn in ((1.0, -10.0, -15.0, -24.0), (-1.0, -54.0, -49.0, -40.0)):
    x = CX0 + 2.0
    while x < CX1 - 1.0:
        K.buttress(x, yc, 0.0, side, 1.6, 2.4, 17.0, steps=2, role='stone', z0=0.4)
        K.pinnacle(x, yc + side * 0.9, 17.0, 7.0, 1.4, shaft='stone', top='trim', crockets='trim')
        K.flying_buttress(x, yc + side * 0.6, 20.5, x, ya, 24.5, w=0.7, thick=0.9, drop=3.0, role='stone')
        K.pinnacle(x, ya - side * 1.0, 26.0, 6.5, 1.3, shaft='stone', top='trim', crockets='trim')
        K.flying_buttress(x, ya - side * 1.0, 29.5, x, yn, 35.5, w=0.7, thick=1.0, drop=4.0, role='stone')
        if x + 4.0 < CX1 - 1.0:
            K.gothic_window(x + 4.0, yc, 4.0, 2.8, 9.0, 0.0, side, lights=2, frame='trim', glass='glass')
            K.gothic_window(x + 4.0, ya, 18.3, 2.4, 5.6, 0.0, side, lights=2, frame='trim', glass='glass')
            K.gothic_window(x + 4.0, yn, 27.0, 3.0, 8.5, 0.0, side, lights=3, frame='trim', glass='glass')
        x += 8.0
# the raised crossing over the nave, its corner pinnacles and windows
K.box('stone', -22.0, -40.0, -6.0, -24.0, 37.5, 48.0)
K.box('roof', -21.6, -39.6, -6.4, -24.4, 47.9, 48.12)
K.parapet([(-21.8, -39.8), (-6.2, -39.8), (-6.2, -24.2), (-21.8, -24.2)], 48.0, closed=True, h=1.0, spacing=1.4, role='trim')
for x, y in ((-22.0, -40.0), (-6.0, -40.0), (-6.0, -24.0), (-22.0, -24.0)):
    K.pinnacle(x, y, 48.0, 9.0, 1.8, shaft='stone', top='trim', crockets='trim')
for x, y, nx, ny in ((-14.0, -24.0, 0.0, 1.0), (-14.0, -40.0, 0.0, -1.0), (-22.0, -32.0, -1.0, 0.0), (-6.0, -32.0, 1.0, 0.0)):
    K.gothic_window(x, y, 39.6, 3.2, 6.6, nx, ny, lights=3, frame='trim', glass='glass')
# the west front: the portals, the rose, buttresses and their pinnacles; windows in the east end
K.portal(CX0, -32.0, 0.6, 5.0, 9.5, -1.0, 0.0, orders=4, shape='pointed', frame='trim', inner='shade', door='door', gable=4.5, crockets='trim')
for y in (-44.5, -19.5):
    K.portal(CX0, y, 0.6, 3.4, 7.0, -1.0, 0.0, orders=3, shape='pointed', frame='trim', inner='shade', door='door', gable=3.0, crockets='trim')
    K.gothic_window(CX0, y, 14.5, 2.6, 7.5, -1.0, 0.0, lights=2, frame='trim', glass='glass')
    K.gothic_window(CX1, y, 9.0, 2.8, 10.0, 1.0, 0.0, lights=2, frame='trim', glass='glass')
for y in (-51.5, -12.5):
    for x, nx in ((CX0, -1.0), (CX1, 1.0)):
        K.gothic_window(x, y, 4.5, 2.4, 8.0, nx, 0.0, lights=2, frame='trim', glass='glass')
K.rose(CX0, -32.0, 27.5, 3.4, -1.0, 0.0, M['gTrim'], M['window'], spokes=16, name='westRose')
K.gothic_window(CX0, -32.0, 18.0, 3.0, 5.0, -1.0, 0.0, lights=3, frame='trim', glass='glass')
for y, h in ((-49.0, 24.0), (-40.0, 34.0), (-24.0, 34.0), (-15.0, 24.0)):
    K.buttress(CX0, y, -1.0, 0.0, 1.8, 2.6, h, steps=3, role='stone', z0=0.4)
    K.pinnacle(CX0 - 1.0, y, h, 7.0, 1.5, shaft='stone', top='trim', crockets='trim')
for y in (-49.0, -15.0):
    K.buttress(CX1, y, 1.0, 0.0, 1.8, 2.6, 24.0, steps=3, role='stone', z0=0.4)
    K.pinnacle(CX1 + 1.0, y, 24.0, 7.0, 1.5, shaft='stone', top='trim', crockets='trim')
# the Capilla Real at the east end, its dome on a windowed drum
K.box('stone', CX1, -40.0, 30.0, -24.0, 0.4, 24.0)
K.cornice('trim', [(CX1, -40.0), (30.0, -40.0), (30.0, -24.0), (CX1, -24.0)], 24.0, out=0.7, h=1.0)
K.pilasters(30.0, -40.0, 30.0, -24.0, 4, 1.0, 22.6, w=0.9, out=0.35, role='trim')
K.pilasters(30.0, -24.0, CX1, -24.0, 3, 1.0, 22.6, w=0.9, out=0.35, role='trim')
K.pilasters(CX1, -40.0, 30.0, -40.0, 3, 1.0, 22.6, w=0.9, out=0.35, role='trim')
for y in (-36.0, -28.0):
    K.window(30.0, y, 12.5, 2.2, 5.0, 1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, hood='cornice', bars=False)
for x in (22.0, 26.0):
    K.window(x, -24.0, 12.5, 2.0, 5.0, 0.0, 1.0, shape='round', frame='trim', glass='glass', sill=True, hood='cornice', bars=False)
K.dome(24.0, -32.0, 25.0, 5.6, 6.4, M['gTrim'], ribs=8, rib_mat=M['gStone'], drum=3.6, drum_mat=M['gStone'], cornice_mat=M['gTrim'], drum_windows=8,
       frame='trim', glass='glass', lantern_mat=M['gTrim'], finial='ball', finial_mat=M['gold'], name='capillaReal')

# ------------------------------------------------------------------ the Patio de los Naranjos: its walls and merlons, the Puerta del Perdón
for x0, y0, x1, y1 in ((PX0 - 2.0, PY1 - 2.0, PX1 + 2.0, PY1), (PX0 - 2.0, TY0, PX0, PY1), (PX1, TY0, PX1 + 2.0, PY1)):
    K.box('stone', x0, y0, x1, y1, -0.2, 10.0)
K.merlons([(PX0 - 1.0, TY0), (PX0 - 1.0, PY1 - 1.0), (PX1 + 1.0, PY1 - 1.0), (PX1 + 1.0, TY1)], 10.0, closed=False, w=0.9, h=1.3, step=1.9,
          depth=0.9, role='stone', caps='stone')
x = PX0 + 3.0
while x < PX1 - 1.0:
    if abs(x - GATE) > 9.0:
        K.buttress(x, PY1, 0.0, 1.0, 1.2, 1.3, 9.0, steps=1, role='stone', z0=-0.2)
    x += 7.0
y = TY0 + 4.0
while y < PY1 - 2.0:
    K.buttress(PX0 - 2.0, y, -1.0, 0.0, 1.2, 1.3, 9.0, steps=1, role='stone', z0=-0.2)
    y += 7.0
K.box('stone', GATE - 7.0, PY1 - 2.5, GATE + 7.0, PY1 + 1.0, -0.2, 16.0)
K.portal(GATE, PY1 + 1.0, 0.0, 5.0, 9.0, 0.0, 1.0, orders=2, shape='round', frame='trim', inner='brick', door='door')
for ua, za, ub, zb in ((-5.4, 12.4, 5.4, 12.8), (-5.4, 0.0, -5.0, 12.8), (5.0, 0.0, 5.4, 12.8)):
    K.relief('trim', GATE, PY1 + 1.0, 0.0, 1.0, -0.2, 0.6, [(ua, za), (ub, za), (ub, zb), (ua, zb)])
u = -4.0
while u < 4.5:
    K.opening('shade', GATE + u, PY1 + 1.0, 13.3, 1.1, 1.8, 0.0, 1.0, 'round', 0.3)
    u += 2.0
K.merlons([(GATE - 7.0, PY1 - 0.7), (GATE + 7.0, PY1 - 0.7)], 16.0, closed=False, w=1.0, h=1.4, step=2.0, depth=1.0, role='stone', caps='stone')


# ------------------------------------------------------------------ orange trees: the patio's rows along their channels, the streets', the plaza's
def orange(x, y, r):
    """An orange tree: its trunk, a smooth round crown, and its fruit."""
    TREES.append((x, y, r))
    h = 1.3 + 0.9 * r
    K.box('bark', x - 0.15, y - 0.15, x + 0.15, y + 0.15, -0.1, h - 0.5 * r)
    tone = rng.randrange(2)
    CROWNS[tone].append((PL.p(x, y, h), r * S, 0.9))
    CROWNS[tone].append((PL.p(x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), h + 0.5 * r), 0.7 * r * S, 0.9))
    n = 4
    while n > 0:
        a, e = rng.uniform(0.0, 2 * math.pi), rng.uniform(-0.3, 0.7)
        K.blob('fruit', x + r * 0.95 * math.cos(a) * math.cos(e), y + r * 0.95 * math.sin(a) * math.cos(e), h + r * 0.9 * math.sin(e), 0.22)
        n -= 1


def tree_row(x0, y0, x1, y1, gap):
    """Orange trees along a street, a little irregular, one now and then missing."""
    length = math.hypot(x1 - x0, y1 - y0)
    t = rng.uniform(0.0, gap)
    while t < length:
        x, y = x0 + (x1 - x0) * t / length + rng.uniform(-0.5, 0.5), y0 + (y1 - y0) * t / length + rng.uniform(-0.5, 0.5)
        r = rng.uniform(2.3, 3.0)
        if PL.r(x, y) < PL.reach - r - 1.0 and rng.random() > 0.1:
            orange(x, y, r)
        t += gap * rng.uniform(0.85, 1.2)


x = PX0 + 4.0
while x < PX1 - 2.5:
    K.box('water', x - 0.3, TY0 + 1.5, x + 0.3, PY1 - 4.0, -0.1, 0.1)
    y = TY0 + 3.5
    while y < PY1 - 4.5:
        jx, jy = x + rng.uniform(-0.35, 0.35), y + rng.uniform(-0.6, 0.6)
        if math.hypot(jx - PCX, (jy - PCY) * 1.3) > 5.5 and rng.random() > 0.08:
            orange(jx, jy, rng.uniform(1.7, 2.4))
        y += rng.uniform(4.6, 5.4)
    x += rng.uniform(4.8, 5.4)
lathe('patioBasin', M['gTrim'], [(2.6 * S, 0.0), (2.6 * S, 0.7 * S), (2.2 * S, 0.7 * S), (2.2 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(PCX, PCY, 0.0), segs=8)
cylinder('patioWater', M['gWater'], 2.2 * S, 0.15 * S, PL.p(PCX, PCY, 0.45), segs=8)
lathe('patioFountain', M['gTrim'], [(0.5 * S, 0.0), (0.35 * S, S), (1.2 * S, 1.3 * S), (1.1 * S, 1.5 * S), (0.2 * S, 1.5 * S), (0.15 * S, 2.2 * S),
                                    (0.0, 2.3 * S)], PL.p(PCX, PCY, 0.45), segs=16, smooth=True)
tree_row(-58.0, -56.0, -58.0, 24.0, 5.5)
tree_row(-50.0, -62.0, 26.0, -62.0, 5.5)
tree_row(-54.0, 30.0, -34.0, 30.0, 5.5)
tree_row(-14.0, 30.0, 0.0, 30.0, 5.5)
tree_row(-50.0, 40.0, 30.0, 40.0, 5.5)
tree_row(-36.0, 52.0, 56.0, 52.0, 5.5)
tree_row(-24.0, 61.0, 44.0, 61.0, 5.5)
tree_row(70.0, -40.0, 70.0, 44.0, 5.5)
tree_row(63.0, -36.0, 63.0, -8.0, 5.5)
tree_row(63.0, 6.0, 63.0, 40.0, 5.5)
tree_row(34.0, -16.0, 58.0, -16.0, 5.5)
tree_row(36.0, -52.0, 60.0, -52.0, 5.5)


# ------------------------------------------------------------------ the plaza: the lamp fountain, lamps, the horse carriages
def wheel(x, y, r, a):
    lathe(f'wheel{x:.1f}_{y:.1f}', M['gWheel'], [(0.0, 0.0), (r * S, 0.0), (r * S, 0.14 * S), (0.0, 0.14 * S)], (0, 0, 0), segs=14,
          matrix=Matrix.Translation(PL.p(x, y, r)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))


def carriage(x, y, a, horse):
    """A horse carriage waiting for riders: its black body, folded hood and driver's box, the yellow wheels, and its horse
    in front between the shafts."""
    CARTS.append((x, y))
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('carriage', x, y, 2.6 * CS, 1.5 * CS, 0.9 * CS, 1.8 * CS, a)
    K.turned_box('carriage', x - c * 0.9 * CS, y - s_ * 0.9 * CS, 0.9 * CS, 1.5 * CS, 1.8 * CS, 2.6 * CS, a)
    K.turned_box('carriage', x + c * CS, y + s_ * CS, 0.5 * CS, 1.4 * CS, 1.8 * CS, 2.3 * CS, a)
    for u, rr in ((-0.85, 0.75), (0.9, 0.55)):
        for v in (-0.85, 0.85):
            wheel(x + (c * u - s_ * v) * CS, y + (s_ * u + c * v) * CS, rr * CS, a)
    for v in (-0.45, 0.45):
        K.turned_box('carriage', x + (c * 2.2 - s_ * v) * CS, y + (s_ * 2.2 + c * v) * CS, 2.0 * CS, 0.1 * CS, 1.1 * CS, 1.2 * CS, a)
    hx, hy = x + c * 3.2 * CS, y + s_ * 3.2 * CS
    for u in (-0.55, 0.0, 0.55):
        K.blob(horse, hx + c * u * CS, hy + s_ * u * CS, 1.55 * CS, 0.48 * CS, 0.95)
    K.blob(horse, hx + c * 1.05 * CS, hy + s_ * 1.05 * CS, 2.0 * CS, 0.3 * CS, 1.3)
    K.blob(horse, hx + c * 1.35 * CS, hy + s_ * 1.35 * CS, 2.35 * CS, 0.26 * CS, 1.0)
    for u in (-0.6, 0.6):
        for v in (-0.22, 0.22):
            lx, ly = hx + (c * u - s_ * v) * CS, hy + (s_ * u + c * v) * CS
            K.box(horse, lx - 0.08 * CS, ly - 0.08 * CS, lx + 0.08 * CS, ly + 0.08 * CS, 0.0, 1.3 * CS)


lathe('farolaBasin', M['gTrim'], [(4.0 * S, 0.0), (4.0 * S, 0.8 * S), (3.6 * S, 0.8 * S), (3.6 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(42.0, 22.0, 0.0), segs=24)
cylinder('farolaWater', M['gWater'], 3.6 * S, 0.15 * S, PL.p(42.0, 22.0, 0.5), segs=24)
lathe('farolaStem', M['gTrim'], [(1.4 * S, 0.0), (1.1 * S, 0.6 * S), (0.7 * S, 1.4 * S), (0.5 * S, 3.4 * S), (0.9 * S, 3.8 * S), (0.3 * S, 4.2 * S),
                                 (0.25 * S, 6.5 * S), (0.0, 6.6 * S)], PL.p(42.0, 22.0, 0.5), segs=16, smooth=True)
for k in range(4):
    a = 2 * math.pi * k / 4 + 0.4
    K.turned_box('iron', 42.0 + 0.6 * math.cos(a), 22.0 + 0.6 * math.sin(a), 1.3, 0.12, 6.4, 6.55, a)
    K.blob('lamp', 42.0 + 1.25 * math.cos(a), 22.0 + 1.25 * math.sin(a), 6.85, 0.35, 1.2)
K.blob('lamp', 42.0, 22.0, 7.4, 0.4, 1.2)
for x, y in ((26.0, 8.0), (58.0, 8.0), (26.0, 36.0), (58.0, 36.0), (-30.0, 36.0), (-8.0, 36.0)):
    K.lamp(x, y, 4.2, role='iron')
HORSES = ('horse0', 'horse1', 'horse2', 'horse0')
x = 24.0
while x < 58.0:
    carriage(x, -4.0, 0.0, rng.choice(HORSES))
    x += 7.6 * CS
x = 34.0
while x < 58.0:
    carriage(x, -23.0, 0.0, rng.choice(HORSES))
    x += 7.6 * CS
for x, y, a in ((50.0, 31.0, math.pi), (30.0, 16.0, math.pi * 0.5), (-20.0, 45.0, 0.05), (55.0, 12.0, math.pi * 0.75), (22.0, 46.0, 0.3),
                (2.0, 56.0, math.pi), (-46.0, 35.5, 0.0)):
    carriage(x, y, a, rng.choice(HORSES))
# the Triunfo: its column and statue on a stepped base, in the square by the Capilla Real
K.box('stone', 42.5, -43.5, 49.5, -36.5, -0.2, 0.8)
K.box('trim', 43.5, -42.5, 48.5, -37.5, 0.8, 3.6)
lathe('triunfoColumn', M['gTrim'], [(S, 0.0), (0.75 * S, 0.6 * S), (0.6 * S, 7.0 * S), (0.9 * S, 7.6 * S), (0.0, 7.8 * S)], PL.p(46.0, -40.0, 3.6),
      segs=16, smooth=True)
K.blob('bronze', 46.0, -40.0, 12.6, 0.55, 2.4)

# ------------------------------------------------------------------ people: in the patio, round the Giralda's foot, in the plaza and the streets
SPOTS = [(-40.0, 0.0), (-31.0, 12.0), (-18.0, 3.0), (-9.0, 16.0), (-28.0, -4.0), (-24.0, 20.0), (-44.0, 17.0), (19.0, 5.0), (20.5, -1.0), (6.0, 6.5),
         (12.0, 6.0), (15.0, 8.5), (8.0, 9.0), (30.0, 6.0), (36.0, 10.0), (47.0, 14.0), (52.0, 24.0), (36.0, 28.0), (46.0, 32.0), (33.0, 22.5),
         (56.0, 18.0), (62.0, 2.0), (28.0, -9.0), (44.0, -9.5), (60.0, -10.0), (-24.0, 31.5), (-12.0, 33.0), (-40.0, 33.5), (-2.0, 44.0), (14.0, 46.0),
         (-30.0, 46.0), (20.0, 33.0), (-62.0, -20.0), (-62.0, 6.0), (-61.0, -40.0), (-20.0, -65.0), (6.0, -66.0), (-57.0, -30.0), (31.0, -30.0),
         (34.0, -40.0), (64.0, 30.0), (8.0, 56.0), (40.0, 46.0)]
ZONES = ((20.0, 6.0, 60.0, 48.0, 22), (-54.0, 36.0, 60.0, 68.0, 14), (34.0, -60.0, 74.0, -8.0, 12), (-74.0, -50.0, -56.0, 30.0, 6),
         (-50.0, -74.0, 30.0, -58.0, 5), (-46.0, -8.0, -2.0, 22.0, 6))
for x0, y0, x1, y1, n in ZONES:
    tries = 0
    while n > 0 and tries < 400:
        tries += 1
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if PL.r(x, y) > PL.reach - 3.0 or math.hypot(x - 42.0, y - 22.0) < 5.0 or math.hypot(x - 46.0, y - 40.0) < 5.0:
            continue
        if any(math.hypot(x - tx, y - ty) < tr + 0.6 for tx, ty, tr in TREES) or any(math.hypot(x - cx, y - cy) < 5.5 for cx, cy in CARTS):
            continue
        SPOTS.append((x, y))
        n -= 1
K.people(SPOTS, PL.people_scale(1.5), seed=1198)

for k, crowns in enumerate(CROWNS):
    blob_cloud(f'oranges{k}', LEAF[k], crowns, subdivisions=2)
K.build({'brick': M['gBrick'], 'stone': M['gStone'], 'trim': M['gTrim'], 'white': M['gWhite'], 'belfry': M['gBelfry'], 'roof': M['gRoof'],
         'dark': M['gDark'], 'shade': M['gShade'], 'glass': M['window'], 'door': M['door'], 'patio': M['gPatio'], 'sett': M['gSett'],
         'water': M['gWater'], 'bronze': M['bronze'], 'fruit': M['gFruit'], 'bark': M['gBark'], 'carriage': M['gCarriage'], 'horse0': M['gHorse0'],
         'horse1': M['gHorse1'], 'horse2': M['gHorse2'], 'iron': M['gIron'], 'lamp': M['gLamp'], 'lampGlass': M['gLamp']})
# Turned so the north-east faces the camera: the plaza and the patio in front, the Giralda before the cathedral.
R_TURN = Matrix.Rotation(math.radians(-167.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = R_TURN @ ob.matrix_world
render('seville-giralda')
