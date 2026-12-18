# Chūson-ji in the high-quality look (hq.py, parts.py), laid out in metres: the temple of the Northern
# Fujiwara at Hiraizumi. The Konjikidō of 1124, the little Golden Hall covered inside and out in gold leaf,
# on its platform under its pyramid roof with the jewel on top, its veranda, doors and eave brackets gilt,
# drawn in the open, out of the hall built round it to shelter it, so it shows, its fence round it; the Main Hall with its great hip-and-gable roof of grey tiles,
# its dark posts, white walls and lattice doors on a stone base with a stair; the gravel and moss, the
# stone lanterns along the path, and the tall old cedars of the avenue up the hill.
# Run: blender -b --factory-startup -P chusonji.py -- chusonji-1024.png 1024 chusonji.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline, wood_material

setup(top='grass')
rng = random.Random(1124)
PL = Plan(0.064, origin=(1.0, 1.5))
S = PL.S
M['csGold'] = material('csGold', '#e6b84a', 0.25, vary='#d9a63a', vary_scale=20, metallic=1.0)
M['csGoldDark'] = material('csGoldDark', '#c8952e', 0.3, vary='#b8862a', vary_scale=20, metallic=1.0)
M['csWood'] = wood_material('csWood', '#5d3f2a', '#3f2a1b')
M['csWoodLight'] = wood_material('csWoodLight', '#9b7a55', '#7a5c3d')
M['csWhite'] = cavity(material('csWhite', '#eeeae0', 0.7, vary='#e2ddd1', vary_scale=14, bump=0.05, bump_scale=160), 0.03, 0.5)
M['csTile'] = material('csTile', '#5d6266', 0.55, vary='#53585c', vary_scale=14, bump=0.08, bump_scale=200)
M['csCopper'] = material('csCopper', '#5f7f72', 0.5, vary='#557366', vary_scale=14, bump=0.06, metallic=0.2)
M['csStone'] = cavity(ashlar('csStone', '#a9a59c', '#b8b4ab', '#9b978e', 1.2, 0.5, S, rough=0.85), 0.03, 0.45)
M['csLantern'] = cavity(material('csLantern', '#9d998f', 0.85, vary='#8c887e', vary_scale=14, bump=0.3, bump_scale=200), 0.03, 0.45)
M['csGravel'] = material('csGravel', '#d4cfc2', 0.9, vary='#c6c0b2', vary_scale=60, bump=0.4, bump_scale=600)
M['csMoss'] = material('csMoss', '#5e8a3c', 0.9, vary='#527c34', vary_scale=8, bump=0.3, bump_scale=300)
M['csCedar'] = material('csCedar', '#2f5a33', 0.85, vary='#284e2c', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['csMoss']
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def posts(role, x0, y0, x1, y1, nx, ny, z0, z1, r=0.22):
    for i in range(nx + 1):
        for j in range(ny + 1):
            if 0 < i < nx and 0 < j < ny:
                continue
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            K.box(role, x - r, y - r, x + r, y + r, z0, z1)


def lattice_wall(x0, y0, x1, y1, nx, ny, z0, z1, bays, doors=()):
    """A wall between posts: white plaster panels, or lattice doors in the bays named."""
    length = math.hypot(x1 - x0, y1 - y0)
    for k in range(bays):
        t = (k + 0.5) / bays
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        w = length / bays - 0.5
        if k in doors:
            K.opening('woodLight', x, y, z0 + 0.4, w, z1 - z0 - 1.4, nx, ny, 'rect', 0.2)
            for j in range(1, 6):                                                                 # the lattice's bars
                K.opening('wood', x - ny * (-w / 2 + w * j / 6), y + nx * (-w / 2 + w * j / 6), z0 + 0.4, 0.06, z1 - z0 - 1.4, nx, ny, 'rect', 0.26)
            for j in range(1, 7):
                K.opening('wood', x, y, z0 + 0.4 + (z1 - z0 - 1.4) * j / 7, w, 0.06, nx, ny, 'rect', 0.26)
        else:
            K.opening('white', x, y, z0 + 0.4, w, z1 - z0 - 1.4, nx, ny, 'rect', 0.12)
        K.opening('wood', x, y, z1 - 0.9, w + 0.5, 0.25, nx, ny, 'rect', 0.2)                   # the tie beam


# ------------------------------------------------------------------ the Konjikidō, drawn in the open, out of the hall that shelters it
KX, KY = -5.0, -5.5
K.box('stone', KX - 5.0, KY - 4.0, KX + 5.0, KY + 6.0, -0.2, 0.55)                               # its stone platform and the fence round it
for (ax, ay, bx, by) in ((KX - 4.6, KY - 3.6, KX - 0.9, KY - 3.6), (KX + 0.9, KY - 3.6, KX + 4.6, KY - 3.6), (KX + 4.6, KY - 3.6, KX + 4.6, KY + 5.6),
                         (KX + 4.6, KY + 5.6, KX - 4.6, KY + 5.6), (KX - 4.6, KY + 5.6, KX - 4.6, KY - 3.6)):
    K.parapet([(ax, ay), (bx, by)], 0.55, closed=False, h=0.9, spacing=0.8, role='wood')
GH = 2.9
K.box('goldDark', KX - 3.4, KY - 2.4, KX + 3.4, KY + 4.4, 0.5, 1.4)                                # the hall's base, its stair and veranda
for j in range(4):
    K.box('goldDark', KX - 1.2, KY - 2.4 - (j + 1) * 0.3, KX + 1.2, KY - 2.4 - j * 0.3, 0.5, 1.4 - (j + 1) * 0.22)
K.parapet(rect(KX - 3.3, KY - 2.3, KX + 3.3, KY + 4.3)[1:] + rect(KX - 3.3, KY - 2.3, KX + 3.3, KY + 4.3)[:1], 1.4, closed=False, h=0.7, spacing=0.6,
          role='gold')
K.box('gold', KX - 2.7, KY - 1.7, KX + 2.7, KY + 3.7, 1.35, 1.4 + GH)
posts('goldDark', KX - 2.75, KY - 1.75, KX + 2.75, KY + 3.75, 3, 3, 1.35, 1.4 + GH, r=0.16)
for (x, y, nx, ny) in [(KX + u, KY - 1.7, 0.0, -1.0) for u in (-1.8, 0.0, 1.8)] + [(KX - 2.7, KY + 1.0 + u, -1.0, 0.0) for u in (-1.8, 0.0, 1.8)] \
        + [(KX + 2.7, KY + 1.0 + u, 1.0, 0.0) for u in (-1.8, 0.0, 1.8)]:
    K.opening('goldDark', x, y, 1.5, 1.4, 2.3, nx, ny, 'rect', 0.12)                               # its doors, and the bars of their panels
    K.opening('gold', x, y, 1.6, 0.12, 2.1, nx, ny, 'rect', 0.2)
    K.opening('gold', x, y, 2.6, 1.3, 0.1, nx, ny, 'rect', 0.2)
K.band('goldDark', rect(KX - 2.7, KY - 1.7, KX + 2.7, KY + 3.7), 1.4 + GH - 0.4, 1.4 + GH, 0.1)
for k in range(16):                                                                               # the brackets under its eaves
    e, j = divmod(k, 4)
    t = -2.25 + 1.5 * j
    x, y = ((KX + t, KY - 1.85), (KX + 2.85, KY + 1.0 + t), (KX - t, KY + 3.85), (KX - 2.85, KY + 1.0 - t))[e]
    K.box('goldDark', x - 0.25, y - 0.25, x + 0.25, y + 0.25, 1.4 + GH, 1.4 + GH + 0.35)
K.east_roof('goldRoof', M['csGold'], KX, KY + 1.0, 1.4 + GH + 0.3, 8.6, 8.6, 0.0, 2.8, 0.35, ridge_h=0.5, roll_r=0.12, roll_step=0.8)
lathe('goldJewel', M['csGold'], [(0.45 * S, 0.0), (0.5 * S, 0.3 * S), (0.2 * S, 0.6 * S), (0.42 * S, 0.9 * S), (0.3 * S, 1.3 * S), (0.0, 1.6 * S)],
      PL.p(KX, KY + 1.0, 1.4 + GH + 2.8), segs=12, smooth=True)

# ------------------------------------------------------------------ the Main Hall
MX, MY, MW, MD, MH = 7.5, 7.5, 16.0, 12.0, 6.0
MX0, MY0, MX1, MY1 = MX - MW / 2, MY - MD / 2, MX + MW / 2, MY + MD / 2
K.box('stone', MX0 - 1.4, MY0 - 1.4, MX1 + 1.4, MY1 + 1.4, -0.2, 1.0)
for j in range(5):                                                                                # its stair
    K.box('stone', MX - 3.0, MY0 - 1.4 - (j + 1) * 0.4, MX + 3.0, MY0 - 1.4 - j * 0.4, -0.2, 1.0 - (j + 1) * 0.2)
K.box('white', MX0 + 0.2, MY0 + 0.2, MX1 - 0.2, MY1 - 0.2, 1.0, MH)
posts('wood', MX0, MY0, MX1, MY1, 5, 4, 1.0, MH, r=0.28)
lattice_wall(MX0, MY0, MX1, MY0, 0.0, -1.0, 1.0, MH, 5, doors=(1, 2, 3))
lattice_wall(MX0, MY1, MX0, MY0, -1.0, 0.0, 1.0, MH, 4, doors=(1,))
lattice_wall(MX1, MY0, MX1, MY1, 1.0, 0.0, 1.0, MH, 4, doors=(2,))
K.band('wood', rect(MX0, MY0, MX1, MY1), MH - 0.7, MH + 0.1, 0.18)
K.box('wood', MX0 - 0.6, MY0 - 1.2, MX1 + 0.6, MY0 + 0.1, 1.0, 1.25)                              # the veranda's boards along the front
K.east_roof('mainRoof', M['csTile'], MX, MY, MH + 0.1, MW + 5.2, MD + 5.2, MW * 0.3, 5.6, 0.7, gable=0.55, gable_mat=M['csWood'])

# ------------------------------------------------------------------ the gravel, the path and its lanterns, the cedars, people
slab('gravel', M['csGravel'], [PL.xy(x, y) for x, y in rect(-14.0, -14.5, 18.0, 17.0)], G - 0.003, G + 0.0006, margin=0.006, ground=False)
for k, (x, y) in enumerate(((-11.5, -12.5), (1.5, -12.5), (-11.5, 2.0), (3.5, -4.5), (12.5, -4.5))):   # the stone lanterns
    K.box('lantern', x - 0.5, y - 0.5, x + 0.5, y + 0.5, 0.0, 0.35)
    lathe(f'lanternPost{k}', M['csLantern'], [(0.22 * S, 0.0), (0.2 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(x, y, 0.35), segs=10)
    K.box('lantern', x - 0.45, y - 0.45, x + 0.45, y + 0.45, 1.5, 1.7)
    K.box('lantern', x - 0.35, y - 0.35, x + 0.35, y + 0.35, 1.7, 2.3)
    K.opening('dark', x, y - 0.35, 1.85, 0.3, 0.3, 0.0, -1.0, 'round', 0.1)
    K.east_roof(f'lanternRoof{k}', M['csLantern'], x, y, 2.3, 1.5, 1.5, 0.0, 0.5, 0.15, rolls=False, ridge_h=0.2)
    K.blob('lantern', x, y, 2.85, 0.16, 1.3)
for k in range(14):                                                                               # the old cedars of the avenue, behind the halls
    if k < 4:
        x, y = -17.5 + (k % 2) * 2.0, 4.0 + k * 4.0
    else:
        x, y = -12.0 + (k - 4) * 4.0, 18.0 + (k % 2) * 1.5
    h = rng.uniform(17.0, 21.0)
    if PL.r(x, y) + 2.4 < PL.reach - 0.8:
        cylinder(f'cedarTrunk{k}', M['trunk'], 0.5 * S, h * 0.4 * S, PL.p(x, y, 0.0), segs=10, r2=0.35 * S)
        lathe(f'cedar{k}', M['csCedar'], [(0.0, h * 0.25 * S), (2.4 * S, h * 0.35 * S), (2.2 * S, h * 0.55 * S), (1.4 * S, h * 0.8 * S), (0.0, h * S)],
              PL.p(x, y, 0.0), segs=14, smooth=True)
K.people([(rng.uniform(-8.0, -2.0), rng.uniform(-14.0, -11.0)) for _ in range(3)] + [(MX + rng.uniform(-3.0, 3.0), MY0 - rng.uniform(4.0, 6.0)) for _ in range(2)],
         PL.people_scale(), seed=1124)

K.build({'gold': M['csGold'], 'goldDark': M['csGoldDark'], 'wood': M['csWood'], 'woodLight': M['csWoodLight'], 'white': M['csWhite'], 'stone': M['csStone'],
         'lantern': M['csLantern'], 'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('chusonji')
