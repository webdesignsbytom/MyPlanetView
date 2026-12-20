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

# Tlacotalpan, Veracruz (MX): Plaza Zaragoza, Parroquia de San Cristóbal and
# characteristic three pastel arcaded houses. Sources: UNESCO 862, INAH,
# front photographs of blue-and-white double-towered parish.
start(.035)
leafmaterials()
material2('ivory','#e4e0d2','#f4eddc',.80,.095)
material2('blue','#82b8bf','#a1c9cd',.72,.085)
material2('blueShade','#6498a1','#94b7ba',.76,.09)
material2('blueRoof','#a1bdc0','#d3ded4',.75,.12)
material2('terracotta','#ab6650','#c88a66',.84,.18)
material2('tileRed','#a96b51','#c38a72',.90,.18)
material2('yellow','#e4be70','#f0d58e',.82,.11)
material2('pink','#d99195','#e8b6b0',.82,.10)
material2('greenish','#a4b99b','#c6d0ad',.82,.10)
material2('trimPink','#f0ccc0','#e9dcc9',.75,.10)
material2('woodDoor','#6c4937','#987555',.76,.16)
material2('shade','#607f87','#91adb3',.82,.12)
material2('shadeDark','#363d3c','#52605e',.84,.09)
material2('brickPave','#bc9f89','#d4b6a4',.9,.21)
material2('grass2','#9daf76','#b8c98a',.88,.19)
groundcolor(material2('plaza','#c7baa3','#ded0b7',.92,.24))
M['cobbles']=masonry('Plaza Zaragoza paving','#c5a68c','#987d68',scale=42,rough=.90,vary='#d4b7a0')
rectground('Plaza Zaragoza warm brick square',M['cobbles'],-25,-28,26,3,.04)
# Parish: main mass east front; front wall two short bell towers, central neoclassical pediment.
cx=-6;L=-17.2;R=5.2;F=1.5;B=29.2;H=13.9
K.box('ivory',L,F,R,B,-.12,H)
K.plinth('blue',outline(L,F,R,B),h=1.0,out=.26)
K.cornice('blue',outline(L,F,R,B),H+.10,.49,.75)
# White front central gable and bright teal cornice, white fields and classical pilasters.
K.prism_y('ivory',F-.16,F+.22,[(L+.14,H-.03),(R-.14,H-.03),(cx,H+3.98)])
K.prism_y('ivory',B-.25,B+.09,[(L+.15,H-.03),(R-.15,H-.03),(cx,H+3.98)])
# The chapel roof is low and tiled, not a gothic spire.
gable_tile('Parish clay tile nave',L,F+.37,R,B,H+0.07,4.10,'terracotta',over=.36,rows=16)
# Oversized main arched wood door, moulded multiple arch bands, arch tympanum and imposts.
K.portal(cx,F-.08,.82,4.25,8.30,0,-1,orders=3,shape='round',frame='blue',inner='ivory',door='woodDoor',step=.28)
for x in (cx-3.95,cx+3.95):
    K.relief('blue',x,F-.04,0,-1,-.07,.35,[(-.33,.83),(.33,.83),(.33,10.35),(-.33,10.35)])
    K.relief('blue',x,F-.04,0,-1,.02,.49,[(-.58,10.02),(.58,10.02),(.58,10.69),(-.58,10.69)])
    K.relief('blue',x,F-.04,0,-1,.02,.49,[(-.55,.65),(.55,.65),(.55,1.21),(-.55,1.21)])
K.opening('blue',cx,F-.14,10.52,2.40,2.40,0,-1,'round',.31)
K.opening('shadeDark',cx,F-.28,10.87,1.54,1.54,0,-1,'round',.22)
K.relief('blue',cx,F-.18,0,-1,-.08,.28,[(-4.8,13.03),(4.8,13.03),(4.8,13.46),(-4.8,13.46)])
for s in (-1,1):
    tube('Central triangular pediment blue edge',M['blue'],[PL.p(cx+s*5.4,F-.30,13.65),PL.p(cx,F-.31,17.08)],.26*S,2)
# Long sidewalls, framed round-headed windows and slender blue pilasters.
for x,nx in [(L,-1),(R,1)]:
    for j in range(4):
        y=7.2+j*5.7
        K.window(x,y,4.3,2.25,5.50,nx,0,'round',frame='blue',glass='shadeDark',bars=False,depth=.27)
    K.pilasters(x,4.6,x,B-.3,4,1.2,13.46,w=.50,out=.24,role='blue')
# Two different upper belfries on square towers. The real church has a clock on one and a bell on the other.
def belfry(x,y,base,height,clock=False):
    w=6.95;lo=x-w/2;hi=x+w/2;y0=y-w*.5;y1=y+w*.5
    K.box('ivory',lo,y0,hi,y1,-.10,base)
    K.plinth('blue',outline(lo,y0,hi,y1),h=.94,out=.31)
    K.cornice('blue',outline(lo,y0,hi,y1),base+.12,.36,.82)
    for sx in (-1,1):
      for sy in (-1,1):
        xx=x+sx*(w/2-.40);yy=y+sy*(w/2-.41)
        K.box('blue',xx-.35,yy-.35,xx+.35,yy+.35,base+.16,base+height-.30)
    if clock:
        K.box('ivory',lo+.10,y0+.09,hi-.10,y1-.09,base+.12,base+height-.26)
        for nx,ny,xx,yy in [(0,-1,x,y0+.06),(-1,0,lo+.05,y),(1,0,hi-.05,y),(0,1,x,y1-.06)]:
            zz=base+height*.30
            K.opening('blue',xx,yy,zz,2.70,2.70,nx,ny,'round',.37)
            K.opening('ivory',xx,yy,zz+.27,2.17,2.17,nx,ny,'round',.46)
            # Clock hands and cardinal marks.
            tvec=Vector((-ny,nx,0));P=PL.p(xx+nx*.35,yy+ny*.35,zz+1.36)
            for k in range(12):
                a=k*math.tau/12;D=tvec*math.sin(a)+Vector((0,0,math.cos(a)))
                bar('Clock hour marking',M['shadeDark'],P+D*.81*S,P+D*.99*S,.067*S)
            bar('Hour hand',M['shadeDark'],P,P+tvec*.45*S+Vector((0,0,.20*S)),.10*S)
            bar('Minute hand',M['shadeDark'],P,P+Vector((0,0,.80*S)),.083*S)
    else:
        # True open bell cage; corner piers plus four arched wall panels.
        opening=2.95;top=base+height-.30
        for xx,yy,nx,ny in [(x,y0,0,-1),(x,y1,0,1),(lo,y,-1,0),(hi,y,1,0)]:
            # One continuous wall polygon: no overlapping jamb or arch faces.
            bot=base+.14; hw=w/2-.48
            opening_profile=[(-opening/2,0),(opening/2,0)]+[(opening/2*math.cos(math.pi*k/12),height-1.06-opening/2+opening/2*math.sin(math.pi*k/12)) for k in range(13)]
            contour=[(-hw,bot),(-hw,top),(hw,top),(hw,bot), (opening/2,bot)]
            contour += [(u,bot+v) for u,v in opening_profile[2:]]
            contour += [(-opening/2,bot)]
            K.relief('ivory',xx,yy,nx,ny,-.51,.025,contour)
            K.relief('blue',xx,yy,nx,ny,.040,.17,[(u,bot+v) for u,v in Kit.arch_band(opening+.57,height-.50,opening-.10,height-1.12,'round')])
        lathe('Bronze church bell',M['bronze'],[(.76*S,0),(.72*S,.22*S),(.36*S,1.26*S),(.34*S,1.58*S),(.24*S,1.73*S)],PL.p(x,y,base+1.14),segs=28,smooth=True)
        bar('Bell hanging beam',M['wood'],PL.p(lo+.42,y,base+height-1.03),PL.p(hi-.42,y,base+height-1.03),.23*S)
    K.box('blue',lo-.14,y0-.14,hi+.14,y1+.14,base+height-.40,base+height+.18)
    # Low pale-blue cupola and small finial; roof silhouette is rounded, never pointed Gothic.
    rr=2.80;zz=base+height+.20
    lathe('Baroque domelet',M['blueRoof'],[(rr*S,0),(rr*.99*S,.44*S),(rr*.85*S,1.47*S),(rr*.53*S,2.44*S),(.39*S,2.89*S)],PL.p(x,y,zz),segs=40,smooth=True)
    cylinder('Finial pedestal',M['blue'],.43*S,.48*S,PL.p(x,y,zz+2.86),segs=16)
    cross(x,y,zz+3.34,1.26,'iron')
# Towers flank facade and are visually distinct.
belfry(L+1.62,F+3.00,13.78,6.5,clock=False)
belfry(R-1.62,F+3.00,13.78,6.5,clock=True)
# Low rear domed crossing, blue drum and pale blue cupola.
cylinder('Crossing drum',M['ivory'],3.8*S,2.0*S,PL.p(cx,19.0,17.45),segs=48)
lathe('Pale blue cupola over crossing',M['blueRoof'],[(3.82*S,0),(3.70*S,.44*S),(3.15*S,2.4*S),(1.65*S,3.60*S),(.35*S,4.0*S)],PL.p(cx,19.0,19.43),segs=48,smooth=True)
cross(cx,19,23.4,1.1,'iron')
stair(cx-4.45,cx+4.45,F-2.75,F-.22,0,.82,4,'ivory')
# Nearby authentic pastel portales: short three-house fragment with true arcade entrances.
def portal_house(x0,x1,y0,y1,h,wall,trim):
    W=x1-x0;K.box(wall,x0,y0+3.9,x1,y1,.05,h)
    K.box('ivory',x0-.13,y0-.26,x1+.13,y1+.18,-.02,.25)
    for j in range(3):
        x=x0+(j+.5)*W/3;a=W/3*.79;z=.35
        K.opening('woodDoor',x,y0+3.87,z,a*.72,h*.65,0,-1,depth=.33)
        K.relief(trim,x,y0,0,-1,-.65,.10,[(u,z+v) for u,v in Kit.arch_band(a+.85,h-.30,a,h-1.48,'round')])
        for s in (-1,1):
            q=x+s*(W/3*.48)
            if j==0 or s==1:
                K.box(trim,q-.29,y0-.40,q+.29,y0+.43,.28,h-1.10)
    K.box(wall,x0-.02,y0-.37,x1+.02,y0+.50,h-.58,h+.02)
    K.box(trim,x0-.18,y0-.48,x1+.18,y0+.67,h-.05,h+.34)
    gable_tile('Terracotta portales roof',x0,y0-.44,x1,y1,h+.34,2.14,'tileRed',along='x',over=.20,rows=9)
# Slightly separate three units, behind right edge of plaza.
portal_house(10.5,19.3,5.5,18.0,7.25,'yellow','ivory')
portal_house(19.62,28.55,5.5,18.0,8.2,'pink','trimPink')
portal_house(28.86,37.00,5.5,15.2,6.8,'greenish','ivory')
# Plaza central planting beds, two palm trees, wrought green benches and lampposts.
for i,(x,y) in enumerate([(-20,-9),(18,-11),(-11,-21),(20,-22)]):
    rectground('Manicured plaza bed',M['grass2'],x-2.5,y-2.15,x+2.5,y+2.15,.15,False)
    K.box('ivory',x-2.61,y-2.28,x+2.61,y-2.10,.07,.22)
    if i<2:palm('Royal plaza palm',x,y,8.7,3.45,seed=20+i)
    else:leafy_tree('Trimmed plaza shade tree',x,y,3.7,2.12,seed=i)
for x,y in [(-14,-10),(10,-14),(-11,-25),(23,-15)]:
    K.box('woodDoor',x-1.12,y-.36,x+1.12,y+.36,.55,.76);K.box('woodDoor',x-1.12,y+.30,x+1.12,y+.44,.78,1.30)
    for xx in (x-.83,x+.83):K.box('iron',xx-.12,y-.46,xx+.12,y+.46,.04,.58)
for x,y in [(-21,-18),(12,-7),(26,-19)]:
    cylinder('Green cast lamp post',M['iron'],.095*S,3.8*S,PL.p(x,y,0),segs=12)
    cylinder('Lamp stem base',M['iron'],.30*S,.40*S,PL.p(x,y,0),segs=16)
    K.box('ivory',x-.24,y-.24,x+.24,y+.24,3.62,4.11)
    pyramid('Lamp roof',M['iron'],*PL.xy(x,y),PL.p(x,y,4.08).z,.67*S,.35*S,segs=4)
people([(-4,-3),(3,-11),(-18,-15),(20,-3)])
build()
render('tlacotalpan')
