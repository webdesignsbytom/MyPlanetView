# Mount Kenya National Park in the high-quality look (hq.py, scenery.py): Africa's second-highest mountain,
# an old volcano's plug worn to a crown of jagged peaks on the equator. The twin summits of Batian and Nelion
# rise over ribbed dark rock and couloirs, the last glaciers and snowfields lying on their shelves (scenery's
# mountain, its snow kept high); below, the Afro-alpine moorland of tussock grass on the long lower slopes,
# and round the foot the dark montane forest in thick clumps. Drawn in tile units; the mountain's height cut
# down to fit.
# Run: blender -b --factory-startup -P mount-kenya-national-park.py -- mount-kenya-national-park-1024.png 1024 mount-kenya-national-park.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
land = Land(grass=('#8a9452', '#96a05d'), earth='#7a6a52', cut='#665844')
H = 1.0
mt = mountain(land, (0.0, 0.1), radius=1.1, height=H, seed=6, snowline=0.6, ribs=8,
              rock=('#57524d', '#635d56'), snow='#f3f5f8', scree='#777067')
land.build(rings=340, segs=1100)


def forest(x, y):
    """The montane forest round the foot in thick clumps, thinning up into the moorland."""
    rel = mt.field(x, y)[0] / H
    clump = (mnoise.noise(Vector((x * 2.8, y * 2.8, 7.3))) + 0.15) * 6.0
    return min(clump, (0.1 - rel) * 12.0)


wood(land, forest, kind='mixed', size=0.055, density=2.0, cap=380, seed=4, colours=('#2c4d2a', '#36592f', '#264326'), gaps=0.1, edge=0.0)
grass_drifts(land, lambda x, y: min(0.5, (0.45 - mt.field(x, y)[0] / H) * 4.0), size=0.03, cap=420, seed=17,
             colours=('#9c9550', '#8a8a4a', '#a8a35e'))

render('mount-kenya-national-park')
