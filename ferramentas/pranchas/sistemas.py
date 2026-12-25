# F-15 a F-21: água, esgoto, chuva, tubo canadense e elétrica. Pontos em pontos.py, geometria em casa.py.
from base import *
from plantas import eixos, projecao, escada_planta, moldura, C, OX, OY, V_TER, V_TERM, V_SUP, V_SUPM
from cortes import corte
import pontos as PT
def fundo(V,andar,rot=True,mov=False):
    """planta apagada para receber instalações"""
    cam,nv=(('terreo',),1.2) if andar=='t' else (('superior',),P2+1.2)
    from plantas import vidros_planta
    R=V_TER() if andar=='t' else V_SUP()
    V.lote(R['fina']+R['media']+R['forte'],'K',.09)
    if mov:
        R=V_TERM() if andar=='t' else V_SUPM(); V.lote(R['media']+R['forte'],'K',.08)
    paredes_planta(V,cam,nv,cor='M'); vidros_planta(V,cam,nv); escada_planta(V,9 if andar=='s' else 1.2,numeros=False,c='K') if False else None
OC=[]        # ocupação de símbolos (papel) da folha atual
def ocupa(F,x,y,r): 
    if not hasattr(F,'oc'): F.oc=[]
    F.oc.append((x-r,y-r,x+r,y+r))
def rotulo(F,x,y,t,c='T',fs=2.0,r=2.0,f='mm'):
    """escolhe a primeira posição livre em volta do ponto"""
    w=larg(t,fs,f); oc=getattr(F,'oc',[]); bx=[]
    for cs,_,_ in F.txt: xs=[p[0] for p in cs]; ys=[p[1] for p in cs]; bx.append((min(xs),min(ys),max(xs),max(ys)))
    best=None
    for d in(1,1.8,2.8,4,5.5):
        for ax,ay,anc in((1,.35,'s'),(-1,.35,'e'),(0,-1,'m'),(0,1.9,'m'),(1,-.8,'s'),(-1,-.8,'e'),(1,1.6,'s'),(-1,1.6,'e')):
            k=r+.6+(d-1)*1.2; X=x+ax*k; Y=y+(ay*k if ay not in(.35,) else .7); x0=X-(w if anc=='e' else w/2 if anc=='m' else 0); b=(x0-.25,Y-fs*.75,x0+w+.25,Y+fs*.25)
            col=sum(1 for q in bx+oc if b[0]<q[2] and q[0]<b[2] and b[1]<q[3] and q[1]<b[3])
            if best is None or col<best[0]: best=(col,X,Y,anc)
            if col==0: break
        if best[0]==0: break
    F.tx(best[1],best[2],t,fs,c,best[3],f=f,fundo=True)
def simb(F,x,y,s,c):
    r=1.9
    if s=='luz': F.ci(x,y,r,c,.25,'P'); q=r*.7; F.ln(x-q,y-q,x+q,y+q,c,.2); F.ln(x-q,y+q,x+q,y-q,c,.2)
    elif s=='tug': F.ci(x,y,r*.9,c,.25,'P'); F.ln(x-r*.9,y,x+r*.9,y,c,.2)
    elif s=='t220': F.ci(x,y,r,c,.2,c); F.ci(x,y,.7,None,0,'P')
    elif s=='sw': F.re(x-1.6,y-1.6,x+1.6,y+1.6,c,.25,'P'); F.tx(x,y+.75,'S',2.1,c,'m',f='mb',livre=True)
    elif s=='sens': F.po([(x,y-2.1),(x+2.1,y),(x,y+2.1),(x-2.1,y)],c,.25,'P'); F.tx(x,y+.7,'P',1.9,c,'m',f='mb',livre=True)
    elif s=='ip55': F.re(x-1.8,y-1.8,x+1.8,y+1.8,c,.25,'P'); F.ci(x,y,.95,c,.2)
    elif s in('eq','eqh'): F.re(x-2.6,y-1.8,x+2.6,y+1.8,c,.25,'P'); F.ln(x-2.6,y+1.8,x+2.6,y-1.8,c,.15)
    elif s=='qd': F.re(x-2.6,y-1.6,x+2.6,y+1.6,c,.25,c)
    elif s in('af','aq'): F.ci(x,y,r,c,.25,'P' if s=='af' else c); F.tx(x,y+.75,'F' if s=='af' else 'Q',2.1,c if s=='af' else 'P','m',f='mb',livre=True)
    elif s=='esg': F.ci(x,y,r,c,.3,'P'); F.ci(x,y,.6,c,.1,c)
    elif s=='ralo': F.re(x-3,y-.9,x+3,y+.9,c,.25,'P'); [F.ln(x+q,y-.9,x+q,y+.9,c,.12) for q in(-1.5,0,1.5)]
    elif s=='pru': F.ci(x,y,2.2,c,.3,'P'); q=1.5; F.ln(x-q,y-q,x+q,y+q,c,.2); F.ln(x-q,y+q,x+q,y-q,c,.2)
    elif s=='mnf': F.re(x-3,y-1.3,x+3,y+1.3,c,.3,'P'); [F.ln(x+q,y+1.3,x+q,y+2.4,c,.2) for q in(-1.8,0,1.8)]
    elif s=='cx': F.re(x-2.2,y-2.2,x+2.2,y+2.2,c,.35,'P')
    ocupa(F,x,y,2.2)
COR=dict(AF='C',AQ='R',ESG='R',PLU='G')
def instala(F,V,L,andar,cor,ids=None,lab=True,fsl=2.0,idlab=False):
    P=[]
    for q in L:
        if ids and q['id'] not in ids: continue
        c=cor(q) if callable(cor) else cor
        for r in q['rts']:
            if r['f']==andar: F.po([V.p(*p) for p in r['p']],c,.45 if q['cabo']!='PEX-A' else .35,None,'2.4 1' if q['nome'].find('radier')>=0 else None,False)
        for p in q['pts']:
            if p['f']==andar: P.append((q,p,c))
    for q,p,c in P: simb(F,*V.p(p['x'],p['z']),p['s'],c)
    if lab:
        for q,p,c in P: t=(q['id']+' ' if idlab else '')+(p['l'] if not idlab or len(p['l'])<11 else ''); (rotulo(F,*V.p(p['x'],p['z']),t.strip(),c,fsl) if t.strip() else None)
def nomes(V,andar,fs=2.6):
    N=(('GARAGEM',.9,2.0),('ESTAR',5.3,5.9),('COZINHA',2.2,8.2),('VARANDA',1.6,14.9)) if andar=='t' else (('MEZANINO',.6,.55),('VÃO',5.6,5.6),('QUARTO',1.2,8.0),('SUÍTE',2.3,12.4),('SACADA',4.9,14.9))
    for n,x,z in N: V.tx(x,z,n,fs,'M','m',f='a')
def caixa(F,x,y,w,h,t,sub=(),c='L',fill='F',fs=2.6):
    F.re(x,y,x+w,y+h,c,.3,fill); n=1+len(sub); y0=y+h/2-(n-1)*1.75+.9; F.tx(x+w/2,y0,t,fs,'T','m',f='mb'); [F.tx(x+w/2,y0+3.5*(i+1),s,2.2,'E','m') for i,s in enumerate(sub)]
def seta(F,pts,c,w=.4,d=None):
    F.po(pts,c,w,None,d,False); (x0,y0),(x1,y1)=pts[-2:]; L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; F.po([(x1,y1),(x1-ux*2.4-uy*1,y1-uy*2.4+ux*1),(x1-ux*2.4+uy*1,y1-uy*2.4-ux*1)],c,.1,c)
def duas(F,es,oy,ox1,ox2,frente=True):
    V1=Vista(F,ox1,oy,es); V2=Vista(F,ox2,oy,es); fundo(V1,'t'); fundo(V2,'s'); nomes(V1,'t'); nomes(V2,'s')
    if frente: V1.ln(-1.5,-4,8.5,-4,'D',.2); F.tx(V1.p(5.5,-4)[0],V1.p(1,-4)[1]-1.5,'rua do condomínio',2.2,'E','m')
    for x in(-1.66,8.60): V1.re(x-.05,-4 if frente else -.1,x+.05,16,None,0,'K')
    return V1,V2
def f15():
    F=folha('F-15','Água fria e quente','Água potável, quente e não potável','1:75'); V1,V2=duas(F,75,104,58,206); L=[q for q in PT.HID if q['q'] in('AF','AQ')]; cor=lambda q:'G' if q['id']=='H11' else COR[q['q']]
    ci=C.CIS['potavel']; V1.re(ci[0],ci[2],ci[1],ci[3],'C',.35,'B','2 1')
    H16=[q for q in PT.HID if q['id']=='H16']; F.recorta(30,40,200,V1.p(0,16.2)[1]); instala(F,V1,H16,'t','G',lab=False); F.solta(); V1.tx(8.3,14.9,'água de chuva',2,'G','m',rot=-90,dx=-1,fundo=True); instala(F,V1,L,'t',cor); instala(F,V2,L,'s',cor)
    F.tx(58,48,'TÉRREO',3.4,'T',f='a'); F.tx(206,48,'SUPERIOR',3.4,'T',f='a')
    # rede PEX: do manifold aos pontos do superior (traçado de forro, indicativo)
    x=318; y=notas(F,x,48,86,'Como funciona',['Rede do condomínio enche a reserva enterrada de 3.000 L no jardim da frente.','Pressurizador na lavanderia manda água para os manifolds da área técnica.','Um tubo PEX inteiro por ponto, sem emenda embutida.','Bomba de calor aquece o boiler de 400 L. Recirculação só quando alguém pede.','Água de chuva tem rede própria, roxa, sem ligação com a potável.'],fs=2.45)
    y=tabela(F,x,y+5,[('LINHA',44,'s'),('BITOLA',42,'s')],[('Reserva até a técnica','PPR 32'),('Bomba e boiler','PPR 28 isolado'),('Pontos','PEX 20'),('Irrigação','PVC 25'),('Chuva','PVC 32 roxo')],fs=2.4)
    y=notas(F,x,y+8,86,'Pontos em aberto',[('!','Reserva enterrada: câmara visitável, drenagem e distância do esgoto. A NBR 5626 restringe contato com o solo.'),('!','Sem energia não há água. Decidir entre nobreak, gerador ou caixa pequena na técnica.'),('!','Vazão do pressurizador para banho de teto, dois banhos e cozinha juntos.')],fs=2.45)
    # esquema vertical
    y0=352; F.tx(34,y0,'ESQUEMA VERTICAL',3.2,'T',f='a'); F.ln(34,y0+1.3,404,y0+1.3,'L',.2); lv=(('ÁREA TÉCNICA',y0+8,52),('SUPERIOR',y0+64,44),('TÉRREO',y0+112,44),('SOLO',y0+160,26))
    for n,y,h in lv: F.re(34,y,404,y+h,'D',.12,None,'2 1.2'); F.tx(37,y+4.6,n,2.3,'D',f='mb')
    a,b,c_,d=[l[1] for l in lv]
    caixa(F,70,a+12,46,14,'BOMBA DE CALOR',('cerca de 5 kW',)); caixa(F,136,a+12,42,14,'BOILER 400 L'); caixa(F,200,a+8,58,12,'MANIFOLD QUENTE',('uma por ponto',),'R'); caixa(F,200,a+32,58,12,'MANIFOLD FRIA',('uma por ponto',),'C'); caixa(F,290,a+12,46,12,'RECIRCULADORA'); seta(F,[(116,a+19),(136,a+19)],'R'); seta(F,[(178,a+16),(200,a+14)],'R'); seta(F,[(290,a+20),(268,a+28),(178,a+24)],'R',.3,'2 1'); seta(F,[(200,a+38),(157,a+38),(157,a+26)],'C')
    F.tx(346,a+14,'na laje: cerca de 630 kg',2.3,'E'); F.tx(346,a+18,'com boiler cheio (R01)',2.3,'E')
    for i,(n,s) in enumerate((('SUÍTE',('2 lavatórios, ducha, vaso',)),('BANHO DO QUARTO',('lavatório, ducha, vaso',)),('LAVABO NOVO',('lavatório, vaso, só fria',)),('COPA',('cuba e bebedouro',)))): caixa(F,74+i*82,b+18,70,14,n,s,'N' if i==2 else 'L')
    for i,(n,s) in enumerate((('ILHA',('pia, pelo radier',)),('BANCADA NE',('lava-louças, misturador',)),('BANHO DA VARANDA',('lavatório, ducha, vaso',)),('LAVABO',('lavatório, vaso',)),('LAVANDERIA',('máquina, tanque',)))): caixa(F,60+i*68,c_+20,60,14,n,s)
    F.ln(229,a+44,229,b+8,'C',.4); F.ln(109,b+8,355,b+8,'C',.4); [seta(F,[(109+i*82,b+8),(109+i*82,b+18)],'C') for i in range(4)]; F.ln(66,b+8,109,b+8,'C',.4); F.ln(66,b+8,66,c_+10,'C',.4); F.ln(66,c_+10,362,c_+10,'C',.4); [seta(F,[(90+i*68,c_+10),(90+i*68,c_+20)],'C') for i in range(5)]
    F.ln(240,a+20,240,a+26,'R',.4) if False else None;  F.ln(268,a+14,268,b+12,'R',.4) if False else None; F.tx(262,a+16,'quente segue junto, um tubo por ponto',2.2,'R') if False else F.tx(60,c_+4.2,'água quente segue o mesmo caminho, menos nos lavabos',2.2,'R')
    caixa(F,60,d+8,46,12,'REDE + HIDRÔMETRO'); caixa(F,130,d+8,56,12,'RESERVA 3.000 L',('jardim da frente',),'N'); caixa(F,214,d+8,56,12,'PRESSURIZADOR',('lavanderia',)); seta(F,[(106,d+14),(130,d+14)],'C'); seta(F,[(186,d+14),(214,d+14)],'C'); seta(F,[(270,d+14),(392,d+14),(392,a+38),(258,a+38)],'C'); return F
UHC=[('Banho do quarto','TQ1',6+1+2),('Lavabo do mezanino','TQ1',6+1),('Banho da suíte','TQ2',6+2+2),('Copa','TQ2',2),('Lavabo do térreo','CI3',6+1),('Banho da varanda','CI1',6+1+2),('Pia da ilha e lava-louças','CG',3+2),('Lavanderia, máquina e tanque','CI NE',3+3),('Pia da varanda','CG',3)]
def f16():
    F=folha('F-16','Esgoto sanitário','Esgoto, ventilação e caixas','1:75'); V1,V2=duas(F,75,104,58,206); L=[q for q in PT.HID if q['q']=='ESG']; instala(F,V1,L,'t','R'); instala(F,V2,L,'s','R'); F.tx(58,48,'TÉRREO',3.4,'T',f='a'); F.tx(206,48,'SUPERIOR',3.4,'T',f='a')
    for t in(C.T_NE,C.T_EN): F.po([V1.p(p[0],min(p[2],16)) for p in t],'N',.2,None,'1.6 1',False)
    V1.tx(6.05,7.8,'tubo do ar, por baixo',2,'N','m',rot=-90,fundo=True)
    tot=sum(u for _,_,u in UHC); x=318
    y=tabela(F,x,46,[('APARELHOS',50,'s'),('VAI A',18,'s'),('UHC',18,'e')],[(a,b,str(u)) for a,b,u in UHC]+[('Total da casa','',str(tot))],fs=2.4,tit='Unidades de descarga')
    y=tabela(F,x,y+8,[('TRECHO',50,'s'),('LIMITE',36,'e')],[('TQ1 com '+str(sum(u for _,b,u in UHC if b=='TQ1'))+' UHC, Ø100','240 UHC'),('TQ2 com '+str(sum(u for _,b,u in UHC if b=='TQ2'))+' UHC, Ø100','240 UHC'),(f'Coletor com {tot} UHC, Ø100','180 UHC a 1%')],fs=2.4,tit='Folga dos tubos')
    y=notas(F,x,y+9,86,'Notas',['Vaso Ø100, pia e máquina Ø50, lavatório e ralo Ø40.','Queda mínima: Ø100 com 1%, Ø50 e Ø40 com 2%.','Ventilação Ø75 sobe 0,30 m acima do telhado, com tela.','Ilha: sifão com ventilação própria.','Caixa de gordura recebe só as pias e o lava-louças.'],fs=2.45)
    y0=352; F.tx(34,y0,'ESQUEMA VERTICAL',3.2,'T',f='a'); F.ln(34,y0+1.3,404,y0+1.3,'L',.2)
    a,b,c_=y0+8,y0+44,y0+84
    for n,y,h in(('COBERTURA',a,18),('SUPERIOR',b-14,46),('TÉRREO',c_-4,42),('ENTERRADO',c_+44,34)): F.re(34,y,404,y+h,'D',.12,None,'2 1.2'); F.tx(37,y+4.6,n,2.3,'D',f='mb')
    for q,n in((120,'TQ1'),(300,'TQ2')):
        F.ln(q,a+3,q,b-6,'R',.35,'2 1'); F.ln(q,b-6,q,c_+56,'R',.7); F.tx(q+2,a+8,'ventilação Ø75',2.2,'R'); F.tx(q+2,c_+8,n+' Ø100',2.5,'R',f='mb')
    caixa(F,52,b,56,14,'BANHO DO QUARTO',('9 UHC',)); caixa(F,140,b,60,14,'LAVABO NOVO',('7 UHC · teto da garagem',),'N'); caixa(F,222,b,56,14,'BANHO DA SUÍTE',('10 UHC',)); caixa(F,324,b,50,14,'COPA',('2 UHC',)); F.ln(108,b+7,120,b+7,'R',.5); F.ln(140,b+7,120,b+7,'N',.5); F.ln(278,b+7,300,b+7,'R',.5); F.ln(324,b+7,300,b+7,'R',.5)
    yc=c_+60; F.ln(76,yc,396,yc,'R',.8); 
    for q,n in((90,'CI3'),(168,'CI2'),(236,'CI1'),(330,'CI NE')): F.re(q-7,yc-4,q+7,yc+6,'R',.35,'P'); F.tx(q,yc+1.8,n,2.5,'R','m',f='mb')
    seta(F,[(76,yc),(56,yc)],'R',.8); F.tx(38,yc+7,'CI final e rede do condomínio',2.2,'E')
    caixa(F,56,c_+12,44,14,'LAVABO',('7 UHC',)); F.ln(90,c_+26,90,yc-4,'R',.5); caixa(F,140,c_+12,60,14,'CAIXA DE GORDURA',('ilha, lava-louças, varanda',)); F.ln(168,c_+26,168,yc-4,'R',.5); caixa(F,212,c_+12,54,14,'BANHO DA VARANDA',('9 UHC',)); F.ln(236,c_+26,236,yc-4,'R',.5); caixa(F,322,c_+12,54,14,'LAVANDERIA',('6 UHC',)); F.ln(340,c_+26,340,yc-4,'R',.5)
    F.tx(120,yc-6,'junta com 45°',2.1,'E','m') if False else None
    notas(F,34,522,370,'Pontos em aberto',[('!','Traçado, cotas de fundo das caixas e ligação com o condomínio dependem do ponto e da profundidade da rede da rua.'),('!','TQ1 desce no canto da garagem e entra no coletor por baixo do piso. Prever inspeção ou desviar.'),('!','Esgoto do lavabo novo corre cerca de 1,6 m no teto da garagem: precisa de sanca de uns 0,20 m.'),('!','Coletor da varanda cruza os dois tubos do ar perto de z = 13,6. O ar passa mais fundo, ver F-18.'),('!','Lavabos sem janela ou com porta fechada: exaustor com saída para fora.')],fs=2.5); return F
A_SO,A_GAR,A_NE=4.59*10.3,5.34*5.9,3.72*16.2+.90*4.43
def f17():
    F=folha('F-17','Água de chuva','Calhas, descidas e cisterna','1:75'); V=Vista(F,66,104,75); fundo(V,'t')
    for x in(-1.66,8.60): V.re(x-.05,-4,x+.05,26,None,0,'K')
    V.re(-1.7,26,8.65,26.1,None,0,'K'); 
    for a,b,c_,d,q in((-1.20,4.0,-.35,5.55,'S'),(-.45,4.0,5.55,15.85,'B'),(4.0,7.72,-.35,15.85,'Q'),(7.72,8.62,8.92,13.35,'Q')): V.re(a,c_,b,d,'D',.12,q,None,.45)
    V.tx(1.4,1.6,f'{f2(A_GAR,1)} m²',2.8,'T','m',f='mb'); V.tx(1.6,9.0,f'{f2(A_SO,1)} m²',2.8,'T','m',f='mb'); V.tx(5.9,9.0,f'{f2(A_NE,1)} m²',2.8,'T','m',f='mb')
    for x0,z0,x1,z1 in((-.52,5.6,-.52,15.8),(7.80,-.3,7.80,8.9),(7.80,13.4,7.80,15.8),(8.68-.08,8.95,8.60,13.3),(-1.31,0,-1.31,5.4)): V.ln(x0,z0,x1,z1,'C',.8)
    ap=dict(AP1=(-.17,15.64),AP2=(7.47,15.64),AP3=(-1.31,5.66)); FF=(3.3,24.9)
    R=[[ap['AP3'],(-1.31,16.1),(-1.15,24.9),FF],[ap['AP1'],(-1.30,16.1)],[ap['AP2'],(7.95,16.1),(7.95,25.7),(3.3,25.7),FF]]
    for r in R: F.po([V.p(*p) for p in r],'G',.6,None,None,False)
    for t in C.CIRC_AR: F.po([V.p(*q) for q in t],'N',.2,None,'1.6 1',False)
    V.tx(3.3,20.2,'tubo canadense',2.2,'N','m',fundo=True)
    ci=C.CIS['chuva']; V.re(ci[0],ci[2],ci[1],ci[3],'C',.4,'B','2 1'); V.tx(5.15,24.4,'CISTERNA',2.4,'C','m',f='mb'); V.tx(5.15,24.4,'5.000 L',2.2,'C','m',dy=3.2)
    for n,p in ap.items(): simb(F,*V.p(*p),'pru','G'); rotulo(F,*V.p(*p),n+' Ø100','G',2.3)
    V.re(FF[0]-.25,FF[1]-.25,FF[0]+.25,FF[1]+.25,'G',.35,'P'); V.tx(FF[0],FF[1],'filtro',2,'G','m',dy=-5,fundo=True); H16=[q for q in PT.HID if q['id']=='H16'][0]; V.re(6.5,23.65,7.0,24.15,'G',.35,'P'); V.tx(6.75,23.65,'bomba',2,'G','m',dy=-1.2); F.po([V.p(*p) for p in H16['rts'][0]['p']],'G',.35,None,'2.4 1',False); V.tx(8.3,17.5,'água de chuva',2,'G','m',rot=-90,dx=-1.2,fundo=True)
    nomes(V,'t') if False else None; V.tx(1,-3.2,'frente',2.4,'E','m'); 
    I=172; x=212; y=tabela(F,x,46,[('ÁGUA',62,'s'),('ÁREA m²',26,'e'),('VAZÃO L/min',34,'e'),('DESCIDA',30,'e')],[('SO sobre a garagem, calha embutida',f2(A_GAR,1),f2(A_GAR*I/60,0),'AP3 Ø100'),('SO, resto',f2(A_SO,1),f2(A_SO*I/60,0),'AP1 Ø100'),('NE, com a lavanderia',f2(A_NE,1),f2(A_NE*I/60,0),'AP2 Ø100'),('Soma',f2(A_GAR+A_SO+A_NE,1),f2((A_GAR+A_SO+A_NE)*I/60,0),'')],tit='Vazão com 172 mm/h')
    y=F.par(x,y+4.6,'172 mm/h é a chuva de São Paulo para 5 anos usada na Revisão 01. Para a calha embutida, usar 25 anos.',152,2.4,'E')
    tt=A_GAR+A_SO+A_NE; y=tabela(F,x,y+6,[('CISTERNA E DESCARTE',96,'s'),('VALOR',56,'e')],[('Primeira chuva descartada, 2 mm',f'{f2(tt*2,0)} L'),('Cisterna enterrada','5.000 L'),('Tampa e caixa na planta',f'{f2(ci[1]-ci[0])} × {f2(ci[3]-ci[2])} m'),('Fundo da cisterna',f'{f2(-ci[4])} m abaixo do piso'),('Captação possível no ano, 1.470 mm e 76%',f'≈ {f2(tt*1.47*.765,0)} m³')])
    y=notas(F,x,y+9,152,'Funcionamento',['Calhas 150 × 100 com queda de 0,5% para o fundo e grelha contra folhas.','Filtro de malha 1 mm e descarte da primeira chuva antes da cisterna.','Extravasor com sifão e tela, ligado à drenagem do lote.','Bomba manda água para a parede verde, os jardins e a lavagem. Tubo roxo e placa em cada ponto.','Rede de chuva nunca se liga à potável.'])
    # detalhe da calha
    e=5; vx,vy=x+20,y+50; k=1000/e/1000; P=lambda a,b:(vx+a*k,vy-b*k)
    F.po([P(0,100),P(0,0),P(150,0),P(150,100)],'L',.6,None,None,False); F.re(*P(0,60),*P(150,0),None,0,'B'); F.po([P(0,100),P(0,0),P(150,0),P(150,100)],'L',.6,None,None,False); F.po([P(150,140),P(420,160),P(420,215),P(140,195)],'L',.3,'F'); F.po([P(150,100),P(150,140),P(-0,140)],'D',.2,None,'1 .6',False) if False else None
    F.ln(*P(0,-14),*P(150,-14),'D',.13); F.tx(P(75,0)[0],P(0,-14)[1]+3,'150 mm',2.3,'D','m'); F.ln(*P(-14,0),*P(-14,100),'D',.13); F.tx(P(-14,0)[0]-1,P(0,50)[1],'100 mm',2.3,'D','m',rot=-90); F.tx(P(300,120)[0],P(0,120)[1],'telha branca',2.3,'E','m'); F.tx(P(75,0)[0],P(0,25)[1],'calha',2.3,'C','m')
    F.tx(x+112,vy-30,'CALHA APARENTE',2.9,'T','s',f='a') if False else titulo(F,x+0,vy+14,'Calha aparente','chapa galvanizada 0,65 mm ou alumínio, suporte a cada 0,80 m · 1:5',1)
    y=notas(F,x,vy+32,152,'Pontos em aberto',[('!','Calha embutida transborda para dentro se entupir: extravasor obrigatório e cálculo com folga.'),('!','Cisterna a 0,60 m do muro do fundo e 0,40 m do último ramal do tubo do ar: ver escavação conjunta.'),('!','Destino do extravasor: galeria do condomínio, vala ou infiltração no lote.'),('!','Lençol freático alto faz a cisterna vazia flutuar. Depende da sondagem.')])
    escala_grafica(F,212,536,75,5); return F
def f18():
    F=folha('F-18','Tubo canadense','Ar fresco enterrado, planta e perfil','1:50 e 1:75'); V=Vista(F,88,52-15.2*20,50); T_=C.TB
    F.recorta(50,40,268,284); fundo(V,'t'); F.solta()
    for x in(-1.66,8.60): V.re(x-.06,15.0,x+.06,26,None,0,'K')
    V.re(-1.72,26,8.66,26.1,None,0,'K'); V.re(-.35,15.68,8.5,26,None,0,'Q',None,.5)
    for i,c in enumerate(C.CIRC_AR): F.po([V.p(*q) for q in c],'N',3.6,None,None,False,.25); F.po([V.p(*q) for q in c],'N',.35,None,None,False); V.tx(3.3,c[2][1],f'circuito {i+1}: {f2(C.L_AR[i],1)} m',2.5,'N','m',dy=.8,f='mm',fundo=True)
    for P in([(2.2,24.0),(2.2,23.6),(-.6,23.6),(-.6,16.6)],[(p[0],p[2]) for p in C.TRON[0]]): F.po([V.p(*q) for q in P],'N',5.2,None,None,False,.3); F.po([V.p(*q) for q in P],'N',.4,None,None,False)
    for t in(C.T_NE,C.T_EN): Q=[V.p(p[0],p[2]) for p in t if p[2]>14.9]+[V.p(t[1][0] if t is C.T_NE else t[2][0],15.2)]; F.po(Q,'N',3.6,None,None,False,.25); F.po(Q,'N',.35,None,None,False)
    V.re(1.85,23.65,2.55,24.35,'N',.4,'P'); V.ci(7.5,23.6,.30,'N',.4,'P'); ci=C.CIS['chuva']; V.re(ci[0],ci[2],ci[1],ci[3],'C',.35,'B','2 1'); V.tx(5.15,24.45,'cisterna',2.3,'C','m')
    for u,v,n in((2.2,24.0,1),(-.6,20.2,2),(7.5,20.2,3),(7.5,23.6,4),(5.45,15.5,5),(5.85,15.5,6)): V.no(u,v,n,'N')
    V.cadeia([15.575,16.6,17.4,18.2,19.0,19.8,20.6,21.4,22.2,23.0,23.6,26.0],-1.72,-8,vert=True); V.cadeia([15.575,26.0],-1.72,-15,vert=True); V.cadeia([-1.5,-.6,-.2,7.1,7.5,8.5],26.1,7); V.cadeia([-1.5,8.5],26.1,14); V.cadeia([15.575,23.4,25.4,26.0],8.66,8,vert=True)
    titulo(F,34,302,'Planta do gramado','eixo dos tubos · 1:50',1); norte(F,280,52,7)
    x=296; y=tabela(F,x,46,[('MEDIDA',66,'s'),('VALOR',42,'e')],[('Circuitos em paralelo','3'),('Tubo dos circuitos',f'Ø{f2(T_["D"]*1000,0)} mm'),('Comprimento por circuito',f'{f2(C.L_AR[0],1)} m'),('Comprimento dos três',f'{f2(sum(C.L_AR),1)} m'),('Distribuição e coleta','Ø300 mm'),('Passo entre tubos',f'{f2(T_["p"])} m'),('Fundo, da entrada à coleta',f'{f2(-T_["yf"])} a {f2(-T_["yc"])} m'),('Área do gramado usada',f'{f2(8.1*6.4,0)} m²')],tit='Medidas do modelo')
    q=600; v=q/3/3600/(math.pi*.01); vt=q/2/3600/(math.pi*.01); y=tabela(F,x,y+8,[('CONTA DE REFERÊNCIA',66,'s'),('VALOR',42,'e')],[('Vazão total proposta','600 m³/h'),('Velocidade nos circuitos',f'{f2(v,1)} m/s'),('Tempo dentro do tubo',f'{f2(C.L_AR[0]/v,0)} s'),('Velocidade nos dois troncos',f'{f2(vt,1)} m/s'),('Frescor estimado, solo a 23 °C','≈ 1 kW')],tit='Vazão e velocidade')
    y=F.par(x,y+4.6,'O tubo renova o ar e tira o pico do calor. Não substitui o ar-condicionado. A temperatura do solo a 1,7 m ainda não foi medida.',108,2.35,'A')
    y=notas(F,x,y+7,108,'Peças',['Captação com tela, filtro e ventilador, à sombra. Boca a 0,35 a 1,35 m do chão.','Distribuição Ø300, queda contínua para o dreno.','Coleta Ø300.','Poço de dreno do condensado, com tampa e bomba pequena se não houver saída.','Tronco Ø200 até o banco da entrada.','Tronco Ø200 até a parede NE, depois da área de luz.'])
    # perfil 1:75
    V=Vista(F,50,372,75,1,-1); V.ln(1.4,-.04,25.4,-.04,'L',.4); V.re(-.075+1.5,-.16,15.6,0,'L',.2,'F'); V.hre(1.425,-.16,15.6,0,'L',45,1.4,.08); F.tx(*V.p(1.4,.3),'',2)
    for t,c in((C.T_EN,'N'),(C.T_NE,'N')): F.po([V.p(p[2],p[1]) for p in t],c,2.4,None,None,False,.3); F.po([V.p(p[2],p[1]) for p in t],c,.35,None,None if t is C.T_NE else '2 1',False)
    F.po([V.p(16.05,-1.65),V.p(16.6,C.TB['yc']),V.p(23.6,C.TB['yc'])],'N',.5,None,None,False); 
    for i in range(9): V.ci(16.6+i*.8,C.TB['yf']+(C.TB['yc']-C.TB['yf'])*((i%3)*2+.5)/5,.10,'N',.35,'P')
    V.re(23.65,-1.6,24.35,.35,'N',.25,'P') if False else V.ln(24.0,.30,24.0,-1.6,'N',1.2); V.re(23.65,-.05,24.35,1.4,'N',.35,'P'); V.re(23.35,-2.3,23.55+.35,-.03,'N',.25,None,'1.5 1'); V.re(C.TB['bc'][2],0,C.TB['bc'][3],.45,'L',.3,'S'); V.re(5.08,-.03,5.72,.46,'L',.3,'S')
    V.ln(1.425,-.0,1.425,2.4,'D',.15,'2 1'); V.tx(2.7,.9,'banco da entrada',2.3,'N','m'); V.tx(5.9,.9,'saída na parede NE',2.3,'N','m'); V.tx(24.0,1.4,'captação',2.3,'N','m',dy=-1.5); V.tx(23.0,-2.3,'dreno',2.3,'N','e',dy=0); V.tx(9.5,.35,'casa',2.6,'E','m',f='a'); V.tx(14.3,.35,'varanda',2.6,'E','m',f='a'); V.tx(20.2,.35,'gramado',2.6,'G','m',f='a')
    V.ci(10.65,-.45,.05,'R',.3,'P'); V.tx(10.65,-.45,'esgoto da ilha',2.1,'R','s',dx=1.6,dy=.7); V.ci(13.6,-.50,.05,'R',.3,'P'); V.tx(13.6,-.50,'coletor',2.1,'R','s',dx=1.6,dy=.7)
    ln_=lambda t,z:next(a[1]+(b[1]-a[1])*(z-a[2])/(b[2]-a[2]) for a,b in zip(t,t[1:]) if abs(a[2]-b[2])>1e-6 and min(a[2],b[2])<=z<=max(a[2],b[2]))
    for z in(8.0,15.0): V.cota(z,0,z,ln_(C.T_EN,z),0)
    V.cota(21.05,-.04,21.05,C.TB['yc'],0); V.cadeia([1.425,5.4,10.65,13.6,15.6,23.6],-1.9,10)
    titulo(F,34,440,'Perfil da frente ao fundo','tubos sob o radier, com queda para o dreno · 1:75',2)
    cz1=-ln_(C.T_EN,10.65)-.45; cz2=-ln_(C.T_EN,13.6)-.50
    vv=(sum(C.L_AR)+7+7.6+2.8+.4+21)*.60*1.90
    notas(F,34,462,176,'Instalação',['PVC ou PEAD liso por dentro, junta estanque. Nada de tubo corrugado, que segura água.',f'Queda de {f2((C.TB["yf"]-C.TB["yc"])/C.L_AR[0]*100,1)}% em cada circuito e de {f2((C.T_EN[2][1]-C.T_EN[1][1])/(C.T_EN[1][2]-C.T_EN[2][2])*100,1)}% nos troncos, sempre para o dreno. Folga até o esgoto: {f2(cz1)} m na ilha e {f2(cz2)} m na varanda.','Tela contra inseto e roedor na entrada e nas saídas. Filtro trocado sem ferramenta.',f'Escavar por vala de 0,60 m dá cerca de {f2(round(vv,-1),0)} m³ de terra. Cava única sai parecido e facilita o trabalho.','Limpeza: tampa em cada ponta de circuito e lavagem anual.'],fs=2.5)
    notas(F,228,462,176,'Pontos em aberto',[('!','Sondagem e nível de água: com lençol acima de 2,00 m o sistema muda.'),('!','Escoramento da cava junto ao muro, à varanda e à cisterna.'),('!','Reaterro e reforço do radier sobre os troncos.'),('!','Radônio, mofo e qualidade do ar: definir filtro, inclinação e inspeção.'),('!','Som do ventilador, vazão por saída e perda de carga. Prever desvio para a noite, quando o ar de fora é mais fresco que o solo.'),('!','Saída NE passa por uma caixa externa na área de luz 2 e fura a parede.')],fs=2.5); return F
SIMB=[('luz','ponto de luz'),('sw','interruptor'),('sens','sensor'),('tug','tomada 127 V'),('t220','tomada 220 V'),('ip55','tomada IP55'),('eq','equipamento'),('qd','quadro')]
def eletrica(cod,andar,tit,cont,notas_,ab):
    F=folha(cod,tit,cont,'1:50'); V=Vista(F,OX,OY,50); fundo(V,andar,mov=True); nomes(V,andar,3)
    if andar=='t': V.re(3.5,-1.06,8.5,-.94,None,0,'K')
    xq,zq=PT.QDC; X,Y=V.p(xq,zq); simb(F,X,Y,'qd','A'); 
    if andar=='t': rotulo(F,X,Y,'QDC','A',2.8,3,'mb')
    cor=lambda q:'N' if q['novo'] else 'A' if q['q']=='QDC' else 'R'; fora=[]
    L=[]
    for q in PT.ELE:
        p2=[p for p in q['pts'] if p['z']<=17 and p['f']==andar]; fora+=[(q,p) for p in q['pts'] if p['z']>17 and p['f']==andar]; L.append(dict(q,pts=p2))
    instala(F,V,L,andar,cor,idlab=True,fsl=2.1)
    if andar=='t': F.tx(V.p(-.2,16.3)[0],V.p(0,16.3)[1],'No quintal: '+', '.join(f"{q['id']} {p['l']} (x {f2(p['x'],1)}; z {f2(p['z'],1)})" for q,p in fora),2.2,'N')
    if andar=='t' : 
        for q in PT.ELE:
            for r in q['rts']: pass
    zt,zb=(-1.06,15.575) if andar=='t' else (-.075,15.575); V.cadeia([-.075,5.5,9.0,13.0,zb],-1.575,-8,vert=True); V.cadeia([-1.5,0,3.5,7.3,8.44],zt,-10); u0=V.p(-1.575,0)[0]; eixos(V,V.p(0,zt)[1]-20,u0-18,xe=V.p(0,zt)[1]-12,ze=u0-10)
    x=296; F.tx(x,46,'SÍMBOLOS',3.2,'T',f='a'); F.ln(x,47.3,x+108,47.3,'L',.2); y=54
    for i,(s,t) in enumerate(SIMB): X=x+4+(i%2)*54; simb(F,X,y+(i//2)*6.4,s,'A'); F.tx(X+5,y+(i//2)*6.4+.8,t,2.5)
    y+=4*6.4+2
    for c,t in(('A','circuito do QDC'),('R','circuito do QDCA, na técnica'),('N','novo ou mudado na Revisão 02')): F.re(x,y-1.6,x+7,y,None,0,c); F.tx(x+10,y,t,2.5); y+=4.6
    ids=[q for q in PT.ELE if any(p['f']==andar for p in q['pts'])]; y=tabela(F,x,y+6,[('CIRC.',13,'s'),('NESTE PAVIMENTO',95,'s')],[(q['id'],q['nome']) for q in ids],fs=2.4,h=4.4,cor=lambda i,l:'N' if ids[i]['novo'] else None)
    y=notas(F,x,y+9,108,'Notas',notas_,fs=2.5); notas(F,34,446,250,'Pontos em aberto',[('!',t) for t in ab],fs=2.6); escala_grafica(F,34,536,50,5); return F
def f19(): return eletrica('F-19','t','Elétrica do térreo','Pontos do térreo',['QDC na lavanderia, atrás da parede NE.','Ilha: um eletroduto de 25 mm e um de 32 mm dentro do radier.','Interruptores a 1,10 m, tomadas a 0,30 m, bancada a 1,15 m.','Fita de LED ou balizador nos degraus, ligada ao sensor do pé da escada.'],['Posição de cada ponto é proposta. Cotar tomada por tomada no projeto executivo.','Cálculo de demanda, padrão de entrada e cabo do poste até o QDC ainda não existem.','C13, do cooktop, tem 40 A e fio direto: confirmar com o fabricante o disjuntor e se leva DR.','Aterramento e proteção contra raios (DPS) a projetar.'])
def f20(): return eletrica('F-20','s','Elétrica do superior','Pontos do superior',['QDCA na área técnica, alimentado pelo C18.','Lavabo novo: luz, tomada e exaustor no C02 e no C09.','Faixa nova: duas luzes no forro e tomadas C08.','Motores das telas e básculas têm circuito próprio, C24.'],['Exaustor do lavabo do mezanino: definir saída, pela parede ou pelo telhado.','Evaporadora da suíte: recalcular para cerca de 32 m² com muito vidro.','Ar da bomba de calor: ela sopra frio. Aproveitar esse ar na casa só se o fabricante permitir duto.','Tomada de piso na faixa: decidir antes da laje.'])
def f21():
    F=folha('F-21','Quadro de circuitos','QDC e QDCA','sem escala'); L=[]
    for q in PT.ELE: L.append((q['id'],q['q'],q['nome'],q['v'] or '-',q['disj'] or '-',q['cabo'] or '-','sim' if q['dr'] else 'não',q['novo'] or ''))
    y=tabela(F,34,46,[('CIRC.',16,'s'),('QUADRO',20,'s'),('O QUE ALIMENTA',128,'s'),('TENSÃO',26,'s'),('DISJUNTOR',27,'s'),('CABO',24,'s'),('DR 30 mA',22,'s'),('MUDANÇA NA REVISÃO 02',107,'s')],L,fs=3.1,h=8.6,cor=lambda i,l:'N' if l[7] else None)
    n=sum(1 for q in PT.ELE if q['disj']); d=sum(1 for q in PT.ELE if q['dr'])
    F.tx(34,y+6,f'{n} circuitos com disjuntor, {d} com DR, 2 reservas. Bitolas herdadas da Revisão 01 ou propostas agora. O dimensionamento é do profissional.',2.6,'E')
    y+=18; a=notas(F,34,y,178,'O que mudou',['Geladeira, gavetas, forno e pressurizador ganharam DR, por ficarem em cozinha e lavanderia.','Tomadas da copa saíram do C08 e viraram o C20, com DR.','Novos: exaustor da ilha (C21), bomba da chuva (C22), ventilador do tubo (C23) e motores das telas (C24).','Condensadora do A3 foi para o alto da área técnica, fora do poço de luz.','Lavabo do mezanino e faixa entraram no C02, C08 e C09.'],fs=2.7)
    notas(F,226,y,178,'Pontos em aberto',[('!','Demanda total, entrada de energia, queda de tensão e agrupamento de cabos: calcular.'),('!','Divisão dos DR em grupos, para uma falha não desligar a geladeira junto com o banho.'),('!','DR tipo certo para motores e inversores (bomba de calor, pressurizador, exaustor).'),('!','A5 e A3 ficam ao tempo na área técnica: grau de proteção e DR a confirmar.'),('!','DPS, aterramento e proteção contra raios.'),('!','C19 guarda espaço para energia solar. Prever eletroduto até o telhado.')],fs=2.7); return F
if __name__=='__main__':
    import sys; from plantas import roda; roda([globals()[n]() for n in sys.argv[1:]])
