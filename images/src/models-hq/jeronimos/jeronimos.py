# Jerónimos Monastery (Lisbon, Belém), built to the HQ standard (hq.py, parts.py, scenery.py), laid out in
# metres (a along the front, west to east; b north from the street), seen nearly front-on from the Praça do
# Império: the church of Santa Maria in pale lioz limestone, its south wall between buttresses crowned with
# Manueline pinnacles, its great traceried windows, and the carved south portal climbing in tiers of niches
# with statues under canopies to its pinnacle above the roofs; the bell tower at the church's west end under
# its ribbed dome and lantern; the chancel to the east; the long monastery wing, two storeys of arched windows
# between little pinnacled buttresses, the western pavilion's tower and spire; behind the wing the cloister,
# two storeys of carved arches with tracery round its lawn; tile roofs with ridges and hips in varied tones;
# the pavement and the street along the front, fading out before the rim; the Praça do Império in front:
# the great round fountain, clipped hedges and parterres, lawns with drifts, trees in grouped clumps; visitors.
# Run: blender -b --factory-startup -P jeronimos.py -- jeronimos-1024.png 1024 jeronimos.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(1502)
R = 55.0
PL = Plan(1.494 / R)
S = PL.S
K = Kit(PL)

TH = math.radians(-24.0)                                              # nearly front-on: across the garden to the south front
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


nf, nw = N2(0.0, -1.0), N2(-1.0, 0.0)


def beam(role, p0, p1, w=0.3):
    """A square member between two points (a, b, z) in metres: the ridge and hip tiles."""
    A, B = Vector((*P2(p0[0], p0[1]), p0[2])), Vector((*P2(p1[0], p1[1]), p1[2]))
    t = (B - A).normalized()
    u = t.cross(Vector((0.0, 0.0, 1.0))).normalized()
    v = t.cross(u).normalized()
    bm = K.bm(role)
    c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    e0 = [bm.verts.new(PL.p(*(A + (u * i + v * j) * (w / 2)))) for i, j in c]
    e1 = [bm.verts.new(PL.p(*(B + (u * i + v * j) * (w / 2)))) for i, j in c]
    bm.faces.new(e0[::-1])
    bm.faces.new(e1)
    for k in range(4):
        bm.faces.new([e0[k], e0[(k + 1) % 4], e1[(k + 1) % 4], e1[k]])


def hip(role, a0, a1, b0, b1, z, rise, eave=0.5, cap='ridge'):
    """A hipped tile roof over a rectangle, its ridge along the longer side, ridge and hips capped."""
    a0, a1, b0, b1 = a0 - eave, a1 + eave, b0 - eave, b1 + eave
    bm = K.bm(role)
    v = lambda a, b, zz: bm.verts.new(PL.p(*P2(a, b), zz))
    C = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    c = [v(a, b, z) for a, b in C]
    wa, wb = a1 - a0, b1 - b0
    if wa >= wb:
        r0, r1 = (a0 + wb / 2, (b0 + b1) / 2), (a1 - wb / 2, (b0 + b1) / 2)
        R0, R1 = v(*r0, z + rise), v(*r1, z + rise)
        for f in ([c[0], c[1], R1, R0], [c[1], c[2], R1], [c[2], c[3], R0, R1], [c[3], c[0], R0]):
            bm.faces.new(f)
        hips = [(C[0], r0), (C[1], r1), (C[2], r1), (C[3], r0)]
    else:
        r0, r1 = ((a0 + a1) / 2, b0 + wa / 2), ((a0 + a1) / 2, b1 - wa / 2)
        R0, R1 = v(*r0, z + rise), v(*r1, z + rise)
        for f in ([c[0], c[1], R0], [c[1], c[2], R1, R0], [c[2], c[3], R1], [c[3], c[0], R0, R1]):
            bm.faces.new(f)
        hips = [(C[0], r0), (C[1], r0), (C[2], r1), (C[3], r1)]
    bm.faces.new([c[3], c[2], c[1], c[0]])
    beam(cap, (*r0, z + rise + 0.04), (*r1, z + rise + 0.04), 0.42)
    for p, q in hips:
        beam(cap, (*p, z + 0.04), (*q, z + rise + 0.04), 0.32)


def mpinnacle(a, b, z0, h, w, shaft='stoneL', top='trim', crockets=True):
    """A Manueline pinnacle: its square shaft turned square to the building, a moulded cap, a spirelet."""
    sz = z0 + 0.4 * h
    K.solid(shaft, rect(a - w / 2, a + w / 2, b - w / 2, b + w / 2), z0, sz)
    K.solid(top, rect(a - w * 0.62, a + w * 0.62, b - w * 0.62, b + w * 0.62), sz, sz + 0.22)
    K.spire(*P2(a, b), sz + 0.22, w * 0.55, h * 0.6 - 0.22, M['jeTrim'], sides=6, crockets=top if crockets else None, finial='stone' if crockets else 'none')


def arc_band(x, y, n, cu, cz, r, t0, t1, th, d=0.42, k=10, role='trim'):
    """A carved band along an arc on a wall: tracery rings and sub-arches, as (u, z) about (cu, cz)."""
    ro, ri = r + th / 2, r - th / 2
    for i in range(k):
        s0, s1 = t0 + (t1 - t0) * i / k, t0 + (t1 - t0) * (i + 1) / k
        K.relief(role, x, y, *n, 0.0, d, [(cu + ro * math.cos(s0), cz + ro * math.sin(s0)), (cu + ro * math.cos(s1), cz + ro * math.sin(s1)),
                                          (cu + ri * math.cos(s1), cz + ri * math.sin(s1)), (cu + ri * math.cos(s0), cz + ri * math.sin(s0))])


def strip(role, x, y, n, u0, u1, z0, z1, d):
    K.relief(role, x, y, *n, 0.0, d, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


# ------------------------------------------------------------------ materials: lioz limestone, carved work, tiles in three tones
M['jeStone'] = masonry('jeStone', '#e2d6bd', '#d2c5aa', scale=1.0 / (0.55 * S), vary='#dbcfb5')
M['jeStoneL'] = masonry('jeStoneL', '#ebe2cf', '#dcd2bd', scale=1.0 / (0.45 * S), vary='#e4dac6')
M['jeTrim'] = cavity(material('jeTrim', '#f1e9d9', 0.8, vary='#e6dcc8', vary_scale=1.0 / (0.8 * S)), 0.03, 0.6)
M['jeStatue'] = material('jeStatue', '#d9cfbb', 0.85, vary='#cfc4ae', vary_scale=1.0 / (0.3 * S))
M['jeShade'] = material('jeShade', '#7f7462', 0.95)
M['jeNiche'] = material('jeNiche', '#a0947f', 0.92)                     # the portal's niches: carved recesses, not openings
M['jeDark'] = material('jeDark', '#2b2826', 0.95)
M['jeGlass'] = material('jeGlass', '#38434a', 0.35)
M['jeDoor'] = boarded(material('jeDoor', '#5a3b22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
for k, (c, cv) in enumerate((('#b5643f', '#cb7d55'), ('#c98058', '#b0664a'), ('#a3583a', '#bb7050'))):
    M[f'jeTile{k}'] = banded(material(f'jeTile{k}', c, 0.75, vary=cv, vary_scale=1.0 / (2.2 * S), bump=0.25, bump_scale=1.0 / (0.12 * S)), 'Z',
                            0.314 / (0.24 * S), strength=0.3)
M['jeRidge'] = material('jeRidge', '#93502f', 0.8, vary='#86492b', vary_scale=1.0 / (0.6 * S))
M['jePave'] = masonry('jePave', '#ddd6c8', '#cdc5b4', scale=1.0 / (0.4 * S), vary='#d6cfbf')
M['jeRoad'] = material('jeRoad', '#5f6164', 0.9, vary='#57595c', vary_scale=1.0 / (2.0 * S))
M['jeGravel'] = material('jeGravel', '#d9cfb8', 0.92, vary='#cdc2a9', vary_scale=1.0 / (0.6 * S))
M['jeHedge'] = material('jeHedge', '#3a6230', 0.95, vary='#457038', vary_scale=1.0 / (0.7 * S), bump=0.6, bump_scale=1.0 / (0.18 * S))
M['jeIron'] = material('jeIron', '#2f3133', 0.5, metallic=0.6)
M['jeLamp'] = material('jeLamp', '#f3ecd2', 0.4)

# ------------------------------------------------------------------ the ground: lawns, the pavement and the street along the front, the garden's walks
land = Land(base=lambda x, y: 0.0, grass=('#5e8044', '#68894a'), earth='#5e8044', cut='#5a7b41')
land.build()
FB = 2.0                                                              # the south front's line
PAVE = [(-47.0, -1.5), (45.0, -1.5), (45.0, FB + 0.6), (-47.0, FB + 0.6)]
slab('pavement', M['jePave'], [PL.xy(*P2(*p)) for p in PAVE], G - 0.003, G + 0.05 * S, margin=0.03, ground=False)
ROAD = [(-36.0, -8.0), (36.0, -8.0), (47.0, -4.75), (36.0, -1.5), (-36.0, -1.5), (-47.0, -4.75)]   # tapering out short of the rim
slab('road', M['jeRoad'], [PL.xy(*P2(*p)) for p in ROAD], G - 0.003, G + 0.03 * S, margin=0.03, ground=False)
FC = -28.0                                                            # the fountain's centre on the garden's axis
PLAZA_R = 10.5
slab('plaza', M['jePave'], [PL.xy(*P2(PLAZA_R * math.cos(2 * math.pi * k / 48), FC + PLAZA_R * math.sin(2 * math.pi * k / 48))) for k in range(48)],
     G - 0.003, G + 0.04 * S, margin=0.03, ground=False)
WALKS = [[(-2.2, FC + 9.0), (2.2, FC + 9.0), (2.2, -8.0), (-2.2, -8.0)],
         [(-2.2, FC - 9.0), (2.2, FC - 9.0), (0.8, -44.5), (-0.8, -44.5)],
         [(-27.5, FC), (-25.0, FC - 1.6), (25.0, FC - 1.6), (27.5, FC), (25.0, FC + 1.6), (-25.0, FC + 1.6)]]
for k, w_ in enumerate(WALKS):
    slab(f'walk{k}', M['jeGravel'], [PL.xy(*P2(*p)) for p in w_], G - 0.003, G + (0.032 + 0.003 * k) * S, margin=0.03, ground=False)

# ------------------------------------------------------------------ the church of Santa Maria: the south wall, buttresses with pinnacles, the great windows
CA0, CA1, CB1, CH = 2.0, 38.0, 24.0, 22.0
K.solid('stone', rect(CA0, CA1, FB, CB1), -0.2, CH)
K.plinth('stoneL', rect(CA0, CA1, FB, CB1), h=1.0, out=0.25)
K.cornice('trim', rect(CA0, CA1, FB, CB1), CH, out=0.45, h=0.7)
K.parapet([P2(CA0 + 0.3, FB - 0.1), P2(CA1, FB - 0.1)], CH, h=1.2, spacing=0.85, role='trim')
hip('tile0', CA0, CA1, FB, CB1, CH + 0.05, 6.0, eave=-0.8)
for a in (CA0 + 0.8, 29.5, CA1 - 0.6):
    K.buttress(*P2(a, FB), *nf, 1.3, 1.7, CH - 0.4, steps=3, role='stoneL')
    mpinnacle(a, FB - 0.45, CH - 0.4, 7.0, 1.0)
for a, w in ((6.2, 3.2), (24.9, 4.0), (33.45, 3.8)):
    x, y = P2(a, FB)
    K.gothic_window(x, y, 7.2, w, 10.0, *nf, lights=3, frame='trim', glass='glass', depth=0.4)
    K.relief('trim', x, y, *nf, 0.0, 0.32, [(-0.55, 18.6), (0.55, 18.6), (0.0, 20.6)])
    strip('trim', x, y, nf, -w / 2 - 1.15, -w / 2 - 0.8, 6.6, 18.4, 0.3)
    strip('trim', x, y, nf, w / 2 + 0.8, w / 2 + 1.15, 6.6, 18.4, 0.3)

# the south portal: two shafts climbing to pinnacles, the carved field between, its tiers of niches with statues under canopies
PA0, PA1, PC = 9.0, 21.0, 15.0
PF = FB - 0.7                                                         # the field's face
for sa in (PA0 + 0.7, PA1 - 0.7):
    K.solid('stoneL', rect(sa - 0.7, sa + 0.7, FB - 1.4, FB), -0.2, 29.0)
    for z in (6.0, 12.0, 18.0, 24.0):
        K.band('trim', rect(sa - 0.7, sa + 0.7, FB - 1.4, FB), z - 0.2, z + 0.2, 0.15)
    mpinnacle(sa, FB - 0.7, 29.0, 7.0, 1.2)
K.solid('stoneL', rect(PA0 + 1.4, PA1 - 1.4, PF, FB), -0.2, 27.0)
K.cornice('trim', rect(PA0 + 1.4, PA1 - 1.4, PF, FB), 27.0, out=0.25, h=0.5)
px, py = P2(PC, PF)
K.portal(px, py, 0.0, 5.6, 6.6, *nf, orders=3, shape='round', frame='trim', inner='shade', door='door', step=0.22)
K.solid('trim', rect(PC - 0.35, PC + 0.35, PF - 0.45, PF), -0.2, 4.4)          # the trumeau and its statue between the twin doors
K.blob('statue', *P2(PC, PF - 0.3), 5.1, 0.45, 2.0)
K.spire(*P2(PC, PF - 0.3), 6.2, 0.5, 1.4, M['jeTrim'], sides=6, finial='none')
strip('trim', px, py, nf, -4.6, 4.6, 7.6, 8.0, 0.35)
TIERS = [(8.6, 5, 1.9, 1.15, 2.4), (12.35, 5, 1.9, 1.15, 2.4), (16.1, 3, 2.7, 1.4, 2.6), (20.05, 3, 2.7, 1.4, 2.6), (24.0, 1, 0.0, 1.6, 2.2)]
for z, n, gap, w, h in TIERS:
    strip('trim', px, py, nf, -4.6, 4.6, z - 0.5, z - 0.28, 0.32)
    us = [(i - (n - 1) / 2) * gap for i in range(n)]
    for u in us:
        a = PC + u
        x, y = P2(a, PF)
        K.opening('niche', x, y, z, w, h, *nf, 'pointed', 0.5)
        K.blob('statue', *P2(a, PF - 0.12), z + 0.95, w * 0.3, 2.3)
        strip('trim', x, y, nf, -w / 2 - 0.2, w / 2 + 0.2, z - 0.28, z, 0.36)
        strip('trim', x, y, nf, -w / 2 - 0.25, w / 2 + 0.25, z + h, z + h + 0.22, 0.42)
        K.spire(*P2(a, PF - 0.2), z + h + 0.22, w * 0.42, 0.6, M['jeTrim'], sides=6, finial='none')
    for u0, u1 in zip(us, us[1:]):                                    # colonnettes between the niches
        strip('trim', px, py, nf, (u0 + u1) / 2 - 0.13, (u0 + u1) / 2 + 0.13, z - 0.28, z + h + 0.9, 0.3)
mpinnacle(PC, PF + 0.1, 27.0, 9.0, 1.4)

# the chancel to the east, lower, under its own roof
K.solid('stone', rect(CA1, 44.0, 5.0, 21.0), -0.2, 20.5)
K.plinth('stoneL', rect(CA1, 44.0, 5.0, 21.0), h=1.0, out=0.25)
K.cornice('trim', rect(CA1, 44.0, 5.0, 21.0), 20.5, out=0.4, h=0.6)
hip('tile1', CA1, 44.0, 5.0, 21.0, 20.55, 3.2, eave=0.3)
K.gothic_window(*P2(41.0, 5.0), 6.5, 2.6, 8.6, *nf, lights=2, frame='trim', glass='glass', depth=0.4)
mpinnacle(43.6, 5.4, 20.5, 5.0, 0.9)

# ------------------------------------------------------------------ the bell tower at the church's west end: stages, belfry arches, balustrade, pinnacles, ribbed dome and lantern
TA0, TA1, TB0, TB1, TT = -8.0, 2.0, FB + 1.0, FB + 11.0, 26.0
K.solid('stone', rect(TA0, TA1, TB0, TB1), -0.2, TT)
K.plinth('stoneL', rect(TA0, TA1, TB0, TB1), h=1.1, out=0.25)
for z in (9.0, 16.5):
    K.string_course('trim', rect(TA0, TA1, TB0, TB1), z, out=0.3, h=0.4)
K.cornice('trim', rect(TA0, TA1, TB0, TB1), TT, out=0.5, h=0.8)
K.window(*P2(-3.0, TB0), 11.0, 1.6, 3.6, *nf, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for u in (-5.2, -0.8):
    K.window(*P2(u, TB0), 18.4, 2.2, 5.2, *nf, shape='round', frame='trim', glass='dark', sill=True, bars=False)
for b in (TB0 + 2.8, TB1 - 2.8):
    K.window(*P2(TA0, b), 18.4, 2.2, 5.2, *nw, shape='round', frame='trim', glass='dark', sill=True, bars=False)
K.parapet([P2(TA0, TB0), P2(TA1, TB0), P2(TA1, TB1), P2(TA0, TB1)], TT, closed=True, h=1.1, spacing=0.8, role='trim')
for a, b in ((TA0 + 0.5, TB0 + 0.5), (TA1 - 0.5, TB0 + 0.5), (TA0 + 0.5, TB1 - 0.5), (TA1 - 0.5, TB1 - 0.5)):
    mpinnacle(a, b, TT, 4.8, 0.9)
K.dome(*P2(-3.0, (TB0 + TB1) / 2), TT, 3.5, 5.2, M['jeStoneL'], ribs=8, rib_mat=M['jeTrim'], drum=3.2, drum_mat=M['jeStone'], cornice_mat=M['jeTrim'],
       drum_windows=4, frame='trim', glass='dark', lantern_mat=M['jeStoneL'], finial='ball', finial_mat=M['jeTrim'], name='towerDome')

# the chapter-house range between the tower, the church and the cloister
K.solid('stone', rect(-10.0, CA0, TB1, 26.0), -0.2, 13.5)
K.cornice('trim', rect(-10.0, CA0, TB1, 26.0), 13.5, out=0.35, h=0.5)
hip('tile2', -10.0, CA0, TB1, 26.0, 13.55, 3.2, eave=0.3)

# ------------------------------------------------------------------ the long monastery wing: two storeys of arched windows between little pinnacled buttresses
WA0, WA1, WB1, WH = -46.0, -8.0, FB + 12.0, 14.5
K.solid('stone', rect(WA0, WA1, FB, WB1), -0.2, WH)
K.plinth('stoneL', rect(WA0, WA1, FB, WB1), h=0.9, out=0.2)
K.string_course('trim', rect(WA0, WA1, FB, WB1), 7.2, out=0.2, h=0.35)
K.cornice('trim', rect(WA0, WA1, FB, WB1), WH, out=0.45, h=0.7)
K.parapet([P2(WA0, FB - 0.1), P2(WA1, FB - 0.1)], WH, h=1.0, spacing=0.8, role='trim')
hip('tile1', WA0, WA1, FB, WB1, WH + 0.05, 2.0, eave=-0.3)
PV0, PV1 = -38.0, -30.0                                               # the western pavilion
for a in (-42.0, -26.0, -22.0, -18.0, -14.0, -10.0):
    x, y = P2(a, FB)
    strip('stoneL', x, y, nf, -0.35, 0.35, -0.2, WH + 0.2, 0.5)
    mpinnacle(a, FB - 0.25, WH + 0.2, 3.4, 0.6, crockets=False)
for a in (-44.0, -40.0, -28.0, -24.0, -20.0, -16.0, -12.0):
    x, y = P2(a, FB)
    if a == -20.0:
        K.portal(x, y, 0.0, 2.4, 4.4, *nf, orders=2, shape='round', frame='trim', inner='shade', door='door', step=0.2)
    else:
        K.window(x, y, 1.6, 1.7, 3.4, *nf, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(x, y, 8.4, 1.7, 3.6, *nf, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for b in (FB + 3.5, FB + 8.5):
    K.window(*P2(WA0, b), 8.4, 1.6, 3.4, *nw, shape='round', frame='trim', glass='glass', sill=True, bars=False)

# the western pavilion's tower: three storeys, a balustrade, corner pinnacles, the pyramid spire
VB0, VB1, VH = FB - 1.5, FB + 8.0, 21.0
K.solid('stone', rect(PV0, PV1, VB0, VB1), -0.2, VH)
K.plinth('stoneL', rect(PV0, PV1, VB0, VB1), h=1.0, out=0.2)
for z in (7.6, 14.9):
    K.string_course('trim', rect(PV0, PV1, VB0, VB1), z, out=0.25, h=0.35)
K.cornice('trim', rect(PV0, PV1, VB0, VB1), VH, out=0.45, h=0.7)
for z, w, h in ((1.4, 2.0, 4.2), (8.4, 1.8, 3.8), (15.6, 1.6, 3.4)):
    K.window(*P2(-34.0, VB0), z, w, h, *nf, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.window(*P2(PV0, VB0 + 4.75), 15.6, 1.6, 3.4, *nw, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.parapet([P2(PV0, VB0), P2(PV1, VB0), P2(PV1, VB1), P2(PV0, VB1)], VH, closed=True, h=1.0, spacing=0.8, role='trim')
for a, b in ((PV0 + 0.45, VB0 + 0.45), (PV1 - 0.45, VB0 + 0.45), (PV0 + 0.45, VB1 - 0.45), (PV1 - 0.45, VB1 - 0.45)):
    mpinnacle(a, b, VH, 4.0, 0.8)
K.polygon_roof('tile2', rect(PV0 + 0.6, PV1 - 0.6, VB0 + 0.6, VB1 - 0.6), (*P2(-34.0, (VB0 + VB1) / 2), VH + 9.0), VH + 0.05)
K.spire(*P2(-34.0, (VB0 + VB1) / 2), VH + 8.8, 0.3, 1.6, M['jeTrim'], sides=6, finial='ball', finial_mat=M['jeTrim'])

# ------------------------------------------------------------------ the cloister behind the wing: two storeys of carved arches with tracery round its lawn
XA0, XA1, XB0, XB1, GD, XH = -34.0, -10.0, WB1, 36.0, 3.5, 12.5
K.cornice('trim', rect(XA0, XA1, XB0, XB1), XH, out=0.3, h=0.45)    # round the outside only, so no two mouldings overlap
GALS = [(XA0 + GD, XA1 - GD, XB1 - GD, XB1), (XA1 - GD, XA1, XB0, XB1), (XA0, XA0 + GD, XB0, XB1), (XA0 + GD, XA1 - GD, XB0, XB0 + GD)]
for k, g in enumerate(GALS):
    K.solid('stone', rect(*g), -0.2, XH)
    hip('tile2', *g, XH + 0.05 + 0.02 * k, 1.7, eave=-0.6)


def arcade(p0, p1, n, bays):
    """A cloister walk's court face from p0 to p1 (a, b), its normal n into the court: piers with pinnacles; below, great
    round arches with a colonnette, two sub-arches and an oculus of tracery; a string course; above, arches behind a balustrade."""
    nn = N2(*n)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    wb = L / bays
    pt = lambda t: P2(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
    for i in range(bays + 1):                                         # the piers
        x, y = pt(i / bays)
        strip('stoneL', x, y, nn, -0.4, 0.4, -0.2, XH + 0.1, 0.6)
        mpinnacle(*(p0[0] + (p1[0] - p0[0]) * i / bays + n[0] * 0.3, p0[1] + (p1[1] - p0[1]) * i / bays + n[1] * 0.3), XH + 0.1, 2.6, 0.55,
                  crockets=False)
    x, y = pt(0.5)
    strip('trim', x, y, nn, -L / 2, L / 2, 6.3, 6.75, 0.5)
    K.parapet([P2(p0[0] + n[0] * 0.45, p0[1] + n[1] * 0.45), P2(p1[0] + n[0] * 0.45, p1[1] + n[1] * 0.45)], 6.75, h=0.9, spacing=0.55, role='trim')
    for i in range(bays):
        x, y = pt((i + 0.5) / bays)
        w = wb - 1.2
        K.opening('trim', x, y, 0.3, w + 0.6, 5.9, *nn, 'round', 0.34)
        K.opening('shade', x, y, 0.5, w, 5.4, *nn, 'round', 0.5)
        cz = 0.5 + 5.4 - w / 2                                        # the arch's springing
        strip('trim', x, y, nn, -0.12, 0.12, 0.5, cz - 0.55, 0.42)
        arc_band(x, y, nn, -w / 4, cz - 0.55, w / 4 - 0.06, 0.0, math.pi, 0.16)
        arc_band(x, y, nn, w / 4, cz - 0.55, w / 4 - 0.06, 0.0, math.pi, 0.16)
        top_sub = cz - 0.55 + w / 4 + 0.02
        arc_band(x, y, nn, 0.0, (top_sub + 5.9) / 2, min(0.45, (5.9 - top_sub) / 2 - 0.15), 0.0, 2 * math.pi, 0.14, k=14)
        K.opening('trim', x, y, 7.1, w * 0.86 + 0.5, 4.3, *nn, 'round', 0.3)
        K.opening('shade', x, y, 7.3, w * 0.86, 3.9, *nn, 'round', 0.44)
        strip('trim', x, y, nn, -0.1, 0.1, 7.3, 9.6, 0.36)


arcade((XA0 + GD, XB1 - GD), (XA1 - GD, XB1 - GD), (0.0, -1.0), 4)
arcade((XA1 - GD, XB0 + GD), (XA1 - GD, XB1 - GD), (-1.0, 0.0), 3)
for b in (XB0 + 7.0, XB0 + 14.0, XB0 + 21.0):                         # the cloister's outer west wall
    K.window(*P2(XA0, b), 7.6, 1.3, 2.4, *nw, shape='round', frame='trim', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the Praça do Império: the great round fountain, clipped hedges and parterres
fx, fy = PL.xy(*P2(0.0, FC))
annulus('basinRim', M['jeTrim'], 7.7 * S, 7.0 * S, G - 0.002, G + 0.75 * S, segs=96, center=(fx, fy))
water_disc('basinWater', 7.05 * S, depth=0.012, center=(fx, fy))
lathe('fountain', M['jeTrim'], [(rr * S, zz * S) for rr, zz in ((2.6, 0.0), (2.6, 0.9), (1.1, 1.2), (0.75, 2.8), (2.4, 3.2), (2.5, 3.6), (0.55, 3.8),
                                                                 (0.42, 5.4), (1.3, 5.7), (1.35, 6.0), (0.32, 6.1), (0.26, 7.3), (0.55, 7.6), (0.0, 8.1))],
      PL.p(*P2(0.0, FC), 0.0), segs=40, smooth=True)
for k in range(10):                                                   # the plaza's low stone bench ring
    t = 2 * math.pi * (k + 0.5) / 10
    if min(abs(math.sin(t)), abs(math.cos(t))) < 0.3:
        continue
    bx, by = P2(9.3 * math.cos(t), FC + 9.3 * math.sin(t))
    K.turned_box('trim', bx, by, 2.4, 0.6, 0.0, 0.5, t + math.pi / 2 + TH)
QUADS = [(-24.0, -3.2, FC + 2.6, -11.0), (3.2, 24.0, FC + 2.6, -11.0), (-22.0, -3.2, -41.5, FC - 2.6), (3.2, 22.0, -41.5, FC - 2.6)]
HEDGE_W, HEDGE_H = 0.8, 0.95


def hedge_side(p, q):
    """A clipped hedge from p to q (a, b), broken where it would run into the plaza."""
    N = 48
    run = []
    for i in range(N + 1):
        t = i / N
        a, b = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        ok = math.hypot(a, b - FC) > PLAZA_R + 1.6
        if ok:
            run.append((a, b))
        if (not ok or i == N) and len(run) > 1:
            (a0, b0), (a1, b1) = run[0], run[-1]
            ln = math.hypot(a1 - a0, b1 - b0)
            K.turned_box('hedge', *P2((a0 + a1) / 2, (b0 + b1) / 2), ln, HEDGE_W, 0.0, HEDGE_H, math.atan2(b1 - b0, a1 - a0) + TH)
        if not ok:
            run = []


PARTERRES = []
for a0, a1, b0, b1 in QUADS:
    i = HEDGE_W / 2 + 0.3
    for p, q in (((a0 + i, b0 + i), (a1 - i, b0 + i)), ((a1 - i, b0 + i), (a1 - i, b1 - i)), ((a1 - i, b1 - i), (a0 + i, b1 - i)), ((a0 + i, b1 - i), (a0 + i, b0 + i))):
        hedge_side(p, q)
    ca, cb = (a0 + a1) / 2 + (2.0 if a0 > 0 else -2.0), (b0 + b1) / 2   # a round parterre in each lawn, its hedge ring round a flower bed
    PARTERRES.append((ca, cb))
    for k in range(14):
        t = 2 * math.pi * (k + 0.5) / 14
        if k in (3, 10):
            continue
        K.turned_box('hedge', *P2(ca + 3.4 * math.cos(t), cb + 3.4 * math.sin(t)), 2 * math.pi * 3.4 / 14 + 0.1, 0.7, 0.0, 0.75, t + math.pi / 2 + TH)
for k in range(28):                                                   # the hedge ring round the plaza, open at the four walks
    t = 2 * math.pi * (k + 0.5) / 28
    if min(abs(math.sin(t)), abs(math.cos(t))) < 0.22:
        continue
    K.turned_box('hedge', *P2((PLAZA_R + 0.8) * math.cos(t), FC + (PLAZA_R + 0.8) * math.sin(t)), 2 * math.pi * (PLAZA_R + 0.8) / 28 + 0.1, 0.8, 0.0, 0.85,
                 t + math.pi / 2 + TH)
for a in (-38.0, -22.0, -6.0, 26.0, 40.0):                            # lamps along the pavement
    K.lamp(*P2(a, -1.0), h=4.5, role='iron')

# ------------------------------------------------------------------ trees in grouped clumps, lawns with drifts, flower beds; visitors
CLUMPS = [(-36.0, -24.0, 4.5), (36.0, -25.0, 4.5), (24.0, 37.0, 5.0), (-2.0, 34.0, 3.5), (-40.0, 24.0, 3.2)]
for k, (ca, cb, gr) in enumerate(CLUMPS):
    cx, cy = PL.xy(*P2(ca, cb))
    wood(land, (cx, cy, gr * S), kind='broadleaf', size=0.08, density=3.0, cap=max(4, int(gr * 1.8)), seed=1520 + k, gaps=0.0, edge=0.1,
         colours=('#3f6b2e', '#4a7a35', '#365f29'))
BUILT = [(-47.5, 45.5, -8.5, FB + 0.6), (CA0, CA1, FB, CB1), (CA1, 44.0, 5.0, 21.0), (TA0, TA1, TB0, TB1), (-10.0, CA0, TB1, 26.0),
         (WA0, WA1, FB, WB1), (PV0, PV1, VB0, VB1), (XA0, XA0 + GD, XB0, XB1), (XA1 - GD, XA1, XB0, XB1), (XA0 + GD, XA1 - GD, XB1 - GD, XB1),
         (XA0 + GD, XA1 - GD, XB0, XB0 + GD), (-2.4, 2.4, -45.0, -8.0), (-27.5, 27.5, FC - 1.8, FC + 1.8)]


def clearance(a, b):
    """Metres from (a, b) to the nearest building, street, walk or hedge (below 0 inside one)."""
    best = math.hypot(a, b - FC) - PLAZA_R - 1.4
    for a0, a1, b0, b1 in BUILT:
        dx, dy = max(a0 - a, 0.0, a - a1), max(b0 - b, 0.0, b - b1)
        best = min(best, math.hypot(dx, dy) if dx > 0.0 or dy > 0.0 else -1.0)
    for a0, a1, b0, b1 in QUADS:
        if a0 - 0.5 < a < a1 + 0.5 and b0 - 0.5 < b < b1 + 0.5:
            best = min(best, min(a - a0, a1 - a, b - b0, b1 - b) - 1.3)
    for ca, cb in PARTERRES:
        best = min(best, abs(math.hypot(a - ca, b - cb) - 3.4) - 0.7)
    return best


def lawn_drifts(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.22, b * 0.22, 5.3))) + 0.08, clearance(a, b) - 0.5)


def flower_beds(x, y):
    a, b = plan(x / S, y / S)
    return max(2.6 - math.hypot(a - ca, b - cb) for ca, cb in PARTERRES)


grass_drifts(land, lawn_drifts, size=0.02, density=3.5, cap=1900, seed=1531, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, flower_beds, size=0.019, density=6.0, cap=260, seed=1532, colours=('#d8b23a', '#ece4d2', '#d9a0c0'))
grass_drifts(land, lawn_drifts, size=0.018, density=0.6, cap=120, seed=1533, colours=('#d8b23a', '#ece4d2', '#c9a0d0'))

SPOTS = []
for _ in range(6000):
    if len(SPOTS) >= 18:
        break
    a, b = rng.uniform(-44.0, 42.0), rng.uniform(-44.0, 1.4)
    on_pave = -1.2 < b < 1.4 and not (PV0 - 0.5 < a < PV1 + 0.5) and not (PA0 - 0.5 < a < PA1 + 0.5 and b > 0.3)
    on_plaza = 8.0 < math.hypot(a, b - FC) < 9.9 and min(abs(a), abs(b - FC)) > 2.0
    on_walk = (abs(a) < 1.6 and (-17.0 < b < -9.0 or -43.0 < b < -39.0)) or (abs(b - FC) < 1.2 and 12.0 < abs(a) < 24.0)
    if not (on_pave or on_plaza or on_walk):
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q_) < 2.8 for p, q_, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.05))
K.people(SPOTS, PL.people_scale(1.5), seed=1534)

roles = {'stone': M['jeStone'], 'stoneL': M['jeStoneL'], 'trim': M['jeTrim'], 'statue': M['jeStatue'], 'shade': M['jeShade'], 'niche': M['jeNiche'], 'dark': M['jeDark'],
         'glass': M['jeGlass'], 'door': M['jeDoor'], 'ridge': M['jeRidge'], 'hedge': M['jeHedge'], 'iron': M['jeIron'], 'lampGlass': M['jeLamp']}
roles.update({f'tile{k}': M[f'jeTile{k}'] for k in range(3)})
K.build(roles)
render('jeronimos')
