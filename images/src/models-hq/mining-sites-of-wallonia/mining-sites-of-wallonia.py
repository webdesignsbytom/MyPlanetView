# Grand-Hornu (Mining Sites of Wallonia, Belgium), the neoclassical colliery workshops of Henri De Gorge
# round their long oval courtyard, built to the HQ standard (hq.py, parts.py, scenery.py), laid out in
# metres (a across, b back along the oval's long axis), zoomed in on the courtyard's far end: the curved
# brick ranges with their arcade of tall round-arched bays, white stone imposts, cornice and slate roofs,
# brick chimneys on the ridge; the pedimented gateway pavilion at the head of the oval, the gate
# pavilions where the arms end; the gravel walk under the arcades, the lawn with its cross walks and the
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
PL = Plan(1.494 / 48.0)
S = PL.S
K = Kit(PL)

TH = math.radians(8.0)                                                # into the oval from its open end, a little from the left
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

# ------------------------------------------------------------------ the oval: its inner wall an ellipse about (0, EC), the ranges D deep
SA, SB, EC, D, WH, RISE = 26.0, 56.0, -24.0, 8.5, 8.5, 3.2
PH0 = math.asin((-21.0 - EC) / SB)                                     # the arms end inside their gate pavilions at b = -21


def ell(phi, out=0.0):
    """A point on the inner wall at angle phi, moved `out` metres outward along the wall's normal."""
    nx, ny = math.cos(phi) / SA, math.sin(phi) / SB
    L = math.hypot(nx, ny)
    return SA * math.cos(phi) + out * nx / L, EC + SB * math.sin(phi) + out * ny / L


def q(a, b, grow=0.0):
    """The oval's normalised radius of a spot (1 on the inner wall grown by `grow` metres)."""
    return math.hypot(a / (SA + grow), (b - EC) / (SB + grow))


# bays along the inner wall at about 5.1 m, from one arm's end round the head to the other's
fine = [PH0 + (math.pi - 2 * PH0) * k / 2000 for k in range(2001)]
arc = [0.0]
for k in range(2000):
    arc.append(arc[-1] + math.dist(ell(fine[k]), ell(fine[k + 1])))
NB = round(arc[-1] / 5.1) | 1                                        # odd, so a bay sits on the axis
PHI, j = [], 0
for k in range(NB + 1):
    s = arc[-1] * k / NB
    while j < 1999 and arc[j + 1] < s:
        j += 1
    PHI.append(fine[j] + (fine[j + 1] - fine[j]) * (s - arc[j]) / max(1e-9, arc[j + 1] - arc[j]))

# the ranges' brick walls, one closed ring of facets
bm = K.bm('brick')
vI0 = [bm.verts.new(PL.p(*P2(*ell(f)), -0.2)) for f in PHI]
vI1 = [bm.verts.new(PL.p(*P2(*ell(f)), WH)) for f in PHI]
vO0 = [bm.verts.new(PL.p(*P2(*ell(f, D)), -0.2)) for f in PHI]
vO1 = [bm.verts.new(PL.p(*P2(*ell(f, D)), WH)) for f in PHI]
for k in range(NB):
    for f in ([vI0[k], vI0[k + 1], vI1[k + 1], vI1[k]], [vO0[k + 1], vO0[k], vO1[k], vO1[k + 1]],
              [vI1[k], vI1[k + 1], vO1[k + 1], vO1[k]], [vO0[k], vO0[k + 1], vI0[k + 1], vI0[k]]):
        bm.faces.new(f)
bm.faces.new([vI0[0], vI1[0], vO1[0], vO0[0]])
bm.faces.new([vO0[-1], vO1[-1], vI1[-1], vI0[-1]])
# the slate roof: eaves out 0.5 m each side, the ridge over the middle
bm = K.bm('slate')
rEi = [bm.verts.new(PL.p(*P2(*ell(f, -0.5)), WH)) for f in PHI]
rEo = [bm.verts.new(PL.p(*P2(*ell(f, D + 0.5)), WH)) for f in PHI]
rR = [bm.verts.new(PL.p(*P2(*ell(f, D / 2)), WH + RISE)) for f in PHI]
for k in range(NB):
    for f in ([rEi[k], rEi[k + 1], rR[k + 1], rR[k]], [rR[k], rR[k + 1], rEo[k + 1], rEo[k]], [rEo[k], rEo[k + 1], rEi[k + 1], rEi[k]]):
        bm.faces.new(f)
bm.faces.new([rEi[0], rR[0], rEo[0]])
bm.faces.new([rEo[-1], rR[-1], rEi[-1]])


def facet(k, inner=True):
    """A facet's middle (plan metres), its width and its normal (into the courtyard, or out)."""
    d = 0.0 if inner else D
    (a0, b0), (a1, b1) = ell(PHI[k], d), ell(PHI[k + 1], d)
    w = math.hypot(a1 - a0, b1 - b0)
    na, nb = (b1 - b0) / w, -(a1 - a0) / w                             # the right of the run, outward round the oval
    if not inner:
        return ((a0 + a1) / 2, (b0 + b1) / 2), w, (na, nb)
    return ((a0 + a1) / 2, (b0 + b1) / 2), w, (-na, -nb)


GATE = NB // 2                                                        # the gateway pavilion's bay at the head of the oval
for k in range(NB):
    (ca, cb), w, n = facet(k)
    x, y = P2(ca, cb)
    nx, ny = N2(*n)
    K.relief('stone', x, y, nx, ny, 0.0, 0.14, [(-w / 2, -0.1), (w / 2, -0.1), (w / 2, 0.55), (-w / 2, 0.55)])          # the plinth
    K.relief('stone', x, y, nx, ny, 0.0, 0.2, [(-w / 2, 6.15), (w / 2, 6.15), (w / 2, 6.5), (-w / 2, 6.5)])              # the impost band
    K.relief('stone', x, y, nx, ny, 0.0, 0.45, [(-w / 2, WH - 0.7), (w / 2, WH - 0.7), (w / 2, WH), (-w / 2, WH)])          # the cornice
    K.relief('brick', x, y, nx, ny, 0.0, 0.24, [(-w / 2, 0.55), (-w / 2 + 0.45, 0.55), (-w / 2 + 0.45, 6.15), (-w / 2, 6.15)])  # the piers
    K.relief('brick', x, y, nx, ny, 0.0, 0.24, [(w / 2 - 0.45, 0.55), (w / 2, 0.55), (w / 2, 6.15), (w / 2 - 0.45, 6.15)])
    if abs(k - GATE) > 1:
        K.window(x, y, 0.55, 3.0, 5.3, nx, ny, shape='round', frame='stone', glass='glass', sill=False, bars=False)
        K.window(x, y, 6.85, 1.1, 0.8, nx, ny, shape='rect', frame='stone', glass='glass', sill=False, bars=False)
    (oa, ob), wo, no = facet(k, inner=False)
    ox, oy = P2(oa, ob)
    onx, ony = N2(*no)
    K.relief('stone', ox, oy, onx, ony, 0.0, 0.45, [(-wo / 2 - 0.1, WH - 0.7), (wo / 2 + 0.1, WH - 0.7), (wo / 2 + 0.1, WH), (-wo / 2 - 0.1, WH)])
    K.relief('stone', ox, oy, onx, ony, 0.0, 0.14, [(-wo / 2 - 0.1, -0.1), (wo / 2 + 0.1, -0.1), (wo / 2 + 0.1, 0.55), (-wo / 2 - 0.1, 0.55)])
    if abs(k - GATE) > 1:
        K.window(ox, oy, 1.8, 1.9, 3.4, onx, ony, shape='round', frame='stone', glass='glass', sill=True, bars=False)
# brick chimneys on the ridge, stone-capped
for k in range(3, NB - 2, 6):
    if abs(k - GATE) < 3:
        continue
    ra, rb = ell(PHI[k], D / 2)
    K.solid('brick', rect(ra - 0.7, ra + 0.7, rb - 0.7, rb + 0.7), WH, WH + RISE + 1.6)
    K.solid('stone', rect(ra - 0.85, ra + 0.85, rb - 0.85, rb + 0.85), WH + RISE + 1.6, WH + RISE + 1.9)

# ------------------------------------------------------------------ the gateway pavilion at the head: pilasters, the great arch, entablature, pediment
GA0, GA1, GB0, GB1, GH = -6.5, 6.5, EC + SB - 2.0, EC + SB + D + 0.5, 13.0
K.solid('brick', rect(GA0, GA1, GB0, GB1), -0.2, GH)
K.cornice('stone', rect(GA0, GA1, GB0, GB1), GH - 0.5, out=0.45, h=0.55)
K.band('stone', rect(GA0, GA1, GB0, GB1), -0.1, 0.7, 0.15)
K.side_prism('slate', *P2(0.0, (GB0 + GB1) / 2), *N2(1.0, 0.0), GB1 - GB0 + 0.9, [(-6.95, GH - 0.05), (6.95, GH - 0.05), (0.0, GH + 3.3)])
nf = N2(0.0, -1.0)
gx, gy = P2(0.0, GB0)
K.relief('stone', gx, gy, *nf, -0.1, 0.35, [(-7.0, GH - 0.05), (7.0, GH - 0.05), (0.0, GH + 3.35)])
K.relief('stone', gx, gy, *nf, 0.35, 0.45, [(-6.2, GH + 0.25), (6.2, GH + 0.25), (0.0, GH + 3.0)])
K.relief('dark', gx, gy, *nf, 0.45, 0.5, [(0.75 * math.cos(t), GH + 1.25 + 0.75 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))])
K.relief('stone', gx, gy, *nf, 0.0, 0.3, [(-6.5, GH - 1.6), (6.5, GH - 1.6), (6.5, GH - 0.5), (-6.5, GH - 0.5)])   # the entablature
for u in (-5.6, -3.0, 3.0, 5.6):
    K.relief('stone', gx, gy, *nf, 0.0, 0.35, [(u - 0.4, 0.7), (u + 0.4, 0.7), (u + 0.4, GH - 1.6), (u - 0.4, GH - 1.6)])
    K.relief('stone', gx, gy, *nf, 0.0, 0.45, [(u - 0.55, GH - 2.1), (u + 0.55, GH - 2.1), (u + 0.55, GH - 1.6), (u - 0.55, GH - 1.6)])
K.portal(gx, gy, 0.3, 4.0, 7.6, *nf, orders=2, shape='round', frame='stone', inner='dark', door='door', step=0.2)
K.relief('stone', gx, gy, *nf, 0.0, 0.2, [(-2.2, 8.6), (2.2, 8.6), (2.2, 10.6), (-2.2, 10.6)])                       # the name panel
for u in (-4.3, 4.3):
    K.window(*P2(u, GB0), 7.6, 1.2, 2.2, *nf, shape='round', frame='stone', glass='glass', sill=True, bars=False)
    K.window(*P2(u, GB0), 2.0, 1.2, 3.2, *nf, shape='round', frame='stone', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the gate pavilions where the arms end
for sgn in (-1.0, 1.0):
    a_in, a_out = sorted((sgn * 25.2, sgn * 35.3))
    K.solid('brick', rect(a_in, a_out, -29.0, -20.5), -0.2, 12.0)
    K.band('stone', rect(a_in, a_out, -29.0, -20.5), -0.1, 0.7, 0.15)
    K.cornice('stone', rect(a_in, a_out, -29.0, -20.5), 11.5, out=0.45, h=0.55)
    hip('slate', a_in, a_out, -29.0, -20.5, 12.0, 3.0)
    px, py = P2((a_in + a_out) / 2, -29.0)
    K.portal(px, py, 0.3, 3.0, 5.4, *nf, orders=1, shape='round', frame='stone', inner='dark', door='door', step=0.2)
    for u in (-4.6, 4.6):
        K.relief('stone', px, py, *nf, 0.0, 0.3, [(u - 0.4, 0.7), (u + 0.4, 0.7), (u + 0.4, 11.5), (u - 0.4, 11.5)])
    K.relief('stone', px, py, *nf, 0.0, 0.2, [(-5.0, 6.9), (5.0, 6.9), (5.0, 7.25), (-5.0, 7.25)])
    for u in (-2.2, 2.2):
        K.window(*P2((a_in + a_out) / 2 + u, -29.0), 8.0, 1.3, 2.4, *nf, shape='round', frame='stone', glass='glass', sill=True, bars=False)
    K.window(*P2((a_in + a_out) / 2, -29.0), 8.0, 1.3, 2.4, *nf, shape='round', frame='stone', glass='glass', sill=True, bars=False)
    ni = N2(-sgn, 0.0)                                                # the face to the courtyard
    for b in (-27.0, -23.0):
        K.window(*P2(sgn * 25.2, b), 1.2, 1.4, 3.2, *ni, shape='round', frame='stone', glass='glass', sill=True, bars=False)
        K.window(*P2(sgn * 25.2, b), 8.0, 1.3, 2.4, *ni, shape='round', frame='stone', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the ground: lawns beyond, the gravel walk under the arcades, the oval lawn and its walks
land = Land(base=lambda x, y: 0.0, grass=('#4f7f34', '#5a8a3a'), earth='#4f7f34', cut='#4b7832')
land.build()
oval = lambda sa, sb, n=160: [P2(sa * math.cos(2 * math.pi * k / n), EC + sb * math.sin(2 * math.pi * k / n)) for k in range(n)]
slab('walk', M['ghGravel'], [PL.xy(*p) for p in oval(SA + 0.3, SB + 0.3)], G - 0.004, G + 0.03 * S, margin=0.03, ground=False)
LA, LB = SA - 5.0, SB - 5.0
slab('lawn', M['ghLawn'], [PL.xy(*p) for p in oval(LA, LB)], G - 0.003, G + 0.06 * S, margin=0.03, ground=False)
SC = 4.0                                                              # the cross walk and the statue
slab('walkAxis', M['ghGravel'], [PL.xy(*p) for p in rect(-1.6, 1.6, -60.0, EC + SB - 2.0)], G - 0.002, G + 0.09 * S, margin=0.03, ground=False)
slab('walkCross', M['ghGravel'], [PL.xy(*p) for p in rect(-SA + 0.3, SA - 0.3, SC - 1.5, SC + 1.5)], G - 0.002, G + 0.095 * S, margin=0.03,
     ground=False)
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
PAV = [(-35.8, -24.7, -29.5, -20.0), (24.7, 35.8, -29.5, -20.0), (GA0 - 0.5, GA1 + 0.5, GB0 - 0.5, GB1 + 0.5)]


def clear_of(a, b):
    """How far a spot is outside the ring of ranges and the pavilions (metres; negative on them)."""
    if b >= -21.0:
        ring = (q(a, b, D + 0.5) - 1.0) * (SA + D)                    # outside the ranges
    else:
        ring = (q(a, b, 0.3) - 1.0) * SA                              # the open end: outside the oval's walk
    return min(ring, min(max(a0 - a, a - a1, b0 - b, b - b1) for a0, a1, b0, b1 in PAV))


GROUPS = [(-41.0, -12.0, 3.2), (-41.5, 4.0, 3.0), (-31.0, 25.0, 2.8), (-15.0, 41.0, 2.6), (16.0, 41.0, 2.6), (32.0, 24.0, 2.8), (41.0, 2.0, 3.0),
          (40.5, -13.0, 3.0)]
for k, (ga, gb, gr) in enumerate(GROUPS):
    cx, cy = PL.xy(*P2(ga, gb))
    wood(land, (cx, cy, gr * S), kind='broadleaf', size=0.07, density=2.0, cap=max(3, int(gr * 1.6)), seed=4020 + k, gaps=0.0, edge=0.1,
         colours=('#3f7a35', '#4b8a3c', '#376d30'))


def outside(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.3, b * 0.3, 2.3))) + 0.04, (clear_of(a, b) - 0.6) / 2.0)


def on_lawn(x, y):
    a, b = plan(x / S, y / S)
    inside = (1.0 - q(a, b, LA - SA)) * LA - 0.8
    walks = min(abs(a) - 2.2, abs(b - SC) - 2.1, math.hypot(a, b - SC) - 5.0)
    return min(mnoise.noise(Vector((a * 0.35, b * 0.35, 6.1))) - 0.12, inside / 2.0, walks / 2.0)


grass_drifts(land, outside, size=0.022, density=3.5, cap=900, seed=4031, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, outside, size=0.02, density=0.9, cap=140, seed=4032, colours=('#d8b23a', '#ece4d2', '#b7a3cf'))
grass_drifts(land, on_lawn, size=0.02, density=3.0, cap=420, seed=4033, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, on_lawn, size=0.018, density=0.8, cap=80, seed=4034, colours=('#d8b23a', '#ece4d2', '#c75d7a'))
for a, b in ((-2.6, -14.0), (2.6, -14.0), (-2.6, 18.0), (2.6, 18.0)):
    K.lamp(*P2(a, b), h=4.0, role='iron')
for a in (-12.0, 12.0):                                               # stone benches on the cross walk
    K.turned_box('stone', *P2(a, SC + 1.9), 1.8, 0.5, 0.0, 0.46, TH)
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 16:
        break
    a, b = rng.uniform(-26.0, 26.0), rng.uniform(-44.0, 30.0)
    on_walk = q(a, b, -0.8) < 1.0 and (q(a, b, LA - SA + 0.6) > 1.0 or abs(a) < 1.2 or abs(b - SC) < 1.1)
    if not on_walk or math.hypot(a, b - SC) < 2.4 or math.hypot(*P2(a, b)) > 44.0:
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
