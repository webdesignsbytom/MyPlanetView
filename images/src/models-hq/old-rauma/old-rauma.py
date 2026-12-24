# Old Rauma (Vanha Rauma), Finland, in the high-quality look (hq.py, parts.py), laid out in metres: a
# corner of the largest wooden old town in the Nordic countries. Low one-storey wooden houses along two
# cobbled streets meeting at a corner, in pastel yellow, green, blue, cream, lilac and ochre weatherboard
# on grey stone plinths, with white corner boards, eaves friezes and tall six-paned windows under little
# pediments, standing-seam metal roofs and white chimneys; the tall board gates between them with their
# own little roofs, into grassy courtyards; flagstone pavements along the house fronts; front gardens
# with picket fences, a storehouse and a well across the street. Behind, the medieval Church of the Holy
# Cross: grey fieldstone walls with buttresses and pointed windows under its steep dark roof, its gable
# lined with white pointed blind niches, and its tower of stone with a white belfry and a tall spire.
# A few birches and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P old-rauma.py -- old-rauma-1024.png 1024 old-rauma.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.044, origin=(-7.0, 5.0))
S = PL.S

PASTELS = {'yellow': '#e8c76a', 'green': '#9cc48e', 'blue': '#94b8d8', 'cream': '#f0dcae', 'lilac': '#a99fd0', 'ochre': '#d9a85a',
           'sage': '#b7c7a4'}
for k, c in PASTELS.items():
    M[f'ra{k}'] = banded(material(f'ra{k}', c, 0.7, vary=c, vary_scale=30, bump=0.12, bump_scale=200), 'Z', 1.0 / (0.18 * S), strength=0.2)
M['raBrown'] = material('raBrown', '#7a5c40', 0.75, vary='#6e5339', vary_scale=30)
M['raGateGreen'] = material('raGateGreen', '#4f7356', 0.7)
M['raTrim'] = material('raTrim', '#f4f1ea', 0.6)
M['raPlaster'] = material('raPlaster', '#f1eee6', 0.8, vary='#e6e2d8', vary_scale=40)
M['raGlass'] = material('raGlass', '#34414e', 0.3, vary='#3e4b59', vary_scale=8)
M['raDoor'] = material('raDoor', '#3c5a48', 0.6)
M['raDark'] = material('raDark', '#2b2a28', 0.8)
M['raPlinth'] = material('raPlinth', '#86827a', 0.85, vary='#79756d', vary_scale=40, bump=0.4, bump_scale=300)
M['raRubble'] = material('raRubble', '#8f8b84', 0.9, vary='#7b7770', vary_scale=90, bump=0.55, bump_scale=420)
M['raShingle'] = material('raShingle', '#3d3a37', 0.8, vary='#35322f', vary_scale=20, bump=0.25, bump_scale=300)
M['raSpire'] = material('raSpire', '#34383d', 0.6)
for k, c, axis in (('rx1', '#4d5258', 'X'), ('rx2', '#5d6b62', 'X'), ('ry1', '#4a4038', 'Y'), ('ry2', '#4d5258', 'Y')):
    M[f'ra{k}'] = banded(material(f'ra{k}', c, 0.55, vary=c, vary_scale=20), axis, 1.0 / (0.55 * S), strength=0.25)
M['raCobble'] = material('raCobble', '#9a9284', 0.9, vary='#6f695f', vary_scale=420, bump=0.9, bump_scale=420)
M['raFlag'] = material('raFlag', '#a29d93', 0.85, vary='#948f85', vary_scale=60, bump=0.25, bump_scale=200)
M['raLawn'] = material('raLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['raBush'] = material('raBush', '#557f3d', 0.85, vary='#648f46', vary_scale=16, bump=0.4, bump_scale=120)
M['raLeaf'] = material('raLeaf', '#6a9a45', 0.85, vary='#7aa84f', vary_scale=16, bump=0.45, bump_scale=120)
M['raLeaf2'] = material('raLeaf2', '#5b8c3e', 0.85, vary='#6b9a48', vary_scale=16, bump=0.45, bump_scale=120)
M['raLamp'] = material('raLamp', '#f3e2b0', 0.3)

WEST_ST = (-10.0, -4.0)        # Kuninkaankatu, across the tile
NORTH_ST = (4.0, 10.0)         # the side street running north from it
FRONT_W, FRONT_N = -3.0, 11.0  # the house fronts on each street, behind their flagstone pavements


# ------------------------------------------------------------------ the ground
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if WEST_ST[0] < Y < WEST_ST[1] or (NORTH_ST[0] < X < NORTH_ST[1] and Y >= WEST_ST[1]):
        return 1
    if (WEST_ST[1] <= Y < FRONT_W and X < NORTH_ST[0]) or (NORTH_ST[1] <= X < FRONT_N and Y >= WEST_ST[1]) or (WEST_ST[0] - 1.0 < Y <= WEST_ST[0]):
        return 2
    return 0


land = ground_tile(lambda x, y: 0.0, [M['raLawn'], M['raCobble'], M['raFlag']], pick, rings=340, segs=1000, side=0)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def roof_x(roof, wall, x0, x1, ya, yb, eave, rise, over=0.45):
    """A gabled roof with its ridge along x: a slab over the eaves, the gables boarded in the wall's colour."""
    mid, top = (ya + yb) / 2, eave + rise
    K.prism_x(roof, x0 - over, x1 + over, [(ya - 0.55, eave - 0.2), (mid, top), (yb + 0.55, eave - 0.2), (yb + 0.55, eave - 0.45), (mid, top - 0.3), (ya - 0.55, eave - 0.45)])
    K.prism_x(wall, x0, x1, [(ya, eave), (yb, eave), (mid, top - 0.4)])


def roof_y(roof, wall, y0, y1, xa, xb, eave, rise, over=0.45):
    """The same with its ridge along y."""
    mid, top = (xa + xb) / 2, eave + rise
    K.prism_y(roof, y0 - over, y1 + over, [(xa - 0.55, eave - 0.2), (mid, top), (xb + 0.55, eave - 0.2), (xb + 0.55, eave - 0.45), (mid, top - 0.3), (xa - 0.55, eave - 0.45)])
    K.prism_y(wall, y0, y1, [(xa, eave), (xb, eave), (mid, top - 0.4)])


def window(x, y, z, nx, ny, w=1.0, h=1.55):
    K.window(x, y, z, w, h, nx, ny, frame='trim', glass='glass', hood='pediment', depth=0.25)


# ------------------------------------------------------------------ the wooden houses
EAVE = 4.9


def house(x0, y0, x1, y1, front, wall, roof, door=None):
    """A one-storey Rauma house on its stone plinth, its long side to the street ('S' or 'W'): white corner
    boards, a frieze under the eaves, tall windows under pediments, a white chimney, gable windows."""
    K.box('plinth', x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, -0.3, 0.7)
    K.box(wall, x0, y0, x1, y1, 0.6, EAVE)
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('trim', outline, EAVE - 0.55, EAVE, 0.1)
    K.band('trim', outline, 0.7, 0.9, 0.06)
    if front == 'S':
        rise = (y1 - y0) * 0.4
        roof_x(roof, wall, x0, x1, y0, y1, EAVE, rise)
        (ax, ay), (bx, by), (nx, ny) = (x0, y0), (x1, y0), (0.0, -1.0)
        ends = (((x0, (y0 + y1) / 2), (-1.0, 0.0)), ((x1, (y0 + y1) / 2), (1.0, 0.0)))
        K.chimney(x0 + (x1 - x0) * 0.62, (y0 + y1) / 2 + 0.4, EAVE + rise - 1.2, 2.2, 0.9, role='plaster', cap='dark')
    else:
        rise = (x1 - x0) * 0.4
        roof_y(roof, wall, y0, y1, x0, x1, EAVE, rise)
        (ax, ay), (bx, by), (nx, ny) = (x0, y1), (x0, y0), (-1.0, 0.0)
        ends = ((((x0 + x1) / 2, y0), (0.0, -1.0)), (((x0 + x1) / 2, y1), (0.0, 1.0)))
        K.chimney((x0 + x1) / 2 + 0.4, y0 + (y1 - y0) * 0.62, EAVE + rise - 1.2, 2.2, 0.9, role='plaster', cap='dark')
    length = math.hypot(bx - ax, by - ay)
    n = max(2, int(length / 1.9))
    for k in range(n):
        t = (k + 0.5) / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        if door is not None and k == door:
            K.opening('trim', px, py, 0.7, 1.5, 2.75, nx, ny, 'rect', 0.25)
            K.opening('door', px, py, 0.75, 1.1, 2.4, nx, ny, 'rect', 0.32)
            ox, oy = px + nx * 0.8, py + ny * 0.8                                      # the stone step
            K.box('plinth', min(px, ox) - 0.9 * abs(ny), min(py, oy) - 0.9 * abs(nx), max(px, ox) + 0.9 * abs(ny), max(py, oy) + 0.9 * abs(nx), -0.2, 0.7)
            continue
        window(px, py, 1.7, nx, ny)
    for u in (0.0, length):                                                        # corner boards
        px, py = ax + (bx - ax) * u / length, ay + (by - ay) * u / length
        K.relief('trim', px, py, nx, ny, -0.05, 0.1, [(-0.2, 0.9), (0.2, 0.9), (0.2, EAVE - 0.5), (-0.2, EAVE - 0.5)])
    for (ex, ey), (enx, eny) in ends:                                              # the gable ends
        for u in (-1.6, 1.6):
            window(ex - eny * u, ey + enx * u, 1.7, enx, eny)
        K.window(ex, ey, EAVE + 0.5, 0.7, 1.0, enx, eny, frame='trim', glass='glass', depth=0.25)


def gate(cx, cy, along_x, width, role):
    """A tall board gate between houses: its posts, two leaves framed in white, a little roof on top."""
    h = 3.0
    if along_x:
        x0, x1 = cx - width / 2, cx + width / 2
        for x in (x0, x1):
            K.box(role, x - 0.2, cy - 0.2, x + 0.2, cy + 0.2, -0.2, h + 0.2)
        K.box(role, x0 + 0.2, cy - 0.08, x1 - 0.2, cy + 0.08, 0.15, h)
        for x in (x0 + 0.2, cx, x1 - 0.2):
            K.relief('trim', x, cy, 0.0, -1.0, -0.08, 0.14, [(-0.08, 0.15), (0.08, 0.15), (0.08, h), (-0.08, h)])
        for z in (0.15, h - 0.16, 1.5):
            K.relief('trim', cx, cy, 0.0, -1.0, -0.08, 0.14, [(-width / 2 + 0.2, z), (width / 2 - 0.2, z), (width / 2 - 0.2, z + 0.16), (-width / 2 + 0.2, z + 0.16)])
        K.prism_x('roofG', x0 - 0.35, x1 + 0.35, [(cy - 0.55, h + 0.15), (cy, h + 0.75), (cy + 0.55, h + 0.15)])
    else:
        y0, y1 = cy - width / 2, cy + width / 2
        for y in (y0, y1):
            K.box(role, cx - 0.2, y - 0.2, cx + 0.2, y + 0.2, -0.2, h + 0.2)
        K.box(role, cx - 0.08, y0 + 0.2, cx + 0.08, y1 - 0.2, 0.15, h)
        for y in (y0 + 0.2, cy, y1 - 0.2):
            K.relief('trim', cx, y, -1.0, 0.0, -0.08, 0.14, [(-0.08, 0.15), (0.08, 0.15), (0.08, h), (-0.08, h)])
        for z in (0.15, h - 0.16, 1.5):
            K.relief('trim', cx, cy, -1.0, 0.0, -0.08, 0.14, [(-width / 2 + 0.2, z), (width / 2 - 0.2, z), (width / 2 - 0.2, z + 0.16), (-width / 2 + 0.2, z + 0.16)])
        K.prism_y('roofG', y0 - 0.35, y1 + 0.35, [(cx - 0.55, h + 0.15), (cx, h + 0.75), (cx + 0.55, h + 0.15)])


DEPTH = 8.0
house(-31.0, FRONT_W, -20.0, FRONT_W + DEPTH, 'S', 'yellow', 'rx1')
gate(-18.5, FRONT_W, True, 3.0, 'gateGreen')
house(-17.0, FRONT_W, -7.0, FRONT_W + DEPTH, 'S', 'green', 'rx2')
gate(-6.0, FRONT_W, True, 2.0, 'brown')
house(-5.0, FRONT_W, 3.0, FRONT_W + DEPTH, 'S', 'blue', 'rx1', door=2)
house(FRONT_N, -3.0, FRONT_N + DEPTH, 8.0, 'W', 'cream', 'ry1', door=2)
gate(FRONT_N, 9.5, False, 3.0, 'brown')
house(FRONT_N, 11.0, FRONT_N + DEPTH, 21.0, 'W', 'lilac', 'ry2')
for x, y in ((-31.0, FRONT_W + DEPTH), (-7.0, FRONT_W + DEPTH)):                    # courtyard fences behind
    K.box('brown', x - 0.1, y, x + 0.1, y + 4.0, -0.2, 2.0)

# ------------------------------------------------------------------ across the street: gardens, a storehouse, a well
FENCE_Y = WEST_ST[0] - 1.2
for x0, x1 in ((-30.0, -22.0), (-19.0, -1.0), (2.0, 18.0)):
    for z in (0.35, 0.95):
        K.box('trim', x0, FENCE_Y - 0.05, x1, FENCE_Y + 0.05, z, z + 0.1)
    for j in range(int((x1 - x0) / 0.35) + 1):
        x = x0 + j * 0.35
        if PL.r(x, FENCE_Y) < PL.reach - 2.0:
            K.box('trim', x - 0.05, FENCE_Y - 0.02, x + 0.05, FENCE_Y + 0.12, 0.0, 1.2)
K.box('plinth', -15.1, -21.1, -8.9, -15.9, -0.3, 0.6)                                # the storehouse (aitta)
K.box('ochre', -15.0, -21.0, -9.0, -16.0, 0.5, 3.4)
roof_y('ry2', 'ochre', -21.0, -16.0, -15.0, -9.0, 3.4, 2.4)
K.opening('trim', -12.0, -16.0, 0.6, 1.3, 2.2, 0.0, 1.0, 'rect', 0.25)
K.opening('door', -12.0, -16.0, 0.65, 1.0, 2.0, 0.0, 1.0, 'rect', 0.32)
K.relief('trim', -15.0, -18.5, -1.0, 0.0, -0.05, 0.1, [(-2.5, 3.2), (2.5, 3.2), (2.5, 3.4), (-2.5, 3.4)])
window(-15.0, -18.5, 1.3, -1.0, 0.0, 0.8, 1.1)
K.box('plinth', 5.0, -19.0, 6.6, -17.4, 0.0, 0.8)                                    # the well, with its roof
for x in (5.1, 6.5):
    K.box('brown', x - 0.06, -18.26, x + 0.06, -18.14, 0.8, 2.2)
K.prism_x('roofG', 4.6, 7.0, [(-19.3, 2.1), (-18.2, 2.7), (-17.1, 2.1)])
for x, y, r in ((-28.0, -15.0, 1.3), (-25.0, -18.0, 1.0), (-4.0, -14.5, 1.1), (12.0, -15.0, 1.2), (12.5, -18.5, 1.0), (-20.5, -14.0, 0.9)):
    K.blob('bush', x, y, r * 0.6, r, 0.75)

# ------------------------------------------------------------------ the Church of the Holy Cross behind
NX0, NY0, NX1, NY1 = -26.0, 11.0, -14.0, 25.0
NWALL, NRISE = 9.0, 10.4
K.box('rubble', NX0, NY0, NX1, NY1, -0.4, NWALL)
K.band('plinth', [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)], -0.4, 0.5, 0.12)
roof_y('shingle', 'rubble', NY0, NY1, NX0, NX1, NWALL, NRISE, over=0.35)
CX = (NX0 + NX1) / 2
for z0, h in ((NWALL + 0.6, 4.0), (NWALL + 5.2, 2.8), (NWALL + 8.4, 1.6)):           # the gable's white pointed blind niches
    half = (NX1 - NX0) / 2 * (NWALL + NRISE - (z0 + h)) / NRISE
    n = max(1, int((2 * half - 0.4) / 1.35))
    for j in range(n):
        u = (j - (n - 1) / 2) * 1.35
        K.opening('plaster', CX + u, NY0, z0, 0.85, h, 0.0, -1.0, 'pointed', 0.2)
K.opening('plaster', CX, NY0, NWALL - 3.4, 1.4, 1.4, 0.0, -1.0, 'round', 0.2)
K.opening('dark', CX, NY0, NWALL - 3.2, 1.0, 1.0, 0.0, -1.0, 'round', 0.28)
K.portal(CX, NY0, 0.0, 1.8, 3.4, 0.0, -1.0, orders=2, shape='pointed', frame='plinth', inner='plaster', door='door')
for y in (14.0, 18.0, 22.0):
    K.gothic_window(NX0, y, 2.6, 1.5, 4.6, -1.0, 0.0, lights=2, frame='plaster', glass='glass')
for y in (12.2, 16.0, 20.0, 24.0):
    K.buttress(NX0, y, -1.0, 0.0, 1.2, 1.5, 6.5, steps=2, role='rubble')
for x in (NX0 + 0.8, NX1 - 0.8):
    K.buttress(x, NY0, 0.0, -1.0, 1.2, 1.5, 6.5, steps=2, role='rubble')

TX0, TY0, TX1, TY1 = -23.0, 25.0, -17.0, 31.0                                         # the tower: stone, a white belfry, a spire
TXC, TYC = (TX0 + TX1) / 2, (TY0 + TY1) / 2
K.box('rubble', TX0, TY0, TX1, TY1, -0.4, 15.0)
K.band('plaster', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], 14.7, 15.2, 0.15)
K.box('plaster', TX0 + 0.3, TY0 + 0.3, TX1 - 0.3, TY1 - 0.3, 15.0, 21.0)
K.band('trim', [(TX0 + 0.3, TY0 + 0.3), (TX1 - 0.3, TY0 + 0.3), (TX1 - 0.3, TY1 - 0.3), (TX0 + 0.3, TY1 - 0.3)], 20.5, 21.0, 0.25)
for fx, fy, nx, ny in ((TXC, TY0 + 0.3, 0.0, -1.0), (TX0 + 0.3, TYC, -1.0, 0.0), (TX1 - 0.3, TYC, 1.0, 0.0), (TXC, TY1 - 0.3, 0.0, 1.0)):
    K.opening('trim', fx, fy, 16.2, 1.8, 3.3, nx, ny, 'round', 0.25)
    K.opening('dark', fx, fy, 16.4, 1.3, 2.9, nx, ny, 'round', 0.32)
    K.opening('dark', fx, fy, 11.0, 0.6, 1.6, nx, ny, 'pointed', 0.3)
K.spire(TXC, TYC, 21.0, 2.8, 15.0, M['raSpire'], sides=8, finial='ball', finial_mat=M['gold'], name='crossSpire')

# ------------------------------------------------------------------ birches, lamps and people
for j, (x, y, h, rr) in enumerate(((-33.0, 14.0, 9.0, 2.6), (-30.0, 24.0, 10.0, 2.8), (-9.0, 13.0, 8.5, 2.4), (1.0, 18.0, 8.0, 2.3),
                                   (21.0, 2.0, 8.0, 2.4))):
    if PL.r(x, y) + rr < PL.reach - 0.6:
        tree(f'birch{j}', *PL.xy(x, y), h=h * S, r=rr * S, mat=('raLeaf', 'raLeaf2')[j % 2])
for x, y in ((-12.0, -3.6), (10.6, 15.5)):
    K.lamp(x, y, 3.8, role='dark')
SPOTS = [(-24.0, -7.0), (-14.0, -6.0), (-2.0, -8.0), (6.0, -6.5), (7.0, 4.0), (8.0, 16.0), (-8.0, -11.0), (18.0, -7.5)]
K.people(SPOTS, PL.people_scale(), seed=1442)
K.build({'trim': M['raTrim'], 'plaster': M['raPlaster'], 'glass': M['raGlass'], 'door': M['raDoor'], 'dark': M['raDark'],
         'plinth': M['raPlinth'], 'rubble': M['raRubble'], 'shingle': M['raShingle'], 'roofG': M['raShingle'], 'brown': M['raBrown'],
         'gateGreen': M['raGateGreen'], 'bush': M['raBush'], 'lampGlass': M['raLamp'],
         'rx1': M['rarx1'], 'rx2': M['rarx2'], 'ry1': M['rary1'], 'ry2': M['rary2'], **{k: M[f'ra{k}'] for k in PASTELS}})

# turned a little so both streets' house fronts face the camera
R = Matrix.Rotation(math.radians(3.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('old-rauma')
