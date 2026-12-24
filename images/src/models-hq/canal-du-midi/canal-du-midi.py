# The Canal du Midi in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres, its locks drawn
# shorter and steeper and fewer than they are: the Fonserannes staircase at Béziers standing for the canal. Five
# oval chambers of pale limestone ashlar under their coping, stepping up the hillside on a diagonal across the tile,
# the water standing level in each, dark and wet at its line; at every head the stone riser of the higher level
# and the oak mitre gates closed against its water, with their catwalks, rails, paddle racks and long balance
# beams out over the quays; the towpath terraces beside the chambers stepping up with them like stairs, a stone
# riser and coping at each step and a flight of steps up it; two péniches working up the flight; the lower basin
# at the foot and the upper pound with its hump-backed stone bridge, each ending in a rounded basin inside the
# rim; the lock-keeper's house in ochre render under its canal-tile roof; Languedoc vineyards in blocks on the
# slopes, the plane trees in clumps along the towpath, the walkers. The ground is one piece with the base
# (scenery.Land, with the flight as its one feature), easing down evenly inside the rim.
# Run: blender -b --factory-startup -P canal-du-midi.py -- canal-du-midi-1024.png 1024 canal-du-midi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood
from mathutils import Vector, noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1681)
PL = Plan(0.0203, origin=(0.0, 0.0))
S = PL.S


def joints(mat, strength):
    """Ashlar's joints made shallower (its mortar colour multiplies the stone's)."""
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump':
            nd.inputs['Strength'].default_value = strength
    return mat


class Lifted(Plan):
    """The plan raised dz metres: the lock-keeper's house on its platform up the hillside."""

    def __init__(self, base, dz):
        super().__init__(base.S, (base.ox, base.oy))
        self.dz = dz

    def p(self, x, y, z=0.0):
        return super().p(x, y, z + self.dz)


M['cdStone'] = cavity(joints(ashlar('cdStone', '#cbbd9e', '#ececec', '#bfb08f', 1.6, 0.6, S, rough=0.86), 0.15), 0.02, 0.5)
M['cdStone2'] = cavity(joints(ashlar('cdStone2', '#d3c4a3', '#e8e8e8', '#c6b796', 1.2, 0.5, S, rough=0.86), 0.15), 0.02, 0.5)
M['cdCoping'] = cavity(material('cdCoping', '#e0d6c2', 0.78, vary='#d4c9b3', vary_scale=30, bump=0.2, bump_scale=200), 0.02, 0.6)
M['cdWet'] = material('cdWet', '#5d5f48', 0.8, vary='#52543f', vary_scale=40)
M['cdWater'] = material('cdWater', '#5a8072', 0.6, vary='#62887a', vary_scale=5, bump=0.04, bump_scale=30)          # matte
M['cdGate'] = banded(material('cdGate', '#4a3828', 0.8, vary='#3f2f21', vary_scale=40), 'Z', 0.314 / (0.3 * S), strength=0.5)
M['cdBeam'] = material('cdBeam', '#5b4532', 0.8, vary='#4e3a2a', vary_scale=40)
M['cdPlank'] = material('cdPlank', '#857058', 0.85)
M['cdIron'] = material('cdIron', '#2e3131', 0.55)
M['cdTow'] = material('cdTow', '#cdb993', 0.95, vary='#c0ab84', vary_scale=40, bump=0.3, bump_scale=500)
M['cdBed'] = material('cdBed', '#4f5745', 0.95)
M['cdSoil'] = material('cdSoil', '#b08a62', 0.95, vary='#a37c56', vary_scale=30, bump=0.35, bump_scale=420)
M['cdVineA'] = material('cdVineA', '#5f7f2d', 0.85, vary='#56752a', vary_scale=40, bump=0.4, bump_scale=160)
M['cdVineB'] = material('cdVineB', '#6c8a33', 0.85, vary='#62802f', vary_scale=40, bump=0.4, bump_scale=160)
M['cdRender'] = material('cdRender', '#e3c79a', 0.9, vary='#d9bb8b', vary_scale=10, bump=0.15, bump_scale=240)
M['cdRoof'] = cavity(banded(material('cdRoof', '#b8633f', 0.8, vary='#a95737', vary_scale=18, bump=0.2, bump_scale=200), 'Z',
                            0.314 / (0.25 * S), strength=0.45), 0.02, 0.6)
M['cdTrim'] = material('cdTrim', '#ebe3d0', 0.8)
M['cdShutter'] = material('cdShutter', '#6f8fa0', 0.7)
M['cdDoor'] = material('cdDoor', '#4e6656', 0.7)
M['cdHullA'] = material('cdHullA', '#2f4b3e', 0.55)
M['cdHullB'] = material('cdHullB', '#27354c', 0.55)
M['cdBand'] = material('cdBand', '#eee5cf', 0.6)
M['cdDeck'] = material('cdDeck', '#8b6a48', 0.75)
M['cdCabinA'] = material('cdCabinA', '#9a6a40', 0.6, vary='#8c5f38', vary_scale=40)
M['cdCabinB'] = material('cdCabinB', '#ece7da', 0.6)
M['cdCabinRoof'] = material('cdCabinRoof', '#d9d3c4', 0.7)
M['cdFlowers'] = material('cdFlowers', '#cf5a6e', 0.8, vary='#e0a93a', vary_scale=30)

# ------------------------------------------------------------------ the flight's measures: metres along it (x, the foot at -x) and across (y)
N = 5                                      # chambers; gates 0 to N, levels 0 (the lower basin) to NT (the upper pound)
NT = N + 1
HEAD, CL = 4.5, 12.0                       # a gate's straight head, a chamber's oval between two heads
P = HEAD + CL
GW, CW = 7.0, 14.0                         # the heads' width, the ovals' widest
VO = CW / 2 + 2.2                          # the walls' backs
TP, TB = 3.2, 6.2                          # the towpaths' width, the terraces' (towpath and lawn) out to their side walls
LIFT, FREE, ZL = 2.5, 1.2, -1.2            # each lock's lift, the walls above the water, the foot's water
RAMP = 2.1                                 # the steps up each terrace's riser
MITRE = math.radians(18.0)                 # how far the closed gates point up the flight
D = GW / 2 * math.tan(MITRE)
LEAF = GW / 2 / math.cos(MITRE)
BH, BO, LR = 7.5, 9.5, 2.0                 # the lower basin: its half width, its walls' backs, its straight length
CHW, CO = VO - 2.2, VO                     # the upper pound: its half width, its walls' backs
S0 = -1.42 / S + TP + BO + LR              # the foot of the flight, so the lower basin's towpath ends inside the rim
LC = S0 - LR                               # the lower basin's rounded end about here
ET = S0 + N * P + HEAD                     # the head of the flight
UB = ET + 3.5                              # the upper pound's bridge
UC = ET + 7.5                              # its rounded end about here
BRV, BW = CO + 4.5, 2.75                   # the bridge's half length and half width


def s_(k):
    """Where the walls step up from level k to k + 1 (the foot of gate k's head)."""
    return S0 + k * P


def g_(k):
    return s_(k) + HEAD / 2


def lv(k):
    """The water at level k: 0 the lower basin, 1 to N the chambers, NT the upper pound."""
    return ZL + k * LIFT


def wt(k):
    return lv(k) + FREE


def terrace(u):
    """The terraces beside the walls, level with their tops, stepping up at each riser."""
    return wt(0) + LIFT * sum(sst(s_(k), s_(k) + 0.5, u) for k in range(NT))


def rise(u):
    return wt(0) + LIFT * sum(sst(s_(k) - 0.5 * P, s_(k) + 0.5 * P, u) for k in range(NT))


def box2(u, v, u0, u1, v0, v1):
    qx = abs(u - (u0 + u1) / 2) - (u1 - u0) / 2
    qy = abs(v - (v0 + v1) / 2) - (v1 - v0) / 2
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)


def struct_sd(u, v):
    """How far outside the walls' backs (the flight, the lower basin, the upper pound), negative inside."""
    return min(box2(u, v, S0, ET, -VO, VO), box2(u, v, LC, S0, -BO, BO), math.hypot(u - LC, v) - BO,
               box2(u, v, ET, UC, -CO, CO), math.hypot(u - UC, v) - CO)


HU0, HU1 = s_(1) + 2.0, s_(1) + 10.0       # the lock-keeper's house behind chamber 2, its annex to HX1
HV0, HV1 = VO + TB + 2.5, VO + TB + 9.0
HX1 = HU1 + 2.5
ZH = wt(2)


def house_sd(u, v):
    return box2(u, v, HU0, HX1, HV0, HV1)


# the vineyards: (centre, half length along the rows, half width across them, the rows' angle, their green)
VINES = [(0.0, 40.0, 19.0, 9.0, 6.0, 'vineA'), (56.0, 18.0, 9.0, 7.0, -50.0, 'vineB'), (20.0, -37.0, 17.0, 9.0, 18.0, 'vineB'),
         (-28.0, -33.0, 14.0, 8.0, -14.0, 'vineA')]


def in_vines(u, v, m=0.0):
    for cu, cv, hl, hw, ang, _ in VINES:
        a = math.radians(ang)
        du, dv = u - cu, v - cv
        if abs(du * math.cos(a) + dv * math.sin(a)) < hl + m and abs(-du * math.sin(a) + dv * math.cos(a)) < hw + m:
            return True
    return False


def hill_m(u, v, sd, t):
    """The hillside: rising with the flight, easing down evenly from well inside the rim, never above the terraces beside it."""
    even = 1.0 - sst(0.35, 1.47, math.hypot(u, v) * S)
    h = rise(u) * even + 0.8 * mnoise.noise(Vector((u * 0.03, v * 0.03, 3.1)))
    return h - max(0.0, h - t) * (1.0 - sst(TB, TB + 12.0, sd))


def ground_m(u, v):
    sd = struct_sd(u, v)
    t = terrace(u)
    if sd < -0.7:
        return t - 6.0, sd                 # under the walls and the water
    g = t
    if sd > TB:                            # beyond the terraces' side walls, the hillside
        g = t + (hill_m(u, v, sd, t) - t) * sst(TB, TB + 0.8, sd)
        hd = house_sd(u, v)
        if hd < 4.5:
            g = ZH + (g - ZH) * sst(1.5, 4.5, hd)
    return g, sd


class Flight:
    """The flight as a feature of scenery's Land: the hillside terraced beside it, its towpaths, its bed."""
    order = 2

    def shape(self, x, y, z):
        g, sd = ground_m(x / S, y / S)
        if sd < -0.7:
            return g * S
        return (g * S + z * sst(TB, TB + 3.0, sd)) * (1.0 - sst(1.44, 1.485, math.hypot(x, y)))

    def pick(self, z, nzv, x, y):
        u, v = x / S, y / S
        sd = struct_sd(u, v)
        if sd < -0.3:
            return I_BED
        if sd < TP + 0.1:
            return I_TOW
        if box2(u, v, HU0 - 2.0, HX1 + 2.0, VO + TB, HV1 + 1.5) < 0.0:
            return I_TOW                   # the house's yard
        if abs(u - UB) < 2.2 and sd < TB + 6.0:
            return I_TOW                   # the track off the bridge
        if in_vines(u, v):
            return I_SOIL
        return None

    def clear(self, x, y, r):
        u, v, rm = x / S, y / S, r / S
        return (struct_sd(u, v) > TB + 1.5 + rm and house_sd(u, v) > 3.0 + rm and not in_vines(u, v, 2.0 + rm)
                and not (abs(u - UB) < BW + 2.0 + rm and abs(v) < BRV + 4.0))

    def dress(self):
        """Nothing to dress here: the walls, the gates and the water are built below."""


land = Land()
I_TOW = land.mat(M['cdTow'])
I_BED = land.mat(M['cdBed'])
I_SOIL = land.mat(M['cdSoil'])
land.add(Flight())
land_ob = land.build()
K = Kit(PL)

# ------------------------------------------------------------------ the walls: wet at the waterline, ashlar above, the coping along their edge
NO = 20


def oval_hw(t):
    return GW / 2 + (CW / 2 - GW / 2) * math.sin(math.pi * t) ** 0.6


def walls(pts, wl_of, top, bottom, outer):
    """Both sides' walls along (u, half width) points, out to `outer`, their waterline wl_of(u0, u1)."""
    for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
        wl = wl_of(u0, u1)
        for sv in (-1.0, 1.0):
            quad = [(u0, sv * h0), (u1, sv * h1), (u1, sv * outer), (u0, sv * outer)]
            K.solid('wet', quad, bottom, wl + 0.35)
            K.solid('stone', quad, wl + 0.35, top)
            K.solid('coping', [(u0, sv * (h0 - 0.15)), (u1, sv * (h1 - 0.15)), (u1, sv * (h1 + 1.0)), (u0, sv * (h0 + 1.0))], top - 0.25, top + 0.12)


def arc_walls(cu, r_in, r_out, a0, a1, n, wl, top, bottom):
    """A basin's rounded end, from angle a0 to a1 on each side."""
    for i in range(n):
        b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        for sv in (-1.0, 1.0):
            def pt(r, a):
                return (cu + r * math.cos(a), sv * r * math.sin(a))
            quad = [pt(r_in, b0), pt(r_in, b1), pt(r_out, b1), pt(r_out, b0)]
            K.solid('wet', quad, bottom, wl + 0.35)
            K.solid('stone', quad, wl + 0.35, top)
            K.solid('coping', [pt(r_in - 0.15, b0), pt(r_in - 0.15, b1), pt(r_in + 1.0, b1), pt(r_in + 1.0, b0)], top - 0.25, top + 0.12)


def side_points(k):
    """(u, half width) along level k's walls (k 1 to NT): gate k-1's head, then chamber k's oval."""
    a = s_(k - 1)
    pts = [(a, GW / 2), (g_(k - 1), GW / 2), (a + HEAD, GW / 2)]
    if k <= N:
        pts += [(a + HEAD + CL * i / NO, oval_hw(i / NO)) for i in range(1, NO + 1)]
    return pts


for k in range(1, NT + 1):
    walls(side_points(k), lambda u0, u1, k=k: lv(k - 1) if u1 <= g_(k - 1) + 1e-6 else lv(k), wt(k) + 0.06, lv(k - 1) - 3.6, VO)
walls([(LC, BH), (S0, BH)], lambda u0, u1: lv(0), wt(0) + 0.06, lv(0) - 3.6, BO)
arc_walls(LC, BH, BO, math.pi / 2, math.pi, 10, lv(0), wt(0) + 0.06, lv(0) - 3.6)
walls([(ET, CHW), (UC, CHW)], lambda u0, u1: lv(NT), wt(NT) + 0.06, lv(NT) - 3.6, CO)
arc_walls(UC, CHW, CO, math.pi / 2, 0.0, 10, lv(NT), wt(NT) + 0.06, lv(NT) - 3.6)

# ------------------------------------------------------------------ the water, level in each chamber, meeting the gates
for k in range(1, N + 1):
    a, b = g_(k - 1), g_(k)
    side = ([(a, GW / 2), (s_(k - 1) + HEAD, GW / 2)] + [(s_(k - 1) + HEAD + CL * i / NO, oval_hw(i / NO)) for i in range(1, NO)] +
            [(s_(k), GW / 2), (b, GW / 2)])
    K.solid('water', [(a + D, 0.0)] + [(u, -(h + 0.1)) for u, h in side] + [(b + D, 0.0)] + [(u, h + 0.1) for u, h in reversed(side)],
            lv(k) - 3.5, lv(k))
LOW_ARC = [(LC + (BH + 0.1) * math.cos(t), (BH + 0.1) * math.sin(t)) for t in (math.pi * (1.5 - i / 16) for i in range(17))]
K.solid('water', [(g_(0) + D, 0.0), (g_(0), -(GW / 2 + 0.1)), (S0 + 0.1, -(GW / 2 + 0.1)), (S0 + 0.1, -(BH + 0.1))] + LOW_ARC +
        [(S0 + 0.1, BH + 0.1), (S0 + 0.1, GW / 2 + 0.1), (g_(0), GW / 2 + 0.1)], lv(0) - 3.0, lv(0))
UP_ARC = [(UC + (CHW + 0.1) * math.cos(t), (CHW + 0.1) * math.sin(t)) for t in (math.pi * (-0.5 + i / 16) for i in range(17))]
K.solid('water', [(g_(N) + D, 0.0), (g_(N), -(GW / 2 + 0.1)), (ET - 0.1, -(GW / 2 + 0.1)), (ET - 0.1, -(CHW + 0.1))] + UP_ARC +
        [(ET - 0.1, CHW + 0.1), (ET - 0.1, GW / 2 + 0.1), (g_(N), GW / 2 + 0.1)], lv(NT) - 3.0, lv(NT))


# ------------------------------------------------------------------ the gates: leaves, catwalks, rails, paddle racks, balance beams
def gate(k):
    """The pair of mitre gates at g_(k), closed, pointing up the flight against level k + 1's water."""
    gk = g_(k)
    top = wt(k + 1) - 0.08
    bottom = lv(k) - 1.2
    for side in (-1.0, 1.0):
        hy = side * GW / 2
        dx, dy = math.sin(MITRE), -side * math.cos(MITRE)
        a = math.atan2(dy, dx)
        cx, cy = gk + dx * LEAF / 2, hy + dy * LEAF / 2
        px, py = (dy, -dx) if dy < 0 else (-dy, dx)            # across the leaf, towards the lower water
        K.turned_box('gate', cx, cy, LEAF, 0.36, bottom, top, a)
        K.turned_box('plank', cx + px * 0.32, cy + py * 0.32, LEAF, 0.62, top - 0.02, top + 0.06, a)
        K.turned_box('iron', cx + px * 0.58, cy + py * 0.58, LEAF, 0.06, top + 0.95, top + 1.02, a)
        for t in (-0.42, 0.0, 0.42):
            K.turned_box('iron', cx + dx * LEAF * t + px * 0.58, cy + dy * LEAF * t + py * 0.58, 0.06, 0.06, top + 0.04, top + 0.97, a)
        for t in (-0.1, 0.25):
            K.turned_box('iron', cx + dx * LEAF * t - px * 0.05, cy + dy * LEAF * t - py * 0.05, 0.16, 0.16, top - 0.1, top + 0.85, a)
        K.turned_box('beam', gk - dx * 2.4, hy - dy * 2.4, 6.6, 0.38, top + 0.3, top + 0.68, a)


for k in range(NT):
    gate(k)


# ------------------------------------------------------------------ the terraces' risers: a stone face and its coping across each step, and steps up it
def riser(k):
    s, lo, hi, n = s_(k), wt(k), wt(k + 1), 6
    up, tread = (hi - lo) / n, RAMP / n
    for sv in (-1.0, 1.0):
        y0, y1 = sorted((sv * VO, sv * (VO + TB)))
        K.box('stone', s, y0, s + 0.6, y1, lo - 0.8, hi + 0.08)
        K.box('coping', s - 0.15, y0, s + 0.6, y1, hi - 0.05, hi + 0.18)
    prof = [(s - RAMP - 0.3, lo - 0.4), (s - RAMP - 0.3, lo + 0.04)]
    for i in range(1, n + 1):
        ui = s - RAMP + (i - 1) * tread
        prof += [(ui, lo + 0.04 + (i - 1) * up), (ui, lo + 0.04 + i * up)]
    prof += [(s + 0.05, hi + 0.04), (s + 0.05, lo - 0.4)]
    for y0, y1 in ((VO + 0.5, VO + 2.3), (-(VO + 2.3), -(VO + 0.5))):
        K.prism_y('stone', y0, y1, prof)


for k in range(NT):
    riser(k)


# ------------------------------------------------------------------ the terraces' side walls, stepping up with them where they stand above the hillside
def side_wall(pts, top):
    """A stone side wall with its coping along (u, v) points on the terraces' edge (mirrored to both sides), its foot below the hillside."""
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        n = math.hypot(u1 - u0, v1 - v0)
        nu, nv = (v1 - v0) / n, -(u1 - u0) / n
        mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
        if struct_sd(mu + nu, mv + nv) < struct_sd(mu, mv):
            nu, nv = -nu, -nv                                           # outwards, away from the flight
        for sv in (-1.0, 1.0):
            a, b = (u0, sv * v0), (u1, sv * v1)
            ou, ov = nu, sv * nv
            zb = min(ground_m(a[0] + (b[0] - a[0]) * i / 4 + ou * 1.2, a[1] + (b[1] - a[1]) * i / 4 + ov * 1.2)[0] for i in range(5)) - 0.6
            if top - zb < 0.85:
                continue                                                # level with the hillside: no wall
            K.solid('stone', [a, b, (b[0] + ou * 0.8, b[1] + ov * 0.8), (a[0] + ou * 0.8, a[1] + ov * 0.8)], zb, top + 0.08)
            K.solid('coping', [a, b, (b[0] + ou * 0.95, b[1] + ov * 0.95), (a[0] + ou * 0.95, a[1] + ov * 0.95)], top - 0.05, top + 0.2)


EDGE = VO + TB
for k in range(1, NT):
    side_wall([(s_(k - 1), EDGE), (s_(k), EDGE)], wt(k))
side_wall([(s_(N), EDGE), (UC, EDGE)], wt(NT))
side_wall([(UC + EDGE * math.cos(math.pi / 2 * (1 - i / 10)), EDGE * math.sin(math.pi / 2 * (1 - i / 10))) for i in range(11)], wt(NT))


# ------------------------------------------------------------------ the hump-backed bridge over the upper pound
def deck(v):
    return wt(NT) + 0.05 + 3.0 * (1.0 - (v / BRV) ** 2)


AB, SPRING, ZB = CHW + 0.2, lv(NT) - 0.3, lv(NT) - 1.2
K.prism_x('bridge', UB - BW, UB + BW, [(-BRV, ZB), (-AB, ZB), (-AB, SPRING)] +
          [(AB * math.cos(t), SPRING + 3.6 * math.sin(t)) for t in (math.pi * (1 - i / 16) for i in range(1, 16))] +
          [(AB, SPRING), (AB, ZB), (BRV, ZB)] + [(v, deck(v)) for v in (BRV * (1 - 2 * i / 24) for i in range(25))])
VS = [BRV * (-1 + 2 * i / 24) for i in range(25)]
for x0, x1 in ((UB - BW, UB - BW + 0.4), (UB + BW - 0.4, UB + BW)):
    K.prism_x('coping', x0, x1, [(v, deck(v) - 0.05) for v in VS] + [(v, deck(v) + 0.85) for v in reversed(VS)])


# ------------------------------------------------------------------ two péniches working up the flight
def peniche(cu, lvl, L, B, hull, cabin):
    hb = B / 2
    out = [(cu - L / 2, -hb + 0.6), (cu - L / 2 + 0.6, -hb), (cu + L / 2 - 2.8, -hb), (cu + L / 2 - 1.0, -hb + 0.75), (cu + L / 2, 0.0),
           (cu + L / 2 - 1.0, hb - 0.75), (cu + L / 2 - 2.8, hb), (cu - L / 2 + 0.6, hb), (cu - L / 2, hb - 0.6)]
    K.solid(hull, out, lvl - 0.6, lvl + 0.85)
    K.solid('band', offset_outline(out, 0.05), lvl + 0.55, lvl + 0.75)
    K.solid('deck', offset_outline(out, -0.22), lvl + 0.8, lvl + 0.92)
    c0, c1 = cu - L / 2 + 3.7, cu + L / 2 - 3.3                 # the long cabin
    K.box(cabin, c0, -hb + 0.6, c1, hb - 0.6, lvl + 0.9, lvl + 1.95)
    K.box('cabinRoof', c0 - 0.15, -hb + 0.45, c1 + 0.15, hb - 0.45, lvl + 1.95, lvl + 2.1)
    for i in range(int((c1 - c0) / 1.7)):
        for sv in (-1.0, 1.0):
            K.opening('glass', c0 + 0.9 + 1.7 * i, sv * (hb - 0.6), lvl + 1.25, 0.7, 0.45, 0.0, sv, 'rect', 0.12)
    w0, w1 = cu - L / 2 + 0.8, cu - L / 2 + 3.3                 # the wheelhouse at the stern
    K.box(cabin, w0, -hb + 0.75, w1, hb - 0.75, lvl + 0.9, lvl + 1.9)
    K.box('glass', w0 + 0.05, -hb + 0.8, w1 - 0.05, hb - 0.8, lvl + 1.88, lvl + 2.5)
    K.box('cabinRoof', w0 - 0.2, -hb + 0.55, w1 + 0.2, hb - 0.55, lvl + 2.5, lvl + 2.65)
    for j in range(4):                                           # pots of flowers on the cabin's roof
        K.blob('flowers', c0 + 0.6 + (c1 - c0 - 1.2) * j / 3, rng.uniform(-0.6, 0.6), lvl + 2.25, 0.32, 0.8)
    K.box('iron', cu + L / 2 - 1.6, -0.08, cu + L / 2 - 1.44, 0.08, lvl + 0.9, lvl + 2.6)


CA, CB = s_(1) + HEAD + CL / 2, s_(4) + HEAD + CL / 2            # chambers 2 and 5
peniche(CA, lv(2), 11.5, 4.6, 'hullA', 'cabinA')
peniche(CB, lv(5), 11.5, 4.6, 'hullB', 'cabinB')

# ------------------------------------------------------------------ the lock-keeper's house behind chamber 2, on its platform
KH = Kit(Lifted(PL, ZH))
KH.house(HU0, HV0, HU1, HV1, 7.0, 'render', roof='roofH', trim='trimH', front=(0.0, -1.0), roof_kind='hip', shutters='shutter', door='doorH',
         storey=3.0, glass='glass')
KH.box('render', HU1 - 0.1, HV0 + 1.2, HX1, HV1 - 1.2, -0.2, 3.4)
KH.hip('roofH', HU1 - 0.1, HV0 + 1.2, HX1, HV1 - 1.2, 3.35, 1.0, over=0.35)
KH.opening('doorH', (HU1 + HX1) / 2, HV0 + 1.2, 0.0, 1.1, 2.2, 0.0, -1.0, 'rect', 0.25)
KH.chimney(HU0 + 2.2, (HV0 + HV1) / 2 + 0.8, 7.0, 3.0, w=0.8, role='render', cap='trimH')
KH.build({'render': M['cdRender'], 'roofH': M['cdRoof'], 'trimH': M['cdTrim'], 'shutter': M['cdShutter'], 'doorH': M['cdDoor'],
          'glass': M['window']}, name='house')

# ------------------------------------------------------------------ the vineyards: rows of vines on the slopes, the soil between them
for cu, cv, hl, hw, ang, tone in VINES:
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    c = -hw + 1.3
    while c < hw:
        t = -hl + 0.5
        while t < hl:
            u, v = cu + t * ca - c * sa, cv + t * sa + c * ca
            if math.hypot(u, v) * S < 1.40 and struct_sd(u, v) > TB + 1.5 and house_sd(u, v) > 2.5:
                K.blob(tone, u, v, land.z(u * S, v * S) / S + 0.5, 0.55, 0.85)
            t += 0.9
        c += 2.6

# ------------------------------------------------------------------ plane trees in clumps along the towpaths (scenery's wood)
PLANES = ('#4f7b33', '#5c8838', '#46702d')
CLUMPS = [(S0 - 4.0, 22.0, 7.0, 8), (g_(3) - 2.0, 23.0, 7.0, 8), (g_(4) + 6.0, 22.0, 7.0, 8), (UC + 1.0, 22.0, 7.0, 8),
          (-52.0, -24.0, 6.0, 6), (-4.0, -30.0, 6.0, 6), (40.0, -28.0, 6.0, 6)]
for j, (u, v, r, cap) in enumerate(CLUMPS):
    wood(land, (u * S, v * S, r * S), kind='broadleaf', size=0.05, cap=cap, seed=40 + 7 * j, colours=PLANES, edge=0.25, gaps=0.0)

# ------------------------------------------------------------------ walkers on the towpaths, the lock-keeper, crews at the bows
SPOTS = []
for k, du, sv in ((1, -2.0, -1.0), (3, 2.0, -1.0), (4, -3.0, -1.0), (2, 2.5, 1.0), (4, 3.0, 1.0), (5, -2.0, 1.0)):
    u = s_(k - 1) + HEAD + CL / 2 + du
    SPOTS.append((u, sv * (VO + 1.6), terrace(u)))
SPOTS += [(LC - 1.0, -(BO + 1.5), wt(0)), (S0 - 2.0, BO + 1.5, wt(0)), (UC + 2.0, -(CO + 1.5), wt(NT)), (UB, -(BRV - 5.0), deck(BRV - 5.0)),
          (g_(3) + 1.5, -(GW / 2 + 2.6), wt(4) + 0.06), (HU0 + 4.0, HV0 - 1.5, ZH), (CA + 4.0, 0.6, lv(2) + 0.92), (CB + 4.0, -0.5, lv(5) + 0.92)]
K.people(SPOTS, PL.people_scale(1.0), seed=1681)

K.build({'stone': M['cdStone'], 'wet': M['cdWet'], 'coping': M['cdCoping'], 'water': M['cdWater'], 'gate': M['cdGate'], 'plank': M['cdPlank'],
         'iron': M['cdIron'], 'beam': M['cdBeam'], 'bridge': M['cdStone2'], 'hullA': M['cdHullA'], 'hullB': M['cdHullB'], 'band': M['cdBand'],
         'deck': M['cdDeck'], 'cabinA': M['cdCabinA'], 'cabinB': M['cdCabinB'], 'cabinRoof': M['cdCabinRoof'], 'glass': M['window'],
         'flowers': M['cdFlowers'], 'vineA': M['cdVineA'], 'vineB': M['cdVineB']})

# turned so the flight climbs from the front left to the back right, a diagonal across the tile
R_TURN = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_TURN @ ob.matrix_world
render('canal-du-midi')
