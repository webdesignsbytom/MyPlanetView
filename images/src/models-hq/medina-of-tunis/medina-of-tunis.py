# The Medina of Tunis in the high-quality look (hq.py, parts.py), laid out in metres round the Zaytuna
# Mosque at its heart. The mosque: its courtyard paved in white marble with its wells and sundial,
# arcades of round arches round it under flat white roofs; the prayer hall behind under its terrace,
# the ribbed Bahw dome over the middle of its arcade and the dome before the mihrab at the back; at the
# courtyard's corner the square minaret of 1894, 43 metres of ochre sandstone netted with pale
# limestone strapwork (sebka), its crenellated top, the lantern and its green-tiled roof, the gilt
# finial. Round it the medina packed tight: whitewashed houses of two and three storeys on narrow lanes,
# flat roof terraces behind low parapets, the bigger houses round open courtyards (a palm in a few),
# blue, green and yellow studded doors, blue window cages; the vaulted souk along the mosque's front;
# a few white domes of zawiyas and green-tiled roofs, and the Youssef Dey mosque with its octagonal
# Ottoman minaret and green pyramid roof; people in the courtyard and the lanes.
# Run: blender -b --factory-startup -P medina-of-tunis.py -- medina-of-tunis-1024.png 1024 medina-of-tunis.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
rng = random.Random(732)
PL = Plan(0.025, origin=(-2.0, -4.0))
S = PL.S
M['tnPave'] = material('tnPave', '#cdb998', 0.9, vary='#bfa988', vary_scale=9, bump=0.25, bump_scale=420)
bpy.data.objects['turf'].data.materials[0] = M['tnPave']      # the lanes' worn sandstone paving, darker than the white houses
M['tnWhite'] = material('tnWhite', '#f3efe6', 0.9, vary='#e8e1d2', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.4 * S))
M['tnWhite2'] = material('tnWhite2', '#ede4d0', 0.9, vary='#e2d7c0', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.4 * S))
M['tnOchre'] = material('tnOchre', '#e3cea4', 0.9, vary='#d8c196', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.4 * S))
M['tnStone'] = cavity(ashlar('tnStone', '#cfa874', '#c29a66', '#c7a06b', 1.6, 0.7, S, rough=0.88), 0.03, 0.45)   # big ochre sandstone blocks, never brick-like
M['tnDome'] = material('tnDome', '#d9bd8e', 0.85, vary='#ceb080', vary_scale=1.0 / (2.0 * S), bump=0.1, bump_scale=1.0 / (0.4 * S))
M['tnLime'] = material('tnLime', '#f1eadb', 0.8, vary='#e7dece', vary_scale=1.0 / (2.0 * S))
M['tnMarble'] = material('tnMarble', '#eeeae2', 0.45, vary='#dfd9cd', vary_scale=1.0 / (1.5 * S), bump=0.05, bump_scale=1.0 / (0.3 * S))
M['tnFrame'] = material('tnFrame', '#d8c299', 0.85)
M['tnBlue'] = material('tnBlue', '#2b70b2', 0.55, coat=0.3)
M['tnDoorG'] = material('tnDoorG', '#2f7a5a', 0.55, coat=0.3)
M['tnDoorY'] = material('tnDoorY', '#d4a23c', 0.55, coat=0.3)
M['tnGreen'] = cavity(banded(material('tnGreen', '#3f7f4f', 0.4, vary='#356f44', vary_scale=1.0 / (1.5 * S), coat=0.5), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['tnDark'] = material('tnDark', '#2c2622', 0.95)
M['tnGold'] = material('tnGold', '#d4a838', 0.3, metallic=0.9)
M['tnPalm'] = material('tnPalm', '#4d7a39', 0.6, vary='#5b8a43', vary_scale=40)
K = Kit(PL)
HOUSE_ROLES = ['white', 'white', 'white', 'white2', 'white2', 'ochre']
DOOR_ROLES = ['blue', 'blue', 'blue', 'blue', 'doorg', 'doory']


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the Zaytuna Mosque: courtyard, arcades, prayer hall, domes
MX0, MX1, MY0, MY1 = -28.0, 28.0, -34.0, 30.0           # the whole mosque
CX0, CX1, CY0, CY1 = -21.0, 21.0, -27.0, -2.0           # its courtyard
HY = 4.0                                                # the prayer hall's front wall
ZG, ZH = 7.5, 9.5                                       # the galleries' roofs, the prayer hall's
K.box('stone', MX0, HY, MX1, MY1, -0.2, ZH - 0.3)        # the prayer hall, its terrace roof white
K.box('white', MX0, HY, MX1, MY1, ZH - 0.3, ZH)
K.band('white', rect(MX0, MX1, HY, MY1), ZH - 0.1, ZH + 0.7, 0.15)
for x0, x1, y0, y1 in ((MX0, CX0, MY0, HY), (CX1, MX1, MY0, HY), (CX0, CX1, MY0, CY0), (CX0, CX1, CY1, HY)):
    K.box('white', x0, y0, x1, y1, -0.2, ZG)            # the galleries round the courtyard
K.band('white', rect(MX0, MX1, MY0, HY), ZG, ZG + 0.6, -0.3)            # parapets stand on the roofs' edges, never against a taller wall
K.band('white', rect(CX0, CX1, CY0, CY1), ZG, ZG + 0.6, 0.3)
slab('tnCourt', M['tnMarble'], [PL.xy(x, y) for x, y in rect(CX0 + 0.05, CX1 - 0.05, CY0 + 0.05, CY1 - 0.05)], G - 0.002, G + 0.002, margin=0.006, ground=False)


def vault_ridges(x0, x1, y0, y1, z, n, rise=0.9):
    """The roof terrace's low vaults over the aisles below, n of them side by side running along y."""
    hw = (x1 - x0) / n / 2
    for k in range(n):
        cx = x0 + hw * (2 * k + 1)
        prof = [(cx - hw * 0.92 * math.cos(math.pi * t / 8), z + rise * math.sin(math.pi * t / 8)) for t in range(9)]
        K.prism_y('white2', y0, y1, [(cx - hw * 0.92, z - 0.05)] + prof + [(cx + hw * 0.92, z - 0.05)])


def skylight(x, y, z, r=0.95):
    """A small whitewashed dome on its square base, lighting the bay below."""
    K.box('white2', x - r - 0.25, y - r - 0.25, x + r + 0.25, y + r + 0.25, z - 0.05, z + 0.45)
    K.blob('white2', x, y, z + 0.45, r, squat=0.8)


vault_ridges(MX0 + 0.4, MX1 - 0.4, HY + 3.6, MY1 - 0.4, ZH, 15)      # the prayer hall's fifteen aisles
for k in range(15):                                                     # its transverse aisle by the courtyard, a skylight dome per bay
    x = MX0 + 0.4 + (MX1 - MX0 - 0.8) / 15 * (k + 0.5)
    if abs(x) > 3.5:
        skylight(x, HY + 1.8, ZH)
for k in range(7):                                                      # the galleries' roofs: a dome over every other bay
    y = MY0 + 9.0 + (HY - 1.5 - MY0 - 9.0) * k / 6
    skylight((MX0 + CX0) / 2, y, ZG)
    skylight((MX1 + CX1) / 2, y, ZG)
for k in range(8):
    x = CX0 + 2.5 + (CX1 - CX0 - 5.0) * k / 7
    skylight(x, (MY0 + CY0) / 2, ZG)
    if abs(x) > 4.5:
        skylight(x, (CY1 + HY) / 2, ZG, r=0.8)


def arcade(x0, y0, x1, y1, nx, ny, bay=3.6, wide=0.0):
    """Round arches on columns along a gallery's face to the courtyard, from (x0, y0) to (x1, y1), a
    string course above them."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(round(length / bay)))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        big = wide and k == n // 2
        w = wide if big else length / n * 0.7
        K.opening('dark', x, y, 0.0, w, 5.4 if big else 4.6, nx, ny, 'round', 0.12)
    K.relief('lime', (x0 + x1) / 2, (y0 + y1) / 2, nx, ny, -0.05, 0.14, [(-length / 2, 5.6), (length / 2, 5.6), (length / 2, 6.0), (-length / 2, 6.0)])


arcade(CX0, CY1, CX1, CY1, 0.0, -1.0, wide=5.0)          # the prayer hall's arcade, the Bahw bay in its middle
arcade(CX1, CY0, CX1, CY1, -1.0, 0.0)                    # the east gallery
arcade(CX0, CY0, CX1, CY0, 0.0, 1.0)                     # the north gallery (its arches face away)
arcade(CX0, CY0, CX0, CY1, 1.0, 0.0)
DOMES = (('bahw', 0.0, 1.0, ZG - 0.05, 3.0, 3.0, 2.95), ('mihrabDome', 0.0, 26.0, ZH - 0.05, 3.0, 2.9, 2.75))   # the Bahw over the arcade's middle bay, the mihrab's; their drums seated in the roofs
for name, dx, dy, z, r, rise, drum in DOMES:
    K.dome(dx, dy, z, r, rise, M['tnDome'], ribs=16, rib_mat=M['tnLime'], drum=drum, drum_mat=M['tnStone'], cornice_mat=M['tnLime'], name=name)
    dz = z + drum + rise
    K.box('gold', dx - 0.06, dy - 0.06, dx + 0.06, dy + 0.06, dz - 0.2, dz + 1.4)    # their gilt finials
    K.blob('gold', dx, dy, dz + 0.5, 0.3)
    K.blob('gold', dx, dy, dz + 1.0, 0.22)
for wx, wy in ((-8.0, -15.0), (7.0, -11.0)):            # the wells, the sundial
    lathe(f'well{wx:.0f}', M['tnLime'], [(0.9 * S, 0.0), (0.9 * S, 0.9 * S), (0.65 * S, 0.9 * S), (0.65 * S, 0.2 * S), (0.0, 0.2 * S)], PL.p(wx, wy, 0.0), segs=8)
K.box('lime', 11.5, -20.5, 12.5, -19.5, 0.0, 1.2)


# ------------------------------------------------------------------ the minaret: square, ochre sandstone netted with pale sebka, its lantern and green roof
NX, NY, NH = -24.4, -30.5, 3.7                           # its middle (the courtyard's corner), half-width (clear of the galleries' faces)
SQ = rect(NX - NH, NX + NH, NY - NH, NY + NH)
K.box('stone', NX - NH, NY - NH, NX + NH, NY + NH, -0.2, 35.5)
for z in (10.0, 33.0):
    K.band('lime', SQ, z, z + 0.45, 0.12)


def clip(p0, d, u0, u1, z0, z1):
    """The part of the line p0 + t d inside the rectangle u0..u1, z0..z1 (Liang-Barsky); () if none."""
    t0, t1 = -1e9, 1e9
    for p, q in ((-d[0], p0[0] - u0), (d[0], u1 - p0[0]), (-d[1], p0[1] - z0), (d[1], z1 - p0[1])):
        if abs(p) < 1e-9:
            if q < 0:
                return ()
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    if t0 >= t1:
        return ()
    return (p0[0] + t0 * d[0], p0[1] + t0 * d[1]), (p0[0] + t1 * d[0], p0[1] + t1 * d[1])


def sebka(x, y, nx, ny, half, z0, z1, cw=1.8, ch=3.0, strip=0.17):
    """Pale strapwork netting a face into lozenges, in a framed panel."""
    for zz in (z0 - 0.35, z1):
        K.relief('lime', x, y, nx, ny, -0.02, 0.12, [(-half - 0.35, zz), (half + 0.35, zz), (half + 0.35, zz + 0.35), (-half - 0.35, zz + 0.35)])
    for uu in (-half - 0.35, half):
        K.relief('lime', x, y, nx, ny, -0.02, 0.12, [(uu, z0), (uu + 0.35, z0), (uu + 0.35, z1), (uu, z1)])
    reach = (z1 - z0) * cw / ch + cw
    for sgn in (1.0, -1.0):
        d = (sgn * cw / 2, ch / 2)
        ln = math.hypot(*d)
        pu, pz = -d[1] / ln * strip, d[0] / ln * strip
        c = -half - reach
        while c < half + reach:
            seg = clip((c, z0), d, -half, half, z0, z1)
            if seg and math.hypot(seg[1][0] - seg[0][0], seg[1][1] - seg[0][1]) > 0.4:
                (a0, b0), (a1, b1) = seg
                K.relief('lime', x, y, nx, ny, -0.02, 0.1, [(a0 + pu, b0 + pz), (a1 + pu, b1 + pz), (a1 - pu, b1 - pz), (a0 - pu, b0 - pz)])
            c += cw


FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))
for fx, fy in FACES:
    sebka(NX + fx * NH, NY + fy * NH, fx, fy, 2.6, 11.2, 31.8)
    for z in (3.5, 6.5):                                  # small windows up the stair inside
        K.opening('dark', NX + fx * NH, NY + fy * NH, z, 0.55, 1.2, fx, fy, 'round', 0.2)
K.band('lime', SQ, 35.5, 36.0, 0.35)                     # the cornice and the crenellated parapet
for (ax, ay), (bx, by) in zip(SQ, SQ[1:] + SQ[:1]):
    for k in range(5):
        t = (k + 0.5) / 5
        K.turned_box('stone', ax + (bx - ax) * t, ay + (by - ay) * t, 0.85, 0.55, 35.9, 37.3, math.atan2(by - ay, bx - ax))
LH = 2.1
K.box('stone', NX - LH, NY - LH, NX + LH, NY + LH, 35.8, 41.5)   # the lantern
for fx, fy in FACES:
    K.opening('dark', NX + fx * LH, NY + fy * LH, 37.2, 1.4, 2.8, fx, fy, 'round', 0.2)
    K.relief('lime', NX + fx * LH, NY + fy * LH, fx, fy, -0.02, 0.12, [(-1.2, 40.3), (1.2, 40.3), (1.2, 40.7), (-1.2, 40.7)])
K.band('lime', rect(NX - LH, NX + LH, NY - LH, NY + LH), 41.2, 41.6, 0.25)
K.hip('green', NX - LH, NY - LH, NX + LH, NY + LH, 41.55, 2.8, over=0.35)
K.box('gold', NX - 0.07, NY - 0.07, NX + 0.07, NY + 0.07, 44.2, 47.0)
for z, r in ((44.8, 0.42), (45.5, 0.33), (46.1, 0.25)):
    K.blob('gold', NX, NY, z, r)

# ------------------------------------------------------------------ the Youssef Dey mosque: its hall under a green pyramid roof, the octagonal minaret
YD = (32.0, 43.0, 5.0, 21.0)
K.box('white2', YD[0], YD[2], YD[1], YD[3], -0.2, 7.2)
K.band('white2', rect(*YD), 7.1, 7.7, 0.15)
YX, YY = 34.6, 7.6
for i in range(2):                                     # its roof: a cluster of small green-tiled pyramids, one bay flat where the minaret rises
    for j in range(3):
        x0, x1 = YD[0] + (YD[1] - YD[0]) * i / 2, YD[0] + (YD[1] - YD[0]) * (i + 1) / 2
        y0, y1 = YD[2] + (YD[3] - YD[2]) * j / 3, YD[2] + (YD[3] - YD[2]) * (j + 1) / 3
        if not (x0 <= YX <= x1 and y0 <= YY <= y1):
            K.hip('green', x0 + 0.2, y0 + 0.2, x1 - 0.2, y1 - 0.2, 7.3, min(x1 - x0, y1 - y0) * 0.5, over=0.1)
lathe('ydShaft', M['tnStone'], [(2.6 * S, 0.0), (2.6 * S, 21.2 * S), (0.0, 21.2 * S)], PL.p(YX, YY, -0.2), segs=8)
lathe('ydBalcony', M['tnLime'], [(3.4 * S, 0.0), (3.4 * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(YX, YY, 20.4), segs=8)
lathe('ydTop', M['tnStone'], [(2.1 * S, 0.0), (2.1 * S, 3.4 * S), (0.0, 3.4 * S)], PL.p(YX, YY, 21.0), segs=8)
lathe('ydRoof', M['tnGreen'], [(2.6 * S, 0.0), (0.0, 4.2 * S)], PL.p(YX, YY, 24.4), segs=8)
K.box('gold', YX - 0.06, YY - 0.06, YX + 0.06, YY + 0.06, 28.4, 30.0)
K.blob('gold', YX, YY, 29.0, 0.25)
for k in range(8):
    a = 2 * math.pi * k / 8                               # lathe's flat faces sit between its corners
    c, s_ = math.cos(a + math.pi / 8), math.sin(a + math.pi / 8)
    K.opening('dark', YX + 2.0 * c, YY + 2.0 * s_, 22.0, 0.6, 1.5, c, s_, 'round', 0.2)
    K.relief('lime', YX + 2.4 * c, YY + 2.4 * s_, c, s_, -0.02, 0.1, [(-0.7, 13.0), (0.7, 13.0), (0.7, 18.5), (-0.7, 18.5)])

# ------------------------------------------------------------------ the medina: lanes, blocks of whitewashed houses, the souk's vault along the mosque's front
XL = [(-47.5, -45.0), (MX0 - 3.0, MX0), (MX1, MX1 + 3.0), (44.0, 46.5)]     # the lanes running north-south
YL = [(-51.0, -48.5), (MY0 - 3.5, MY0), (MY1, MY1 + 3.0), (44.0, 46.5)]     # and east-west (the souk along the mosque's front)
EDGE = PL.reach - 1.8


def cuts(lanes, lo, hi):
    """The stretches between lanes from lo to hi."""
    out, a = [], lo
    for l0, l1 in lanes:
        out.append((a, l0))
        a = l1
    out.append((a, hi))
    return out


def fits(x0, x1, y0, y1):
    return all(PL.r(x, y) < EDGE for x, y in rect(x0, x1, y0, y1))


def shrink(x0, x1, y0, y1):
    """Pulls a lot's outer sides in until it lies inside the tile; () if too little is left."""
    while not fits(x0, x1, y0, y1):
        far = max(((x0 - PL.ox) ** 2, 0), ((x1 - PL.ox) ** 2, 1), ((y0 - PL.oy) ** 2, 2), ((y1 - PL.oy) ** 2, 3))[1]
        if far == 0:
            x0 += 1.0
        elif far == 1:
            x1 -= 1.0
        elif far == 2:
            y0 += 1.0
        else:
            y1 -= 1.0
        if x1 - x0 < 4.5 or y1 - y0 < 4.5:
            return ()
    return x0, x1, y0, y1


def clear_of_yd(x0, x1, y0, y1):
    return x1 <= YD[0] - 0.6 or x0 >= YD[1] + 0.6 or y1 <= YD[2] - 0.6 or y0 >= YD[3] + 0.6


LOTS = []
for bx0, bx1 in cuts(XL, -62.0, 62.0):
    for by0, by1 in cuts(YL, -64.0, 58.0):
        if bx0 >= MX0 - 0.1 and bx1 <= MX1 + 0.1 and by0 >= MY0 - 0.1 and by1 <= MY1 + 0.1:
            continue                                        # the mosque's own block
        n = max(1, int(round((by1 - by0) / 10.5)))
        for k in range(n):
            ry0, ry1 = by0 + (by1 - by0) * k / n, by0 + (by1 - by0) * (k + 1) / n
            x = bx0
            while x < bx1 - 3.0:
                w = min(rng.uniform(6.0, 11.0), bx1 - x)
                if bx1 - (x + w) < 4.0:
                    w = bx1 - x
                lot = shrink(x, x + w, ry0, ry1)
                if lot and clear_of_yd(*lot):
                    LOTS.append((lot, k == 0))
                x += w

HEIGHTS, COURTS = {}, []
for lot, front in LOTS:
    x0, x1, y0, y1 = lot
    w, d = x1 - x0, y1 - y0
    low = y1 < YL[1][0] + 0.1 and MX0 - 4.0 < (x0 + x1) / 2 < MX1 + 4.0      # the houses before the mosque stay low
    h = rng.choice((5.5, 6.0, 6.5, 7.0)) if low else rng.choice((5.5, 6.5, 7.5, 7.5, 8.5, 9.5))
    role = rng.choice(HOUSE_ROLES)
    if w >= 9.0 and d >= 9.0:                               # a courtyard house: four wings round its open court
        for wing in (rect(x0, x1, y0, y0 + 3.0), rect(x0, x1, y1 - 3.0, y1), rect(x0, x0 + 3.0, y0 + 3.0, y1 - 3.0), rect(x1 - 3.0, x1, y0 + 3.0, y1 - 3.0)):
            K.solid(role, wing, -0.2, h)
        slab(f'court{len(COURTS)}', M['tnMarble'], [PL.xy(x, y) for x, y in rect(x0 + 3.05, x1 - 3.05, y0 + 3.05, y1 - 3.05)], G - 0.002, G + 0.002,
             margin=0.006, ground=False)
        for wx, nx in ((x0 + 3.0, 1.0), (x1 - 3.0, -1.0)):  # its arcade round the court, on two sides
            K.opening('dark', wx, (y0 + y1) / 2, 0.0, 1.6, 2.6, nx, 0.0, 'round', 0.12)
        COURTS.append(lot)
    else:
        K.box(role, x0, y0, x1, y1, -0.2, h)
        if rng.random() < 0.4 and w > 5.5 and d > 5.5:      # the stair's little house on the roof terrace
            sx, sy = x0 + rng.uniform(1.0, w - 3.5), y0 + rng.uniform(1.0, d - 3.5)
            K.box(role, sx, sy, sx + 2.4, sy + 2.4, h, h + 2.2)
    top = h + 0.5 + rng.uniform(0.0, 0.1)                   # the terrace's parapet (never level with a neighbour's)
    K.band(role, rect(x0, x1, y0, y1), h, top, -0.25)                 # inward, so it never lies in a taller neighbour's wall
    if front:                                               # its door and windows on the lane in front
        dx = x0 + rng.uniform(1.6, max(1.7, w - 1.6))
        K.opening(rng.choice(DOOR_ROLES), dx, y0, 0.0, 1.3, 2.4, 0.0, -1.0, 'round', 0.3)
        K.relief('frame', dx, y0, 0.0, -1.0, -0.05, 0.08, [(-1.0, 0.0), (1.0, 0.0), (1.0, 3.1), (-1.0, 3.1)])
        if h > 6.0:
            for wx in (x0 + 1.4, x1 - 1.4):
                if abs(wx - dx) > 1.6:
                    K.box('blue', wx - 0.6, y0 - 0.45, wx + 0.6, y0 + 0.1, h - 3.4, h - 1.8)   # a blue window cage
    HEIGHTS[lot] = h

# a few white domes of zawiyas and green-tiled roofs over the plain houses; palms in a few courtyards
plain = [lot for lot in HEIGHTS if lot not in COURTS]
rng.shuffle(plain)
for k, lot in enumerate(plain[:4]):
    x0, x1, y0, y1 = lot
    r = min(x1 - x0, y1 - y0) * 0.36
    K.dome((x0 + x1) / 2, (y0 + y1) / 2, HEIGHTS[lot] + 0.3, r, r * 0.95, M['tnWhite'], name=f'zawiya{k}')
for lot in plain[4:8]:
    x0, x1, y0, y1 = lot
    K.hip('green', x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, HEIGHTS[lot] + 0.25, min(x1 - x0, y1 - y0) * 0.45, over=0.15)
courts = list(COURTS)
rng.shuffle(courts)
for k, (x0, x1, y0, y1) in enumerate(courts[:4]):
    K.palm((x0 + x1) / 2 - 0.4, (y0 + y1) / 2, 8.0 + k, name=f'palm{k}')

# the souk's vault along the mosque's front, ribbed into bays
SY0, SY1 = YL[1]
arc = [(SY0 + (SY1 - SY0) * (1 - math.cos(math.pi * t / 10)) / 2, 5.4 + 1.6 * math.sin(math.pi * t / 10)) for t in range(11)]
K.prism_x('white', -44.5, 43.5, [(SY0 - 0.2, 5.3)] + arc + [(SY1 + 0.2, 5.3)])
rib = [(SY0 - 0.35, 5.2)] + [((y - (SY0 + SY1) / 2) * 1.08 + (SY0 + SY1) / 2, 5.4 + (z - 5.4) * 1.1 + 0.12) for y, z in arc] + [(SY1 + 0.35, 5.2)]
for x in range(-42, 43, 4):
    K.prism_x('white2', x - 0.25, x + 0.25, rib)

# ------------------------------------------------------------------ people: worshippers in the courtyard, the lanes busy
SPOTS = [(rng.uniform(CX0 + 3.0, CX1 - 3.0), rng.uniform(CY0 + 3.0, CY1 - 3.0)) for _ in range(12)]
for l0, l1 in XL:
    for _ in range(3):
        SPOTS.append(((l0 + l1) / 2 + rng.uniform(-0.4, 0.4), rng.choice((rng.uniform(-60.0, -38.5), rng.uniform(-33.0, 55.0)))))
for l0, l1 in (YL[0], YL[2], YL[3]):
    for _ in range(4):
        SPOTS.append((rng.uniform(-55.0, 55.0), (l0 + l1) / 2 + rng.uniform(-0.4, 0.4)))
K.people(SPOTS, PL.people_scale(1.5), seed=732)

K.build({'white': M['tnWhite'], 'white2': M['tnWhite2'], 'ochre': M['tnOchre'], 'stone': M['tnStone'], 'lime': M['tnLime'], 'marble': M['tnMarble'],
         'frame': M['tnFrame'], 'blue': M['tnBlue'], 'doorg': M['tnDoorG'], 'doory': M['tnDoorY'], 'green': M['tnGreen'], 'dark': M['tnDark'],
         'gold': M['tnGold'], 'palm': M['tnPalm']})
render('medina-of-tunis')
