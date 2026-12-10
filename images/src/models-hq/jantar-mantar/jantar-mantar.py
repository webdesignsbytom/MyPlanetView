# Jaipur's Jantar Mantar in the high-quality look (hq.py), laid out in metres, every instrument set on
# the meridian: the Vrihat Samrat Yantra, the giant sundial, its triangular gnomon rising to the north
# at the latitude's angle with the staircase up its middle between the two marble edges, the domed kiosk
# on top and arches through its walls; its two quadrant scales, each a true arc of the equator's plane
# round the gnomon's edge, sweeping down from tall piers to the gnomon's foot with their marble faces
# marked off; the Laghu Samrat, its small twin; the two sunken bowls of the Jai Prakash, ringed with
# altitude circles and crossed by their wires; the two round Ram Yantras with their twelve piers, floor
# sectors and middle pillars; the paved courts, lawns, trees and visitors.
# Run: blender -b --factory-startup -P jantar-mantar.py -- jantar-mantar-1024.png 1024 jantar-mantar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2312)
M['jmOchre'] = material('jantarOchre', '#dcae5a', 0.8, vary='#cf9f4c', vary_scale=16, bump=0.3, bump_scale=160)
M['jmMarble'] = material('jantarMarble', '#efeae0', 0.4, vary='#e3ddd0', vary_scale=30, bump=0.1, bump_scale=200)
M['jmMark'] = material('jantarMark', '#7c6a58', 0.6)
M['jmRings'] = banded(material('jantarRings', '#efeae0', 0.4, vary='#e3ddd0', vary_scale=30), 'Z', 70.0, 0.4)
M['jmDark'] = material('jantarDark', '#4a3424', 0.9)
M['jmPaving'] = material('jantarPaving', '#d8cdb5', 0.85, vary='#cdc1a6', vary_scale=22, bump=0.2, bump_scale=120)
M['jmLawn'] = material('jantarLawn', '#6aa843', 0.85, vary='#79b650', vary_scale=12)
bpy.data.objects['turf'].data.materials[0] = M['jmPaving']

S = 0.033               # metres to the tile's units
XO, YO = 0.0, 0.0
Z0 = G + 0.004
RC = (PLINTH_R - 0.006) / S
TURN = 0.0             # the meridian's turn on the tile
PHI = math.radians(26.9)                                                # Jaipur's latitude: the gnomons' angle
TANP = math.tan(PHI)
AX = Vector((0.0, math.cos(PHI), math.sin(PHI)))                      # along the gnomon's edge, to the pole
DN = Vector((0.0, math.sin(PHI), -math.cos(PHI)))                     # down in the equator's plane


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def side_prism(bm, u0, u1, prof):
    """A solid from a (v, z) profile standing between u0 and u1."""
    add_prism(bm, [bm.verts.new(P(u0, v, z)) for v, z in prof], [bm.verts.new(P(u1, v, z)) for v, z in prof])


def rev(bm, cx, cy, z0, prof, segs=48, lobes=0):
    """A turned solid from (radius, height, lobe depth) rings."""
    rings = []
    for r, dz, a in prof:
        rings.append([bm.verts.new(P(cx + r * (1 + a * math.cos(lobes * t)) * math.cos(t), cy + r * (1 + a * math.cos(lobes * t)) * math.sin(t), z0 + dz))
                      for t in (2 * math.pi * k / segs for k in range(segs))])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a_[k], a_[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


oc, mb, dk = bmesh.new(), bmesh.new(), bmesh.new()
ARCHES = []
BEFORE = set(bpy.data.objects)


def quadrant(cx, cy, side, O, R, w, k):
    """One quadrant scale: an arc of the equator's plane round the gnomon's edge (its centre O on the
    edge), w wide along the edge, from level with O out at the side down to the gnomon's foot, and the
    masonry under it to the ground. Its marble face is marked off every few degrees."""
    bm = bmesh.new()
    e = Vector((side, 0.0, 0.0))
    tmax = math.acos(min(0.99, (1.8 * k - 0.1 * k) / R))
    n = 66
    rows = []
    for i in range(n + 1):
        t = tmax * i / n
        c = O + R * (math.cos(t) * e + math.sin(t) * DN)
        a, b = c - AX * (w / 2), c + AX * (w / 2)
        rows.append([bm.verts.new(P(cx + a.x, cy + a.y, a.z)), bm.verts.new(P(cx + b.x, cy + b.y, b.z)),
                     bm.verts.new(P(cx + b.x, cy + b.y, -0.2)), bm.verts.new(P(cx + a.x, cy + a.y, -0.2))])
    for i in range(n):
        A0, B0, Bg0, Ag0 = rows[i]
        A1, B1, Bg1, Ag1 = rows[i + 1]
        f = bm.faces.new((A0, B0, B1, A1))
        f.material_index = 2 if i % 3 == 0 else 1
        bm.faces.new((B0, Bg0, Bg1, B1))
        bm.faces.new((Ag0, A0, A1, Ag1))
        bm.faces.new((Bg0, Ag0, Ag1, Bg1))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    multi(f'quadrant{cx:.0f}_{cy:.0f}_{side}', bm, [M['jmOchre'], M['jmMarble'], M['jmMark']], smooth=False)


def samrat(cx, cy, k, arches=True):
    """A Samrat Yantra k times the size of the great one: the gnomon, its stairs, kiosk and quadrants."""
    L, W = 45.0 * k, 3.6 * k
    vS = -0.53 * L
    vN = vS + L
    H = L * TANP
    t = 0.3 * k
    for s in (-1, 1):                                                 # the two edges that cast the shadow, capped in marble
        u0, u1 = sorted((cx + s * (W / 2 - 0.5 * k), cx + s * W / 2))
        side_prism(oc, u0, u1, [(cy + vS + t / TANP, 0.0), (cy + vN, 0.0), (cy + vN, H - t)])
        side_prism(mb, u0 - 0.03 * k, u1 + 0.03 * k, [(cy + vS, 0.0), (cy + vN, H), (cy + vN, H - t - 0.06 * k), (cy + vS + (t + 0.06 * k) / TANP, 0.0)])
    run = 0.6 * k
    rise = run * TANP
    v0 = vS + 0.55 * k / TANP
    prof = [(cy + v0, 0.0)]
    i = 0
    while v0 + (i + 1) * run < vN - 4.0 * k:
        prof += [(cy + v0 + i * run, (i + 1) * rise), (cy + v0 + (i + 1) * run, (i + 1) * rise)]
        i += 1
    prof += [(cy + vN, i * rise), (cy + vN, 0.0)]
    side_prism(oc, cx - W / 2 + 0.45 * k, cx + W / 2 - 0.45 * k, prof)        # the stairs between the edges
    mbox(oc, cx - W / 2 - 0.3 * k, cx + W / 2 + 0.3 * k, cy + vN - 4.2 * k, cy + vN + 0.3 * k, H - 2.6 * k, H + 0.3 * k)
    mbox(mb, cx - W / 2 - 0.4 * k, cx + W / 2 + 0.4 * k, cy + vN - 4.3 * k, cy + vN + 0.4 * k, H + 0.3 * k, H + 0.45 * k)
    zc, vc = H + 0.45 * k, cy + vN - 2.05 * k                         # the kiosk
    for sx in (-1, 1):
        for sy in (-1, 1):
            mbox(oc, cx + sx * 1.3 * k - 0.18 * k, cx + sx * 1.3 * k + 0.18 * k, vc + sy * 1.3 * k - 0.18 * k, vc + sy * 1.3 * k + 0.18 * k, zc, zc + 2.7 * k)
    mbox(oc, cx - 1.75 * k, cx + 1.75 * k, vc - 1.75 * k, vc + 1.75 * k, zc + 2.7 * k, zc + 3.1 * k)
    add_prism(oc, [oc.verts.new(P(cx + sx * 2.15 * k, vc + sy * 2.15 * k, zc + 3.1 * k)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              [oc.verts.new(P(cx + sx * 1.55 * k, vc + sy * 1.55 * k, zc + 3.55 * k)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    rev(oc, cx, vc, zc + 3.5 * k, ((1.5 * k, 0.0, 0), (1.55 * k, 0.35 * k, 0), (1.42 * k, 0.95 * k, 0), (1.1 * k, 1.45 * k, 0), (0.6 * k, 1.8 * k, 0), (0.15 * k, 1.95 * k, 0)), segs=40)
    rev(mb, cx, vc, zc + 5.42 * k, ((0.2 * k, 0.0, 0), (0.28 * k, 0.25 * k, 0), (0.12 * k, 0.5 * k, 0), (0.05 * k, 1.0 * k, 0)), segs=16)
    R = 14.0 * k
    zo = 0.89 * R + 1.0 * k
    O = Vector((0.0, vS + zo / TANP, zo))
    for side in (-1, 1):
        quadrant(cx, cy, side, O, R, 4.6 * k, k)
    if arches:
        for v in (vS + 0.36 * L, vS + 0.8 * L, vS + 0.9 * L):
            h = min(6.0 * k, 0.45 * (v - vS) * TANP)
            for s in (-1, 1):
                q = P(cx + s * W / 2, cy + v, 0.0)
                ARCHES.append((q.x, q.y, q.z, 2.6 * k * S, h * S, (s, 0.0), 'arch'))
    return H


def jai_prakash(cx, cy, r=3.6):
    """A bowl of the Jai Prakash: the raised rim, the marble dish ringed with altitude circles and ribbed
    into sectors, the cross-wires over it."""
    rev(oc, cx, cy, 0.0, ((r + 0.6, -0.1, 0), (r + 0.6, 1.5, 0), (r + 0.75, 1.5, 0), (r + 0.75, 1.75, 0), (r - 0.05, 1.75, 0), (r - 0.05, -0.1, 0)), segs=64)
    bm = bmesh.new()
    prof = [(r + 0.05, -0.1, 0.0)]
    for j in range(13):
        a = math.radians(90.0 * j / 12)
        prof.append((max(0.08, (r + 0.05) * math.cos(a)), 1.6 - 1.35 * math.sin(a), 0.012 if 0 < j < 12 else 0.0))
    rev(bm, cx, cy, 0.0, prof, segs=96, lobes=12)
    finish(f'jaiPrakash{cx:.0f}_{cy:.0f}', bm, M['jmRings'], smooth_sides=True)
    for a in (0.0, math.pi / 2):
        bar(f'wire{cx:.0f}_{cy:.0f}_{a:.1f}', M['jmMark'], P(cx + (r + 0.7) * math.cos(a), cy + (r + 0.7) * math.sin(a), 1.95),
            P(cx - (r + 0.7) * math.cos(a), cy - (r + 0.7) * math.sin(a), 1.95), 0.05 * S)
    for a in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2):            # the wires' posts
        mbox(oc, cx + (r + 0.68) * math.cos(a) - 0.12, cx + (r + 0.68) * math.cos(a) + 0.12, cy + (r + 0.68) * math.sin(a) - 0.12, cy + (r + 0.68) * math.sin(a) + 0.12, 1.75, 2.05)


def sector(bm, cx, cy, r0, r1, a0, a1, z0, z1, n=6):
    pts = [(cx + r1 * math.cos(a0 + (a1 - a0) * j / n), cy + r1 * math.sin(a0 + (a1 - a0) * j / n)) for j in range(n + 1)]
    pts += [(cx + r0 * math.cos(a1 - (a1 - a0) * j / n), cy + r0 * math.sin(a1 - (a1 - a0) * j / n)) for j in range(n + 1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def ram_yantra(cx, cy, phase):
    """A Ram Yantra: the round plinth, twelve piers round it, the raised floor sectors and the pillar in the middle."""
    rev(oc, cx, cy, 0.0, ((4.9, -0.1, 0), (4.9, 0.4, 0), (0.1, 0.4, 0)), segs=64)
    for j in range(12):
        a = 2 * math.pi * j / 12 + phase
        sector(oc, cx, cy, 3.9, 4.5, a - math.radians(7.5), a + math.radians(7.5), 0.35, 4.4)
        sector(mb, cx, cy, 3.85, 4.55, a - math.radians(8.0), a + math.radians(8.0), 4.4, 4.6)
        sector(oc, cx, cy, 0.75, 3.95, a - math.radians(7.5), a + math.radians(7.5), 0.35, 1.05)
        sector(mb, cx, cy, 0.75, 3.95, a - math.radians(7.0), a + math.radians(7.0), 1.05, 1.15)
    rev(oc, cx, cy, 0.35, ((0.4, 0.0, 0), (0.4, 4.05, 0), (0.55, 4.05, 0), (0.55, 4.3, 0), (0.05, 4.3, 0)), segs=24)


# ------------------------------------------------------------------ the instruments
samrat(0.0, 0.0, 1.0)
samrat(-27.0, 21.0, 0.24, arches=False)
jai_prakash(-30.0, -11.0)
jai_prakash(-30.0, 0.0)
ram_yantra(27.0, -9.0, 0.0)
ram_yantra(27.0, 3.5, math.radians(15.0))
for u in (-12.0, -6.0, 6.0, 12.0):                                    # a row of the little zodiac sundials
    samrat(u, -33.0, 0.13, arches=False)
finish('masonry', oc, M['jmOchre'], smooth_sides=False)
finish('marble', mb, M['jmMarble'], smooth_sides=False)
windows('arches', M['jmDark'], ARCHES, depth=0.45 * S)

# ------------------------------------------------------------------ lawns, trees, visitors
for i, (x0, x1, y0, y1) in enumerate(((-44.0, -36.0, -24.0, 12.0), (-22.0, -10.0, -38.0, -28.0), (12.0, 22.0, -38.0, -26.0),
                                      (36.0, 46.0, -18.0, 14.0), (-20.0, -10.0, 26.0, 40.0), (10.0, 20.0, 24.0, 40.0))):
    slab(f'lawn{i}', M['jmLawn'], [Q(x0, y0), Q(x1, y0), Q(x1, y1), Q(x0, y1)], Z0, Z0 + 0.12 * S, margin=0.03)
crowns, dark, trunks = [], [], bmesh.new()
placed = tries = 0
cam = math.radians(-122.0 - TURN)
while placed < 18 and tries < 4000:
    tries += 1
    a = rng.uniform(0.0, 2 * math.pi)
    rad = rng.uniform(2.6, 3.6)
    r = rng.uniform(34.0, RC - rad - 0.4)
    u, v = r * math.cos(a), r * math.sin(a)
    if math.cos(a - cam) > 0.3:
        continue
    if abs(u) < 17.0 and -38.0 < v < 24.0 or (u > 20 and -15 < v < 10) or (u < -24 and -16 < v < 5) or math.hypot(u + 27, v - 21) < 8 + rad:
        continue
    if any(math.hypot(u - c[3], v - c[4]) < rad + c[5] - 0.8 for c in crowns + dark):
        continue
    h = rng.uniform(4.5, 6.5)
    q = P(u, v, h)
    (crowns if rng.random() < 0.55 else dark).append(((q.x, q.y, q.z), rad * S, rng.uniform(0.85, 1.0), u, v, rad))
    bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=8, radius1=0.3 * S, radius2=0.2 * S, depth=(h + 0.2) * S,
                          matrix=Matrix.Translation(P(u, v, h / 2 - 0.1)))
    placed += 1
finish('trunks', trunks, M['trunk'])
blob_cloud('trees', M['leaf'], [c[:3] for c in crowns], subdivisions=2)
blob_cloud('treesDark', M['leafDark'], [c[:3] for c in dark], subdivisions=2)
for i, (u, v, rot, shirt) in enumerate(((-22.0, -6.0, 1.4, 'red'), (-23.5, -4.5, 4.0, 'yellow'), (-8.0, -22.0, 0.6, 'white'), (6.0, 14.0, 2.4, 'blue'),
                                        (20.0, -3.0, 4.8, 'green'), (-36.0, -5.5, 0.2, 'denim'), (-18.0, 18.0, 2.0, 'red'))):
    q = P(u, v, 0.0)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('jantar-mantar')
