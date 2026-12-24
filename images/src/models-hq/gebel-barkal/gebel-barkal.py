# Gebel Barkal in the high-quality look (hq.py, parts.py), laid out in metres: the holy mountain of
# Napata in Sudan kept to a low edge of its sandstone cliff at the back, and at its foot what was
# built there. The royal pyramids of the Napatan and Meroitic kings, steep in the Nubian way, of
# stepped courses of brown sandstone between smooth corner mouldings, flat-topped, one worn down to
# a stump; against the front of each its offering chapel, a little pylon with battered towers and a
# cornice round its doorway, and the room behind. Beside them the great temple of Amun, of big
# sandstone blocks worn at the tops of its walls: the avenue of rams on their plinths, the stone worn to shapeless lumps, leading to the first pylon, its two
# battered towers ruined to an uneven top, with their corner mouldings and the tall recesses for the
# flagpoles; the first court inside its broken walls with the stumps of its colonnade; the second
# pylon; the hypostyle hall with columns of stone drums, some standing to their palm capitals, some
# broken off; the granite altar among them; the sanctuary's rooms behind; the paving; fallen
# blocks. The desert sand round it, the track up the avenue, doum palms, and visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P gebel-barkal.py -- gebel-barkal-1024.png 1024 gebel-barkal.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(0.0, 1.0))
S = PL.S
TX = -8.0                                              # the temple's axis
YP1, YP2 = -11.5, 1.0                                  # the fronts of its first and second pylons
CLIFF = 20.3                                           # where the mountain's foot rises at the back
rng = random.Random(1932)

M['gbSand'] = material('gbSand', '#eed9a2', 0.95, vary='#e8d196', vary_scale=30, bump=0.25, bump_scale=500)
M['gbTrack'] = material('gbTrack', '#ddc896', 0.95, vary='#d4be8b', vary_scale=40, bump=0.3, bump_scale=400)
M['gbCliff'] = material('gbCliff', '#86684b', 0.95, vary='#735840', vary_scale=6, bump=0.8, bump_scale=120)
M['gbPyr'] = cavity(material('gbPyr', '#9d6d42', 0.95, vary='#8f633b', vary_scale=7, bump=0.4, bump_scale=160), 0.04, 0.45)
M['gbTorus'] = cavity(material('gbTorus', '#bb8e5b', 0.9, vary='#b18552', vary_scale=10, bump=0.2, bump_scale=200), 0.03, 0.5)
M['gbStone'] = cavity(ashlar('gbStone', '#ac7a49', '#efe6d8', '#a37243', 2.1, 0.95, S), 0.03, 0.45)
M['gbWorn'] = cavity(material('gbWorn', '#9e7148', 0.95, vary='#8f663f', vary_scale=5, bump=0.9, bump_scale=120), 0.04, 0.45)
M['gbDrum'] = cavity(material('gbDrum', '#b07e4c', 0.95, vary='#a47446', vary_scale=8, bump=0.4, bump_scale=160), 0.03, 0.45)
M['gbPave'] = cavity(ashlar('gbPave', '#d3b98f', '#e6ddcc', '#ccb288', 1.2, 0.9, S), 0.03, 0.5)
for name, shade in (('gbStone', 0.9), ('gbPave', 0.94)):   # big blocks a little varied, their joints fine and near the stone's colour
    for nd in M[name].node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeTexBrick':
            nd.inputs['Color2'].default_value = (shade, shade * 0.99, shade * 0.98, 1.0)
            nd.inputs['Mortar Size'].default_value = 0.04 * S
M['gbGranite'] = cavity(material('gbGranite', '#55504b', 0.5, vary='#4a4642', vary_scale=40, bump=0.2, bump_scale=400), 0.02, 0.5)
M['gbShade'] = material('gbShade', '#2f2923', 0.9)
M['gbPalm'] = material('gbPalm', '#5d8a3a', 0.7, vary='#6c9844', vary_scale=30)


# ------------------------------------------------------------------ the ground: the sand, the track up the avenue, the foot of the cliff at the back
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def height_m(X, Y):
    return 2.2 * smooth((Y - CLIFF) / 1.0) * (0.85 + 0.15 * math.sin(X / 1.7)) + 0.4 * smooth((Y - CLIFF - 1.5) / 2.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > CLIFF + 0.3:
        return 2
    if abs(X - TX) < 2.3 and Y < YP1:
        return 1
    return 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['gbSand'], M['gbTrack'], M['gbCliff']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def skin(role, rings):
    """Joins outline rings (x, y, z points in metres) into one solid, its two end rings capped."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(*q)) for q in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])


# ------------------------------------------------------------------ the pyramids and their offering chapels
def chapel(cx, yf):
    """The offering chapel against a pyramid's front face (at yf, facing -y): its little pylon of two
    battered towers round the doorway, their cornices, the lintel, and the room behind."""
    K.box('stone', cx - 1.5, yf - 3.0, cx + 1.5, yf + 0.6, -0.3, 3.0)                  # the room
    for sd in (-1, 1):                                                     # the pylon's towers
        pts = [(cx + sd * 0.55, -0.3), (cx + sd * 2.2, -0.3), (cx + sd * 1.9, 3.8), (cx + sd * 0.55, 3.8)]
        K.prism_y('stone', yf - 4.0, yf - 3.0, pts if sd > 0 else pts[::-1])
        xa, xb = sorted((cx + sd * 0.5, cx + sd * 2.05))
        K.box('torus', xa, yf - 4.15, xb, yf - 2.95, 3.45, 3.9)                     # its cornice
    K.box('stone', cx - 0.6, yf - 3.95, cx + 0.6, yf - 3.05, 2.4, 3.3)                 # the lintel
    K.box('shade', cx - 0.5, yf - 3.05, cx + 0.5, yf - 2.95, 0.0, 2.35)                # the dark of the doorway


def pyramid(cx, cy, base, height, courses_left=None, with_chapel=True):
    """A steep Nubian pyramid of stepped courses, its corners drawn up in smooth mouldings, its top
    flat; `courses_left` cuts it down to a ruined stump of that many courses."""
    ch = 0.5
    n = int(height / ch)
    step = (base / 2 - 0.55) / n
    built = n if courses_left is None else courses_left
    for k in range(built):
        h = base / 2 - step * k
        K.box('pyr', cx - h, cy - h, cx + h, cy + h, -0.3 if k == 0 else ch * k, ch * (k + 1))
    top = ch * built
    for sx in (-1, 1):                                                     # the corner mouldings
        for sy in (-1, 1):
            h0, h1 = base / 2 - 0.05, base / 2 - step * built + 0.05
            bar('gbCorner', M['gbTorus'], PL.p(cx + sx * h0, cy + sy * h0, 0.0), PL.p(cx + sx * h1, cy + sy * h1, top - 0.1), 0.4 * S)
    if courses_left is not None:                                           # the broken top of a stump
        h = base / 2 - step * built
        for k in range(5):
            u, v = rng.uniform(-h + 0.6, h - 0.6), rng.uniform(-h + 0.6, h - 0.6)
            K.turned_box('worn', cx + u, cy + v, 0.9, 0.6, top - 0.2, top + 0.25 + 0.1 * k, rng.uniform(0.0, 1.5))
    if with_chapel:
        chapel(cx, cy - base / 2)


pyramid(11.0, 9.0, 10.0, 15.5)
pyramid(18.0, -3.0, 7.5, 11.5)
pyramid(9.0, -8.0, 7.0, 10.0)
pyramid(3.0, 17.0, 6.5, 9.0)
pyramid(19.2, 8.0, 5.0, 7.0, courses_left=6, with_chapel=False)


# ------------------------------------------------------------------ the temple of Amun
def tower(x0, x1, yf, depth, h, batter, outer):
    """One tower of a pylon: its front, back and outer side battered in as they rise (the side on
    the gateway upright), its corner mouldings, the tall recesses for the flagpoles up its front,
    and its ruined top."""
    ox0, ox1 = (x0 + batter, x1) if outer < 0 else (x0, x1 - batter)
    skin('stone', [[(x0, yf, -0.3), (x1, yf, -0.3), (x1, yf + depth, -0.3), (x0, yf + depth, -0.3)],
                   [(ox0, yf + batter, h), (ox1, yf + batter, h), (ox1, yf + depth - batter, h), (ox0, yf + depth - batter, h)]])
    xo, xt = (x0, ox0) if outer < 0 else (x1, ox1)
    for ya, yt in ((yf, yf + batter), (yf + depth, yf + depth - batter)):
        bar('gbPylonCorner', M['gbTorus'], PL.p(xo, ya, 0.0), PL.p(xt, yt, h - 0.4), 0.45 * S)
    for f in (0.3, 0.7):                                                   # the flagpole recesses
        x = x0 + (x1 - x0) * f
        z0, z1 = 0.4, h - 1.2
        ring = [(x - 0.35, yf + batter * z0 / h - 0.04, z0), (x + 0.35, yf + batter * z0 / h - 0.04, z0),
                (x + 0.35, yf + batter * z1 / h - 0.04, z1), (x - 0.35, yf + batter * z1 / h - 0.04, z1)]
        skin('shade', [ring, [(px, py + 0.1, pz) for px, py, pz in ring]])
    for k in range(int((x1 - x0) / 1.4)):                                  # the ruined top
        x = ox0 + 0.7 + 1.4 * k
        if x < ox1 - 0.6:
            K.box('worn', x - 0.6, yf + batter + 0.3 + rng.uniform(0.0, 0.5), x + 0.6, yf + depth - batter - 0.3 - rng.uniform(0.0, 0.5),
                  h - 0.1, h + rng.uniform(0.25, 1.1))


def pylon(yf, half, gate, depth, h, batter):
    tower(TX - half, TX - gate, yf, depth, h, batter, -1)
    tower(TX + gate, TX + half, yf, depth, h, batter, 1)
    K.box('stone', TX - gate - 0.05, yf + batter + 0.2, TX + gate + 0.05, yf + depth - batter - 0.2, -0.3, 0.32)  # the threshold


def column(x, y, h, capital):
    """A column of sandstone drums on its round base; whole, it ends in a palm capital under its
    square abacus."""
    shaft = h - 1.45 if capital else h
    prof = [(0.95, 0.0), (0.95, 0.32), (0.74, 0.34)]
    z = 0.34 + 0.85
    while z < shaft - 0.3:
        prof += [(0.74, z - 0.04), (0.7, z), (0.74, z + 0.04)]
        z += 0.85
    if capital:
        prof += [(0.74, shaft), (0.84, shaft + 0.35), (1.02, shaft + 0.8), (1.16, shaft + 1.12), (1.16, shaft + 1.22), (0.02, shaft + 1.24)]
        K.box('stone', x - 0.68, y - 0.68, x + 0.68, y + 0.68, shaft + 1.18, h)
    else:
        prof += [(0.74, shaft), (0.02, shaft + 0.02)]
    lathe('gbColumn', M['gbDrum'], [(r * S, z * S) for r, z in prof], PL.p(x, y, 0.0), segs=28)


def wall(x0, y0, x1, y1, lo, hi):
    """A ruined wall along x or along y, in lengths broken to different heights."""
    along_x = (x1 - x0) > (y1 - y0)
    length = (x1 - x0) if along_x else (y1 - y0)
    n = max(1, round(length / 1.8))
    for k in range(n):
        a, b = k / n, (k + 1) / n
        top = rng.uniform(lo, hi) + 0.03 * k
        if along_x:
            K.box('stone', x0 + (x1 - x0) * a, y0 - 0.02 * (k % 2), x0 + (x1 - x0) * b, y1 + 0.02 * (k % 2), -0.3, top)
            K.box('worn', x0 + (x1 - x0) * a - 0.03, y0 - 0.02 * (k % 2) - 0.03, x0 + (x1 - x0) * b + 0.03, y1 + 0.02 * (k % 2) + 0.03, top - 0.3, top + 0.03)
        else:
            K.box('stone', x0 - 0.02 * (k % 2), y0 + (y1 - y0) * a, x1 + 0.02 * (k % 2), y0 + (y1 - y0) * b, -0.3, top)
            K.box('worn', x0 - 0.02 * (k % 2) - 0.03, y0 + (y1 - y0) * a - 0.03, x1 + 0.02 * (k % 2) + 0.03, y0 + (y1 - y0) * b + 0.03, top - 0.3, top + 0.03)


K.box('pave', TX - 8.6, YP1 + 2.0, TX + 8.6, 13.6, -0.3, 0.12)              # the paving
pylon(YP1, 9.0, 1.6, 2.6, 4.8, 0.45)
pylon(YP2, 7.5, 1.4, 1.7, 3.6, 0.3)
for sd in (-1, 1):                                                         # the first court's walls and colonnade
    xa = TX + sd * 8.0
    wall(min(xa, xa + sd * 1.0), YP1 + 2.5, max(xa, xa + sd * 1.0), YP2, 1.1, 2.6)
    for y in (-7.6, -5.4, -3.2, -1.0):
        column(TX + sd * 6.0, y, rng.uniform(0.9, 2.9), False)
for sd in (-1, 1):                                                         # the hypostyle hall's walls
    xa = TX + sd * 7.0
    wall(min(xa, xa + sd * 0.9), YP2 + 1.6, max(xa, xa + sd * 0.9), 9.6, 1.8, 3.2)
for y in (4.2, 6.2, 8.2):                                                  # its columns
    for c in (1.8, 4.6):
        for sd in (-1, 1):
            whole = c < 3.0 or (y == 6.2 and sd < 0)
            column(TX + sd * c, y, 7.2 if whole else rng.uniform(1.4, 3.6), whole)
K.box('granite', TX - 0.8, 6.6, TX + 0.8, 7.8, 0.1, 1.45)                    # the granite altar
K.box('granite', TX - 0.95, 6.45, TX + 0.95, 7.95, 1.4, 1.62)
wall(TX - 5.0, 9.6, TX - 1.0, 10.4, 2.2, 3.0)                                # the sanctuary: its front wall either side of the door
wall(TX + 1.0, 9.6, TX + 5.0, 10.4, 2.2, 3.0)
for sd in (-1, 1):
    xa = TX + sd * 5.0
    wall(min(xa, xa + sd * 0.8), 10.4, max(xa, xa + sd * 0.8), 13.6, 2.0, 3.0)
    xb = TX + sd * 1.6
    wall(min(xb, xb + sd * 0.6), 10.4, max(xb, xb + sd * 0.6), 13.0, 1.6, 2.4)
wall(TX - 5.0, 13.0, TX + 5.0, 13.8, 2.2, 3.1)
K.box('shade', TX - 1.0, 12.9, TX + 1.0, 13.0, 0.12, 1.9)                    # the dark of the inner shrine's door
for k in range(9):                                                         # fallen blocks round the temple
    x, y = rng.choice(((TX - 9.6, rng.uniform(-8.0, 9.0)), (TX + 9.6, rng.uniform(-8.0, 9.0)), (TX + rng.uniform(-6.0, 6.0), 14.6)))
    K.turned_box('worn', x, y, rng.uniform(0.8, 1.4), rng.uniform(0.5, 0.8), -0.2, rng.uniform(0.35, 0.65), rng.uniform(0.0, 3.0))

for y in (-19.0, -16.8, -14.6):                                            # the avenue of rams, worn to lumps on their plinths
    for sd in (-1, 1):
        x = TX + sd * 3.6
        K.box('stone', x - 1.25, y - 0.6, x + 1.25, y + 0.6, -0.3, 0.85)
        K.box('torus', x - 1.32, y - 0.67, x + 1.32, y + 0.67, 0.8, 0.95)
        lathe('gbRamBody', M['gbWorn'], [(r * S, z * S) for r, z in ((0.5, 0.0), (0.5, 0.3), (0.42, 0.6), (0.24, 0.8), (0.02, 0.86))],
              PL.p(x + sd * 0.2, y, 0.93), segs=20, sx=2.0)
        lathe('gbRamHead', M['gbWorn'], [(r * S, z * S) for r, z in ((0.3, 0.0), (0.3, 0.5), (0.18, 0.72), (0.02, 0.78))],
              PL.p(x - sd * 0.75, y, 0.95), segs=16, sx=1.3)

# ------------------------------------------------------------------ the foot of the cliff, the palms, visitors
for x in (-11.5, -6.5, -2.5, 7.5, 12.0):
    K.turned_box('cliff', x, CLIFF + 0.4, rng.uniform(1.2, 2.2), rng.uniform(0.9, 1.5), -0.2, rng.uniform(0.7, 1.4), rng.uniform(0.0, 3.0))
for k, (x, y, h) in enumerate(((-13.0, 15.5, 9.5), (-8.5, 17.5, 10.5))):
    K.palm(x, y, h, name=f'doumPalm{k}')
K.people([(TX + 0.8, -17.5), (TX - 0.9, -13.6), (TX + 2.0, -5.5), (TX - 2.6, 5.2), (8.4, -17.5), (17.0, -12.4)], PL.people_scale(), seed=1932)
K.build({'pyr': M['gbPyr'], 'torus': M['gbTorus'], 'stone': M['gbStone'], 'worn': M['gbWorn'], 'pave': M['gbPave'],
         'granite': M['gbGranite'], 'shade': M['gbShade'], 'cliff': M['gbCliff'], 'palm': M['gbPalm']})
render('gebel-barkal')
