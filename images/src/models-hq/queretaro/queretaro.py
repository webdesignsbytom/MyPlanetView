# Querétaro, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the aqueduct (1726-38)
# striding across the valley on its tall slender arches of pink cantera stone, its piers with their impost
# mouldings, the deck and the channel's parapets on top, coming out of the Sangremal hill on the left and
# going back into the rising ground on the right; on the hill the church and convent of the Santa Cruz: its
# stone front with carved portal, pilasters, choir window and curved crest, the bell tower with its belfry,
# bells and cupola, the yellow-tiled dome on its windowed drum, the convent's arcade, the atrium with its
# cross; the street under an arch, jacaranda and laurel groups, colonial houses, people.
# Run: blender -b --factory-startup -P queretaro.py -- out.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1726)
PL = Plan(0.026, origin=(0.0, 0.0))
S = PL.S
REACH_M = PL.reach
M['qtStone'] = cavity(material('qtStone', '#d1a287', 0.9, vary='#c4967c', vary_scale=10, bump=0.35, bump_scale=170), 0.05, 0.45)
M['qtTrim'] = cavity(material('qtTrim', '#e0bba0', 0.88, vary='#d5b095', vary_scale=10, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtChurch'] = cavity(material('qtChurch', '#d8ad86', 0.9, vary='#cda27c', vary_scale=12, bump=0.3, bump_scale=170), 0.04, 0.5)
M['qtCream'] = cavity(material('qtCream', '#eed8b8', 0.86, vary='#e4cdac', vary_scale=12, bump=0.2, bump_scale=170), 0.04, 0.5)
M['qtDome'] = cavity(material('qtDome', '#e6bf4e', 0.45, vary='#dab345', vary_scale=14, coat=0.3), 0.03, 0.5)
M['qtRoof'] = material('qtRoof', '#c4aa8c', 0.92, vary='#b99f81', vary_scale=20, bump=0.2, bump_scale=200)
M['qtHouse'] = cavity(material('qtHouse', '#e6c9a0', 0.9, vary='#dcbe95', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtHouse2'] = cavity(material('qtHouse2', '#d79a6f', 0.9, vary='#cd9066', vary_scale=12, bump=0.25, bump_scale=170), 0.04, 0.5)
M['qtDark'] = material('qtDark', '#2b241e', 0.95)
M['qtDoor'] = material('qtDoor', '#5a3a22', 0.7)
M['qtShade'] = material('qtShade', '#8a6a55', 0.9)
M['qtBronze'] = material('qtBronze', '#5c4a2c', 0.45, metallic=0.6)
M['qtRoad'] = material('qtRoad', '#8e8a82', 0.92, vary='#86827a', vary_scale=60, bump=0.2, bump_scale=800)
M['qtPave'] = material('qtPave', '#cdb89c', 0.95, vary='#c2ad91', vary_scale=60, bump=0.25, bump_scale=700)
M['qtMark'] = material('qtMark', '#e2ddd2', 0.85)

YA, T = 6.0, 2.0                                      # the aqueduct's line and its thickness
ZC = 20.0                                             # the channel's top
ZD = ZC - 1.2                                         # the deck's underside
BAY, PW = 11.0, 1.8                                   # pier spacing and a pier's width: slim, tall arches
PIERS = [-26.0 + BAY * k for k in range(7)]           # -26 ... 40
SPAN = BAY - PW
ZS = ZD - SPAN / 2                                    # the arches' springing
DX0, DX1 = -29.0, 45.0                                # the deck's ends, buried in the hills
HH = 21.0                                             # the hills' height
RX = (PIERS[2] + PIERS[3]) / 2                        # the street, under the middle arch


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def rim_blend(xm, ym):
    return sst(REACH_M - 8.0, REACH_M - 1.5, math.hypot(xm - PL.ox, ym - PL.oy))


def ground_m(xm, ym):
    hill = HH * (sst(-8.0, -26.0, xm) + sst(22.0, 44.0, xm))
    rough = sst(4.5, 7.5, abs(xm - RX))               # the street's strip lies dead flat
    return hill * (1.0 - 0.6 * rim_blend(xm, ym)) + 0.12 * rough * mnoise.noise(Vector((xm * 0.08, ym * 0.08, 0.4)))


# ------------------------------------------------------------------ the ground: hills, the valley, the street, the atrium
CHX0, CHX1, CHY0, CHY1 = -42.0, -31.0, -16.0, 8.0    # the Santa Cruz's nave
TWX0, TWX1 = -47.0, -42.0                             # its tower


class Valley(Land):
    def pick(self, z, nzv, x, y):
        xm, ym = to_m(x, y)
        if math.hypot(x, y) < RIM_IN:
            if abs(xm - RX) < 3.5:
                return IROAD
            if TWX0 - 2.0 < xm < -24.0 and CHY0 - 8.0 < ym < CHY0 + 0.5:
                return IPAVE
        return Land.pick(self, z, nzv, x, y)


land = Valley(base=lambda x, y: ground_m(*to_m(x, y)) * S, grass=('#7f9547', '#8fa253'), earth='#93805e')
IROAD = land.mat(M['qtRoad'])
IPAVE = land.mat(M['qtPave'])
land.build()
K = Kit(PL)


def hz(xm, ym):
    return land.z(*PL.xy(xm, ym)) / S


def low(x0, y0, x1, y1):
    return min(hz(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1))


def half_round(span, zs, n=14):
    return [(-span / 2 * math.cos(math.pi * k / n), zs + span / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]


# ------------------------------------------------------------------ the aqueduct: piers, arches, deck, parapets
for x in PIERS:
    z0 = low(x - PW / 2 - 0.3, YA - T / 2 - 0.3, x + PW / 2 + 0.3, YA + T / 2 + 0.3) - 0.6
    if z0 > ZS - 0.5:
        continue
    K.box('stone', x - PW / 2, YA - T / 2, x + PW / 2, YA + T / 2, z0, ZS)
    K.box('trim', x - PW / 2 - 0.15, YA - T / 2 - 0.15, x + PW / 2 + 0.15, YA + T / 2 + 0.15, ZS - 0.45, ZS)
    K.box('stone', x - PW / 2 - 0.25, YA - T / 2 - 0.25, x + PW / 2 + 0.25, YA + T / 2 + 0.25, z0, z0 + 1.4)
for a, b in zip(PIERS, PIERS[1:]):
    K.relief('stone', (a + b) / 2, YA + T / 2, 0.0, -1.0, 0.0, T, half_round(SPAN + 0.02, ZS) + [(SPAN / 2 + 0.01, ZD), (-SPAN / 2 - 0.01, ZD)])
K.box('stone', DX0, YA - T / 2, DX1, YA + T / 2, ZD, ZC)
K.box('trim', DX0, YA - T / 2 - 0.2, DX1, YA + T / 2 + 0.2, ZD - 0.1, ZD + 0.35)
K.box('trim', DX0, YA - T / 2, DX1, YA - T / 2 + 0.35, ZC, ZC + 0.6)
K.box('trim', DX0, YA + T / 2 - 0.35, DX1, YA + T / 2, ZC, ZC + 0.6)
render('queretaro')
