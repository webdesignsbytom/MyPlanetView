# Grand-Hornu (Mining Sites of Wallonia, Belgium), the neoclassical colliery workshops of Henri De Gorge
# round their long oval courtyard, built to the HQ standard (hq.py, parts.py, scenery.py), laid out in
# metres (a across, b back along the oval's long axis), zoomed in on the courtyard's head: the brick ranges,
# nearly straight along the arms and curved round the head, with their arcade of tall round-arched bays,
# white stone imposts, cornice and slate roofs, brick chimneys on the ridge; the pedimented gateway pavilion
# at the head, the arms' pedimented ends to the front; the gravel walk under the arcades, the lawn with its cross walks and the
# cast-iron statue of De Gorge on its plinth; lawns with drifts and grouped trees outside the ring.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(4011)
PL = Plan(1.494 / 36.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-20.0)                                              # front-on up the courtyard to the gateway at its head
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = 0.0, 0.0


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def hip(role, a0, a1, b0, b1, z, rise, eave=0.5):
    """A hipped roof over a rectangle, its ridge along the longer side."""
    a0, a1, b0, b1 = a0 - eave, a1 + eave, b0 - eave, b1 + eave
    bm = K.bm(role)
    v = lambda a, b, zz: bm.verts.new(PL.p(*P2(a, b), zz))
    c = [v(a0, b0, z), v(a1, b0, z), v(a1, b1, z), v(a0, b1, z)]
    wa, wb = a1 - a0, b1 - b0
    if wa >= wb:
        R0, R1 = v(a0 + wb / 2, (b0 + b1) / 2, z + rise), v(a1 - wb / 2, (b0 + b1) / 2, z + rise)
        for f in ([c[0], c[1], R1, R0], [c[1], c[2], R1], [c[2], c[3], R0, R1], [c[3], c[0], R0]):
            bm.faces.new(f)
    else:
        R0, R1 = v((a0 + a1) / 2, b0 + wa / 2, z + rise), v((a0 + a1) / 2, b1 - wa / 2, z + rise)
        for f in ([c[0], c[1], R0], [c[1], c[2], R1, R0], [c[2], c[3], R1], [c[3], c[0], R0, R1]):
            bm.faces.new(f)
    bm.faces.new([c[3], c[2], c[1], c[0]])


# ------------------------------------------------------------------ materials
M['ghBrick'] = masonry('ghBrick', '#a65a40', '#b49580', scale=1.0 / (0.2 * S), vary='#9c533b')
M['ghStone'] = cavity(material('ghStone', '#ebe5d6', 0.85, vary='#e2dccb', vary_scale=1.0 / (2.5 * S)), 0.03, 0.6)
M['ghSlate'] = material('ghSlate', '#4f565f', 0.8, vary='#474d55', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.1 * S))
M['ghGravel'] = material('ghGravel', '#d5c9ae', 0.92, vary='#cabea3', vary_scale=1.0 / (0.6 * S))
M['ghLawn'] = material('ghLawn', '#4f7f34', 0.92, vary='#5a8a3a', vary_scale=1.0 / (1.5 * S))
M['ghDoor'] = boarded(material('ghDoor', '#4a3a2c', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['ghDark'] = material('ghDark', '#2b2826', 0.95)
M['ghGlass'] = material('ghGlass', '#36424a', 0.35)
M['ghIron'] = material('ghIron', '#2e3134', 0.5, metallic=0.6)
M['ghLamp'] = material('ghLamp', '#f3ecd2', 0.4)

# ------------------------------------------------------------------ the oval: straight arms running forward, the curve only at the head; the ranges D deep
W, HB, BH, BEND, D, WH, RISE = 17.0, 14.0, 2.0, -23.0, 8.5, 8.5, 3.2      # inner half-width, the head's depth, where it starts, the arms' ends


def path_pts(n_head=400, n_arm=200):
    """The inner wall from the right arm's end, up, round the head and down the left arm: (a, b, na, nb) with the outward normal."""
    pts = [(W, BEND + (BH - BEND) * k / n_arm, 1.0, 0.0) for k in range(n_arm)]
    for k in range(n_head + 1):
        t = math.pi * k / n_head
        na, nb = math.cos(t) / W, math.sin(t) / HB
        L = math.hypot(na, nb)
        pts.append((W * math.cos(t), BH + HB * math.sin(t), na / L, nb / L))
    pts += [(-W, BH - (BH - BEND) * k / n_arm, -1.0, 0.0) for k in range(1, n_arm + 1)]
    return pts


FINE = path_pts()
arc = [0.0]
for k in range(len(FINE) - 1):
    arc.append(arc[-1] + math.hypot(FINE[k + 1][0] - FINE[k][0], FINE[k + 1][1] - FINE[k][1]))
NB = round(arc[-1] / 5.1) | 1                                        # odd, so a bay sits on the axis
PTS, j = [], 0
for k in range(NB + 1):
    s = arc[-1] * k / NB
    while j < len(FINE) - 2 and arc[j + 1] < s:
        j += 1
    f = (s - arc[j]) / max(1e-9, arc[j + 1] - arc[j])
    a, b, na, nb = (FINE[j][i] + (FINE[j + 1][i] - FINE[j][i]) * f for i in range(4))
    L = math.hypot(na, nb)
    PTS.append((a, b, na / L, nb / L))


def at(k, out=0.0):
    a, b, na, nb = PTS[k]
    return a + out * na, b + out * nb


def sd(a, b, grow=0.0):
    """Roughly how far a spot is outside the inner wall grown by `grow` metres (negative inside); the arms run on forward."""
    if b <= BH:
        return abs(a) - (W + grow)
    return (math.hypot(a / (W + grow), (b - BH) / (HB + grow)) - 1.0) * min(W + grow, HB + grow)


# the ranges' brick walls, one closed ring of facets
bm = K.bm('brick')
vI0 = [bm.verts.new(PL.p(*P2(*at(k)), -0.2)) for k in range(NB + 1)]
vI1 = [bm.verts.new(PL.p(*P2(*at(k)), WH)) for k in range(NB + 1)]
vO0 = [bm.verts.new(PL.p(*P2(*at(k, D)), -0.2)) for k in range(NB + 1)]
vO1 = [bm.verts.new(PL.p(*P2(*at(k, D)), WH)) for k in range(NB + 1)]
for k in range(NB):
    for f in ([vI0[k], vI0[k + 1], vI1[k + 1], vI1[k]], [vO0[k + 1], vO0[k], vO1[k], vO1[k + 1]],
              [vI1[k], vI1[k + 1], vO1[k + 1], vO1[k]], [vO0[k], vO0[k + 1], vI0[k + 1], vI0[k]]):
        bm.faces.new(f)
bm.faces.new([vI0[0], vI1[0], vO1[0], vO0[0]])
bm.faces.new([vO0[-1], vO1[-1], vI1[-1], vI0[-1]])
# the slate roof: eaves out 0.5 m each side, the ridge over the middle, gabled at the arms' ends
bm = K.bm('slate')
rEi = [bm.verts.new(PL.p(*P2(*at(k, -0.5)), WH)) for k in range(NB + 1)]
rEo = [bm.verts.new(PL.p(*P2(*at(k, D + 0.5)), WH)) for k in range(NB + 1)]
rR = [bm.verts.new(PL.p(*P2(*at(k, D / 2)), WH + RISE)) for k in range(NB + 1)]
for k in range(NB):
    for f in ([rEi[k], rEi[k + 1], rR[k + 1], rR[k]], [rR[k], rR[k + 1], rEo[k + 1], rEo[k]], [rEo[k], rEo[k + 1], rEi[k + 1], rEi[k]]):
        bm.faces.new(f)
bm.faces.new([rEi[0], rR[0], rEo[0]])
bm.faces.new([rEo[-1], rR[-1], rEi[-1]])


def facet(k, inner=True):
    """A facet's middle (plan metres), its width and its normal (into the courtyard, or out)."""
    d = 0.0 if inner else D
    (a0, b0), (a1, b1) = at(k, d), at(k + 1, d)
    w = math.hypot(a1 - a0, b1 - b0)
    na, nb = (b1 - b0) / w, -(a1 - a0) / w                             # the right of the run, outward round the oval
    return ((a0 + a1) / 2, (b0 + b1) / 2), w, ((na, nb) if not inner else (-na, -nb))


GATE = NB // 2                                                        # the gateway pavilion's bay at the head
for k in range(NB):
    (ca, cb), w, n = facet(k)
    x, y = P2(ca, cb)
    nx, ny = N2(*n)
    hidden = abs(ca) < 8.0 and cb > BH + HB - 4.0                    # behind the gateway pavilion
    K.relief('stone', x, y, nx, ny, 0.0, 0.14, [(-w / 2, -0.1), (w / 2, -0.1), (w / 2, 0.55), (-w / 2, 0.55)])          # the plinth
    K.relief('stone', x, y, nx, ny, 0.0, 0.2, [(-w / 2, 6.15), (w / 2, 6.15), (w / 2, 6.5), (-w / 2, 6.5)])              # the impost band
    K.relief('stone', x, y, nx, ny, 0.0, 0.45, [(-w / 2, WH - 0.7), (w / 2, WH - 0.7), (w / 2, WH), (-w / 2, WH)])          # the cornice
    K.relief('brick', x, y, nx, ny, 0.0, 0.24, [(-w / 2, 0.55), (-w / 2 + 0.45, 0.55), (-w / 2 + 0.45, 6.15), (-w / 2, 6.15)])  # the piers
    K.relief('brick', x, y, nx, ny, 0.0, 0.24, [(w / 2 - 0.45, 0.55), (w / 2, 0.55), (w / 2, 6.15), (w / 2 - 0.45, 6.15)])
    if not hidden:
        K.window(x, y, 0.55, 3.0, 5.3, nx, ny, shape='round', frame='stone', glass='glass', sill=False, bars=False)
        K.window(x, y, 6.85, 1.1, 0.8, nx, ny, shape='rect', frame='stone', glass='glass', sill=False, bars=False)
    (oa, ob), wo, no = facet(k, inner=False)
    ox, oy = P2(oa, ob)
    onx, ony = N2(*no)
    K.relief('stone', ox, oy, onx, ony, 0.0, 0.45, [(-wo / 2 - 0.1, WH - 0.7), (wo / 2 + 0.1, WH - 0.7), (wo / 2 + 0.1, WH), (-wo / 2 - 0.1, WH)])
    K.relief('stone', ox, oy, onx, ony, 0.0, 0.14, [(-wo / 2 - 0.1, -0.1), (wo / 2 + 0.1, -0.1), (wo / 2 + 0.1, 0.55), (-wo / 2 - 0.1, 0.55)])
    if not (abs(oa) < 8.0 and ob > BH + HB):
        K.window(ox, oy, 1.8, 1.9, 3.4, onx, ony, shape='round', frame='stone', glass='glass', sill=True, bars=False)
# brick chimneys on the ridge, stone-capped
for k in range(2, NB - 1, 4):
    if abs(k - GATE) < 2:
        continue
    ra, rb = at(k, D / 2)
    K.solid('brick', rect(ra - 0.7, ra + 0.7, rb - 0.7, rb + 0.7), WH, WH + RISE + 1.6)
    K.solid('stone', rect(ra - 0.85, ra + 0.85, rb - 0.85, rb + 0.85), WH + RISE + 1.6, WH + RISE + 1.9)

# the arms' finished ends, to the front: corner pilasters, the stone pediment over the brick gable, the door and its lunette
nf = N2(0.0, -1.0)
for sgn in (-1.0, 1.0):
    ex, ey = P2(sgn * (W + D / 2), BEND)
    h = D / 2
    K.relief('stone', ex, ey, *nf, 0.0, 0.14, [(-h - 0.1, -0.1), (h + 0.1, -0.1), (h + 0.1, 0.55), (-h - 0.1, 0.55)])
    for u in (-h + 0.35, h - 0.35):
        K.relief('stone', ex, ey, *nf, 0.0, 0.3, [(u - 0.4, 0.55), (u + 0.4, 0.55), (u + 0.4, WH - 0.7), (u - 0.4, WH - 0.7)])
    K.relief('stone', ex, ey, *nf, 0.0, 0.45, [(-h - 0.1, WH - 0.7), (h + 0.1, WH - 0.7), (h + 0.1, WH), (-h - 0.1, WH)])
    K.relief('stone', ex, ey, *nf, 0.0, 0.3, [(-h - 0.55, WH - 0.05), (h + 0.55, WH - 0.05), (0.0, WH + RISE + 0.4)])
    K.relief('brick', ex, ey, *nf, 0.3, 0.36, [(-h + 0.6, WH + 0.3), (h - 0.6, WH + 0.3), (0.0, WH + RISE - 0.3)])
    K.relief('dark', ex, ey, *nf, 0.36, 0.4, [(0.55 * math.cos(t), WH + 1.25 + 0.55 * math.sin(t)) for t in (2 * math.pi * k / 18 for k in range(18))])
    K.portal(ex, ey, 0.3, 2.6, 4.6, *nf, orders=1, shape='round', frame='stone', inner='dark', door='door', step=0.2)
    K.window(ex, ey, 5.2, 2.2, 1.1, *nf, shape='round', frame='stone', glass='glass', sill=False, bars=False)

# ------------------------------------------------------------------ the gateway pavilion at the head: pilasters, the great arch, entablature, pediment
GA0, GA1, GB0, GB1, GH = -7.0, 7.0, BH + HB - 2.0, BH + HB + D + 0.5, 14.0
K.solid('brick', rect(GA0, GA1, GB0, GB1), -0.2, GH)
K.cornice('stone', rect(GA0, GA1, GB0, GB1), GH - 0.5, out=0.45, h=0.55)
K.band('stone', rect(GA0, GA1, GB0, GB1), -0.1, 0.7, 0.15)
K.side_prism('slate', *P2(0.0, (GB0 + GB1) / 2), *N2(1.0, 0.0), GB1 - GB0 + 0.9, [(-7.45, GH - 0.05), (7.45, GH - 0.05), (0.0, GH + 3.5)])
gx, gy = P2(0.0, GB0)
K.relief('stone', gx, gy, *nf, -0.1, 0.35, [(-7.5, GH - 0.05), (7.5, GH - 0.05), (0.0, GH + 3.55)])
K.relief('stone', gx, gy, *nf, 0.35, 0.45, [(-6.7, GH + 0.25), (6.7, GH + 0.25), (0.0, GH + 3.2)])
K.relief('dark', gx, gy, *nf, 0.45, 0.5, [(0.8 * math.cos(t), GH + 1.3 + 0.8 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))])
K.relief('stone', gx, gy, *nf, 0.0, 0.3, [(-7.0, GH - 1.7), (7.0, GH - 1.7), (7.0, GH - 0.5), (-7.0, GH - 0.5)])   # the entablature
for u in (-6.1, -3.2, 3.2, 6.1):
    K.relief('stone', gx, gy, *nf, 0.0, 0.35, [(u - 0.42, 0.7), (u + 0.42, 0.7), (u + 0.42, GH - 1.7), (u - 0.42, GH - 1.7)])
    K.relief('stone', gx, gy, *nf, 0.0, 0.45, [(u - 0.58, GH - 2.2), (u + 0.58, GH - 2.2), (u + 0.58, GH - 1.7), (u - 0.58, GH - 1.7)])
K.portal(gx, gy, 0.3, 4.3, 8.0, *nf, orders=2, shape='round', frame='stone', inner='dark', door='door', step=0.2)
K.relief('stone', gx, gy, *nf, 0.0, 0.2, [(-2.3, 9.3), (2.3, 9.3), (2.3, 11.3), (-2.3, 11.3)])                       # the name panel
for u in (-4.65, 4.65):
    K.window(*P2(u, GB0), 8.2, 1.3, 2.4, *nf, shape='round', frame='stone', glass='glass', sill=True, bars=False)
    K.window(*P2(u, GB0), 2.0, 1.3, 3.4, *nf, shape='round', frame='stone', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the ground: lawns beyond, the gravel walk under the arcades, the oval lawn and its walks


def court(g, n=120):
    """The courtyard's outline grown by g metres, its arms run on forward past the tile's edge."""
    head = [((W + g) * math.cos(math.pi * k / n), BH + (HB + g) * math.sin(math.pi * k / n)) for k in range(n + 1)]
    return [P2(a, b) for a, b in [(W + g, -60.0)] + head + [(-(W + g), -60.0)]]


land = Land(base=lambda x, y: 0.0, grass=('#4f7f34', '#5a8a3a'), earth='#4f7f34', cut='#4b7832')
land.build()
slab('walk', M['ghGravel'], [PL.xy(*p) for p in court(0.3)], G - 0.004, G + 0.03 * S, margin=0.03, ground=False)
slab('lawn', M['ghLawn'], [PL.xy(*p) for p in court(-5.0)], G - 0.003, G + 0.06 * S, margin=0.03, ground=False)
SC = -8.0                                                             # the cross walk and the statue
slab('walkAxis', M['ghGravel'], [PL.xy(*p) for p in rect(-1.6, 1.6, -60.0, GB0)], G - 0.002, G + 0.09 * S, margin=0.03, ground=False)
slab('walkCross', M['ghGravel'], [PL.xy(*p) for p in rect(-W + 0.3, W - 0.3, SC - 1.5, SC + 1.5)], G - 0.002, G + 0.095 * S, margin=0.03, ground=False)
slab('walkRound', M['ghGravel'], [PL.xy(*P2(4.2 * math.cos(2 * math.pi * k / 48), SC + 4.2 * math.sin(2 * math.pi * k / 48))) for k in range(48)],
     G - 0.002, G + 0.1 * S, margin=0.03, ground=False)

# the cast-iron statue of Henri De Gorge on its stone plinth
sx, sy = P2(0.0, SC)
K.turned_box('stone', sx, sy, 2.2, 2.2, 0.0, 0.5, TH)
K.turned_box('stone', sx, sy, 1.4, 1.4, 0.5, 2.9, TH)
K.turned_box('stone', sx, sy, 1.7, 1.7, 2.9, 3.2, TH)
lathe('deGorge', M['ghIron'], [(0.0, 0.0), (0.42 * S, 0.0), (0.4 * S, 0.9 * S), (0.3 * S, 1.45 * S), (0.36 * S, 1.6 * S), (0.2 * S, 1.75 * S),
                              (0.12 * S, 1.8 * S), (0.15 * S, 1.95 * S), (0.13 * S, 2.12 * S), (0.0, 2.2 * S)], PL.p(sx, sy, 3.2), segs=20)

# ------------------------------------------------------------------ outside the ring: grouped trees and drift patches; drifts and flowers on the oval lawn; lamps; people


def clear_of(a, b):
    """How far a spot is outside the ranges and the pavilion (metres; negative on them)."""
    ring = sd(a, b, D + 0.5) if b >= BEND - 0.5 else sd(a, b, 0.3)
    return min(ring, max(GA0 - 0.5 - a, a - GA1 - 0.5, GB0 - 0.5 - b, b - GB1 - 0.5))


GROUPS = [(-30.0, 4.0, 2.6), (30.0, 4.0, 2.6), (-29.0, -12.0, 2.4), (29.0, -12.0, 2.4), (-24.0, 20.0, 2.6), (24.0, 20.0, 2.6),
          (-13.0, 29.0, 2.2), (13.0, 29.0, 2.2)]
for k, (ga, gb, gr) in enumerate(GROUPS):
    cx, cy = PL.xy(*P2(ga, gb))
    wood(land, (cx, cy, gr * S), kind='broadleaf', size=0.075, density=2.0, cap=max(4, int(gr * 1.6) + 1), seed=4020 + k, gaps=0.0, edge=0.1,
         colours=('#3f7a35', '#4b8a3c', '#376d30'))


def outside(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.3, b * 0.3, 2.3))) + 0.04, (clear_of(a, b) - 0.6) / 2.0)


def on_lawn(x, y):
    a, b = plan(x / S, y / S)
    walks = min(abs(a) - 2.2, abs(b - SC) - 2.1, math.hypot(a, b - SC) - 5.0)
    return min(mnoise.noise(Vector((a * 0.35, b * 0.35, 6.1))) - 0.08, (-sd(a, b, -5.0) - 0.8) / 2.0, walks / 2.0)


grass_drifts(land, outside, size=0.022, density=3.5, cap=700, seed=4031, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, outside, size=0.02, density=0.9, cap=110, seed=4032, colours=('#d8b23a', '#ece4d2', '#b7a3cf'))
grass_drifts(land, on_lawn, size=0.02, density=4.0, cap=750, seed=4033, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, on_lawn, size=0.018, density=0.8, cap=90, seed=4034, colours=('#d8b23a', '#ece4d2', '#c75d7a'))
for a, b in ((-2.6, -22.0), (2.6, -22.0), (-2.6, 4.0), (2.6, 4.0)):
    K.lamp(*P2(a, b), h=4.0, role='iron')
for a in (-8.5, 8.5):                                                 # stone benches on the cross walk
    K.turned_box('stone', *P2(a, SC + 1.9), 1.8, 0.5, 0.0, 0.46, TH)
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 16:
        break
    a, b = rng.uniform(-W, W), rng.uniform(-34.0, GB0 - 0.5)
    on_walk = sd(a, b, -0.8) < 0.0 and (sd(a, b, -4.4) > 0.0 or abs(a) < 1.2 or abs(b - SC) < 1.1)
    if not on_walk or math.hypot(a, b - SC) < 2.4 or math.hypot(*P2(a, b)) > 33.0:
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - r_) < 3.0 for p, r_, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.1))
K.people(SPOTS, PL.people_scale(1.5), seed=4035)

roles = {'brick': M['ghBrick'], 'stone': M['ghStone'], 'slate': M['ghSlate'], 'door': M['ghDoor'], 'dark': M['ghDark'], 'glass': M['ghGlass'],
         'iron': M['ghIron'], 'lampGlass': M['ghLamp']}
K.build(roles)
render('mining-sites-of-wallonia')
