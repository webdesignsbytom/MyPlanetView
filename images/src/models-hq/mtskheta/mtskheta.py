# The Jvari Monastery above Mtskheta in the high-quality look (hq.py, parts.py), laid out in metres: the
# church of the Holy Cross of 586 to 605, the first of the tetraconch churches of its kind; its compact
# cross of gabled arms with the corner rooms filling the angles between them, the three-sided apse at the
# east with its carved reliefs over the windows, the south portal with its tympanum of the Exaltation of
# the Cross, and the octagonal drum with its windows under a low pyramid roof; all in grey-gold ashlar
# under roofs of stone tiles; the paved terrace on the hilltop, the ruined enclosure wall with its broken
# top, rocks, a few trees and people.
# Run: blender -b --factory-startup -P mtskheta.py -- mtskheta-1024.png 1024 mtskheta.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(440)
PL = Plan(0.078, origin=(-1.8, 0.0))
S = PL.S
M['jvStone'] = cavity(ashlar('jvStone', '#cdbf9c', '#c2b490', '#c6b895', 0.75, 0.36, S), 0.02, 0.45)
M['jvTrim'] = cavity(material('jvTrim', '#d9cca9', 0.7, vary='#cfc29f', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
M['jvRecess'] = material('jvRecess', '#b3a582', 0.85)
M['jvRoof'] = banded(material('jvRoof', '#7b7265', 0.8, vary='#72695c', vary_scale=12), 'Z', 1.0 / (0.35 * S), strength=0.35)
M['jvRuin'] = masonry('jvRuin', '#b7ab90', '#8d8270', scale=40.0, vary='#a99d83')
M['jvPave'] = material('jvPave', '#cbc1ab', 0.9, vary='#beb39b', vary_scale=40, bump=0.1, bump_scale=300)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def window(x, y, z, nx, ny, w=0.8, h=2.2):
    """A narrow arched window in a deep reveal under its carved hood moulding."""
    K.opening('trim', x, y, z - 0.15, w + 0.5, h + 0.35, nx, ny, 'round', 0.3)
    K.opening('dark', x, y, z, w, h, nx, ny, 'round', 0.4)
    K.relief('trim', x, y, nx, ny, -0.1, 0.22, [(u, z - 0.15 + zz) for u, zz in Kit.arch_band(w + 1.0, h + 0.6, w + 0.5, h + 0.35, 'round')])


def carving(x, y, z, nx, ny, w, h):
    """A carved relief panel: a sunk field with a raised figure in it."""
    K.opening('recess', x, y, z, w, h, nx, ny, 'rect', 0.1)
    K.relief('trim', x, y, nx, ny, -0.05, 0.12, [(-w * 0.18, z + 0.15), (w * 0.18, z + 0.15), (w * 0.12, z + h * 0.62), (0.0, z + h - 0.15), (-w * 0.12, z + h * 0.62)])


# ------------------------------------------------------------------ the church of the Holy Cross
ARM, END, CORNER, LOW, HIGH = 4.6, 10.5, 8.2, 9.2, 12.0
K.box('stone', -END, -ARM, END, ARM, -0.2, HIGH)                                                  # the cross's two arms
K.box('stone', -ARM, -END, ARM, END, -0.2, HIGH)
for sx in (-1.0, 1.0):                                                                            # the corner rooms in the angles
    for sy in (-1.0, 1.0):
        xa, xb = sorted((sx * ARM, sx * CORNER))
        ya, yb = sorted((sy * ARM, sy * CORNER))
        K.box('stone', xa, ya, xb, yb, -0.2, LOW)
        K.cornice('trim', rect(xa, ya, xb, yb), LOW, out=0.3, h=0.4)
        K.hip('roof', xa, ya, xb, yb, LOW, 1.6, over=0.35)
        K.opening('dark', (xa + xb) / 2, sy * CORNER, 4.4, 0.45, 1.3, 0.0, sy, 'round', 0.3)
        K.opening('dark', sx * CORNER, (ya + yb) / 2, 4.4, 0.45, 1.3, sx, 0.0, 'round', 0.3)
K.plinth('trim', [(-END, -ARM), (-CORNER, -ARM), (-CORNER, -CORNER), (-ARM, -CORNER), (-ARM, -END), (ARM, -END), (ARM, -CORNER), (CORNER, -CORNER),
                  (CORNER, -ARM), (END, -ARM), (END, ARM), (CORNER, ARM), (CORNER, CORNER), (ARM, CORNER), (ARM, END), (-ARM, END), (-ARM, CORNER),
                  (-CORNER, CORNER), (-CORNER, ARM), (-END, ARM)], h=0.7, out=0.25)
K.cornice('trim', rect(-END, -ARM, END, ARM), HIGH, out=0.35, h=0.45)
K.cornice('trim', rect(-ARM, -END, ARM, END), HIGH, out=0.35, h=0.45)
K.prism_x('stone', -END, END, [(-ARM, HIGH - 0.05), (ARM, HIGH - 0.05), (0.0, HIGH + 3.1)])
K.prism_x('roof', -END - 0.45, END + 0.45, [(-ARM - 0.55, HIGH - 0.2), (0.0, HIGH + 3.4), (ARM + 0.55, HIGH - 0.2), (ARM + 0.55, HIGH - 0.45), (0.0, HIGH + 3.15), (-ARM - 0.55, HIGH - 0.45)])
K.prism_y('stone', -END, END, [(-ARM, HIGH - 0.05), (ARM, HIGH - 0.05), (0.0, HIGH + 3.1)])
K.prism_y('roof', -END - 0.45, END + 0.45, [(-ARM - 0.55, HIGH - 0.2), (0.0, HIGH + 3.4), (ARM + 0.55, HIGH - 0.2), (ARM + 0.55, HIGH - 0.45), (0.0, HIGH + 3.15), (-ARM - 0.55, HIGH - 0.45)])
K.apse(-END, 0.0, 3.6, 10.6, 1.9, 180.0, wall='stone', roof='roof', trim='trim', recess='recess', sides=3, windows=())
for d in (-60.0, 0.0, 60.0):                                                                      # the apse's windows and carvings over them
    a = math.radians(180.0 + d)
    c, s_ = math.cos(a), math.sin(a)
    x, y = -END + 3.6 * c, 3.6 * s_
    window(x, y, 3.4, c, s_, 0.75, 2.3)
    carving(x, y, 7.0, c, s_, 1.6, 2.2)
for x, y, nx, ny in ((0.0, -END, 0.0, -1.0), (0.0, END, 0.0, 1.0), (END, 0.0, 1.0, 0.0)):         # the arms' windows and gable windows
    window(x, y, 7.6, nx, ny, 0.8, 2.3)
    K.opening('dark', x, y, HIGH + 0.6, 0.4, 1.2, nx, ny, 'round', 0.3)
K.opening('dark', -END, 0.0, HIGH + 0.6, 0.4, 1.2, -1.0, 0.0, 'round', 0.3)
K.portal(0.0, -END, 0.0, 2.2, 3.6, 0.0, -1.0, orders=2, shape='rect', frame='trim', inner='shade', step=0.35)   # the south portal and its tympanum
K.opening('recess', 0.0, -END, 3.9, 3.0, 1.6, 0.0, -1.0, 'round', 0.12)
K.relief('trim', 0.0, -END, 0.0, -1.0, -0.1, 0.2, [(u, 3.75 + zz) for u, zz in Kit.arch_band(3.7, 2.05, 3.0, 1.75, 'round')])
K.relief('trim', 0.0, -END, 0.0, -1.0, -0.05, 0.16, [(-0.12, 4.0), (0.12, 4.0), (0.12, 4.75), (0.55, 4.75), (0.55, 5.0), (0.12, 5.0), (0.12, 5.4),
                                                     (-0.12, 5.4), (-0.12, 5.0), (-0.55, 5.0), (-0.55, 4.75), (-0.12, 4.75)])
for x in (-2.6, 2.6):
    carving(x, -END, 6.2, 0.0, -1.0, 1.3, 1.8)
DR = 4.3                                                                                          # the octagonal drum
K.box('stone', -4.6, -4.6, 4.6, 4.6, HIGH, HIGH + 2.4)
K.cornice('trim', rect(-4.6, -4.6, 4.6, 4.6), HIGH + 2.4, out=0.3, h=0.45)
DRUM = [(DR * math.cos(math.pi / 8 + k * math.pi / 4), DR * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('stone', DRUM, HIGH + 2.2, HIGH + 7.8)
K.band('trim', DRUM, HIGH + 7.3, HIGH + 7.8, 0.35)
for k in range(8):
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    window(DR * math.cos(math.pi / 8) * c, DR * math.cos(math.pi / 8) * s_, HIGH + 3.4, c, s_, 0.7, 2.2)
    bx, by = DRUM[k]
    K.relief('trim', bx, by, bx / DR, by / DR, -0.3, 0.1, [(-0.25, HIGH + 2.2), (0.25, HIGH + 2.2), (0.25, HIGH + 7.3), (-0.25, HIGH + 7.3)])
K.polygon_roof('roof', [((DR + 0.5) * math.cos(math.pi / 8 + k * math.pi / 4), (DR + 0.5) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)],
               (0.0, 0.0, HIGH + 10.6), HIGH + 7.75)
K.spire(0.0, 0.0, HIGH + 10.5, 0.06, 2.0, M['iron'], sides=4, finial='cross', finial_mat=M['iron'], name='domeCross')

# ------------------------------------------------------------------ the terrace, the ruined wall, rocks, trees and people
slab('terrace', M['jvPave'], [PL.xy(-1.8 + 15.5 * math.cos(math.pi / 8 + k * math.pi / 4), 15.5 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)],
     G - 0.003, G, margin=0.005)
RW = 17.6
for k in range(40):
    if k in (28, 29):                                                                             # the gateway's gap, at the front
        continue
    a0, a1 = math.radians(k * 9.0), math.radians((k + 1) * 9.0)
    top = 1.0 + 1.8 * abs(math.sin(k * 1.7)) + 0.6 * rng.random()                                # the broken top
    pts = [(-1.8 + (RW - 0.5) * math.cos(a0), (RW - 0.5) * math.sin(a0)), (-1.8 + (RW + 0.5) * math.cos(a0), (RW + 0.5) * math.sin(a0)),
           (-1.8 + (RW + 0.5) * math.cos(a1), (RW + 0.5) * math.sin(a1)), (-1.8 + (RW - 0.5) * math.cos(a1), (RW - 0.5) * math.sin(a1))]
    K.solid('ruin', pts, -0.2, top)
for k, (x, y) in enumerate(((-17.0, -6.0), (-15.0, 9.0), (10.0, -15.0), (14.0, 8.0), (-9.0, -15.5), (4.0, 15.5))):   # rocks breaking through the grass
    if PL.r(x, y) + 1.5 < PL.reach - 0.3:
        K.turned_box('rock', x, y, rng.uniform(1.6, 2.6), rng.uniform(1.0, 1.8), -0.2, rng.uniform(0.4, 0.9), rng.uniform(0.0, 3.0))
for x, y in ((-12.0, 12.0), (8.0, 13.0)):
    if PL.r(x, y) + 2.6 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(6.5, 7.5) * S, r=2.4 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-12.0, 10.0), rng.uniform(-13.0, -11.0)) for _ in range(6)] + [(rng.uniform(-15.0, -12.0), rng.uniform(-6.0, 6.0)) for _ in range(3)],
         PL.people_scale(), seed=440)

K.build({'stone': M['jvStone'], 'trim': M['jvTrim'], 'recess': M['jvRecess'], 'roof': M['jvRoof'], 'ruin': M['jvRuin'], 'rock': M['rock'], 'glass': M['window'],
         'dark': M['shadow'], 'shade': M['shadow'], 'door': M['door'], 'iron': M['iron']})

R = Matrix.Rotation(math.radians(15.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('mtskheta')
