# Tōdai-ji in the high-quality look (hq.py), laid out in metres (its courtyard drawn smaller, to fit):
# the Great Buddha Hall, the largest wooden building in the world, on its stone platform: white walls
# between ochre-red posts, the doors open in the middle, the pent roof round the lower storey with the
# curved karahafu gable rising over the window through which the Buddha's face is shown; the upper
# storey under its bracket sets and the great hip-and-gable roof of dark tiles, its gables dark with gilt
# fittings and the golden shibi at the ridge's ends. The octagonal bronze lantern in front on the stone
# path, the gravel courtyard inside the vermilion cloister, the middle gate on the south side, pines,
# the lawn outside, the deer of Nara and people.
# Run: blender -b --factory-startup -P nara.py -- nara-1024.png 1024 nara.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(752)
M['plaster'] = material('naraPlaster', '#f1ede3', 0.8, vary='#e7e2d6', vary_scale=18, bump=0.05, bump_scale=200)
M['post'] = material('naraPost', '#a04a2c', 0.7, vary='#93432a', vary_scale=24, bump=0.05, bump_scale=200)
M['vermilion'] = material('naraVermilion', '#c8442b', 0.6, vary='#b93c27', vary_scale=24)
M['tile'] = banded(material('naraTile', '#4b4f55', 0.55, vary='#43474d', vary_scale=10, coat=0.3), 'Z', 140.0, strength=0.4)
M['gableWood'] = material('naraGable', '#4f3426', 0.7, vary='#452d21', vary_scale=20)
M['gilt'] = material('naraGilt', '#c79a3a', 0.35, metallic=0.6)
M['brackets'] = striped('naraBrackets', ['#a04a2c', '#e9e4d8', '#a04a2c', '#8e3f25'], 'Z', 120.0, rough=0.6)
M['platform'] = masonry('naraPlatform', '#a9a396', '#8a8579', scale=90, rough=0.85, vary='#9d978a')
M['gravelN'] = material('naraGravel', '#d4d0c5', 0.9, vary='#c8c3b7', vary_scale=60, bump=0.3, bump_scale=400)
M['path'] = masonry('naraPath', '#b1ab9e', '#918b7f', scale=120, rough=0.85, vary='#a59f92')
M['inside'] = material('naraInside', '#2a1f19', 0.85)
M['lattice'] = material('naraLattice', '#3d6a4f', 0.7)
M['bronzeN'] = material('naraBronze', '#5c5a45', 0.45, metallic=0.6, vary='#4d4c3a', vary_scale=20)
M['deer'] = material('naraDeer', '#a5703f', 0.8)
M['deerWhite'] = material('naraDeerWhite', '#efe7d8', 0.8)
M['pine'] = material('naraPine', '#2e5a36', 0.85, vary='#386a40', vary_scale=14, bump=0.3, bump_scale=90)

S = 0.0205              # metres to the tile's units
YO = 2.0
Z0 = G + 0.0015


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ roofs: curved tiled hips, a pent roof's lower part only, the karahafu
def roof_point(t, edge, u, w, d, ridge, h, z0, kick, cx=0.0, cy=0.0):
    """A point on a hipped roof: t from the eave (0) to the ridge (1); edge 0..3 (front, right, back,
    left); u along that edge, -1 to 1. Its slopes curve gently hollow and its corners turn up a little."""
    hw = w / 2 - (w / 2 - ridge / 2) * t
    hd = max(0.3, d / 2 * (1 - t))
    z = z0 + h * t ** 1.35 + kick * (1 - t) ** 3 * abs(u) ** 3
    q = (Vector((u * hw, -hd, z)), Vector((hw, u * hd, z)), Vector((-u * hw, hd, z)), Vector((-hw, -u * hd, z)))[edge]
    return q + Vector((cx, cy, 0))


def jp_roof(name, z0, w, d, ridge, h, kick, t_max=1.0, gabled=False, cx=0.0, cy=0.0, shibi=True):
    NU, NT = 16, 14
    bm = bmesh.new()
    rings = []
    for i in range(NT + 1):
        t = t_max * i / NT
        ring = []
        for e in range(4):
            for j in range(NU):
                q = roof_point(t, e, -1 + 2 * j / NU, w, d, ridge, h, z0, kick, cx, cy)
                ring.append(bm.verts.new(P(q.x, q.y, q.z)))
        rings.append(ring)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    finish(name, bm, M['tile'], smooth_all=True)
    rolls = bmesh.new()
    for e in (0, 2):
        count = int(w / 1.5)
        for j in range(count):
            u = -0.97 + 1.94 * (j + 0.5) / count
            pts = [roof_point(t_max * i / 8, e, u, w, d, ridge, h, z0 + 0.22, kick, cx, cy) for i in range(9)]
            for p0, p1 in zip(pts, pts[1:]):
                a, b = P(p0.x, p0.y, p0.z), P(p1.x, p1.y, p1.z)
                dv = b - a
                if dv.length < 1e-6:
                    continue
                rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                bmesh.ops.create_cone(rolls, cap_ends=True, segments=6, radius1=0.22 * S, radius2=0.22 * S, depth=dv.length, matrix=Matrix.Translation((a + b) / 2) @ rot)
    finish(name + 'Rolls', rolls, M['tile'], smooth_all=True)
    if t_max < 1.0:
        return
    top = z0 + h
    box(name + 'Ridge', M['tile'], P(cx, cy, top + 0.7), (ridge * S, 1.3 * S, 1.8 * S), bevel=0.001)
    for sx in (-1, 1):
        if shibi:
            # the golden shibi: a fish's tail standing at each end of the ridge
            prof = [(1.3, 0.0), (1.5, 1.2), (1.2, 2.6), (1.5, 3.6), (1.9, 4.3), (0.0, 4.6)]
            lathe(f'{name}Shibi{sx}', M['gilt'], [(r * S, z * S) for r, z in prof], P(cx + sx * (ridge / 2 - 0.6), cy, top + 1.4), segs=12, smooth=True, sy=0.35)
        if gabled:
            tg = 0.42
            q0 = roof_point(tg, 1 if sx > 0 else 3, 1.0, w, d, ridge, h, z0, kick, cx, cy)
            q1 = roof_point(tg, 1 if sx > 0 else 3, -1.0, w, d, ridge, h, z0, kick, cx, cy)
            x = cx + sx * (ridge / 2 - 0.5)
            gb = bmesh.new()
            tri = [(q0.y, q0.z), (q1.y, q1.z), (cy, top + 0.3)]
            add_prism(gb, [gb.verts.new(P(x, y, z)) for y, z in tri], [gb.verts.new(P(x - sx * 0.5, y, z)) for y, z in tri])
            finish(f'{name}Gable{sx}', gb, M['gableWood'], smooth_sides=False)
            # the gilt ornament hanging at the gable's apex
            lathe(f'{name}Gegyo{sx}', M['gilt'], [(0.0, 0.0), (1.0 * S, 0.5 * S), (0.7 * S, 1.6 * S), (0.0, 2.2 * S)], P(x + sx * 0.12, cy, top - 2.6), segs=12, smooth=True, sx=0.25)


def posts_ring(name, x0, x1, y0, y1, z0, z1, nx, ny, r=0.6, mat=None):
    bm = bmesh.new()
    pts = set()
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        pts.add((round(x, 3), y0))
        pts.add((round(x, 3), y1))
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        pts.add((x0, round(y, 3)))
        pts.add((x1, round(y, 3)))
    for x, y in pts:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r * S, radius2=r * 0.92 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))
    return finish(name, bm, mat or M['post'], smooth_all=True)


# ------------------------------------------------------------------ the Great Buddha Hall
HY = 14.0               # the hall's middle
W, D = 57.0, 46.0
PZ = 1.6                # the platform's top
box('hallPlatform', M['platform'], P(0, HY, PZ / 2 - 0.1), ((W + 10) * S, (D + 8) * S, (PZ + 0.2) * S), bevel=0.0008)
prof = [(HY - D / 2 - 7.5, -0.1)]
for k in range(6):
    prof += [(HY - D / 2 - 7.5 + 0.6 * k, PZ * (k + 1) / 6), (HY - D / 2 - 7.5 + 0.6 * (k + 1), PZ * (k + 1) / 6)]
prof += [(HY - D / 2 - 3.5, PZ), (HY - D / 2 - 3.5, -0.1)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(-7.0, y, z)) for y, z in prof], [bm.verts.new(P(7.0, y, z)) for y, z in prof])
finish('hallSteps', bm, M['platform'], smooth_sides=False)
# the lower storey: white walls, posts, a tie beam; the doors in the middle bays
LZ = 13.0
box('lowerWall', M['plaster'], P(0, HY, (PZ + LZ) / 2), ((W - 3.0) * S, (D - 3.0) * S, (LZ - PZ) * S), bevel=0)
posts_ring('lowerPosts', -(W - 2.6) / 2, (W - 2.6) / 2, HY - (D - 2.6) / 2, HY + (D - 2.6) / 2, PZ, LZ, 7, 6)
for z in (PZ + 4.0, LZ - 1.4):
    box(f'lowerBeamF{z:.0f}', M['post'], P(0, HY - (D - 2.6) / 2, z), ((W - 2.0) * S, 0.9 * S, 0.9 * S), bevel=0)
DOORS = []
bay = (W - 2.6) / 7
for i in range(7):
    x = -(W - 2.6) / 2 + bay * (i + 0.5)
    c = P(x, HY - (D - 3.0) / 2 - 0.03, PZ)
    if i == 3:
        DOORS.append((c.x, c.y, c.z, 5.4 * S, 7.6 * S, (0, -1), 'rect'))
    elif i in (2, 4):
        box(f'door{i}', M['post'], c + Vector((0, -0.05 * S, 3.6 * S)), (5.2 * S, 0.3 * S, 7.2 * S), bevel=0)
windows('doorway', M['inside'], DOORS, depth=0.3 * S)
# the pent roof round the lower storey, and the karahafu rising over the middle
jp_roof('pentRoof', LZ - 0.2, W + 7.0, D + 7.0, W - D + 4.0, 10.0, 0.9, t_max=0.42, cy=HY)
UW, UD = W - 13.0, D - 13.0     # the upper storey's walls
UZ0, UZ1 = LZ + 1.0, 27.0
box('upperWall', M['plaster'], P(0, HY, (UZ0 + UZ1) / 2), (UW * S, UD * S, (UZ1 - UZ0) * S), bevel=0)
posts_ring('upperPosts', -UW / 2 - 0.2, UW / 2 + 0.2, HY - UD / 2 - 0.2, HY + UD / 2 + 0.2, UZ0, UZ1, 7, 6, r=0.5)
box('upperBeam', M['post'], P(0, HY - UD / 2 - 0.2, UZ1 - 1.2), ((UW + 1.0) * S, 0.8 * S, 0.9 * S), bevel=0)
box('brackets', M['brackets'], P(0, HY, UZ1 + 0.8), ((UW + 3.5) * S, (UD + 3.5) * S, 2.4 * S), bevel=0)
# the karahafu: its roof a bell-shaped curve in front, run back into the upper wall; the window beneath
KW, KB, KH = 11.0, 13.0, 6.2     # half-width, the curve's foot (the pent roof's eave), its rise
KY0, KY1 = HY - D / 2 - 3.6, HY - UD / 2 + 0.5


def kara_z(u):
    return KB + KH * (1 + math.cos(math.pi * max(-1.0, min(1.0, u)))) / 2


N = 24
US = [-1 + 2 * j / N for j in range(N + 1)]
roof_top = [(KW * u, kara_z(u) + 0.9) for u in US]
roof_bot = [(KW * u, kara_z(u)) for u in reversed(US)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, KY0, z)) for x, z in roof_top + roof_bot], [bm.verts.new(P(x, KY1, z)) for x, z in roof_top + roof_bot])
finish('karahafu', bm, M['tile'], smooth_sides=False)
# its bargeboard, dark with a gilt edge, under the roof's front
barge_t = [(KW * u, kara_z(u) + 0.02) for u in US]
barge_b = [(KW * u, max(kara_z(u) - 0.9, KB - 0.1)) for u in reversed(US)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, KY0 - 0.15, z)) for x, z in barge_t + barge_b], [bm.verts.new(P(x, KY0 + 0.6, z)) for x, z in barge_t + barge_b])
finish('karaBarge', bm, M['gableWood'], smooth_sides=False)
gilt = [(KW * u, max(kara_z(u) - 0.9, KB - 0.1) + 0.3) for u in US]
gilt_b = [(x, z - 0.3) for x, z in reversed(gilt)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, KY0 - 0.22, z)) for x, z in gilt + gilt_b], [bm.verts.new(P(x, KY0 - 0.1, z)) for x, z in gilt + gilt_b])
finish('karaGilt', bm, M['gilt'], smooth_sides=False)
# the gable's face under the curve, white, with the window through which the Buddha's face is shown
UF = [-0.7 + 1.4 * j / 16 for j in range(17)]
face = [(KW * 0.98 * u, kara_z(u) - 0.95) for u in UF] + [(KW * 0.98 * 0.7, KB + 0.1), (-KW * 0.98 * 0.7, KB + 0.1)]
face = face[:17][::-1] + face[17:]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, KY0 + 0.4, z)) for x, z in face], [bm.verts.new(P(x, KY1, z)) for x, z in face])
finish('karaFace', bm, M['plaster'], smooth_sides=False)
box('kanFrame', M['gilt'], P(0, KY0 + 0.3, 15.6), (6.8 * S, 0.2 * S, 3.4 * S), bevel=0)
box('kanWindow', M['inside'], P(0, KY0 + 0.22, 15.6), (6.0 * S, 0.2 * S, 2.7 * S), bevel=0)
for j in range(1, 6):
    box(f'kanBar{j}', M['gilt'], P(-3.0 + 6.0 * j / 6, KY0 + 0.14, 15.6), (0.18 * S, 0.2 * S, 2.7 * S), bevel=0)
# the great roof
jp_roof('mainRoof', UZ1 + 1.6, W + 6.0, D + 6.0, W - D + 6.0 + 14.0, 17.0, 1.1, gabled=True, cy=HY)

# ------------------------------------------------------------------ the bronze lantern on the path
LX, LY = 0.0, -24.0
cylinder('lanternStep', M['platform'], 1.9 * S, 0.6 * S, P(LX, LY, 0.0), segs=8)
cylinder('lanternBase', M['bronzeN'], 1.0 * S, 0.8 * S, P(LX, LY, 0.6), segs=8, r2=0.7 * S)
cylinder('lanternPost', M['bronzeN'], 0.3 * S, 1.6 * S, P(LX, LY, 1.4), segs=8)
cylinder('lanternTable', M['bronzeN'], 1.1 * S, 0.3 * S, P(LX, LY, 3.0), segs=8, r2=0.95 * S)
cylinder('lanternBox', M['bronzeN'], 0.85 * S, 1.6 * S, P(LX, LY, 3.3), segs=8)
lathe('lanternRoof', M['bronzeN'], [(0.0, 0.0), (1.5 * S, 0.0), (1.6 * S, 0.25 * S), (0.5 * S, 0.9 * S), (0.0, 1.0 * S)], P(LX, LY, 4.9), segs=8, smooth=False)
lathe('lanternJewel', M['bronzeN'], [(0.0, 0.0), (0.25 * S, 0.1 * S), (0.3 * S, 0.4 * S), (0.0, 0.8 * S)], P(LX, LY, 5.9), segs=10, smooth=True)

# ------------------------------------------------------------------ the courtyard, the cloister round it, the middle gate
CX, CY0, CY1, CW = 50.0, -36.0, 18.0, 7.0      # the cloister's line (its middle), its width
slab('courtyard', M['gravelN'], rect(0.0, ((CY0 + CY1) / 2 + YO) * S, 2 * CX * S, (CY1 - CY0) * S), Z0 - 0.001, Z0 + 0.08 * S, margin=0.04)
slab('path', M['path'], rect(0.0, ((CY0 + HY - D / 2) / 2 + YO) * S, 6.0 * S, (HY - D / 2 - CY0) * S), Z0, Z0 + 0.14 * S, margin=0.04)
slab('pathLantern', M['path'], rect(0.0, (LY + YO) * S, 9.0 * S, 9.0 * S), Z0, Z0 + 0.14 * S, margin=0.04)
slab('approach', M['path'], rect(0.0, (CY0 - 25.0 + YO) * S, 7.0 * S, 40.0 * S), Z0, Z0 + 0.14 * S, margin=0.06)
WINS = []


def cloister(name, ax, ay, bx, by, out, lift):
    """A covered corridor from (ax, ay) to (bx, by): its stone floor, the white outer wall on the side
    `out` (+1 left of the run, -1 right) with green lattice windows, vermilion posts, a tiled roof."""
    L = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    d = Vector((math.cos(ang), math.sin(ang), 0))
    n = Vector((-d.y, d.x, 0)) * out
    mid = P((ax + bx) / 2, (ay + by) / 2, 0.0)
    box(name + 'Floor', M['platform'], mid + Vector((0, 0, (0.25 + lift / 2) * S)), (L * S, CW * S, (0.5 + lift) * S), rot_z=ang, bevel=0)
    box(name + 'Wall', M['plaster'], mid + n * (CW / 2 - 0.3) * S + Vector((0, 0, 2.8 * S)), ((L - 0.1) * S, 0.5 * S, 4.6 * S), rot_z=ang, bevel=0)
    m = int(L / 4.0)
    for k in range(m):
        c = mid + d * (L * (k + 0.5) / m - L / 2) * S
        cylinder(f'{name}Post{k}', M['vermilion'], 0.3 * S, 4.6 * S, c - n * (CW / 2 - 0.6) * S + Vector((0, 0, 0.5 * S)), segs=10)
        w = c + n * (CW / 2 - 0.02) * S + Vector((0, 0, 1.6 * S))
        WINS.append((w.x, w.y, w.z, 2.0 * S, 1.5 * S, (n.x, n.y), 'rect'))
    box(name + 'Beam', M['vermilion'], mid - n * (CW / 2 - 0.6) * S + Vector((0, 0, 5.0 * S)), (L * S, 0.5 * S, 0.6 * S), rot_z=ang, bevel=0)
    bm = bmesh.new()
    sec = [(-CW / 2 - 0.9, 0.0), (CW / 2 + 0.9, 0.0), (0.0, 3.0)]
    loops = [[bm.verts.new(mid + d * e * S + n * u * S + Vector((0, 0, (5.2 + v) * S))) for u, v in sec] for e in (-L / 2 - 0.9, L / 2 + 0.9)]
    add_prism(bm, loops[0], loops[1])
    finish(name + 'Roof', bm, M['tile'], smooth_sides=False)


GW = 11.0           # half the middle gate's width
E = CW / 2          # each run carried past the corners, so the corridors meet
cloister('cloisterSW', -CX - E, CY0, -GW, CY0, -1, 0.0)
cloister('cloisterSE', GW, CY0, CX + E, CY0, -1, 0.0)
cloister('cloisterW', -CX, CY0 - E, -CX, CY1 + E, 1, 0.03)
cloister('cloisterE', CX, CY0 - E, CX, CY1 + E, -1, 0.03)
cloister('cloisterNW', -CX - E, CY1, -W / 2 - 3.0, CY1, 1, 0.06)
cloister('cloisterNE', W / 2 + 3.0, CY1, CX + E, CY1, 1, 0.06)
windows('lattice', M['lattice'], WINS, depth=0.3 * S)
# the middle gate: posts, white walls at its ends, one hip-and-gable roof (kept low, not to hide the hall)
box('gatePlatform', M['platform'], P(0, CY0, 0.4), ((2 * GW + 2) * S, 12.0 * S, 0.8 * S), bevel=0.0005)
posts_ring('gatePosts', -GW + 0.6, GW - 0.6, CY0 - 4.5, CY0 + 4.5, 0.8, 8.0, 5, 2, r=0.55, mat=M['vermilion'])
for s_ in (-1, 1):
    box(f'gateWall{s_}', M['plaster'], P(s_ * (GW - 2.6), CY0, 4.4), (3.6 * S, 8.6 * S, 7.2 * S), bevel=0)
box('gateBeam', M['vermilion'], P(0, CY0, 8.3), ((2 * GW) * S, 9.6 * S, 0.8 * S), bevel=0)
box('gateBrackets', M['brackets'], P(0, CY0, 9.2), ((2 * GW + 1.5) * S, 10.6 * S, 1.2 * S), bevel=0)
jp_roof('gateRoof', 9.6, 2 * GW + 7.0, 16.0, 2 * GW - 6.0, 5.0, 0.7, gabled=True, cy=CY0, shibi=False)

# ------------------------------------------------------------------ pines, deer, people
for k, (x, y) in enumerate(((-38.0, -28.0), (38.0, -28.0), (-40.0, 8.0), (40.0, 8.0), (-44.0, -50.0), (46.0, -48.0), (-38.0, 42.0), (38.0, 42.0), (-58.0, 26.0), (58.0, 24.0))):
    c = P(x, y, 0.0)
    if math.hypot(c.x, c.y) + 4.0 * S > PLINTH_R - 0.04:
        continue
    cylinder(f'pineTrunk{k}', M['trunk'], 0.4 * S, 7.0 * S, c, segs=8, r2=0.3 * S)
    blob_cloud(f'pine{k}', M['pine'], [(c + Vector((rng.uniform(-2.6, 2.6) * S, rng.uniform(-2.6, 2.6) * S, rng.uniform(6.0, 8.5) * S)), rng.uniform(1.6, 2.4) * S, 0.45) for _ in range(9)])


def deer(name, x, y, rot):
    m = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(rot, 4, 'Z')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0, matrix=m @ Matrix.Translation((0, 0, 0.95 * S)) @ Matrix.Diagonal((0.75 * S, 0.3 * S, 0.33 * S, 1)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.12 * S, radius2=0.1 * S, depth=0.7 * S, matrix=m @ Matrix.Translation((0.62 * S, 0, 1.3 * S)) @ Matrix.Rotation(0.5, 4, 'Y'))
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0, matrix=m @ Matrix.Translation((0.86 * S, 0, 1.62 * S)) @ Matrix.Diagonal((0.26 * S, 0.13 * S, 0.14 * S, 1)))
    for lx in (-0.5, 0.5):
        for ly in (-0.15, 0.15):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.06 * S, radius2=0.05 * S, depth=0.75 * S, matrix=m @ Matrix.Translation((lx * S, ly * S, 0.38 * S)))
    finish(name, bm, M['deer'], smooth_all=True)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1.0, matrix=m @ Matrix.Translation((-0.74 * S, 0, 1.0 * S)) @ Matrix.Diagonal((0.08 * S, 0.17 * S, 0.17 * S, 1)))
    finish(name + 'Rump', bm, M['deerWhite'], smooth_all=True)


for k, (x, y) in enumerate(((-8.0, -28.0), (7.0, -31.0), (16.0, -20.0), (-36.0, -12.0), (-6.0, -52.0), (10.0, -58.0), (-28.0, -48.0), (24.0, -46.0))):
    deer(f'deer{k}', x, y, rng.uniform(0, 2 * math.pi))
for k, (x, y, z) in enumerate(((-1.5, -30.0, 0.14), (2.5, -20.0, 0.14), (-2.0, -10.0, PZ), (2.4, -9.0, PZ), (0.5, -46.0, 0.14), (-1.0, -56.0, 0.14),
                               (12.0, -10.5, PZ), (-16.0, -22.0, 0.08), (3.0, -36.0, 0.8))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[k % 5], z=c.z, scale=1.3)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('nara')
