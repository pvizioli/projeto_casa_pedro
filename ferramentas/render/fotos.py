import sys,time,json,os,cv2,numpy as np; import cena,bpy
from cena import *
OUT='/home/claude/projeto_casa_pedro/modelo/fotos'; os.makedirs(OUT,exist_ok=True)
F=[ # arquivo, hora, pos, alvo, fov, exposição, título, texto
('01-fachada','tarde',(-1.9,1.65,-13.2),(3.7,2.95,2),56,.45,'Fachada, 15h30','Janela alta de 4 metros no mezanino, parede lisa na divisa, sem beiral nem calha sobre a viela. O janelão ficou livre da escada.'),
('02-fachada-noite','noite',(-1.9,1.65,-13.2),(3.7,2.95,2),56,2.1,'Fachada, anoitecer','Aceso por trás, o cobogó vira a lanterna da fachada. A faixa de cima é a nova janela do mezanino.'),
('03-sala','manha',(6.75,1.6,7.5),(4.6,2.85,0),84,1.75,'Sala, 9h30','A escada sobe encostada na parede da garagem e deixa o janelão inteiro para a sala. A entrada fica embaixo do patamar.'),
('04-escada','tarde',(6.3,1.6,7.9),(3.9,1.95,2.6),80,2.25,'Escada, 15h30','Dezoito espelhos de 17,5 cm e pisos de 28 cm. Pé livre para começar a subir e patamar na chegada.'),
('05-cozinha','tarde',(6.95,1.6,7.35),(1.6,1.25,11.2),86,3.05,'Cozinha, 15h30','Sem a parede ao lado da ilha: a despensa virou uma marcenaria corrida de 3,40 metros.'),
('06-mezanino','manha',(-1.15,4.78,1.8),(4.3,4.75,.75),84,2.4,'Mezanino, 9h30','Janela horizontal com básculas no alto da parede da frente. O lavabo saiu e a escada chega direto aqui.'),
('07-suite','manha',(.45,4.78,9.85),(3.5,4.45,14.4),86,3.4,'Suíte e sacada, 9h30','Um ambiente só, de 32 m², do fundo do quarto até o vidro da sacada, com película espelhada.'),
('08-banho-suite','manha',(6.12,4.78,9.7),(6.78,4.3,13.2),86,4.6,'Banheiro da suíte, 9h30','A parede da janela virou vidro. A claridade da sacada atravessa o banheiro até o fundo.'),
('09-jardim','manha',(7.60,1.6,1.12),(8.12,1.95,4.9),86,2.3,'Jardim de inverno, 9h30','A faixa de luz a céu aberto: parede verde na divisa e, do outro lado, o janelão de 3,50 m da sala.'),
('10-fundos','manha',(5.6,1.65,25.2),(3.4,2.95,14),60,.85,'Fundos, 9h30','A suíte vai até o vidro, em balanço de 2,50 m sem pilares. A chaminé sobe por fora e não fura mais a laje.'),
('11-gourmet','noite',(.35,1.6,15.35),(6.6,1.45,13.6),84,1.4,'Varanda gourmet, à noite','Churrasqueira na faixa lateral, de frente para a varanda, e bancada com pia e cooktop junto da cozinha.'),
('12-de-cima','manha',(13.5,13.5,-8.5),(3.9,2.6,6.6),46,.45,'Cobertura, 9h30','As duas águas, o lanternim, a faixa de luz descoberta e a calha embutida atrás da parede da viela.'),
('13-banho-quarto','noite',(-.3,4.78,2.3),(-.95,4.25,5.4),90,.75,'Banheiro do quarto, à noite','Passou de 2,6 para 4,5 m², com a área que era do lavabo do mezanino.'),
('14-copa','noite',(2.62,4.78,9.36),(5.2,4.35,8.15),88,.62,'Copa e corredor, à noite','A copa foi para o outro lado do corredor, encostada na parede hidráulica do banheiro da suíte.'),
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
        cycles(sc,W,H,SPP if f[0][:2] not in('08','11','05','02','13','14') else int(SPP*1.5),f[5]); sc.render.filepath=f'/home/claude/render/F_{f[0]}.png'; bpy.ops.render.render(write_still=True)
        im=cv2.imread(f'/home/claude/render/F_{f[0]}.png'); cv2.imwrite(f'{OUT}/{f[0]}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_PROGRESSIVE,1]); print('FOTO',f[0],round(time.time()-t),flush=True)
