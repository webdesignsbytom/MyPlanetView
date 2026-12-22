# The Historic Town of St George, Bermuda, in the high-quality look (hq.py, parts.py), laid out in metres:
# St Peter's Church standing alone for the town, the oldest Anglican church in use beyond the British
# Isles. Its whitewashed limestone walls under the island's white stepped limestone roofs: the nave, the
# two wings, the low chancel at the east end; the clock tower at the west end with its iron balcony under
# the pale blue clock faces with gilt hands, its hipped cap and weather vane; tall round-headed windows
# with their sills, the cedar doors, the porch on the north wing; the broad flight of steps up from the
# street through the churchyard's retaining wall, the churchyard's white box and vaulted tombs,
# palmettos and Bermuda cedars, visitors on the steps.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P st-george-bermuda.py -- st-george-bermuda-1024.png 1024 st-george-bermuda.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1612)
PL = Plan(0.052, origin=(-1.5, -4.0))
S = PL.S
UP = 3.0                                               # the churchyard's level above the street
YT = -15.0                                             # its retaining wall along the street
NX0, NX1, NY = -14.0, 10.0, 6.0                        # the nave (east end, west end, half width)
WX0, WX1, WY = -6.0, 2.0, 12.0                         # the wings
CX0, CY = -19.5, 4.0                                   # the chancel
TX0, TX1, TY = 10.0, 16.0, 3.0                         # the tower
WALL, EAVE = UP + 7.0, UP + 6.6                        # the walls' top, the eaves

M['bmWall'] = cavity(material('bmWall', '#f3f0e8', 0.8, vary='#e9e5d9', vary_scale=10, bump=0.08, bump_scale=160), 0.03, 0.5)
M['bmRoof'] = cavity(material('bmRoof', '#f6f5f1', 0.75, vary='#ecebe5', vary_scale=12, bump=0.1, bump_scale=200), 0.02, 0.66)   # its courses' steps go faintly grey
M['bmTrim'] = cavity(material('bmTrim', '#e4ddcc', 0.7, vary='#dad2c0', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.5)
M['bmStone'] = cavity(ashlar('bmStone', '#e7e1d3', '#d3ccbd', '#ddd6c7', 0.9, 0.4, S), 0.02, 0.5)
M['bmGlass'] = material('bmGlass', '#3d4b56', 0.25, vary='#4a5966', vary_scale=4)
M['bmCedar'] = cavity(material('bmCedar', '#6b4429', 0.7, vary='#5c3a22', vary_scale=30), 0.02, 0.5)
M['bmIron'] = material('bmIron', '#2d3033', 0.45, metallic=0.6)
M['bmClock'] = material('bmClock', '#9cc4dc', 0.5)
M['bmShade'] = material('bmShade', '#3a3530', 0.85)
M['bmGrass'] = material('bmGrass', '#6e9c48', 0.9, vary='#7caa53', vary_scale=12, bump=0.3, bump_scale=200)
M['bmStreet'] = material('bmStreet', '#66686a', 0.9, vary='#76786f', vary_scale=5, bump=0.35, bump_scale=420)        # worn asphalt, patched
M['bmWalk'] = ashlar('bmWalk', '#ddd7c9', '#c9c2b2', '#d4cdbd', 1.0, 0.7, S)                                           # the limestone pavement
M['bmLine'] = material('bmLine', '#ecebe4', 0.7)
M['bmPath'] = material('bmPath', '#e2dccd', 0.9, vary='#d8d1c0', vary_scale=40, bump=0.2, bump_scale=300)
M['bmCypress'] = material('bmCypress', '#3e5a34', 0.85, vary='#34502c', vary_scale=40, bump=0.5, bump_scale=200)
M['bmPalm'] = material('bmPalm', '#5e8d3c', 0.75)


# ------------------------------------------------------------------ the ground: the street, the churchyard on its rise, the paths
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def height_m(X, Y):
    """The street at the front, the churchyard raised behind its retaining wall."""
    return UP * min(1.0, max(0.0, (Y - YT + 0.6) / 0.6))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < YT - 0.4:
        return 1 if Y < YT - 8.1 else 3
    if abs(X + 2.0) < 2.6 and Y < -WY or abs(Y + WY + 1.5) < 1.2 or abs(X - TX1 - 1.5) < 1.1 and Y < -2.0:
        return 2
    return 0


land = ground_tile(lambda x, y: height_m(*plan_of(x, y)) * S, [M['bmGrass'], M['bmStreet'], M['bmPath'], M['bmWalk']], pick, rings=320, segs=960,
                   side=lambda z, x, y: 1 if plan_of(x, y)[1] < YT + 0.5 else pick(z, 1.0, x, y))   # under the wall's ends the rim shows the street, not a green sliver
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def gable_roof(x0, x1, y0, y1, z, rise, along_x, over=0.5):
    """A white roof of limestone slates over a rectangle, its ridge along x or y, stepped in courses
    down each slope as Bermuda's are, and the walls' gables under its ends."""
    a0, a1 = (y0, y1) if along_x else (x0, x1)
    courses = round(math.hypot((a1 - a0) / 2 + over, rise + 0.25 + over * 0.9) / 0.55)
    prof = coursed_profile(a0 - over, a1 + over, z - over * 0.9, (a0 + a1) / 2, z + rise + 0.25, courses, lip=0.2)
    if along_x:
        K.prism_x('roof', x0 - over, x1 + over, prof)
        for x in (x0, x1 - 0.3):
            K.prism_x('wall', x, x + 0.3, [(y0, z - 0.05), (y1, z - 0.05), ((y0 + y1) / 2, z + rise - 0.1)])
    else:
        K.prism_y('roof', y0 - over, y1 + over, prof)
        for y in (y0, y1 - 0.3):
            K.prism_y('wall', y, y + 0.3, [(x0, z - 0.05), (x1, z - 0.05), ((x0 + x1) / 2, z + rise - 0.1)])


def tall_window(x, y, nx, ny, z=UP + 1.4, w=1.4, h=3.6):
    K.opening('trim', x, y, z - 0.15, w + 0.5, h + 0.4, nx, ny, 'round', 0.24)
    K.opening('glass', x, y, z, w, h, nx, ny, 'round', 0.3)
    K.opening('trim', x, y, z, 0.12, h - 0.6, nx, ny, 'rect', 0.36)
    K.opening('trim', x, y, z + h * 0.45, w, 0.1, nx, ny, 'rect', 0.36)
    K.relief('trim', x, y, nx, ny, -0.1, 0.35, [(-w / 2 - 0.45, z - 0.35), (w / 2 + 0.45, z - 0.35), (w / 2 + 0.45, z - 0.1), (-w / 2 - 0.45, z - 0.1)])


# ------------------------------------------------------------------ the nave, the wings, the chancel: walls, eaves mouldings, roofs, windows
K.box('wall', NX0, -NY, NX1, NY, UP - 0.4, WALL)
K.box('wall', WX0, -WY, WX1, WY, UP - 0.4, WALL - 0.4)
K.box('wall', CX0, -CY, NX0, CY, UP - 0.4, WALL - 1.6)
for outline, z in (([(NX0, -NY), (NX1, -NY), (NX1, NY), (NX0, NY)], WALL), ([(WX0, -WY), (WX1, -WY), (WX1, WY), (WX0, WY)], WALL - 0.4 + 0.05),
                   ([(CX0, -CY), (NX0, -CY), (NX0, CY), (CX0, CY)], WALL - 1.6 + 0.1)):
    K.band('trim', outline, z - 0.35, z, 0.22)                             # the eaves moulding
    K.band('trim', outline, UP - 0.4, UP + 0.5, 0.15)                      # the plinth
gable_roof(NX0, NX1, -NY, NY, WALL, 6.4, True)
gable_roof(WX0, WX1, -WY, WY, WALL - 0.4, 4.3, False)
gable_roof(CX0, NX0 + 0.3, -CY, CY, WALL - 1.6, 4.2, True, over=0.4)
for x in (NX0 + 2.6, NX1 - 2.6):                                           # the nave's windows either side of the wings
    tall_window(x, -NY, 0.0, -1.0)
    tall_window(x, NY, 0.0, 1.0)
for y in (-WY, WY):                                                         # the wings' end windows
    tall_window((WX0 + WX1) / 2 - 2.0, y, 0.0, y / WY)
for y in (-8.8, 8.8):                                                       # and their sides
    tall_window(WX0, y, -1.0, 0.0, w=1.2, h=3.2)
    tall_window(WX1, y, 1.0, 0.0, w=1.2, h=3.2)
tall_window(CX0, 0.0, -1.0, 0.0, z=UP + 1.2, w=1.6, h=3.4)                 # the east window
for y in (-CY, CY):
    tall_window((CX0 + NX0) / 2, y, 0.0, y / CY, w=1.1, h=2.8)
for x, y in ((NX0, -NY), (NX0, NY), (NX1, -NY), (NX1, NY), (WX0, -WY), (WX1, -WY), (WX0, WY), (WX1, WY)):   # buttresses at the corners
    bx = x + (-0.25 if x in (NX0, WX0) else 0.25)
    by = y + (-0.25 if y < 0 else 0.25)
    K.box('wall', bx - 0.45, by - 0.45, bx + 0.45, by + 0.45, UP - 0.4, UP + 3.2)
    K.hip('wall', bx - 0.45, by - 0.45, bx + 0.45, by + 0.45, UP + 3.2, 0.5, over=0.0)

# ------------------------------------------------------------------ the porch and door on the north wing, the side door
PX = (WX0 + WX1) / 2 + 1.6
K.box('wall', PX - 1.9, -WY - 2.6, PX + 1.9, -WY + 0.2, UP - 0.4, UP + 3.6)
K.band('trim', [(PX - 1.9, -WY - 2.6), (PX + 1.9, -WY - 2.6), (PX + 1.9, -WY + 0.2), (PX - 1.9, -WY + 0.2)], UP + 3.25, UP + 3.6, 0.15)
K.prism_y('roof', -WY - 3.0, -WY + 0.3, coursed_profile(PX - 2.3, PX + 2.3, UP + 3.4, PX, UP + 5.2, 5, lip=0.18))
K.opening('trim', PX, -WY - 2.6, UP - 0.1, 2.2, 3.0, 0.0, -1.0, 'round', 0.24)
K.opening('door', PX, -WY - 2.6, UP, 1.6, 2.6, 0.0, -1.0, 'round', 0.3)
K.opening('door', NX1 - 5.5, -NY, UP, 1.3, 2.5, 0.0, -1.0, 'rect', 0.3)
K.opening('trim', NX1 - 5.5, -NY, UP - 0.1, 1.8, 2.9, 0.0, -1.0, 'rect', 0.22)

# ------------------------------------------------------------------ the clock tower: its stages, the balcony, the clock faces, the cap and vane
tower = [(TX0, -TY), (TX1, -TY), (TX1, TY), (TX0, TY)]
K.box('wall', TX0, -TY, TX1, TY, UP - 0.4, UP + 17.5)
for z0, z1 in ((UP + 6.6, UP + 7.0), (UP + 12.0, UP + 12.4)):
    K.band('trim', tower, z0, z1, 0.2)
K.band('trim', tower, UP - 0.4, UP + 0.6, 0.18)
K.band('trim', tower, UP + 17.1, UP + 17.5, 0.35)
for x, y, nx, ny in (((TX0 + TX1) / 2, -TY, 0.0, -1.0), ((TX0 + TX1) / 2, TY, 0.0, 1.0)):
    K.opening('glass', x, y, UP + 3.0, 0.9, 2.2, nx, ny, 'round', 0.3)
for x, y, nx, ny in ((TX1, 0.0, 1.0, 0.0), ((TX0 + TX1) / 2, -TY, 0.0, -1.0), ((TX0 + TX1) / 2, TY, 0.0, 1.0)):
    K.opening('glass', x, y, UP + 8.2, 1.0, 2.4, nx, ny, 'round', 0.3)
    K.opening('shade', x, y, UP + 13.0, 1.3, 2.2, nx, ny, 'round', 0.3)       # the bell openings
K.opening('trim', TX1, 0.0, UP - 0.1, 1.8, 2.9, 1.0, 0.0, 'round', 0.22)
K.opening('door', TX1, 0.0, UP, 1.3, 2.6, 1.0, 0.0, 'round', 0.3)
K.box('wall', TX0 + 0.4, -TY + 0.4, TX1 - 0.4, TY - 0.4, UP + 17.4, UP + 20.6)             # the clock stage
clock = [(TX0 + 0.4, -TY + 0.4), (TX1 - 0.4, -TY + 0.4), (TX1 - 0.4, TY - 0.4), (TX0 + 0.4, TY - 0.4)]
K.band('trim', clock, UP + 20.2, UP + 20.6, 0.3)
K.band('iron', tower, UP + 17.5, UP + 17.6, 0.45)                          # the iron balcony round it
for (ax, ay), (bx, by) in zip(tower, tower[1:] + tower[:1]):
    for k in range(9):
        t = k / 8
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        ox, oy = (x - (TX0 + TX1) / 2) / (TX1 - TX0) * 0.8, y / TY * 0.4
        K.box('iron', x + ox - 0.04, y + oy - 0.04, x + ox + 0.04, y + oy + 0.04, UP + 17.5, UP + 18.5)
K.band('iron', [(TX0 - 0.42, -TY - 0.42), (TX1 + 0.42, -TY - 0.42), (TX1 + 0.42, TY + 0.42), (TX0 - 0.42, TY + 0.42)], UP + 18.45, UP + 18.55, 0.06)
for x, y, nx, ny in ((TX1 - 0.4, 0.0, 1.0, 0.0), ((TX0 + TX1) / 2, -TY + 0.4, 0.0, -1.0), ((TX0 + TX1) / 2, TY - 0.4, 0.0, 1.0), (TX0 + 0.4, 0.0, -1.0, 0.0)):
    K.opening('trim', x, y, UP + 18.0, 2.2, 2.2, nx, ny, 'round', 0.16)
    K.opening('clock', x, y, UP + 18.15, 1.9, 1.9, nx, ny, 'round', 0.22)
    for u, z, w, h in ((0.0, UP + 19.05, 0.1, 0.8), (0.3, UP + 19.05, 0.6, 0.1)):   # its gilt hands
        K.opening('gold', x - ny * u, y + nx * u, z, w, h, nx, ny, 'rect', 0.27)
R0 = math.sqrt(2.0) * ((TX1 - TX0) / 2 - 0.4 + 0.45)                    # the tower's hipped cap, stepped in courses like the rest
lathe('towerCap', M['bmRoof'], [(r * S, z * S) for r, z in coursed_profile(R0, -R0, 0.0, 0.0, 2.3, 6, lip=0.18)[:13]], (0.0, 0.0, 0.0), segs=4,
      matrix=Matrix.Translation(PL.p((TX0 + TX1) / 2, 0.0, UP + 20.6)) @ Matrix.Rotation(math.radians(45.0), 4, 'Z'))
cylinder('vaneRod', M['bmIron'], 0.06 * S, 2.2 * S, PL.p((TX0 + TX1) / 2, 0.0, UP + 22.7), segs=6)
lathe('vaneBall', M['gold'], [(0.0, -0.22 * S), (0.2 * S, -0.15 * S), (0.22 * S, 0.0), (0.2 * S, 0.15 * S), (0.0, 0.22 * S)], PL.p((TX0 + TX1) / 2, 0.0, UP + 23.6), segs=12, smooth=True)
bar('vaneArrow', M['gold'], PL.p((TX0 + TX1) / 2 - 0.8, 0.0, UP + 24.4), PL.p((TX0 + TX1) / 2 + 0.8, 0.0, UP + 24.4), 0.1 * S)
K.relief('gold', (TX0 + TX1) / 2 - 0.55, 0.0, 0.0, -1.0, -0.02, 0.02, [(-0.25, UP + 24.4), (0.25, UP + 24.4), (0.25, UP + 24.9)])

# ------------------------------------------------------------------ the churchyard's retaining wall and the broad flight of steps through it
SX0, SX1 = -6.0, 2.0
def clipped(poly):
    """A plan outline cut to the base's circle, so the wall runs out to the rim and no further."""
    cut = clip_to_plinth([((x - PL.ox) * S, (y - PL.oy) * S) for x, y in poly], margin=0.008)
    return [(x / S + PL.ox, y / S + PL.oy) for x, y in cut]


for x0, x1 in ((-60.0, SX0 - 0.6), (SX1 + 0.6, 60.0)):                    # it runs out to the rim both ways
    K.solid('stone', clipped([(x0, YT - 0.7), (x1, YT - 0.7), (x1, YT + 0.5), (x0, YT + 0.5)]), -0.3, UP + 0.7)
    c0, c1 = (x0, x1 + 0.1) if x0 < 0 else (x0 - 0.1, x1)
    K.solid('trim', clipped([(c0, YT - 0.8), (c1, YT - 0.8), (c1, YT + 0.6), (c0, YT + 0.6)]), UP + 0.7, UP + 0.9)
K.solid('trim', clipped([(-60.0, YT - 8.3), (60.0, YT - 8.3), (60.0, YT - 8.0), (-60.0, YT - 8.0)]), -0.3, 0.15)   # the pavement's kerb
for k in range(-6, 7):                                                     # the road's dashed middle line
    x = 5.0 * k - 1.5
    if PL.r(x, YT - 13.0) < PL.reach - 2.0:
        K.box('line', x - 1.2, YT - 13.08, x + 1.2, YT - 12.92, -0.05, 0.03)
for x in (SX0 - 0.3, SX1 + 0.3):                                           # the steps' cheek walls, their newels
    K.box('stone', x - 0.3, YT - 7.2, x + 0.3, YT + 0.45, -0.3, 0.9)
    K.prism_x('stone', x - 0.3, x + 0.3, [(YT - 7.2, 0.9), (YT + 0.45, 0.9), (YT + 0.45, UP + 0.75), (YT - 0.5, UP + 0.75)])
    K.box('trim', x - 0.4, YT - 7.3, x + 0.4, YT - 6.5, 0.9, 1.25)
prof = [(YT + 0.5, -0.3), (YT + 0.5, UP + 0.03), (YT, UP + 0.03)]
for j in range(11):                                                        # twelve risers up to the churchyard
    z = UP - UP / 12 * (j + 1)
    prof += [(YT - 0.55 * j, z), (YT - 0.55 * (j + 1), z)]
prof += [(YT - 6.05, -0.3)]
K.prism_x('stone', SX0, SX1, prof)

# ------------------------------------------------------------------ the churchyard's tombs
for k, (x, y) in enumerate(((-22.0, -11.0), (-18.5, -10.0), (-22.0, -5.5), (-23.0, 1.5), (-21.5, 9.0), (6.0, -10.5), (9.5, -11.0), (13.0, -9.5), (19.0, -8.0),
                            (20.0, -2.5), (19.5, 6.0), (-10.0, 15.0), (-2.0, 16.0), (8.0, 14.0), (-16.0, -11.5), (16.0, -12.0))):
    if PL.r(x, y) < PL.reach - 2.0:
        a = rng.uniform(-0.06, 0.06)
        if k % 3 == 0:                                                     # a Bermuda vaulted tomb
            K.turned_box('tomb', x, y, 2.4, 1.3, UP - 0.2, UP + 0.6, a)
            K.prism_x('tomb', x - 1.2, x + 1.2, [(y - 0.65, UP + 0.6), (y + 0.65, UP + 0.6), (y, UP + 1.25)])
        else:                                                              # a box tomb with its slab
            K.turned_box('tomb', x, y, 2.1, 1.0, UP - 0.2, UP + 0.75, a)
            K.turned_box('trim', x, y, 2.3, 1.2, UP + 0.75, UP + 0.9, a)

# ------------------------------------------------------------------ palmettos and Bermuda cedars; visitors
for k, (x, y, h) in enumerate(((-24.0, -2.0, 8.0), (21.5, 2.0, 9.0), (-9.0, -13.5, 7.0), (12.0, -13.0, 7.5))):
    if PL.r(x, y) < PL.reach - 3.5:
        K.palm(x, y, h, z=UP, name=f'palmetto{k}')
for k, (x, y) in enumerate(((-24.0, 12.0), (20.0, 13.0), (-13.0, 19.5), (5.0, 20.5))):
    if PL.r(x, y) < PL.reach - 2.0:
        lathe(f'cedar{k}', M['bmCypress'], [(0.0, 0.0), (1.4 * S, 1.2 * S), (1.6 * S, 3.5 * S), (1.1 * S, 6.5 * S), (0.0, 9.5 * S)], PL.p(x, y, UP), segs=12, smooth=True)
spots = [(rng.uniform(SX0 + 0.8, SX1 - 0.8), YT - 0.55 * j - 0.3, UP - UP / 12 * (j + 1)) for j in (1, 4, 7, 10)]
spots += [(PX + rng.uniform(-3.0, 3.0), -WY - rng.uniform(3.5, 5.5), UP) for _ in range(3)] + [(rng.uniform(-20.0, 18.0), YT - rng.uniform(2.0, 9.0)) for _ in range(6)]
K.people(spots, PL.people_scale(), seed=1613)
K.build({'wall': M['bmWall'], 'roof': M['bmRoof'], 'trim': M['bmTrim'], 'stone': M['bmStone'], 'tomb': M['bmWall'], 'glass': M['bmGlass'], 'door': M['bmCedar'],
         'iron': M['bmIron'], 'clock': M['bmClock'], 'gold': M['gold'], 'shade': M['bmShade'], 'palm': M['bmPalm'], 'line': M['bmLine']})

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('st-george-bermuda')
