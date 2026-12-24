# Florence Cathedral, Santa Maria del Fiore, in the high-quality look (hq.py, parts.py), laid out in metres from
# the real plan and seen from the south-west across the paved Piazza del Duomo. The neo-Gothic west facade in
# white Carrara marble framed in green Prato serpentine and inlaid with pink Maremma marble: its three portals in
# their orders of arches under crocketed gables, gilt mosaic lunettes and bronze doors, the gallery of niches, the
# great rose and the two small ones, the tondo in the central gable, the four buttresses running up into
# pinnacles. The nave and aisles panelled the same way, the pilasters and the arched frieze under the cornices,
# the tall two-light windows, the round oculi of the clerestory, the side portal, the tiled roofs. Brunelleschi's
# octagon: the three tribunes with their pointed windows, tiled roofs and small domes, the four little exedrae on
# the diagonals, the drum with its great round oculi in their frames, the dome of terracotta tiles between eight
# broad white ribs, and the lantern with its buttresses, arched openings, fluted cone and gilt ball and cross.
# Giotto's campanile at the facade's south-west corner, its octagonal corner piers, the hexagons and blue
# lozenges of its base, the niches, the two-light windows growing storey by storey to the tall three-light ones
# at the top, and the overhanging cornice and parapet. In front, the octagonal Baptistery on its steps: its
# striped corner pilasters, panelled ground storey, arcaded middle storey with its windows, striped attic, the
# white pyramid roof and lantern. People about the piazza.
# Run: blender -b --factory-startup -P florence-duomo.py -- florence-duomo-1024.png 1024 florence-duomo.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
S = 0.0146
WEST = -41.4                                      # the Baptistery's west face (m), x east, y north, the facade at x 0
PL = Plan(S, (55.75, 0.0))                        # the middle between its steps and the east tribune's eaves
K = Kit(PL)
rng = random.Random(1436)
CAM = (-math.sin(math.radians(32.0)), -math.cos(math.radians(32.0)))     # towards the camera
C8 = math.cos(math.radians(22.5))


def seen(nx, ny):
    """Whether a wall facing (nx, ny) shows to the camera: the marble skin is drawn only there."""
    return nx * CAM[0] + ny * CAM[1] > -0.12


def tex(name, base, rough, vary, size, bump=0.04, grain=0.25, **kw):
    return material(name, base, rough, vary=vary, vary_scale=1.0 / (size * S), bump=bump, bump_scale=1.0 / (grain * S), **kw)


WHITE = tex('fdWhite', '#f2eee5', 0.42, '#e5dfd1', 4.0)
GREEN = tex('fdGreen', '#2d6a51', 0.38, '#255b45', 2.0)
PINK = tex('fdPink', '#dc9f92', 0.45, '#cf9083', 2.0)
BLUE = tex('fdBlue', '#4f7aa6', 0.4, '#456c95', 1.5)
TILES = banded(tex('fdTiles', '#c3613b', 0.7, '#ab5331', 3.0, bump=0.15, grain=0.15), 'Z', 0.628 / (0.6 * S), strength=0.35)
STEP = tex('fdStep', '#e1dbce', 0.55, '#d5cebf', 2.0, bump=0.06)
MOSAIC = tex('fdMosaic', '#d6ad55', 0.35, '#c09846', 0.6, metallic=0.5)
DARK = material('fdDark', '#302c29', 0.85)
PAVING = ashlar('fdPaving', '#c3b9a6', '#a59a87', '#cdc4b1', 3.2, 2.4, S, rough=0.8)      # smooth pale slabs, a fine joint grid
MATS = {'white': WHITE, 'green': GREEN, 'pink': PINK, 'blue': BLUE, 'tiles': TILES, 'step': STEP, 'mosaic': MOSAIC, 'dark': DARK,
        'glass': M['window'], 'bronze': M['bronze']}

# ------------------------------------------------------------------ the piazza
ground_tile(lambda x, y: 0.0, [PAVING], lambda z, nz, x, y: 0, rings=300, segs=900)     # one piece with the base


# ------------------------------------------------------------------ the marble skin
def rect(w, z0, h, u=0.0):
    return [(u - w / 2, z0), (u + w / 2, z0), (u + w / 2, z0 + h), (u - w / 2, z0 + h)]


def ngon(n, r, zc, u=0.0, a0=0.0):
    return [(u + r * math.cos(a0 + 2 * math.pi * k / n), zc + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def diamond(a, b, zc, u=0.0):
    return [(u, zc - b), (u + a, zc), (u, zc + b), (u - a, zc)]


def along(x0, y0, x1, y1):
    L = math.hypot(x1 - x0, y1 - y0)
    return L, (x1 - x0) / L, (y1 - y0) / L


def panel(x, y, nx, ny, z0, w, h, motif='rect', out=0.0):
    """A panel of the marble skin: a green frame, the white field inside it and an inlay in the middle: 'rect' a
    pink panel, 'lozenge' a pink diamond, 'disc' a pink roundel ringed in green, 'star' a green diamond on a pink
    panel, 'grect' a green panel (the Baptistery's)."""
    f = max(0.28, min(0.85, 0.14 * min(w, h)))
    K.relief('green', x, y, nx, ny, -0.05, out + 0.14, rect(w, z0, h))
    K.relief('white', x, y, nx, ny, -0.05, out + 0.2, rect(w - 2 * f, z0 + f, h - 2 * f))
    iw, ih, zc = w - 2 * f, h - 2 * f, z0 + h / 2
    if motif == 'rect':
        K.relief('pink', x, y, nx, ny, -0.05, out + 0.26, rect(iw * 0.6, zc - ih * 0.3, ih * 0.6))
    elif motif == 'grect':
        K.relief('green', x, y, nx, ny, -0.05, out + 0.26, rect(iw * 0.56, zc - ih * 0.28, ih * 0.56))
    elif motif == 'lozenge':
        K.relief('pink', x, y, nx, ny, -0.05, out + 0.26, diamond(iw * 0.42, ih * 0.42, zc))
    elif motif == 'disc':
        r = min(iw, ih) * 0.38
        K.relief('green', x, y, nx, ny, -0.05, out + 0.26, ngon(16, r, zc))
        K.relief('pink', x, y, nx, ny, -0.05, out + 0.32, ngon(16, r * 0.7, zc))
    elif motif == 'star':
        K.relief('pink', x, y, nx, ny, -0.05, out + 0.26, rect(iw * 0.66, zc - ih * 0.33, ih * 0.66))
        K.relief('green', x, y, nx, ny, -0.05, out + 0.32, diamond(iw * 0.27, ih * 0.27, zc))


def panels(x0, y0, x1, y1, z0, h, n, motifs, gap=0.6, out=0.0):
    """n panels side by side along a wall face from (x0, y0) to (x1, y1), its normal to the right of that line."""
    L, ux, uy = along(x0, y0, x1, y1)
    if not seen(uy, -ux):
        return
    w = (L - gap * (n + 1)) / n
    for k in range(n):
        s = gap + w / 2 + k * (w + gap)
        panel(x0 + ux * s, y0 + uy * s, uy, -ux, z0, w, h, motifs[k % len(motifs)], out)


def course(x0, y0, x1, y1, z, h=0.6, role='green', out=0.32):
    """A band of coloured marble along a wall face."""
    L, ux, uy = along(x0, y0, x1, y1)
    if seen(uy, -ux):
        K.relief(role, (x0 + x1) / 2, (y0 + y1) / 2, uy, -ux, -0.2, out, rect(L, z, h))


def lesene(x, y, nx, ny, z0, z1, w, out=0.6):
    """A white pilaster strip with a green inlay up its face, and its capital."""
    K.relief('white', x, y, nx, ny, -0.2, out, rect(w, z0, z1 - z0))
    K.relief('white', x, y, nx, ny, -0.2, out + 0.22, rect(w + 0.4, z1 - 0.6, 0.6))
    if seen(nx, ny):
        K.relief('green', x, y, nx, ny, -0.2, out + 0.08, rect(w * 0.4, z0 + 0.8, z1 - z0 - 1.9))


def gwin(x, y, nx, ny, z, w, h, lights=2, glass='glass'):
    """A pointed window in a green frame of its own."""
    K.opening('green', x, y, z - 0.9, w + 2.6, h + 2.0, nx, ny, 'pointed', 0.22)
    K.gothic_window(x, y, z, w, h, nx, ny, lights=lights, frame='white', glass=glass, depth=0.5)


def roundel(x, y, nx, ny, zc, r, inner='glass', out=0.0):
    """An oculus: a green ring, a white rim, the window (or a coloured field) inside."""
    K.relief('green', x, y, nx, ny, -0.05, out + 0.3, ngon(20, r + 0.75, zc))
    K.relief('white', x, y, nx, ny, -0.05, out + 0.38, ngon(20, r + 0.35, zc))
    K.relief(inner, x, y, nx, ny, -0.05, out + 0.46, ngon(20, r, zc))


def niches(x0, y0, x1, y1, n, z, w, h, shape='pointed'):
    """A gallery of niches along a wall face: each a white frame round a green hollow."""
    L, ux, uy = along(x0, y0, x1, y1)
    if seen(uy, -ux):
        K.row('white', x0, y0, x1, y1, n, z - 0.35, w + 0.7, h + 0.6, shape, 0.2)
        K.row('green', x0, y0, x1, y1, n, z, w, h, shape, 0.32)


def lunette(x, y, nx, ny, z, w, h):
    """The gilt mosaic in a portal's pointed head, a white lintel under it."""
    lw = w - 0.6
    K.opening('mosaic', x, y, z + h - 0.62 * lw - 0.25, lw, 0.62 * lw, nx, ny, 'pointed', 0.3)
    K.opening('white', x, y, z + h - 0.62 * lw - 0.7, w, 0.45, nx, ny, 'rect', 0.34)


# ------------------------------------------------------------------ the sagrato before the facade
for k, (x0, hw, z1) in enumerate(((-8.2, 24.0, 0.32), (-7.0, 23.0, 0.64), (-5.8, 22.0, 0.96))):
    K.box('step', x0, -hw, -1.5, hw, z1 - 0.65, z1)
ZD = 0.96                                        # the doors' sills on the sagrato

# ------------------------------------------------------------------ the nave and aisles (x 0 to 85, the facade at x 0)
NX1, AW, AH, CWD, CHH, RIDGE = 85.0, 21.5, 24.0, 10.5, 37.0, 44.0
K.box('white', 0.0, -AW, NX1, AW, -0.3, AH)
K.box('white', 0.0, -CWD, NX1, CWD, AH - 0.1, CHH)
for s in (-1, 1):
    K.prism_x('tiles', 0.4, NX1 - 1.0, [(s * (AW + 0.9), AH - 0.25), (s * (CWD - 0.05), AH + 6.6), (s * (CWD - 0.05), AH + 7.2), (s * (AW + 0.9), AH + 0.35)])
K.prism_x('tiles', 0.4, NX1, [(-CWD - 0.9, CHH - 0.3), (CWD + 0.9, CHH - 0.3), (0.0, RIDGE)])
NAVE = [(0.0, -AW), (NX1, -AW), (NX1, AW), (0.0, AW)]
K.plinth('white', NAVE, h=1.3, out=0.4)
K.cornice('white', NAVE, AH + 0.3, out=1.0, h=1.3)
K.cornice('white', [(0.0, -CWD), (NX1, -CWD), (NX1, CWD), (0.0, CWD)], CHH + 0.3, out=0.8, h=1.0)
K.arch_frieze(0.6, -AW, NX1 - 1.0, -AW, AH - 1.05, 42, h=0.9, role='white', recess='green')
K.arch_frieze(0.6, -CWD, NX1 - 1.0, -CWD, CHH - 0.75, 42, h=0.8, role='white', recess='green')
course(0.3, -AW, 84.0, -AW, 1.45, 0.5)
course(0.3, -AW, 84.0, -AW, 11.1, 0.6)
BAY = NX1 / 4
for k in range(4):                                # the south aisle's four bays
    xa, xb = k * BAY, (k + 1) * BAY
    if k:
        lesene(xa, -AW, 0.0, -1.0, -0.2, AH - 1.2, 2.6, out=0.8)
    a0, b0 = (1.2 if k == 0 else xa + 1.7), (xb - 1.7 if k < 3 else 82.6)
    xm = (a0 + b0) / 2
    if k == 3:                                    # the Porta dei Canonici
        K.portal(xm, -AW, 0.0, 3.0, 7.0, 0.0, -1.0, orders=3, shape='pointed', frame='white', inner='green', door='bronze', gable=4.0, crockets='white')
        lunette(xm, -AW, 0.0, -1.0, 0.0, 3.0, 7.0)
        panels(a0, -AW, xm - 3.6, -AW, 2.0, 8.6, 1, ['lozenge'])
        panels(xm + 3.6, -AW, b0, -AW, 2.0, 8.6, 1, ['lozenge'])
    else:
        panels(a0, -AW, b0, -AW, 2.0, 8.6, 3, ['lozenge', 'rect', 'lozenge'])
    gwin(xm, -AW, 0.0, -1.0, 12.9, 3.2, 8.2)
    panels(a0, -AW, xm - 3.3, -AW, 12.3, 9.6, 1, ['disc'])
    panels(xm + 3.3, -AW, b0, -AW, 12.3, 9.6, 1, ['disc'])
    roundel(xm, -CWD, 0.0, -1.0, 33.6, 1.3)       # the clerestory's oculus between its panels
    panels(xa + 0.6, -CWD, xm - 2.4, -CWD, 31.4, 4.3, 2, ['rect', 'lozenge'])
    panels(xm + 2.4, -CWD, xb - 0.6, -CWD, 31.4, 4.3, 2, ['lozenge', 'rect'])

# ------------------------------------------------------------------ the west facade (its face at x -2.8 in the middle, -2.2 at the sides)
FX, FS = -2.8, -2.2
K.box('white', FX, -8.5, 0.3, 8.5, -0.3, 43.0)
K.prism_x('white', -2.6, 0.3, [(-8.5, 42.95), (8.5, 42.95), (0.0, 50.5)])
for s in (-1, 1):
    K.box('white', FS, min(s * 8.4, s * 21.5), 0.3, max(s * 8.4, s * 21.5), -0.3, 33.4)
    K.cornice('white', [(FS, min(s * 8.5, s * 21.5)), (0.3, min(s * 8.5, s * 21.5)), (0.3, max(s * 8.5, s * 21.5)), (FS, max(s * 8.5, s * 21.5))], 33.4, out=0.8, h=1.0)
    K.parapet([(FS - 0.4, s * 9.9), (FS - 0.4, s * 19.6)], 33.4, h=1.1, spacing=0.8, role='white')
K.cornice('white', [(FX, -8.5), (0.3, -8.5), (0.3, 8.5), (FX, 8.5)], 43.0, out=0.8, h=1.0)
K.plinth('white', [(FS, -21.5), (0.3, -21.5), (0.3, 21.5), (FS, 21.5)], h=ZD + 1.1, out=0.3)
for y, w, top, ph, pw in ((-8.5, 2.8, 44.6, 9.0, 2.2), (8.5, 2.8, 44.6, 9.0, 2.2), (-20.6, 2.0, 34.6, 6.6, 1.8), (20.6, 2.0, 34.6, 6.6, 1.8)):
    x0 = FX if abs(y) < 10 else FS                 # the buttresses, faceted, rising into pinnacles
    d, c = (1.8 if abs(y) < 10 else 1.6), w / 2 - 0.5
    K.solid('white', [(x0 + 0.2, y - w / 2), (x0 - d + 0.5, y - w / 2), (x0 - d, y - c), (x0 - d, y + c), (x0 - d + 0.5, y + w / 2), (x0 + 0.2, y + w / 2)], -0.3, top)
    K.box('white', x0 - d - 0.25, y - c - 0.25, x0 - d + 0.6, y + c + 0.25, top - 0.7, top)
    K.pinnacle(x0 - d / 2, y, top, ph, pw, shaft='white', top='white', crockets='white')
    z = ZD + 1.4
    while z + 3.6 < top - 1.0:
        panel(x0 - d, y, -1.0, 0.0, z, 2 * c - 0.1, 3.4, ('rect', 'lozenge')[int(z / 4) % 2])
        z += 4.3
# the central bay: its portal, the niches, the great rose, the busts' gallery, the gable and its tondo
K.portal(FX, 0.0, ZD, 5.4, 11.6, -1.0, 0.0, orders=4, shape='pointed', frame='white', inner='green', door='bronze', gable=6.4, crockets='white')
lunette(FX, 0.0, -1.0, 0.0, ZD, 5.4, 11.6)
for y in (-6.0, 6.0):
    panel(FX, y, -1.0, 0.0, ZD + 0.8, 1.9, 11.6, 'lozenge')
course(FX, 7.1, FX, -7.1, 21.6, 0.6)
niches(FX, 7.1, FX, -7.1, 6, 22.7, 1.3, 3.3)
course(FX, 7.1, FX, -7.1, 26.6, 0.6)
panel(FX, 0.0, -1.0, 0.0, 27.6, 11.6, 10.4, 'none')
K.relief('green', FX, 0.0, -1.0, 0.0, -0.05, 0.27, ngon(32, 4.9, 32.8))
K.rose(FX - 0.6, 0.0, 32.8, 3.9, -1.0, 0.0, WHITE, M['window'], spokes=16, name='fdRose')
course(FX, 7.1, FX, -7.1, 38.4, 0.5)
niches(FX, 7.1, FX, -7.1, 7, 39.5, 1.0, 2.2, 'round')
K.relief('green', -2.6, 0.0, -1.0, 0.0, -0.05, 0.2, ngon(24, 2.3, 46.4))
K.relief('pink', -2.6, 0.0, -1.0, 0.0, -0.05, 0.28, ngon(24, 1.75, 46.4))
K.relief('white', -2.6, 0.0, -1.0, 0.0, -0.05, 0.36, ngon(24, 1.1, 46.4))
for t in (0.15, 0.32, 0.49, 0.66, 0.83):          # crockets up the gable's edges, its finial
    for s in (-1, 1):
        K.blob('white', -3.0, s * 8.5 * (1 - t), 43.3 + 7.2 * t, 0.42)
K.blob('white', -3.0, 0.0, 51.0, 0.7, 1.5)
# the side bays: their portals, a register of panels, the niches, the small roses
for s in (-1, 1):
    yc, ya, yb = s * 14.75, s * 19.6, s * 9.9
    K.portal(FS, yc, ZD, 3.2, 8.0, -1.0, 0.0, orders=3, shape='pointed', frame='white', inner='green', door='bronze', gable=4.2, crockets='white')
    lunette(FS, yc, -1.0, 0.0, ZD, 3.2, 8.0)
    for dy in (-4.05, 4.05):
        panel(FS, yc + dy, -1.0, 0.0, ZD + 0.8, 1.3, 9.4, 'disc')
    hi, lo = max(ya, yb), min(ya, yb)
    panels(FS, hi, FS, lo, 15.4, 5.4, 3, ['lozenge', 'rect', 'lozenge'])
    course(FS, hi, FS, lo, 21.6, 0.6)
    niches(FS, hi, FS, lo, 3, 22.7, 1.3, 3.3)
    course(FS, hi, FS, lo, 26.6, 0.6)
    panel(FS, yc, -1.0, 0.0, 27.4, 5.6, 5.2, 'none')
    K.relief('green', FS, yc, -1.0, 0.0, -0.05, 0.27, ngon(24, 2.15, 30.0))
    K.rose(FS - 0.6, yc, 30.0, 1.6, -1.0, 0.0, WHITE, M['window'], spokes=12, name=f'fdRoseSide{s}')

# ------------------------------------------------------------------ the octagon, its sacristies, tribunes and exedrae
OC = (109.0, 0.0)


def octagon(apothem, c=OC):
    rc = apothem / C8
    return [(c[0] + rc * math.cos(math.radians(22.5 + 45 * k)), c[1] + rc * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


OCT = octagon(27.0)
K.solid('white', OCT, -0.3, 40.0)
K.cornice('white', OCT, 40.3, out=1.0, h=1.2)
for k in range(8):
    (x0, y0), (x1, y1) = OCT[k], OCT[(k + 1) % 8]
    if seen((y1 - y0) / math.hypot(x1 - x0, y1 - y0), -(x1 - x0) / math.hypot(x1 - x0, y1 - y0)):
        K.arch_frieze(x0, y0, x1, y1, 39.2, 12, h=0.8, role='white', recess='green')
for sy in (-1, 1):                                 # the sacristies and corner rooms between the arms
    for x0, x1 in ((84.0, 96.0), (122.5, 134.0)):
        y0, y1 = sorted((sy * 27.5, sy * (11.0 if x0 < 100 else 13.5)))
        K.box('white', x0, y0, x1, y1, -0.3, 21.0)
        K.cornice('white', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 21.3, out=0.7, h=0.9)
        K.hip('tiles', x0, y0, x1, y1, 21.0, 3.4, over=0.7)
        if sy < 0:
            xs0, xs1 = (x0, 95.0) if x0 < 100 else (123.0, x1)
            panels(xs0, y0, xs1, y0, 1.8, 7.4, 2, ['rect', 'lozenge'])
            course(xs0, y0, xs1, y0, 9.6, 0.5)
            for xw in ((xs0 + xs1) / 2,):
                gwin(xw, y0, 0.0, -1.0, 11.4, 2.0, 6.4)
            if x0 < 100:
                panels(x0, -21.5, x0, y0, 1.8, 7.4, 1, ['lozenge'])
for a in (45.0, 135.0, 225.0, 315.0):              # the four exedrae on the diagonals, over the sacristies
    f = math.radians(a)
    cx, cy = OC[0] + 27.0 * math.cos(f), OC[1] + 27.0 * math.sin(f)
    arc = [(cx + 5.2 * math.cos(f - math.pi / 2 + math.pi * k / 8), cy + 5.2 * math.sin(f - math.pi / 2 + math.pi * k / 8)) for k in range(9)]
    out = arc + [(arc[-1][0] - 1.5 * math.cos(f), arc[-1][1] - 1.5 * math.sin(f)), (arc[0][0] - 1.5 * math.cos(f), arc[0][1] - 1.5 * math.sin(f))]
    K.solid('white', out, 21.4, 33.0)
    K.cornice('white', out, 33.3, out=0.6, h=0.8)
    K.polygon_roof('tiles', offset_outline(out, 0.55), (cx - 0.6 * math.cos(f), cy - 0.6 * math.sin(f), 37.2), 33.2)
    for k in range(1, 8, 2):
        t = f - math.pi / 2 + math.pi * (k + 0.5) / 8
        c, s_ = math.cos(t), math.sin(t)
        if seen(c, s_):
            K.opening('white', cx + 5.0 * c, cy + 5.0 * s_, 24.6, 2.1, 6.4, c, s_, 'round', 0.3)
            K.opening('green', cx + 5.0 * c, cy + 5.0 * s_, 25.0, 1.4, 5.6, c, s_, 'round', 0.42)


def tribune(fd, k):
    """A tribune: five faces of an octagon, its pointed windows and panels, a tiled roof rising to the octagon and a
    small dome with its lantern on it."""
    f = math.radians(fd)
    dx, dy, lx, ly = math.cos(f), math.sin(f), -math.sin(f), math.cos(f)

    def pt(d, l):
        return (OC[0] + dx * d + lx * l, OC[1] + dy * d + ly * l)
    rr = 14.0 / C8
    outline = [pt(21.0, -14.0)] + [pt(31.0 + rr * math.cos(math.radians(t)), rr * math.sin(math.radians(t))) for t in (-67.5, -22.5, 22.5, 67.5)] + [pt(21.0, 14.0)]
    K.solid('white', outline, -0.3, 27.0)
    K.plinth('white', outline, h=1.3, out=0.4)
    K.cornice('white', outline, 27.3, out=1.0, h=1.3)
    K.polygon_roof('tiles', offset_outline(outline, 1.1), (*pt(27.0, 0.0), 36.6), 27.1)
    for j in range(len(outline) - 1):
        (x0, y0), (x1, y1) = outline[j], outline[j + 1]
        L, ux, uy = along(x0, y0, x1, y1)
        nx, ny = uy, -ux
        if not seen(nx, ny):
            continue
        if j == 0 or j == len(outline) - 2:       # the side faces: only their part clear of the sacristies
            a = 6.6 if j == 0 else 0.0
            x0, y0, x1, y1 = (x0 + ux * a, y0 + uy * a, x1, y1) if j == 0 else (x0, y0, x1 - ux * 6.6, y1 - uy * 6.6)
            L = math.hypot(x1 - x0, y1 - y0)
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        K.arch_frieze(x0, y0, x1, y1, 26.0, 8, h=0.8, role='white', recess='green')
        lesene(x1, y1, nx, ny, -0.2, 25.0, 1.6, out=0.6)
        gwin(xm, ym, nx, ny, 12.6, 2.4, 9.0)
        course(x0, y0, x1, y1, 1.45, 0.5)
        course(x0, y0, x1, y1, 10.9, 0.6)
        panels(x0, y0, x0 + ux * (L / 2 - 2.6), y0 + uy * (L / 2 - 2.6), 2.0, 8.2, 1, ['lozenge'])
        panels(xm + ux * 2.6, ym + uy * 2.6, x1, y1, 2.0, 8.2, 1, ['lozenge'])
        panels(x0, y0, x1, y1, 22.6, 2.4, 3, ['rect', 'star', 'rect'])
    cx, cy = pt(34.0, 0.0)
    K.dome(cx, cy, 32.6, 3.4, 3.4, TILES, ribs=8, rib_mat=WHITE, drum=3.2, drum_mat=WHITE, cornice_mat=WHITE, drum_windows=6, frame='white',
           glass='glass', lantern_mat=WHITE, finial='ball', finial_mat=M['gold'], name=f'fdTribuneDome{k}')


for k, fd in enumerate((270.0, 0.0, 90.0)):
    tribune(fd, k)

# ------------------------------------------------------------------ the drum
DRUM = octagon(26.4)
DZ0, DZ1 = 39.9, 55.5
K.solid('white', DRUM, DZ0, DZ1)
K.band('green', DRUM, 43.2, 43.8, 0.3)
K.band('green', DRUM, 52.8, 53.4, 0.3)
K.cornice('white', DRUM, DZ1 + 0.3, out=1.2, h=1.4)
for k in range(8):
    (x0, y0), (x1, y1) = DRUM[k], DRUM[(k + 1) % 8]
    L, ux, uy = along(x0, y0, x1, y1)
    nx, ny = uy, -ux
    lesene(x0, y0, (x0 - OC[0]) / 26.4 * C8, (y0 - OC[1]) / 26.4 * C8, 40.6, 54.6, 1.8, out=0.5)
    if not seen(nx, ny):
        continue
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    K.arch_frieze(x0, y0, x1, y1, 54.6, 12, h=0.8, role='white', recess='green')
    panel(xm, ym, nx, ny, 44.1, 9.0, 8.4, 'none')
    roundel(xm, ym, nx, ny, 48.3, 2.4, inner='dark')
    for sgn in (-1, 1):
        panel(xm + ux * sgn * 7.0, ym + uy * sgn * 7.0, nx, ny, 44.1, 3.4, 8.4, 'lozenge')
    panels(x0, y0, x1, y1, 40.5, 2.4, 3, ['rect', 'star', 'rect'])

# ------------------------------------------------------------------ the dome: tiles between eight broad white ribs
DR0 = 26.4 / C8 - 0.2
DOME = [(DR0, 55.3)]
for j in range(17):
    a = math.radians(58.0 * j / 16)
    DOME.append((DR0 * (1.0 - 0.84 * (1 - math.cos(a)) / (1 - math.cos(math.radians(58.0)))), 56.0 + 35.0 * math.sin(a) / math.sin(math.radians(58.0))))
ALIGN = Matrix.Translation(PL.p(*OC)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(*OC))
lathe('fdDome', TILES, [(r * S, (z - 55.3) * S) for r, z in DOME], PL.p(OC[0], OC[1], 55.3), segs=8, smooth=False, matrix=ALIGN)
RIBS = bmesh.new()
for k in range(8):
    a = math.radians(22.5 + 45 * k)
    ca, sa, ta, tb = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    sec = []
    for r, z in DOME[1:]:
        ring = []
        for dr, dt in ((1.0, 1.5), (1.0, -1.5), (-0.9, -1.5), (-0.9, 1.5)):
            rr = r + dr
            ring.append(RIBS.verts.new(PL.p(OC[0] + ca * rr + ta * dt, OC[1] + sa * rr + tb * dt, z)))
        sec.append(ring)
    for s0, s1 in zip(sec, sec[1:]):
        for i in range(4):
            RIBS.faces.new((s0[i], s0[(i + 1) % 4], s1[(i + 1) % 4], s1[i]))
    RIBS.faces.new(sec[0])
    RIBS.faces.new(list(reversed(sec[-1])))
finish('fdRibs', RIBS, WHITE, smooth_sides=False)
# the lantern: its base, the arched openings between eight buttresses, the cornice, the fluted cone, ball and cross
LZ = DOME[-1][1]
lathe('fdLanternBase', WHITE, [(5.6 * S, 0.0), (5.6 * S, 1.4 * S), (4.4 * S, 1.6 * S)], PL.p(OC[0], OC[1], LZ - 0.6), segs=8, matrix=ALIGN)
lathe('fdLantern', WHITE, [(3.7 * S, 0.0), (3.7 * S, 9.6 * S)], PL.p(OC[0], OC[1], LZ + 0.9), segs=8, matrix=ALIGN)
lathe('fdLanternCornice', WHITE, [(4.5 * S, 0.0), (4.5 * S, 0.9 * S), (3.0 * S, 1.2 * S)], PL.p(OC[0], OC[1], LZ + 10.4), segs=8, matrix=ALIGN)
lathe('fdLanternCone', WHITE, [(3.3 * S, 0.0), (2.2 * S, 3.0 * S), (0.9 * S, 6.2 * S), (0.35 * S, 7.6 * S)], PL.p(OC[0], OC[1], LZ + 11.5), segs=16)
for k in range(8):
    a = math.radians(45 * k)
    c, s_ = math.cos(a), math.sin(a)
    K.opening('dark', OC[0] + 3.42 * c, OC[1] + 3.42 * s_, LZ + 2.2, 1.5, 6.0, c, s_, 'round', 0.3)
    b = math.radians(22.5 + 45 * k)
    cb, sb = math.cos(b), math.sin(b)
    K.side_prism('white', OC[0] + 3.7 * cb, OC[1] + 3.7 * sb, cb, sb, 0.8, [(-0.3, LZ + 0.9), (2.2, LZ + 0.9), (2.2, LZ + 2.4), (0.5, LZ + 8.6), (0.5, LZ + 10.4), (-0.3, LZ + 10.4)])
    K.blob('white', OC[0] + 5.6 * cb, OC[1] + 5.6 * sb, LZ + 2.6, 0.55)
lathe('fdBall', M['gold'], [(0.0, 0.0), (1.1 * S, 0.35 * S), (1.2 * S, 1.2 * S), (0.0, 2.4 * S)], PL.p(OC[0], OC[1], LZ + 19.0), segs=16, smooth=True)
bar('fdCrossV', M['gold'], PL.p(OC[0], OC[1], LZ + 21.2), PL.p(OC[0], OC[1], LZ + 24.4), 0.35 * S)
bar('fdCrossH', M['gold'], PL.p(OC[0], OC[1] - 1.1, LZ + 23.3), PL.p(OC[0], OC[1] + 1.1, LZ + 23.3), 0.35 * S)

# ------------------------------------------------------------------ Giotto's campanile, at the facade's south-west corner
CX, CY, H2, CT = 5.0, -32.7, 7.225, 82.9
SQ = [(CX - H2, CY - H2), (CX + H2, CY - H2), (CX + H2, CY + H2), (CX - H2, CY + H2)]
K.solid('white', SQ, -0.3, CT)
for px, py in SQ:                                   # the octagonal piers at its corners
    K.solid('white', [(px + 1.55 * math.cos(math.radians(22.5 + 45 * j)), py + 1.55 * math.sin(math.radians(22.5 + 45 * j))) for j in range(8)], -0.3, 81.8)
K.plinth('white', SQ, h=1.2, out=0.5)
K.cornice('white', SQ, CT, out=2.6, h=1.8)
K.parapet([(CX - H2 - 2.2, CY - H2 - 2.2), (CX + H2 + 2.2, CY - H2 - 2.2), (CX + H2 + 2.2, CY + H2 + 2.2), (CX - H2 - 2.2, CY + H2 + 2.2)], CT, closed=True, h=1.6,
          spacing=0.9, role='white')
for (x0, y0), (x1, y1) in ((SQ[3], SQ[0]), (SQ[0], SQ[1])):        # its west and south faces
    L, ux, uy = along(x0, y0, x1, y1)
    nx, ny = uy, -ux
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    a0x, a0y, a1x, a1y = x0 + ux * 1.6, y0 + uy * 1.6, x1 - ux * 1.6, y1 - uy * 1.6
    for z in (1.3, 10.8, 19.7, 31.5, 45.3, 58.9):
        course(a0x, a0y, a1x, a1y, z, 0.65)
    for j in range(5):                              # the hexagons, the lozenges
        u = -4.4 + 2.2 * j
        K.relief('green', xm + ux * u, ym + uy * u, nx, ny, -0.05, 0.16, ngon(6, 1.05, 6.2, a0=math.pi / 2))
        K.relief('pink', xm + ux * u, ym + uy * u, nx, ny, -0.05, 0.24, ngon(6, 0.76, 6.2, a0=math.pi / 2))
        K.relief('white', xm + ux * u, ym + uy * u, nx, ny, -0.05, 0.16, diamond(0.95, 1.7, 15.5))
        K.relief('blue', xm + ux * u, ym + uy * u, nx, ny, -0.05, 0.24, diamond(0.7, 1.3, 15.5))
    course(a0x, a0y, a1x, a1y, 9.0, 0.3, role='pink', out=0.22)
    course(a0x, a0y, a1x, a1y, 12.0, 0.3, role='pink', out=0.22)
    niches(a0x, a0y, a1x, a1y, 4, 21.6, 1.5, 7.0)
    course(a0x, a0y, a1x, a1y, 32.4, 0.4, role='pink', out=0.22)
    for u in (-2.9, 2.9):                           # the windows growing storey by storey
        gwin(xm + ux * u, ym + uy * u, nx, ny, 35.0, 2.1, 7.4, glass='dark')
        gwin(xm + ux * u, ym + uy * u, nx, ny, 48.0, 2.3, 8.6, glass='dark')
    gwin(xm, ym, nx, ny, 62.4, 4.4, 14.6, lights=3, glass='dark')
    K.relief('white', xm, ym, nx, ny, -0.05, 0.45, [(-4.4, 78.3), (4.4, 78.3), (0.0, 80.8)])
    K.relief('green', xm, ym, nx, ny, -0.05, 0.52, [(-3.2, 78.6), (3.2, 78.6), (0.0, 80.4)])
    for u in (-4.75, 4.75):
        for z in (60.4, 66.6, 72.8):
            panel(xm + ux * u, ym + uy * u, nx, ny, z, 1.3, 5.6, ('rect', 'lozenge')[int(z) % 2])
    K.arch_frieze(a0x, a0y, a1x, a1y, 81.6, 9, h=0.9, role='white', recess='green')

# ------------------------------------------------------------------ the Baptistery
BC, BA = (WEST + 12.8, 0.0), 12.8
BAP = octagon(BA, BC)
K.solid('step', offset_outline(BAP, 2.2), -0.3, 0.35)
K.solid('step', offset_outline(BAP, 1.1), 0.34, 0.7)
K.solid('white', BAP, 0.5, 26.0)
K.band('green', BAP, 10.9, 11.5, 0.35)
K.band('green', BAP, 20.3, 20.9, 0.35)
K.band('green', BAP, 22.0, 22.5, 0.2)
K.band('green', BAP, 23.6, 24.1, 0.2)
K.cornice('white', BAP, 26.0, out=0.9, h=1.0)
K.polygon_roof('step', offset_outline(BAP, 0.7), (BC[0], BC[1], 31.8), 25.95)
for k in range(8):
    (x0, y0), (x1, y1) = BAP[k], BAP[(k + 1) % 8]
    L, ux, uy = along(x0, y0, x1, y1)
    nx, ny = uy, -ux
    cnx, cny = (x0 - BC[0]) / (BA / C8), (y0 - BC[1]) / (BA / C8)
    K.relief('white', x0, y0, cnx, cny, -0.2, 0.5, rect(1.7, 0.7, 25.0))      # the corner pilasters, striped
    if seen(cnx, cny):
        for z in range(1, 25, 2):
            K.relief('green', x0, y0, cnx, cny, -0.2, 0.58, rect(1.7, z + 0.2, 0.75))
    if not seen(nx, ny):
        continue
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for u in (-1.6, 1.6):
        K.relief('green', xm + ux * u, ym + uy * u, nx, ny, -0.2, 0.32, rect(0.45, 0.9, 9.8))
    for j, u in enumerate((-3.15, 0.0, 3.15)):
        bx, by = xm + ux * u, ym + uy * u
        if j == 1 and abs(ny + 1.0) < 0.01:          # the south doors in their frame
            K.opening('white', bx, by, 0.7, 2.7, 8.6, nx, ny, 'rect', 0.3)
            K.opening('mosaic', bx, by, 0.7, 2.0, 7.8, nx, ny, 'rect', 0.38)
        else:
            panel(bx, by, nx, ny, 1.4, 2.4, 8.6, 'grect')
        K.opening('green', bx, by, 12.0, 2.6, 7.6, nx, ny, 'round', 0.3)      # the middle storey's arcade
        K.opening('white', bx, by, 12.3, 2.0, 6.9, nx, ny, 'round', 0.4)
        if j == 1:
            K.window(bx, by, 14.6, 1.0, 2.4, nx, ny, shape='rect', frame='white', glass='dark', sill=True, hood='pediment', bars=False, depth=0.55)
        else:
            K.relief('green', bx, by, nx, ny, -0.05, 0.48, rect(0.9, 14.4, 2.8))
    panels(x0 + ux * 0.9, y0 + uy * 0.9, x1 - ux * 0.9, y1 - uy * 0.9, 22.55, 1.0, 4, ['grect'], gap=0.4)
ALB = Matrix.Translation(PL.p(*BC)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(*BC))
lathe('fdBapLantern', WHITE, [(2.3 * S, 0.0), (2.3 * S, 4.0 * S)], PL.p(BC[0], BC[1], 30.8), segs=8, matrix=ALB)
lathe('fdBapLanternTop', WHITE, [(2.8 * S, 0.0), (2.8 * S, 0.5 * S), (1.6 * S, 0.8 * S), (0.3 * S, 3.0 * S)], PL.p(BC[0], BC[1], 34.8), segs=8, matrix=ALB)
for k in range(8):
    a = math.radians(45 * k)
    K.opening('dark', BC[0] + 2.12 * math.cos(a), BC[1] + 2.12 * math.sin(a), 31.6, 0.8, 2.4, math.cos(a), math.sin(a), 'round', 0.3)
lathe('fdBapBall', M['gold'], [(0.0, 0.0), (0.5 * S, 0.2 * S), (0.55 * S, 0.6 * S), (0.0, 1.1 * S)], PL.p(BC[0], BC[1], 37.7), segs=12, smooth=True)

# ------------------------------------------------------------------ people about the piazza
spots = [(-12.0, -8.0), (-10.5, 4.0), (-13.5, 12.0), (-9.0, -15.5), (-11.0, 18.0), (-6.5, -3.0, ZD), (-6.2, 9.5, ZD), (-14.0, -1.0),
         (-22.0, -17.0), (-30.0, -18.0), (-36.0, -12.0), (-18.0, -22.0), (-25.0, 17.5), (-8.0, -30.0), (-10.5, -40.0), (16.0, -43.0),
         (22.0, -27.0), (31.0, -25.5), (40.0, -27.5), (52.0, -24.5), (60.0, -27.0), (71.0, -26.0), (77.5, -24.0), (101.0, -40.0),
         (90.0, -31.0), (-4.0, -45.0), (-20.0, -30.0), (12.0, -24.6), (0.0, -60.0), (3.0, -62.0), (20.0, -55.0), (35.0, -70.0), (38.0, -68.5),
         (55.0, -60.0), (70.0, -75.0), (80.0, -55.0), (-15.0, -55.0), (-25.0, -45.0), (45.0, -48.0), (95.0, -62.0), (120.0, -52.0)]
K.people(spots, PL.people_scale(1.5), seed=1296)

K.build(MATS, 'fd')
render('florence-duomo')
