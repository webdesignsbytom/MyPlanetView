# Modena Cathedral and the Ghirlandina, Italy, in the high-quality look (hq.py, parts.py), laid out in metres:
# Lanfranco's Romanesque cathedral, begun in 1099, in its pale stone under terracotta, on the Piazza Grande.
# The west front: its three parts between tall half-columns, the central gable, the porch on its two lions
# with the little arcaded loggia over it under its own gable, the great rose window above, the round-arched
# portals, Wiligelmo's carved friezes, the gallery of three-light openings across the side parts. Along each
# side the tall blind arches between half-columns, each with its gallery of three lights near the top, the
# Lombard bands under the eaves, the clerestory over the aisles' lean-tos; on the square the Porta dei
# Principi under its porch on columns and the Porta Regia under its porch on lions. The three apses with
# their lesenes, galleries of little arches and windows. The Ghirlandina by the north-east corner, joined to
# the cathedral by two arches: its square shaft of six storeys marked by Lombard bands, its openings growing
# from slits to four-light belfry arches, its two garlands of balustrade, the pinnacles at its corners, the
# octagon of tall two-light openings and the octagonal stone spire with its gilt ball. The Palazzo Comunale
# along the square's east side, its arcaded portico, windows and hipped roof, and the clock tower at its
# corner; the stone of the Preda Ringadora; the houses round about with their green shutters, the square's
# paving, trees behind and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P modena.py -- modena-1024.png 1024 modena.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *

setup(base=False)
rng = random.Random(1099)
PL = Plan(0.028, origin=(0.0, -8.0))
S = PL.S

M['mdStone'] = cavity(material('mdStone', '#e2d6bf', 0.75, vary='#d5c8ae', vary_scale=22, bump=0.22, bump_scale=240), 0.02, 0.5)
M['mdShade'] = cavity(material('mdShade', '#c8bba1', 0.8, vary='#bbae94', vary_scale=22, bump=0.22, bump_scale=240), 0.02, 0.5)
M['mdTrim'] = material('mdTrim', '#efe7d5', 0.65, vary='#e3dac6', vary_scale=20, bump=0.15, bump_scale=240)
M['mdLion'] = material('mdLion', '#cdbb9c', 0.7, vary='#bfad8e', vary_scale=18, bump=0.2, bump_scale=200)
M['mdTile'] = banded(material('mdTile', '#a8613f', 0.8, vary='#96563a', vary_scale=16, bump=0.2, bump_scale=200), 'Z', 64.0, 0.3)
M['mdDark'] = material('mdDark', '#3a3430', 0.8, vary='#2f2a26', vary_scale=30)
M['mdDoor'] = material('mdDoor', '#5b4030', 0.7, vary='#4d3626', vary_scale=40)
M['mdGlass'] = material('mdGlass', '#2f3a4c', 0.3, vary='#3a4458', vary_scale=8)
M['mdClock'] = material('mdClock', '#f2ede2', 0.5)
M['mdOchre'] = material('mdOchre', '#dcae68', 0.85, vary='#d1a35e', vary_scale=20, bump=0.1, bump_scale=200)
M['mdYellow'] = material('mdYellow', '#e6c886', 0.85, vary='#dbbd7b', vary_scale=20, bump=0.1, bump_scale=200)
M['mdCream'] = material('mdCream', '#ecdcbc', 0.85, vary='#e2d1b0', vary_scale=20, bump=0.1, bump_scale=200)
M['mdShutter'] = material('mdShutter', '#5b6e4c', 0.7, vary='#506342', vary_scale=30)
M['mdPaving'] = material('mdPaving', '#b3a796', 0.9, vary='#a69a89', vary_scale=50, bump=0.3, bump_scale=380)
M['mdBand'] = material('mdBand', '#d0c6b4', 0.9, vary='#c4baa8', vary_scale=50, bump=0.25, bump_scale=380)
M['mdCobble'] = material('mdCobble', '#8f877c', 0.9, vary='#81796f', vary_scale=60, bump=0.35, bump_scale=420)
M['mdLeaf'] = material('mdLeaf', '#4d7d38', 0.85, vary='#5d8c42', vary_scale=16, bump=0.45, bump_scale=120)
M['mdLeaf2'] = material('mdLeaf2', '#628d3e', 0.85, vary='#729a48', vary_scale=16, bump=0.45, bump_scale=120)

XF, XE = -34.0, 30.0                       # the west wall, the east wall the apses stand on
XFF = XF - 0.8                             # the front's face
YN, YA = 5.5, 12.0                         # the nave's and the aisles' half widths
ZA, ZAR, ZN, ZR = 11.5, 14.5, 19.5, 25.0
BAY = (XE - XF) / 12.0
GX, GY, GH = 28.75, 22.25, 5.25            # the Ghirlandina: its middle and half width
PC = (30.0, -38.0, 39.0, -17.0)            # the Palazzo Comunale


# ------------------------------------------------------------------ the ground: the square's paving, the streets
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if -38.0 < X < 29.5 and Y < -13.0:
        return 2 if (X + 38.0) % 8.0 < 0.45 or (Y + 13.0) % 8.0 < 0.45 else 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['mdCobble'], M['mdPaving'], M['mdBand']], pick, rings=340, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def chevron_x(role, x0, x1, ya, yb, z, ridge, over=0.6, thick=0.6):
    """A gabled roof run along x as a slab, so a gable under it shows at its ends."""
    ym = (ya + yb) / 2
    K.prism_x(role, x0, x1, [(ya - over, z), (ym, ridge + thick), (yb + over, z), (yb, z), (ym, ridge), (ya, z)])


def chevron_y(role, y0, y1, xa, xb, z, ridge, over=0.6, thick=0.6):
    xm = (xa + xb) / 2
    K.prism_y(role, y0, y1, [(xa - over, z), (xm, ridge + thick), (xb + over, z), (xb, z), (xm, ridge), (xa, z)])


def oct_lathe(name, mat, profile, x, y, z):
    """An octagonal solid of revolution about (x, y) from z, (radius, height) in metres, its faces square
    to the plan's axes, so it sits true on a square tower."""
    b = PL.p(x, y, z)
    turn = Matrix.Translation(b) @ Matrix.Rotation(math.radians(22.5), 4, 'Z') @ Matrix.Translation(-b)
    lathe(name, mat, [(r * S, h * S) for r, h in profile], b, segs=8, matrix=turn)


def faces(x0, y0, x1, y1):
    """The four faces of a rectangle: their middles and outward normals."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return ((cx, y0, 0.0, -1.0), (x1, cy, 1.0, 0.0), (cx, y1, 0.0, 1.0), (x0, cy, -1.0, 0.0))


def corner_piers(x0, y0, x1, y1, top, out=0.25, inner=1.0):
    """A square pier clasping each corner of a tower, standing `out` beyond its faces."""
    for px, sx in ((x0, -1.0), (x1, 1.0)):
        for py, sy in ((y0, -1.0), (y1, 1.0)):
            K.box('stone', px + sx * out, py + sy * out, px - sx * inner, py - sy * inner, -0.2, top)


def arch_face(w, H, w_in, h_in):
    """A wall w wide and H high with a round arch w_in wide and h_in high through its foot, as (u, z) points."""
    outer = window_outline(w, H, 'rect')
    inner = window_outline(w_in, h_in, 'round')
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def gallery(x, y, nx, ny, z, n, w, h):
    """n round-headed lights on colonnettes at (x, y) on a wall facing (nx, ny), their sill at z, in a
    shaded panel under a relieving arch: the cathedral's galleries and the tower's bifore and trifore."""
    span = n * w + (n - 1) * 0.3
    R = (span + 0.3) / 2
    hp = max(h + 0.4, h - w / 2 + 0.1 - math.sqrt(R * R - (span / 2) ** 2) + R)   # the panel, tall enough to hold the outer lights
    K.opening('trim', x, y, z - 0.25, span + 0.5, 0.25, nx, ny, 'rect', 0.4)
    K.relief('trim', x, y, nx, ny, -0.1, 0.22, [(u, z + v) for u, v in K.arch_band(span + 0.9, hp + 0.35, span + 0.3, hp, 'round')])
    K.opening('shade', x, y, z, span + 0.3, hp, nx, ny, 'round', 0.2)
    for j in range(n):
        u = -span / 2 + w / 2 + j * (w + 0.3)
        K.opening('dark', x - ny * u, y + nx * u, z, w, h, nx, ny, 'round', 0.32)
    for j in range(1, n):
        u = -span / 2 + j * (w + 0.3) - 0.15
        K.opening('trim', x - ny * u, y + nx * u, z, 0.2, h - w / 2, nx, ny, 'rect', 0.44)


def lion(x, y, nx, ny):
    """A crouching stone lion facing (nx, ny) on its plinth, a porch's column on its back."""
    a = math.atan2(ny, nx)
    K.turned_box('trim', x, y, 2.6, 1.3, -0.2, 0.5, a)
    K.turned_box('lion', x - nx * 0.15, y - ny * 0.15, 2.3, 1.05, 0.5, 1.5, a)
    K.blob('lion', x + nx * 0.85, y + ny * 0.85, 1.65, 0.72)
    K.blob('lion', x + nx * 1.3, y + ny * 1.3, 1.8, 0.5)
    K.blob('lion', x - nx * 1.05, y - ny * 1.05, 1.2, 0.45)


def column(name, x, y, z0, z1):
    cylinder(name, M['mdTrim'], 0.3 * S, (z1 - z0) * S, PL.p(x, y, z0), segs=12)
    K.box('trim', x - 0.42, y - 0.42, x + 0.42, y + 0.42, z1, z1 + 0.45)


# ------------------------------------------------------------------ the cathedral: body, roofs, sides
K.box('stone', XF, -YA, XE, YA, -0.2, ZA)                                         # the aisles
K.box('stone', XF, -YN, XE, YN, -0.2, ZN)                                         # the nave
for s in (-1.0, 1.0):
    K.prism_x('tile', XF, XE + 0.4, [(s * (YA + 0.5), ZA - 0.1), (s * YN, ZAR), (s * YN, ZAR - 0.42), (s * (YA + 0.5), ZA - 0.5)])
    K.prism_x('stone', XE - 1.0, XE, [(s * YN, ZA), (s * YA, ZA), (s * YN, ZAR)])
chevron_x('tile', XF, XE + 0.5, -YN, YN, ZN - 0.3, ZR)
K.prism_x('stone', XE - 1.0, XE, [(-YN, ZN), (YN, ZN), (0.0, ZR - 0.4)])

W, H = BAY - 1.4, ZA - 2.4                                                        # the blind arches' openings
DOORS = {(-1.0, 3), (-1.0, 8), (1.0, 9)}                                         # the Porta dei Principi, the Porta Regia, the Pescheria
for s in (-1.0, 1.0):
    for k in range(1, 12):                                                        # half-columns between the bays
        K.relief('stone', XF + BAY * k, s * YA, 0.0, s, -0.1, 0.55, [(-0.45, -0.2), (0.45, -0.2), (0.45, ZA - 1.2), (-0.45, ZA - 1.2)])
        K.relief('stone', XF + BAY * k, s * YN, 0.0, s, -0.1, 0.3, [(-0.35, ZAR - 0.3), (0.35, ZAR - 0.3), (0.35, ZN - 1.0), (-0.35, ZN - 1.0)])
    for k in range(12):
        bx = XF + BAY * (k + 0.5)
        K.relief('trim', bx, s * YA, 0.0, s, -0.1, 0.24, [(u, 0.8 + z) for u, z in K.arch_band(W + 0.5, H + 0.25, W, H, 'round')])
        K.opening('shade', bx, s * YA, 0.8, W, H, 0.0, s, 'round', 0.12)
        gallery(bx, s * YA, 0.0, s, 7.0, 3, 0.75, 1.6)
        if (s, k) in DOORS:
            K.portal(bx, s * YA, 0.0, 2.2, 4.2, 0.0, s, orders=3, shape='round', frame='trim', inner='shade', door='door')
        else:
            K.opening('trim', bx, s * YA, 3.3, 1.0, 2.6, 0.0, s, 'round', 0.26)
            K.opening('dark', bx, s * YA, 3.45, 0.6, 2.2, 0.0, s, 'round', 0.32)
        K.opening('trim', bx, s * YN, 15.5, 1.1, 2.6, 0.0, s, 'round', 0.26)       # the clerestory
        K.opening('glass', bx, s * YN, 15.65, 0.7, 2.2, 0.0, s, 'round', 0.32)
K.arch_frieze(XF, -YA, XE, -YA, ZA - 0.3, 52, 0.7, 'trim', 'shade')               # Lombard bands under the eaves
K.arch_frieze(XE, YA, XF, YA, ZA - 0.3, 52, 0.7, 'trim', 'shade')
K.arch_frieze(XF, -YN, XE, -YN, ZN - 0.3, 52, 0.7, 'trim', 'shade')
K.arch_frieze(XE, YN, XF, YN, ZN - 0.3, 52, 0.7, 'trim', 'shade')

# the three apses
K.apse(XE, 0.0, 5.0, 17.0, 5.2, 0.0, wall='stone', roof='tile', trim='trim', recess='shade', bays=5, windows=(-36.0, 0.0, 36.0), frieze=3,
       window_w=0.9, window_h=4.6)
for s in (-1.0, 1.0):
    K.apse(XE, s * 8.75, 3.0, 10.0, 2.6, 0.0, wall='stone', roof='tile', trim='trim', recess='shade', bays=3, windows=(0.0,), frieze=3,
           window_w=0.7, window_h=3.0)


# ------------------------------------------------------------------ the west front
K.prism_x('stone', XFF, XF, [(-YA, -0.2), (YA, -0.2), (YA, 13.2), (YN, 17.8), (YN, 21.5), (0.0, 28.0), (-YN, 21.5), (-YN, 17.8), (-YA, 13.2)])
K.prism_x('trim', XFF - 0.25, XF, [(-YN - 0.3, 21.25), (0.0, 28.45), (YN + 0.3, 21.25), (YN, 21.5), (0.0, 28.0), (-YN, 21.5)])
K.relief('trim', XFF, 0.0, -1.0, 0.0, -0.1, 0.3, [(-YA - 0.15, -0.2), (YA + 0.15, -0.2), (YA + 0.15, 0.9), (-YA - 0.15, 0.9)])
for y in (-YN, YN):                                                               # the half-columns dividing it
    K.relief('stone', XFF, y, -1.0, 0.0, -0.1, 0.9, [(-0.75, -0.2), (0.75, -0.2), (0.75, 21.2), (-0.75, 21.2)])
    K.box('trim', XFF - 1.05, y - 0.9, XFF + 0.05, y + 0.9, 21.2, 21.6)
for y in (-YA + 0.6, YA - 0.6):
    K.relief('stone', XFF, y, -1.0, 0.0, -0.1, 0.9, [(-0.75, -0.2), (0.75, -0.2), (0.75, 12.8), (-0.75, 12.8)])
K.blob('trim', XFF + 0.3, 0.0, 28.7, 0.55, 1.6)
K.portal(XFF, 0.0, 0.0, 2.6, 4.6, -1.0, 0.0, orders=3, shape='round', frame='trim', inner='shade', door='door')
for s in (-1.0, 1.0):
    K.portal(XFF, s * 8.75, 0.0, 1.8, 3.6, -1.0, 0.0, orders=2, shape='round', frame='trim', inner='shade', door='door')
    gallery(XFF, s * 8.75, -1.0, 0.0, 9.2, 3, 0.8, 1.8)
    K.relief('shade', XFF, s * 3.8, -1.0, 0.0, -0.1, 0.2, [(-0.8, 5.4), (0.8, 5.4), (0.8, 6.9), (-0.8, 6.9)])     # Wiligelmo's friezes
    K.relief('shade', XFF, s * 8.75, -1.0, 0.0, -0.1, 0.2, [(-1.5, 5.6), (1.5, 5.6), (1.5, 6.8), (-1.5, 6.8)])
K.rose(XFF - 0.05, 0.0, 17.7, 2.6, -1.0, 0.0, M['mdTrim'], M['mdGlass'], spokes=16, name='rose')

# the porch on its lions, and the loggia over it
PXC = XFF - 2.9
for s in (-1.0, 1.0):
    lion(PXC, s * 2.4, -1.0, 0.0)
    column(f'porchColumn{s:+.0f}', PXC, s * 2.4, 1.5, 5.6)
    column(f'porchWallColumn{s:+.0f}', XFF - 0.35, s * 2.4, -0.2, 5.6)
    K.relief('trim', XFF - 1.45, s * 2.8, 0.0, s, -0.3, 0.3, [(u, 6.05 + v) for u, v in arch_face(2.9, 3.0, 1.9, 1.0)])
K.relief('trim', PXC, 0.0, -1.0, 0.0, -0.5, 0.5, [(u, 6.05 + v) for u, v in arch_face(5.6, 3.0, 4.0, 2.05)])
K.box('trim', XFF - 3.6, -3.2, XFF, 3.2, 8.9, 9.25)
K.box('stone', XFF - 3.3, -2.8, XFF, 2.8, 9.25, 11.6)
for u in (-1.2, 0.0, 1.2):
    K.opening('dark', XFF - 3.3, u, 9.6, 0.95, 1.6, -1.0, 0.0, 'round', 0.3)
for u in (-0.6, 0.6):
    K.opening('trim', XFF - 3.3, u, 9.6, 0.22, 1.1, -1.0, 0.0, 'rect', 0.4)
for s in (-1.0, 1.0):
    for x in (XFF - 2.3, XFF - 1.1):
        K.opening('dark', x, s * 2.8, 9.6, 0.8, 1.5, 0.0, s, 'round', 0.3)
K.box('trim', XFF - 3.5, -3.0, XFF, 3.0, 11.6, 11.85)
K.prism_x('stone', XFF - 3.3, XFF, [(-2.8, 11.85), (2.8, 11.85), (0.0, 13.6)])
chevron_x('tile', XFF - 3.75, XFF, -2.8, 2.8, 11.75, 13.65, over=0.45, thick=0.4)


# ------------------------------------------------------------------ the porches on the square
def side_porch(name, x, lions):
    """A porch before a portal in the south wall at x: two columns, on lions or on plinths, carrying a
    round arch under a gabled roof, two more columns against the wall."""
    y = -YA
    yc = y - 2.6
    z0 = 1.5
    for s in (-1.0, 1.0):
        if lions:
            lion(x + s * 2.1, yc, 0.0, -1.0)
        else:
            K.box('trim', x + s * 2.1 - 0.55, yc - 0.55, x + s * 2.1 + 0.55, yc + 0.55, -0.2, z0)
        column(f'{name}Column{s:+.0f}', x + s * 2.1, yc, z0, 5.2)
        column(f'{name}WallColumn{s:+.0f}', x + s * 2.1, y - 0.35, -0.2, 5.2)
        K.relief('trim', x + s * 2.5, y - 1.3, s, 0.0, -0.3, 0.3, [(u, 5.65 + v) for u, v in arch_face(2.6, 2.6, 1.6, 0.85)])
    K.relief('trim', x, yc, 0.0, -1.0, -0.5, 0.5, [(u, 5.65 + v) for u, v in arch_face(5.0, 2.6, 3.4, 1.75)])
    K.box('trim', x - 2.85, yc - 0.7, x + 2.85, y, 8.25, 8.55)
    K.prism_y('stone', yc - 0.5, y, [(x - 2.5, 8.55), (x + 2.5, 8.55), (x, 10.1)])
    chevron_y('tile', yc - 0.9, y, x - 2.5, x + 2.5, 8.45, 10.15, over=0.45, thick=0.4)


side_porch('principi', XF + BAY * 3.5, False)
side_porch('regia', XF + BAY * 8.5, True)


# ------------------------------------------------------------------ the Ghirlandina
x0, y0, x1, y1 = GX - GH, GY - GH, GX + GH, GY + GH
TOWER = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
K.box('stone', x0, y0, x1, y1, -0.2, 57.0)
corner_piers(x0, y0, x1, y1, 55.8)
K.plinth('trim', TOWER, 1.4, 0.45)
for z in (12.0, 22.0, 31.0, 40.0, 48.5, 57.0):
    K.lombard(TOWER, z, size=1.15, h=0.7, role='trim', recess='shade')
for fx, fy, nx, ny in faces(x0, y0, x1, y1):
    K.opening('dark', fx, fy, 6.0, 0.5, 1.8, nx, ny, 'round', 0.3)
    for z, n, w, h in ((15.5, 1, 0.9, 2.8), (25.0, 2, 0.8, 2.6), (33.8, 2, 0.95, 3.0), (42.4, 3, 0.85, 3.0), (50.6, 4, 0.9, 3.6)):
        gallery(fx, fy, nx, ny, z, n, w, h)
K.opening('door', GX, y0, 0.0, 1.6, 3.0, 0.0, -1.0, 'round', 0.3)
K.parapet(TOWER, 57.0, closed=True, h=1.1, spacing=0.9, role='trim')               # the first garland
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.pinnacle(GX + sx * (GH - 0.9), GY + sy * (GH - 0.9), 57.0, 8.0, 1.5, shaft='stone', top='trim')
a = 3.5
R = a / math.cos(math.pi / 8)
oct_lathe('ghirlandinaDrum', M['mdStone'], [(R, 0.0), (R, 9.0), (0.0, 9.0)], GX, GY, 57.0)
oct_lathe('ghirlandinaCornice', M['mdTrim'], [(R + 0.45, 8.6), (R + 0.45, 9.3), (0.0, 9.3)], GX, GY, 57.0)
for k in range(8):
    t = math.radians(45.0 * k)
    c, s_ = math.cos(t), math.sin(t)
    K.opening('trim', GX + a * c, GY + a * s_, 58.2, 2.0, 6.6, c, s_, 'pointed', 0.3)
    K.opening('dark', GX + a * c, GY + a * s_, 58.4, 1.45, 6.1, c, s_, 'pointed', 0.4)
    K.opening('trim', GX + a * c, GY + a * s_, 58.4, 0.18, 4.6, c, s_, 'rect', 0.5)
RING = [(GX + (R + 0.25) * math.cos(math.radians(22.5 + 45.0 * k)), GY + (R + 0.25) * math.sin(math.radians(22.5 + 45.0 * k))) for k in range(8)]
K.parapet(RING, 66.3, closed=True, h=1.0, spacing=0.8, role='trim')               # the second garland
oct_lathe('ghirlandinaSpire', M['mdTrim'], [(R - 0.2, 0.0), (R - 0.2, 0.4), (0.0, 18.0)], GX, GY, 66.3)
for t in (0.3, 0.6):
    oct_lathe(f'ghirlandinaBand{t}', M['mdStone'], [((R - 0.2) * (1 - t) + 0.12, 0.0), ((R - 0.2) * (1 - t) + 0.12, 0.35), (0.0, 0.35)], GX, GY, 66.7 + 17.6 * t)
lathe('ghirlandinaBall', M['gold'], [(0.0, 0.0), (0.6 * S, 0.3 * S), (0.6 * S, 0.85 * S), (0.0, 1.2 * S)], PL.p(GX, GY, 84.1), segs=12, smooth=True)
cylinder('ghirlandinaRod', M['gold'], 0.1 * S, 2.2 * S, PL.p(GX, GY, 85.2), segs=6)
for xa in (25.4, 28.9):                                                           # the two arches to the cathedral
    K.relief('stone', xa, (YA + y0) / 2, 1.0, 0.0, -0.5, 0.5, [(u, 7.5 + v) for u, v in arch_face(y0 - YA, 4.6, y0 - YA - 0.6, 2.4)])


# ------------------------------------------------------------------ the Palazzo Comunale and its clock tower
def clock(name, x, y, z, r, nx, ny):
    """A clock's white face, dark rim and hands on a wall facing (nx, ny)."""
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    at = Matrix.Translation(PL.p(x, y, z)) @ rot
    cylinder(f'{name}Face', M['mdClock'], r * S, 0.3 * S, (0, 0, 0), segs=32, matrix=at)
    annulus(f'{name}Rim', M['mdDark'], r * S, (r - 0.2) * S, 0.0, 0.4 * S, segs=32, matrix=at)
    c = PL.p(x + nx * 0.36, y + ny * 0.36, z)
    bar(f'{name}Hour', M['mdDark'], c, PL.p(x + nx * 0.36, y + ny * 0.36, z + r * 0.55), 0.12 * S)
    bar(f'{name}Minute', M['mdDark'], c, PL.p(x + nx * 0.36 - ny * r * 0.7, y + ny * 0.36 + nx * r * 0.7, z + r * 0.2), 0.09 * S)


px0, py0, px1, py1 = PC
TY = -22.3                                                                        # the clock tower's south face
K.box('cream', 33.5, py0, px1, py1, -0.2, 15.0)
K.box('cream', px0, py0, 33.5, py1, 5.2, 15.0)
n = 5
w = (TY - py0) / n
for k in range(n):
    yc = py0 + w * (k + 0.5)
    K.relief('cream', px0, yc, -1.0, 0.0, -0.4, 0.4, [(u, -0.2 + v) for u, v in arch_face(w, 5.4, w - 0.8, 4.2)])
    K.opening('dark', 33.5, yc, 0.0, 1.3, 2.6, -1.0, 0.0, 'rect', 0.2)
    for z in (6.8, 10.6):
        K.window(px0, yc, z, 1.1, 2.0, -1.0, 0.0, frame='trim', glass='glass', depth=0.25)
for x in (32.0, 36.5):
    for z in (6.8, 10.6):
        K.window(x, py0, z, 1.1, 2.0, 0.0, -1.0, frame='trim', glass='glass', depth=0.25)
K.string_course('trim', [(px0, py0), (px1, py0), (px1, py1), (px0, py1)], 5.4, out=0.3, h=0.35)
K.cornice('trim', [(px0, py0), (px1, py0), (px1, py1), (px0, py1)], 15.0, out=0.6, h=0.8)
K.hip('tile', px0, py0, px1, py1, 14.95, 3.2)
CT = (29.7, TY, 35.3, -16.7)
K.box('cream', CT[0], CT[1], CT[2], CT[3], -0.2, 29.0)
for z in (5.4, 15.4):
    K.string_course('trim', [(CT[0], CT[1]), (CT[2], CT[1]), (CT[2], CT[3]), (CT[0], CT[3])], z, out=0.3, h=0.35)
K.cornice('trim', [(CT[0], CT[1]), (CT[2], CT[1]), (CT[2], CT[3]), (CT[0], CT[3])], 29.0, out=0.6, h=0.8)
K.hip('tile', CT[0], CT[1], CT[2], CT[3], 28.95, 3.6)
lathe('clockTowerBall', M['gold'], [(0.0, 0.0), (0.4 * S, 0.2 * S), (0.4 * S, 0.55 * S), (0.0, 0.8 * S)], PL.p(32.5, -19.5, 32.9), segs=12, smooth=True)
for fx, fy, nx, ny in faces(*CT):
    K.opening('dark', fx, fy, 25.0, 1.4, 2.6, nx, ny, 'round', 0.3)
    K.window(fx, fy, 17.6, 1.0, 1.8, nx, ny, frame='trim', glass='glass', depth=0.25)
for fx, fy, nx, ny in faces(*CT)[:1] + faces(*CT)[3:]:
    clock(f'clock{nx:+.0f}{ny:+.0f}', fx, fy, 22.0, 1.4, nx, ny)
    K.window(fx, fy, 6.8, 1.1, 2.0, nx, ny, frame='trim', glass='glass', depth=0.25)
    K.window(fx, fy, 10.6, 1.1, 2.0, nx, ny, frame='trim', glass='glass', depth=0.25)
K.box('shade', 21.0, -27.0, 24.2, -25.8, -0.2, 0.55)                               # the Preda Ringadora


# ------------------------------------------------------------------ the houses round about
def fits(x0, y0, x1, y1, margin=2.5):
    return all(PL.r(x, y) < PL.reach - margin for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)))


HOUSES = [(-32.0, 16.0, -22.0, 25.0, 12.0, 'ochre', (0.0, -1.0)), (-20.0, 16.0, -11.0, 24.0, 13.0, 'yellow', (0.0, -1.0)),
          (-9.0, 16.0, 1.0, 25.0, 12.0, 'cream', (0.0, -1.0)), (3.0, 16.0, 12.0, 24.0, 13.0, 'ochre', (0.0, -1.0)),
          (14.0, 16.0, 21.0, 24.0, 11.0, 'yellow', (0.0, -1.0)), (39.0, -10.0, 46.0, 3.0, 12.0, 'cream', (0.0, -1.0))]
PLACED = []
for hx0, hy0, hx1, hy1, h, wall, front in HOUSES:
    if not fits(hx0, hy0, hx1, hy1):
        continue
    K.house(hx0, hy0, hx1, hy1, h, wall, roof='tile', trim='trim', front=front, shutters='shutter', door='door', glass='glass')
    PLACED.append((hx0, hy0, hx1, hy1))


# ------------------------------------------------------------------ trees behind, and people
BUILDINGS = [(XFF - 5.0, -YA - 4.0, XE + 6.0, YA + 1.0), (x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0), (px0 - 1.0, py0 - 1.0, px1 + 1.0, py1 + 1.0)] + PLACED
k = 0
for ring_r, step in ((PL.reach - 4.5, 6.5), (PL.reach - 10.0, 7.5)):
    n = int(2 * math.pi * ring_r / step)
    for i in range(n):
        a = 2 * math.pi * i / n
        deg = math.degrees(a) % 360.0
        if not 15.0 < deg < 165.0:                                                 # only behind the cathedral
            continue
        x = PL.ox + ring_r * math.cos(a) + rng.uniform(-1.2, 1.2)
        y = PL.oy + ring_r * math.sin(a) + rng.uniform(-1.2, 1.2)
        if PL.r(x, y) > PL.reach - 3.8 or any(bx0 - 3.5 < x < bx1 + 3.5 and by0 - 3.5 < y < by1 + 3.5 for bx0, by0, bx1, by1 in BUILDINGS):
            continue
        c = PL.p(x, y, 0.0)
        tree(f'tree{k}', c.x, c.y, h=rng.uniform(9.0, 12.0) * S, r=rng.uniform(2.8, 3.4) * S, mat=rng.choice(('mdLeaf', 'mdLeaf2')), z=c.z)
        k += 1

SPOTS = [(-20.0, -20.0), (-12.0, -27.0), (-5.0, -18.0), (2.0, -31.0), (6.0, -22.0), (14.0, -35.0), (19.0, -20.0), (-25.0, -33.0), (-28.0, -18.0),
         (25.0, -31.0), (-8.0, -38.0), (8.0, -43.0), (-18.0, -42.0), (31.8, -30.0), (31.8, -25.0), (-40.0, -6.0), (-42.0, 5.0), (-38.0, -15.0),
         (18.0, -27.0), (-3.0, -26.0), (-36.0, -26.0), (-44.0, -12.0), (-30.0, -40.0), (10.0, -30.0), (-14.0, -33.0), (22.0, -40.0)]
K.people(SPOTS, PL.people_scale(), seed=1184)
K.build({'stone': M['mdStone'], 'shade': M['mdShade'], 'trim': M['mdTrim'], 'tile': M['mdTile'], 'dark': M['mdDark'], 'door': M['mdDoor'],
         'glass': M['mdGlass'], 'lion': M['mdLion'], 'cream': M['mdCream'], 'ochre': M['mdOchre'], 'yellow': M['mdYellow'], 'shutter': M['mdShutter']})

# turned so the west front and the side on the square face the camera
R = Matrix.Rotation(math.radians(18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('modena')
