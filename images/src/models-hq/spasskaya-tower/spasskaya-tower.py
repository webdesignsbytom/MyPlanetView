# The Spasskaya Tower of the Moscow Kremlin, Russia, in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and kept low, as a museum model, its gate to the camera in the tile's middle: the red brick gate stage with the
# gate arch open through it, its white-stone archivolt, frame and icon over the gate, white string courses, framed
# windows and the arched frieze and balustrade at its top; the white-stone Gothic tier with its pointed niches, its
# corner turrets under white spirelets, its little pinnacles and gables; the clock stage with its white corner shafts
# and pinnacles and the great black clock faces on every side with gold rims, hour marks and hands; the open octagonal
# belfry on its white piers with its bell; the faceted green tent with its gold bands and lucarnes, and the ruby star
# in its gold frame. The Kremlin wall runs off either side in red brick with its swallowtail merlons and their arrow
# slits, the little Tsarskaya Tower on it, to the Senate Tower and the Nabatnaya Tower at its ends under their green
# tents; the blue spruces along it in groups; Lenin's Mausoleum, its red granite steps and black bands; behind the
# wall the Senate's green dome and the Kremlin's trees; before the gate a small fan of dark setts fraying into the
# lawn well inside the rim, the Mausoleum on its own paved base with a light granite kerb, clumps of trees at the
# front corners, and people.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P spasskaya-tower.py -- spasskaya-tower-1024.png 1024 spasskaya-tower.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.034, origin=(0.0, 12.0))             # the tower in the tile's middle
S = PL.S
TY = 12.0                                  # the tower's middle, on the wall's line, metres
A, B, C = 6.8, 6.0, 5.0                    # half widths of the gate stage, the Gothic tier and the clock stage
YW0, YW1, ZWALL = 9.5, 14.5, 12.0          # the wall's front and back, and its top under the merlons
XS, XN = -37.5, 37.8                       # the Senate Tower and the Nabatnaya Tower at the wall's ends
TX0 = 21.0                                 # the Tsarskaya Tower, a little pavilion on the wall

# ------------------------------------------------------------------ materials


def brickwork(name, base, alt, mortar, w=1.4, h=0.55):
    """Brick in courses, w x h metre bricks in two close tones over a slow mottle, the joints a shade darker and
    pressed in, on walls facing either way (the bricks run along x + y, the courses up z)."""
    mat = material(name, base, 0.85, vary=alt, vary_scale=8.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    links = bsdf.inputs['Base Color'].links
    coord, sep, add, comb = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMath'), n.new('ShaderNodeCombineXYZ')
    add.operation = 'ADD'
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    l.new(sep.outputs['X'], add.inputs[0])
    l.new(sep.outputs['Y'], add.inputs[1])
    l.new(add.outputs['Value'], comb.inputs['X'])
    l.new(sep.outputs['Z'], comb.inputs['Y'])
    tex = n.new('ShaderNodeTexBrick')
    tex.offset = 0.5
    l.new(comb.outputs['Vector'], tex.inputs['Vector'])
    tex.inputs['Scale'].default_value = 1.0 / S
    tex.inputs['Brick Width'].default_value = w
    tex.inputs['Row Height'].default_value = h
    tex.inputs['Mortar Size'].default_value = 0.06
    tex.inputs['Color1'].default_value = lin(base)
    if links:
        l.new(links[0].from_socket, tex.inputs['Color1'])
    tex.inputs['Color2'].default_value = lin(alt)
    tex.inputs['Mortar'].default_value = lin(mortar)
    l.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.4
    bump.inputs['Distance'].default_value = 0.002
    l.new(tex.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


BRICK = brickwork('ksBrick', '#8e3c30', '#82372d', '#704338')
WHITE = material('ksWhite', '#f0ece2', 0.6, vary='#e6e0d4', vary_scale=40, bump=0.06, bump_scale=300)
SHADE = material('ksShade', '#d3cdc0', 0.7)
GREEN = material('ksTent', '#3f7a5b', 0.5, vary='#356b4f', vary_scale=30, metallic=0.2)
DIAL = material('ksDial', '#1d2229', 0.4)
RUBY = material('ksRuby', '#a80d1c', 0.25, emission=('#c8101e', 0.9))
DARK = material('ksDark', '#2b2726', 0.95)
GRANITE = material('ksGranite', '#7d3a33', 0.45, vary='#713129', vary_scale=60, bump=0.1, bump_scale=600)
BLACK = material('ksBlack', '#2a2727', 0.35)
CREAM = material('ksCream', '#ecdfc0', 0.8, vary='#e3d4b0', vary_scale=60)
ROOF = material('ksRoof', '#5c6b63', 0.6, vary='#54625a', vary_scale=60)
JOINT = material('ksJoint', '#3f3c39', 0.95)
SETTS = [material(f'ksSett{k}', c, 0.85, vary=v, vary_scale=400, bump=0.3, bump_scale=900)
         for k, (c, v) in enumerate((('#66615b', '#5d5852'), ('#5c5752', '#534e4a'), ('#716b64', '#68625b'), ('#827c74', '#79736b')))]
MATS = {'brick': BRICK, 'white': WHITE, 'shade': SHADE, 'green': GREEN, 'dark': DARK, 'ruby': RUBY, 'gold': M['gold'], 'granite': GRANITE,
        'black': BLACK, 'cream': CREAM, 'roof': ROOF, 'joint': JOINT, 'glass': M['glass'], 'door': M['door']}
MATS.update({f's{k}': m for k, m in enumerate(SETTS)})

# ------------------------------------------------------------------ the ground: Red Square, the lawns by the wall, the Kremlin's gardens
land = Land(base=lambda x, y: 0.0, grass=('#5f9440', '#54873a'), earth='#5c9140', cut='#5a8c3e')
land.build()
K = Kit(PL)


def square(h):
    """A square outline about the tower's middle, h metres from it each way, anticlockwise."""
    return [(-h, TY - h), (h, TY - h), (h, TY + h), (-h, TY + h)]


def faces(h):
    """Each face of the square of half width h: its middle and its outward normal."""
    return [((0.0, TY - h), (0.0, -1.0)), ((h, TY), (1.0, 0.0)), ((0.0, TY + h), (0.0, 1.0)), ((-h, TY), (-1.0, 0.0))]


def octagon(name, mat, prof, z, segs=8):
    """A lathe of eight flat faces about the tower's axis, a face to each side."""
    return lathe(name, mat, [(r * S, h * S) for r, h in prof], (0, 0, 0), segs=segs, matrix=Matrix.Translation(PL.p(0.0, TY, z)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))


# ------------------------------------------------------------------ the gate stage: the arch through it, its white stone, windows and the frieze at its top
ARCH = [(-2.5 * math.cos(math.pi * k / 12), 5.6 + 2.5 * math.sin(math.pi * k / 12)) for k in range(1, 12)]
K.prism_y('brick', TY - A, TY + A, [(-A, 27.0), (-A, -0.3), (-2.5, -0.3), (-2.5, 5.6)] + ARCH + [(2.5, 5.6), (2.5, -0.3), (A, -0.3), (A, 27.0)])
for (fx, fy), (nx, ny) in faces(A):                                   # the white plinth, split at the gate on the front and back
    spans = ((-A - 0.35, -3.3), (3.3, A + 0.35)) if ny else ((-A - 0.35, A + 0.35), )
    for u0, u1 in spans:
        K.relief('white', fx, fy, nx, ny, -0.2, 0.35, [(u0, -0.3), (u1, -0.3), (u1, 1.3), (u0, 1.3)])
for z in (10.2, 15.2, 20.6):
    K.string_course('white', square(A), z, out=0.3, h=0.45)
for (fx, fy), (nx, ny) in faces(A):
    K.arch_frieze(fx + ny * A, fy - nx * A, fx - ny * A, fy + nx * A, 25.4, 9, h=1.1, role='white', recess='shade')
    for u in (-3.3, 3.3):                                             # the framed windows of the gate stage
        for z, h in ((16.2, 2.8), (21.6, 2.4)):
            K.window(fx - ny * u, fy + nx * u, z, 1.2, h, nx, ny, shape='round', frame='white', glass='dark', sill=True, hood='white', bars=False, depth=0.35)
    if nx:
        K.window(fx, fy, 11.4, 1.2, 2.6, nx, ny, shape='round', frame='white', glass='dark', sill=True, hood='white', bars=False, depth=0.35)
    K.window(fx, fy, 21.6, 1.2, 2.4, nx, ny, shape='round', frame='white', glass='dark', sill=True, hood='white', bars=False, depth=0.35)
K.band('white', square(A), 25.6, 27.0, 0.4)
K.parapet([(-A - 0.2, TY - A - 0.2), (A + 0.2, TY - A - 0.2), (A + 0.2, TY + A + 0.2), (-A - 0.2, TY + A + 0.2)], 27.0, closed=True, h=1.1, spacing=0.7,
          role='white')
for yf, ny in ((TY - A, -1.0), (TY + A, 1.0)):                        # the gate's archivolt and its frame, on both sides
    ring = [(-3.3, -0.3), (-2.5, -0.3), (-2.5, 5.6)] + ARCH + [(2.5, 5.6), (2.5, -0.3), (3.3, -0.3), (3.3, 5.6)]
    ring += [(3.3 * math.cos(math.pi * k / 12), 5.6 + 3.3 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(-3.3, 5.6)]
    K.relief('white', 0.0, yf, 0.0, ny, -0.2, 0.3, ring)
    for u0, u1, z0, z1 in ((-4.4, -3.8, -0.3, 9.8), (3.8, 4.4, -0.3, 9.8), (-4.4, 4.4, 9.2, 9.8)):
        K.relief('white', 0.0, yf, 0.0, ny, -0.2, 0.25, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
K.relief('white', 0.0, TY - A, 0.0, -1.0, -0.2, 0.45, [(-1.9, 10.9), (1.9, 10.9), (1.9, 14.9), (-1.9, 14.9)])   # the icon over the gate, under its canopy
K.relief('gold', 0.0, TY - A, 0.0, -1.0, -0.2, 0.52, [(-1.45, 11.3), (1.45, 11.3), (1.45, 14.5), (-1.45, 14.5)])
K.relief('dark', 0.0, TY - A, 0.0, -1.0, -0.2, 0.58, [(-1.15, 11.6), (1.15, 11.6), (1.15, 14.2), (-1.15, 14.2)])
K.relief('white', 0.0, TY - A, 0.0, -1.0, -0.2, 0.8, [(-2.4, 14.9), (2.4, 14.9), (2.4, 15.3), (0.0, 16.6), (-2.4, 15.3)])

# ------------------------------------------------------------------ the white-stone Gothic tier: niches, corner turrets and spirelets, pinnacles and gables
K.box('brick', -B, TY - B, B, TY + B, 27.0, 36.0)
SB = square(B)
for (ax, ay), (bx, by) in zip(SB, SB[1:] + SB[:1]):
    K.row('white', ax, ay, bx, by, 3, 28.0, 1.9, 6.4, 'pointed', 0.5)
    K.row('shade', ax, ay, bx, by, 3, 28.4, 1.3, 5.7, 'pointed', 0.62)
K.band('white', SB, 35.3, 36.0, 0.4)
for (fx, fy), (nx, ny) in faces(B):
    for u in (-2.6, 2.6):
        K.pinnacle(fx - ny * u + nx * 0.2, fy + nx * u + ny * 0.2, 36.0, 3.4, 0.6, shaft='white', top='white')
    K.relief('white', fx, fy, nx, ny, -0.2, 0.3, [(-1.5, 36.0), (1.5, 36.0), (0.5, 37.4), (0.0, 38.6), (-0.5, 37.4)])
for sx in (-1, 1):
    for sy in (-1, 1):
        lathe(f'ksTurret{sx:+d}{sy:+d}', WHITE, [(0.0, 0.0), (1.1 * S, 0.0), (1.1 * S, 9.0 * S), (1.4 * S, 9.0 * S), (1.4 * S, 9.6 * S), (0.0, 9.6 * S)],
              PL.p(sx * B, TY + sy * B, 27.0), segs=8)
        K.spire(sx * B, TY + sy * B, 36.6, 1.3, 6.2, WHITE, sides=8, finial='ball', finial_mat=M['gold'], bands=(0.35, ), band_mat=WHITE,
                name=f'ksTurretSpire{sx:+d}{sy:+d}')

# ------------------------------------------------------------------ the clock stage: its white corner shafts and pinnacles, the four clocks
K.box('brick', -C, TY - C, C, TY + C, 36.0, 47.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('white', sx * C - 0.5, TY + sy * C - 0.5, sx * C + 0.5, TY + sy * C + 0.5, 36.0, 47.0)
        K.pinnacle(sx * C, TY + sy * C, 47.0, 4.8, 1.0, shaft='white', top='white')
K.band('white', square(C), 46.3, 47.0, 0.35)
for k, ((fx, fy), (nx, ny)) in enumerate(faces(C)):
    c = PL.p(fx + nx * 0.05, fy + ny * 0.05, 41.4)
    q = Vector((nx, ny, 0.0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'ksDial{k}', DIAL, 3.05 * S, 0.25 * S, (0, 0, 0), segs=48, matrix=Matrix.Translation(c) @ q)
    annulus(f'ksDialRim{k}', M['gold'], 3.45 * S, 3.0 * S, 0.0, 0.42 * S, segs=48, matrix=Matrix.Translation(c) @ q)
    tx, ty = -ny, nx
    for j in range(12):                                               # the hour marks
        a = 2 * math.pi * j / 12
        p0, p1 = [PL.p(fx + nx * 0.36 + tx * r * math.cos(a), fy + ny * 0.36 + ty * r * math.cos(a), 41.4 + r * math.sin(a)) for r in (2.1, 2.75)]
        bar(f'ksMark{k}_{j}', M['gold'], p0, p1, (0.42 if j % 3 == 0 else 0.28) * S)
    for length, a, w in ((1.7, 0.6, 0.34), (2.5, 2.2, 0.24)):          # the hands
        bar(f'ksHand{k}_{length:.0f}', M['gold'], PL.p(fx + nx * 0.42, fy + ny * 0.42, 41.4),
            PL.p(fx + nx * 0.42 + tx * length * math.cos(a), fy + ny * 0.42 + ty * length * math.cos(a), 41.4 + length * math.sin(a)), w * S)

# ------------------------------------------------------------------ the open belfry, the green tent with its bands and lucarnes, the star
octagon('ksBelfryFloor', WHITE, [(0.0, 0.0), (5.0, 0.0), (5.0, 0.8), (0.0, 0.8)], 47.0)
RING = [(4.4 * math.cos(math.pi / 8 + math.pi * k / 4), TY + 4.4 * math.sin(math.pi / 8 + math.pi * k / 4)) for k in range(9)]
for k, (x, y) in enumerate(RING[:8]):
    cylinder(f'ksBelfryPier{k}', WHITE, 0.5 * S, 3.0 * S, PL.p(x, y, 47.8), segs=8)
arcade_path('ksBelfryArches', WHITE, [PL.xy(x, y) for x, y in RING], 0.6 * S, PL.p(0.0, 0.0, 50.6).z, 3.4 * S, 1.6 * S, inward=True,
            closed_center=PL.xy(0.0, TY))
lathe('ksBell', M['bronze'], [(1.5 * S, 0.0), (1.1 * S, 1.3 * S), (0.0, 1.9 * S)], PL.p(0.0, TY, 48.4), segs=16, smooth=True)
octagon('ksBelfryCornice', WHITE, [(0.0, 0.0), (5.1, 0.0), (5.1, 0.6), (0.0, 0.6)], 54.0)
T0, T1, TR = 54.6, 67.0, 4.7                                         # the tent's foot, its tip and its radius at the foot


def tent_r(z):
    return TR - (TR - 0.35) * (z - T0) / (T1 - T0)


octagon('ksTent', GREEN, [(TR, 0.0), (TR, 0.3), (0.35, T1 - T0), (0.0, T1 - T0)], T0)
for zb in (58.6, 62.6):
    rb = tent_r(zb) + 0.12
    octagon(f'ksTentBand{zb:.0f}', M['gold'], [(0.0, 0.0), (rb, 0.0), (rb, 0.35), (0.0, 0.35)], zb)
for k in range(4):                                                    # the lucarnes, one to each side
    a = math.pi * k / 2
    ap = tent_r(56.4) * math.cos(math.pi / 8) - 0.15
    K.dormer(ap * math.cos(a), TY + ap * math.sin(a), 56.4, 1.1, 1.7, math.cos(a), math.sin(a), wall='white', roof='green', glass='dark', out=1.1)
lathe('ksTentBall', M['gold'], [(0.0, 0.0), (0.6 * S, 0.25 * S), (0.6 * S, 0.75 * S), (0.0, 1.0 * S)], PL.p(0.0, TY, T1 - 0.3), segs=16, smooth=True)
cylinder('ksStarStem', M['gold'], 0.18 * S, 1.2 * S, PL.p(0.0, TY, T1 + 0.6), segs=8)
STAR = [(math.cos(math.pi / 2 + math.pi * k / 5) * (1.9 if k % 2 == 0 else 0.78), 69.7 + math.sin(math.pi / 2 + math.pi * k / 5) * (1.9 if k % 2 == 0 else 0.78))
        for k in range(10)]
K.relief('ruby', 0.0, TY, 0.0, -1.0, -0.35, 0.35, STAR)
K.relief('gold', 0.0, TY, 0.0, -1.0, -0.22, 0.22, [(u * 1.14, 69.7 + (z - 69.7) * 1.14) for u, z in STAR])

# ------------------------------------------------------------------ the Kremlin wall, its swallowtail merlons, the Tsarskaya Tower on it
FORK = [(-1.0, 0.0), (1.0, 0.0), (1.0, 2.6), (0.55, 2.6), (0.0, 1.6), (-0.55, 2.6), (-1.0, 2.6)]
for x0, x1 in ((XS + 4.2, -A), (A, XN - 3.8)):
    K.box('brick', x0, YW0, x1, YW1, -0.3, ZWALL)
    K.box('brick', x0, YW0 - 0.35, x1, YW1, -0.3, 1.2)                   # the batter at its foot
    K.box('brick', x0, YW1 - 0.6, x1, YW1, ZWALL, ZWALL + 1.1)            # the low parapet behind the wall walk
    n = int((x1 - x0 - 1.0) / 3.0)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        if abs(x - TX0) < 3.2:                                            # under the Tsarskaya Tower
            continue
        K.relief('brick', x, YW0 + 0.4, 0.0, -1.0, -0.4, 0.4, [(u, ZWALL + z) for u, z in FORK])
        K.opening('dark', x, YW0, ZWALL + 0.45, 0.22, 0.95, 0.0, -1.0, 'rect', 0.12)
K.box('brick', TX0 - 2.4, YW0 - 0.5, TX0 + 2.4, YW0 + 4.3, ZWALL, ZWALL + 2.4)
K.band('white', [(TX0 - 2.4, YW0 - 0.5), (TX0 + 2.4, YW0 - 0.5), (TX0 + 2.4, YW0 + 4.3), (TX0 - 2.4, YW0 + 4.3)], ZWALL + 2.0, ZWALL + 2.4, 0.2)
TC = (TX0, YW0 + 1.9)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('white', TC[0] + sx * 1.9 - 0.3, TC[1] + sy * 1.9 - 0.3, TC[0] + sx * 1.9 + 0.3, TC[1] + sy * 1.9 + 0.3, ZWALL + 2.4, ZWALL + 5.6)
        K.spire(TC[0] + sx * 2.3, TC[1] + sy * 2.3, ZWALL + 5.9, 0.45, 2.4, GREEN, sides=8, finial='ball', finial_mat=M['gold'], name=f'ksTsarCorner{sx:+d}{sy:+d}')
K.band('white', [(TC[0] - 2.2, TC[1] - 2.2), (TC[0] + 2.2, TC[1] - 2.2), (TC[0] + 2.2, TC[1] + 2.2), (TC[0] - 2.2, TC[1] + 2.2)], ZWALL + 5.4, ZWALL + 5.9, 0.35)
for (fx, fy), (nx, ny) in (((TC[0], TC[1] - 2.2), (0.0, -1.0)), ((TC[0] + 2.2, TC[1]), (1.0, 0.0))):   # the arches between its pillars
    K.relief('white', fx, fy, nx, ny, -0.3, 0.3, [(u, ZWALL + 2.4 + z) for u, z in K.arch_band(4.4, 3.5, 3.2, 2.9, 'round')])
lathe('ksTsarTent', GREEN, [(2.8 * S, 0.0), (2.8 * S, 0.2 * S), (0.15 * S, 5.6 * S), (0.0, 5.6 * S)], PL.p(TC[0], TC[1], ZWALL + 5.9), segs=8)
lathe('ksTsarBall', M['gold'], [(0.0, 0.0), (0.4 * S, 0.2 * S), (0.4 * S, 0.55 * S), (0.0, 0.8 * S)], PL.p(TC[0], TC[1], ZWALL + 11.3), segs=12, smooth=True)


# ------------------------------------------------------------------ the Senate Tower and the Nabatnaya Tower at the wall's ends
def end_tower(x, h, top, w, name):
    """A Kremlin wall tower: its brick body, the corbelled crown with merlons, then its upper stage and tent."""
    out = [(x - w, TY - w), (x + w, TY - w), (x + w, TY + w), (x - w, TY + w)]
    K.box('brick', x - w, TY - w, x + w, TY + w, -0.3, h)
    K.band('brick', out, -0.3, 1.4, 0.35)
    K.band('brick', out, h - 1.2, h, 0.45)
    for (ax, ay), (bx, by) in zip(out, out[1:] + out[:1]):
        length = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / length, (ax - bx) / length
        n = max(2, round(length / 2.8))
        for k in range(n):
            t = (k + 0.5) / n
            K.relief('brick', ax + (bx - ax) * t - nx * 0.05, ay + (by - ay) * t - ny * 0.05, nx, ny, -0.4, 0.4, [(u * 0.85, h + z) for u, z in FORK])
        K.window(ax + (bx - ax) * 0.5, ay + (by - ay) * 0.5, h - 7.0, 0.9, 2.0, nx, ny, shape='round', frame='white', glass='dark', sill=False, bars=False, depth=0.3)
        K.opening('dark', ax + (bx - ax) * 0.5, ay + (by - ay) * 0.5, 4.0, 0.3, 1.2, nx, ny, 'rect', 0.2)
    if top == 'square':                                               # the Senate Tower: a square upper stage and a four-sided tent
        K.box('brick', x - w + 1.2, TY - w + 1.2, x + w - 1.2, TY + w - 1.2, h, h + 4.2)
        K.band('white', [(x - w + 1.2, TY - w + 1.2), (x + w - 1.2, TY - w + 1.2), (x + w - 1.2, TY + w - 1.2), (x - w + 1.2, TY + w - 1.2)],
               h + 3.8, h + 4.2, 0.25)
        K.hip('green', x - w + 1.2, TY - w + 1.2, x + w - 1.2, TY + w - 1.2, h + 4.2, 11.5, over=0.35)
        tip = h + 15.7
    else:                                                             # the Nabatnaya Tower: an octagonal lookout and an eight-sided tent
        lathe(f'{name}Lookout', BRICK, [(0.0, 0.0), (3.0 * S, 0.0), (3.0 * S, 4.0 * S), (0.0, 4.0 * S)], PL.p(x, TY, h), segs=8)
        for k in range(4):
            a = math.pi / 8 + math.pi * k / 2
            K.opening('dark', x + 2.8 * math.cos(a), TY + 2.8 * math.sin(a), h + 1.0, 1.0, 2.2, math.cos(a), math.sin(a), 'round', 0.3)
        lathe(f'{name}Cornice', WHITE, [(0.0, 0.0), (3.3 * S, 0.0), (3.3 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(x, TY, h + 4.0), segs=8)
        lathe(f'{name}Tent', GREEN, [(3.4 * S, 0.0), (3.4 * S, 0.2 * S), (0.2 * S, 10.5 * S), (0.0, 10.5 * S)], PL.p(x, TY, h + 4.4), segs=8)
        tip = h + 14.9
    lathe(f'{name}Ball', M['gold'], [(0.0, 0.0), (0.45 * S, 0.2 * S), (0.45 * S, 0.6 * S), (0.0, 0.85 * S)], PL.p(x, TY, tip - 0.2), segs=12, smooth=True)
    cylinder(f'{name}Vane', M['gold'], 0.1 * S, 1.8 * S, PL.p(x, TY, tip + 0.5), segs=6)


end_tower(XS, 20.0, 'square', 4.2, 'ksSenateTower')
end_tower(XN, 19.0, 'octagon', 3.8, 'ksNabatnaya')

# ------------------------------------------------------------------ Lenin's Mausoleum: red granite steps, black bands, the portico on top
MX = -23.0
K.box('granite', MX - 8.0, -1.5, MX + 8.0, 6.5, -0.3, 2.6)
K.box('black', MX - 8.15, -1.65, MX + 8.15, 6.65, 2.6, 3.2)
K.box('granite', MX - 6.4, -0.7, MX + 6.4, 5.7, 3.2, 5.0)
K.box('granite', MX - 4.4, 0.1, MX + 4.4, 4.9, 5.0, 6.3)
K.box('black', MX - 4.5, 0.0, MX + 4.5, 5.0, 6.3, 6.7)
for k in range(7):                                                    # the portico's pillars, front and back
    x = MX - 2.9 + 0.97 * k
    for y in (0.8, 4.2):
        K.box('granite', x - 0.22, y - 0.22, x + 0.22, y + 0.22, 6.7, 8.8)
for y in (1.65, 2.5, 3.35):
    for x in (MX - 2.9, MX + 2.9):
        K.box('granite', x - 0.22, y - 0.22, x + 0.22, y + 0.22, 6.7, 8.8)
K.box('granite', MX - 3.4, 0.4, MX + 3.4, 4.6, 8.8, 9.5)
K.opening('dark', MX, -1.5, 0.0, 1.8, 2.2, 0.0, -1.0, 'rect', 0.4)

# ------------------------------------------------------------------ behind the wall: the Senate's palace and its green dome
SX0, SY0, SX1, SY1 = -31.0, 24.0, -11.0, 33.0
K.box('cream', SX0, SY0, SX1, SY1, -0.3, 15.0)
K.band('white', [(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)], 14.3, 15.0, 0.45)
K.pilasters(SX0, SY0, SX1, SY0, 8, 1.0, 14.3, w=0.7, out=0.25, role='white', capitals=False)
for k in range(8):
    x = SX0 + (SX1 - SX0) * (k + 0.5) / 8
    for z in (3.0, 8.6):
        K.window(x, SY0, z, 1.2, 2.4, 0.0, -1.0, frame='white', glass='glass', sill=True, bars=False, depth=0.3)
K.hip('roof', SX0, SY0, SX1, SY1, 15.0, 3.2, over=0.4)
DCX, DCY = (SX0 + SX1) / 2, SY0 + 4.8
lathe('ksSenateDrum', CREAM, [(0.0, 0.0), (4.4 * S, 0.0), (4.4 * S, 4.4 * S), (0.0, 4.4 * S)], PL.p(DCX, DCY, 15.0), segs=24)
lathe('ksSenateDrumCornice', WHITE, [(0.0, 0.0), (4.8 * S, 0.0), (4.8 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(DCX, DCY, 19.2), segs=24)
lathe('ksSenateDome', GREEN, [(4.6 * S, 0.0), (4.45 * S, 1.2 * S), (3.8 * S, 2.5 * S), (2.5 * S, 3.6 * S), (0.8 * S, 4.3 * S), (0.0, 4.4 * S)],
      PL.p(DCX, DCY, 19.7), segs=32, smooth=True)
lathe('ksSenateLantern', WHITE, [(0.0, 0.0), (0.9 * S, 0.0), (0.9 * S, 1.8 * S), (0.0, 1.8 * S)], PL.p(DCX, DCY, 23.9), segs=12)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.window(DCX + 4.4 * math.cos(a), DCY + 4.4 * math.sin(a), 16.0, 0.8, 2.2, math.cos(a), math.sin(a), shape='round', frame='white', glass='glass',
             sill=False, bars=False, depth=0.3)


# ------------------------------------------------------------------ before the gate: a small fan of setts, the Mausoleum's own paved base
def built(x, y, pad=0.0):
    """Whether (x, y) metres falls on a building or the wall."""
    rects = [(-A, TY - A, A, TY + A), (XS + 4.2, YW0 - 0.4, XN - 3.8, YW1), (XS - 4.6, TY - 4.6, XS + 4.6, TY + 4.6), (XN - 4.2, TY - 4.2, XN + 4.2, TY + 4.2),
             (MX - 8.2, -1.7, MX + 8.2, 6.7), (SX0, SY0, SX1, SY1)]
    return any(x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad for x0, y0, x1, y1 in rects)


def apron(x, y):
    """Metres inside the fan of setts before the gate (below 0 outside): it opens out from the gate stage to AF."""
    return min(7.0 + 0.5 * (TY - A - y) - abs(x), y - AF)


CELL, X0, Y0 = 1.2, -49.2, 5.4
AF = -16.0                                                            # the fan's front edge, metres
MB = (-33.6, -4.2, -12.0, 7.8)                                        # the Mausoleum's paved base, on the setts' grid
rng = random.Random(1491)
PAVED = set()
for i in range(82):
    for j in range(-16, 22):
        x0, y1 = X0 + CELL * i, Y0 - CELL * j
        x1, y0 = x0 + CELL, y1 - CELL
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if MB[0] < cx < MB[2] and MB[1] < cy < MB[3]:
            ring = min(cx - MB[0], MB[2] - cx, cy - MB[1], MB[3] - cy) < CELL
            tone = 's3' if ring else f's{rng.randrange(3)}'
        elif j < 0:
            if not (-2.4 <= cx <= 2.4 and cy < 24.0):                    # through the gate only
                continue
            tone = f's{rng.randrange(3)}'
        else:
            f = apron(cx, cy)
            if f < -1.0 or rng.random() < sst(3.0, -1.0, f) * (0.75 + 0.5 * rng.random()):
                continue
            tone = f's{rng.randrange(3)}'
        PAVED.add((i, j))
        K.box('joint', x0, y0, x1, y1, -0.2, 0.03)
        top = 0.08 + 0.03 * rng.random()
        cut = rng.random()
        if tone == 's3' or cut < 0.62:                                    # a whole sett, else two halves either way
            K.box(tone, x0 + 0.07, y0 + 0.07, x1 - 0.07, y1 - 0.07, -0.1, top)
        elif cut < 0.81:
            for h in (0, 1):
                K.box(f's{rng.randrange(3)}', x0 + 0.06 + 0.6 * h, y0 + 0.07, x0 + 0.6 * (h + 1) - 0.06, y1 - 0.07, -0.1, top)
        else:
            for h in (0, 1):
                K.box(f's{rng.randrange(3)}', x0 + 0.07, y0 + 0.06 + 0.6 * h, x1 - 0.07, y0 + 0.6 * (h + 1) - 0.06, -0.1, top)
K.build(MATS, 'ks')


def lawn(x, y):
    """Above 0 on the lawns: clear of the paving, the buildings and the wall (tile units in)."""
    X, Y = x / S + PL.ox, y / S + PL.oy
    if (int(math.floor((X - X0) / CELL)), int(math.floor((Y0 - Y) / CELL))) in PAVED or built(X, Y, 1.0):
        return -1.0
    return min((PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02, 1.0)


# ------------------------------------------------------------------ the blue spruces along the wall, the Kremlin's trees, the clumps at the front, the grass
for k, (cx, r) in enumerate(((-11.0, 4.0), (11.5, 4.5), (20.5, 4.5), (31.0, 4.5))):
    tx, ty = PL.xy(cx, 5.2)
    wood(land, lambda x, y, tx=tx, ty=ty, r=r: min(1.0 - math.hypot(x - tx, (y - ty) * 1.4) / (r * S), (y / S + PL.oy - 1.8) * S / 0.01, lawn(x, y)),
         kind='conifer', size=0.075, density=3.0, cap=10, gaps=0.02, edge=0.02, seed=210 + k, colours=('#4e7774', '#5b8582', '#44696a'))
for k, (cx, cy, r) in enumerate(((6.0, 30.0, 7.0), (25.0, 27.0, 6.5), (-4.0, 41.0, 4.5), (36.0, 22.0, 4.0), (33.0, 31.0, 5.0), (18.0, 38.0, 4.5),
                                 (-18.0, 42.0, 5.0), (8.0, 47.0, 4.5))):
    tx, ty = PL.xy(cx, cy)
    wood(land, lambda x, y, tx=tx, ty=ty, r=r: min(1.0 - math.hypot(x - tx, y - ty) / (r * S), lawn(x, y)), kind='broadleaf', size=0.065,
         density=3.0, cap=12, gaps=0.02, edge=0.02, seed=230 + k, colours=('#4a7634', '#55803a', '#5e8a3e'))
for k, (cx, cy, r) in enumerate(((-17.0, -22.0, 5.0), (25.0, -14.0, 5.5))):     # the two clumps at the front corners
    tx, ty = PL.xy(cx, cy)
    wood(land, lambda x, y, tx=tx, ty=ty, r=r: min(1.0 - math.hypot(x - tx, y - ty) / (r * S), lawn(x, y)), kind='broadleaf', size=0.075,
         density=3.0, cap=16, gaps=0.02, edge=0.02, seed=250 + k, colours=('#4a7634', '#55803a', '#5e8a3e'))
grass_drifts(land, lawn, size=0.028, cap=2600, seed=71, density=12.0, colours=('#57893a', '#629640', '#4d7d33'))
grass_drifts(land, lambda x, y: min(lawn(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.018, cap=1200, seed=73, density=25.0,
             colours=('#57893a', '#629640', '#4d7d33'))                 # short tufts out to the rim and between the last setts

# ------------------------------------------------------------------ people on the setts before the gate and by the Mausoleum
SPOTS = [(-5.0, -3.0), (4.0, -5.5), (-8.5, -9.0), (8.5, -11.0), (-2.0, -13.5), (10.0, -3.5), (-3.5, -8.0), (11.0, -12.0), (1.5, 2.5),
         (-20.0, -3.4), (-27.0, -3.0)]
K.people([(x, y, 0.11) for x, y in SPOTS], PL.people_scale(1.5), seed=1491)
R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the gate to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('spasskaya-tower')
