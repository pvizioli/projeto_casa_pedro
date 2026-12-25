# Pontos elétricos e hidráulicos em metros do modelo (x SO->NE, z frente->fundo). Fonte única das pranchas F-15 a F-21 e da página circuitos.html.
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','render'))
import casa as C
PD=C.PEND; IL=C.IL; cxc=sum(IL['coc'])/2; czc=10.65; cub=IL['cuba']; cxp=(cub[0]+cub[1])/2
T,S='t','s'
def c(id,q,nome,disj,cabo,dr,v,pts,rts=(),novo=''): return dict(id=id,q=q,nome=nome,disj=disj,cabo=cabo,dr=dr,v=v,pts=[dict(f=p[0],x=p[1],z=p[2],s=p[3],l=p[4] if len(p)>4 else '') for p in pts],rts=[dict(f=r[0],p=list(r[1])) for r in rts],novo=novo)
QDC=(7.62,9.32); QDCA=(7.62,9.32)
ELE=[
 c('C01','QDC','Iluminação térreo','10A','1,5mm²',False,'127V',[(T,1.0,2.9,'luz','garagem'),*[(T,x,z,'luz','pendente') for x,z,_ in PD],(T,5.6,2.75,'luz','sob a faixa'),(T,4.6,1.5,'luz'),(T,2.3,8.7,'luz'),(T,5.4,8.7,'luz','jantar'),(T,3.74,10.65,'luz','linear da ilha'),(T,.75,6.3,'luz','lavabo'),(T,.75,11.1,'luz','banheiro'),(T,2.5,6.4,'luz','flex'),(T,7.95,10.0,'luz','lavand.'),(T,3.68,.80,'sw','entrada'),(T,2.05,5.75,'sw'),(T,1.62,5.72,'sw'),(T,6.05,3.0,'sens','pé da escada')],novo='pontos refeitos sob a faixa'),
 c('C02','QDC','Iluminação superior','10A','1,5mm²',False,'127V',[(S,-.6,1.0,'luz','mezanino'),(S,1.6,1.0,'luz'),(S,4.9,2.75,'luz','faixa'),(S,6.4,2.75,'luz'),(S,.8,2.75,'luz','lavabo'),(S,1.25,6.6,'luz','quarto'),(S,3.05,5.0,'luz','corredor'),(S,3.05,7.6,'luz'),(S,1.2,11.6,'luz','suíte'),(S,3.4,11.6,'luz'),(S,5.2,11.2,'luz','closet'),(S,6.6,10.6,'luz','banho'),(S,-.75,3.9,'luz','banho'),(S,3.65,14.25,'luz','sacada'),(S,4.7,8.4,'luz','copa'),(S,3.9,1.12,'sw','topo da escada'),(S,1.66,1.95,'sw'),(S,2.62,3.75,'sw'),(S,3.5,9.65,'sw'),(S,3.05,6.3,'sens','corredor')],novo='faixa e lavabo do mezanino'),
 c('C03','QDC','Iluminação externa (relés da automação)','10A','1,5mm²',True,'127V',[(T,5.6,-.62,'luz','cobogó'),(T,-.85,9.2,'luz','corredor'),(T,4.4,18.0,'luz','quintal'),(T,1.0,-.6,'luz','frente'),(T,7.65,2.6,'luz','jardim')]),
 c('C04','QDC','Tomadas da sala e do estar','20A','2,5mm²',False,'127V',[(T,7.1,6.6,'tug'),(T,3.7,5.2,'tug'),(T,3.7,3.9,'tug'),(T,7.1,3.45,'tug')]),
 c('C05','QDC','Cozinha 1, bancada NE','20A','2,5mm²',True,'127V',[(T,7.1,9.15,'tug','misturador'),(T,7.1,9.75,'tug'),(T,7.1,10.3,'tug')]),
 c('C06','QDC','Cozinha 2, ilha (pelo radier, eletroduto 25 mm)','20A','2,5mm²',True,'127V',[(T,4.80,11.1,'tug','ilha')],[(T,(QDC,(5.7,10.15),(4.80,10.65)))],novo='ponto acompanha a ilha nova'),
 c('C07','QDC','Lavanderia','20A','2,5mm²',True,'127V',[(T,7.62,11.55,'tug')]),
 c('C08','QDC','Quarto, suíte e mezanino','20A','2,5mm²',False,'127V',[(S,.2,8.6,'tug'),(S,2.3,5.9,'tug'),(S,.2,11.6,'tug'),(S,4.3,12.7,'tug'),(S,-1.3,.5,'tug','mesa'),(S,3.4,.5,'tug'),(S,7.1,2.9,'tug','faixa'),(S,3.75,3.35,'tug','piso'),(S,1.2,15.3,'tug','sacada')],novo='tomadas da faixa'),
 c('C09','QDC','Banheiros e externas IP55','20A','2,5mm²',True,'127V',[(T,.2,12.5,'tug','banho'),(T,.2,6.0,'tug','lavabo'),(T,-1.3,.6,'ip55','garagem'),(T,-.2,15.0,'ip55','quintal'),(S,-1.3,4.45,'tug','banho'),(S,7.1,12.8,'tug','banho'),(S,1.45,3.0,'tug','lavabo')],novo='lavabo do mezanino'),
 c('C10','QDC','Geladeira, dedicado','16A','2,5mm²',True,'127V',[(T,7.0,12.45,'tug','geladeira')],novo='DR'),
 c('C11','QDC','Gavetas resfriadas da despensa, dedicado','16A','2,5mm²',True,'127V',[(T,.3,9.2,'tug','despensa')],novo='DR'),
 c('C12','QDC','Forno elétrico, dedicado','25A','6,0mm²',True,'220V',[(T,7.1,8.5,'t220','forno')],novo='DR'),
 c('C13','QDC','Invisacook, dedicado (radier, eletroduto 32 mm)','40A','10mm²',False,'220V',[(T,cxc,czc,'t220','cooktop')],[(T,(QDC,(5.6,9.8),(cxc,10.65)))],novo='ponto anda 0,22 m'),
 c('C14','QDC','Lava e seca, dedicado','25A','4,0mm²',True,'220V',[(T,8.25,11.9,'t220','lava e seca')]),
 c('C15','QDC','Pressurizador e recirculadora','16A','2,5mm²',True,'127V',[(T,8.2,9.6,'eq','pressurizador'),(S,7.62,11.5,'eq','recirc.')],novo='DR'),
 c('C16','QDC','Rack de automação e rede, com nobreak','16A','2,5mm²',False,'127V',[(S,7.62,10.3,'tug','rack')]),
 c('C17','QDC','Varanda gourmet','20A','4,0mm²',True,'127/220V',[(T,3.65,14.4,'luz'),(T,1.75,13.25,'ip55'),(T,5.65,13.35,'ip55'),(T,6.8,13.4,'t220','equip.')]),
 c('C18','QDC','Alimentador do QDCA','40A bif.','10mm²',False,'220V',[(S,QDCA[0],9.32,'qd','QDCA')]),
 c('C19','QDC','Reserva para inversor solar','','',False,'',[]),
 c('C20','QDC','Tomadas da copa','20A','2,5mm²',True,'127V',[(S,5.6,8.1,'tug','bebedouro'),(S,5.6,9.15,'tug','frigobar')],novo='circuito novo, sai do C08'),
 c('C21','QDC','Motor da exaustão da ilha','16A','2,5mm²',True,'127V',[(S,8.05,11.0,'eq','exaustor')],novo='circuito novo'),
 c('C22','QDC','Bomba da água de chuva','16A','2,5mm²',True,'127V',[(T,6.75,23.9,'eq','bomba')],novo='circuito novo'),
 c('C23','QDC','Ventilador do tubo canadense e sensores','10A','2,5mm²',True,'127V',[(T,2.2,23.5,'eq','ventilador'),(T,3.75,2.75,'sens','ar'),(T,7.12,4.75,'sens','ar')],novo='circuito novo'),
 c('C24','QDC','Telas externas e básculas dos vidros','10A','1,5mm²',True,'127V',[(S,3.7,.25,'eq','tela J1'),(S,.25,13.3,'eq','tela suíte'),(S,.4,.25,'eq','básculas J2')],novo='circuito novo'),
 c('A1','QDCA','Bomba de calor','32A','6,0mm²',False,'220V',[(S,7.9,12.1,'eq','bomba de calor')]),
 c('A2','QDCA','Resistência do boiler','20A','4,0mm²',False,'220V',[(S,8.15,10.55,'eq','boiler')]),
 c('A3','QDCA','Condensadora multi e evaporadoras','25A','4,0mm²',False,'220V',[(S,7.9,12.7,'eq','condensadora'),(S,1.9,9.7,'eq','evap. suíte'),(S,1.25,3.72,'eq','evap. quarto')],novo='condensadora saiu do poço de luz'),
 c('A4','QDCA','Split da sala','20A','4,0mm²',False,'220V',[(S,5.9,7.55,'eq','evap. sala')]),
 c('A5','QDCA','Básculas do lanternim e estação do tempo','10A','1,5mm²',False,'127V',[(S,4.0,5.4,'eq','lanternim'),(S,4.4,6.6,'eq','estação')]),
 c('A6','QDCA','Reserva','','',False,'',[]),
]
LVAS=(.30,2.80); LCUB=(1.22,3.27); TQ1=(-1.38,2.62); TQ2=(7.12,9.10); CI1=(-.85,13.6); CI2=(-.85,8.8); CI3=(-.85,6.15); CIF=(-.85,-3.4); CIN=(7.95,13.65); CG=(-.55,10.65)
HID=[
 c('H01','AF','Reserva potável 3.000 L, pressurizador e manifolds','PPR 32mm','PPR PN25',False,'fria',[(T,7.15,-2.85,'eqh','reserva 3.000 L'),(T,8.2,9.6,'eqh','pressurizador'),(S,7.62,9.9,'mnf','manifold fria'),(S,5.7,8.55,'af','copa')],[(T,((7.15,-1.85),(8.25,-1.2),(8.25,9.5)))],novo='reserva enterrada na frente'),
 c('H02','AQ','Bomba de calor, boiler 400 L e manifold quente','PPR 28mm','PPR isolado',False,'quente',[(S,7.9,12.1,'eqh','bomba de calor'),(S,8.15,10.55,'eqh','boiler'),(S,7.62,10.25,'mnf','manifold quente')]),
 c('H03','AQ','Recirculação sob demanda','PEX 20mm','PEX-A',False,'quente',[(S,7.62,11.5,'eqh','recirculadora'),(S,7.05,11.4,'aq','suíte')]),
 c('H04','AF','Ilha, água fria e quente pelo radier','PEX 20mm','PEX-A',True,'fria e quente',[(T,cxp-.12,11.05,'af','pia'),(T,cxp+.12,11.05,'aq')],[(T,((7.62,9.9),(5.2,9.75),(cxp-.2,10.65)))],novo='ponto acompanha a ilha'),
 c('H05','ESG','Ilha, esgoto Ø50 e ventilação do sifão','PVC 50mm','PVC série normal',True,'esgoto',[(T,cxp,10.65,'esg','pia da ilha')],[(T,((7.10,10.60),(cxp,10.65),CG)),(T,((5.97,13.30),(-.30,13.30),CG))],novo='vai à caixa de gordura com lava-louças e pia da varanda'),
 c('H06','ESG','Vasos do térreo, Ø100 pelo radier','PVC 100mm','PVC série normal',True,'esgoto',[(T,.95,5.85,'esg','vaso'),(T,1.18,12.55,'esg','vaso')],[(T,((.95,5.85),CI3)),(T,((.12,6.50),CI3)),(T,((1.18,12.55),CI1)),(T,((.76,11.24),(.12,11.90),CI1))]),
 c('H07','ESG','Quedas dos banheiros do superior e ventilação','PVC 100mm','PVC série normal',False,'esgoto',[(S,*TQ1,'pru','TQ1'),(S,*TQ2,'pru','TQ2'),(T,*TQ1,'pru','TQ1'),(T,*TQ2,'pru','TQ2')],[(T,(TQ2,(7.95,9.4),CIN)),(T,((8.25,11.30),(7.95,11.6))),(T,(TQ1,(-.85,2.1)))]),
 c('H08','ESG','Ralos lineares dos três banheiros sem box','inox','sob o piso de pedra',False,'esgoto',[(T,.76,11.24,'ralo'),(S,-.74,4.57,'ralo'),(S,6.59,8.76,'ralo')]),
 c('H09','AF','Lavanderia, máquina e tanque','PEX 20mm','PEX-A',False,'fria',[(T,8.25,11.6,'af','máquina'),(T,8.1,10.9,'af','tanque')]),
 c('H10','AF','Bancada NE, lava-louças e misturador','PEX 20mm','PEX-A',False,'fria',[(T,7.1,10.6,'af','lava-louças'),(T,7.1,8.95,'af','misturador')]),
 c('H11','AF','Jardim de inverno, irrigação e dreno','PVC 25mm','PVC soldável',False,'não potável',[(T,8.2,2.2,'af','irrigação'),(T,7.9,3.6,'esg','dreno')]),
 c('H12','PLU','Três calhas até a cisterna','PVC 100mm','PVC pluvial',False,'pluvial',[(T,-1.31,5.66,'pru','AP3'),(T,-.17,15.64,'pru','AP1'),(T,7.47,15.64,'pru','AP2')]),
 c('H13','ESG','Caixa de gordura e caixas de inspeção','Ø100 1%','PVC',False,'esgoto',[(T,*CG,'cx','CG'),(T,*CI1,'cx','CI1'),(T,*CI2,'cx','CI2'),(T,*CI3,'cx','CI3'),(T,*CIF,'cx','CI final'),(T,*CIN,'cx','CI NE')],[(T,(CIN,CI1,CI2,CI3,CIF)),(T,(CG,CI2))]),
 c('H14','ESG','Lavabo do mezanino, esgoto pelo teto da garagem','PVC 100/40mm','PVC série normal',False,'esgoto',[(S,*LVAS,'esg','vaso'),(S,LCUB[0],3.2,'esg')],[(S,(LCUB[:1]+(3.2,),(.6,2.95),LVAS,(-1.2,2.62),TQ1))],novo='ponto novo'),
 c('H15','AF','Lavabo do mezanino, água fria','PEX 20mm','PEX-A',False,'fria',[(S,.12,2.55,'af','lavabo'),(S,1.45,3.2,'af')],novo='ponto novo'),
 c('H17','AF','Banheiros e lavabos, água fria','PEX 20mm','PEX-A',False,'fria',[(S,-1.19,3.60,'af'),(S,-1.38,2.45,'af'),(S,-.75,5.33,'af','ducha'),(S,7.05,11.85,'af'),(S,7.12,9.45,'af'),(S,6.45,7.85,'af','ducha'),(T,.29,6.40,'af'),(T,.70,5.62,'af'),(T,.31,11.75,'af'),(T,1.40,12.75,'af'),(T,.48,10.62,'af','ducha')]),
 c('H18','AQ','Banheiros, água quente','PEX 20mm','PEX-A',False,'quente',[(S,-1.19,3.95,'aq'),(S,-.45,5.33,'aq'),(S,7.05,12.5,'aq'),(S,6.80,7.85,'aq'),(T,.31,12.15,'aq'),(T,.80,10.62,'aq')]),
 c('H16','PLU','Cisterna de chuva 5.000 L, filtro e bomba','PVC 32mm','PVC roxo',False,'não potável',[(T,5.15,24.4,'eqh','cisterna'),(T,6.75,23.9,'eqh','bomba')],[(T,((6.75,23.8),(8.3,22),(8.3,2.2)))],novo='posição definida no fundo'),
]
PX=lambda x:round(269+46*x); PY=lambda z:round(290+46*z)
