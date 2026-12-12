# The Ruins of St. Paul's in Macau in the high-quality look (hq.py), laid out in metres, from the foot of
# its steps: the granite front that is all that stands of the church, in its four tiers of columns, doors,
# windows and niches, the scrolls and obelisks of its upper tiers and the pediment with its cross, open sky
# behind it and the visitors' steel stair; the great flight of steps up from the square, the shophouses in
# their pastel colours either side of it, the church's foundations, the little Na Tcha Temple and a piece of
# the old city wall, the Monte Fort's walls and cannons on its green hill, banyan trees, and people.
# Run: blender -b --factory-startup -P macao.py -- macao-1024.png 1024 macao.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1602)
M['mg'] = cavity(material('mcGranite', '#bcae93', 0.74, vary='#968a73', vary_scale=7, bump=0.14, bump_scale=160), 0.015, 0.4)
M['mgDark'] = cavity(material('mcGraniteDark', '#9d907a', 0.78, vary='#82776a', vary_scale=7, bump=0.14, bump_scale=160), 0.015, 0.45)
M['mcShadow'] = material('mcShadow', '#3c372f', 0.9)
M['sky'] = material('mcSky', '#bfd3e6', 0.5)
M['bank'] = cavity(ashlar('mcBank', '#ab9f89', '#7a705f', '#b7ab95', 1.4, 0.7, 0.035), 0.02, 0.5)
M['calcada'] = cavity(masonry('mcCalcada', '#8f8b84', '#7a766f', scale=160, rough=0.8, vary='#88847d'), 0.02, 0.6)
M['railIron'] = material('mcRail', '#2f4a3c', 0.6, metallic=0.4)
M['houseWhite'] = cavity(material('mcHouseWhite', '#f6f2ea', 0.7), 0.015, 0.5)
M['signGold'] = material('mcSignGold', '#e0b33c', 0.5, metallic=0.3)
wave = material('mcWave', '#ece6da', 0.75)
wn, wl = wave.node_tree.nodes, wave.node_tree.links
wt = wn.new('ShaderNodeTexWave')
wt.wave_type = 'BANDS'
wt.bands_direction = 'X'
wt.inputs['Scale'].default_value = 5.0
wt.inputs['Distortion'].default_value = 3.0
wt.inputs['Detail'].default_value = 1.0
wl.new([x for x in wn if x.bl_idname == 'ShaderNodeTexCoord'][0].outputs['Object'], wt.inputs['Vector'])
wr = wn.new('ShaderNodeValToRGB')
wr.color_ramp.interpolation = 'CONSTANT'
wr.color_ramp.elements[0].color = lin('#5a564f')
wr.color_ramp.elements[1].position = 0.18
wr.color_ramp.elements[1].color = lin('#ddd7cb')
wl.new(wt.outputs['Color'], wr.inputs['Fac'])
wl.new(wr.outputs['Color'], wn['Principled BSDF'].inputs['Base Color'])
M['waves'] = cavity(wave, 0.02, 0.6)
bpy.data.objects['turf'].data.materials[0] = M['waves']
M['hill'] = material('mcHill', '#5f9e45', 0.85, vary='#4f8c3a', vary_scale=6, bump=0.3, bump_scale=120)
M['fort'] = cavity(material('mcFort', '#c8b48e', 0.8, vary='#b29e79', vary_scale=10, bump=0.15, bump_scale=160), 0.02, 0.45)
M['taipa'] = material('mcTaipa', '#c99a62', 0.9, vary='#b5854f', vary_scale=8, bump=0.3, bump_scale=120)
M['tile'] = banded(material('mcTile', '#b9633f', 0.7, vary='#a5553a', vary_scale=12, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25)
M['greenTile'] = banded(material('mcGreenTile', '#4f7d62', 0.6, vary='#456f57', vary_scale=12, bump=0.1, bump_scale=200), 'Z', 380.0, strength=0.25)
M['templeRed'] = material('mcTempleRed', '#a8372b', 0.6)
M['banyan'] = material('mcBanyan', '#3f7d35', 0.85, vary='#4c8c3e', vary_scale=14, bump=0.35, bump_scale=90)
M['shutter'] = material('mcShutter', '#3f7a58', 0.7)
PASTEL = [cavity(material(f'mcHouse{k}', c, 0.75, vary=c, vary_scale=30, bump=0.05, bump_scale=200), 0.015, 0.5) for k, c in enumerate(('#f0cf6a', '#eaa99f', '#f3eee4', '#a9cdb3', '#f2b96e', '#9fc2d6'))]

S = 0.035              # metres to the tile's units
Z0 = G + 0.004
YO = 6.0               # the front's line, set back of the tile's middle
L = 12.0               # the platform's height over the square


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
DARK, HWIN, FIN = [], [], bmesh.new()
R_MAX = (PLINTH_R - 0.05) / S


def win(x, y, z, w, h, nrm, shape='round', house=False):
    c = P(x, y, 0)
    (HWIN if house else DARK).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def obelisk(x, y, z, r, h):
    """An obelisk finial: a plinth, a tapering square shaft, a ball."""
    cubes(FIN, P(x, y, z + 0.35 * r - 0.05), (2.6 * r * S, 2.6 * r * S, (0.7 * r + 0.1) * S))
    bmesh.ops.create_cone(FIN, cap_ends=True, segments=4, radius1=r * 1.25 * S, radius2=r * 0.2 * S, depth=h * S,
                          matrix=Matrix.Translation(P(x, y, z + 0.7 * r + h / 2 - 0.05)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    bmesh.ops.create_icosphere(FIN, subdivisions=1, radius=r * 0.45 * S, matrix=Matrix.Translation(P(x, y, z + 0.7 * r + h + 0.1)))


# ------------------------------------------------------------------ the platform the church stood on, and the steps up to it
FRONT = -8.0                # the platform's front edge
slab('platform', M['bank'], [(x * S, (y + YO) * S) for x, y in ((-80.0, FRONT), (80.0, FRONT), (80.0, 80.0), (-80.0, 80.0))], Z0 - 0.002, Z0 + L * S)
slab('platformTop', M['calcada'], [(x * S, (y + YO) * S) for x, y in ((-80.0, FRONT + 0.3), (80.0, FRONT + 0.3), (80.0, 80.0), (-80.0, 80.0))], Z0 + (L - 0.05) * S, Z0 + (L + 0.1) * S)
SW = 10.0                   # the steps' half width
flights = [(-40.0, 0.0), (-28.5, 4.0), (-17.0, 8.0)]
for k, (y0, z0) in enumerate(flights):
    n = 16
    run = 7.6 / n
    for j in range(n):
        y = y0 + j * run
        block(f'step{k}_{j}', M['mg'], -SW, SW, y, (flights[k + 1][0] if k < 2 else FRONT + 0.3) if j == n - 1 else y + run + 0.02,
              -0.05, z0 + 0.25 * (j + 1), bevel=0)
    for sx in (-1, 1):
        block(f'stairCheek{sx}{k}', M['mgDark'], *sorted((sx * SW, sx * (SW + 1.0))), y0, (flights[k + 1][0] if k < 2 else FRONT + 0.3), -0.05, z0 + 4.0 + 0.9)
L_EDGE = [(-60.0, -SW - 1.0), (SW + 1.0, 60.0)]
for x0, x1 in L_EDGE:
    for j in range(int((x1 - x0) / 2.0)):
        x = x0 + 1.0 + 2.0 * j
        if math.hypot(x, FRONT + YO) > R_MAX - 1.0:
            continue
        cubes(FIN, P(x, FRONT + 0.4, L + 0.45), (1.4 * S, 0.6 * S, 0.9 * S))

# ------------------------------------------------------------------ the front: four tiers, the pediment, the cross
FY = 0.0                    # the front's face
FW = 11.5
TIERS = [(0.0, 7.4, FW), (8.2, 13.2, FW), (13.9, 18.6, 9.8), (19.3, 22.6, 5.8)]
for k, (z0, z1, hw) in enumerate(TIERS):
    block(f'tier{k}', M['mg'], -hw, hw, FY, FY + 1.8, L + z0 - 0.1, L + z1 + 0.05)
    ent = TIERS[k + 1][0] if k < 3 else 23.2
    block(f'entablature{k}', M['mgDark'], -hw - 0.4, hw + 0.4, FY - 0.7, FY + 1.9, L + z1, L + ent, bevel=0)
COLS = {0: (2.3, 3.3, 5.4, 9.0, 11.0), 1: (2.3, 3.3, 5.4, 9.0, 11.0), 2: (1.7, 4.0, 7.0, 9.4), 3: (1.6, 3.6, 5.4)}
for k, xs in COLS.items():
    z0, z1, hw = TIERS[k]
    r = (0.36, 0.32, 0.3, 0.27)[k]
    for u in xs:
        for sx in (-1, 1):
            column(f'col{k}{sx}{u:.0f}', M['mg'], P(sx * u, FY - 0.35, 0).x, P(sx * u, FY - 0.35, 0).y, Z0 + (L + z0 - 0.05) * S, (z1 - z0 + 0.1) * S, r * S, segs=12)
# tier 1: three doors; tier 2: three windows and niches; tiers 3 and 4: the niches, the carved panels
win(0.0, FY - 0.05, L, 3.0, 5.4, (0, -1), shape='round')
for sx in (-1, 1):
    win(sx * 7.2, FY - 0.05, L, 2.2, 4.6, (0, -1), shape='round')
    win(sx * 7.2, FY - 0.05, L + 9.6, 1.6, 2.4, (0, -1), shape='rect')
    win(sx * 4.35, FY - 0.05, L + 9.0, 1.1, 3.0, (0, -1), shape='round')
    win(sx * 10.0, FY - 0.05, L + 9.2, 0.9, 2.6, (0, -1), shape='round')
    obelisk(sx * 10.9, FY + 0.6, L + 13.9, 0.45, 3.4)
    for u in (2.85, 5.5, 8.2):
        block(f'panel{sx}{u:.0f}', M['mgDark'], sx * u - 0.85, sx * u + 0.85, FY - 0.15, FY + 0.1, L + 14.6, L + 17.8, bevel=0)
    bm = bmesh.new()                       # the scrolls stepping down beside the top tier
    sec = [(sx * 5.8, L + 19.2), (sx * 5.8, L + 22.6), (sx * 7.0, L + 21.4), (sx * 8.6, L + 19.2)]
    add_prism(bm, [bm.verts.new(P(x, FY + 0.2, z)) for x, z in sec], [bm.verts.new(P(x, FY + 1.6, z)) for x, z in sec])
    finish(f'scroll{sx}', bm, M['mg'], smooth_sides=False)
    obelisk(sx * 8.9, FY + 0.6, L + 19.25, 0.35, 2.6)
    obelisk(sx * 5.4, FY + 0.6, L + 23.15, 0.3, 1.6)
win(0.0, FY - 0.05, L + 9.0, 2.4, 3.0, (0, -1), shape='rect')
win(0.0, FY - 0.05, L + 14.4, 2.0, 3.6, (0, -1), shape='round')
win(0.0, FY - 0.05, L + 19.8, 1.6, 2.6, (0, -1), shape='round')
bm = bmesh.new()
tri = [(-5.9, L + 23.15), (5.9, L + 23.15), (0.0, L + 25.6)]
add_prism(bm, [bm.verts.new(P(x, FY - 0.3, z)) for x, z in tri], [bm.verts.new(P(x, FY + 1.6, z)) for x, z in tri])
finish('pediment', bm, M['mgDark'], smooth_sides=False)
bmesh.ops.create_icosphere(FIN, subdivisions=1, radius=0.45 * S, matrix=Matrix.Translation(P(0.0, FY - 0.35, L + 24.0)) @ Matrix.Diagonal((1.6, 0.6, 1.0, 1)))
cylinder('crossShaft', M['mg'], 0.22 * S, 2.4 * S, P(0.0, FY + 0.6, L + 25.4), segs=8)
box('crossBar', M['mg'], P(0.0, FY + 0.6, L + 27.0), (1.3 * S, 0.4 * S, 0.4 * S), bevel=0)
# behind the front: the sky through its openings, the visitors' steel stair, the church's foundations
for u in (-6.0, -2.0, 2.0, 6.0):
    block(f'stairPost{u:.0f}', M['steel'], u - 0.15, u + 0.15, FY + 3.6, FY + 3.9, L, L + 14.0, bevel=0)
for zz in (7.2, 13.6):
    block(f'stairDeck{zz:.0f}', M['steel'], -6.6, 6.6, FY + 2.0, FY + 4.2, L + zz, L + zz + 0.3, bevel=0)
bm = bmesh.new()
for x0, x1, y0, y1 in ((-11.0, 11.0, 2.4, 3.4), (-11.0, -10.0, 3.4, 40.0), (10.0, 11.0, 3.4, 40.0), (-4.0, 4.0, 22.0, 23.0)):
    if math.hypot(max(abs(x0), abs(x1)), y1 + YO) > R_MAX:
        y1 = math.sqrt(max(0.0, (R_MAX - 1.0) ** 2 - max(abs(x0), abs(x1)) ** 2)) - YO
    cubes(bm, P((x0 + x1) / 2, (y0 + y1) / 2, L + 0.5), ((x1 - x0) * S, (y1 - y0) * S, 1.2 * S))
finish('foundations', bm, M['mgDark'], smooth_sides=False)
win(0.0, 22.0 - 0.05, L, 2.2, 1.0, (0, -1), shape='rect')

# ------------------------------------------------------------------ the Na Tcha Temple and the old city wall beside it
NX, NY = -21.0, 6.0
block('naTcha', M['templeRed'], NX - 3.2, NX + 3.2, NY - 4.0, NY + 4.0, L, L + 4.4)
gable_roof('naTchaRoof', M['greenTile'], (NX - 4.0) * S, (NX + 4.0) * S, (NY - 4.8 + YO) * S, (NY + 4.8 + YO) * S, Z0 + (L + 4.3) * S, 2.2 * S, over=0.0, along='y')
win(NX, NY - 4.05, L, 1.6, 2.6, (0, -1), shape='rect')
block('cityWall', M['taipa'], -38.0, NX - 4.0, NY + 2.0, NY + 4.0, L, L + 5.0)

# ------------------------------------------------------------------ the Monte Fort on its green hill
HX, HY = 19.0, 14.0
lathe('hill', M['hill'], [(r * S, z * S) for r, z in ((12.5, 0.0), (11.2, 3.5), (8.6, 7.5), (6.2, 9.8), (0.0, 10.4))], P(HX, HY, L - 0.1), segs=48, smooth=True)
FZ = L + 9.6
for j in range(8):
    a = 2 * math.pi * j / 8 + math.pi / 8
    x0, y0 = HX + 6.0 * math.cos(a), HY + 6.0 * math.sin(a)
    x1, y1 = HX + 6.0 * math.cos(a + math.pi / 4), HY + 6.0 * math.sin(a + math.pi / 4)
    box(f'fortWall{j}', M['fort'], P((x0 + x1) / 2, (y0 + y1) / 2, FZ + 1.6), (math.hypot(x1 - x0, y1 - y0) * S + 0.6 * S, 1.2 * S, 3.6 * S), rot_z=a + math.pi / 4 + math.pi / 2, bevel=0)
for j in range(4):
    a = math.radians(-120 + 30 * j)
    c = P(HX + 6.7 * math.cos(a), HY + 6.7 * math.sin(a), FZ + 2.9)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.35 * S, radius2=0.25 * S, depth=2.4 * S,
                          matrix=Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    finish(f'cannon{j}', bm, M['iron'], smooth_sides=False)
for j, (dx, dy, h) in enumerate(((-9.0, -5.0, 6.0), (-5.0, -9.5, 5.5), (8.0, -7.0, 6.0), (-10.0, 3.0, 5.0))):
    x, y = HX + dx, HY + dy
    rr = math.hypot(dx, dy)
    zz = L + 10.4 * max(0.0, 1.0 - rr / 12.5) ** 0.8 - 0.4
    c = P(x, y, zz)
    if math.hypot(c.x, c.y) + 3.5 * S > PLINTH_R - 0.05:
        continue
    tree(f'hillTree{j}', c.x, c.y, h=h * S, r=2.8 * S, mat='leafDark', z=c.z)

# ------------------------------------------------------------------ the shophouses either side of the steps, banyan trees, people
k = 0
for sx in (-1, 1):
    x = sx * (SW + 1.6)
    while abs(x) < 46.0:
        w = rng.uniform(6.0, 8.0)
        x1 = x + sx * w
        for y0, y1 in ((-30.0, FRONT - 0.2),):
            h = rng.uniform(8.5, 11.5) if y0 > -30 else rng.uniform(7.5, 10.0)
            xa, xb = sorted((x, x1))
            if max(math.hypot(xx, yy + YO) for xx in (xa, xb) for yy in (y0, y1)) > R_MAX - 0.8:
                continue
            mat = PASTEL[k % len(PASTEL)]
            block(f'shop{k}', mat, xa, xb, y0, y1, 0.0, h)
            block(f'shopParapet{k}', mat, xa - 0.15, xb + 0.15, y0 - 0.15, y1 + 0.15, h - 0.05, h + 0.9, bevel=0)
            hip_roof(f'shopRoof{k}', M['tile'], P((xa + xb) / 2, (y0 + y1) / 2, 0).x, P((xa + xb) / 2, (y0 + y1) / 2, 0).y, Z0 + (h + 0.4) * S,
                     (xb - xa - 0.4) * S, (y1 - y0 - 0.4) * S, 1.8 * S, over=0.0)
            fx = xa if sx > 0 else xb
            for row in range(int((h - 1.0) / 3.4)):
                for q in range(int((y1 - y0) / 3.6)):
                    yy = y0 + 1.8 + 3.6 * q
                    if row == 0:
                        win(fx - sx * 0.05, yy, 0.2, 1.8, 2.8, (-sx, 0), shape='rect')
                    else:
                        win(fx - sx * 0.05, yy, 0.6 + 3.4 * row, 1.2, 2.0, (-sx, 0), shape='rect', house=True)
            for q in range(int((xb - xa) / 3.2)):
                xx = xa + 1.6 + 3.2 * q
                win(xx, y0 - 0.05, 0.2, 1.8, 2.8, (0, -1), shape='rect')
                for row in range(1, int((h - 1.0) / 3.4)):
                    win(xx, y0 - 0.05, 0.6 + 3.4 * row, 1.2, 2.0, (0, -1), shape='rect', house=True)
            HD = bmesh.new()
            RAIL = bmesh.new()
            for zc in [3.2 + 3.4 * r for r in range(int((h - 1.0) / 3.4)) if 3.2 + 3.4 * r < h - 1.0]:      # white bands at each floor
                cubes(HD, P((xa + xb) / 2, (y0 + y1) / 2, zc + 0.15), ((xb - xa + 0.24) * S, (y1 - y0 + 0.24) * S, 0.3 * S))
            for cx_ in (xa, xb):                                                                       # corner pilasters
                for cy_ in (y0, y1):
                    cubes(HD, P(cx_, cy_, h / 2), (0.6 * S, 0.6 * S, h * S))
            for row in range(1, int((h - 1.0) / 3.4)):                                                 # balconies on the faces that show
                zb = 0.6 + 3.4 * row - 0.35
                cubes(HD, P((xa + xb) / 2, y0 - 0.5, zb - 0.12), ((xb - xa - 0.6) * S, 1.0 * S, 0.24 * S))
                cubes(RAIL, P((xa + xb) / 2, y0 - 0.95, zb + 0.5), ((xb - xa - 0.6) * S, 0.1 * S, 1.0 * S))
                fx2 = fx - sx * 0.3
                cubes(HD, P(fx2, (y0 + y1) / 2, zb - 0.12), (0.6 * S, (y1 - y0 - 0.6) * S, 0.24 * S))
                cubes(RAIL, P(fx - sx * 0.57, (y0 + y1) / 2, zb + 0.5), (0.08 * S, (y1 - y0 - 0.6) * S, 1.0 * S))
            finish(f'shopTrim{k}', HD, M['houseWhite'], smooth_sides=False)
            finish(f'shopRails{k}', RAIL, M['railIron'], smooth_sides=False)
            block(f'shopSign{k}', M['templeRed'], xa + 0.6, xb - 0.6, y0 - 0.25, y0, 2.95, 3.55, bevel=0)
            block(f'shopSignTrim{k}', M['signGold'], xa + 0.9, xb - 0.9, y0 - 0.3, y0 - 0.2, 3.1, 3.4, bevel=0)
            k += 1
        x = x1 + sx * 0.4
for j, (x, y) in enumerate(((-17.0, -2.0), (17.5, -1.0), (-30.0, 0.0), (32.0, 2.0))):
    c = P(x, y, L)
    if math.hypot(c.x, c.y) + 5.0 * S > PLINTH_R - 0.05:
        continue
    cylinder(f'banyanTrunk{j}', M['trunk'], 0.7 * S, 5.0 * S, c, segs=10)
    blob_cloud(f'banyan{j}', M['banyan'], [((c + Vector((rng.uniform(-2.6, 2.6) * S, rng.uniform(-2.6, 2.6) * S, rng.uniform(5.0, 7.0) * S))).to_tuple(), rng.uniform(2.4, 3.2) * S, 1.0) for _ in range(8)])
finish('finials', FIN, M['mg'], smooth_sides=False)
SKY = [d for d in DARK if d[2] > Z0 + (L + 8.0) * S]          # the upper windows show the sky through the ruin
windows('openings', M['mcShadow'], [d for d in DARK if d not in SKY], depth=0.25 * S)
windows('skyThrough', M['sky'], SKY, depth=0.25 * S)
glazed('shopWindows', HWIN, M['shutter'], glass=M['window'], depth=0.2 * S, bars=False)
for j in range(30):
    if j < 16:
        f = rng.randrange(3)
        y0, z0 = flights[f]
        jj = rng.randrange(16)
        x, y, z = rng.uniform(-SW + 1.0, SW - 1.0), y0 + (jj + 0.5) * 7.6 / 16, z0 + 0.25 * (jj + 1)
    elif j < 24:
        x, y, z = rng.uniform(-16.0, 16.0), rng.uniform(-48.0, -41.0), 0.0
    else:
        x, y, z = rng.uniform(-12.0, 12.0), rng.uniform(-6.0, -1.5), L + 0.1
    if math.hypot(x, y + YO) > R_MAX - 1.5:
        continue
    c = P(x, y, z)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[j % 5], z=c.z, scale=0.8)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('macao')
