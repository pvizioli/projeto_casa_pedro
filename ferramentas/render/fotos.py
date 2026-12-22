import sys,time,json,os,cv2,numpy as np; import cena,bpy
from cena import *
OUT='/home/claude/projeto_casa_pedro/modelo/fotos'; os.makedirs(OUT,exist_ok=True)
F=[ # arquivo, hora, pos, alvo, fov, exposição, título, texto
('01-fachada','tarde',(-1.9,1.65,-13.2),(3.7,2.95,2),56,.45,'Fachada, 15h30','O sol de inverno bate de frente. O cobogó filtra a luz antes do janelão da escada, e a garagem fica livre, sem portão.'),
('02-fachada-noite','noite',(-1.9,1.65,-13.2),(3.7,2.95,2),56,2.1,'Fachada, anoitecer','Aceso por trás, o cobogó vira a lanterna da fachada. No trecho de cima, a película espelhada segura a luz e a vista de fora.'),
('03-sala','manha',(6.75,1.6,7.5),(4.6,2.85,0),84,1.75,'Sala, 9h30','Seis metros de pé-direito. A luz da manhã entra pelo janelão do jardim de inverno e desce pelo lanternim.'),
('04-escada','tarde',(4.15,1.6,7.35),(5.9,1.75,0),78,2.25,'Escada e cobogó, 15h30','O desenho do cobogó aparece no piso da sala quando o sol da tarde atravessa a parede vazada.'),
('05-cozinha','tarde',(6.75,1.6,8.0),(2.5,1.25,12.3),84,3.05,'Cozinha, 15h30','Ilha de 2,80 por 1,30 m em pedra sinterizada, com a exaustão escondida nas duas frestas do forro.'),
('06-mezanino','manha',(-.55,4.78,.55),(6,4.5,4.1),80,2.4,'Mezanino, 9h30','Forro de madeira acompanhando o telhado e o rasgo do lanternim, com as treliças galvanizadas à vista.'),
('07-suite','manha',(.45,4.78,9.85),(2.7,4.45,14),82,3.4,'Suíte, 9h30','Porta-balcão de 2,40 m para o terraço em balanço, com mureta e vidro até o forro.'),
('08-banho-suite','noite',(6.62,4.78,7.95),(6.62,4.25,13),88,.75,'Banheiro da suíte, à noite','Sem box, com piso de pedra e resina. O rebaixo no teto é a treliça TR3, que passa abaixo do forro.'),
('09-jardim','manha',(7.60,1.6,1.12),(8.12,1.95,4.9),86,2.3,'Jardim de inverno, 9h30','A faixa de luz a céu aberto: parede verde na divisa e, do outro lado, o janelão de 3,50 m da sala.'),
('10-fundos','manha',(5.6,1.65,25.2),(3.4,2.95,14),60,.85,'Fundos, 9h30','Terraço da suíte em balanço de 2,50 m, sem pilares, cobrindo a varanda gourmet.'),
('11-gourmet','noite',(.35,1.6,15.35),(6.3,1.45,13.2),82,1.4,'Varanda gourmet, à noite','Churrasqueira no canto nordeste, bancada com pia e cooktop, porta-balcão de 3,50 m para a cozinha.'),
('12-de-cima','manha',(13.5,13.5,-8.5),(3.9,2.6,6.6),46,.45,'Cobertura, 9h30','As duas águas, o lanternim com as básculas abertas, a faixa de luz descoberta e a chaminé.'),
]
if __name__=='__main__':
    json.dumps(1); open(OUT+'/fotos.js','w').write('window.FOTOS='+json.dumps([dict(a=f[0],h=f[1],p=f[2],o=f[3],t=f[6],d=f[7]) for f in F],ensure_ascii=False)+';\n')
    W,H,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); so=sys.argv[4].split(',') if len(sys.argv)>4 else None
    sc,obs,mt=montar(grama=1500); at=None
    for f in sorted(F,key=lambda f:(f[1]!='tarde',f[1])):
        if so and f[0][:2] not in so: continue
        t=time.time()
        if at!=f[1]: luz(sc,f[1]); at=f[1]
        p,a=f[2],f[3]
        if f[0][:2]=='12': camera(sc,p,a,f[4])
        else:   # câmera nivelada + deslocamento de lente: verticais retas
            d=math.hypot(a[0]-p[0],a[2]-p[2]); camera(sc,p,(a[0],p[1],a[2]),f[4],(a[1]-p[1])/d/(2*math.tan(math.radians(f[4]/2))))
        cycles(sc,W,H,SPP if f[0][:2] not in('08','11','05','02') else int(SPP*1.5),f[5]); sc.render.filepath=f'/home/claude/render/F_{f[0]}.png'; bpy.ops.render.render(write_still=True)
        im=cv2.imread(f'/home/claude/render/F_{f[0]}.png'); cv2.imwrite(f'{OUT}/{f[0]}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_PROGRESSIVE,1]); print('FOTO',f[0],round(time.time()-t),flush=True)
