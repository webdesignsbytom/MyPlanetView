# Ancient Merv in the high-quality look (hq.py, parts.py), laid out in metres: the Mausoleum of Sultan Sanjar,
# built about 1157, a cube of baked brick twenty-seven metres a side with its tall arched entrances, the
# gallery of arches round the top of the cube under a patterned cornice, the drum with its windows and the
# great brick dome; and the Great Kyz Kala, a keep of mud brick whose battered walls are ribbed from top to
# foot with deep half-round corrugations, its top worn down to the broken walls round its inner court.
# The two stand far apart in the oasis: here they are brought side by side, on the sand,
# with tracks, saxaul bushes, low mounds of the old city and people.
# Run: blender -b --factory-startup -P merv.py -- merv-1024.png 1024 merv.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='sand')
rng = random.Random(1157)
PL = Plan(0.038, origin=(-1.0, 2.5))
S = PL.S
M['mvBrick'] = cavity(banded(material('mvBrick', '#c9a274', 0.86, vary='#bb9468', vary_scale=24, bump=0.22, bump_scale=260), 'Z', 1.0 / (0.09 * S), 0.22), 0.03, 0.45)
M['mvBrick2'] = cavity(banded(material('mvBrick2', '#b98f62', 0.88, vary='#aa8257', vary_scale=24, bump=0.25, bump_scale=260), 'Z', 1.0 / (0.09 * S), 0.25), 0.03, 0.45)
M['mvPattern'] = cavity(chequer('mvPattern', '#d6b386', '#a98157', scale=1.0 / (0.32 * S), rough=0.85), 0.03, 0.45)
M['mvDome'] = cavity(banded(material('mvDome', '#c39b6d', 0.86, vary='#b38c61', vary_scale=24, bump=0.25, bump_scale=260), 'Z', 1.0 / (0.12 * S), 0.28), 0.03, 0.45)
M['mvRecess'] = material('mvRecess', '#8a6a49', 0.92)
M['mvMud'] = cavity(material('mvMud', '#c19a6d', 0.96, vary='#ad875c', vary_scale=14, bump=0.6, bump_scale=200), 0.03, 0.4)
M['mvMud2'] = material('mvMud2', '#b08a60', 0.96, vary='#9e7a52', vary_scale=14, bump=0.6, bump_scale=200)
M['mvTrack'] = material('mvTrack', '#d8c39d', 0.95, vary='#cbb48c', vary_scale=40, bump=0.2, bump_scale=400)
M['mvSaxaul'] = material('mvSaxaul', '#8a9a68', 0.9, vary='#7b8b5c', vary_scale=20, bump=0.4, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    """A rectangle's outline, anticlockwise, so each edge's outward normal is to its right."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def battered(role, x0, y0, x1, y1, z0, z1, inset):
    """A block whose walls lean in by `inset` metres from its foot to its top."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z1)) for x, y in rect(x0 + inset, y0 + inset, x1 - inset, y1 - inset)],
              [bm.verts.new(PL.p(x, y, z0)) for x, y in rect(x0, y0, x1, y1)])


# ------------------------------------------------------------------ the Mausoleum of Sultan Sanjar
SX, SY, SH = 13.0, -9.0, 13.5                  # its middle and half its side
X0, Y0, X1, Y1 = SX - SH, SY - SH, SX + SH, SY + SH
CUBE, GAL = 15.0, 22.0
OUT = rect(X0, Y0, X1, Y1)
K.box('brick', X0, Y0, X1, Y1, -0.2, GAL)
K.plinth('brick2', OUT, h=1.1, out=0.45)
K.string_course('pattern', OUT, CUBE, out=0.35, h=0.5)
K.cornice('pattern', OUT, GAL + 0.8, out=0.6, h=1.0)
K.band('brick2', OUT, GAL, GAL + 0.1, 0.05)
FACES = ((SX, Y0, 0.0, -1.0), (X0, SY, -1.0, 0.0), (SX, Y1, 0.0, 1.0), (X1, SY, 1.0, 0.0))
for k, (fx, fy, nx, ny) in enumerate(FACES):
    tx, ty = -ny, nx                                                                              # along the face
    # the tall arched entrance in its frame: piers and spandrel standing out round a deep pointed recess
    W, H, iw, ih = 9.0, 13.4, 5.4, 10.4
    for side in (-1, 1):
        K.relief('brick2', fx, fy, nx, ny, -0.1, 0.9, [(side * iw / 2, -0.2), (side * W / 2, -0.2), (side * W / 2, H), (side * iw / 2, H)])
    arch = list(reversed(window_outline(iw, ih, 'pointed')[2:]))
    K.relief('brick2', fx, fy, nx, ny, -0.1, 0.9, arch + [(iw / 2, H), (-iw / 2, H)])
    K.relief('pattern', fx + nx * 0.9, fy + ny * 0.9, nx, ny, -0.05, 0.12, Kit.arch_band(iw + 0.9, ih + 0.45, iw, ih, 'pointed'))
    K.relief('pattern', fx + nx * 0.9, fy + ny * 0.9, nx, ny, -0.05, 0.1, [(-W / 2 + 0.4, H - 1.6), (W / 2 - 0.4, H - 1.6), (W / 2 - 0.4, H - 0.5), (-W / 2 + 0.4, H - 0.5)])
    K.opening('recess', fx, fy, 0.0, iw - 0.2, ih - 0.1, nx, ny, 'pointed', 0.12)
    K.opening('dark', fx, fy, 0.0, 2.4, 4.6, nx, ny, 'pointed', 0.4)                              # the doorway at the recess's back
    K.opening('dark', fx, fy, 6.0, 1.6, 2.6, nx, ny, 'pointed', 0.4)                              # and the window over it
    for side in (-1, 1):                                                                          # two blind panels either side
        for j, u in enumerate((7.6, 11.0)):
            px, py = fx + tx * side * u, fy + ty * side * u
            K.opening('recess', px, py, 1.6, 2.2, 10.2, nx, ny, 'pointed', 0.1)
            K.relief('pattern', px, py, nx, ny, -0.1, 0.22, [(a, 1.6 + b) for a, b in Kit.arch_band(2.8, 10.5, 2.2, 10.2, 'pointed')])
    # the gallery round the cube's top: seven arches a side opening into the dark
    for j in range(7):
        u = -SH + 2.0 + (2 * SH - 4.0) * (j + 0.5) / 7
        px, py = fx + tx * u, fy + ty * u
        K.opening('dark', px, py, CUBE + 0.7, 2.3, 4.6, nx, ny, 'pointed', 0.5)
        K.relief('pattern', px, py, nx, ny, -0.1, 0.3, [(a, CUBE + 0.7 + b) for a, b in Kit.arch_band(3.0, 5.0, 2.3, 4.6, 'pointed')])
    for side in (-1, 1):                                                                          # its corner piers
        px, py = fx + tx * side * (SH - 1.0), fy + ty * side * (SH - 1.0)
        K.relief('brick2', px, py, nx, ny, -0.1, 0.35, [(-1.0, CUBE + 0.25), (1.0, CUBE + 0.25), (1.0, GAL - 0.2), (-1.0, GAL - 0.2)])
# the drum over the cube, its sixteen faces each with a window, and the double dome's outer shell
DR = 9.8
drum = [(SX + DR * math.cos(math.pi / 16 + k * math.pi / 8), SY + DR * math.sin(math.pi / 16 + k * math.pi / 8)) for k in range(16)]
K.solid('brick2', drum, GAL + 0.7, 27.0)
K.band('pattern', drum, 26.2, 27.0, 0.3)
K.band('brick', drum, GAL + 0.7, GAL + 1.4, 0.25)
for k in range(16):
    a = k * math.pi / 8
    c, s_ = math.cos(a), math.sin(a)
    rin = DR * math.cos(math.pi / 16)
    K.opening('recess', SX + rin * c, SY + rin * s_, GAL + 1.8, 2.4, 3.6, c, s_, 'pointed', 0.12)
    K.opening('dark' if k % 2 == 0 else 'recess', SX + rin * c, SY + rin * s_, GAL + 2.3, 1.1, 2.4, c, s_, 'pointed', 0.3)
K.dome(SX, SY, 26.95, 9.4, 9.6, M['mvDome'], name='sanjarDome')
lathe('sanjarDomeFoot', M['mvBrick2'], [(9.7 * S, 0.0), (9.7 * S, 0.5 * S), (9.3 * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(SX, SY, 26.9), segs=48)
lathe('sanjarDomeTop', M['mvBrick2'], [(1.8 * S, 0.0), (1.4 * S, 0.5 * S), (0.0, 0.7 * S)], PL.p(SX, SY, 36.35), segs=24)

# ------------------------------------------------------------------ the Great Kyz Kala, ribbed from top to foot
KX, KY, KW, KD = -15.0, 14.0, 14.0, 11.0        # its middle, half its width and depth
kx0, ky0, kx1, ky1 = KX - KW, KY - KD, KX + KW, KY + KD
battered('mud', kx0, ky0, kx1, ky1, -0.2, 3.5, 0.3)
for (ax, ay, bx, by) in ((kx0 + 0.3, ky0 + 0.3, kx1 - 0.3, ky0 + 4.3), (kx0 + 0.3, ky1 - 4.3, kx1 - 0.3, ky1 - 0.3),
                         (kx0 + 0.3, ky0 + 4.3, kx0 + 4.3, ky1 - 4.3), (kx1 - 4.3, ky0 + 4.3, kx1 - 0.3, ky1 - 4.3)):
    n = int(max(bx - ax, by - ay) / 4.0) + 1                                                      # each wall in stretches worn to its own height
    for j in range(n):
        if bx - ax > by - ay:
            sa, sb = ax + (bx - ax) * j / n, ax + (bx - ax) * (j + 1) / n
            battered('mud', sa, ay, sb, by, 3.4, rng.uniform(9.0, 11.2), 0.0)
        else:
            sa, sb = ay + (by - ay) * j / n, ay + (by - ay) * (j + 1) / n
            battered('mud', ax, sa, bx, sb, 3.4, rng.uniform(9.0, 11.2), 0.0)
K.box('mud2', kx0 + 4.2, ky0 + 4.2, kx1 - 4.2, ky1 - 4.2, 3.3, 3.55)                              # the inner court's floor
for (ax, ay, bx, by, h) in ((KX - 6.0, ky0 + 4.3, KX - 4.8, ky1 - 4.3, 6.0), (KX + 3.0, ky0 + 4.3, KX + 4.2, KY + 1.0, 7.2),
                            (kx0 + 4.3, KY - 0.6, KX - 6.0, KY + 0.6, 5.0)):                     # the broken walls of its rooms
    K.box('mud', ax, ay, bx, by, 3.4, h)
bm = K.bm('mud')
for (ax, ay, bx, by), (nx, ny) in (((kx0, ky0, kx1, ky0), (0.0, -1.0)), ((kx1, ky0, kx1, ky1), (1.0, 0.0)),
                                   ((kx1, ky1, kx0, ky1), (0.0, 1.0)), ((kx0, ky1, kx0, ky0), (-1.0, 0.0))):
    length = math.hypot(bx - ax, by - ay)
    n = int(length / 2.0)
    for j in range(n):
        t = (j + 0.5) / n
        if (nx, ny) == (0.0, -1.0) and abs(t - 0.5) < 0.06:                                        # the entrance's gap
            continue
        x, y = ax + (bx - ax) * t + nx * 0.25, ay + (by - ay) * t + ny * 0.25
        h = rng.uniform(8.6, 11.0)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.95 * S, radius2=0.62 * S, depth=(h + 0.2) * S,
                              matrix=Matrix.Translation(PL.p(x - nx * 0.25 * (h / 11.0), y - ny * 0.25 * (h / 11.0), (h - 0.2) / 2)))
K.opening('dark', KX, ky0, 0.0, 2.2, 4.0, 0.0, -1.0, 'round', 0.5)
K.side_prism('mud2', KX, ky0, 0.0, -1.0, 3.4, [(-0.2, -0.2), (5.0, -0.2), (0.0, 1.6)])            # the slope of fallen earth at its door
for k in range(14):                                                                               # fallen lumps at its foot
    a = rng.uniform(0, 2 * math.pi)
    x = KX + math.cos(a) * (KW + rng.uniform(1.2, 2.6))
    y = KY + math.sin(a) * (KD + rng.uniform(1.2, 2.6))
    if PL.r(x, y) < PL.reach - 2.0:
        K.blob('mud2', x, y, 0.0, rng.uniform(0.6, 1.1), 0.5)

# ------------------------------------------------------------------ the sand: tracks, the old city's low mounds, saxaul and people
for poly in (((3.0, -46.0), (6.5, -46.0), (SX - 1.2, Y0 - 1.0), (SX - 4.4, Y0 - 1.0)),
             ((X0 - 1.0, SY - 2.0), (X0 - 1.0, SY + 1.4), (KX + 2.0, ky0 - 5.5), (KX - 1.2, ky0 - 5.5))):
    slab(f'track{poly[0][0]:.0f}', M['mvTrack'], [PL.xy(x, y) for x, y in poly], G - 0.003, G + 0.0004, margin=0.006)
for k in range(10):                                                                               # the old city's walls worn into low mounds
    x, y = rng.uniform(-40.0, 38.0), rng.uniform(-40.0, 40.0)
    if PL.r(x, y) > PL.reach - 6.0 or (X0 - 6.0 < x < X1 + 5.0 and Y0 - 6.0 < y < Y1 + 5.0) or (kx0 - 5.0 < x < kx1 + 5.0 and ky0 - 7.0 < y < ky1 + 5.0):
        continue
    a = rng.uniform(0, math.pi)
    for j in range(4):
        K.blob('mud2', x + math.cos(a) * (j - 1.5) * 2.2, y + math.sin(a) * (j - 1.5) * 2.2, -0.3, rng.uniform(1.0, 1.5), 0.4)
for k in range(40):                                                                               # saxaul bushes
    x, y = rng.uniform(-44.0, 44.0), rng.uniform(-44.0, 44.0)
    if PL.r(x, y) > PL.reach - 2.5 or (X0 - 4.0 < x < X1 + 3.0 and Y0 - 4.0 < y < Y1 + 3.0) or (kx0 - 3.0 < x < kx1 + 3.0 and ky0 - 6.0 < y < ky1 + 3.0):
        continue
    K.blob('saxaul', x, y, 0.7, rng.uniform(0.9, 1.3), 0.7)
K.people([(rng.uniform(3.0, 7.0), rng.uniform(-40.0, -26.0)) for _ in range(4)] + [(SX + rng.uniform(-3.0, 3.0), Y0 - rng.uniform(2.0, 4.5)) for _ in range(3)]
         + [(KX + rng.uniform(-3.0, 3.0), ky0 - rng.uniform(5.5, 8.0)) for _ in range(2)], PL.people_scale(), seed=1157)

K.build({'brick': M['mvBrick'], 'brick2': M['mvBrick2'], 'pattern': M['mvPattern'], 'recess': M['mvRecess'], 'dark': M['shadow'],
         'mud': M['mvMud'], 'mud2': M['mvMud2'], 'saxaul': M['mvSaxaul']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('merv')
