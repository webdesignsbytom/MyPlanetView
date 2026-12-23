# Hebron's Old Town round the Ibrahimi Mosque (the Cave of the Patriarchs), in the high-quality look
# (hq.py, parts.py, scenery.py), laid out in metres: Herod's great enclosure of pale ashlar, plain below
# and with pilasters along its upper part, its top finished by a later parapet of stepped merlons; the two
# square Mamluk minarets on opposite corners with their balconies, upper stages and little lead domes; the
# grey lead roofs of the prayer hall (once the Crusaders' church) rising above the walls, the domes over
# the cenotaph halls in the courtyard; the long Mamluk stair climbing the outside of the front wall to the
# gate; the domed al-Jawliyya mosque against the far end; the old town's flat-roofed stone houses with
# their parapets, little roof domes, arched windows and green doors; olive trees, lamps, people.
# Run: blender -b --factory-startup -P hebron-old-town.py -- hebron-old-town-1024.png 1024 hebron-old-town.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(top='paving')
M['hbGround'] = material('hbGround', '#958b7c', 0.9, vary='#887e70', vary_scale=40, bump=0.4, bump_scale=900)
bpy.data.objects['turf'].data.materials[0] = M['hbGround']   # hq.py paints the rim as the ground meeting it
rng = random.Random(1267)
PL = Plan(0.032, origin=(4.0, -2.0))
S = PL.S
M['hbStone'] = cavity(ashlar('hbStone', '#dccfae', '#c4b694', '#e6dcc2', 3.0, 1.15, S), 0.03, 0.5)
M['hbStone2'] = cavity(ashlar('hbStone2', '#d5c7a7', '#bdaf8f', '#dfd3b7', 0.9, 0.45, S), 0.03, 0.5)
M['hbLead'] = banded(material('hbLead', '#98a0a3', 0.5, vary='#8b9397', vary_scale=8, metallic=0.25), 'Y', 1.0 / (0.7 * S), 0.3)
M['hbDomeLead'] = material('hbDomeLead', '#9aa2a5', 0.45, vary='#8b9397', vary_scale=8, metallic=0.25)
M['hbCourt'] = material('hbCourt', '#cfc3a8', 0.85, vary='#c2b59a', vary_scale=40, bump=0.3, bump_scale=700)
M['hbDark'] = material('hbDark', '#3b332b', 0.95)
M['hbShade'] = material('hbShade', '#a89a7e', 0.9)
M['hbGreen'] = material('hbGreen', '#3f6a5c', 0.6)
M['hbDoor'] = material('hbDoor', '#5a4433', 0.7)
M['hbLamp'] = material('hbLamp', '#fff2c8', 0.3)
M['hbHDome'] = cavity(material('hbHDome', '#f1ece2', 0.85, vary='#e6e0d3', vary_scale=20, bump=0.2, bump_scale=300), 0.04, 0.5)
HOUSE = (('#ddd3bd', '#c6bba2'), ('#cfc3a6', '#b9ad90'), ('#e5ddca', '#cfc6b2'), ('#d4c7aa', '#bdb094'))
for k, (c, mortar) in enumerate(HOUSE):
    M[f'hbH{k}'] = cavity(masonry(f'hbH{k}', c, mortar, scale=60.0), 0.04, 0.5)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

X0, X1, Y0, Y1, T, HE = -29.5, 29.5, -17.0, 17.0, 2.4, 12.0     # Herod's enclosure: its corners, its walls' thickness, their height
FL = 5.0                                                         # the courtyard's floor, high above the street
IX0, IX1, IY0, IY1 = X0 + T - 0.1, X1 - T + 0.1, Y0 + T - 0.1, Y1 - T + 0.1
GX = -5.7                                                        # the gate at the top of the stair


def dome(name, mat, x, y, z, r, rise, segs=32):
    prof = [(r * math.cos(t * math.pi / 2) ** 0.8 * S, rise * math.sin(t * math.pi / 2) * S) for t in [k / 10 for k in range(10)]] + [(0.0, rise * S)]
    lathe(name, mat, prof, PL.p(x, y, z), segs=segs, smooth=True)


def drum_dome(name, x, y, z, r, rise, drum, windows=6):
    lathe(f'{name}Drum', M['hbStone2'], [((r + 0.1) * S, 0.0), ((r + 0.1) * S, drum * S), (0.0, drum * S)], PL.p(x, y, z), segs=24)
    for k in range(windows):
        a = 2 * math.pi * (k + 0.5) / windows
        K.opening('dark', x + (r + 0.1) * math.cos(a), y + (r + 0.1) * math.sin(a), z + drum * 0.2, 0.6, drum * 0.6, math.cos(a), math.sin(a), 'round', 0.2)
    lathe(f'{name}Ring', M['hbStone2'], [((r + 0.35) * S, 0.0), ((r + 0.35) * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(x, y, z + drum - 0.05), segs=24)
    dome(name, M['hbDomeLead'], x, y, z + drum + 0.2, r, rise)
    K.spire(x, y, z + drum + 0.2 + rise - 0.1, 0.1, 1.2, M['gold'], sides=6, finial='ball', finial_mat=M['gold'], name=f'{name}Finial')


# ------------------------------------------------------------------ Herod's enclosure
K.box('stone', X0, Y0, X1, Y0 + T, -0.2, HE)
K.box('stone', X0, Y1 - T, X1, Y1, -0.2, HE)
K.box('stone', X0, Y0 + T, X0 + T, Y1 - T, -0.2, HE)
K.box('stone', X1 - T, Y0 + T, X1, Y1 - T, -0.2, HE)
K.box('court', IX0, IY0, IX1, IY1, -0.2, FL)
LO, L0, L1 = 0.35, 8.0, 8.4                                      # the ledge where the pilastered upper wall starts
K.box('stone2', X0 - LO, Y0 - LO, GX - 2.4, Y0 + 0.1, L0, L1)
K.box('stone2', GX + 2.4, Y0 - LO, X1 + LO, Y0 + 0.1, L0, L1)
K.box('stone2', X0 - LO, Y1 - 0.1, X1 + LO, Y1 + LO, L0, L1)
K.box('stone2', X0 - LO, Y0 + 0.1, X0 + 0.1, Y1 - 0.1, L0, L1)
K.box('stone2', X1 - 0.1, Y0 + 0.1, X1 + LO, Y1 - 0.1, L0, L1)


def pilasters_on(ax, ay, bx, by, nx, ny, n):
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if ny < 0 and abs(x - GX) < 2.7:
            continue
        K.relief('stone', x, y, nx, ny, -0.1, 0.3, [(-0.65, L1), (0.65, L1), (0.65, 11.4), (-0.65, 11.4)])


pilasters_on(X0, Y0, X1, Y0, 0.0, -1.0, 16)
pilasters_on(X0, Y1, X1, Y1, 0.0, 1.0, 16)
pilasters_on(X0, Y0, X0, Y1, -1.0, 0.0, 8)
pilasters_on(X1, Y0, X1, Y1, 1.0, 0.0, 8)
OUT = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
K.band('stone2', OUT, 11.4, 12.0, 0.42)

# the later parapet of stepped merlons along the top
I, PT = 0.25, 0.8
K.box('stone2', X0 + I, Y0 + I, X1 - I, Y0 + I + PT, 11.95, 12.9)
K.box('stone2', X0 + I, Y1 - I - PT, X1 - I, Y1 - I, 11.95, 12.9)
K.box('stone2', X0 + I, Y0 + I + PT, X0 + I + PT, Y1 - I - PT, 11.95, 12.9)
K.box('stone2', X1 - I - PT, Y0 + I + PT, X1 - I, Y1 - I - PT, 11.95, 12.9)
MW = 4.6                                                         # a minaret's shaft
MIN = [(X1 - MW, Y0 - 0.1, X1 + 0.1, Y0 + MW), (X0 - 0.1, Y1 - MW, X0 + MW, Y1 + 0.1)]
c = I + PT / 2
line = [(X0 + c, Y0 + c), (X1 - c, Y0 + c), (X1 - c, Y1 - c), (X0 + c, Y1 - c)]
for (ax, ay), (bx, by) in zip(line, line[1:] + line[:1]):
    a = math.atan2(by - ay, bx - ax)
    n = int(math.hypot(bx - ax, by - ay) / 1.7)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if any(p - 0.9 < x < r + 0.9 and q - 0.9 < y < s + 0.9 for p, q, r, s in MIN):
            continue
        K.turned_box('stone2', x, y, 1.0, PT - 0.06, 12.85, 13.6, a)
        K.turned_box('stone2', x, y, 0.5, PT - 0.18, 13.55, 14.05, a)


# ------------------------------------------------------------------ the two Mamluk minarets
def minaret(x0, y0, x1, y1, name):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('stone2', x0, y0, x1, y1, 11.9, 26.2)
    for z in (16.8, 21.6):
        K.string_course('stone2', out, z, 0.18, 0.35)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
        for z in (13.6, 18.2, 22.8):
            K.opening('dark', cx + nx * (x1 - x0) / 2, cy + ny * (y1 - y0) / 2, z, 0.8, 1.9, nx, ny, 'round', 0.3)
    K.band('stone2', out, 25.2, 25.7, 0.25)                    # the corbels under the balcony
    K.band('stone2', out, 25.6, 26.2, 0.6)
    bx0, by0, bx1, by1, q = x0 - 0.6, y0 - 0.6, x1 + 0.6, y1 + 0.6, 0.22
    K.box('stone2', bx0, by0, bx1, by0 + q, 26.15, 27.1)         # the balcony's parapet
    K.box('stone2', bx0, by1 - q, bx1, by1, 26.15, 27.1)
    K.box('stone2', bx0, by0 + q, bx0 + q, by1 - q, 26.15, 27.1)
    K.box('stone2', bx1 - q, by0 + q, bx1, by1 - q, 26.15, 27.1)
    u0, v0, u1, v1 = cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5
    K.box('stone2', u0, v0, u1, v1, 26.1, 30.2)                  # the upper stage
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
        K.opening('dark', cx + nx * 1.5, cy + ny * 1.5, 26.9, 0.9, 1.9, nx, ny, 'round', 0.3)
    K.cornice('stone2', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 30.2, 0.45, 0.6)
    lathe(f'{name}Drum', M['hbStone2'], [(1.15 * S, 0.0), (1.15 * S, 1.3 * S), (0.0, 1.3 * S)], PL.p(cx, cy, 30.15), segs=8)
    dome(f'{name}Dome', M['hbDomeLead'], cx, cy, 31.4, 1.25, 1.8, segs=24)
    K.spire(cx, cy, 33.1, 0.12, 1.6, M['gold'], sides=6, finial='ball', finial_mat=M['gold'], name=f'{name}Finial')


minaret(*MIN[0], 'hbMinaretSE')
minaret(*MIN[1], 'hbMinaretNW')

# ------------------------------------------------------------------ the prayer hall, once the Crusaders' church
HX0, NX0, NX1 = 5.0, 11.5, 20.5
NM = (NX0 + NX1) / 2
K.box('stone2', HX0, IY0, IX1, IY1, FL - 0.1, 14.2)
K.box('stone2', NX0, IY0, NX1, IY1, 14.1, 18.0)
K.prism_y('stone2', IY0, IY1, [(NX0, 17.95), (NX1, 17.95), (NM, 20.7)])
K.prism_y('lead', IY0 - 0.4, IY1 + 0.4, [(NX0 - 0.5, 17.75), (NM, 20.95), (NX1 + 0.5, 17.75), (NX1 + 0.5, 18.2), (NM, 21.4), (NX0 - 0.5, 18.2)])
K.prism_y('stone2', IY0, IY1, [(HX0, 14.05), (NX0, 14.05), (NX0, 16.0)])
K.prism_y('lead', IY0 - 0.4, IY1 + 0.4, [(HX0 - 0.5, 13.95), (NX0 + 0.1, 16.1), (NX0 + 0.1, 16.5), (HX0 - 0.5, 14.35)])
K.prism_y('stone2', IY0, IY1, [(NX1, 16.0), (NX1, 14.05), (IX1, 14.05)])
K.prism_y('lead', IY0 - 0.4, IY1 + 0.4, [(NX1 - 0.1, 16.1), (IX1 - 0.6, 14.25), (IX1 - 0.6, 14.65), (NX1 - 0.1, 16.5)])
for ny, y in ((-1.0, IY0), (1.0, IY1)):
    K.opening('dark', NM, y, 18.3, 1.0, 1.5, 0.0, ny, 'round', 0.3)
for y in (-10.0, -3.5, 3.5, 10.0):
    K.opening('dark', HX0, y, 12.2, 1.0, 1.6, -1.0, 0.0, 'round', 0.3)

# the halls of the cenotaphs: Jacob and Leah's at the far end, Abraham's and Sarah's in the courtyard
K.box('stone2', IX0, IY0, -18.5, IY1, FL - 0.1, 12.6)
K.band('stone2', [(IX0, IY0), (-18.5, IY0), (-18.5, IY1), (IX0, IY1)], 12.2, 12.6, 0.3)
for k, y in enumerate((-6.5, 6.5)):
    drum_dome(f'hbJacobDome{k}', -23.0, y, 12.55, 2.4, 2.3, 1.0)
for k, y in enumerate((-6.8, 6.8)):
    octo = [(-7.5 + 3.0 * math.cos(2 * math.pi * (j + 0.5) / 8), y + 3.0 * math.sin(2 * math.pi * (j + 0.5) / 8)) for j in range(8)]
    K.solid('stone2', octo, FL - 0.1, 12.2)
    for j in range(8):
        a = 2 * math.pi * j / 8
        K.opening('dark', -7.5 + 2.77 * math.cos(a), y + 2.77 * math.sin(a), 9.0, 0.8, 1.6, math.cos(a), math.sin(a), 'round', 0.25)
    drum_dome(f'hbCenoDome{k}', -7.5, y, 12.15, 2.1, 2.1, 0.9)

# ------------------------------------------------------------------ the Mamluk stair up the front wall to the gate
SX0, SX1, NS = -26.0, -8.4, 16
for k in range(NS):
    x0 = SX0 + (SX1 - SX0) * k / NS
    x1 = SX0 + (SX1 - SX0) * (k + 1) / NS + (0.02 if k < NS - 1 else 0.0)
    K.box('stone2', x0, Y0 - 3.0, x1, Y0 + 0.1, -0.2, FL * (k + 1) / NS)
K.box('stone2', SX1, Y0 - 3.0, -3.0, Y0 + 0.1, -0.2, FL)
K.relief('stone2', 0.0, Y0 - 3.0, 0.0, -1.0, -0.3, 0.05, [(SX0, -0.2), (-3.0, -0.2), (-3.0, FL + 1.0), (SX1, FL + 1.0), (SX0, 1.0)])
K.portal(GX, Y0, FL, 2.2, 2.8, 0.0, -1.0, orders=2, shape='pointed', frame='stone2', inner='shade', door='door', step=0.45)


def stair_z(x):
    return FL * min(NS, max(1, int((x - SX0) / (SX1 - SX0) * NS) + 1)) / NS


# ------------------------------------------------------------------ al-Jawliyya mosque against the far end
JX0, JX1, JY0, JY1 = X1 - 0.1, 39.0, -10.0, 4.0
JC = ((JX0 + JX1) / 2, (JY0 + JY1) / 2)
K.box('stone2', JX0, JY0, JX1, JY1, -0.2, 9.0)
K.cornice('stone2', [(JX0, JY0), (JX1, JY0), (JX1, JY1), (JX0, JY1)], 9.3, 0.4, 0.7)
for x in (JC[0] - 3.0, JC[0] + 3.0):
    K.opening('dark', x, JY0, 4.6, 1.0, 1.8, 0.0, -1.0, 'pointed', 0.3)
K.portal(JC[0], JY0, 0.0, 1.8, 3.0, 0.0, -1.0, orders=2, shape='pointed', frame='stone2', inner='shade', door='green', step=0.4)
drum_dome('hbJawliyya', JC[0], JC[1], 9.25, 3.6, 3.4, 1.6, windows=8)

# ------------------------------------------------------------------ the old town's houses
BUILT = []
KEEP = [(X0 - 3.0, Y0 - 5.5, X1 + 3.0, Y1 + 3.0), (JX0 - 0.5, JY0 - 2.5, JX1 + 2.5, JY1 + 2.5), (-60.0, -60.0, -3.0, Y0 - 5.0)]   # the last: the stair stays in view


def blocked(x0, y0, x1, y1):
    return any(x0 < r and x1 > p and y0 < s and y1 > q for p, q, r, s in KEEP)


def fits(x0, y0, x1, y1):
    return all(PL.r(x, y) < PL.reach - 1.6 for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))


def town_house(x0, y0, x1, y1, h):
    role = f'h{rng.randrange(len(HOUSE))}'
    BUILT.append((x0, y0, x1, y1))
    K.box(role, x0, y0, x1, y1, -0.2, h)
    K.band(role, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h - 0.1, h + 0.4, 0.12)
    floors = max(1, int((h - 0.6) / 3.1))
    for ax, ay, bx, by, nx, ny in ((x0, y0, x1, y0, 0.0, -1.0), (x0, y0, x0, y1, -1.0, 0.0)):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 2.6))
        door_at = rng.randrange(n) if ny else -1
        for f in range(floors):
            for j in range(n):
                t = (j + 0.5) / n
                px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                if f == 0 and j == door_at:
                    K.opening(rng.choice(('green', 'door')), px, py, 0.0, 1.2, 2.3, nx, ny, 'round', 0.25)
                elif rng.random() > 0.2:
                    K.opening('green' if rng.random() < 0.3 else 'dark', px, py, 1.0 + f * 3.1, 0.8, 1.3, nx, ny, 'round', 0.22)
    w, d = x1 - x0, y1 - y0
    roll = rng.random()
    if roll < 0.45:
        dx, dy, dr = x0 + w * rng.uniform(0.4, 0.6), y0 + d * rng.uniform(0.4, 0.6), min(w, d) * 0.28
        n = len(BUILT)
        lathe(f'hbRoofDrum{n}', M[f'hbH{role[1:]}'], [((dr + 0.15) * S, 0.0), ((dr + 0.15) * S, 0.75 * S), (0.0, 0.75 * S)], PL.p(dx, dy, h - 0.1), segs=24)
        dome(f'hbRoofDome{n}', M['hbHDome'], dx, dy, h + 0.6, dr, dr * 0.75, segs=24)
    elif roll < 0.7:
        rx, ry = x0 + rng.uniform(0.4, max(0.5, w - 3.0)), y0 + rng.uniform(0.4, max(0.5, d - 3.0))
        K.box(role, rx, ry, rx + 2.6, ry + 2.6, h - 0.1, h + 2.4)
        K.opening('dark', rx + 1.3, ry, h, 0.9, 1.9, 0.0, -1.0, 'round', 0.22)


def row_x(y0, y1, xa, xb):
    x = xa
    while x < xb:
        for _ in range(rng.randint(2, 4)):
            w = rng.uniform(5.0, 8.5)
            a, b = y0 + rng.uniform(0.0, 1.2), y1 - rng.uniform(0.0, 1.2)
            if fits(x, a, x + w, b) and not blocked(x, a, x + w, b):
                town_house(x, a, x + w, b, rng.uniform(6.0, 10.5))
            x += w - 0.08
        x += rng.uniform(2.6, 3.6)


def row_y(x0, x1, ya, yb):
    y = ya
    while y < yb:
        for _ in range(rng.randint(2, 4)):
            w = rng.uniform(5.0, 8.5)
            a, b = x0 + rng.uniform(0.0, 1.2), x1 - rng.uniform(0.0, 1.2)
            if fits(a, y, b, y + w) and not blocked(a, y, b, y + w):
                town_house(a, y, b, y + w, rng.uniform(6.0, 10.5))
            y += w - 0.08
        y += rng.uniform(2.6, 3.6)


row_x(-36.5, -29.5, -40.0, 50.0)
row_x(-46.0, -39.0, -30.0, 40.0)
row_x(20.5, 27.5, -40.0, 48.0)
row_x(30.0, 37.0, -22.0, 26.0)
row_y(-38.5, -33.0, -22.0, 19.0)
row_y(32.5, 39.0, 7.0, 19.5)
row_y(33.0, 40.0, -27.5, -13.0)

# ------------------------------------------------------------------ lamps, olive trees, people
for x in (-18.0, -2.0, 14.0, 27.0):
    K.lamp(x, -26.0, 4.0, role='iron')


def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 0.8
    return any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT + KEEP[:2]) or (-28.5 - m < ym < Y0 - 5.0 + m)


OLIVE = ('#6b7a4c', '#7b8a5a', '#5d6b42')
for k, (cx, cy, r) in enumerate(((-34.0, 30.0, 11.0), (34.0, 26.0, 10.0), (43.0, -22.0, 6.0), (-27.0, -31.0, 6.0), (-37.0, -18.0, 5.0))):
    tx, ty = PL.xy(cx, cy)
    wood(area=(tx, ty, r * S), kind='broadleaf', size=0.055, cap=14, seed=60 + k, colours=OLIVE, avoid=keep_clear, gaps=0.2)
spots = [(-16.0, -23.5), (-3.5, -25.0), (7.0, -22.5), (17.5, -24.5), (24.0, -21.5), (-11.0, -26.5), (31.0, -19.0), (-31.5, -6.0)]
spots += [(x, Y0 - 1.5, stair_z(x)) for x in (-21.0, -14.5)] + [(GX - 1.6, Y0 - 1.6, FL)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1267)

mats = {'stone': M['hbStone'], 'stone2': M['hbStone2'], 'court': M['hbCourt'], 'lead': M['hbLead'], 'dark': M['hbDark'], 'shade': M['hbShade'],
        'door': M['hbDoor'], 'green': M['hbGreen'], 'hdome': M['hbHDome'], 'iron': M['iron'], 'lampGlass': M['hbLamp']}
mats.update({f'h{k}': M[f'hbH{k}'] for k in range(len(HOUSE))})
K.build(mats)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hebron-old-town')
