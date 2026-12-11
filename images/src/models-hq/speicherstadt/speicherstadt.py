# The Speicherstadt in Hamburg in the high-quality look (hq.py), laid out in metres: the old free port's
# warehouse district where two canals (fleets) meet, the tall red-brick neo-Gothic warehouses rising
# straight out of the water on both sides, their pilaster strips, rows of arched windows, cross gables
# with pinnacles and the loading doors under their hoists, corner turrets and green copper roofs; on the
# point between the fleets the Wasserschloss with its gable and turrets, and behind it another block; the
# green iron bridges over the fleets, a harbour launch in the basin, granite quays and people.
# Turned a little towards the camera.
# Run: blender -b --factory-startup -P speicherstadt.py -- speicherstadt-1024.png 1024 speicherstadt.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1888)
S = 0.02                # metres to the tile's units
CY0 = -6.0              # the plan's middle
RC = (PLINTH_R - 0.04) / S

M['ssBrick'] = cavity(ashlar('ssBrick', '#9c3e2b', '#8a3424', '#a64632', 0.7, 0.32, S, rough=0.85), 0.02, 0.5)
M['ssBrick2'] = cavity(ashlar('ssBrick2', '#ab4731', '#973c29', '#b44f38', 0.7, 0.32, S, rough=0.85), 0.02, 0.5)
M['ssDark'] = cavity(ashlar('ssDark', '#7e3122', '#6c2a1d', '#88372a', 0.7, 0.32, S, rough=0.85), 0.02, 0.5)
M['ssGranite'] = cavity(ashlar('ssGranite', '#9a958c', '#86817a', '#a39e95', 1.4, 0.6, S), 0.02, 0.5)
M['ssCopper'] = cavity(banded(material('ssCopper', '#5f9f86', 0.55, vary='#6fae94', vary_scale=12), 'X', 1.0 / (0.5 * S), strength=0.25), 0.02, 0.5)
M['ssIron'] = material('ssIron', '#3d6b55', 0.5, metallic=0.4)
M['ssFleet'] = material('ssFleet', '#3f5f5c', 0.06, vary='#4a6b67', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['ssDoor'] = material('ssDoor', '#3b4a3f', 0.7)
M['ssFrame'] = material('ssFrame', '#e8e2d4', 0.6)
M['ssHull'] = material('ssHull', '#20324f', 0.5)
M['ssCabin'] = material('ssCabin', '#f1ede4', 0.5)
bpy.data.objects['turf'].data.materials[0] = M['ssFleet']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


def blk(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def ymax_at(x, m=1.5):
    """How far from the middle (in y) the base reaches at x."""
    return math.sqrt(max(0.0, (RC - m) ** 2 - x * x))


ZQ = 3.2                      # the quays over the water
FL, FR = 31.0, 13.0           # the fleets run from |x| = FR to |x| = FL
TIP = -26.0                   # the point between them

BEFORE = set(bpy.data.objects)
WIN, DARK, DOORS = [], [], []
PIN = bmesh.new()


def spec(x, y, z, w, h, nrm, shape='round', out=0.06):
    c = P(x + nrm[0] * out, y + nrm[1] * out, z)
    return (c.x, c.y, c.z, w * S, h * S, nrm, shape)


def pinnacle(x, y, z, h=3.0, r=0.45):
    """A little octagonal pinnacle with its point."""
    bmesh.ops.create_cone(PIN, cap_ends=True, cap_tris=False, segments=8, radius1=r * S, radius2=r * S, depth=h * 0.55 * S, matrix=Matrix.Translation(P(x, y, z + h * 0.275)))
    bmesh.ops.create_cone(PIN, cap_ends=True, cap_tris=False, segments=8, radius1=r * 1.2 * S, radius2=0.0, depth=h * 0.45 * S, matrix=Matrix.Translation(P(x, y, z + h * 0.55 + h * 0.225)))


def gable_wall(name, mat, f, xf, yc, w, z0, z1, thick=1.0, axis='x'):
    """A pointed gable wall standing on a facade: across y (facade facing f in x), or across x (facing f in y)."""
    prof = [(-w / 2, z0), (w / 2, z0), (w / 2, z0 + (z1 - z0) * 0.35), (0.0, z1), (-w / 2, z0 + (z1 - z0) * 0.35)]
    bm = bmesh.new()
    if axis == 'x':
        front = [bm.verts.new(P(xf + f * 0.25, yc + u, z)) for u, z in prof]
        back = [bm.verts.new(P(xf - f * (thick - 0.25), yc + u, z)) for u, z in prof]
    else:
        front = [bm.verts.new(P(yc + u, xf + f * 0.25, z)) for u, z in prof]
        back = [bm.verts.new(P(yc + u, xf - f * (thick - 0.25), z)) for u, z in prof]
    add_prism(bm, front, back)
    finish(name, bm, mat, smooth_sides=False)


def turret(name, x, y, z0, z1, r, spire):
    lathe(name, M['ssBrick'], [(r * S, 0.0), (r * S, (z1 - z0) * S), (0.0, (z1 - z0) * S)], P(x, y, z0), segs=8)
    lathe(name + 'Corbel', M['ssDark'], [(r * 0.55 * S, 0.0), (r * S, 1.6 * S), (r * S, 1.8 * S), (0.0, 1.8 * S)], P(x, y, z0 - 1.6), segs=8)
    lathe(name + 'Spire', M['ssCopper'], [(r * 1.08 * S, 0.0), (0.0, spire * S)], P(x, y, z1), segs=8)
    cylinder(name + 'Rod', M['ssIron'], 0.07 * S, 1.6 * S, P(x, y, z1 + spire - 0.2), segs=6)


DORM = bmesh.new()
RISE = 7.5                    # the warehouses' roofs


def face(name, f, xf, y0, y1, h, sections):
    """One long side of a warehouse: pilaster strips, loading bays under cross gables with pinnacles and
    hoists, rows of arched windows, and dormers on the roof's slope above."""
    for j, (ya, yb) in enumerate(sections):
        ym = (ya + yb) / 2
        for yy in (ya + 0.6, yb - 0.6):
            blk(f'{name}Lesene{j}{yy:.0f}', M['ssDark'], xf + f * 0.3, xf - f * 0.5, yy - 0.6, yy + 0.6, ZQ + 1.0, h - 0.6)
        blk(f'{name}Bay{j}', M['ssBrick2'], xf + f * 0.25, xf - f * 0.5, ym - 3.0, ym + 3.0, ZQ + 1.0, h - 0.6)
        gable_wall(f'{name}Gable{j}', M['ssBrick2'], f, xf, ym, 8.0, h - 0.6, h + 9.5, thick=2.5)
        for u in (-4.0, 4.0):
            pinnacle(xf + f * 0.1, ym + u, h + 2.4, 3.2, 0.42)
        pinnacle(xf + f * 0.1, ym, h + 9.2, 3.0, 0.4)
        for z in [ZQ + 1.5 + k * 3.6 for k in range(int((h - ZQ - 2.5) / 3.6))]:
            DOORS.append(spec(xf, ym, z, 1.5, 2.4, (f, 0), 'rect', out=0.32))
        box(f'{name}Hoist{j}', M['ssIron'], P(xf + f * 1.2, ym, h + 4.2), (2.4 * S, 0.3 * S, 0.3 * S), bevel=0)
        cols = [ya + 2.6 + k * 2.4 for k in range(int((yb - ya - 4.0) / 2.4))]
        for z in [ZQ + 1.6 + k * 3.6 for k in range(int((h - ZQ - 2.5) / 3.6))]:
            for yy in cols:
                if abs(yy - ym) < 3.8 or yy > yb - 1.6:
                    continue
                WIN.append(spec(xf, yy, z, 1.1, 1.9, (f, 0), 'round'))
        # dormers on the slope above, clear of the cross gable
        for yy in [ya + 3.0 + k * 5.0 for k in range(int((yb - ya - 4.0) / 5.0) + 1)]:
            if abs(yy - ym) < 6.0 or yy > yb - 2.5:
                continue
            xa_, xb_ = xf - f * 1.8, xf - f * 4.2
            za, zb = h + 0.5, h + 2.6
            bmesh.ops.create_cube(DORM, size=1.0, matrix=Matrix.Translation(P((xa_ + xb_) / 2, yy, (za + zb) / 2)) @ Matrix.Diagonal((2.4 * S, 1.8 * S, (zb - za) * S, 1)))
            lo, hi = sorted((xa_ + f * 0.3, xb_))
            gable_roof(f'{name}DormerRoof{j}_{yy:.0f}', M['ssCopper'], P(lo, 0, 0).x, P(hi, 0, 0).x, P(0, yy - 0.9, 0).y, P(0, yy + 0.9, 0).y, P(0, 0, zb).z, 1.0 * S, over=0.15 * S, along='x')
            WIN.append(spec(xa_, yy, h + 0.8, 0.8, 1.2, (f, 0), 'round'))


def warehouse(name, f, xf, xb, y0, y1, h, mat):
    """A warehouse block along a fleet, its facade at x = xf facing f (+1/-1) over the water, its street
    side at x = xb, from y0 to y1; a pointed gable and windows at each end, turrets at the water side's corners."""
    blk(name, mat, xf, xb, y0, y1, -0.5, h)
    blk(name + 'Base', M['ssGranite'], xf + f * 0.3, xb - f * 0.3, y0 - 0.3, y1 + 0.3, -0.5, ZQ + 1.0)
    blk(name + 'Cornice', M['ssDark'], xf + f * 0.4, xb - f * 0.4, y0 - 0.4, y1 + 0.4, h - 0.6, h + 0.1)
    xa, xc = sorted((P(xf, 0, 0).x, P(xb, 0, 0).x))
    gable_roof(name + 'Roof', M['ssCopper'], xa, xc, P(0, y0, 0).y, P(0, y1, 0).y, P(0, 0, h).z, RISE * S, over=0.6 * S, along='y')
    L = y1 - y0
    nsec = max(1, round(L / 20.0))
    sec = L / nsec
    sections = [(y0 + j * sec, y0 + (j + 1) * sec) for j in range(nsec)]
    face(name + 'W', f, xf, y0, y1, h, sections)
    face(name + 'S', -f, xb, y0, y1, h, sections)
    # the ends: a pointed gable over the roof's end, its pinnacles, and windows
    xm = (xf + xb) / 2
    depth = abs(xf - xb)
    for g, ye in ((-1, y0), (1, y1)):
        gable_wall(f'{name}End{g}', M['ssBrick2'], g, ye, xm, depth + 0.8, h - 0.6, h + RISE + 2.5, thick=1.2, axis='y')
        for u in (-depth / 2, depth / 2):
            pinnacle(xm + u, ye + g * 0.1, h + 2.0, 3.4, 0.45)
        pinnacle(xm, ye + g * 0.1, h + RISE + 2.2, 3.2, 0.42)
        for z in [ZQ + 1.6 + k * 3.6 for k in range(int((h - ZQ - 2.5) / 3.6))]:
            for xx in [xm - depth / 2 + 2.4 + k * 2.4 for k in range(int((depth - 3.6) / 2.4))]:
                WIN.append(spec(xx, ye, z, 1.1, 1.9, (0, g), 'round'))
        for k in range(3):
            WIN.append(spec(xm - 2.0 + 2.0 * k, ye + g * 0.25, h + 1.2 + (2.2 if k == 1 else 0.0), 0.9, 1.7, (0, g), 'round'))
    for j in (0, nsec - 1):
        yt = sections[j][0] + 1.6 if j == 0 else sections[j][1] - 1.6
        turret(f'{name}Turret{j}', xf + f * 0.4, yt, h - 4.0, h + 3.0, 2.0, 7.5)
        if nsec == 1:
            turret(f'{name}TurretB', xf + f * 0.4, sections[0][1] - 1.6, h - 4.0, h + 3.0, 2.0, 7.5)
            break


# ------------------------------------------------------------------ the quays: the land each side of the fleets and the point between them
xe = 74.0
slab('quayLeft', M['ssGranite'], [(x * S, (y - CY0) * S) for x, y in ((-xe, -90.0), (-FL - 0.4, -90.0), (-FL - 0.4, 90.0), (-xe, 90.0))], G - 0.002, G + ZQ * S, margin=0.012)
slab('quayRight', M['ssGranite'], [(x * S, (y - CY0) * S) for x, y in ((FL + 0.4, -90.0), (xe, -90.0), (xe, 90.0), (FL + 0.4, 90.0))], G - 0.002, G + ZQ * S, margin=0.012)
slab('point', M['ssGranite'], [(x * S, (y - CY0) * S) for x, y in ((-FR + 0.4, TIP + 0.4), (FR - 0.4, TIP + 0.4), (FR - 0.4, 90.0), (-FR + 0.4, 90.0))], G - 0.002, G + ZQ * S, margin=0.012)

# ------------------------------------------------------------------ the warehouses along both fleets
HW = 27.0                     # their depth
YB = TIP + 33.0              # the bridges, and the streets they land in
for s in (-1, 1):
    xf, xb = s * FL, s * (FL + HW)
    ym = ymax_at(FL + HW, 2.0)
    warehouse(f'block{s}a', -s, xf, xb, CY0 - ym, YB - 5.0, 24.0, M['ssBrick'])
    warehouse(f'block{s}b', -s, xf, xb, YB + 5.0, CY0 + ym, 24.0, M['ssBrick'])
# behind the Wasserschloss and its square, another block on the point
ZBK = 22.0
y0b, y1b = YB + 6.0, CY0 + ymax_at(FR, 2.5)
warehouse('backBlock', 1, FR, -FR, y0b, y1b, ZBK, M['ssBrick'])

# ------------------------------------------------------------------ the Wasserschloss on the point
WY0, WY1 = TIP, TIP + 18.0
WX = FR - 0.4
ZW = 16.5
blk('wasserschloss', M['ssBrick2'], -WX, WX, WY0, WY1, -0.5, ZW)
blk('wsBase', M['ssGranite'], -WX - 0.3, WX + 0.3, WY0 - 0.3, WY1, -0.5, ZQ + 1.2)
blk('wsBand', M['ssDark'], -WX - 0.15, WX + 0.15, WY0 - 0.15, WY1, ZQ + 5.0, ZQ + 5.6)
blk('wsCornice', M['ssDark'], -WX - 0.4, WX + 0.4, WY0 - 0.4, WY1, ZW - 0.6, ZW + 0.1)
hip_roof('wsRoof', M['ssCopper'], 0.0, P(0, (WY0 + WY1) / 2, 0).y, P(0, 0, ZW).z, (2 * WX + 0.8) * S, (WY1 - WY0 + 0.8) * S, 8.5 * S, over=0.2 * S)
# its gable to the water, with pinnacles, and its two corner turrets
gable_wall('wsGable', M['ssBrick'], -1, WY0, 0.0, 10.0, ZW - 0.6, ZW + 12.5, thick=3.0, axis='y')
for u, dz in ((-5.0, ZW + 3.6), (5.0, ZW + 3.6)):
    pinnacle(u, WY0 - 0.15, dz, 3.4, 0.45)
pinnacle(0.0, WY0 - 0.15, ZW + 12.2, 3.2, 0.42)
for s in (-1, 1):
    turret(f'wsTurret{s}', s * (WX - 0.4), WY0 + 0.4, ZW - 6.0, ZW + 5.0, 2.4, 8.5)
    gable_wall(f'wsSideGable{s}', M['ssBrick'], s, s * WX, (WY0 + WY1) / 2 + 2.0, 6.0, ZW - 0.6, ZW + 7.5, thick=2.5)
    pinnacle(s * (WX + 0.15), (WY0 + WY1) / 2 + 2.0, ZW + 7.2, 2.6, 0.38)
for z in (ZQ + 2.0, ZQ + 6.6, ZQ + 10.2):
    for xx in (-6.6, -4.2, 4.2, 6.6):
        WIN.append(spec(xx, WY0, z, 1.2, 2.0, (0, -1), 'round'))
    for xx in (-1.2, 1.2):
        WIN.append(spec(xx, WY0, z, 1.0, 2.0, (0, -1), 'round'))
    for s in (-1, 1):
        for yy in (WY0 + 4.0, WY0 + 6.6, WY0 + 11.2, WY0 + 13.8, WY0 + 16.0):
            WIN.append(spec(s * WX, yy, z, 1.1, 2.0, (s, 0), 'round'))
for z, n in ((ZW + 1.2, 3), (ZW + 5.0, 2), (ZW + 8.2, 1)):
    for j in range(n):
        WIN.append(spec(-1.6 * (n - 1) / 2 + 1.6 * j, WY0 - 0.25, z, 0.9, 1.7, (0, -1), 'round'))
# a balcony over the water at the point
blk('wsBalcony', M['ssGranite'], -3.5, 3.5, WY0 - 1.8, WY0, ZQ + 4.0, ZQ + 4.4)
for j in range(9):
    box(f'wsBaluster{j}', M['ssIron'], P(-3.3 + j * 6.6 / 8, WY0 - 1.65, ZQ + 4.9), (0.12 * S, 0.12 * S, 1.0 * S), bevel=0)
box('wsRail', M['ssIron'], P(0.0, WY0 - 1.65, ZQ + 5.45), (7.0 * S, 0.15 * S, 0.12 * S), bevel=0)

glazed('windows', WIN, M['ssFrame'], depth=0.12 * S)
windows('loadingDoors', M['ssDoor'], DOORS, depth=0.14 * S)
finish('pinnacles', PIN, M['ssCopper'], smooth_sides=False)
finish('dormers', DORM, M['ssBrick2'], smooth_sides=False)


# ------------------------------------------------------------------ the green iron bridges over the fleets
def bridge(name, xa, xb, yc, w=5.0):
    """An iron arch bridge from x = xa to xb at y = yc: deck, two arched girders with their posts, railings."""
    z0 = ZQ + 0.15
    blk(name + 'Deck', M['ssGranite'], xa, xb, yc - w / 2, yc + w / 2, z0 - 0.5, z0)
    blk(name + 'Girder', M['ssIron'], xa, xb, yc - w / 2 - 0.1, yc + w / 2 + 0.1, z0 - 1.1, z0 - 0.45)
    span = abs(xb - xa)
    for sy in (-1, 1):
        yy = yc + sy * (w / 2 + 0.05)
        pts = [P(xa + (xb - xa) * t, yy, z0 + 0.2 + 3.2 * math.sin(math.pi * t)) for t in [j / 16 for j in range(17)]]
        tube(f'{name}Arch{sy}', M['ssIron'], pts, 0.22 * S)
        tube(f'{name}Rail{sy}', M['ssIron'], [P(xa, yy, z0 + 1.1), P(xb, yy, z0 + 1.1)], 0.08 * S)
        for j in range(1, 12):
            t = j / 12
            zt = z0 + 0.2 + 3.2 * math.sin(math.pi * t)
            bar(f'{name}Post{sy}{j}', M['ssIron'], P(xa + (xb - xa) * t, yy, z0), P(xa + (xb - xa) * t, yy, zt), 0.1 * S)
    for x in (xa, xb):
        for sy in (-1, 1):
            cylinder(f'{name}Lamp{x:.0f}{sy}', M['ssIron'], 0.12 * S, 4.0 * S, P(x, yc + sy * (w / 2 + 0.3), ZQ), segs=8)


bridge('bridgeL', -FL - 0.4, -FR + 0.4, YB)
bridge('bridgeR', FR - 0.4, FL + 0.4, YB)

# ------------------------------------------------------------------ a harbour launch in the basin
BX, BY, BL, BW = -8.0, -42.0, 16.0, 4.0
hull = bmesh.new()
outline = [(-BL / 2, -BW / 2), (BL / 2 - 3.0, -BW / 2), (BL / 2, 0.0), (BL / 2 - 3.0, BW / 2), (-BL / 2, BW / 2)]
add_prism(hull, [hull.verts.new(P(BX + u * 0.92, BY + v * 0.9, -0.3)) for u, v in outline], [hull.verts.new(P(BX + u, BY + v, 1.0)) for u, v in outline])
finish('launchHull', hull, M['ssHull'], smooth_sides=False)
box('launchCabin', M['ssCabin'], P(BX - 1.0, BY, 1.9), (10.0 * S, 3.2 * S, 1.8 * S), bevel=0.0004)
box('launchRoof', M['ssHull'], P(BX - 1.0, BY, 2.9), (10.6 * S, 3.5 * S, 0.2 * S), bevel=0.0003)
LW = []
for u in (-5.0, -3.0, -1.0, 1.0, 3.0):
    c = P(BX + u, BY - 1.62, 1.6)
    LW.append((c.x, c.y, c.z, 1.4 * S, 0.9 * S, (0, -1), 'rect'))
glazed('launchWindows', LW, M['ssCabin'], depth=0.06 * S, bars=False)

# ------------------------------------------------------------------ people on the bridges and quays
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(600):
    u = rng.random()
    if u < 0.45:
        x = rng.uniform(-FL, -FR) if rng.random() < 0.5 else rng.uniform(FR, FL)
        y, z = YB + rng.uniform(-1.8, 1.8), ZQ + 0.16
    else:
        x, y = rng.uniform(-FR + 1.0, FR - 1.0), rng.uniform(WY1 + 1.0, y0b - 1.0)
        z = ZQ
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 16:
        break

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('speicherstadt')
