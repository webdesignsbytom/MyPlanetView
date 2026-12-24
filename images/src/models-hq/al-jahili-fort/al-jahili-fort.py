# Al Jahili Fort in Al Ain's Jahili oasis (the Cultural Sites of Al Ain), in the high-quality look (hq.py,
# parts.py), laid out in metres (x east, y north). The square fort of the 1890s: four mud-plastered wings
# round a little court, their walls topped with pointed merlons and spiked with wooden rain spouts, small
# windows in wooden frames high up, its gate in a pointed arch; round towers at three corners and a square
# one at the fourth, each crenellated. West of it the great round tower of four rising, narrowing tiers,
# each tier's rim crenellated, its door and slits. Round them both the walled courtyard: crenellated walls
# with round corner turrets, the gatehouse with its double doors, the arcaded gallery along the north side,
# gravel and flagged walks, palms in their beds; outside, the oasis's date palms behind and the lawn and
# flagged approach in front, visitors about.
# Run: blender -b --factory-startup -P al-jahili-fort.py -- al-jahili-fort-1024.png 1024 al-jahili-fort.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1891)
PL = Plan(1.494 / 42.0)
S = PL.S
K = Kit(PL)

# ------------------------------------------------------------------ materials
M['jhMud'] = cavity(material('jhMud', '#d8b98c', 0.9, vary='#caa87a', vary_scale=1.0 / (3.0 * S), bump=0.35, bump_scale=1.0 / (0.12 * S)), 0.03, 0.55)
M['jhMud2'] = cavity(material('jhMud2', '#e3c79c', 0.9, vary='#d6b88c', vary_scale=1.0 / (2.5 * S), bump=0.3, bump_scale=1.0 / (0.12 * S)), 0.03, 0.55)
M['jhMud3'] = cavity(material('jhMud3', '#cfae80', 0.9, vary='#c09f72', vary_scale=1.0 / (3.0 * S), bump=0.35, bump_scale=1.0 / (0.12 * S)), 0.03, 0.55)
M['jhWood'] = material('jhWood', '#6f4b2e', 0.8, vary='#5e3f27', vary_scale=1.0 / (0.4 * S))
M['jhDoor'] = boarded(material('jhDoor', '#7a5434', 0.75, vary='#6a482c', vary_scale=1.0 / (0.6 * S)), 0.25 * S, strength=0.3, gap=0.3)
M['jhDark'] = material('jhDark', '#33271e', 0.9)
M['jhGravel'] = material('jhGravel', '#e2d0ad', 0.95, vary='#d4c09b', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
M['jhPave'] = rubble('jhPave', '#dccaa6', '#b8a583', 1.0, 0.6, S, vary='#cfbc97')
M['jhBed'] = material('jhBed', '#7aa548', 0.9, vary='#6c9840', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.08 * S))
M['jhPalm'] = material('jhPalm', '#4a7f36', 0.75, vary='#3d6e2d', vary_scale=14, bump=0.3, bump_scale=120)
M['jhKerb'] = material('jhKerb', '#c9b38c', 0.85)

# ------------------------------------------------------------------ the plan
EN = (-28.0, 28.0, -24.0, 25.0)                                       # the courtyard's walls
FORT = (1.0, 23.0, -3.0, 19.0)                                        # the square fort
TIER = (-14.0, -8.0)                                                  # the round tower of four tiers
GATE_X = 12.0


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle(cx, cy, r, n=40):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def merlon(role, x, y, nx, ny, z, w=0.9, h=1.05, t=0.55):
    """One pointed merlon on a wall's top, standing across the wall."""
    K.relief(role, x, y, nx, ny, -t / 2, t / 2, [(-w / 2, z - 0.05), (w / 2, z - 0.05), (w / 2, z + 0.5 * h), (0.0, z + h), (-w / 2, z + 0.5 * h)])


def merlon_line(role, a, b, z, w=0.9, gap=0.4, h=1.05, t=0.55, inset=0.3):
    """Merlons along a wall's top from a to b, set `inset` in from its outer face (the normal on the right of a->b)."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = ty, -tx
    n = max(1, int(L / (w + gap)))
    for k in range(n):
        d = (k + 0.5) * L / n
        merlon(role, a[0] + tx * d - nx * inset, a[1] + ty * d - ny * inset, nx, ny, z, w, h, t)


def merlon_ring(role, cx, cy, r, z, w=0.85, gap=0.45, h=1.0, t=0.5):
    n = max(6, int(2 * math.pi * r / (w + gap)))
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        nx, ny = math.cos(a), math.sin(a)
        merlon(role, cx + (r - t / 2 - 0.05) * nx, cy + (r - t / 2 - 0.05) * ny, nx, ny, z, w, h, t)


def spouts(a, b, z, every=5.0):
    """Wooden rain spouts poking out from a wall's top."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = ty, -tx
    n = max(1, int(L / every))
    for k in range(n):
        d = (k + 0.5) * L / n
        K.relief('wood', a[0] + tx * d, a[1] + ty * d, nx, ny, -0.1, 1.0, [(-0.13, z), (0.13, z), (0.13, z + 0.24), (-0.13, z + 0.24)])


def round_tower(cx, cy, r, h, role='mud', top='mud2', slits=()):
    lathe(f'tower{cx:.0f}_{cy:.0f}', M['jh' + role.capitalize()],
          [(r * S, -0.2 * S), (r * 0.93 * S, h * S), (0.0, h * S)], PL.p(cx, cy, 0.0), segs=40)
    K.band(top, circle(cx, cy, r * 0.93 + 0.02, 40), h - 0.6, h + 0.05, 0.22)
    merlon_ring(top, cx, cy, r * 0.93 + 0.2, h + 0.05)
    for a_deg, z in slits:
        a = math.radians(a_deg)
        rr = r * (1.0 - 0.07 * z / h)
        K.opening('dark', cx + rr * math.cos(a), cy + rr * math.sin(a), z, 0.35, 1.1, math.cos(a), math.sin(a), 'rect', 0.4)


# ------------------------------------------------------------------ the ground: courtyard gravel, walks, beds, the approach
slab('court', M['jhGravel'], [PL.xy(x, y) for x, y in rect(EN[0] + 0.3, EN[1] - 0.3, EN[2] + 0.3, EN[3] - 0.3)], G - 0.004, G + 0.02 * S, margin=0.02)
WALKS = [rect(GATE_X - 2.2, GATE_X + 2.2, EN[2] + 0.5, FORT[2] - 0.5),     # gate to the fort's door
         rect(-15.5, GATE_X - 2.2, -19.0, -16.2),                     # across to the round tower
         rect(-15.3, -12.7, -16.3, -14.6),
         rect(-24.5, -2.5, 16.6, 19.0)]                               # along the gallery's front
for k, w in enumerate(WALKS):
    slab(f'walk{k}', M['jhPave'], [PL.xy(x, y) for x, y in w], G + 0.01 * S, G + 0.08 * S, margin=0.02)
slab('approach', M['jhPave'], [PL.xy(x, y) for x, y in rect(GATE_X - 2.6, GATE_X + 2.6, -60.0, EN[2] - 0.8)], G - 0.004, G + 0.06 * S, margin=0.006)
BEDS = [(-2.0, -12.0, 3.2), (-6.0, 9.0, 2.6), (-22.0, 9.0, 3.0), (20.0, -15.0, 3.0), (-22.0, -18.5, 2.4)]
for k, (bx, by, br) in enumerate(BEDS):
    slab(f'bed{k}', M['jhBed'], [PL.xy(x, y) for x, y in circle(bx, by, br, 28)], G + 0.01 * S, G + 0.14 * S, margin=0.02)
    lathe(f'kerb{k}', M['jhKerb'], [((br + 0.25) * S, 0.0), ((br + 0.25) * S, 0.3 * S), (br * S, 0.3 * S), (br * S, 0.0)], PL.p(bx, by, 0.0), segs=40)

# ------------------------------------------------------------------ the courtyard's walls, corner turrets, gatehouse
x0, x1, y0, y1 = EN
WALL_H = 5.2
for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = ty, -tx
    K.solid('mud', [(a[0], a[1]), (b[0], b[1]), (b[0] - nx * 1.1, b[1] - ny * 1.1), (a[0] - nx * 1.1, a[1] - ny * 1.1)], -0.2, WALL_H)
    merlon_line('mud2', a, b, WALL_H)
    spouts(a, b, WALL_H - 0.8, 6.0)
K.band('mud2', rect(x0, x1, y0, y1), -0.2, 0.6, 0.18)
for cx, cy in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
    round_tower(cx, cy, 2.6, 7.2, slits=((225.0, 3.5), (315.0, 3.5), (270.0, 5.0)))
# the gatehouse in the south wall
K.box('mud3', GATE_X - 4.2, y0 - 1.0, GATE_X + 4.2, y0 + 1.8, -0.2, 7.4)
K.band('mud2', rect(GATE_X - 4.2, GATE_X + 4.2, y0 - 1.0, y0 + 1.8), 6.6, 7.4, 0.22)
merlon_line('mud2', (GATE_X - 4.2, y0 - 1.0), (GATE_X + 4.2, y0 - 1.0), 7.4)
merlon_line('mud2', (GATE_X + 4.2, y0 - 1.0), (GATE_X + 4.2, y0 + 1.8), 7.4)
merlon_line('mud2', (GATE_X - 4.2, y0 + 1.8), (GATE_X - 4.2, y0 - 1.0), 7.4)
K.portal(GATE_X, y0 - 1.0, 0.0, 3.0, 4.2, 0.0, -1.0, orders=2, shape='pointed', frame='mud2', inner='mud3', door='door', step=0.35)
for u in (-0.75, 0.75):                                               # the studs on the doors' leaves
    for z in (0.8, 1.8, 2.8):
        K.blob('wood', GATE_X + u, y0 - 1.12, z, 0.09)
K.window(GATE_X, y0 - 1.0, 5.4, 0.9, 0.9, 0.0, -1.0, shape='rect', frame='wood', glass='dark', sill=False, bars=False)
spouts((GATE_X - 4.2, y0 - 1.0), (GATE_X + 4.2, y0 - 1.0), 6.3, 3.0)

# ------------------------------------------------------------------ the arcaded gallery along the north wall
GX0, GX1 = -25.0, -2.0
K.box('mud', GX0, y1 - 5.5, GX1, y1 - 1.0, -0.2, 4.4)
K.band('mud2', rect(GX0, GX1, y1 - 5.5, y1 - 1.0), 3.9, 4.45, 0.2)
n = 9
for k in range(n):
    x = GX0 + (GX1 - GX0) * (k + 0.5) / n
    K.opening('mud2', x, y1 - 5.5, 0.0, 2.25, 3.25, 0.0, -1.0, 'pointed', 0.3)
    K.opening('dark', x, y1 - 5.5, 0.0, 1.8, 3.0, 0.0, -1.0, 'pointed', 0.4)
merlon_line('mud2', (GX0, y1 - 5.5), (GX1, y1 - 5.5), 4.45, w=0.7, gap=0.5, h=0.75, t=0.4, inset=0.25)

# ------------------------------------------------------------------ the square fort: four wings round a court, its corner towers
f0, f1, g0, g1 = FORT
FH = 8.4
K.box('mud', f0, g0, f1, g0 + 5.2, -0.2, FH)
K.box('mud', f0, g1 - 5.2, f1, g1, -0.2, FH)
K.box('mud', f0, g0 + 5.1, f0 + 5.2, g1 - 5.1, -0.2, FH)
K.box('mud', f1 - 5.2, g0 + 5.1, f1, g1 - 5.1, -0.2, FH)
OUT = rect(f0, f1, g0, g1)
K.band('mud2', OUT, -0.2, 0.8, 0.22)
K.string_course('mud2', OUT, 4.3, out=0.2, h=0.3)
K.band('mud2', OUT, FH - 0.7, FH + 0.3, 0.28)
for a, b in zip(OUT, OUT[1:] + OUT[:1]):
    merlon_line('mud2', a, b, FH + 0.3, w=0.95, gap=0.42, h=1.15)
    spouts(a, b, FH - 1.4, 4.2)
INNER = rect(f0 + 5.2, f1 - 5.2, g0 + 5.2, g1 - 5.2)
K.band('mud2', INNER, FH - 0.05, FH + 0.6, -0.35)                     # the low parapet round the inner court
# windows high up and small, in wooden frames, on the sides the camera sees
for x in (5.5, 8.5, 15.5, 18.5):
    K.window(x, g0, 5.4, 0.8, 1.2, 0.0, -1.0, shape='rect', frame='wood', glass='dark', sill=False, bars=True, depth=0.3)
    K.window(x, g0, 2.0, 0.5, 0.7, 0.0, -1.0, shape='rect', frame='wood', glass='dark', sill=False, bars=False, depth=0.3)
for k in range(5):
    y = g0 + 5.0 + k * 3.2
    K.window(f0, y, 5.4, 0.8, 1.2, -1.0, 0.0, shape='rect', frame='wood', glass='dark', sill=False, bars=True, depth=0.3)
# its gate: a pointed arch, the wooden door, a little window over it
K.box('mud3', GATE_X - 2.6, g0 - 0.6, GATE_X + 2.6, g0 + 0.2, -0.2, 6.4)
K.portal(GATE_X, g0 - 0.6, 0.0, 2.0, 3.2, 0.0, -1.0, orders=2, shape='pointed', frame='mud2', inner='mud3', door='door', step=0.3)
K.window(GATE_X, g0 - 0.6, 4.6, 0.7, 0.8, 0.0, -1.0, shape='rect', frame='wood', glass='dark', sill=False, bars=False)
merlon_line('mud2', (GATE_X - 2.6, g0 - 0.6), (GATE_X + 2.6, g0 - 0.6), 6.4, w=0.8, gap=0.35, h=0.9, t=0.45, inset=0.25)
# the corner towers: three round, one square
round_tower(f0, g0, 3.4, 12.2, slits=((200.0, 4.0), (250.0, 4.0), (300.0, 4.0), (225.0, 8.0), (275.0, 8.0)))
round_tower(f1, g0, 3.1, 11.0, slits=((250.0, 4.0), (300.0, 4.0), (340.0, 7.5)))
round_tower(f0, g1, 3.1, 11.0, slits=((160.0, 4.0), (200.0, 4.0), (230.0, 7.5)))
SQ = rect(f1 - 3.2, f1 + 3.2, g1 - 3.2, g1 + 3.2)
K.solid('mud3', SQ, -0.2, 12.6)
K.band('mud2', SQ, 11.8, 12.6, 0.25)
K.band('mud2', SQ, 6.0, 6.3, 0.15)
for a, b in zip(SQ, SQ[1:] + SQ[:1]):
    merlon_line('mud2', a, b, 12.6, w=0.85, gap=0.4)
for z in (4.0, 8.5):
    K.opening('dark', f1 + 3.2, g1, z, 0.35, 1.1, 1.0, 0.0, 'rect', 0.4)
    K.opening('dark', f1 + 1.0, g1 - 3.2, z, 0.35, 1.1, 0.0, -1.0, 'rect', 0.4)

# ------------------------------------------------------------------ the round tower of four tiers
TX, TY = TIER
TIERS = [(7.0, 0.0, 5.0), (5.8, 5.0, 9.0), (4.6, 9.0, 12.6), (3.4, 12.6, 15.8)]
for k, (r, z0, z1) in enumerate(TIERS):
    lathe(f'tier{k}', M['jhMud'] if k % 2 == 0 else M['jhMud3'], [(r * S, (z0 - 0.2) * S), (r * 0.95 * S, z1 * S), (0.0, z1 * S)], PL.p(TX, TY, 0.0), segs=56)
    K.band('mud2', circle(TX, TY, r * 0.95 + 0.02, 56), z1 - 0.55, z1 + 0.05, 0.2)
    merlon_ring('mud2', TX, TY, r * 0.95 + 0.18, z1 + 0.05, w=0.8, gap=0.42, h=0.95, t=0.45)
    n = 10 - 2 * k                                                    # slits round each tier, wooden spouts under the rim
    for j in range(n):
        a = 2 * math.pi * (j + 0.25 * k) / n
        rr = r * 0.975
        K.opening('dark', TX + rr * math.cos(a), TY + rr * math.sin(a), z0 + 0.35 * (z1 - z0), 0.3, 0.9, math.cos(a), math.sin(a), 'rect', 0.45)
        b = a + math.pi / n
        K.relief('wood', TX + r * 0.95 * math.cos(b), TY + r * 0.95 * math.sin(b), math.cos(b), math.sin(b), -0.1, 0.9,
                 [(-0.12, z1 - 1.1), (0.12, z1 - 1.1), (0.12, z1 - 0.88), (-0.12, z1 - 0.88)])
a = math.radians(-90.0)
K.portal(TX + 6.95 * math.cos(a), TY + 6.95 * math.sin(a), 0.0, 1.3, 2.4, math.cos(a), math.sin(a), orders=1, shape='pointed', frame='mud2', inner='mud3', door='door', step=0.25)

# ------------------------------------------------------------------ palms: in the courtyard's beds, and the oasis's date palms behind
PALMS = []
for k, (bx, by, br) in enumerate(BEDS):
    if by < 0.0:
        continue                                                      # none in front of the fort or the tower
    for j in range(2 if br > 2.8 else 1):
        a = rng.uniform(0, 2 * math.pi)
        PALMS.append((bx + 0.9 * j * math.cos(a), by + 0.9 * j * math.sin(a), rng.uniform(7.0, 9.0), 0.14))
BACK = (math.sin(math.radians(32.0)), math.cos(math.radians(32.0)))


def outside_ok(x, y):
    r = math.hypot(x, y)
    if r > PL.reach - 4.2:
        return False
    if EN[0] - 3.0 < x < EN[1] + 3.0 and EN[2] - 3.0 < y < EN[3] + 3.0:
        return False
    return (x * BACK[0] + y * BACK[1]) / r > -0.35 and abs(x - GATE_X) > 5.0


clumps = [(-36.0, 8.0), (-29.0, 26.0), (-14.0, 33.0), (4.0, 35.0), (22.0, 31.0), (34.0, 15.0), (35.5, -4.0)]
for cx, cy in clumps:
    for _ in range(14):
        if sum(1 for p in PALMS if math.hypot(p[0] - cx, p[1] - cy) < 6.0) >= 4:
            break
        x, y = cx + rng.uniform(-5.0, 5.0), cy + rng.uniform(-5.0, 5.0)
        if outside_ok(x, y) and all(math.hypot(x - p[0], y - p[1]) > 2.6 for p in PALMS):
            PALMS.append((x, y, rng.uniform(8.0, 11.5), 0.0))
for k, (x, y, h, z) in enumerate(PALMS):
    K.palm(x, y, h, z=z, name=f'palm{k}')
# low clipped shrubs along the approach, and groups of them on the lawn in front
for k in range(6):
    for s1 in (-1.0, 1.0):
        y = EN[2] - 4.0 - 3.0 * k
        if PL.r(GATE_X + s1 * 3.6, y) < PL.reach - 2.0:
            K.blob('shrub', GATE_X + s1 * 3.6, y, 0.5, 0.8, 0.8)
for gx, gy in ((-12.0, -30.0), (-26.0, -27.0), (26.0, -28.0), (-33.0, -16.0), (0.0, -33.0)):
    for j in range(rng.randint(3, 5)):
        x, y = gx + rng.uniform(-2.4, 2.4), gy + rng.uniform(-1.6, 1.6)
        if PL.r(x, y) < PL.reach - 2.0:
            r = rng.uniform(0.9, 1.4)
            K.blob('shrub', x, y, r * 0.75, r, 0.8)

# ------------------------------------------------------------------ visitors
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 30:
        break
    x, y = rng.uniform(-27.0, 27.0), rng.uniform(-40.0, 24.0)
    in_court = EN[0] + 2.0 < x < EN[1] - 2.0 and EN[2] + 2.0 < y < EN[3] - 6.5
    on_approach = abs(x - GATE_X) < 2.0 and y < EN[2] - 2.0
    if not (in_court or on_approach):
        continue
    if FORT[0] - 4.0 < x < FORT[1] + 4.0 and FORT[2] - 4.0 < y < FORT[3] + 4.0 or math.hypot(x - TX, y - TY) < 8.5:
        continue
    if any(math.hypot(x - bx, y - by) < br + 0.8 for bx, by, br in BEDS) or any(math.hypot(x - p, y - q) < 2.2 for p, q in SPOTS):
        continue
    SPOTS.append((x, y))
K.people(SPOTS, PL.people_scale(1.5), seed=1891)

K.build({'mud': M['jhMud'], 'mud2': M['jhMud2'], 'mud3': M['jhMud3'], 'wood': M['jhWood'], 'door': M['jhDoor'], 'dark': M['jhDark'],
         'palm': M['jhPalm'], 'shrub': M['leafDark']})
render('al-jahili-fort')
