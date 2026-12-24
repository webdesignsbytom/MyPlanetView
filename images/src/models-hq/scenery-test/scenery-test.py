# The test tile for scenery.py (23 Dec 2026): every scenery piece on one landscape, to check them
# against the faults they replace. A massif with snow on its shelves and couloirs at the back right;
# an escarpment at the back left, its high ground wooded with conifers; a meandering stream across
# the front with its bars, cut banks, riffles and sedges, running off the tile at both sides; a
# broadleaf wood at the front right, conifers on the mountain's lower flank, tussock grass in drifts.
# Run: blender -b --factory-startup -P scenery-test.py -- scenery-test-700.png 700 "" 32
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *

setup(base=False)
land = Land()
mountain(land, (0.45, 0.62), 0.62, 0.55, seed=4)
cliff(land, [(-1.25, 0.0), (-0.85, -0.06), (-0.42, 0.12), (-0.12, 0.48)], height=0.2, seed=7)
meander_river(land, [(1.62, -0.12), (0.7, -0.22), (-0.1, -0.5), (-0.85, -0.66), (-1.62, -0.88)], width=0.09, seed=3, bar='pebble')
land.build()
wood(land, (-0.8, 0.72, 0.42), kind='conifer', size=0.03, seed=5)
wood(land, (0.0, 0.2, 0.28), kind='conifer', size=0.026, seed=9, cap=90)
wood(land, (0.6, -0.85, 0.45), kind='broadleaf', size=0.05, seed=6)
grass_drifts(land, seed=8)
render('scenery-test')
