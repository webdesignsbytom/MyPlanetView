# The Palazzina di caccia of Stupinigi, near Turin, Italy, in the high-quality look (hq.py, parts.py), laid
# out in metres: Filippo Juvarra's hunting lodge for the House of Savoy, begun in 1729. The oval great hall
# at its heart, its two tiers of tall windows between pilasters, the attic over it and its curved, stepped
# lead roof; the four wings running out from it on the diagonals like a St Andrew's cross, ochre with
# their white pilasters, windows and cornices under roofs of red tiles, their end fronts; the low wings
# reaching forward round the gravelled court of honour; the lawns, the park's trees and people. The
# bronze stag on the roof's top is left out (the set's statues come only from scans), and the low wings
# round the court are drawn far shorter than they are.
# Run: blender -b --factory-startup -P stupinigi.py -- stupinigi-1024.png 1024 stupinigi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup()
rng = random.Random(1729)
PL = Plan(0.057, origin=(0.0, 0.0))
S = PL.S
G = 0.018
M['stLawn'] = material('stLawn', '#86ad56', 0.9, vary='#78a04a', vary_scale=6, bump=0.25, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['stLawn']   # hq.py paints the rim as the ground meeting it
M['stWall'] = cavity(material('stWall', '#e2c28a', 0.85, vary='#d8b67c', vary_scale=10, bump=0.15, bump_scale=200), 0.02, 0.5)
M['stTrim'] = cavity(material('stTrim', '#f2ece0', 0.75, vary='#e8e0d0', vary_scale=12, bump=0.1, bump_scale=200), 0.015, 0.5)
M['stTile'] = cavity(banded(material('stTile', '#a65e40', 0.75, vary='#934f35', vary_scale=8), 'X', 4.5, 0.4), 0.02, 0.5)
M['stTileY'] = cavity(banded(material('stTileY', '#a65e40', 0.75, vary='#934f35', vary_scale=8), 'Y', 4.5, 0.4), 0.02, 0.5)
M['stLead'] = cavity(banded(material('stLead', '#7c8586', 0.55, vary='#6d7678', vary_scale=8, metallic=0.3), 'Z', 9.0, 0.25), 0.02, 0.5)
M['stGlass'] = material('stGlass', '#34475a', 0.15, vary='#405673', vary_scale=8, coat=0.5)
M['stDoor'] = wood_material('stDoor', '#6a4a2c', '#4a321d')
M['stGravel'] = material('stGravel', '#d8cbb0', 0.95, vary='#cbbd9f', vary_scale=40, bump=0.5, bump_scale=500)
M['stTree'] = material('stTree', '#4f7a36', 0.85, vary='#426c2c', vary_scale=14, bump=0.4, bump_scale=90)
M['stHedge'] = material('stHedge', '#557f39', 0.85, vary='#4a7231', vary_scale=14, bump=0.4, bump_scale=200)
MATS = {'wall': M['stWall'], 'trim': M['stTrim'], 'tile': M['stTile'], 'tileY': M['stTileY'], 'lead': M['stLead'], 'glass': M['stGlass'], 'door': M['stDoor']}
BEFORE = set(bpy.data.objects)
CX, CY = 0.0, 3.0                       # the great hall's middle
RX, RY, ZH = 9.0, 7.0, 15.5             # its oval's half-axes and its walls' height

# ------------------------------------------------------------------ the gravelled court of honour, the paths
COURT = [(-10.0, -26.0), (10.0, -26.0), (13.5, -11.0), (6.0, -4.0), (-6.0, -4.0), (-13.5, -11.0)]
slab('court', M['stGravel'], [PL.xy(x, y) for x, y in COURT], G - 0.002, G + 0.0012, margin=0.006)


def wing(angle, length, name, end_door=True, h=11.5, half=3.6, start=6.5):
    """A wing running out from the hall at `angle`: drawn along +x with its own Kit, then turned into
    place about the hall's middle. Its walls with their pilasters, two rows of windows on each long side,
    the cornice, the roof of tiles hipped at its end, the end front with its doorway and pediment."""
    before = set(bpy.data.objects)
    Kw = Kit(PL)
    x0, x1 = CX + start, CX + start + length
    y0, y1 = CY - half, CY + half
    Kw.box('wall', x0, y0, x1, y1, -0.2, h)
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    Kw.plinth('trim', out, h=0.6, out=0.15)
    Kw.cornice('trim', out, h + 0.05, out=0.55, h=0.8)
    Kw.string_course('trim', out, 5.6, out=0.15, h=0.3)
    Kw.hip('tile', x0 - 2.0, y0, x1, y1, h, 3.4, over=0.55)
    n = max(3, int(length / 3.2))
    for side, ys in ((-1, y0), (1, y1)):
        xa, xb = (x0, x1) if side < 0 else (x1, x0)
        Kw.pilasters(xa + side * -0.0, ys, xb, ys, n, -0.2, h - 0.7, w=0.7, out=0.2, role='trim', capitals=False)
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            Kw.window(x, ys, 1.6, 1.4, 2.7, 0.0, float(side), shape='rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=False)
            Kw.window(x, ys, 7.0, 1.3, 2.4, 0.0, float(side), shape='rect', frame='trim', glass='glass', sill=True, bars=False)
    # the end front
    Kw.pilasters(x1, y0, x1, y1, 2, -0.2, h - 0.7, w=0.8, out=0.25, role='trim', capitals=False)
    if end_door:
        Kw.opening('door', x1, CY, 0.0, 1.8, 3.4, 1.0, 0.0, 'round', 0.4)
        Kw.relief('trim', x1, CY, 1.0, 0.0, 0.0, 0.25, [(-1.6, 3.6), (1.6, 3.6), (0.0, 4.6)])
    for u in (-2.0, 2.0):
        Kw.window(x1, CY + u, 7.0, 1.2, 2.4, 1.0, 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
    for u in (-1.8, 0.0, 1.8):
        Kw.dormer(x0 + length * 0.55 + u * 2.4, y0 - 0.2, h + 0.9, 1.0, 1.2, 0.0, -1.0, wall='trim', roof='tile', glass='glass', out=1.0)
    Kw.build(MATS, name=name)
    R = Matrix.Translation(PL.p(CX, CY, 0.0)) @ Matrix.Rotation(angle, 4, 'Z') @ Matrix.Translation(-PL.p(CX, CY, 0.0))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = R @ ob.matrix_world


# the four wings on the diagonals: the two toward the front longer, as they lead on to the court's wings
wing(math.radians(-45.0), 13.5, 'wingFR')
wing(math.radians(-135.0), 13.5, 'wingFL')
wing(math.radians(45.0), 10.5, 'wingBR', end_door=False)
wing(math.radians(135.0), 10.5, 'wingBL', end_door=False)

K = Kit(PL)
# ------------------------------------------------------------------ the low wings reaching forward round the court
for sx in (-1, 1):
    ex, ey = CX + sx * (6.5 + 13.5) * math.cos(math.radians(45)), CY - (6.5 + 13.5) * math.sin(math.radians(45))
    xa, xb = sorted((ex - sx * 3.0, ex + sx * 3.0))
    K.box('wall', xa, ey - 7.5, xb, ey + 1.0, -0.2, 7.0)
    K.cornice('trim', [(xa, ey - 7.5), (xb, ey - 7.5), (xb, ey + 1.0), (xa, ey + 1.0)], 7.05, out=0.45, h=0.6)
    K.hip('tileY', xa, ey - 7.5, xb, ey + 0.4, 7.0, 2.6, over=0.45)
    K.opening('door', ex, ey - 7.5, 0.0, 1.6, 3.0, 0.0, -1.0, 'round', 0.4)
    for y in (ey - 5.4, ey - 2.4):
        K.window(ex - sx * 3.0, y, 1.6, 1.2, 2.2, float(-sx), 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
        K.window(ex - sx * 3.0, y, 4.6, 1.0, 1.4, float(-sx), 0.0, shape='rect', frame='trim', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the great hall: the oval, its windows and pilasters, the attic, the stepped roof
lathe('hall', M['stWall'], [(RX * S, -0.2 * S), (RX * S, ZH * S), (0.0, ZH * S)], PL.p(CX, CY, 0.0), segs=64, sy=RY / RX)
lathe('hallPlinth', M['stTrim'], [((RX + 0.25) * S, -0.2 * S), ((RX + 0.25) * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(CX, CY, 0.0), segs=64, sy=(RY + 0.25) / (RX + 0.25))
lathe('hallCourse', M['stTrim'], [((RX + 0.18) * S, 0.0), ((RX + 0.18) * S, 0.35 * S), (0.0, 0.35 * S)], PL.p(CX, CY, 7.4), segs=64, sy=(RY + 0.18) / (RX + 0.18))
lathe('hallCornice', M['stTrim'], [((RX + 0.15) * S, 0.0), ((RX + 0.45) * S, 0.4 * S), ((RX + 0.7) * S, 0.85 * S), (0.0, 0.85 * S)], PL.p(CX, CY, ZH - 0.05), segs=64,
      sy=(RY + 0.7) / (RX + 0.7))
NB = 16
for k in range(NB):                                                             # its bays round the oval, but where the wings meet it
    a = 2 * math.pi * (k + 0.5) / NB
    if min(abs(math.atan2(math.sin(a - w), math.cos(a - w))) for w in (math.radians(d) for d in (45, 135, -45, -135))) < 0.3:
        continue
    px, py = CX + RX * math.cos(a), CY + RY * math.sin(a)
    nx, ny = math.cos(a) / RX, math.sin(a) / RY
    ln = math.hypot(nx, ny)
    nx, ny = nx / ln, ny / ln
    K.window(px, py, 1.8, 1.5, 4.2, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(px, py, 9.2, 1.4, 4.0, nx, ny, shape='round', frame='trim', glass='glass', sill=True, hood='cornice', bars=False)
    for da in (-math.pi / NB, math.pi / NB):
        qx, qy = CX + RX * math.cos(a + da), CY + RY * math.sin(a + da)
        mx, my = math.cos(a + da) / RX, math.sin(a + da) / RY
        lm = math.hypot(mx, my)
        K.relief('trim', qx, qy, mx / lm, my / lm, -0.2, 0.28, [(-0.4, 0.6), (0.4, 0.6), (0.4, ZH - 0.1), (-0.4, ZH - 0.1)])
K.opening('door', CX, CY - RY, 0.0, 2.4, 4.4, 0.0, -1.0, 'round', 0.5)            # the hall's door on the court
K.relief('trim', CX, CY - RY, 0.0, -1.0, -0.2, 0.4, [(-2.4, 4.6), (2.4, 4.6), (2.4, 5.2), (0.0, 6.2), (-2.4, 5.2)])
K.balcony(CX, CY - RY, 7.4, 4.8, 0.0, -1.0, depth=1.2, slab='trim', rail='trim')
# the attic over the hall, its oculi, and the stepped roof of lead
ARX, ARY, ZA = 6.6, 5.0, ZH + 3.6
lathe('attic', M['stWall'], [(ARX * S, 0.0), (ARX * S, (ZA - ZH) * S), (0.0, (ZA - ZH) * S)], PL.p(CX, CY, ZH + 0.7), segs=64, sy=ARY / ARX)
lathe('roofSkirt', M['stLead'], [((RX + 0.55) * S, 0.0), ((ARX + 0.3) * S, 1.2 * S), (ARX * S, 1.25 * S)], PL.p(CX, CY, ZH + 0.78), segs=64, sy=(RY + 0.55) / (RX + 0.55))
lathe('atticCornice', M['stTrim'], [((ARX + 0.1) * S, 0.0), ((ARX + 0.5) * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(CX, CY, ZA + 0.65), segs=64, sy=(ARY + 0.5) / (ARX + 0.5))
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    px, py = CX + ARX * math.cos(a), CY + ARY * math.sin(a)
    nx, ny = math.cos(a) / ARX, math.sin(a) / ARY
    ln = math.hypot(nx, ny)
    K.window(px, py, ZH + 1.9, 1.1, 1.3, nx / ln, ny / ln, shape='round', frame='trim', glass='glass', sill=False, bars=False)
ZR = ZA + 1.25
lathe('dome', M['stLead'], [((ARX + 0.4) * S, 0.0), ((ARX - 0.4) * S, 1.6 * S), ((ARX - 1.8) * S, 3.2 * S), ((ARX - 3.0) * S, 3.9 * S), (2.6 * S, 4.1 * S), (0.0, 4.1 * S)],
      PL.p(CX, CY, ZR), segs=64, smooth=True, sy=(ARY + 0.4) / (ARX + 0.4))
lathe('lanternStage', M['stTrim'], [(2.5 * S, 0.0), (2.5 * S, 1.8 * S), (2.75 * S, 1.9 * S), (2.75 * S, 2.25 * S), (0.0, 2.25 * S)], PL.p(CX, CY, ZR + 4.05),
      segs=48, sy=0.8)
lathe('lanternRoof', M['stLead'], [(2.7 * S, 0.0), (2.0 * S, 0.9 * S), (0.9 * S, 1.6 * S), (0.0, 1.75 * S)], PL.p(CX, CY, ZR + 6.25), segs=48, smooth=True, sy=0.8)
lathe('statueBase', M['stTrim'], [(0.6 * S, 0.0), (0.5 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(CX, CY, ZR + 7.95), segs=16)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.opening('glass', CX + 2.5 * math.cos(a), CY + 2.0 * math.sin(a), ZR + 4.4, 0.7, 1.1, math.cos(a), math.sin(a) * 1.25, 'round', 0.3)

# ------------------------------------------------------------------ the park: hedges along the court, trees behind, people
HEDGE = []
for sx in (-1, 1):
    for k in range(10):
        y = -24.0 + 1.6 * k
        x = sx * (9.5 + 3.5 * (y + 26.0) / 15.0)
        if PL.r(x, y) < PL.reach - 1.2:
            HEDGE.append((PL.p(x, y, 0.5).to_tuple(), 0.85 * S, 0.8))
blob_cloud('hedge', M['stHedge'], HEDGE, subdivisions=2)
for k, (x, y) in enumerate(((-17.0, 15.0), (-9.0, 21.0), (7.5, 20.0), (17.0, 15.0), (0.0, 23.0), (-21.0, 4.0), (21.0, 4.5))):
    if PL.r(x, y) < PL.reach - 3.2:
        tube(f'trunk{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.2, y, 4.5), PL.p(x, y, 6.5)], 0.34 * S)
        blob_cloud(f'crown{k}', M['stTree'], [(PL.p(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), 7.4 + rng.uniform(-0.8, 1.0)).to_tuple(),
                                               rng.uniform(1.2, 1.7) * S, 0.8) for _ in range(10)], subdivisions=2)
K.people([(rng.uniform(-6.0, 6.0), rng.uniform(-20.0, -6.0)) for _ in range(9)], PL.people_scale(), seed=1729)

K.build(MATS)

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('stupinigi')
