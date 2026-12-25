# Imagens do 3D que entram nas pranchas (rosto, vista aérea, maquetes abertas). Uso: imagens.py pasta [nomes]
import sys,os,math; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../render'))
import cv2, bpy; from cena import *
OUT=sys.argv[1]; so=sys.argv[2].split(',') if len(sys.argv)>2 else None
# nome: hora, posição, alvo, abertura, exposição, largura, altura, camadas escondidas, móveis, corte Y
V={'rosto':('tarde',(-2.4,1.65,-14.2),(3.75,3.45,2),56,.45,1850,1040,(),0,None),
 'aereo':('manha',(23,33,32),(3.5,0,11.3),45,.45,984,1140,(),0,None),
 'maq-t':('manha',(3.45,25,17.5),(3.45,0,7.35),37,.55,744,1226,('superior','telhado','forro','estrutura'),1,2.70),
 'maq-s':('manha',(3.45,27,17.8),(3.45,3.1,7.35),37,.55,744,1226,('telhado','forro','estrutura'),1,5.62)}
sc,obs,mt=montar(grama=300,moveis=True); at=None
for n,(h,p,a,fov,ex,w,hh,esc,mv,cy) in V.items():
    if so and n not in so: continue
    if at!=h: luz(sc,h); at=h
    for o in sc.objects:
        if o.type!='MESH' or o.name.startswith('corta'): continue
        k=o.name.split('|')[0]; m=o.name.split('|')[1] if '|' in o.name else ''; o.hide_render=k in esc or k=='subsolo' or (k=='moveis' and not mv) or (n=='maq-t' and k=='terreo' and m in('gesso','luz','inoxFosco') ) or (n=='maq-s' and k=='superior' and m=='gesso')
    d_=math.hypot(a[0]-p[0],a[2]-p[2]); cam=camera(sc,p,(a[0],p[1],a[2]),fov,(a[1]-p[1])/d_/(2*math.tan(math.radians(fov/2)))) if n=='rosto' else camera(sc,p,a,fov)   # rosto: câmera nivelada, verticais retas
    # caixa que corta tudo acima de cy: a câmera começa a ver abaixo desse plano
    if cy is not None:
        d=Vector(B(a))-Vector(B(p)); d.normalize(); cam.data.clip_start=.05
        bpy.ops.mesh.primitive_cube_add(size=1,location=(3.5,-9,cy+20)); q=bpy.context.object; q.scale=(80,80,40); q.name='corta|x|x'; q.hide_render=True; q.hide_viewport=True
        for o in sc.objects:
            if o.type=='MESH' and not o.hide_render and o.name.split('|')[0] in('terreo','superior','moveis','muro','cobogo'):
                b=o.modifiers.new('c','BOOLEAN'); b.operation='DIFFERENCE'; b.object=q; b.solver='FLOAT'
    cycles(sc,w,hh,28,ex); sc.render.filepath=f'/tmp/im_{n}.png'; bpy.ops.render.render(write_still=True); cv2.imwrite(f'{OUT}/{n}.jpg',cv2.imread(f'/tmp/im_{n}.png'),[cv2.IMWRITE_JPEG_QUALITY,88]); print('IMG',n,flush=True)
    for o in sc.objects:
        if o.type=='MESH':
            for m in list(o.modifiers): o.modifiers.remove(m)
