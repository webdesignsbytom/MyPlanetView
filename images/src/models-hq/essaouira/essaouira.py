# The Skala de la Ville of Essaouira, Morocco, in the high-quality look (hq.py, parts.py), laid out in metres:
# the sea rampart of the 18th-century port Sidi Mohammed ben Abdallah built on the Atlantic. Its battered
# wall of honey-coloured stone rising from the black rocks the sea breaks on, the walk along its top
# behind the parapet and the row of old bronze cannons on their carriages pointing out to sea through the
# embrasures; the square bastion at its end, taller, its merlons, its little watch turret; the vaulted
# workshops of the woodcarvers opening under the walk on the street behind, the ramp up to the walk; a few
# of the medina's white houses with their blue doors and shutters behind; the Atlantic and people.
# Run: blender -b --factory-startup -P essaouira.py -- essaouira-1024.png 1024 essaouira.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup()
rng = random.Random(1765)
PL = Plan(0.062, origin=(1.5, 1.0))
S = PL.S
G = 0.018
M['esStreet'] = material('esStreet', '#cdbb98', 0.92, vary='#c0ad89', vary_scale=10, bump=0.3, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['esStreet']   # hq.py paints the rim as the ground meeting it
M['esSea'] = material('esSea', '#2c7ea7', 0.15, vary='#3a93bd', vary_scale=3, bump=0.06, bump_scale=40, coat=0.7)
M['esFoam'] = material('esFoam', '#e8f1f2', 0.5, vary='#d3e3e6', vary_scale=20, bump=0.2, bump_scale=80)
M['esWall'] = cavity(masonry('esWall', '#bba27c', '#8a7658', scale=34.0, rough=0.9, vary='#a99173'), 0.03, 0.42)
M['esTrim'] = cavity(material('esTrim', '#c9b28c', 0.85, vary='#c8ad7f', vary_scale=12, bump=0.35, bump_scale=200), 0.02, 0.45)
M['esWalk'] = material('esWalk', '#b9a27c', 0.9, vary='#ad966f', vary_scale=10, bump=0.3, bump_scale=200)
M['esRock'] = material('esRock', '#45403b', 0.85, vary='#56504a', vary_scale=8, bump=0.8, bump_scale=60)
M['esBronze'] = material('esBronze', '#7d5f34', 0.4, vary='#4f6a52', vary_scale=14, metallic=0.75)
M['esWood'] = wood_material('esWood', '#6b4a2c', '#4a321d')
M['esWhite'] = cavity(material('esWhite', '#f2eee6', 0.85, vary='#e7e2d8', vary_scale=10, bump=0.2, bump_scale=200), 0.02, 0.5)
M['esBlue'] = material('esBlue', '#2c6cb0', 0.6, vary='#2a5f9c', vary_scale=20)
M['esDark'] = material('esDark', '#231c15', 0.95)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the sea and the rocks along the rampart's foot
SHORE = [(-40.0, -7.5)] + [(-22.0 + 3.0 * k, -7.2 - 0.8 * math.sin(k * 1.7)) for k in range(16)] + [(40.0, -7.5)]
slab('sea', M['esSea'], [PL.xy(x, y) for x, y in SHORE + [(40.0, -40.0), (-40.0, -40.0)]], G - 0.002, G + 0.001, margin=0.006)
FOAM = []


def rock_slab(x, y, r, h):
    """A flat, jagged rock: a jittered outline rising to a smaller, tilted top, so its faces facet."""
    bm = K.bm('rock')
    n = rng.randint(6, 8)
    a0 = rng.uniform(0, 6.283)
    lo = [(x + r * rng.uniform(0.7, 1.1) * math.cos(a0 + 6.283 * k / n), y + r * rng.uniform(0.6, 1.0) * math.sin(a0 + 6.283 * k / n)) for k in range(n)]
    tx, ty = rng.uniform(-0.2, 0.2) * r, rng.uniform(-0.2, 0.2) * r
    hi = [(x + (px - x) * rng.uniform(0.45, 0.7) + tx, y + (py - y) * rng.uniform(0.45, 0.7) + ty) for px, py in lo]
    add_prism(bm, [bm.verts.new(PL.p(px, py, -0.3)) for px, py in lo], [bm.verts.new(PL.p(px, py, h * rng.uniform(0.7, 1.15))) for px, py in hi])


for _ in range(70):
    x, y = rng.uniform(-24.0, 24.0), rng.uniform(-10.0, -5.0)
    r = rng.uniform(0.9, 2.0)
    if PL.r(x, y) + r < PL.reach - 0.8:
        rock_slab(x, y, r, rng.uniform(0.4, 1.1))
for _ in range(60):
    x, y = rng.uniform(-24.0, 24.0), rng.uniform(-11.5, -9.2)
    if PL.r(x, y) < PL.reach - 0.8:
        FOAM.append((PL.p(x, y, -0.05).to_tuple(), rng.uniform(0.4, 0.9) * S, 0.18))
blob_cloud('foam', M['esFoam'], FOAM, subdivisions=2)


def battered(role, outline, z0, z1, batter):
    bm = K.bm(role)
    low = offset_outline(outline, batter)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in low], [bm.verts.new(PL.p(x, y, z1)) for x, y in outline])


# ------------------------------------------------------------------ the rampart: its wall, the walk, the parapet and the cannons
RX0, RX1, RY0, RY1, ZR = -8.0, 19.0, -4.5, 5.5, 7.0
battered('wall', [(RX0, RY0), (RX1, RY0), (RX1, RY1), (RX0, RY1)], -0.4, ZR, 0.7)
K.box('walk', RX0 + 0.2, RY0 + 1.2, RX1 - 0.2, RY1 - 0.4, ZR - 0.1, ZR + 0.08)
K.band('trim', [(RX0, RY0), (RX1, RY0), (RX1, RY1), (RX0, RY1)], ZR - 0.5, ZR - 0.15, 0.15)                 # the cordon
EMB = [RX0 + 2.0 + 2.5 * k for k in range(11)]                                   # the embrasures
x = RX0
for k, ex in enumerate(EMB + [RX1 + 0.7]):                                       # the merlons between them, along the sea
    xa, xb = x + (0.0 if k == 0 else 0.55), ex - 0.55
    if xb > xa:
        K.box('wall', xa, RY0 - 0.02, xb, RY0 + 1.2, ZR, ZR + 1.5)
        K.box('trim', xa - 0.05, RY0 - 0.08, xb + 0.05, RY0 + 1.26, ZR + 1.5, ZR + 1.68)
    x = ex
for ex in EMB:
    K.box('walk', ex - 0.55, RY0, ex + 0.55, RY0 + 1.2, ZR, ZR + 0.55)          # the embrasure's sill
    K.box('wood', ex - 0.55, RY0 + 1.5, ex + 0.55, RY0 + 2.9, ZR + 0.05, ZR + 0.45)   # the carriage
    for sx in (-1, 1):
        K.prism_x('wood', ex + sx * 0.56, ex + sx * 0.72, [(RY0 + 2.0 + 0.42 * math.cos(2 * math.pi * j / 10), ZR + 0.42 + 0.42 * math.sin(2 * math.pi * j / 10))
                                                          for j in range(10)])
    tube(f'cannon{ex:.0f}', M['esBronze'], [PL.p(ex, RY0 + 3.3, ZR + 0.75), PL.p(ex, RY0 + 1.9, ZR + 0.72), PL.p(ex, RY0 - 0.2, ZR + 0.68)], 0.26 * S)
    K.blob('bronze', ex, RY0 + 3.35, ZR + 0.75, 0.3, 1.0)
for ex in (RX1,):                                                                # the parapet along the walk's end and back
    K.box('wall', RX1 - 0.9, RY0 + 1.2, RX1, RY1, ZR, ZR + 1.1)
K.box('wall', RX0 + 0.2, RY1 - 0.5, RX1 - 6.0, RY1, ZR, ZR + 1.0)
K.box('trim', RX0 + 0.15, RY1 - 0.56, RX1 - 6.0, RY1 + 0.06, ZR + 1.0, ZR + 1.15)
# the woodcarvers' vaulted workshops under the walk, on the street behind
for k in range(9):
    x = RX0 + 2.0 + 2.9 * k
    if x > RX1 - 7.0:
        break
    K.opening('door', x, RY1, 0.0, 1.8, 2.6, 0.0, 1.0, 'round', 0.4)
    K.relief('trim', x, RY1, 0.0, 1.0, -0.05, 0.15, [(u, v) for u, v in Kit.arch_band(2.5, 3.0, 1.8, 2.6, 'round')])
# the ramp up to the walk at the far end
for k in range(12):
    x0 = RX1 - 6.0 + 0.5 * k
    K.box('walk', x0, RY1 - 0.4, RX1 - 0.9, RY1 + 3.2, -0.2, ZR * (k + 1) / 12 - 0.05 if k < 11 else ZR + 0.05)
K.box('wall', RX1 - 6.2, RY1 + 3.2, RX1 - 0.9, RY1 + 3.6, -0.2, ZR + 0.9)

# ------------------------------------------------------------------ the square bastion at the rampart's end
BX0, BX1, BY0, BY1, ZB = -17.0, -7.5, -6.0, 5.5, 12.0
battered('wall', [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)], -0.4, ZB, 0.9)
K.band('trim', [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)], ZB - 0.5, ZB - 0.15, 0.15)
K.band('trim', [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)], 5.0, 5.35, 0.42)
K.box('walk', BX0 + 1.0, BY0 + 1.0, BX1 - 1.0, BY1 - 1.0, ZB - 0.1, ZB + 0.08)
K.merlons([(BX0 + 0.5, BY0 + 0.5), (BX1 - 0.5, BY0 + 0.5), (BX1 - 0.5, BY1 - 0.5), (BX0 + 0.5, BY1 - 0.5)], ZB, w=1.2, h=1.5, step=2.2, depth=0.9,
          role='wall', caps='trim')
for x in (-14.5, -10.0):                                                         # its gun ports on the sea face and its slits
    K.opening('dark', x, BY0 - 0.55, 7.0, 0.9, 0.9, 0.0, -1.0, 'round', 0.4)
for y in (-2.5, 2.0):
    K.opening('dark', BX0 - 0.55, y, 7.0, 0.9, 0.9, -1.0, 0.0, 'round', 0.4)
    K.opening('dark', BX0 - 0.2, y, 2.4, 0.25, 1.1, -1.0, 0.0, 'rect', 0.3)
TX, TY = BX0 + 1.8, BY0 + 1.8                                                    # the little watch turret on its corner
K.box('wall', TX - 1.3, TY - 1.3, TX + 1.3, TY + 1.3, ZB, ZB + 3.0)
K.box('trim', TX - 1.45, TY - 1.45, TX + 1.45, TY + 1.45, ZB + 3.0, ZB + 3.2)
K.merlons([(TX - 1.1, TY - 1.1), (TX + 1.1, TY - 1.1), (TX + 1.1, TY + 1.1), (TX - 1.1, TY + 1.1)], ZB + 3.2, w=0.6, h=0.8, step=1.1, depth=0.45,
          role='wall', caps='trim')
K.opening('dark', TX, TY - 1.3, ZB + 1.2, 0.4, 1.0, 0.0, -1.0, 'round', 0.3)
K.opening('dark', TX - 1.3, TY, ZB + 1.2, 0.4, 1.0, -1.0, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the medina's white houses behind, people
HOUSES = [(-13.5, 11.5, 6.0, 6.0, 8.0), (-6.5, 13.0, 7.0, 5.5, 9.2), (1.5, 12.0, 6.5, 6.0, 7.6)]
for k, (cx, cy, w, d, h) in enumerate(HOUSES):
    corners = [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]
    if max(PL.r(x, y) for x, y in corners) > PL.reach - 0.8:
        continue
    K.solid('white', corners, -0.2, h)
    K.box('white', cx - w / 2 - 0.05, cy - d / 2 - 0.05, cx + w / 2 + 0.05, cy + d / 2 + 0.05, h, h + 0.6)
    K.box('white', cx - w / 2 + 0.25, cy - d / 2 + 0.25, cx + w / 2 - 0.25, cy + d / 2 - 0.25, h + 0.4, h + 0.62)
    K.opening('blue', cx - w / 4, cy - d / 2, 0.0, 1.0, 2.1, 0.0, -1.0, 'round', 0.3)
    for u in (-w / 4, w / 4):
        for z in (3.0, 5.8) if h > 8.0 else (3.4,):
            K.opening('blue', cx + u, cy - d / 2, z, 0.8, 1.1, 0.0, -1.0, 'rect', 0.3)
    for u in (-d / 4, d / 4):                                                    # the windows and shutters on the side we see
        K.opening('blue', cx - w / 2, cy + u, h - 1.9, 0.9, 1.1, -1.0, 0.0, 'rect', 0.3)
        K.opening('dark', cx - w / 2, cy + u, h - 1.75, 0.5, 0.8, -1.0, 0.0, 'rect', 0.36)
K.people([(rng.uniform(RX0 + 1.5, RX1 - 7.0), rng.uniform(RY0 + 3.2, RY1 - 1.2), ZR + 0.08) for _ in range(6)] + [(rng.uniform(-4.0, 12.0), rng.uniform(6.5, 8.5)) for _ in range(5)]
         + [(rng.uniform(BX0 + 3.5, BX1 - 1.5), rng.uniform(BY0 + 3.5, BY1 - 1.5), ZB + 0.08) for _ in range(2)], PL.people_scale(), seed=1765)

K.build({'rock': M['esRock'], 'wall': M['esWall'], 'trim': M['esTrim'], 'walk': M['esWalk'], 'wood': M['esWood'], 'bronze': M['esBronze'], 'door': M['esWood'], 'white': M['esWhite'],
         'blue': M['esBlue'], 'dark': M['esDark']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('essaouira')
