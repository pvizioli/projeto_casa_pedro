# junta a geometria 'L' (mapa de luz) e 'V' (luz por vértice), remove faces ocultas, abre UV2 -> base.blend
import cena,bpy,numpy as np,math,time,pickle
from mathutils import Vector
from cena import *
sc,obs,mt=montar(bake=True,grama=None,moveis=True)
dg=bpy.context.evaluated_depsgraph_get(); hemi=[]
for i in range(26):
    z=(i+.5)/26; f=i*2.39996; r=math.sqrt(1-z*z); hemi.append((r*math.cos(f),r*math.sin(f),z))
import bmesh; rem=tot=0
transl={k for k in obs if k[2]=='G' or k[0] in('moveis','subsolo')}      # móveis e subsolo não escondem face nem fazem sombra na casa
for k in transl: obs[k].hide_viewport=True
dg.update(); dg=bpy.context.evaluated_depsgraph_get()
for k,ob in obs.items():
    if k[2]!='L': continue
    me=ob.data; mat=[]
    for p in me.polygons:
        n=p.normal; t=n.orthogonal().normalized(); b=n.cross(t); vs=[me.vertices[i].co for i in p.vertices]; c=p.center; livre=False
        area=p.area; pts=[c]+[c.lerp(v,.93) for v in vs]
        if area>.5: pts+=[vs[i].lerp(vs[(i+1)%len(vs)],.5).lerp(c,.4) for i in range(len(vs))]
        if area>4: 
            for a_ in(.25,.5,.75):
                for b_ in(.25,.5,.75):
                    if len(vs)==4: pts.append(vs[0].lerp(vs[1],a_).lerp(vs[3].lerp(vs[2],a_),b_))
        for q in pts:
            o=q+n*.004
            for h in hemi[::2] if area<.2 else hemi:
                d=t*h[0]+b*h[1]+n*h[2]; hit,loc,nn,ix,ho,_=sc.ray_cast(dg,o,d)
                if not hit or ((loc-o).length>.12 and nn.dot(d)<0): livre=True; break
            if livre: break
        tot+=1
        if not livre: mat.append(p.index); rem+=1
    if mat:
        bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in mat],context='FACES'); bm.to_mesh(me); bm.free()
print('ocultas',rem,'de',tot)
for k in transl: obs[k].hide_viewport=False
def juntar(modo,nome):
    extra=lambda k:k[0] in('moveis','subsolo')
    sel=[(k,o) for k,o in obs.items() if (extra(k) if modo=='W' else k[2]==modo and not extra(k)) and len(o.data.polygons)]
    bpy.ops.object.select_all(action='DESELECT')
    for i,(k,o) in enumerate(sel):
        a=o.data.attributes.new('grupo','INT','FACE'); a.data.foreach_set('value',[i]*len(o.data.polygons)); o.select_set(True)
        if not o.data.uv_layers: o.data.uv_layers.new(name='uv0')
    bpy.context.view_layer.objects.active=sel[0][1]; bpy.ops.object.join(); j=bpy.context.view_layer.objects.active; j.name=nome; return j,[k for k,_ in sel]
L,kl=juntar('L','L'); V,kv=juntar('V','V'); W_,kw=juntar('W','W')
for a in('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow'): setattr(W_,a,False)
me=L.data
print('area total',sum(p.area for p in me.polygons))
u1=me.uv_layers.new(name='uv1'); me.uv_layers.active=u1; bpy.context.view_layer.objects.active=L
bpy.ops.object.select_all(action='DESELECT'); L.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=0,area_weight=0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
# ilhas do entorno distante recebem menos resolução: escala por face antes de reempacotar
g=np.empty(len(me.polygons),int); me.attributes['grupo'].data.foreach_get('value',g); fator={}
for i,k in enumerate(kl): fator[i]={'gramaLonge':.02,'asfalto':.10,'telhaBranca':.45,'muro':.45,'gramaChao':.6,'concreto':.35}.get(k[1],1.0)*(.35 if (k[0]=='lote' and k[1]=='concretoClaro') else 1)
uv=np.empty(len(me.loops)*2,np.float64 if False else np.float32); u1=me.uv_layers['uv1']; u1.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
u1=me.uv_layers['uv1']; u1.data.foreach_get('uv',uv.ravel()); uv=np.empty(len(me.loops)*2,np.float32); u1.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
for p in me.polygons:
    f=fator[g[p.index]]
    if f!=1: 
        s=p.loop_start; e=s+p.loop_total; uv[s:e]*=f
u1.data.foreach_set('uv',uv.ravel())
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); t=time.time()
bpy.ops.uv.pack_islands(rotate=True,rotate_method='AXIS_ALIGNED',scale=True,margin_method='FRACTION',margin=.0016,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); print('pack',time.time()-t)
uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers['uv1'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
A=0;Ac=0;W=0
for p in me.polygons:
    q=uv[p.loop_start:p.loop_start+p.loop_total]; x,y=q[:,0],q[:,1]; a=abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2; A+=a
    if fator[g[p.index]]==1: Ac+=a; W+=p.area
print('ocupação',A,'uv',uv.min(0),uv.max(0),'texels/m em 2048:',2048*math.sqrt(Ac/W))
pickle.dump((kl,kv,kw),open('grupos.pkl','wb')); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/render/base.blend')
