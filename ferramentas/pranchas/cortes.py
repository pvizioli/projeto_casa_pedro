# F-05 a F-09: cortes e fachadas. Linhas vistas tiradas da malha; o que é cortado sai das paredes, lajes e telhas do modelo.
from base import *
from plantas import eixos, marca, EIXOX, EIXOZ, C
YN=dict(terreo=0,sup=P2)
def lajes_corte(eixo,c):
    O=[]
    for (cm,m,x1,x2,y1,y2,z1,z2) in casa.BOX:
        if not(cm in('superior','terreo') and m in('gesso','concreto') and (abs(y2-3.14)<.03 or abs(y2+.002)<.001) and y2-y1>.1): continue
        a,b,u0,u1=(z1,z2,x1,x2) if eixo=='z' else (x1,x2,z1,z2)
        if a-1e-6<=c<=b+1e-6: O.append((u0,u1,y1,y2,'radier' if y2<0 else 'laje'))
    return O
def telhas_corte(eixo,c):
    """polígonos da telha: trechos (x0,x1,z0,z1,f)"""
    T=[(-1.20,4.14,-.35,5.55,ySO),(-.45,4.14,5.55,15.85,ySO),(4.0,7.72,-.35,15.85,yNE),(7.72,8.62,8.92,13.35,yNE)]; O=[]; e=.055
    for xa,xb,za,zb,f in T:
        if eixo=='z' and za<c<zb: O.append([(xa,f(xa)),(xb,f(xb)),(xb,f(xb)+e+.03),(xa,f(xa)+e+.03)])
        if eixo=='x' and xa<c<xb: O.append([(za,f(c)),(zb,f(c)),(zb,f(c)+e+.03),(za,f(c)+e+.03)])
    return O
MVX=('folhaMov','pelicula','peliculaClara','luz','livro1','livro2','livro3')
def corte(F,ox,oy,esc,eixo,c,sent,su=1,u=(-1.9,9),mv=True,ate=30,sub=False,jan=None):
    """jan=(u0,u1,v0,v1) recorta o desenho numa janela"""
    V=Vista(F,ox,oy,esc,su,-1); fora=('lote','muro','moveis','cobogo') if sub else ('lote','muro','moveis','cobogo','subsolo')
    if jan: F.recorta(*V.p(min(jan[:2],key=lambda q:q*su),jan[3]),*V.p(max(jan[:2],key=lambda q:q*su),jan[2]))
    U=2 if eixo=='x' else 0; dentro=lambda p:u[0]-.01<=p[U]<=u[1]+.01
    R=vista(f'c3{eixo}{c}{sent}{int(sub)}',eixo,c,sent,lambda k,m,o:k not in fora and m not in('pelicula','peliculaClara','luz','resina'),ate=ate,pred=dentro)
    V.lote(R['fina'],'M',.06)
    if mv: Rm=vista(f'c3mv{eixo}{c}{sent}',eixo,c,sent,lambda k,m,o:k=='moveis' and m not in MVX,mv=True,ate=ate,pred=lambda p:dentro(p) and p[1]>0); V.lote(Rm['media']+Rm['forte'],'K',.09)
    V.lote(R['media'],'D',.10); V.lote(R['forte'],'L',.14); V.ln(u[0],-.04,u[1],-.04,'L',.3)
    G=lambda f,cor,w:[V.ln(*q,cor(q) if callable(cor) else cor,w) for q in linhas.fatia(eixo,c,f) if u[0]<=min(q[0],q[2]) and max(q[0],q[2])<=u[1]]
    G(lambda k,m,o:m in('vidro','vidroFosco') and k!='moveis','C',.3)
    G(lambda k,m,o:(k=='forro' and m in('gesso','lambril','pintura')) or (k=='terreo' and m=='gesso'),lambda q:'A' if q[1]>5 and abs(q[1]-q[3])>.01 else 'L',.28)
    G(lambda k,m,o:k in('terreo','superior','telhado') and m in('madeira','sinter','sinterEsc','laca','porta','esquadria','rufo','plastico'),'L',.13); G(lambda k,m,o:k=='subsolo','N',.3)
    for u0,u1,y1,y2,t in lajes_corte(eixo,c):
        if t=='radier': V.re(u0,y1,u1,y2,'L',.2,'F'); V.hre(u0,y1,u1,y2,'L',45,1.3,.08)
        else: V.re(u0,y1,u1,P2,'L',.1,'L')
    for w in linhas.paredes_corte(eixo,c):
        if w.get('paralela'): continue
        V.re(w['u0'],w['y0'],w['u1'],w['y1'],None,0,'V' if abs(w['t']-.09)<.001 else 'L')
    if eixo=='z' and 13.08<c<15.42:
        for x in(0,7.3): V.re(x-.075,2.98,x+.075,P2+1,None,0,'L')
    if eixo=='x' and 0<c<7.3: V.re(15.425,2.98,15.575,P2+1,None,0,'L')
    G(lambda k,m,o:k=='estrutura' or m=='acoPreto','A',.2)
    for pol in telhas_corte(eixo,c): V.po(pol,'L',.25,'F'); V.hach(pol,'L',60,1.2,.08)
    if jan: F.solta()
    return V
def fachada(F,ox,oy,esc,eixo,c,sent,su,u,fora=()):
    V=Vista(F,ox,oy,esc,su,-1); U=2 if eixo=='x' else 0
    R=vista(f'fach3{eixo}{sent}',eixo,c,sent,lambda k,m,o:k in('terreo','superior','telhado','estrutura','forro') and m not in('luz','pelicula','peliculaClara'),ate=40,pred=lambda p:p[1]>-.03)
    V.lote(R['fina'],'M',.06); V.lote(R['media'],'D',.13); V.lote(R['forte'],'L',.2); V.ln(u[0],-.03,u[1],-.03,'L',.5); return V
def niveis(V,u,L,lado=1):
    for y,t in L: V.nivel(u,y,t,lado)
def grade(V,yt,eixo='x',us=None):
    F=V.F; y=yt
    for n,u in(EIXOX if eixo=='x' else EIXOZ):
        x=V.p(u,0)[0]; F.ln(x,y+3.1,x,y+9,'D',.09,'4 1 .6 1'); F.ci(x,y,3.1,'D',.2,'P'); F.tx(x,y+1.1,n,3,'D','m',f='ab',livre=True)
def zv(V,x,z0,z1,off,**k): return V.cota(x,z0,x,z1,off,**k)
NIV=[(0,'±0,00'),(P2,'+3,15')]
def f05():
    F=folha('F-05','Cortes AA e BB','Cortes transversais, olhando para a frente','1:50'); LX=(-1.9,9.0)
    ox=100; V=corte(F,ox,226,50,'z',1.55,-1); V.re(-1.72,-.1,-1.6,2.97,None,0,'K'); V.re(8.54,-.1,8.66,2.97,None,0,'K'); grade(V,46)
    V.cadeia([0,C.FC,P2,wood(-1.425),ySO(-1.5)+.13],-1.575,-12,vert=True); V.cadeia([0,3.0,P2,ySO(-1.5)+.13],-1.575,-19,vert=True) if False else None
    V.cadeia([0,FC,P2,wood(7.225),yNE(7.3)],7.375,30,vert=True); V.cadeia([0,yNE(7.3)],7.375,37,vert=True)
    V.cota(5.0,0,5.0,3.0,0) if False else None
    V.cota(C.EX1+.45,C.YPAT-.175,C.EX1+.45,C.YPAT-.175+1e-3,0) if False else None
    V.cota(4.7,0,4.7,FC,0); V.cota(4.7,P2,4.7,wood(4.7),0); V.cota(.8,0,.8,3.0,0); V.cota(.8,P2,.8,wood(.8),0); V.cadeia([-1.425,3.425],1.9,0) if False else None
    V.cota(-1.425,1.3,3.425,1.3,0); V.cota(3.59,3.75,C.EX1,3.75,0); V.cota(C.EX1,3.75,7.225,3.75,0)
    V.cadeia([-1.575,3.5,7.375,8.5],-.16,9); 
    amb(V,-.35,.8,'GARAGEM'); amb(V,5.35,.55,'ESTAR sob a faixa'); amb(V,.1,4.2,'MEZANINO'); amb(V,5.55,4.35,'FAIXA NOVA',c='N'); V.nivel(2.4,0,'±0,00'); V.nivel(2.4,P2,'+3,15'); V.nivel(2.6,wood(2.6),'forro '+f2(wood(2.6))) if False else None
    for u,v,n in((4.05,6.85,1),(2.2,ySO(2.2)+.35,2),(-1.95,6.15,3),(5.2,3.32,4),(6.75,2.35,5),(5.4,5.35,6),(8.05,1.5,7)) : V.no(u,v,n)
    titulo(F,34,250,'Corte AA','z = 1,55 m da frente · passa pela garagem, pela escada e pela faixa nova',1)
    V=corte(F,ox,470,50,'z',4.30,-1); V.re(-1.72,-.1,-1.6,2.97,None,0,'K'); V.re(8.54,-.1,8.66,2.97,None,0,'K'); grade(V,290)
    V.cadeia([0,3.0,P2,GB,ySO(-1.5)+.13],-1.575,-12,vert=True); V.cadeia([0,.15,2.55,3.30,5.0,yNE(7.3)],7.375,30,vert=True); V.cadeia([0,yNE(7.3)],7.375,37,vert=True)
    V.cota(5.0,0,5.0,wood(5.0),0); V.cota(-.7,P2,-.7,GB,0); V.cota(1.6,P2,1.6,GES,0); V.cota(3.0,P2,3.0,GB,0); V.cota(.35,0,.35,3.0,0); V.cota(-1.425,1.4,3.425,1.4,0); V.cota(3.575,1.4,7.225,1.4,0)
    V.cota(-1.425,3.5,-.045,3.5,0); V.cota(.045,3.5,2.455,3.5,0); V.cota(2.545,3.5,3.59,3.5,0); V.cadeia([-1.575,3.5,7.375,8.5],-.16,9)
    amb(V,1.6,.8,'GARAGEM'); amb(V,5.9,.7,'ESTAR'); amb(V,5.9,4.55,'VÃO DUPLO'); amb(V,-.72,4.6,'BANHO',fs=2.8); amb(V,1.05,4.6,'QUARTO',fs=2.8); amb(V,3.05,4.1,'CORR.',fs=2.6); V.nivel(4.2,0,'±0,00')
    for u,v,n in((4.05,6.85,1),(5.75,4.98,9),(7.0,3.9,10),(3.35,4.75,11),(5.3,2.95,4),(5.95,-.95,8)): V.no(u,v,n)
    titulo(F,34,494,'Corte BB','z = 4,30 m da frente · passa pela garagem, pelo quarto e pelo vão duplo',2)
    x=296; y=notas(F,x,44,108,'Chamadas',['Lanternim de vidro laminado, 0,90 de altura.','Telha sanduíche branca, núcleo de 50 mm. Desenhada com 85 mm, já com a onda.','Calha embutida atrás da parede da viela, com rufo-chapéu e extravasor.','Faixa nova do mezanino: laje de 0,15 com forro a 2,72. Sobram 0,28 m entre forro e laje para vigas.','Patamar da escada a 1,40 m, no canto da frente.','Janelão J1: topo a 5,60, na mesma linha da janela alta J2.','Jardim de inverno.','Tubo do ar sob o radier, a caminho da porta de entrada.','Ventilador de teto no vão, para espalhar o ar.','Vidros altos J4, J5 e J6 na parede NE.','Guarda-corpo de vidro do corredor.'])
    y=tabela(F,x,y+6,[('ALTURA LIVRE',72,'s'),('m',30,'e')],[('Térreo, sob forro',f2(FC)),('Garagem, sob laje',f2(3.0)),('Sob a viga da garagem',f2(2.70)),('Mezanino junto à viela (forro)',f2(wood(-1.425)-P2)),('Mezanino, ponto alto (forro)',f2(wood(3.05)-P2)),('Faixa junto à parede NE',f2(wood(7.225)-P2)),('Quarto e suíte',f2(GES-P2)),('Banheiros e corredor',f2(GB-P2))],tit='Pés-direitos')
    notas(F,x,y+9,108,'Pontos em aberto',[('!',f'Mezanino junto à viela tem {f2(wood(-1.425)-P2)} m sob o forro. Confirmar o mínimo que o município aceita em teto inclinado.'),('!','Altura da viga VM2 cabe em 0,28 m? Se não couber, o forro desce ou a viga aparece.'),('!','Laje: vigota com EPS de 0,15 no desenho. Espessura final depende do cálculo.'),('!','Fundação: radier de 0,16 desenhado. Espessura, armadura e solo a definir com sondagem.')]); escala_grafica(F,x,536,50,5); return F
def f06():
    F=folha('F-06','Cortes DD e EE','Cortes longitudinais, olhando para NE','1:50'); ox=66; U=(-1.3,16.4)
    V=corte(F,ox,214,50,'x',5.2,1,u=U,sub=True); grade(V,46,'z'); V.re(-1.06,0,-.94,3.0,None,0,'K'); V.re(-1.06,0,-.94,3.0,'L',.15)
    V.cadeia([0,1.0,5.60,yNE(5.2)],-.075,-23,vert=True); V.cadeia([0,FC,P2,wood(5.2),yNE(5.2)],-.075,-30,vert=True) ; V.cadeia([0,3.0,P2+1,GES,yNE(5.2)],15.575,11,vert=True); V.cadeia([0,yNE(5.2)],15.575,18,vert=True)
    V.cadeia([-.075,C.FX,7.695,9.5,13.0,15.575],-.16,6); V.cadeia([-.075,C.EZ2],P2,-6) if False else None; V.cota(.075,3.9,C.EZ2,3.9,0); V.cota(C.EZ2,3.9,C.FX,3.9,0); V.cota(C.FX,3.9,7.695,3.9,0); V.cota(5.0,0,5.0,wood(5.2),0); V.cota(2.7,0,2.7,FC,0); V.cota(2.2,P2,2.2,wood(5.2),0); V.cota(10.6,0,10.6,FC,0); V.cota(10.2,P2,10.2,GB,0); V.cota(14.7,P2,14.7,GES,0); V.cota(14.7,0,14.7,3.0,0)
    amb(V,2.1,.6,'ESTAR sob a faixa',fs=3); amb(V,6.3,.6,'ESTAR'); amb(V,2.95,4.6,'FAIXA NOVA',c='N',fs=3); amb(V,6.3,3.4,'VÃO DUPLO'); amb(V,8.6,4.7,'COPA',fs=3); amb(V,11.6,.35,'COZINHA'); amb(V,11.6,4.8,'CLOSET',fs=3); amb(V,13.9,4.75,'SACADA',fs=3); amb(V,13.75,1.9,'GOURMET',fs=3)
    for q,n in((3.25,'TR1'),(6.5,'TR2'),(9.5,'TR3'),(13.0,'TR4')): V.tx(q,yNE(5.2),n,2.4,'A','m',dy=-4.5,f='mb')
    V.nivel(8.4,0,'±0,00'); V.nivel(8.0,P2,'+3,15')
    for u,v,n in((-.35,3.3,1),(1.35,1.75,2),(3.8,2.88,3),(8.0,-1.15,4),(15.75,4.7,5),(4.35,5.35,6),(13.4,2.55,7)): V.no(u,v,n)
    titulo(F,34,252,'Corte DD','x = 5,20 m · passa pela escada, pela faixa nova, pelo vão e pelo tubo do ar',1)
    V=corte(F,ox,434,50,'x',1.1,1,u=U); grade(V,270,'z')
    V.cadeia([0,2.70,P2,5.0,5.6,ySO(1.1)],-.075,-23,vert=True); V.cadeia([0,3.0,P2+1,GES,ySO(1.1)],15.575,11,vert=True); V.cadeia([0,ySO(1.1)],15.575,18,vert=True)
    V.cadeia([-.075,5.5,7.0,10.5,13.0,15.575],-.16,9); V.cadeia([-.075,2.1,3.5,9.5,13.0,15.575],-.16,16)
    V.cota(2.6,0,2.6,3.0,0); V.cota(1.1,P2,1.1,wood(1.1),0); V.cota(2.75,P2,2.75,GB,0); V.cota(6.6,P2,6.6,GES,0); V.cota(11.6,P2,11.6,GES,0); V.cota(8.2,0,8.2,FC,0)
    amb(V,3.9,.8,'GARAGEM'); amb(V,6.25,.6,'LAVABO',fs=2.6); amb(V,8.95,.8,'COZINHA (despensa ao fundo: não)') if False else amb(V,9.2,.6,'COZINHA'); amb(V,11.75,.5,'BANHO',fs=2.8); amb(V,1.55,4.6,'MEZANINO',fs=2.8); amb(V,2.8,3.55,'LAVABO',fs=2.4); amb(V,7.6,4.6,'QUARTO'); amb(V,12.6,4.6,'SUÍTE + SACADA')
    for u,v,n in((.2,2.55,8),(2.35,3.32,9),(3.0,5.9,10)): V.no(u,v,n)
    titulo(F,34,480,'Corte EE','x = 1,10 m · passa pela garagem, pelo lavabo novo, pelo quarto e pela suíte',2)
    notas(F,34,496,180,'Chamadas',['Cobogó de 3,00 m, a 1,00 m da fachada.','Escada em L. O segundo lance corre junto ao janelão, a 0,94 m da laje.','Vigas VM1 e VM2 da faixa, posição proposta. Perfil a calcular.','Dois tubos Ø200 sob o radier.','Folhas maxim-ar no alto do vidro da suíte.'],fs=2.5)
    notas(F,224,496,180,' ',['Treliças aparentes no poço de luz do lanternim.','Vigas metálicas do balanço de 2,50 m, sem pilar.','Viga metálica na frente da garagem.','Esgoto do lavabo novo corre no teto da garagem até a prumada.','Forro inclinado de madeira sobre o mezanino. O lavabo tem forro reto a 2,50.'],fs=2.5) if False else notas6(F)
    return F
def notas6(F):
    y=501.4
    for i,t in enumerate(['Treliças aparentes no poço de luz do lanternim.','Vigas metálicas do balanço de 2,50 m, sem pilar.','Viga metálica na frente da garagem.','Esgoto do lavabo novo corre no teto da garagem até a prumada.','Mezanino com forro inclinado de madeira. Lavabo com forro reto a 2,50.'],6): F.tx(226.4,y,str(i),2.5,'D','m',f='mb'); y=F.par(231,y,t,170,2.5)+1
def f07():
    F=folha('F-07','Corte CC e faixa ampliada','Corte transversal e corte ampliado da faixa','1:50 e 1:20'); ox=100
    V=corte(F,ox,232,50,'z',11.0,-1); V.re(-1.72,-.1,-1.6,2.97,None,0,'K'); V.re(8.54,-.1,8.66,2.97,None,0,'K'); grade(V,46)
    V.cadeia([0,1.6,2.2,P2,ySO(0)],-.075,-12,vert=True); V.cadeia([0,ySO(0)],-.075,-19,vert=True); V.cadeia([0,3.0,P2,yNE(8.44)],8.5,9,vert=True); V.cadeia([0,yNE(8.44)],8.5,16,vert=True); V.cadeia([-.075,1.5,7.375,8.5],-.16,9); V.cadeia([-.075,4.5,5.9,7.375,8.5],-.16,16)
    V.cota(6.1,0,6.1,FC,0); V.cota(2.0,P2,2.0,GES,0); V.cota(5.2,P2,5.2,GB,0); V.cota(6.4,P2,6.4,GB,0); V.cota(1.545,1.6,C.IL['x0'],1.6,0,c='N'); V.cota(C.IL['x0'],1.6,C.IL['x1'],1.6,0); V.cota(C.IL['x1'],1.6,6.62,1.6,0)
    amb(V,.75,1.0,'BANHO',fs=2.8); amb(V,3.7,1.95,'COZINHA'); amb(V,2.9,4.6,'SUÍTE'); amb(V,5.2,4.9,'CLOSET',fs=2.6) if False else V.tx(5.2,3.4,'CLOSET',2.6,'T','m',f='a',fundo=True); V.tx(6.75,5.4,'BANHO',2.6,'T','m',f='a',fundo=True); V.tx(7.92,5.2,'TÉCNICA',2.4,'T','m',f='a',fundo=True); V.tx(7.92,2.5,'LAVAND.',2.4,'T','m',f='a',fundo=True)
    for u,v,n in((3.74,.55,1),(4.6,2.88,2),(7.95,4.4,3),(7.95,3.85,4),(3.2,-.9,5)): V.no(u,v,n)
    F.ln(*V.p(3.26,-.16),*V.p(3.26,-.70),'R',.3,'2 1'); V.tx(3.26,-.7,'esgoto da ilha',2.1,'R',dx=7,dy=1.2)
    titulo(F,34,262,'Corte CC','z = 11,00 m · passa pelo banheiro da varanda, pela ilha, pela suíte e pela área técnica',1)
    x=296; notas(F,x,44,108,'Chamadas do corte CC',['Ilha de 2,40, com pia e cooktop sob a pedra. Passagem de 0,995 m até o banheiro.','Plenum de 0,28 m para a exaustão da ilha até a parede NE.','Condensadora no alto da área técnica, soprando para os fundos.','Bomba de calor e boiler de 400 L.','Água, esgoto e ventilação da ilha dentro do radier.'])
    e=20; jan=(-.30,4.70,2.25,4.55); V=corte(F,48,300+4.55*50,e,'x',4.2,1,u=(-1.3,16.4),mv=False,jan=jan)
    V.cadeia([.075,C.EZ2,C.FX],2.25,7); V.cadeia([FC,3.0,P2,P2+1.07],C.FX,16,vert=True); V.cota(C.VMZ[1],2.50,C.VMZ[0],2.50,0); V.cota(C.EZ2,2.50,C.VMZ[1],2.50,0)
    V.tx(C.VMZ[1],2.70,'VM2',2.8,'A','m',dy=5,f='mb',fundo=True); V.tx(C.VMZ[0],2.70,'VM1',2.8,'A','m',dy=5,f='mb',fundo=True)
    for u,v,n in((3.0,P2+.10,1),(2.6,3.075,2),(C.VMZ[0]-.17,2.88,3),(2.75,2.79,4),(1.5,2.66,5),(3.72,2.92,6),(.5,3.3,7)): V.no(u,v,n)
    titulo(F,34,284,'Faixa nova, ampliada','corte em x = 4,20, olhando para NE · escala 1:20',2); escala_grafica(F,300,284,20,2)
    notas(F,306,310,98,'Camadas da faixa',['Piso de resina, igual ao térreo.','Laje de vigota com EPS, 0,15 m no desenho.','Vigas VM1 e VM2 de aço. O I de 200 mm só marca espaço.','Vão de 0,28 m entre laje e forro para vigas e instalações.','Forro de gesso a 2,72 m do piso do térreo.','Fechamento de gesso na borda do vão e na abertura da escada.','Vão de 0,90 m para a escada, entre a laje e o janelão J1.'])
    notas(F,34,446,180,'Pontos em aberto',[('!','Perfis, ligações e contraflecha das vigas: a calcular.'),('!','VM1 fica junto à borda do vão. Conferir levantamento de apoio com carga só em um lado.'),('!','VM1 e VM2 chegam à parede NE em trecho cheio entre vidros. Ver F-12.')])
    tabela(F,226,446,[('MEDIDA DA FAIXA',100,'s'),('m',30,'e')],[('Profundidade total, da parede da frente à borda',f2(C.FX-.075,3)),('Largura junto ao vão (garagem até parede NE)',f2(7.225-3.575)),('Recorte da escada, lance 1',f2(C.ZAB-C.EZ2,3)),('Da laje até o vidro do janelão J1',f2(C.EZ2-.035)),('Altura livre sob o forro',f2(FC)),('Altura livre da escada no ponto mais baixo',f2(HLIVRE,3))])
    escala_grafica(F,296,250,50,5); return F
i_=int((C.ZPE-C.ZAB)//C.RUN); HLIVRE=FC-(i_+1)*C.DH       # degrau que fica sob a borda da laje
def f08():
    F=folha('F-08','Fachadas NO e SE','Fachada da frente e fachada do quintal','1:50'); ox=236
    V=fachada(F,ox,222,50,'z',-6,1,-1,(9,-2)); V.re(3.5,0,8.5,3.0,'N',.3,None,'2.4 1.2'); V.tx(6.0,3.0,'COBOGÓ h 3,00 em frente (tracejado)',2.2,'N','m',dy=-1.3,fundo=True)
    for x in(-1.66,8.60): V.re(x-.06,0,x+.06,2.97,None,0,'K')
    F.tx(ox-3.5*20,46,'',2); 
    for n,x in EIXOX: X=V.p(x,0)[0]; F.ln(X,49,X,55,'D',.09,'4 1 .6 1'); F.ci(X,46,3.1,'D',.2,'P'); F.tx(X,47.1,n,3,'D','m',f='ab',livre=True)
    V.cadeia([0,2.70,3.0,5.0,5.60,ySO(-1.5)+.13],-1.575,14,vert=True); V.cadeia([0,ySO(-1.5)+.13],-1.575,21,vert=True); V.cadeia([0,1.0,5.60,yNE(7.3)],8.5,-14,vert=True); V.cota(8.5,0,8.5,ySO(4.14)+.085,-21)
    V.cadeia([-1.575,3.5,3.8,7.0,7.375,8.5],0,9); V.cadeia([-1.575,-1.0,3.0,3.8,7.0,7.375],ySO(4)+.35,-4) if False else None
    V.cadeia([-1.0,3.0],5.6,-4) if False else None
    etiqueta(V,5.4,4.1,'J1'); etiqueta(V,1.0,5.3,'J2'); V.tx(1.0,1.2,'GARAGEM ABERTA',2.8,'E','m',f='a')
    for u,v,n in((3.99,6.95,1),(1.4,ySO(1.4)+.35,2),(5.9,3.6,3),(6.0,5.72,4),(-.9,2.85,5),(-1.75,6.6,6)): V.no(u,v,n)
    titulo(F,34,246,'Fachada NO · frente','vista da rua do condomínio',1)
    ox=100; V=fachada(F,ox,466,50,'z',30,-1,1,(-2,9)); 
    for x in(-1.66,8.60): V.re(x-.06,0,x+.06,2.97,None,0,'K')
    for n,x in EIXOX: X=V.p(x,0)[0]; F.ln(X,293,X,299,'D',.09,'4 1 .6 1'); F.ci(X,290,3.1,'D',.2,'P'); F.tx(X,291.1,n,3,'D','m',f='ab',livre=True)
    V.cadeia([0,2.98,P2+1,5.05,GES,ySO(0)],-1.72,-9,vert=True); V.cadeia([0,3.0,P2+1,5.05,GES,yNE(7.3)],8.66,9,vert=True); V.cota(8.66,0,8.66,7.98,17); V.cadeia([-.075,1.46,2.92,4.38,5.84,7.375,8.5],0,9)
    etiqueta(V,3.65,4.6,'J14'); etiqueta(V,3.6,1.6,'PB1','A'); etiqueta(V,.8,1.1,'P5','A')
    for u,v,n in((3.65,5.45,7),(3.65,3.6,8),(8.25,6.4,9),(8.0,1.3,10),(7.9,4.6,11)): V.no(u,v,n)
    titulo(F,34,490,'Fachada SE · quintal','vista do gramado do tubo canadense',2)
    x=296; notas(F,x,44,108,'Chamadas',['Lanternim, abre para nordeste.','Telha branca, água SO mais alta.','Janelão J1 refeito: 3,20 × 4,60, de 1,00 a 5,60. A escada aparece atrás dele.','Topo do janelão alinhado ao topo da janela J2. A caixa acima dele guarda a tela externa de sombra.','Viga metálica da garagem.','Rufo-chapéu na parede da viela, sem beiral para fora.','Folhas maxim-ar no alto do vidro, três neste lado.','Mureta de 1,00 m com pingadeira.','Chaminé externa da churrasqueira.','Churrasqueira fora da projeção da suíte.','Veneziana VZ da área técnica, por onde sai o ar da condensadora.'])
    notas(F,x,300,108,'Materiais',['Reboco claro nas paredes Monolev.','Caixilhos escuros, vidro com película só no superior.','Cobogó de concreto claro, peças de 30 × 30.','Telha branca, rufos e calhas na mesma linha.'])
    notas(F,x,356,108,'Pontos em aberto',[('!','Caixilho J1 com 4,60 m de altura e escada atrás: definir reforço ao vento, vidro de segurança e divisão das peças.'),('!','Aprovação da fachada e da altura da chaminé no condomínio.'),('!','Peso do vidro da suíte na ponta do balanço.')]); escala_grafica(F,x,536,50,5); return F
def f09():
    F=folha('F-09','Fachadas NE e SO','Fachadas laterais','1:50'); ox=372; U=(16.4,-1.4)
    V=fachada(F,ox-12,214,50,'x',8.62,-1,-1,U) if False else fachada(F,366,214,50,'x',12,-1,-1,U)
    for n,z in EIXOZ: X=V.p(z,0)[0]; F.ln(X,49,X,55,'D',.09,'4 1 .6 1'); F.ci(X,46,3.1,'D',.2,'P'); F.tx(X,47.1,n,3,'D','m',f='ab',livre=True)
    V.cadeia([-.075,.8,4.9,9.0,13.0,15.575],0,9); V.cadeia([-.075,1.25,3.30,3.70,4.75,6.30,7.9,8.9,13.075,15.575],0,16)
    V.cadeia([0,.15,2.55,3.30,5.0,yNE(7.3)],-.075,14,vert=True); V.cadeia([0,yNE(7.3)],-.075,21,vert=True); V.cadeia([0,3.0,P2+1,5.05,GES,yNE(7.3)],15.575,-11,vert=True)
    for i,z,y in(('J3',1.64,1.4),('J3',2.73,1.4),('J4',2.27,3.8),('J5',4.22,1.9),('J6',5.5,3.8),('J9',8.45,1.8),('J10',8.4,5.12),('J13',14.3,4.6)): etiqueta(V,z,y,i)
    for u,v,n in((1.05,2.0,1),(5.55,.65,2),(10.8,4.6,3),(14.8,1.3,4),(14.8,7.3,5),(.45,1.5,6)): V.no(u,v,n)
    titulo(F,34,250,'Fachada NE · área de luz','vista do vizinho, sem o muro de 3,00 m na frente',1)
    V=fachada(F,66,424,50,'x',-6,1,1,(-1.4,16.4))
    for n,z in EIXOZ: X=V.p(z,0)[0]; F.ln(X,267,X,273,'D',.09,'4 1 .6 1'); F.ci(X,264,3.1,'D',.2,'P'); F.tx(X,265.1,n,3,'D','m',f='ab',livre=True)
    V.cadeia([0,3.0,P2,ySO(-1.5)+.13],-.075,-14,vert=True); V.cota(-.075,0,-.075,ySO(4.14)+.085,-21); V.cadeia([0,2.98,P2+1,5.05,GES,ySO(0)],15.575,11,vert=True); V.cadeia([-.075,5.575,*sorted(bordas9('x',0,('terreo',))),13.075,15.575],0,9); V.cadeia([-.075,5.575,*sorted(bordas9('x',0,('superior',))),13.075,15.575],0,16)
    for i,z,y in(('J8',6.35,1.9),('J8',11.75,1.9),('J7',7.0,4.75),('J13',14.3,4.6)): etiqueta(V,z,y,i)
    for u,v,n in((2.6,4.2,7),(5.95,3.3,8),(10,5.9,9)): V.no(u,v,n)
    titulo(F,34,458,'Fachada SO · viela','vista da viela do condomínio, sem o muro na frente',2)
    notas(F,34,474,180,'Chamadas',['Vidros novos J3 a J6 no lugar do janelão antigo da área de luz.','Caixa do tubo do ar, na área de luz 2, com 0,46 m de altura.','Parede da área técnica, até o telhado.','Churrasqueira.','Chaminé externa, topo a 7,98 m.'],fs=2.5)
    y=479.4
    for i,t in enumerate(['Paredes que fecham o jardim de inverno, com 3,00 m.','Parede da garagem e do mezanino, na divisa com a viela.','Descida pluvial AP3.','Calha aparente da água SO, com queda para o fundo. Sobre o J13, caixa da tela externa.'],6): F.tx(226.4,y,str(i),2.5,'D','m',f='mb'); y=F.par(231,y,t,170,2.5)+1
    notas(F,34,520,370,'Pontos em aberto',[('!','Vidros da parede NE ficam a 1,125 m da divisa. Confirmar o afastamento mínimo para abertura no município.'),('!','Paredes entre vidros recebem as vigas da faixa e a treliça TR1. Conferir a seção de Monolev ou prever pilar embutido.')],fs=2.6); return F
def bordas9(e,p,cam):
    from plantas import bordas
    return {z for z in bordas(cam,e,p,0,9) if 5.6<z<13}
if __name__=='__main__':
    import sys; from plantas import roda; roda([globals()[n]() for n in sys.argv[1:]])
