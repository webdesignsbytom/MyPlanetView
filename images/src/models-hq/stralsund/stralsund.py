# Stralsund Town Hall in the high-quality look (hq.py, parts.py), laid out in metres: the Hanseatic
# town hall's brick Gothic show front on the Alter Markt; its open arcade of pointed arches under bands
# of dark glazed brick, the tall traceried windows over it, the screen of five pointed gables above
# the roofs, each pierced by its round wind hole and lancets with blind niches beside them and a
# coping up its edges, between six octagonal turrets with their glazed bands, little gables and green
# copper spirelets; the hall behind in brick with its windows and buttresses under two steep tiled
# roofs; the cobbled market square with lamps, a lime tree and people.
# Run: blender -b --factory-startup -P stralsund.py -- stralsund-1024.png 1024 stralsund.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(1278)
PL = Plan(0.044, origin=(0.0, 3.5))
S = PL.S
M['srCobble'] = masonry('srCobble', '#aea69a', '#8e877b', scale=230.0, vary='#a39b8f')
bpy.data.objects['turf'].data.materials[0] = M['srCobble']
M['srBrick'] = cavity(ashlar('srBrick', '#a8402c', '#74291c', '#963a28', 0.8, 0.28, S), 0.02, 0.42)
M['srGlazed'] = material('srGlazed', '#3a2621', 0.3, vary='#4a3029', vary_scale=20, coat=0.3)
M['srTrim'] = material('srTrim', '#d8cdb6', 0.65, vary='#ccc0a7', vary_scale=14, bump=0.05)
M['srTile'] = banded(material('srTile', '#a4493a', 0.7, vary='#953f31', vary_scale=12), 'Z', 120.0, strength=0.3)
M['srCopper'] = material('srCopper', '#63a688', 0.5, vary='#579a7c', vary_scale=12, metallic=0.2)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

W, D, FZ, GZ = 20.0, 26.0, 18.6, 19.4                                                          # half width, depth, the front's eaves, the gables' foot
TURRETS = (-19.0, -11.5, -4.0, 4.0, 11.5, 19.0)
GABLES = [((a + b) / 2, (b - a) / 2 - 1.0) for a, b in zip(TURRETS, TURRETS[1:])]

# ------------------------------------------------------------------ the hall behind: walls, windows, buttresses, roofs
HALL = [(-W, 0.0), (W, 0.0), (W, D), (-W, D)]
K.box('brick', -W, 0.0, W, D, -0.2, 15.0)
K.plinth('trim', HALL, h=0.8, out=0.25)
K.row('brick2', W, 0.0, W, D, 12, 13.6, 1.4, 0.9, 'pointed', 0.2)                               # the arched frieze under the eaves
K.row('brick2', -W, D, -W, 0.0, 12, 13.6, 1.4, 0.9, 'pointed', 0.2)
for sx in (-1, 1):
    xa = sx * W
    for k in range(5):
        y = 3.0 + 5.6 * k
        K.window(xa, y + 2.8, 2.4, 1.6, 3.4, float(sx), 0.0, shape='pointed', frame='trim', glass='glass', bars=False)
        K.window(xa, y + 2.8, 8.0, 1.6, 3.4, float(sx), 0.0, shape='pointed', frame='trim', glass='glass', bars=False)
        K.buttress(xa, y, float(sx), 0.0, 1.0, 1.3, 12.0, steps=2, role='brick')
    K.prism_y('tile', 0.6, D - 0.2, [(sx * (W + 0.6), 14.8), (0.0, 14.8), (sx * (W + 0.6) / 2, 22.0)])
K.stepped_gable('brick', W, D, 0.0, D, 15.0, 8.2, steps=4, coping='trim')
K.stepped_gable('brick', 0.0, D, -W, D, 15.0, 8.2, steps=4, coping='trim')

# ------------------------------------------------------------------ the show front: arcade, windows, gables, turrets
K.box('brick', -W, -1.2, W, 0.4, -0.2, FZ + 0.4)
K.plinth('trim', [(-W, -1.2), (W, -1.2), (W, 0.4), (-W, 0.4)], h=0.8, out=0.25)
for z in (6.6, FZ):
    K.relief('glazed', 0.0, -1.2, 0.0, -1.0, -0.1, 0.3, [(-W, z - 0.35), (W, z - 0.35), (W, z + 0.35), (-W, z + 0.35)])
K.row('brick2', -W, -1.2, W, -1.2, 22, 17.0, 1.0, 1.0, 'pointed', 0.25)                         # the blind niches under the gables
for gx, hw in GABLES:
    K.opening('trim', gx, -1.2, -0.1, 5.2, 6.3, 0.0, -1.0, 'pointed', 0.5)                    # the arcade: its arch in stone, open behind
    K.opening('dark', gx, -1.2, 0.0, 4.4, 5.8, 0.0, -1.0, 'pointed', 1.2)
    K.gothic_window(gx, -1.2, 8.4, 3.4, 7.8, 0.0, -1.0, lights=2, frame='trim')
    gh = hw * 3.4                                                                               # the gable, its coping, its wind hole and lancets
    K.relief('brick', gx, -1.2, 0.0, -1.0, -1.6, 0.0, [(-hw, GZ - 0.6), (hw, GZ - 0.6), (0.0, GZ + gh)])
    K.relief('brick2', gx, -1.2, 0.0, -1.0, -1.7, 0.12, [(-hw - 0.3, GZ - 0.8), (-hw, GZ - 0.8), (0.0, GZ + gh), (0.0, GZ + gh + 0.45), (-hw - 0.3, GZ - 0.35)])
    K.relief('brick2', gx, -1.2, 0.0, -1.0, -1.7, 0.12, [(hw, GZ - 0.8), (hw + 0.3, GZ - 0.8), (hw + 0.3, GZ - 0.35), (0.0, GZ + gh + 0.45), (0.0, GZ + gh)])
    rz = GZ + 4.7
    K.opening('trim', gx, -1.2, rz - 1.45, 2.9, 2.9, 0.0, -1.0, 'round', 0.3)
    K.opening('dark', gx, -1.2, rz - 1.2, 2.4, 2.4, 0.0, -1.0, 'round', 0.45)
    for u in (-1.4, 1.4):
        K.opening('dark', gx + u, -1.2, GZ + 0.3, 0.8, 2.3, 0.0, -1.0, 'pointed', 0.4)
    K.opening('brick2', gx, -1.2, GZ + gh - 2.6, 0.7, 1.5, 0.0, -1.0, 'pointed', 0.3)
for x in TURRETS:                                                                                # the turrets: shafts, bands, gablets, spirelets
    lathe(f'turret{x:.0f}', M['srBrick'], [(1.15 * S, 0.0), (1.15 * S, (GZ + 13.0) * S)], PL.p(x, -1.4, -0.2), segs=8)
    for z in (3.4, 6.6, 11.8, FZ, 21.0, 25.0):
        lathe(f'turretBand{x:.0f}{z:.0f}', M['srGlazed'], [(1.3 * S, 0.0), (1.3 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(x, -1.4, z - 0.2), segs=8)
    zt = GZ + 12.8
    lathe(f'turretCap{x:.0f}', M['srTrim'], [(1.45 * S, 0.0), (1.45 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(x, -1.4, zt), segs=8)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        c, s_ = math.cos(a), math.sin(a)
        K.relief('brick', x + 1.07 * c, -1.4 + 1.07 * s_, c, s_, -0.1, 0.25, [(-0.42, zt - 1.0), (0.42, zt - 1.0), (0.0, zt + 0.1)])
        K.opening('dark', x + 1.12 * c, -1.4 + 1.12 * s_, zt - 3.2, 0.36, 1.6, c, s_, 'pointed', 0.2)
    K.spire(x, -1.4, zt + 0.5, 1.1, 6.0, M['srCopper'], sides=8, finial='ball', name=f'spirelet{x:.0f}')

# ------------------------------------------------------------------ the market square: lamps, a lime tree, people
for x, y in ((-16.0, -12.0), (16.0, -12.0), (-24.0, 4.0), (24.0, 4.0)):
    if PL.r(x, y) < PL.reach - 3.0:
        K.lamp(x, y, 4.2)
for x, y in ((25.0, 22.0),):
    if PL.r(x, y) < PL.reach - 4.0:
        tree(f'lime{x:.0f}{y:.0f}', *PL.xy(x, y), h=10.0 * S, r=3.6 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-20.0, 20.0), rng.uniform(-24.0, -4.0)) for _ in range(16)] + [(gx, -0.2) for gx, _ in GABLES[1:4]], PL.people_scale(), seed=1278)

K.build({'brick': M['srBrick'], 'brick2': M['srGlazed'], 'glazed': M['srGlazed'], 'trim': M['srTrim'], 'tile': M['srTile'], 'glass': M['window'],
         'dark': M['shadow'], 'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('stralsund')
