# My Planet View HQ mini-diorama, metre-based original geometry.
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
def blendcol(a,b,t):
    a=lin(a) if isinstance(a,str) else a;b=lin(b) if isinstance(b,str) else b
    t=min(1,max(0,t));return tuple(a[i]*(1-t)+b[i]*t for i in range(4))

def color_terrain(ob, mat, colorfn):
    """Interpolated point colour mixed with the physically based surface's noise texture.
    This keeps geology and vegetation transitions organic, avoiding material-index stripes."""
    mat=mat.copy()
    me=ob.data
    attr=me.color_attributes.new(name='Landform colour',type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(me.vertices):
        attr.data[i].color=colorfn(v.co)
    me.materials.clear();me.materials.append(mat)
    for p in me.polygons:p.material_index=0
    nt=mat.node_tree;n,l=nt.nodes,nt.links
    node=next((q for q in n if q.label=='Continuous landform tint'),None)
    if node is None:
        b=n['Principled BSDF'];color=b.inputs['Base Color'];source=color.links[0].from_socket if color.is_linked else None
        va=n.new('ShaderNodeVertexColor');va.layer_name='Landform colour';va.label='Continuous landform tint'
        mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.32
        l.new(va.outputs['Color'],mix.inputs[1])
        if source:l.new(source,mix.inputs[2])
        else:mix.inputs[2].default_value=(.75,.75,.75,1)
        l.new(mix.outputs['Color'],color)

def forest(pl,spots,seed=11,tree_h=5,radius=2,colors=('leaf','leafDark'),trunks=False,surface=True):
    """Bunched smooth crowns; all positions are in metres and may be draped over the landform."""
    rng=random.Random(seed);blobs={c:[] for c in colors};bpy.context.view_layer.update()
    for i,spot in enumerate(spots):
        x,y=spot[:2];r=spot[2] if len(spot)>2 else radius
        if pl.r(x,y)+r*1.2>pl.reach-1:continue
        z=surface_z(pl,x,y) if surface else 0
        if z is None:continue
        h=tree_h*(r/radius)*rng.uniform(.76,1.18);c=rng.choice(colors)
        if trunks:cylinder('Tree trunk',M['trunk'],r*.11*pl.S,h*.7*pl.S,pl.p(x,y,z-.1),segs=8,r2=r*.07*pl.S)
        for k in range(6):
            a=k*math.tau/6+rng.uniform(-.25,.25);rad=r*rng.uniform(.44,.68)
            ctr=pl.p(x+r*.42*math.cos(a),y+r*.42*math.sin(a),z+h*.60+rng.uniform(-.04,.22)*h)
            blobs[c].append((ctr,rad*pl.S,rng.uniform(.86,1.13)))
        blobs[c].append((pl.p(x,y,z+h*.85),r*.56*pl.S,1.12))
    for c,bl in blobs.items():
        if bl:blob_cloud('Canopy '+c,M[c],bl,subdivisions=3)

def landform(pl,name,cx,cy,rx,ry,profile,mats,pick,seed=1,segs=80,rough=.06,base=0,smooth=True):
    """Closed irregular ring mesh from a profile of fractional radius and height in metres.
    Radius goes from outside at bottom to inside at top, including stepped/indented crater rims."""
    lr=random.Random(seed);vs=[];fs=[];mi=[];ph=[lr.uniform(0,math.tau) for _ in range(4)]
    for i,(r,z) in enumerate(profile):
        for k in range(segs):
            a=k*math.tau/segs;wav=.55*math.sin(5*a+ph[0])+.27*math.sin(9*a+ph[1])+.18*math.sin(17*a+ph[2]);dr=1+rough*wav*(.4+.6*r)
            dz=rough*.35*(profile[-1][1]-profile[0][1])*math.sin(7*a+ph[3])*r*min(1,i*.5)
            vs.append(tuple(pl.p(cx+rx*r*dr*math.cos(a),cy+ry*r*dr*math.sin(a),base+z+dz)))
    for i in range(len(profile)-1):
        for k in range(segs):
            j=(k+1)%segs;fs.append((i*segs+k,i*segs+j,(i+1)*segs+j,(i+1)*segs+k));mi.append(pick(i,(k+.5)*math.tau/segs,(profile[i][0]+profile[i+1][0])/2,(profile[i][1]+profile[i+1][1])/2))
    fs.append(tuple(reversed(range(segs))));mi.append(pick(0,0,1,0))
    fs.append(tuple(range((len(profile)-1)*segs,len(profile)*segs)));mi.append(pick(len(profile)-1,0,profile[-1][0],profile[-1][1]))
    return mesh_obj(name,vs,fs,mats,mi,smooth)

def mesh_obj(name,verts,faces,mats,indices=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    for mat in mats:me.materials.append(mat)
    for i,f in enumerate(me.polygons):
        f.material_index=indices[i] if indices is not None else 0
        f.use_smooth=smooth
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    return ob

def random_spots(pl,n,area,keep,rmin,rmax,seed=5,min_dist=0):
    lr=random.Random(seed);out=[]
    for _ in range(n*25):
        x=lr.uniform(area[0],area[1]);y=lr.uniform(area[2],area[3]);r=lr.uniform(rmin,rmax)
        if pl.r(x,y)+r*1.15 >pl.reach-1 or not keep(x,y) or any((x-a)**2+(y-b)**2<(min_dist+(r+c)*.19)**2 for a,b,c in out):continue
        out.append((x,y,r))
        if len(out)==n:break
    return out

def role_materials(K,extra=None):
    out={'stone':M['limestone'],'trim':M['whiteStone'],'shade':M['travertineDark'],'roof':M['slate'],'glass':M['window'],'door':M['door'],'dark':M['shadow'],'recess':M['shadow'],'palm':M['leaf'],'iron':M['iron'],'lampGlass':M['white'],'brick':M['brick'],'white':M['white'],'wood':M['wood'],'gold':M['gold'],'green':M['leaf'],'steel':M['steel']}
    out.update(extra or {});return out

def surface_z(pl,x,y):
    sc=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    hit=sc.ray_cast(dg,pl.p(x,y,1000),Vector((0,0,-1)))
    return (hit[1].z-G)/pl.S if hit[0] else None

def terrain_tile(pl,height,pick,mats,radial=44,segs=160):
    """The tile top and rim are one terrain, with edge colours continuously down its side."""
    R=PLINTH_R-.008
    cylinder('plinth',M['wood'],PLINTH_R,.085,(0,0,G-.17),segs=160,bevel=.008)
    vs=[tuple(pl.p(pl.ox,pl.oy,height(pl.ox,pl.oy)))]
    for i in range(1,radial+1):
        r=R*i/radial
        for k in range(segs):
            a=k*math.tau/segs;x=pl.ox+r*math.cos(a)/pl.S;y=pl.oy+r*math.sin(a)/pl.S
            vs.append(tuple(pl.p(x,y,height(x,y))))
    fs=[];mi=[]
    def face(ids):
        fs.append(ids);x=sum(vs[i][0] for i in ids)/len(ids)/pl.S+pl.ox;y=sum(vs[i][1] for i in ids)/len(ids)/pl.S+pl.oy
        mi.append(pick(x,y))
    for k in range(segs):face((0,1+k,1+(k+1)%segs))
    for i in range(radial-1):
        a=1+i*segs;b=a+segs
        for k in range(segs):
            j=(k+1)%segs;face((a+k,b+k,b+j,a+j))
    topcount=len(fs);edge=1+(radial-1)*segs;low=len(vs)
    for k in range(segs):
        a=math.tau*k/segs;vs.append((PLINTH_R*math.cos(a),PLINTH_R*math.sin(a),G-.085))
    for k in range(segs):
        j=(k+1)%segs;face((edge+j,edge+k,low+k,low+j))
    fs.append(tuple(reversed(range(low,low+segs))));mi.append(0)
    ob=mesh_obj('turf',vs,fs,mats,mi,True)
    for p in ob.data.polygons:
        if p.index>=topcount:p.use_smooth=False
    return ob

# Viñales Valley: steep rounded karst mogotes, tobacco fields and traditionally roofed fincas.
setup('grass',base=False)
if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
    bpy.context.scene.cycles.use_denoising=False
    bpy.context.scene.cycles.samples = min(bpy.context.scene.cycles.samples, 48)
    bpy.context.scene.render.threads_mode='FIXED'
    bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
S=.013;PL=Plan(S);K=Kit(PL)
M['field']=material('Cultivated tobacco field','#a45c39',.88,vary='#bc7949',vary_scale=20,bump=.22,bump_scale=130)
M['meadow']=material('Valley pasture','#81a94e',.87,vary='#9dbb67',vary_scale=8,bump=.20,bump_scale=160)
M['cropsoil']=material('Red tropical soil','#91482e',.9,vary='#b77349',vary_scale=18,bump=.25,bump_scale=115)
M['road2']=material('Winding red earth lane','#bc946e',.88,vary='#cea880',bump=.18,bump_scale=145)
M['rockK']=material('Weathered limestone mogote','#a1a699',.92,vary='#c2c0a5',vary_scale=9,bump=.42,bump_scale=95)
M['rockK'].node_tree.nodes.get('Bump').inputs['Distance'].default_value=.015
M['rockD']=material('Limestone shadowed cleft','#808c79',.88,vary='#a4aa93',vary_scale=15,bump=.27,bump_scale=120)
M['jungle']=material('Green canopy on mogote','#548242',.88,vary='#83a45e',vary_scale=28,bump=.48,bump_scale=65)
M['jungle2']=material('Light green rocky vegetation','#719c50',.90,vary='#9db762',vary_scale=23,bump=.43,bump_scale=90)
M['leaf']=material('Leaf medium green','#649b42',.85,vary='#8cb65b')
M['leafDark']=material('Deep green leaves','#3f7537',.84,vary='#5c8c43')
M['thatch']=layered('Dry palm thatch',['#725c3a','#a18454','#c6aa70'],scale=19,distortion=4,rough=.92,bump=.33,bump_scale=125,axis='Z')
M['boards']=material('Weathered tobacco barn wood','#9a7950',.90,vary='#bda27a',vary_scale=15,bump=.19,bump_scale=145)
M['cream2']=material('Limewash farmhouse','#e3d9bb',.86,vary='#c9b99a')
M['roof2']=material('Weathered terracotta tiles','#ad6950',.85,vary='#c28e68')
def lane(y):return -7.5+9*math.sin((y+16)/40)
def kind(x,y):
    if abs(x-lane(y))<3.2 and y<55:return 2
    if y<-8 and abs(x-lane(y))>6 and abs(x)<90 and y>-91:return 0
    return 1
def height(x,y):return 1.8*math.exp(-((x+22)/68)**2-((y-60)/34)**2)
terrain_tile(PL,height,kind,[M['field'],M['meadow'],M['road2']],radial=120,segs=320)
# Flat-sided, eroded mogotes with convex crowns; irregular ring geometry creates steep karst cliffs.
def mogote(name,x,y,rx,ry,h,seed):
    profile=[(1,0),(1.02,3),(.93,7),(.89,h*.18),(.91,h*.30),(.83,h*.34),(.86,h*.49),(.80,h*.55),(.80,h*.72),(.72,h*.77),(.61,h*.87),(.44,h*.96),(.25,h),(.08,h*1.01)]
    dense=[]
    for (ra,za),(rb,zb) in zip(profile,profile[1:]):
        for i in range(4):
            t=i/4;dense.append((ra+(rb-ra)*t,za+(zb-za)*t))
    dense.append(profile[-1])
    def pick(i,a,r,z):
        if z>h*.79:return 2 if math.sin(a*5+seed)>.1 else 3
        v=math.sin(7*a+seed)+.6*math.sin(13*a-2*z/h)
        return (2 if v>.1 else (0 if v>-.8 else 1)) if z>h*.15 else 3
    rr=random.Random(seed);N=96;vv=[];ff=[]
    ph=[rr.uniform(0,math.tau) for i in range(4)]
    joints=[(rr.randrange(N),rr.uniform(.10,.19),rr.uniform(1.0,2.7)) for j in range(8)]
    for r,z in dense:
        for k in range(N):
            a=k*math.tau/N
            grooves=sum(de*math.exp(-(min(abs(k-j),N-abs(k-j))/w)**2) for j,de,w in joints)
            radius=r*(1+.06*math.sin(3*a+ph[0])+.05*math.sin(9*a+ph[1])-.8*grooves+.035*math.sin(a*6+z*.04))
            zz=z+1.2*math.sin(5*a+ph[2])*r+.6*math.sin(13*a+ph[3]+z*.12)*r
            vv.append(tuple(PL.p(x+rx*radius*math.cos(a),y+ry*radius*math.sin(a),zz)))
    for j in range(len(dense)-1):
        for k in range(N):m=(k+1)%N;ff.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
    ff.append(tuple(range((len(dense)-1)*N,len(dense)*N)))
    ob=mesh_obj(name,vv,ff,[M['rockK']],smooth=False)
    caveA=4.23 if seed%2 else 4.54
    # Depress an elliptical patch into the front foot of the mogote, then darken the recess.
    for v in ob.data.vertices:
        X=v.co.x/S-x;Y=v.co.y/S-y;z=(v.co.z-G)/S;a=math.atan2(Y/ry,X/rx)%(math.tau)
        f=((a-caveA)/.23)**2+((z-h*.15)/(h*.13))**2
        if f<1:
            dr=.27*(1-f)**.75;v.co.x-=(X*dr*S);v.co.y-=(Y*dr*S)
    ob.data.update()
    def tint(v):
        X=v.x/S-x;Y=v.y/S-y;z=(v.z-G)/S;a=math.atan2(Y/ry,X/rx)
        # Rock clefts behind a continuous canopy, in organic vertical pockets.
        vegetation=.06+.48*math.sin(6*a+seed+.7*z/h)+.14*math.sin(15*a-2*z/h)+.12*math.sin(z*.19+3*a)
        vegetation=max(vegetation,(z/h-.71)*4.6,(.15-z/h)*5.4)
        stone=blendcol('#555c54','#c8c5b7',.56+.34*math.sin(a*9+seed)+.10*math.sin(z*.52+a*5))
        cave=((a%math.tau-caveA)/.23)**2+((z-h*.15)/(h*.13))**2
        if cave<.81:stone=blendcol('#202924',stone,max(0,(cave-.40)/.41))
        return blendcol(stone,blendcol('#426e35','#8daf5e',.52+.42*math.sin(a*7+z*.22)),max(0,min(1,vegetation)) if cave>1 else .02)
    color_terrain(ob,M['rockK'],tint)
    return ob
mogote('Tall broad limestone mogote',-44,41,35,38,69,12)
mogote('Twin rounded mogote',32,54,41,30,60,23)
mogote('Foreground rounded karst spur',60,11,23,23,43,7)
# Trees positioned across actual terrain and hill surfaces, rather than floating crowns.
spots=[]
for cx,cy,rx,ry,hh in [(-44,41,35,38,69),(32,54,41,30,60),(60,11,23,23,43)]:
    rr=random.Random(int(hh)*9)
    for j in range(160):
        x=cx+rr.uniform(-rx,rx);y=cy+rr.uniform(-ry,ry)
        if PL.r(x,y)>106:continue
        z=surface_z(PL,x,y)
        if z is None:continue
        if z>hh*.68 or z<hh*.15:
            spots.append((x,y,rr.uniform(1.1,2.4)))
    for j in range(4):
        a=j*math.tau/4; x=cx+rx*.33*math.cos(a);y=cy+ry*.33*math.sin(a);z=surface_z(PL,x,y)
        if z is not None:K.palm(x,y,7.8,z=z)
forest(PL,spots,seed=44,tree_h=4.6,radius=2.0,colors=('leaf','leafDark','jungle2'),trunks=True)
# Productive parallel tobacco rows, furrows set into exposed red soil.
rng=random.Random(14);leaves=[bmesh.new(),bmesh.new(),bmesh.new()]
for side in (-1,1):
    for i in range(10):
        x=side*(14+i*6.7)
        y0=-88+max(0,abs(x)-47)*.54;y1=-14 if side<0 else -22
        pts=[]
        for j in range(22):
            y=y0+(y1-y0)*j/21
            xx=x+1.2*math.sin(y*.06+side)
            if PL.r(xx,y)<110 and abs(xx-lane(y))>6:
                pts.append(PL.p(xx,y,height(xx,y)+.20))
                # Crown of elongated, broad individual tobacco leaves.
                for k in range(5):
                    a=k*math.tau/5+rng.uniform(-.12,.12)
                    L=rng.uniform(1.2,1.7);w=.47;z=height(xx,y)
                    p0=PL.p(xx,y,z+.30);tip=PL.p(xx+L*math.cos(a),y+L*math.sin(a),z+.50)
                    mid=PL.p(xx+L*.51*math.cos(a),y+L*.51*math.sin(a),z+1.25)
                    left=mid+Vector((-math.sin(a)*w*S,math.cos(a)*w*S,0));right=mid-Vector((-math.sin(a)*w*S,math.cos(a)*w*S,0))
                    bm=leaves[(i+j+k)%3];v=[bm.verts.new(q) for q in [p0,left,mid,right,tip]]
                    for ix in [(0,1,2),(1,4,2),(0,2,3),(2,4,3)]:bm.faces.new([v[j] for j in ix])
        if len(pts)>2:tube('Raised red-earth furrow',M['cropsoil'],pts,.53*S,2)
for i,bm in enumerate(leaves):
    ob=finish('Broad tobacco leaf rows '+str(i),bm,M[('leaf','leafDark','jungle2')[i]],smooth_all=True)
    sol=ob.modifiers.new('Leaf thickness','SOLIDIFY');sol.thickness=.002
# Tobacco curing barn: very steep thatch to almost ground level, actual open gable
# with a timber frame and hanging tobacco leaf bunches.
M['dryLeaf']=material('Hanging drying tobacco leaves','#a87c36',.9,vary='#79512b',bump=.24)
def barn(x,y,w,d):
    x0=x-w/2;x1=x+w/2;y0=y-d/2;y1=y+d/2;e=1.65;h=10.3
    # Ridge runs along y; end faces remain open.
    for xx in (x0,x1):
        K.box('boards',xx-.15,y0,xx+.15,y1,.08,e+.25)
    K.box('boards',x0,y1-.15,x1,y1,.08,e)
    K.prism_y('boards',y1-.2,y1,[(x0,e),(x1,e),(x,h)])
    for xx in (x0+.18,x1-.18):
        for yy in (y0+.15,y1-.15):
            K.box('boards',xx-.17,yy-.15,xx+.17,yy+.15,.03,e+.5)
    bm=bmesh.new()
    for sg in (-1,1):
        xa=x+sg*(w/2+.55)
        K.prism_y('thatch',y0-.5,y1+.5,[(xa,e-.32),(x,h),(x,h-.46),(xa,e-.68)])
        for j in range(1,25):
            t=j/25;xx=xa+(x-xa)*t;zz=e-.32+(h-e+.32)*t+.055
            tube('Thatch roof layered bundles',M['thatch'],[PL.p(xx,y0-.54,zz),PL.p(xx,y1+.54,zz)],.08*S,1)
    for yy in (y0+.25,y1-.25):
        for xx in (x0,x1):bar('Barn timber rafter',M['boards'],PL.p(xx,yy,e),PL.p(x,yy,h-.4),.17*S)
    for i in range(4):
        zz=2.2+i*1.35;half=w*.5*(1-zz/h)
        bar('Tobacco hanging rack',M['boards'],PL.p(x-half,y0+.38,zz),PL.p(x+half,y0+.38,zz),.14*S)
        for j in range(8):
            xx=x-half+(2*half)*(j+.4)/8
            # tapering hanging dry leaf silhouettes, distinct ochre against open interior.
            K.relief('dryLeaf',xx,y0+.35,0,-1,-.03,.10,[(-.14,zz),(.15,zz),(.20,zz-.42),(.08,zz-.82),(0,zz-1.00),(-.16,zz-.65)])
barn(-22,-8,18,17)
# A small timber farmhouse with palm-thatch roof and open porch.
x0,y0,x1,y1=9,-10,21,0
K.box('boards',x0,y0,x1,y1,.1,3.6)
for xx in (11.4,18.6):K.window(xx,y0,1.3,1.5,1.8,0,-1,frame='cream2',glass='dark',depth=.20)
K.portal(15,y0,.13,1.7,2.6,0,-1,orders=1,shape='rect',frame='cream2',inner='boards',door='dark',step=.12)
K.prism_y('thatch',y0-2.35,y1+.65,[(x0-.65,3.65),(x1+.65,3.65),(15,7.5)])
K.box('boards',x0,-12.1,x1,-10.02,-.04,.33)
for xx in (x0+.3,15,x1-.3):K.box('boards',xx-.17,-12.0,xx+.17,-11.66,.28,3.65)
for x,y in [(17,3),(25,-2),(-32,-7),(-6,2),(-58,-22),(52,-49)]:K.palm(x,y,10.5)
K.people([(-5,-22),(1,-32),(-7,-13)],PL.people_scale(2.2))
K.build(role_materials(K,{'boards':M['boards'],'cream2':M['cream2'],'thatch':M['thatch'],'roof2':M['roof2'],'palm':M['leaf'],'dryLeaf':M['dryLeaf']}))
render('vinales')
