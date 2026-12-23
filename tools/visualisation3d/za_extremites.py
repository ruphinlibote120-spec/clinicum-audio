# Mains et pieds : remplace le champ de déplacement par un « habillage » os par os (linear blend skinning).
# Chaque os Z-Anatomy de la main ou du pied (et radius, ulna, tibia, fibula) reçoit une transformation rigide vers l'os
# BodyParts3D de même nom ; chaque sommet suit les os les plus proches (poids 1/d^4), donc un tendon suit sa phalange
# sans être tiré par le doigt voisin. Raccord progressif avec le champ commun entre 20 et 40 mm de l'os le plus proche.
# Usage : python3 za_extremites.py SQ_BP3D.json OS_ZA.json NOMS_BP3D.json COMMUN_IN.json COMMUN_OUT.json COMMUN_NOMS.json SORTIE.json RAPPORT.json
import sys,json,re,numpy as np
from scipy.spatial import cKDTree
BP=json.load(open(sys.argv[1]));ZO=json.load(open(sys.argv[2]));NB=json.load(open(sys.argv[3]))
IN=json.load(open(sys.argv[4]));OUT=json.load(open(sys.argv[5]));NO=json.load(open(sys.argv[6]))
ENF={v['en'].lower():k for k,v in NB.items()}
MAIN=re.compile(r'(phalanx_of_\d\w*_finger(\.|$)|metacarp|lunate|scaphoid|triquetr|pisiform|trapez|capitate|hamate|^radius|^ulna)',re.I)
PIED=re.compile(r'(finger_of_foot|metatars|talus|calcane|navicular|cuboid|cuneiform|sesamoid|^tibia|^fibula)',re.I)
DOIGT={'1st':'thumb','2d':'index','3d':'middle','3rd':'middle','4th':'ring','5th':'little'}
ORTEIL={'1st':'big','2d':'second','3rd':'third','3d':'third','4th':'fourth','5th':'little'}
RANG={'1st':'first','2d':'second','3d':'third','3rd':'third','4th':'fourth','5th':'fifth'}
def nom_bp3d(k,sd):
    b=re.sub(r'\.(l|r)(\.\d+)?$','',k); m=re.match(r'(Distal|Middle|Proximal)_phalanx_of_(\w+?)_finger(_of_foot)?$',b)
    if m:
        if m.group(3): return f"{m.group(1).lower()} phalanx of {sd}{ORTEIL[m.group(2)]} toe"
        f=DOIGT[m.group(2)]; return f"{m.group(1).lower()} phalanx of {sd}{f}"+('' if f=='thumb' else ' finger')
    m=re.match(r'(\w+?)_(metacarpal|metatarsal)_bone$',b)
    if m: return f"{sd}{RANG[m.group(1)]} {m.group(2)} bone"
    if b=='Triquetrum_bone': return sd+'triquetral'
    if b=='Navicular_bone': return 'navicular bone of '+sd+'foot'
    return None
def cible(k,v):
    sd0='left ' if v[:,0].mean()>0 else 'right '; e=nom_bp3d(k,sd0)
    if e and e in ENF and ENF[e] in BP: return ENF[e]
    bn=re.sub(r'\.(l|r)(\.\d+)?$','',re.sub(r'\.\d+$','',k)).replace('_',' ').lower(); sd='left ' if v[:,0].mean()>0 else 'right '
    return next((ENF[e] for e in (sd+bn,bn,sd+bn.replace(' bone',''),bn.replace(' bone','')) if e in ENF and ENF[e] in BP),None)
def icp(v,P):
    tr=cKDTree(P); R=np.eye(3); t=P.mean(0)-v.mean(0)
    for _ in range(30):
        d,i=tr.query(v+t); keep=d<=np.quantile(d,0.8); t+=(P[i[keep]]-(v[keep]+t)).mean(0)
    for _ in range(60):
        w=v@R.T+t; d,i=tr.query(w); keep=d<=np.quantile(d,0.8)
        a=v[keep]; b=P[i[keep]]; ca=a.mean(0); cb=b.mean(0)
        U,_,Vt=np.linalg.svd((a-ca).T@(b-cb)); D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])
        R2=Vt.T@D@U.T; t2=cb-R2@ca; fin=np.abs(R2-R).max()<1e-6; R,t=R2,t2
        if fin: break
    # contrôle symétrique : os BP3D -> os Z transformé
    w=v@R.T+t; d1=np.median(cKDTree(w).query(P)[0]); d2=np.median(tr.query(w)[0])
    return R,t,max(d1,d2),np.median(tr.query(v)[0])
rap={};G={'main':[],'pied':[]}
for k,o in ZO.items():
    g='main' if MAIN.search(k) else 'pied' if PIED.search(k) else None
    if not g: continue
    v=np.array(o['v']).reshape(-1,3); fj=cible(k,v)
    if not fj: rap[k]='sans double'; continue
    R,t,d1,d0=icp(v,np.array(BP[fj]['v']).reshape(-1,3))
    ang=float(np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1))))
    ok=d1<(4.5 if re.match(r'(tibia|fibula|radius|ulna)',k,re.I) else 3.0)
    rap[k]={'cible':fj,'avant_mm':round(float(d0),1),'apres_mm':round(float(d1),1),'rot_deg':round(ang,1),'retenu':bool(ok)}
    if ok:
        vs=v[np.random.default_rng(0).choice(len(v),min(len(v),1500),replace=False)]
        G[g].append((k,cKDTree(vs),R,t))
REG={'main':('Main','Membre supérieur'),'pied':('Pied','Membre inférieur')}
res=dict(OUT); nmod=0
for k in IN:
    reg=NO[k]['region']
    g=next((g for g,r in REG.items() if reg in r),None)
    if not g or not G[g]: continue
    v=np.array(IN[k]['v']).reshape(-1,3); vo=np.array(OUT[k]['v']).reshape(-1,3)
    D=np.stack([tr.query(v)[0] for _,tr,_,_ in G[g]],1)              # distance de chaque sommet à chaque os
    dmin=D.min(1)
    # os de la bonne moitié du corps seulement (côté du sommet)
    W=np.where(D<=dmin[:,None]+15,1/np.maximum(D,2)**4,0); W/=W.sum(1,keepdims=True)
    lbs=np.zeros_like(v)
    for j,(_,_,R,t) in enumerate(G[g]):
        m=W[:,j]>0
        if m.any(): lbs[m]+=W[m,j,None]*(v[m]@R.T+t)
    # raccord : on ne prend l'habillage que près des os distaux (main/pied), pas le long du radius/tibia
    dist_dist=np.stack([tr.query(v)[0] for (nm,tr,_,_) in G[g] if not re.match(r'(radius|ulna|tibia|fibula)',nm,re.I)],1).min(1)
    s=np.clip((60-dist_dist)/30,0,1)[:,None]
    if s.max()==0: continue
    res[k]=dict(OUT[k],v=((1-s)*vo+s*lbs).ravel().round(3).tolist()); nmod+=1
json.dump(res,open(sys.argv[7],'w')); json.dump(rap,open(sys.argv[8],'w'),ensure_ascii=False,indent=0)
r=[x for x in rap.values() if isinstance(x,dict)]
print('os main/pied',len(r),'retenus',sum(x['retenu'] for x in r),'écart avant',np.median([x['avant_mm'] for x in r]),'après',np.median([x['apres_mm'] for x in r if x['retenu']]))
print('non retenus',[(k,x['apres_mm']) for k,x in rap.items() if isinstance(x,dict) and not x['retenu']],'sans double',[k for k,x in rap.items() if x=='sans double'])
print('pièces modifiées',nmod)
