# Contact muscle–os : pour chaque pièce, distance médiane au squelette publié de ses 10 % de sommets les plus proches (zone d'insertion), avant/après recalage.
# Usage : python3 za_contact_os.py SQ_OS_BP3D.json AVANT.json APRES.json NOMS.json
import sys,json,numpy as np
from scipy.spatial import cKDTree
BP=json.load(open(sys.argv[1]));A=json.load(open(sys.argv[2]));B=json.load(open(sys.argv[3]));N=json.load(open(sys.argv[4]))
t=cKDTree(np.concatenate([np.array(b['v']).reshape(-1,3) for b in BP.values()]))
res=[]
for k in A:
    a=t.query(np.array(A[k]['v']).reshape(-1,3))[0];b=t.query(np.array(B[k]['v']).reshape(-1,3))[0]
    qa=np.sort(a)[:max(3,len(a)//10)].mean();qb=np.sort(b)[:max(3,len(b)//10)].mean();res.append((qa,qb,N[k]['nom']))
a=np.array([r[0] for r in res]);b=np.array([r[1] for r in res])
print('pièces',len(res),'contact moyen avant',round(np.median(a),2),'après',round(np.median(b),2),'| > 3 mm avant',(a>3).sum(),'après',(b>3).sum())
for r in sorted(res,key=lambda r:-r[1])[:15]: print(round(r[0],1),round(r[1],1),r[2])
