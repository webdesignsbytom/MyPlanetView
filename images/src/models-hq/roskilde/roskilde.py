# Roskilde Cathedral in the high-quality look (hq.py, parts.py), laid out in metres: Denmark's red-brick
# Gothic cathedral, the burial church of its kings; the west front's gable with its graded blind niches
# over the great traceried window and the portal in its orders under a crocketed gable, between the two
# square towers with their blind niches, string courses and paired belfry openings, each tower's four
# gables and its slender green copper spire with its lucarnes, ball and cross; the nave's clerestory and
# the aisles with their traceried windows between stepped buttresses, the flying buttresses over the
# aisle roofs, the frieze of little arches under every eave and the sandstone plinth and string
# courses; the copper roofs and the open ridge turret with its crocketed spire; the round east end, its
# ambulatory under the apse; the royal chapels: Frederick V's in pale stucco with pilasters, pediment
# and a ribbed copper dome on its windowed drum, Christian I's under its crow-stepped gable, Christian
# IV's with its sandstone bands and stepped gable; the cobbled square with its lamps, the lawns, lime
# trees and people.
# Run: blender -b --factory-startup -P roskilde.py -- roskilde-1024.png 1024 roskilde.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1170)
PL = Plan(0.029, origin=(-4.0, 0.0))
S = PL.S
M['rkBrick'] = cavity(ashlar('rkBrick', '#9c3d2c', '#6c291d', '#8b3526', 0.9, 0.32, S), 0.02, 0.45)
M['rkNiche'] = material('rkNiche', '#6e2a1f', 0.85, vary='#62251b', vary_scale=14)
M['rkSand'] = material('rkSand', '#dccaa0', 0.7, vary='#cdba8e', vary_scale=12, bump=0.12, bump_scale=220)
M['rkCopper'] = banded(material('rkCopper', '#63a688', 0.5, vary='#579a7c', vary_scale=14, metallic=0.2), 'Z', 60.0, strength=0.25)
M['rkCopperX'] = banded(material('rkCopperX', '#63a688', 0.5, vary='#579a7c', vary_scale=14, metallic=0.2), 'X', 60.0, strength=0.25)
M['rkCopperY'] = banded(material('rkCopperY', '#63a688', 0.5, vary='#579a7c', vary_scale=14, metallic=0.2), 'Y', 60.0, strength=0.25)
M['rkGlass'] = material('rkGlass', '#3c4b5d', 0.15, vary='#4a5b6e', vary_scale=8, coat=0.5)
M['rkStucco'] = material('rkStucco', '#ece6d8', 0.75, vary='#e1dacb', vary_scale=14, bump=0.04)
M['rkCobble'] = masonry('rkCobble', '#a59d92', '#857d72', scale=200.0, vary='#9a9286')
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the nave and the aisles
X0, X1 = -32.0, 28.0
NAVE = [(X0, -6.0), (X1, -6.0), (X1, 6.0), (X0, 6.0)]
AISLES = [(X0, -11.0), (X1, -11.0), (X1, 11.0), (X0, 11.0)]
K.solid('brick', NAVE, -0.2, 24.0)
K.solid('brick', AISLES, -0.2, 12.0)
K.plinth('sand', AISLES, h=1.0, out=0.25)
K.string_course('sand', AISLES, 3.0, out=0.2, h=0.3)
K.band('sand', AISLES, 11.5, 12.0, 0.35)
K.band('sand', NAVE, 23.5, 24.0, 0.35)
K.prism_x('roofX', X0 - 0.5, X1, [(-6.8, 23.8), (6.8, 23.8), (0.0, 38.0)])
BAYS = [X0 + 2.0 + 5.8 * k for k in range(10)]
for s in (-1, 1):
    K.prism_x('roofX', X0, X1, [(s * 11.7, 11.8), (s * 5.9, 11.8), (s * 5.9, 17.2)])               # the aisle's lean-to roof
    a, b = ((X0, -11.0), (X1, -11.0)) if s < 0 else ((X1, 11.0), (X0, 11.0))
    K.row('niche', *a, *b, 30, 10.2, 0.8, 1.0, 'round', 0.22)                                    # the arched frieze under the eaves
    a, b = ((X0, -6.0), (X1, -6.0)) if s < 0 else ((X1, 6.0), (X0, 6.0))
    K.row('niche', *a, *b, 30, 22.3, 0.8, 0.9, 'round', 0.22)
    for k, x in enumerate(BAYS):
        K.buttress(x, s * 11.0, 0.0, float(s), 1.3, 1.9, 11.0, steps=2, role='brick')
        if k < 9:
            xm = x + 2.9
            K.gothic_window(xm, s * 11.0, 3.4, 2.4, 6.2, 0.0, float(s), lights=2, frame='sand')
            K.gothic_window(xm, s * 6.0, 17.8, 2.0, 4.4, 0.0, float(s), lights=2, frame='sand')
        if k % 2:
            K.flying_buttress(x, s * 12.6, 10.6, x, s * 6.2, 18.6, w=0.7, thick=0.9, drop=2.2, role='brick')
# the open ridge turret and its crocketed spire
lathe('ridgeTurret', M['rkCopper'], [(1.7 * S, 0.0), (1.7 * S, 4.4 * S), (2.0 * S, 4.4 * S), (2.0 * S, 4.8 * S), (0.0, 4.8 * S)], PL.p(6.0, 0.0, 33.6), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.opening('dark', 6.0 + 1.6 * math.cos(a), 1.6 * math.sin(a), 34.6, 0.9, 2.6, math.cos(a), math.sin(a), 'pointed', 0.2)
K.spire(6.0, 0.0, 38.4, 1.9, 13.0, M['rkCopper'], sides=8, crockets='crocket', finial='ball')

# ------------------------------------------------------------------ the round east end
AX = X1
lathe('ambulatory', M['rkBrick'], [(11.0 * S, 0.0), (11.0 * S, 12.2 * S)], PL.p(AX, 0.0, -0.2), segs=14)
lathe('ambulatoryPlinth', M['rkSand'], [(11.3 * S, 0.0), (11.3 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(AX, 0.0, -0.2), segs=14)
lathe('ambulatoryEaves', M['rkSand'], [(11.35 * S, 0.0), (11.35 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(AX, 0.0, 11.5), segs=14)
lathe('ambulatoryRoof', M['rkCopper'], [(11.7 * S, 0.0), (11.7 * S, 0.3 * S), (6.0 * S, 5.4 * S), (5.6 * S, 5.4 * S)], PL.p(AX, 0.0, 11.9), segs=14)
lathe('apse', M['rkBrick'], [(6.4 * S, 0.0), (6.4 * S, 12.6 * S)], PL.p(AX, 0.0, 11.6), segs=14)
lathe('apseEaves', M['rkSand'], [(6.75 * S, 0.0), (6.75 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(AX, 0.0, 23.6), segs=14)
lathe('apseRoof', M['rkCopper'], [(7.2 * S, 0.0), (7.2 * S, 0.3 * S), (0.0, 14.4 * S)], PL.p(AX, 0.0, 23.9), segs=14)
for k in range(7):
    a = -math.pi / 2 + math.pi * (k + 0.5) / 7
    c, s_ = math.cos(a), math.sin(a)
    K.gothic_window(AX + 10.85 * c, 10.85 * s_, 3.4, 2.0, 6.2, c, s_, lights=2, frame='sand')
    K.gothic_window(AX + 6.3 * c, 6.3 * s_, 17.8, 1.6, 4.4, c, s_, lights=2, frame='sand')
    for j in (-1, 1):
        b = a + j * math.pi / 21
        K.opening('niche', AX + 10.9 * math.cos(b), 10.9 * math.sin(b), 10.2, 0.8, 1.0, math.cos(b), math.sin(b), 'round', 0.22)
    b = a + math.pi / 14
    K.buttress(AX + 10.9 * math.cos(b), 10.9 * math.sin(b), math.cos(b), math.sin(b), 1.3, 1.9, 11.0, steps=2, role='brick')

# ------------------------------------------------------------------ the west front and its two towers
WX0 = -40.0
FRONT = [(WX0, -4.8), (X0 + 0.5, -4.8), (X0 + 0.5, 4.8), (WX0, 4.8)]
K.solid('brick', FRONT, -0.2, 26.0)
K.relief('brick', WX0, 0.0, -1.0, 0.0, -0.5, 0.5, [(-4.8, 26.0), (4.8, 26.0), (0.0, 33.0)])
K.relief('sand', WX0, 0.0, -1.0, 0.0, -0.6, 0.65, [(-5.0, 25.8), (5.0, 25.8), (5.0, 26.2), (-5.0, 26.2)])
K.prism_x('roofX', WX0 + 0.4, X0 + 0.5, [(-5.2, 25.8), (5.2, 25.8), (0.0, 33.4)])
for k, u in enumerate((-3.0, -1.5, 0.0, 1.5, 3.0)):                                              # the gable's graded blind niches
    K.opening('niche', WX0, -u, 26.8, 1.0, 5.2 - abs(u) * 1.25, -1.0, 0.0, 'pointed', 0.25)
lathe('gableCross', M['rkSand'], [(0.12 * S, 0.0), (0.12 * S, 2.2 * S), (0.0, 2.2 * S)], PL.p(WX0 + 0.2, 0.0, 33.0), segs=6)
bar('gableCrossBar', M['rkSand'], PL.p(WX0 + 0.2, -0.6, 34.6), PL.p(WX0 + 0.2, 0.6, 34.6), 0.18 * S)
K.gothic_window(WX0, 0.0, 10.0, 4.0, 11.5, -1.0, 0.0, lights=3, frame='sand')
K.portal(WX0, 0.0, 0.0, 2.6, 4.6, -1.0, 0.0, orders=4, shape='pointed', frame='sand', inner='brick', gable=3.8, crockets='crocket')
for s in (-1, 1):
    cy = s * 8.6
    TOWER = [(WX0, cy - 3.8), (X0 + 0.5, cy - 3.8), (X0 + 0.5, cy + 3.8), (WX0, cy + 3.8)]
    K.solid('brick', TOWER, -0.2, 46.0)
    K.plinth('sand', TOWER, h=1.0, out=0.25)
    for z in (12.0, 24.0, 35.0):
        K.string_course('sand', TOWER, z, out=0.22, h=0.3)
    K.band('sand', TOWER, 45.5, 46.1, 0.35)
    xc = (WX0 + X0 + 0.5) / 2
    faces = ((WX0, cy, -1.0, 0.0), (xc, cy + s * 3.8, 0.0, float(s)))
    for px, py, nx, ny in faces:
        tx, ty = -ny, nx
        K.gothic_window(px, py, 4.0, 1.3, 5.2, nx, ny, lights=1, frame='sand')
        for off in (-1.3, 1.3):
            K.opening('niche', px + tx * off, py + ty * off, 14.0, 1.4, 8.0, nx, ny, 'pointed', 0.25)
            K.gothic_window(px + tx * off, py + ty * off, 26.0, 1.2, 6.4, nx, ny, lights=1, frame='sand')
            K.opening('dark', px + tx * off, py + ty * off, 37.0, 1.6, 6.6, nx, ny, 'pointed', 0.3)
            K.opening('sand', px + tx * off, py + ty * off, 37.0, 0.2, 4.8, nx, ny, 'rect', 0.42)
        K.opening('sand', px, py, 36.4, 4.6, 7.6, nx, ny, 'pointed', 0.12)
    # the tower's four gables, each with its blind niche, and the spire with its lucarnes
    for nx, ny in ((-1.0, 0.0), (1.0, 0.0), (0.0, -1.0), (0.0, 1.0)):
        half = 3.8 if nx else (X0 + 0.5 - WX0) / 2
        px, py = xc + nx * (X0 + 0.5 - WX0) / 2, cy + ny * 3.8
        K.relief('brick', px, py, nx, ny, -0.6, 0.35, [(-half, 46.0), (half, 46.0), (0.0, 51.0)])
        K.relief('sand', px, py, nx, ny, -0.6, 0.45, [(-half - 0.1, 45.9), (half + 0.1, 45.9), (half + 0.1, 46.2), (-half - 0.1, 46.2)])
        K.opening('niche', px, py, 46.5, 1.0, 3.4, nx, ny, 'pointed', 0.25)
        K.dormer(xc + nx * 3.4, cy + ny * 3.4, 48.4, 1.0, 1.4, nx, ny, wall='copperZ', roof='copperZ', glass='dark', out=0.9)
    K.spire(xc, cy, 45.8, 4.4, 33.0, M['rkCopper'], sides=8, finial='cross', name=f'spire{s}')

# ------------------------------------------------------------------ the royal chapels
FX0, FX1, FY = -8.0, 6.0, -24.0                                                                 # Frederick V's chapel
FRED = [(FX0, FY), (FX1, FY), (FX1, -11.0), (FX0, -11.0)]
K.solid('stucco', FRED, -0.2, 13.4)
K.plinth('sand', FRED, h=1.2, out=0.25)
K.cornice('sand', FRED, 14.2, out=0.6, h=0.9)
K.pilasters(FX0, FY, FX1, FY, 4, 1.4, 13.2, w=0.8, out=0.3, role='sand')
K.pilasters(FX0, -11.0, FX0, FY, 3, 1.4, 13.2, w=0.8, out=0.3, role='sand')
for k in range(4):
    x = FX0 + 14.0 * (k + 0.5) / 4
    K.window(x, FY, 3.2, 1.6, 4.4, 0.0, -1.0, shape='round', frame='sand', hood='cornice')
for k in range(3):
    y = FY + 13.0 * (k + 0.5) / 3
    K.window(FX0, y, 3.2, 1.6, 4.4, -1.0, 0.0, shape='round', frame='sand', hood='cornice')
K.pediment(-4.5, FY, 2.5, FY, 14.2, 2.4, out=0.6, role='sand', fill='stucco')
FCX, FCY = (FX0 + FX1) / 2, (FY - 11.0) / 2
K.dome(FCX, FCY, 14.2, 4.4, 4.6, M['rkCopper'], ribs=8, rib_mat=M['rkSand'], drum=3.2, drum_mat=M['rkStucco'], cornice_mat=M['rkSand'], drum_windows=8,
       frame='sand', glass='glass', lantern_mat=M['rkStucco'], finial='ball', name='chapelDome')
CX0, CX1, CY = 10.0, 20.0, -18.0                                                                # Christian I's chapel
CHR1 = [(CX0, CY), (CX1, CY), (CX1, -11.0), (CX0, -11.0)]
K.solid('brick', CHR1, -0.2, 13.0)
K.plinth('sand', CHR1, h=1.0, out=0.25)
K.band('sand', CHR1, 12.4, 12.9, 0.3)
K.prism_y('roofY', CY + 0.4, -11.0, [(CX0 - 0.4, 12.8), (CX1 + 0.4, 12.8), ((CX0 + CX1) / 2, 19.2)])
K.stepped_gable('brick', CX0, CY, CX1, CY, 12.9, 7.4, steps=4, d0=-0.4, d1=0.4, coping='sand')
K.gothic_window((CX0 + CX1) / 2, CY, 3.0, 3.0, 7.6, 0.0, -1.0, lights=3, frame='sand')
for u in (-2.2, 0.0, 2.2):
    K.opening('niche', (CX0 + CX1) / 2 + u, CY, 13.6, 0.9, 4.2 - abs(u) * 0.8, 0.0, -1.0, 'pointed', 0.3)
K.buttress(CX0, CY, 0.0, -1.0, 1.1, 1.4, 9.0, steps=2, role='brick')
K.buttress(CX1, CY, 0.0, -1.0, 1.1, 1.4, 9.0, steps=2, role='brick')
NX0, NX1, NY = 4.0, 18.0, 24.0                                                                  # Christian IV's chapel
CHR4 = [(NX0, 11.0), (NX1, 11.0), (NX1, NY), (NX0, NY)]
K.solid('brick', CHR4, -0.2, 15.0)
K.plinth('sand', CHR4, h=1.2, out=0.25)
for z in (5.0, 10.0):
    K.string_course('sand', CHR4, z, out=0.22, h=0.35)
K.band('sand', CHR4, 14.5, 15.1, 0.3)
K.prism_y('roofY', 11.0, NY - 0.4, [(NX0 - 0.4, 14.9), (NX1 + 0.4, 14.9), ((NX0 + NX1) / 2, 23.0)])
K.stepped_gable('brick', NX1, NY, NX0, NY, 15.0, 8.0, steps=3, d0=-0.4, d1=0.4, coping='sand')
for y in (14.5, 20.5):
    K.gothic_window(NX1, y, 3.0, 2.6, 9.0, 1.0, 0.0, lights=2, frame='sand')

# ------------------------------------------------------------------ the square, lamps, trees and people
slab('square', M['rkCobble'], [PL.xy(x, y) for x, y in ((-70.0, -70.0), (40.0, -70.0), (40.0, -12.8), (-41.0, -12.8), (-41.0, 12.8), (-70.0, 12.8))],
     G - 0.003, G, margin=0.005)
for x, y in ((-46.0, -16.0), (-30.0, -30.0), (-12.0, -32.0), (8.0, -30.0), (24.0, -24.0)):
    K.lamp(x, y, 4.2)
for x, y in ((40.0, 20.0), (44.0, 6.0), (16.0, 38.0), (-6.0, 34.0), (30.0, 32.0)):
    if PL.r(x, y) < PL.reach - 6.0:
        tree(f'lime{x:.0f}{y:.0f}', *PL.xy(x, y), h=14.0 * S, r=4.6 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-50.0, 30.0), rng.uniform(-44.0, -27.0)) for _ in range(16)], PL.people_scale(), seed=1170)

K.build({'brick': M['rkBrick'], 'niche': M['rkNiche'], 'sand': M['rkSand'], 'glass': M['rkGlass'], 'door': M['door'], 'dark': M['shadow'],
         'crocket': M['rkSand'], 'roofX': M['rkCopperX'], 'roofY': M['rkCopperY'], 'copperZ': M['rkCopper'], 'stucco': M['rkStucco'],
         'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('roskilde')
