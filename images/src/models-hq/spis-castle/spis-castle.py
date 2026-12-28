# Spiš Castle in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the great white
# ruin spread along its travertine hill above Spišské Podhradie, drawn big so it fills the tile.
# On the summit the upper castle: the round Romanesque keep, its battered foot, arrow slits splayed into the
# wall, its door and top windows, the corbel course and the crenellated parapet round its viewing platform;
# the Romanesque palace under its tiled roof, its rows of twin round-arched windows (biforia) on colonnettes
# set into the wall, its portal of stepped orders, string courses, corbel table, quoins and gables; the
# Gothic palace along the cliff, one end restored under its roof, the rest roofless, its cross-mullioned
# windows standing empty right through its walls, joist holes in rows, the wall tops broken down in steps;
# the Gothic chapel with its three-sided apse, buttresses, two-light windows with tracery and its west
# portal, under a tiled roof; the gate tower with its roof and the stair up to it from the middle castle.
# The middle castle a step below, the ruin of its Renaissance palace and its gate tower; the huge lower
# courtyard ringed by its curtain wall with half-round towers, the two residential towers and the gate
# tower, the wall walk behind crenellated parapets with real depth, some stretches broken down, the
# foundations of the round building in the middle. Every window, door, slit and loop is cut into its wall.
# The hill: white travertine cliffs in beds under the summit, gullies cut back into them, grassy ledges and
# slopes coming down to the turf well inside the base's edge, grouped trees, the road up to the gate, people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P spis-castle.py -- spis-castle-1024.png 1024 spis-castle.blend [samples]
import itertools, os, sys, random, time
import numpy as np
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood

T0 = time.time()
setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1209)
S = 0.018
OX, OY = -6.0, 6.6                                                    # room all round for the hill's slopes
PL = Plan(S, origin=(OX, OY))
K = Kit(PL)
UID = itertools.count()
TURN = math.radians(-24.0)


def nm(prefix):
    return f'sp{prefix}{next(UID)}'


def log(msg):
    print(f'[spis {time.time() - T0:6.1f}s] {msg}', flush=True)


# ------------------------------------------------------------------ materials
M['spStone'] = cavity(rubble('spStone', '#d9d1be', '#a99f8a', 0.8, 0.4, S, vary='#c8bfa9', joint=0.07), 0.025, 0.5)
M['spRuin'] = cavity(rubble('spRuin', '#d4cab4', '#a29781', 0.7, 0.36, S, vary='#c2b8a0', joint=0.08), 0.025, 0.5)
M['spQuoin'] = cavity(material('spQuoin', '#d5ccb8', 0.8, vary='#cac0ab', vary_scale=30, bump=0.05, bump_scale=200), 0.025, 0.5)
M['spDress'] = cavity(material('spDress', '#ebe5d6', 0.7, vary='#dfd8c6', vary_scale=30, bump=0.05, bump_scale=200), 0.02, 0.55)
M['spReveal'] = cavity(material('spReveal', '#c2b8a3', 0.85, vary='#b5ab95', vary_scale=25, bump=0.05, bump_scale=200), 0.02, 0.55)
M['spGlass'] = material('spGlass', '#3d4a56', 0.35, vary='#495866', vary_scale=8)
M['spDark'] = material('spDark', '#51473c', 0.9)
M['spDoor'] = boarded(material('spDoor', '#6a4a2f', 0.75, vary='#5b3e27', vary_scale=40), 0.3 * S)
M['spTile'] = cavity(material('spTile', '#a5553b', 0.72, vary='#924a32', vary_scale=9, bump=0.12, bump_scale=300), 0.02, 0.5)
M['spRidge'] = material('spRidge', '#8f4631', 0.7, vary='#80402c', vary_scale=20)
M['spRoad'] = material('spRoad', '#bcae8f', 0.92, vary='#a99b7c', vary_scale=40, bump=0.3, bump_scale=400)
M['spPath'] = material('spPath', '#d2c5a6', 0.9, vary='#c3b593', vary_scale=40, bump=0.25, bump_scale=400)
M['spGrass'] = material('spGrass', '#7aab48', 0.9, vary='#6a9a3f', vary_scale=6, bump=0.15, bump_scale=320)
M['spCourt'] = material('spCourt', '#86b452', 0.9, vary='#78a448', vary_scale=7, bump=0.12, bump_scale=320)

ROLES = {'stone': M['spStone'], 'ruin': M['spRuin'], 'dress': M['spDress'], 'reveal': M['spReveal'], 'glass': M['spGlass'],
         'dark': M['spDark'], 'door': M['spDoor'], 'tile': M['spTile'], 'ridge': M['spRidge'], 'path': M['spPath'], 'quoin': M['spQuoin']}
ORDER = list(ROLES)
MATS = [ROLES[r] for r in ORDER]


# ------------------------------------------------------------------ the plan: three level tops on the hill
def ccw(poly):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    return list(poly) if a > 0 else list(reversed(poly))


U = ccw([(-51.5, 3.0), (-42.0, -20.0), (-32.0, -24.0), (-23.0, -20.0), (-20.0, -8.0), (-21.0, 8.0), (-25.0, 17.5), (-45.0, 17.5), (-50.0, 12.0)])
MC = ccw([(-23.0, -20.0), (-12.0, -27.0), (-1.0, -24.0), (1.0, -18.0), (1.0, 12.0), (-3.0, 17.5), (-25.0, 17.5), (-21.0, 8.0), (-20.0, -8.0)])
LW = ccw([(1.0, -18.0), (7.0, -29.0), (19.0, -35.0), (33.0, -36.0), (45.0, -31.0), (51.5, -21.0), (54.0, -8.0), (52.0, 4.0), (47.0, 13.0),
          (37.0, 19.0), (24.0, 20.0), (11.0, 17.0), (1.0, 12.0)])
HC_U = [18.0, 17.0, 15.0, 7.0, 6.0, 6.0, 9.0, 15.0, 18.0]          # each vertex's cliff height
HC_M = [9.0, 8.0, 5.0, 3.0, 3.0, 4.0, 6.0, 0.0, 0.0]
HC_L = [3.0, 6.0, 7.0, 5.0, 2.5, 1.0, 0.0, 1.0, 3.0, 3.0, 3.0, 3.0, 3.0]
SF_L = [1.0, 1.0, 1.0, 1.0, 1.6, 2.6, 3.2, 2.6, 1.4, 1.0, 1.0, 1.0, 1.0]  # how gently the ground falls away (the gate's apron)
TU, TM = 35.5, 30.5                                                     # the summit and the middle castle; the lower bailey
                                                                        # slopes from 26.5 m by the middle castle down to the east


# ------------------------------------------------------------------ the hill, worked out on a grid in metres
EXT = PLINTH_R / S + 4.0
NG = int(2 * EXT / 0.15) + 1
LOC = np.linspace(-EXT, EXT, NG)
STEP = float(LOC[1] - LOC[0])
X, Y = np.meshgrid(OX + LOC, OY + LOC)
RR = np.hypot(X - OX, Y - OY)
RIM_M = 1.40 / S                                                     # the ground is down on the turf from here out


def sst_np(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def noise_grid(freq, seed, step=1.6):
    cs = np.arange(-EXT - step, EXT + 2 * step, step)
    C = np.array([[noise.noise(Vector((x * freq, y * freq, seed))) for x in cs] for y in cs])
    f = (LOC - cs[0]) / step
    i0 = np.floor(f).astype(int)
    t = f - i0
    A = C[:, i0] * (1 - t) + C[:, i0 + 1] * t
    return A[i0, :] * (1 - t)[:, None] + A[i0 + 1, :] * t[:, None]


def ring_noise(total, wave, seed):
    ss = np.linspace(0.0, total, max(64, int(total / 0.2)) + 1)
    R = total / (2 * math.pi) / wave
    vals = np.array([noise.noise(Vector((R * math.cos(2 * math.pi * s / total), R * math.sin(2 * math.pi * s / total), seed))) for s in ss])
    return ss, vals


def sdf(poly):
    """Signed distance to a polygon (above 0 outside) and how far round its edge the nearest point lies."""
    best = np.full(X.shape, 1e9)
    along = np.zeros(X.shape)
    inside = np.zeros(X.shape, bool)
    cum = 0.0
    n = len(poly)
    for k in range(n):
        (ax, ay), (bx, by) = poly[k], poly[(k + 1) % n]
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0.0, 1.0)
        dist = np.hypot(X - ax - t * dx, Y - ay - t * dy)
        m = dist < best
        best[m] = dist[m]
        along[m] = cum + t[m] * math.sqrt(L2)
        if dy != 0.0:
            inside ^= ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) * dx / dy)
        cum += math.sqrt(L2)
    return np.where(inside, -best, best), along, cum


def hash2(a, b):
    v = np.sin(a * 12.9898 + b * 78.233) * 43758.5453
    return v - np.floor(v)


class Plateau:
    """A level top with travertine cliffs round it: beds hard and soft by turns (hard ones standing as steep
    faces, soft ones weathered back into ledges), dipping gently along the brink; gullies and fissures cut
    back into the face below the brink, the cliff's height changing along it; under the cliff a grassy
    slope easing out to the turf."""

    def __init__(self, poly, top, hc, seed, hard=0.7, soft=None):
        self.d, self.s, total = sdf(poly)
        cum = [0.0]
        for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
            cum.append(cum[-1] + math.hypot(bx - ax, by - ay))
        tab = lambda wave, sd: np.interp(self.s, *ring_noise(total, wave, sd))
        self.hc = np.interp(self.s, cum, list(hc) + [hc[0]]) * (0.95 + 0.45 * tab(11.0, seed))
        self.sf = np.interp(self.s, cum, list(soft) + [soft[0]]) if soft else np.ones(X.shape)
        g1, g2, g3 = tab(5.0, seed + 1.3), tab(1.8, seed + 2.7), tab(0.9, seed + 3.9)
        self.gul = 1.6 * sst_np(0.05, 0.35, g1) + 0.7 * sst_np(0.1, 0.4, g2) + 0.3 * (g3 + 0.6)
        self.dip = 1.2 * tab(16.0, seed + 4.1)
        self.top = top
        r = random.Random(seed)
        q, bq, bc, tones, last = -8.0, [-8.0], [0.0], [], -1
        while q < 45.0:
            hard_bed = r.random() < hard
            t = r.uniform(1.1, 2.8) if hard_bed else r.uniform(0.5, 1.2)
            cot = r.uniform(0.04, 0.14) if hard_bed else r.uniform(1.2, 1.9)
            q += t
            bq.append(q)
            bc.append(bc[-1] + t * cot)
            tone = r.choice([i for i in range(4) if i != last])
            tones.append(tone)
            last = tone
        self.bq, self.bc, self.tones = np.array(bq), np.array(bc), np.array(tones)

    def solve(self, slope_noise):
        out = self.d > 0.0
        dd, T, Hc, dip, gul, sn, so = self.d[out], self.top[out], self.hc[out], self.dip[out], self.gul[out], slope_noise[out], self.s[out]
        sf = self.sf[out]
        base = np.interp(dip, self.bq, self.bc)
        lo, hi = np.zeros_like(dd), np.maximum(T, 0.01)
        for _ in range(24):
            mid = 0.5 * (lo + hi)
            qc = np.minimum(mid, Hc)
            e = np.maximum(0.0, mid - Hc)
            # each bed broken along the brink into blocks standing out or set back by their joints; the gullies
            # cut the cliff and its scree, and fade out on the grass below
            bedi = np.searchsorted(self.bq, qc + dip) - 1
            blen = 2.2 + 2.6 * hash2(bedi, 3.1)
            jit = 1.4 * (hash2(bedi, np.floor((so + 5.3 * bedi) / blen)) - 0.35) * sst_np(0.4, 1.6, mid) * (mid < Hc)
            f = (np.interp(qc + dip, self.bq, self.bc) - base + jit + gul * sst_np(0.5, 3.0, mid) * (1.0 - 0.85 * sst_np(0.0, 7.0, e)) + sf * (1.0 * e + 0.035 * e * e)
                 + sn * sst_np(0.0, 6.0, e))
            ok = f >= dd
            hi = np.where(ok, mid, hi)
            lo = np.where(ok, lo, mid)
        h = self.top.copy()
        h[out] = T - hi
        rock = np.zeros(h.shape, bool)
        rock[out] = (hi <= Hc + 0.3) & (dd > 0.03)
        bed = np.zeros(h.shape, int)
        bed[out] = self.tones[np.clip(np.searchsorted(self.bq, hi + dip) - 1, 0, len(self.tones) - 1)]
        return h, rock, bed


NZ1 = noise_grid(1.0 / 18.0, 1.7)
pu = Plateau(U, TU + 0.5 * NZ1, HC_U, 11, hard=0.78)
pm = Plateau(MC, TM + 0.3 * NZ1, HC_M, 23)
pl_ = Plateau(LW, 26.5 - 0.27 * (X - 1.0) + 0.06 * (Y + 8.0) + 0.4 * NZ1, HC_L, 37, soft=SF_L)
SN = 2.5 * noise_grid(1.0 / 15.0, 5.5)
hu, ru, bu = pu.solve(SN)
hm, rm, bm_ = pm.solve(SN)
hl, rl, bl = pl_.solve(SN)
meadow = 0.6 + 0.5 * noise_grid(1.0 / 20.0, 9.1)
stack = np.stack([hu, hm, hl])
HG = np.maximum(stack.max(axis=0), meadow)
win = stack.argmax(axis=0)
ROCKG = np.choose(win, [ru, rm, rl]) & (HG > meadow + 0.2)
INSIDE = (pu.d <= 0.0) | (pm.d <= 0.0) | (pl_.d <= 0.0)
lim = 1.45 * (RIM_M - RR)
kk = 2.0
hh = np.clip(kk - np.abs(HG - lim), 0.0, None) / kk
HG = np.maximum(np.minimum(HG, lim) - hh * hh * kk * 0.25, 0.0)


# -- the road: out of the lower gate, down the bailey's east flank and across the front slope to the turf;
#    a masonry ramp where it runs above the ground by the gate, terraced into the slope (cut and banked) below
def spline(ctrl, step=0.8):
    out = []
    for i in range(len(ctrl) - 1):
        (x0, y0), (x1, y1) = ctrl[i], ctrl[i + 1]
        (xp, yp), (xn, yn) = ctrl[max(0, i - 1)], ctrl[min(len(ctrl) - 1, i + 2)]
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append((0.5 * ((2 * x0) + (-xp + x1) * t + (2 * xp - 5 * x0 + 4 * x1 - xn) * t2 + (-xp + 3 * x0 - 3 * x1 + xn) * t3),
                        0.5 * ((2 * y0) + (-yp + y1) * t + (2 * yp - 5 * y0 + 4 * y1 - yn) * t2 + (-yp + 3 * y0 - 3 * y1 + yn) * t3)))
    out.append(ctrl[-1])
    return out


def hg_at(x, y):
    fx = min(NG - 1.001, max(0.0, (x - OX + EXT) / STEP))
    fy = min(NG - 1.001, max(0.0, (y - OY + EXT) / STEP))
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return float((HG[j, i] * (1 - tx) + HG[j, i + 1] * tx) * (1 - ty) + (HG[j + 1, i] * (1 - tx) + HG[j + 1, i + 1] * tx) * ty)


GR = ccw(offset_outline(LW, -1.6))
GN = []
for a_, b_ in ((GR[5], GR[6]), (GR[6], GR[7])):
    l_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
    GN.append(((b_[1] - a_[1]) / l_, -(b_[0] - a_[0]) / l_))
gnx, gny = GN[0][0] + GN[1][0], GN[0][1] + GN[1][1]
gnx, gny = gnx / math.hypot(gnx, gny), gny / math.hypot(gnx, gny)
GX, GY = GR[6]
RW = 3.0                                                                # the road's width between its edges
ROAD = spline([(GX + gnx * 5.6, GY + gny * 5.6), (GX + gnx * 8.8, GY + gny * 8.8), (62.0, -13.5), (61.0, -19.5), (58.6, -25.5),
               (55.0, -32.0), (50.1, -37.6), (42.0, -43.5), (34.0, -50.0), (26.0, -56.0), (18.5, -62.5), (13.5, -69.5), (12.0, -71.5)])
RCUM = [0.0]
for (ax_, ay_), (bx_, by_) in zip(ROAD, ROAD[1:]):
    RCUM.append(RCUM[-1] + math.hypot(bx_ - ax_, by_ - ay_))
ZG = [hg_at(x, y) for x, y in ROAD]
ZS = [sum(ZG[max(0, k - 7):k + 8]) / len(ZG[max(0, k - 7):k + 8]) for k in range(len(ZG))]
LGZ0 = hg_at(GX, GY)
ZR = [max(z, LGZ0 - 0.22 * sv) for z, sv in zip(ZS, RCUM)]
MASON = [zr - zg > 0.5 for zr, zg in zip(ZR, ZG)]
best_ = np.full(HG.shape, 1e9)
kbest_ = np.full(HG.shape, -1)
for k, (x, y) in enumerate(ROAD):
    i0, i1 = max(0, int((x - OX + EXT - 9.0) / STEP)), min(NG, int((x - OX + EXT + 9.0) / STEP) + 1)
    j0, j1 = max(0, int((y - OY + EXT - 9.0) / STEP)), min(NG, int((y - OY + EXT + 9.0) / STEP) + 1)
    d_ = np.hypot(X[j0:j1, i0:i1] - x, Y[j0:j1, i0:i1] - y)
    b_ = best_[j0:j1, i0:i1]
    kb_ = kbest_[j0:j1, i0:i1]
    m_ = d_ < b_
    b_[m_] = d_[m_]
    kb_[m_] = k
ok_ = (kbest_ >= 0) & ~INSIDE
ok_[ok_] = ~np.array(MASON)[kbest_[ok_]]
tgt_ = np.array(ZR)[np.clip(kbest_, 0, None)]
dif_ = HG - tgt_
sh_ = 0.8 + np.abs(dif_) / 0.9
w2_ = RW / 2 + 0.35
cut_ = ok_ & (best_ < w2_ + sh_)
HG = np.where(cut_, tgt_ + dif_ * sst_np(0.0, 1.0, (best_ - w2_) / sh_), HG)
ROCKG = ROCKG & ~cut_
CL = ROCKG.astype(float)
for ax_ in (0, 1):                                                     # the cliffs' mask, softened
    CL = sum(np.roll(CL, k, axis=ax_) for k in range(-3, 4)) / 7.0
CL = np.clip(CL * 1.7, 0.0, 1.0)
HL, IL = HG.tolist(), INSIDE.tolist()
log('hill worked out')


def Hm(x, y):
    """The ground's height in metres at (x, y) metres."""
    fx = min(NG - 1.001, max(0.0, (x - OX + EXT) / STEP))
    fy = min(NG - 1.001, max(0.0, (y - OY + EXT) / STEP))
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    r0, r1 = HL[j], HL[j + 1]
    return (r0[i] * (1 - tx) + r0[i + 1] * tx) * (1 - ty) + (r1[i] * (1 - tx) + r1[i + 1] * tx) * ty


def Ht(x, y):
    return Hm(x / S + OX, y / S + OY) * S


def pick(z, nzv, x, y):
    if math.hypot(x, y) / S > RIM_M - 3.0:
        return 0
    i = min(NG - 1, max(0, int(round((x / S + EXT) / STEP))))
    j = min(NG - 1, max(0, int(round((y / S + EXT) / STEP))))
    return 1 if IL[j][i] else 2


def hill_material():
    """The hill: grass, and the travertine where it stands steep in the cliffs (the 'cliff' mask) or anywhere very
    steep, the change following the slope smoothly; the rock in pale creams and greys, its broken bedding lines
    pressed in, grey streaks running down it, its hollows shaded."""
    mat = material('spHill', '#7aab48', 0.9, vary='#6a9a3f', vary_scale=6, bump=0.15, bump_scale=320)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    grass = bsdf.inputs['Base Color'].links[0].from_socket
    old_normal = bsdf.inputs['Normal'].links[0].from_socket if bsdf.inputs['Normal'].links else None
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    att = n.new('ShaderNodeAttribute')
    att.attribute_name = 'cliff'
    wob = n.new('ShaderNodeTexNoise')
    wob.inputs['Scale'].default_value = 45.0
    l.new(geo.outputs['Position'], wob.inputs['Vector'])
    nzw = n.new('ShaderNodeMath')
    nzw.operation = 'MULTIPLY_ADD'
    l.new(wob.outputs['Fac'], nzw.inputs[0])
    nzw.inputs[1].default_value = 0.22
    l.new(sep.outputs['Z'], nzw.inputs[2])

    def ramp_of(src, a, b):
        mr = n.new('ShaderNodeMapRange')
        mr.interpolation_type = 'SMOOTHSTEP'
        mr.inputs['From Min'].default_value = a
        mr.inputs['From Max'].default_value = b
        l.new(src, mr.inputs['Value'])
        return mr.outputs['Result']

    in_cliff = n.new('ShaderNodeMath')
    in_cliff.operation = 'MULTIPLY'
    l.new(att.outputs['Fac'], in_cliff.inputs[0])
    l.new(ramp_of(nzw.outputs[0], 0.95, 0.83), in_cliff.inputs[1])
    rockness = n.new('ShaderNodeMath')
    rockness.operation = 'MAXIMUM'
    l.new(in_cliff.outputs[0], rockness.inputs[0])
    l.new(ramp_of(nzw.outputs[0], 0.66, 0.56), rockness.inputs[1])
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 3.5)
    l.new(geo.outputs['Position'], mp.inputs['Vector'])
    tn = n.new('ShaderNodeTexNoise')
    tn.inputs['Scale'].default_value = 9.0
    tn.inputs['Detail'].default_value = 4.0
    l.new(mp.outputs['Vector'], tn.inputs['Vector'])
    tones = n.new('ShaderNodeValToRGB')
    els = tones.color_ramp.elements
    els[0].position, els[0].color = 0.36, lin('#c4bca9')
    els[1].position, els[1].color = 0.66, lin('#d3ccbb')
    for pos, c in ((0.46, '#ddd7c9'), (0.54, '#e6e1d5'), (0.6, '#cdc5b2')):
        e_ = els.new(pos)
        e_.color = lin(c)
    l.new(tn.outputs['Fac'], tones.inputs['Fac'])
    beds = n.new('ShaderNodeTexWave')                                   # the bedding planes: thin wavy level lines
    beds.wave_type, beds.bands_direction = 'BANDS', 'Z'
    beds.inputs['Scale'].default_value = 11.0
    beds.inputs['Distortion'].default_value = 3.0
    beds.inputs['Detail'].default_value = 2.0
    beds.inputs['Detail Scale'].default_value = 1.5
    l.new(geo.outputs['Position'], beds.inputs['Vector'])
    brk = n.new('ShaderNodeTexNoise')                                   # the lines come and go along the face
    brk.inputs['Scale'].default_value = 22.0
    l.new(geo.outputs['Position'], brk.inputs['Vector'])
    line = n.new('ShaderNodeMath')
    line.operation = 'MULTIPLY'
    l.new(ramp_of(beds.outputs['Fac'], 0.88, 0.99), line.inputs[0])
    l.new(ramp_of(brk.outputs['Fac'], 0.42, 0.58), line.inputs[1])
    br = n.new('ShaderNodeValToRGB')
    br.color_ramp.elements[0].position, br.color_ramp.elements[0].color = 0.0, (1.0, 1.0, 1.0, 1.0)
    br.color_ramp.elements[1].position, br.color_ramp.elements[1].color = 1.0, lin('#b3a998')
    l.new(line.outputs[0], br.inputs['Fac'])
    mps = n.new('ShaderNodeMapping')                                    # grey weathering streaks running down the face
    mps.inputs['Scale'].default_value = (1.0, 1.0, 0.12)
    l.new(geo.outputs['Position'], mps.inputs['Vector'])
    stk = n.new('ShaderNodeTexNoise')
    stk.inputs['Scale'].default_value = 16.0
    stk.inputs['Detail'].default_value = 3.0
    l.new(mps.outputs['Vector'], stk.inputs['Vector'])
    sr = n.new('ShaderNodeValToRGB')
    sr.color_ramp.elements[0].position, sr.color_ramp.elements[0].color = 0.45, (1.0, 1.0, 1.0, 1.0)
    sr.color_ramp.elements[1].position, sr.color_ramp.elements[1].color = 0.72, lin('#cbc3b4')
    l.new(stk.outputs['Fac'], sr.inputs['Fac'])
    cuts = n.new('ShaderNodeMix')
    cuts.data_type = 'RGBA'
    cuts.blend_type = 'MULTIPLY'
    cuts.inputs[0].default_value = 1.0
    l.new(br.outputs['Color'], cuts.inputs[6])
    l.new(sr.outputs['Color'], cuts.inputs[7])
    rock = n.new('ShaderNodeMix')
    rock.data_type = 'RGBA'
    rock.blend_type = 'MULTIPLY'
    rock.inputs[0].default_value = 1.0
    l.new(tones.outputs['Color'], rock.inputs[6])
    l.new(cuts.outputs[2], rock.inputs[7])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(rockness.outputs[0], mix.inputs[0])
    l.new(grass, mix.inputs[6])
    l.new(rock.outputs[2], mix.inputs[7])
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = 0.004
    l.new(br.outputs['Color'], bump.inputs['Height'])
    l.new(rockness.outputs[0], bump.inputs['Strength'])
    if old_normal is not None:
        l.new(old_normal, bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.02, 0.6)


land_ob = ground_tile(Ht, [M['spGrass'], M['spCourt'], hill_material()], pick, rings=340, segs=1150)
co_ = np.zeros(len(land_ob.data.vertices) * 3)
land_ob.data.vertices.foreach_get('co', co_)
co_ = co_.reshape(-1, 3)
ii = np.clip(np.rint((co_[:, 0] / S + EXT) / STEP).astype(int), 0, NG - 1)
jj = np.clip(np.rint((co_[:, 1] / S + EXT) / STEP).astype(int), 0, NG - 1)
att_ = land_ob.data.attributes.new('cliff', 'FLOAT', 'POINT')
att_.data.foreach_set('value', CL[jj, ii].astype(np.float32))
log('ground laid')


# ------------------------------------------------------------------ geometry in metres
def tg(role, cv=None):
    return (cv.bm, ORDER.index(role)) if cv is not None else (K.bm(role), None)


def face(bm, vs, mi):
    f = bm.faces.new(vs)
    if mi is not None:
        f.material_index = mi
    return f


def prism(t, front, back):
    """Two outlines of (x, y, z) points joined into a solid."""
    bm, mi = t
    fv = [bm.verts.new(PL.p(*q)) for q in front]
    bv = [bm.verts.new(PL.p(*q)) for q in back]
    face(bm, fv, mi)
    face(bm, list(reversed(bv)), mi)
    n = len(fv)
    for k in range(n):
        j = (k + 1) % n
        face(bm, (fv[j], fv[k], bv[k], bv[j]), mi)


def solid(t, outline, z0, z1):
    prism(t, [(x, y, z0) for x, y in outline], [(x, y, z1) for x, y in outline])


def at(x, y, nx, ny, u, d=0.0):
    """A point u metres along a wall (its normal turned left) and d out from its face."""
    return x - ny * u + nx * d, y + nx * u + ny * d


def relief(t, x, y, nx, ny, d0, d1, prof):
    """A shape drawn on a wall as (u, z) points, standing from d0 to d1 metres out of it."""
    prism(t, [(*at(x, y, nx, ny, u, d1), z) for u, z in prof], [(*at(x, y, nx, ny, u, d0), z) for u, z in prof])


def wbox(t, x, y, nx, ny, u0, u1, d0, d1, z0, z1):
    relief(t, x, y, nx, ny, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


def side(t, x, y, nx, ny, w, prof):
    """A shape seen side-on as (d out, z) points, w metres wide along the wall."""
    prism(t, [(*at(x, y, nx, ny, -w / 2, d), z) for d, z in prof], [(*at(x, y, nx, ny, w / 2, d), z) for d, z in prof])


def strip(t, Ob, Ib, zb, zt, Ot=None, It=None, closed=False):
    """A band of wall along a line: its outer and inner lines at the foot (and at the top, battered, when
    given), its foot and top heights at each point; closed round a building, or capped at both ends."""
    Ot, It = Ot or Ob, It or Ib
    bm, mi = t
    n = len(Ob)
    ob = [bm.verts.new(PL.p(*Ob[k], zb[k])) for k in range(n)]
    ib = [bm.verts.new(PL.p(*Ib[k], zb[k])) for k in range(n)]
    ot = [bm.verts.new(PL.p(*Ot[k], zt[k])) for k in range(n)]
    it = [bm.verts.new(PL.p(*It[k], zt[k])) for k in range(n)]
    for k in range(n if closed else n - 1):
        j = (k + 1) % n
        face(bm, (ob[k], ob[j], ot[j], ot[k]), mi)
        face(bm, (ib[j], ib[k], it[k], it[j]), mi)
        face(bm, (ot[k], ot[j], it[j], it[k]), mi)
        face(bm, (ob[j], ob[k], ib[k], ib[j]), mi)
    if not closed:
        face(bm, (ob[0], ot[0], it[0], ib[0]), mi)
        face(bm, (ob[-1], ib[-1], it[-1], ot[-1]), mi)


def arc(cx, cy, nx, ny, r, n=14, f0=-math.pi / 2, f1=math.pi / 2):
    """Points on a circle about (cx, cy), from f0 to f1 about the normal (nx, ny)."""
    tx, ty = -ny, nx
    return [(cx + r * (math.cos(f) * nx + math.sin(f) * tx), cy + r * (math.cos(f) * ny + math.sin(f) * ty))
            for f in (f0 + (f1 - f0) * k / n for k in range(n + 1))]


def circle(cx, cy, r, n=40):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def cyl(role, x, y, r, z0, z1, segs=10):
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, segments=segs, radius1=r * S, radius2=r * S, depth=(z1 - z0) * S,
                          matrix=Matrix.Translation(PL.p(x, y, (z0 + z1) / 2)))


def perim(pts, closed=True):
    segs = list(zip(pts, pts[1:] + (pts[:1] if closed else [])))
    cum = [0.0]
    for (ax, ay), (bx, by) in segs:
        cum.append(cum[-1] + math.hypot(bx - ax, by - ay))
    return segs, cum


def point_at(pts, s, closed=True):
    """(x, y, tangent, outward normal, edge) at s metres round a line (its outside on the right)."""
    segs, cum = perim(pts, closed)
    if closed:
        s %= cum[-1]
    for k, ((ax, ay), (bx, by)) in enumerate(segs):
        if s <= cum[k + 1] + 1e-9 or k == len(segs) - 1:
            L = cum[k + 1] - cum[k]
            t = (s - cum[k]) / L
            tx, ty = (bx - ax) / L, (by - ay) / L
            return ax + (bx - ax) * t, ay + (by - ay) * t, tx, ty, ty, -tx, k


def sub(pts, s0, s1):
    """The part of a closed line from s0 to s1 metres round it (s1 may run past its start)."""
    _, cum = perim(pts)
    total = cum[-1]
    out = [point_at(pts, s0)[:2]]
    for rep in (0, 1):
        for k in range(len(pts)):
            sv = cum[k] + rep * total
            if s0 + 1e-6 < sv < s1 - 1e-6:
                out.append(pts[k])
    out.append(point_at(pts, s1)[:2])
    return out


def run_samples(pts, ds=0.5, eps=0.06):
    """Points along an open line (its outside on the right), every ds, each with a twin eps after it so a top
    can step there: (s, (x, y), normal, mitre, regular)."""
    pts = [p for k, p in enumerate(pts) if k == 0 or math.hypot(p[0] - pts[k - 1][0], p[1] - pts[k - 1][1]) > 1e-4]
    T, N, Ls = [], [], []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        T.append(((bx - ax) / L, (by - ay) / L))
        N.append(((by - ay) / L, -(bx - ax) / L))
        Ls.append(L)
    res, s0 = [], 0.0
    for k in range(len(Ls)):
        (ax, ay), (tx, ty), (nx, ny), L = pts[k], T[k], N[k], Ls[k]
        m = max(1, int(round(L / ds)))
        for i in range(m):
            u = L * i / m
            if i == 0 and k > 0:
                px, py = N[k - 1]
                dot = px * nx + py * ny
                mt = ((px + nx) / (1 + dot), (py + ny) / (1 + dot))
            else:
                mt = (nx, ny)
            res.append((s0 + u, (ax + tx * u, ay + ty * u), (nx, ny), mt, True))
            if eps and u + eps < L:
                res.append((s0 + u + eps, (ax + tx * (u + eps), ay + ty * (u + eps)), (nx, ny), (nx, ny), False))
        s0 += L
    res.append((s0, pts[-1], N[-1], N[-1], True))
    return res


def off(q, d):
    return q[1][0] + q[3][0] * d, q[1][1] + q[3][1] * d


def stepped(regs, heights):
    """Heights for samples with twins: each regular sample closes the interval before it, its twin opens the
    next, so a top steps straight up or down there (broken masonry)."""
    out, cur, nxt = [], None, None
    for reg, h in zip(regs, heights):
        if reg:
            out.append(cur if cur is not None else h)
            nxt = h
        else:
            out.append(nxt)
            cur = nxt
    return out


def shape(kind, w, h, n=10):
    """An opening's outline as (u, z) from its foot's right corner up, over its head and down to its left."""
    if kind == 'rect':
        return [(w / 2, 0.0), (w / 2, h), (-w / 2, h), (-w / 2, 0.0)]
    if kind == 'round':
        c = h - w / 2
        return [(w / 2, 0.0)] + [(w / 2 * math.cos(math.pi * k / n), c + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-w / 2, 0.0)]
    if kind == 'circle':
        return [(w / 2 * math.cos(2 * math.pi * k / (2 * n)), h / 2 + h / 2 * math.sin(2 * math.pi * k / (2 * n))) for k in range(2 * n)]
    r = 0.85 * w
    cc = r - w / 2
    hs = h - math.sqrt(r * r - cc * cc)
    am = math.acos(cc / r)
    right = [(-cc + r * math.cos(am * k / n), hs + r * math.sin(am * k / n)) for k in range(n + 1)]
    return [(w / 2, 0.0)] + right + [(-u, z) for u, z in reversed(right[:-1])] + [(-w / 2, 0.0)]


def springing(kind, w, h):
    if kind == 'round':
        return h - w / 2
    r = 0.85 * w
    return h - math.sqrt(r * r - (r - w / 2) ** 2)


# ------------------------------------------------------------------ walls with their openings cut into them
class Carve:
    """A wall mass and the cutters taken out of it by a boolean: the cutters' sides become the reveals and
    their back faces the glass, the door leaf or the dark inside, set back in the wall."""

    def __init__(self, name):
        self.name = name
        self.bm, self.cut = bmesh.new(), bmesh.new()

    def t(self, role):
        return (self.bm, ORDER.index(role))

    def hole(self, x, y, nx, ny, z, outline, depth, back='reveal', side='reveal', out=0.8):
        bm = self.cut
        fv = [bm.verts.new(PL.p(*at(x, y, nx, ny, u, out), z + v)) for u, v in outline]
        bv = [bm.verts.new(PL.p(*at(x, y, nx, ny, u, -depth), z + v)) for u, v in outline]
        face(bm, fv, ORDER.index(side))
        face(bm, list(reversed(bv)), ORDER.index(back))
        n = len(fv)
        for k in range(n):
            j = (k + 1) % n
            face(bm, (fv[j], fv[k], bv[k], bv[j]), ORDER.index(side))

    def build(self):
        coll = bpy.context.scene.collection
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        for m in MATS:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        if self.cut.faces:
            bmesh.ops.recalc_face_normals(self.cut, faces=self.cut.faces)
            cm = bpy.data.meshes.new(self.name + 'Cut')
            self.cut.to_mesh(cm)
            for m in MATS:
                cm.materials.append(m)
            cob = bpy.data.objects.new(self.name + 'Cut', cm)
            coll.objects.link(cob)
            mod = ob.modifiers.new('openings', 'BOOLEAN')
            mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', cob
            mod.use_self = True
            mod.material_mode = 'INDEX'
            bpy.context.view_layer.update()
            new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            ob.modifiers.clear()
            old = ob.data
            ob.data = new
            bpy.data.meshes.remove(old)
            bpy.data.objects.remove(cob)
            bpy.data.meshes.remove(cm)
        for p in ob.data.polygons:
            p.use_smooth = False
        self.bm.free()
        self.cut.free()
        return ob


def frame_band(role, x, y, nx, ny, z, kind, w, h, bw=0.24, d0=-0.08, d1=0.13):
    """A dressed-stone frame round an opening, open at its foot, standing proud of the wall."""
    outer = shape(kind, w + 2 * bw, h + bw)
    inner = shape(kind, w + 0.04, h + 0.02)
    relief(tg(role), x, y, nx, ny, d0, d1, [(u, z + v) for u, v in outer] + [(u, z + v) for u, v in reversed(inner)])


def sill(x, y, nx, ny, z, w, d0=-0.08):
    wbox(tg('dress'), x, y, nx, ny, -w / 2 - 0.3, w / 2 + 0.3, d0, 0.22, z - 0.26, z - 0.03)


def ring_relief(t, x, y, nx, ny, d0, d1, uc, zc, ro, ri, n=10):
    """A ring standing on a wall (tracery, an oculus' frame), as its two halves."""
    for a0 in (0.0, math.pi):
        o = [(uc + ro * math.cos(a0 + math.pi * k / n), zc + ro * math.sin(a0 + math.pi * k / n)) for k in range(n + 1)]
        i = [(uc + ri * math.cos(a0 + math.pi * k / n), zc + ri * math.sin(a0 + math.pi * k / n)) for k in range(n, -1, -1)]
        relief(t, x, y, nx, ny, d0, d1, o + i)


def cross_window(cv, x, y, nx, ny, z, w, h, depth, back='glass', frame=True, cross=True, fr='dress'):
    """A late Gothic window: its opening cut into the wall, a dressed frame and sill, and the stone cross
    (mullion and transom) standing in the opening."""
    cv.hole(x, y, nx, ny, z, shape('rect', w, h), depth, back=back)
    if frame:
        frame_band(fr, x, y, nx, ny, z, 'rect', w, h, bw=0.22)
        sill(x, y, nx, ny, z, w)
    if cross:
        wbox(tg('dress'), x, y, nx, ny, -0.09, 0.09, -0.42, -0.2, z - 0.05, z + h + 0.05)
        zt = z + h * 0.6
        wbox(tg('dress'), x, y, nx, ny, -w / 2 - 0.05, w / 2 + 0.05, -0.44, -0.22, zt - 0.09, zt + 0.09)


def biforium(cv, x, y, nx, ny, z, depth, back='glass'):
    """A Romanesque twin window: a round-arched recess with two round-headed lights cut deeper into it,
    the colonnette with its base and capital standing between them, a roll frame and a sill."""
    W, Hh = 2.0, 2.8
    cv.hole(x, y, nx, ny, z, shape('round', W, Hh), 0.32)
    for su in (-0.46, 0.46):
        px, py = at(x, y, nx, ny, su)
        cv.hole(px, py, nx, ny, z + 0.15, shape('round', 0.68, 2.05), depth, back=back, out=-0.22)
    frame_band('dress', x, y, nx, ny, z, 'round', W, Hh, bw=0.22)
    sill(x, y, nx, ny, z, W)
    cx, cy = at(x, y, nx, ny, 0.0, -0.2)
    cyl('dress', cx, cy, 0.11, z + 0.33, z + 1.97)
    wbox(tg('dress'), x, y, nx, ny, -0.17, 0.17, -0.34, -0.05, z + 0.12, z + 0.35)
    wbox(tg('dress'), x, y, nx, ny, -0.2, 0.2, -0.34, -0.03, z + 1.95, z + 2.2)


def gothic(cv, x, y, nx, ny, z, w, h, back='glass', lights=2):
    """A pointed window: its splayed jambs, the opening cut back to the glass, the mullion and a ring of
    tracery in its head, the frame and sill."""
    cv.hole(x, y, nx, ny, z, shape('pointed', w + 0.5, h + 0.35), 0.22)
    cv.hole(x, y, nx, ny, z, shape('pointed', w, h), 0.75, back=back, out=-0.12)
    frame_band('dress', x, y, nx, ny, z, 'pointed', w + 0.5, h + 0.35, bw=0.2)
    sill(x, y, nx, ny, z, w + 0.5)
    hs = springing('pointed', w, h)
    if lights > 1:
        wbox(tg('dress'), x, y, nx, ny, -0.07, 0.07, -0.55, -0.36, z - 0.05, z + hs + 0.15)
        ring_relief(tg('dress'), x, y, nx, ny, -0.55, -0.36, 0.0, z + hs + 0.12 + w * 0.22, w * 0.24, w * 0.15)
        for s_ in (-1, 1):
            ring_relief(tg('dress'), x, y, nx, ny, -0.55, -0.36, s_ * w * 0.25, z + hs - 0.02, w * 0.2, w * 0.13, n=6)


def portal(cv, x, y, nx, ny, z, w, h, kind, orders=3, depth=1.1, back='door'):
    """A doorway cut into the wall to its door, in stepped orders of dressed arches."""
    cv.hole(x, y, nx, ny, z, shape(kind, w, h), depth, back=back)
    for k in range(orders):
        wi, hi_ = w + 0.04 + 0.6 * k, h + 0.02 + 0.3 * k
        wo, ho = w + 0.6 * (k + 1), h + 0.3 * (k + 1)
        outer, inner = shape(kind, wo, ho), shape(kind, wi, hi_)
        relief(tg('dress'), x, y, nx, ny, -0.1, 0.1 + 0.14 * (orders - k), [(u, z + v) for u, v in outer] + [(u, z + v) for u, v in reversed(inner)])


def slit(cv, x, y, nx, ny, z, h=1.9, depth=1.6, back='dark'):
    """An arrow slit: its splayed outer recess and the narrow slit cut deep behind it."""
    cv.hole(x, y, nx, ny, z - 0.25, shape('rect', 0.75, h + 0.5), 0.26)
    cv.hole(x, y, nx, ny, z, shape('rect', 0.3, h), depth, back=back, out=-0.15)


def loop(cv, x, y, nx, ny, z, depth):
    """A gun loop: a round hole with a sighting slit over it."""
    cv.hole(x, y, nx, ny, z, shape('circle', 0.62, 0.62, n=8), depth, back='dark')
    cv.hole(x, y, nx, ny, z + 0.5, shape('rect', 0.24, 1.1), depth, back='dark')


# ------------------------------------------------------------------ buildings: walls round an outline, carved
class Bld:
    def __init__(self, name, outline, thick, foot, role='stone'):
        self.o = ccw(outline)
        self.i = offset_outline(self.o, -thick)
        self.cv = Carve(name)
        self.th, self.foot, self.role = thick, foot, role
        self.E = []
        n = len(self.o)
        for k in range(n):
            (ax, ay), (bx, by) = self.o[k], self.o[(k + 1) % n]
            L = math.hypot(bx - ax, by - ay)
            tx, ty = (bx - ax) / L, (by - ay) / L
            self.E.append((ax, ay, tx, ty, ty, -tx, L))

    def facing(self, nx, ny):
        return max(range(len(self.E)), key=lambda k: self.E[k][4] * nx + self.E[k][5] * ny)

    def at(self, k, u, inner=False):
        ax, ay, tx, ty, nx, ny, L = self.E[k]
        x, y = ax + tx * u, ay + ty * u
        if inner:
            return x - nx * self.th, y - ny * self.th, -nx, -ny
        return x, y, nx, ny

    def walls(self, top, ds=0.5, eps=0.06):
        """The walls all round, top(k, u) their height along each edge (a ruin's broken, stepped top)."""
        Ob, Ib, regs, hs = [], [], [], []
        n = len(self.o)
        for k in range(n):
            ax, ay, tx, ty, nx, ny, L = self.E[k]
            (ix0, iy0), (ix1, iy1) = self.i[k], self.i[(k + 1) % n]
            m = max(1, int(round(L / ds)))
            for i in range(m):
                for t_, reg in (((i / m, True), (i / m + eps / L, False)) if eps else ((i / m, True),)):
                    Ob.append((ax + tx * L * t_, ay + ty * L * t_))
                    Ib.append((ix0 + (ix1 - ix0) * t_, iy0 + (iy1 - iy0) * t_))
                    regs.append(reg)
                    hs.append(top(k, L * t_) if reg else 0.0)
        zt = stepped(regs, hs)
        zt[0] = zt[-1]
        strip(self.cv.t(self.role), Ob, Ib, [self.foot] * len(Ob), zt, closed=True)
        return Ob, zt

    def gable(self, k, z0, rise, carve=True):
        """A gable on edge k's wall from z0, its apex rise above."""
        x, y, nx, ny = self.at(k, 0.0)
        L = self.E[k][6]
        relief(self.cv.t(self.role) if carve else tg(self.role), x, y, nx, ny, -self.th, 0.0,
               [(0.0, z0 - 0.4), (L, z0 - 0.4), (L / 2, z0 + rise)])

    def band(self, role, z0, z1, out):
        o = offset_outline(self.o, out)
        i = offset_outline(self.o, -0.06)
        strip(tg(role), o, i, [z0] * len(o), [z1] * len(o), closed=True)

    def quoins(self, z0, z1, course=0.62):
        n = len(self.o)
        for k in range(n):
            x, y = self.o[k]
            _, _, _, _, nx0, ny0, _ = self.E[k - 1]
            _, _, _, _, nx1, ny1, _ = self.E[k]
            z, alt = z0, 0
            while z + course < z1:
                long_ = 0.95 if alt % 2 == 0 else 0.55
                # on the face before the corner (ending at it) and the one after (starting from it)
                wbox(tg('quoin'), x, y, nx0, ny0, 0.0, long_, -0.06, 0.035, z + 0.02, z + course - 0.02)
                wbox(tg('quoin'), x, y, nx1, ny1, -(0.55 if alt % 2 == 0 else 0.95), 0.0, -0.06, 0.04, z + 0.02, z + course - 0.02)
                z += course
                alt += 1


def foot_under(pts, pad=1.0, drop=2.0):
    zs = []
    for x, y in pts:
        for dx, dy in ((0, 0), (pad, 0), (-pad, 0), (0, pad), (0, -pad)):
            zs.append(Hm(x + dx, y + dy))
    return min(zs) - drop


def lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def facet(role, a, b, c, d, courses, lip=0.11):
    """A roof face between its eaves a-b and its top edge d-c (c == d at a hip's apex), in courses of tiles,
    each course's lower edge standing proud of the one below."""
    bm, mi = tg(role)
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        l0, r0, l1, r1 = lerp3(a, d, t0), lerp3(b, c, t0), lerp3(a, d, t1), lerp3(b, c, t1)
        up = lambda p: (p[0], p[1], p[2] + lip)
        vs = [bm.verts.new(PL.p(*q)) for q in (up(l0), up(r0), r1, l1)]
        face(bm, vs, mi)
        vs = [bm.verts.new(PL.p(*q)) for q in (l0, r0, up(r0), up(l0))]
        face(bm, vs, mi)


def gable_roof(A, Tv, In, u0, u1, W, z0, rise, over=0.55, thick=0.35):
    """A tiled roof over u0..u1 along a building (from A along Tv, inwards In), W deep, its eaves at z0: courses
    of tiles, a thin verge at its ends, a ridge."""
    vm = W / 2
    slope = rise / vm
    zl = z0 - over * slope
    courses = max(6, int(math.hypot(vm + over, rise + over * slope) / 0.48))
    top = coursed_profile(-over, W + over, zl, vm, z0 + rise, courses, 0.12)
    prof = top + [(W + over, zl - thick), (vm, z0 + rise - thick * 1.5), (-over, zl - thick)]
    P = lambda u, v, z: (A[0] + Tv[0] * u + In[0] * v, A[1] + Tv[1] * u + In[1] * v, z)
    prism(tg('tile'), [P(u0 - 0.3, v, z) for v, z in prof], [P(u1 + 0.3, v, z) for v, z in prof])
    zr = z0 + rise
    rp = [(vm - 0.32, zr - 0.05), (vm + 0.32, zr - 0.05), (vm + 0.18, zr + 0.26), (vm - 0.18, zr + 0.26)]
    prism(tg('ridge'), [P(u0 - 0.36, v, z) for v, z in rp], [P(u1 + 0.36, v, z) for v, z in rp])


def hip_roof4(corners, z0, rise, over=0.5):
    """A hipped roof over a four-sided outline (CCW), its ridge along the longer side, in tile courses."""
    o = offset_outline(corners, over)
    slope_drop = 0.5
    zl = z0 - over * slope_drop
    (a, b, c, d) = o
    la, lb = math.hypot(b[0] - a[0], b[1] - a[1]), math.hypot(c[0] - b[0], c[1] - b[1])
    if lb > la:
        a, b, c, d = b, c, d, a
        la, lb = lb, la
    cx, cy = sum(p[0] for p in o) / 4, sum(p[1] for p in o) / 4
    tx, ty = (b[0] - a[0]) / la, (b[1] - a[1]) / la
    half = max(0.0, (la - lb) / 2)
    r0 = (cx - tx * half, cy - ty * half, z0 + rise)
    r1 = (cx + tx * half, cy + ty * half, z0 + rise)
    A3, B3, C3, D3 = [(p[0], p[1], zl) for p in (a, b, c, d)]
    n = max(6, int(rise / 0.42))
    facet('tile', A3, B3, r1, r0, n)
    facet('tile', B3, C3, r1, r1, n)
    facet('tile', C3, D3, r0, r1, n)
    facet('tile', D3, A3, r0, r0, n)
    if half > 0.1:
        prism(tg('ridge'), [(r0[0] - ty * 0.25, r0[1] + tx * 0.25, r0[2] - 0.1), (r0[0] + ty * 0.25, r0[1] - tx * 0.25, r0[2] - 0.1),
                            (r0[0], r0[1], r0[2] + 0.28)],
              [(r1[0] - ty * 0.25, r1[1] + tx * 0.25, r1[2] - 0.1), (r1[0] + ty * 0.25, r1[1] - tx * 0.25, r1[2] - 0.1), (r1[0], r1[1], r1[2] + 0.28)])


def crown(pts, z, closed=True, breast=1.05, mh=1.2, mw=1.4, gap=0.9, th=0.85, role='stone', slits=True):
    """A crenellated parapet on a wall top at z: a breast wall on its outer edge and merlons on it, every
    other one with its arrow slit, the crenels between them open."""
    smp = run_samples(pts + ([pts[0]] if closed else []), ds=100.0, eps=0.0)
    if closed:
        smp = smp[:-1]
        first = smp[0]
        (nx0, ny0), (nxl, nyl) = first[2], smp[-1][2]
        dot = nx0 * nxl + ny0 * nyl
        smp[0] = (first[0], first[1], first[2], ((nx0 + nxl) / (1 + dot), (ny0 + nyl) / (1 + dot)), True)
    Ob = [off(q, 0.03) for q in smp]
    Ib = [off(q, -th) for q in smp]
    strip(tg(role), Ob, Ib, [z - 0.1] * len(Ob), [z + breast] * len(Ob), closed=closed)
    segs = list(zip(pts, pts[1:] + ([pts[0]] if closed else [])))
    count = 0
    for (ax, ay), (bx, by) in segs:
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        n = max(1, int((L - 0.6) / (mw + gap)))
        pad = (L - n * (mw + gap) + gap) / 2
        for k in range(n):
            u = pad + k * (mw + gap) + mw / 2
            x, y = ax + (bx - ax) * u / L, ay + (by - ay) * u / L
            z0, z1 = z + breast - 0.05, z + breast + mh
            if slits and count % 2 == 1:
                wbox(tg(role), x, y, nx, ny, -mw / 2, -0.13, -th + 0.03, 0.05, z0, z1 - 0.22)
                wbox(tg(role), x, y, nx, ny, 0.13, mw / 2, -th + 0.03, 0.05, z0, z1 - 0.22)
                wbox(tg(role), x, y, nx, ny, -mw / 2, mw / 2, -th + 0.03, 0.05, z1 - 0.24, z1)
            else:
                wbox(tg(role), x, y, nx, ny, -mw / 2, mw / 2, -th + 0.03, 0.05, z0, z1)
            count += 1


# ------------------------------------------------------------------ curtain walls
def smooth(vals, w):
    n = len(vals)
    return [sum(vals[max(0, k - w):min(n, k + w + 1)]) / (min(n, k + w + 1) - max(0, k - w)) for k in range(n)]


def curtain(pts, h, thick=2.4, ruins=(), crenel=True, seed=1, role='stone', walk=None):
    """A curtain wall along pts (its outside on the right): its body from below the ground up to the wall
    walk, h over the ground inside it; a battered plinth at its foot; the crenellated parapet on its outer
    edge; the stretches in `ruins` ((s0, s1, drop)) broken down to a stepped, crumbling top."""
    r = random.Random(seed)
    smp = run_samples(pts)
    S_ = [q[0] for q in smp]
    gin = [Hm(*off(q, -thick / 2 - 1.6)) for q in smp]
    gout = [Hm(*off(q, thick / 2 + 0.6)) for q in smp]
    wk = walk or [g + h for g in smooth(gin, 10)]
    foot = [min(a, b) - 2.0 for a, b in zip(gin, gout)]
    foot = [min(foot[max(0, k - 6):k + 7]) for k in range(len(foot))]

    def drop(s):
        d = 0.0
        for s0, s1, dz in ruins:
            d = max(d, dz * sst(s0, s0 + 2.5, s) * sst(s1, s1 - 2.5, s))
        return d

    hs = []
    for q, w in zip(smp, wk):
        d = drop(q[0])
        if d > 0.2:
            z = w - d - r.uniform(0.0, 1.3) * min(1.0, d / 2.0)
            hs.append(math.floor(z / 0.42) * 0.42)
        else:
            hs.append(w)
    zt = stepped([q[4] for q in smp], hs)
    strip(tg(role), [off(q, thick / 2) for q in smp], [off(q, -thick / 2) for q in smp], foot, zt)
    gs = smooth(gout, 4)
    strip(tg(role), [off(q, thick / 2 + 0.7) for q in smp], [off(q, thick / 2 - 0.4) for q in smp], foot, [g + 1.3 for g in gs],
          Ot=[off(q, thick / 2 - 0.05) for q in smp], It=[off(q, thick / 2 - 0.4) for q in smp])
    # loose blocks lying on the broken tops
    for q, z in zip(smp, zt):
        if q[4] and drop(q[0]) > 0.6 and r.random() < 0.18:
            cx, cy = off(q, r.uniform(-0.6, 0.6))
            K.turned_box(role, cx, cy, r.uniform(0.45, 0.8), r.uniform(0.4, 0.7), z - 0.25, z + r.uniform(0.15, 0.4), r.uniform(0, 3))
    if crenel:
        # the parapet where the wall stands whole, in runs
        runs, cur = [], []
        for k, q in enumerate(smp):
            if drop(q[0]) < 0.05:
                cur.append(k)
            elif cur:
                runs.append(cur)
                cur = []
        if cur:
            runs.append(cur)
        for idx in runs:
            if len(idx) < 3:
                continue
            Q = [smp[k] for k in idx]
            Z = [wk[k] for k in idx]
            strip(tg(role), [off(q, thick / 2 + 0.03) for q in Q], [off(q, thick / 2 - 0.85) for q in Q], [z - 0.1 for z in Z], [z + 1.05 for z in Z])
        count = 0
        segs = list(zip(pts, pts[1:]))
        s0 = 0.0
        for (ax, ay), (bx, by) in segs:
            L = math.hypot(bx - ax, by - ay)
            if L < 1e-3:
                continue
            nx, ny = (by - ay) / L, -(bx - ax) / L
            n = max(0, int((L - 1.6) / 2.3))
            pad = (L - n * 2.3 + 0.9) / 2
            for k in range(n):
                u = pad + k * 2.3 + 0.7
                s = s0 + u
                if drop(s - 1.0) > 0.02 or drop(s + 1.0) > 0.02:
                    continue
                x, y = ax + (bx - ax) * u / L, ay + (by - ay) * u / L
                zw = min(np.interp(s - 0.7, S_, wk), np.interp(s + 0.7, S_, wk))
                xo, yo = x + nx * thick / 2, y + ny * thick / 2
                z0, z1 = zw + 1.0, zw + 2.2
                if count % 2:
                    wbox(tg(role), xo, yo, nx, ny, -0.7, -0.13, -0.82, 0.05, z0, z1 - 0.22)
                    wbox(tg(role), xo, yo, nx, ny, 0.13, 0.7, -0.82, 0.05, z0, z1 - 0.22)
                    wbox(tg(role), xo, yo, nx, ny, -0.7, 0.7, -0.82, 0.05, z1 - 0.24, z1)
                else:
                    wbox(tg(role), xo, yo, nx, ny, -0.7, 0.7, -0.82, 0.05, z0, z1)
                count += 1
            s0 += L
    return smp, wk


def half_tower(cx, cy, nx, ny, zw, r=4.4, t=1.4, seed=0):
    """A half-round tower standing out from the curtain, open at its back: its battered foot, gun loops cut
    through its shell in two tiers, the platform at the wall walk and its crenellated parapet."""
    cv = Carve(nm('tower'))
    O, I = arc(cx, cy, nx, ny, r, 16), arc(cx, cy, nx, ny, r - t, 16)
    gr = [Hm(x, y) for x, y in arc(cx, cy, nx, ny, r + 0.8, 16)]
    foot = min(gr) - 2.5
    top = zw + 2.4
    strip(cv.t('stone'), O, I, [foot] * len(O), [top] * len(O))
    rr = random.Random(seed)
    for z in (zw - 4.0, zw + 0.2):
        for f in (-1.1, -0.35, 0.35, 1.1):
            f += rr.uniform(-0.1, 0.1)
            dx, dy = math.cos(f) * nx - math.sin(f) * ny, math.cos(f) * ny + math.sin(f) * nx
            if z > max(gr) + 0.3:
                loop(cv, cx + dx * r, cy + dy * r, dx, dy, z, t + 0.9)
    cv.build()
    gs = [g + 1.4 for g in gr]
    strip(tg('stone'), arc(cx, cy, nx, ny, r + 0.9, 16), arc(cx, cy, nx, ny, r - 0.4, 16), [foot] * 17, gs,
          Ot=arc(cx, cy, nx, ny, r - 0.05, 16), It=arc(cx, cy, nx, ny, r - 0.4, 16))
    plat = arc(cx, cy, nx, ny, r - t + 0.05, 16)
    solid(tg('stone'), plat, zw - 0.4, zw + 0.15)
    strip(tg('stone'), arc(cx, cy, nx, ny, r + 0.03, 16), arc(cx, cy, nx, ny, r - 0.82, 16), [top - 0.1] * 17, [top + 1.05] * 17)
    n = 7
    for k in range(n):
        f = -math.pi / 2 + math.pi * (k + 0.5) / n
        da = 0.62 / r
        strip(tg('stone'), arc(cx, cy, nx, ny, r + 0.06, 3, f - da, f + da), arc(cx, cy, nx, ny, r - 0.79, 3, f - da, f + da),
              [top + 1.0] * 4, [top + 2.2] * 4)


# ------------------------------------------------------------------ the rings the walls run on
URING = ccw(offset_outline(U, -1.6))
MRING = ccw(offset_outline(MC, -1.6))
LRING = ccw(offset_outline(LW, -1.6))
_, UCUM = perim(URING)
_, MCUM = perim(MRING)


def on_ring(ring, cum, k, a, b, depth, out=1.2):
    """A building's outline whose outer face runs along a ring's edge k from a to b metres along it."""
    xa, ya, tx, ty, nx, ny, _ = point_at(ring, cum[k] + a)
    xb, yb, *_ = point_at(ring, cum[k] + b)
    A = (xa + nx * out, ya + ny * out)
    B = (xb + nx * out, yb + ny * out)
    return [A, B, (B[0] - nx * depth, B[1] - ny * depth), (A[0] - nx * depth, A[1] - ny * depth)], A, (tx, ty), (-nx, -ny)


def square(cx, cy, nx, ny, a, b):
    tx, ty = -ny, nx
    return ccw([(cx + tx * u + nx * v, cy + ty * u + ny * v) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))])


log('starting the castle')

# ================================================================== the upper castle
# -- the round keep
KX, KY = -33.0, -1.0
kg = min(Hm(KX + 6.2 * math.cos(a), KY + 6.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12))
KZ = kg
cv = Carve('spKeep')
prof = [(6.25, KZ - 3.0), (6.25, KZ + 0.3), (5.6, KZ + 3.6), (5.6, KZ + 24.0)]
segs = 48
bmk, mik = cv.t('stone')
rings_ = [[bmk.verts.new(PL.p(KX + r_ * math.cos(2 * math.pi * k / segs), KY + r_ * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)] for r_, z in prof]
for a_, b_ in zip(rings_, rings_[1:]):
    for k in range(segs):
        face(bmk, (a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]), mik)
face(bmk, list(reversed(rings_[0])), mik)
face(bmk, rings_[-1], mik)
CAM = math.atan2(-0.92, -0.39)                                        # the side turned to the camera
for tier, z in enumerate((KZ + 6.0, KZ + 11.0, KZ + 15.5)):
    for j in range(5):
        a = CAM + (j - 2) * 0.8 + (0.4 if tier % 2 else 0.0)
        slit(cv, KX + 5.6 * math.cos(a), KY + 5.6 * math.sin(a), math.cos(a), math.sin(a), z)
a = CAM + 0.5
portal(cv, KX + 5.6 * math.cos(a), KY + 5.6 * math.sin(a), math.cos(a), math.sin(a), KZ + 8.0, 1.2, 2.5, 'round', orders=1, depth=1.2)
for j in range(4):
    a = CAM - 0.7 + j * 1.55
    cv.hole(KX + 5.6 * math.cos(a), KY + 5.6 * math.sin(a), math.cos(a), math.sin(a), KZ + 19.5, shape('round', 0.8, 1.6), 1.3, back='dark')
    frame_band('dress', KX + 5.6 * math.cos(a), KY + 5.6 * math.sin(a), math.cos(a), math.sin(a), KZ + 19.5, 'round', 0.8, 1.6, bw=0.2, d0=-0.15)
cv.build()
for k in range(30):                                                    # the corbel course and the parapet on it
    a = 2 * math.pi * k / 30
    x, y = KX + 5.6 * math.cos(a), KY + 5.6 * math.sin(a)
    wbox(tg('stone'), x, y, math.cos(a), math.sin(a), -0.22, 0.22, -0.1, 0.32, KZ + 22.4, KZ + 23.0)
    wbox(tg('stone'), x, y, math.cos(a), math.sin(a), -0.22, 0.22, -0.1, 0.58, KZ + 23.0, KZ + 23.5)
strip(tg('dress'), circle(KX, KY, 6.22, 48), circle(KX, KY, 5.3, 48), [KZ + 23.45] * 48, [KZ + 24.2] * 48, closed=True)
strip(tg('stone'), circle(KX, KY, 6.18, 48), circle(KX, KY, 5.45, 48), [KZ + 24.1] * 48, [KZ + 25.2] * 48, closed=True)
for k in range(14):
    f = 2 * math.pi * (k + 0.5) / 14
    da = 0.6 / 6.2
    strip(tg('stone'), arc(KX, KY, 1.0, 0.0, 6.23, 3, f - da, f + da), arc(KX, KY, 1.0, 0.0, 5.48, 3, f - da, f + da), [KZ + 25.1] * 4, [KZ + 26.5] * 4)
KEEP_TOP = KZ + 24.0

# -- the Gothic palace along the cliff, its north end restored under a roof, the rest roofless
gp_out, GA, GT, GIN = on_ring(URING, UCUM, 0, 2.5, 18.0, 9.0)
GL, GW = 15.5, 9.0
gp = Bld('spGothicPalace', gp_out, 1.8, foot_under(gp_out, drop=3.0), role='ruin')
G_OUT, G_S, G_IN, G_N = gp.facing(*(-GIN[0], -GIN[1])), gp.facing(*GT), gp.facing(*GIN), gp.facing(-GT[0], -GT[1])
ROOFED = 6.0
EAVE_G = TU + 13.5
gr_rng = random.Random(77)


def gp_top(k, u):
    L = gp.E[k][6]
    if k == G_N or (k == G_OUT and u < ROOFED) or (k == G_IN and u > L - ROOFED):
        return EAVE_G
    if k == G_S:                                                      # the south gable, broken
        g = TU + 15.0 + 4.0 * max(0.0, 1.0 - abs(u - L / 2) / (L / 2))
        return math.floor((g - gr_rng.uniform(0.0, 1.8) - 2.5 * sst(0.55 * L, 0.8 * L, u)) / 0.42) * 0.42
    v = noise.noise(Vector((u * 0.22, k * 3.1, 7.7)))
    z = TU + 15.5 - 5.0 * sst(-0.1, 0.35, v) - gr_rng.uniform(0.0, 1.1)
    return math.floor(z / 0.42) * 0.42


gp.walls(gp_top)
for u in (2.1, 4.3):                                                    # the restored end: glazed windows
    for z in (TU + 5.6, TU + 10.0):
        cross_window(gp.cv, *gp.at(G_OUT, u), z, 1.4, 2.3, 0.5, back='glass')
for u in (8.2, 10.7, 13.2):                                             # the ruin: empty right through
    for z in (TU + 5.6, TU + 10.0):
        cross_window(gp.cv, *gp.at(G_OUT, u), z, 1.5, 2.4, 3.0, back='reveal', cross=(u != 10.7))
    gp.cv.hole(*gp.at(G_OUT, u + 0.4), TU + 1.4, shape('rect', 0.8, 1.4), 3.0)
    frame_band('dress', *gp.at(G_OUT, u + 0.4), TU + 1.4, 'rect', 0.8, 1.4, bw=0.18)
for u in (3.1, 6.0):
    for z in (TU + 5.6, TU + 10.0):
        cross_window(gp.cv, *gp.at(G_S, u), z, 1.5, 2.4, 3.0, back='reveal', cross=(z < TU + 8))
gp.cv.hole(*gp.at(G_S, GW / 2), TU + 14.2, shape('pointed', 1.2, 2.4), 3.0)
frame_band('dress', *gp.at(G_S, GW / 2), TU + 14.2, 'pointed', 1.2, 2.4, bw=0.2)
for u in (2.5, 5.2, 7.9):
    for z in (TU + 5.6, TU + 10.0):
        cross_window(gp.cv, *gp.at(G_IN, u), z, 1.4, 2.3, 3.0, back='reveal', cross=False)
portal(gp.cv, *gp.at(G_IN, 4.0), TU - 0.2, 1.5, 2.8, 'round', orders=1, depth=3.0, back='reveal')
for k_, rng_u in ((G_OUT, (ROOFED + 1.0, GL - 1.0)), (G_IN, (1.0, GL - ROOFED - 1.0))):
    for z in (TU + 4.5, TU + 9.0):
        u = rng_u[0]
        while u < rng_u[1]:
            gp.cv.hole(*gp.at(k_, u, inner=True), z, shape('rect', 0.32, 0.34), 0.45, back='dark')
            u += 1.25
gp.cv.build()
gp.band('dress', TU - 0.6, TU + 0.5, 0.28)
P3 = lambda A, Tv, In, u, v, z=0.0: (A[0] + Tv[0] * u + In[0] * v, A[1] + Tv[1] * u + In[1] * v, z)
prism(tg('ruin'), [P3(GA, GT, GIN, ROOFED, v, z) for v, z in ((0.9, gp.foot), (GW - 0.9, gp.foot), (GW - 0.9, EAVE_G), (GW / 2, EAVE_G + 4.1), (0.9, EAVE_G))],
      [P3(GA, GT, GIN, ROOFED + 0.9, v, z) for v, z in ((0.9, gp.foot), (GW - 0.9, gp.foot), (GW - 0.9, EAVE_G), (GW / 2, EAVE_G + 4.1), (0.9, EAVE_G))])
gable_roof(GA, GT, GIN, 0.0, ROOFED + 0.55, GW, EAVE_G, 4.5)
gp.gable(G_N, EAVE_G, 4.1, carve=False)

# -- the Romanesque palace on the summit's north edge, under its tiled roof
rp_out, RA, RT, RIN = on_ring(URING, UCUM, 6, 1.0, 18.0, 8.5)
RL_, RW = 17.0, 8.5
rp = Bld('spPalace', rp_out, 1.6, foot_under(rp_out, drop=3.0))
R_OUT, R_W, R_IN, R_E = rp.facing(*(-RIN[0], -RIN[1])), rp.facing(*RT), rp.facing(*RIN), rp.facing(-RT[0], -RT[1])
EAVE_R = TU + 14.0
rp.walls(lambda k, u: EAVE_R, ds=50.0, eps=0.0)
rp.gable(R_W, EAVE_R, 4.7)
rp.gable(R_E, EAVE_R, 4.7)
for z in (TU + 5.4, TU + 10.1):
    for u in (2.4, 6.2, 10.8, 14.6):
        biforium(rp.cv, *rp.at(R_IN, u), z, 1.1)
    biforium(rp.cv, *rp.at(R_W, RW / 2), z, 1.1)
    biforium(rp.cv, *rp.at(R_E, RW / 2), z, 1.1)
for u in (3.5, 8.5, 13.5):
    biforium(rp.cv, *rp.at(R_OUT, u), TU + 10.1, 1.1)
portal(rp.cv, *rp.at(R_IN, 8.5), TU - 0.1, 1.9, 3.3, 'round', orders=3)
for u in (3.2, 13.8):
    rp.cv.hole(*rp.at(R_IN, u), TU + 1.6, shape('round', 0.7, 1.4), 0.6, back='glass')
    frame_band('dress', *rp.at(R_IN, u), TU + 1.6, 'round', 0.7, 1.4, bw=0.18)
for k_ in (R_W, R_E):
    rp.cv.hole(*rp.at(k_, RW / 2), EAVE_R + 1.6, shape('circle', 1.1, 1.1), 0.6, back='dark')
    xg, yg, nxg, nyg = rp.at(k_, RW / 2)
    ring_relief(tg('dress'), xg, yg, nxg, nyg, -0.08, 0.14, 0.0, EAVE_R + 2.15, 0.78, 0.57)
rp.cv.build()
rp.band('dress', TU - 0.6, TU + 0.55, 0.26)
rp.band('dress', TU + 4.8, TU + 5.08, 0.2)
rp.band('dress', TU + 9.5, TU + 9.78, 0.2)
rp.band('dress', EAVE_R - 0.35, EAVE_R + 0.02, 0.42)
for k in range(4):                                                     # the corbel table under the eaves
    ax, ay, tx, ty, nx, ny, L = rp.E[k]
    n = int(L / 1.05)
    for i in range(1, n):
        x, y = ax + tx * L * i / n, ay + ty * L * i / n
        wbox(tg('dress'), x, y, nx, ny, -0.15, 0.15, -0.06, 0.3, EAVE_R - 0.85, EAVE_R - 0.33)
rp.quoins(TU + 0.55, EAVE_R - 0.9)
gable_roof(RA, RT, RIN, 0.0, RL_, RW, EAVE_R, 5.1)
cxr, cyr, _ = P3(RA, RT, RIN, 5.0, RW * 0.3)
K.box('stone', cxr - 0.55, cyr - 0.55, cxr + 0.55, cyr + 0.55, EAVE_R + 2.0, EAVE_R + 6.6)
K.box('dress', cxr - 0.7, cyr - 0.7, cxr + 0.7, cyr + 0.7, EAVE_R + 6.4, EAVE_R + 6.7)
K.box('dress', cxr - 0.25, cyr - 0.25, cxr + 0.25, cyr + 0.25, EAVE_R + 6.6, EAVE_R + 6.95)

# -- the Gothic chapel with its apse, under a tiled roof
CX0, CX1, CY0, CY1 = -39.3, -29.3, -18.5, -12.0
ACX, ACY, AR = CX1, (CY0 + CY1) / 2, (CY1 - CY0) / 2
apse = [(ACX + AR * math.cos(math.radians(a)), ACY + AR * math.sin(math.radians(a))) for a in (-30.0, 30.0)]
ch_out = [(CX0, CY0), (CX1, CY0), apse[0], apse[1], (CX1, CY1), (CX0, CY1)]
ch = Bld('spChapel', ch_out, 1.2, foot_under(ch_out, drop=2.5))
C_S, C_W = ch.facing(0.0, -1.0), ch.facing(-1.0, 0.0)
EAVE_C = TU + 9.5
ch.walls(lambda k, u: EAVE_C, ds=50.0, eps=0.0)
ch.gable(C_W, EAVE_C, 5.0)
for u in (2.0, 5.0, 8.0):
    gothic(ch.cv, *ch.at(C_S, u), TU + 2.8, 1.3, 4.4)
for k in range(len(ch.E)):
    nx, ny = ch.E[k][4], ch.E[k][5]
    if nx > 0.3:                                                       # the apse's three sides
        gothic(ch.cv, *ch.at(k, ch.E[k][6] / 2), TU + 3.0, 0.9, 4.2, lights=1)
portal(ch.cv, *ch.at(C_W, AR), TU - 0.1, 1.5, 3.0, 'pointed', orders=3)
ch.cv.hole(*ch.at(C_W, AR), EAVE_C + 0.9, shape('circle', 1.6, 1.6, n=12), 0.6, back='glass')
xw, yw, nxw, nyw = ch.at(C_W, AR)
ring_relief(tg('dress'), xw, yw, nxw, nyw, -0.08, 0.16, 0.0, EAVE_C + 1.7, 1.08, 0.8)
ch.cv.build()
ch.band('dress', TU - 0.6, TU + 0.45, 0.25)
ch.band('dress', TU + 2.35, TU + 2.6, 0.18)
ch.band('dress', EAVE_C - 0.3, EAVE_C + 0.02, 0.32)
for k in range(1, len(ch.o)):                                         # buttresses at the apse's corners and the west front
    x, y = ch.o[k]
    if k in (1, 2, 3, 4):
        n1, n2 = ch.E[k - 1][4:6], ch.E[k][4:6]
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        L = math.hypot(bx, by)
        K.buttress(x, y, bx / L, by / L, 0.8, 1.05, EAVE_C - 1.2, steps=2, role='stone', z0=TU - 1.0)
for x, y, nx, ny in ((CX0, CY0, 0.0, -1.0), (CX0, CY1, 0.0, 1.0)):
    K.buttress(x, y + (0.5 if ny < 0 else -0.5), -1.0, 0.0, 0.8, 0.9, EAVE_C - 2.0, steps=2, role='stone', z0=TU - 1.0)
gable_roof((CX0, CY0), (1.0, 0.0), (0.0, 1.0), 0.0, CX1 - CX0, CY1 - CY0, EAVE_C, 5.4)
ao = [(ACX + (AR + 0.55) * math.cos(math.radians(a)), ACY + (AR + 0.55) * math.sin(math.radians(a))) for a in (-90.0, -30.0, 30.0, 90.0)]
zl = EAVE_C - 0.55 * 5.4 / AR
apex = (ACX + 0.05, ACY, EAVE_C + 5.4)
for p, q in zip(ao, ao[1:]):
    facet('tile', (p[0], p[1], zl), (q[0], q[1], zl), apex, apex, 12)
K.box('dress', CX0 - 0.15, ACY - 0.09, CX0 + 0.15, ACY + 0.09, EAVE_C + 5.2, EAVE_C + 7.0)
K.box('dress', CX0 - 0.15, ACY - 0.55, CX0 + 0.15, ACY + 0.55, EAVE_C + 6.2, EAVE_C + 6.4)

# -- the upper gate tower and the stair up to it from the middle castle
ux, uy, utx, uty, unx, uny, _ = point_at(URING, UCUM[4] + 8.5)
ug_out = square(ux + unx * 0.6, uy + uny * 0.6, unx, uny, 3.6, 4.2)
ug = Bld('spUpperGate', ug_out, 1.5, foot_under(ug_out, pad=1.5, drop=2.5))
UG_O, UG_I = ug.facing(unx, uny), ug.facing(-unx, -uny)
EAVE_UG = TU + 12.0
ug.walls(lambda k, u: EAVE_UG, ds=50.0, eps=0.0)
portal(ug.cv, *ug.at(UG_O, 3.6), TU, 3.0, 4.2, 'pointed', orders=2, depth=2.4, back='reveal')
ug.cv.hole(*ug.at(UG_I, 3.6), TU, shape('round', 3.0, 4.0), 2.4)
cross_window(ug.cv, *ug.at(UG_O, 3.6), TU + 7.0, 1.2, 1.9, 0.5)
for k in range(4):
    if k not in (UG_O, UG_I):
        slit(ug.cv, *ug.at(k, ug.E[k][6] / 2), TU + 3.5)
        cross_window(ug.cv, *ug.at(k, ug.E[k][6] / 2), TU + 7.0, 1.1, 1.8, 0.5)
slit(ug.cv, *ug.at(UG_O, 1.3), TM + 2.0)
slit(ug.cv, *ug.at(UG_O, 5.9), TM + 2.0)
ug.cv.build()
ug.quoins(TM, EAVE_UG - 0.4)
ug.band('dress', EAVE_UG - 0.3, EAVE_UG + 0.02, 0.3)
solid(tg('stone'), ug.i, TU - 0.6, TU - 0.04)
hip_roof4(ug.o, EAVE_UG, 4.6)
for k in range(16):                                                    # the stair down into the middle castle
    t0 = k / 16
    xa = ux + unx * (4.8 + 10.5 * t0)
    ya = uy + uny * (4.8 + 10.5 * t0)
    z = TU - 0.05 - (TU - TM) * (k + 0.5) / 16
    wbox(tg('stone'), xa, ya, unx, uny, -1.9, 1.9, -0.05, 10.5 / 16 + 0.02, TM - 1.5, z)
for s_ in (-1, 1):
    xa, ya = ux + unx * 4.8 + utx * 2.05 * s_, uy + uny * 4.8 + uty * 2.05 * s_
    side(tg('stone'), xa, ya, unx, uny, 0.4, [(0.0, TM - 1.5), (10.6, TM - 1.5), (10.6, TM + 1.0), (0.0, TU + 0.9)])

# -- the curtain round the summit, between the buildings
gaps = [(UCUM[0] + 2.0, UCUM[0] + 18.6), (UCUM[4] + 8.5 - 3.2, UCUM[4] + 8.5 + 3.2), (UCUM[6] + 0.4, UCUM[6] + 18.6)]
total = UCUM[-1]
spans = []
for g, nxt in zip(gaps, gaps[1:] + [(gaps[0][0] + total, gaps[0][1] + total)]):
    spans.append((g[1], nxt[0]))
for k, (s0, s1) in enumerate(spans):
    pts = sub(URING, s0, s1)
    _, cum_ = perim(pts, closed=False)
    ru = []
    if k == 0:                                                          # in front of the chapel, broken down
        ru = [(cum_[-1] * 0.28, cum_[-1] * 0.62, 4.2), (cum_[-1] * 0.8, cum_[-1] * 0.95, 2.2)]
    if k == 2:
        ru = [(cum_[-1] * 0.25, cum_[-1] * 0.55, 3.0)]
    curtain(pts, 6.5, ruins=ru, seed=100 + k)

# ================================================================== the middle castle
_, MCUM2 = perim(MRING)
mg_s = MCUM2[3] + 14.5
mx, my, mtx, mty, mnx, mny, _ = point_at(MRING, mg_s)
rn_out, NA, NT, NIN = on_ring(MRING, MCUM2, 5, 2.0, 15.0, 7.5)
gapsM = [(mg_s - 3.2, mg_s + 3.2), (MCUM2[5] + 1.6, MCUM2[5] + 15.4)]
run_pts = [URING[3]] + sub(MRING, MCUM2[0], gapsM[0][0])[0:]
curtain(run_pts, 6.0, ruins=[(14.0, 22.0, 2.6)], seed=201)
curtain(sub(MRING, gapsM[0][1], gapsM[1][0]), 6.0, seed=202)
curtain(sub(MRING, gapsM[1][1], MCUM2[6]) + [URING[6]], 6.0, ruins=[(2.0, 9.0, 2.4)], seed=203)
# a half-round tower on its front
xq, yq, *_ = point_at(MRING, MCUM2[1])
n1, n2 = point_at(MRING, MCUM2[1] - 1.0)[4:6], point_at(MRING, MCUM2[1] + 1.0)[4:6]
bnx, bny = n1[0] + n2[0], n1[1] + n2[1]
L = math.hypot(bnx, bny)
half_tower(xq, yq, bnx / L, bny / L, Hm(xq - bnx / L * 4, yq - bny / L * 4) + 6.0, seed=3)

# -- the Renaissance palace, a roofless ruin along the back
rn = Bld('spRenPalace', rn_out, 1.5, foot_under(rn_out, drop=2.5), role='ruin')
N_OUT, N_IN = rn.facing(*(-NIN[0], -NIN[1])), rn.facing(*NIN)
rr_ = random.Random(31)


def rn_top(k, u):
    v = noise.noise(Vector((u * 0.25, k * 2.3, 3.3)))
    z = TM + 11.0 - 4.5 * sst(-0.15, 0.35, v) - rr_.uniform(0.0, 1.0)
    return math.floor(z / 0.42) * 0.42


rn.walls(rn_top)
for u in (2.0, 4.6, 7.2, 9.8):
    cross_window(rn.cv, *rn.at(N_IN, u + 0.6), TM + 1.5, 1.3, 2.0, 2.6, back='reveal', cross=(u < 5))
    cross_window(rn.cv, *rn.at(N_IN, u + 0.6), TM + 5.7, 1.3, 2.2, 2.6, back='reveal', cross=False)
    cross_window(rn.cv, *rn.at(N_OUT, u + 0.6), TM + 5.7, 1.3, 2.2, 2.6, back='reveal', cross=False)
for k in range(len(rn.E)):
    if k not in (N_OUT, N_IN):
        cross_window(rn.cv, *rn.at(k, rn.E[k][6] / 2), TM + 5.7, 1.3, 2.2, 2.6, back='reveal', cross=False)
for z in (TM + 4.9,):
    u = 1.0
    while u < 12.0:
        rn.cv.hole(*rn.at(N_IN, u, inner=True), z, shape('rect', 0.32, 0.34), 0.45, back='dark')
        u += 1.3
rn.cv.build()

# -- the middle gate tower
mg_out = square(mx + mnx * 0.6, my + mny * 0.6, mnx, mny, 3.6, 4.2)
mg = Bld('spMiddleGate', mg_out, 1.5, foot_under(mg_out, pad=1.5, drop=2.5))
MG_O, MG_I = mg.facing(mnx, mny), mg.facing(-mnx, -mny)
TOP_MG = TM + 10.5
mg.walls(lambda k, u: TOP_MG, ds=50.0, eps=0.0)
portal(mg.cv, *mg.at(MG_O, 3.6), TM, 3.0, 4.2, 'pointed', orders=2, depth=2.4, back='reveal')
mg.cv.hole(*mg.at(MG_I, 3.6), TM, shape('pointed', 3.0, 4.0), 2.4)
for k in range(4):
    slit(mg.cv, *mg.at(k, mg.E[k][6] / 2 + (0.0 if k not in (MG_O, MG_I) else 2.4)), TM + 6.0)
mg.cv.build()
mg.quoins(TM - 3.0, TOP_MG - 0.2)
solid(tg('stone'), mg.i, TM - 0.6, TM - 0.04)
crown(mg.o, TOP_MG)
for k in range(10):                                                    # steps down into the lower courtyard
    xa, ya = mx + mnx * (4.9 + 0.75 * k), my + mny * (4.9 + 0.75 * k)
    g = Hm(xa + mnx * 0.4, ya + mny * 0.4)
    z = TM - 0.05 - (TM - g) * (k + 0.5) / 10
    if z > g:
        wbox(tg('stone'), xa, ya, mnx, mny, -1.8, 1.8, -0.05, 0.77, g - 1.0, z)

# ================================================================== the lower courtyard
_, LCUM = perim(LRING)
lpts = [MRING[3]] + LRING[1:12] + [MRING[4]]
_, LRUN = perim(lpts, closed=False)


def vnorm(pts, k):
    (ax, ay), (bx, by), (cx_, cy_) = pts[k - 1], pts[k], pts[k + 1]
    l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx_ - bx, cy_ - by)
    n1 = ((by - ay) / l1, -(bx - ax) / l1)
    n2 = ((cy_ - by) / l2, -(cx_ - bx) / l2)
    x, y = n1[0] + n2[0], n1[1] + n2[1]
    L = math.hypot(x, y)
    return x / L, y / L


SQ = {1: 4.4, 6: 4.2, 8: 4.4}                                           # residential towers and the gate tower
gapsL = sorted((LRUN[k] - h + 0.6, LRUN[k] + h - 0.6) for k, h in SQ.items())
cuts = [0.0]
for a, b in gapsL:
    cuts += [a, b]
cuts.append(LRUN[-1])
ruinsL = [(LRUN[2] + 3.0, LRUN[3] - 3.0, 4.5), (LRUN[9] + 3.0, LRUN[10] - 3.0, 5.0), (LRUN[4] + 4.0, LRUN[4] + 10.0, 2.5)]


def piece(s0, s1):
    """The run's line from s0 to s1 metres along it."""
    out = [point_at(lpts, s0, closed=False)[:2]]
    out += [p for k, p in enumerate(lpts) if s0 + 1e-6 < LRUN[k] < s1 - 1e-6]
    out.append(point_at(lpts, s1, closed=False)[:2])
    return out


WALK_L = {}
for i in range(0, len(cuts), 2):
    s0, s1 = cuts[i], cuts[i + 1]
    pts = piece(s0, s1)
    ru = [(a - s0, b - s0, d) for a, b, d in ruinsL if b > s0 and a < s1]
    smp, wk = curtain(pts, 7.5, ruins=ru, seed=300 + i)
    for q, w in zip(smp, wk):
        WALK_L[round(s0 + q[0], 1)] = w


def walk_at(s):
    keys = sorted(WALK_L)
    return float(np.interp(s, keys, [WALK_L[k] for k in keys]))


for k in (2, 3, 4, 5, 7, 9, 10, 11):                                    # the half-round towers
    x, y = lpts[k]
    nx, ny = vnorm(lpts, k)
    half_tower(x, y, nx, ny, walk_at(LRUN[k]), seed=k)

# -- the residential towers, roofless, and the gate tower
for k in (1, 8):
    x, y = lpts[k]
    nx, ny = vnorm(lpts, k)
    rt_out = square(x + nx * 1.0, y + ny * 1.0, nx, ny, 4.4, 4.4)
    rt = Bld(nm('ResTower'), rt_out, 1.6, foot_under(rt_out, pad=1.5, drop=2.5), role='ruin')
    g = Hm(x - nx * 5.0, y - ny * 5.0)
    rr2 = random.Random(k)

    def rt_top(e, u, g=g, rr2=rr2):
        v = noise.noise(Vector((u * 0.3, e * 1.7, k * 1.1)))
        z = g + 16.5 - 4.0 * sst(-0.1, 0.4, v) - rr2.uniform(0.0, 1.2)
        return math.floor(z / 0.42) * 0.42

    rt.walls(rt_top)
    for e in range(4):
        L = rt.E[e][6]
        for z in (g + 4.6, g + 9.4):
            cross_window(rt.cv, *rt.at(e, L / 2), z, 1.3, 2.1, 2.8, back='reveal', cross=(z < g + 6))
        slit(rt.cv, *rt.at(e, L / 2), g + 1.0, depth=2.8, back='reveal')
        for z in (g + 3.9, g + 8.7):
            for u in (1.4, L - 1.4):
                rt.cv.hole(*rt.at(e, u, inner=True), z, shape('rect', 0.32, 0.34), 0.45, back='dark')
    rt.cv.build()
    rt.quoins(g - 1.0, g + 11.5)

x, y = lpts[6]
nx, ny = vnorm(lpts, 6)
lg_out = square(x + nx * 1.0, y + ny * 1.0, nx, ny, 4.2, 4.6)
lg = Bld('spLowerGate', lg_out, 1.6, foot_under(lg_out, pad=1.5, drop=2.5))
LG_O, LG_I = lg.facing(nx, ny), lg.facing(-nx, -ny)
LGZ = Hm(x, y)
TOP_LG = LGZ + 13.0
lg.walls(lambda k, u: TOP_LG, ds=50.0, eps=0.0)
portal(lg.cv, *lg.at(LG_O, 4.2), LGZ, 3.2, 4.4, 'pointed', orders=3, depth=2.6, back='reveal')
lg.cv.hole(*lg.at(LG_I, 4.2), LGZ, shape('pointed', 3.2, 4.2), 2.6)
cross_window(lg.cv, *lg.at(LG_O, 4.2), LGZ + 7.2, 1.3, 2.0, 0.5, back='dark')
for k in range(4):
    if k not in (LG_O, LG_I):
        slit(lg.cv, *lg.at(k, lg.E[k][6] / 2), LGZ + 3.0)
        slit(lg.cv, *lg.at(k, lg.E[k][6] / 2), LGZ + 8.0)
    else:
        for u in (1.3, lg.E[k][6] - 1.3):
            slit(lg.cv, *lg.at(k, u), LGZ + 8.5)
lg.cv.build()
lg.quoins(LGZ - 2.0, TOP_LG - 0.2)
solid(tg('stone'), lg.i, LGZ - 0.6, LGZ - 0.04)
crown(lg.o, TOP_LG)

# -- the foundations of the round building in the middle, and of houses along the walls
fr = random.Random(9)
fcx, fcy = 27.0, -7.0
O = circle(fcx, fcy, 5.4, 40)
I = circle(fcx, fcy, 4.2, 40)
zs = [Hm(x, y) for x, y in O]
tops_ = [math.floor((z + 0.5 + fr.uniform(0.0, 1.2)) / 0.4) * 0.4 for z in zs]
strip(tg('ruin'), O, I, [min(zs) - 1.0] * 40, tops_, closed=True)
for (x0, y0, x1, y1) in ((10.0, -20.0, 20.0, -14.0), (38.0, 8.0, 46.0, 14.0)):
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    i = offset_outline(o, -0.8)
    zs = [Hm(x, y) for x, y in o]
    strip(tg('ruin'), o, i, [min(zs) - 1.0] * 4, [max(zs) + fr.uniform(0.5, 1.4) for _ in o], closed=True)
log('castle walls done')


# ================================================================== paths, the road, trees, people
def ribbon(name, pts, width, lift=0.14):
    bm = bmesh.new()
    rows = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        L = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny = -(by - ay) / L, (bx - ax) / L
        rows.append([bm.verts.new(PL.p(x + s * nx * width / 2, y + s * ny * width / 2, Hm(x + s * nx * width / 2, y + s * ny * width / 2) + lift))
                     for s in (-1, 0, 1)])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
        bm.faces.new((a[1], b[1], b[2], a[2]))
    return finish(name, bm, M['spPath'], smooth_sides=False)




def road_edges(k, off_):
    (ax_, ay_), (bx_, by_) = ROAD[max(0, k - 1)], ROAD[min(len(ROAD) - 1, k + 1)]
    l_ = math.hypot(bx_ - ax_, by_ - ay_)
    lx, ly = -(by_ - ay_) / l_, (bx_ - ax_) / l_                         # to the road's left, away from the castle
    x, y = ROAD[k]
    return x + lx * off_, y + ly * off_, lx, ly


def deck(name, ks, width, lift):
    """The road's gravel top, level across, on the ramp and on its terrace."""
    bm = bmesh.new()
    rows = [[bm.verts.new(PL.p(*road_edges(k, o)[:2], ZR[k] + lift)) for o in (width / 2, 0.0, -width / 2)] for k in ks]
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
        bm.faces.new((a[1], a[2], b[2], b[1]))
    return finish(name, bm, M['spRoad'], smooth_sides=False)


deck('spRoad', range(len(ROAD)), RW, 0.08)
log(f'DEBUGROAD gate {GX:.1f},{GY:.1f} n {gnx:.2f},{gny:.2f} rmax ' + str(max((round(PL.r(*road_edges(k, o)[:2]), 1), k, round(ROAD[k][0], 1), round(ROAD[k][1], 1)) for k in range(len(ROAD)) for o in (-RW / 2, RW / 2))))
# the ramp out of the gate: rubble walls rising from the slope, a parapet each side with its coping, buttresses
# against its outer side where it stands high
runs, cur = [], []
for k, m in enumerate(MASON):
    if m:
        cur.append(k)
    elif cur:
        runs.append(cur + [k])
        cur = []
if cur:
    runs.append(cur)
HW = RW / 2
for run in runs:
    Lo = [road_edges(k, HW + 0.5)[:2] for k in run]
    Li = [road_edges(k, HW)[:2] for k in run]
    Ro = [road_edges(k, -HW - 0.5)[:2] for k in run]
    Ri = [road_edges(k, -HW)[:2] for k in run]
    foot = [min(Hm(*a), Hm(*b), ZG[k]) - 1.2 for a, b, k in zip(Lo, Ro, run)]
    top = [ZR[k] for k in run]
    strip(tg('stone'), Ro, Lo, foot, top)
    for O_, I_ in ((Lo, Li), (Ri, Ro)):
        strip(tg('stone'), O_, I_, [z - 0.1 for z in top], [z + 0.95 for z in top])
    Lc = [road_edges(k, HW + 0.56)[:2] for k in run]
    Lci = [road_edges(k, HW - 0.06)[:2] for k in run]
    Rc = [road_edges(k, -HW - 0.56)[:2] for k in run]
    Rci = [road_edges(k, -HW + 0.06)[:2] for k in run]
    for O_, I_ in ((Lc, Lci), (Rci, Rc)):
        strip(tg('quoin'), O_, I_, [z + 0.93 for z in top], [z + 1.07 for z in top])
    for k in run[3:-3:6]:
        if ZR[k] - ZG[k] > 1.4:
            x, y, lx, ly = road_edges(k, HW + 0.5)
            K.buttress(x, y, lx, ly, 0.9, 1.0, ZR[k] - 0.3, steps=2, role='stone', z0=min(Hm(x + lx, y + ly), ZG[k]) - 0.8)
TRACK = spline([(x - nx * 5.6, y - ny * 5.6), (40.0, -6.0), (fcx + 7.0, fcy + 1.0), (16.0, -6.0), (mx + mnx * 13.0, my + mny * 13.0)])
ribbon('spTrack', TRACK, 2.6)
TRACK2 = spline([(mx - mnx * 5.0, my - mny * 5.0), (-6.0, -2.0), (ux + unx * 15.8, uy + uny * 15.8)])
ribbon('spTrack2', TRACK2, 2.4)
UPATH = spline([(ux - unx * 5.0, uy - uny * 5.0), (-27.0, -6.0), (-31.0, -9.5), (-34.0, -11.0)])
ribbon('spTrack3', UPATH, 2.2)

land = Land(base=Ht)


def keep_clear(x, y, r):
    """Trees keep to the grassy slopes: off the cliffs, out of the castle, clear of the road."""
    xm, ym = x / S + OX, y / S + OY
    i = min(NG - 1, max(0, int(round((xm - OX + EXT) / STEP))))
    j = min(NG - 1, max(0, int(round((ym - OY + EXT) / STEP))))
    if IL[j][i] or CL[j, i] > 0.15 or Hm(xm, ym) > 22.0:
        return True
    return any(math.hypot(xm - a, ym - b) < 3.5 + r / S for a, b in ROAD[::3])


# the tree stands, placed in metres on the plan: below the summit's and the middle castle's cliffs, on the left
# flank, behind, and on the east slope above the road
for k, (px_, py_, pr_, cap) in enumerate(((-24.0, -44.0, 12.0, 40), (0.0, -54.0, 10.0, 30), (-60.0, -16.0, 10.0, 26),
                                          (62.0, 12.0, 8.0, 18), (28.0, 42.0, 12.0, 30), (-38.0, 40.0, 10.0, 24), (-46.0, -44.0, 9.0, 22))):
    wood(land, ((px_ - OX) * S, (py_ - OY) * S, pr_ * S), kind='broadleaf', size=0.045, cap=cap, seed=40 + k, avoid=keep_clear, gaps=0.15)
log('trees placed')

spots = []
for k in range(5):
    j = int((k + 0.5) / 5 * (len(ROAD) - 1))
    x, y, _, _ = road_edges(j, rng.uniform(-0.8, 0.8))
    spots.append((x, y, ZR[j] + 0.1))
for pts_, n in ((TRACK, 6), (TRACK2, 3), (UPATH, 3)):
    for k in range(n):
        x, y = pts_[int((k + 0.5) / n * (len(pts_) - 1))]
        x, y = x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8)
        spots.append((x, y, Hm(x, y) + 0.1))
for a in (CAM - 0.3, CAM + 0.5):
    spots.append((KX + 4.0 * math.cos(a), KY + 4.0 * math.sin(a), KEEP_TOP + 0.05))
K.people(spots, PL.people_scale(1.5), seed=12)

K.build(ROLES)
log('built')
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    if ob.parent is None:
        ob.matrix_world = R @ ob.matrix_world
render('spis-castle')
log('rendered')
