# Big Ben and the Palace of Westminster in the high-quality look (hq.py, parts.py), redesigned on 28 Dec 2026 as one
# model of the whole palace (UNESCO's "Westminster Palace" with the Abbey), laid out in metres and stretched along the
# tile's long line: the classic view from across the Thames. The long, low Perpendicular river front faces the
# camera, Big Ben (the Elizabeth Tower) at its north end on the right, the Victoria Tower at its south end on the left,
# the Central Tower's octagon and spire in the middle and Westminster Hall's great roof behind on the right.
#   The river front: its wings and centre in bays between hexagonal buttress piers, each pier rising into a crocketed
#   pinnacle; four storeys of square-headed Perpendicular windows, every one a real opening cut through the wall's
#   face, its glass set back, mullions, transoms and cusped light heads standing in it, a moulded frame, a sill and
#   a label mould with its stops; sunk panels with shields between the storeys, string courses, the cornice and a
#   panelled parapet; two pavilions at the ends and two between, each with octagonal corner turrets under crocketed
#   spirelets and a steep slate pavilion roof crowned with iron cresting. Steep slate roofs stepped in courses,
#   dormers with real windows, stone chimneys, louvred ventilation turrets and iron cresting along every ridge.
#   Behind: the spine with the Lords' and Commons' chambers (clerestory windows, gables, corner turrets), the cross
#   ranges, the Royal Gallery, St Stephen's Hall and its porch turrets, the Commons' courts and Westminster Hall with
#   its towered north front, great window and doorway, its lead roof, dormers and louvre lantern.
#   Big Ben: the shaft panelled in tiers of pointed panels and lancets between clasping corner piers, its door; the
#   clock stage with four bold dials (opal glass, iron chapter ring, hour marks, tracery, hands at ten past ten) in
#   Prussian blue and gilt square surrounds with gilt spandrels and the gilt inscription; the belfry's deep louvred
#   openings; the pierced gallery and its pinnacles; the Prussian blue iron spire with gilt hips and bands, two tiers
#   of lucarnes, the Ayrton Light's lantern, the spirelet, the orb and cross.
#   The Victoria Tower: three tiers of tall traceried windows, a band of statues in niches, panels, octagonal corner
#   turrets panelled all the way up under tall crocketed caps, the pierced parapet with its pinnacles, the flagstaff
#   and the Union Flag. The Central Tower: the lobby's octagon, the lantern's tall two-light windows, angle piers and
#   pinnacles, the crocketed octagonal spire with its bands and lucarnes.
#   Warm Anston limestone ashlar, grey-blue slate roofs. The river terrace with its granite wall and a few people,
#   and a strip of the Thames in front; no streets or traffic.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P big-ben.py -- big-ben-1024.png 1024 big-ben.blend [samples]
import itertools, math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *

setup(base=False)
UID = itertools.count()


def nm(prefix):
    return f'pw{prefix}{next(UID)}'


# ------------------------------------------------------------------ the plan and its fit on the tile
# x runs along the river front from the Victoria Tower (south, left) to Big Ben (north, right); y runs inland from the
# river front's face (y = 0), so the front faces -y. The palace is laid out unturned, then turned as one so its front
# lies along the tile's long line facing the camera, a little towards Big Ben's side so two of its clocks show.
TURN = math.radians(-48.0)
FIT = [(-135.4, -6.4), (135.4, -6.4), (-131.4, 85.4), (-131.4, 54.6), (95.6, 90.6), (-10.5, 92.5), (10.5, 92.5),
       (131.8, 47.6), (135.4, 22.4), (-135.4, 22.4)]
OY = min((k / 10.0 for k in range(0, 700)), key=lambda oy: max(math.hypot(x, y - oy) for x, y in FIT))
S = 1.345 / max(math.hypot(x, y - OY) for x, y in FIT)
PL = Plan(S, origin=(0.0, OY))
WALL_Y0, WALL_Y1 = -15.6, -14.2                    # the river wall, its face to the Thames at WALL_Y0
XW = math.sqrt((1.40 / S) ** 2 - (OY - WALL_Y0 + 0.4) ** 2)   # the wall's ends, kept inside the rim's band
print('PLAN', round(S, 6), round(OY, 2), round(XW, 1))
cT, sT = math.cos(TURN), math.sin(TURN)


def to_plan(x, y):
    """A tile point as plan metres."""
    return (x * cT + y * sT) / S, (-x * sT + y * cT) / S + OY


# ------------------------------------------------------------------ the ground: the Thames, the terrace and yards, lawns beyond
THAMES = material('pwThames', '#3d7c97', 0.07, vary='#4a8aa4', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
FLAGS = ashlar('pwFlags', '#d4c9b1', '#a79c85', '#c9bda4', 1.4, 1.0, S)
LAWN = material('pwLawn', '#5f9c3e', 0.85, vary='#6aa847', vary_scale=6, bump=0.12, bump_scale=420)


def zone(x, y):
    u, v = to_plan(x, y)
    if v < WALL_Y0 + 0.4:
        return 0
    if -141.0 < u < 137.0 and v < 98.0:
        return 1
    return 2


ground_tile(lambda x, y: 0.0, [THAMES, FLAGS, LAWN], lambda z, nz, x, y: zone(x, y), rings=330, segs=1440)
CB = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ materials
WALL = cavity(ashlar('pwAshlar', '#dbbd84', '#b49662', '#cfb077', 1.6, 0.8, S), 0.012, 0.42)
PIER = cavity(ashlar('pwPier', '#d2b37a', '#ab8d5b', '#c7a76e', 1.4, 0.8, S), 0.012, 0.42)
TRIM = cavity(material('pwTrim', '#e7cf9b', 0.7, vary='#dbc289', vary_scale=1.0 / S, bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.012, 0.5)
GLASS = material('pwGlass', '#29313c', 0.35, vary='#333d4a', vary_scale=1.0 / (2.0 * S))
SHADE = material('pwShade', '#2d2924', 0.95)
SLATE = cavity(material('pwSlate', '#58636f', 0.6, vary='#4b5662', vary_scale=1.0 / (3.0 * S), bump=0.25, bump_scale=1.0 / (0.35 * S)), 0.012, 0.6)
LEAD = cavity(material('pwLead', '#8c949a', 0.5, vary='#7e878d', vary_scale=1.0 / (3.0 * S), metallic=0.3, bump=0.2, bump_scale=1.0 / (0.4 * S)), 0.012, 0.6)
IRON = material('pwIron', '#272c34', 0.45, metallic=0.5)
GILT = material('pwGilt', '#e3b04a', 0.28, vary='#cf9a35', vary_scale=1.0 / (0.6 * S), metallic=1.0)
PRUSSIAN = material('pwPrussian', '#243759', 0.42, vary='#1e2f4e', vary_scale=1.0 / (2.0 * S), metallic=0.3, coat=0.2)
SPIRE_IRON = banded(material('pwSpireIron', '#243759', 0.42, vary='#1e2f4e', vary_scale=1.0 / (2.0 * S), metallic=0.3, coat=0.2), 'Z', 27.0, strength=0.3)
DIAL = material('pwDial', '#f6f1e3', 0.35, emission=('#fff7e2', 0.35))
LAMP = material('pwLamp', '#fff0c8', 0.3, emission=('#ffe6a8', 0.9))
DOOR = material('pwDoor', '#4b3527', 0.7, vary='#3e2b20', vary_scale=1.0 / (0.3 * S))
GRANITE = cavity(ashlar('pwGranite', '#b8ad9b', '#8f8575', '#aea290', 1.6, 0.9, S), 0.012, 0.5)
ROLES = {'wall': WALL, 'pier': PIER, 'trim': TRIM, 'glass': GLASS, 'shade': SHADE, 'slate': SLATE, 'lead': LEAD, 'iron': IRON,
         'gilt': GILT, 'prussian': PRUSSIAN, 'door': DOOR, 'lamp': LAMP, 'granite': GRANITE, 'white': M['white'],
         'flagBlue': material('pwFlagBlue', '#1f3b78', 0.6), 'flagRed': material('pwFlagRed', '#c8202e', 0.6)}
FIN = []                                           # gilt finials: (centre, radius, how squat)


# ------------------------------------------------------------------ helpers
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def at(ax, ay, nx, ny, u, d=0.0):
    """The plan point u metres along a wall from (ax, ay) and d metres out from its face."""
    return ax - ny * u + nx * d, ay + nx * u + ny * d


def hole(u, z, w, h, kind='glass', shape='rect', lights=2, transoms=(), label=True, depth=0.3, frame=True, shield=False):
    return dict(u=u, z=z, w=w, h=h, kind=kind, shape=shape, lights=lights, transoms=transoms, label=label, depth=depth,
                frame=frame, shield=shield)


def spandrels(role, ax, ay, nx, ny, d0, d1, u, top, w):
    """The two corners over a pointed head w wide whose apex is at `top`, filled from d0 to d1."""
    for s in (-1.0, 1.0):
        K.relief(role, ax, ay, nx, ny, d0, d1, [(u + s * w / 2, top - 0.62 * w), (u + s * 0.3 * w, top - 0.2 * w), (u, top), (u + s * w / 2, top)])


def skin(ax, ay, nx, ny, L, z0, z1, holes, D, role='wall'):
    """A wall's face, D metres thick in front of its building, from u = 0 to L along it and z0 to z1, with its openings cut
    right through it, so every window, door, niche and panel is a real recess D deep with its jambs, head and floor;
    then what stands in each opening (opening())."""
    zs = sorted({z0, z1} | {h['z'] for h in holes} | {h['z'] + h['h'] for h in holes})
    for za, zb in zip(zs, zs[1:]):
        if zb - za < 1e-3:
            continue
        cuts = sorted((h['u'] - h['w'] / 2, h['u'] + h['w'] / 2) for h in holes if h['z'] < za + 1e-6 and h['z'] + h['h'] > zb - 1e-6)
        u = 0.0
        for c0, c1 in cuts + [(L, L)]:
            if c0 - u > 1e-3:
                K.relief(role, ax, ay, nx, ny, -D - 0.05, 0.0, quad(u, za, c0, zb))
            u = max(u, c1)
    for h in holes:
        opening(ax, ay, nx, ny, h, D, role)


def opening(ax, ay, nx, ny, h, D, role):
    """What stands in an opening cut through a skin: glass set back at the opening's back with its mullions, transoms and
    cusped light heads; a door; louvres; a niche's statue; a panel's sunk field; then the moulded frame round it on the
    face, the label or hood mould over it and its sill."""
    u, z, w, hh, kind, shape = h['u'], h['z'], h['w'], h['h'], h['kind'], h['shape']
    back, top = -D - 0.05, z + h['h']
    pointed = shape == 'pointed'
    spring = top - 0.62 * w if pointed else top
    if pointed:
        spandrels(role, ax, ay, nx, ny, back, 0.0, u, top, w)
    if kind in ('glass', 'louvre'):
        K.opening('glass' if kind == 'glass' else 'shade', *at(ax, ay, nx, ny, u, -D + 0.02), z, w, hh, nx, ny, shape, 0.1)
    if kind == 'glass':
        lights, dm = h['lights'], -D + 0.3
        for k in range(1, lights):
            uu = u - w / 2 + w * k / lights
            K.relief('trim', ax, ay, nx, ny, back, dm, quad(uu - 0.13, z, uu + 0.13, spring + 0.15 * w if pointed else top))
        for t in h['transoms']:
            K.relief('trim', ax, ay, nx, ny, back, dm, quad(u - w / 2, z + hh * t - 0.12, u + w / 2, z + hh * t + 0.12))
        if lights > 1:                              # each light's own pointed head, under the head and every transom
            wl = w / lights
            tops = [z + hh * t - 0.12 for t in h['transoms']] + [spring + 0.15 * w if pointed else top]
            for tz in tops:
                for k in range(lights):
                    spandrels('trim', ax, ay, nx, ny, back, dm - 0.06, u - w / 2 + wl * (k + 0.5), tz, wl)
    elif kind == 'louvre':
        zz = z + 0.45
        while zz < spring - 0.4:
            K.relief('trim', ax, ay, nx, ny, back, -D + 0.5, quad(u - w / 2, zz, u + w / 2, zz + 0.16))
            zz += 0.7
        K.relief('trim', ax, ay, nx, ny, back, -0.25, quad(u - 0.17, z, u + 0.17, spring + 0.1))
    elif kind == 'door':
        K.relief('door', ax, ay, nx, ny, back, -D + 0.14, [(u + a, z + b) for a, b in window_outline(w, hh, shape)])
        K.relief('trim', ax, ay, nx, ny, back, -D + 0.22, quad(u - 0.06, z, u + 0.06, spring))
    elif kind in ('panel', 'niche'):
        K.relief(role, ax, ay, nx, ny, back, -h['depth'], quad(u - w / 2, z, u + w / 2, top))
        if h['shield']:
            K.blob('trim', *at(ax, ay, nx, ny, u, -h['depth'] + 0.12), z + hh / 2, min(w, hh) * 0.3, 1.25)
        if kind == 'niche':                         # a crowned figure on a corbel
            K.relief('trim', ax, ay, nx, ny, back, -h['depth'] + 0.65, quad(u - 0.42, z, u + 0.42, z + 0.4))
            K.blob('trim', *at(ax, ay, nx, ny, u, -h['depth'] + 0.42), z + 1.65, 0.4, 3.0)
            K.blob('trim', *at(ax, ay, nx, ny, u, -h['depth'] + 0.42), z + 3.15, 0.27, 1.15)
    if h['frame']:
        K.relief('trim', ax, ay, nx, ny, -0.05, 0.22, [(u + a, z + b) for a, b in K.arch_band(w + 0.55, hh + 0.3, w + 0.08, hh + 0.04, shape)])
        if h['label'] and pointed:
            K.relief('trim', ax, ay, nx, ny, -0.05, 0.4, [(u + a, z + b) for a, b in K.arch_band(w + 1.0, hh + 0.58, w + 0.5, hh + 0.28, shape)])
        elif h['label']:
            hw = w / 2 + 0.48
            K.relief('trim', ax, ay, nx, ny, -0.05, 0.42, quad(u - hw, top + 0.28, u + hw, top + 0.52))
            K.relief('trim', ax, ay, nx, ny, -0.05, 0.42, quad(u - hw, top - 0.5, u - hw + 0.22, top + 0.3))
            K.relief('trim', ax, ay, nx, ny, -0.05, 0.42, quad(u + hw - 0.22, top - 0.5, u + hw, top + 0.3))
    if kind in ('glass', 'louvre'):
        K.relief('trim', ax, ay, nx, ny, -D - 0.02, 0.3, quad(u - w / 2 - 0.3, z - 0.26, u + w / 2 + 0.3, z + 0.05))


def pier(ax, ay, nx, ny, u, z0, z1, rings=(), pin=6.2, w=1.5, d=1.0):
    """A hexagonal buttress pier standing out of a face, moulded rings round it, a crocketed pinnacle on its head."""
    pts = [at(ax, ay, nx, ny, u + a, b) for a, b in ((-w / 2, -0.3), (-w / 2, d * 0.5), (-w * 0.22, d), (w * 0.22, d), (w / 2, d * 0.5), (w / 2, -0.3))]
    K.solid('pier', pts, z0, z1)
    for zr in rings:
        K.band('trim', pts, zr - 0.18, zr + 0.18, 0.12)
    if pin:
        K.pinnacle(*at(ax, ay, nx, ny, u, d * 0.42), z1 - 0.05, pin, 1.0, shaft='pier', top='trim', crockets='trim')


def facade(ax, ay, nx, ny, L, pt, rows, panels, courses, cornice, par, cols, ribs=(), piers=(), D=0.8):
    """A front of the palace: a window in every column on every row, sunk panels between the rows, a row of pointed panels
    in the parapet, all real openings through the face (skin()); the plinth, string courses, cornice and coping running
    along it, vertical ribs between the windows, buttress piers with their pinnacles."""
    holes = []
    for u in cols:
        for z, h, w, lights, transoms, label in rows:
            holes.append(hole(u, z, w, h, 'glass', 'rect', lights, transoms, label))
        for z, h, w, shield in panels:
            holes.append(hole(u, z, w, h, 'panel', 'rect', label=False, depth=0.3, shield=shield))
    pz, ph, pus = par
    for u in pus:
        holes.append(hole(u, pz, 0.62, ph, 'panel', 'pointed', label=False, depth=0.3))
    skin(ax, ay, nx, ny, L, -0.3, pt, holes, D)

    def run(z0, z1, d):
        K.relief('trim', ax, ay, nx, ny, -0.05, d, quad(0.0, z0, L, z1))
    run(-0.3, 1.3, 0.45)
    run(1.3, 1.55, 0.28)
    for zc in courses:
        run(zc - 0.18, zc + 0.18, 0.38)
    run(cornice - 0.05, cornice + 0.6, 0.55)
    run(cornice + 0.6, cornice + 0.8, 0.36)
    run(pt - 0.25, pt + 0.15, 0.3)
    for u in ribs:
        K.relief('trim', ax, ay, nx, ny, -0.05, 0.3, quad(u - 0.25, 1.55, u + 0.25, cornice - 0.05))
    for u in piers:
        pier(ax, ay, nx, ny, u, -0.3, pt + 0.6, rings=list(courses) + [cornice + 0.3])


def octagon(name, mat, x, y, r, z0, z1):
    """An octagonal prism, its faces square to the plan's axes and diagonals (circumradius r)."""
    return lathe(nm(name), mat, [(r * S, 0.0), (r * S, (z1 - z0) * S)], (0.0, 0.0, 0.0), segs=8,
                 matrix=Matrix.Translation(PL.p(x, y, z0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


def turret(x, y, r, z0, z1, cap_h, rings=(), tiers=(), finial='stone'):
    """An octagonal turret: moulded rings, tiers of pointed panels framed in real depth on its faces, a parapet ring, and
    a crocketed octagonal spirelet with a moulded band and a finial."""
    octagon('Turret', PIER, x, y, r, z0, z1)
    for zr in rings:
        octagon('TurretRing', TRIM, x, y, r + 0.24, zr - 0.21, zr + 0.21)
    rf, pw = r * math.cos(math.pi / 8), 2 * r * math.sin(math.pi / 8) - 0.55
    for tz, th in tiers:
        for k in range(8):
            c, s_ = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
            K.relief('trim', x + rf * c, y + rf * s_, c, s_, -0.1, 0.2, [(a, tz + b) for a, b in K.arch_band(pw + 0.32, th + 0.2, pw - 0.05, th, 'pointed')])
    octagon('TurretTop', TRIM, x, y, r + 0.32, z1 - 0.3, z1 + 0.4)
    lathe(nm('TurretCap'), TRIM, [((r + 0.12) * S, 0.0), ((r + 0.12) * S, 0.5 * S), (0.0, cap_h * S)], (0.0, 0.0, 0.0), segs=8,
          matrix=Matrix.Translation(PL.p(x, y, z1 + 0.4)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
    octagon('TurretBand', TRIM, x, y, (r + 0.12) * 0.62 + 0.2, z1 + 0.4 + cap_h * 0.38 - 0.25, z1 + 0.4 + cap_h * 0.38 + 0.25)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        for t in (0.16, 0.34, 0.55, 0.74):
            rr = (r + 0.12) * (1.0 - t)
            K.blob('trim', x + rr * math.cos(a), y + rr * math.sin(a), z1 + 0.4 + cap_h * t + 0.2, max(0.2, r * 0.13))
    if finial == 'gilt':
        FIN.append((PL.p(x, y, z1 + 0.6 + cap_h), max(0.3, r * 0.17) * S, 1.3))
    else:
        K.blob('trim', x, y, z1 + 0.6 + cap_h, max(0.3, r * 0.17), 1.5)


def roof_x(x0, x1, y0, y1, z0, z1, role='slate', courses=6):
    """A pitched roof along x, its slopes stepped in courses of slates."""
    K.prism_x(role, x0, x1, coursed_profile(y0, y1, z0, (y0 + y1) / 2, z1, courses, lip=0.14))


def roof_y(y0, y1, x0, x1, z0, z1, role='slate', courses=6):
    K.prism_y(role, y0, y1, coursed_profile(x0, x1, z0, (x0 + x1) / 2, z1, courses, lip=0.14))


def cresting(ax, ay, bx, by, z, h=1.4, step=0.8):
    """Iron cresting along a ridge: a rail at its foot and one across it, uprights between, fleurons on every other."""
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    K.turned_box('iron', (ax + bx) / 2, (ay + by) / 2, L, 0.18, z - 0.15, z + 0.2, a)
    K.turned_box('iron', (ax + bx) / 2, (ay + by) / 2, L, 0.12, z + h * 0.55, z + h * 0.55 + 0.12, a)
    n = max(1, int(L / step))
    for k in range(n + 1):
        x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        K.turned_box('iron', x, y, 0.12, 0.12, z, z + (h if k % 2 == 0 else h * 0.72), a)
        if k % 2 == 0:
            K.blob('iron', x, y, z + h + 0.12, 0.2, 1.6)


def fleche(x, y, z, r=1.3, h=2.2, cap=4.8):
    """A louvred ventilation turret on a ridge: eight posts round its dark core, a lead base and cornice, an octagonal
    slate spirelet with a lead band, an iron finial."""
    octagon('FlecheBase', LEAD, x, y, r + 0.15, z - 1.2, z + 0.4)
    octagon('FlecheCore', SHADE, x, y, r * 0.6, z + 0.3, z + 0.3 + h)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        px, py = x + r * math.cos(a), y + r * math.sin(a)
        K.box('lead', px - 0.16, py - 0.16, px + 0.16, py + 0.16, z + 0.3, z + 0.3 + h)
    octagon('FlecheTop', LEAD, x, y, r + 0.2, z + 0.3 + h, z + 0.7 + h)
    lathe(nm('FlecheCap'), SLATE, [((r + 0.05) * S, 0.0), (0.0, cap * S)], (0.0, 0.0, 0.0), segs=8,
          matrix=Matrix.Translation(PL.p(x, y, z + 0.7 + h)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
    octagon('FlecheBand', LEAD, x, y, (r + 0.05) * 0.55 + 0.12, z + 0.7 + h + cap * 0.45 - 0.2, z + 0.7 + h + cap * 0.45 + 0.2)
    K.box('iron', x - 0.08, y - 0.08, x + 0.08, y + 0.08, z + 0.5 + h + cap, z + 2.2 + h + cap)
    K.blob('iron', x, y, z + 1.4 + h + cap, 0.24)


def dormer(x, yf, z, w=2.0, h=2.2, cheek='trim', roof='slate'):
    """A dormer on a roof's front slope, its window a real opening: cheeks, a lintel and a sill round glass set back, a
    gabled roof over it."""
    hw = w / 2
    K.box(cheek, x - hw, yf, x - hw + 0.32, yf + 3.6, z, z + h)
    K.box(cheek, x + hw - 0.32, yf, x + hw, yf + 3.6, z, z + h)
    K.box(cheek, x - hw + 0.32, yf, x + hw - 0.32, yf + 3.6, z + h - 0.35, z + h)
    K.box(cheek, x - hw + 0.32, yf - 0.15, x + hw - 0.32, yf + 3.6, z - 0.3, z + 0.18)
    K.box('glass', x - hw + 0.32, yf + 0.55, x + hw - 0.32, yf + 3.6, z + 0.18, z + h - 0.35)
    K.prism_y(roof, yf - 0.25, yf + 3.8, [(x - hw - 0.25, z + h - 0.05), (x + hw + 0.25, z + h - 0.05), (x, z + h + w * 0.62)])


def chimney(x, y, z0, z1):
    """A stone chimney stack with its capping band and pots."""
    K.box('trim', x - 0.65, y - 1.25, x + 0.65, y + 1.25, z0, z1)
    K.box('trim', x - 0.85, y - 1.45, x + 0.85, y + 1.45, z1 - 0.55, z1 - 0.15)
    for k in (-0.6, 0.6):
        K.box('iron', x - 0.24, y + k - 0.24, x + 0.24, y + k + 0.24, z1 - 0.3, z1 + 0.8)


def pav_roof(x0, y0, x1, y1, z0, z1, inset, courses=6):
    """A steep pavilion roof: its slopes stepped in courses of slates up to a flat top ringed with iron cresting, an iron
    finial at each corner."""
    bm = K.bm('slate')
    for i in range(courses):
        a0, a1 = inset * i / courses, inset * (i + 1) / courses
        za = z0 + (z1 - z0) * i / courses
        zb = z0 + (z1 - z0) * (i + 1) / courses + (0.05 if i < courses - 1 else 0.0)
        lo = [(x0 + a0 - 0.14, y0 + a0 - 0.14), (x1 - a0 + 0.14, y0 + a0 - 0.14), (x1 - a0 + 0.14, y1 - a0 + 0.14), (x0 + a0 - 0.14, y1 - a0 + 0.14)]
        hi = [(x0 + a1, y0 + a1), (x1 - a1, y0 + a1), (x1 - a1, y1 - a1), (x0 + a1, y1 - a1)]
        add_prism(bm, [bm.verts.new(PL.p(x, y, za)) for x, y in lo], [bm.verts.new(PL.p(x, y, zb)) for x, y in hi])
    xa, ya, xb, yb = x0 + inset, y0 + inset, x1 - inset, y1 - inset
    for (px, py), (qx, qy) in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
        if math.hypot(qx - px, qy - py) > 0.6:
            cresting(px, py, qx, qy, z1, 1.5)
    for px, py in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)):
        K.box('iron', px - 0.12, py - 0.12, px + 0.12, py + 0.12, z1 - 0.1, z1 + 3.2)
        K.blob('iron', px, py, z1 + 2.4, 0.3, 1.5)


def parapet_skin(ax, ay, nx, ny, L, z0, z1, step=1.5, ends=0.6):
    """A parapet 0.5 m thick along a wall's head: a row of sunk pointed panels through its face, a coping, a cornice."""
    n = max(1, int((L - 2 * ends) / step))
    holes = [hole(ends + (L - 2 * ends) * (k + 0.5) / n, z0 + 0.35, 0.62, z1 - z0 - 0.75, 'panel', 'pointed', label=False, depth=0.22)
             for k in range(n)]
    skin(ax, ay, nx, ny, L, z0, z1, holes, 0.5)
    K.relief('trim', ax, ay, nx, ny, -0.05, 0.28, quad(0.0, z1 - 0.22, L, z1 + 0.14))
    K.relief('trim', ax, ay, nx, ny, -0.05, 0.45, quad(0.0, z0 - 0.4, L, z0 + 0.05))


def gable_x(xe, sgn, y0, y1, z0, apex):
    """A stone gable on a range's end at x = xe facing sgn: its coping standing proud along the rakes, crockets, a finial."""
    ym = (y0 + y1) / 2
    xa, xb = (xe - 0.9, xe) if sgn > 0 else (xe, xe + 0.9)
    K.prism_x('wall', xa, xb, [(y0, z0 - 0.1), (y1, z0 - 0.1), (ym, apex)])
    s = (apex - z0) / (ym - y0)
    cop = [(y0 - 0.35, z0 - 0.1), (ym, apex + 0.35 * s), (y1 + 0.35, z0 - 0.1), (y1 - 0.05, z0 - 0.1), (ym, apex - 0.1 * s), (y0 + 0.05, z0 - 0.1)]
    K.prism_x('trim', xa - (0.05 if sgn > 0 else 0.15), xb + (0.15 if sgn > 0 else 0.05), cop)
    for i in range(1, 5):
        t = i / 5
        for yy in (y0 + (ym - y0) * t, y1 + (ym - y1) * t):
            K.blob('trim', xe + sgn * 0.1, yy, z0 + (apex - z0) * t + 0.4 + 0.35 * s, 0.3)
    K.blob('trim', xe - sgn * 0.3, ym, apex + 0.35 * s + 0.7, 0.45, 1.8)


def spans(a, b, skip):
    """The parts of a to b outside the skipped stretches."""
    out, x = [], a
    for s0, s1 in sorted(skip):
        if s0 > x and s0 < b:
            out.append((x, min(s0, b)))
        x = max(x, s1)
    if b - x > 0.5:
        out.append((x, b))
    return [(p, q) for p, q in out if q - p > 0.5]


def range_x(x0, x1, y0, y1, pt, ridge, pins=10.0, skip=(), fleches=(), ends=(False, False)):
    """A range along x seen from its front (-y): its walls, a panelled parapet along the front, plain ones behind and at
    any free end (each free end gabled), pinnacles along the front, a slate roof with iron cresting and fleches."""
    K.box('wall', x0, y0, x1, y1, -0.3, pt - 2.0)
    parapet_skin(x0, y0, 0.0, -1.0, x1 - x0, pt - 2.0, pt)
    K.box('wall', x0, y1 - 0.5, x1, y1, pt - 2.05, pt)
    if ends[0]:
        K.box('wall', x0, y0 + 0.55, x0 + 0.5, y1 - 0.5, pt - 2.05, pt)
        gable_x(x0, -1.0, y0 + 0.55, y1, pt, ridge + 0.5)
    if ends[1]:
        K.box('wall', x1 - 0.5, y0 + 0.55, x1, y1 - 0.5, pt - 2.05, pt)
        gable_x(x1, 1.0, y0 + 0.55, y1, pt, ridge + 0.5)
    roof_x(x0 + (0.3 if ends[0] else -0.3), x1 - (0.3 if ends[1] else -0.3), y0 + 0.8, y1 - 0.8, pt - 2.2, ridge)
    ym = (y0 + y1) / 2
    for a, b in spans(x0 + 1.0, x1 - 1.0, skip):
        cresting(a, ym, b, ym, ridge)
    if pins:
        x = x0 + pins / 2
        while x < x1 - 1.0:
            if not any(a < x < b for a, b in skip):
                K.pinnacle(x, y0 + 0.28, pt - 0.3, 4.6, 0.85, shaft='pier', top='trim', crockets='trim')
            x += pins
    for x in fleches:
        fleche(x, ym, ridge + 0.3)


def range_y(x0, x1, y0, y1, pt, ridge, pins=10.0, fleches=(), ends=(False, False)):
    """A range along y seen from its +x side: as range_x, turned."""
    K.box('wall', x0, y0, x1, y1, -0.3, pt - 2.0)
    parapet_skin(x1, y0, 1.0, 0.0, y1 - y0, pt - 2.0, pt)
    K.box('wall', x0, y0, x0 + 0.5, y1, pt - 2.05, pt)
    for e, ye, sgn in ((ends[0], y0, 1.0), (ends[1], y1, -1.0)):
        if e:
            K.box('wall', x0 + 0.5, min(ye, ye + sgn * 0.5), x1 - 0.55, max(ye, ye + sgn * 0.5), pt - 2.05, pt)
    roof_y(y0 + (0.3 if ends[0] else -0.3), y1 - (0.3 if ends[1] else -0.3), x0 + 0.8, x1 - 0.8, pt - 2.2, ridge)
    xm = (x0 + x1) / 2
    cresting(xm, y0 + 1.0, xm, y1 - 1.0, ridge)
    if pins:
        y = y0 + pins / 2
        while y < y1 - 1.0:
            K.pinnacle(x1 - 0.28, y, pt - 0.3, 4.6, 0.85, shaft='pier', top='trim', crockets='trim')
            y += pins
    for y in fleches:
        fleche(xm, y, ridge + 0.3)


def lucarne(x, y, nx, ny, z, w, h, gable, out=0.8, body='trim', edge='trim', glass='shade'):
    """A gabled lucarne standing out of a spire's face at (x, y): cheeks, a lintel and a sill round a real opening set back
    0.6 m, a gabled roof with its edging and a finial."""
    hw = w / 2
    K.relief(body, x, y, nx, ny, -2.5, out, quad(-hw, z, -hw + 0.35, z + h))
    K.relief(body, x, y, nx, ny, -2.5, out, quad(hw - 0.35, z, hw, z + h))
    K.relief(body, x, y, nx, ny, -2.5, out, quad(-hw + 0.35, z + h - 0.35, hw - 0.35, z + h))
    K.relief(body, x, y, nx, ny, -2.5, out, quad(-hw + 0.35, z, hw - 0.35, z + 0.25))
    K.relief(glass, x, y, nx, ny, -2.5, out - 0.6, quad(-hw + 0.35, z + 0.25, hw - 0.35, z + h - 0.35))
    K.relief(body, x, y, nx, ny, -2.5, out + 0.1, [(-hw - 0.15, z + h - 0.02), (hw + 0.15, z + h - 0.02), (0.0, z + h + gable)])
    K.relief(edge, x, y, nx, ny, out - 0.05, out + 0.25, [(-hw - 0.32, z + h - 0.05), (0.0, z + h + gable + 0.28), (hw + 0.32, z + h - 0.05),
                                                       (hw + 0.02, z + h - 0.05), (0.0, z + h + gable - 0.12), (-hw - 0.02, z + h - 0.05)])
    K.blob(edge, *at(x, y, nx, ny, 0.0, out + 0.1), z + h + gable + 0.45, 0.3, 1.6)


FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))

# ------------------------------------------------------------------ the river front: its rows, panels and courses
D = 0.8                                            # the depth of the river front's window openings
PT_FR, PT_IP, PT_EP = 27.4, 30.5, 32.2             # the parapet tops: the ranges, the pavilions between, the end pavilions
FR_ROWS = [(2.0, 3.3, 1.8, 2, (), True), (7.9, 5.9, 1.8, 2, (0.55,), True), (16.4, 4.0, 1.8, 2, (), True), (21.9, 2.4, 1.8, 2, (), False)]
FR_PANELS = [(6.1, 0.75, 1.4, False), (14.65, 0.8, 1.5, True)]
FR_COURSES = [7.25, 15.75, 21.3]
IP_ROWS = FR_ROWS + [(25.5, 2.4, 1.8, 2, (), False)]
EP_ROWS = FR_ROWS + [(25.65, 3.0, 2.0, 2, (), True)]
BAY = 44.0 / 6

# the wings and the centre, in bays between buttress piers
K.box('wall', -112.5, D, 112.5, 16.0, -0.3, PT_FR)
SEGMENTS = ((-112.0, -68.0), (-55.0, 55.0), (68.0, 112.0))
for x0, x1 in SEGMENTS:
    n = round((x1 - x0) / BAY)
    b = (x1 - x0) / n
    facade(x0, 0.0, 0.0, -1.0, x1 - x0, PT_FR, FR_ROWS, FR_PANELS, FR_COURSES, 24.75,
           (25.8, 1.15, [b * (k + 0.5) + s for k in range(n) for s in (-2.25, -0.85, 0.85, 2.25)]),
           [b * (k + 0.5) + s for k in range(n) for s in (-1.6, 1.6)], [b * (k + 0.5) for k in range(n)], [b * k for k in range(1, n)], D)
    for k in range(n):                             # a dormer over each bay
        dormer(x0 + b * (k + 0.5), 3.0, 28.2)
roof_x(-118.0, 118.0, 1.6, 15.2, 26.2, 35.0)
for x0, x1 in SEGMENTS:
    cresting(x0 + 0.5, 8.4, x1 - 0.5, 8.4, 35.0)
for x in (-102.0, -84.0, -46.0, -21.0, 21.0, 46.0, 84.0, 102.0):
    chimney(x, 11.6, 30.0, 38.6)
for x in (-90.0, -27.5, 27.5, 90.0):
    fleche(x, 8.4, 35.3)

# the two pavilions between the wings and the centre
for x0 in (-68.0, 55.0):
    x1 = x0 + 13.0
    K.box('wall', x0, -2.5 + D, x1, 18.0, -0.3, PT_IP)
    facade(x0, -2.5, 0.0, -1.0, 13.0, PT_IP, IP_ROWS, FR_PANELS, FR_COURSES + [25.1], 28.3, (29.2, 0.95, [2.6 + 1.3 * k for k in range(7)]),
           [4.3, 8.7], [6.5], (), D)
    for cx in (x0 - 0.2, x1 + 0.2):
        turret(cx, -2.7, 1.6, -0.3, PT_IP + 3.6, 6.2, rings=FR_COURSES + [25.1, 28.6, PT_IP],
               tiers=((2.2, 3.4), (8.0, 5.8), (16.5, 3.9), (21.9, 2.4), (25.6, 2.2), (PT_IP + 0.6, 2.4)))
    pav_roof(x0 + 0.8, -1.7, x1 - 0.8, 17.2, PT_IP - 1.2, PT_IP + 8.4, 5.1)

# the end pavilions: the Lord Chancellor's (south) and the Speaker's House (north), its north face on Bridge Street
for x0 in (-133.0, 112.0):
    x1 = x0 + 21.0
    north = x0 > 0
    K.box('wall', x0, -4.0 + D, x1 - (D if north else 0.0), 20.0, -0.3, PT_EP)
    facade(x0, -4.0, 0.0, -1.0, 21.0, PT_EP, EP_ROWS, FR_PANELS, FR_COURSES + [25.15], 29.3, (30.3, 1.35, [2.9 + 1.4 * k for k in range(12)]),
           [5.2, 10.5, 15.8], [7.85, 13.15], (), D)
    if north:
        facade(x1, -4.0, 1.0, 0.0, 24.0, PT_EP, EP_ROWS, FR_PANELS, FR_COURSES + [25.15], 29.3, (30.3, 1.35, [2.9 + 1.4 * k for k in range(14)]),
               [5.5, 12.0, 18.5], [8.75, 15.25], (), D)
    for cx, cy in ((x0 - 0.25, -4.25), (x1 + 0.25, -4.25), (x0 - 0.25, 20.25), (x1 + 0.25, 20.25)):
        turret(cx, cy, 1.9, -0.3, PT_EP + 4.4, 7.4, rings=FR_COURSES + [25.15, 29.6, PT_EP, PT_EP + 4.4],
               tiers=((2.2, 3.4), (8.0, 5.8), (16.5, 3.9), (21.9, 2.4), (25.8, 2.9), (PT_EP + 0.6, 3.2)))
    pav_roof(x0 + 0.8, -3.2, x1 - 0.8, 19.2, PT_EP - 1.3, PT_EP + 10.8, 6.4)

# the north range from the Speaker's House back to Big Ben, its front on Bridge Street
K.box('wall', 112.2, 19.6, 131.0 - D, 33.5, -0.3, PT_FR)
facade(131.0, 19.6, 1.0, 0.0, 13.9, PT_FR, FR_ROWS, FR_PANELS, FR_COURSES, 24.75, (25.8, 1.15, [3.0 + 1.45 * k for k in range(7)]),
       [4.4, 9.5], [6.95], (), D)
roof_y(19.4, 33.4, 113.0, 129.4, 26.2, 35.0)
cresting(121.2, 20.8, 121.2, 33.0, 35.0)
# the south range from the Lord Chancellor's pavilion back to the Victoria Tower
range_y(-131.0, -112.2, 19.6, 57.8, PT_FR, 35.0, pins=9.5, fleches=(38.0,))

# ------------------------------------------------------------------ the courts behind: cross ranges, the spine, the chambers
for x0, x1 in ((-101.0, -91.0), (-47.5, -39.5), (39.5, 47.5), (91.0, 101.0)):
    range_y(x0, x1, 15.6, 36.4, 24.0, 29.0, pins=8.0)
range_y(-5.0, 5.0, 15.6, 33.5, 25.0, 29.5, pins=8.0)
range_x(-112.5, 117.4, 36.0, 50.0, 25.0, 32.4, pins=10.0, skip=((-63.0, -27.0), (-14.0, 14.0), (27.0, 63.0), (112.0, 118.0)),
        fleches=(-85.0, -20.0, 20.0, 82.0))


def chamber(x0, x1):
    """The Lords' or the Commons' chamber standing over the spine: a clerestory of tall two-light windows between
    buttress piers and their pinnacles, corner turrets, a steep slate roof between stone gables."""
    y0, y1, pt, ridge = 33.0, 53.0, 31.0, 41.0
    L, n = x1 - x0, 5
    b = L / n
    K.box('wall', x0, y0 + D, x1, y1, -0.3, pt)
    K.box('wall', x0, y0, x1, y0 + D + 0.05, -0.3, 20.05)
    holes = [hole(b * (k + 0.5), 21.6, 2.8, 6.4, 'glass', 'pointed', 2, (0.45,), True) for k in range(n)]
    holes += [hole(b * (k + 0.5) + s, 29.5, 0.6, 1.1, 'panel', 'pointed', label=False, depth=0.22) for k in range(n) for s in (-1.9, -0.65, 0.65, 1.9)]
    skin(x0, y0, 0.0, -1.0, L, 20.0, pt, holes, D)
    for z0, z1, d in ((20.82, 21.18, 0.38), (28.7, 29.3, 0.5), (pt - 0.25, pt + 0.15, 0.3)):
        K.relief('trim', x0, y0, 0.0, -1.0, -0.05, d, quad(0.0, z0, L, z1))
    for k in range(1, n):
        pier(x0, y0, 0.0, -1.0, b * k, -0.3, pt + 0.6, rings=(21.0, 29.0), pin=6.0)
    for cx in (x0 - 0.2, x1 + 0.2):
        turret(cx, y0 - 0.2, 1.7, -0.3, pt + 3.8, 6.6, rings=(21.0, 29.0, pt, pt + 3.8), tiers=((21.6, 6.4), (pt + 0.6, 2.6)))
    roof_x(x0 + 0.5, x1 - 0.5, y0 + D + 0.8, y1 - 0.8, pt - 1.2, ridge)
    cresting(x0 + 1.2, (y0 + D + y1) / 2, x1 - 1.2, (y0 + D + y1) / 2, ridge)
    gable_x(x1, 1.0, y0 + D, y1, pt, ridge + 0.6)
    gable_x(x0, -1.0, y0 + D, y1, pt, ridge + 0.6)


chamber(-62.0, -28.0)
chamber(28.0, 62.0)

# the Royal Gallery to the Victoria Tower, its links to the spine, St Stephen's Hall and its porch, the Commons' courts
range_x(-103.8, -14.0, 62.0, 76.0, 28.0, 35.0, pins=9.0, fleches=(-60.0,), ends=(False, True))
for x0 in (-60.0, -24.0):
    range_y(x0, x0 + 8.0, 49.6, 62.4, 23.0, 26.5, pins=0)
range_y(-7.5, 7.5, 54.0, 90.0, 28.5, 39.0, pins=9.0, fleches=(76.0,), ends=(False, True))
for sx in (-1.0, 1.0):
    turret(sx * 8.6, 90.4, 1.8, -0.3, 36.0, 7.0, rings=(12.0, 24.0, 28.5, 36.0), tiers=((26.0, 2.6), (29.4, 5.6)))
range_x(7.0, 92.0, 49.6, 64.0, 22.0, 29.0, pins=12.0, skip=((26.0, 64.0),), fleches=(74.0,), ends=(False, True))

# ------------------------------------------------------------------ Westminster Hall: the great roof, its lantern, the north front
WX0, WX1, WY0, WY1 = 18.0, 90.0, 66.0, 87.0
K.box('wall', WX0, WY0, WX1 - 1.0, WY1, -0.3, 15.0)
K.prism_x('lead', WX0 - 0.5, WX1 - 0.7, coursed_profile(WY0 - 0.4, WY1 + 0.4, 14.6, (WY0 + WY1) / 2, 31.5, 7, lip=0.14))
for x in (30.0, 42.0, 66.0, 78.0):
    dormer(x, 69.4, 20.6, 1.8, 1.8, cheek='lead', roof='lead')
skin(WX1, WY0, 1.0, 0.0, 21.0, -0.3, 24.4, [hole(10.5, 0.0, 4.2, 7.2, 'door', 'pointed'),
                                              hole(10.5, 9.4, 7.6, 13.6, 'glass', 'pointed', 5, (0.36, 0.62))], 1.0)
for z0, z1, d in ((-0.3, 1.4, 0.45), (8.4, 8.8, 0.38)):
    K.relief('trim', WX1, WY0, 1.0, 0.0, -0.05, d, quad(5.8, z0, 15.2, z1))
K.prism_x('wall', WX1 - 1.05, WX1, [(72.0, 24.3), (81.0, 24.3), (76.5, 31.9)])
K.prism_x('trim', WX1 - 1.1, WX1 + 0.2, [(71.6, 24.2), (76.5, 32.5), (81.4, 24.2), (81.0, 24.2), (76.5, 31.7), (72.0, 24.2)])
K.blob('trim', WX1 + 0.1, 76.5, 33.3, 0.5, 1.8)
for cy in (WY0 + 2.5, WY1 - 2.5):                 # the twin towers of the north front
    ty0, ty1 = cy - 3.5, cy + 3.5
    K.box('wall', WX1 - 5.0, ty0, WX1 + 1.0 - 0.6, ty1, -0.3, 25.0)
    skin(WX1 + 1.0, ty0, 1.0, 0.0, 7.0, -0.3, 25.0, [hole(3.5, 10.0, 1.3, 3.8, 'glass', 'pointed', 1), hole(3.5, 17.0, 1.3, 3.8, 'glass', 'pointed', 1)], 0.6)
    tw = [(WX1 - 5.0, ty0), (WX1 + 1.0, ty0), (WX1 + 1.0, ty1), (WX1 - 5.0, ty1)]
    for zc in (8.6, 15.4, 22.0):
        K.string_course('trim', tw, zc, out=0.3, h=0.4)
    K.plinth('trim', tw, h=1.4, out=0.35)
    K.band('trim', tw, 24.6, 25.4, 0.35)
    for px, py in tw:
        K.box('pier', px - 0.6, py - 0.6, px + 0.6, py + 0.6, -0.3, 25.6)
        K.pinnacle(px, py, 25.5, 5.4, 1.2, shaft='pier', top='trim', crockets='trim')
# the louvre lantern on the ridge
octagon('LanternBase', LEAD, 54.0, 76.5, 2.7, 30.4, 33.2)
octagon('LanternCore', SHADE, 54.0, 76.5, 1.6, 33.0, 37.2)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    px, py = 54.0 + 2.4 * math.cos(a), 76.5 + 2.4 * math.sin(a)
    K.box('lead', px - 0.22, py - 0.22, px + 0.22, py + 0.22, 33.1, 37.2)
octagon('LanternTop', LEAD, 54.0, 76.5, 2.9, 37.2, 37.7)
lathe(nm('LanternCap'), LEAD, [(2.7 * S, 0.0), (2.7 * S, 0.4 * S), (1.2 * S, 3.2 * S), (0.0, 6.4 * S)], (0.0, 0.0, 0.0), segs=8,
      matrix=Matrix.Translation(PL.p(54.0, 76.5, 37.7)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
K.box('iron', 53.9, 76.4, 54.1, 76.6, 43.6, 46.2)
K.blob('iron', 54.0, 76.5, 45.0, 0.3)

# ------------------------------------------------------------------ the Central Tower: the lobby's octagon, the lantern, the spire
CX, CY, CR = 0.0, 44.0, 9.6
octagon('Lobby', WALL, CX, CY, 12.6, -0.3, 31.0)
octagon('LobbyCornice', TRIM, CX, CY, 12.95, 30.4, 31.0)
octagon('LobbyParapet', WALL, CX, CY, 12.75, 31.0, 32.8)
octagon('LobbyCoping', TRIM, CX, CY, 12.95, 32.6, 33.0)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    K.pinnacle(CX + 12.7 * math.cos(a), CY + 12.7 * math.sin(a), 32.7, 5.8, 1.1, shaft='pier', top='trim', crockets='trim')
octagon('Drum', WALL, CX, CY, CR - 0.8 / math.cos(math.pi / 8), 31.0, 63.0)
CA, CW = CR * math.cos(math.pi / 8), 2 * CR * math.sin(math.pi / 8)
for k in range(8):
    phi = k * math.pi / 4
    nx, ny = math.cos(phi), math.sin(phi)
    ax, ay = CX + CR * math.cos(phi - math.pi / 8), CY + CR * math.sin(phi - math.pi / 8)
    holes = [hole(CW / 2, 33.0, 3.0, 5.2, 'panel', 'pointed', label=False, depth=0.35),
             hole(CW / 2, 40.0, 3.0, 16.6, 'glass', 'pointed', 2, (0.5,), True)]
    holes += [hole(CW / 2 + s, 62.9, 0.7, 1.3, 'panel', 'pointed', label=False, depth=0.25) for s in (-1.475, 0.0, 1.475)]
    skin(ax, ay, nx, ny, CW, 31.0, 64.8, holes, 0.8)
    for z0, z1, d in ((39.0, 39.4, 0.38), (61.6, 62.5, 0.5), (64.55, 64.95, 0.3)):
        K.relief('trim', ax, ay, nx, ny, -0.05, d, quad(0.0, z0, CW, z1))
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    K.turned_box('pier', CX + CR * math.cos(a), CY + CR * math.sin(a), 2.0, 2.0, 30.8, 65.4, a)
    K.pinnacle(CX + (CR + 0.2) * math.cos(a), CY + (CR + 0.2) * math.sin(a), 65.3, 7.5, 1.3, shaft='pier', top='trim', crockets='trim')
CZ = 63.4
lathe(nm('CentralSpire'), TRIM, [(8.4 * S, 0.0), (8.4 * S, 1.2 * S), (7.3 * S, 4.0 * S), (0.0, 37.0 * S)], (0.0, 0.0, 0.0), segs=8,
      matrix=Matrix.Translation(PL.p(CX, CY, CZ)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
for t in (0.27, 0.56):
    zz = 4.0 + 33.0 * t
    octagon('SpireBand', TRIM, CX, CY, 7.3 * (1.0 - t) + 0.35, CZ + zz - 0.35, CZ + zz + 0.35)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    for t in (0.08, 0.18, 0.37, 0.47, 0.66, 0.76, 0.86):
        rr = 7.3 * (1.0 - t)
        K.blob('trim', CX + rr * math.cos(a), CY + rr * math.sin(a), CZ + 4.0 + 33.0 * t + 0.3, 0.42)
for k in range(4):
    phi = k * math.pi / 2
    fd = 7.3 * (1.0 - 2.4 / 33.0) * math.cos(math.pi / 8)
    lucarne(CX + fd * math.cos(phi), CY + fd * math.sin(phi), math.cos(phi), math.sin(phi), CZ + 6.4, 1.7, 2.8, 1.5)
K.blob('trim', CX, CY, CZ + 37.2, 0.55, 1.6)
FIN.append((PL.p(CX, CY, CZ + 38.4), 0.55 * S, 1.3))

# ------------------------------------------------------------------ the Victoria Tower
VX, VY, VA, VD = -116.0, 70.0, 12.5, 1.0
VTOP = 89.0
K.box('wall', VX - VA, VY - VA + VD, VX + VA - VD, VY + VA, -0.3, VTOP)
for ax, ay, nx, ny in ((VX - VA, VY - VA, 0.0, -1.0), (VX + VA, VY - VA, 1.0, 0.0)):
    holes = []
    for u in (6.9, 12.5, 18.1):
        holes.append(hole(u, 29.0, 3.2, 12.0, 'glass', 'pointed', 2, (0.45,), True))
        holes.append(hole(u, 51.5, 3.2, 14.5, 'glass', 'pointed', 2, (0.33, 0.66), True))
        holes.append(hole(u, 73.2, 3.4, 14.0, 'glass', 'pointed', 2, (0.5,), True))
    for k in range(-3, 4):
        holes.append(hole(12.5 + 2.1 * k, 44.0, 1.3, 4.8, 'niche', 'pointed', label=False, depth=0.8))
    for k in range(-4, 5):
        holes.append(hole(12.5 + 1.9 * k, 68.6, 1.1, 2.5, 'panel', 'pointed', label=False, depth=0.3))
        holes.append(hole(12.5 + 1.9 * k, 90.6, 1.0, 2.4, 'through', 'pointed', label=False))
    skin(ax, ay, nx, ny, 25.0, -0.3, 94.0, holes, VD)
    for z0, z1, d in ((-0.3, 1.8, 0.45), (27.42, 27.78, 0.4), (42.12, 42.48, 0.4), (50.42, 50.78, 0.4), (67.62, 67.98, 0.4), (72.12, 72.48, 0.4),
                      (88.4, 89.4, 0.55), (93.8, 94.3, 0.3)):
        K.relief('trim', ax, ay, nx, ny, -0.05, d, quad(0.0, z0, 25.0, z1))
    for u in (9.7, 15.3):
        for z0, z1 in ((27.8, 42.1), (51.0, 67.6), (72.5, 88.4)):
            K.relief('trim', ax, ay, nx, ny, -0.05, 0.32, quad(u - 0.25, z0, u + 0.25, z1))
K.box('wall', VX - VA, VY + VA - 0.9, VX + VA - VD, VY + VA, VTOP - 0.05, 94.0)
K.box('wall', VX - VA, VY - VA + VD, VX - VA + 0.9, VY + VA - 0.9, VTOP - 0.05, 94.0)
K.polygon_roof('lead', [(VX - VA + 0.9, VY - VA + 1.05), (VX + VA - 1.05, VY - VA + 1.05), (VX + VA - 1.05, VY + VA - 0.9), (VX - VA + 0.9, VY + VA - 0.9)],
               (VX, VY, 92.2), VTOP - 0.05)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        turret(VX + sx * (VA + 0.4), VY + sy * (VA + 0.4), 2.9, -0.3, 98.5, 12.0, rings=(27.6, 42.3, 50.6, 67.8, 72.3, 88.9, 94.0),
               tiers=((28.6, 12.6), (43.2, 6.2), (51.6, 15.2), (73.0, 14.6), (89.6, 3.8), (94.6, 3.2)), finial='gilt')
for (ax, ay, nx, ny) in ((VX - VA, VY - VA, 0.0, -1.0), (VX + VA, VY - VA, 1.0, 0.0), (VX + VA, VY + VA, 0.0, 1.0), (VX - VA, VY + VA, -1.0, 0.0)):
    for u in (7.7, 17.3):
        K.pinnacle(*at(ax, ay, nx, ny, u, -0.5), 93.9, 7.0, 1.3, shaft='pier', top='trim', crockets='trim')
# the flagstaff and the Union Flag, flying towards Big Ben
cylinder(nm('Flagstaff'), M['white'], 0.32 * S, (124.0 - 91.5) * S, PL.p(VX, VY, 91.5), segs=10)
FIN.append((PL.p(VX, VY, 124.3), 0.55 * S, 1.0))
FW, FH, FZ, FXA = 9.6, 4.8, 118.6, VX + 0.35


def clip(poly, a, b, c):
    """The part of a convex polygon where a*u + b*v <= c."""
    out = []
    for (u0, v0), (u1, v1) in zip(poly, poly[1:] + poly[:1]):
        f0, f1 = a * u0 + b * v0 - c, a * u1 + b * v1 - c
        if f0 <= 0:
            out.append((u0, v0))
        if f0 * f1 < 0:
            t = f0 / (f0 - f1)
            out.append((u0 + (u1 - u0) * t, v0 + (v1 - v0) * t))
    return out


def flag_band(role, diag, half, d0, d1):
    """A diagonal band of the flag `half` metres either side of a corner-to-corner line, as a layer d0 to d1 proud."""
    rect = quad(0.0, 0.0, FW, FH)
    ln = math.hypot(FW, FH)
    a, b = (-FH / ln, FW / ln) if diag > 0 else (FH / ln, FW / ln)
    c0 = 0.0 if diag > 0 else FH * FW / ln
    poly = clip(clip(rect, a, b, c0 + half), -a, -b, -(c0 - half))
    K.relief(role, FXA, VY, 0.0, -1.0, d0, d1, [(u, FZ + v) for u, v in poly])


K.relief('flagBlue', FXA, VY, 0.0, -1.0, -0.06, 0.06, quad(0.0, FZ, FW, FZ + FH))
flag_band('white', 1, 0.62, 0.04, 0.1)
flag_band('white', -1, 0.62, 0.04, 0.13)
flag_band('flagRed', 1, 0.24, 0.11, 0.16)
flag_band('flagRed', -1, 0.24, 0.11, 0.19)
cw, cr_ = 0.8, 0.48
K.relief('white', FXA, VY, 0.0, -1.0, 0.17, 0.23, [(0.0, FZ + FH / 2 - cw), (FW / 2 - cw, FZ + FH / 2 - cw), (FW / 2 - cw, FZ), (FW / 2 + cw, FZ), (FW / 2 + cw, FZ + FH / 2 - cw),
                                                   (FW, FZ + FH / 2 - cw), (FW, FZ + FH / 2 + cw), (FW / 2 + cw, FZ + FH / 2 + cw), (FW / 2 + cw, FZ + FH),
                                                   (FW / 2 - cw, FZ + FH), (FW / 2 - cw, FZ + FH / 2 + cw), (0.0, FZ + FH / 2 + cw)])
K.relief('flagRed', FXA, VY, 0.0, -1.0, 0.22, 0.27, [(0.0, FZ + FH / 2 - cr_), (FW / 2 - cr_, FZ + FH / 2 - cr_), (FW / 2 - cr_, FZ), (FW / 2 + cr_, FZ),
                                                     (FW / 2 + cr_, FZ + FH / 2 - cr_), (FW, FZ + FH / 2 - cr_), (FW, FZ + FH / 2 + cr_), (FW / 2 + cr_, FZ + FH / 2 + cr_),
                                                     (FW / 2 + cr_, FZ + FH), (FW / 2 - cr_, FZ + FH), (FW / 2 - cr_, FZ + FH / 2 + cr_), (0.0, FZ + FH / 2 + cr_)])

# ------------------------------------------------------------------ Big Ben: the Elizabeth Tower
BX, BY, BA, BD = 124.0, 40.0, 6.75, 0.7
TIERS = [2.6, 9.4, 16.2, 23.0, 29.8, 36.6, 43.4, 50.2, 56.6]
K.box('wall', BX - BA, BY - BA + BD, BX + BA - BD, BY + BA, -0.3, 57.0)
for ax, ay, nx, ny in ((BX - BA, BY - BA, 0.0, -1.0), (BX + BA, BY - BA, 1.0, 0.0)):
    holes = []
    for t, (z0, z1) in enumerate(zip(TIERS, TIERS[1:])):
        for b, u in enumerate((3.35, 6.75, 10.15)):
            if t == 0 and b == 1 and nx > 0:
                holes.append(hole(u, z0 + 0.4, 2.3, 5.4, 'door', 'pointed'))
            elif b == 1 and t % 2 == 1:
                holes.append(hole(u, z0 + 0.8, 1.5, z1 - z0 - 1.8, 'glass', 'pointed', 1))
            else:
                holes.append(hole(u, z0 + 0.7, 2.3, z1 - z0 - 1.6, 'panel', 'pointed', label=False, depth=0.35))
    skin(ax, ay, nx, ny, 13.5, -0.3, 57.0, holes, BD)
    for zt in TIERS[1:-1]:
        K.relief('trim', ax, ay, nx, ny, -0.05, 0.36, quad(0.0, zt - 0.2, 13.5, zt + 0.2))
    for u in (5.05, 8.45):
        K.relief('trim', ax, ay, nx, ny, -0.05, 0.28, quad(u - 0.2, 2.8, u + 0.2, 56.4))
for sx in (-1.0, 1.0):                             # the clasping corner piers, panelled in tiers
    for sy in (-1.0, 1.0):
        cx, cy = BX + sx * (BA - 0.55), BY + sy * (BA - 0.55)
        sq = [(cx - 1.0, cy - 1.0), (cx + 1.0, cy - 1.0), (cx + 1.0, cy + 1.0), (cx - 1.0, cy + 1.0)]
        K.box('pier', cx - 1.0, cy - 1.0, cx + 1.0, cy + 1.0, -0.3, 57.2)
        for zt in TIERS[1:-1]:
            K.band('trim', sq, zt - 0.22, zt + 0.22, 0.14)
        for nx, ny in ((0.0, -1.0), (1.0, 0.0)):
            fx, fy = cx + nx * 1.0, cy + ny * 1.0
            for z0, z1 in zip(TIERS, TIERS[1:]):
                K.relief('trim', fx, fy, nx, ny, -0.05, 0.2, [(a, z0 + 0.7 + b) for a, b in K.arch_band(1.35, z1 - z0 - 1.3, 0.85, z1 - z0 - 1.55, 'pointed')])
K.box('trim', BX - BA - 0.9, BY - BA - 0.9, BX + BA + 0.9, BY + BA + 0.9, -0.3, 1.6)
K.box('trim', BX - BA - 0.6, BY - BA - 0.6, BX + BA + 0.6, BY + BA + 0.6, 1.55, 2.2)
bm = K.bm('trim')                                  # the corbelling out to the clock stage
add_prism(bm, [bm.verts.new(PL.p(BX + a * 7.0, BY + b * 7.0, 56.3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
          [bm.verts.new(PL.p(BX + a * 7.65, BY + b * 7.65, 57.7)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

# the clock stage and its four dials
K.box('wall', BX - 7.5, BY - 7.5, BX + 7.5, BY + 7.5, 57.6, 70.6)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        octagon('ClockShaft', PIER, BX + sx * 7.45, BY + sy * 7.45, 0.95, 57.5, 70.9)
        K.pinnacle(BX + sx * 7.45, BY + sy * 7.45, 70.8, 5.6, 1.25, shaft='pier', top='trim', crockets='trim')
K.band('trim', [(BX - 7.5, BY - 7.5), (BX + 7.5, BY - 7.5), (BX + 7.5, BY + 7.5), (BX - 7.5, BY + 7.5)], 70.2, 70.95, 0.3)
ZC = 64.2


def clock_face(nx, ny):
    """A dial: the Prussian blue square surround with its gilt border, spandrels and inscription; the gilt ring, the opal
    glass, the iron chapter ring with its hour marks, the inner ring, tracery, rosette and boss, the hands at ten past ten."""
    cx, cy = BX + nx * 7.5, BY + ny * 7.5
    K.relief('prussian', cx, cy, nx, ny, -0.05, 0.3, quad(-5.8, 58.3, 5.8, 70.1))
    K.relief('gilt', cx, cy, nx, ny, 0.2, 0.46, quad(-5.8, 69.75, 5.8, 70.1))
    K.relief('gilt', cx, cy, nx, ny, 0.2, 0.46, quad(-5.8, 58.3, 5.8, 58.6))
    K.relief('gilt', cx, cy, nx, ny, 0.2, 0.44, quad(-5.8, 58.3, -5.45, 70.1))
    K.relief('gilt', cx, cy, nx, ny, 0.2, 0.44, quad(5.45, 58.3, 5.8, 70.1))
    for su in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            u0, z0 = su * 5.45, ZC + sz * 5.55
            K.relief('gilt', cx, cy, nx, ny, 0.2, 0.42, [(u0, z0), (u0 - su * 3.4, z0), (u0, z0 - sz * 3.4)])
            K.blob('prussian', *at(cx, cy, nx, ny, u0 - su * 1.05, 0.42), z0 - sz * 1.05, 0.42, 1.0)
    for k in range(22):
        u = -4.62 + 0.44 * k
        K.relief('gilt', cx, cy, nx, ny, 0.2, 0.42, quad(u - 0.13, 58.78, u + 0.13, 59.22))
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')

    def disc(name, mat, r, d0, d1, r_in=None):
        T = Matrix.Translation(PL.p(cx + nx * d0, cy + ny * d0, ZC)) @ rot
        if r_in is None:
            cylinder(nm(name), mat, r * S, (d1 - d0) * S, (0.0, 0.0, 0.0), segs=56, matrix=T)
        else:
            annulus(nm(name), mat, r * S, r_in * S, 0.0, (d1 - d0) * S, segs=56, matrix=T)
    disc('DialRing', GILT, 4.85, 0.22, 0.55, 4.4)
    disc('Dial', DIAL, 4.42, 0.15, 0.42)
    disc('Chapter', IRON, 4.36, 0.38, 0.57, 3.96)
    disc('DialInner', IRON, 2.9, 0.38, 0.52, 2.62)
    disc('Rosette', IRON, 0.85, 0.38, 0.5, 0.64)
    disc('Boss', IRON, 0.42, 0.4, 0.8)
    tx, ty = -ny, nx
    up = Vector((0.0, 0.0, 1.0))

    def pt(r, a, d):
        q = PL.p(cx + nx * d + tx * r * math.sin(a), cy + ny * d + ty * r * math.sin(a), ZC + r * math.cos(a))
        return q
    for k in range(12):
        a = 2 * math.pi * k / 12
        bar(nm('HourMark'), IRON, pt(3.02, a, 0.5), pt(3.9, a, 0.5), (0.52 if k % 3 == 0 else 0.34) * S)
        bar(nm('Tracery'), IRON, pt(0.82, a + math.pi / 12, 0.46), pt(2.66, a + math.pi / 12, 0.46), 0.15 * S)
    bar(nm('HourHand'), IRON, pt(-0.5, math.radians(305.0), 0.68), pt(2.5, math.radians(305.0), 0.68), 0.4 * S)
    bar(nm('MinuteHand'), IRON, pt(-0.7, math.radians(60.0), 0.78), pt(3.75, math.radians(60.0), 0.78), 0.27 * S)


for nx, ny in FACES:
    clock_face(nx, ny)

# the belfry: deep louvred openings on its two faces to the camera, corner piers, its cornice
K.box('wall', BX - 6.8, BY - 6.8 + 1.2, BX + 6.8 - 1.2, BY + 6.8, 70.5, 80.6)
for ax, ay, nx, ny in ((BX - 6.8, BY - 6.8, 0.0, -1.0), (BX + 6.8, BY - 6.8, 1.0, 0.0)):
    skin(ax, ay, nx, ny, 13.6, 70.5, 80.6, [hole(u, 71.6, 2.5, 7.7, 'louvre', 'pointed') for u in (2.75, 6.8, 10.85)], 1.2)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        cx, cy = BX + sx * 6.5, BY + sy * 6.5
        K.box('pier', cx - 0.7, cy - 0.7, cx + 0.7, cy + 0.7, 70.5, 81.0)
K.band('trim', [(BX - 6.8, BY - 6.8), (BX + 6.8, BY - 6.8), (BX + 6.8, BY + 6.8), (BX - 6.8, BY + 6.8)], 80.3, 80.95, 0.4)
# the pierced gallery round the spire's foot, its pinnacles
for ax, ay, nx, ny in ((BX - 7.1, BY - 7.1, 0.0, -1.0), (BX + 7.1, BY - 7.1, 1.0, 0.0), (BX + 7.1, BY + 7.1, 0.0, 1.0), (BX - 7.1, BY + 7.1, -1.0, 0.0)):
    skin(ax, ay, nx, ny, 14.2, 80.9, 82.7, [hole(2.2 + 1.63 * k, 81.2, 0.95, 1.2, 'through', 'pointed', label=False) for k in range(7)], 0.55)
    for u in (4.75, 9.45):
        K.pinnacle(*at(ax, ay, nx, ny, u, -0.28), 82.6, 4.6, 0.8, shaft='pier', top='trim', crockets='trim')
K.band('trim', [(BX - 7.1, BY - 7.1), (BX + 7.1, BY - 7.1), (BX + 7.1, BY + 7.1), (BX - 7.1, BY + 7.1)], 82.55, 82.95, 0.2)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.pinnacle(BX + sx * 7.1, BY + sy * 7.1, 80.9, 8.6, 1.8, shaft='pier', top='trim', crockets='trim')

# the spire: Prussian blue iron with gilt hips and bands, two tiers of lucarnes, the Ayrton Light, the spirelet, orb and cross
ZS = 81.4
SP = [(6.4, 0.0), (6.4, 1.0), (6.05, 2.6), (5.0, 5.6), (3.7, 9.0), (2.5, 12.2), (1.75, 15.2)]
lathe(nm('Spire'), SPIRE_IRON, [(hw * math.sqrt(2) * S, z * S) for hw, z in SP], (0.0, 0.0, 0.0), segs=4,
      matrix=Matrix.Translation(PL.p(BX, BY, ZS)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        tube(nm('SpireHip'), GILT, [PL.p(BX + sx * (hw + 0.05), BY + sy * (hw + 0.05), ZS + z) for hw, z in SP[1:]], 0.24 * S)


def spire_hw(z):
    """The spire's half width at z metres over its foot."""
    for (h0, z0), (h1, z1) in zip(SP, SP[1:]):
        if z0 <= z <= z1:
            return h0 + (h1 - h0) * (z - z0) / (z1 - z0) if z1 > z0 else h0
    return SP[-1][0]


for z in (2.6, 9.0, 13.6):
    hw = spire_hw(z) + 0.18
    lathe(nm('SpireBand'), GILT, [(hw * math.sqrt(2) * S, 0.0), (hw * math.sqrt(2) * S, 0.42 * S)], (0.0, 0.0, 0.0), segs=4,
          matrix=Matrix.Translation(PL.p(BX, BY, ZS + z - 0.21)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
for nx, ny in FACES:
    for z, w, h, g in ((3.0, 3.0, 3.3, 2.1), (9.4, 1.9, 2.2, 1.4)):
        hw = spire_hw(z)
        lucarne(BX + nx * hw, BY + ny * hw, nx, ny, ZS + z, w, h, g, out=0.9, body='prussian', edge='gilt', glass='shade')
ZL = ZS + 15.2
K.box('gilt', BX - 1.95, BY - 1.95, BX + 1.95, BY + 1.95, ZL - 0.2, ZL + 0.25)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.box('gilt', BX + sx * 1.55 - 0.22, BY + sy * 1.55 - 0.22, BX + sx * 1.55 + 0.22, BY + sy * 1.55 + 0.22, ZL + 0.2, ZL + 3.0)
K.box('lamp', BX - 1.15, BY - 1.15, BX + 1.15, BY + 1.15, ZL + 0.2, ZL + 3.0)
K.box('gilt', BX - 1.95, BY - 1.95, BX + 1.95, BY + 1.95, ZL + 2.95, ZL + 3.4)
lathe(nm('Spirelet'), SPIRE_IRON, [(1.75 * math.sqrt(2) * S, 0.0), (1.75 * math.sqrt(2) * S, 0.3 * S), (0.0, 6.2 * S)], (0.0, 0.0, 0.0), segs=4,
      matrix=Matrix.Translation(PL.p(BX, BY, ZL + 3.4)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        tube(nm('SpireletHip'), GILT, [PL.p(BX + sx * 1.8, BY + sy * 1.8, ZL + 3.7), PL.p(BX, BY, ZL + 9.6)], 0.16 * S)
ZO = ZL + 9.5
lathe(nm('Orb'), GILT, [(0.0, 0.0), (0.45 * S, 0.12 * S), (0.62 * S, 0.55 * S), (0.45 * S, 1.0 * S), (0.0, 1.15 * S)], PL.p(BX, BY, ZO), segs=16, smooth=True)
bar(nm('Cross'), GILT, PL.p(BX, BY, ZO + 1.0), PL.p(BX, BY, ZO + 3.6), 0.26 * S)
bar(nm('CrossArm'), GILT, PL.p(BX - 0.75, BY, ZO + 2.75), PL.p(BX + 0.75, BY, ZO + 2.75), 0.24 * S)
print('BIG BEN TOP', round(ZO + 3.6, 1))

# ------------------------------------------------------------------ the river terrace: its granite wall and piers
K.box('granite', -XW, WALL_Y0, XW, WALL_Y1, -0.3, 1.25)
K.box('granite', -XW, WALL_Y0 - 0.25, XW, WALL_Y1 + 0.25, 1.2, 1.55)
n = int(2 * XW / 18.0)
for k in range(n + 1):
    x = -XW + 2 * XW * k / n
    K.box('granite', x - 1.1, WALL_Y0 - 0.4, x + 1.1, WALL_Y1 + 0.4, -0.3, 2.0)
    K.box('granite', x - 1.3, WALL_Y0 - 0.6, x + 1.3, WALL_Y1 + 0.6, 1.95, 2.35)

K.build(ROLES, 'pw')
blob_cloud('pwFinials', GILT, FIN, subdivisions=2)
K.people([(x, y, 0.0) for x, y in ((-96.0, -9.0), (-93.5, -7.5), (-41.0, -10.5), (-12.0, -6.5), (18.0, -9.5), (21.0, -8.0), (63.0, -11.0), (97.0, -7.0))],
         PL.people_scale(1.5), seed=1859)
R = Matrix.Rotation(TURN, 4, 'Z')                  # the palace turned as one onto the tile's long line
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = R @ ob.matrix_world

render('big-ben')
