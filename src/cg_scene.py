import bpy,sys,math,random,numpy as np
from mathutils import Vector
name,W,H,S,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(col,rough=.4,metal=0,trans=0,coat=0,sheen=0,sss=0,bump=None,ior=1.45):
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
    if b is None:
        b=nt.nodes.new('ShaderNodeBsdfPrincipled');o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(b.outputs[0],o.inputs[0])
    for k,v in{'Base Color':lin(col),'Roughness':rough,'Metallic':metal,'Transmission Weight':trans,'Coat Weight':coat,'Coat Roughness':.05,'Sheen Weight':sheen,'Subsurface Weight':sss,'IOR':ior}.items():b.inputs[k].default_value=v
    if sss:b.inputs['Subsurface Radius'].default_value=(.12,.04,.03)
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bump[0];n.inputs['Detail'].default_value=6
        t=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(t.outputs['Object'],n.inputs['Vector'])
        u=nt.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump[1];u.inputs['Distance'].default_value=.02
        nt.links.new(n.outputs[0],u.inputs['Height']);nt.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def mesh(v,f,m,smooth=True,loc=(0,0,0),rot=(0,0,0)):
    me=bpy.data.meshes.new('x');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('x',me)
    sc.collection.objects.link(o);me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o.location=loc;o.rotation_euler=rot;return o
def rnd(p,r=.03,n=6):
    # round profile corners
    q=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        a,b,c=map(np.array,(a,b,c));d1,d2=np.linalg.norm(a-b),np.linalg.norm(c-b);k=min(r,d1*.45,d2*.45)
        s=b+(a-b)/d1*k;e=b+(c-b)/d2*k
        for i in range(n+1):
            t=i/n;q.append(tuple((1-t)**2*s+2*t*(1-t)*b+t*t*e))
    return q+[p[-1]]
def lathe(p,m,r=.03,seg=128,fn=None,**k):
    p=rnd(p,r)if r else p
    v=[(x*math.cos(2*math.pi*i/seg),x*math.sin(2*math.pi*i/seg),z)for x,z in p for i in range(seg)]
    if fn:v=[fn(*q)for q in v]
    f=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i)for j in range(len(p)-1)for i in range(seg)]
    return mesh(v,f,m,**k)
def cyl(R,h,m,r=.03,**k):return lathe([(0,0),(R,0),(R,h),(0,h)],m,r,**k)
def box(x,y,z,m,bev=.05,**k):
    v=[(a*x/2,b*y/2,c*z)for a in(-1,1)for b in(-1,1)for c in(0,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(v,f,m,True,**k);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=6;b.limit_method='NONE';return o
def surf(fn,m,X,Y,n=420,**k):
    x=np.linspace(-X,X,n);y=np.linspace(-Y,Y,n);gx,gy=np.meshgrid(x,y);z=fn(gx,gy)
    v=np.stack([gx,gy,z],-1).reshape(-1,3).tolist()
    i=np.arange(n*n).reshape(n,n);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4).tolist()
    return mesh(v,f,m,**k)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc,t,sz,e,col='ffffff',sy=None):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;l.color=lin(col)[:3]
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc;aim(o,t);return o
def cam(loc,t,lens=70,f=None,shift=(0,0)):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='AUTO';c.shift_x,c.shift_y=shift;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);o.location=loc;aim(o,t);sc.camera=o
    if f:c.dof.use_dof=True;c.dof.focus_distance=(Vector(t)-Vector(loc)).length;c.dof.aperture_fstop=f
def world(col,s):
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree.nodes.get('Background')or w.node_tree.nodes.new('ShaderNodeBackground')
    n.inputs[0].default_value=lin(col);n.inputs[1].default_value=s
def cove(col,depth=4,sheen=0):
    p=[(-40,0),(depth-1.2,0)]+[(depth-1.2+1.2*math.sin(a),1.2-1.2*math.cos(a))for a in np.linspace(0,math.pi/2,24)]+[(depth,14)]
    v=[(x,y,z)for y,z in p for x in(-16,16)];f=[(2*i,2*i+1,2*i+3,2*i+2)for i in range(len(p)-1)]
    return mesh(v,f,mat(col,.85))
SIL=lambda:mat('e9e6e6',.13,1);
def lipstick(x,y,z,col,h=1,rot=0):
    s=SIL();case=mat('3d0713',.12,0,coat=1)
    k=dict(loc=(x,y,z),rot=(0,0,rot));n0=len(sc.collection.objects)
    cyl(.36,1.15,case,.03,**k);lathe([(0,1.15),(.3,1.15),(.3,1.62),(.24,1.62),(.24,1.5)],s,.012,**k)
    top=1.55+h
    pr=[(.225,1.5)]+[(.225,1.5+(top-1.72)*i/40)for i in range(1,41)]+[(.225*math.cos(a),top-.22+.22*math.sin(a))for a in np.linspace(0,math.pi/2,40)]
    def cut(X,Y,Z):
        pl=top-.36-X*1.45;d=Z-pl  # smooth min
        e=.035;return(X,Y,Z-(d+math.sqrt(d*d+e*e))/2+e*.1)
    lathe(pr,mat(col,.3,sss=.12,coat=.25),0,seg=160,fn=cut,**k)
    for o in list(sc.collection.objects)[n0:]:o.scale=(.86,.86,1.06)
def cap(loc,rot):
    g=mat('3d0713',.12,0,coat=1);lathe([(0,0),(.375,0),(.375,1.5),(.33,1.5),(.33,.1),(0,.1)],g,.03,loc=loc,rot=rot)
    lathe([(.378,1.3),(.385,1.3),(.385,1.42),(.378,1.42)],SIL(),0,loc=loc,rot=rot)
R=random.Random(4)
def folds(gx,gy,a=.35,s=1.,sd=0):
    u=gx*.75*s+gy*.5*s+sd
    w=u+.7*np.sin(gy*.9*s+sd)+.35*np.sin(gx*1.3*s-gy*.6*s+2+sd)
    return a*(np.sin(w*1.7)+.45*np.sin(w*3.1+1.2+gy*.5*s)+.18*np.sin(w*5.7+gx*.7*s))
if name in('hero','herop'):
    world('ffe3e6',.45);cove('dd8794',5)
    surf(lambda x,y:folds(x,y,.3,.8)*np.clip((y+1.2)/2.4,0.02,1)+np.clip(y+.2,0,9)**1.5*.55-.25,mat('cf6377',.33,sheen=.5),9,3.4,520,loc=(0,2.2,0))
    pl=mat('e39ba6',.55);cyl(1.25,.5,pl,.05,loc=(0,0,0),seg=200);cyl(.8,1.05,pl,.05,loc=(1.75,.75,0),seg=200)
    lipstick(-.1,0,.5,'b3122f',1.02,.5);lipstick(1.75,.75,1.05,'d8576b',.85,.2)
    cap((-1.9,-.55,.375),(math.pi/2,0,1.05))
    for i in range(9):
        a=R.uniform(0,6.28);r=R.uniform(1.5,2.6);q=R.uniform(.05,.14)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=q,location=(math.cos(a)*r*1.2+.4,-abs(math.sin(a))*r*.75-.2,q));o=bpy.context.object;o.data.materials.append(mat('f6ecea',.16,coat=1,sss=.2));bpy.ops.object.shade_smooth()
    area((-5,-3,6),(0,0,1),3,620,'fff3ee');area((5,-2,3.5),(0,0,1.5),1.2,220,'ffffff',4);area((0,3,7),(0,1,0),3,200,'ffd6dc')
    cam((.2,-12,3),(.15,0,1.75),58 if name=='hero' else 72,3.2,(-.17,-.01) if name=='hero' else(.03,.06))
elif name=='base':
    world('ffffff',.6);cove('ecd6c8',4);s=SIL();shell=mat('f7efec',.12,coat=1)
    K=dict(loc=(0,0,.9),rot=(math.radians(62),0,.35))
    g=[]
    cyl(1.2,.34,shell,.07,loc=(0,0,0),seg=200);lathe([(1.2,.3),(1.215,.3),(1.215,.345),(1.0,.345),(1.0,.25)],s,.008)
    def dome(X,Y,Z):
        return(X,Y,Z+.012*math.sin(X*60)*math.sin(Y*60)*(X*X+Y*Y<.85))
    lathe([(i/60*.98,.31+.07*(1-(i/60)**2))for i in range(61)],mat('dfb08c',.42,sss=.2,coat=.35),0,seg=240,fn=dome)
    t=math.radians(105);L=dict(loc=(0,1.15,.36),rot=(t,0,0))
    def off(X,Y,Z):return(X,Y+1.2,Z)
    lathe([(0,-.26),(1.2,-.26),(1.2,0),(1.05,0),(1.05,-.04),(0,-.04)],shell,.05,fn=off,seg=200,**L)
    lathe([(0,-.03),(1.03,-.03),(1.06,-.015),(1.06,.004)],mat('f5f5f5',.01,1),0,fn=off,seg=200,**L)
    cyl(.62,.2,mat('fbe9e6',.9,sheen=.6),.09,loc=(1.45,-.95,.02),rot=(.0,.0,0));box(.95,.2,.03,mat('c9405a',.5),.01,loc=(1.45,-.95,.215),rot=(0,0,.5))
    area((-4,-3,5),(0,0,.5),3,420);area((4,-1,4),(0,0,.5),1.2,130,'ffffff',4);area((0,-6,3),(0,1,1.6),4,120,'ffe9e0')
    cam((-2.2,-8.6,5.2),(.2,.25,.85),62,4)
elif name=='eye':
    world('ffffff',.5);cove('8d6f86',4);c=mat('3d0713',.14,coat=1);s=SIL()
    box(3.1,2.3,.3,c,.09);
    for i,(x,y,w,d,h,me)in enumerate([(-.72,.5,1.3,.92,'e9c9c0',.5),(.72,.5,1.3,.92,'b4707c',.0),(-.72,-.5,1.3,.92,'c9907f',.75),(.72,-.5,1.3,.92,'4b1f2b',.2)]):
        box(w+.05,d+.05,.04,s,.02,loc=(x,y,.285));
        def pan(gx,gy,w=w):return .03+.013*np.sin((gx+gy)*34)
        surf(pan,mat(h,.42 if me else .8,me,bump=(90,.35)),w/2,d/2,300,loc=(x,y,.315))
    a=math.radians(108);o=box(3.1,2.3,.14,c,.06,loc=(0,1.15+1.15*math.cos(a)+.12,.36+1.15*math.sin(a)),rot=(a,0,0))
    n=Vector((0,-math.sin(a),math.cos(a)));o2=box(2.86,2.06,.02,mat('f5f5f5',.01,1),.005,loc=Vector((0,1.15+1.15*math.cos(a)+.12,.36+1.15*math.sin(a)))+n*.135,rot=(a,0,0))
    lathe([(0,0),(.05,0),(.07,1.6),(.075,1.65)],c,0,loc=(2.35,-1.2,.1),rot=(math.pi/2,0,2.75));
    lathe([(.075,1.65),(.085,1.68),(.085,2.0),(.075,2.02)],s,.005,loc=(2.35,-1.2,.1),rot=(math.pi/2,0,2.75))
    lathe([(.07,2.0),(.12,2.2),(.12,2.38),(.06,2.52),(0,2.55)],mat('e6c9bb',.9,sheen=1,bump=(60,.8)),.03,loc=(2.35,-1.2,.1),rot=(math.pi/2,0,2.75))
    area((-4,-2,5.5),(0,0,.3),2.6,430);area((4,1,4),(0,0,.5),1.2,150,'ffe3ee',4);area((0,-7,3),(0,1,1.4),4,110,'f3d9e6')
    cam((-1.9,-9.6,6.6),(.25,.15,.75),62,5)
elif name=='skin':
    world('ffffff',.8);cove('c9d6da',4)
    gl=mat('f4fbfc',.02,trans=1,ior=1.45);wh=mat('f6f6f4',.25,coat=.6);s=SIL()
    lathe([(0,0),(.72,0),(.72,1.75),(.3,1.95),(.3,2.2),(.26,2.2),(.26,1.92),(.64,1.7),(.64,.14),(0,.14)],gl,.06,loc=(-.55,0,0),seg=200)
    lathe([(0,.145),(.635,.145),(.635,1.25),(0,1.25)],mat('f3c4c8',.0,trans=1,ior=1.33),.03,loc=(-.55,0,0),seg=200)
    cyl(.33,.42,s,.03,loc=(-.55,0,2.12));lathe([(.2,2.5),(.21,2.6),(.23,2.9),(.18,3.12),(0,3.2)],mat('f2dedd',.45),.05,loc=(-.55,0,0))
    lathe([(0,.4),(.05,.42),(.07,.55),(.07,2.2)],gl,.01,loc=(-.55,0,0))
    cyl(.85,.72,wh,.12,loc=(1.3,-.45,0),seg=200);lathe([(.86,.62),(.87,.62),(.87,.69),(.7,.72),(.7,.6)],s,.01,loc=(1.3,-.45,0))
    def swirl(X,Y,Z):
        r=math.hypot(X,Y);a=math.atan2(Y,X);return(X,Y,Z+.05*math.sin(a+r*11)*min(1,r*4)*(r<.68)+(.25*(1-r/.25)**2 if r<.25 else 0))
    lathe([(i/90*.7,.7)for i in range(91)],mat('fff7f3',.28,sss=.25,coat=.4),0,seg=240,fn=swirl,loc=(1.3,-.45,0))
    for x,y,q in[(-1.75,-1.1,.2),(-1.3,-1.45,.11),(.25,-1.5,.15),(-.2,-1.75,.07),(2.3,-1.5,.12)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=q,location=(x,y,0));o=bpy.context.object;o.scale=(1,1,.7);o.data.materials.append(gl);bpy.ops.object.shade_smooth()
    area((-4.5,-1,5),(0,0,1),2.4,430);area((4,-1,4),(0,0,1),1,150,'ffffff',4);area((0,3.4,3),(0,0,1),3,130)
    cam((-.6,-10,3.7),(.25,0,1.3),66,5)
elif name=='lip':
    world('ffe9ea',.5);cove('c22a44',4)
    for i,(c,h)in enumerate([('d98a86',.62),('c8465a',.8),('a30f2a',1.0),('7a1028',.8),('5a1a22',.62)]):lipstick((i-2)*.98,-abs(i-2)*-.28,0,c,h,.35)
    area((-4,-3,5.5),(0,0,1),2.6,520);area((4.5,-2,3),(0,0,1.4),1,190,'ffffff',4);area((0,3,6),(0,1,0),3,160,'ff9aa8')
    cam((0,-11,2.6),(0,0,1.32),66,5)
else:
    world('ffffff',.55)
    if name=='t_gloss':
        surf(lambda x,y:folds(x,y,.42,1.1,.6),mat('a80f2c',.09,coat=1,sss=.05),5,4,700)
    if name=='t_matte':
        rs=np.random.RandomState(2);
        def f(x,y):
            u=y+.25*np.sin(x*.5);z=0
            for k,a in((7,.05),(13,.035),(29,.02),(53,.012)):z=z+a*np.sin(u*k+rs.rand()*6+.5*np.sin(x*.8+k))
            return z*1.3+.25*np.sin(u*1.3)
        surf(f,mat('b0525a',.95,sheen=.35,bump=(16,.5)),5,4,800,rot=(0,0,.5))
    if name=='t_sheer':
        surf(lambda x,y:x*0,mat('e7929b',.6),6,5,4)
        def gel(x,y):
            z=folds(x,y,.16,1.5,2)+.34;d=1-(np.abs(x)/3.9)**4-(np.abs(y+.5*np.sin(x*1.1))/1.75)**4
            return np.where(d>0,np.sqrt(np.clip(d,0,1))*z+.0,-.05)
        surf(gel,mat('f0465f',.0,trans=1,ior=1.42),4,3,700,loc=(0,0,.01),rot=(0,0,.4))
        for i in range(26):
            q=R.uniform(.05,.24);x,y=R.uniform(-3.6,3.6),R.uniform(-2.8,2.8)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=q,location=(x,y,.02));o=bpy.context.object;o.scale=(1,1,.65);o.data.materials.append(mat('f0465f',0,trans=1,ior=1.42));bpy.ops.object.shade_smooth()
    if name=='t_shimmer':
        m=mat('d79a94',.28,.85);nt=m.node_tree;b=nt.nodes['Principled BSDF'] if 'Principled BSDF' in nt.nodes else[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
        v=nt.nodes.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=34;t=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(t.outputs['Object'],v.inputs['Vector'])
        ge=nt.nodes.new('ShaderNodeNewGeometry');sb=nt.nodes.new('ShaderNodeVectorMath');sb.operation='SUBTRACT';sb.inputs[1].default_value=(.5,.5,.5);nt.links.new(v.outputs['Color'],sb.inputs[0])
        sl=nt.nodes.new('ShaderNodeVectorMath');sl.operation='SCALE';sl.inputs['Scale'].default_value=.95;nt.links.new(sb.outputs[0],sl.inputs[0])
        ad=nt.nodes.new('ShaderNodeVectorMath');ad.operation='ADD';nt.links.new(ge.outputs['Normal'],ad.inputs[0]);nt.links.new(sl.outputs[0],ad.inputs[1])
        no=nt.nodes.new('ShaderNodeVectorMath');no.operation='NORMALIZE';nt.links.new(ad.outputs[0],no.inputs[0]);nt.links.new(no.outputs[0],b.inputs['Normal'])
        surf(lambda x,y:folds(x,y,.32,.9,3.4),m,5,4,500)
    if name=='swatch':
        surf(lambda x,y:x*0,mat('f3d9d6',.6),7,6,4)
        def sm(cx,sd,a,fr):
            def f(x,y):
                w=.62+.022*np.sin(y*1.3+sd)+.008*np.sin(y*5+sd*2);e=1-(np.abs(x)/w)**3.4
                e=np.minimum(e,(2.8+.07*np.sin(x*6+sd)+.05*np.sin(x*19+sd)+.02*np.sin(x*47)-np.abs(y))*1.6)
                r=1+a*np.sin(x*fr+.4*np.sin(y*1.1+sd))+a*.5*np.sin(x*fr*2.3+sd+.3*np.sin(y*2))
                return np.where(e>0,np.sqrt(np.clip(e,0,1))*.17*r,-.06)
            return f
        sh=mat('d79a94',.28,.85);nt=sh.node_tree;b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
        v=nt.nodes.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=38;t=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(t.outputs['Object'],v.inputs['Vector'])
        ge=nt.nodes.new('ShaderNodeNewGeometry');V=lambda op:(lambda n:(setattr(n,'operation',op),n)[1])(nt.nodes.new('ShaderNodeVectorMath'))
        sb=V('SUBTRACT');sb.inputs[1].default_value=(.5,.5,.5);nt.links.new(v.outputs['Color'],sb.inputs[0])
        ad=V('ADD');nt.links.new(ge.outputs['Normal'],ad.inputs[0]);nt.links.new(sb.outputs[0],ad.inputs[1]);no=V('NORMALIZE');nt.links.new(ad.outputs[0],no.inputs[0]);nt.links.new(no.outputs[0],b.inputs['Normal'])
        for i,(m,a,fr) in enumerate([(mat('a80f2c',.07,coat=1),.12,9),(mat('b0525a',.95,sheen=.3,bump=(20,.4)),.2,34),(mat('f0465f',0,trans=1,ior=1.4),.06,6),(sh,.08,12)]):
            surf(sm(0,i*1.7,a,fr),m,.75,3.1,420,loc=((i-1.5)*1.42,.12*(-1)**i,.02))
    area((-4,3,4),(0,0,0),1.4,330,'ffffff',4);area((5,1,3),(0,0,0),1,150,'ffe4e6',4);area((0,-4,6),(0,0,0),2,90)
    cam((0,-3.4,7.2),(0,0,0),62) if name!='swatch' else cam((0,-2.2,10.5),(0,0,0),50)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=S;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.04
sc.cycles.use_denoising=True;sc.cycles.max_bounces=8;sc.cycles.caustics_reflective=False
sc.render.resolution_x,sc.render.resolution_y=W,H;sc.view_settings.view_transform='Standard';sc.view_settings.exposure={'hero':-.42,'herop':-.42,'base':-.5,'skin':-.5,'lip':-.4,'t_sheer':.1}.get(name,0)
sc.render.image_settings.file_format='PNG';sc.render.filepath=out
bpy.ops.render.render(write_still=True)
