# Recalage fin Z-Anatomy -> squelette BodyParts3D publié.
# 1) Pour chaque os Z-Anatomy : ICP (translation seule, points appariés au plus proche, 30 % extrêmes écartés) sur le squelette BP3D.
# 2) Chaque sommet d'organe est déplacé par la moyenne pondérée (1/d²) des translations des 6 os les plus proches.
# 3) Les organes qui existent aussi dans BodyParts3D (PAIRES.json : nom Z-Anatomy -> fichier FJ) sont recalés sur leur double
#    (ICP sur l'organe lui-même) ; ces translations servent aussi d'ancres prioritaires pour les autres organes.
# Usage : python3 za_recale.py SQ_BP3D.json OS_ZA.json SQ_ORG_IN.json SQ_ORG_OUT.json RAPPORT.json [PAIRES.json DOSSIER_OBJ_BP3D NOMS_ORG.json]
import sys, json, numpy as np
from scipy.spatial import cKDTree
BP=json.load(open(sys.argv[1])); ZO=json.load(open(sys.argv[2])); ORG=json.load(open(sys.argv[3]))
reg_of={k:b['r'] for k,b in BP.items()}
P=np.concatenate([np.array(b['v']).reshape(-1,3) for b in BP.values()]); tree=cKDTree(P)
def icp(v, it=25):
    t=np.zeros(3)
    for _ in range(it):
        d,i=tree.query(v+t); keep=d<=np.quantile(d,0.7)
        dt=(P[i[keep]]-(v[keep]+t)).mean(0); t+=dt
        if np.linalg.norm(dt)<0.02: break
    d,_=tree.query(v+t); return t, d
import os
RIG=os.environ.get('RIGIDE')=='1'
def icp_rigide(v, it=40, t0=None):
    # ICP rotation + translation (Kabsch), 30 % d'appariements extrêmes écartés
    R=np.eye(3); t=np.zeros(3) if t0 is None else t0.copy()
    for _ in range(20):   # d'abord la translation seule, pour bien démarrer
        d,i=tree.query(v+t); keep=d<=np.quantile(d,0.7); t+=(P[i[keep]]-(v[keep]+t)).mean(0)
    for _ in range(it):
        w=v@R.T+t; d,i=tree.query(w); keep=d<=np.quantile(d,0.7)
        a=v[keep]; b=P[i[keep]]; ca=a.mean(0); cb=b.mean(0)
        U,_,Vt=np.linalg.svd((a-ca).T@(b-cb)); D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])
        R2=Vt.T@D@U.T; t2=cb-R2@ca
        if np.abs(R2-R).max()<1e-5 and np.linalg.norm(t2-t)<0.01: R,t=R2,t2; break
        R,t=R2,t2
    d,_=tree.query(v@R.T+t); return R,t,d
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
C=[];Dv=[];rap={}
if RIG:
    import re
    ENF={}
    if os.environ.get('NOMS_BP3D'):
        for fk,nv in json.load(open(os.environ['NOMS_BP3D'])).items(): ENF[nv['en'].lower()]=fk
    P_all,tree_all=P,tree
    for k,o in ZO.items():
        v=np.array(o['v']).reshape(-1,3)
        if len(v)<30: continue
        # cible : l'os BP3D de même nom s'il existe (évite d'accrocher l'os voisin), sinon tout le squelette
        bn=re.sub(r'\.(l|r)(\.\d+)?$','',re.sub(r'\.\d+$','',k)).replace('_',' ').lower(); sd='left ' if v[:,0].mean()>0 else 'right '
        e0=nom_bp3d(k,sd); fj=ENF[e0] if e0 in ENF else None   # phalanges, métacarpiens… : noms BP3D différents
        fj=fj or next((ENF[e] for e in (sd+bn,bn,sd+bn.replace(' bone',''),bn.replace(' bone','')) if e in ENF),None)
        if fj and fj in BP: P=np.array(BP[fj]['v']).reshape(-1,3); tree=cKDTree(P)
        else: P,tree=P_all,tree_all
        d0,_=tree.query(v); R,t,d1=icp_rigide(v, t0=(P.mean(0)-v.mean(0)) if (fj and fj in BP) else None)   # même os : départ centré
        ang=np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)))
        if os.environ.get('AFFINE')=='1' and len(v)>=100:
            # os de longueur ou de forme un peu différentes (membres) : affine proche du rigide (échelles 0,85–1,15)
            A=R.copy(); b0=t.copy()
            for _ in range(40):
                w=v@A.T+b0; d,i=tree.query(w); keep=d<=np.quantile(d,0.7)
                X=np.hstack([v[keep],np.ones((keep.sum(),1))]); M,*_=np.linalg.lstsq(X,P[i[keep]],rcond=None)
                A2=M[:3].T; b2=M[3]
                if np.abs(A2-A).max()<1e-5: A,b0=A2,b2; break
                A,b0=A2,b2
            sv=np.linalg.svd(A,compute_uv=False); dA,_=tree.query(v@A.T+b0)
            if sv.min()>0.85 and sv.max()<1.15 and np.median(dA)<np.median(d1)-0.3: R,t,d1=A,b0,dA
        disp=v@R.T+t-v
        if np.median(d1)>(4 if len(v)>=400 else 3) or ang>20 or np.abs(disp).max()>40: continue
        g=np.floor(v/12).astype(int); _,ix=np.unique(g,axis=0,return_index=True)
        for j in ix: C.append(v[j]); Dv.append(disp[j])
        rap[k]={'avant_mm':round(float(np.median(d0)),1),'apres_mm':round(float(np.median(d1)),1),'rot_deg':round(float(ang),1),'echelles':[round(float(x),3) for x in np.linalg.svd(R,compute_uv=False)]}
if RIG: P,tree=P_all,tree_all
for k,o in (() if RIG else ZO.items()):
    v=np.array(o['v']).reshape(-1,3)
    if len(v)<30: continue
    if len(v)>4000: v=v[np.random.default_rng(0).choice(len(v),4000,replace=False)]
    d0,_=tree.query(v); t,d1=icp(v)
    if np.median(d1)>4 or np.linalg.norm(t)>40: continue   # os absent du squelette publié ou trop différent
    C.append(v.mean(0)); Dv.append(t); rap[k]={'avant_mm':round(float(np.median(d0)),1),'apres_mm':round(float(np.median(d1)),1),'t':[round(x,1) for x in t]}
own={}
import os; FIELD=os.environ.get('CHAMP')=='1'
if len(sys.argv)>6:
    PA=json.load(open(sys.argv[6])); NO=json.load(open(sys.argv[8])); inv={v['za']:k for k,v in NO.items()}
    for za,fj in PA.items():
        if za not in inv: continue
        Q=np.array([list(map(float,l.split()[1:4])) for l in open(f"{sys.argv[7]}/{fj}.obj") if l.startswith('v ')]); qt=cKDTree(Q)
        v=np.array(ORG[inv[za]]['v']).reshape(-1,3); t=np.zeros(3)
        d0,_=qt.query(v)
        for _ in range(40):
            d,i=qt.query(v+t); keep=d<=np.quantile(d,0.7); dt=(Q[i[keep]]-(v[keep]+t)).mean(0); t+=dt
            if np.linalg.norm(dt)<0.02: break
        # pièce allongée (vaisseau, conduit) : la translation le long de son axe n'est pas fiable (doubles de longueurs différentes) -> on la retire
        ev,evec=np.linalg.eigh(np.cov((v-v.mean(0)).T)); ax=evec[:,-1]
        if ev[-1]>9*max(ev[-2],1e-9): t=t-ax*(t@ax)
        d1,_=qt.query(v+t)
        ok=bool(np.median(d1)<3.0 and (np.linalg.norm(t)<12 or not FIELD or NO[inv[za]].get('couche')=='organes'))   # plafond 12 mm : vaisseaux, muscles, nerfs (doubles BP3D parfois différents) ; organes libres
        rap['PAIRE:'+za]={'avant_mm':round(float(np.median(d0)),1),'apres_mm':round(float(np.median(d1)),1),'t':[round(x,1) for x in t],'retenu':ok}
        if ok and FIELD:
            # mode champ (vaisseaux, nerfs) : ancres réparties le long de la pièce, pas de déplacement rigide propre
            # -> deux points confondus bougent pareil, les jonctions entre pièces restent fermées
            g=np.floor(v/12).astype(int); _,ix=np.unique(g,axis=0,return_index=True)
            for q in v[ix]: C.append(q); Dv.append(t)
        elif ok:
            own[inv[za]]=t
            if RIG:   # ancres réparties sur tout l'organe (même densité que celles des os)
                g=np.floor(v/12).astype(int); _,ix=np.unique(g,axis=0,return_index=True)
                for q in v[ix]: C.append(q); Dv.append(t)
            else:
                for _ in range(3): C.append(v.mean(0)); Dv.append(t)   # ancre renforcée
C=np.array(C); Dv=np.array(Dv); ct=cKDTree(C)
out={}
for k,b in ORG.items():
    v=np.array(b['v']).reshape(-1,3)
    d,i=ct.query(v,k=6); w=1/np.maximum(d,5)**2; w/=w.sum(1,keepdims=True)
    disp=(Dv[i]*w[...,None]).sum(1)
    if k in own: disp=np.tile(own[k],(len(v),1))
    out[k]=dict(b, v=(v+disp).ravel().round(3).tolist())
    rap['ORG:'+k]={'deplacement_moyen_mm':[round(x,1) for x in disp.mean(0)]}
json.dump(out,open(sys.argv[4],'w')); json.dump(rap,open(sys.argv[5],'w'),ensure_ascii=False,indent=0)
os_=[r for r in rap.values() if 'avant_mm' in r]
print('os utilisés',len(os_),'écart médian avant',np.median([r['avant_mm'] for r in os_]),'après',np.median([r['apres_mm'] for r in os_]))
