# Trajan's Arch at Timgad, Algeria, in the high-quality look (hq.py, parts.py), laid out in metres: the
# triple arch of golden sandstone at the west end of the decumanus of Thamugadi, the town Trajan founded in
# 100. Its big middle arch for wheels and the two smaller ones for those on foot, each in its moulded
# archivolt springing from imposts; on each face four fluted Corinthian columns on tall pedestals, the
# entablature breaking forward over each of them; over the side arches the niches in their frames under
# curved pediments; the attic and its cornice. The decumanus runs through it on its great paving slabs,
# rutted by wheels, its colonnade's broken shafts and bases standing along it, the low walls of the town's
# grid behind them; dry grass and people.
# Run: blender -b --factory-startup -P timgad.py -- timgad-1024.png 1024 timgad.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(100)
PL = Plan(0.104, origin=(0.0, 0.0))
S = PL.S
M['tgGrass'] = material('tgGrass', '#bdb36c', 0.9, vary='#a3aa5c', vary_scale=5, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['tgGrass']   # hq.py paints the rim as the ground meeting it
M['tgStone'] = cavity(ashlar('tgStone', '#d8b37d', '#c19a66', '#cfa871', 1.0, 0.5, S, rough=0.85), 0.02, 0.45)
M['tgTrim'] = cavity(material('tgTrim', '#e4c793', 0.75, vary='#d7b880', vary_scale=14, bump=0.15, bump_scale=200), 0.015, 0.45)
M['tgShaft'] = cavity(material('tgShaft', '#d9b884', 0.7, vary='#caa772', vary_scale=10, bump=0.12, bump_scale=160), 0.02, 0.5)
M['tgPave'] = ashlar('tgPave', '#c3b8a5', '#8f8676', '#b4a994', 1.5, 1.0, S, rough=0.8)
M['tgRut'] = material('tgRut', '#9d9483', 0.85)
M['tgRuin'] = cavity(masonry('tgRuin', '#c9aa7e', '#9b8260', scale=26.0, rough=0.9, vary='#bb9b70'), 0.02, 0.45)
M['tgShade'] = material('tgShade', '#5c4630', 0.9)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

HW, HD = 6.1, 2.0                 # the arch's half width and half depth
ZE, ZA = 9.0, 12.2                # the entablature's foot and the attic's top
OPEN = [(0.0, 3.8, 7.0), (-4.05, 1.9, 4.4), (4.05, 1.9, 4.4)]          # the arches: middle, width, height


def intrados(cx, w, h, n=16):
    return [(cx + w / 2 * math.cos(math.pi * k / n), h - w / 2 + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]


def fluted(x, y, z0, z1, r, flutes=20):
    """A fluted shaft: its outline a ring of flutes between fillets."""
    pts = []
    for k in range(flutes * 2):
        a = 2 * math.pi * k / (flutes * 2)
        rr = r if k % 2 == 0 else r * 0.9
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    K.solid('shaft', pts, z0, z1)


def corinthian(x, y, z, r, name):
    """A Corinthian capital: the bell, two rows of acanthus leaves, the volutes and the abacus."""
    lathe(name, M['tgTrim'], [(r * S, 0.0), (r * 1.05 * S, 0.35 * S), (r * 1.3 * S, 0.75 * S), (r * 1.45 * S, 0.95 * S), (0.0, 0.95 * S)], PL.p(x, y, z),
          segs=20, smooth=True)
    for row, (rr, zz, size) in enumerate(((r * 1.08, 0.18, 0.2), (r * 1.25, 0.5, 0.2))):
        for k in range(8):
            a = 2 * math.pi * (k + 0.5 * row) / 8
            K.blob('trim', x + rr * math.cos(a), y + rr * math.sin(a), z + zz, size, 1.6)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        K.blob('trim', x + r * 1.42 * math.cos(a), y + r * 1.42 * math.sin(a), z + 0.82, 0.17, 1.0)
    ab = r * 1.6
    K.box('trim', x - ab, y - ab, x + ab, y + ab, z + 0.95, z + 1.2)


# ------------------------------------------------------------------ the decumanus, its ruts, the colonnade's remains, the town's walls
slab('decumanus', M['tgPave'], [PL.xy(x, y) for x, y in ((-6.6, -20.0), (6.6, -20.0), (6.6, 20.0), (-6.6, 20.0))], G - 0.002, G + 0.0012, margin=0.006)
for u in (-0.9, 0.9):
    slab(f'rut{u:.0f}', M['tgRut'], [PL.xy(x, y) for x, y in ((u - 0.12, -20.0), (u + 0.12, -20.0), (u + 0.12, 20.0), (u - 0.12, 20.0))], G - 0.001, G + 0.0016,
         margin=0.006, ground=False)
for s in (-1, 1):
    for y in [-12.6 + 2.9 * k for k in range(10)]:
        if abs(y) < HD + 1.6 or PL.r(s * 7.6, y) > PL.reach - 1.2:
            continue
        x = s * 7.6
        K.box('ruin', x - 0.55, y - 0.55, x + 0.55, y + 0.55, -0.2, 0.55)
        h = rng.choice((0.6, 1.2, 2.2, 3.4, 4.6))
        fluted(x, y, 0.55, 0.55 + h, 0.34, flutes=14)
        if h > 4.0:
            corinthian(x, y, 0.55 + h, 0.34, f'colCap{s}{y:.0f}')
    for y0, y1 in ((-12.8, -4.0), (4.0, 12.8)):                                         # the shops' back wall and their cross walls
        for k in range(int((y1 - y0) / 1.0)):
            ya = y0 + k * 1.0
            if PL.r(s * 10.0, ya + 0.5) < PL.reach - 0.8:
                K.box('ruin', min(s * 9.7, s * 10.4), ya, max(s * 9.7, s * 10.4), ya + 1.0, -0.2, rng.uniform(0.5, 1.6))
        for y in [y0 + 2.9 * k for k in range(4)]:
            if PL.r(s * 9.0, y) < PL.reach - 0.8:
                K.box('ruin', min(s * 8.2, s * 9.8), y - 0.3, max(s * 8.2, s * 9.8), y + 0.3, -0.2, rng.uniform(0.4, 1.1))

# ------------------------------------------------------------------ the arch's body: piers, the walls over the openings, the attic
edges = [-HW, -5.0, -3.1, -1.9, 1.9, 3.1, 5.0, HW]
for xa, xb in zip(edges[0::2], edges[1::2]):
    K.box('stone', xa, -HD, xb, HD, -0.2, ZE)
for cx, w, h in OPEN:
    K.prism_y('stone', -HD, HD, intrados(cx, w, h)[::-1] + [(cx + w / 2, ZE), (cx - w / 2, ZE)])
K.box('stone', -HW, -HD, HW, HD, ZE - 0.01, ZE + 1.765)                                # the entablature's core, its top over the cornice's
K.box('stone', -HW + 0.4, -HD + 0.3, HW - 0.4, HD - 0.3, ZE + 1.6, ZA)                  # the attic
K.cornice('trim', [(-HW + 0.4, -HD + 0.3), (HW - 0.4, -HD + 0.3), (HW - 0.4, HD - 0.3), (-HW + 0.4, HD - 0.3)], ZA + 0.05, out=0.5, h=0.7)
OUT = [(-HW, -HD), (HW, -HD), (HW, HD), (-HW, HD)]
K.plinth('trim', OUT, h=0.6, out=0.25)
K.band('trim', OUT, ZE - 0.01, ZE + 0.55, 0.12)                                          # the architrave
K.band('stone', OUT, ZE + 0.55, ZE + 1.1, 0.06)                                          # the frieze
K.cornice('trim', OUT, ZE + 1.75, out=0.75, h=0.7)
for ny in (-1.0, 1.0):
    yf = ny * HD
    for cx, w, h in OPEN:                                                                # the archivolts and imposts
        K.relief('trim', cx, yf, 0.0, ny, -0.1, 0.22, [(u, v) for u, v in Kit.arch_band(w + 0.9, h + 0.45, w, h, 'round')])
        for s in (-1, 1):
            K.relief('trim', cx + s * (w / 2 + 0.3), yf, 0.0, ny, -0.1, 0.25, [(-0.42, h - w / 2 - 0.35), (0.42, h - w / 2 - 0.35), (0.42, h - w / 2), (-0.42, h - w / 2)])
        K.relief('trim', cx, yf, 0.0, ny, -0.1, 0.4, [(-0.3, h - 0.25), (0.3, h - 0.25), (0.22, h + 0.45), (-0.22, h + 0.45)])     # the keystone
    for s in (-1, 1):                                                                    # the niches over the side arches, their curved pediments
        x = s * 4.05
        K.opening('trim', x, yf, 5.35, 1.6, 2.6, 0.0, ny, 'rect', 0.3)
        K.opening('niche', x, yf, 5.55, 1.1, 2.2, 0.0, ny, 'round', 0.42)
        K.relief('trim', x, yf, 0.0, ny, -0.1, 0.4, [(-1.05, 5.05), (1.05, 5.05), (1.05, 5.35), (-1.05, 5.35)])
        arc = [(1.25 * math.cos(math.pi * k / 10), 8.05 + 0.55 * math.sin(math.pi * k / 10)) for k in range(11)]
        K.relief('trim', x, yf, 0.0, ny, -0.1, 0.45, [(-1.25, 7.95)] + [(1.25, 7.95)] + arc)
    for x in (-5.55, -2.5, 2.5, 5.55):                                                   # the columns on their pedestals
        yc = yf + ny * 0.75
        K.box('stone', x - 0.75, min(yf, yc + ny * 0.75), x + 0.75, max(yf, yc + ny * 0.75), -0.2, 2.2)
        K.band('trim', [(x - 0.75, yc - 0.75), (x + 0.75, yc - 0.75), (x + 0.75, yc + 0.75), (x - 0.75, yc + 0.75)], -0.2, 0.45, 0.14)
        K.band('trim', [(x - 0.75, yc - 0.75), (x + 0.75, yc - 0.75), (x + 0.75, yc + 0.75), (x - 0.75, yc + 0.75)], 1.95, 2.25, 0.16)
        lathe(f'base{x:.1f}{ny:.0f}', M['tgTrim'], [(0.58 * S, 0.0), (0.58 * S, 0.15 * S), (0.5 * S, 0.3 * S), (0.46 * S, 0.45 * S), (0.0, 0.45 * S)],
              PL.p(x, yc, 2.2), segs=20, smooth=True)
        fluted(x, yc, 2.6, ZE - 1.15, 0.42)
        corinthian(x, yc, ZE - 1.2, 0.42, f'cap{x:.1f}{ny:.0f}')
        K.box('trim', x - 0.75, min(yf, yc + ny * 0.75), x + 0.75, max(yf, yc + ny * 0.75), ZE - 0.01, ZE + 0.55)          # the entablature breaking forward
        K.box('stone', x - 0.72, min(yf, yc + ny * 0.72), x + 0.72, max(yf, yc + ny * 0.72), ZE + 0.55, ZE + 1.1)
        K.box('trim', x - 0.95, min(yf, yc + ny * 0.95), x + 0.95, max(yf, yc + ny * 0.95), ZE + 1.1, ZE + 1.79)
for sx in (-1, 1):                                                                       # the ends: pilasters and a panel
    K.pilasters(sx * HW, -sx * (HD - 0.3), sx * HW, sx * (HD - 0.3), 1, 2.2, ZE - 0.1, w=0.8, out=0.25, role='trim')
    K.opening('trim', sx * HW, 0.0, 3.4, 1.6, 3.8, float(sx), 0.0, 'rect', 0.2)

# ------------------------------------------------------------------ people
K.people([(rng.uniform(-3.0, 3.0), rng.uniform(-11.0, -4.5)) for _ in range(5)] + [(rng.uniform(-2.0, 2.0), rng.uniform(4.5, 9.0)) for _ in range(2)],
         PL.people_scale(1.2), seed=100)

K.build({'stone': M['tgStone'], 'trim': M['tgTrim'], 'shaft': M['tgShaft'], 'ruin': M['tgRuin'], 'niche': M['tgShade']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('timgad')
