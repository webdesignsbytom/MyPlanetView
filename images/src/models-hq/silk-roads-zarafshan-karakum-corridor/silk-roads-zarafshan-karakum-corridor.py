# Silk Roads: Zarafshan-Karakum Corridor, in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres: Rabat-i Malik, the Karakhanid caravanserai on the road from Bukhara to Samarkand. Its restored south
# front: the great portal (pishtaq) with its deep pointed niche, framed bands and corner columns, the walls
# beside it ribbed with big brick half-columns joined by arches at the top, falling to low ruined stumps out to
# the round corner towers; behind it the excavated square, its rows of cells, the court and the northern hall
# as low brick footings; across the M-37 road the Malik Sardoba, the domed brick cistern that fed it; the
# steppe round them, mulberry groups, people.
# Run: blender -b --factory-startup -P silk-roads-zarafshan-karakum-corridor.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1078)
PL = Plan(0.040, origin=(0.0, -10.0))
S = PL.S
M['rmBrick'] = cavity(material('rmBrick', '#d3b083', 0.9, vary='#c7a376', vary_scale=14, bump=0.3, bump_scale=180), 0.04, 0.5)
M['rmTrim'] = cavity(material('rmTrim', '#e0c398', 0.88, vary='#d6b78b', vary_scale=14, bump=0.25, bump_scale=180), 0.04, 0.5)
M['rmOld'] = cavity(material('rmOld', '#b4936a', 0.95, vary='#a6865f', vary_scale=10, bump=0.5, bump_scale=140), 0.05, 0.45)
M['rmShade'] = material('rmShade', '#8a7055', 0.92)
M['rmDark'] = material('rmDark', '#2b241d', 0.95)
M['rmDome'] = cavity(banded(material('rmDome', '#cda97b', 0.9, vary='#c09c6e', vary_scale=16, bump=0.35, bump_scale=200), 'Z', 0.314 / (0.7 * S), strength=0.22), 0.04, 0.5)
M['rmDirt'] = material('rmDirt', '#a88f6d', 0.96, vary='#9a8263', vary_scale=40, bump=0.3, bump_scale=600)
M['rmSpoil'] = material('rmSpoil', '#bfa684', 0.96, vary='#b29a79', vary_scale=40, bump=0.35, bump_scale=600)
M['rmPave'] = material('rmPave', '#cdbf9f', 0.95, vary='#c3b493', vary_scale=40, bump=0.2, bump_scale=600)
M['rmShoulder'] = material('rmShoulder', '#b9aa88', 0.96, vary='#ae9f7e', vary_scale=40, bump=0.25, bump_scale=600)
M['rmAsphalt'] = material('rmAsphalt', '#8c8476', 0.92, vary='#82796b', vary_scale=60, bump=0.2, bump_scale=800)
M['rmMark'] = material('rmMark', '#d8d2c3', 0.85)

YF, WT = -8.0, 3.0                                    # the south front's outer face, the walls' thickness
EX = 40.0                                             # the square's half-width (outer faces)
YR = -17.0                                            # the M-37 road's centre line
SX, SY, SR = 16.0, -30.0, 7.4                         # the Malik Sardoba: centre, the drum's radius
REACH_M = PL.reach


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: steppe, the excavated square, the road
class Steppe(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            if abs(ym - YR) < 3.0:
                return IA
            if abs(ym - YR) < 4.3 + 0.4 * math.sin(xm / 6.0):
                return ISH
            if abs(xm) < 3.0 and YF - 3.5 > ym > YR:
                return IP
            if abs(xm) < EX and ym > YF:
                return ISP if spoil(xm, ym) > 0.3 or mnoise.noise(Vector((x * 7.0, y * 7.0, 2.1))) > 0.12 else ID
            if math.hypot(xm - SX, ym - SY) < SR + 4.5 + 0.8 * math.sin(math.atan2(ym - SY, xm - SX) * 3.0):
                return ISH
        return Land.pick(self, z, nzv, x, y)


HEAPS = [(-18.0, 12.0, 3.4, 1.4), (17.0, 21.0, 3.0, 1.2), (-10.0, 23.5, 2.8, 1.0), (20.0, 8.5, 2.6, 1.1), (-23.0, 21.0, 2.6, 0.9)]


def spoil(xm, ym):
    """The excavators' spoil heaps in the court, in metres high."""
    return sum(h * math.exp(-((xm - hx) ** 2 + (ym - hy) ** 2) / (r * r)) for hx, hy, r, h in HEAPS)


def ground_h(x, y):
    xm, ym = to_m(x, y)
    calm = sst(4.0, 7.0, abs(ym - YR))                # flat under the road and its shoulders
    dug = sst(-0.5, 0.5, EX - abs(xm)) * sst(YF - 0.5, YF + 0.5, ym)
    lumps = dug * (0.08 * mnoise.noise(Vector((xm * 0.35, ym * 0.35, 0.9))) + spoil(xm, ym)) * S
    return 0.003 * calm * mnoise.noise(Vector((x * 1.5, y * 1.5, 0.4))) + lumps


land = Steppe(base=ground_h, grass=('#8f9650', '#a8a668'), earth='#a8946c', cut='#8c7a5a')
IA = land.mat(M['rmAsphalt'])
ISH = land.mat(M['rmShoulder'])
IP = land.mat(M['rmPave'])
ID = land.mat(M['rmDirt'])
ISP = land.mat(M['rmSpoil'])
land.build()
K = Kit(PL)


def parch(w, zs, rise=0.62, n=9):
    """A smooth two-centred pointed arch of span w springing at zs, as (u, z) from left to right."""
    r = rise * w
    c = (r * r - w * w / 4.0) / w
    R = c + w / 2.0
    top = math.atan2(r, -c)
    left = [(c + R * math.cos(math.pi + (top - math.pi) * k / n), zs + R * math.sin(math.pi + (top - math.pi) * k / n)) for k in range(n + 1)]
    return left + [(-u, z) for u, z in reversed(left[:-1])]


def column(role, x, y, r, z0, z1, segs=18):
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S,
                          matrix=Matrix.Translation(PL.p(x, y, (z0 + z1) / 2.0)))


def falloff(x, y, keep=4.0, fade=4.0):
    """1 well inside the base, falling to 0 near its edge: ruins crumble away before the rim."""
    return max(0.0, min(1.0, (REACH_M - keep - PL.r(x, y)) / fade))


def ruin(x0, y0, x1, y1, t, h, seed, role='old', step=1.8):
    """A ruined wall from (x0, y0) to (x1, y1): short blocks of uneven height, crumbling out near the rim."""
    rr = random.Random(seed)
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, round(L / step))
    a = math.atan2(y1 - y0, x1 - x0)
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        cx, cy = x0 + (x1 - x0) * (u0 + u1) / 2, y0 + (y1 - y0) * (u0 + u1) / 2
        hh = h * rr.uniform(0.7, 1.1) * falloff(cx, cy)
        if hh < 0.25:
            continue
        K.turned_box(role, cx, cy, L / n + 0.02, t * rr.uniform(0.9, 1.05), -0.3, hh, a)


# ------------------------------------------------------------------ the great portal (pishtaq)
PX, PH = 9.5, 15.5                                    # half-width, height
YP = YF - 3.0                                         # its front face
NW, ZS, ND = 8.2, 8.0, 4.0                            # the niche: span, springing, depth
YN = YP + ND                                          # the niche's back
K.box('brick', -PX, YP, -NW / 2, YN, -0.5, PH)
K.box('brick', NW / 2, YP, PX, YN, -0.5, PH)
K.box('brick', -PX, YN, PX, YF + WT + 1.0, -0.5, PH)
K.relief('brick', 0.0, YP, 0.0, -1.0, -ND, 0.0, parch(NW, ZS) + [(NW / 2, PH), (-NW / 2, PH)])
K.opening('dark', 0.0, YN, 0.0, 3.4, 6.2, 0.0, -1.0, 'pointed', 0.3)
K.opening('dark', 0.0, YN, 7.7, 1.7, 1.8, 0.0, -1.0, 'rect', 0.3)
K.relief('shade', 0.0, YN, 0.0, -1.0, -0.05, 0.08, [(-2.2, 0.0), (2.2, 0.0), (2.2, 6.9), (-2.2, 6.9)])
# the framing bands: the rectangle round the niche, the arch band, the spandrel roundels, blind panels
FO, FI = PX - 1.3, PX - 2.1
K.relief('trim', 0.0, YP, 0.0, -1.0, -0.1, 0.22, [(-FO, 0.0), (-FI, 0.0), (-FI, PH - 1.1), (FI, PH - 1.1), (FI, 0.0), (FO, 0.0), (FO, PH - 0.4), (-FO, PH - 0.4)])
outer, inner = parch(NW + 1.0, ZS), parch(NW, ZS)
K.relief('trim', 0.0, YP, 0.0, -1.0, -0.1, 0.32, [(-NW / 2 - 0.5, 0.0)] + outer + [(NW / 2 + 0.5, 0.0), (NW / 2, 0.0)] + list(reversed(inner)) + [(-NW / 2, 0.0)])
for s in (-1, 1):
    K.relief('trim', s * 5.9, YP, 0.0, -1.0, -0.1, 0.18, [(0.6 * math.cos(2 * math.pi * k / 10), PH - 2.9 + 0.6 * math.sin(2 * math.pi * k / 10)) for k in range(10)])
    K.opening('shade', s * 6.0, YP, 1.0, 1.4, 5.2, 0.0, -1.0, 'pointed', 0.14)
    column('brick', s * (PX - 0.35), YP + 0.35, 0.95, -0.5, PH + 0.5)
    lathe(f'rmCap{s}', M['rmTrim'], [(1.15 * S, (PH + 0.5) * S), (1.15 * S, (PH + 0.95) * S), (0.0, (PH + 0.95) * S)], PL.p(s * (PX - 0.35), YP + 0.35, 0.0), segs=24)
K.band('trim', [(-PX, YP), (PX, YP), (PX, YF + WT + 1.0), (-PX, YF + WT + 1.0)], PH - 1.0, PH - 0.55, 0.18)

# ------------------------------------------------------------------ the south front: ribbed walls, ruined wings, towers
CR, CSP = 0.95, 3.4                                   # the half-columns' radius and spacing
HI = 9.0                                              # the restored walls' height
for s in (-1, 1):
    x_lo, x_hi = PX, 20.0
    K.box('brick', min(s * x_lo, s * x_hi), YF, max(s * x_lo, s * x_hi), YF + WT, -0.5, HI)
    K.box('trim', min(s * x_lo, s * x_hi), YF - CR - 0.2, max(s * x_lo, s * x_hi), YF + WT, HI - 0.45, HI + 0.15)
    for a, b, h in ((20.0, 21.2, 7.0), (21.2, 22.4, 5.0), (22.4, 23.6, 3.2)):     # the restored part's broken end
        K.box('old', min(s * a, s * b), YF, max(s * a, s * b), YF + WT, -0.5, h)
    xs = [11.6 + CSP * k for k in range(8)]           # 11.6 ... 35.4
    for k, x in enumerate(xs):
        top = HI - 0.45 if x < 19.0 else (5.6 if x < 23.0 else 2.6 * rng.uniform(0.8, 1.1))
        top = -0.5 + (top + 0.5) * falloff(s * x, YF, 2.5, 3.0)
        if top > 0.3:
            column('brick' if x < 19.0 else 'old', s * x, YF, CR, -0.5, top)
    for a, b in ((PX, 11.6 - CR), (11.6 + CR, 15.0 - CR), (15.0 + CR, 18.4 - CR)):   # arches joining their tops
        span = b - a
        K.relief('brick', s * (a + b) / 2.0, YF, 0.0, -1.0, -0.05, 0.6, parch(span, HI - 2.1, n=6) + [(span / 2, HI - 0.45), (-span / 2, HI - 0.45)])
    for k in range(11):                               # the low ruined wall out to the corner tower
        a, b = 23.6 + k * 1.15, 23.6 + (k + 1) * 1.15
        h = 2.3 * rng.uniform(0.8, 1.08) * falloff(s * (a + b) / 2.0, YF + WT / 2.0, 2.5, 3.0)
        if h > 0.3:
            K.box('old', min(s * a, s * b), YF, max(s * a, s * b), YF + WT * rng.uniform(0.85, 1.0), -0.5, h)

# ------------------------------------------------------------------ the excavated square: cells, the court, the northern hall
IN = EX - WT
for s in (-1, 1):
    ruin(s * (EX - WT / 2), YF + 3.0, s * (EX - WT / 2), 30.0, WT, 1.6, 5 + s)    # the side walls
    ruin(s * 3.5, 2.0, s * IN, 2.0, 1.2, 1.2, 10 + s)                             # the south cells
    ruin(s * 3.5, YF + WT, s * 3.5, 8.0, 1.2, 1.4, 20 + s)                        # the entrance passage
    for k in range(7):
        x = 3.5 + 4.7 * (k + 1)
        if x < IN - 1.0:
            ruin(s * x, YF + WT, s * x, 2.0, 1.0, 1.0, 30 + k + 10 * s)
    ruin(s * 29.0, 2.0, s * 29.0, 34.0, 1.2, 1.2, 40 + s)                         # the side ranges
    for k in range(8):
        y = 2.0 + 4.7 * (k + 1)
        ruin(s * IN, y, s * 29.0, y, 1.0, 1.0, 50 + k + 10 * s)
ruin(-29.0, 30.0, -3.5, 30.0, 1.2, 1.3, 70)          # the court's north side, the northern hall
ruin(3.5, 30.0, 29.0, 30.0, 1.2, 1.3, 71)
for x in (-16.0, -9.0, 9.0, 16.0):
    ruin(x, 30.0, x, 46.0, 1.0, 1.0, 80 + int(x))
ruin(-16.0, 38.0, -9.0, 38.0, 1.0, 1.0, 90)
ruin(9.0, 38.0, 16.0, 38.0, 1.0, 1.0, 91)
ruin(-9.0, 42.0, 9.0, 42.0, 1.2, 1.2, 92)
lathe('rmWell', M['rmOld'], [(1.6 * S, 0.0), (1.6 * S, 0.7 * S), (1.1 * S, 0.7 * S), (1.1 * S, 0.1 * S)], PL.p(0.0, 16.0, -0.3), segs=32)

# ------------------------------------------------------------------ the Malik Sardoba: the domed cistern across the road
A, H = SR - 0.4, 8.6
RR = (A * A + H * H) / (2 * A)
TH = math.asin(H / RR)
prof = [((SR + 0.3) * S, -0.4 * S), ((SR + 0.3) * S, 0.25 * S), (SR * S, 0.45 * S), (SR * S, 1.1 * S), (A * S, 1.25 * S)]
prof += [(((A - RR) + RR * math.cos(TH * k / 16)) * S, (1.25 + RR * math.sin(TH * k / 16)) * S) for k in range(1, 17)]
lathe('rmSardoba', M['rmDome'], prof, PL.p(SX, SY, 0.0), segs=64, smooth=True)
lathe('rmVent', M['rmTrim'], [(0.75 * S, (1.25 + H - 0.5) * S), (0.75 * S, (1.25 + H + 0.6) * S), (0.0, (1.25 + H + 0.6) * S)], PL.p(SX, SY, 0.0), segs=24)
SPY = SY - SR - 2.0                                   # its entrance portal's front
K.box('brick', SX - 2.8, SPY, SX + 2.8, SY - SR + 2.5, -0.4, 6.2)
K.band('trim', [(SX - 2.8, SPY), (SX + 2.8, SPY), (SX + 2.8, SY - SR + 2.5), (SX - 2.8, SY - SR + 2.5)], 5.7, 6.1, 0.15)
K.relief('trim', SX, SPY, 0.0, -1.0, -0.1, 0.2, [(-2.1, 0.0), (-1.65, 0.0), (-1.65, 5.2), (1.65, 5.2), (1.65, 0.0), (2.1, 0.0), (2.1, 5.6), (-2.1, 5.6)])
K.opening('dark', SX, SPY, 0.0, 2.5, 4.4, 0.0, -1.0, 'pointed', 0.3)

# ------------------------------------------------------------------ the road's centre line, mulberry groups, steppe, people
x = -60.0
while x < 60.0:
    if PL.r(x, YR) < REACH_M - 2.5 and PL.r(x + 3.0, YR) < REACH_M - 2.5:
        K.box('mark', x, YR - 0.12, x + 3.0, YR + 0.12, -0.02, 0.03)
    x += 7.0


def busy(x, y, r, pad=0.8):
    xm, ym = to_m(x, y)
    m = r / S + pad
    return (abs(ym - YR) < 4.8 + m or (abs(xm) < EX + 5.0 + m and ym > YF - 4.0 - m)
            or math.hypot(xm - SX, ym - SY) < SR + 4.0 + m or (abs(xm) < 3.5 + m and ym > YR))


for (gx, gy, gr), seed in (((-24.0, -24.0, 4.5), 61), ((-4.0, -33.0, 4.0), 62), ((-14.0, -36.0, 3.0), 63)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.05, density=1.6, cap=40, seed=seed, gaps=0.08, edge=0.12,
         colours=('#5f7d3a', '#6f8c42', '#56723a'), avoid=busy)
grass_drifts(land, area=None, size=0.022, density=2.0, cap=720, seed=31, colours=('#8c8c4c', '#a59f62', '#7a7c42'),
             avoid=lambda x, y, r: busy(x, y, r, 0.2))


def court(x, y):
    xm, ym = to_m(x, y)
    return 1.0 if abs(xm) < 26.5 and 4.5 < ym < 27.5 and math.hypot(xm, ym - 16.0) > 3.0 else -1.0


grass_drifts(land, area=court, size=0.016, density=0.6, cap=90, seed=37, colours=('#8f8a52', '#a39a63', '#7f7c48'))
spots = [(-1.6, -12.8), (1.8, -13.6), (0.5, -11.8), (-6.0, 12.0), (7.0, 17.0), (2.0, 21.0), (14.5, -41.0), (10.0, -37.0), (-14.0, -12.5)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1078)

K.build({'brick': M['rmBrick'], 'trim': M['rmTrim'], 'old': M['rmOld'], 'shade': M['rmShade'], 'dark': M['rmDark'], 'mark': M['rmMark']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('silk-roads-zarafshan-karakum-corridor')
