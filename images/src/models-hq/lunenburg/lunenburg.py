# Old Town Lunenburg, Nova Scotia, Canada, in the high-quality look (hq.py, parts.py), laid out in metres:
# a close view of the waterfront and the first streets up the hill of the town of 1753. On the harbour,
# the Fisheries Museum of the Atlantic's big building out on its wharf, in its deep barn red-brown as
# plain walls, gable to the water, with white corner boards, framed windows and loading doors; an ochre
# fish shed and lobster traps on the same wharf; the schooner Bluenose II alongside, her black hull, two
# masts with topmasts, booms and gaffs, sails furled, bowsprit, shrouds and stays, dories on deck; a
# fishing boat. Up the hill, two rows of wooden houses in clapboard of every colour, white trim, corner
# boards and framed windows under dark roofs, each with the Lunenburg bump: the five-sided dormer standing
# out over the front door on its brackets and rising through the eaves under its own hipped roof. Two
# warehouses on Bluenose Drive, a white wooden church with its tower and spire at the back corner, a few
# trees in the gardens, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P lunenburg.py -- lunenburg-1024.png 1024 lunenburg.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1753)
PL = Plan(0.034, origin=(0.0, -2.0))
S = PL.S

COLOURS = {'yellow': '#e7c24c', 'sky': '#7aa6d6', 'teal': '#3f8d88', 'green': '#6f9f55', 'mustard': '#d6a13a', 'lilac': '#9887c2',
           'white': '#efebe2', 'navy': '#3d5b8a', 'mint': '#9cc9a8', 'orange': '#e39a45'}
for k, c in COLOURS.items():
    M[f'lb{k}'] = banded(material(f'lb{k}', c, 0.7, vary=c, vary_scale=30, bump=0.12, bump_scale=200), 'Z', 1.0 / (0.25 * S), strength=0.22)
M['lbBarn'] = material('lbBarn', '#6b3125', 0.8, vary='#663024', vary_scale=30)
M['lbOchre'] = banded(material('lbOchre', '#b98535', 0.8, vary='#ad7a2e', vary_scale=30, bump=0.1, bump_scale=200), 'Z', 1.0 / (0.25 * S), strength=0.2)
M['lbTrim'] = material('lbTrim', '#f4f1ea', 0.6)
M['lbRoof'] = material('lbRoof', '#3e4148', 0.75, vary='#363940', vary_scale=18, bump=0.2, bump_scale=200)
M['lbRoof2'] = material('lbRoof2', '#4b3d35', 0.75, vary='#42362f', vary_scale=18, bump=0.2, bump_scale=200)
M['lbGlass'] = material('lbGlass', '#33404f', 0.3, vary='#3d4a5b', vary_scale=8)
M['lbDoor'] = material('lbDoor', '#2f3a4a', 0.6)
M['lbDark'] = material('lbDark', '#2c2a28', 0.8)
M['lbDeck'] = banded(material('lbDeck', '#8a7356', 0.85, vary='#7b664b', vary_scale=40, bump=0.25, bump_scale=200), 'X', 1.0 / (0.3 * S), strength=0.3)
M['lbPile'] = material('lbPile', '#4e4237', 0.85, vary='#433930', vary_scale=30)
M['lbStone'] = material('lbStone', '#8d877d', 0.85, vary='#7f796f', vary_scale=40, bump=0.3, bump_scale=300)
M['lbWater'] = material('lbWater', '#355f6e', 0.05, vary='#41707e', vary_scale=3, coat=0.7, bump=0.1, bump_scale=40)
M['lbStreet'] = material('lbStreet', '#77736c', 0.9, vary='#6d6962', vary_scale=60, bump=0.2, bump_scale=400)
M['lbLawn'] = material('lbLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['lbHull'] = material('lbHull', '#1e1f22', 0.35)
M['lbShipDeck'] = material('lbShipDeck', '#b89a6c', 0.7, vary='#a98c60', vary_scale=30)
M['lbSpar'] = material('lbSpar', '#a9824f', 0.6, vary='#9a7546', vary_scale=20)
M['lbSail'] = material('lbSail', '#e9e2cf', 0.8)
M['lbRig'] = material('lbRig', '#3a3632', 0.7)
M['lbLeaf'] = material('lbLeaf', '#4d7d38', 0.85, vary='#5d8c42', vary_scale=16, bump=0.45, bump_scale=120)
M['lbLeaf2'] = material('lbLeaf2', '#628d3e', 0.85, vary='#729a48', vary_scale=16, bump=0.45, bump_scale=120)

SHORE = -12.0                                    # the quay's edge
ROADS = ((-12.0, -7.0), (5.0, 10.0))             # Bluenose Drive and Montague Street
KING = (-1.0, 4.0)                               # King Street climbing the hill
WHARF = (-28.0, -25.5, 14.0, SHORE)              # the museum's wharf
STERN_X, SHY, LENGTH = -22.0, -30.0, 43.0        # Bluenose II alongside it, her bow to the east


# ------------------------------------------------------------------ the ground: the harbour, the streets, the hill
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def hill(X, Y):
    """The ground's height in metres: the harbour at 0, the town climbing from the quay, eased down at the rim."""
    if Y < SHORE:
        return 0.0
    r = PL.r(X, Y)
    return 1.4 * smooth((PL.reach - 0.5 - r) / 4.0) + 0.25 * min(Y - SHORE, 28.0) * smooth((PL.reach - 1.0 - r) / 9.0)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < SHORE:
        return 0
    if any(a < Y < b for a, b in ROADS) or (Y > -7.0 and KING[0] < X < KING[1]):
        return 1
    return 2


land = ground_tile(lambda x, y: hill(*plan_of(x, y)) * S, [M['lbWater'], M['lbStreet'], M['lbLawn']], pick, rings=360, segs=1000)     # the top wraps over the edge: water, street, lawn
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def frame_window(x, y, z, w, h, nx, ny):
    K.window(x, y, z, w, h, nx, ny, frame='trim', glass='glass', depth=0.25)


def roof_x(roof, wall, x0, x1, ya, yb, eave, rise, over=0.4):
    """A gabled roof with its ridge along x: a slab of shingles over the eaves, the gables walled in the wall's colour."""
    mid, top = (ya + yb) / 2, eave + rise
    K.prism_x(roof, x0 - over, x1 + over, [(ya - 0.5, eave - 0.15), (mid, top), (yb + 0.5, eave - 0.15), (yb + 0.5, eave - 0.45), (mid, top - 0.35), (ya - 0.5, eave - 0.45)])
    K.prism_x(wall, x0, x1, [(ya, eave), (yb, eave), (mid, top - 0.4)])


def roof_y(roof, wall, y0, y1, xa, xb, eave, rise, over=0.4):
    """The same with its ridge along y."""
    mid, top = (xa + xb) / 2, eave + rise
    K.prism_y(roof, y0 - over, y1 + over, [(xa - 0.5, eave - 0.15), (mid, top), (xb + 0.5, eave - 0.15), (xb + 0.5, eave - 0.45), (mid, top - 0.35), (xa - 0.5, eave - 0.45)])
    K.prism_y(wall, y0, y1, [(xa, eave), (xb, eave), (mid, top - 0.4)])


def corner_boards(x0, x1, y, z0, z1):
    for x in (x0 + 0.15, x1 - 0.15):
        K.relief('trim', x, y, 0.0, -1.0, -0.1, 0.1, [(-0.18, z0), (0.18, z0), (0.18, z1), (-0.18, z1)])


# ------------------------------------------------------------------ the houses with the Lunenburg bump
def bump(xc, yf, zb, eave, wall, roof):
    """The Lunenburg bump: a five-sided dormer standing out over the door at (xc, yf), rising through the
    eaves under its own hipped roof, windows on its three faces, brackets under it."""
    outline = [(xc - 1.6, yf + 2.0), (xc - 1.6, yf), (xc - 1.1, yf - 1.3), (xc + 1.1, yf - 1.3), (xc + 1.6, yf), (xc + 1.6, yf + 2.0)]
    top = eave + 1.4
    K.solid(wall, outline, zb + 3.2, top)
    K.band('trim', outline, zb + 3.2, zb + 3.5, 0.1)
    K.band('trim', outline, top - 0.35, top, 0.15)
    K.polygon_roof(roof, offset_outline(outline, 0.3), (xc, yf + 0.2, top + 1.6), top)
    for z in (zb + 3.9, zb + 6.3):
        frame_window(xc, yf - 1.3, z, 0.9, 1.3, 0.0, -1.0)
    for sx in (-1.0, 1.0):
        K.window(xc + sx * 1.35, yf - 0.65, zb + 3.9, 0.45, 1.3, sx * 0.93, -0.36, frame='trim', glass='glass', bars=False, depth=0.25)
        K.window(xc + sx * 1.35, yf - 0.65, zb + 6.3, 0.45, 1.3, sx * 0.93, -0.36, frame='trim', glass='glass', bars=False, depth=0.25)
        K.side_prism('trim', xc + sx * 1.3, yf, 0.0, -1.0, 0.25, [(-0.1, zb + 2.4), (0.15, zb + 2.4), (1.15, zb + 3.2), (-0.1, zb + 3.2)])
    for sx in (-1.0, 1.0):                                                         # the door's pilasters under it
        K.relief('trim', xc + sx * 0.85, yf, 0.0, -1.0, -0.1, 0.15, [(-0.15, zb), (0.15, zb), (0.15, zb + 2.7), (-0.15, zb + 2.7)])


def house(x0, x1, yf, wall, roof):
    """A two-storey town house fronting the street at yf (south), its back dug into the hill."""
    depth = 9.0
    xc = (x0 + x1) / 2
    ground = hill(xc, yf - 0.9)
    zb = ground + 0.3
    eave = zb + 6.6
    y1 = yf + depth
    K.box(wall, x0, yf, x1, y1, zb - 1.2, eave)
    K.band('stone', [(x0, yf), (x1, yf), (x1, y1), (x0, y1)], zb - 1.2, zb + 0.25, 0.08)
    roof_x(roof, wall, x0, x1, yf, y1, eave, depth * 0.42)
    K.band('trim', [(x0, yf), (x1, yf), (x1, y1), (x0, y1)], eave - 0.4, eave, 0.12)
    corner_boards(x0, x1, yf, zb, eave - 0.3)
    for u in (-2.9, 2.9):
        for z in (zb + 0.9, zb + 3.9):
            frame_window(xc + u, yf, z, 1.0, 1.6, 0.0, -1.0)
    K.opening('trim', xc, yf, zb, 1.5, 2.6, 0.0, -1.0, 'rect', 0.25)
    K.opening('door', xc, yf, zb, 1.0, 2.25, 0.0, -1.0, 'rect', 0.32)
    K.box('stone', xc - 0.9, yf - 0.9, xc + 0.9, yf, ground - 0.4, zb)
    for x, nx in ((x0, -1.0), (x1, 1.0)):
        for y in (yf + depth * 0.3, yf + depth * 0.7):
            frame_window(x, y, zb + 3.9, 0.9, 1.5, nx, 0.0)
            frame_window(x, y, zb + 0.9, 0.9, 1.5, nx, 0.0)
        frame_window(x, yf + depth / 2, eave + 0.9, 0.8, 1.2, nx, 0.0)
    K.chimney(xc + 2.6, yf + depth / 2 + 0.6, eave + 2.4, 2.4, 0.9, role='stone', cap='dark')
    bump(xc, yf, zb, eave, wall, roof)


def warehouse(x0, x1, y0, wall, roof, storeys, gable_south):
    """A waterfront building on Bluenose Drive (its front at y0, south): white-framed windows and doors,
    corner boards; its gable or its eaves to the street."""
    depth = 9.0
    ground = hill((x0 + x1) / 2, y0 - 0.9)
    zb = ground + 0.2
    eave = zb + 3.2 * storeys + 0.5
    y1 = y0 + depth
    K.box(wall, x0, y0, x1, y1, zb - 1.2, eave)
    K.band('stone', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], zb - 1.2, zb + 0.2, 0.08)
    if gable_south:
        roof_y(roof, wall, y0, y1, x0, x1, eave, (x1 - x0) * 0.42)
        frame_window((x0 + x1) / 2, y0, eave + 0.8, 1.0, 1.5, 0.0, -1.0)
    else:
        roof_x(roof, wall, x0, x1, y0, y1, eave, depth * 0.42)
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], eave - 0.4, eave, 0.12)
    corner_boards(x0, x1, y0, zb, eave - 0.3)
    n = max(2, int((x1 - x0) / 2.8))
    for j in range(n):
        x = x0 + (x1 - x0) * (j + 0.5) / n
        for f in range(storeys):
            if f == 0 and j == n // 2:
                K.opening('trim', x, y0, zb, 2.4, 2.9, 0.0, -1.0, 'rect', 0.25)
                K.opening('door', x, y0, zb, 2.0, 2.6, 0.0, -1.0, 'rect', 0.32)
                continue
            frame_window(x, y0, zb + 0.9 + 3.2 * f, 1.0, 1.6, 0.0, -1.0)
    for f in range(storeys):
        for x, nx in ((x0, -1.0), (x1, 1.0)):
            frame_window(x, y0 + depth / 2, zb + 0.9 + 3.2 * f, 1.0, 1.6, nx, 0.0)


warehouse(-35.0, -26.0, -6.0, 'navy', 'roof', 3, True)
warehouse(28.0, 35.0, -6.0, 'green', 'roof2', 2, True)
for x0, x1, wall, roof in ((-23.0, -14.0, 'mustard', 'roof'), (-12.0, -3.0, 'teal', 'roof'), (6.0, 15.0, 'yellow', 'roof2'), (17.0, 26.0, 'lilac', 'roof')):
    house(x0, x1, -6.0, wall, roof)
for x0, x1, wall, roof in ((-31.0, -22.0, 'orange', 'roof2'), (-19.0, -10.0, 'sky', 'roof'), (-9.0, -1.0, 'white', 'roof'), (5.0, 14.0, 'mint', 'roof2')):
    house(x0, x1, 12.0, wall, roof)

# a white wooden church with its tower and spire at the back corner
cx0, cy0, cx1, cy1 = 17.0, 19.0, 25.0, 29.0
zc = hill((cx0 + cx1) / 2, cy0)
K.box('white', cx0, cy0, cx1, cy1, zc - 1.5, zc + 8.0)
K.band('stone', [(cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1)], zc - 1.5, zc + 0.3, 0.08)
roof_y('roof', 'white', cy0, cy1, cx0, cx1, zc + 8.0, 4.6)
for y in (cy0 + 2.5, cy0 + 5.0, cy0 + 7.5):
    for x, nx in ((cx0, -1.0), (cx1, 1.0)):
        K.gothic_window(x, y, zc + 1.8, 1.2, 4.4, nx, 0.0, lights=2, frame='trim', glass='glass')
TX, TY = (cx0 + cx1) / 2, cy0 - 2.0
K.box('white', TX - 2.0, TY - 2.0, TX + 2.0, TY + 2.0, zc - 1.5, zc + 18.0)
for z in (zc + 8.0, zc + 13.0):
    K.band('trim', [(TX - 2.0, TY - 2.0), (TX + 2.0, TY - 2.0), (TX + 2.0, TY + 2.0), (TX - 2.0, TY + 2.0)], z, z + 0.35, 0.15)
K.band('trim', [(TX - 2.0, TY - 2.0), (TX + 2.0, TY - 2.0), (TX + 2.0, TY + 2.0), (TX - 2.0, TY + 2.0)], zc + 17.6, zc + 18.0, 0.2)
K.portal(TX, TY - 2.0, zc, 1.4, 3.0, 0.0, -1.0, orders=1, shape='pointed', frame='trim', inner='trim', door='door')
K.gothic_window(TX, TY - 2.0, zc + 4.6, 1.1, 2.8, 0.0, -1.0, lights=2, frame='trim', glass='glass')
for fx, fy, nx, ny in ((TX, TY - 2.0, 0.0, -1.0), (TX + 2.0, TY, 1.0, 0.0), (TX, TY + 2.0, 0.0, 1.0), (TX - 2.0, TY, -1.0, 0.0)):
    K.opening('trim', fx, fy, zc + 13.9, 1.6, 3.2, nx, ny, 'pointed', 0.25)
    K.opening('dark', fx, fy, zc + 14.1, 1.1, 2.7, nx, ny, 'pointed', 0.32)
for sx in (-1.0, 1.0):
    for sy in (-1.0, 1.0):
        K.pinnacle(TX + sx * 1.7, TY + sy * 1.7, zc + 18.0, 2.8, 0.55, shaft='white', top='trim')
K.spire(TX, TY, zc + 18.0, 1.5, 14.0, M['lbRoof'], sides=8, finial='ball', finial_mat=M['gold'], name='churchSpire')


# ------------------------------------------------------------------ the waterfront: the quay, the wharf, the museum, the fish shed
K.box('stone', -37.0, SHORE - 0.6, 37.0, SHORE + 0.4, -0.6, 1.45)              # the quay's edge
wx0, wy0, wx1, wy1 = WHARF
K.box('deck', wx0, wy0, wx1, wy1, 1.0, 1.45)
n = round((wx1 - wx0) / 2.5)
for x in [wx0 + 0.3 + (wx1 - wx0 - 0.6) * j / n for j in range(n + 1)]:
    K.box('pile', x - 0.25, wy0 - 0.25, x + 0.25, wy0 + 0.25, -0.5, 1.75)
for y in [wy0 + 2.5 * j for j in range(1, int((wy1 - wy0) / 2.5))]:
    for x in (wx0, wx1):
        K.box('pile', x - 0.25, y - 0.25, x + 0.25, y + 0.25, -0.5, 1.75)
K.box('pile', wx0, wy0 - 0.1, wx1, wy0 + 0.25, 1.45, 1.8)                         # the fender along her side

# the Fisheries Museum's big building out on the wharf, its gable to the harbour
MX0, MY0, MX1, MY1 = -26.5, -23.5, -13.5, -12.6
K.box('barn', MX0, MY0, MX1, MY1, 1.45, 10.0)
roof_y('roof', 'barn', MY0, MY1, MX0, MX1, 10.0, 5.2)
K.band('trim', [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)], 9.6, 10.0, 0.12)
K.band('trim', [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)], 1.45, 1.85, 0.08)
corner_boards(MX0, MX1, MY0, 1.85, 9.7)
for x in (MX0 + 2.4, MX1 - 2.4):
    frame_window(x, MY0, 2.7, 1.1, 1.7, 0.0, -1.0)
    frame_window(x, MY0, 6.5, 1.1, 1.7, 0.0, -1.0)
MXC = (MX0 + MX1) / 2
K.opening('trim', MXC, MY0, 1.45, 3.2, 3.6, 0.0, -1.0, 'rect', 0.25)
K.opening('door', MXC, MY0, 1.45, 2.8, 3.3, 0.0, -1.0, 'rect', 0.32)
K.opening('trim', MXC, MY0, 6.0, 1.9, 2.4, 0.0, -1.0, 'rect', 0.25)
K.opening('door', MXC, MY0, 6.0, 1.5, 2.1, 0.0, -1.0, 'rect', 0.32)
frame_window(MXC, MY0, 10.8, 1.0, 1.5, 0.0, -1.0)
bar('museumHoist', M['lbSpar'], PL.p(MXC, MY0 + 0.5, 13.2), PL.p(MXC, MY0 - 1.4, 13.2), 0.22 * S)
for y in (MY0 + 2.2, MY0 + 5.4, MY0 + 8.6):
    for x, nx in ((MX0, -1.0), (MX1, 1.0)):
        frame_window(x, y, 2.7, 1.1, 1.7, nx, 0.0)
        frame_window(x, y, 6.5, 1.1, 1.7, nx, 0.0)

# the ochre fish shed beside it, and lobster traps
K.box('ochre', -9.0, -22.0, -1.0, -14.0, 1.45, 5.6)
roof_y('roof', 'ochre', -22.0, -14.0, -9.0, -1.0, 5.6, 3.0)
K.band('trim', [(-9.0, -22.0), (-1.0, -22.0), (-1.0, -14.0), (-9.0, -14.0)], 5.25, 5.6, 0.1)
corner_boards(-9.0, -1.0, -22.0, 1.45, 5.3)
K.opening('trim', -5.0, -22.0, 1.45, 2.4, 2.7, 0.0, -1.0, 'rect', 0.25)
K.opening('door', -5.0, -22.0, 1.45, 2.0, 2.4, 0.0, -1.0, 'rect', 0.32)
frame_window(-5.0, -22.0, 5.9, 0.9, 1.2, 0.0, -1.0)
for y in (-19.5, -16.5):
    frame_window(-9.0, y, 2.6, 0.9, 1.3, -1.0, 0.0)
for j in range(8):
    x, y = 4.0 + (j % 4) * 1.3, -16.5 - (j // 4) * 1.0
    K.box('pile', x - 0.55, y - 0.4, x + 0.55, y + 0.4, 1.45, 2.15)
    K.box('ochre', x - 0.55, y - 0.4, x + 0.55, y + 0.4, 2.2, 2.9)
K.boat(29.0, -20.0, 0.0, length=9.0, hull='white', cabin='sky')


# ------------------------------------------------------------------ Bluenose II
def ship_x(s):
    return STERN_X + LENGTH * s


def half_beam(s):
    if s < 0.4:
        return 3.0 + 1.0 * math.sin(s / 0.4 * math.pi / 2)
    return max(0.15, 4.0 * math.sqrt(max(0.0, 1.0 - ((s - 0.4) / 0.6) ** 2)))


def rim(s):
    return 2.3 + 1.8 * (s - 0.45) ** 2


def deck_z(s):
    return rim(s) - 0.7


hull, deck = bmesh.new(), bmesh.new()
hull_rings, deck_rings = [], []
for s in [k / 30 for k in range(31)]:
    w, zr, x = half_beam(s), rim(s), ship_x(s)
    pts = [(-w, zr), (-0.85 * w, -0.6), (0.85 * w, -0.6), (w, zr), (0.9 * w, zr), (0.9 * w, zr - 0.7), (-0.9 * w, zr - 0.7), (-0.9 * w, zr)]
    hull_rings.append([hull.verts.new(PL.p(x, SHY + u, z)) for u, z in pts])
    deck_rings.append([deck.verts.new(PL.p(x, SHY + u, z)) for u, z in pts[5:7]])
for a, b in zip(hull_rings, hull_rings[1:]):
    for i in range(8):
        if i == 5:
            continue
        j = (i + 1) % 8
        hull.faces.new((a[i], a[j], b[j], b[i]))
hull.faces.new(list(reversed(hull_rings[0])))
hull.faces.new(hull_rings[-1])
for a, b in zip(deck_rings, deck_rings[1:]):
    deck.faces.new((a[0], a[1], b[1], b[0]))
finish('bluenoseHull', hull, M['lbHull'])
finish('bluenoseDeck', deck, M['lbShipDeck'])

RIG = 0.13 * S
TOPS = {}
for s, h, boom, name in ((0.68, 30.0, 0.2, 'fore'), (0.4, 34.0, 0.4, 'main')):    # the masts, booms, gaffs and furled sails
    x, z = ship_x(s), deck_z(s)
    cylinder(f'{name}Mast', M['lbSpar'], 0.5 * S, h * S, PL.p(x, SHY, z), segs=10, r2=0.32 * S)
    cylinder(f'{name}Topmast', M['lbSpar'], 0.28 * S, 8.0 * S, PL.p(x, SHY, z + h - 0.6), segs=8, r2=0.13 * S)
    K.box('dark', x - 0.6, SHY - 0.6, x + 0.6, SHY + 0.6, z + h - 0.9, z + h - 0.6)
    TOPS[name] = (x, z + h, z + h + 7.0)
    end = x - boom * LENGTH
    bar(f'{name}Boom', M['lbSpar'], PL.p(x - 0.3, SHY, z + 3.2), PL.p(end, SHY, z + 2.9), 0.24 * S)
    bar(f'{name}Sail', M['lbSail'], PL.p(x - 0.8, SHY, z + 3.8), PL.p(end + 0.6, SHY, z + 3.5), 0.6 * S)
    bar(f'{name}Gaff', M['lbSpar'], PL.p(x - 0.3, SHY, z + 4.6), PL.p(x - boom * LENGTH * 0.7, SHY, z + 4.9), 0.2 * S)   # lowered onto the sail
    bar(f'{name}Peak', M['lbRig'], PL.p(x, SHY, z + h - 2.0), PL.p(x - boom * LENGTH * 0.7, SHY, z + 4.9), RIG)
    bar(f'{name}Topping', M['lbRig'], PL.p(x, SHY, z + h - 3.0), PL.p(end + 0.3, SHY, z + 2.9), RIG)
    for side in (-1.0, 1.0):
        for dx in (-1.6, -0.5, 0.6):
            bar(f'{name}Shroud{side:+.0f}{dx:+.1f}', M['lbRig'], PL.p(x, SHY, z + h - 1.0), PL.p(x + dx, SHY + side * (half_beam(s) - 0.05), rim(s)), RIG)
BOW = ship_x(1.0)
TIP = (BOW + 6.0, rim(1.0) + 1.4)
bar('bowsprit', M['lbSpar'], PL.p(BOW - 1.5, SHY, rim(1.0) - 0.3), PL.p(TIP[0], SHY, TIP[1]), 0.26 * S)
bar('bobstay', M['lbRig'], PL.p(TIP[0] - 0.3, SHY, TIP[1]), PL.p(BOW - 0.2, SHY, 0.2), RIG)
fx, fz, ftop = TOPS['fore']
mx, mz, mtop = TOPS['main']
bar('forestay', M['lbRig'], PL.p(fx, SHY, fz - 1.0), PL.p(BOW - 0.2, SHY, rim(1.0)), RIG)
bar('jibStay', M['lbRig'], PL.p(fx, SHY, ftop - 1.0), PL.p(TIP[0], SHY, TIP[1]), RIG)
bar('springStay', M['lbRig'], PL.p(mx, SHY, mz - 1.0), PL.p(fx, SHY, fz - 1.0), RIG)
bar('topStay', M['lbRig'], PL.p(mx, SHY, mtop - 0.6), PL.p(fx, SHY, ftop - 0.6), RIG)
bar('jibFurled', M['lbSail'], PL.p(TIP[0] - 0.6, SHY, TIP[1] + 0.2), PL.p(BOW + 0.5, SHY, rim(1.0) + 0.5), 0.38 * S)
for s0, s1, w in ((0.12, 0.26, 1.8), (0.5, 0.58, 1.3)):                            # the deckhouses
    K.box('white', ship_x(s0), SHY - w, ship_x(s1), SHY + w, deck_z(s0) - 0.1, deck_z(s0) + 1.3)
    K.box('dark', ship_x(s0) - 0.1, SHY - w - 0.1, ship_x(s1) + 0.1, SHY + w + 0.1, deck_z(s0) + 1.3, deck_z(s0) + 1.45)
for side in (-1.0, 1.0):                                                          # dories nested on deck
    x, z = ship_x(0.78), deck_z(0.78)
    for j in range(3):
        K.box('ochre', x - 2.2 + j * 0.05, SHY + side * 1.6 - 0.65, x + 2.2 - j * 0.05, SHY + side * 1.6 + 0.65, z + j * 0.35, z + j * 0.35 + 0.3)


# ------------------------------------------------------------------ trees in the gardens, and people
for j, (x, y, h, rr) in enumerate(((-26.0, 27.0, 9.5, 2.8), (-14.5, 26.0, 10.0, 3.0), (-5.0, 25.5, 9.0, 2.6), (9.5, 25.0, 9.5, 2.8),
                                   (-36.0, 9.0, 8.5, 2.6), (31.0, 12.0, 9.0, 2.8), (29.5, 22.0, 9.5, 2.8), (16.0, 6.5, 7.0, 2.0))):
    if PL.r(x, y) + rr < PL.reach - 0.6:
        c = PL.p(x, y, hill(x, y))
        tree(f'tree{j}', c.x, c.y, h=h * S, r=rr * S, mat=('lbLeaf', 'lbLeaf2')[j % 2], z=c.z)

SPOTS = [(-30.0, -10.0), (-18.0, -9.5), (-6.0, -10.5), (8.0, -9.0), (21.0, -10.0), (1.5, -1.0), (1.5, 11.0), (-15.0, 7.5), (12.0, 7.0),
         (-26.0, 6.5), (24.0, 8.5)]
SPOTS = [(x, y, hill(x, y)) for x, y in SPOTS] + [(-12.0, -24.0, 1.45), (-10.5, -16.0, 1.45), (2.0, -22.5, 1.45), (9.0, -20.0, 1.45),
                                                   (-27.0, -18.0, 1.45), (-10.0, -30.0, deck_z(0.3)), (12.0, -29.5, deck_z(0.8))]
K.people(SPOTS, PL.people_scale(), seed=1921)
K.build({'trim': M['lbTrim'], 'glass': M['lbGlass'], 'door': M['lbDoor'], 'dark': M['lbDark'], 'roof': M['lbRoof'],
         'roof2': M['lbRoof2'], 'barn': M['lbBarn'], 'ochre': M['lbOchre'], 'deck': M['lbDeck'], 'pile': M['lbPile'], 'stone': M['lbStone'],
         **{k: M[f'lb{k}'] for k in COLOURS}})

# turned so the harbour and the houses climbing the hill face the camera
R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('lunenburg')
