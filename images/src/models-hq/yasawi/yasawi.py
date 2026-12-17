# The Mausoleum of Khoja Ahmed Yasawi at Turkestan in the high-quality look (hq.py, parts.py), laid out in
# metres: Timur's great unfinished shrine of 1389 to 1405. Its entrance portal, 37 metres high, left in
# bare brick, the deep pointed iwan between its piers, the rows of scaffolding beams still sticking out of
# its face, the round towers at its corners; behind it the low brick dome of the great hall, and at the
# back the ribbed turquoise dome over the saint's tomb on its tall tiled drum; the long side walls tiled in
# patterns of glazed and plain brick, two storeys of tiled niches in them, the round towers at the back
# corners, the little domes over the side rooms; the paved square, a few elms, people.
# Run: blender -b --factory-startup -P yasawi.py -- yasawi-1024.png 1024 yasawi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='paving')
rng = random.Random(1405)
PL = Plan(0.033, origin=(0.0, 0.0))
S = PL.S
M['ysBrick'] = cavity(banded(material('ysBrick', '#cfaa78', 0.86, vary='#c19c6b', vary_scale=24, bump=0.22, bump_scale=260), 'Z', 1.0 / (0.12 * S), 0.2), 0.03, 0.45)
M['ysRaw'] = cavity(banded(material('ysRaw', '#c49c68', 0.9, vary='#b38b5a', vary_scale=18, bump=0.35, bump_scale=200), 'Z', 1.0 / (0.12 * S), 0.28), 0.03, 0.4)
M['ysBannai'] = chequer('ysBannai', '#2a6fb0', '#c9a372', scale=1.0 / (0.7 * S), rough=0.45)
M['ysBannai2'] = chequer('ysBannai2', '#2aa3b6', '#c9a372', scale=1.0 / (0.5 * S), rough=0.45)
M['ysTile'] = mosaic('ysTile', [(5, '#2b56a3'), (4, '#2aa3b6'), (0.6, '#f0ead8'), (0.5, '#e4b54a')], scale=1.0 / (0.3 * S), mortar='#24467f', rough=0.3)
M['ysDome'] = mosaic('ysDome', [(6, '#2aa3b6'), (3, '#35b4c2'), (3, '#2290a2')], scale=1.0 / (0.5 * S), mortar='#1f8796', rough=0.3)
M['ysRib'] = material('ysRib', '#2491a4', 0.3, coat=0.4)
M['ysRecess'] = material('ysRecess', '#7d5f42', 0.9)
M['ysRawRecess'] = cavity(material('ysRawRecess', '#a9845a', 0.9, vary='#9c7850', vary_scale=18, bump=0.3, bump_scale=200), 0.03, 0.4)
M['ysTop'] = material('ysTop', '#c2a47c', 0.9, vary='#b5976f', vary_scale=20, bump=0.15, bump_scale=300)
M['ysSquare'] = masonry('ysSquare', '#ddd2bc', '#c0b39a', scale=1.0 / (1.2 * S), vary='#d2c6ae')
M['ysElm'] = material('ysElm', '#5d8f3a', 0.8, vary='#4f7f31', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['ysSquare']
BEFORE = set(bpy.data.objects)
K = Kit(PL)

X0, X1, PY0, PY1, Y1 = -23.0, 23.0, -33.0, -26.0, 33.0
WH, PH = 20.0, 37.5                                   # the walls' and the portal's heights
IW, IH = 18.0, 29.0                                   # the iwan's arch


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def niche(x, y, nx, ny, z, w, h, panel='bannai2'):
    """An arched niche framed in tiles, a patterned panel in its back and a little window."""
    K.opening('recess', x, y, z, w, h, nx, ny, 'pointed', 0.12)
    K.opening(panel, x, y, z + 0.3, w - 0.8, h * 0.55, nx, ny, 'rect', 0.2)
    K.relief('tile', x, y, nx, ny, -0.1, 0.35, [(u, z + v) for u, v in Kit.arch_band(w + 0.9, h + 0.45, w, h, 'pointed')])


def tower(x, y, r, h, mat, cap=True, name='tower'):
    """A round corner tower, tiled bands round it; truncated where it was never finished, else capped."""
    lathe(name, mat, [(r * S, 0.0), (r * 0.93 * S, h * S), (0.0, h * S)], PL.p(x, y, -0.2), segs=32)
    for zz in (h * 0.35, h * 0.7):
        lathe(f'{name}Band{zz:.0f}', M['ysTile'], [(r * 0.97 * S, 0.0), (r * 0.97 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(x, y, zz), segs=32)
    if cap:
        lathe(f'{name}Cap', M['ysTile'], [(r * 0.98 * S, 0.0), (r * 1.1 * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(x, y, h - 0.2), segs=32)


# ------------------------------------------------------------------ the body: its side walls tiled in patterns
K.box('brick', X0, PY1, X1, Y1, -0.2, WH)
K.plinth('brick', rect(X0, PY1, X1, Y1), h=1.2, out=0.4)
K.cornice('tile', rect(X0, PY1, X1, Y1), WH, out=0.5, h=0.8)
K.band('brick', rect(X0, PY1, X1, Y1), WH, WH + 1.0, -0.6)
slab('roof', M['ysTop'], [PL.xy(x, y) for x, y in rect(X0 + 0.2, PY1 + 0.2, X1 - 0.2, Y1 - 0.2)], PL.p(0, 0, WH - 0.02).z, PL.p(0, 0, WH + 0.12).z,
     margin=0.004, ground=False)
for x, nx in ((X0, -1.0), (X1, 1.0)):                                                              # two storeys of tiled niches on each long side
    K.relief('bannai', x, (PY1 + Y1) / 2, nx, 0.0, -0.1, 0.12, [(-(Y1 - PY1) / 2 + 1.5, WH - 5.6), ((Y1 - PY1) / 2 - 1.5, WH - 5.6), ((Y1 - PY1) / 2 - 1.5, WH - 1.2),
                                                                   (-(Y1 - PY1) / 2 + 1.5, WH - 1.2)])
    for k in range(8):
        y = PY1 + 4.2 + k * (Y1 - PY1 - 8.4) / 7
        niche(x, y, nx, 0.0, 1.2, 4.0, 6.0)
        niche(x, y, nx, 0.0, 7.8, 4.0, 5.4, panel='bannai')
K.relief('bannai', 0.0, Y1, 0.0, 1.0, -0.1, 0.12, [(-X1 + 1.5, 2.0), (X1 - 1.5, 2.0), (X1 - 1.5, WH - 1.5), (-X1 + 1.5, WH - 1.5)])
for x in (-14.0, -7.0, 0.0, 7.0, 14.0):
    niche(x, Y1, 0.0, 1.0, 1.2, 4.0, 6.0)
tower(X0, Y1, 3.2, WH + 6.0, M['ysBannai2'], name='towerBL')
tower(X1, Y1, 3.2, WH + 6.0, M['ysBannai2'], name='towerBR')

# ------------------------------------------------------------------ the unfinished entrance portal
for x0, x1 in ((X0, -IW / 2), (IW / 2, X1)):                                                       # its piers
    K.box('raw', x0, PY0, x1, PY1 + 0.2, -0.2, PH)
arch = [(u, v) for u, v in reversed(window_outline(IW, IH, 'pointed')[2:])]
K.relief('raw', 0.0, PY0 + 4.0, 0.0, -1.0, -0.1, 4.0, arch + [(IW / 2, PH), (-IW / 2, PH)])          # the spandrel over the arch
K.relief('raw', 0.0, PY0, 0.0, -1.0, -0.1, 0.35, [(u, v) for u, v in Kit.arch_band(IW + 1.4, IH + 0.6, IW, IH, 'pointed')])
K.band('raw', rect(X0, PY0, X1, PY1), PH - 0.6, PH, 0.3)
for side in (-1, 1):                                                                               # the iwan's side walls: niches in two storeys
    for z, h in ((0.0, 9.0), (10.5, 8.0), (19.5, 6.0)):
        K.opening('recess', side * IW / 2, (PY0 + PY1) / 2 + 0.6, z, 3.4, h, -side, 0.0, 'pointed', 0.12)
K.opening('door', 0.0, PY1 + 0.25, 0.0, 4.4, 7.6, 0.0, -1.0, 'pointed', 0.3)                       # the back of the iwan, its door and windows
K.relief('tile', 0.0, PY1 + 0.25, 0.0, -1.0, -0.1, 0.35, [(u, v) for u, v in Kit.arch_band(5.6, 8.2, 4.4, 7.6, 'pointed')])
for u in (-5.5, 5.5):
    K.opening('dark', u, PY1 + 0.25, 2.0, 1.8, 4.5, 0.0, -1.0, 'pointed', 0.3)
for u in (-4.5, 0.0, 4.5):
    K.opening('dark', u, PY1 + 0.25, 11.0, 2.0, 5.0, 0.0, -1.0, 'pointed', 0.3)
K.opening('recess', 0.0, PY1 + 0.25, 17.0, 12.0, 9.0, 0.0, -1.0, 'pointed', 0.12)
for side in (-1, 1):                                                                               # the piers' shallow niches, left in bare brick
    for u in (IW / 2 + 3.6, IW / 2 + 9.0):
        for z, h in ((1.0, 7.5), (10.0, 7.0)):
            K.opening('rawRecess', side * u, PY0, z, 3.6, h, 0.0, -1.0, 'pointed', 0.3)
            K.relief('raw', side * u, PY0, 0.0, -1.0, -0.1, 0.4, [(uu, z + vv) for uu, vv in Kit.arch_band(4.4, h + 0.4, 3.6, h, 'pointed')])
for k in range(6):                                                                                 # the scaffolding beams left in its face
    zz = 6.0 + k * 5.2
    for j in range(6):
        u = -X1 + 2.5 + j * (X1 - IW / 2 - 4.0) / 5
        for side in (-1, 1):
            K.box('beam', side * u - 0.14, PY0 - 1.3, side * u + 0.14, PY0 + 0.2, zz - 0.14, zz + 0.14)
    for j in range(4):
        u = -IW / 2 + 2.5 + j * (IW - 5.0) / 3
        if zz > IH + 1.0:
            K.box('beam', u - 0.14, PY0 - 1.3, u + 0.14, PY0 + 0.2, zz - 0.14, zz + 0.14)
tower(X0, PY0, 3.6, PH + 1.0, M['ysRaw'], cap=False, name='towerFL')                                 # the front towers, never finished
tower(X1, PY0, 3.6, PH + 1.0, M['ysRaw'], cap=False, name='towerFR')

# ------------------------------------------------------------------ the domes: the great hall's, the tomb's ribbed turquoise one, the side rooms'
lathe('hallDrum', M['ysBrick'], [(11.6 * S, 0.0), (11.6 * S, 4.5 * S), (0.0, 4.5 * S)], PL.p(0.0, -13.0, WH - 0.1), segs=64)
lathe('hallDome', M['ysRaw'], [(11.2 * math.cos(t * math.pi / 2) ** 0.8 * S, 8.5 * math.sin(t * math.pi / 2) * S) for t in [k / 16 for k in range(17)]],
      PL.p(0.0, -13.0, WH + 4.4), segs=64, smooth=True)
TX, TY = 0.0, 19.0
lathe('tombDrum', M['ysBannai'], [(7.6 * S, 0.0), (7.6 * S, 10.5 * S), (0.0, 10.5 * S)], PL.p(TX, TY, WH - 0.1), segs=64)
for zz, hh in ((WH + 0.4, 1.2), (WH + 7.6, 2.2)):
    lathe(f'tombBand{zz:.0f}', M['ysTile'], [(7.85 * S, 0.0), (7.85 * S, hh * S), (0.0, hh * S)], PL.p(TX, TY, zz), segs=64)
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    if k % 2:
        K.opening('dark', TX + 7.6 * math.cos(a), TY + 7.6 * math.sin(a), WH + 3.0, 0.8, 3.0, math.cos(a), math.sin(a), 'pointed', 0.3)
NR = 28                                                                                            # the ribbed (gored) dome
RR, RISE, DZ = 7.9, 10.5, WH + 10.3
prof = [(RR * math.cos(t * math.pi / 2) ** 0.75, RISE * math.sin(t * math.pi / 2)) for t in [k / 18 for k in range(19)]]
lathe('tombDome', M['ysDome'], [(r * S, z * S) for r, z in prof], PL.p(TX, TY, DZ), segs=NR * 4, smooth=True)
for k in range(NR):
    a = 2 * math.pi * k / NR
    tube(f'tombRib{k}', M['ysRib'], [PL.p(TX + (r + 0.25) * math.cos(a), TY + (r + 0.25) * math.sin(a), DZ + z) for r, z in prof[:-2]], 0.32 * S)
K.spire(TX, TY, DZ + RISE - 0.3, 0.3, 2.4, M['gold'], sides=8, finial='ball', finial_mat=M['gold'], name='tombFinial')
for x in (-14.5, 14.5):
    for y in (-12.0, 6.0, 22.0):
        K.box('brick', x - 3.4, y - 3.4, x + 3.4, y + 3.4, WH - 0.2, WH + 1.6)
        K.cornice('tile', rect(x - 3.4, y - 3.4, x + 3.4, y + 3.4), WH + 1.6, out=0.25, h=0.4)
        K.dome(x, y, WH + 1.55, 3.0, 2.6, M['ysTop'], name=f'smallDome{x:.0f}{y:.0f}')

# ------------------------------------------------------------------ the square, elms and people
for x, y in ((-36.0, -6.0), (-34.0, 12.0), (34.0, -8.0), (33.0, 10.0), (-28.0, 30.0)):
    if PL.r(x, y) + 3.5 < PL.reach - 0.3:
        tree(f'elm{x:.0f}{y:.0f}', *PL.xy(x, y), h=9.0 * S, r=3.4 * S, mat='ysElm')
K.people([(rng.uniform(-6.0, 6.0), rng.uniform(-44.0, -34.0)) for _ in range(7)] + [(rng.uniform(-30.0, -26.0), rng.uniform(-20.0, 10.0)) for _ in range(4)],
         PL.people_scale(), seed=1405)

K.build({'brick': M['ysBrick'], 'raw': M['ysRaw'], 'bannai': M['ysBannai'], 'bannai2': M['ysBannai2'], 'tile': M['ysTile'], 'recess': M['ysRecess'],
         'dark': M['shadow'], 'door': M['door'], 'beam': M['wood'], 'rawRecess': M['ysRawRecess']})

TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('yasawi')
