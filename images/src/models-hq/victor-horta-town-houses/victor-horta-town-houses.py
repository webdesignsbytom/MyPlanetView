# The Major Town Houses of the Architect Victor Horta (Brussels) in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: Horta's four town houses side by side along one street, one ordinary
# Brussels neighbour among them. The Hotel Solvay on the corner, wide and symmetrical in pale stone banded in warm stone,
# its two curved bay windows rising through two floors on carved corbels, glazed between slender iron
# mullions, balconies on their roofs, the carriage arch between them; the Hotel Tassel, narrow, its one
# curved bay over the door and a loggia above it; Horta's own house and studio, the house with its iron
# balcony across the front, its iron-and-glass oriel and its top balcony, the studio beside it with its
# wide arched door and big windows; the Hotel van Eetvelde with its iron frame showing in the front, the
# windows set between; the iron everywhere in Horta's whiplash curves. Slate mansards with dormers over
# deep cornices; in front the pavement with its lamps, the avenue with its tram lines, a tram and a
# parked car, the far pavement, the avenue ending at both corners in hedges and clumps of trees;
# gardens with trees behind; people.
# Liberties: the four houses stand in four different streets in life, drawn side by side; the facades
# simplified to their main lines.
# Run: blender -b --factory-startup -P victor-horta-town-houses.py -- out-1024.png 1024 out.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import hq

setup(base=False)
rng = random.Random(1893)
PL = Plan(0.055, origin=(0.0, 9.0))
S = PL.S
DEEP = 14.0                                     # the houses' depth behind the street front (y = 0)

M['vhStone'] = material('vhStone', '#ece4d2', 0.85, vary='#e2d9c5', vary_scale=20, bump=0.12, bump_scale=200)
M['vhWarm'] = material('vhWarm', '#cba57a', 0.85, vary='#c09a6f', vary_scale=20, bump=0.12, bump_scale=200)
M['vhBlue'] = material('vhBlue', '#737b84', 0.8, vary='#6a727b', vary_scale=20, bump=0.2, bump_scale=200)
M['vhStucco'] = material('vhStucco', '#d9d1c1', 0.85, vary='#cfc7b6', vary_scale=20)
M['vhOchre'] = material('vhOchre', '#dcc496', 0.85, vary='#d1b98b', vary_scale=20, bump=0.12, bump_scale=200)
M['vhIron'] = material('vhIron', '#3f5648', 0.45, vary='#465e4f', vary_scale=30, metallic=0.4)
M['vhGlass'] = material('vhGlass', '#3c4955', 0.15)
M['vhSlate'] = material('vhSlate', '#5d636b', 0.6, vary='#565b63', vary_scale=40)
M['vhDoor'] = material('vhDoor', '#5a3f2a', 0.6, vary='#4f3724', vary_scale=20)
M['vhTrim'] = material('vhTrim', '#f1ede4', 0.8)
M['vhAsphalt'] = material('vhAsphalt', '#6f6c68', 0.95, vary='#676460', vary_scale=15, bump=0.2, bump_scale=300)
M['vhPave'] = material('vhPave', '#cec7b9', 0.9, vary='#c4bdaf', vary_scale=12, bump=0.15, bump_scale=300)
M['vhKerb'] = material('vhKerb', '#a59d91', 0.9)
M['vhRail'] = material('vhRail', '#a8a49d', 0.4, metallic=0.6)
M['vhTram'] = material('vhTram', '#e9e7e0', 0.5)
M['vhTramBand'] = material('vhTramBand', '#3b4a5a', 0.5)
M['vhCarGreen'] = material('vhCarGreen', '#4d6b4f', 0.35, metallic=0.3)
M['vhTyre'] = material('vhTyre', '#34322f', 0.9)
M['vhHedge'] = material('vhHedge', '#4f7d3a', 0.9, vary='#5a8842', vary_scale=40, bump=0.5, bump_scale=150)
M['vhLampGlass'] = material('vhLampGlass', '#f3ecd2', 0.3)

land = Land(base=lambda x, y: 0.0, grass=('#6f9a43', '#79a34a'), earth='#7a5f42')
land.pick = lambda z, nzv, x, y: 0
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ the pieces of a front (all on the street front, y = 0, facing -y)
def win(x, z, w, h, shape='rect', frame='stone', hood=None, sill=True):
    K.window(x, 0.0, z, w, h, 0.0, -1.0, shape, frame=frame, glass='glass', sill=sill, hood=hood, bars=True)


def strip(role, x0, x1, z0, z1, d):
    """A flat band on the front from x0 to x1, standing d metres out."""
    hw = (x1 - x0) / 2
    K.relief(role, (x0 + x1) / 2, 0.0, 0.0, -1.0, -0.1, d, [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)])


def cornice(role, x0, x1, H, out=0.8):
    strip(role, x0, x1, H - 1.0, H - 0.6, out * 0.35)
    strip(role, x0, x1, H - 0.6, H - 0.25, out * 0.7)
    strip(role, x0, x1, H - 0.25, H, out)


def block(role, x0, x1, H, dormers, rise=4.2):
    """A town house's body to its cornice, its slate mansard and dormers."""
    K.box(role, x0, 0.0, x1, DEEP, -0.3, H)
    K.prism_x('slate', x0, x1, [(-0.35, H - 0.05), (2.4, H + rise), (DEEP - 2.4, H + rise), (DEEP + 0.35, H - 0.05)])
    for k in range(dormers):
        K.dormer(x0 + (k + 0.5) * (x1 - x0) / dormers, 1.5, H + 0.9, 1.3, 1.9, 0.0, -1.0, wall=role, roof='slate', glass='glass', out=1.2)


def whiplash(name, x0, x1, y, z, h=1.0, panels=None):
    """An iron railing in Horta's manner from x0 to x1 at y: its rails and posts, a whiplash curve
    swinging through each panel."""
    tube(name + 'Top', M['vhIron'], [PL.p(x0, y, z + h), PL.p(x1, y, z + h)], 0.045 * S)
    tube(name + 'Foot', M['vhIron'], [PL.p(x0, y, z + 0.1), PL.p(x1, y, z + 0.1)], 0.035 * S)
    n = panels or max(1, round((x1 - x0) / 1.4))
    for k in range(n + 1):
        px = x0 + (x1 - x0) * k / n
        K.box('iron', px - 0.04, y - 0.04, px + 0.04, y + 0.04, z, z + h)
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        sgn = 1 if k % 2 else -1
        pts = [PL.p(a + (b - a) * (0.08 + 0.84 * t), y, z + 0.1 + (h - 0.2) * (0.5 + sgn * 0.42 * math.sin(math.pi * (2 * t - 0.5)) * (0.55 + 0.45 * t)))
               for t in [j / 12 for j in range(13)]]
        tube(f'{name}Lash{k}', M['vhIron'], pts, 0.03 * S)


def balcony(name, x0, x1, z, depth=1.1, slab='stone'):
    """A balcony on the front: its slab on curved iron brackets, its whiplash railing."""
    K.box(slab, x0, -depth, x1, 0.1, z - 0.25, z)
    for x in (x0 + 0.3, x1 - 0.3):
        K.side_prism('iron', x, 0.0, 0.0, -1.0, 0.1, [(-0.05, z - 1.1), (0.12, z - 1.1), (0.35, z - 0.7), (depth * 0.85, z - 0.25), (-0.05, z - 0.25)])
    whiplash(name, x0 + 0.05, x1 - 0.05, -depth + 0.06, z, 1.0)


def bay(name, xc, z0, z1, w, dp, mid=None, band='stone', mullions=7, rail=True):
    """A curved bay window standing out dp metres, w wide, from z0 to z1: its corbel, the glazing between
    slender iron mullions, its stone sill, middle and top bands, the railing on its roof."""
    def outline(r):
        arc = [(xc + (w / 2 + r) * math.cos(math.pi * k / 16), -(dp + r) * math.sin(math.pi * k / 16)) for k in range(17)]
        return arc + [(xc - w / 2 - r, 0.25), (xc + w / 2 + r, 0.25)]
    for k, r in enumerate((0.0, -0.22, -0.45)):
        K.solid(band, outline(r), z0 - 0.4 * (k + 1), z0 - 0.4 * k + 0.02)
    K.solid('glass', outline(-0.06), z0, z1)
    K.solid(band, outline(0.05), z0, z0 + 0.9)
    if mid:
        K.solid(band, outline(0.05), mid, mid + 0.7)
    K.solid(band, outline(0.12), z1 - 0.2, z1 + 0.15)
    spans = [(z0 + 0.9, mid), (mid + 0.7, z1 - 0.2)] if mid else [(z0 + 0.9, z1 - 0.2)]
    for k in range(mullions):
        a = math.pi * k / (mullions - 1)
        px, py = xc + (w / 2) * math.cos(a), -dp * math.sin(a)
        for za, zb in spans:
            K.turned_box('iron', px, py, 0.16, 0.16, za - 0.02, zb + 0.02, a + math.pi / 2)
    for za, zb in spans:
        K.solid('iron', outline(-0.02), za + (zb - za) * 0.72, za + (zb - za) * 0.72 + 0.1)
    if rail:
        top = z1 + 0.15
        arc = [PL.p(xc + (w / 2 - 0.1) * math.cos(math.pi * k / 16), -(dp - 0.1) * math.sin(math.pi * k / 16), top + 1.0) for k in range(17)]
        tube(name + 'Rail', M['vhIron'], arc, 0.045 * S)
        for k in range(0, 17, 2):
            a = math.pi * k / 16
            px, py = xc + (w / 2 - 0.1) * math.cos(a), -(dp - 0.1) * math.sin(a)
            K.box('iron', px - 0.04, py - 0.04, px + 0.04, py + 0.04, top, top + 1.0)


# ------------------------------------------------------------------ the Hotel Solvay
SOL = (-22.2, -7.2, 16.5)
x0, x1, H = SOL
xc = (x0 + x1) / 2
block('stone', x0, x1, H, 4)
strip('warm', x0, x1, -0.3, 1.0, 0.15)
for z0, z1 in ((3.9, 4.25), (11.3, 11.6)):
    strip('warm', x0, x1, z0, z1, 0.12)
for x in (x0 + 0.35, x1 - 0.35):
    strip('warm', x - 0.35, x + 0.35, 1.0, H - 1.0, 0.18)
cornice('stone', x0, x1, H, 0.9)
K.opening('warm', xc, 0.0, -0.1, 3.8, 3.8, 0.0, -1.0, 'round', 0.3)              # the carriage arch
K.opening('iron', xc, 0.0, 0.0, 3.0, 3.4, 0.0, -1.0, 'round', 0.38)
K.opening('glass', xc, 0.0, 2.0, 2.6, 1.2, 0.0, -1.0, 'round', 0.44)
K.opening('door', xc, 0.0, 0.0, 2.6, 2.0, 0.0, -1.0, 'rect', 0.44)
for x in (xc - 5.4, xc + 5.4):
    win(x, 0.8, 1.6, 2.0, 'rect', 'warm')
for s in (-1, 1):
    bay(f'solBay{s}', xc + s * 4.2, 4.4, 11.4, 4.0, 1.1, mid=7.7)
balcony('solBalc', xc - 1.6, xc + 1.6, 4.6, 0.9)
win(xc, 4.8, 1.6, 2.9, 'round', 'warm', sill=False)
win(xc, 8.4, 1.5, 2.4, 'rect', 'warm')
for x in (xc - 4.2, xc, xc + 4.2):
    win(x, 12.3, 1.6, 2.2, 'round', 'warm')


def side_strip(role, x, z0, z1, d, ext=0.0):
    """A flat band along the corner house's side wall, d metres out, run on ext metres past its front."""
    K.relief(role, x, DEEP / 2, -1.0, 0.0, -0.1, d, [(-DEEP / 2, z0), (DEEP / 2 + ext, z0), (DEEP / 2 + ext, z1), (-DEEP / 2, z1)])


side_strip('warm', x0, -0.3, 1.0, 0.15, 0.15)                                         # the Solvay's side to the corner
for z0, z1 in ((3.9, 4.25), (11.3, 11.6)):
    side_strip('warm', x0, z0, z1, 0.12, 0.12)
for z0, z1, d in ((H - 1.0, H - 0.6, 0.315), (H - 0.6, H - 0.25, 0.63), (H - 0.25, H, 0.9)):
    side_strip('stone', x0, z0, z1, d, d)
K.relief('warm', x0, 0.35, -1.0, 0.0, -0.1, 0.18, [(-0.35, 1.0), (0.53, 1.0), (0.53, H - 1.0), (-0.35, H - 1.0)])
for z, h, shape in ((1.0, 2.0, 'rect'), (4.8, 2.6, 'round'), (8.4, 2.4, 'rect'), (12.3, 2.2, 'round')):
    for y in (3.5, 7.0, 10.5):
        K.window(x0, y, z, 1.4, h, -1.0, 0.0, shape, frame='warm', glass='glass')

# ------------------------------------------------------------------ the Hotel Tassel
TAS = (-7.2, 0.0, 15.0)
x0, x1, H = TAS
xc = (x0 + x1) / 2
block('stone', x0, x1, H, 2)
strip('blue', x0, x1, -0.3, 0.9, 0.15)
for z0, z1 in ((3.9, 4.2), (11.0, 11.3)):
    strip('warm', x0, x1, z0, z1, 0.12)
cornice('stone', x0, x1, H, 0.8)
win(x0 + 1.3, 1.2, 1.3, 2.2, 'rect', 'warm')
K.opening('warm', x1 - 1.2, 0.0, -0.1, 1.7, 3.3, 0.0, -1.0, 'round', 0.25)
K.opening('door', x1 - 1.2, 0.0, 0.0, 1.2, 2.9, 0.0, -1.0, 'round', 0.32)
K.opening('glass', xc - 0.3, 0.0, 1.0, 1.4, 2.0, 0.0, -1.0, 'rect', 0.3)
bay('tasBay', xc, 4.5, 10.9, 3.8, 0.9, mid=7.6)
for x in (x0 + 0.85, x1 - 0.85):
    for z in (4.9, 8.4):
        win(x, z, 0.7, 2.2, 'rect', 'warm', sill=False)
K.opening('glass', xc, 0.0, 11.5, 4.2, 2.4, 0.0, -1.0, 'rect', 0.3)                  # the loggia
for x in (xc - 1.0, xc + 1.0):
    K.box('stone', x - 0.14, -0.3, x + 0.14, -0.02, 11.4, 13.9)

# ------------------------------------------------------------------ Horta's house and studio
HH = (0.0, 6.2, 14.5)
x0, x1, H = HH
xc = (x0 + x1) / 2
block('stone', x0, x1, H, 1)
strip('blue', x0, x1, -0.3, 0.9, 0.15)
cornice('stone', x0, x1, H, 0.7)
K.opening('stone', x0 + 1.2, 0.0, -0.1, 1.9, 3.4, 0.0, -1.0, 'round', 0.25)
K.opening('door', x0 + 1.2, 0.0, 0.0, 1.3, 3.0, 0.0, -1.0, 'round', 0.32)
win(x1 - 1.9, 1.0, 2.0, 2.5, 'round', 'stone')
balcony('hhBalc1', x0 + 0.3, x1 - 0.3, 4.4, 1.2)
for x in (x0 + 1.6, x1 - 1.6):
    win(x, 4.5, 1.3, 2.5, 'round', 'stone', sill=False)
bay('hhBay', xc, 8.6, 11.2, 3.6, 0.8, band='iron', mullions=9, rail=False)
balcony('hhBalc3', x0 + 0.6, x1 - 0.6, 11.7, 0.8)
for x in (x0 + 1.7, x1 - 1.7):
    win(x, 11.8, 1.1, 1.4, 'round', 'stone', sill=False)

ST = (6.2, 12.4, 14.0)
x0, x1, H = ST
xc = (x0 + x1) / 2
block('stone', x0, x1, H, 2)
strip('blue', x0, x1, -0.3, 0.9, 0.15)
strip('stone', x0, x1, 3.9, 4.2, 0.12)
cornice('stone', x0, x1, H, 0.7)
K.opening('stone', xc, 0.0, -0.1, 3.2, 4.0, 0.0, -1.0, 'round', 0.25)
K.opening('door', xc, 0.0, 0.0, 2.5, 3.6, 0.0, -1.0, 'round', 0.32)
for x in (xc - 1.5, xc, xc + 1.5):
    win(x, 4.6, 1.1, 3.0, 'round', 'stone')
whiplash('stBalc', xc - 0.8, xc + 0.8, -0.45, 4.4, 1.0, 1)
win(xc, 8.5, 4.2, 2.4, 'rect', 'iron')
for x in (xc - 1.4, xc + 1.4):
    win(x, 11.7, 1.2, 1.1, 'rect', 'stone')

# ------------------------------------------------------------------ the neighbour in grey stucco
N2 = (12.4, 16.6, 15.5)
x0, x1, H = N2
xc = (x0 + x1) / 2
block('stucco', x0, x1, H, 1)
strip('trim', x0, x1, -0.3, 0.9, 0.12)
cornice('trim', x0, x1, H, 0.6)
K.opening('trim', xc - 0.9, 0.0, -0.1, 1.6, 3.1, 0.0, -1.0, 'rect', 0.25)
K.opening('door', xc - 0.9, 0.0, 0.0, 1.1, 2.7, 0.0, -1.0, 'rect', 0.32)
win(xc + 1.1, 0.9, 1.0, 2.2, 'rect', 'trim', 'cornice')
for z in (4.4, 8.0, 11.6):
    for x in (xc - 1.0, xc + 1.0):
        win(x, z, 1.0, 2.3, 'rect', 'trim', 'cornice')

# ------------------------------------------------------------------ the Hotel van Eetvelde: its iron frame showing in the front
VE = (16.6, 22.2, 14.5)
x0, x1, H = VE
xc = (x0 + x1) / 2
block('ochre', x0, x1, H, 2)
strip('blue', x0, x1, -0.3, 0.9, 0.15)
cornice('ochre', x0, x1, H, 0.7)
for x in (x0 + 0.2, xc, x1 - 0.2):
    strip('iron', x - 0.14, x + 0.14, 0.9, H - 1.0, 0.25)
for z in (3.9, 7.7, 11.2):
    strip('iron', x0, x1, z, z + 0.28, 0.25)
for bx in ((x0 + xc) / 2, (xc + x1) / 2):
    win(bx, 8.3, 1.8, 2.4, 'rect', 'iron', sill=False)
    win(bx, 11.75, 1.8, 1.4, 'rect', 'iron', sill=False)
K.opening('iron', (x0 + xc) / 2, 0.0, -0.1, 1.9, 3.0, 0.0, -1.0, 'round', 0.25)
K.opening('door', (x0 + xc) / 2, 0.0, 0.0, 1.3, 2.6, 0.0, -1.0, 'round', 0.32)
win((xc + x1) / 2, 1.1, 1.8, 1.8, 'rect', 'iron', sill=False)
bay('veBay', xc, 4.4, 7.5, 5.0, 0.6, band='iron', mullions=9)

# ------------------------------------------------------------------ the street: pavements, the avenue with its tram lines, the far pavement and hedge
RX = 15.0                                       # the avenue ends at both corners, in hedges and trees
K.clipped('pave', [(SOL[0], -3.6), (VE[1], -3.6), (VE[1], 0.2), (SOL[0], 0.2)], -0.05, 0.15)
K.clipped('kerb', [(SOL[0], -3.8), (VE[1], -3.8), (VE[1], -3.6), (SOL[0], -3.6)], -0.05, 0.15)
K.clipped('asphalt', [(-RX, -12.2), (RX, -12.2), (RX, -3.8), (-RX, -3.8)], -0.05, 0.03)
for ty in (-6.3, -9.7):
    for s in (-0.72, 0.72):
        K.clipped('rail', [(-RX, ty + s - 0.06), (RX, ty + s - 0.06), (RX, ty + s + 0.06), (-RX, ty + s + 0.06)], 0.0, 0.06)
K.clipped('kerb', [(-RX, -12.4), (RX, -12.4), (RX, -12.2), (-RX, -12.2)], -0.05, 0.15)
K.clipped('pave', [(-RX, -15.0), (RX, -15.0), (RX, -12.4), (-RX, -12.4)], -0.05, 0.15)
K.clipped('hedge', [(-RX - 0.6, -15.9), (RX + 0.6, -15.9), (RX + 0.6, -15.1), (-RX - 0.6, -15.1)], 0.0, 0.9)
for hx in (-RX - 0.6, RX):
    K.clipped('hedge', [(hx, -15.1), (hx + 0.6, -15.1), (hx + 0.6, -3.9), (hx, -3.9)], 0.0, 0.9)
for k, (cx, cy) in enumerate(((-18.0, -6.0), (18.0, -6.5))):
    wood(land, (*PL.xy(cx, cy), 2.4 * S), kind='broadleaf', size=0.1, density=1.3, cap=9, seed=31 + k, gaps=0.0)
for x in (-18.0, -6.0, 6.0, 18.0):
    K.lamp(x, -3.0, 4.6, 'iron')
for x in (-11.0, 1.0, 12.0):
    K.lamp(x, -13.0, 4.6, 'iron')

def tram(x0, x1, ty):
    """A tram on the far track: its two cars, the dark band of windows, the pantograph."""
    for a, b in ((x0, (x0 + x1) / 2 - 0.3), ((x0 + x1) / 2 + 0.3, x1)):
        K.box('tram', a, ty - 1.25, b, ty + 1.25, 0.35, 3.3)
        strip_y = ty - 1.25
        K.relief('tramBand', (a + b) / 2, strip_y, 0.0, -1.0, -0.05, 0.04, [(-(b - a) / 2 + 0.1, 1.0), ((b - a) / 2 - 0.1, 1.0), ((b - a) / 2 - 0.1, 1.25),
                                                                           (-(b - a) / 2 + 0.1, 1.25)])
        n = int((b - a) / 1.7)
        for k in range(n):
            K.opening('glass', a + (k + 0.5) * (b - a) / n, strip_y, 1.5, 1.25, 1.25, 0.0, -1.0, 'rect', 0.1)
        K.box('tramBand', a + 1.5, ty - 0.7, b - 1.5, ty + 0.7, 3.25, 3.6)
        K.box('tramBand', a + 0.4, ty - 1.1, b - 0.4, ty + 1.1, 0.1, 0.4)
    px = x0 + (x1 - x0) * 0.3
    bar('panto', M['vhIron'], PL.p(px - 0.7, ty, 3.6), PL.p(px + 0.5, ty, 4.75), 0.07 * S)
    K.box('iron', px + 0.45, ty - 0.55, px + 0.55, ty + 0.55, 4.72, 4.8)


tram(-12.5, 7.5, -9.7)


def car(x, y, role):
    K.box(role, x - 2.1, y - 0.85, x + 2.1, y + 0.85, 0.3, 1.0)
    K.box(role, x - 1.1, y - 0.75, x + 0.9, y + 0.75, 0.95, 1.5)
    K.opening('glass', x - 0.1, y - 0.75, 1.05, 1.8, 0.4, 0.0, -1.0, 'rect', 0.06)
    for wx in (x - 1.4, x + 1.4):
        K.box('tyre', wx - 0.35, y - 0.9, wx + 0.35, y + 0.9, 0.0, 0.55)


car(10.5, -4.75, 'carGreen')

# ------------------------------------------------------------------ the gardens behind, people
wood(land, [PL.xy(x, y) for x, y in ((-30.0, DEEP + 1.5), (30.0, DEEP + 1.5), (30.0, 40.0), (-30.0, 40.0))], kind='broadleaf', size=0.12, density=0.9, cap=60, seed=7,
     gaps=0.2)

PEOPLE = [(-19.5, -1.8), (-13.0, -2.3), (-8.0, -1.5), (-2.5, -2.1), (3.0, -1.6), (9.0, -2.3), (14.5, -1.7), (19.5, -2.0)]
K.people([(x, y, 0.15) for x, y in PEOPLE], PL.people_scale(1.5), seed=1893)
K.build({'stone': M['vhStone'], 'warm': M['vhWarm'], 'blue': M['vhBlue'], 'stucco': M['vhStucco'], 'ochre': M['vhOchre'],
         'iron': M['vhIron'], 'glass': M['vhGlass'], 'slate': M['vhSlate'], 'door': M['vhDoor'], 'trim': M['vhTrim'], 'asphalt': M['vhAsphalt'],
         'pave': M['vhPave'], 'kerb': M['vhKerb'], 'rail': M['vhRail'], 'tram': M['vhTram'], 'tramBand': M['vhTramBand'], 
         'carGreen': M['vhCarGreen'], 'tyre': M['vhTyre'], 'hedge': M['vhHedge'], 'lampGlass': M['vhLampGlass']},
        name='horta')
render('victor-horta-town-houses')
