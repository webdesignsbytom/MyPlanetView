# Blaenavon Industrial Landscape (Wales), shown by Blaenavon Ironworks, built to the HQ standard (hq.py,
# parts.py, scenery.py), laid out in metres (a across, b up the hillside), seen from the corner over the
# yard: the row of stone blast furnaces built into the hillside, their casting arches, the retaining wall and
# the charging bank above; the tall stone water-balance tower with its tiers of great arches; the casting
# houses with slate roofs; Stack Square's grey stone cottages with slate roofs and chimneys round their
# square, fronts to the camera; up the slope behind, Big Pit's steel headframe with its two wheels and the
# brick winding house; moorland grass and bracken drifts from scenery.py, the hill falling away inside the rim.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(4411)
R = 40.0
PL = Plan(1.494 / R)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # corner-on: the furnace fronts and the cottages face the camera
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


nf, nw, ne = N2(0.0, -1.0), N2(-1.0, 0.0), N2(1.0, 0.0)

# ------------------------------------------------------------------ materials
M['blStone'] = masonry('blStone', '#8e877b', '#7c766b', scale=1.0 / (0.5 * S), vary='#857f73')
M['blStoneL'] = masonry('blStoneL', '#a29b8e', '#8f897d', scale=1.0 / (0.4 * S), vary='#999285')
M['blTrim'] = material('blTrim', '#c9c2b2', 0.85)
M['blSlate'] = material('blSlate', '#4d535c', 0.8, vary='#454b53', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.1 * S))
M['blBrick'] = masonry('blBrick', '#8e4b36', '#9c8473', scale=1.0 / (0.2 * S), vary='#854632')
M['blSteel'] = material('blSteel', '#3b4046', 0.55, metallic=0.5)
M['blGravel'] = material('blGravel', '#8f8878', 0.95, vary='#857e6f', vary_scale=1.0 / (0.6 * S))
M['blGravelD'] = material('blGravelD', '#756f63', 0.95, vary='#665f52', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.15 * S))
M['blDoor'] = boarded(material('blDoor', '#6a3a2a', 0.75), 0.25 * S, strength=0.3, gap=0.3)
M['blDark'] = material('blDark', '#24221f', 0.95)
M['blGlass'] = material('blGlass', '#38434a', 0.35)
M['blIron'] = material('blIron', '#2f3133', 0.5, metallic=0.6)
M['blLamp'] = material('blLamp', '#f3ecd2', 0.4)

# ------------------------------------------------------------------ the ground: the yard, the charging bank behind the furnaces, the hillside, falling away inside the rim
WALL_A0, WALL_A1, WALL_B0, WALL_B1, BANK = -30.0, 14.0, 1.5, 4.4, 9.0         # the furnace fronts at WALL_B0, the wall's face behind at WALL_F
WALL_F = 3.2


def H(a, b):
    """The ground in metres: the yard at 0, the bank stepping up behind the retaining wall (more gently beyond
    its ends), the hillside rising on behind, all brought down to the base before the rim."""
    widen = 9.0 * (sst(WALL_A1, WALL_A1 + 8.0, a) + sst(-WALL_A0, -WALL_A0 + 6.0, -a))
    z = BANK * sst(WALL_F + 0.1, WALL_B1 + widen, b) + 0.2 * max(0.0, b - WALL_B1)
    return z * (1.0 - sst(29.0, 38.0, math.hypot(a, b)))


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#6f8a42', '#7a944a'), earth='#6f8a42', cut='#68833e')
land.build()
YARD = [(-30.0, -9.5), (14.0, -9.5), (14.0, WALL_F), (-30.0, WALL_F)]
slab('yard', M['blGravel'], [PL.xy(*P2(*p)) for p in YARD], G - 0.004, G + 0.03 * S, margin=0.03, ground=False)
TRACK = [(-27.0, -9.5), (-21.5, -9.5), (-22.5, -15.0), (-24.2, -19.5), (-25.6, -22.6), (-26.4, -23.6), (-27.2, -21.5), (-28.0, -16.5)]   # fading short of the rim
slab('track', M['blGravel'], [PL.xy(*P2(*p)) for p in TRACK], G - 0.003, G + 0.036 * S, margin=0.03, ground=False)
TRACK_END = [(-23.4, -17.5), (-24.2, -19.5), (-25.6, -22.6), (-26.4, -23.6), (-27.2, -21.5), (-27.9, -17.5)]   # darker stony gravel where it fades out
slab('trackEnd', M['blGravelD'], [PL.xy(*P2(*p)) for p in TRACK_END], G - 0.003, G + 0.05 * S, margin=0.03, ground=False)


def frustum(role, ca, cb, w0, w1, z0, z1, back=0.0):
    """A tapering square stack, w0 wide at z0 and w1 at z1, its back face kept upright (back=1) against the bank."""
    bm = K.bm(role)
    lo = [(ca - w0 / 2, cb - w0 / 2), (ca + w0 / 2, cb - w0 / 2), (ca + w0 / 2, cb + w0 / 2), (ca - w0 / 2, cb + w0 / 2)]
    hi = [(ca - w1 / 2, cb - w1 / 2 + (w0 - w1) / 2 * back), (ca + w1 / 2, cb - w1 / 2 + (w0 - w1) / 2 * back),
          (ca + w1 / 2, cb + w1 / 2 + (w0 - w1) / 2 * back), (ca - w1 / 2, cb + w1 / 2 + (w0 - w1) / 2 * back)]
    v0 = [bm.verts.new(PL.p(*P2(*q), z0)) for q in lo]
    v1 = [bm.verts.new(PL.p(*P2(*q), z1)) for q in hi]
    bm.faces.new(v0[::-1])
    bm.faces.new(v1)
    for k in range(4):
        bm.faces.new([v0[k], v0[(k + 1) % 4], v1[(k + 1) % 4], v1[k]])


def beam(role, p0, p1, w=0.3):
    """A square steel member between two points (a, b, z) in metres."""
    A, B = Vector((*P2(p0[0], p0[1]), p0[2])), Vector((*P2(p1[0], p1[1]), p1[2]))
    t = (B - A).normalized()
    u = t.cross(Vector((0.0, 0.0, 1.0)))
    u = u.normalized() if u.length > 1e-6 else Vector((1.0, 0.0, 0.0))
    v = t.cross(u).normalized()
    bm = K.bm(role)
    c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    e0 = [bm.verts.new(PL.p(*(A + (u * i + v * j) * (w / 2)))) for i, j in c]
    e1 = [bm.verts.new(PL.p(*(B + (u * i + v * j) * (w / 2)))) for i, j in c]
    bm.faces.new(e0[::-1])
    bm.faces.new(e1)
    for k in range(4):
        bm.faces.new([e0[k], e0[(k + 1) % 4], e1[(k + 1) % 4], e1[k]])


def pitch_roof(role, a0, a1, b0, b1, z, rise, along_a=True, eave=0.35):
    """A pitched roof over a rectangle, its ridge along a (or along b)."""
    if along_a:
        K.side_prism(role, *P2((a0 + a1) / 2, (b0 + b1) / 2), *N2(0.0, 1.0), a1 - a0 + 2 * eave,
                     [(-(b1 - b0) / 2 - eave, z), ((b1 - b0) / 2 + eave, z), (0.0, z + rise)])
    else:
        K.side_prism(role, *P2((a0 + a1) / 2, (b0 + b1) / 2), *N2(1.0, 0.0), b1 - b0 + 2 * eave,
                     [(-(a1 - a0) / 2 - eave, z), ((a1 - a0) / 2 + eave, z), (0.0, z + rise)])


# ------------------------------------------------------------------ the retaining wall and the row of blast furnaces built into the bank, their casting arches
K.solid('stone', rect(WALL_A0, WALL_A1, WALL_F, WALL_B1), -0.2, BANK + 0.3)
K.cornice('stoneL', rect(WALL_A0, WALL_A1, WALL_F, WALL_B1), BANK + 0.3, out=0.25, h=0.35)
FURN = (-26.0, -17.0, -8.0, 1.0, 10.0)
for k, fa in enumerate(FURN):
    K.solid('stone', rect(fa - 3.7, fa + 3.7, WALL_B0, WALL_B0 + 7.4), -0.2, 6.5)        # upright below, the tapering stack above
    K.string_course('stoneL', rect(fa - 3.7, fa + 3.7, WALL_B0, WALL_B0 + 7.4), 6.5, out=0.2, h=0.4)
    frustum('stone', fa, WALL_B0 + 3.7, 7.4, 5.4, 6.5, 12.5, back=1.0)
    K.solid('stoneL', rect(fa - 2.95, fa + 2.95, WALL_B0 + 1.75, WALL_B0 + 7.65), 12.5, 13.1)
    K.portal(*P2(fa, WALL_B0 - 0.05), 0.0, 3.2, 4.6, *nf, orders=2, shape='round', frame='stoneL', inner='dark', door='dark', step=0.3)
    K.window(*P2(fa - 3.7, WALL_B0 + 3.7), 1.0, 1.4, 2.6, *nw, shape='round', frame='stoneL', glass='dark', sill=False, bars=False)

# the casting houses before two of the furnaces: stone walls, slate roofs, their gables to the yard
for ca in (FURN[1], FURN[3]):
    a0, a1, b0, b1 = ca - 4.0, ca + 4.0, -7.5, WALL_B0
    K.solid('stoneL', rect(a0, a1, b0, b1), -0.2, 5.5)
    pitch_roof('slate', a0, a1, b0, b1, 5.5, 3.0, along_a=False)
    fx, fy = P2(ca, b0)
    K.relief('stoneL', fx, fy, *nf, 0.0, 0.12, [(-3.75, 5.5), (3.75, 5.5), (0.0, 8.2)])
    K.portal(fx, fy, 0.0, 2.8, 3.8, *nf, orders=1, shape='round', frame='trim', inner='dark', door='door', step=0.2)
    K.window(fx, fy, 6.0, 0.9, 1.0, *nf, shape='round', frame='trim', glass='dark', sill=False, bars=False)
    for b in (-5.0, -1.5):
        K.window(*P2(a0, b), 1.4, 1.2, 2.0, *nw, shape='round', frame='trim', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the water-balance tower: stone, corner piers, three tiers of great arches, cornice
WA0, WA1, WB0, WB1, WTH = 15.5, 21.5, -4.5, 1.5, 25.0
K.solid('stone', rect(WA0, WA1, WB0, WB1), -0.2, WTH)
K.band('stoneL', rect(WA0, WA1, WB0, WB1), -0.1, 1.0, 0.15)
for z in (8.3, 16.3):
    K.string_course('stoneL', rect(WA0, WA1, WB0, WB1), z, out=0.25, h=0.4)
K.cornice('stoneL', rect(WA0, WA1, WB0, WB1), WTH - 0.5, out=0.45, h=0.6)
for (pa, pb), n in ((((WA0 + WA1) / 2, WB0), nf), ((WA0, (WB0 + WB1) / 2), nw)):
    x, y = P2(pa, pb)
    for u in (-3.0, 2.3):
        K.relief('stoneL', x, y, *n, 0.0, 0.2, [(u, 1.0), (u + 0.7, 1.0), (u + 0.7, WTH - 0.5), (u, WTH - 0.5)])
    for z0, hh in ((1.0, 6.6), (9.0, 6.6), (17.0, 6.6)):
        K.window(x, y, z0, 3.6, hh, *n, shape='round', frame='stoneL', glass='dark', sill=False, bars=False, depth=0.5)

# ------------------------------------------------------------------ Stack Square: grey stone cottages with slate roofs and chimneys round three sides of the square, fronts to the camera
FRONT_SPECS = ((0.3, 0.0, 1.0, 2.1, 'door'), (0.72, 0.9, 1.0, 1.4, 'glass'), (0.3, 3.7, 0.9, 1.3, 'glass'), (0.72, 3.7, 0.9, 1.3, 'glass'))


def face_windows(p0, p1, n, units):
    """A door and sash windows for each cottage along a row's front from p0 to p1 (plan), its outward normal n."""
    nx, ny = N2(*n)
    for i in range(units):
        for t, z, w, h, glass in FRONT_SPECS:
            u = (i + t) / units
            x, y = P2(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
            K.window(x, y, z, w, h, nx, ny, shape='rect', frame='trim', glass=glass, sill=glass == 'glass', bars=False)


def cottage_row(a0, a1, b0, b1, along_a, units, h=6.0, rise=2.6):
    """A row of two-storey cottages: fronts on the -b side (along_a) or the -a side, a gable to the camera at the near end."""
    K.solid('stoneL', rect(a0, a1, b0, b1), -0.2, h)
    pitch_roof('slate', a0, a1, b0, b1, h, rise, along_a=along_a)
    L = (a1 - a0) if along_a else (b1 - b0)
    for i in range(units + 1):                                        # chimneys on the ridge at the party walls
        t = i / units
        ca, cb = (a0 + 0.5 + (L - 1.0) * t, (b0 + b1) / 2) if along_a else ((a0 + a1) / 2, b0 + 0.5 + (L - 1.0) * t)
        K.solid('stone', rect(ca - 0.45, ca + 0.45, cb - 0.35, cb + 0.35), h + rise - 0.6, h + rise + 1.1)
        K.solid('stoneL', rect(ca - 0.55, ca + 0.55, cb - 0.45, cb + 0.45), h + rise + 1.1, h + rise + 1.35)
    if along_a:
        face_windows((a0, b0), (a1, b0), (0.0, -1.0), units)
        x, y = P2(a0, (b0 + b1) / 2)
        K.relief('stoneL', x, y, *nw, 0.0, 0.1, [(-(b1 - b0) / 2 + 0.2, h), ((b1 - b0) / 2 - 0.2, h), (0.0, h + rise - 0.25)])
    else:
        face_windows((a0, b0), (a0, b1), (-1.0, 0.0), units)
        x, y = P2((a0 + a1) / 2, b0)
        K.relief('stoneL', x, y, *nf, 0.0, 0.1, [(-(a1 - a0) / 2 + 0.2, h), ((a1 - a0) / 2 - 0.2, h), (0.0, h + rise - 0.25)])
        K.window(x, y, 1.1, 0.8, 1.1, *nf, shape='rect', frame='trim', glass='glass', sill=True, bars=False)


ROWS = [(2.5, 27.5, -18.5, -12.5, True, 5), (2.5, 8.0, -29.0, -18.5, False, 3), (22.0, 27.5, -24.0, -18.5, False, 2)]
for r_ in ROWS:
    cottage_row(*r_)
LANE = [(8.0, -20.6), (22.0, -20.6), (22.0, -18.5), (8.0, -18.5)]
slab('lane', M['blGravel'], [PL.xy(*P2(*p)) for p in LANE], G - 0.003, G + 0.03 * S, margin=0.03, ground=False)

# ------------------------------------------------------------------ up the slope behind: Big Pit's steel headframe with its two wheels, and the brick winding house
HA, HB = -1.0, 23.5
ZG = H(HA, HB)
LEG0, LEG1, HT = 2.3, 1.2, 14.0


def corner(k, f):
    """Leg k's point at fraction f of the frame's height."""
    sa, sb = ((-1, -1), (1, -1), (1, 1), (-1, 1))[k]
    w = LEG0 + (LEG1 - LEG0) * f
    return (HA + sa * w, HB + sb * w, ZG - 0.4 + (HT + 0.4) * f)


for k in range(4):
    beam('steel', corner(k, 0.0), corner(k, 1.0), 0.4)
LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)
for k in range(4):
    j = (k + 1) % 4
    for f0, f1 in zip(LEVELS[:-1], LEVELS[1:]):
        beam('steel', corner(k, f1), corner(j, f1), 0.25)
        beam('steel', corner(k, f0), corner(j, f1), 0.18)
        beam('steel', corner(j, f0), corner(k, f1), 0.18)
K.solid('steel', rect(HA - 1.7, HA + 1.7, HB - 1.7, HB + 1.7), ZG + HT, ZG + HT + 0.35)
for sb in (-1.0, 1.0):                                                # the back-stays, leaning to the winding house
    beam('steel', (HA - LEG1, HB + sb * LEG1, ZG + HT), (HA - 9.0, HB + sb * 1.6, H(HA - 9.0, HB + sb * 1.6) - 0.3), 0.4)
    beam('steel', (HA - 3.0, HB + sb * 1.3, ZG + HT * 0.62), (HA - 6.0, HB + sb * 1.45, ZG + HT * 0.3), 0.2)
WR, WZ = 1.75, ZG + HT + 1.9
for wb in (HB - 0.75, HB + 0.75):                                     # two winding wheels, rims, spokes and hubs
    x, y = P2(HA, wb)
    n = 20
    for k in range(n):
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        K.relief('steel', x, y, *nf, -0.12, 0.12, [(WR * math.cos(t0), WZ + WR * math.sin(t0)), (WR * math.cos(t1), WZ + WR * math.sin(t1)),
                                                    ((WR - 0.28) * math.cos(t1), WZ + (WR - 0.28) * math.sin(t1)), ((WR - 0.28) * math.cos(t0), WZ + (WR - 0.28) * math.sin(t0))])
    for k in range(4):
        t = math.pi * k / 4
        c, s_ = math.cos(t), math.sin(t)
        K.relief('steel', x, y, *nf, -0.06, 0.06, [(-WR * c - 0.07 * s_, WZ - WR * s_ + 0.07 * c), (WR * c - 0.07 * s_, WZ + WR * s_ + 0.07 * c),
                                                    (WR * c + 0.07 * s_, WZ + WR * s_ - 0.07 * c), (-WR * c + 0.07 * s_, WZ - WR * s_ - 0.07 * c)])
    K.relief('steel', x, y, *nf, -0.2, 0.2, [(0.3 * math.cos(2 * math.pi * k / 8), WZ + 0.3 * math.sin(2 * math.pi * k / 8)) for k in range(8)])
for sb in (-1.0, 1.0):                                                # the wheels' bearers
    beam('steel', (HA - 1.6, HB + sb * 1.25, ZG + HT + 0.3), (HA, HB + sb * 1.25, WZ), 0.22)
    beam('steel', (HA + 1.6, HB + sb * 1.25, ZG + HT + 0.3), (HA, HB + sb * 1.25, WZ), 0.22)
beam('steel', (HA, HB - 1.4, WZ), (HA, HB + 1.4, WZ), 0.2)

WH = (-16.5, -9.5, 20.5, 26.5)                                       # the winding house: brick, a slate roof, round-headed windows
wz = [H(a, b) for a in WH[:2] for b in WH[2:]]
WZ0, WZ1 = min(wz) - 0.4, max(wz) + 5.0
K.solid('brick', rect(*WH), WZ0, WZ1)
K.band('stoneL', rect(*WH), WZ0, max(wz) + 0.5, 0.12)
pitch_roof('slate', *WH, WZ1, 2.6, along_a=True)
x, y = P2(WH[0], (WH[2] + WH[3]) / 2)
K.relief('brick', x, y, *nw, 0.0, 0.1, [(-2.8, WZ1), (2.8, WZ1), (0.0, WZ1 + 2.35)])
K.window(x, y, WZ1 - 3.6, 1.5, 2.6, *nw, shape='round', frame='stoneL', glass='glass', sill=True, bars=True)
for a in (-14.5, -11.5):
    fx, fy = P2(a, WH[2])
    K.window(fx, fy, max(wz) + 1.0, 1.3, 2.4, *nf, shape='round', frame='stoneL', glass='glass', sill=True, bars=True)
K.chimney(*P2(-11.0, 25.2), WZ1 + 0.5, 4.5, w=1.1, role='brick', cap='stoneL')

# ------------------------------------------------------------------ the hillside: moorland grass and bracken drifts, two grouped clumps up the slope; people
BUILT = [(WALL_A0 - 0.5, WALL_A1 + 0.5, -9.5, WALL_B1 + 0.3), (-28.5, -21.0, -18.5, -9.5), (WA0, WA1, WB0, WB1), WH,
         (HA - 2.6, HA + 2.6, HB - 2.6, HB + 2.6), (HA - 10.0, HA - 1.0, HB - 2.0, HB + 2.0), (8.0, 22.0, -20.6, -18.5)]
BUILT += [r_[:4] for r_ in ROWS]
BUILT += [(fa - 3.7, fa + 3.7, WALL_B0, WALL_B0 + 7.6) for fa in FURN]


def clearance(a, b):
    """Metres from (a, b) to the nearest building, yard or track (below 0 inside one)."""
    best = 99.0
    for a0, a1, b0, b1 in BUILT:
        dx, dy = max(a0 - a, 0.0, a - a1), max(b0 - b, 0.0, b - b1)
        best = min(best, math.hypot(dx, dy) if dx > 0.0 or dy > 0.0 else -1.0)
    return best


def moor(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.16, b * 0.16, 3.3))) + 0.12 + 0.12 * (1.0 - sst(-30.0, -18.0, b)), clearance(a, b) - 0.8)


def bracken(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.11, b * 0.11, 9.7))) - 0.12 + 0.3 * sst(2.0, 14.0, b) + 0.2 * (1.0 - sst(-30.0, -18.0, b)),
               clearance(a, b) - 1.2)


for k, (ca, cb, gr) in enumerate(((23.0, 15.0, 4.2), (-23.0, 18.0, 3.4), (14.0, -31.0, 2.8), (-12.0, -31.0, 3.0))):
    cx, cy = P2(ca, cb)
    wood(land, (cx, cy, gr * S), kind='broadleaf', size=0.07, density=3.0, cap=max(3, int(gr * 1.6)), seed=4420 + k, gaps=0.0, edge=0.1,
         colours=('#3f5f2a', '#4a6b30', '#55763a'))
grass_drifts(land, moor, size=0.024, density=4.0, cap=1800, seed=4431, colours=('#4f6b30', '#5a7536', '#46622b'))
grass_drifts(land, bracken, size=0.026, density=3.0, cap=1300, seed=4432, colours=('#8a7a3e', '#9b8443', '#6f7a3a'))

SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 14:
        break
    a, b = rng.uniform(-28.0, 22.0), rng.uniform(-28.0, 1.0)
    in_yard = -29.0 < a < 13.5 and -9.0 < b < 0.8 and all(not (fa - 4.0 < a < fa + 4.0 and b > -7.8) for fa in (FURN[1], FURN[3]))
    in_square = 9.0 < a < 21.0 and -28.0 < b < -19.0
    if not (in_yard or in_square):
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q_) < 2.6 for p, q_, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.04))
K.people(SPOTS, PL.people_scale(1.5), seed=4433)

roles = {'stone': M['blStone'], 'stoneL': M['blStoneL'], 'trim': M['blTrim'], 'slate': M['blSlate'], 'brick': M['blBrick'], 'steel': M['blSteel'],
         'door': M['blDoor'], 'dark': M['blDark'], 'glass': M['blGlass'], 'iron': M['blIron'], 'lampGlass': M['blLamp']}
K.build(roles)
render('blaenavon-industrial-landscape')
