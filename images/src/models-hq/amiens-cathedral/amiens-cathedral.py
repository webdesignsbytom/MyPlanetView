# Amiens Cathedral in the high-quality look (hq.py), laid out in metres: the largest Gothic cathedral in
# France, pale limestone under grey-blue lead: the west front with its three deep porches under pointed
# gables, the gallery of kings, the great rose and the open bellringers' gallery between the two towers
# of unequal height (the north one taller); the very tall nave with its clerestory, two tiers of flying
# buttresses and pinnacles, the transept with a rose at each end, the choir and the chevet with its
# ring of chapels; the slender lead flèche over the crossing with its gilt bands and cross; the parvis in
# front and the town's brick houses round the rest. The statues of the porches and of the gallery of
# kings are sculpture and are left out, so the gallery's niches stand empty.
# Run: blender -b --factory-startup -P amiens-cathedral.py -- amiens-cathedral-1024.png 1024 amiens-cathedral.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2207)
M['amStone'] = material('amStone', '#ece1c8', 0.7, vary='#dccfb1', vary_scale=22, bump=0.25, bump_scale=260)
M['amShade'] = material('amShade', '#d9cbab', 0.75, vary='#c8b996', vary_scale=22, bump=0.25, bump_scale=260)
M['amDark'] = material('amDark', '#25262e', 0.6)
M['amLead'] = banded(material('amLead', '#5f6b7a', 0.5, vary='#525d6b', vary_scale=14, bump=0.12, bump_scale=200, metallic=0.25), 'Z', 140.0, 0.25)
M['amSlate'] = banded(material('amSlate', '#545c68', 0.6, vary='#4a515c', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 130.0, 0.3)
M['amPlaza'] = material('amPlaza', '#c9c1ae', 0.8, vary='#b8af9b', vary_scale=50, bump=0.2, bump_scale=300)
M['amHouse'] = [material(f'amHouse{i}', c, 0.8, vary=v, vary_scale=24, bump=0.15, bump_scale=200) for i, (c, v) in
                enumerate((('#a9563d', '#984a33'), ('#b86a4c', '#a65c40'), ('#ebe3d4', '#dcd3c2'), ('#c58a62', '#b47a54')))]
bpy.data.objects['turf'].data.materials[0] = M['amPlaza']

S = 0.0172              # metres to the tile's units
Z0 = G + 0.002
OFF = 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector((x * S, (y - OFF) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x, y - OFF)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def gable_y(bm, x0, x1, y0, y1, z0, h):
    """A triangular gable facing -y: its foot from x0 to x1 at z0, its point h above, y0 to y1 deep."""
    xc = (x0 + x1) / 2
    front = [bm.verts.new(P(x, y0, z)) for x, z in ((x0, z0), (x1, z0), (xc, z0 + h))]
    back = [bm.verts.new(P(x, y1, z)) for x, z in ((x0, z0), (x1, z0), (xc, z0 + h))]
    add_prism(bm, front, back)


def gable_x(bm, y0, y1, x0, x1, z0, h):
    """The same, facing along x: its foot from y0 to y1, x0 to x1 deep."""
    yc = (y0 + y1) / 2
    front = [bm.verts.new(P(x0, y, z)) for y, z in ((y0, z0), (y1, z0), (yc, z0 + h))]
    back = [bm.verts.new(P(x1, y, z)) for y, z in ((y0, z0), (y1, z0), (yc, z0 + h))]
    add_prism(bm, front, back)


BEFORE = set(bpy.data.objects)
stone, shade, spires, roof, lead = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, FIN, CROCK = [], [], []


def window(x, y, z, w, h, n, shape='pointed'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def spire(cx, cy, z0, w, h, bm=None, crockets=True):
    bm = bm or spires
    hw = w / 2
    b = [bm.verts.new(P(cx + dx, cy + dy, z0)) for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    top = bm.verts.new(P(cx, cy, z0 + h))
    for k in range(4):
        bm.faces.new((b[k], b[(k + 1) % 4], top))
    bm.faces.new(list(reversed(b)))
    if crockets:
        for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)):
            for f in (0.35, 0.65):
                q = P(cx + dx * (1 - f), cy + dy * (1 - f), z0 + h * f)
                CROCK.append(((q.x, q.y, q.z), w * 0.17 * S, 1.0))
        q = P(cx, cy, z0 + h + w * 0.15)
        FIN.append(((q.x, q.y, q.z), w * 0.2 * S, 1.2))


def pinnacle(cx, cy, z0, h, w):
    box(shade, cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, z0, z0 + 0.45 * h)
    box(stone, cx - w * 0.6, cy - w * 0.6, cx + w * 0.6, cy + w * 0.6, z0 + 0.45 * h, z0 + 0.45 * h + 0.3)
    spire(cx, cy, z0 + 0.45 * h + 0.3, w * 1.05, 0.55 * h - 0.3)


def parapet(pts, z, closed=False):
    """A pierced balustrade along a line of points: a rail on little posts."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for (ax, ay), (bx, by) in segs:
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L * 0.25, (bx - ax) / L * 0.25
        prism(stone, [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)], z + 1.0, z + 1.35)
        for k in range(int(L / 1.2) + 1):
            f = k / max(1, int(L / 1.2))
            x, y = ax + (bx - ax) * f, ay + (by - ay) * f
            box(stone, x - 0.18, y - 0.18, x + 0.18, y + 0.18, z, z + 1.0)


def rose(name, x, y, z, r, normal, spokes=16):
    """A rose window: a dark disc, its stone rim, an inner ring and spokes of tracery."""
    nx, ny = normal
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(90.0), 4, 'X')
    cylinder(f'{name}glass', M['amDark'], r * S, 0.5 * S, (0, 0, 0), segs=40, matrix=Matrix.Translation(P(x - nx * 0.25, y - ny * 0.25, z)) @ rot)
    annulus(f'{name}rim', M['amShade'], (r + 1.0) * S, r * S, 0.0, 0.9 * S, segs=48, matrix=Matrix.Translation(P(x, y, z)) @ rot)
    annulus(f'{name}ring', M['amStone'], r * 0.42 * S, r * 0.32 * S, 0.0, 0.6 * S, segs=32, matrix=Matrix.Translation(P(x, y, z)) @ rot)
    c = P(x + nx * 0.3, y + ny * 0.3, z)
    tan = Vector((-ny, nx, 0.0))
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        d = tan * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)
        bar(f'{name}spoke{k}', M['amStone'], c + d * r * 0.37 * S, c + d * r * S, 0.32 * S)


# ------------------------------------------------------------------ the west front
FY = -72.0
box(stone, -22.0, FY, 22.0, FY + 12.0, 0.0, 42.0)
for bx in (-22.0, -8.0, 8.0, 22.0):                                 # the front's four great buttresses
    box(shade, bx - 1.6, FY - 6.5, bx + 1.6, FY + 0.5, 0.0, 26.0)
    box(shade, bx - 1.3, FY - 3.0, bx + 1.3, FY + 0.5, 26.0, 40.0)
    pinnacle(bx, FY - 5.0, 26.0, 9.0, 2.0)
    pinnacle(bx, FY - 1.6, 40.0, 8.0, 1.8)
for cx, w, h in ((0.0, 13.0, 15.0), (-15.0, 10.0, 12.0), (15.0, 10.0, 12.0)):    # the three deep porches
    x0, x1 = cx - w / 2 + 0.2, cx + w / 2 - 0.2
    box(stone, x0, FY - 6.0, x1, FY, 0.0, h)
    gable_y(shade, x0 - 0.3, x1 + 0.3, FY - 6.3, FY - 4.8, h, w * 0.75)
    gable_y(stone, x0, x1, FY - 4.8, FY, h, w * 0.7)
    window(cx, FY - 6.0, 0.0, w * 0.55, h * 0.85, (0, -1))
    window(cx, FY - 6.4, h + w * 0.2, w * 0.18, w * 0.22, (0, -1), 'round')
    q = P(cx, FY - 5.6, h + w * 0.75 + 0.6)
    FIN.append(((q.x, q.y, q.z), 0.9 * S, 1.3))
for k in range(22):                                                 # the gallery of kings: empty niches
    x = -20.0 + 40.0 * (k + 0.5) / 22
    if any(abs(x - bx) < 1.7 for bx in (-8.0, 8.0)):
        continue
    window(x, FY, 24.5, 1.1, 4.6, (0, -1))
box(shade, -22.3, FY - 0.6, 22.3, FY + 0.6, 23.4, 24.4)
box(shade, -22.3, FY - 0.6, 22.3, FY + 0.6, 29.6, 30.4)
rose('westrose', 0.0, FY, 36.0, 5.6, (0, -1), spokes=18)
for sx in (-1, 1):                                                   # tall windows over the side porches
    window(sx * 15.0, FY, 31.0, 3.0, 9.5, (0, -1))
# the open bellringers' gallery between the towers
box(stone, -9.0, FY + 4.0, 9.0, FY + 7.0, 42.0, 51.0)
for k in range(6):
    window(-7.0 + 2.8 * k, FY + 4.0, 43.0, 1.8, 6.6, (0, -1))
parapet([(-9.0, FY + 3.8), (9.0, FY + 3.8)], 51.0)
for x in (-4.6, 0.0, 4.6):
    pinnacle(x, FY + 4.4, 51.0, 6.0, 1.0)
# the two towers: the north one (left, -x) taller
for sx, top in ((-1, 67.0), (1, 62.0)):
    x0, x1 = sorted((sx * 9.0, sx * 21.0))
    box(stone, x0, FY + 0.5, x1, FY + 11.5, 42.0, top)
    for bx in (x0, x1):
        box(shade, bx - 0.8, FY - 0.3, bx + 0.8, FY + 1.3, 42.0, top - 3.0)
    cx = (x0 + x1) / 2
    for u in (-2.4, 2.4):
        window(cx + u, FY + 0.5, 45.0, 2.0, top - 52.0, (0, -1))
        if sx < 0:
            window(x0, FY + 6.0 + u, 45.0, 2.0, top - 52.0, (-1, 0))
    box(shade, x0 - 0.4, FY + 0.1, x1 + 0.4, FY + 11.9, top - 0.6, top + 0.2)
    parapet([(x0 - 0.2, FY + 0.3), (x1 + 0.2, FY + 0.3), (x1 + 0.2, FY + 11.7), (x0 - 0.2, FY + 11.7)], top + 0.2, closed=True)
    for px in (x0 + 0.7, x1 - 0.7):
        for py in (FY + 1.0, FY + 11.0):
            pinnacle(px, py, top + 0.2, 6.0, 1.1)
    pyramid(f'towercap{sx}', M['amLead'], cx * S, (FY + 6.0) * S, Z0 + (top + 0.2) * S, 9.0 * S, 4.0 * S)

# ------------------------------------------------------------------ the nave and aisles
NY0, NY1 = FY + 12.0, 8.0
CH0, CH1 = 24.0, 46.0                       # the choir
NH, AH, RIDGE = 43.0, 21.0, 57.0
box(stone, -7.5, NY0, 7.5, CH1, 0.0, NH)
for sx in (-1, 1):
    x0, x1 = sorted((sx * 7.5, sx * 16.0))
    box(stone, x0, NY0, x1, CH1, 0.0, AH)
    x0, x1 = sorted((sx * 16.0, sx * 21.0))
    box(stone, x0, NY0, x1, NY1 - 1.0, 0.0, 14.0)                   # the chapels between the buttresses
    box(stone, x0, CH0 + 1.0, x1, CH1, 0.0, 14.0)


def ridge_roof(bm, x0, x1, y0, y1, z0, z1):
    v = [bm.verts.new(P(x, y, z0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] + \
        [bm.verts.new(P((x0 + x1) / 2, y, z1)) for y in (y0, y1)]
    bm.faces.new((v[0], v[1], v[2], v[3]))
    bm.faces.new((v[0], v[4], v[5], v[3]))
    bm.faces.new((v[1], v[2], v[5], v[4]))
    bm.faces.new((v[0], v[1], v[4]))
    bm.faces.new((v[3], v[5], v[2]))


ridge_roof(roof, -7.8, 7.8, NY0, CH1, NH, RIDGE)
for sx in (-1, 1):
    xo = sx * 16.3
    v = [roof.verts.new(P(x, y, z)) for x, y, z in ((xo, NY0, AH), (xo, CH1, AH), (sx * 7.5, CH1, AH + 5.0), (sx * 7.5, NY0, AH + 5.0))]
    roof.faces.new(v)
    for y0, y1 in ((NY0, NY1 - 1.0), (CH0 + 1.0, CH1)):
        v = [roof.verts.new(P(x, y, z)) for x, y, z in ((sx * 21.3, y0, 14.0), (sx * 21.3, y1, 14.0), (sx * 16.0, y1, 17.0), (sx * 16.0, y0, 17.0))]
        roof.faces.new(v)
parapet([(-7.7, NY0), (-7.7, CH1)], NH)
parapet([(7.7, NY0), (7.7, CH1)], NH)
BAYS = [NY0 + 3.5 + 6.2 * k for k in range(12)]
for y in BAYS:
    if NY1 - 2.0 < y < CH0 + 2.0:
        continue
    for sx in (-1, 1):
        xo = sx * 21.0
        box(shade, xo - 1.0, y - 1.0, xo + 1.0, y + 1.0, 0.0, 30.0)                 # the buttress pier
        pinnacle(xo, y, 30.0, 9.0, 1.5)
        box(shade, sx * 14.6, y - 0.7, sx * 16.0, y + 0.7, AH, 33.0)                 # the aisle's pier
        bar(f'flyerlow{sx}{y:.0f}', M['amShade'], P(xo, y, 26.0), P(sx * 7.8, y, 31.0), 0.8 * S)
        bar(f'flyerhigh{sx}{y:.0f}', M['amShade'], P(xo, y, 29.5), P(sx * 7.8, y, 38.5), 0.8 * S)
        pinnacle(sx * 7.6, y, NH, 6.0, 1.0)
    if y + 3.1 < CH1 - 1.0 and not (NY1 - 4.0 < y + 3.1 < CH0 + 1.0):
        window(-21.0, y + 3.1, 3.0, 2.4, 8.0, (-1, 0))
        window(-7.5, y + 3.1, 24.0, 3.0, 15.0, (-1, 0))

# ------------------------------------------------------------------ the transept
TX = 35.0
box(stone, -TX, NY1, TX, CH0, 0.0, NH)
v = [roof.verts.new(P(x, y, NH)) for x, y in ((-TX, NY1), (TX, NY1), (TX, CH0), (-TX, CH0))] + \
    [roof.verts.new(P(x, (NY1 + CH0) / 2, RIDGE)) for x in (-TX + 0.2, TX - 0.2)]
roof.faces.new((v[0], v[1], v[5], v[4]))
roof.faces.new((v[3], v[2], v[5], v[4]))
roof.faces.new((v[0], v[3], v[4]))
roof.faces.new((v[1], v[2], v[5]))
TYC = (NY1 + CH0) / 2
for sx in (-1, 1):
    gable_x(stone, NY1, CH0, sx * TX - 0.6 * sx, sx * TX + 0.4 * sx, NH, RIDGE - NH)
    rose(f'transrose{sx}', sx * TX, TYC, 31.0, 5.0, (sx, 0), spokes=16)
    window(sx * TX, TYC, 0.0, 5.0, 12.0, (sx, 0))
    for k in range(5):
        window(sx * TX, TYC - 5.2 + 2.6 * k, 15.0, 1.6, 7.0, (sx, 0))
    for yy in (NY1, CH0):
        box(shade, sx * TX - 1.2, yy - 1.2, sx * TX + 1.2, yy + 1.2, 0.0, 46.0)
        pinnacle(sx * TX, yy, 46.0, 10.0, 1.8)
    parapet([(sx * (TX + 0.2), NY1), (sx * (TX + 0.2), CH0)], NH)
for xx in (-28.0, -21.0, -14.0):
    window(xx, NY1, 24.0, 3.0, 15.0, (0, -1))
    window(xx, NY1, 3.0, 2.4, 8.0, (0, -1))

# ------------------------------------------------------------------ the chevet
CY = CH1
APS = [(7.5 * math.cos(math.radians(a)), CY + 7.5 * math.sin(math.radians(a))) for a in range(0, 181, 20)]
prism(stone, APS, 0.0, NH)
AMB = [(16.0 * math.cos(math.radians(a)), CY + 16.0 * math.sin(math.radians(a))) for a in range(0, 181, 20)]
prism(stone, AMB, 0.0, AH)
prism(roof, AMB, AH, AH + 0.4)
lathe('apseroof', M['amLead'], [(7.9 * S, 0.0), (0.0, (RIDGE - NH) * S)], P(0.0, CY, NH), segs=18)
for k, a in enumerate(range(0, 181, 30)):                              # the ring of chapels
    ar = math.radians(a)
    d = 26.0 if a == 90 else 21.0
    cx, cy = d * math.cos(ar), CY + d * math.sin(ar)
    prism(stone, ngon(cx, cy, 5.0, 8, math.radians(22.5)), 0.0, 15.0)
    lathe(f'chapelroof{k}', M['amSlate'], [(5.4 * S, 0.0), (0.0, 4.5 * S)], P(cx, cy, 15.0), segs=8)
    if a <= 90:
        window(cx + 4.7 * math.cos(ar), cy + 4.7 * math.sin(ar), 3.0, 2.0, 8.0, (math.cos(ar), math.sin(ar)))
for a in range(15, 180, 30):                                          # the chevet's flyers
    ar = math.radians(a)
    x, y = 22.5 * math.cos(ar), CY + 22.5 * math.sin(ar)
    box(shade, x - 1.0, y - 1.0, x + 1.0, y + 1.0, 0.0, 30.0)
    pinnacle(x, y, 30.0, 9.0, 1.4)
    bar(f'apseflyer{a}', M['amShade'], P(x, y, 28.0), P(7.9 * math.cos(ar), CY + 7.9 * math.sin(ar), 38.0), 0.8 * S)
    window(7.3 * math.cos(ar), CY + 7.3 * math.sin(ar), 24.0, 2.6, 15.0, (math.cos(ar), math.sin(ar)))

# ------------------------------------------------------------------ the flèche over the crossing
FX, FYC = 0.0, TYC
prism(lead, ngon(FX, FYC, 3.6, 8, math.radians(22.5)), RIDGE - 4.0, 70.0)
for k in range(8):
    a = math.radians(45.0 * k)
    window(FX + 3.4 * math.cos(a), FYC + 3.4 * math.sin(a), 61.0, 1.3, 7.0, (math.cos(a), math.sin(a)))
    a2 = math.radians(22.5 + 45.0 * k)
    spire(FX + 3.9 * math.cos(a2), FYC + 3.9 * math.sin(a2), 66.0, 0.9, 9.0, bm=lead, crockets=False)
    gx, gy = FX + 3.5 * math.cos(a), FYC + 3.5 * math.sin(a)
    q = P(gx, gy, 70.0)
    FIN.append(((q.x, q.y, q.z), 0.5 * S, 1.0))
lathe('flecherim', M['gold'], [(3.9 * S, 0.0), (3.9 * S, 0.6 * S), (3.4 * S, 0.6 * S)], P(FX, FYC, 70.0), segs=8)
lathe('fleche', M['amLead'], [(3.3 * S, 0.0), (2.2 * S, 12.0 * S), (1.2 * S, 26.0 * S), (0.0, 40.0 * S)], P(FX, FYC, 70.6), segs=8)
for z, r in ((76.0, 2.85), (84.0, 2.15), (92.0, 1.55)):
    cylinder(f'flecheband{z:.0f}', M['gold'], (r + 0.15) * S, 0.7 * S, P(FX, FYC, z), segs=8, r2=(r + 0.05) * S)
cylinder('flecheball', M['gold'], 0.5 * S, 1.2 * S, P(FX, FYC, 110.2), segs=12)
bar('crossup', M['gold'], P(FX, FYC, 110.6), P(FX, FYC, 113.6), 0.35 * S)
bar('crossarm', M['gold'], P(FX - 1.0, FYC, 112.6), P(FX + 1.0, FYC, 112.6), 0.3 * S)

finish('stone', stone, M['amStone'], smooth_sides=False)
finish('stoneShade', shade, M['amShade'], smooth_sides=False)
finish('spires', spires, M['amStone'], smooth_sides=False)
finish('roofs', roof, M['amLead'], smooth_sides=False)
finish('lead', lead, M['amLead'], smooth_sides=False)
windows('windows', M['amDark'], WIN, depth=0.5 * S)
blob_cloud('crockets', M['amStone'], CROCK, subdivisions=1)
blob_cloud('finials', M['amStone'], FIN, subdivisions=2)

# ------------------------------------------------------------------ the town round it, the parvis in front
FOOT = [(-26.0, FY - 10.0), (26.0, FY - 10.0), (26.0, NY1 - 4.0), (TX + 4.0, NY1 - 4.0), (TX + 4.0, CH0 + 4.0), (26.0, CH0 + 4.0),
        (34.0, CY + 34.0), (-34.0, CY + 34.0), (-26.0, CH0 + 4.0), (-TX - 4.0, CH0 + 4.0), (-TX - 4.0, NY1 - 4.0), (-26.0, NY1 - 4.0)]


def inside(u, v, poly):
    c = False
    for k in range(len(poly)):
        (x1, y1), (x2, y2) = poly[k - 1], poly[k]
        if (y1 > v) != (y2 > v) and u < x1 + (v - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


houses = [bmesh.new() for _ in M['amHouse']]
NW = len(WIN)
STEP = 10.0
for gx in range(-9, 10):
    for gy in range(-9, 10):
        cx, cy = gx * STEP, OFF + gy * STEP
        x0, x1, y0, y1 = cx - STEP / 2 + 0.6, cx + STEP / 2 - 0.6, cy - STEP / 2 + 0.6, cy + STEP / 2 - 0.6
        if cy < FY - 8.0 or (cx < -24.0 and cy < -30.0):
            continue
        if any(inside(x, y, FOOT) for x in (x0 - 3.0, x1 + 3.0, cx) for y in (y0 - 3.0, y1 + 3.0, cy)):
            continue
        if max(rad(x, y) for x in (x0, x1) for y in (y0, y1)) > RC - 1.5:
            continue
        h = rng.choice((7.0, 8.5, 10.0, 11.5))
        mi = rng.randrange(len(houses))
        box(houses[mi], x0, y0, x1, y1, 0.0, h)
        gable_roof(f'houseroof{gx}{gy}', M['amSlate'], x0 * S, x1 * S, (y0 - OFF) * S, (y1 - OFF) * S, Z0 + h * S, 3.6 * S,
                   over=0.4 * S, along=rng.choice(('x', 'y')))
        for st in range(int(h / 3.0)):
            for j in range(3):
                window(x0 + (x1 - x0) * (j + 0.5) / 3, y0, st * 3.0 + 1.0, 1.0, 1.6, (0, -1), 'rect')
                window(x0, y0 + (y1 - y0) * (j + 0.5) / 3, st * 3.0 + 1.0, 1.0, 1.6, (-1, 0), 'rect')
for i, bm in enumerate(houses):
    finish(f'houses{i}', bm, M['amHouse'][i], smooth_sides=False)
windows('housewindows', M['amDark'], WIN[NW:], depth=0.4 * S)

LEAF = []
TREES = [(-40.0, -66.0), (-46.0, -54.0), (-50.0, -42.0), (-38.0, -36.0), (40.0, -66.0), (46.0, -56.0)]
for k, (x, y) in enumerate(TREES):
    if rad(x, y) > RC - 4.0:
        continue
    cylinder(f'trunk{k}', M['trunk'], 0.35 * S, 4.5 * S, P(x, y, 0.0), segs=8)
    for j in range(5):
        q = P(x + rng.uniform(-1.8, 1.8), y + rng.uniform(-1.8, 1.8), 5.5 + rng.uniform(0.0, 2.2))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(1.6, 2.4) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
for k in range(16):
    x, y = rng.uniform(-26.0, 26.0), rng.uniform(-84.0, -80.0)
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('amiens-cathedral')
