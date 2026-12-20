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

# Tongariro (NZ): Mt Ngāuruhoe's ash-streaked cone, Red Crater's rust scarp,
# South Crater and the three vivid Ngā Rotopounamu/Emerald Lakes.
# New Zealand DOC crossing guide and tourism photographs; compressed alpine cross-section.
start(.0144,base=False)
material2('volcanic','#68635c','#989083',.94,.38,150)
material2('redrock','#98624c','#cd8c66',.94,.39,150)
material2('scree','#a99276','#c4aa89',.93,.34,160)
material2('ash','#79756c','#a6a094',.94,.33,150)
material2('tussock','#a3a36b','#bfc28a',.93,.30,160)
material2('lake1','#39a79b','#95d8ca',.37,.10,115)
material2('lake2','#70b66e','#b8dca3',.39,.09)
material2('lake3','#3d9f9e','#8ecbc2',.38,.10)
material2('blueLake','#6296b5','#a6c7d5',.42,.09)
material2('rock','#80756a','#a4947c',.93,.39,140)
material2('whiteRock','#cbc7b9','#e4e5d9',.9,.22)
# Landform elevation; a broad low massif with a genuinely depressed crater.
# Actual ridges and valleys follow radial coherent erosion, not repeated ribbing.
cone=(-30,33,56,49,65);red=(27,18,39,33,47)
lakes=[(-29,-34,20,13,5.5,'lake1'),(7,-39,15,11,4.8,'lake2'),(32,-19,12,9,6.0,'lake3')]
def nr(x,y,scale=.13):
    return noise(Vector((x*scale,y*scale,.83)),noise_basis='PERLIN_ORIGINAL')
def volcano(x,y,cx,cy,rx,ry,h,seed=0):
    u=(x-cx)/rx;v=(y-cy)/ry;a=math.atan2(v,u);r=math.hypot(u,v)
    if r>1.26:return 0
    ridge=(.62*math.sin(a*7+seed)+.28*math.cos(a*13-1.7)+.19*math.sin(a*19+.5))
    r2=r*(1+.045*ridge+.045*nr(x,y,.18))
    if r2<.19:val=h*(.72+.24*r2/.19)
    else:val=h*max(0,1-(r2-.19)/.91)**1.40
    # Broad gullies incised into steep flanks, angular scree chutes.
    gate=min(1.0,r*5)*max(0,1-r*.77)
    val+=h*.095*gate*ridge+3.8*nr(x,y,.20)*min(1,max(0,1.25-r)*4)
    return max(0,val)
def redcrater(x,y):
    cx,cy,rx,ry,h=red;u=(x-cx)/rx;v=(y-cy)/ry;rr=math.hypot(u,v);a=math.atan2(v,u)
    # Asymmetric rust-red rim; open at near/front edge. Central steep inner walls.
    R=rr*(1+.12*math.sin(3*a+.6)+.06*math.cos(7*a))
    if R>=1.19:return 0
    outer=h*max(0,1-R/1.14)**1.05
    if R<.42:
        trough=11.5+8.0*(R/.42)**2
        outer=min(outer,trough+3.5*max(0,math.sin(a+.45)))
    rim=h*.28*math.exp(-((R-.43)/.18)**2)*(1+.24*math.sin(a))
    scar=(1-.45*max(0,-math.sin(a)))*rim
    return max(0,outer+scar+1.8*nr(x,y,.19))
def height(x,y):
    floor=1.0+2.7*max(0,1-math.hypot(x+4,y-3)/122)+1.4*nr(x,y,.075)
    val=max(floor,volcano(x,y,*cone,.4),redcrater(x,y),7+9*math.exp(-((x+7)/48)**2-((y-22)/27)**2))
    # Each lake sits in its own shallow depression bounded by scree banks.
    for cx,cy,rx,ry,level,role in lakes:
        d=math.hypot((x-cx)/rx,(y-cy)/ry)
        if d<1.35:
            bowl=level-1.2+2.3*d*d+1.8*max(0,d-.8)
            w=max(0,min(1,(1.35-d)/.35))
            val=val*(1-w)+bowl*w
    return val
ob=terrain_tile(height,lambda x,y:0,[M['volcanic']],radial=106,segs=300)
def tint(v):
    x=v.x/S;y=v.y/S;z=(v.z-G)/S
    re=math.hypot((x-red[0])/red[2],(y-red[1])/red[3])
    rcone=math.hypot((x-cone[0])/cone[2],(y-cone[1])/cone[3]);a=math.atan2(y-cone[1],x-cone[0])
    t=.48+.25*nr(x,y,.11)+.14*math.sin(z*.66)
    base=mixcol('#7a7267','#b6a28a',t)
    ash=mixcol('#4e4945','#a69b8c',.46+.18*math.sin(a*7)+.14*nr(x,y,.18))
    if rcone<.9:base=mixcol(base,ash,.78)
    if re<.75:
        mix=.35+.3*nr(x,y,.18)+.15*math.sin(z*.27+a*4)
        base=mixcol(base,mixcol('#673d34','#c27e56',mix),max(0,min(1,(.79-re)*4+.17)))
    if z<7.6 and re>1 and rcone>1:base=mixcol(base,'#a6ab74',.5+.28*nr(x,y,.17))
    return base
terrain_tint(ob,M['volcanic'],tint)
# Slightly irregular shorelines: only water points below the local crater rim.
for j,(cx,cy,rx,ry,lev,role) in enumerate(lakes):
    points=[]
    for i in range(96):
        a=math.tau*i/96;r=.76*(1+.055*math.sin(3*a+j)+.034*math.cos(7*a))
        points.append((cx+rx*r*math.cos(a),cy+ry*r*math.sin(a)))
    slab('Mineral coloured Emerald Lake '+str(j+1),M[role],[PL.xy(x,y) for x,y in points],PL.p(0,0,lev-.3).z,PL.p(0,0,lev+.18).z,ground=False)
# Exposed angular red scarp buttresses, weathering, lower grey volcanic rocks.
rng=random.Random(15)
bs=[]
for i in range(255):
    x=rng.uniform(-90,88);y=rng.uniform(-66,54);z=height(x,y)
    if PL.r(x,y)>PL.reach-4 or any(math.hypot((x-cx)/rx,(y-cy)/ry)<1.07 for cx,cy,rx,ry,lev,role in lakes):continue
    if z>18 and rng.random()<.28:continue
    r=rng.uniform(.38,2.3)
    bs.append((x,y,z-.18,r,r*.68,r*.59))
scatter_rocks('Scoria and fractured volcanic blocks',bs,'rock',29)
# A narrow worn track, follows terrain without projecting off the rim.
path=[(-62,-62),(-45,-52),(-29,-48),(-12,-22),(4,-8),(12,4),(18,16),(24,30),(32,41)]
for (x,y),(u,v) in zip(path,path[1:]):
    for i in range(7):
        t=i/7;t2=(i+1)/7;xx=x+(u-x)*t;yy=y+(v-y)*t;xx2=x+(u-x)*t2;yy2=y+(v-y)*t2
        if PL.r(xx,yy)<PL.reach-3:
            tube('Worn alpine trail',M['scree'],[PL.p(xx,yy,height(xx,yy)+.12),PL.p(xx2,yy2,height(xx2,yy2)+.12)],.28*S,1)
# Low tussock grass tufts sparse along lower exposed flanks. No trees above alpine line.
tufts=[]
for i in range(200):
    x=rng.uniform(-94,94);y=rng.uniform(-90,90);z=height(x,y)
    if z<8.5 and PL.r(x,y)<PL.reach-2 and all(math.hypot((x-cx)/rx,(y-cy)/ry)>1.15 for cx,cy,rx,ry,lev,role in lakes):
        tufts.append((PL.p(x,y,z+.28),rng.uniform(.35,.77)*S,.59))
if tufts:blob_cloud('Low golden alpine tussocks',M['tussock'],tufts,subdivisions=2)
render('tongariro')
