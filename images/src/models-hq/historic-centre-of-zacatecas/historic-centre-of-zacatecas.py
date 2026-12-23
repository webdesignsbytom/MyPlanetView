# The Historic Centre of Zacatecas (Mexico), shown by its cathedral of pink cantera, built to the HQ
# standard (hq.py, parts.py, scenery.py), laid out in metres in a frame turned so the camera looks at the
# cathedral's west front and its north side from the corner (a across, north -a; b along the nave, east
# +b). The cathedral: the carved front in three tiers between its two bell towers, the curving crest, the
# nave and transepts under white vaults, the great dome on its drum over the crossing, the carved north
# portal; the Plaza de Armas on its north side with its planted beds, lamps and people, the Government
# Palace across it, the painted two-storey houses down the street on the south side, the avenue in front
# with its trees, streets of setts everywhere.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(3711)
PL = Plan(1.494 / 48.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # corner-on: the west front and the north side
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = 1.0, -5.0                                                    # the cathedral and its plaza centred on the tile


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def arc(half, z0, rise, n=10):
    """A barrel vault's section: (d, z) from one side to the other."""
    return [(-half * math.cos(math.pi * k / n), z0 + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]


def offset(poly, d):
    """A convex outline (anticlockwise) pushed out by d metres."""
    n = len(poly)
    nrm = []
    for i in range(n):
        (a0, b0), (a1, b1) = poly[i], poly[(i + 1) % n]
        L = math.hypot(a1 - a0, b1 - b0)
        nrm.append(((b1 - b0) / L, -(a1 - a0) / L))
    out = []
    for i in range(n):
        (na0, nb0), (na1, nb1) = nrm[i - 1], nrm[i]
        k = d / (1.0 + na0 * na1 + nb0 * nb1)
        out.append((poly[i][0] + k * (na0 + na1), poly[i][1] + k * (nb0 + nb1)))
    return out


def ccw(poly):
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    return poly if area > 0 else poly[::-1]


# ------------------------------------------------------------------ materials
M['zaPink'] = masonry('zaPink', '#c9947c', '#bb8770', scale=1.0 / (0.45 * S), vary='#c48e76')
M['zaCarve'] = cavity(material('zaCarve', '#b98069', 0.85, vary='#ae775f', vary_scale=1.0 / (0.4 * S), bump=0.5, bump_scale=1.0 / (0.15 * S)), 0.04, 0.5)
M['zaTrim'] = material('zaTrim', '#dcae97', 0.8)
M['zaLime'] = material('zaLime', '#ece6dc', 0.8, vary='#e2dbcf', vary_scale=1.0 / (2.0 * S))
M['zaBrick'] = material('zaBrick', '#b07656', 0.9, vary='#a46c4f', vary_scale=1.0 / (0.9 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['zaPlaza'] = masonry('zaPlaza', '#cbb7a8', '#b7a293', scale=1.0 / (0.7 * S), vary='#c2ad9d')
M['zaStreet'] = masonry('zaStreet', '#a39789', '#877b6f', scale=1.0 / (0.24 * S), vary='#8f8477')
M['zaDoor'] = boarded(material('zaDoor', '#5a3b22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['zaDark'] = material('zaDark', '#2b2826', 0.95)
M['zaGlass'] = material('zaGlass', '#38434a', 0.35)
M['zaIron'] = material('zaIron', '#2f3133', 0.5, metallic=0.6)
M['zaLamp'] = material('zaLamp', '#f3ecd2', 0.4)
M['zaBed'] = material('zaBed', '#4f7f34', 0.92, vary='#5a8a3a', vary_scale=1.0 / (1.0 * S))
for k, c in enumerate(('#d9a85b', '#e7c86a', '#6f9cc0', '#d99aa6', '#efe9dc', '#cf8a5c')):           # the houses' paint
    M[f'zaH{k}'] = cavity(material(f'zaH{k}', c, 0.88, vary=c, vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)

# ------------------------------------------------------------------ the ground: streets of setts, the plaza, the cathedral's raised forecourt
land = Land(base=lambda x, y: 0.0, grass=('#4f7f34', '#5a8a3a'), earth='#4f7f34', cut='#4b7832')   # the gardens beyond the streets
land.build()
STREETS = [(-80.0, 80.0, -32.5, -24.9),                               # the avenue before the front
           (24.0, 29.0, -32.5, 80.0), (-8.0, 29.0, 42.0, 46.0),            # down the south side, behind the apse
           (-8.0, 1.0, -24.9, 46.0), (-41.0, 1.0, 14.0, 18.0),             # between the plaza and the cathedral, before the palace
           (-41.0, -34.0, -32.5, 31.0), (-41.0, -8.0, 27.0, 31.0)]         # down the plaza's west side, behind the palace
for k, (a0, a1, b0, b1) in enumerate(STREETS):
    slab(f'street{k}', M['zaStreet'], [PL.xy(*p) for p in rect(a0, a1, b0, b1)], G - 0.004, G + (0.025 + 0.012 * k) * S, margin=0.03, ground=False)   # never level with another
PA0, PA1, PB0, PB1 = -34.0, -8.0, -22.0, 14.0                         # the Plaza de Armas
slab('plaza', M['zaPlaza'], [PL.xy(*p) for p in rect(PA0, PA1, PB0, PB1)], G - 0.003, G + 0.15 * S, margin=0.03, ground=False)
K.band('trim', rect(PA0, PA1, PB0, PB1), 0.0, 0.2, 0.4)
K.solid('plaza', rect(-7.0, 25.0, -25.0, -20.0), -0.2, 0.45)          # the forecourt before the front, its step
K.solid('plaza', rect(-7.4, 25.4, -25.6, -24.9), -0.2, 0.22)

# ------------------------------------------------------------------ the cathedral: nave, transepts and apse in pink stone, white vaults, the dome
NA0, NA1, NB0, NB1, WH = 1.0, 17.0, -20.0, 38.0, 18.0
XA0, XA1, XB0, XB1 = -5.0, 23.0, 16.0, 26.0                          # the transepts
FA = (NA0 + NA1) / 2
BODY = [(NA0, NB0), (NA1, NB0), (NA1, XB0), (XA1, XB0), (XA1, XB1), (NA1, XB1), (NA1, NB1), (14.0, 42.0), (4.0, 42.0), (NA0, NB1),
        (NA0, XB1), (XA0, XB1), (XA0, XB0), (NA0, XB0)]
OUTL = [P2(*p) for p in BODY]
K.solid('pink', OUTL, -0.2, WH)
K.band('pink', OUTL, -0.1, 1.0, 0.15)
K.cornice('trim', OUTL, WH - 0.6, out=0.4, h=0.6)
K.solid('lime', rect(NA0 + 0.5, NA1 - 0.5, NB0 + 0.5, NB1 - 0.3), WH, WH + 0.1)
K.solid('lime', rect(XA0 + 0.5, XA1 - 0.5, XB0 + 0.5, XB1 - 0.5), WH, WH + 0.1)
K.side_prism('lime', *P2(FA, (NB0 + 0.5 + NB1 - 0.5) / 2), *N2(1.0, 0.0), NB1 - NB0 - 1.0, arc(7.4, WH + 0.05, 2.4))
K.side_prism('lime', *P2((XA0 + XA1) / 2, (XB0 + XB1) / 2), *N2(0.0, 1.0), XA1 - XA0 - 1.0, arc((XB1 - XB0) / 2 - 0.6, WH + 0.05, 2.2))
for b in (-12.0, -5.0, 2.0, 9.0, 31.0):
    K.side_prism('trim', *P2(FA, b), *N2(1.0, 0.0), 0.45, arc(7.5, WH + 0.05, 2.55))
K.parapet([P2(NA0 + 0.3, -13.0), P2(NA0 + 0.3, XB0 - 0.3)], WH, h=0.9, spacing=0.6, role='trim')
K.parapet([P2(NA0 + 0.3, XB1 + 0.3), P2(NA0 + 0.3, NB1 - 0.3)], WH, h=0.9, spacing=0.6, role='trim')
for b in (-13.0, -6.5, 0.0, 6.5, 13.0, 29.0, NB1 - 0.4):                  # pilasters down the north side, pinnacles over them
    K.relief('trim', *P2(NA0, b), *N2(-1.0, 0.0), 0.0, 0.35, [(-0.4, 0.0), (0.4, 0.0), (0.4, WH - 0.6), (-0.4, WH - 0.6)])
    K.turned_box('trim', *P2(NA0 - 0.1, b), 0.6, 0.6, WH, WH + 1.2, TH)
    K.blob('trim', *P2(NA0 - 0.1, b), WH + 1.45, 0.3)
nn = N2(-1.0, 0.0)
for b in (-9.75, -3.25, 3.25, 9.75, 33.5):
    K.window(*P2(NA0, b), 10.5, 1.5, 3.0, *nn, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.dome(*P2(FA, (XB0 + XB1) / 2), WH, 5.4, 5.2, M['zaLime'], ribs=8, rib_mat=M['zaTrim'], drum=4.6, drum_mat=M['zaPink'], cornice_mat=M['zaTrim'],
       drum_windows=8, lantern_mat=M['zaPink'], finial='cross', finial_mat=M['zaIron'], name='crossingDome')

# the carved west front in three tiers, its crest over the roof, the octagonal choir window
nf = N2(0.0, -1.0)
fx, fy = P2(FA, NB0)
K.relief('pink', fx, fy, *nf, -0.8, 0.0, [(-8.0, WH - 0.6), (8.0, WH - 0.6), (8.0, 19.6), (6.2, 20.4), (4.6, 22.2), (2.8, 23.0), (2.2, 24.8), (0.0, 26.0),
                                         (-2.2, 24.8), (-2.8, 23.0), (-4.6, 22.2), (-6.2, 20.4), (-8.0, 19.6)])
K.relief('trim', fx, fy, *nf, -0.9, 0.12, [(-8.1, 19.5), (-6.3, 20.3), (-4.7, 22.1), (-2.9, 22.9), (-2.3, 24.7), (0.0, 25.9), (2.3, 24.7), (2.9, 22.9),
                                          (4.7, 22.1), (6.3, 20.3), (8.1, 19.5), (8.1, 19.85), (6.4, 20.6), (4.8, 22.4), (3.1, 23.15), (2.5, 24.95),
                                          (0.0, 26.3), (-2.5, 24.95), (-3.1, 23.15), (-4.8, 22.4), (-6.4, 20.6), (-8.1, 19.85)])
K.relief('carve', fx, fy, *nf, 0.0, 0.35, [(-6.6, 0.45), (6.6, 0.45), (6.6, 20.6), (4.4, 21.6), (2.4, 22.6), (0.0, 23.6), (-2.4, 22.6), (-4.4, 21.6),
                                          (-6.6, 20.6)])
for z0, z1, us in ((0.45, 8.0, (-5.4, -3.4, 3.4, 5.4)), (8.6, 15.0, (-5.4, -3.4, 3.4, 5.4)), (15.6, 21.0, (-3.0, -1.6, 1.6, 3.0))):
    for u in us:
        K.relief('trim', fx, fy, *nf, 0.35, 0.8, [(u - 0.28, z0), (u + 0.28, z0), (u + 0.28, z1), (u - 0.28, z1)])
        for zz in (z0 + 0.25, z1 - 0.35):
            K.relief('trim', fx, fy, *nf, 0.35, 0.95, [(u - 0.45, zz - 0.25), (u + 0.45, zz - 0.25), (u + 0.45, zz + 0.25), (u - 0.45, zz + 0.25)])
for z0, z1, h in ((8.0, 8.6, 6.4), (15.0, 15.6, 6.4)):
    K.relief('trim', fx, fy, *nf, 0.35, 0.95, [(-h, z0), (h, z0), (h, z1), (-h, z1)])
for z0, z1, u0, u1 in ((0.6, 7.8, -6.4, 6.4), (8.8, 14.8, -6.4, 6.4), (15.8, 20.6, -3.8, 3.8)):    # the carving's texture: rosettes in a lattice
    rr = random.Random(int(z0 * 10))
    for zz in [z0 + 0.6 + 1.1 * k for k in range(int((z1 - z0 - 0.8) / 1.1) + 1)]:
        for uu in [u0 + 0.5 + 1.0 * k for k in range(int(u1 - u0))]:
            if abs(uu) < 2.6 and zz < (6.8 if z0 < 1.0 else 13.6 if z0 < 9.0 else 19.2) or any(abs(uu - c) < 0.55 for c in (-5.4, -3.4, -3.0, -1.6, 1.6, 3.0, 3.4, 5.4)):
                continue
            s_ = rr.uniform(0.16, 0.24)
            K.relief('carve', fx, fy, *nf, 0.35, 0.5, [(uu - s_, zz), (uu, zz + s_), (uu + s_, zz), (uu, zz - s_)])
K.portal(*P2(FA, NB0 - 0.35), 0.45, 3.6, 6.4, *nf, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.3)
oct_ = lambda r, zc: [(r * math.cos(math.radians(22.5 + 45 * k)), zc + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
K.relief('trim', fx, fy, *nf, 0.35, 0.6, oct_(2.2, 11.8))
K.relief('dark', fx, fy, *nf, 0.6, 0.65, oct_(1.7, 11.8))
for u in (-4.4, 4.4):
    K.window(*P2(FA + u, NB0 - 0.35), 2.2, 1.0, 2.6, *nf, shape='round', frame='trim', glass='dark', sill=False, bars=False)
    K.window(*P2(FA + u, NB0 - 0.35), 10.2, 0.9, 2.3, *nf, shape='round', frame='trim', glass='dark', sill=False, bars=False)
K.window(*P2(FA, NB0 - 0.35), 16.6, 1.2, 2.6, *nf, shape='round', frame='trim', glass='dark', sill=False, bars=False)
K.turned_box('iron', *P2(FA, NB0 + 0.4), 0.22, 0.22, 26.0, 27.6, TH)
K.turned_box('iron', *P2(FA, NB0 + 0.4), 1.0, 0.22, 26.9, 27.15, TH)

# the carved north portal at the transept's end, its crest over the roof
px, py = P2(XA0, (XB0 + XB1) / 2)
K.relief('pink', px, py, *nn, -0.6, 0.0, [(-4.4, WH - 0.6), (4.4, WH - 0.6), (4.4, 19.2), (2.8, 19.9), (1.6, 21.3), (0.0, 21.9), (-1.6, 21.3), (-2.8, 19.9),
                                         (-4.4, 19.2)])
K.relief('carve', px, py, *nn, 0.0, 0.3, [(-3.6, 0.45), (3.6, 0.45), (3.6, 16.0), (1.8, 17.2), (0.0, 17.8), (-1.8, 17.2), (-3.6, 16.0)])
for u in (-3.0, -1.9, 1.9, 3.0):
    K.relief('trim', px, py, *nn, 0.3, 0.7, [(u - 0.25, 0.45), (u + 0.25, 0.45), (u + 0.25, 14.5), (u - 0.25, 14.5)])
K.relief('trim', px, py, *nn, 0.3, 0.85, [(-3.7, 7.4), (3.7, 7.4), (3.7, 7.9), (-3.7, 7.9)])
K.portal(*P2(XA0 - 0.3, (XB0 + XB1) / 2), 0.0, 2.6, 5.4, *nn, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.2)
K.window(*P2(XA0 - 0.3, (XB0 + XB1) / 2), 9.0, 1.4, 2.6, *nn, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.window(*P2(XA0 - 0.3, (XB0 + XB1) / 2), 13.2, 0.9, 1.8, *nn, shape='round', frame='trim', glass='dark', sill=False, bars=False)

# ------------------------------------------------------------------ the two bell towers: the body, two belfry stages with balustrades and pinnacles, the cupola
SIDES = ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0))


def tower(a0, a1, b0, b1, name):
    am, bm = (a0 + a1) / 2, (b0 + b1) / 2
    K.solid('pink', rect(a0, a1, b0, b1), -0.2, 20.0)
    K.band('pink', rect(a0, a1, b0, b1), -0.1, 1.0, 0.15)
    K.cornice('trim', rect(a0, a1, b0, b1), 19.4, out=0.4, h=0.6)
    for z in (9.0, 14.5):
        K.window(*P2(am, b0), z, 1.0, 1.8, *nf, shape='round', frame='trim', glass='dark', sill=True, bars=False)
    for inset, z0, z1, ow, oh, oz in ((0.45, 20.0, 26.4, 2.0, 3.8, 21.0), (1.3, 26.4, 31.0, 1.4, 2.6, 27.2)):
        c0, c1, d0, d1 = a0 + inset, a1 - inset, b0 + inset, b1 - inset
        K.solid('pink', rect(c0, c1, d0, d1), z0, z1)
        K.cornice('trim', rect(c0, c1, d0, d1), z1 - 0.45, out=0.35, h=0.5)
        for sa, sb in SIDES:
            pa, pb = am + sa * (c1 - c0) / 2, bm + sb * (d1 - d0) / 2
            K.window(*P2(pa, pb), oz, ow, oh, *N2(sa, sb), shape='round', frame='trim', glass='dark', sill=False, bars=False)
        for ca, cb in ((c0 + 0.35, d0 + 0.35), (c1 - 0.35, d0 + 0.35), (c1 - 0.35, d1 - 0.35), (c0 + 0.35, d1 - 0.35)):
            K.turned_box('trim', *P2(ca, cb), 0.45, 0.45, z0, z1 - 0.45, TH)                 # the corner pilasters
        e0, e1, f0, f1 = c0 + 0.3, c1 - 0.3, d0 + 0.3, d1 - 0.3
        K.parapet([P2(e0, f0), P2(e1, f0), P2(e1, f1), P2(e0, f1)], z1, closed=True, h=0.8, spacing=0.55, role='trim')
        for ca, cb in ((e0, f0), (e1, f0), (e1, f1), (e0, f1)):
            K.turned_box('trim', *P2(ca, cb), 0.4, 0.4, z1, z1 + 1.3, TH)
            K.blob('trim', *P2(ca, cb), z1 + 1.55, 0.26)
    K.dome(*P2(am, bm), 31.0, 2.0, 2.4, M['zaLime'], ribs=8, rib_mat=M['zaTrim'], lantern_mat=M['zaPink'], finial='cross', finial_mat=M['zaIron'],
           name=name)


tower(-6.0, NA0, NB0, NB0 + 7.0, 'northCupola')
tower(NA1, 24.0, NB0, NB0 + 7.0, 'southCupola')

# ------------------------------------------------------------------ the Government Palace across the plaza: two storeys of pink stone, balconies, its parapet
GA0, GA1, GB0, GB1, GH = -36.0, -8.0, 18.0, 27.0, 11.0
K.solid('pink', rect(GA0, GA1, GB0, GB1), -0.2, GH)
K.band('pink', rect(GA0, GA1, GB0, GB1), -0.1, 1.0, 0.12)
K.cornice('trim', rect(GA0, GA1, GB0, GB1), GH - 0.5, out=0.35, h=0.5)
K.string_course('trim', rect(GA0, GA1, GB0, GB1), 5.4)
K.solid('brick', rect(GA0 + 0.4, GA1 - 0.4, GB0 + 0.4, GB1 - 0.4), GH - 0.05, GH + 0.08)
K.parapet([P2(GA0 + 0.25, GB0 + 0.25), P2(GA1 - 0.25, GB0 + 0.25)], GH, h=0.8, spacing=0.55, role='trim')
GM = (GA0 + GA1) / 2
for k in range(9):
    u = GA0 + 1.6 + k * (GA1 - GA0 - 3.2) / 8
    x, y = P2(u, GB0)
    if k == 4:
        K.portal(x, y, 0.0, 3.0, 4.6, *nf, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.2)
    else:
        K.window(x, y, 1.2, 1.2, 2.2, *nf, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    K.window(x, y, 6.2, 1.2, 2.6, *nf, shape='rect', frame='trim', glass='door', sill=False, bars=False)
    K.turned_box('trim', *P2(u, GB0 - 0.45), 1.9, 0.9, 5.95, 6.15, TH)                        # the balconies
    K.turned_box('iron', *P2(u, GB0 - 0.85), 1.8, 0.06, 6.15, 7.1, TH)
K.relief('pink', *P2(GM, GB0), *nf, -0.5, 0.0, [(-3.0, GH - 0.3), (3.0, GH - 0.3), (3.0, GH + 0.8), (1.6, GH + 1.6), (0.0, GH + 2.2), (-1.6, GH + 1.6),
                                               (-3.0, GH + 0.8)])
cx, cy = P2(GM, GB0)
K.relief('trim', cx, cy, *nf, 0.0, 0.1, [(0.7 * math.cos(t), GH + 0.9 + 0.7 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))])

# ------------------------------------------------------------------ the painted houses: down the street on the south side and behind the apse, fronts to the camera
LIM = 1.40 / S
HOUSE_ROLES = ['h0', 'h1', 'h2', 'h3', 'h4', 'h5']
SPARE = []


def house(f0, f1, n, d, r_):
    na, nb = n
    poly = ccw([f0, f1, (f1[0] + na * d, f1[1] + nb * d), (f0[0] + na * d, f0[1] + nb * d)])
    h = r_.choice((5.2, 7.4, 7.8, 8.2))
    role = r_.choice(HOUSE_ROLES)
    out = [P2(*q) for q in poly]
    K.solid(role, out, -0.2, h)
    K.band('pink', out, -0.1, 0.7, 0.06)
    K.cornice('trim', out, h - 0.35, out=0.2, h=0.35)
    K.solid(r_.choice(('brick', 'lime')), [P2(*q) for q in offset(poly, -0.3)], h - 0.05, h + 0.08)
    w = math.hypot(f1[0] - f0[0], f1[1] - f0[1])
    nfr = N2(-na, -nb)
    count = max(2, int(w / 2.4))
    door = r_.randrange(count)
    for k in range(count):
        t = (k + 0.5) / count
        pa, pb = f0[0] + (f1[0] - f0[0]) * t, f0[1] + (f1[1] - f0[1]) * t
        x, y = P2(pa, pb)
        if k == door:
            K.window(x, y, 0.0, 1.3, 2.6, *nfr, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(x, y, 1.0, 1.1, 1.7, *nfr, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
        if h > 7.0:
            K.window(x, y, 4.3, 1.0, 2.2, *nfr, shape='rect', frame='trim', glass='door', sill=False, bars=False)
            ang = math.atan2(f1[1] - f0[1], f1[0] - f0[0]) + TH
            K.turned_box('trim', *P2(pa - na * 0.4, pb - nb * 0.4), 1.5, 0.8, 4.1, 4.28, ang)
            K.turned_box('iron', *P2(pa - na * 0.78, pb - nb * 0.78), 1.4, 0.06, 4.28, 5.2, ang)


def terrace(p0, p1, n, seed):
    """Houses along a street from p0 to p1, set back to n of the line, their fronts to the street; spare spots for trees where the tile ends."""
    r_ = random.Random(seed)
    (a0, b0), (a1, b1) = p0, p1
    na, nb = n
    L = math.hypot(a1 - a0, b1 - b0)
    ua, ub = (a1 - a0) / L, (b1 - b0) / L
    s = 0.0
    while s < L - 3.0:
        w = min(r_.uniform(6.0, 8.5), L - s)
        f0, f1 = (a0 + ua * s, b0 + ub * s), (a0 + ua * (s + w), b0 + ub * (s + w))
        d = 10.0
        while d >= 5.0 and max(math.hypot(q[0] + na * d + OA, q[1] + nb * d + OB) for q in (f0, f1)) > LIM:
            d -= 0.5
        if d < 5.0:
            SPARE.append(((f0[0] + f1[0]) / 2 + na * 2.5, (f0[1] + f1[1]) / 2 + nb * 2.5))
        else:
            house(f0, f1, (na, nb), d, r_)
        s += w


terrace((29.0, -24.5), (29.0, 40.0), (1.0, 0.0), 3721)               # the street down the south side
terrace((24.0, 46.0), (-6.0, 46.0), (0.0, 1.0), 3722)                # the street behind the apse
terrace((-8.0, 31.0), (-36.0, 31.0), (0.0, 1.0), 3723)               # behind the palace

# ------------------------------------------------------------------ the plaza's planted beds, lamps
BEDS = [(-27.0, -12.0), (-15.0, -12.0), (-27.0, 4.0), (-15.0, 4.0)]
for k, (ba, bb) in enumerate(BEDS):
    for ra0, ra1, rb0, rb1 in ((-3.2, 3.2, -3.2, -2.9), (-3.2, 3.2, 2.9, 3.2), (-3.2, -2.9, -2.9, 2.9), (2.9, 3.2, -2.9, 2.9)):   # the kerb round it
        K.solid('trim', rect(ba + ra0, ba + ra1, bb + rb0, bb + rb1), -0.2, 0.4)
    slab(f'bed{k}', M['zaBed'], [PL.xy(*p) for p in rect(ba - 2.9, ba + 2.9, bb - 2.9, bb + 2.9)], G, G + 0.05 * S, margin=0.03, ground=False)


for k, (ba, bb) in enumerate(BEDS):                                   # two or three joined crowns in each bed, flowers round them
    bx, by = PL.xy(*P2(ba, bb))
    wood(None, (bx, by, 1.6 * S), kind='broadleaf', size=0.062, density=1.6, cap=3, seed=3712 + k, gaps=0.0, edge=0.1,
         colours=('#3f7a35', '#4b8a3c', '#376d30'))
    grass_drifts(None, (bx, by, 2.7 * S), size=0.02, density=1.6, cap=26, seed=3730 + k, colours=('#d8b23a', '#c75d7a', '#ece4d2'))
    grass_drifts(None, (bx, by, 2.7 * S), size=0.02, density=1.2, cap=14, seed=3740 + k, colours=('#4a7530', '#557f36', '#41692b'))
for a, b in ((PA0 + 1.0, PB0 + 1.0), (PA1 - 1.0, PB0 + 1.0), (PA0 + 1.0, PB1 - 1.0), (PA1 - 1.0, PB1 - 1.0), (-21.0, -20.5), (-21.0, 12.5), (PA0 + 1.0, -4.0)):
    K.lamp(*P2(a, b), h=4.2, role='iron')

# ------------------------------------------------------------------ the gardens beyond the streets: drifts in patches, grouped trees, benches, lamps along the avenue
PAVED = STREETS + [(PA0, PA1, PB0, PB1), (-7.4, 25.4, -25.6, -20.0), (-6.0, 24.0, -20.0, 42.0), (GA0, GA1, GB0, GB1)]


def garden_d(a, b):
    """How far a spot is from the paving and the buildings (metres; negative on them)."""
    return min(max(a0 - a, a - a1, b0 - b, b - b1) for a0, a1, b0, b1 in PAVED)


GROUPS = [(-26.0, -37.5, 3.6), (-12.0, -38.0, 3.0), (17.0, -36.0, 3.0), (-44.0, -16.0, 3.2), (-44.5, 0.0, 3.2), (-43.0, 16.0, 2.8)] + \
         [(a, b, 2.8) for a, b in SPARE]


def tree_groups(x, y):
    a, b = plan(x / S, y / S)
    return min(max(gr - math.hypot(a - ga, b - gb) for ga, gb, gr in GROUPS) / 2.0, (garden_d(a, b) - 1.5) / 2.0)


def drift_patches(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.16, b * 0.16, 3.7))) + 0.05, (garden_d(a, b) - 0.6) / 2.0)


wood(land, tree_groups, kind='broadleaf', size=0.072, density=1.0, cap=40, seed=3714, gaps=0.0, colours=('#3f7a35', '#4b8a3c', '#376d30'))
grass_drifts(land, drift_patches, size=0.024, density=1.6, cap=420, seed=3716, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, drift_patches, size=0.02, density=0.5, cap=90, seed=3717, colours=('#d8b23a', '#ece4d2', '#c75d7a'))
for k, a in enumerate((-24.0, -10.0, 3.0, 15.0)):                # benches and lamps on the avenue's garden side
    K.turned_box('trim', *P2(a, -33.3), 1.8, 0.5, 0.42, 0.52, TH)
    K.turned_box('trim', *P2(a, -33.55), 1.8, 0.08, 0.52, 0.95, TH)
    K.lamp(*P2(a + 5.0, -33.0), h=4.2, role='iron')

# ------------------------------------------------------------------ people in the plaza and before the cathedral
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 18:
        break
    a, b = rng.uniform(-33.0, 24.0), rng.uniform(-30.0, 13.0)
    in_plaza = PA0 + 0.8 < a < PA1 - 0.8 and PB0 + 0.8 < b < PB1 - 0.8 and min(max(abs(a - ba), abs(b - bb)) for ba, bb in BEDS) > 4.0
    in_front = -6.5 < a < 24.5 and -24.5 < b < -20.6
    on_avenue = -31.5 < b < -26.0 and -30.0 < a < 26.0
    if not (in_plaza or in_front or on_avenue):
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q) < 2.6 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.45 if in_front else 0.15 if in_plaza else 0.03))
K.people(SPOTS, PL.people_scale(1.5), seed=3715)

roles = {'pink': M['zaPink'], 'carve': M['zaCarve'], 'trim': M['zaTrim'], 'lime': M['zaLime'], 'brick': M['zaBrick'], 'plaza': M['zaPlaza'],
         'door': M['zaDoor'], 'dark': M['zaDark'], 'glass': M['zaGlass'], 'iron': M['zaIron'], 'lampGlass': M['zaLamp'],
         'h0': M['zaH0'], 'h1': M['zaH1'], 'h2': M['zaH2'], 'h3': M['zaH3'], 'h4': M['zaH4'], 'h5': M['zaH5']}
K.build(roles)
render('historic-centre-of-zacatecas')
