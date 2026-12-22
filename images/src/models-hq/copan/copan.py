# Copán, Honduras, in the high-quality look (hq.py, parts.py), laid out in metres: the Maya city's Temple 26
# and its Hieroglyphic Stairway, dedicated in AD 755, the longest Maya text: the pyramid's stepped terraces
# of greenish tuff, each a sloping face under a moulding; the stairway climbing its front between its
# balustrades, every riser carved with glyphs; the altar at its foot; the broken walls of the temple on
# top; beside it the ball court, its two long structures facing each other across the alley, their
# sloping benches and the rooms on top; the lawns of the plazas, the great ceiba tree and the forest
# round them, people. The carved stelae, the ball court's macaw heads and the seated figures on the
# stairway are left out (the set's statues come only from scans), and so is the modern roof over the
# stairway. The ball court is drawn nearer the temple than it is.
# Run: blender -b --factory-startup -P copan.py -- copan-1024.png 1024 copan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(755)
PL = Plan(0.058, origin=(-0.5, 0.5))
S = PL.S
M['cpLawn'] = material('cpLawn', '#6fae4a', 0.88, vary='#62a042', vary_scale=6, bump=0.2, bump_scale=420)
bpy.data.objects['turf'].data.materials[0] = M['cpLawn']   # hq.py paints the rim as the ground meeting it
M['cpTuff'] = cavity(masonry('cpTuff', '#a3a28a', '#6d6c5a', scale=30.0, rough=0.92, vary='#8f9076'), 0.03, 0.42)
M['cpTrim'] = cavity(material('cpTrim', '#b3b097', 0.9, vary='#a2a087', vary_scale=12, bump=0.4, bump_scale=200), 0.02, 0.45)
M['cpGlyph'] = cavity(material('cpGlyph', '#9b9a82', 0.92, vary='#7e7e68', vary_scale=60, bump=1.2, bump_scale=260), 0.02, 0.38)
M['cpMoss'] = material('cpMoss', '#7a9a52', 0.9, vary='#6a8a48', vary_scale=14, bump=0.3, bump_scale=200)
M['cpPlaza'] = material('cpPlaza', '#c4bc9e', 0.92, vary='#b8b091', vary_scale=10, bump=0.3, bump_scale=300)
M['cpTree'] = material('cpTree', '#3f7a32', 0.85, vary='#336a2a', vary_scale=14, bump=0.4, bump_scale=90)
M['cpBark'] = material('cpBark', '#8d8678', 0.85, vary='#7b7466', vary_scale=20, bump=0.6, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def talud(role, cx, cy, hx, hy, z0, z1, inset):
    """A terrace's sloping face: the rectangle hx by hy at its foot, `inset` metres in at its top."""
    bm = K.bm(role)
    lo = [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]
    hi = [(cx - hx + inset, cy - hy + inset), (cx + hx - inset, cy - hy + inset), (cx + hx - inset, cy + hy - inset), (cx - hx + inset, cy + hy - inset)]
    add_prism(bm, [bm.verts.new(PL.p(x, y, z0)) for x, y in lo], [bm.verts.new(PL.p(x, y, z1)) for x, y in hi])


# ------------------------------------------------------------------ Temple 26: its terraces
TX, TY = 8.0, 6.5
TERR = [(10.5, 9.5, 0.0, 3.2), (9.0, 8.0, 3.2, 6.4), (7.5, 6.5, 6.4, 9.6), (6.0, 5.0, 9.6, 12.8), (4.6, 3.8, 12.8, 15.6)]
for k, (hx, hy, z0, z1) in enumerate(TERR):
    talud('tuff', TX, TY, hx, hy, z0 - (0.2 if k == 0 else 0.0), z1 - 0.35, 0.9)
    out = [(TX - hx + 0.9, TY - hy + 0.9), (TX + hx - 0.9, TY - hy + 0.9), (TX + hx - 0.9, TY + hy - 0.9), (TX - hx + 0.9, TY + hy - 0.9)]
    K.solid('trim', offset_outline(out, 0.25), z1 - 0.38, z1)                                  # the moulding along each terrace's top
ZTOP = TERR[-1][3]
# the temple's broken walls on top
for x0, y0, x1, y1, h in ((TX - 3.6, TY - 0.8, TX + 3.6, TY - 0.2, 1.8), (TX - 3.6, TY - 0.8, TX - 3.0, TY + 3.0, 2.4), (TX + 3.0, TY - 0.8, TX + 3.6, TY + 2.2, 1.2),
                          (TX - 3.6, TY + 2.6, TX + 1.0, TY + 3.2, 2.8), (TX - 1.2, TY - 0.8, TX - 0.6, TY + 1.4, 1.5)):
    K.box('tuff', x0, y0, x1, y1, ZTOP - 0.1, ZTOP + h)

# ------------------------------------------------------------------ the Hieroglyphic Stairway up its front, its balustrades, the altar
SW = 4.6                                           # the stairway's half-width
SY0, SY1 = TY - 9.5 - 7.5, TY - 3.8 + 1.2          # its foot and its top, on y
NST = 34
for k in range(NST):
    y = SY0 + (SY1 - SY0) * k / NST
    K.box('glyph', TX - SW, y, TX + SW, SY1, -0.2, ZTOP * (k + 1) / NST)
for sx in (-1, 1):                                                              # the balustrades, their carved bands
    x0, x1 = TX + sx * SW, TX + sx * (SW + 1.1)
    prof = [(SY0 - 0.2, -0.2), (SY0 - 0.2, 0.9), (SY1, ZTOP + 0.9), (SY1 + 0.6, ZTOP + 0.9), (SY1 + 0.6, -0.2)]
    K.prism_x('trim', min(x0, x1), max(x0, x1), prof)
    for j in range(5):
        t = (j + 0.5) / 5
        y = SY0 + (SY1 - SY0) * t
        K.box('glyph', min(x0, x1) - 0.04, y - 0.5, max(x0, x1) + 0.04, y + 0.5, ZTOP * t + 0.15, ZTOP * t + 0.95)
K.box('trim', TX - 1.6, SY0 - 3.2, TX + 1.6, SY0 - 1.2, -0.2, 1.0)             # the altar at its foot
K.box('glyph', TX - 1.4, SY0 - 3.0, TX + 1.4, SY0 - 1.4, 1.0, 1.25)

# ------------------------------------------------------------------ the court before the stairway, the ball court beside it
slab('court', M['cpPlaza'], [PL.xy(x, y) for x, y in ((TX - 7.0, SY0 - 6.0), (TX + 7.0, SY0 - 6.0), (TX + 7.0, SY0 + 0.5), (TX - 7.0, SY0 + 0.5))], G - 0.002, G + 0.0012,
     margin=0.006)
BX0, BX1, BY0, BY1 = -19.0, -8.0, -15.0, 2.0      # the ball court's outside, x and y
AW = 2.6                                          # the alley's half-width
BCX = (BX0 + BX1) / 2
slab('alley', M['cpPlaza'], [PL.xy(x, y) for x, y in ((BCX - AW, BY0 - 0.3), (BCX + AW, BY0 - 0.3), (BCX + AW, BY1 + 0.3), (BCX - AW, BY1 + 0.3))], G - 0.002, G + 0.0012,
     margin=0.006)
for sx in (-1, 1):
    xi, xo = BCX + sx * AW, BCX + sx * (BX1 - BX0) / 2
    lo, hi = min(xi, xo), max(xi, xo)
    # the bench: low, then the sloping face up to the wall, then the wall's top and the building on it
    prof = [(xi, 0.6), (xi + sx * 0.5, 0.6), (xi + sx * 2.1, 2.4), (xi + sx * 2.1, 3.4), (xo, 3.4), (xo, -0.2), (xi, -0.2)]
    K.prism_y('tuff', BY0, BY1, prof)
    K.prism_y('trim', BY0, BY1, [(xi, -0.2), (xi, 0.75), (xi + sx * 0.75, 0.75), (xi + sx * 0.75, -0.2)])
    for y0, y1 in ((BY0 + 1.0, BY0 + 7.0), (BY1 - 7.0, BY1 - 1.0)):                    # the rooms on top, their broken walls
        xa, xb = sorted((xi + sx * 2.6, xo - sx * 0.3))
        K.box('tuff', xa, y0, xb, y0 + 0.6, 3.3, 5.0)
        K.box('tuff', xa, y1 - 0.6, xb, y1, 3.3, 4.4)
        K.box('tuff', xa if sx > 0 else xb - 0.6, y0, (xa + 0.6) if sx > 0 else xb, y1, 3.3, 4.7)
        K.box('tuff', xb - 0.6 if sx > 0 else xa, y0, xb if sx > 0 else xa + 0.6, y1, 3.3, 4.1)
    for y in (BY0 + 4.0, (BY0 + BY1) / 2, BY1 - 4.0):                                 # the markers' plain stones along the bench
        K.box('trim', xi + sx * 1.3 - 0.35, y - 0.35, xi + sx * 1.3 + 0.35, y + 0.35, 1.4, 2.2)

# ------------------------------------------------------------------ the great ceiba, the forest round the plazas, people
CBX, CBY = 15.0, -10.0
lathe('ceibaTrunk', M['cpBark'], [(2.6 * S, -0.2 * S), (1.2 * S, 1.6 * S), (0.85 * S, 4.0 * S), (0.75 * S, 9.0 * S), (0.0, 9.2 * S)], PL.p(CBX, CBY, 0.0), segs=10)
for k in range(5):                                                              # its buttress roots
    a = 2 * math.pi * k / 5 + 0.3
    K.side_prism('bark', CBX + 0.6 * math.cos(a), CBY + 0.6 * math.sin(a), math.cos(a), math.sin(a), 0.3, [(0.0, -0.2), (2.4, -0.2), (0.0, 2.6)])
for k in range(4):
    a = 2 * math.pi * k / 4 + 0.6
    tube(f'ceibaLimb{k}', M['cpBark'], [PL.p(CBX, CBY, 8.0), PL.p(CBX + 3.0 * math.cos(a), CBY + 3.0 * math.sin(a), 10.2)], 0.35 * S)
blob_cloud('ceibaCrown', M['cpTree'], [(PL.p(CBX + rng.uniform(-4.0, 4.0), CBY + rng.uniform(-3.6, 3.6), 11.0 + rng.uniform(-0.6, 0.8)).to_tuple(), rng.uniform(1.5, 2.1) * S, 0.55)
                                       for _ in range(26)], subdivisions=2)
for k, (x, y) in enumerate(((-19.0, 11.0), (-11.0, 15.0), (-3.0, 17.5), (19.0, 13.0), (21.0, 3.0))):
    if PL.r(x, y) < PL.reach - 3.4:
        tube(f'trunk{k}', M['cpBark'], [PL.p(x, y, -0.2), PL.p(x + 0.3, y, 4.5), PL.p(x, y, 6.5)], 0.38 * S)
        blob_cloud(f'crown{k}', M['cpTree'], [(PL.p(x + rng.uniform(-2.2, 2.2), y + rng.uniform(-2.2, 2.2), 7.6 + rng.uniform(-0.8, 1.0)).to_tuple(),
                                               rng.uniform(1.3, 1.8) * S, 0.75) for _ in range(12)], subdivisions=2)
K.people([(rng.uniform(TX - 6.0, TX + 6.0), rng.uniform(SY0 - 6.0, SY0 - 2.0)) for _ in range(6)] + [(BCX + rng.uniform(-2.0, 2.0), rng.uniform(BY0, BY1)) for _ in range(3)]
         + [(TX + rng.uniform(-2.0, 2.0), TY - 2.4, ZTOP) for _ in range(2)], PL.people_scale(), seed=755)

K.build({'tuff': M['cpTuff'], 'trim': M['cpTrim'], 'glyph': M['cpGlyph'], 'bark': M['cpBark']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('copan')
