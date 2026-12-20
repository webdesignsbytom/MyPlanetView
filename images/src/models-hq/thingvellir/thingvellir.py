# ProjectWorld HQ landmark • Original editable miniature geometry.
import os, sys, math, random
sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils.noise import noise_vector, noise

def start(scale,top='grass',base=True):
    global S,PL,K
    setup(top,base=base)
    if os.environ.get('MPV_LOCAL_NO_DENOISE')=='1':
        bpy.context.scene.cycles.use_denoising=False
        bpy.context.scene.render.threads_mode='FIXED'
        bpy.context.scene.render.threads=int(os.environ.get('MPV_RENDER_THREADS','4'))
    S=scale;PL=Plan(S);K=Kit(PL)

def material2(role,c,v=None,rough=.82,bump=.21,scale=105,metal=0):
    M[role]=material(role,c,rough,vary=v,vary_scale=16,bump=bump,bump_scale=scale,metallic=metal)
    return M[role]

def rmat(role):
    aliases={'stone':'limestone','trim':'whiteStone','shade':'travertineDark','roof':'slate','glass':'window','door':'door','dark':'shadow'}
    return M[role] if role in M else M[aliases[role]]

def build():
    roles=set(K.solids)|{r for r,d in K.openings}|set(K.blobs)
    K.build({r:rmat(r) for r in roles})

def outline(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

def plane(name,mat,poly,z=.025,ground=True):
    return slab(name,mat,[PL.xy(x,y) for x,y in poly],G-.007,G+z*S,margin=.009,ground=ground)

def rectground(name,mat,x0,y0,x1,y1,z=.025,ground=True):
    return plane(name,mat,outline(x0,y0,x1,y1),z,ground)

def groundcolor(mat):
    bpy.data.objects['turf'].data.materials[0]=mat

def mesh_obj(name,verts,faces,mats,indices=None,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    for mat in mats:me.materials.append(mat)
    for i,f in enumerate(me.polygons):
        f.material_index=indices[i] if indices is not None else 0
        f.use_smooth=smooth
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);return ob

def mixcol(a,b,t):
    a=lin(a) if isinstance(a,str) else a;b=lin(b) if isinstance(b,str) else b
    t=min(1,max(0,t));return tuple(a[i]*(1-t)+b[i]*t for i in range(4))

def terrain_tint(ob,mat,fn):
    mt=mat.copy();me=ob.data
    att=me.color_attributes.new(name='Landform tones',type='FLOAT_COLOR',domain='POINT')
    for i,v in enumerate(me.vertices):att.data[i].color=fn(v.co)
    me.materials.clear();me.materials.append(mt)
    for f in me.polygons:f.material_index=0
    n,l=mt.node_tree.nodes,mt.node_tree.links;b=n['Principled BSDF']
    src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
    vc=n.new('ShaderNodeVertexColor');vc.layer_name='Landform tones'
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.24
    l.new(vc.outputs['Color'],mix.inputs[1])
    if src:l.new(src,mix.inputs[2])
    else:mix.inputs[2].default_value=(.85,.85,.85,1)
    l.new(mix.outputs[0],b.inputs['Base Color'])

def surface_z(x,y):
    bpy.context.view_layer.update()
    result=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),PL.p(x,y,1000),Vector((0,0,-1)))
    return (result[1].z-G)/S if result[0] else None

def rocky(name,x,y,z,rx,ry,h,seed=1,role='rock',a=0):
    # Individually faceted weathered rock, broad irregular angular sides and a chipped cap.
    rng=random.Random(seed);N=rng.choice((6,7,8));verts=[];faces=[]
    theta=[math.tau*k/N+rng.uniform(-.10,.10) for k in range(N)]
    ds=[rng.uniform(.79,1.16) for k in range(N)]
    prof=[(.78,-.07),(1,.17),(.92,.64),(.55,.91),(.26,1.0)]
    for j,(rr,t) in enumerate(prof):
        for k,th in enumerate(theta):
            u=rx*rr*ds[k]*math.cos(th);v=ry*rr*ds[k]*math.sin(th)
            verts.append(tuple(PL.p(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),z+h*(t+rng.uniform(-.045,.045)))))
    for j in range(len(prof)-1):
        for k in range(N):m=(k+1)%N;faces.append((j*N+k,j*N+m,(j+1)*N+m,(j+1)*N+k))
    faces.extend([tuple(reversed(range(N))),tuple(range((len(prof)-1)*N,len(prof)*N))])
    return mesh_obj(name,verts,faces,[M[role]])

def scatter_rocks(name,locations,role='rock',seed=2):
    # Batched angular rock clusters, with unique per-fragment vertex groups.
    rng=random.Random(seed);vs=[];fs=[];mi=[]
    mats=[M[role]]
    for x,y,z,rx,ry,h in locations:
        N=rng.choice((5,6,7,8));start=len(vs);a=rng.uniform(0,math.tau)
        angles=[a+math.tau*k/N+rng.uniform(-.12,.12) for k in range(N)]
        f=[rng.uniform(.83,1.14) for k in angles]
        for j,(r,t) in enumerate(((.84,-.12),(1,.23),(.88,.65),(.45,1.0))):
            for k,th in enumerate(angles):
                vs.append(tuple(PL.p(x+rx*r*f[k]*math.cos(th),y+ry*r*f[k]*math.sin(th),z+h*(t+rng.uniform(-.065,.065)))))
        for j in range(3):
            for k in range(N):m=(k+1)%N;fs.append((start+j*N+k,start+j*N+m,start+(j+1)*N+m,start+(j+1)*N+k))
        fs.append(tuple(start+3*N+k for k in range(N)))
        fs.append(tuple(start+k for k in reversed(range(N))))
    if vs:return mesh_obj(name,vs,fs,mats)

def leafy_tree(name,x,y,h,r,z=0,seed=1,light='leafLight',dark='leafDark'):
    rng=random.Random(seed)
    tx=x+rng.uniform(-.16,.16)*r;ty=y+rng.uniform(-.15,.15)*r
    tube(name+' branching trunk',M['trunk'],[PL.p(x,y,z-.10),PL.p(tx,ty,z+h*.43),PL.p(tx+.1*r,ty,z+h*.80)],h*.027*S,2)
    clusters=[[],[],[]]
    for i in range(7):
        a=i*math.tau/7+rng.uniform(-.3,.3);d=r*rng.uniform(.40,.78)
        xx=tx+d*math.cos(a);yy=ty+d*math.sin(a);zz=z+h*rng.uniform(.68,.88)
        tube(name+' twig',M['trunk'],[PL.p(tx,ty,z+h*.4),PL.p((tx+xx)*.5,(ty+yy)*.5,zz-.2*h),PL.p(xx,yy,zz)],h*.010*S,1)
        for j in range(6):
            b=rng.uniform(0,math.tau);d2=r*rng.uniform(.06,.30)
            clusters[(i+j)%3].append((PL.p(xx+d2*math.cos(b),yy+d2*math.sin(b),zz+r*rng.uniform(-.1,.16)),r*rng.uniform(.22,.39)*S,rng.uniform(.67,1.05)))
    for j in range(5):
        clusters[j%3].append((PL.p(tx+r*rng.uniform(-.25,.25),ty+r*rng.uniform(-.25,.25),z+h-r*rng.uniform(0,.2)),r*.36*S,.79))
    for j,b in enumerate(clusters):blob_cloud(name+' foliage '+str(j),M.get(('leaf',dark,light)[j],M['leaf']),b,subdivisions=2)

def foliage_patch(name,spots,seed=5):
    # Batches varied crown shapes; each trunk reaches its crown.
    rng=random.Random(seed);parts={k:[] for k in ('leaf','leafDark','leafLight')}
    for x,y,z,h,r in spots:
        if PL.r(x,y)+r>PL.reach-1:continue
        if h>r*1.1:
            tube(name+' branch',M['trunk'],[PL.p(x,y,z-.1),PL.p(x+r*.12,y,z+h*.50),PL.p(x-r*.08,y+r*.1,z+h*.81)],max(h*.022,.03)*S,1)
        for k in range(8):
            a=math.tau*k/8+rng.uniform(-.3,.3);d=r*rng.uniform(.3,.67);c=rng.choice(list(parts))
            parts[c].append((PL.p(x+math.cos(a)*d,y+math.sin(a)*d,z+h*rng.uniform(.50,.80)),S*r*rng.uniform(.28,.48),rng.uniform(.7,1.12)))
        parts[rng.choice(list(parts))].append((PL.p(x,y,z+h*.87),r*.49*S,.78))
    for k,pts in parts.items():
        if pts:blob_cloud(name+' '+k,M.get(k,M['leaf']),pts,subdivisions=2)

def palm(name,x,y,h,r,seed=1,z=0):
    rng=random.Random(seed)
    def p(t):return PL.p(x+h*.08*t*t,y+h*.035*t,z+h*t)
    tube(name+' trunk',M['trunk'],[p(j/14) for j in range(15)],h*.027*S,2)
    for j in range(2,16):
        cylinder(name+' bark rings',M['trunk'],h*.030*S*(1-j*.015),h*.010*S,p(j/16),segs=12)
    top=p(1);groups=[bmesh.new() for _ in range(3)]
    for j in range(10):
        a=math.tau*j/10+rng.uniform(-.12,.12);ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux
        length=r*rng.uniform(.8,1.12)
        def rach(t):return top+Vector((ux*length*t*S,uy*length*t*S,(r*(.40*math.sin(math.pi*t)-.39*t*t))*S))
        tube(name+' frond',M['leafDark'],[rach(i/15) for i in range(16)],r*.013*S,1)
        for k in range(2,15):
            t=k/15;c=rach(t);L=length*.27*math.sin(math.pi*t)**.7
            for sg in (-1,1):
                bm=groups[(j+k)%3];tip=c+Vector(((ux*.24+vx*sg)*L*S,(uy*.24+vy*sg)*L*S,-L*.38*S))
                mid=(c+tip)*.5+Vector((0,0,L*.10*S));wd=L*.12*S
                v=[bm.verts.new(p) for p in (c,mid+Vector((ux*wd,uy*wd,0)),tip,mid-Vector((ux*wd,uy*wd,0)))]
                bm.faces.new(v)
    for j,bm in enumerate(groups):
        ob=finish(name+' leaves',bm,M.get(('leaf','leafDark','leafLight')[j],M['leaf']),smooth_all=True)
        mo=ob.modifiers.new('leaf thickness','SOLIDIFY');mo.thickness=.0008

def terrain_tile(h,pick,mats,radial=58,segs=180):
    R=PLINTH_R-.008
    cylinder('plinth',M['wood'],PLINTH_R,.085,(0,0,G-.17),segs=192,bevel=.008)
    vs=[tuple(PL.p(PL.ox,PL.oy,h(PL.ox,PL.oy)))]
    for i in range(1,radial+1):
        r=R*i/radial
        for k in range(segs):
            a=math.tau*k/segs;x=PL.ox+r*math.cos(a)/S;y=PL.oy+r*math.sin(a)/S
            vs.append(tuple(PL.p(x,y,h(x,y))))
    fs=[];mi=[]
    def face(inds):
        fs.append(inds)
        x=sum(vs[i][0] for i in inds)/len(inds)/S+PL.ox;y=sum(vs[i][1] for i in inds)/len(inds)/S+PL.oy
        mi.append(pick(x,y))
    for k in range(segs):face((0,1+k,1+(k+1)%segs))
    for i in range(radial-1):
        a=1+i*segs;b=a+segs
        for k in range(segs):
            j=(k+1)%segs;face((a+k,b+k,b+j,a+j))
    top=len(fs);edge=1+(radial-1)*segs;low=len(vs)
    for k in range(segs):
        a=math.tau*k/segs;vs.append((PLINTH_R*math.cos(a),PLINTH_R*math.sin(a),G-.085))
    for k in range(segs):
        j=(k+1)%segs;face((edge+j,edge+k,low+k,low+j))
    fs.append(tuple(reversed(range(low,low+segs))));mi.append(0)
    ob=mesh_obj('turf',vs,fs,mats,mi,True)
    for f in ob.data.polygons:
        if f.index>=top:f.use_smooth=False
    return ob

def gable_tile(name,x0,y0,x1,y1,z,rise,role,along='y',over=.27,rows=13):
    # The roof is an integral watertight solid with raised actual tile seams.
    if along=='y':
        a=x0-over;b=x1+over;c=y0-over;d=y1+over;mid=(a+b)/2
        K.prism_y(role,c,d,[(a,z),(b,z),(mid,z+rise)])
        for j in range(1,rows):
            t=j/rows;zz=z+rise*t+.035
            for xx in (a+(mid-a)*t,b+(mid-b)*t):
                tube(name+' tile course',M[role],[PL.p(xx,c,zz),PL.p(xx,d,zz)],.052*S,1)
            for side,edge in ((-1,a),(1,b)):
                xx=edge+(mid-edge)*t
                for k in range(int((d-c)/.72)):
                    y=c+(k+.52*(j%2))*.72
                    if c+.10<y<d-.1:
                        tube(name+' staggered pan seam',M[role],[PL.p(xx,y,zz),PL.p(xx+(mid-edge)/rows*.70,y,zz+rise/rows*.70)],.025*S,1)
        tube(name+' rounded ridge',M[role],[PL.p(mid,c,z+rise+.055),PL.p(mid,d,z+rise+.055)],.132*S,2)
    else:
        a=x0-over;b=x1+over;c=y0-over;d=y1+over;mid=(c+d)/2
        K.prism_x(role,a,b,[(c,z),(d,z),(mid,z+rise)])
        for j in range(1,rows):
            t=j/rows;zz=z+rise*t+.035
            for yy in (c+(mid-c)*t,d+(mid-d)*t):
                tube(name+' tile course',M[role],[PL.p(a,yy,zz),PL.p(b,yy,zz)],.052*S,1)
                for k in range(int((b-a)/.74)):
                    x=a+(k+.5*(j%2))*.74
                    if a+.1<x<b-.1:
                        tube(name+' pan seam',M[role],[PL.p(x,yy,zz),PL.p(x,yy+(mid-yy)/rows,zz+rise/rows*.68)],.025*S,1)
        tube(name+' ridge',M[role],[PL.p(a,mid,z+rise+.045),PL.p(b,mid,z+rise+.045)],.13*S,2)

def cross(x,y,z,h,role='iron'):
    bar('Finial cross shaft',rmat(role),PL.p(x,y,z),PL.p(x,y,z+h),.10*S)
    bar('Finial cross arm',rmat(role),PL.p(x-h*.29,y,z+h*.65),PL.p(x+h*.29,y,z+h*.65),.10*S)

def stair(x0,x1,y0,y1,z0,z1,n,role='stone'):
    prof=[(y0,z0-.09),(y1,z0-.09),(y1,z1)]
    for i in range(n-1,-1,-1):
        y=y0+(y1-y0)*i/n;prof.extend([(y,z0+(z1-z0)*(i+1)/n),(y,z0+(z1-z0)*i/n)])
    K.prism_x(role,x0,x1,prof)

def people(spots):
    for i,(x,y) in enumerate(spots):
        if PL.r(x,y)<PL.reach-2:
            person('Visitor',*PL.xy(x,y),.7*i,['red','blue','white','green'][i%4] if ['red','blue','white','green'][i%4] in M else 'white',scale=PL.people_scale(1.15))

def leafmaterials():
    material2('leafLight','#8fa866','#a4ba6d',.86,.09)
    material2('leaf','#608743','#7d9c54',.88,.09)
    material2('leafDark','#426735','#648644',.88,.09)

# Þingvellir (IS). UNESCO 1152, Thingvellir National Park official visitor map
# and Visit Iceland: white timber church, five-gabled farmhouse, Öxará,
# Almannagjá's broken dark basalt and the nearby Öxarárfoss waterfall.
start(.039)
leafmaterials()
groundcolor(material2('mossGrass','#82985d','#aeb780',.92,.34,155))
material2('basalt','#626963','#92938a',.92,.39,130)
material2('darkBasalt','#565c57','#808275',.92,.42,130)
material2('rock','#868b7c','#b1af99',.94,.38)
material2('moss','#83975e','#acb67c',.92,.29)
material2('river','#6babb7','#a1cbd3',.45,.10)
material2('waterfall','#e0e7e3','#b2d1d8',.47,.14)
material2('path','#b8b69e','#d0cbb3',.93,.26)
M['board']=banded(material('White Icelandic clapboard','#ece9dc',.76,vary='#d6d6c9',vary_scale=16,bump=.12),'Z',100,.45,'SAW')
material2('greenTrim','#386451','#668b6c',.73,.09)
M['corrRoof']=banded(material('Dark green corrugated roofing','#485e53',.78,vary='#75837a',vary_scale=14,bump=.15),'Y',82,.45,'SIN')
material2('grave','#999b91','#c4c5b9',.90,.14)
rng=random.Random(51)
# Narrow diagonal rift, backed by a broad plateau, angular basalt joints and
# offset ledges. Its polygon is kept completely inside the tile.
def cliff_wall(name,poly,seed,role='basalt'):
    # poly ordered from cliff face (at right/east) along length. Rear width
    # tapers to give a broad moss-covered plateau and an actual flat fault face.
    rr=random.Random(seed);N=len(poly);vs=[];fs=[];inds=[]
    bands=[(-.4,0),(1.5,-.35),(3.6,.33),(5.8,-.20),(8.0,.30),(10.1,-.42),(11.2,-.70)]
    for j,(z,off) in enumerate(bands):
        for i,(x,y,h) in enumerate(poly):
            local=rr.uniform(-.25,.25);zv=z*h+rr.uniform(-.33,.33)*min(1,z/.5 if z>0 else 0)
            vs.append(tuple(PL.p(x+off+local,y+rr.uniform(-.16,.16),zv)))
    for j in range(len(bands)-1):
        for i in range(N-1):
            a=j*N+i;fs.append((a,a+1,a+N+1,a+N));inds.append(1 if (i*3+j)%7<2 else 0)
    # Plateau behind the cliff, variable width, clipped to inner circle.
    last=(len(bands)-1)*N
    for i,(x,y,h) in enumerate(poly):
        dx=min(7.0,max(1.3,math.sqrt(max(0,(PL.reach-1.7)**2-y*y))-abs(x)-.5))
        vs.append(tuple(PL.p(x-dx,y,11.2*h+rr.uniform(-.4,.4))))
    for i in range(N-1):
        fs.append((last+i,last+i+1,last+N+i+1,last+N+i));inds.append(2)
    # Back wall and end caps, avoiding open floating skirts.
    tail=len(vs)
    for i in range(N):
        v=vs[last+N+i];vs.append((v[0],v[1],G-.018))
    for i in range(N-1):fs.append((last+N+i,last+N+i+1,tail+i+1,tail+i));inds.append(0)
    fs.append(tuple([j*N for j in range(len(bands))]+[last+N,tail]));inds.append(0)
    fs.append(tuple([j*N+N-1 for j in reversed(range(len(bands)))]+[tail+N-1,last+2*N-1]));inds.append(0)
    return mesh_obj(name,vs,fs,[M[role],M['darkBasalt'],M['moss']],inds)
path=[]
for i in range(34):
    y=-18+i*1.32;x=-20.7+2.2*math.sin(i*.22)+.73*math.sin(i*1.23)
    h=.78+.18*math.sin(i*.24)+.09*math.sin(i*.77)
    if PL.r(x,y)<PL.reach-2:path.append((x,y,h))
cliff_wall('Almannagjá exposed basalt fault scarp',path,19)
# Several distinct narrow vertical joints, fracture blocks and buttress rock ledges.
blocks=[]
for i,(x,y,h) in enumerate(path):
    if i%2==0:
        for j in range(3):
            r=rng.uniform(.65,1.20);blocks.append((x+r*.45,y+rng.uniform(-.25,.25),j*2.15*h,r,r*.72,r*1.7))
for i in range(48):
    y=rng.uniform(-18,25);x=-18+2.0*math.sin(y*.17)+rng.uniform(-1.5,2.2)
    if PL.r(x,y)<PL.reach-2:
        r=rng.uniform(.3,.95);blocks.append((x,y,0,r,r*.76,r*.54))
scatter_rocks('Fractured basalt talus and fault ledges',blocks,'basalt',49)
# Narrow rift walk follows the cliff. Actual rocky opposite lip is much lower.
riftpath=[(-17.5+2.1*math.sin(i*.21),-24+i*1.32) for i in range(41)]
for (x,y),(x2,y2) in zip(riftpath,riftpath[1:]):
    if PL.r(x,y)<PL.reach-1.4 and PL.r(x2,y2)<PL.reach-1.4:
        plane('Almannagjá gravel walkway',M['path'],[(x-.58,y),(x+.74,y),(x2+.74,y2),(x2-.58,y2)],.035)
# Öxará river, cut cleanly against the tile boundary. Water surface has
# gently serpentine edges and an actual tributary from the waterfall.
water_poly=[]
for j in range(43):
    y=-39+j*1.85;x=-7.8+4.2*math.sin(y*.073)+1.2*math.sin(y*.19)
    w=2.75+1.1*math.sin(j*.33)
    water_poly.append((x-w,y))
for j in reversed(range(43)):
    y=-39+j*1.85;x=-7.8+4.2*math.sin(y*.073)+1.2*math.sin(y*.19)
    w=2.75+1.1*math.sin(j*.33);water_poly.append((x+w,y))
plane('Öxará blue-green river',M['river'],water_poly,.063)
# Öxarárfoss white stream over a stepped exposed basalt wall near rear,
# merged into the river below. Bright translucent falling ribbons.
xf,yf=-18.5,20.2
K.box('darkBasalt',xf-1.9,yf-2.8,xf+.45,yf+2.8,0,6.7)
K.box('basalt',xf-.85,yf-2.5,xf+1.80,yf+2.55,0,2.8)
for i in range(9):
    yy=yf-2.0+i*.49
    tube('Öxarárfoss descending ribbons',M['waterfall'],[PL.p(xf-.6,yy,7.40),PL.p(xf+.35,yy+.07,6.70),PL.p(xf+.7,yy,4.55),PL.p(xf+1.18,yy-.10,2.70),PL.p(xf+2.35,yy+.10,.13)],.18*S,2)
plane('Waterfall pool',M['river'],[(xf+1.55,yf-3.3),(xf+7.6,yf-2.4),(xf+8.9,yf+1.2),(xf+1.7,yf+3.1)],.089)
# Þingvellir church: small white wooden nave, green door/window frames,
# corrugated dark green roof, simple square attached front steeple.
x,y=10,-6.5;L=x-4.4;R=x+4.4;F=y-7.4;B=y+7.4
K.box('board',L,F,R,B,.08,5.6)
K.plinth('grave',outline(L,F,R,B),h=.53,out=.16)
K.prism_y('board',F,B,[(L,5.59),(R,5.59),(x,9.08)])
gable_tile('Church corrugated roof',L,F,R,B,5.65,3.48,'corrRoof',over=.27,rows=11)
# Square bell turret and pointed four-sided roof (not onion spire).
a=x-1.63;b=x+1.63;c=F-.28;d=F+3.16
K.box('board',a,c,b,d,.04,10.28)
K.string_course('greenTrim',outline(a,c,b,d),9.98,out=.16,h=.30)
K.portal(x,c-.02,.48,1.54,3.02,0,-1,orders=1,shape='round',frame='greenTrim',inner='greenTrim',door='greenTrim',step=.19)
for xx,yy,nx,ny in [(x,c,0,-1),(a,(c+d)/2,-1,0),(b,(c+d)/2,1,0),(x,d,0,1)]:
    K.window(xx,yy,7.72,1.19,1.54,nx,ny,'rect',frame='greenTrim',glass='windowDark' if 'windowDark' in M else 'dark',bars=True,depth=.18)
pyramid('Simple Icelandic steeple',M['corrRoof'],*PL.xy(x,(c+d)/2),PL.p(x,y,10.29).z,3.76*S,3.12*S,rot=math.pi/4,segs=4)
cross(x,(c+d)/2,13.34,.78,'greenTrim')
for xx,nx in [(L,-1),(R,1)]:
    for j in range(3):
        yy=F+4.0+j*3.5;K.window(xx,yy,2.1,1.25,2.32,nx,0,'rect',frame='greenTrim',glass='dark',depth=.23)
# Five white gabled farmhouse wings in a row, a distinctive adjoining complex.
for j in range(5):
    xx=2.55+j*4.90;yy=13.2+(j%2)*.35
    l=xx-2.30;r=xx+2.30;f=yy-3.8;b=yy+3.95
    K.box('board',l,f,r,b,.04,3.6+(j==2)*.37)
    e=3.60+(j==2)*.37
    K.prism_y('board',f,b,[(l,e-.01),(r,e-.01),(xx,e+2.85)])
    gable_tile('Five gabled farmhouse green roof',l,f,r,b,e+.02,2.82,'corrRoof',over=.18,rows=9)
    K.window(xx-.96,f-.02,1.15,1.01,1.37,0,-1,'rect',frame='greenTrim',glass='dark',depth=.18)
    K.window(xx+.96,f-.02,1.15,1.01,1.37,0,-1,'rect',frame='greenTrim',glass='dark',depth=.18)
    K.opening('greenTrim',xx,f-.015,.35,.86,2.04,0,-1,depth=.20)
    K.opening('dark',xx,f-.015,e+.51,.76,.88,0,-1,depth=.20)
# Churchyard graves, fence and a small crossing bridge.
for i in range(12):
    xx=18.2+(i%3)*1.30;yy=-10.3+(i//3)*2.1
    if PL.r(xx,yy)<PL.reach-1.5:
        K.box('grave',xx-.36,yy-.40,xx+.36,yy+.40,.035,.15)
        K.box('grave',xx-.29,yy+.20,xx+.29,yy+.38,.14,.94)
# wooden footbridge across the river
K.box('wood',-13.7,-5.02,-4.02,-3.17,.17,.43)
for sg in (-1,1):
    yy=-4.1+sg*.86
    bar('Wooden bridge handrail',M['wood'],PL.p(-13.7,yy,1.35),PL.p(-4.02,yy,1.35),.13*S)
    for j in range(6):
        xx=-13.7+j*9.68/5;bar('Bridge upright',M['wood'],PL.p(xx,yy,.41),PL.p(xx,yy,1.35),.10*S)
# Scattered native birch and modest vegetation, not a forest hiding the landmarks.
for i,(xx,yy,h,r) in enumerate([(6,4,4.4,2.4),(19,8,3.6,1.9),(29,3,3.1,1.65),(-1,22,3.8,1.9),(1,-18,2.7,1.4)]):
    if PL.r(xx,yy)+r<PL.reach-.5:leafy_tree('Low Icelandic birch',xx,yy,h,r,seed=101+i)
people([(7.2,-16.2),(13.0,-16.0),(-14.5,-3)])
build()
render('thingvellir')
