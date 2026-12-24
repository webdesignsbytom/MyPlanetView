# Champagne Hillsides, Houses and Cellars in the high-quality look (hq.py, parts.py, scenery.py): one of the
# champagne houses on the Avenue de Champagne in Épernay. The brick-and-stone mansion of the 1850s: its main
# block between two taller corner pavilions, red brick walls with white stone quoins at every corner, stone
# plinth, string course and cornice; tall windows in stone surrounds with keystones, sills and little cornices,
# their glass set back behind white glazing bars; the centre stepping forward with its round-headed door between
# pilasters, the balcony over it, the brick frontispiece rising through the roof under its stone pediment; the
# steep grey slate roofs, hipped, with stone dormers on the cornice, iron cresting along the ridges, finials,
# tall brick chimneys banded in stone. The flight of steps up to the door, the court of honour in gravel with
# its two lawns edged in box, topiary cones, clipped trees, hedges at the sides, the dwarf wall and iron railing
# between stone piers with the gates in the middle; the pavement of the avenue in front with its lamps. To the
# west the house's cellar entrance: a white chalk-stone pavilion under a slate pyramid, the great round arch of
# its carriage doorway in voussoirs with a keystone, the dark way down into the cellars, barrels stacked
# outside on the setts. Lawns and groves of trees behind; visitors on the pavement, in the court, at the cellars.
# Run: blender -b --factory-startup -P champagne-hillsides.py -- champagne-hillsides-1024.png 1024 champagne-hillsides.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.046
PA = Plan(S)
OX, OY = 0.18, 0.12                     # the house's centre on the tile
rng = random.Random(20650698)


def to_tile(u, v):
    return (OX + u * S, OY + v * S)


def to_local(x, y):
    return ((x - OX) / S, (y - OY) / S)


def N(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


COURT = (-21.0, 21.0, -18.0, -8.4)                        # the court of honour, gravel
FRONT = (-13.0, 13.0, -8.6, -5.8)                         # the gravel before the main block
PANELS = [(5.0, 15.5, -15.8, -11.2), (-15.5, -5.0, -15.8, -11.2)]   # its two lawns
APRON = (-33.0, -21.0, -10.5, -4.0)                      # the setts before the cellar entrance
WALK = (-24.0, -20.5, -12.6, -8.4)                       # through the hedge from the court to the cellars
PAVEMENT = (-17.0, 17.0, -21.6, -18.4)                    # the avenue's pavement
HOUSE = (-21.5, 21.5, -11.5, 7.5)
CELLAR = (-32.5, -22.5, -4.5, 5.5)
ZF = 10.2                                                 # the main cornice's top
ZP = 13.0                                                 # the pavilions' cornice


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def lawn(x, y):
    """The lawns all but flat, a little roll in them, down to the base's top at the rim."""
    z = 0.22 * N(x * 2.2, y * 2.2, 1.0) + 0.08 * N(x * 5.0, y * 5.0, 2.0)
    return S * z * (1.0 - sst(1.15, 1.45, math.hypot(x, y)))


class Site:
    """The court's gravel, the pavement's paving, the setts before the cellars."""
    order = 0

    def __init__(self, land):
        self.gravel = land.mat(material('chGravel', '#dcd1b8', 0.95, vary='#cec2a7', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.05 * S)))
        self.pave = land.mat(ashlar('chPave', '#bdb5a6', '#9d968a', '#c8c0b1', 1.2, 0.8, S))
        self.setts = land.mat(ashlar('chSetts', '#aaa397', '#878074', '#b6afa2', 0.4, 0.28, S))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if any(in_rect(u, v, p) for p in PANELS):
            return None
        if in_rect(u, v, COURT) or in_rect(u, v, FRONT) or in_rect(u, v, WALK):
            return self.gravel
        if in_rect(u, v, APRON):
            return self.setts
        if in_rect(u, v, PAVEMENT):
            return self.pave
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 2.0
        return not any(in_rect(u, v, q, m) for q in (COURT, APRON, PAVEMENT, HOUSE, CELLAR, WALK))

    def dress(self):
        pass


land = Land(base=lawn, grass=('#6f9a43', '#7aa24b'), earth='#7d6a4f')
site = land.add(Site(land))
land.build(rings=320, segs=1000)
ZC = land.z(OX, OY)

# ------------------------------------------------------------------ materials
BRICK = cavity(rubble('chBrick', '#a95a3f', '#cdbca3', 0.42, 0.15, S, vary='#b8694b', joint=0.1), 0.02, 0.5)
STONE = cavity(material('chStone', '#ece5d4', 0.75, vary='#e0d8c5', vary_scale=1.0 / (0.8 * S), bump=0.15, bump_scale=1.0 / (0.05 * S)), 0.025, 0.5)
CHALK = cavity(ashlar('chChalk', '#e3dbc7', '#c3baa5', '#ebe4d2', 1.0, 0.45, S), 0.025, 0.5)
SLATE = cavity(banded(material('chSlate', '#535c66', 0.55, vary='#4a525b', vary_scale=1.0 / (1.2 * S), bump=0.25, bump_scale=1.0 / (0.15 * S)),
                      'Z', 1.0 / (0.32 * S), strength=0.45), 0.02, 0.5)
IRON = material('chIron', '#2e3134', 0.45, metallic=0.6)
GLASS = material('chGlass', '#3a424c', 0.25)
FRAME = material('chFrame', '#f1ede4', 0.6)
DOOR = material('chDoor', '#3e4a3c', 0.6, vary='#36412f', vary_scale=1.0 / (0.4 * S))
SHADE = material('chShade', '#221e1b', 0.95)
HEDGE = cavity(material('chHedge', '#355f30', 0.85, vary='#2c5328', vary_scale=1.0 / (1.0 * S), bump=0.6, bump_scale=1.0 / (0.12 * S)), 0.03, 0.5)
WOOD = material('chWood', '#8c5f3b', 0.7, vary='#7a5233', vary_scale=1.0 / (0.15 * S))
TRUNK = material('chTrunk', '#5e4a38', 0.9)
LAMPG = material('chLampGlass', '#efe6c8', 0.3)
MATS = {'brick': BRICK, 'stone': STONE, 'chalk': CHALK, 'slate': SLATE, 'iron': IRON, 'glass': GLASS, 'frame': FRAME, 'door': DOOR,
        'shade': SHADE, 'hedge': HEDGE, 'wood': WOOD, 'trunk': TRUNK, 'lampGlass': LAMPG, 'dark': SHADE}


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the details, all standing proud or set back
def cwin(K, x, y, z, w, h, nx, ny, shape='rect', hood=None, key=True, m=0.32):
    """A window in its stone surround standing 0.26 m proud of the brick; the glass set back 0.2 m behind it,
    white glazing bars between; a sill, a keystone, and a little cornice over it when hood='cornice'."""
    K.relief('stone', x, y, nx, ny, -0.1, 0.26, [(a, z + b) for a, b in K.arch_band(w + 2 * m, h + m, w + 0.02, h + 0.01, shape)])
    K.opening('glass', x, y, z, w, h, nx, ny, shape, 0.12)
    K.relief('frame', x, y, nx, ny, -0.05, 0.12, [(-0.05, z), (0.05, z), (0.05, z + h - 0.02), (-0.05, z + h - 0.02)])
    zt = z + (h - w / 2 if shape == 'round' else h * 0.68)
    K.relief('frame', x, y, nx, ny, -0.05, 0.12, [(-w / 2, zt - 0.05), (w / 2, zt - 0.05), (w / 2, zt + 0.05), (-w / 2, zt + 0.05)])
    hw = w / 2 + m + 0.12
    K.relief('stone', x, y, nx, ny, -0.1, 0.38, [(-hw, z - 0.26), (hw, z - 0.26), (hw, z + 0.01), (-hw, z + 0.01)])
    top = z + h + m
    if key:
        K.relief('stone', x, y, nx, ny, -0.1, 0.34, [(-0.2, top - m - 0.05), (0.2, top - m - 0.05), (0.27, top + 0.12), (-0.27, top + 0.12)])
    if hood == 'cornice':
        hw = w / 2 + m + 0.3
        K.relief('stone', x, y, nx, ny, -0.1, 0.3, [(-hw + 0.1, top + 0.12), (hw - 0.1, top + 0.12), (hw - 0.1, top + 0.24), (-hw + 0.1, top + 0.24)])
        K.relief('stone', x, y, nx, ny, -0.1, 0.42, [(-hw, top + 0.24), (hw, top + 0.24), (hw, top + 0.42), (-hw, top + 0.42)])


def quoins(K, cx, cy, sx, sy, z0, z1, role='stone'):
    """Long and short stone blocks up a corner, standing 0.12 m proud of both faces, a joint between each."""
    k, z = 0, z0
    while z + 0.5 <= z1 + 0.01:
        a, b = (1.0, 0.55) if k % 2 == 0 else (0.55, 1.0)
        K.box(role, cx + sx * 0.12, cy + sy * 0.12, cx - sx * a, cy - sy * b, z, z + 0.5)
        z += 0.56
        k += 1


def lucarne(K, x, y, nx, ny, z0, w=2.0, h=2.8):
    """A stone dormer standing on the cornice in line with the wall: its front with scrolls at its feet, a
    round-headed window, the pediment over it, its slate roof running back into the main roof."""
    hw = w / 2
    K.side_prism('stone', x, y, nx, ny, w, [(-3.6, z0 - 0.3), (0.12, z0 - 0.3), (0.12, z0 + h), (-3.6, z0 + h)])
    rise = 0.5 * w
    K.relief('stone', x, y, nx, ny, -0.1, 0.42, [(-hw - 0.25, z0 + h - 0.05), (hw + 0.25, z0 + h - 0.05), (hw + 0.25, z0 + h + 0.3),
                                                  (0.0, z0 + h + 0.3 + rise), (-hw - 0.25, z0 + h + 0.3)])
    K.relief('slate', x, y, nx, ny, -3.6, -0.05, [(-hw - 0.15, z0 + h), (hw + 0.15, z0 + h), (0.0, z0 + h + rise + 0.3)])
    for s in (-1, 1):
        pts = [(s * hw, z0), (s * (hw + 0.7), z0), (s * (hw + 0.55), z0 + 0.35), (s * (hw + 0.3), z0 + 0.8), (s * hw, z0 + 1.3)]
        K.relief('stone', x, y, nx, ny, -0.6, 0.24, pts if s > 0 else list(reversed(pts)))
    cwin(K, x + nx * 0.12, y + ny * 0.12, z0 + 0.4, w - 1.0, h - 1.0, nx, ny, 'round', key=False, m=0.26)


def crest(K, x0, y0, x1, y1, z, finials=True):
    """The iron cresting along a ridge: a rail, little posts with balls on them, a tall finial at each end."""
    K.box('iron', min(x0, x1) - 0.06, min(y0, y1) - 0.06, max(x0, x1) + 0.06, max(y0, y1) + 0.06, z - 0.1, z + 0.22)
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(L / 0.6))
    for k in range(n + 1):
        px, py = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
        K.box('iron', px - 0.04, py - 0.04, px + 0.04, py + 0.04, z, z + 0.75)
        K.blob('iron', px, py, z + 0.8, 0.09)
    if finials:
        for px, py in ((x0, y0), (x1, y1)):
            K.box('iron', px - 0.07, py - 0.07, px + 0.07, py + 0.07, z, z + 2.4)
            K.blob('iron', px, py, z + 1.1, 0.22, 1.3)
            K.blob('iron', px, py, z + 2.5, 0.14)


def chimney(K, x, y, z0, z1, w=1.6, d=0.8):
    """A tall brick stack banded in stone, its stone cap and the pots on it."""
    K.box('brick', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z0, z1)
    for zb in (z1 - 2.6, z1 - 0.5):
        K.box('stone', x - w / 2 - 0.1, y - d / 2 - 0.1, x + w / 2 + 0.1, y + d / 2 + 0.1, zb, zb + 0.28)
    K.box('stone', x - w / 2 - 0.16, y - d / 2 - 0.16, x + w / 2 + 0.16, y + d / 2 + 0.16, z1, z1 + 0.25)
    for s in (-1, 1):
        K.box('brick', x + s * w * 0.25 - 0.15, y - 0.15, x + s * w * 0.25 + 0.15, y + 0.15, z1 + 0.25, z1 + 0.75)


def barrel(name, x, y, z, along=True):
    """A champagne barrel of staves with its iron hoops, lying along the wall (along) or standing."""
    prof = [(0.3, 0.0), (0.355, 0.25), (0.38, 0.5), (0.355, 0.75), (0.3, 1.0)]
    q = PA.p(x, y, z)
    if along:
        m = Matrix.Translation((q.x, q.y, q.z + 0.38 * S)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -0.5 * S))
    else:
        m = Matrix.Translation((q.x, q.y, q.z))
    lathe(name, WOOD, [(r * S, t * S) for r, t in prof], (0, 0, 0), segs=20, matrix=m)
    for t in (0.1, 0.3, 0.7, 0.9):
        r = 0.3 + 0.08 * math.sin(math.pi * t) + 0.012
        lathe(f'{name}Hoop{t}', IRON, [(r * S, (t - 0.03) * S), (r * S, (t + 0.03) * S)], (0, 0, 0), segs=20, matrix=m)


# ------------------------------------------------------------------ the mansion
def mansion(K):
    OUT = [(-21.0, -8.0), (-13.0, -8.0), (-13.0, -6.0), (-4.5, -6.0), (-4.5, -7.2), (4.5, -7.2), (4.5, -6.0), (13.0, -6.0), (13.0, -8.0),
           (21.0, -8.0), (21.0, 7.0), (13.0, 7.0), (13.0, 6.0), (-13.0, 6.0), (-13.0, 7.0), (-21.0, 7.0)]
    PAV = [(-21.0, -8.0, -13.0, 7.0), (13.0, -8.0, 21.0, 7.0)]
    K.box('brick', -13.0, -6.0, 13.0, 6.0, -0.6, ZF)
    K.box('brick', -4.5, -7.2, 4.5, -3.0, -0.6, 13.6)                                # the centre and its frontispiece
    for p in PAV:
        K.box('brick', *p[:2], *p[2:], -0.6, ZP)
    K.plinth('stone', OUT, h=1.4, out=0.3)
    K.string_course('stone', OUT, 5.4, out=0.2, h=0.3)
    K.cornice('stone', rect(-13.0, -6.0, 13.0, 6.0), ZF, out=0.7, h=0.9)
    K.cornice('stone', rect(-4.5, -7.2, 4.5, -6.0), ZF, out=0.7, h=0.9)
    for p in PAV:
        K.string_course('stone', rect(*p), ZF - 0.2, out=0.22, h=0.32)
        K.cornice('stone', rect(*p), ZP, out=0.75, h=0.8)
    # the quoins at every outer corner
    for (cx, cy, sx, sy, top) in ((-21.0, -8.0, -1, -1, ZP - 0.8), (-13.0, -8.0, 1, -1, ZP - 0.8), (13.0, -8.0, -1, -1, ZP - 0.8),
                                  (21.0, -8.0, 1, -1, ZP - 0.8), (-21.0, 7.0, -1, 1, ZP - 0.8), (-4.5, -7.2, -1, -1, 13.0), (4.5, -7.2, 1, -1, 13.0)):
        quoins(K, cx, cy, sx, sy, 1.62, top)

    # windows: the pavilions' fronts and the west pavilion's side, the main block's front, the centre
    for px in (-18.7, -15.3, 15.3, 18.7):
        cwin(K, px, -8.0, 2.0, 1.5, 2.6, 0.0, -1.0, 'round')
        cwin(K, px, -8.0, 5.95, 1.5, 2.3, 0.0, -1.0, 'rect', hood='cornice')
        cwin(K, px, -8.0, 10.75, 1.2, 0.95, 0.0, -1.0, 'rect', key=False, m=0.26)
    for py in (-4.6, -0.5, 3.6):
        cwin(K, -21.0, py, 2.0, 1.5, 2.6, -1.0, 0.0, 'round')
        cwin(K, -21.0, py, 5.95, 1.5, 2.3, -1.0, 0.0, 'rect', hood='cornice')
        cwin(K, -21.0, py, 10.75, 1.2, 0.95, -1.0, 0.0, 'rect', key=False, m=0.26)
    for mx in (-10.4, -7.1, 7.1, 10.4):
        cwin(K, mx, -6.0, 2.0, 1.5, 2.6, 0.0, -1.0, 'round')
        cwin(K, mx, -6.0, 5.95, 1.5, 2.3, 0.0, -1.0, 'rect', hood='cornice')
    for mx in (-2.3, 2.3):
        cwin(K, mx, -7.2, 2.2, 1.2, 2.4, 0.0, -1.0, 'round')
        cwin(K, mx, -7.2, 5.95, 1.2, 2.3, 0.0, -1.0, 'rect', hood='cornice')
    cwin(K, 0.0, -7.2, 5.95, 1.4, 2.6, 0.0, -1.0, 'round', key=True)               # the French window onto the balcony
    K.balcony(0.0, -7.2, 5.95, 3.4, 0.0, -1.0, depth=0.95, slab='stone', rail='iron')
    cwin(K, 0.0, -7.2, 10.9, 1.5, 1.9, 0.0, -1.0, 'round')                        # the frontispiece's window

    # the door between its pilasters, the entablature over it, the fanlight, the panels on its leaves
    z = 1.4
    K.relief('stone', 0.0, -7.2, 0.0, -1.0, -0.1, 0.26, [(a, z + b) for a, b in K.arch_band(2.5, 3.45, 1.82, 3.32, 'round')])
    K.opening('door', 0.0, -7.2, z, 1.8, 2.4, 0.0, -1.0, 'rect', 0.12)
    K.opening('glass', 0.0, -7.2, z + 2.4, 1.8, 0.9, 0.0, -1.0, 'round', 0.12)
    K.relief('frame', 0.0, -7.2, 0.0, -1.0, -0.05, 0.12, [(-0.9, z + 2.36), (0.9, z + 2.36), (0.9, z + 2.48), (-0.9, z + 2.48)])
    for s in (-1, 1):
        K.relief('door', 0.0, -7.2, 0.0, -1.0, -0.05, 0.14, [(s * 0.1, z + 1.3), (s * 0.75, z + 1.3), (s * 0.75, z + 2.2), (s * 0.1, z + 2.2)][::s])
        K.relief('door', 0.0, -7.2, 0.0, -1.0, -0.05, 0.14, [(s * 0.1, z + 0.2), (s * 0.75, z + 0.2), (s * 0.75, z + 1.1), (s * 0.1, z + 1.1)][::s])
        K.relief('stone', s * 1.55, -7.2, 0.0, -1.0, -0.1, 0.34, [(-0.25, z), (0.25, z), (0.25, 4.85), (-0.25, 4.85)])
        K.relief('stone', s * 1.55, -7.2, 0.0, -1.0, -0.1, 0.44, [(-0.34, 4.6), (0.34, 4.6), (0.34, 4.85), (-0.34, 4.85)])
    K.relief('stone', 0.0, -7.2, 0.0, -1.0, -0.1, 0.48, [(-2.0, 4.85), (2.0, 4.85), (2.0, 5.2), (-2.0, 5.2)])

    # the frontispiece's pediment with a cartouche in it, and its gable roof back to the ridge
    K.pediment(-4.5, -7.2, 4.5, -7.2, 13.6, 2.8, out=0.5, role='stone', fill='brick')
    K.relief('stone', 0.0, -7.2, 0.0, -1.0, -0.1, 0.4, [(0.75 * math.cos(a), 14.95 + 0.55 * math.sin(a)) for a in (2 * math.pi * k / 18 for k in range(18))])
    K.prism_y('slate', -7.3, 0.0, [(-4.75, 14.0), (4.75, 14.0), (0.0, 16.75)])
    K.cornice('stone', rect(-4.5, -7.2, 4.5, -3.0), 13.6, out=0.45, h=0.6)

    # the roofs, the dormers on the cornice, the cresting, the chimneys
    K.hip('slate', -13.0, -6.0, 13.0, 6.0, ZF + 0.02, 6.8, over=0.45)
    for p in PAV:
        K.hip('slate', *p, ZP + 0.02, 7.6, over=0.45)
    for mx in (-10.4, -7.1, 7.1, 10.4):
        lucarne(K, mx, -6.0, 0.0, -1.0, ZF)
    crest(K, -7.0, 0.0, 7.0, 0.0, ZF + 0.02 + 6.8)
    for px in (-17.0, 17.0):
        crest(K, px, -4.0, px, 3.0, ZP + 0.02 + 7.6)
    for mx in (-10.0, 10.0):
        chimney(K, mx, 2.5, 12.5, 19.6)
    for px in (-17.0, 17.0):
        chimney(K, px, 5.0, 16.0, 23.2, w=1.4, d=0.8)

    # the flight of steps up to the door between its stone cheeks
    for k in range(7):
        K.box('stone', -2.7, -11.0 + 0.54 * k, 2.7, -7.2, -0.3, 0.2 * (k + 1))
    for s in (-1, 1):
        K.prism_x('stone', s * 2.7, s * 3.25, [(-11.2, -0.3), (-7.2, -0.3), (-7.2, 2.3), (-10.6, 1.0), (-11.2, 1.0)][::s])
        K.box('stone', s * 2.975 - 0.42, -11.6, s * 2.975 + 0.42, -10.8, -0.3, 1.25)
        K.blob('stone', s * 2.975, -11.2, 1.6, 0.32, 1.1)


# ------------------------------------------------------------------ the court: railing, gates, hedges, box-edged lawns, topiary
def court(K):
    RY = COURT[2]
    piers = [-21.0, -14.5, -8.0, -2.9, 2.9, 8.0, 14.5, 21.0]
    for u in piers:
        big = abs(u) < 3.0
        w = 0.6 if big else 0.45
        top = 3.4 if big else 2.6
        K.box('stone', u - w, RY - w, u + w, RY + w, -0.3, top)
        K.box('stone', u - w - 0.12, RY - w - 0.12, u + w + 0.12, RY + w + 0.12, top, top + 0.25)
        K.box('stone', u - w - 0.08, RY - w - 0.08, u + w + 0.08, RY + w + 0.08, -0.3, 0.7)
        K.blob('stone', u, RY, top + 0.6, 0.38 if big else 0.3, 1.25)
    for a, b in zip(piers, piers[1:]):
        if abs(a) < 3.0 and abs(b) < 3.0:                                   # the gates
            n = 18
            for k in range(n + 1):
                u = a + 0.6 + (b - a - 1.2) * k / n
                ht = 2.4 + 0.55 * math.cos(math.pi * u / (b - a))
                K.box('iron', u - 0.035, RY - 0.035, u + 0.035, RY + 0.035, 0.0, ht)
                K.blob('iron', u, RY, ht + 0.06, 0.07, 1.6)
            for zr in (0.15, 1.1, 2.2):
                K.box('iron', a + 0.6, RY - 0.05, b - 0.6, RY + 0.05, zr, zr + 0.08)
            K.box('iron', -0.04, RY - 0.06, 0.04, RY + 0.06, 0.0, 2.95)
            continue
        a1, b1 = a + 0.45, b - 0.45
        K.box('stone', a1, RY - 0.25, b1, RY + 0.25, -0.3, 0.65)
        K.box('stone', a1, RY - 0.32, b1, RY + 0.32, 0.65, 0.78)
        n = int((b1 - a1) / 0.28)
        for k in range(n + 1):
            u = a1 + 0.12 + (b1 - a1 - 0.24) * k / n
            K.box('iron', u - 0.03, RY - 0.03, u + 0.03, RY + 0.03, 0.78, 2.05)
            K.blob('iron', u, RY, 2.1, 0.06, 1.6)
        for zr in (1.0, 1.85):
            K.box('iron', a1, RY - 0.04, b1, RY + 0.04, zr, zr + 0.07)
    # hedges down the court's sides, the west one open for the way to the cellars
    K.box('hedge', -21.5, RY + 0.6, -20.5, -12.6, -0.2, 1.5)
    K.box('hedge', 20.5, RY + 0.6, 21.5, -8.6, -0.2, 1.5)
    # the two lawns edged in box, a topiary cone at each corner
    for p in PANELS:
        K.band('hedge', rect(p[0], p[2], p[1], p[3]), -0.2, 0.5, 0.45)
        for u, v in ((p[0], p[2]), (p[1], p[2]), (p[0], p[3]), (p[1], p[3])):
            q = PA.p(u + (-0.22 if u == p[0] else 0.22), v + (-0.22 if v == p[2] else 0.22), -0.1)
            cylinder(f'chCone{u:.0f}{v:.0f}', HEDGE, 0.62 * S, 2.3 * S, (q.x, q.y, q.z), segs=16, r2=0.06 * S)
    # clipped ball trees in the court's corners
    for u, v in ((-18.4, -16.4), (18.4, -16.4), (-18.4, -10.6), (18.4, -10.6)):
        q = PA.p(u, v, -0.2)
        cylinder(f'chStem{u:.0f}{v:.0f}', TRUNK, 0.14 * S, 2.6 * S, (q.x, q.y, q.z), segs=10)
        K.blob('hedge', u, v, 3.3, 1.25, 0.95)


# ------------------------------------------------------------------ the cellar entrance
def cellars(K):
    u0, u1, v0, v1, top = -32.0, -23.0, -4.0, 5.0, 7.0
    uc, a, zs = (u0 + u1) / 2, 1.9, 2.7
    K.box('chalk', u0, v0 + 1.0, u1, v1, -0.6, top)
    front = [(-4.5, -0.6), (-a, -0.6), (-a, zs)] + [(a * math.cos(t), zs + a * math.sin(t)) for t in (math.pi * (1 - k / 16) for k in range(17))] + \
            [(a, -0.6), (4.5, -0.6), (4.5, top), (-4.5, top)]
    K.relief('chalk', uc, v0 + 1.0, 0.0, -1.0, -0.1, 1.0, front)
    K.box('shade', uc - a + 0.02, v0 + 0.98, uc + a - 0.02, v0 + 3.0, -0.6, zs + a + 0.05)       # the dark way down
    n = 13
    for k in range(n):                                                                  # the voussoirs and the keystone
        t0, t1 = math.pi * (1 - (k + 0.06) / n), math.pi * (1 - (k + 0.94) / n)
        r1 = 2.6 if k != n // 2 else 2.95
        d1 = 1.15 if k != n // 2 else 1.3
        pts = [(a * math.cos(t0), zs + a * math.sin(t0)), (r1 * math.cos(t0), zs + r1 * math.sin(t0)),
               (r1 * math.cos(t1), zs + r1 * math.sin(t1)), (a * math.cos(t1), zs + a * math.sin(t1))]
        K.relief('stone', uc, v0 + 1.0, 0.0, -1.0, 0.9, d1, pts[::-1])
    for s in (-1, 1):
        K.relief('stone', uc, v0 + 1.0, 0.0, -1.0, 0.9, 1.2, [(s * (a - 0.05), zs - 0.32), (s * (a + 0.75), zs - 0.32), (s * (a + 0.75), zs), (s * (a - 0.05), zs)][::s])
        K.relief('stone', uc, v0 + 1.0, 0.0, -1.0, 0.9, 1.12, [(s * (a + 0.02), -0.6), (s * (a + 0.5), -0.6), (s * (a + 0.5), zs - 0.32), (s * (a + 0.02), zs - 0.32)][::s])
    K.plinth('stone', rect(u0, v0, u1, v1), h=0.6, out=0.2)
    K.cornice('stone', rect(u0, v0, u1, v1), top, out=0.55, h=0.75)
    quoins(K, u0, v0, -1, -1, 0.82, top - 0.75)
    quoins(K, u1, v0, 1, -1, 0.82, top - 0.75)
    for py in (-0.6, 2.4):
        cwin(K, u0, py, 1.6, 1.1, 2.0, -1.0, 0.0, 'round')
    K.hip('slate', u0, v0, u1, v1, top + 0.02, 3.8, over=0.45)
    K.box('iron', uc - 0.07, 0.43, uc + 0.07, 0.57, top + 3.6, top + 5.8)
    K.blob('iron', uc, 0.5, top + 4.5, 0.25, 1.3)
    K.blob('iron', uc, 0.5, top + 5.9, 0.14)
    for i, (u, v, z, al) in enumerate(((-31.0, -5.0, 0.0, True), (-31.0, -5.8, 0.0, True), (-31.0, -5.4, 0.66, True),
                                       (-24.0, -5.0, 0.0, True), (-24.0, -5.8, 0.0, True), (-24.0, -5.4, 0.66, True),
                                       (-32.0, -8.0, 0.0, False), (-31.2, -8.6, 0.0, False), (-24.4, -9.2, 0.0, False))):
        barrel(f'chBarrel{i}', u, v, z + zl(u, v), along=al)


def zl(u, v):
    """The ground's height in metres at a spot, from the house's own level."""
    return (land.z(*to_tile(u, v)) - ZC) / S


def pavement(K):
    v = -21.0
    for u in (-14.0, -6.0, 6.0, 14.0):                                                # the avenue's lamps
        K.box('iron', u - 0.1, v - 0.1, u + 0.1, v + 0.1, -0.2, 0.4)
        K.box('iron', u - 0.06, v - 0.06, u + 0.06, v + 0.06, 0.4, 3.9)
        K.box('iron', u - 0.2, v - 0.2, u + 0.2, v + 0.2, 3.9, 4.0)
        K.blob('lampGlass', u, v, 4.3, 0.26, 1.3)
        K.box('iron', u - 0.22, v - 0.22, u + 0.22, v + 0.22, 4.62, 4.7)


def buildings():
    K = Kit(PA)
    mansion(K)
    court(K)
    cellars(K)
    pavement(K)
    K.build(MATS, 'ch')


before = set(bpy.data.objects)
buildings()
MW = Matrix.Translation((OX, OY, ZC))
for ob in set(bpy.data.objects) - before:
    ob.matrix_world = MW @ ob.matrix_world


# ------------------------------------------------------------------ groves behind and beside, the lawns' drifts, visitors
def groves(groups):
    pts = [(*to_tile(u, v), r * S) for u, v, r in groups]

    def mask(x, y):
        return max(1.0 - math.hypot(x - cx, y - cy) / r for cx, cy, r in pts) + 0.25 * N(x * 2.4, y * 2.4, 6.6)
    return mask


BACK = [(-18.0, 16.0, 8.0), (4.0, 19.0, 8.0), (22.0, 15.0, 7.0)]
SIDES = [(-28.0, 10.0, 5.0), (25.5, 2.0, 4.0), (21.5, 11.0, 6.0)]
wood(land, groves(BACK), kind='broadleaf', size=0.12, density=2.2, cap=140, seed=29, colours=('#4d7a36', '#5a873d', '#44702f'), gaps=0.05, edge=0.0)
wood(land, groves(SIDES), kind='broadleaf', size=0.1, density=2.4, cap=70, seed=30, colours=('#567f38', '#628c40', '#4a7431'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.02, density=1.6, cap=600, seed=5, colours=('#668a3c', '#7c9a48', '#5c8036'))

KP = Kit(PA)
spots = []
for u, v in ((-12.0, -20.2), (-10.8, -20.6), (5.0, -19.8), (13.0, -20.6), (-3.0, -14.5), (2.6, -15.8), (-9.0, -9.8), (10.0, -9.6),
             (0.8, -10.4), (-27.0, -7.0), (-28.6, -8.4), (-22.5, -10.8)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PA.people_scale(1.5), seed=20650698)
KP.build({'dark': SHADE}, 'chPeople')

render('champagne-hillsides')
