# The Colonial City of Santo Domingo, Dominican Republic, in the high-quality look (hq.py, parts.py), laid out
# in metres: the Alcázar de Colón, the palace Diego Colón, Columbus's son, built of coral stone from 1510.
# Its two storeys of open loggias, five round arches on slender columns over five more, the balustrade
# along the upper one, the doors and windows in the shade behind them; the solid blocks either side with
# their barred windows below, their framed windows above and their doorways; the cornice and parapet
# round the flat roofs; the Plaza de España in front with its trees in their planters, its lamps and
# people. The palace is drawn a little shorter than it is.
# Run: blender -b --factory-startup -P santo-domingo.py -- santo-domingo-1024.png 1024 santo-domingo.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material

setup()
rng = random.Random(1510)
PL = Plan(0.062, origin=(0.0, 1.5))
S = PL.S
G = 0.018
M['sdGrass'] = material('sdGrass', '#8db058', 0.9, vary='#7ea24c', vary_scale=6, bump=0.25, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['sdGrass']   # hq.py paints the rim as the ground meeting it
M['sdCoral'] = cavity(material('sdCoral', '#cfb78e', 0.92, vary='#bea47b', vary_scale=9, bump=0.9, bump_scale=110), 0.03, 0.45)
M['sdWall'] = cavity(ashlar('sdWall', '#cdb68d', '#b9a178', '#c4ab82', 1.0, 0.5, S, rough=0.9), 0.025, 0.45)
M['sdTrim'] = cavity(material('sdTrim', '#dcc8a2', 0.85, vary='#d0bb93', vary_scale=12, bump=0.35, bump_scale=200), 0.02, 0.45)
M['sdShade'] = cavity(material('sdShade', '#a88f69', 0.92, vary='#9a8260', vary_scale=10, bump=0.5, bump_scale=150), 0.03, 0.4)
M['sdPave'] = ashlar('sdPave', '#c7bba4', '#a69a84', '#bdb098', 1.4, 1.4, S, rough=0.85)
M['sdDoor'] = wood_material('sdDoor', '#5a3a22', '#3d2615')
M['sdDark'] = material('sdDark', '#2a2119', 0.95)
M['sdIron'] = material('sdIron', '#2b2a27', 0.45, metallic=0.6)
M['sdTree'] = material('sdTree', '#4f8a3a', 0.85, vary='#427a30', vary_scale=14, bump=0.4, bump_scale=90)
M['sdLamp'] = material('sdLamp', '#f3e6b4', 0.4)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

HX, LX, D, ZT = 20.0, 9.0, 12.0, 12.5          # half the palace's length, half the loggias', its depth, its walls' top
Z1, ZS1, ZS2 = 6.3, 3.9, 10.0                 # the upper floor, the two arcades' springing
COLS = [-LX + 3.6 * k for k in range(6)]       # the columns, five arches between
R = 1.8 - 0.35                                # the arches' radius

# ------------------------------------------------------------------ the plaza
slab('plaza', M['sdPave'], [PL.xy(x, y) for x, y in ((-30.0, -30.0), (30.0, -30.0), (30.0, -0.4), (-30.0, -0.4))], G - 0.002, G + 0.0012, margin=0.006)

# ------------------------------------------------------------------ the blocks either side and the body behind the loggias
for sx in (-1, 1):
    xa, xb = sorted((sx * LX, sx * HX))
    K.box('wall', xa, -0.6, xb, D, -0.2, ZT)
    xm = (xa + xb) / 2
    for u in (-3.6, 0.0, 3.6):
        x = xm + u
        if u == 0.0:
            K.portal(x, -0.6, 0.0, 1.8, 3.2, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='shade', door='door', step=0.35)
        else:
            K.window(x, -0.6, 1.4, 1.0, 1.3, 0.0, -1.0, shape='rect', frame='trim', glass='dark', sill=True, bars=False)
            for j in range(4):
                K.box('iron', x - 0.42 + 0.28 * j - 0.04, -0.75, x - 0.42 + 0.28 * j + 0.04, -0.55, 1.4, 2.7)
        K.window(x, -0.6, 7.4, 1.3, 2.6, 0.0, -1.0, shape='rect', frame='trim', glass='dark', sill=True, hood='cornice', bars=False)
    for y in (2.6, 6.2, 9.8):                                                      # the end fronts
        K.window(sx * HX, y, 7.4, 1.2, 2.4, float(sx), 0.0, shape='rect', frame='trim', glass='dark', sill=True, hood='cornice', bars=False)
        K.window(sx * HX, y, 1.5, 0.9, 1.2, float(sx), 0.0, shape='rect', frame='trim', glass='dark', sill=True, bars=False)
K.box('wall', -LX, 4.0, LX, D, -0.2, ZT)
for x, y, ux, uy in ((-HX, -0.6, 1, 1), (HX, -0.6, -1, 1), (-LX, -0.6, -1, 1), (LX, -0.6, 1, 1), (-HX, D, 1, -1), (HX, D, -1, -1)):   # dressed quoins at the corners
    for j in range(int(ZT / 0.9)):
        z = 0.9 * j
        long = 1.1 if j % 2 == 0 else 0.6
        if abs(x) == HX:
            K.box('trim', x - 0.06 * ux, y - 0.06 * uy, x + ux * long, y + uy * (1.6 - long), z, z + 0.84)
        else:
            K.box('trim', x + 0.0, y - 0.06, x - ux * long, y + 0.5, z, z + 0.84)
K.box('shade', -LX, 0.8, LX, 4.0, -0.2, 0.15)                                    # the loggias' floors and the slab between them
K.box('shade', -LX, 0.8, LX, 4.0, Z1 - 0.4, Z1)
K.box('shade', -LX, 0.8, LX, 4.0, ZT - 0.5, ZT)
for z0, zh in ((0.15, 3.0), (Z1, 2.8)):                                         # the doors and windows in the shade at the loggias' back
    for k in range(5):
        x = COLS[k] + 1.8
        if k % 2 == 0:
            K.opening('door', x, 4.0, z0, 1.3, zh, 0.0, -1.0, 'round', 0.3)
        else:
            K.window(x, 4.0, z0 + 1.0, 0.9, 1.5, 0.0, -1.0, shape='rect', frame='trim', glass='dark', sill=True, bars=False)

# ------------------------------------------------------------------ the two arcades: columns, arches, spandrels, the balustrade
for z0, zs, ztop, lev in ((0.15, ZS1, Z1, 0), (Z1 + 1.05, ZS2, ZT, 1)):
    for k, x in enumerate(COLS):
        zb = z0 if lev == 0 else Z1
        h = zs - zb
        lathe(f'col{lev}{k}', M['sdTrim'], [(0.45 * S, 0.0), (0.45 * S, 0.25 * S), (0.3 * S, 0.45 * S), (0.27 * S, (h - 0.55) * S), (0.42 * S, (h - 0.2) * S),
                                             (0.42 * S, h * S), (0.0, h * S)], PL.p(x, 0.4, zb), segs=16, smooth=True)
    for k in range(5):
        xm = COLS[k] + 1.8
        arc = [(R * math.cos(math.pi * (1 - j / 12)), zs + R * math.sin(math.pi * (1 - j / 12))) for j in range(13)]
        prof = [(-1.8, ztop), (-1.8, zs)] + arc + [(1.8, zs), (1.8, ztop)]
        K.relief('wall', xm, 0.0, 0.0, -1.0, -0.8, 0.0, prof)
        K.relief('trim', xm, 0.0, 0.0, -1.0, -0.05, 0.14, [(u, zs + v) for u, v in Kit.arch_band(2 * R + 0.7, R + 0.35, 2 * R, R, 'round')])
# the upper loggia's balustrade
K.box('trim', -LX, -0.1, LX, 0.9, Z1 - 0.05, Z1 + 0.25)
K.parapet([(-LX + 0.4, 0.4), (LX - 0.4, 0.4)], Z1 + 0.25, closed=False, h=0.85, spacing=0.45, role='trim')
K.box('trim', -LX, -0.05, LX, 0.85, Z1 - 0.45, Z1 - 0.06)                         # the string course under it

# ------------------------------------------------------------------ the cornice and the parapet round the flat roofs
OUT = [(-HX, -0.6), (HX, -0.6), (HX, D), (-HX, D)]
K.cornice('trim', OUT, ZT + 0.05, out=0.45, h=0.7)
K.band('wall', offset_outline(OUT, -0.5), ZT + 0.05, ZT + 1.0, 0.5)
K.band('trim', offset_outline(OUT, -0.55), ZT + 1.0, ZT + 1.2, 0.6)
K.box('shade', -HX + 0.5, -0.1, HX - 0.5, D - 0.5, ZT, ZT + 0.12)               # the roof terraces' floor

# ------------------------------------------------------------------ the plaza's trees in their planters, its lamps, people
for k, (x, y) in enumerate(((-13.0, -13.0), (13.0, -13.0), (0.0, -17.5))):
    if PL.r(x, y) < PL.reach - 3.2:
        lathe(f'planter{k}', M['sdTrim'], [(1.4 * S, -0.2 * S), (1.4 * S, 0.6 * S), (1.2 * S, 0.6 * S), (1.2 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(x, y, 0.0), segs=24)
        tube(f'trunk{k}', M['trunk'], [PL.p(x, y, 0.4), PL.p(x + 0.2, y, 3.2), PL.p(x - 0.2, y + 0.2, 4.6)], 0.3 * S)
        blob_cloud(f'crown{k}', M['sdTree'], [(PL.p(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0), 5.4 + rng.uniform(-0.6, 0.7)).to_tuple(),
                                               rng.uniform(1.1, 1.5) * S, 0.7) for _ in range(12)], subdivisions=2)
for k, x in enumerate((-12.5, -4.0, 4.0, 12.5)):
    y = -6.5
    tube(f'lampPost{k}', M['sdIron'], [PL.p(x, y, -0.1), PL.p(x, y, 3.6)], 0.09 * S)
    K.box('lamp', x - 0.25, y - 0.25, x + 0.25, y + 0.25, 3.6, 4.2)
    K.box('iron', x - 0.32, y - 0.32, x + 0.32, y + 0.32, 4.2, 4.35)
K.people([(rng.uniform(-14.0, 14.0), rng.uniform(-18.0, -3.0)) for _ in range(11)] + [(rng.uniform(-7.5, 7.5), 2.2, Z1) for _ in range(2)], PL.people_scale(), seed=1510)

K.build({'wall': M['sdCoral'], 'trim': M['sdTrim'], 'shade': M['sdShade'], 'door': M['sdDoor'], 'dark': M['sdDark'], 'iron': M['sdIron'], 'lamp': M['sdLamp']})

TURN = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('santo-domingo')
