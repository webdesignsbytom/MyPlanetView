# Bosra in the high-quality look (hq.py, parts.py), laid out in metres along the stage: the Roman theatre of
# the 2nd century, all of black basalt, inside the Ayyubid citadel built round it. The orchestra's paving and
# the stage with its niched front; the scaenae frons in two storeys of pale limestone columns on their
# pedestals, the entablatures breaking forward over them, the royal door in its tall recess and the two
# guests' doors, niches and windows above, the side wings; the steep cavea, its lower rows in wedges between
# their stairs, the walkway with the doors of the passages in the wall above it, the upper rows, the
# colonnade round the top and the outer wall. Round it the citadel's great square towers of basalt with
# their merlons and arrow slits, two behind the stage over its skyline; dry ground and people.
# Run: blender -b --factory-startup -P bosra.py -- bosra-1024.png 1024 bosra.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline, wood_material

setup(top='sand')
rng = random.Random(150)
PL = Plan(0.0345, origin=(0.0, -4.0))
S = PL.S
M['bsSeat'] = cavity(banded(material('bsSeat', '#5a5751', 0.82, vary='#4b4843', vary_scale=24, bump=0.3, bump_scale=200), 'Z', 1.0 / (0.35 * S), 0.3), 0.03, 0.4)
M['bsWall'] = cavity(ashlar('bsWall', '#524f4a', '#6c6862', '#45423e', 1.3, 0.55, S, rough=0.85), 0.03, 0.4)
M['bsWall2'] = cavity(ashlar('bsWall2', '#5d5953', '#757069', '#4f4b46', 1.5, 0.6, S, rough=0.85), 0.03, 0.4)
M['bsTrim'] = cavity(material('bsTrim', '#6b6760', 0.8, vary='#5d5953', vary_scale=18, bump=0.25, bump_scale=200), 0.03, 0.4)
M['bsStair'] = cavity(material('bsStair', '#76716a', 0.82, vary='#68635c', vary_scale=18, bump=0.25, bump_scale=200), 0.03, 0.4)
M['bsColumn'] = material('bsColumn', '#ddd6c7', 0.6, vary='#cfc7b6', vary_scale=18, bump=0.08, bump_scale=120)
M['bsPave'] = cavity(ashlar('bsPave', '#6e6a63', '#807b73', '#625e58', 1.2, 1.2, S, rough=0.8), 0.03, 0.4)
M['bsStage'] = wood_material('bsStage', '#7a5a3c', '#5a4029')
M['bsGround'] = material('bsGround', '#c9b996', 0.95, vary='#bcab88', vary_scale=20, bump=0.25, bump_scale=300)
M['bsShrub'] = material('bsShrub', '#7f8a52', 0.9, vary='#6f7a46', vary_scale=30)
bpy.data.objects['turf'].data.materials[0] = M['bsGround']
BEFORE = set(bpy.data.objects)
K = Kit(PL)
TURN = -72.0                     # seen from high on the seats' west wing, the stage facing the camera's left


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def sector(r0, r1, a0, a1, n=56):
    """An annular sector's outline about the orchestra's middle, anticlockwise (angles in radians)."""
    outer = [(r1 * math.cos(a0 + (a1 - a0) * k / n), r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(r0 * math.cos(a1 - (a1 - a0) * k / n), r0 * math.sin(a1 - (a1 - a0) * k / n)) for k in range(n + 1)]
    return outer + inner


A0, A1 = math.pi, 2 * math.pi                    # the seats fill the half below the stage's line
DEPTH, RISE = 0.72, 0.35

# ------------------------------------------------------------------ the orchestra, the stage and its niched front
K.solid('pave', sector(0.0001, 8.6, A0, A1, 40)[:41], -0.1, 0.05)
K.solid('stair', sector(8.0, 8.8, A0, A1), 0.0, 0.5)                                             # the low step round the orchestra
STX = 26.0
K.box('stage', -STX, 0.0, STX, 6.0, -0.2, 1.4)
K.box('trim', -STX, -0.15, STX, 0.4, -0.2, 1.46)
for k in range(9):                                                                                # the pulpitum's niches, square and round in turn
    x = -STX + 2.0 + (2 * STX - 4.0) * (k + 0.5) / 9
    K.opening('wall2', x, -0.15, 0.2, 1.6, 0.95, 0.0, -1.0, 'round' if k % 2 else 'rect', 0.12)
for side in (-1, 1):                                                                              # the steps up to the stage
    for j in range(4):
        K.box('stair', side * 7.5 - 1.2, -0.9 + j * 0.25, side * 7.5 + 1.2, -0.65 + j * 0.25, -0.1, 0.35 * (j + 1))

# ------------------------------------------------------------------ the scaenae frons: two storeys of columns before the wall
FY, FT, FH = 6.0, 8.6, 14.2                      # the wall's face, its back, its top
K.box('wall', -STX, FY, STX, FT, -0.2, FH)
K.cornice('trim', rect(-STX, FY, STX, FT), FH + 0.6, out=0.5, h=0.8)
DOORS = ((0.0, 3.6, 6.8), (-12.0, 2.4, 5.0), (12.0, 2.4, 5.0))
for x, w, h in DOORS:
    K.opening('recess', x, FY, 1.4, w + 1.6, h + 1.0, 0.0, -1.0, 'rect', 0.14)                 # the recess round each door
    K.relief('trim', x, FY, 0.0, -1.0, -0.2, 0.4, [(u, 1.4 + v) for u, v in Kit.arch_band(w + 0.9, h + 0.45, w, h, 'round')])
    K.opening('dark', x, FY, 1.4, w, h, 0.0, -1.0, 'round', 0.4)
COLS = (-23.5, -19.5, -14.6, -9.4, -4.8, -2.6, 2.6, 4.8, 9.4, 14.6, 19.5, 23.5)
CY = FY - 1.2
for k, x in enumerate(COLS):
    K.box('trim', x - 0.6, CY - 0.6, x + 0.6, CY + 0.6, 1.3, 2.7)                                  # the pedestal
    column(f'colLow{k}', M['bsColumn'], *PL.xy(x, CY), PL.p(0, 0, 2.7).z, 5.3 * S, 0.36 * S, segs=14)
    column(f'colHigh{k}', M['bsColumn'], *PL.xy(x, CY), PL.p(0, 0, 8.7).z, 4.3 * S, 0.3 * S, segs=14)
for pair in ((-23.5, -19.5), (-14.6, -9.4), (-4.8, -2.6), (2.6, 4.8), (9.4, 14.6), (19.5, 23.5)):  # the entablatures breaking forward over each pair
    xa, xb = pair[0] - 0.8, pair[1] + 0.8
    K.box('column', xa, CY - 0.75, xb, FY + 0.1, 8.0, 8.7)
    K.box('column', xa - 0.15, CY - 0.9, xb + 0.15, FY + 0.1, 8.55, 8.75)
    K.box('column', xa, CY - 0.75, xb, FY + 0.1, 13.0, 13.6)
    K.box('column', xa - 0.15, CY - 0.9, xb + 0.15, FY + 0.1, 13.45, 13.65)
K.box('trim', -STX, FY - 0.35, STX, FY + 0.1, 8.0, 8.6)                                           # and running along the wall between them
K.box('trim', -STX, FY - 0.35, STX, FY + 0.1, 13.0, 13.5)
for x in (-21.5, -12.0, -7.1, 0.0, 7.1, 12.0, 21.5):                                               # the upper storey's niches and windows
    K.opening('recess', x, FY, 9.4, 1.6, 2.8, 0.0, -1.0, 'round', 0.14)
    K.opening('dark', x, FY, 9.6, 0.9, 2.0, 0.0, -1.0, 'round', 0.3)
for x in (-17.0, 17.0, -7.1, 7.1):
    K.opening('recess', x, FY, 3.0, 1.6, 3.2, 0.0, -1.0, 'round', 0.14)
for side in (-1, 1):                                                                              # the side wings joining the seats' ends
    xa, xb = sorted((side * STX, side * 31.2))
    K.box('wall2', xa, -0.6, xb, FT + 1.0, -0.2, FH + 0.8)
    K.band('trim', rect(xa, -0.6, xb, FT + 1.0), FH + 0.2, FH + 0.8, 0.25)
    for z in (2.0, 8.5):
        K.opening('dark', (xa + xb) / 2, -0.6, z, 1.4, 3.0, 0.0, -1.0, 'round', 0.3)

# ------------------------------------------------------------------ the cavea: lower rows, walkway, the wall with its doors, upper rows
STAIRS_LOW = [A0 + (A1 - A0) * k / 6 for k in range(1, 6)]
STAIRS_HIGH = [A0 + (A1 - A0) * (k + 0.5) / 11 for k in range(11)]


def rows(r_start, z_start, n, stairs, role):
    for k in range(n):
        r0, z1 = r_start + k * DEPTH, z_start + RISE * (k + 1)
        K.solid(role, sector(r0, RC, A0, A1), z1 - RISE - 0.02, z1)
        for a in stairs:                                                                          # each stair's half steps
            tw = 0.55 / (r0 + DEPTH / 2)
            pts = [(rr * math.cos(b), rr * math.sin(b)) for rr, b in ((r0 + DEPTH / 2, a - tw), (r0 + DEPTH, a - tw), (r0 + DEPTH, a + tw), (r0 + DEPTH / 2, a + tw))]
            K.solid('stair', pts, z1 - 0.03, z1 + RISE / 2)


NL, NU = 16, 12
RD0 = 9.0 + NL * DEPTH                           # the walkway's front
RD1 = RD0 + 1.6                                  # the wall behind it
ZD = RISE * NL
ZU = ZD + 1.9                                    # the upper rows' foot
RC = RD1 + NU * DEPTH                            # the seats' back
rows(9.0, 0.0, NL, STAIRS_LOW, 'seat')
K.solid('pave', sector(RD0, RC, A0, A1), ZD - 0.02, ZD + 0.03)
K.solid('wall2', sector(RD1, RC, A0, A1), ZD, ZU)
for k in range(6):                                                                                # the doors of the passages into the walkway
    a = A0 + (A1 - A0) * (k + 0.5) / 6
    c, s_ = math.cos(a), math.sin(a)
    K.opening('dark', RD1 * c, RD1 * s_, ZD, 1.3, 1.75, -c, -s_, 'round', 0.3)
rows(RD1, ZU, NU, STAIRS_HIGH, 'seat')
ZT = ZU + RISE * NU
for k in range(25):                                                                               # the colonnade round the top, then the outer wall
    a = A0 + (A1 - A0) * (k + 0.5) / 25
    column(f'gallery{k}', M['bsColumn'], *PL.xy((RC + 1.2) * math.cos(a), (RC + 1.2) * math.sin(a)), PL.p(0, 0, ZT).z, 2.1 * S, 0.22 * S, segs=10)
K.solid('pave', sector(RC - 0.05, RC + 2.4, A0, A1), ZT - 0.3, ZT + 0.03)
K.solid('trim', sector(RC + 0.5, RC + 2.4, A0, A1), ZT + 2.1, ZT + 2.6)
RO = RC + 2.4
K.solid('wall', sector(RO, RO + 1.1, A0, A1), -0.2, ZT + 2.9)
K.solid('trim', sector(RO - 0.05, RO + 1.3, A0, A1), ZT + 2.6, ZT + 3.0)
for k in range(17):                                                                               # its blind arcade outside
    a = A0 + (A1 - A0) * (k + 0.5) / 17
    c, s_ = math.cos(a), math.sin(a)
    K.opening('recess', (RO + 1.1) * c, (RO + 1.1) * s_, 1.0, 3.2, 7.0, c, s_, 'round', 0.14)
    if k % 2:
        K.opening('dark', (RO + 1.1) * c, (RO + 1.1) * s_, 0.0, 1.6, 2.6, c, s_, 'round', 0.3)

# ------------------------------------------------------------------ the Ayyubid citadel's towers round the theatre
def tower(cx, cy, a, w, d, h, name):
    """A great square tower of basalt, its face turned to the angle a: a battered foot, a string course,
    arrow slits, its merlons."""
    c, s_ = math.cos(a), math.sin(a)
    K.turned_box('wall2', cx, cy, d + 0.8, w + 0.8, -0.2, 3.0, a)
    K.turned_box('wall2', cx, cy, d, w, 2.9, h, a)
    K.turned_box('trim', cx, cy, d + 0.4, w + 0.4, h - 3.2, h - 2.7, a)
    K.turned_box('trim', cx, cy, d + 0.3, w + 0.3, h - 0.3, h + 0.06, a)
    corners = [(cx + c * u - s_ * v, cy + s_ * u + c * v) for u, v in ((-d / 2 + 0.3, -w / 2 + 0.3), (d / 2 - 0.3, -w / 2 + 0.3), (d / 2 - 0.3, w / 2 - 0.3),
                                                                        (-d / 2 + 0.3, w / 2 - 0.3))]
    K.merlons(corners, h, w=1.0, h=1.2, step=1.8, depth=0.7, role='wall2')
    for nx, ny, half, along in ((c, s_, d / 2, w), (-s_, c, w / 2, d), (s_, -c, w / 2, d)):
        for j in (-1, 0, 1):
            u = j * along / 3.2
            x, y = cx + nx * half - ny * u, cy + ny * half + nx * u
            K.opening('dark', x, y, h - 7.0, 0.35, 1.6, nx, ny, 'rect', 0.3)
            K.opening('dark', x, y, h - 13.0, 0.35, 1.6, nx, ny, 'rect', 0.3)


for k, adeg in enumerate((196.0, 228.0, 260.0)):
    a = math.radians(adeg)
    rr = RO + 1.1 + 3.8
    tower(rr * math.cos(a), rr * math.sin(a), a, 9.0, 7.5, ZT + 7.0, f'towerWing{k}')
for k, (x, y, w, d) in enumerate(((-29.0, 13.5, 9.0, 8.0), (2.0, 14.0, 10.0, 8.0), (29.5, 12.5, 9.0, 8.0))):
    tower(x, y, math.pi / 2, w, d, ZT + 8.0, f'towerBack{k}')
K.box('wall', -31.0, FT + 1.0, 31.0, 11.0, -0.2, FH + 2.0)                                       # the curtain behind the stage, joining them
K.merlons([(-31.0, 10.7), (31.0, 10.7)], FH + 2.0, closed=False, w=1.0, h=1.2, step=1.8, depth=0.7, role='wall2')
tower(34.5, 2.0, 0.0, 8.0, 7.0, ZT + 5.0, 'towerEast')

# ------------------------------------------------------------------ the dry ground round it, people
for k in range(30):
    x, y = rng.uniform(-44.0, 44.0), rng.uniform(-44.0, 30.0)
    if PL.r(x, y) > PL.reach - 2.0 or math.hypot(x, y) < RO + 10.0 or (abs(x) < 39.0 and y > -2.0):
        continue
    K.blob('shrub', x, y, 0.3, rng.uniform(0.6, 1.0), 0.7)
spots = []
for k in range(14):                                                                               # people in the seats, the orchestra and on the stage
    a = rng.uniform(A0 + 0.3, A1 - 0.3)
    j = rng.randrange(NL)
    spots.append((math.cos(a) * (9.0 + (j + 0.5) * DEPTH), math.sin(a) * (9.0 + (j + 0.5) * DEPTH), RISE * (j + 1)))
spots += [(rng.uniform(-4.0, 4.0), rng.uniform(-6.0, -2.0), 0.05) for _ in range(3)] + [(rng.uniform(-10.0, 10.0), rng.uniform(1.5, 4.5), 1.4) for _ in range(3)]
K.people(spots, PL.people_scale(), seed=150)

K.build({'seat': M['bsSeat'], 'stair': M['bsStair'], 'wall': M['bsWall'], 'wall2': M['bsWall2'], 'trim': M['bsTrim'], 'column': M['bsColumn'],
         'pave': M['bsPave'], 'stage': M['bsStage'], 'recess': M['bsTrim'], 'dark': M['shadow'], 'shrub': M['bsShrub']})

ROT = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = ROT @ ob.matrix_world
render('bosra')
