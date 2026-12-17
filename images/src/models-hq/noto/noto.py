# Noto Cathedral in the high-quality look (hq.py, parts.py), laid out in metres (the nave drawn shorter,
# to fit): the Sicilian baroque cathedral of San Nicolò in honey-gold limestone on its terrace above the
# main street; its front in two orders, the paired columns, the empty niches between them and the great
# doorway in its orders under the entablature, the upper front with its columns, window and scrolls
# under the pediment and cross; the two bell towers stage on stage with their pilasters, cornices,
# framed belfry arches and balustrades, and their ribbed cupolas with lanterns; the dome on its drum,
# windows between pilasters, ribbed, under its lantern; the nave and aisles with their pilasters and
# framed windows under tiled roofs; the great staircase climbing in three flights between balustrades
# to the balustraded terrace; the palms; the palazzi either side with their rusticated ground floors,
# framed windows, balconies on carved brackets, cornices and chimneys; the Corso Vittorio Emanuele below
# with its lamps, and people. The statues are left out.
# Run: blender -b --factory-startup -P noto.py -- noto-1024.png 1024 noto.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1693)
PL = Plan(0.03, origin=(0.0, -6.0))
S = PL.S
M['ntPave'] = masonry('ntPave', '#d8c4a0', '#b9a37f', scale=150.0, vary='#cfb995')
bpy.data.objects['turf'].data.materials[0] = M['ntPave']
M['ntStone'] = cavity(ashlar('ntStone', '#e0b276', '#ca9f66', '#d8a96c', 1.8, 0.7, S), 0.02, 0.3)
M['ntLight'] = material('ntLight', '#ebc58b', 0.6, vary='#e0b87c', vary_scale=14, bump=0.1, bump_scale=200)
M['ntShade'] = cavity(ashlar('ntShade', '#cf9d66', '#b98a55', '#c6945e', 1.8, 0.7, S), 0.02, 0.3)
M['ntPalazzo'] = cavity(ashlar('ntPalazzo', '#e8cfa4', '#c9ae82', '#ddc195', 1.4, 0.6, S), 0.02, 0.3)
M['ntTile'] = banded(material('ntTile', '#b9674a', 0.7, vary='#a95c41', vary_scale=12), 'Z', 140.0, strength=0.3)
M['ntRoad'] = masonry('ntRoad', '#8b8378', '#6f685e', scale=170.0, vary='#837b70')
M['ntIron'] = material('ntIron', '#2c2a28', 0.5, metallic=0.4)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
T = 7.0                                                                                       # the terrace's height over the street

# ------------------------------------------------------------------ the terrace, the staircase and their balustrades
K.box('shade', -24.0, -10.0, 24.0, 34.0, -0.2, T)
K.band('light', [(-24.0, -10.0), (24.0, -10.0), (24.0, 34.0), (-24.0, 34.0)], T - 0.5, T, 0.3)
for x0, x1 in ((-24.0, -15.0), (15.0, 24.0)):
    K.parapet([(x0, -10.2), (x1, -10.2)], T, h=1.1, spacing=0.7, role='light')
FLIGHTS = ((-32.0, -26.0, 0.0, 2.4, 21.0), (-23.0, -17.0, 2.4, 4.8, 18.0), (-14.0, -10.0, 4.8, T, 15.0))
LANDINGS = ((-26.0, -23.0, 2.4, 21.0), (-17.0, -14.0, 4.8, 18.0))
for y0, y1, z0, z1, hw in FLIGHTS:
    for k in range(8):
        K.box('light', -hw, y0 + (y1 - y0) * k / 8, hw, y1, -0.2, z0 + (z1 - z0) * (k + 1) / 8)
    for s in (-1, 1):                                                                         # the flight's side walls, capped
        K.box('stone', s * hw - 0.5, y0, s * hw + 0.5, y1, -0.2, z1 + 1.0)
        K.box('light', s * hw - 0.6, y0, s * hw + 0.6, y1, z1 + 1.0, z1 + 1.25)
for y0, y1, z, hw in LANDINGS:
    K.box('light', -hw, y0, hw, y1, -0.2, z)
    for s in (-1, 1):
        K.box('stone', s * hw - 0.5, y0, s * hw + 0.5, y1, -0.2, z)
        K.parapet([(s * hw, y0), (s * hw, y1)], z, h=1.0, spacing=0.7, role='light')
        K.blob('light', s * hw, y0, z + 1.4, 0.45, 1.3)

# ------------------------------------------------------------------ the cathedral on its terrace: nave, aisles and their roofs
NX, NY1 = 11.0, 32.0
NAVE = [(-NX, 0.0), (NX, 0.0), (NX, NY1), (-NX, NY1)]
AISLES = [(-16.0, 6.0), (16.0, 6.0), (16.0, NY1), (-16.0, NY1)]
K.solid('stone', NAVE, T - 0.2, T + 21.0)
K.solid('stone', AISLES, T - 0.2, T + 12.2)
K.cornice('light', NAVE, T + 22.0, out=0.6, h=1.0)
K.cornice('light', AISLES, T + 13.0, out=0.5, h=0.8)
for s in (-1, 1):
    K.prism_y('tile', 6.0, NY1 + 0.4, [(s * 16.6, T + 12.8), (s * NX, T + 12.8), (s * NX, T + 16.0)])
    K.pilasters(s * NX, 8.0 if s > 0 else 31.0, s * NX, 31.0 if s > 0 else 8.0, 4, T + 13.0, T + 20.8, w=0.8, out=0.3, role='light', capitals=False)
    K.pilasters(s * 16.0, 7.0 if s > 0 else 31.0, s * 16.0, 31.0 if s > 0 else 7.0, 4, T + 0.2, T + 12.0, w=0.9, out=0.3, role='light')
    for k in range(4):
        y = 8.0 + 23.0 * (k + 0.5) / 4
        K.window(s * NX, y, T + 15.0, 1.6, 3.8, float(s), 0.0, shape='round', frame='light', bars=False)
        y = 7.0 + 24.0 * (k + 0.5) / 4
        K.window(s * 16.0, y, T + 4.0, 1.6, 4.4, float(s), 0.0, shape='round', frame='light', hood='pediment', bars=False)
K.prism_y('tile', 2.0, NY1 + 0.5, [(-NX - 0.6, T + 21.8), (NX + 0.6, T + 21.8), (0.0, T + 27.0)])

# ------------------------------------------------------------------ the front: the lower order
FY = -1.5
K.box('light', -NX, FY, NX, 2.0, T - 0.2, T + 14.0)
K.colonnade(-9.6, FY - 0.9, -7.6, FY - 0.9, 2, T + 0.6, 12.0, 0.62, M['ntLight'], cap_mat=M['ntStone'], name='colL')
K.colonnade(-3.4, FY - 0.9, 3.4, FY - 0.9, 2, T + 0.6, 12.0, 0.62, M['ntLight'], cap_mat=M['ntStone'], name='colM')
K.colonnade(7.6, FY - 0.9, 9.6, FY - 0.9, 2, T + 0.6, 12.0, 0.62, M['ntLight'], cap_mat=M['ntStone'], name='colR')
ENT = [(-NX - 0.6, FY - 2.0), (NX + 0.6, FY - 2.0), (NX + 0.6, 2.0), (-NX - 0.6, 2.0)]
K.solid('stone', ENT, T, T + 0.6)
K.solid('stone', ENT, T + 12.6, T + 13.6)
K.cornice('light', ENT, T + 14.4, out=0.5, h=0.8)
K.portal(0.0, FY, T + 0.6, 3.4, 7.8, 0.0, -1.0, orders=3, shape='round', frame='light', inner='stone', step=0.45)
for x in (-5.5, 5.5):
    K.window(x, FY, T + 1.0, 1.8, 4.6, 0.0, -1.0, shape='round', frame='light', glass='door', hood='pediment', bars=False, sill=False)
    K.opening('dark', x, FY, T + 8.0, 1.6, 3.4, 0.0, -1.0, 'round', 0.5)
for x in (-8.6, 8.6):
    K.opening('dark', x, FY - 0.8, T + 7.0, 1.2, 3.2, 0.0, -1.0, 'round', 0.5)

# the upper order between its scrolls, under the pediment and cross
K.box('light', -7.0, FY + 0.6, 7.0, 2.0, T + 14.4, T + 24.0)
K.colonnade(-6.2, FY + 0.1, -4.6, FY + 0.1, 2, T + 14.4, 8.4, 0.45, M['ntLight'], cap_mat=M['ntStone'], name='upL')
K.colonnade(4.6, FY + 0.1, 6.2, FY + 0.1, 2, T + 14.4, 8.4, 0.45, M['ntLight'], cap_mat=M['ntStone'], name='upR')
for s in (-1, 1):
    K.prism_y('stone', FY + 0.6, 2.0, [(s * 7.0, T + 14.4), (s * 10.8, T + 14.4), (s * 10.0, T + 15.6), (s * 8.2, T + 17.6), (s * 7.0, T + 20.5)])
    K.blob('light', s * 10.2, FY + 0.4, T + 15.8, 0.55, 1.0)
K.solid('stone', [(-7.6, FY - 0.3), (7.6, FY - 0.3), (7.6, 2.0), (-7.6, 2.0)], T + 22.8, T + 24.2)
K.pediment(-7.6, FY - 0.3, 7.6, FY - 0.3, T + 24.2, 4.2, out=0.6, role='light', fill='stone')
K.window(0.0, FY + 0.6, T + 16.0, 2.6, 5.0, 0.0, -1.0, shape='round', frame='light', hood='cornice', bars=False)
K.spire(0.0, FY - 0.6, T + 28.9, 0.25, 0.8, M['ntIron'], sides=6, finial='cross', finial_mat=M['ntIron'], name='frontCross')

# the two bell towers, stage on stage
for s in (-1, 1):
    cx = s * 15.0
    for z0, z1, half in ((T - 0.2, T + 13.6, 4.0), (T + 13.6, T + 24.0, 3.7)):
        TW = [(cx - half, FY), (cx + half, FY), (cx + half, 6.0), (cx - half, 6.0)]
        K.solid('stone', TW, z0, z1)
        K.cornice('light', TW, z1 + 0.7, out=0.5, h=0.8)
        K.pilasters(cx - half, FY, cx + half, FY, 1, z0 + 0.3, z1 - 0.1, w=0.9, out=0.35, role='light')
        sx = cx + s * half
        K.pilasters(sx, FY if s > 0 else 6.0, sx, 6.0 if s > 0 else FY, 1, z0 + 0.3, z1 - 0.1, w=0.9, out=0.35, role='light')
    K.window(cx, FY, T + 5.0, 1.8, 4.0, 0.0, -1.0, shape='round', frame='light', hood='pediment', bars=False)
    for nx, ny, px, py in ((0.0, -1.0, cx, FY), (float(s), 0.0, cx + s * 3.7, 2.25)):
        K.opening('light', px, py, T + 16.0, 3.2, 6.2, nx, ny, 'round', 0.5)
        K.opening('dark', px, py, T + 16.3, 2.4, 5.6, nx, ny, 'round', 0.7)
    top = [(cx - 3.9, FY - 0.2), (cx + 3.9, FY - 0.2), (cx + 3.9, 6.2), (cx - 3.9, 6.2)]
    K.parapet(top, T + 24.7, closed=True, h=0.9, spacing=0.7, role='light')
    K.dome(cx, 2.25, T + 24.7, 3.2, 4.0, M['ntStone'], ribs=8, rib_mat=M['ntLight'], lantern_mat=M['ntLight'], finial='cross', finial_mat=M['ntIron'],
           name=f'cupola{s}')

# the dome
K.dome(0.0, 20.0, T + 21.5, 7.0, 8.6, M['ntStone'], ribs=16, rib_mat=M['ntLight'], drum=8.0, drum_mat=M['ntLight'], cornice_mat=M['ntStone'],
       drum_windows=8, frame='light', glass='glass', lantern_mat=M['ntLight'], finial='cross', finial_mat=M['ntIron'], name='dome')

# ------------------------------------------------------------------ the palazzi either side
for s in (-1, 1):
    xa, xb = sorted((s * 26.0, s * 40.0))
    PAL = [(xa, -10.0), (xb, -10.0), (xb, 18.0), (xa, 18.0)]
    K.solid('palazzo', PAL, -0.2, 15.5)
    K.band('shade', PAL, -0.2, 4.6, 0.2)                                                       # its rusticated ground floor
    K.band('light', PAL, 4.6, 5.1, 0.3)
    K.cornice('light', PAL, 16.2, out=0.7, h=1.0)
    K.hip('tile', xa, -10.0, xb, 18.0, 16.15, 4.0, over=0.6)
    K.pilasters(xa, -10.0, xb, -10.0, 4, 5.1, 15.2, w=0.8, out=0.3, role='light')
    for k in range(4):
        x = xa + (xb - xa) * (k + 0.5) / 4
        K.portal(x, -10.0, 0.0, 1.8, 3.6, 0.0, -1.0, orders=1, shape='round', frame='light', inner='light', step=0.35)
        for z in (6.0, 10.8):
            K.window(x, -10.0, z, 1.5, 2.8, 0.0, -1.0, frame='light', glass='door', hood='pediment' if z < 10 else 'cornice')
            K.balcony(x, -10.0, z - 0.1, 2.4, 0.0, -1.0, depth=1.1, slab='light', rail='iron')
    for k in range(3):
        K.chimney(xa + 3.0 + 4.0 * k, 10.0, 18.0, 2.4, w=0.9, role='palazzo', cap='light')

# ------------------------------------------------------------------ the Corso, palms, lamps and people
slab('corso', M['ntRoad'], [PL.xy(x, y) for x, y in ((-80.0, -48.0), (80.0, -48.0), (80.0, -34.0), (-80.0, -34.0))], G - 0.003, G, margin=0.005)
for x, y, z in ((-19.0, -8.0, T), (19.0, -8.0, T), (-23.0, -30.5, 0.0), (23.0, -30.5, 0.0)):
    K.palm(x, y, 11.0, z, name=f'palm{x:.0f}{y:.0f}')
for x in (-36.0, -26.0, 26.0, 36.0):
    K.lamp(x, -32.5, 4.4)
SPOTS = [(rng.uniform(-16.0, 16.0), rng.uniform(-25.6, -23.4), 2.4) for _ in range(3)] + [(rng.uniform(-14.0, 14.0), rng.uniform(-16.6, -14.4), 4.8) for _ in range(3)] + \
        [(rng.uniform(-14.0, 14.0), rng.uniform(-9.5, -3.5), T) for _ in range(6)] + [(rng.uniform(-40.0, 40.0), rng.uniform(-46.0, -36.0), 0.0) for _ in range(8)]
K.people(SPOTS, PL.people_scale(), seed=1693)

K.build({'stone': M['ntStone'], 'light': M['ntLight'], 'shade': M['ntShade'], 'palazzo': M['ntPalazzo'], 'tile': M['ntTile'], 'iron': M['ntIron'],
         'glass': M['window'], 'door': M['door'], 'dark': M['shadow'], 'palm': M['leaf'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('noto')
