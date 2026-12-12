# The Liberty Bell in the high-quality look (hq.py), alone in the middle of the tile as a keepsake: the
# bell of Philadelphia's State House, its bronze dark and worn, the raised bands at the lip and the
# shoulder with the lettering between them ("Proclaim liberty throughout all the land ...") and the
# famous crack, drilled wide, running up from the lip to a hairline; hanging by its iron straps from
# the old elm yoke on a dark timber stand with braced feet; on a granite dais,
# with a brass plaque and a velvet rope on brass posts in front, on a tiled floor.
# Run: blender -b --factory-startup -P liberty-bell.py -- liberty-bell-1024.png 1024 liberty-bell.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material

setup(top='lawn')
rng = random.Random(1753)
M['bellBronze'] = material('libertyBell', '#4e3c28', 0.5, vary='#6b5a3e', vary_scale=14, metallic=0.75, bump=0.3, bump_scale=70)
M['crack'] = material('bellCrack', '#17110c', 0.8)
M['yoke'] = wood_material('elmYoke', '#6d4a2c', '#4a301b')
M['stand'] = wood_material('bellStand', '#4a3324', '#33231a')
M['iron'] = material('yokeIron', '#2d2b29', 0.5, metallic=0.7)
M['pale'] = material('daisGranite', '#d5d0c5', 0.55, vary='#c6c0b4', vary_scale=14, bump=0.05, bump_scale=120)
M['pavers'] = chequer('floorTiles', '#dcd7cc', '#c6bfb1', scale=9.0, rough=0.5)
M['brass'] = material('brass', '#b8913f', 0.3, vary='#a8823a', vary_scale=20, metallic=1.0)
M['velvet'] = material('ropeVelvet', '#8e1f26', 0.75, sss=0.1)
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))


# ------------------------------------------------------------------ the floor, the dais, the plaque and the rope
bpy.data.objects['turf'].data.materials[0] = M['pavers']        # the tiled floor runs to the tile's edge
D1, D2 = G + 0.045, G + 0.09            # the dais's two steps
bm = bmesh.new()
mbox(bm, -1.08, 1.08, -0.56, 0.56, G - 0.004, D1)
finish('daisStep', bm, M['pale'], bevel=0.006, smooth_sides=False)
bm = bmesh.new()
mbox(bm, -0.98, 0.98, -0.46, 0.46, D1 - 0.004, D2)
finish('dais', bm, M['pale'], bevel=0.006, smooth_sides=False)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, -0.5, (D1 + D2) / 2 - 0.004)) @ Matrix.Rotation(-0.35, 4, 'X') @ Matrix.Diagonal((0.34, 0.012, 0.075, 1)))
finish('plaque', bm, M['brass'], bevel=0.003, smooth_sides=False)
POSTS = [(-0.9, -0.78), (-0.3, -0.84), (0.3, -0.84), (0.9, -0.78)]
for k, (x, y) in enumerate(POSTS):
    lathe(f'stanchion{k}', M['brass'], [(0.055, 0.0), (0.05, 0.015), (0.014, 0.025), (0.012, 0.2), (0.022, 0.215), (0.02, 0.235), (0.0, 0.245)], (x, y, G), segs=24, smooth=True)
for k in range(len(POSTS) - 1):
    (xa, ya), (xb, yb) = POSTS[k], POSTS[k + 1]
    pts = []
    for j in range(13):
        t = j / 12
        pts.append(Vector((xa + (xb - xa) * t, ya + (yb - ya) * t, G + 0.21 - 0.07 * math.sin(math.pi * t))))
    tube(f'rope{k}', M['velvet'], pts, 0.011)

# ------------------------------------------------------------------ the bell, built at a small size about the origin, then set on the dais
BELL_BEFORE = set(bpy.data.objects)
RB = 0.14                       # the lip's radius
HB = RB * 1.57                  # lip to crown (the bell is 0.91 m tall and 1.16 m across the lip)
ZL = 0.055                      # the lip's height above the dais
PROFILE = [(0.0, 0.30), (0.84, 0.07), (0.94, 0.0), (1.0, 0.015), (1.0, 0.06), (0.95, 0.12), (0.86, 0.22), (0.77, 0.36), (0.71, 0.52),
           (0.68, 0.68), (0.66, 0.82), (0.64, 0.9), (0.6, 0.94), (0.47, 0.98), (0.25, 1.0), (0.0, 1.0)]
lathe('libertyBell', M['bellBronze'], [(r * RB, z * HB) for r, z in PROFILE], (0, 0, ZL), segs=96, smooth=True)


def r_at(zf):
    for (r0, z0), (r1, z1) in zip(PROFILE[2:], PROFILE[3:]):
        if z0 <= zf <= z1:
            return r0 + (r1 - r0) * (zf - z0) / max(1e-6, z1 - z0)
    return 0.6


for name, zf in (('lipBand', 0.1), ('lipBand2', 0.135), ('shoulderBand', 0.75), ('shoulderBand2', 0.86), ('crownBand', 0.925)):
    rf, t = r_at(zf), 0.0018
    lathe(name, M['bellBronze'], [(rf * RB - 0.0005, -t), (rf * RB + t, 0.0), (rf * RB - 0.0005, t)], (0, 0, ZL + zf * HB), segs=96, smooth=True)
TH = math.radians(-96.0)        # the side turned to the camera
bm = bmesh.new()                # the lettering between the shoulder's bands
for k in range(70):
    a = TH - 1.5 + 3.0 * k / 69
    for zf in (0.785, 0.822):
        if rng.random() < 0.16:
            continue
        rr = r_at(zf) * RB + 0.0008
        c = Vector((rr * math.cos(a), rr * math.sin(a), ZL + zf * HB))
        m = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.0014, 0.0018 + 0.0012 * rng.random(), 0.0058, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
finish('lettering', bm, M['bellBronze'], smooth_sides=False)


def on_bell(zf, da, out=0.0008):
    a = TH + da
    rr = r_at(zf) * RB + out
    return Vector((rr * math.cos(a), rr * math.sin(a), ZL + zf * HB))


tube('crackDrilled', M['crack'], [on_bell(0.01, 0.12), on_bell(0.12, 0.1), on_bell(0.24, 0.13), on_bell(0.36, 0.11), on_bell(0.48, 0.14), on_bell(0.58, 0.13)], 0.0028)
tube('crackHair', M['crack'], [on_bell(0.58, 0.13), on_bell(0.66, 0.16), on_bell(0.72, 0.15), on_bell(0.79, 0.18)], 0.0009)

ZY = ZL + HB + 0.012            # the yoke's underside
bm = bmesh.new()
prof = [(-0.27, 0.014), (-0.21, 0.0), (0.21, 0.0), (0.27, 0.014), (0.27, 0.046), (0.21, 0.062), (-0.21, 0.062), (-0.27, 0.046)]
add_prism(bm, [bm.verts.new((u, -0.026, ZY + v)) for u, v in prof], [bm.verts.new((u, 0.026, ZY + v)) for u, v in prof])
finish('yoke', bm, M['yoke'], bevel=0.002, smooth_sides=False)
bm = bmesh.new()
for dx in (-0.035, 0.035):      # the iron straps over the yoke to the crown, and the bolts' plates
    mbox(bm, dx - 0.006, dx + 0.006, -0.029, 0.029, ZY + 0.06, ZY + 0.068)
    for dy in (-0.028, 0.028):
        mbox(bm, dx - 0.006, dx + 0.006, dy - 0.002, dy + 0.002, ZL + HB - 0.012, ZY + 0.068)
for dx in (-0.12, 0.12):
    mbox(bm, dx - 0.008, dx + 0.008, -0.028, 0.028, ZY + 0.062, ZY + 0.067)
    for dy in (-0.027, 0.027):
        mbox(bm, dx - 0.007, dx + 0.007, dy - 0.0015, dy + 0.0015, ZY + 0.008, ZY + 0.052)
finish('straps', bm, M['iron'], smooth_sides=False)
bm = bmesh.new()
for sx in (-1, 1):              # the timber stand
    px = sx * 0.235
    mbox(bm, px - 0.017, px + 0.017, -0.02, 0.02, 0.03, ZY)
    mbox(bm, px - 0.03, px + 0.03, -0.11, 0.11, 0.0, 0.03)
    mbox(bm, px - 0.022, px + 0.022, -0.026, 0.026, ZY - 0.012, ZY + 0.002)
    for sy in (-1, 1):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((px, sy * 0.055, 0.09)) @ Matrix.Rotation(sy * 0.7, 4, 'X') @ Matrix.Diagonal((0.016, 0.016, 0.16, 1)))
mbox(bm, -0.25, 0.25, -0.012, 0.012, 0.012, 0.03)          # the sill between the feet
finish('stand', bm, M['stand'], bevel=0.0015, smooth_sides=False)

K = 3.2                          # the bell's size on the tile
SET = Matrix.Translation((0.0, 0.02, D2)) @ Matrix.Scale(K, 4)
for ob in set(bpy.data.objects) - BELL_BEFORE:
    ob.matrix_world = SET @ ob.matrix_world
    for mod in ob.modifiers:
        if mod.type == 'BEVEL':
            mod.width *= K

R = Matrix.Rotation(math.radians(-26.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('liberty-bell')
