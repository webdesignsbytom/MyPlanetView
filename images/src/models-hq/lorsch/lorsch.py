# Lorsch Abbey in the high-quality look (hq.py, parts.py), laid out in metres, drawn closer than it is.
# The Carolingian gatehall (Torhalle): its front faced in a chequer of cream and warm ochre-rose stone
# tiles, the three round arches on their plinth with their cream voussoirs, the four engaged columns
# with their capitals carrying the entablature; above, the row of fluted pilasters with their capitals
# and the zigzag of little stone gables they carry, on the same chequer; the cornice, the steep slate
# roof and its stone gables, their little windows. Behind it the remnant of the abbey church: its tall
# roofed bays, the blocked arcades and clerestory windows, the west gable; beside it the broken walls
# and column bases of the vanished nave, set out on the lawn. Lawns, gravel paths, the herb garden's
# beds of herbs and lavender, three lime trees behind, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P lorsch.py -- lorsch-1024.png 1024 lorsch.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.085, origin=(2.5, 4.5))
S = PL.S
M['loTiles'] = chequer('loTiles', '#efe4cc', '#c39a55', scale=1.0 / (0.4 * S), rough=0.6)
M['loCream'] = cavity(material('loCream', '#e9dcc0', 0.65, vary='#dfd0b1', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.4)
M['loSand'] = cavity(material('loSand', '#d3b893', 0.7, vary='#c8ac86', vary_scale=14, bump=0.1, bump_scale=200), 0.02, 0.4)
M['loStone'] = cavity(ashlar('loStone', '#cbbea5', '#c2b49a', '#c1b398', 3.2, 1.3, S), 0.03, 0.45)
M['loSlate'] = cavity(material('loSlate', '#4f5660', 0.5, vary='#454c56', vary_scale=18, bump=0.15, bump_scale=300), 0.02, 0.45)
M['loSoil'] = material('loSoil', '#7a5c43', 0.95, vary='#6d5139', vary_scale=40, bump=0.5, bump_scale=400)
M['loLav'] = material('loLav', '#8a78b8', 0.8, vary='#a08ccb', vary_scale=60, bump=0.5, bump_scale=300)
M['loTuft'] = material('loTuft', '#5d8f3f', 0.8, vary='#8fb35a', vary_scale=60, bump=0.5, bump_scale=300)
M['loHerb'] = material('loHerb', '#6c9a4a', 0.85, vary='#87a95a', vary_scale=30, bump=0.5, bump_scale=200)
Z0 = 0.05
TX, TY = 5.5, 3.5                                   # the gatehall's half length and half depth
CH = (3.5, 8.5, 12.0, 15.5)                          # the church's remnant
HERB = (-11.0, -5.5, -6.5, -0.5)
RUIN = (12.8, 4.5, 16.4)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if HERB[0] < mx < HERB[2] and HERB[1] < my < HERB[3]:
        return 2
    if abs(mx) < 1.4 and my < 0.0:
        return 1
    if abs(mx - (my - TY) * (CH[0] + CH[2]) / 2 / (CH[1] - TY)) < 1.3 and TY < my < CH[1]:                    # the walk on to the church
        return 1
    return 0


land = ground_tile(lambda x, y: Z0 * S, [M['lawn'], M['gravel'], M['loSoil']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def panel(x, y, nx, ny, u0, u1, z0, z1):
    """A face of chequered stone tiles laid on a wall, from u0 to u1 along it."""
    K.relief('tiles', x, y, nx, ny, -0.1, 0.03, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])


# ------------------------------------------------------------------ the gatehall: its body, plinth, the front's arches and columns
K.box('sand', -TX, -TY, TX, TY, -0.5, 10.4)
K.plinth('sand', rect(-TX, -TY, TX, TY), h=0.6, out=0.15)
for y, ny in ((-TY, -1.0), (TY, 1.0)):
    panel(0.0, y, 0.0, ny, -TX + 0.05, TX - 0.05, 0.75, 5.4)
    panel(0.0, y, 0.0, ny, -TX + 0.05, TX - 0.05, 6.15, 10.0)
    for x in (-3.3, 0.0, 3.3):
        K.opening('cream', x, y, 0.6, 2.6, 4.55, 0.0, ny, 'round', 0.26)
        K.opening('shade', x, y, 0.6, 2.0, 4.3, 0.0, ny, 'round', 0.34)
    for k, x in enumerate((-4.95, -1.65, 1.65, 4.95)):
        cylinder(f'halfColumn{ny:+.0f}{k}', M['loCream'], 0.33 * S, 4.2 * S, PL.p(x, y + ny * 0.12, 0.75), segs=16)
        K.box('cream', x - 0.42, y + ny * 0.55, x + 0.42, y - ny * 0.05, 0.6, 0.85)
        K.box('cream', x - 0.48, y + ny * 0.6, x + 0.48, y - ny * 0.05, 4.95, 5.4)
        K.box('cream', x - 0.36, y + ny * 0.5, x + 0.36, y - ny * 0.05, 4.75, 4.98)
    K.relief('cream', 0.0, y, 0.0, ny, -0.1, 0.55, [(-TX - 0.1, 5.4), (TX + 0.1, 5.4), (TX + 0.1, 5.75), (-TX - 0.1, 5.75)])
    K.relief('cream', 0.0, y, 0.0, ny, -0.1, 0.35, [(-TX - 0.05, 5.75), (TX + 0.05, 5.75), (TX + 0.05, 6.15), (-TX - 0.05, 6.15)])
    PX = [-TX + 0.35 + (2 * TX - 0.7) * k / 9 for k in range(10)]        # the upper storey's pilasters and their gables
    for x in PX:
        K.relief('cream', x, y, 0.0, ny, -0.1, 0.2, [(-0.22, 6.2), (0.22, 6.2), (0.22, 8.6), (-0.22, 8.6)])
        K.relief('cream', x, y, 0.0, ny, -0.1, 0.27, [(-0.3, 8.6), (0.3, 8.6), (0.3, 8.95), (-0.3, 8.95)])
    for xa, xb in zip(PX, PX[1:]):
        mid = (xa + xb) / 2
        K.relief('cream', 0.0, y, 0.0, ny, -0.1, 0.18, [(xa, 8.9), (mid, 9.95), (xb, 8.9), (xb - 0.32, 8.9), (mid, 9.6), (xa + 0.32, 8.9)])
K.cornice('cream', rect(-TX, -TY, TX, TY), 10.6, out=0.45, h=0.6)
K.prism_x('slate', -TX - 0.45, TX + 0.45, [(-TY - 0.55, 10.25), (-TY - 0.55, 10.45), (0.0, 17.9), (TY + 0.55, 10.45), (TY + 0.55, 10.25), (0.0, 17.6)])
K.prism_x('stone', -TX, TX, [(-TY - 0.45, 10.4), (TY + 0.45, 10.4), (0.0, 17.55)])
for x, nx in ((-TX, -1.0), (TX, 1.0)):                                   # the narrow ends: stone walls and gables, little windows
    K.relief('stone', x, 0.0, nx, 0.0, -0.1, 0.02, [(-TY + 0.05, 0.7), (TY - 0.05, 0.7), (TY - 0.05, 10.0), (-TY + 0.05, 10.0)])
    K.window(x, 0.0, 12.0, 0.7, 1.4, nx, 0.0, 'round', frame='cream', glass='shade', sill=False, bars=False)
    K.window(x, 0.0, 7.0, 0.8, 1.6, nx, 0.0, 'round', frame='cream', glass='shade', sill=False, bars=False)
    K.opening('cream', x, 1.6, 0.6, 1.3, 2.5, nx, 0.0, 'round', 0.26)
    K.opening('door', x, 1.6, 0.6, 1.0, 2.3, nx, 0.0, 'round', 0.32)

# ------------------------------------------------------------------ the church's remnant: its roofed bays, west gable, blocked arcades, windows
K.box('stone', CH[0], CH[1], CH[2], CH[3], -0.5, 13.0)
K.plinth('stone', rect(CH[0], CH[1], CH[2], CH[3]), h=0.7, out=0.2)
K.cornice('cream', rect(CH[0], CH[1], CH[2], CH[3]), 13.2, out=0.4, h=0.5)
CX = (CH[0] + CH[2]) / 2
K.prism_y('slate', CH[1] - 0.5, CH[3] + 0.3, [(CH[0] - 0.5, 12.95), (CH[0] - 0.5, 13.15), (CX, 18.6), (CH[2] + 0.5, 13.15), (CH[2] + 0.5, 12.95), (CX, 18.3)])
K.prism_y('stone', CH[1], CH[3], [(CH[0] - 0.4, 13.05), (CH[2] + 0.4, 13.05), (CX, 18.25)])
K.opening('cream', CX, CH[1], 0.6, 3.6, 6.4, 0.0, -1.0, 'round', 0.24)
K.opening('stone', CX, CH[1], 0.9, 3.0, 5.8, 0.0, -1.0, 'round', 0.12)
K.opening('door', CX, CH[1], 0.6, 1.6, 3.0, 0.0, -1.0, 'round', 0.3)
for x in (CX - 2.6, CX + 2.6):
    K.window(x, CH[1], 8.6, 0.9, 2.2, 0.0, -1.0, 'round', frame='cream', glass='shade', sill=False, bars=False)
K.window(CX, CH[1], 10.2, 1.0, 2.0, 0.0, -1.0, 'round', frame='cream', glass='shade', sill=False, bars=False)
for y in (11.6, 13.6, 15.6):
    K.opening('cream', CH[0], y, 1.0, 1.9, 4.4, -1.0, 0.0, 'round', 0.24)
    K.opening('stone', CH[0], y, 1.15, 1.5, 4.1, -1.0, 0.0, 'round', 0.14)
    K.window(CH[0], y, 8.4, 0.8, 1.9, -1.0, 0.0, 'round', frame='cream', glass='shade', sill=False, bars=False)
for x in (RUIN[0], RUIN[2]):                                             # the broken walls of the vanished nave, and its column bases
    for k in range(3):
        y0 = RUIN[1] + 3.2 * k
        K.box('stone', x - 0.35, y0, x + 0.35, y0 + 2.6, -0.3, 3.4 - 0.9 * k - 0.5 * ((k + (x > 16.0)) % 2))
        K.box('cream', x - 0.42, y0 - 0.07, x + 0.42, y0 + 2.67, -0.3, 0.45)
for k in range(3):
    x, y = (RUIN[0] + RUIN[2]) / 2, RUIN[1] + 1.8 + 3.2 * k
    lathe(f'base{k}', M['loStone'], [(r * S, h * S) for r, h in ((0.0, 0.0), (0.75, 0.0), (0.75, 0.3), (0.55, 0.45), (0.5, 0.9), (0.0, 0.9))], PL.p(x, y, Z0), segs=14)
    cylinder(f'drum{k}', M['loCream'], 0.42 * S, (1.6 - 0.5 * k) * S, PL.p(x, y, Z0 + 0.9), segs=14)

# ------------------------------------------------------------------ the herb garden, lime trees, people
for k in range(4):
    y0 = HERB[1] + 0.6 + 1.25 * k
    K.box('herb', HERB[0] + 0.5, y0, HERB[2] - 0.5, y0 + 0.75, -0.1, 0.32)
    K.box('wood', HERB[0] + 0.4, y0 - 0.06, HERB[2] - 0.4, y0, -0.1, 0.36)
    for j in range(5):
        K.blob('lavender' if (j + k) % 3 == 0 else 'herbTuft', HERB[0] + 1.0 + 0.92 * j, y0 + 0.38, 0.34, 0.36 + 0.05 * (j % 2), 0.8)
for k, (x, y, h, r) in enumerate(((-9.5, 6.5, 8.5, 2.6), (-5.0, 13.0, 9.5, 2.8), (0.5, 16.5, 9.0, 2.6))):
    tree(f'lime{k}', *PL.xy(x, y), h=h * S, r=r * S, mat='leaf' if k % 2 else 'leafDark', z=PL.p(0, 0, Z0).z)
SPOTS = [(-0.6, -7.0, Z0), (0.8, -11.5, Z0), (2.5, 5.5, Z0), (5.5, 7.0, Z0), (-5.8, -6.5, Z0), (-8.5, 2.5, Z0), (14.6, 8.0, Z0), (5.0, -9.0, Z0)]
K.people(SPOTS, PL.people_scale(), seed=774)
K.build({'tiles': M['loTiles'], 'cream': M['loCream'], 'sand': M['loSand'], 'stone': M['loStone'], 'slate': M['loSlate'], 'shade': M['shadow'],
         'door': M['door'], 'herb': M['loHerb'], 'wood': M['wood'], 'lavender': M['loLav'], 'herbTuft': M['loTuft']})

# turned so the gatehall's arcade faces the camera, the church behind to its right
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('lorsch')
