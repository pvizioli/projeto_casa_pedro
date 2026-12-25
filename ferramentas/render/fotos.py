import sys,time,json,os,cv2,numpy as np; import cena,bpy
from cena import *
OUT=os.environ.get('FOTOS','/home/claude/projeto_casa_pedro/modelo/fotos'); os.makedirs(OUT,exist_ok=True)
F=[ # arquivo, hora, pos, alvo, fov, exposição, título, texto, móveis
('01-fachada','tarde',(-1.9,1.65,-13.2),(3.7,2.95,2),56,.45,'Fachada, 15h30','O janelão ficou com o topo na linha da janela alta do mezanino. A escada nova aparece atrás do vidro.',0),
('02-fachada-noite','noite',(-1.9,1.65,-13.2),(3.7,2.95,2),56,2.1,'Fachada, anoitecer','Aceso por trás, o cobogó vira a lanterna da fachada e a escada desenha uma diagonal no vidro.',0),
('03-sala','manha',(5.6,1.6,7.4),(5.2,2.35,0),88,1.9,'Sala, 9h30','A escada sobe pelo canto da frente e a faixa do mezanino cruza a sala até a parede dos vidros.',0),
('04-escada','tarde',(4.0,1.6,3.3),(6.75,1.45,.55),92,2.9,'Escada, 15h30','Oito degraus até o patamar e dez até o mezanino. Passa junto do janelão, com corrimão dos dois lados.',0),
('05-sala-moveis','manha',(4.75,1.6,7.5),(5.9,2.05,.4),86,2.15,'Sala com móveis, 9h30','Vista do jantar para a frente. À direita, os vidros novos para a área de luz.',1),
('06-cozinha','tarde',(6.95,1.6,7.35),(1.6,1.25,11.2),86,3.45,'Cozinha, 15h30','A ilha encolheu para 2,40 m. Sobra 1 metro de passagem até a parede do banheiro da varanda.',0),
('07-cozinha-moveis','tarde',(6.95,1.6,7.35),(1.6,1.25,11.2),86,3.45,'Cozinha com móveis, 15h30','Mesa de seis lugares entre a sala e a ilha.',1),
('08-mezanino','manha',(-1.1,4.78,1.0),(5.5,4.4,1.75),88,2.8,'Mezanino, 9h30','Da mesa de trabalho até a parede NE. A escada chega antes da faixa, com guarda-corpo de vidro.',1),
('09-faixa','manha',(6.9,4.78,3.2),(1.0,4.45,1.3),92,2.4,'Faixa nova, 9h30','São 3,50 m de largura, contados da parede da frente. Ao fundo, a porta do lavabo novo.',0),
('10-lavabo','noite',(2.9,4.78,.7),(.6,4.35,3.0),80,.7,'Lavabo do mezanino, à noite','Encostado no banheiro do quarto, com 1,51 × 1,31 m por dentro e bandeira de vidro fosco.',0),
('11-ar-fresco','manha',(5.7,1.45,4.3),(3.6,.75,2.2),66,2.2,'Saída de ar na entrada, 9h30','O ar do tubo enterrado sai baixo, pela grelha do banco ao lado da porta. A outra saída fica na parede dos vidros.',0),
('12-jardim','manha',(7.78,1.6,4.66),(8.02,1.95,1.1),88,2.3,'Jardim de inverno, 9h30','Parede verde na divisa e, do outro lado, os vidros novos da sala. A folha mais alta abre para cuidar das plantas.',0),
('13-suite','manha',(.45,4.78,9.85),(3.5,4.45,14.4),86,3.4,'Suíte e sacada, 9h30','Um ambiente só, do fundo do quarto até o vidro da sacada, agora com folhas que abrem no alto.',1),
('14-fundos','manha',(6.2,1.65,25.4),(3.0,2.75,14),62,.85,'Fundos, 9h30','A suíte avança 2,50 m sobre a varanda, sem pilares. O tubo canadense corre debaixo deste gramado.',0),
('15-gourmet','noite',(.35,1.6,15.35),(6.6,1.45,13.6),84,1.4,'Varanda gourmet, à noite','Churrasqueira na faixa lateral, de frente para a varanda, e bancada junto da cozinha.',1),
('16-de-cima','manha',(13.5,13.5,-8.5),(3.9,2.6,6.6),46,.45,'Cobertura, 9h30','Telha branca com núcleo isolante, lanternim com folhas que abrem e a faixa de luz descoberta.',0),
('17-enterrados','manha',(18,15,37),(3.3,-.6,16.2),43,.5,'O que fica enterrado','Casa sem o terreno: tubo canadense em azul, cisterna de chuva no fundo e reserva potável na frente.',0),
]
if __name__=='__main__':
    json.dumps(1); open(OUT+'/fotos.js','w').write('window.FOTOS='+json.dumps([dict(a=f[0],h=f[1],p=f[2],o=f[3],t=f[6],d=f[7],m=f[8]) for f in F],ensure_ascii=False)+';\n')
    W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); so=sys.argv[4].split(',') if len(sys.argv)>4 else None
    sc,obs,mt=montar(grama=1500,moveis=True); at=None
    cam_=lambda o:o.name.split('|')[0]
    for f in sorted(F,key=lambda f:(f[1]!='tarde',f[1],f[8])):
        if so and f[0][:2] not in so: continue
        t=time.time()
        if at!=f[1]: luz(sc,f[1]); at=f[1]
        p,a=f[2],f[3]; ent=f[0][:2]=='17'
        for o in sc.objects:
            if o.type!='MESH': continue
            k=cam_(o); o.hide_render=(k=='moveis' and not f[8]) or (k=='subsolo' and not ent) or (ent and (k in('lote','muro','cobogo','laminas') or k.startswith('i')))
        if f[0][:2] in('16','17'): camera(sc,p,a,f[4])
        else:   # câmera nivelada + deslocamento de lente: verticais retas
            d=math.hypot(a[0]-p[0],a[2]-p[2]); camera(sc,p,(a[0],p[1],a[2]),f[4],(a[1]-p[1])/d/(2*math.tan(math.radians(f[4]/2))))
        cycles(sc,W,H,SPP if f[0][:2] not in('02','06','07','10','13','15') else int(SPP*1.5),f[5]); sc.render.filepath=f'/home/claude/render/F_{f[0]}.png'; bpy.ops.render.render(write_still=True)
        im=cv2.imread(f'/home/claude/render/F_{f[0]}.png'); cv2.imwrite(f'{OUT}/{f[0]}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_PROGRESSIVE,1]); print('FOTO',f[0],round(time.time()-t),flush=True)
