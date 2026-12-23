# The Citadel of the Ho Dynasty (Thành nhà Hồ), Thanh Hóa, Vietnam, in the high-quality look (hq.py,
# parts.py, scenery.py), laid out in metres: its South Gate of 1397, the great block of blue-grey limestone
# laid dry in huge squared blocks, its face battered back, three barrel-vaulted passages right through it
# (the middle one the widest), each arch ringed with its radiating voussoirs, grass on its flat top; the
# citadel's stone-faced walls running off on both sides with the earth rampart banked behind them, their
# ends broken down in steps with fallen blocks at their feet; the dirt road through the middle arch,
# the meadows and banyan trees round it, people.
# Run: blender -b --factory-startup -P ho-citadel.py -- ho-citadel-1024.png 1024 ho-citadel.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1397)
PL = Plan(0.034, origin=(0.0, 2.0))
S = PL.S
M['hoGrass'] = material('hoGrass', '#77a04a', 0.9, vary='#6a9443', vary_scale=6, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['hoGrass']   # hq.py paints the rim as the ground meeting it
M['hoStone'] = cavity(ashlar('hoStone', '#8f9188', '#5f625a', '#a3a597', 2.6, 1.15, S), 0.03, 0.5)
M['hoVous'] = cavity(material('hoVous', '#9d9e94', 0.85, vary='#8d8e85', vary_scale=20, bump=0.3, bump_scale=300), 0.03, 0.5)
M['hoTop'] = material('hoTop', '#6f9a45', 0.9, vary='#638d3e', vary_scale=8, bump=0.4, bump_scale=300)
M['hoRoad'] = material('hoRoad', '#b9a27f', 0.9, vary='#a99271', vary_scale=40, bump=0.3, bump_scale=500)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

GW, YF, YB, ZG, BAT = 17.0, -7.5, 7.5, 9.5, 0.6     # the gate's half-width, front and back, height, the batter of its faces
ARCHES = [(-10.6, 5.0, 4.9), (0.0, 5.9, 5.4), (10.6, 5.0, 4.9)]   # (middle, width, springing) of each passage


def arch_curve(cx, w, spring, steps=14):
    """An arch's soffit from its left springing over to its right, as (x, z)."""
    r = w / 2
    return [(cx - r * math.cos(math.pi * k / steps), spring + r * math.sin(math.pi * k / steps)) for k in range(steps + 1)]


# ------------------------------------------------------------------ the gate: one block, its three passages through it
prof = [(-GW, -0.4)]
for cx, w, spring in ARCHES:
    prof += [(cx - w / 2, -0.4)] + arch_curve(cx, w, spring) + [(cx + w / 2, -0.4)]
prof += [(GW, -0.4), (GW, ZG), (-GW, ZG)]
bm = K.bm('stone')
add_prism(bm, [bm.verts.new(PL.p(x, YF + BAT * max(z, 0.0) / ZG, z)) for x, z in prof], [bm.verts.new(PL.p(x, YB - BAT * max(z, 0.0) / ZG, z)) for x, z in prof])


def face_y(z, front=True):
    return (YF + BAT * z / ZG) if front else (YB - BAT * z / ZG)


for front, ny in ((True, -1.0), (False, 1.0)):      # each arch's ring of voussoirs, on both faces
    for cx, w, spring in ARCHES:
        r0, r1, n = w / 2, w / 2 + 1.25, 15
        for k in range(n):
            a0, a1 = math.pi * (k + 0.06) / n, math.pi * (k + 0.94) / n
            pts = [(-r0 * math.cos(a0), spring + r0 * math.sin(a0)), (-r1 * math.cos(a0), spring + r1 * math.sin(a0)),
                   (-r1 * math.cos(a1), spring + r1 * math.sin(a1)), (-r0 * math.cos(a1), spring + r0 * math.sin(a1))]
            if ny > 0:
                pts = [(-u, z) for u, z in pts]
            zm = spring + r0 * 0.7
            K.relief('vous', cx, face_y(zm, front), 0.0, ny, -0.5, 0.14, pts)
        for s in (-1, 1):                            # the imposts at the springing
            u = s * (w / 2 + 0.55)
            K.relief('vous', cx + u, face_y(spring, front), 0.0, ny, -0.4, 0.16, [(-0.7, spring - 0.45), (0.7, spring - 0.45), (0.7, spring), (-0.7, spring)])
K.box('top', -GW + 0.25, YF + BAT + 0.25, GW - 0.25, YB - BAT - 0.25, ZG - 0.05, ZG + 0.3)            # the turf on its top
for k in range(14):                                  # tufts along its edges
    x = rng.uniform(-GW + 1.0, GW - 1.0)
    y = rng.choice((YF + BAT + 0.6, YB - BAT - 0.6))
    K.blob('top', x, y, ZG + 0.3, rng.uniform(0.35, 0.6), 0.6)

# ------------------------------------------------------------------ the walls on both sides, the rampart behind, their broken ends
WT, ZWL = 4.2, 7.2                                   # the walls' thickness, height


def wall_run(sx):
    x0 = sx * (GW - 0.3)
    full = 13.5                                      # the length standing to full height
    steps = [(full, ZWL), (full + 1.8, ZWL - 1.5), (full + 3.4, ZWL - 3.0), (full + 4.8, ZWL - 4.5), (full + 6.0, ZWL - 5.8)]
    a = 0.0
    for b, h in steps:
        xa, xb = x0 + sx * a, x0 + sx * b
        bm = K.bm('stone')
        q = [(min(xa, xb), YF), (max(xa, xb), YF), (max(xa, xb), YF + WT), (min(xa, xb), YF + WT)]
        top = [(x, y + (BAT * h / ZG if y == YF else 0.0)) for x, y in q]
        add_prism(bm, [bm.verts.new(PL.p(x, y, -0.4)) for x, y in q], [bm.verts.new(PL.p(x, y, h)) for x, y in top])
        a = b
    for k in range(7):                               # fallen blocks at its foot
        t = full + 3.0 + rng.uniform(0.0, 5.0)
        K.turned_box('stone', x0 + sx * t, YF - rng.uniform(0.5, 3.0), rng.uniform(1.4, 2.6), rng.uniform(0.9, 1.3), -0.2, rng.uniform(0.6, 1.0), rng.uniform(-0.5, 0.5))
    # the earth rampart behind, dying away towards the broken end
    bm = K.bm('bank')
    rings = []
    for i in range(13):
        t = (full + 4.5) * i / 12
        f = 1.0 if t < full - 2.0 else max(0.05, 1.0 - (t - (full - 2.0)) / 7.0)
        x = x0 + sx * t
        rings.append([bm.verts.new(PL.p(x, y, z)) for y, z in ((YF + WT - 0.4, -0.3), (YF + WT - 0.4, (ZWL - 0.6) * f), (YF + WT + 2.0, (ZWL - 0.6) * f),
                                                              (YF + WT + 2.0 + 10.0 * f, -0.3))])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


for sx in (-1, 1):
    wall_run(sx)

# ------------------------------------------------------------------ the road through the middle arch, trees, people
slab('hoRoad', M['hoRoad'], [PL.xy(x, y) for x, y in ((-2.4, -60.0), (2.4, -60.0), (2.4, 60.0), (-2.4, 60.0))], G - 0.003, G + 0.0008, margin=0.006, ground=False)


def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 1.5
    return (-GW - 26.0 - m < xm < GW + 26.0 + m and YF - 6.0 - m < ym < YB + 12.0 + m) or abs(xm) < 3.0 + m


wood(area=[(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)], kind='broadleaf', size=0.11, cap=70, seed=31, avoid=keep_clear, gaps=0.5)
K.people([(0.8, -14.0), (-0.9, -18.0), (1.2, -24.0), (-6.0, -12.0), (7.0, -13.0), (-1.0, 14.0), (0.9, 20.0), (-12.0, -11.0)],
         PL.people_scale(exaggerate=1.5), seed=1397)

K.build({'stone': M['hoStone'], 'vous': M['hoVous'], 'top': M['hoTop'], 'bank': M['hoGrass']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ho-citadel')
