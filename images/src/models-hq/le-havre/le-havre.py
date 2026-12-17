# St Joseph's Church at Le Havre in the high-quality look (hq.py, parts.py), laid out in metres: Auguste
# Perret's church of 1951 to 1957 in bare concrete; its Greek cross with low corners, the walls ribbed
# with pilasters between bands of windows, the west porch on its square piers; the lantern tower over
# the crossing, square with cut corners, then octagonal tiers each narrower than the last, every face a
# grid of little windows of coloured glass, ribs on its corners, to the slender spire and its cross, 107
# metres up; the square before it with its lawns, rows of trees, lamps and people.
# Run: blender -b --factory-startup -P le-havre.py -- le-havre-1024.png 1024 le-havre.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(433)
PL = Plan(0.0195, origin=(0.0, -12.0))
S = PL.S
M['lhConcrete'] = cavity(banded(material('lhConcrete', '#bdb5a7', 0.85, vary='#b2aa9c', vary_scale=18, bump=0.06, bump_scale=200), 'Z', 1.0 / (0.6 * S), strength=0.12), 0.02, 0.45)
M['lhTrim'] = cavity(material('lhTrim', '#cbc4b7', 0.8, vary='#c2bbae', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
M['lhPave'] = material('lhPave', '#d6d0c4', 0.9, vary='#cbc4b6', vary_scale=40, bump=0.08, bump_scale=300)
GLASS = {'gY': '#e8b234', 'gO': '#d9722b', 'gR': '#b3322c', 'gB': '#3a62a8', 'gG': '#4f8f4a', 'gW': '#e9e2c8'}
for role, colour in GLASS.items():
    M[f'lh{role}'] = material(f'lh{role}', colour, 0.25)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
WEIGHTS = (('gY', 5), ('gO', 4), ('gW', 3), ('gR', 2), ('gB', 2), ('gG', 1))


def glass_role():
    return rng.choices([r for r, _ in WEIGHTS], [w for _, w in WEIGHTS])[0]


def octagon(w, cut=None):
    """An octagon w metres across its flats (or a square w across with corners cut `cut` back), anticlockwise."""
    if cut is None:
        r = w / 2 / math.cos(math.pi / 8)
        return [(r * math.cos(math.pi / 8 + k * math.pi / 4), r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    h = w / 2
    return [(h, -h + cut), (h, h - cut), (h - cut, h), (-h + cut, h), (-h, h - cut), (-h, -h + cut), (-h + cut, -h), (h - cut, -h)]


def tier(outline, z0, z1, cell_w, cell_h, pitch, rib=0.6):
    """A tier of the lantern tower: its concrete walls, a grid of little coloured windows on every face,
    ribs on its corners and a cornice at its top."""
    K.solid('concrete', outline, z0, z1)
    n = len(outline)
    for k in range(n):
        (x0, y0), (x1, y1) = outline[k], outline[(k + 1) % n]
        length = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        nx, ny = uy, -ux
        cols = max(1, int((length - rib * 2) // pitch))
        rows = int((z1 - z0 - 1.2) // (cell_h + 0.45))
        for c in range(cols):
            u = length / 2 + (c - (cols - 1) / 2) * pitch
            for r_ in range(rows):
                K.opening(glass_role(), x0 + ux * u, y0 + uy * u, z0 + 0.6 + r_ * (cell_h + 0.45), cell_w, cell_h, nx, ny, 'rect', 0.2)
    for k in range(n):                                                                            # ribs up the corners
        x, y = outline[k]
        d = math.hypot(x, y)
        K.relief('trim', x, y, x / d, y / d, -0.4, 0.25, [(-rib / 2, z0), (rib / 2, z0), (rib / 2, z1), (-rib / 2, z1)])
    K.band('trim', outline, z1 - 0.5, z1, 0.25)


# ------------------------------------------------------------------ the church: a Greek cross with low corners
ARM, HALF, BODY, CORNER = 12.0, 20.0, 18.0, 10.5
for x0, y0, x1, y1 in ((-ARM, -HALF, ARM, HALF), (-HALF, -ARM, HALF, ARM)):
    K.box('concrete', x0, y0, x1, y1, -0.2, BODY)
    K.cornice('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], BODY, out=0.6, h=0.9)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        xa, xb = sorted((sx * ARM, sx * HALF))
        ya, yb = sorted((sy * ARM, sy * HALF))
        K.box('concrete', xa, ya, xb, yb, -0.2, CORNER)
        K.cornice('trim', [(xa, ya), (xb, ya), (xb, yb), (xa, yb)], CORNER, out=0.5, h=0.7)
K.box('concrete', -ARM, -ARM, ARM, ARM, BODY - 0.5, 23.0)                                        # the crossing's square under the tower
K.cornice('trim', [(-ARM, -ARM), (ARM, -ARM), (ARM, ARM), (-ARM, ARM)], 23.0, out=0.6, h=0.9)
K.plinth('trim', [(-ARM, -HALF), (ARM, -HALF), (ARM, -ARM), (HALF, -ARM), (HALF, ARM), (ARM, ARM), (ARM, HALF), (-ARM, HALF), (-ARM, ARM),
                  (-HALF, ARM), (-HALF, -ARM), (-ARM, -ARM)], h=0.8, out=0.3)
for (x0, y0), (x1, y1) in (((-ARM, -HALF), (ARM, -HALF)), ((HALF, -ARM), (HALF, ARM)), ((ARM, HALF), (-ARM, HALF)), ((-HALF, ARM), (-HALF, -ARM))):
    K.pilasters(x0, y0, x1, y1, 6, 0.8, BODY - 0.9, w=0.8, out=0.35, role='trim', capitals=False)  # the arms' end walls
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = uy, -ux
    for c in range(6):                                                                            # bands of little windows between them
        u = length * (c + 0.5) / 6
        lo = 2.0
        if ny < 0 and 1 <= c <= 4:                                                                # over the porch's roof on the front
            lo = 13.0
        for r_ in range(int((BODY - 1.6 - lo) // 1.35)):
            K.opening(glass_role(), x0 + ux * u, y0 + uy * u, lo + r_ * 1.35, 1.6, 0.9, nx, ny, 'rect', 0.2)
for sx in (-1.0, 1.0):                                                                            # the arms' side walls and the corners' walls
    for sy in (-1.0, 1.0):
        for k in range(3):
            u = ARM + 2.0 + 3.0 * k
            K.opening(glass_role(), sx * u, sy * HALF, 4.0, 1.0, 5.0, 0.0, sy, 'rect', 0.2)
            K.opening(glass_role(), sx * HALF, sy * u, 4.0, 1.0, 5.0, sx, 0.0, 'rect', 0.2)

# ------------------------------------------------------------------ the west porch
PY = -HALF - 4.5
K.box('trim', -10.5, PY - 0.6, 10.5, -HALF + 0.2, 12.0, 13.0)
for x in (-9.0, -3.0, 3.0, 9.0):
    K.box('concrete', x - 0.65, PY - 0.3, x + 0.65, PY + 1.0, -0.2, 12.0)
for x in (-6.0, 0.0, 6.0):
    K.opening('door', x, -HALF, 0.0, 3.2, 6.5, 0.0, -1.0, 'rect', 0.3)
    K.opening('trim', x, -HALF, 6.5, 3.6, 0.5, 0.0, -1.0, 'rect', 0.3)
for k in range(5):                                                                                # steps up to it
    K.box('trim', -11.0, PY - 0.6 - 0.9 * (k + 1), 11.0, PY - 0.6 - 0.9 * k, -0.2, 0.75 - 0.15 * (k + 1))

# ------------------------------------------------------------------ the lantern tower
SQ = octagon(22.0, cut=3.6)
tier(SQ, 23.0, 42.0, 0.8, 1.0, 1.3)
O1, O2, O3 = octagon(19.0), octagon(16.0), octagon(13.0)
tier(O1, 42.0, 60.0, 0.8, 1.0, 1.25)
tier(O2, 60.0, 75.0, 0.75, 0.95, 1.2)
tier(O3, 75.0, 88.0, 0.7, 0.9, 1.15)
K.spire(0.0, 0.0, 88.0, 5.2, 19.0, M['lhConcrete'], sides=8, finial='cross', finial_mat=M['iron'], bands=(0.25, 0.55), band_mat=M['lhTrim'], name='spire')

# ------------------------------------------------------------------ the square: its paving and allée, lawns, rows of trees, lamps and people
slab('apron', M['lhPave'], [PL.xy(x, y) for x, y in ((-27.0, -31.0), (27.0, -31.0), (27.0, 27.0), (-27.0, 27.0))], G - 0.003, G, margin=0.005)
slab('allee', M['lhPave'], [PL.xy(x, y) for x, y in ((-12.0, -100.0), (12.0, -100.0), (12.0, -30.5), (-12.0, -30.5))], G - 0.003, G, margin=0.005)
for sx in (-1.0, 1.0):
    for y in range(-66, -33, 8):
        x = 15.0
        if PL.r(sx * x, y) + 3.0 < PL.reach - 0.5:
            tree(f'row{sx:+.0f}{y}', *PL.xy(sx * x, y), h=9.0 * S, r=2.4 * S, mat='leaf')
    for y in (-60.0, -48.0, -36.0):
        K.lamp(sx * 11.0, y, h=6.0)
for x, y in ((-40.0, -44.0), (40.0, -44.0), (-34.0, -54.0), (34.0, -54.0), (-48.0, -24.0), (48.0, -24.0), (-52.0, 2.0), (52.0, 2.0), (-40.0, 30.0),
             (40.0, 30.0), (-20.0, 44.0), (20.0, 44.0), (0.0, 50.0), (-36.0, 12.0), (36.0, 12.0)):
    if PL.r(x, y) + 3.5 < PL.reach - 0.5:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(9.0, 11.0) * S, r=3.4 * S, mat=rng.choice(('leaf', 'leafDark')))
K.people([(rng.uniform(-10.0, 10.0), rng.uniform(-66.0, -31.0)) for _ in range(16)] + [(rng.uniform(-25.0, 25.0), rng.uniform(-30.0, -26.0)) for _ in range(6)],
         PL.people_scale(), seed=433)

mats = {'concrete': M['lhConcrete'], 'trim': M['lhTrim'], 'door': M['door'], 'iron': M['iron'], 'lampGlass': M['white'], 'dark': M['shadow']}
mats.update({role: M[f'lh{role}'] for role in GLASS})
K.build(mats)

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('le-havre')
