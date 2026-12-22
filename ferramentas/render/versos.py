# confere faces invertidas: raios da câmera que batem no verso de face opaca
import cena,bpy,numpy as np,math,sys
from mathutils import Vector
from cena import *
sc,obs,mt=montar(veg=False); dg=bpy.context.evaluated_depsgraph_get(); from collections import Counter; C=Counter(); T=Counter()
import random; r=random.Random(1)
for p in [(5.4,1.6,3),(5.4,1.6,8.5),(1,1.6,2.7),(.8,1.6,6.3),(.8,1.6,11.6),(3.3,1.6,14.5),(7.9,1.6,11),(7.9,1.6,3),(7.9,1.6,7),(1,4.75,1.2),(-.7,4.75,2.8),(-.7,4.75,4.5),(1.2,4.75,5.5),(3,4.75,6),(1.2,4.75,8.8),(1.5,4.75,11),(5.2,4.75,10),(6.6,4.75,10),(3,4.75,14.3),(7.9,4.75,11),(3.5,1.6,-9),(-1,1.6,9),(3.5,1.6,22),(3.5,20,7),(-12,9,5),(20,9,6),(3.5,9,-14),(3.5,9,28)]:
    for i in range(6000):
        d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); o=Vector(B(p))
        for k in range(12):
            h,loc,n,idx,ob,_=sc.ray_cast(dg,o,d)
            if not h: break
            m=ob.name.split('|'); 
            if m[-1]=='G': o=loc+d*1e-4; continue
            nn=ob.data.polygons[idx].normal; T[ob.name]+=1
            if nn.dot(d)>1e-3: C[(ob.name,tuple(round(q,1) for q in p))]+=1
            break
for k,v in C.most_common(45): print(k,v)
