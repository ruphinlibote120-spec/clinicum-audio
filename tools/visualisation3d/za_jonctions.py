# Vérifie que les pièces qui se touchaient avant recalage se touchent encore après.
# Usage : python3 za_jonctions.py AVANT.json APRES.json NOMS.json [seuil_mm=2]
import sys,json,numpy as np
from scipy.spatial import cKDTree
A=json.load(open(sys.argv[1]));B=json.load(open(sys.argv[2]));N=json.load(open(sys.argv[3]));S=float(sys.argv[4]) if len(sys.argv)>4 else 2
ks=list(A);VA={k:np.array(A[k]['v']).reshape(-1,3) for k in ks};VB={k:np.array(B[k]['v']).reshape(-1,3) for k in ks}
TA={k:cKDTree(VA[k]) for k in ks};TB={k:cKDTree(VB[k]) for k in ks}
lo={k:VA[k].min(0)-1 for k in ks};hi={k:VA[k].max(0)+1 for k in ks}
res=[];n=0
for i,a in enumerate(ks):
  for b in ks[i+1:]:
    if (lo[a]>hi[b]).any() or (lo[b]>hi[a]).any(): continue
    d,_=TA[b].query(VA[a],distance_upper_bound=0.5); m=np.isfinite(d)
    if m.sum()<3: continue
    n+=1; da,_=TB[b].query(VB[a][m]); g=float(np.median(da))
    if g>S: res.append((round(g,1),N[a]['nom'],N[b]['nom']))
res.sort(reverse=True);print('jonctions',n,'ouvertes >',S,'mm :',len(res))
for r in res[:40]: print(r)
json.dump(res,open(sys.argv[2].replace('.json','_jonctions.json'),'w'),ensure_ascii=False)
