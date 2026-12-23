# The Augsburg Water Management System (Germany), shown by the water towers at the Rotes Tor, built to the
# HQ standard (hq.py, parts.py, scenery.py), laid out in metres (a across, b back into the town), seen from
# the corner over the canal: the Great Water Tower in red-ochre render with white quoins and cornices, its
# octagonal stages, gallery and onion cupola with lantern; the small water tower and the Kastenturm with its
# steep tiled roof, joined by the brick and plastered wings and the fountain master's house; the brick city
# wall to the Rotes Tor, its octagonal top and baroque onion cap; the Lech canal curving past in front, the
# grassed rampart with tree clumps, and a few gabled town houses at the left.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, meander_river
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(4311)
PL = Plan(1.494 / 36.4)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # corner-on: the towers' fronts and the gate face the camera
CT, SN = math.cos(TH), math.sin(TH)
OB = -4.0                                                             # the tower group brought forward on the tile


def P2(a, b):
    b = b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def octo(ca, cb, r):
    return [P2(ca + r * math.cos(math.pi / 8 + math.pi * k / 4), cb + r * math.sin(math.pi / 8 + math.pi * k / 4)) for k in range(8)]


P2t = lambda a, b: (P2(a, b)[0] * S, P2(a, b)[1] * S)
nf, nw = N2(0.0, -1.0), N2(-1.0, 0.0)

# ------------------------------------------------------------------ materials
M['auOchre'] = cavity(material('auOchre', '#c8704f', 0.88, vary='#bf6a4a', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['auYellow'] = cavity(material('auYellow', '#dcae5c', 0.88, vary='#d3a656', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['auPale'] = cavity(material('auPale', '#eadcb6', 0.88, vary='#e1d3ad', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['auPlaster'] = cavity(material('auPlaster', '#efe6d3', 0.88, vary='#e6ddc9', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['auWhite'] = cavity(material('auWhite', '#f3efe6', 0.85, vary='#ebe6db', vary_scale=1.0 / (2.5 * S)), 0.03, 0.6)
M['auBrick'] = masonry('auBrick', '#a4583d', '#b39985', scale=1.0 / (0.2 * S), vary='#9b523a')
M['auStone'] = masonry('auStone', '#b8b2a6', '#a49e92', scale=1.0 / (0.5 * S), vary='#b0aa9e')
M['auTile'] = material('auTile', '#a9553a', 0.85, vary='#9c4f36', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['auCopper'] = material('auCopper', '#5d8c7b', 0.6, vary='#548272', vary_scale=1.0 / (1.0 * S))
M['auSetts'] = masonry('auSetts', '#a9a194', '#8f877a', scale=1.0 / (0.25 * S), vary='#9e968a')
M['auDoor'] = boarded(material('auDoor', '#5a3b22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['auDark'] = material('auDark', '#2b2826', 0.95)
M['auGlass'] = material('auGlass', '#38434a', 0.35)
M['auIron'] = material('auIron', '#2f3133', 0.5, metallic=0.6)
M['auLamp'] = material('auLamp', '#f3ecd2', 0.4)
HOUSE_COLS = ('#e7cf8f', '#f0e4c8', '#e9b9a6', '#c9d6a6', '#d9c3a0', '#b9cfd9')
for k, c in enumerate(HOUSE_COLS):
    M[f'auH{k}'] = cavity(material(f'auH{k}', c, 0.88, vary=c, vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)

# ------------------------------------------------------------------ the ground: lawn, the grassed rampart, the Lech canal curving past in front
RA, RB = (-16.0, -6.0), (6.0, -9.0)                                 # the rampart's crest


def H(a, b):
    """The ground in metres: flat, with the old rampart's long grassed mound before the towers."""
    dx, dy = RB[0] - RA[0], RB[1] - RA[1]
    t = max(0.0, min(1.0, ((a - RA[0]) * dx + (b - RA[1]) * dy) / (dx * dx + dy * dy)))
    d = math.hypot(a - RA[0] - t * dx, b - RA[1] - t * dy)
    return 3.0 * math.exp(-d * d / 32.0)


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#5f8f3a', '#6a9a41'), earth='#5f8f3a', cut='#5a8a37')
riv = meander_river(land, [P2t(-52.0, -12.0), P2t(-32.0, -18.0), P2t(-14.0, -25.0), P2t(4.0, -23.0), P2t(20.0, -20.0), P2t(36.0, -16.0),
                           P2t(54.0, -16.0)], width=0.15, depth=0.03, level=-0.006, wiggle=0.25, seed=4314, bar='pebble', reeds=40, riffles=1,
                    colour='#4f8f88')
land.mats[riv.i_bank] = land.mats[0]                                  # grass down to the water's edge: no bare cut banks or bars
land.mats[riv.i_bar] = land.mats[0]
land.build()
FORE = [(19.0, -7.0), (33.0, -7.0), (34.0, 3.0), (18.0, 3.0)]        # the paved forecourt before the Rotes Tor
slab('forecourt', M['auSetts'], [PL.xy(*P2(*p)) for p in FORE], G - 0.004, G + 0.03 * S, margin=0.03, ground=False)
slab('lane', M['auSetts'], [PL.xy(*p) for p in rect(-22.0, 34.0, 12.0, 15.0)], G - 0.004, G + 0.036 * S, margin=0.03, ground=False)


def gable_roof(role, a0, a1, b0, b1, z, rise, along_a=True, eave=0.35):
    """A pitched roof over a rectangle, its ridge along a (or along b)."""
    if along_a:
        K.side_prism(role, *P2((a0 + a1) / 2, (b0 + b1) / 2), *N2(0.0, 1.0), a1 - a0 + 2 * eave,
                     [(-(b1 - b0) / 2 - eave, z), ((b1 - b0) / 2 + eave, z), (0.0, z + rise)])
    else:
        K.side_prism(role, *P2((a0 + a1) / 2, (b0 + b1) / 2), *N2(1.0, 0.0), b1 - b0 + 2 * eave,
                     [(-(a1 - a0) / 2 - eave, z), ((a1 - a0) / 2 + eave, z), (0.0, z + rise)])


def tower_face(role, a0, a1, b0, b1, z0, z1, levels, frame='white', shape='rect'):
    """White quoins at the corners and windows by level on the two faces the camera sees."""
    for (pa, pb), n, w in (((a0 + a1) / 2, b0), nf, a1 - a0), (((a0, (b0 + b1) / 2), nw, b1 - b0)):
        x, y = P2(pa, pb)
        for u in (-w / 2, w / 2 - 0.6):
            K.relief(role, x, y, *n, 0.0, 0.12, [(u, z0), (u + 0.6, z0), (u + 0.6, z1), (u, z1)])
        for z, ww, hh in levels:
            for u in ((-w / 4, w / 4) if w > 6.0 else (0.0,)):
                K.window(x - n[1] * u, y + n[0] * u, z, ww, hh, *n, shape=shape, frame=frame, glass='glass', sill=True, bars=False)


# ------------------------------------------------------------------ the Great Water Tower: square shaft, octagonal stages with a gallery, the onion cupola and lantern
GA0, GA1, GB0, GB1 = -8.0, 0.0, 4.0, 12.0
GC = ((GA0 + GA1) / 2, (GB0 + GB1) / 2)
K.solid('ochre', rect(GA0, GA1, GB0, GB1), -0.2, 21.0)
K.band('stone', rect(GA0, GA1, GB0, GB1), -0.1, 1.3, 0.15)
for z in (7.2, 14.2):
    K.string_course('white', rect(GA0, GA1, GB0, GB1), z, out=0.2, h=0.35)
K.cornice('white', rect(GA0, GA1, GB0, GB1), 20.5, out=0.45, h=0.55)
tower_face('white', GA0, GA1, GB0, GB1, 1.3, 20.5, ((3.0, 1.1, 1.9), (9.6, 1.1, 2.0), (16.4, 1.1, 2.0)))
K.portal(*P2(GC[0], GB0), 0.0, 1.8, 3.0, *nf, orders=1, shape='round', frame='white', inner='dark', door='door', step=0.2)
K.parapet([P2(GA0 + 0.3, GB0 + 0.3), P2(GA1 - 0.3, GB0 + 0.3), P2(GA1 - 0.3, GB1 - 0.3), P2(GA0 + 0.3, GB1 - 0.3)], 21.0, closed=True, h=1.0,
          spacing=0.55, role='white')
K.solid('ochre', octo(*GC, 3.6), 21.0, 28.0)
K.cornice('white', octo(*GC, 3.6), 27.5, out=0.35, h=0.45)
K.solid('ochre', octo(*GC, 2.9), 28.0, 31.4)
K.cornice('white', octo(*GC, 2.9), 31.0, out=0.3, h=0.4)
for k in range(8):
    t = math.pi / 4 + math.pi * k / 4
    for r, z, w_, h_ in ((3.6 * math.cos(math.pi / 8), 22.6, 1.1, 2.8), (2.9 * math.cos(math.pi / 8), 28.7, 0.8, 1.6)):
        K.window(*P2(GC[0] + r * math.cos(t), GC[1] + r * math.sin(t)), z, w_, h_, *N2(math.cos(t), math.sin(t)), shape='round', frame='white',
                 glass='glass', sill=False, bars=False)
gx, gy = P2(*GC)
lathe('greatOnion', M['auCopper'], [(0.0, 31.4 * S), (3.0 * S, 31.4 * S), (3.55 * S, 32.6 * S), (3.4 * S, 33.8 * S), (2.4 * S, 35.0 * S),
                                    (1.1 * S, 35.9 * S), (0.75 * S, 36.4 * S), (0.0, 36.4 * S)], PL.p(gx, gy, 0.0), segs=32)
K.solid('white', octo(*GC, 0.95), 36.3, 38.3)
for k in range(8):
    t = math.pi / 4 + math.pi * k / 4
    K.window(*P2(GC[0] + 0.88 * math.cos(t), GC[1] + 0.88 * math.sin(t)), 36.6, 0.4, 1.2, *N2(math.cos(t), math.sin(t)), shape='round',
             frame='white', glass='dark', sill=False, bars=False)
lathe('greatLantern', M['auCopper'], [(0.0, 38.3 * S), (1.1 * S, 38.3 * S), (1.2 * S, 38.9 * S), (0.8 * S, 39.6 * S), (0.3 * S, 40.2 * S),
                                      (0.12 * S, 40.6 * S), (0.0, 40.6 * S)], PL.p(gx, gy, 0.0), segs=24)
K.spire(gx, gy, 40.5, 0.08, 1.0, M['auCopper'], sides=6, finial='ball', finial_mat=M['auCopper'], name='greatFinial')

# ------------------------------------------------------------------ the small water tower: ochre shaft, octagonal top, onion cap
SA0, SA1, SB0, SB1 = 5.0, 10.0, 6.0, 11.0
SCc = ((SA0 + SA1) / 2, (SB0 + SB1) / 2)
K.solid('yellow', rect(SA0, SA1, SB0, SB1), -0.2, 15.0)
K.band('stone', rect(SA0, SA1, SB0, SB1), -0.1, 1.0, 0.12)
K.string_course('white', rect(SA0, SA1, SB0, SB1), 7.5, out=0.18, h=0.3)
K.cornice('white', rect(SA0, SA1, SB0, SB1), 14.6, out=0.35, h=0.4)
tower_face('white', SA0, SA1, SB0, SB1, 1.0, 14.6, ((3.4, 0.9, 1.6), (10.0, 0.9, 1.7)))
K.solid('yellow', octo(*SCc, 2.3), 15.0, 18.0)
K.cornice('white', octo(*SCc, 2.3), 17.6, out=0.25, h=0.35)
for k in range(8):
    t = math.pi / 4 + math.pi * k / 4
    K.window(*P2(SCc[0] + 2.1 * math.cos(t), SCc[1] + 2.1 * math.sin(t)), 15.6, 0.6, 1.3, *N2(math.cos(t), math.sin(t)), shape='round',
             frame='white', glass='glass', sill=False, bars=False)
sx, sy = P2(*SCc)
lathe('smallOnion', M['auCopper'], [(0.0, 18.0 * S), (2.3 * S, 18.0 * S), (2.6 * S, 18.9 * S), (2.2 * S, 19.9 * S), (1.0 * S, 20.8 * S),
                                    (0.35 * S, 21.4 * S), (0.0, 21.5 * S)], PL.p(sx, sy, 0.0), segs=32)
K.spire(sx, sy, 21.4, 0.07, 0.9, M['auCopper'], sides=6, finial='ball', finial_mat=M['auCopper'], name='smallFinial')

# ------------------------------------------------------------------ the Kastenturm: pale shaft, the tank storey's round windows, the steep tiled pyramid and its lantern
KA0, KA1, KB0, KB1 = -19.0, -13.0, 5.0, 11.0
KC = ((KA0 + KA1) / 2, (KB0 + KB1) / 2)
K.solid('pale', rect(KA0, KA1, KB0, KB1), -0.2, 20.0)
K.band('stone', rect(KA0, KA1, KB0, KB1), -0.1, 1.0, 0.12)
K.string_course('white', rect(KA0, KA1, KB0, KB1), 15.0, out=0.2, h=0.35)
K.cornice('white', rect(KA0, KA1, KB0, KB1), 19.6, out=0.4, h=0.45)
tower_face('white', KA0, KA1, KB0, KB1, 1.0, 19.6, ((3.4, 0.9, 1.7), (9.4, 0.9, 1.8)))
for (pa, pb), n in (((KC[0], KB0), nf), ((KA0, KC[1]), nw)):
    K.window(*P2(pa, pb), 16.0, 2.0, 2.4, *n, shape='round', frame='white', glass='glass', sill=False, bars=False)
kx, ky = P2(*KC)
K.polygon_roof('tile', rect(KA0 - 0.5, KA1 + 0.5, KB0 - 0.5, KB1 + 0.5), (kx, ky, 26.0), 20.0)
K.solid('white', octo(*KC, 0.8), 25.0, 26.8)
lathe('kastenCap', M['auCopper'], [(0.0, 26.8 * S), (0.95 * S, 26.8 * S), (0.85 * S, 27.4 * S), (0.3 * S, 28.0 * S), (0.0, 28.1 * S)],
      PL.p(kx, ky, 0.0), segs=24)
K.blob('copper', kx, ky, 28.3, 0.18)

# ------------------------------------------------------------------ the wings between the towers and the fountain master's house behind
K.solid('brick', rect(-13.0, -8.0, 5.5, 11.5), -0.2, 10.0)          # the brick wing
K.string_course('white', rect(-13.0, -8.0, 5.5, 11.5), 9.6, out=0.25, h=0.35)
gable_roof('tile', -13.0, -8.0, 5.5, 11.5, 10.0, 3.4)
for u in (-11.8, -9.2):
    for z in (2.0, 6.0):
        K.window(*P2(u, 5.5), z, 0.9, 1.6, *nf, shape='round', frame='white', glass='glass', sill=True, bars=False)
K.solid('plaster', rect(0.0, 5.0, 6.5, 11.5), -0.2, 9.0)             # the plastered wing
K.band('brick', rect(0.0, 5.0, 6.5, 11.5), -0.1, 3.0, 0.05)
K.cornice('white', rect(0.0, 5.0, 6.5, 11.5), 8.6, out=0.25, h=0.35)
gable_roof('tile', 0.0, 5.0, 6.5, 11.5, 9.0, 3.2)
for u in (1.3, 3.7):
    K.window(*P2(u, 6.5), 4.4, 0.9, 1.6, *nf, shape='rect', frame='white', glass='glass', sill=True, bars=False)
K.portal(*P2(2.5, 6.5), 0.0, 1.5, 2.5, *nf, orders=1, shape='round', frame='white', inner='dark', door='door', step=0.15)
K.solid('plaster', rect(-13.0, 5.0, 11.5, 20.0), -0.2, 10.0)        # the fountain master's house
K.band('brick', rect(-13.0, 5.0, 11.5, 20.0), -0.1, 3.4, 0.05)
K.cornice('white', rect(-13.0, 5.0, 11.5, 20.0), 9.6, out=0.3, h=0.4)
gable_roof('tile', -13.0, 5.0, 11.5, 20.0, 10.0, 5.0)

# ------------------------------------------------------------------ the brick city wall to the Rotes Tor, and the gate tower: square body, octagonal top, baroque onion cap
K.solid('brick', rect(10.0, 22.0, 6.5, 8.5), -0.2, 7.5)
K.solid('tile', rect(9.8, 22.0, 6.3, 8.7), 7.5, 7.8)
RA0, RA1, RB0, RB1 = 22.0, 30.0, 2.0, 11.0
RC = ((RA0 + RA1) / 2, (RB0 + RB1) / 2)
K.solid('ochre', rect(RA0, RA1, RB0, RB1), -0.2, 22.0)
K.band('stone', rect(RA0, RA1, RB0, RB1), -0.1, 1.2, 0.15)
for z in (8.4, 15.4):
    K.string_course('white', rect(RA0, RA1, RB0, RB1), z, out=0.22, h=0.4)
K.cornice('white', rect(RA0, RA1, RB0, RB1), 21.5, out=0.5, h=0.55)
rx, ry = P2(RC[0], RB0)
for u in (-3.4, -1.9, 1.9, 3.4):                                      # the painted pilasters round the gate
    K.relief('white', rx, ry, *nf, 0.0, 0.18, [(u - 0.3, 1.2), (u + 0.3, 1.2), (u + 0.3, 8.4), (u - 0.3, 8.4)])
K.portal(rx, ry, 0.0, 3.6, 5.6, *nf, orders=2, shape='round', frame='white', inner='dark', door='dark', step=0.25)
K.relief('white', rx, ry, *nf, 0.0, 0.2, [(-1.4, 9.4), (1.4, 9.4), (1.4, 12.4), (0.0, 13.4), (-1.4, 12.4)])
tower_face('white', RA0, RA1, RB0, RB1, 1.2, 21.5, ((17.2, 1.0, 2.2),), shape='round')
for (pa, pb), n in (((RA0, RC[1]), nw),):
    for z in (3.0, 10.4):
        K.window(*P2(pa, pb), z, 1.0, 2.0, *n, shape='round', frame='white', glass='glass', sill=True, bars=False)
K.solid('ochre', octo(*RC, 3.7), 22.0, 28.0)
K.cornice('white', octo(*RC, 3.7), 27.5, out=0.4, h=0.5)
for k in range(8):
    t = math.pi / 4 + math.pi * k / 4
    K.window(*P2(RC[0] + 3.45 * math.cos(t), RC[1] + 3.45 * math.sin(t)), 23.2, 1.0, 2.6, *N2(math.cos(t), math.sin(t)), shape='round',
             frame='white', glass='glass', sill=False, bars=False)
rcx, rcy = P2(*RC)
lathe('gateOnion', M['auCopper'], [(0.0, 28.0 * S), (3.7 * S, 28.0 * S), (3.4 * S, 28.8 * S), (2.2 * S, 29.4 * S), (2.7 * S, 30.6 * S),
                                   (2.2 * S, 31.8 * S), (0.9 * S, 32.7 * S), (0.6 * S, 33.1 * S), (0.0, 33.1 * S)], PL.p(rcx, rcy, 0.0), segs=32)
K.solid('white', octo(*RC, 0.75), 33.0, 34.6)
lathe('gateLantern', M['auCopper'], [(0.0, 34.6 * S), (0.9 * S, 34.6 * S), (0.95 * S, 35.1 * S), (0.5 * S, 35.8 * S), (0.1 * S, 36.3 * S),
                                     (0.0, 36.3 * S)], PL.p(rcx, rcy, 0.0), segs=24)
K.spire(rcx, rcy, 36.2, 0.07, 0.9, M['auCopper'], sides=6, finial='ball', finial_mat=M['auCopper'], name='gateFinial')

# ------------------------------------------------------------------ a few gabled town houses at the left, fronts to the camera
LIM = 33.5
HOUSES = []


def town_house(a0, a1, b0, d, r_):
    """A plastered town house, its steep tiled gable to the street, windows by floor and one in the gable."""
    b1 = b0 + d
    HOUSES.append((a0, a1, b0, b1))
    role = f'h{r_.randrange(len(HOUSE_COLS))}'
    floors = r_.choice((2, 3, 3))
    h = 0.6 + 3.1 * floors
    w = a1 - a0
    rise = w * 0.8
    K.solid(role, rect(a0, a1, b0, b1), -0.2, h)
    K.band('stone', rect(a0, a1, b0, b1), -0.1, 0.6, 0.06)
    K.side_prism('tile', *P2((a0 + a1) / 2, (b0 + b1) / 2), *N2(1.0, 0.0), d + 0.2, [(-w / 2 - 0.3, h - 0.05), (w / 2 + 0.3, h - 0.05), (0.0, h + rise)])
    fx, fy = P2((a0 + a1) / 2, b0)
    K.relief(role, fx, fy, *nf, 0.0, 0.14, [(-w / 2 + 0.25, h), (w / 2 - 0.25, h), (0.0, h + rise - 0.35)])
    count = max(2, int(w / 2.0))
    for f in range(floors):
        for k in range(count):
            u = -w / 2 + w * (k + 0.5) / count
            if f == 0 and k == count // 2:
                K.window(fx - nf[1] * u, fy + nf[0] * u, 0.0, 1.2, 2.4, *nf, shape='round', frame='white', glass='door', sill=False, bars=False)
            else:
                K.window(fx - nf[1] * u, fy + nf[0] * u, 1.0 + 3.1 * f, 0.9, 1.6, *nf, shape='rect', frame='white', glass='glass', sill=True,
                         bars=False)
    K.window(fx, fy, h + rise * 0.3, 0.7, 1.1, *nf, shape='rect', frame='white', glass='glass', sill=False, bars=False)


r_ = random.Random(4313)
for a_from, a_to, b in ((-40.0, -22.0, -2.0), (-40.0, -22.0, 12.0), (-38.0, -22.0, 26.0)):
    s = a_from
    while s < a_to - 3.0:
        w = min(r_.uniform(5.0, 6.8), a_to - s)
        d = 9.0
        while d >= 6.0 and max(math.hypot(qa, qb + OB) for qa in (s, s + w) for qb in (b, b + d)) > LIM:
            d -= 0.5
        if d >= 6.0:
            town_house(s, s + w, b, d, r_)
        s += w
slab('houseLanes', M['auSetts'], [PL.xy(*p) for p in rect(-44.0, -20.0, 7.5, 12.0)], G - 0.004, G + 0.042 * S, margin=0.03, ground=False)
slab('houseLanes2', M['auSetts'], [PL.xy(*p) for p in rect(-44.0, -20.0, 21.5, 26.0)], G - 0.004, G + 0.048 * S, margin=0.03, ground=False)

# ------------------------------------------------------------------ the rampart's lawns: grouped tree clumps, drift patches; lamps; people
BUILT = HOUSES + [(KA0, KA1, KB0, KB1), (-13.0, 5.0, 5.0, 20.0), (GA0, GA1, GB0, GB1), (SA0, SA1, SB0, SB1), (9.8, 22.0, 6.3, 8.7),
                  (RA0, RA1, RB0, RB1), (19.0, 34.0, -7.0, 3.0), (-22.0, 34.0, 12.0, 15.0), (-44.0, -20.0, 7.5, 12.0), (-44.0, -20.0, 21.5, 26.0)]


def lawn_d(a, b):
    """How far a spot is from the buildings and the paving (metres; negative on them)."""
    return min(max(a0 - a, a - a1, b0 - b, b - b1) for a0, a1, b0, b1 in BUILT)


CLUMPS = [(20.0, -13.0, 3.0), (26.0, 20.0, 3.0), (-6.0, -16.0, 3.0), (-29.0, -10.0, 2.8)]
for k, (ga, gb, gr) in enumerate(CLUMPS):
    cx, cy = PL.xy(*P2(ga, gb))
    wood(land, (cx, cy, gr * S), kind='broadleaf', size=0.07, density=3.0, cap=max(3, int(gr * 1.6)), seed=4320 + k, gaps=0.0, edge=0.1,
         colours=('#3f7a35', '#4b8a3c', '#376d30'))


def drift_patches(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.35, b * 0.35, 7.1))) + 0.04, (lawn_d(a, b) - 0.6) / 2.0)


grass_drifts(land, drift_patches, size=0.022, density=4.0, cap=1400, seed=4331, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, drift_patches, size=0.02, density=0.9, cap=130, seed=4332, colours=('#d8b23a', '#ece4d2', '#c75d7a'))
for a, b in ((20.0, -6.0), (32.0, -6.0)):
    K.lamp(*P2(a, b), h=4.0, role='iron')
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 12:
        break
    a, b = rng.uniform(-22.0, 34.0), rng.uniform(-7.0, 15.0)
    on_fore = 19.5 < a < 33.0 and -6.5 < b < 1.5
    on_lane = 12.3 < b < 14.7
    if not (on_fore or on_lane) or any(a0 - 0.6 < a < a1 + 0.6 and b0 - 0.6 < b < b1 + 0.6 for a0, a1, b0, b1 in BUILT[len(HOUSES):len(HOUSES) + 6]):
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q_) < 2.6 for p, q_, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.04))
K.people(SPOTS, PL.people_scale(1.5), seed=4333)

roles = {'ochre': M['auOchre'], 'yellow': M['auYellow'], 'pale': M['auPale'], 'plaster': M['auPlaster'], 'white': M['auWhite'], 'trim': M['auWhite'],
         'brick': M['auBrick'], 'stone': M['auStone'], 'tile': M['auTile'], 'copper': M['auCopper'], 'door': M['auDoor'], 'dark': M['auDark'],
         'glass': M['auGlass'], 'iron': M['auIron'], 'lampGlass': M['auLamp']}
roles.update({f'h{k}': M[f'auH{k}'] for k in range(len(HOUSE_COLS))})
K.build(roles)
render('augsburg-water-management-system')
