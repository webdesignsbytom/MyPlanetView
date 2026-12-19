# My Planet View HQ mini-diorama, metre-based original geometry.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
def leafy_tree(name,x,y,h,r,z=0,seed=1,kind='leaf'):
    # Branched trunk, broad many-lobed crown, all blobs subdivision 3.
    rng=random.Random(seed)
    p=PL.p(x,y,z)
    tube(name+' trunk',M['trunk'],[p,PL.p(x+.07*h,y,z+h*.43),PL.p(x+.025*h,y+.06*h,z+h*.76)],h*.032*S,2)
    groups=[[],[],[]]
    for j in range(7):
        a=j*math.tau/7+rng.uniform(-.18,.18);d=r*rng.uniform(.40,.70)
        cx=x+d*math.cos(a);cy=y+d*math.sin(a);cz=z+h*rng.uniform(.65,.85)
        tube(name+' branch',M['trunk'],[PL.p(x+.07*h,y,z+h*.40),PL.p(cx*.5+x*.5,cy*.5+y*.5,z+h*.61),PL.p(cx,cy,cz)],h*.014*S,1)
        for k in range(10):
            b=rng.uniform(0,math.tau);dr=r*rng.uniform(.04,.32)
            groups[(j+k)%3].append((PL.p(cx+dr*math.cos(b),cy+dr*math.sin(b),cz+r*rng.uniform(-.15,.25)),r*rng.uniform(.19,.30)*S,rng.uniform(.79,1.13)))
    for j in range(10):
        a=rng.uniform(0,math.tau);d=rng.uniform(0,r*.3)
        groups[j%3].append((PL.p(x+d*math.cos(a),y+d*math.sin(a),z+h+rng.uniform(-.15,.12)*r),r*rng.uniform(.22,.31)*S,.85))
    for i,cl in enumerate(groups):
        key=kind if i==0 else ('leafDark' if i==1 else 'leafLight')
        blob_cloud(name+' foliage '+str(i),M.get(key,M['leaf']),cl,subdivisions=3)

def role_materials(K,extra=None):
    out={'stone':M['limestone'],'trim':M['whiteStone'],'shade':M['travertineDark'],'roof':M['slate'],'glass':M['window'],'door':M['door'],'dark':M['shadow'],'recess':M['shadow'],'palm':M['leaf'],'iron':M['iron'],'lampGlass':M['white'],'brick':M['brick'],'white':M['white'],'wood':M['wood'],'gold':M['gold'],'green':M['leaf'],'steel':M['steel']}
    out.update(extra or {});return out

# Vlkolínec's brightly limewashed log houses and steep shingle roofs along a mountain lane;
# the characteristic 1770 timber bell tower is the central focal point.
setup('grass')
if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
    bpy.context.scene.cycles.use_denoising=False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
S=.045;PL=Plan(S);K=Kit(PL)
M['grass2']=material('Mountain pasture','#81a751',.87,vary='#a1bd65',vary_scale=8,bump=.31,bump_scale=157)
bpy.data.objects['turf'].data.materials[0]=M['grass2']
M['road2']=material('Packed village lane','#bcb19b',.90,vary='#d1c3aa',vary_scale=20,bump=.26,bump_scale=150)
M['foundation']=masonry('Rubble stone foundations','#b9b3a1','#807e71',scale=38,rough=.87,vary='#d2cbbb')
M['logBlue']=material('Pale blue limewashed logs','#76a9b4',.81,vary='#a7c6c7',vary_scale=17,bump=.12)
M['logGold']=material('Ochre yellow limewashed logs','#c5a04e',.84,vary='#e7cb87',vary_scale=17,bump=.12)
M['logGreen']=material('Muted green limewash','#a5b792',.85,vary='#c2d2ad',vary_scale=17,bump=.12)
M['logWhite']=material('Warm white limewash','#e6dfc9',.83,vary='#c9c5ad',vary_scale=17,bump=.11)
M['roofHQ']=material('Dark weathered wooden shingles','#62554a',.89,vary='#908174',vary_scale=16,bump=.35,bump_scale=140)
M['wood2']=material('Aged oak door and framing','#77563a',.81,vary='#9c7651',vary_scale=18,bump=.24,bump_scale=120)
M['tower']=material('Dark weathered bell tower timbers','#776858',.88,vary='#9c8971',vary_scale=14,bump=.24,bump_scale=120)
M['seam']=material('Warm log joint seam','#867f6a',.89)
M['cream']=material('Limewashed timber trim','#f1e7cd',.74)
# Lane curves uphill and passes the bell tower. Real shaped polygon, not a straight stripe.
def lane(y):return 2.1*math.sin((y+3)/13)
ys=[-34+i*1.4 for i in range(50)]
slab('Village lane',M['road2'],[PL.xy(lane(y)-2.8,y) for y in ys]+[PL.xy(lane(y)+2.8,y) for y in reversed(ys)],G-.004,G+.012,margin=.01,ground=True)
def pitched_shingles(x0,x1,y0,y1,h,rise,over=.48):
    a=x0-over;b=x1+over;c=y0-over;d=y1+over;cx=(a+b)/2
    # Gabled shingle roof with a short clipped (half-hip) tip at each end.
    cut=.22;tip=h+rise*(1-cut);half=(b-a)*cut*.5
    vv=[PL.p(a,c,h),PL.p(b,c,h),PL.p(b,d,h),PL.p(a,d,h),PL.p(cx-half,c,tip),PL.p(cx+half,c,tip),PL.p(cx+half,d,tip),PL.p(cx-half,d,tip),PL.p(cx,c+.75,h+rise),PL.p(cx,d-.75,h+rise)]
    bm=bmesh.new();v=[bm.verts.new(q) for q in vv]
    for f in [(0,3,2,1),(0,1,5,4),(2,3,7,6),(0,4,8,9,7,3),(1,2,6,9,8,5),(4,5,8),(6,7,9)]:bm.faces.new([v[i] for i in f])
    finish('Half-hipped shingle roof',bm,M['roofHQ'],smooth_sides=False)
    for j in range(1,21):
        t=j/21;zz=h+rise*t+.038;trim=max(0,(t-(1-cut))/cut)*.75
        for xx in (a+(cx-a)*t,b-(b-cx)*t):
            tube('Overlapping wood shingle row edges',M['roofHQ'],[PL.p(xx,c+trim,zz),PL.p(xx,d-trim,zz)],.057*S,1)
            for k in range(1,int((d-c)/.62)):
                yy=c+trim+(d-c-2*trim)*k/int((d-c)/.62)
                tube('Staggered wooden shingle joints',M['roofHQ'],[PL.p(xx,yy,zz),PL.p(xx+(cx-xx)/22,yy,zz+rise/22)],.023*S,1)
    tube('Shingled ridge cap',M['roofHQ'],[PL.p(cx,c+.75,h+rise+.04),PL.p(cx,d-.75,h+rise+.04)],.12*S,2)
    for yy in (c,d):
        for xx in (a,b):bar('Carved roof bargeboard',M['wood2'],PL.p(xx,yy,h-.07),PL.p(cx+(xx-cx)*cut,yy,tip),.12*S)
def cottage(x,y,w,d,h,wall,side):
    x0=x-w/2;x1=x+w/2;y0=y-d/2;y1=y+d/2
    K.box('foundation',x0-.1,y0-.1,x1+.1,y1+.1,-.06,.55)
    K.box(wall,x0,y0,x1,y1,.52,h+.02)
    K.prism_y(wall,y0,y1,[(x0,h),(x1,h),(x,h+w*.55)])
    # Rounded limewashed logs, overlapping interlocking ends. Dark seams in the core.
    for i in range(int((h-.52)/.29)):
        zz=.66+i*.29
        for xx in (x0,x1):
            tube('Round horizontal limewashed logs',M[wall],[PL.p(xx,y0-.16,zz),PL.p(xx,y1+.16,zz)],.149*S,2)
        for yy in (y0,y1):
            tube('Round interlocking end logs',M[wall],[PL.p(x0-.15,yy,zz+.03),PL.p(x1+.15,yy,zz+.03)],.149*S,2)
    # South gable has miniature timber-framed windows and small attic vent.
    for xx in (x-.25*w,x+.25*w):
        K.window(xx,y0-.17,1.15,.88,1.06,0,-1,frame='cream',glass='glass',depth=.22)
        K.opening('wood2',xx,y0-.1,.74,.95,.15,0,-1,depth=.12)
    K.window(x,y0-.10,h+.50,.55,.62,0,-1,frame='cream',glass='glass',depth=.18,bars=False,sill=False)
    for xx in (x0,x1):
        for yy in (y-.28*d,y+.28*d):
            K.window(xx+(-.17 if xx==x0 else .17),yy,1.18,.88,1.06,-1 if xx==x0 else 1,0,frame='cream',glass='glass',depth=.22)
    xx=x0 if side<0 else x1
    K.portal(xx+side*.16,y,.54,1.04,2.1,side,0,orders=1,shape='rect',frame='cream',inner='wood2',door='wood2',step=.12)
    K.opening('cream',xx+side*.1,y,.39,1.50,.18,side,0,depth=.18)
    for i in range(3):K.box('foundation',xx+side*(.12+i*.22),y-.71,xx+side*(.34+i*.22),y+.71,0,.43-i*.13)
    pitched_shingles(x0,x1,y0,y1,h,w*.55)
    K.chimney(x+.72,y+.7,h+w*.25,1.20,.55,role='foundation',cap='roofHQ')
# Carefully spaced hamlet around an open central foreground and bell tower.
cottage(-10.2,-11.6,7.3,9.5,3.62,'logGold',1)
cottage(-13.9,.4,7.2,9.4,3.58,'logBlue',1)
cottage(-11.1,13,7.0,9.2,3.69,'logWhite',1)
cottage(13.2,-13.0,7.6,10.1,3.75,'logWhite',-1)
cottage(12.5,7.2,8.1,9.2,3.62,'logGold',-1)

# Square two-storey log bell tower on masonry plinth, lantern roof and cross.
tx,ty=1.9,-.9
def square(r,z):return [PL.p(tx+x*r,ty+y*r,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
K.box('foundation',tx-1.88,ty-1.88,tx+1.88,ty+1.88,-.10,.75)
K.box('tower',tx-1.63,ty-1.63,tx+1.63,ty+1.63,.72,4.1)
for i in range(12):
    ps=square(1.62,.85+i*.27)
    for j in range(4):tube('Round bell tower logs',M['tower'],[ps[j],ps[(j+1)%4]],.145*S,2)
K.portal(tx,ty-1.78,.75,1.02,2.25,0,-1,orders=1,shape='rect',frame='wood2',inner='tower',door='wood2',step=.12)
K.box('roofHQ',tx-1.92,ty-1.92,tx+1.92,ty+1.92,4.03,4.20)
K.box('tower',tx-1.43,ty-1.43,tx+1.43,ty+1.43,4.22,5.75)
for i in range(5):
    ps=square(1.43,4.35+i*.27)
    for j in range(4):tube('Upper storey round logs',M['tower'],[ps[j],ps[(j+1)%4]],.143*S,2)
for xx in (-1,1):
    for yy in (-1,1):
        K.box('tower',tx+xx*1.2-.15,ty+yy*1.2-.15,tx+xx*1.2+.15,ty+yy*1.2+.15,5.75,6.82)
lathe('Bronze village bell',M['bronze'],[(.52*S,0),(.41*S,.19*S),(.28*S,.58*S),(.22*S,.74*S)],PL.p(tx,ty,5.86),segs=32)
pyramid('Tall square shingled belfry cap',M['roofHQ'],*PL.xy(tx,ty),PL.p(0,0,6.80).z,3.90*S,2.73*S,rot=math.pi/4,segs=4)
for i in range(1,14):
    t=i/14;ps=square(1.90*(1-t),6.8+2.73*t)
    for j in range(4):tube('Pyramidal roof shingle row',M['roofHQ'],[ps[j],ps[(j+1)%4]],.048*S,1)
K.box('tower',tx-.28,ty-.28,tx+.28,ty+.28,9.53,10.00)
pyramid('Small lantern shingled cap',M['roofHQ'],*PL.xy(tx,ty),PL.p(0,0,10).z,.80*S,.43*S,rot=math.pi/4,segs=4)
bar('Metal cross upright',M['iron'],PL.p(tx,ty,10.42),PL.p(tx,ty,11.1),.079*S)
bar('Metal crossbar',M['iron'],PL.p(tx-.28,ty,10.82),PL.p(tx+.28,ty,10.82),.073*S)
# Small wooden well and its gabled shingled cover.
wx,wy=5.6,-9.0
K.box('foundation',wx-1.18,wy-1.18,wx+1.18,wy+1.18,-.08,.48)
for sg in (-1,1):
    K.box('wood2',wx+sg*.77-.12,wy-.12,wx+sg*.77+.12,wy+.12,.40,2.65)
    for j in range(4):
        tube('Well horizontal log wall',M['wood2'],[PL.p(wx+sg*.90,wy-.90,.56+j*.21),PL.p(wx+sg*.90,wy+.90,.56+j*.21)],.125*S,2)
        tube('Well front log wall',M['wood2'],[PL.p(wx-.90,wy+sg*.90,.56+j*.21),PL.p(wx+.90,wy+sg*.90,.56+j*.21)],.125*S,2)
pitched_shingles(wx-.99,wx+.99,wy-.88,wy+.88,2.62,.93,.20)
# A small stream beside the lane, cut at tile edge in original slab helper.
M['stream']=material('Clear shallow mountain stream','#6fa2ae',.31,vary='#adcad0',bump=.08)
slab('Narrow meandering stream',M['stream'],[PL.xy(lane(y)+3.1,y) for y in ys]+[PL.xy(lane(y)+4.20,y) for y in reversed(ys)],G-.005,G+.006,margin=.01,ground=True)
# Simple timber picket enclosures, rural gardens and evergreen forest at rear.
for x0,y0,x1,y1 in [(-6,-18,-6,-7),(-8,6,-8,18),(5,-19,5,-8),(7,4,7,12),(-20,-10,-20,5)]:
    length=math.hypot(x1-x0,y1-y0);n=int(length/.60)
    for i in range(n+1):
        t=i/n;xx=x0+(x1-x0)*t;yy=y0+(y1-y0)*t
        if PL.r(xx,yy)<30:K.box('wood2',xx-.075,yy-.075,xx+.075,yy+.075,0,.85)
    for z in (.25,.63):bar('Fence rail',M['wood2'],PL.p(x0,y0,z),PL.p(x1,y1,z),.075*S)
for i,(x,y) in enumerate([(-23,-3),(-21,7),(-19,15),(-15,23),(-3,26),(1,26),(19,13),(22,4),(20,-10),(-20,-15)]):
    if PL.r(x,y)<29:fir('Mountain spruce',*PL.xy(x,y),h=(5.2+i%3*.6)*S,r=1.6*S)
for i,(x,y) in enumerate([(-16,-21),(-19,-12),(18,-20),(20,3),(-4,20),(15,16)]):
    if PL.r(x,y)<29:leafy_tree('Village fruit tree',x,y,4.4,1.8,seed=i)
K.people([(-1,-12),(1,-15),(-.5,5),(2,8),(0,19)],PL.people_scale(1.3))
K.build(role_materials(K,{key:M[key] for key in ['foundation','logBlue','logGold','logGreen','logWhite','roofHQ','wood2','cream','tower']}));render('vlkolinec')
