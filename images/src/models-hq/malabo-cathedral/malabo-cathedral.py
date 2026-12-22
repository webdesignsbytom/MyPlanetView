# Santa Isabel Cathedral, Malabo, Equatorial Guinea, in the high-quality look (hq.py, parts.py), laid out in
# metres: the neo-Gothic cathedral Luis Segarra built between 1897 and 1916, its walls apricot, its
# dressings pale stone. The front between its two forty-metre towers: three pointed portals in their orders,
# the middle one under a crocketed gable, the rose window over it, the arcaded gallery and the gable with
# its pinnacles and cross; the towers' stepped buttresses, string courses, their pointed windows and
# louvred belfries, the pinnacles at their corners and their octagonal spires with crockets and crosses;
# the nave's clerestory over the three-aisled body, the aisles' windows between stepped buttresses,
# pinnacles on them, the slate roofs and the polygonal apse; the Plaza de España paved round it, a few
# royal palms at its back and people.
# Run: blender -b --factory-startup -P malabo-cathedral.py -- malabo-cathedral-1024.png 1024 malabo-cathedral.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1916)
PL = Plan(0.05, origin=(0.0, -2.0))
S = PL.S
M['mbWall'] = cavity(ashlar('mbWall', '#f1ad7a', '#e8a372', '#eda875', 1.6, 0.8, S, rough=0.8), 0.03, 0.5)
M['mbTrim'] = cavity(material('mbTrim', '#f2ece0', 0.6, vary='#e6dfd0', vary_scale=14, bump=0.08, bump_scale=200), 0.025, 0.5)
M['mbSpire'] = cavity(banded(material('mbSpire', '#efe6d6', 0.6, vary='#e2d8c6', vary_scale=12, bump=0.06), 'Z', 120.0, strength=0.25), 0.03, 0.55)
M['mbGlass'] = material('mbGlass', '#34485a', 0.15, vary='#43597a', vary_scale=8, coat=0.5)
M['mbRoofX'] = banded(material('mbRoofX', '#5b616b', 0.55, vary='#50565f', vary_scale=14, bump=0.1, bump_scale=200), 'X', 260.0, strength=0.35)
M['mbRoofY'] = banded(material('mbRoofY', '#5b616b', 0.55, vary='#50565f', vary_scale=14, bump=0.1, bump_scale=200), 'Y', 260.0, strength=0.35)
M['mbRoofZ'] = banded(material('mbRoofZ', '#5b616b', 0.55, vary='#50565f', vary_scale=14, bump=0.1, bump_scale=200), 'Z', 260.0, strength=0.35)
M['mbPlaza'] = masonry('mbPlaza', '#cfc8bb', '#aba496', scale=120.0, vary='#c3bcae')
M['mbLouvre'] = material('mbLouvre', '#6a4a33', 0.7)
bpy.data.objects['turf'].data.materials[0] = M['mbPlaza']   # hq.py paints the rim as the ground meeting it
BEFORE = set(bpy.data.objects)
K = Kit(PL)

Y0, Y1 = -18.0, 14.0              # the body's front (behind the towers) and its east end
NW, AW = 6.0, 11.5                # the nave's and the aisles' half widths
ZN, ZA = 21.0, 11.0               # their walls' tops
TW = 3.8                          # the towers' half width
TX = AW - TW + 0.8                # the towers' middles
TY0, TY1 = -24.0, Y0 + 1.0         # their front and back
ZT, ZS = 29.0, 43.0               # their tops and the spires' tips

# ------------------------------------------------------------------ the body: nave, aisles, their windows and buttresses
NAVE = [(-NW, Y0), (NW, Y0), (NW, Y1), (-NW, Y1)]
AISLES = [(-AW, Y0), (AW, Y0), (AW, Y1), (-AW, Y1)]
K.solid('wall', NAVE, -0.2, ZN)
K.solid('wall', AISLES, -0.2, ZA)
K.plinth('trim', AISLES, h=1.0, out=0.3)
K.band('trim', AISLES, ZA - 0.5, ZA, 0.35)
K.band('trim', NAVE, ZN - 0.5, ZN, 0.35)
K.prism_y('roofY', Y0, Y1, [(-NW - 0.6, ZN - 0.1), (NW + 0.6, ZN - 0.1), (0.0, ZN + 7.0)])
BAYS = [Y0 + 4.0 * k for k in range(9)]
for s in (-1, 1):
    K.prism_y('roofY', Y0, Y1, [(s * (AW + 0.6), ZA - 0.1), (s * (NW - 0.1), ZA - 0.1), (s * (NW - 0.1), ZA + 4.6)])
    for k, y in enumerate(BAYS):
        if 0 < k:
            K.buttress(s * AW, y, float(s), 0.0, 1.0, 1.6, ZA - 0.4, steps=2, role='wall')
            K.pinnacle(s * (AW + 0.5), y, ZA - 0.2, 3.6, 0.8, shaft='trim', top='trim', crockets='trim')
        if k < 8:
            ym = y + 2.0
            K.gothic_window(s * AW, ym, 3.0, 1.9, 5.4, float(s), 0.0, lights=2, frame='trim')
            K.gothic_window(s * NW, ym, 13.6, 1.7, 4.6, float(s), 0.0, lights=2, frame='trim')
    K.row('trim', s * AW if s < 0 else AW, Y1 if s < 0 else Y0, s * AW if s < 0 else AW, Y0 if s < 0 else Y1, 36, ZA - 1.4, 0.6, 0.7, 'pointed', 0.22)

# ------------------------------------------------------------------ the apse
for nm, (r, z0, h, roof) in (('aisleApse', (AW - 0.5, -0.2, ZA + 0.2, 4.6)), ('apse', (NW, ZA, ZN - ZA, 6.8))):
    lathe(nm, M['mbWall'], [(r * S, 0.0), (r * S, h * S)], PL.p(0.0, Y1, z0), segs=10)
    lathe(nm + 'Eaves', M['mbTrim'], [((r + 0.35) * S, 0.0), ((r + 0.35) * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(0.0, Y1, z0 + h - 0.5), segs=10)
    lathe(nm + 'Roof', M['mbRoofZ'], [((r + 0.6) * S, 0.0), ((r + 0.6) * S, 0.25 * S), ((r * 0.45) * S, roof * S), (0.0, roof * 1.05 * S)],
          PL.p(0.0, Y1, z0 + h - 0.05), segs=10)
lathe('apsePlinth', M['mbTrim'], [((AW - 0.2) * S, 0.0), ((AW - 0.2) * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(0.0, Y1, -0.2), segs=10)
for k in range(5):
    a = math.pi * (k + 0.5) / 5
    c, s_ = math.cos(a), math.sin(a)
    rr = (AW - 0.5) * math.cos(math.pi / 10)
    K.gothic_window(rr * c, Y1 + rr * s_, 3.0, 1.7, 5.2, c, s_, lights=2, frame='trim')
    rn = NW * math.cos(math.pi / 10)
    K.gothic_window(rn * c, Y1 + rn * s_, ZA + 2.6, 1.4, 4.4, c, s_, lights=1, frame='trim')

# ------------------------------------------------------------------ the front between the towers
FY = TY0 + 2.0
FRONT = [(-TX + TW, FY), (TX - TW, FY), (TX - TW, Y0 + 0.5), (-TX + TW, Y0 + 0.5)]
K.solid('wall', FRONT, -0.2, ZN + 1.0)
K.plinth('trim', FRONT, h=1.0, out=0.3)
K.string_course('trim', FRONT, 9.6, out=0.3, h=0.4)
K.string_course('trim', FRONT, 18.0, out=0.3, h=0.4)
GW = TX - TW
K.relief('wall', 0.0, FY, 0.0, -1.0, -0.6, 0.4, [(-GW, ZN + 1.0), (GW, ZN + 1.0), (0.0, ZN + 8.5)])
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.6, 0.6, [(-GW - 0.3, ZN + 0.8), (0.0, ZN + 8.4), (0.0, ZN + 9.3), (-GW - 0.3, ZN + 1.7)])     # the coping up the rakes
K.relief('trim', 0.0, FY, 0.0, -1.0, -0.6, 0.6, [(GW + 0.3, ZN + 1.7), (0.0, ZN + 9.3), (0.0, ZN + 8.4), (GW + 0.3, ZN + 0.8)])
K.opening('trim', 0.0, FY, ZN + 2.6, 1.2, 3.2, 0.0, -1.0, 'pointed', 0.3)
K.opening('glass', 0.0, FY, ZN + 2.9, 0.7, 2.5, 0.0, -1.0, 'pointed', 0.38)
K.portal(0.0, FY, 0.0, 3.0, 6.0, 0.0, -1.0, orders=4, shape='pointed', frame='trim', inner='wall', door='door', gable=4.2, crockets='trim')
K.rose(0.0, FY, 13.6, 2.6, 0.0, -1.0, M['mbTrim'], M['mbGlass'], spokes=12, name='rose')
K.row('trim', -GW + 0.4, FY, GW - 0.4, FY, 7, 18.6, 0.9, 2.2, 'pointed', 0.35)                      # the gallery over the rose
K.row('glass', -GW + 0.4, FY, GW - 0.4, FY, 7, 18.8, 0.55, 1.8, 'pointed', 0.42)
cylinder('gableCross', M['mbTrim'], 0.15 * S, 3.0 * S, PL.p(0.0, FY - 0.2, ZN + 9.4), segs=6)
bar('gableCrossBar', M['mbTrim'], PL.p(-0.8, FY - 0.2, ZN + 11.3), PL.p(0.8, FY - 0.2, ZN + 11.3), 0.22 * S)

# ------------------------------------------------------------------ the two towers and their spires
for s in (-1, 1):
    cx, cy = s * TX, (TY0 + TY1) / 2
    TOWER = [(cx - TW, TY0), (cx + TW, TY0), (cx + TW, TY1), (cx - TW, TY1)]
    K.solid('wall', TOWER, -0.2, ZT)
    K.plinth('trim', TOWER, h=1.0, out=0.3)
    for z in (9.6, 18.0, 23.0):
        K.string_course('trim', TOWER, z, out=0.3, h=0.4)
    K.cornice('trim', TOWER, ZT + 0.3, out=0.5, h=0.9)
    for bx, by, nx, ny in ((cx - TW, TY0, 0.0, -1.0), (cx + TW, TY0, 0.0, -1.0), (cx + s * TW, TY0, float(s), 0.0), (cx + s * TW, TY1, float(s), 0.0)):
        K.buttress(bx + (s * 0.0), by, nx, ny, 1.2, 1.7, 17.6, steps=3, role='wall')
    faces = ((cx, TY0, 0.0, -1.0), (cx + s * TW, cy, float(s), 0.0))
    for px, py, nx, ny in faces:
        tx, ty = -ny, nx
        K.portal(px, py, 0.0, 1.8, 4.2, nx, ny, orders=2, shape='pointed', frame='trim', inner='wall', door='door') if ny < 0 else \
            K.gothic_window(px, py, 3.4, 1.4, 4.0, nx, ny, lights=1, frame='trim')
        K.gothic_window(px, py, 11.0, 1.5, 5.0, nx, ny, lights=1, frame='trim')
        for off in (-1.2, 1.2):                                                                    # the belfry's paired louvred openings
            K.opening('trim', px + tx * off, py + ty * off, 23.6, 1.7, 4.6, nx, ny, 'pointed', 0.3)
            K.opening('louvre', px + tx * off, py + ty * off, 23.8, 1.2, 4.1, nx, ny, 'pointed', 0.4)
        K.relief('trim', px, py, nx, ny, -0.3, 0.6, [(-TW, ZT + 0.3), (TW, ZT + 0.3), (0.0, ZT + 3.2)])     # a gable on each face
    for dx in (-1, 1):
        for dy in (-1, 1):
            K.pinnacle(cx + dx * (TW - 0.5), cy + dy * ((TY1 - TY0) / 2 - 0.5), ZT + 0.3, 5.2, 1.0, shaft='trim', top='trim', crockets='trim')
    K.spire(cx, cy, ZT + 0.3, TW * 0.95, ZS - ZT, M['mbSpire'], sides=8, crockets=None, finial='cross', finial_mat=M['mbTrim'], bands=(0.25, 0.5, 0.75),
            band_mat=M['mbTrim'], name=f'spire{s}')
    for k in range(4):                                                                             # the spire's lucarnes
        a = math.pi / 2 * k
        K.dormer(cx + 2.2 * math.cos(a), cy + 2.2 * math.sin(a), ZT + 2.6, 0.8, 1.6, math.cos(a), math.sin(a), wall='trim', roof='trim', glass='louvre', out=0.8)

# ------------------------------------------------------------------ royal palms, people
for k, (x, y) in enumerate(((-17.0, 4.0), (17.0, 2.0), (-17.5, -8.0), (17.5, -10.0), (-14.0, 16.0), (14.0, 16.0))):
    if PL.r(x, y) < PL.reach - 3.5:
        K.palm(x, y, 13.0 + 1.5 * (k % 2), name=f'palm{k}')
K.people([(rng.uniform(-12.0, 12.0), rng.uniform(-25.5, -23.0)) for _ in range(8)], PL.people_scale(), seed=1916)

K.build({'wall': M['mbWall'], 'trim': M['mbTrim'], 'glass': M['mbGlass'], 'door': M['door'], 'roofY': M['mbRoofY'], 'louvre': M['mbLouvre'],
         'palm': M['leaf'], 'dark': M['shadow']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('malabo-cathedral')
