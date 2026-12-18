# Muliaage in the high-quality look (hq.py, parts.py), laid out in metres: the palace in Malé built for the
# Sultan's heir in the 1910s and later the President's residence, two storeys of white walls in the colonial
# style of Ceylon under a hipped roof of red tiles. Its front porch of two storeys standing forward under its
# own gable, pale blue columns below and a balcony with a balustrade above; tall windows with blue shutters
# between pilasters, string courses and the moulded cornice with a balustraded parapet; round it the white
# garden wall with its pillars and the ornamented gateway, the lawn, white coral paths, coconut palms and
# flowering shrubs, the street outside and people. The palace is drawn alone, without its neighbours.
# Run: blender -b --factory-startup -P muliaage-palace.py -- muliaage-palace-1024.png 1024 muliaage-palace.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline, wood_material

setup(top='paving')
rng = random.Random(1919)
PL = Plan(0.054, origin=(0.0, 0.0))
S = PL.S
M['muWhite'] = cavity(material('muWhite', '#f2efe8', 0.6, vary='#e7e3da', vary_scale=14, bump=0.06, bump_scale=160), 0.03, 0.55)
M['muWhite2'] = cavity(material('muWhite2', '#e6e2d8', 0.62, vary='#dbd6cb', vary_scale=14, bump=0.06, bump_scale=160), 0.03, 0.55)
M['muBlue'] = material('muBlue', '#7ea8c6', 0.5, vary='#719bb9', vary_scale=14)
M['muShutter'] = banded(material('muShutter', '#6f9cbd', 0.55, vary='#6390b1', vary_scale=10), 'Z', 1.0 / (0.12 * S), 0.35)
M['muRoof'] = cavity(banded(material('muRoof', '#c4615b', 0.62, vary='#b3534d', vary_scale=12, bump=0.15, bump_scale=200), 'Z', 1.0 / (0.3 * S), 0.35), 0.03, 0.5)
M['muLawn'] = material('muLawn', '#6db14a', 0.85, vary='#62a443', vary_scale=7, bump=0.12, bump_scale=420)
M['muCoral'] = material('muCoral', '#efe8d8', 0.8, vary='#e3dac6', vary_scale=40, bump=0.15, bump_scale=400)
M['muStreet'] = material('muStreet', '#cfc9bd', 0.75, vary='#c3bcae', vary_scale=14, bump=0.1, bump_scale=200)
M['muPalm'] = material('muPalm', '#4f9a3a', 0.8, vary='#3f8a30', vary_scale=14, bump=0.3, bump_scale=90)
M['muFlower'] = material('muFlower', '#d9568a', 0.7, vary='#c84a7c', vary_scale=20)
M['muShrub'] = material('muShrub', '#3f7f37', 0.85, vary='#356f2f', vary_scale=14, bump=0.4, bump_scale=90)
M['muGate'] = material('muGate', '#3c4a56', 0.4, metallic=0.5)
bpy.data.objects['turf'].data.materials[0] = M['muStreet']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the palace
PX0, PY0, PX1, PY1 = -13.0, -5.0, 13.0, 11.0
F1, F2 = 5.2, 9.9                                 # the upper floor's level, the walls' top
POUT = rect(PX0, PY0, PX1, PY1)
K.box('white', PX0, PY0, PX1, PY1, -0.2, F2)
K.plinth('white2', POUT, h=0.7, out=0.25)
K.string_course('white2', POUT, F1, out=0.25, h=0.4)
K.cornice('white2', POUT, F2 + 0.5, out=0.7, h=0.9)
K.parapet(offset_outline(POUT, 0.4), F2 + 0.5, closed=True, h=0.9, spacing=0.55, role='white')
K.hip('roof', PX0 + 1.2, PY0 + 1.2, PX1 - 1.2, PY1 - 1.2, F2 + 0.4, 4.6, over=0.6)
for (ax, ay, bx, by), (nx, ny) in (((PX0, PY0, PX1, PY0), (0.0, -1.0)), ((PX1, PY0, PX1, PY1), (1.0, 0.0)), ((PX1, PY1, PX0, PY1), (0.0, 1.0)),
                                   ((PX0, PY1, PX0, PY0), (-1.0, 0.0))):
    length = math.hypot(bx - ax, by - ay)
    n = int(length / 3.25)
    for j in range(n + 1):                                                                        # pilasters between the windows
        u = j / n
        K.relief('white2', ax + (bx - ax) * u, ay + (by - ay) * u, nx, ny, -0.1, 0.22, [(-0.35, 0.7), (0.35, 0.7), (0.35, F2), (-0.35, F2)])
    for j in range(n):
        u = (j + 0.5) / n
        x, y = ax + (bx - ax) * u, ay + (by - ay) * u
        if (nx, ny) == (0.0, -1.0) and abs(x) < 6.5:
            continue
        for z, h in ((1.2, 2.9), (F1 + 0.8, 2.6)):
            K.window(x, y, z, 1.2, h, nx, ny, shape='round', frame='white2', glass='glass', sill=True, hood='cornice', bars=False, depth=0.25)
            for side in (-1, 1):                                                                  # the shutters, folded back
                K.opening('shutter', x - ny * side * 1.15, y + nx * side * 1.15, z, 0.62, h - 0.4, nx, ny, 'rect', 0.32)
# the front porch, two storeys standing forward under its gable
QX0, QX1, QY0 = -6.0, 6.0, -9.2
K.box('white', QX0, QY0 + 0.8, QX1, PY0 + 0.1, F1 - 0.1, F2)                                       # the upper room over the porch
K.box('white2', QX0 - 0.3, QY0 + 0.5, QX1 + 0.3, PY0 + 0.1, F1 - 0.6, F1 + 0.1)                     # its floor over the columns
K.cornice('white2', rect(QX0, QY0 + 0.8, QX1, PY0 + 0.1), F2 + 0.5, out=0.6, h=0.9)
K.prism_y('roof', QY0 + 0.2, PY0 + 2.0, [(QX0 - 0.8, F2 + 0.4), (QX1 + 0.8, F2 + 0.4), (0.0, F2 + 4.0)])
K.relief('white2', 0.0, QY0 + 0.8, 0.0, -1.0, -0.2, 0.5, [(QX0 - 0.4, F2 + 0.4), (QX1 + 0.4, F2 + 0.4), (QX1 + 0.4, F2 + 0.9), (0.0, F2 + 4.2), (QX0 - 0.4, F2 + 0.9)])
K.relief('white', 0.0, QY0 + 0.8, 0.0, -1.0, -0.2, 0.3, [(QX0 + 0.6, F2 + 0.9), (QX1 - 0.6, F2 + 0.9), (0.0, F2 + 3.5)])
K.opening('blue', 0.0, QY0 + 0.8, F2 + 1.4, 1.4, 1.4, 0.0, -1.0, 'round', 0.4)                   # the round window in the gable
for x in (-3.6, 0.0, 3.6):                                                                        # the balcony's tall windows
    K.window(x, QY0 + 0.8, F1 + 0.8, 1.3, 2.8, 0.0, -1.0, shape='round', frame='white2', glass='glass', sill=False, hood='cornice', bars=False, depth=0.25)
K.parapet([(QX0 - 0.1, QY0 + 0.35), (QX1 + 0.1, QY0 + 0.35)], F1 + 0.1, closed=False, h=1.0, spacing=0.4, role='white')   # the balcony's balustrade
for x in (QX0 + 0.2, -2.0, 2.0, QX1 - 0.2):                                                       # the porch's pale blue columns
    lathe(f'porchCol{x:.0f}', M['muBlue'], [(0.32 * S, 0.0), (0.27 * S, (F1 - 1.3) * S), (0.0, (F1 - 1.3) * S)], PL.p(x, QY0 + 0.9, 0.7), segs=16)
    K.box('white2', x - 0.55, QY0 + 0.35, x + 0.55, QY0 + 1.45, -0.2, 0.75)
    K.box('white2', x - 0.5, QY0 + 0.4, x + 0.5, QY0 + 1.4, F1 - 0.75, F1 - 0.55)
K.box('white2', QX0 - 0.4, QY0 - 0.5, QX1 + 0.4, PY0, -0.2, 0.7)                                   # the porch's floor and its steps
for j in range(3):
    K.box('white2', -2.2, QY0 - 0.5 - (j + 1) * 0.45, 2.2, QY0 - 0.5 - j * 0.45, -0.2, 0.7 - (j + 1) * 0.2)
K.opening('door', 0.0, PY0, 0.7, 2.0, 3.0, 0.0, -1.0, 'round', 0.25)                              # the front door under the porch
K.relief('white2', 0.0, PY0, 0.0, -1.0, -0.2, 0.3, [(u, 0.7 + v) for u, v in Kit.arch_band(2.8, 3.4, 2.0, 3.0, 'round')])
for x in (-4.0, 4.0):
    K.window(x, PY0, 1.2, 1.2, 2.9, 0.0, -1.0, shape='round', frame='white2', glass='glass', sill=True, hood=None, bars=False, depth=0.25)
for x, y in ((PX0 + 3.0, PY0 + 4.0), (PX1 - 3.0, PY1 - 4.0)):                                      # chimneys on the roof
    K.chimney(x, y, F2 + 1.5, 4.0, w=0.8, role='white', cap='white2')

# ------------------------------------------------------------------ the garden wall and its gateway
WX0, WY0, WX1, WY1 = -19.5, -17.5, 19.5, 17.0
WOUT = rect(WX0, WY0, WX1, WY1)
GX, GW = 0.0, 3.4
for (ax, ay, bx, by) in ((WX0, WY0, GX - GW / 2, WY0 + 0.5), (GX + GW / 2, WY0, WX1, WY0 + 0.5), (WX1 - 0.5, WY0, WX1, WY1), (WX0, WY1 - 0.5, WX1, WY1),
                         (WX0, WY0, WX0 + 0.5, WY1)):
    K.box('white', ax, ay, bx, by, -0.2, 2.4)
    K.box('white2', ax - 0.12, ay - 0.12, bx + 0.12, by + 0.12, 2.4, 2.65)
for (ax, ay, bx, by) in ((WX0, WY0, WX1, WY0), (WX1, WY0, WX1, WY1), (WX1, WY1, WX0, WY1), (WX0, WY1, WX0, WY0)):   # its pillars
    length = math.hypot(bx - ax, by - ay)
    n = int(length / 4.0)
    for j in range(n):                                                                            # each corner once, from the edge it starts
        x, y = ax + (bx - ax) * j / n, ay + (by - ay) * j / n
        if abs(y - WY0) < 0.1 and abs(x - GX) < GW / 2 + 0.6:
            continue
        x = min(max(x, WX0 + 0.25), WX1 - 0.25)
        y = min(max(y, WY0 + 0.25), WY1 - 0.25)
        K.box('white2', x - 0.45, y - 0.45, x + 0.45, y + 0.45, -0.2, 3.0)
        K.box('white', x - 0.55, y - 0.55, x + 0.55, y + 0.55, 3.0, 3.2)
        K.blob('white', x, y, 3.45, 0.32, 1.1)
for side in (-1, 1):                                                                              # the gateway's piers, arch and crest
    x = GX + side * (GW / 2 + 0.55)
    K.box('white', x - 0.6, WY0 - 0.3, x + 0.6, WY0 + 0.8, -0.2, 4.6)
    K.box('white2', x - 0.75, WY0 - 0.45, x + 0.75, WY0 + 0.95, 4.6, 4.9)
    lathe(f'gateUrn{side}', M['muWhite2'], [(0.35 * S, 0.0), (0.45 * S, 0.4 * S), (0.2 * S, 0.8 * S), (0.0, 1.0 * S)], PL.p(x, WY0 + 0.25, 4.9), segs=16)
K.relief('white2', GX, WY0 - 0.3, 0.0, -1.0, -0.2, 0.4, [(u, 0.0 + v) for u, v in Kit.arch_band(GW + 0.2, 4.2, GW, 3.9, 'round')])
K.relief('white', GX, WY0 - 0.3, 0.0, -1.0, -0.2, 0.3, [(-GW / 2 - 0.1, 3.9), (GW / 2 + 0.1, 3.9), (GW / 2 + 0.1, 4.6), (0.8, 4.6), (0.0, 5.6), (-0.8, 4.6),
                                                       (-GW / 2 - 0.1, 4.6)])
K.relief('blue', GX, WY0 - 0.3, 0.0, -1.0, -0.1, 0.36, [(-0.5, 4.1), (0.5, 4.1), (0.5, 4.45), (-0.5, 4.45)])
for j in range(9):                                                                                # the iron gate's bars
    u = -GW / 2 + 0.2 + (GW - 0.4) * j / 8
    K.box('gate', GX + u - 0.04, WY0 + 0.15, GX + u + 0.04, WY0 + 0.23, 0.0, 2.8 + 0.6 * math.sin(math.pi * j / 8))
K.box('gate', GX - GW / 2, WY0 + 0.15, GX + GW / 2, WY0 + 0.23, 2.2, 2.3)
K.box('gate', GX - GW / 2, WY0 + 0.15, GX + GW / 2, WY0 + 0.23, 0.35, 0.45)

# ------------------------------------------------------------------ the garden: lawn, coral paths, palms, shrubs; the street, people
slab('lawn', M['muLawn'], [PL.xy(x, y) for x, y in rect(WX0 + 0.5, WY0 + 0.5, WX1 - 0.5, WY1 - 0.5)], G - 0.003, G + 0.0006, margin=0.006,
     ground=False)
for poly in (rect(GX - 1.5, WY0 + 0.4, GX + 1.5, QY0 - 1.8), rect(PX0 - 2.2, PY0 - 2.6, PX1 + 2.2, PY1 + 2.2)):
    slab(f'coral{poly[0][0]:.0f}', M['muCoral'], [PL.xy(x, y) for x, y in poly], G - 0.002, G + 0.0012, margin=0.006, ground=False)
for k, (x, y, h) in enumerate(((-16.5, -14.5, 9.5), (16.0, -14.0, 10.5), (-17.0, 3.0, 11.0), (16.5, 8.0, 10.0), (-8.5, 14.5, 9.0), (9.0, 15.0, 10.5))):
    K.palm(x, y, h, name=f'palm{k}')
for k in range(26):                                                                               # flowering shrubs along the paths and wall
    x, y = rng.uniform(WX0 + 1.5, WX1 - 1.5), rng.uniform(WY0 + 1.5, -9.0)
    if abs(x - GX) < 2.6 or (PX0 - 3.0 < x < PX1 + 3.0 and y > PY0 - 3.0):
        continue
    K.blob('shrub', x, y, 0.4, rng.uniform(0.6, 0.9), 0.8)
    if k % 2:
        K.blob('flower', x + 0.2, y - 0.2, 1.0, 0.32, 0.8)
K.people([(rng.uniform(-6.0, 6.0), rng.uniform(-25.0, -19.5)) for _ in range(4)] + [(rng.uniform(-1.0, 1.0), rng.uniform(-15.0, -11.0)) for _ in range(2)],
         PL.people_scale(), seed=1919)

K.build({'white': M['muWhite'], 'white2': M['muWhite2'], 'roof': M['muRoof'], 'glass': M['window'], 'shutter': M['muShutter'], 'blue': M['muBlue'],
         'door': M['door'], 'gate': M['muGate'], 'palm': M['muPalm'], 'shrub': M['muShrub'], 'flower': M['muFlower']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('muliaage-palace')
