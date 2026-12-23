# Bremen's town hall and the Roland on the market square, Germany, in the high-quality look (hq.py,
# parts.py), laid out in metres, the buildings round the square drawn closer. The town hall's Weser
# Renaissance front: the arcade of eleven round arches on columns, its frieze and the balustrade over
# it; the dark brick hall above with its tall framed windows under little pediments and the pilasters
# between them; the bay in the middle with its two tiers of windows, the great stepped gable over it
# curling in volutes, its cornices, obelisks, windows and finial; two smaller gables either side; the
# steep green copper roof, its dormers, the cornice under it. The Roland on its stepped octagonal base:
# drawn as its pillar with the gilt shield and the sword, no carved figure, under its little canopy. At
# the back the cathedral's two towers, their belfries, the four gables round each copper spire, and the
# Church of Our Lady's tower to the left; to the right two gabled merchants' houses. The paved square,
# lamps and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bremen-roland.py -- bremen-roland-1024.png 1024 bremen-roland.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(0.0, 4.0))
S = PL.S
M['brBrick'] = cavity(material('brBrick', '#7f5444', 0.8, vary='#73493a', vary_scale=25, bump=0.15, bump_scale=200), 0.02, 0.4)
M['brSand'] = cavity(material('brSand', '#ddcba4', 0.65, vary='#d1bd94', vary_scale=18, bump=0.1, bump_scale=150), 0.02, 0.45)
M['brCopper'] = material('brCopper', '#74a891', 0.5, vary='#669a83', vary_scale=10, bump=0.06, metallic=0.2)
M['brDom'] = cavity(material('brDom', '#cfc6b4', 0.7, vary='#c2b8a5', vary_scale=18, bump=0.15, bump_scale=150), 0.02, 0.4)
M['brPlaster'] = cavity(material('brPlaster', '#e8dfcb', 0.75, vary='#ded4be', vary_scale=12, bump=0.08, bump_scale=200), 0.02, 0.35)
M['brOchre'] = cavity(material('brOchre', '#c9a26e', 0.75, vary='#bd9563', vary_scale=12, bump=0.08, bump_scale=200), 0.02, 0.35)
M['brLamp'] = material('brLamp', '#f6eed2', 0.4)
Z0 = 0.05
AX0, AX1, AY = -14.3, 14.3, -4.0                # the arcade's ends and its front
HY1, EAVE = 14.0, 15.5                          # the hall's back and its eaves


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my < AY - 0.5 and (abs((mx + 1.3) % 5.2 - 2.6) < 0.3 or abs((my + 0.5) % 5.2 - 2.6) < 0.3):
        return 1
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['paving'], M['pavingDark']], pick, rings=280, segs=840)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def spandrel(hw, spring, r, top, steps=10):
    """A bay of an arcade's front, (u, z): the wall over a round arch."""
    return [(-hw, spring), (-hw, top), (hw, top), (hw, spring)] + [(r * math.cos(math.pi * k / steps), spring + r * math.sin(math.pi * k / steps)) for k in range(steps + 1)]


def obelisk(name, x, y, z, h, w):
    lathe(name, M['brSand'], [(w * 0.75 * S, 0.0), (w * 0.75 * S, 0.25 * S), (w * 0.5 * S, 0.3 * S), (w * 0.2 * S, h * S), (0.0, h * S)],
          PL.p(x, y, z), segs=4)
    lathe(name + 'Ball', M['brSand'], [(0.0, 0.0), (w * 0.3 * S, w * 0.15 * S), (w * 0.3 * S, w * 0.45 * S), (0.0, w * 0.6 * S)], PL.p(x, y, z + h), segs=8, smooth=True)


def stepped(levels, steps=6):
    """A stepped gable's outline, (u, z): from each level (z, half-width) up to the next, a volute curling in."""
    side = []
    for (zb, w0), (zt, w1) in zip(levels, levels[1:]):
        zs = zb + (zt - zb) * 0.45
        side += [(w0, zb), (w0, zs)]
        side += [(w1 + (w0 - w1) * math.cos(math.pi / 2 * k / steps), zs + (zt - zs) * math.sin(math.pi / 2 * k / steps)) for k in range(1, steps + 1)]
    return side + [(0.0, levels[-1][0])] + [(-u, z) for u, z in reversed(side)]


def gable(x, y, levels, windows, roof_back, peak):
    """A stepped gable standing on the front at (x, y), its cornices, obelisks and windows, and the roof behind it."""
    K.relief('sand', x, y, 0.0, -1.0, -0.6, 0.05, stepped(levels))
    for (zb, w), (zt, _) in zip(levels[:-1], levels[1:]):
        K.relief('sand', x, y, 0.0, -1.0, -0.2, 0.38, [(-w - 0.25, zb - 0.1), (w + 0.25, zb - 0.1), (w + 0.25, zb + 0.25), (-w - 0.25, zb + 0.25)])
        for s in (-1.0, 1.0):
            obelisk(f'obelisk{x:+.0f}{zb:.0f}{s:+.0f}', x + s * (w + 0.05), y - 0.2, zb + 0.25, min(1.8, (zt - zb) * 0.5), 0.45)
    for u, z, w, h in windows:
        K.window(x + u, y - 0.05, z, w, h, 0.0, -1.0, 'rect', frame='sand', glass='glass', sill=False, depth=0.25)
    w0 = levels[0][1] - 0.2
    K.prism_y('copper', y + 0.3, roof_back, [(x - w0, EAVE - 0.1), (x + w0, EAVE - 0.1), (x, peak)])


# ------------------------------------------------------------------ the town hall: arcade, balustrade, brick hall, windows, bay, gables, copper roof
K.box('brick', AX0, 0.0, AX1, HY1, -0.5, EAVE)
for i in range(11):                                                       # the arcade's eleven arches
    K.relief('sand', AX0 + 1.3 + 2.6 * i, AY, 0.0, -1.0, -0.6, 0.0, spandrel(1.3, 3.8, 0.95, 6.0))
K.colonnade(AX0, AY + 0.3, AX1, AY + 0.3, 12, Z0, 3.8, 0.33, M['brSand'], name='arcadeCol')
K.relief('sand', AX0, AY / 2, -1.0, 0.0, -0.6, 0.0, spandrel(2.0, 3.8, 1.4, 6.0))
K.relief('sand', AX1, AY / 2, 1.0, 0.0, -0.6, 0.0, spandrel(2.0, 3.8, 1.4, 6.0))
K.box('sand', AX0 - 0.3, AY - 0.4, AX1 + 0.3, 0.0, 6.0, 6.5)
K.box('sand', AX0 - 0.5, AY - 0.6, AX1 + 0.5, 0.0, 6.5, 6.8)
for i in range(11):
    K.relief('brick', AX0 + 1.3 + 2.6 * i, AY - 0.4, 0.0, -1.0, -0.1, 0.06, [(-0.9, 6.1), (0.9, 6.1), (0.9, 6.4), (-0.9, 6.4)])
K.parapet([(AX0 - 0.2, AY - 0.3), (AX1 + 0.2, AY - 0.3)], 6.8, h=1.0, spacing=0.45, role='sand')
for x in (AX0 - 0.2, AX1 + 0.2):
    K.parapet([(x, AY - 0.3), (x, -0.2)], 6.8, h=1.0, spacing=0.45, role='sand')
K.opening('door', 0.0, 0.0, 0.0, 1.8, 3.2, 0.0, -1.0, 'round', 0.3)
for x in (-10.4, -5.2, 5.2, 10.4):
    K.window(x, 0.0, 1.0, 1.2, 2.2, 0.0, -1.0, 'rect', frame='sand', glass='glass')
for x in (-12.6, -9.4, -6.2, 6.2, 9.4, 12.6):                            # the hall's tall windows, pilasters between
    K.window(x, 0.0, 7.9, 1.6, 4.6, 0.0, -1.0, 'rect', frame='sand', glass='glass', hood='pediment')
for x in (-14.0, -11.0, -7.8, -4.4, 4.4, 7.8, 11.0, 14.0):
    K.relief('sand', x, 0.0, 0.0, -1.0, -0.2, 0.25, [(-0.3, 7.0), (0.3, 7.0), (0.3, EAVE - 0.9), (-0.3, EAVE - 0.9)])
for y in (3.5, 7.5, 11.5):
    K.window(AX0, y, 7.9, 1.6, 4.6, -1.0, 0.0, 'rect', frame='sand', glass='glass', hood='pediment')
    K.window(AX0, y, 1.0, 1.2, 2.2, -1.0, 0.0, 'rect', frame='sand', glass='glass')
K.cornice('sand', rect(AX0, 0.0, AX1, HY1), EAVE, out=0.6, h=0.9)
BAY = rect(-3.6, -2.4, 3.6, 0.0)                                         # the bay in the middle
K.box('sand', -3.6, -2.4, 3.6, 0.0, 6.6, EAVE)
for z in (7.0, 10.9):
    K.band('sand', BAY, z - 0.3, z, 0.2)
    for u in (-2.2, 0.0, 2.2):
        K.window(u, -2.4, z + 0.3, 1.5, 2.8, 0.0, -1.0, 'rect', frame='sand', glass='glass', sill=False)
    K.window(-3.6, -1.2, z + 0.3, 1.2, 2.8, -1.0, 0.0, 'rect', frame='sand', glass='glass', sill=False)
gable(0.0, -2.4, [(EAVE, 3.6), (19.0, 2.6), (22.0, 1.7), (25.0, 0.95), (27.4, 0.0)],
      [(-1.3, 16.2, 0.9, 1.8), (1.3, 16.2, 0.9, 1.8), (0.0, 19.6, 0.9, 1.7), (0.0, 22.6, 0.7, 1.4)], 7.0, 26.0)
lathe('gableFinial', M['gold'], [(0.0, 0.0), (0.3 * S, 0.3 * S), (0.3 * S, 0.7 * S), (0.06 * S, 0.9 * S), (0.06 * S, 2.0 * S), (0.0, 2.2 * S)],
      PL.p(0.0, -2.6, 27.3), segs=12, smooth=True)
for x in (-9.6, 9.6):
    gable(x, 0.0, [(EAVE, 2.0), (18.0, 1.3), (20.2, 0.6), (21.6, 0.0)], [(0.0, 16.0, 1.0, 1.6), (0.0, 18.6, 0.6, 1.1)], 6.0, 21.0)
K.hip('copper', AX0, 0.0, AX1, HY1, EAVE - 0.1, 9.0, over=0.45)
for x in (-12.6, -5.8, 5.8, 12.6):
    K.dormer(x, 2.0, 18.4, 0.9, 1.0, 0.0, -1.0, wall='copper', roof='copper', glass='shadow', out=1.0)

# ------------------------------------------------------------------ the Roland: stepped base, pedestal, pillar, shield, sword, canopy
RX, RY = -5.0, -13.5
lathe('rolandSteps', M['brSand'], [(r * S, z * S) for r, z in ((0.0, -0.2), (3.0, -0.2), (3.0, 0.4), (2.5, 0.4), (2.5, 0.8), (2.0, 0.8), (2.0, 1.2), (0.0, 1.2))],
      PL.p(RX, RY, Z0), segs=8)
lathe('rolandPedestal', M['brSand'], [(r * S, z * S) for r, z in ((0.0, 0.0), (1.25, 0.0), (1.25, 0.3), (1.05, 0.5), (1.05, 2.0), (1.25, 2.3), (0.0, 2.3))],
      PL.p(RX, RY, Z0 + 1.15), segs=8)
K.box('sand', RX - 0.65, RY - 0.4, RX + 0.65, RY + 0.55, 3.4, 11.0)
K.box('sand', RX - 0.5, RY - 0.62, RX + 0.5, RY - 0.35, 3.4, 10.4)
K.relief('gold', RX, RY - 0.62, 0.0, -1.0, -0.05, 0.14, [(-0.65, 6.6), (0.0, 5.4), (0.65, 6.6), (0.65, 7.9), (-0.65, 7.9)])
bar('rolandSword', M['steel'], PL.p(RX + 0.8, RY - 0.55, 3.8), PL.p(RX + 0.8, RY - 0.55, 10.7), 0.13 * S)
bar('rolandHilt', M['steel'], PL.p(RX + 0.45, RY - 0.55, 8.8), PL.p(RX + 1.15, RY - 0.55, 8.8), 0.1 * S)
lathe('rolandCanopy', M['brSand'], [(r * S, z * S) for r, z in ((0.0, 0.0), (1.25, 0.0), (1.25, 0.55), (1.0, 0.7), (0.0, 3.4))], PL.p(RX, RY, 11.0), segs=8)
K.blob('sand', RX, RY, 14.5, 0.28, 1.3)

# ------------------------------------------------------------------ the cathedral's towers and the Church of Our Lady's tower behind
for x0 in (-7.0, 3.0):
    out = rect(x0, 19.0, x0 + 5.0, 24.0)
    K.box('dom', x0, 19.0, x0 + 5.0, 24.0, -0.5, 26.0)
    for z in (8.0, 16.0):
        K.band('sand', out, z - 0.3, z, 0.15)
    for x, y, nx, ny in ((x0 + 2.5, 19.0, 0.0, -1.0), (x0, 21.5, -1.0, 0.0), (x0 + 5.0, 21.5, 1.0, 0.0)):
        for u in (-0.75, 0.75):
            K.opening('shadow', x - ny * u, y + nx * u, 19.6, 0.8, 3.2, nx, ny, 'pointed', 0.3)
        K.relief('dom', x, y, nx, ny, -0.6, 0.0, [(-2.5, 25.9), (2.5, 25.9), (0.0, 29.2)])
        K.blob('gold', x + nx * 0.1, y + ny * 0.1, 29.3, 0.25)
    K.band('sand', out, 25.5, 26.0, 0.25)
    K.hip('copper', x0, 19.0, x0 + 5.0, 24.0, 26.0, 12.5, over=0.0)
    K.blob('gold', x0 + 2.5, 21.5, 38.6, 0.3)
K.box('dom', -2.0, 19.5, 3.0, 30.0, -0.5, 22.0)
K.prism_y('dom', 19.5, 21.2, [(-2.0, 21.9), (3.0, 21.9), (0.5, 25.2)])
K.prism_y('copper', 21.0, 30.4, [(-2.4, 21.9), (3.4, 21.9), (0.5, 25.4)])
K.box('brick', -21.0, 15.0, -16.0, 20.0, -0.5, 22.0)                     # the Church of Our Lady's tower and nave
for z in (8.0, 15.0):
    K.band('sand', rect(-21.0, 15.0, -16.0, 20.0), z - 0.3, z, 0.15)
for x, y, nx, ny in ((-18.5, 15.0, 0.0, -1.0), (-21.0, 17.5, -1.0, 0.0)):
    for u in (-0.75, 0.75):
        K.opening('shadow', x - ny * u, y + nx * u, 16.5, 0.8, 3.2, nx, ny, 'pointed', 0.3)
K.hip('copper', -21.0, 15.0, -16.0, 20.0, 22.0, 7.5, over=0.2)
K.blob('gold', -18.5, 17.5, 29.7, 0.28)
K.box('brick', -16.0, 15.5, -11.5, 23.0, -0.5, 12.0)
K.prism_y('copper', 15.3, 23.4, [(-16.4, 11.9), (-11.1, 11.9), (-13.75, 15.6)])
for y in (17.5, 20.5):
    K.gothic_window(-16.0, y, 4.0, 1.1, 5.0, -1.0, 0.0, lights=2, frame='sand', glass='glass')


# ------------------------------------------------------------------ the merchants' houses to the right
def merchant(x0, x1, y0, y1, h, wall):
    xc, hw = (x0 + x1) / 2, (x1 - x0) / 2
    K.box(wall, x0, y0, x1, y1, -0.5, h)
    K.band('sand', rect(x0, y0, x1, y1), -0.5, 0.8, 0.12)
    for z in (4.2, 7.6, 11.0):
        K.relief('sand', xc, y0, 0.0, -1.0, -0.2, 0.2, [(-hw, z - 0.25), (hw, z - 0.25), (hw, z), (-hw, z)])
        for u in (-1.1, 0.0, 1.1):
            K.window(xc + u, y0, z + 0.4, 0.7, 2.0, 0.0, -1.0, 'rect', frame='sand', glass='glass', sill=False, depth=0.25)
    K.opening('shadow', xc, y0, 0.0, 2 * hw - 1.4, 3.0, 0.0, -1.0, 'rect', 0.3)
    K.stepped_gable(wall, x0, y0, x1, y0, h, 6.0, steps=4, d0=-0.4, d1=0.25, coping='sand')
    K.window(xc, y0 - 0.25, h + 1.2, 0.7, 1.5, 0.0, -1.0, 'rect', frame='sand', glass='glass', sill=False, depth=0.25)
    K.prism_y('slate', y0 + 0.1, y1 + 0.4, [(x0 + 0.1, h - 0.1), (x1 - 0.1, h - 0.1), (xc, h + 4.6)])


merchant(16.5, 20.5, -2.5, 9.0, 14.0, 'ochre')
merchant(20.5, 24.5, -1.5, 9.0, 13.0, 'plaster')

# ------------------------------------------------------------------ lamps and people
for x, y in ((-14.0, -10.0), (12.0, -10.0), (-4.0, -20.0), (6.0, -20.0)):
    K.lamp(x, y, h=4.5, role='iron')
SPOTS = [(-2.0, -8.0), (3.5, -10.5), (8.0, -7.5), (-9.5, -9.0), (-4.0, -15.5), (1.0, -17.0), (-11.0, -16.5), (10.5, -15.0), (15.0, -9.0), (-17.0, -6.0),
         (-8.0, -2.0), (5.0, -2.5), (-1.0, -22.5), (-16.0, 4.0)]
K.people([(x, y, Z0) for x, y in SPOTS], PL.people_scale(), seed=920)
K.build({'brick': M['brBrick'], 'sand': M['brSand'], 'copper': M['brCopper'], 'dom': M['brDom'], 'plaster': M['brPlaster'], 'ochre': M['brOchre'],
         'slate': M['slate'], 'glass': M['glass'], 'shadow': M['shadow'], 'door': M['door'], 'iron': M['iron'], 'gold': M['gold'], 'lampGlass': M['brLamp']})

# turned so the town hall's front faces the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bremen-roland')
