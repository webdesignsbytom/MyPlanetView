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
# white pyramid roof and lantern. People about the piazza. Every frame, inlay, order, cornice and tracery stands in
# relief, its depth drawn larger than life so it reads at the map's size. The saints in the niches are the scanned
# St John of Nepomuk in _sources/nepomuk/ (CC0) and the scanned Madonnina in _sources/madonnina/ (UBICA.srl, CC BY 4.0).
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


# ------------------------------------------------------------------ the marble skin, in relief: depths in metres off the wall
def rect(w, z0, h, u=0.0):
    return [(u - w / 2, z0), (u + w / 2, z0), (u + w / 2, z0 + h), (u - w / 2, z0 + h)]


def ngon(n, r, zc, u=0.0, a0=0.0):
    return [(u + r * math.cos(a0 + 2 * math.pi * k / n), zc + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def diamond(a, b, zc, u=0.0):
    return [(u, zc - b), (u + a, zc), (u, zc + b), (u - a, zc)]


def along(x0, y0, x1, y1):
    L = math.hypot(x1 - x0, y1 - y0)
    return L, (x1 - x0) / L, (y1 - y0) / L


def R(role, x, y, nx, ny, d1, pts, d0=-0.05):
    """A shape on a wall, (u, z) points, standing out from the wall to d1 metres."""
    K.relief(role, x, y, nx, ny, d0, d1, pts)


def frame(role, x, y, nx, ny, outer, inner, d1, d0=-0.05):
    """A raised frame between two outlines with matching corners (a ring, a moulded border)."""
    n = len(outer)
    for k in range(n):
        j = (k + 1) % n
        R(role, x, y, nx, ny, d1, [outer[k], outer[j], inner[j], inner[k]], d0)


def curve(kind, w, zs, rise, n=8):
    """An arch's curve from its left spring over the top to its right, (u, z) points: 'pointed' two arcs
    meeting at the apex, 'round' a half circle (an ellipse if rise is not w / 2)."""
    if kind == 'round':
        return [(w / 2 * math.cos(math.pi - math.pi * k / (2 * n)), zs + rise * math.sin(math.pi - math.pi * k / (2 * n))) for k in range(2 * n + 1)]
    rad = (w * w / 4 + rise * rise) / w
    cx = -w / 2 + rad
    ta = math.acos(max(-1.0, min(1.0, -cx / rad)))
    left = [(cx + rad * math.cos(math.pi - (math.pi - ta) * k / n), zs + rad * math.sin(math.pi - (math.pi - ta) * k / n)) for k in range(n + 1)]
    return left + [(-u, z) for u, z in reversed(left[:-1])]


def arch_shape(kind, w, z0, zs, rise):
    return [(-w / 2, z0)] + curve(kind, w, zs, rise) + [(w / 2, z0)]


def order(role, x, y, nx, ny, wo, wi, z0, zs, ro, ri, kind, d1):
    """One order of an arch standing out to d1: its two jambs from z0 to the springs at zs, the band over."""
    if zs - z0 > 0.01:
        R(role, x, y, nx, ny, d1, [(-wo / 2, z0), (-wi / 2, z0), (-wi / 2, zs), (-wo / 2, zs)])
        R(role, x, y, nx, ny, d1, [(wi / 2, z0), (wo / 2, z0), (wo / 2, zs), (wi / 2, zs)])
    co, ci = curve(kind, wo, zs, ro), curve(kind, wi, zs, ri)
    for k in range(len(co) - 1):
        R(role, x, y, nx, ny, d1, [co[k], co[k + 1], ci[k + 1], ci[k]])


def panel(x, y, nx, ny, z0, w, h, motif='rect', out=0.0):
    """A panel of the marble skin: a raised green frame, the white field sunk inside it, and an inlay
    standing on the field: 'rect' a pink panel, 'lozenge' a pink diamond, 'disc' a pink roundel in a
    green ring, 'star' a green diamond on a pink panel, 'grect' a green panel (the Baptistery's)."""
    if not seen(nx, ny):
        return
    f = max(0.3, min(0.9, 0.16 * min(w, h)))
    inner = rect(w - 2 * f, z0 + f, h - 2 * f)
    frame('green', x, y, nx, ny, rect(w, z0, h), inner, out + 0.8)
    R('white', x, y, nx, ny, out + 0.3, inner)
    iw, ih, zc = w - 2 * f, h - 2 * f, z0 + h / 2
    if motif == 'rect':
        R('pink', x, y, nx, ny, out + 0.55, rect(iw * 0.6, zc - ih * 0.3, ih * 0.6))
    elif motif == 'grect':
        R('green', x, y, nx, ny, out + 0.55, rect(iw * 0.56, zc - ih * 0.28, ih * 0.56))
    elif motif == 'lozenge':
        R('pink', x, y, nx, ny, out + 0.55, diamond(iw * 0.42, ih * 0.42, zc))
    elif motif == 'disc':
        r = min(iw, ih) * 0.4
        frame('green', x, y, nx, ny, ngon(20, r, zc), ngon(20, r * 0.7, zc), out + 0.7)
        R('pink', x, y, nx, ny, out + 0.5, ngon(20, r * 0.7, zc))
    elif motif == 'star':
        R('pink', x, y, nx, ny, out + 0.5, rect(iw * 0.66, zc - ih * 0.33, ih * 0.66))
        R('green', x, y, nx, ny, out + 0.7, diamond(iw * 0.27, ih * 0.27, zc))


def panels(x0, y0, x1, y1, z0, h, n, motifs, gap=0.6, out=0.0):
    """n panels side by side along a wall face from (x0, y0) to (x1, y1), its normal to the right of that line."""
    L, ux, uy = along(x0, y0, x1, y1)
    if not seen(uy, -ux):
        return
    w = (L - gap * (n + 1)) / n
    for k in range(n):
        s = gap + w / 2 + k * (w + gap)
        panel(x0 + ux * s, y0 + uy * s, uy, -ux, z0, w, h, motifs[k % len(motifs)], out)


def course(x0, y0, x1, y1, z, h=0.6, role='green', out=1.0, drip=True):
    """A string course of coloured marble standing out along a wall face, a white drip moulding over it."""
    L, ux, uy = along(x0, y0, x1, y1)
    if seen(uy, -ux):
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        R(role, xm, ym, uy, -ux, out, rect(L, z, h), -0.2)
        if drip:
            R('white', xm, ym, uy, -ux, out + 0.3, rect(L, z + h, 0.28), -0.2)


def lesene(x, y, nx, ny, z0, z1, w, out=1.5):
    """A white pilaster standing proud, a green strip raised up its face, and its capital."""
    if not seen(nx, ny):
        return
    R('white', x, y, nx, ny, out, rect(w, z0, z1 - z0 - 0.7), -0.2)
    R('white', x, y, nx, ny, out + 0.45, rect(w + 0.6, z1 - 0.7, 0.7), -0.2)
    R('green', x, y, nx, ny, out + 0.2, rect(w * 0.36, z0 + 0.9, z1 - z0 - 2.5), -0.2)


def gwin(x, y, nx, ny, z, w, h, lights=2, glass='glass', out=0.0):
    """A pointed window sunk in its orders: the glass at the back, a white and a green order and a white
    hood mould stepping out round it, a sill; mullions and a tracery head with an oculus in relief."""
    if not seen(nx, ny):
        return
    rise = 0.62 * w
    zs = z + h - rise
    R(glass, x, y, nx, ny, out + 0.15, arch_shape('pointed', w, z, zs, rise))
    order('white', x, y, nx, ny, w + 1.0, w, z, zs, rise * (w + 1.0) / w, rise, 'pointed', out + 0.75)
    order('green', x, y, nx, ny, w + 2.0, w + 1.0, z, zs, rise * (w + 2.0) / w, rise * (w + 1.0) / w, 'pointed', out + 1.1)
    order('white', x, y, nx, ny, w + 2.6, w + 2.0, zs - 1.2, zs, rise * (w + 2.6) / w, rise * (w + 2.0) / w, 'pointed', out + 1.35)
    R('white', x, y, nx, ny, out + 1.25, rect(w + 2.8, z - 0.5, 0.5))
    if lights < 2:
        return
    mw = max(0.26, 0.07 * w)
    lw = (w - (lights - 1) * mw) / lights
    bottom = []
    for j in reversed(range(lights)):
        uc = -w / 2 + lw / 2 + j * (lw + mw)
        bottom += [(uc + u, zz) for u, zz in reversed(curve('pointed', lw, zs, 0.62 * lw))]
        if j:
            R('white', x - ny * (uc - lw / 2 - mw / 2), y + nx * (uc - lw / 2 - mw / 2), nx, ny, out + 0.55, rect(mw, z, zs - z))
    R('white', x, y, nx, ny, out + 0.5, curve('pointed', w, zs, rise) + bottom[1:-1])
    rc, zc = 0.13 * w, zs + 0.43 * w
    frame('white', x, y, nx, ny, ngon(16, rc, zc), ngon(16, rc * 0.6, zc), out + 0.72)
    R(glass, x, y, nx, ny, out + 0.58, ngon(16, rc * 0.6, zc))


def oculus(x, y, nx, ny, zc, r, inner='glass', out=0.0):
    """A round window sunk in a green ring and a white moulding stepping in to it."""
    if not seen(nx, ny):
        return
    frame('green', x, y, nx, ny, ngon(28, r + 1.2, zc), ngon(28, r + 0.6, zc), out + 1.2)
    frame('white', x, y, nx, ny, ngon(28, r + 0.6, zc), ngon(28, r, zc), out + 0.85)
    R(inner, x, y, nx, ny, out + 0.12, ngon(28, r, zc))


def rose3d(x, y, nx, ny, zc, r, spokes=16, out=0.0):
    """A rose window: rings stepping in to the glass, spokes of tracery from a hub, a ring across them."""
    if not seen(nx, ny):
        return
    rings = [r * 1.42, r * 1.27, r * 1.12, r]
    for (a, b), role, d in zip(zip(rings, rings[1:]), ('green', 'white', 'white'), (1.45, 1.15, 0.85)):
        frame(role, x, y, nx, ny, ngon(36, a, zc), ngon(36, b, zc), out + d)
    R('glass', x, y, nx, ny, out + 0.12, ngon(36, r, zc))
    hw = min(0.17, r * 0.06)
    for k in range(spokes):
        a = 2 * math.pi * (k + 0.5) / spokes
        c, s_ = math.cos(a), math.sin(a)
        p0, p1 = r * 0.3, r * 1.01
        R('white', x, y, nx, ny, out + 0.55, [(p0 * c - hw * s_, zc + p0 * s_ + hw * c), (p1 * c - hw * s_, zc + p1 * s_ + hw * c),
                                              (p1 * c + hw * s_, zc + p1 * s_ - hw * c), (p0 * c + hw * s_, zc + p0 * s_ - hw * c)])
    frame('white', x, y, nx, ny, ngon(36, r * 0.68, zc), ngon(36, r * 0.6, zc), out + 0.65)
    frame('white', x, y, nx, ny, ngon(20, r * 0.32, zc), ngon(20, r * 0.2, zc), out + 0.75)
    R('green', x, y, nx, ny, out + 0.45, ngon(20, r * 0.2, zc))


def niche(x, y, nx, ny, z, w, h, shape='pointed', out=0.0):
    """A niche: its green hollow at the back of a white arched frame standing out, a sill under it."""
    rise = 0.62 * w if shape == 'pointed' else w / 2
    zs = z + h - rise
    R('green', x, y, nx, ny, out + 0.12, arch_shape(shape, w, z, zs, rise))
    order('white', x, y, nx, ny, w + 0.8, w, z, zs, rise * (w + 0.8) / w, rise, shape, out + 1.0)
    R('white', x, y, nx, ny, out + 1.1, rect(w + 1.0, z - 0.35, 0.35))


def niches(x0, y0, x1, y1, n, z, w, h, shape='pointed', out=0.0):
    """A gallery of niches along a wall face."""
    L, ux, uy = along(x0, y0, x1, y1)
    if seen(uy, -ux):
        for k in range(n):
            t = L * (k + 0.5) / n
            niche(x0 + ux * t, y0 + uy * t, uy, -ux, z, w, h, shape, out)


def frieze(x0, y0, x1, y1, z, n, h=0.9, role='white', recess='green', d1=1.0):
    """A corbel table hanging under z: little round arches standing out on their corbels, their insides
    and the spandrels between in the recess colour, a band over them."""
    L, ux, uy = along(x0, y0, x1, y1)
    nx, ny = uy, -ux
    if not seen(nx, ny):
        return
    w = L / n
    R(recess, (x0 + x1) / 2, (y0 + y1) / 2, nx, ny, d1 * 0.3, rect(L, z - h, h), -0.2)
    for j in range(n):
        x, y = x0 + ux * w * (j + 0.5), y0 + uy * w * (j + 0.5)
        order(role, x, y, nx, ny, w, w - 0.36, z - h, z - w / 2, w / 2, w / 2 - 0.18, 'round', d1)
    R(role, (x0 + x1) / 2, (y0 + y1) / 2, nx, ny, d1 + 0.15, rect(L, z, 0.35), -0.2)


def portal3d(x, y, nx, ny, z, w, h, orders=3, gable=0.0, out=0.0, step=0.6, finial=True):
    """A doorway sunk in its orders: the bronze doors at the back under a white lintel and a gilt mosaic
    lunette; each order an arch stepping out further, white and green in turn, a colonnette and capital
    in each jamb; a crocketed gable over all, framed in green, with a rosette and a finial."""
    rise = 0.62 * w
    zs = z + h - rise
    R('bronze', x, y, nx, ny, out + 0.12, rect(w, z, zs - 0.6 - z))
    for s in (-1, 1):
        for k in range(3):
            hz = (zs - 0.6 - z - 0.9) / 3
            R('bronze', x, y, nx, ny, out + 0.26, rect(w / 2 - 0.5, z + 0.4 + k * (hz + 0.05), hz - 0.25, s * w / 4))
    R('white', x, y, nx, ny, out + 0.35, rect(w, zs - 0.6, 0.6))
    R('mosaic', x, y, nx, ny, out + 0.18, curve('pointed', w, zs, rise))
    d = out + 0.35
    for k in range(1, orders + 1):
        wi, wo = w + 2 * step * (k - 1), w + 2 * step * k
        ri, ro = rise + 1.1 * step * (k - 1), rise + 1.1 * step * k
        d = out + 0.35 + 0.45 * k
        role = 'white' if k % 2 else 'green'
        order(role, x, y, nx, ny, wo, wi, z, zs, ro, ri, 'pointed', d)
        for s in (-1, 1):
            u = s * (wi + wo) / 4
            R('white' if role == 'green' else 'pink', x, y, nx, ny, d + 0.2, rect(step * 0.42, z + 0.3, zs - z - 0.9, u))
            R('white', x, y, nx, ny, d + 0.3, rect(step * 0.8, zs - 0.6, 0.6, u))
    if not gable:
        return
    wO, rO = w + 2 * step * orders, rise + 1.1 * step * orders
    hw, za = wO / 2 + 0.5, zs + rO + gable
    R('white', x, y, nx, ny, out + 0.6, [(-hw, zs)] + curve('pointed', wO, zs, rO) + [(hw, zs), (0.0, za)])
    for s in (-1, 1):
        L = math.hypot(hw, za - zs)
        iu, iz = -s * (za - zs) / L * 0.6, -hw / L * 0.6
        zm = zs + iz + (za - zs) * (hw - abs(iu)) / hw                # where the moulding's inner edge meets the middle
        R('green', x, y, nx, ny, out + 0.95, [(s * hw, zs), (0.0, za), (0.0, zm), (s * hw + iu, zs + iz)])
        for t in (0.15, 0.32, 0.49, 0.66, 0.83):
            u, zz = s * hw * (1 - t), zs + (za - zs) * t
            K.blob('white', x - ny * u + nx * (out + 1.1), y + nx * u + ny * (out + 1.1), zz + 0.35, 0.4)
    if gable > 3.0:
        zc, rr = zs + rO + gable * 0.42, min(gable * 0.2, 1.2)
        frame('green', x, y, nx, ny, ngon(16, rr, zc), ngon(16, rr * 0.62, zc), out + 1.0)
        R('pink', x, y, nx, ny, out + 0.8, ngon(16, rr * 0.62, zc))
    if finial:
        K.blob('white', x + nx * (out + 0.7), y + ny * (out + 0.7), za + 0.4, 0.6, 1.6)


def corbels(x0, y0, x1, y1, z, n, out=1.8, h=1.4, w=0.5):
    """n corbels under z along a wall face, each sloping out to `out`."""
    L, ux, uy = along(x0, y0, x1, y1)
    nx, ny = uy, -ux
    if seen(nx, ny):
        for j in range(n):
            t = L * (j + 0.5) / n
            K.side_prism('white', x0 + ux * t, y0 + uy * t, nx, ny, w, [(-0.1, z - h), (0.5, z - h), (out, z - 0.4), (out, z), (-0.1, z)])


# ------------------------------------------------------------------ the sagrato before the facade
for k, (x0, hw, z1) in enumerate(((-8.2, 24.0, 0.32), (-7.0, 23.0, 0.64), (-5.8, 22.0, 0.96))):
    K.box('step', x0, -hw, -1.5, hw, z1 - 0.65, z1)
ZD = 0.96                                        # the doors' sills on the sagrato

# ------------------------------------------------------------------ the nave and aisles (x 0 to 85, the facade at x 0)
NX1, AW, AH, CWD, CHH, RIDGE = 85.0, 21.5, 24.0, 10.5, 37.0, 44.0
K.box('white', 0.0, -AW, NX1, AW, -0.3, AH)
K.box('white', 0.0, -CWD, NX1, CWD, AH - 0.1, CHH)
for s in (-1, 1):
    K.prism_x('tiles', 0.4, NX1 - 1.0, [(s * (AW + 2.2), AH - 0.25), (s * (CWD - 0.05), AH + 7.2), (s * (CWD - 0.05), AH + 7.8), (s * (AW + 2.2), AH + 0.35)])
K.prism_x('tiles', 0.4, NX1, [(-CWD - 1.9, CHH + 0.32), (CWD + 1.9, CHH + 0.32), (0.0, RIDGE)])
NAVE = [(0.0, -AW), (NX1, -AW), (NX1, AW), (0.0, AW)]
K.plinth('white', NAVE, h=1.3, out=1.0)
K.cornice('white', NAVE, AH + 0.3, out=2.2, h=1.6)
K.cornice('white', [(0.0, -CWD), (NX1, -CWD), (NX1, CWD), (0.0, CWD)], CHH + 0.3, out=1.8, h=1.3)
frieze(0.6, -AW, NX1 - 1.0, -AW, AH - 1.3, 40, h=1.1, d1=1.2)
frieze(0.6, -CWD, NX1 - 1.0, -CWD, CHH - 1.0, 40, h=1.0, d1=1.1)
course(0.3, -AW, 84.0, -AW, 1.6, 0.5)
course(0.3, -AW, 84.0, -AW, 11.1, 0.6)
BAY = NX1 / 4
for k in range(4):                                # the south aisle's four bays
    xa, xb = k * BAY, (k + 1) * BAY
    if k:
        lesene(xa, -AW, 0.0, -1.0, -0.2, AH - 2.4, 2.6, out=1.6)
    a0, b0 = (1.2 if k == 0 else xa + 1.7), (xb - 1.7 if k < 3 else 82.6)
    xm = (a0 + b0) / 2
    if k == 3:                                    # the Porta dei Canonici
        portal3d(xm, -AW, 0.0, -1.0, 0.0, 3.0, 7.4, orders=3, gable=1.5, finial=False)
        panels(a0, -AW, xm - 4.4, -AW, 2.6, 8.0, 1, ['lozenge'])
        panels(xm + 4.4, -AW, b0, -AW, 2.6, 8.0, 1, ['lozenge'])
    else:
        panels(a0, -AW, b0, -AW, 2.6, 8.0, 3, ['lozenge', 'rect', 'lozenge'])
    gwin(xm, -AW, 0.0, -1.0, 12.4, 3.0, 7.4)
    panels(a0, -AW, xm - 3.3, -AW, 12.4, 9.0, 1, ['disc'])
    panels(xm + 3.3, -AW, b0, -AW, 12.4, 9.0, 1, ['disc'])
    oculus(xm, -CWD, 0.0, -1.0, 32.6, 1.2)        # the clerestory's oculus between its panels
    panels(xa + 0.6, -CWD, xm - 3.0, -CWD, 29.4, 4.6, 2, ['rect', 'lozenge'])
    panels(xm + 3.0, -CWD, xb - 0.6, -CWD, 29.4, 4.6, 2, ['lozenge', 'rect'])

# ------------------------------------------------------------------ the west facade (its face at x -2.8 in the middle, -2.2 at the sides)
FX, FS = -2.8, -2.2
K.box('white', FX, -8.5, 0.3, 8.5, -0.3, 43.0)
K.prism_x('white', -2.6, 0.3, [(-8.5, 42.95), (8.5, 42.95), (0.0, 50.5)])
for s in (-1, 1):
    K.box('white', FS, min(s * 8.4, s * 21.5), 0.3, max(s * 8.4, s * 21.5), -0.3, 33.4)
    K.cornice('white', [(FS, min(s * 8.5, s * 21.5)), (0.3, min(s * 8.5, s * 21.5)), (0.3, max(s * 8.5, s * 21.5)), (FS, max(s * 8.5, s * 21.5))], 33.4, out=1.8, h=1.3)
    K.parapet([(FS - 1.2, s * 9.9), (FS - 1.2, s * 19.6)], 33.4, h=1.1, spacing=0.8, role='white')
K.cornice('white', [(FX, -8.5), (0.3, -8.5), (0.3, 8.5), (FX, 8.5)], 43.0, out=1.8, h=1.3)
K.plinth('white', [(FS, -21.5), (0.3, -21.5), (0.3, 21.5), (FS, 21.5)], h=ZD + 1.1, out=0.8)
for y, w, top, ph, pw in ((-8.5, 2.8, 44.6, 9.0, 2.2), (8.5, 2.8, 44.6, 9.0, 2.2), (-20.6, 2.0, 34.6, 6.6, 1.8), (20.6, 2.0, 34.6, 6.6, 1.8)):
    x0 = FX if abs(y) < 10 else FS                 # the buttresses, faceted, rising into pinnacles
    d, c = (2.6 if abs(y) < 10 else 2.2), w / 2 - 0.5
    K.solid('white', [(x0 + 0.2, y - w / 2), (x0 - d + 0.5, y - w / 2), (x0 - d, y - c), (x0 - d, y + c), (x0 - d + 0.5, y + w / 2), (x0 + 0.2, y + w / 2)], -0.3, top)
    K.box('white', x0 - d - 0.45, y - c - 0.45, x0 - d + 0.6, y + c + 0.45, top - 0.9, top)
    for zb in (11.0, 21.6, 26.6):
        if zb < top - 2.0:
            K.box('green', x0 - d - 0.3, y - c - 0.3, x0 - d + 0.4, y + c + 0.3, zb, zb + 0.6)
    K.pinnacle(x0 - d / 2, y, top, ph, pw, shaft='white', top='white', crockets='white')
    z = ZD + 1.4
    while z + 3.6 < top - 1.0:
        if not any(zb - 3.6 < z < zb + 0.7 for zb in (11.0, 21.6, 26.6)):
            panel(x0 - d, y, -1.0, 0.0, z, 2 * c - 0.1, 3.4, ('rect', 'lozenge')[int(z / 4) % 2])
        z += 4.3
# the central bay: its portal, the niches, the great rose, the busts' gallery, the gable and its tondo
portal3d(FX, 0.0, -1.0, 0.0, ZD, 5.4, 11.6, orders=4, gable=5.4)
for y in (-6.5, 6.5):
    panel(FX, y, -1.0, 0.0, ZD + 0.8, 1.5, 11.6, 'lozenge')
course(FX, 7.1, FX, -7.1, 21.6, 0.6)
niches(FX, 7.1, FX, -7.1, 6, 22.7, 1.3, 3.3)
course(FX, 7.1, FX, -7.1, 26.6, 0.6)
panel(FX, 0.0, -1.0, 0.0, 27.6, 11.6, 10.4, 'none')
rose3d(FX, 0.0, -1.0, 0.0, 32.8, 3.3, 16, out=0.3)
course(FX, 7.1, FX, -7.1, 38.4, 0.5)
niches(FX, 7.1, FX, -7.1, 7, 39.5, 1.0, 2.2, 'round')
frame('green', -2.6, 0.0, -1.0, 0.0, ngon(24, 2.4, 46.4), ngon(24, 1.8, 46.4), 1.0)
R('pink', -2.6, 0.0, -1.0, 0.0, 0.45, ngon(24, 1.8, 46.4))
R('white', -2.6, 0.0, -1.0, 0.0, 0.8, ngon(24, 1.1, 46.4))
for t in (0.15, 0.32, 0.49, 0.66, 0.83):          # crockets up the gable's edges, its finial
    for s in (-1, 1):
        K.blob('white', -3.0, s * 8.5 * (1 - t), 43.3 + 7.2 * t, 0.5)
K.blob('white', -3.0, 0.0, 51.0, 0.8, 1.5)
# the side bays: their portals, a register of panels, the niches, the small roses
for s in (-1, 1):
    yc, ya, yb = s * 14.75, s * 19.6, s * 9.9
    portal3d(FS, yc, -1.0, 0.0, ZD, 3.2, 8.0, orders=3, gable=4.0)
    for dy in (-4.15, 4.15):
        panel(FS, yc + dy, -1.0, 0.0, ZD + 0.8, 1.2, 9.4, 'disc')
    hi, lo = max(ya, yb), min(ya, yb)
    panels(FS, hi, FS, lo, 15.4, 5.4, 3, ['lozenge', 'rect', 'lozenge'])
    course(FS, hi, FS, lo, 21.6, 0.6)
    niches(FS, hi, FS, lo, 3, 22.7, 1.3, 3.3)
    course(FS, hi, FS, lo, 26.6, 0.6)
    panel(FS, yc, -1.0, 0.0, 27.4, 5.6, 5.2, 'none')
    rose3d(FS, yc, -1.0, 0.0, 30.0, 1.35, 12, out=0.3)

# ------------------------------------------------------------------ the octagon, its sacristies, tribunes and exedrae
OC = (109.0, 0.0)


def octagon(apothem, c=OC):
    rc = apothem / C8
    return [(c[0] + rc * math.cos(math.radians(22.5 + 45 * k)), c[1] + rc * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


OCT = octagon(27.0)
K.solid('white', OCT, -0.3, 40.0)
K.cornice('white', OCT, 40.3, out=2.0, h=1.4)
for k in range(8):
    (x0, y0), (x1, y1) = OCT[k], OCT[(k + 1) % 8]
    frieze(x0, y0, x1, y1, 38.9, 11, h=1.0, d1=1.1)
for sy in (-1, 1):                                 # the sacristies and corner rooms between the arms
    for x0, x1 in ((84.0, 96.0), (122.5, 134.0)):
        y0, y1 = sorted((sy * 27.5, sy * (11.0 if x0 < 100 else 13.5)))
        K.box('white', x0, y0, x1, y1, -0.3, 21.0)
        K.cornice('white', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 21.3, out=1.6, h=1.2)
        K.hip('tiles', x0, y0, x1, y1, 21.35, 3.4, over=1.6)
        if sy < 0:
            xs0, xs1 = (x0, 95.0) if x0 < 100 else (123.0, x1)
            panels(xs0, y0, xs1, y0, 1.8, 7.4, 2, ['rect', 'lozenge'])
            course(xs0, y0, xs1, y0, 9.6, 0.5)
            gwin((xs0 + xs1) / 2, y0, 0.0, -1.0, 11.6, 1.8, 6.2)
            if x0 < 100:
                panels(x0, -21.5, x0, y0, 1.8, 7.4, 1, ['lozenge'])
for a in (45.0, 135.0, 225.0, 315.0):              # the four exedrae on the diagonals, over the sacristies
    f = math.radians(a)
    cx, cy = OC[0] + 27.0 * math.cos(f), OC[1] + 27.0 * math.sin(f)
    arc = [(cx + 5.2 * math.cos(f - math.pi / 2 + math.pi * k / 8), cy + 5.2 * math.sin(f - math.pi / 2 + math.pi * k / 8)) for k in range(9)]
    out = arc + [(arc[-1][0] - 1.5 * math.cos(f), arc[-1][1] - 1.5 * math.sin(f)), (arc[0][0] - 1.5 * math.cos(f), arc[0][1] - 1.5 * math.sin(f))]
    K.solid('white', out, 21.4, 33.0)
    K.cornice('white', out, 33.3, out=1.2, h=1.0)
    K.polygon_roof('tiles', offset_outline(out, 1.1), (cx - 0.6 * math.cos(f), cy - 0.6 * math.sin(f), 37.4), 33.35)
    for k in range(1, 8, 2):
        t = f - math.pi / 2 + math.pi * (k + 0.5) / 8
        c, s_ = math.cos(t), math.sin(t)
        if seen(c, s_):
            niche(cx + 5.0 * c, cy + 5.0 * s_, c, s_, 24.6, 1.4, 5.6, 'round')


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
    K.plinth('white', outline, h=1.3, out=1.0)
    K.cornice('white', outline, 27.3, out=2.0, h=1.5)
    K.polygon_roof('tiles', offset_outline(outline, 2.1), (*pt(27.0, 0.0), 36.6), 27.35)
    for j in range(len(outline) - 1):
        (x0, y0), (x1, y1) = outline[j], outline[j + 1]
        L, ux, uy = along(x0, y0, x1, y1)
        nx, ny = uy, -ux
        if not seen(nx, ny):
            continue
        if j == 0 or j == len(outline) - 2:       # the side faces: only their part clear of the sacristies
            x0, y0, x1, y1 = (x0 + ux * 6.6, y0 + uy * 6.6, x1, y1) if j == 0 else (x0, y0, x1 - ux * 6.6, y1 - uy * 6.6)
            L = math.hypot(x1 - x0, y1 - y0)
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        frieze(x0, y0, x1, y1, 25.8, 7, h=1.0, d1=1.1)
        if j < len(outline) - 2:
            bx_, by_ = nx + outline_n(outline, j + 1)[0], ny + outline_n(outline, j + 1)[1]
            lesene(x1, y1, bx_ / math.hypot(bx_, by_), by_ / math.hypot(bx_, by_), -0.2, 24.6, 1.6, out=1.3)
        gwin(xm, ym, nx, ny, 12.0, 2.2, 8.2)
        course(x0, y0, x1, y1, 1.6, 0.5)
        course(x0, y0, x1, y1, 10.9, 0.6)
        panels(x0, y0, x0 + ux * (L / 2 - 2.8), y0 + uy * (L / 2 - 2.8), 2.6, 7.6, 1, ['lozenge'])
        panels(xm + ux * 2.8, ym + uy * 2.8, x1, y1, 2.6, 7.6, 1, ['lozenge'])
        panels(x0, y0, x1, y1, 22.0, 2.4, 3, ['rect', 'star', 'rect'])
    cx, cy = pt(34.0, 0.0)
    K.dome(cx, cy, 32.6, 3.4, 3.4, TILES, ribs=8, rib_mat=WHITE, drum=3.2, drum_mat=WHITE, cornice_mat=WHITE, drum_windows=6, frame='white',
           glass='glass', lantern_mat=WHITE, finial='ball', finial_mat=M['gold'], name=f'fdTribuneDome{k}')


def outline_n(outline, j):
    """The outward normal of an open outline's face j (from point j to j + 1)."""
    (x0, y0), (x1, y1) = outline[j], outline[j + 1]
    L, ux, uy = along(x0, y0, x1, y1)
    return uy, -ux


for k, fd in enumerate((270.0, 0.0, 90.0)):
    tribune(fd, k)

# ------------------------------------------------------------------ the drum
DRUM = octagon(26.4)
DZ0, DZ1 = 39.9, 55.5
K.solid('white', DRUM, DZ0, DZ1)
K.band('green', DRUM, 42.9, 43.6, 1.0)
K.cornice('white', DRUM, DZ1 + 0.3, out=2.4, h=1.8)
for k in range(8):
    (x0, y0), (x1, y1) = DRUM[k], DRUM[(k + 1) % 8]
    L, ux, uy = along(x0, y0, x1, y1)
    nx, ny = uy, -ux
    lesene(x0, y0, (x0 - OC[0]) / 26.4 * C8, (y0 - OC[1]) / 26.4 * C8, 40.4, 53.0, 1.8, out=1.4)
    if not seen(nx, ny):
        continue
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    frieze(x0 + ux * 1.4, y0 + uy * 1.4, x1 - ux * 1.4, y1 - uy * 1.4, 54.0, 10, h=0.9, d1=1.0)
    panel(xm, ym, nx, ny, 44.1, 9.0, 8.6, 'none')
    oculus(xm, ym, nx, ny, 48.4, 2.0, inner='dark', out=0.3)
    for sgn in (-1, 1):
        panel(xm + ux * sgn * 7.0, ym + uy * sgn * 7.0, nx, ny, 44.1, 3.4, 8.6, 'lozenge')
    panels(x0 + ux * 1.3, y0 + uy * 1.3, x1 - ux * 1.3, y1 - uy * 1.3, 40.4, 2.3, 3, ['rect', 'star', 'rect'])

# ------------------------------------------------------------------ the dome: courses of tiles stepping in between eight broad white ribs
DR0 = 26.4 / C8 - 0.2
DOME = [(DR0, 55.3)]
for j in range(17):
    a = math.radians(58.0 * j / 16)
    DOME.append((DR0 * (1.0 - 0.84 * (1 - math.cos(a)) / (1 - math.cos(math.radians(58.0)))), 56.0 + 35.0 * math.sin(a) / math.sin(math.radians(58.0))))


def dome_r(z):
    for (r0, z0), (r1, z1) in zip(DOME, DOME[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
    return DOME[-1][0]


STEPPED = [(DR0, 55.3)]
zc = 56.0
while zc < DOME[-1][1] - 2.0:                      # each course's foot standing out over the one below
    zn = min(zc + 2.9, DOME[-1][1])
    STEPPED += [(dome_r(zc) + 0.4, zc + 0.01), (dome_r((zc + zn) / 2) + 0.18, (zc + zn) / 2), (dome_r(zn), zn)]
    zc = zn
if STEPPED[-1][1] < DOME[-1][1] - 0.01:
    STEPPED.append(DOME[-1])
ALIGN = Matrix.Translation(PL.p(*OC)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(*OC))
lathe('fdDome', TILES, [(r * S, (z - 55.3) * S) for r, z in STEPPED], PL.p(OC[0], OC[1], 55.3), segs=8, smooth=False, matrix=ALIGN)
RIBS = bmesh.new()
for k in range(8):
    a = math.radians(22.5 + 45 * k)
    ca, sa, ta, tb = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    sec = []
    for r, z in DOME[1:]:
        ring = []
        for dr, dt in ((2.0, 1.6), (2.0, -1.6), (-0.9, -1.9), (-0.9, 1.9)):
            rr = r + dr
            ring.append(RIBS.verts.new(PL.p(OC[0] + ca * rr + ta * dt, OC[1] + sa * rr + tb * dt, z)))
        sec.append(ring)
    for s0, s1 in zip(sec, sec[1:]):
        for i in range(4):
            RIBS.faces.new((s0[i], s0[(i + 1) % 4], s1[(i + 1) % 4], s1[i]))
    RIBS.faces.new(sec[0])
    RIBS.faces.new(list(reversed(sec[-1])))
finish('fdRibs', RIBS, WHITE, smooth_sides=False)
# the lantern: its base, the arched openings between eight buttresses with their volutes, the cornice, the fluted cone, ball and cross
LZ = DOME[-1][1]
lathe('fdLanternBase', WHITE, [(6.4 * S, 0.0), (6.4 * S, 1.6 * S), (4.6 * S, 1.9 * S)], PL.p(OC[0], OC[1], LZ - 0.6), segs=8, matrix=ALIGN)
lathe('fdLantern', WHITE, [(3.7 * S, 0.0), (3.7 * S, 9.6 * S)], PL.p(OC[0], OC[1], LZ + 0.9), segs=8, matrix=ALIGN)
lathe('fdLanternCornice', WHITE, [(4.0 * S, 0.0), (4.8 * S, 0.6 * S), (4.8 * S, 1.2 * S), (3.0 * S, 1.5 * S)], PL.p(OC[0], OC[1], LZ + 10.4), segs=8, matrix=ALIGN)
lathe('fdLanternCone', WHITE, [(3.3 * S, 0.0), (2.2 * S, 3.0 * S), (0.9 * S, 6.2 * S), (0.35 * S, 7.6 * S)], PL.p(OC[0], OC[1], LZ + 11.8), segs=16)
for k in range(8):
    a = math.radians(45 * k)
    c, s_ = math.cos(a), math.sin(a)
    ox, oy = OC[0] + 3.42 * c, OC[1] + 3.42 * s_
    if seen(c, s_):
        R('dark', ox, oy, c, s_, 0.12, arch_shape('round', 1.5, LZ + 2.2, LZ + 7.45, 0.75))
        order('white', ox, oy, c, s_, 2.3, 1.5, LZ + 2.0, LZ + 7.45, 1.15, 0.75, 'round', 0.6)
    b = math.radians(22.5 + 45 * k)
    cb, sb = math.cos(b), math.sin(b)
    K.side_prism('white', OC[0] + 3.7 * cb, OC[1] + 3.7 * sb, cb, sb, 1.3, [(-0.3, LZ + 0.9), (2.9, LZ + 0.9), (2.9, LZ + 2.8), (0.7, LZ + 8.2), (0.7, LZ + 10.4), (-0.3, LZ + 10.4)])
    K.blob('white', OC[0] + 6.4 * cb, OC[1] + 6.4 * sb, LZ + 3.2, 0.75)
    K.blob('white', OC[0] + 4.5 * cb, OC[1] + 4.5 * sb, LZ + 8.6, 0.6)
lathe('fdBall', M['gold'], [(0.0, 0.0), (1.1 * S, 0.35 * S), (1.2 * S, 1.2 * S), (0.0, 2.4 * S)], PL.p(OC[0], OC[1], LZ + 19.2), segs=16, smooth=True)
bar('fdCrossV', M['gold'], PL.p(OC[0], OC[1], LZ + 21.4), PL.p(OC[0], OC[1], LZ + 24.6), 0.35 * S)
bar('fdCrossH', M['gold'], PL.p(OC[0], OC[1] - 1.1, LZ + 23.5), PL.p(OC[0], OC[1] + 1.1, LZ + 23.5), 0.35 * S)

# ------------------------------------------------------------------ Giotto's campanile, at the facade's south-west corner
CX, CY, H2, CT = 5.0, -32.7, 7.225, 82.9
SQ = [(CX - H2, CY - H2), (CX + H2, CY - H2), (CX + H2, CY + H2), (CX - H2, CY + H2)]
K.solid('white', SQ, -0.3, CT)
for px, py in SQ:                                   # the octagonal piers at its corners, ringed at each storey
    PIER = [(px + 2.0 * math.cos(math.radians(22.5 + 45 * j)), py + 2.0 * math.sin(math.radians(22.5 + 45 * j))) for j in range(8)]
    K.solid('white', PIER, -0.3, CT - 2.2)
    for z in (10.8, 19.7, 31.5, 45.3, 58.9):
        K.band('green', PIER, z, z + 0.65, 0.35)
K.plinth('white', SQ, h=1.2, out=1.0)
K.cornice('white', SQ, CT, out=3.2, h=2.2)
K.parapet([(CX - H2 - 2.8, CY - H2 - 2.8), (CX + H2 + 2.8, CY - H2 - 2.8), (CX + H2 + 2.8, CY + H2 + 2.8), (CX - H2 - 2.8, CY + H2 + 2.8)], CT, closed=True, h=1.6,
          spacing=0.9, role='white')
for (x0, y0), (x1, y1) in ((SQ[3], SQ[0]), (SQ[0], SQ[1])):        # its west and south faces
    L, ux, uy = along(x0, y0, x1, y1)
    nx, ny = uy, -ux
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    a0x, a0y, a1x, a1y = x0 + ux * 1.9, y0 + uy * 1.9, x1 - ux * 1.9, y1 - uy * 1.9
    for z in (1.4, 10.8, 19.7, 31.5, 45.3, 58.9):
        course(a0x, a0y, a1x, a1y, z, 0.65)
    for j in range(5):                              # the hexagons of reliefs, the lozenges
        u = -4.4 + 2.2 * j
        px, py = xm + ux * u, ym + uy * u
        frame('green', px, py, nx, ny, ngon(6, 1.08, 6.2, a0=math.pi / 2), ngon(6, 0.78, 6.2, a0=math.pi / 2), 0.8)
        R('pink', px, py, nx, ny, 0.4, ngon(6, 0.78, 6.2, a0=math.pi / 2))
        R('white', px, py, nx, ny, 0.62, rect(0.46, 5.75, 0.95))
        frame('white', px, py, nx, ny, diamond(0.95, 1.7, 15.5), diamond(0.66, 1.2, 15.5), 0.8)
        R('blue', px, py, nx, ny, 0.4, diamond(0.66, 1.2, 15.5))
        R('white', px, py, nx, ny, 0.62, rect(0.36, 15.1, 0.8))
    course(a0x, a0y, a1x, a1y, 9.0, 0.3, role='pink', out=0.6, drip=False)
    course(a0x, a0y, a1x, a1y, 12.0, 0.3, role='pink', out=0.6, drip=False)
    niches(a0x, a0y, a1x, a1y, 4, 21.9, 1.5, 7.0)
    course(a0x, a0y, a1x, a1y, 32.6, 0.4, role='pink', out=0.6, drip=False)
    for u in (-2.9, 2.9):                           # the windows growing storey by storey
        gwin(xm + ux * u, ym + uy * u, nx, ny, 35.0, 2.0, 7.4, glass='dark')
        gwin(xm + ux * u, ym + uy * u, nx, ny, 48.0, 2.2, 8.6, glass='dark')
    gwin(xm, ym, nx, ny, 61.8, 4.4, 14.2, lights=3, glass='dark')
    for u in (-4.85, 4.85):
        for z in (60.2, 66.4, 72.6):
            panel(xm + ux * u, ym + uy * u, nx, ny, z, 1.3, 5.6, ('rect', 'lozenge')[int(z) % 2])
    frieze(a0x, a0y, a1x, a1y, CT - 2.2, 8, h=1.5, d1=1.2)
    fw = math.hypot(a1x - a0x, a1y - a0y) / 8                # a corbel under each foot of the arches
    corbels(a0x - ux * fw / 2, a0y - uy * fw / 2, a1x + ux * fw / 2, a1y + uy * fw / 2, CT - 2.2, 9, out=2.0, h=1.5)

# ------------------------------------------------------------------ the Baptistery
BC, BA = (WEST + 12.8, 0.0), 12.8
BAP = octagon(BA, BC)
K.solid('step', offset_outline(BAP, 2.2), -0.3, 0.35)
K.solid('step', offset_outline(BAP, 1.1), 0.34, 0.7)
K.solid('white', BAP, 0.5, 26.0)
K.band('green', BAP, 10.9, 11.5, 1.1)
K.band('white', BAP, 11.49, 11.75, 1.35)
K.band('green', BAP, 20.3, 20.9, 1.1)
K.band('green', BAP, 22.0, 22.5, 0.5)
K.band('green', BAP, 23.6, 24.1, 0.5)
K.cornice('white', BAP, 26.0, out=1.9, h=1.3)
K.polygon_roof('step', offset_outline(BAP, 1.6), (BC[0], BC[1], 31.8), 26.05)
for k, (px, py) in enumerate(offset_outline(BAP, 1.5)):                # the roof's ribs
    bar(f'fdBapRib{k}', WHITE, PL.p(px, py, 26.3), PL.p(BC[0] + (px - BC[0]) * 0.2, BC[1] + (py - BC[1]) * 0.2, 31.0), 0.5 * S)
for k in range(8):
    (x0, y0), (x1, y1) = BAP[k], BAP[(k + 1) % 8]
    L, ux, uy = along(x0, y0, x1, y1)
    nx, ny = uy, -ux
    cnx, cny = (x0 - BC[0]) / (BA / C8), (y0 - BC[1]) / (BA / C8)
    if seen(cnx, cny):                                  # the corner pilasters, striped in relief
        R('white', x0, y0, cnx, cny, 1.0, rect(1.7, 0.7, 25.0), -0.2)
        for z in range(1, 25, 2):
            R('green', x0, y0, cnx, cny, 1.15, rect(1.7, z + 0.2, 0.75), -0.2)
    if not seen(nx, ny):
        continue
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for u in (-1.6, 1.6):
        R('green', xm + ux * u, ym + uy * u, nx, ny, 0.9, rect(0.45, 0.9, 9.8), -0.2)
    for j, u in enumerate((-3.15, 0.0, 3.15)):
        bx, by = xm + ux * u, ym + uy * u
        if j == 1 and abs(ny + 1.0) < 0.01:              # the south doors, gilt, sunk in their frame
            R('mosaic', bx, by, nx, ny, 0.12, rect(2.0, 0.7, 7.8))
            for row in range(4):
                for side in (-0.5, 0.5):
                    R('mosaic', bx, by, nx, ny, 0.28, rect(0.78, 1.1 + row * 1.85, 1.6, side))
            for u_ in (-1.225, 1.225):
                R('white', bx, by, nx, ny, 0.85, rect(0.45, 0.7, 8.7, u_))
            R('white', bx, by, nx, ny, 0.85, rect(2.0, 8.5, 0.9))
            R('white', bx, by, nx, ny, 1.0, rect(3.3, 9.4, 0.5))
        else:
            panel(bx, by, nx, ny, 1.4, 2.4, 8.6, 'grect')
        R('green', bx, by, nx, ny, 0.15, arch_shape('round', 2.0, 12.0, 18.6, 1.0))      # the middle storey's arcade
        order('white', bx, by, nx, ny, 2.7, 2.0, 12.0, 18.6, 1.35, 1.0, 'round', 0.95)
        if j == 1:                                     # its window, framed, under a pediment
            R('dark', bx, by, nx, ny, 0.3, rect(1.0, 14.6, 2.4))
            frame('white', bx, by, nx, ny, rect(1.6, 14.3, 3.0), rect(1.0, 14.6, 2.4), 0.65)
            R('white', bx, by, nx, ny, 0.8, [(-1.0, 17.4), (1.0, 17.4), (0.0, 18.3)])
            R('white', bx, by, nx, ny, 0.75, rect(1.9, 13.95, 0.35))
        else:
            frame('green', bx, by, nx, ny, rect(1.1, 14.2, 3.2), rect(0.6, 14.45, 2.7), 0.55)
            R('white', bx, by, nx, ny, 0.35, rect(0.6, 14.45, 2.7))
    panels(x0 + ux * 1.0, y0 + uy * 1.0, x1 - ux * 1.0, y1 - uy * 1.0, 22.55, 1.0, 4, ['grect'], gap=0.4)
ALB = Matrix.Translation(PL.p(*BC)) @ Matrix.Rotation(math.pi / 8, 4, 'Z') @ Matrix.Translation(-PL.p(*BC))
lathe('fdBapLantern', WHITE, [(2.3 * S, 0.0), (2.3 * S, 4.0 * S)], PL.p(BC[0], BC[1], 30.8), segs=8, matrix=ALB)
lathe('fdBapLanternTop', WHITE, [(2.9 * S, 0.0), (2.9 * S, 0.5 * S), (1.6 * S, 0.8 * S), (0.3 * S, 3.0 * S)], PL.p(BC[0], BC[1], 34.8), segs=8, matrix=ALB)
for k in range(8):
    a = math.radians(45 * k)
    c, s_ = math.cos(a), math.sin(a)
    if seen(c, s_):
        R('dark', BC[0] + 2.12 * c, BC[1] + 2.12 * s_, c, s_, 0.12, arch_shape('round', 0.8, 31.5, 33.5, 0.4))
    b = math.radians(22.5 + 45 * k)
    cylinder(f'fdBapColonnette{k}', WHITE, 0.24 * S, 4.0 * S, PL.p(BC[0] + 2.55 * math.cos(b), BC[1] + 2.55 * math.sin(b), 30.8), segs=8)
lathe('fdBapBall', M['gold'], [(0.0, 0.0), (0.5 * S, 0.2 * S), (0.55 * S, 0.6 * S), (0.0, 1.1 * S)], PL.p(BC[0], BC[1], 37.7), segs=12, smooth=True)

# ------------------------------------------------------------------ the saints in the niches: two scanned statues in white marble
def scan_mesh(folder, cut):
    src = import_model(folder, folder + 'Figure')
    if src is None:
        return None
    stand_sourced(src, cut=cut, turn=0.0, height=S, z=0.0, mat=WHITE, report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = [m for m in (scan_mesh('nepomuk', 0.2), scan_mesh('madonnina', 0.34)) if m is not None]
SAINTS = []
for k in range(6):                                  # the facade's gallery over the central portal
    SAINTS.append((FX - 0.5, 7.1 - 14.2 * (k + 0.5) / 6, 22.7, 2.7, math.pi))
for s in (-1, 1):                                   # and over the side portals
    hi, lo = max(s * 19.6, s * 9.9), min(s * 19.6, s * 9.9)
    for k in range(3):
        SAINTS.append((FS - 0.5, hi - (hi - lo) * (k + 0.5) / 3, 22.7, 2.7, math.pi))
for k in range(7):                                  # the little figures of the upper gallery
    SAINTS.append((FX - 0.45, 7.1 - 14.2 * (k + 0.5) / 7, 39.5, 1.75, math.pi))
for (x0, y0), (x1, y1) in ((SQ[3], SQ[0]), (SQ[0], SQ[1])):        # the prophets and sibyls of the campanile
    L, ux, uy = along(x0, y0, x1, y1)
    a0x, a0y = x0 + ux * 1.9, y0 + uy * 1.9
    for k in range(4):
        t = (L - 3.8) * (k + 0.5) / 4
        SAINTS.append((a0x + ux * t + uy * 0.55, a0y + uy * t - ux * 0.55, 21.9, 5.2, math.atan2(-ux, uy)))
for k, (x, y, z, h, facing) in enumerate(SAINTS if FIGURES else []):
    ob = bpy.data.objects.new(f'fdSaint{k}', FIGURES[k % len(FIGURES)])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(h, 4)

# ------------------------------------------------------------------ people about the piazza
spots = [(-12.0, -8.0), (-10.5, 4.0), (-13.5, 12.0), (-9.0, -15.5), (-11.0, 18.0), (-6.5, -3.0, ZD), (-6.2, 9.5, ZD), (-14.0, -1.0),
         (-22.0, -17.0), (-30.0, -18.0), (-36.0, -12.0), (-18.0, -22.0), (-25.0, 17.5), (-8.0, -30.0), (-10.5, -40.0), (16.0, -43.0),
         (22.0, -27.0), (31.0, -25.5), (40.0, -27.5), (52.0, -24.5), (60.0, -27.0), (71.0, -26.0), (77.5, -24.0), (101.0, -40.0),
         (90.0, -31.0), (-4.0, -45.0), (-20.0, -30.0), (12.0, -24.6), (0.0, -60.0), (3.0, -62.0), (20.0, -55.0), (35.0, -70.0), (38.0, -68.5),
         (55.0, -60.0), (70.0, -75.0), (80.0, -55.0), (-15.0, -55.0), (-25.0, -45.0), (45.0, -48.0), (95.0, -62.0), (120.0, -52.0)]
K.people(spots, PL.people_scale(1.5), seed=1296)

K.build(MATS, 'fd')
render('florence-duomo')
