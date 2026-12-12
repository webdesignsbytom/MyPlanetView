# The Landwasser Viaduct in the high-quality look (hq.py), laid out in metres: the Rhaetian Railway's
# curved limestone viaduct near Filisur, six arches on five tall, slender, tapering piers sixty-five
# metres over the Landwasser, running in a curve straight into the tunnel in the sheer cliff at its
# end; the single track with its catenary masts and a red train coming off the viaduct; the river
# with its gravel banks in the gorge below, and the spruce forest on the slopes round it.
# Run: blender -b --factory-startup -P landwasser-viaduct.py -- landwasser-viaduct-1024.png 1024 landwasser-viaduct.blend [samples]
import os, sys, random
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1902)
M['lwStone'] = masonry('lwStone', '#a8a297', '#7c766c', scale=58.0, vary='#9a948a')
M['lwShade'] = material('lwShade', '#8f897f', 0.8, vary='#837d73', vary_scale=20, bump=0.2, bump_scale=200)
M['lwBallast'] = material('lwBallast', '#6f6a63', 0.9, vary='#5f5a54', vary_scale=60, bump=0.3, bump_scale=600)
M['lwDark'] = material('lwDark', '#1f1f22', 0.7)
M['lwRed'] = material('lwRed', '#c3192d', 0.4, coat=0.3)
M['lwRoof'] = material('lwRoof', '#8c9196', 0.5, metallic=0.3)
M['lwFloor'] = material('lwFloor', '#5f8a44', 0.85, vary='#4f7a3a', vary_scale=8, bump=0.2, bump_scale=200)
M['lwSpruce'] = material('lwSpruce', '#2f5a3a', 0.8, vary='#264d31', vary_scale=20)
M['lwSpruce2'] = material('lwSpruce2', '#3c6b45', 0.8, vary='#315c3a', vary_scale=20)

S = 0.0172              # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = 0.0, -6.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the curve
AC = (0.0, 72.0)                     # the curve's centre
AR = 100.0
PHI0, PHI1 = math.radians(-40.0), math.radians(38.0)
DECK = 64.2                          # the spandrels' top
RAIL = 65.0
LENGTH = AR * (PHI1 - PHI0)


def on_arc(s, off=0.0):
    """The point s metres along the viaduct from its left end, `off` metres out from the curve."""
    phi = PHI0 + s / AR
    r = AR + off
    return AC[0] + r * math.sin(phi), AC[1] - r * math.cos(phi)


def tangent(s):
    phi = PHI0 + s / AR
    return math.cos(phi), math.sin(phi)


END = on_arc(LENGTH)
TE = tangent(LENGTH)
RIVER = lambda y: 10.0 + 7.0 * math.sin(y / 26.0 + 0.6)


def H(xm, ym):
    """The ground's height in metres: the valley floor in front, the slopes rising to the viaduct's ends
    and the forested hill behind, the river's gorge through them, the cliff at the viaduct's end."""
    d = xm - RIVER(ym)
    front = smoothstep(-58.0, -12.0, ym)
    back = 72.0 * smoothstep(-6.0, 46.0, ym) ** 1.3
    ends = max(64.0 * smoothstep(-26.0, -68.0, xm) ** 1.4, 60.0 * smoothstep(26.0, 60.0, xm) ** 1.4) * front
    h = max(back, ends)
    h *= 0.3 + 0.7 * smoothstep(5.0, 32.0, abs(d))
    beyond = (xm - END[0]) * TE[0] + (ym - END[1]) * TE[1]
    lateral = (xm - END[0]) * -TE[1] + (ym - END[1]) * TE[0]
    cliff = 82.0 * smoothstep(-1.5, 1.5, beyond) * (1 + 0.05 * noise.noise(Vector((xm * 0.08, ym * 0.08, 1.0)))) * smoothstep(-75.0, -40.0, ym) \
        * smoothstep(46.0, 30.0, abs(lateral))
    h = max(h, cliff)
    h += 2.0 * noise.noise(Vector((xm * 0.05, ym * 0.05, 0.3))) * smoothstep(2.0, 12.0, abs(d))
    # the track's cutting beyond the viaduct's left end
    phi = math.atan2(xm - AC[0], AC[1] - ym)
    rr = math.hypot(xm - AC[0], ym - AC[1])
    if phi < PHI0 + math.radians(4.0) and abs(rr - AR) < 9.0:
        h = min(h, RAIL - 0.8 + 3.0 * smoothstep(3.0, 9.0, abs(rr - AR)))
    return max(h, -0.6 * smoothstep(5.0, 0.0, abs(d)))


def Hs(x, y):
    """The same in the tile's units, tapered to nothing at the rim."""
    xm, ym = x / S + CX0, y / S + CY0
    r = math.hypot(x, y)
    return H(xm, ym) * S * max(0.0, 1 - (r / 1.49) ** 5)


ROCK, GRAV, FLOOR = 0, 1, 2
terrain('ground', Hs, [M['rock'], M['gravel'], M['lwFloor']],
        lambda z, nz, x, y: GRAV if z < 1.2 * S else (ROCK if nz < 0.3 else FLOOR), rings=120, segs=360)

# the river
bm = bmesh.new()
prev = None
for k in range(161):
    ym = -110.0 + 220.0 * k / 160
    xm = RIVER(ym)
    w = 5.5 + 1.5 * math.sin(ym / 13.0)
    a, b = (xm - w, ym), (xm + w, ym)
    if max(rad(*a), rad(*b)) > RC - 0.5:
        prev = None
        continue
    pair = [bm.verts.new(P(a[0], a[1], 0.15)), bm.verts.new(P(b[0], b[1], 0.15))]
    if prev:
        bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
    prev = pair
finish('river', bm, M['water'], smooth_sides=False)

# ------------------------------------------------------------------ the viaduct
HALF = 2.6                                     # half the deck's width
PIERS = [8.0 + 20.0 * i for i in range(7)]     # 0 and 6 are the abutments
SPRING = 54.2


def intrados(s):
    for a, b in zip(PIERS, PIERS[1:]):
        c = (a + b) / 2
        if abs(s - c) < 8.0:
            return SPRING + math.sqrt(64.0 - (s - c) ** 2)
    return SPRING


def band(bm, s0, s1, zb, zt, w0, w1, n):
    """A solid along the curve from s0 to s1, between zb(s) and zt(s), from w0 to w1 out from it."""
    rings = []
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        lo, hi = zb(s), zt(s)
        rings.append([bm.verts.new(P(*on_arc(s, w), z)) for w, z in ((w0, lo), (w1, lo), (w1, hi), (w0, hi))])
    for a, b in zip(rings, rings[1:]):
        for j in range(4):
            bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


via = bmesh.new()
band(via, 0.0, LENGTH, intrados, lambda s: DECK, -HALF, HALF, 680)
shade = bmesh.new()
band(shade, 0.0, LENGTH, lambda s: DECK - 0.1, lambda s: DECK + 0.5, -HALF - 0.35, -HALF + 0.25, 340)   # the cornice
band(shade, 0.0, LENGTH, lambda s: DECK - 0.1, lambda s: DECK + 0.5, HALF - 0.25, HALF + 0.35, 340)
band(shade, 0.0, LENGTH, lambda s: DECK + 0.5, lambda s: DECK + 1.6, -HALF - 0.2, -HALF + 0.15, 340)    # the parapets
band(shade, 0.0, LENGTH, lambda s: DECK + 0.5, lambda s: DECK + 1.6, HALF - 0.15, HALF + 0.2, 340)
ballast = bmesh.new()
band(ballast, 0.0, LENGTH + 30.0, lambda s: DECK + 0.3, lambda s: RAIL - 0.25, -HALF + 0.25, HALF - 0.25, 400)


def pier(bm, s, top, bottom_extra=0.0, thick=4.0, wide=2 * HALF + 0.4, batter=0.035):
    tx, ty = tangent(s)
    nx, ny = ty * -1.0, tx
    cx, cy = on_arc(s)
    ground = min(H(cx + tx * dx + nx * dy, cy + ty * dx + ny * dy) for dx in (-thick, 0, thick) for dy in (-wide / 2, wide / 2))
    zb = ground - 3.0
    if zb > top - 2.0:
        return ground
    h = top - zb
    loops = []
    for z, grow in ((zb, batter * h), (top, 0.0)):
        a, b = thick / 2 + grow + bottom_extra, wide / 2 + grow * 1.6
        loops.append([bm.verts.new(P(cx + tx * u + nx * v, cy + ty * u + ny * v, z)) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))])
    add_prism(bm, loops[0], loops[1])
    return ground


for i, s in enumerate(PIERS):
    if i == 0:
        pier(via, 3.5, SPRING + 0.6, bottom_extra=2.0, thick=9.0)
    elif i == len(PIERS) - 1:
        pier(via, s + 3.0, SPRING + 0.6, thick=10.0)
    else:
        pier(via, s, SPRING + 0.6)
        tx, ty = tangent(s)
        cx, cy = on_arc(s)
        nx, ny = -ty, tx
        a, b = 2.6, HALF + 0.55                                 # the imposts' ledge
        loop = [(cx + tx * u + nx * v, cy + ty * u + ny * v) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))]
        add_prism(shade, [shade.verts.new(P(x, y, SPRING - 0.6)) for x, y in loop], [shade.verts.new(P(x, y, SPRING + 0.1)) for x, y in loop])
finish('viaduct', via, M['lwStone'], smooth_sides=False)
finish('viaductShade', shade, M['lwShade'], smooth_sides=False)
finish('ballast', ballast, M['lwBallast'], smooth_sides=False)

# the rails, beyond the left end too, and into the tunnel
S_START = 0.0
while rad(*on_arc(S_START - 1.0)) < RC - 4.0:
    S_START -= 1.0
rails = bmesh.new()
for g in (-0.72, 0.72):
    band(rails, S_START, LENGTH + 6.0, lambda s: RAIL - 0.25, lambda s: RAIL, g - 0.08, g + 0.08, 400)
finish('rails', rails, M['steel'], smooth_sides=False)
lead = bmesh.new()
band(lead, S_START, 0.0, lambda s: RAIL - 1.4, lambda s: RAIL - 0.25, -HALF, HALF, 60)
finish('trackbed', lead, M['lwBallast'], smooth_sides=False)

# the tunnel portal in the cliff
px, py = on_arc(LENGTH + 0.2)
nx, ny = -TE[1], TE[0]
rot = Matrix.Rotation(math.atan2(TE[1], TE[0]) - math.pi / 2, 4, 'Z')
portal = bmesh.new()
outline = [(-5.2, 0.0), (5.2, 0.0), (5.2, 8.0)] + [(5.2 * math.cos(math.pi * k / 12), 8.0 + 5.2 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(-5.2, 8.0)]
inner = [(-3.2, 0.0), (3.2, 0.0), (3.2, 6.5)] + [(3.2 * math.cos(math.pi * k / 12), 6.5 + 3.2 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(-3.2, 6.5)]
for pts, d0, d1, b in ((outline, -0.6, 1.2, portal),):
    front = [b.verts.new(P(px + nx * u + TE[0] * d0, py + ny * u + TE[1] * d0, DECK + v)) for u, v in pts]
    back = [b.verts.new(P(px + nx * u + TE[0] * d1, py + ny * u + TE[1] * d1, DECK + v)) for u, v in pts]
    add_prism(b, front, back)
finish('portal', portal, M['lwShade'], smooth_sides=False)
hole = bmesh.new()
front = [hole.verts.new(P(px + nx * u - TE[0] * 0.7, py + ny * u - TE[1] * 0.7, DECK + 0.3 + v)) for u, v in inner]
back = [hole.verts.new(P(px + nx * u + TE[0] * 4.0, py + ny * u + TE[1] * 4.0, DECK + 0.3 + v)) for u, v in inner]
add_prism(hole, front, back)
finish('tunnel', hole, M['lwDark'], smooth_sides=False)

# ------------------------------------------------------------------ catenary masts and wire
MASTS = [s for s in range(-24, int(LENGTH) + 1, 14) if s > S_START + 2.0]
tips = []
for k, s in enumerate(MASTS):
    bx, by = on_arc(s, HALF + 0.5)
    tx_, ty_ = on_arc(s, 0.0)
    base = RAIL - 0.6 if s > 0 else RAIL - 1.0
    bar(f'mast{k}', M['steel'], P(bx, by, base), P(bx, by, RAIL + 6.8), 0.3 * S)
    bar(f'arm{k}', M['steel'], P(bx, by, RAIL + 6.2), P(tx_, ty_, RAIL + 6.0), 0.16 * S)
    tips.append(P(tx_, ty_, RAIL + 5.6))
for k, (a, b) in enumerate(zip(tips, tips[1:])):
    bar(f'wire{k}', M['steel'], a, b, 0.07 * S)

# ------------------------------------------------------------------ the red train coming off the viaduct
def car(name, s0, s1, loco=False):
    a, b = Vector(on_arc(s0)), Vector(on_arc(s1))
    mid = (a + b) / 2
    d = b - a
    ang = math.atan2(d.y, d.x)
    L = d.length
    m = Matrix.Translation(P(mid.x, mid.y, 0.0)) @ Matrix.Rotation(ang, 4, 'Z')
    box_m(f'{name}body', M['lwRed'], m @ Matrix.Translation((0, 0, (RAIL + 2.6) * S)), (L * S, 2.9 * S, 3.0 * S))
    box_m(f'{name}roof', M['lwRoof'], m @ Matrix.Translation((0, 0, (RAIL + 4.25) * S)), ((L - 0.6) * S, 2.6 * S, 0.5 * S))
    box_m(f'{name}band', M['lwDark'], m @ Matrix.Translation((0, 0, (RAIL + 3.0) * S)), ((L - (3.2 if loco else 1.8)) * S, 2.98 * S, 0.9 * S))
    box_m(f'{name}bogies', M['lwDark'], m @ Matrix.Translation((0, 0, (RAIL + 0.6) * S)), ((L - 2.0) * S, 2.3 * S, 1.0 * S))
    if loco:
        box_m(f'{name}windscreen', M['lwDark'], m @ Matrix.Translation((-(L / 2 - 0.05) * S, 0, (RAIL + 3.4) * S)), (0.12 * S, 2.4 * S, 1.0 * S))
        bar(f'{name}panto1', M['steel'], P(mid.x, mid.y, RAIL + 4.5), P(mid.x + 1.4 * math.cos(ang), mid.y + 1.4 * math.sin(ang), RAIL + 5.55), 0.12 * S)
        bar(f'{name}panto2', M['steel'], P(mid.x + 1.4 * math.cos(ang), mid.y + 1.4 * math.sin(ang), RAIL + 5.55),
            P(mid.x + 0.2 * math.cos(ang), mid.y + 0.2 * math.sin(ang), RAIL + 5.6), 0.12 * S)


s = 52.0
car('loco', s, s + 15.0, loco=True)
s += 15.6
for k in range(4):
    car(f'coach{k}', s, s + 18.0)
    s += 18.6

# ------------------------------------------------------------------ the spruce forest
cones = [bmesh.new(), bmesh.new()]
trunks = bmesh.new()
placed = 0
for k in range(5200):
    xm, ym = rng.uniform(-110.0, 110.0), rng.uniform(-110.0, 110.0)
    if rad(xm, ym) > RC - 6.5:
        continue
    d = xm - RIVER(ym)
    if abs(d) < 12.0:
        continue
    rr = math.hypot(xm - AC[0], ym - AC[1])
    phi = math.atan2(xm - AC[0], AC[1] - ym)
    if abs(rr - AR) < 7.0 and phi < PHI1 + 0.05:
        continue
    beyond = (xm - END[0]) * TE[0] + (ym - END[1]) * TE[1]
    if -3.0 < beyond < 6.0:
        continue
    x, y = (xm - CX0) * S, (ym - CY0) * S
    z = Hs(x, y)
    e = 1.2 * S
    gx = (Hs(x + e, y) - Hs(x - e, y)) / (2 * e)
    gy = (Hs(x, y + e) - Hs(x, y - e)) / (2 * e)
    if math.hypot(gx, gy) > 1.9:
        continue
    if (beyond > 6.0 and rng.random() < 0.5) or (ym < -34.0 and rng.random() < 0.6) or (ym < -34.0 and abs(d) < 40.0 and rng.random() < 0.6):
        continue
    h = rng.uniform(14.0, 24.0)
    r = h * rng.uniform(0.2, 0.26)
    b = cones[rng.randrange(2)]
    base = Vector((x, y, G + z))
    bmesh.ops.create_cone(b, cap_ends=True, segments=7, radius1=r * S, radius2=0.0, depth=h * 0.62 * S, matrix=Matrix.Translation(base + Vector((0, 0, (h * 0.2 + h * 0.31) * S))))
    bmesh.ops.create_cone(b, cap_ends=True, segments=7, radius1=r * 0.72 * S, radius2=0.0, depth=h * 0.5 * S, matrix=Matrix.Translation(base + Vector((0, 0, (h * 0.5 + h * 0.25) * S))))
    bmesh.ops.create_cone(trunks, cap_ends=True, segments=5, radius1=0.35 * S, radius2=0.3 * S, depth=h * 0.3 * S, matrix=Matrix.Translation(base + Vector((0, 0, h * 0.15 * S))))
    placed += 1
finish('spruce', cones[0], M['lwSpruce'], smooth_sides=False)
finish('spruce2', cones[1], M['lwSpruce2'], smooth_sides=False)
finish('trunks', trunks, M['trunk'], smooth_sides=False)
print('TREES', placed)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('landwasser-viaduct')
