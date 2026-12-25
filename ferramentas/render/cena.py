import bpy, math, numpy as np, json, sys, random
from mathutils import Matrix, Vector
import casa
HEX=lambda h:tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<=.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(0,2,4))
# nome: cor, textura, metros por ladrilho (u,v), rugosidade, metal, força da normal
MATS={
 'reboco':('F1EDE5','reboco',(2,2),.88,0,.22),'pintura':('F4F2EC','reboco',(2,2),.82,0,.015),'gesso':('F6F5F1',None,(1,1),.9,0,0),
 'microcimento':('C9C2B6','cimento',(3,3),.55,0,.25),'resina':('CFC8BB','cimento',(4,4),.32,0,.12),'pedra':('F2ECE2','pedra',(.55,.55),.42,0,.8),
 'pedraExt':('CFCBC4','pedra',(.7,.7),.6,0,.9),'brita':('E6E2DA','brita',(.8,.8),.9,0,1),'pisoGaragem':('B4B2AD','cimento',(3,3),.5,0,.2),
 'concreto':('BDBBB5','concreto',(2,2),.85,0,.5),'concretoClaro':('D9D5CB','concreto',(2,2),.85,0,.4),'cobogo':('E4DDCF','reboco',(1,1),.85,0,.3),
 'muro':('C9C6BE','concreto',(2,2),.88,0,.5),'lambril':('FFFFFF','lambril',(1,3),.45,0,.6),'porta':('FFFFFF','porta',(1,2.2),.45,0,.3),'madeira':('EAD9C4','porta',(1,1.6),.42,0,.3),
 'esquadria':('2A2F33',None,(1,1),.42,.55,0),'acoPreto':('24282B',None,(1,1),.5,.4,0),'galv':('A9B0B4',None,(1,1),.42,.75,0),'rufo':('8A9196',None,(1,1),.4,.7,0),
 'telha':('E9E8E3',None,(1,1),.55,.0,0),'telhaBranca':('ECECE8',None,(1,1),.55,0,0),'inox':('C9CCCE',None,(1,1),.18,1,0),'inoxFosco':('B9BCBE',None,(1,1),.38,.9,0),
 'preto':('17191B',None,(1,1),.5,0,0),'laca':('59636A',None,(1,1),.45,0,0),'sinter':('E3DFD7','cimento',(2.5,2.5),.22,0,.05),'sinterEsc':('3B3F42','cimento',(2.5,2.5),.28,0,.05),
 'louca':('F7F7F4',None,(1,1),.12,0,0),'espelho':('EEF2F3',None,(1,1),.02,1,0),'plastico':('ECECE8',None,(1,1),.4,0,0),'polietileno':('4E6A7C',None,(1,1),.5,0,0),
 'tijolo':('8C4F38','concreto',(1,1),.9,0,.6),'pingadeira':('8F8E8A','concreto',(2,2),.7,0,.2),'asfalto':('4B4C4E','asfalto',(2,2),.9,0,.6),
 'gramaChao':('FFFFFF','grama',(1.6,1.6),.95,0,.7),'gramaLonge':('E6E8D8','grama',(3,3),.95,0,.4),'terra':('FFFFFF','terra',(1.5,1.5),.95,0,1),
 'mata':('4A6238','grama',(9,9),.95,0,0),'folha':('4E7030',None,(1,1),.5,0,0),'folhaClara':('6F8C3C',None,(1,1),.5,0,0),'folhaPV':('4A7A34',None,(1,1),.42,0,0),'tronco':('6B5946',None,(1,1),.9,0,0),
 'tuboAr':('3E8FC4',None,(1,1),.45,0,0),'cisterna':('4E6A7C',None,(1,1),.5,0,0),'potavel':('7FA9BE',None,(1,1),.5,0,0),
 'luz':('FFE3B8',None,(1,1),.5,0,0),'luzOpala':('FFF1DC',None,(1,1),.5,0,0),
}
import moveis
MATS.update(moveis.MATS)
def sol(h,decl=20.5,lat=-23.55):
    H=math.radians(15*(h-12)); d=math.radians(decl); L=math.radians(lat)
    el=math.asin(math.sin(L)*math.sin(d)+math.cos(L)*math.cos(d)*math.cos(H))
    az=math.atan2(-math.sin(H)*math.cos(d),math.sin(d)*math.cos(L)-math.cos(d)*math.sin(L)*math.cos(H))%(2*math.pi)
    a=math.degrees(az); q=lambda ref:math.cos(math.radians(a-ref))*math.cos(el)
    return (q(45),math.sin(el),q(135)),a,math.degrees(el)      # vetor p/ o sol em X(NE),Y,Z(SE)
B=lambda p:(p[0],-p[2],p[1])
def material(nome,bake=False):
    cor,tx,esc,ro,me,fn=MATS[nome]; m=bpy.data.materials.new(nome); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; o=nt.nodes['Material Output']; lk=nt.links.new
    b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=0 if bake else me; c=(*HEX(cor),1); b.inputs['Base Color'].default_value=c
    if tx:
        uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='uv0'; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/esc[0],1/esc[1],1); lk(uv.outputs[0],mp.inputs[0])
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'/home/claude/render/tex/{tx}.jpg',check_existing=True); lk(mp.outputs[0],t.inputs[0])
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; lk(t.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=c; lk(mx.outputs[2],b.inputs['Base Color'])
        if fn and not bake:
            n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'/home/claude/render/tex/{tx}_n.jpg',check_existing=True); n.image.colorspace_settings.name='Non-Color'; lk(mp.outputs[0],n.inputs[0])
            nm=nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map='uv0'; nm.inputs[0].default_value=fn; lk(n.outputs[0],nm.inputs[1]); lk(nm.outputs[0],b.inputs['Normal'])
    if nome.startswith('folha'):
        b.inputs['Subsurface Weight'].default_value=0
        tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(c[0]*1.7,c[1]*1.7,c[2]*.8,1); ad=nt.nodes.new('ShaderNodeMixShader'); ad.inputs[0].default_value=.32; lk(b.outputs[0],ad.inputs[1]); lk(tr.outputs[0],ad.inputs[2]); lk(ad.outputs[0],o.inputs[0])
        oi=nt.nodes.new('ShaderNodeNewGeometry'); hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=c
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.65; mr.inputs[4].default_value=1.45; lk(oi.outputs['Random Per Island'],mr.inputs[0]); lk(mr.outputs[0],hs.inputs['Value']); lk(hs.outputs[0],b.inputs['Base Color'])
    return m
def vidro(nome):
    m=bpy.data.materials.new(nome); m.use_nodes=True; nt=m.node_tree; o=nt.nodes['Material Output']; lk=nt.links.new; nt.nodes.remove(nt.nodes['Principled BSDF'])
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.0; mx=nt.nodes.new('ShaderNodeMixShader')
    if nome=='vidro': tr.inputs[0].default_value=(.90,.94,.92,1); fr=nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.5; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=1.7; mu.use_clamp=True; lk(fr.outputs[0],mu.inputs[0]); lk(mu.outputs[0],mx.inputs[0])
    if nome=='pelicula': tr.inputs[0].default_value=(.30,.33,.36,1); gl.inputs[0].default_value=(.80,.86,.92,1); mx.inputs[0].default_value=.46
    if nome=='peliculaClara': tr.inputs[0].default_value=(.62,.65,.68,1); gl.inputs[0].default_value=(.80,.86,.92,1); mx.inputs[0].default_value=.38
    if nome=='vidroFosco':
        t2=nt.nodes.new('ShaderNodeBsdfTranslucent'); t2.inputs[0].default_value=(.85,.9,.9,1); mx.inputs[0].default_value=.12; gl.inputs['Roughness'].default_value=.35; tr=t2
    lk(tr.outputs[0],mx.inputs[1]); lk(gl.outputs[0],mx.inputs[2]); lk(mx.outputs[0],o.inputs[0]); return m
def malha(nome,v,f,uv,sm,mat):
    me=bpy.data.meshes.new(nome); me.from_pydata([B(p) for p in v],[],f)
    if uv is not None:
        l=me.uv_layers.new(name='uv0'); l.data.foreach_set('uv',np.array([c for q in uv for c in q],np.float32).ravel())
    if sm is not None: me.polygons.foreach_set('use_smooth',np.array(sm,bool))
    me.materials.append(mat); ob=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(ob); return ob
def montar(bake=False,moveis=False,veg=True,grama=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mt={}
    G=lambda n: mt.setdefault(n, None) or mt.__setitem__(n, vidro(n) if n in('vidro','vidroFosco','pelicula','peliculaClara') else material(n,bake)) or mt[n]
    obs={}
    for (c,m,modo),b in [*casa.M.items(),*(casa.MV.items() if moveis else ())]:
        ob=malha(f'{c}|{m}|{modo}',b['v'],b['f'],b['uv'],b['sm'],G(m)); obs[(c,m,modo)]=ob
    if veg:
        pv=casa.PV; obs[('muro','folhaPV','V')]=malha('muro|folhaPV|V',pv['v'],pv['f'],None,None,G('folhaPV'))
        base={}
        for n,g in casa.VEG.items():
            o=malha('veg_'+n,g['v'],g['f'],None,None,G('folhaClara' if n in('capim','longe') else 'folha')); base[n]=[o.data]; sc.collection.objects.unlink(o)
            if g['tr']:
                casa.M.pop(('x','x','V'),None)
                for (p,q,r,r2) in g['tr']: casa.tubo('x','x',p,q,r,7,'V',r2,False)
                b=casa.M.pop(('x','x','V')); o=malha('tr_'+n,b['v'],b['f'],None,b['sm'],G('tronco')); base[n].append(o.data); sc.collection.objects.unlink(o)
        for i,(n,x,y,z,r,e) in enumerate(casa.INST+casa.LONGE):
            for d in base[n]:
                o=bpy.data.objects.new(f'i{i}',d); o.matrix_world=Matrix.Translation(B((x,y,z)))@Matrix.Rotation(r,4,'Z')@Matrix.Rotation(0,4,'X')@Matrix.Scale(e,4)
                sc.collection.objects.link(o)
        if grama:
            r=np.random.default_rng(3); V=[];F=[]
            for (x1,x2,z1,z2) in casa.GRAMA:
                n=int((x2-x1)*(z2-z1)*grama); x=r.uniform(x1,x2,n); z=r.uniform(z1,z2,n); a=r.uniform(0,6.283,n); h=r.uniform(.03,.065,n); t=r.uniform(.2,.8,n); w=.0032
                p0=np.stack([x-np.sin(a)*w,-z*0-.04,z+np.cos(a)*w],1); p1=np.stack([x+np.sin(a)*w,-z*0-.04,z-np.cos(a)*w],1); p2=np.stack([x+np.cos(a)*h*t,-.04+h,z+np.sin(a)*h*t],1)
                o=sum(len(q) for q in V); V.append(np.stack([p0,p1,p2],1).reshape(-1,3)); F.append(np.arange(3*n).reshape(-1,3)+o)
            V=np.concatenate(V); F=np.concatenate(F); malha('laminas',V.tolist(),F.tolist(),None,None,G('folhaClara'))
    return sc,obs,mt
CENAS={'manha':9.4,'tarde':15.6,'noite':18.35}
FCEU=.10      # escala do céu físico p/ a unidade do sol
def luz(sc,qual,sol_on=True,ceu_on=True,luzes=None,dimmer=1.0,satcam=.33):
    v,az,el=sol(CENAS[qual]); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
    for o in list(sc.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o)
    if ceu_on:
        s=nt.nodes.new('ShaderNodeTexSky'); s.sun_disc=False
        s.sun_elevation=math.radians(max(el,-4.5 if qual=='noite' else 2)); s.sun_rotation=math.atan2(v[0],-v[2])   # azimute medido de +Y (=-Z)
        s.altitude=760; s.air_density=1; s.aerosol_density=.9; hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.62 if qual!='noite' else .8; nt.links.new(s.outputs[0],hs.inputs['Color']); lp=nt.nodes.new('ShaderNodeLightPath'); mxs=nt.nodes.new('ShaderNodeMath'); mxs.operation='MULTIPLY_ADD'; mxs.inputs[1].default_value=satcam; mxs.inputs[2].default_value=.62; nt.links.new(lp.outputs['Is Camera Ray'],mxs.inputs[0]); (nt.links.new(mxs.outputs[0],hs.inputs['Saturation']) if qual!='noite' else None); nt.links.new(hs.outputs[0],bg.inputs[0]); bg.inputs[1].default_value={'manha':FCEU,'tarde':FCEU*1.05,'noite':FCEU*2.2}[qual]
    else: bg.inputs[0].default_value=(0,0,0,1)
    if sol_on and qual!='noite':
        l=bpy.data.lights.new('sol','SUN'); l.energy=4.2; l.color={'manha':(1,.93,.82),'tarde':(1,.87,.70)}[qual]; l.angle=math.radians(.7); o=bpy.data.objects.new('sol',l); sc.collection.objects.link(o)
        o.rotation_euler=Vector(B(v)).to_track_quat('Z','Y').to_euler()
    if (qual=='noite') if luzes is None else luzes:
        for (t,x,y,z,sx,sz,p) in casa.LUZES:
            if t in('area','sobe'): l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sz; l.energy=p*.95*dimmer
            else: l=bpy.data.lights.new('l','POINT'); l.shadow_soft_size=sx; l.energy=p*.8*dimmer
            l.color=(1,.79,.56); o=bpy.data.objects.new('l',l); o.location=B((x,y-(.0 if t=='area' else 0),z)); sc.collection.objects.link(o); 
            o.visible_camera=False
            if t=='sobe': o.rotation_euler=(math.pi,0,0); l.spread=math.radians(110)
        for n,f in(('luz',22),('luzOpala',5)):
            m=bpy.data.materials.get(n); 
            if m: b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.80,.58,1); b.inputs['Emission Strength'].default_value=f*dimmer
    else:
        for n in('luz','luzOpala'):
            m=bpy.data.materials.get(n)
            if m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
    return v,az,el
def camera(sc,pos,alvo,fov,shift=0):
    c=bpy.data.cameras.new('c'); c.sensor_fit='AUTO'; c.angle=math.radians(fov); c.clip_start=.03; c.clip_end=600; c.shift_y=shift; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=B(pos)
    d=Vector(B(alvo))-Vector(B(pos)); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=o; return o
def cycles(sc,w,h,spp,exp=0,bounces=8):
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=bounces; c.diffuse_bounces=min(bounces,6); c.glossy_bounces=4; c.transparent_max_bounces=16; c.transmission_bounces=4
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.use_light_tree=True
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; sc.render.threads_mode='AUTO'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=exp; sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='PNG'
if __name__=='__main__':
    print({k:sol(h) for k,h in CENAS.items()})
