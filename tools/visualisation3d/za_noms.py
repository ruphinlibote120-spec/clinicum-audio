# Noms français + régions pour une couche Z-Anatomy, et appariement automatique avec BodyParts3D.
# Usage : python3 za_noms.py RAW.json BASE_FR.json SQ_OS_BP3D.json NOMS_OS_BP3D.json BP_BOUNDS.json SORTIE_NOMS.json SORTIE_PAIRES.json
import sys, json, re, numpy as np
from scipy.spatial import cKDTree
R=json.load(open(sys.argv[1])); B=json.load(open(sys.argv[2])); OS=json.load(open(sys.argv[3])); NO=json.load(open(sys.argv[4])); BB=json.load(open(sys.argv[5]))
pts=[];reg=[]
for k,b in OS.items():
    v=np.array(b['v']).reshape(-1,3)[::5]; pts.append(v); reg+= [NO[k]['region']]*len(v)
pts=np.concatenate(pts); tree=cKDTree(pts)
SIDE={'f':('droite','gauche'),'fp':('droites','gauches'),'m':('droit','gauche'),'mp':('droits','gauches')}
def base(n):
    n=re.sub(r'\.(\d+)$','',n); n=re.sub(r'\.(l|r)(\.\d+)?$','',n); n=re.sub(r'\.$','',n); return n
out={};paires={};miss=[];incoh=0;cnt={}
for k,o in R.items():
    b=base(k)
    if b not in B:
        miss.append(k); continue
    nom,g=B[b]; v=np.array(o['v']).reshape(-1,3); c=v.mean(0)
    suf=re.search(r'\.(l|r)(\.\d+)?$',k)
    cote=None
    if abs(c[0])>(1.5 if suf else 8): cote='gauche' if c[0]>0 else 'droite'
    if suf and cote and ((suf.group(1)=='l')!=(cote=='gauche')): incoh+=1
    if g in SIDE and cote: nom+=' '+SIDE[g][0 if cote=='droite' else 1]
    _,i=tree.query(c); r=reg[i]; z=c[2]
    if r=='Tête': r='Tête et cou'
    elif r in('Colonne vertébrale','Thorax'):
        r='Tête et cou' if z>1345 else 'Thorax' if z>1150 else 'Abdomen' if z>900 else 'Bassin'
    elif r=='Membre inférieur' and z>780 and abs(c[0])<110: r='Bassin' if z<900 else 'Abdomen'
    out[k]=[nom,r]; cnt[nom]=cnt.get(nom,0)+1
    # appariement BodyParts3D par nom anglais
    en=b.replace('_',' ').lower().replace('ophtalmic','ophthalmic').replace('occiptal','occipital').replace('iternal','internal').replace('lumbal','lumbar').replace('interosseus','interosseous')
    en=re.sub(r'\s*\(.*\)$','',en)
    cand=[en]
    if cote: cand=[('left ' if cote=='gauche' else 'right ')+en, en]
    for e in cand:
        if e in BB:
            fs=sorted(BB[e], key=lambda fb: np.linalg.norm(np.array([(fb[1][i]+fb[1][i+3])/2 for i in range(3)])-c))
            paires[k]=fs[0][0].replace('.obj',''); break
# doublons : numéroter
seen={}
for k in sorted(out, key=lambda k:(out[k][0], np.array(R[k]['v'][2::3]).mean())):
    n=out[k][0]
    if cnt[n]>1:
        seen[n]=seen.get(n,0)+1; out[k][0]=f"{n} (partie {seen[n]})"
json.dump({k:[a,b] for k,(a,b) in out.items()},open(sys.argv[6],'w'),ensure_ascii=False,indent=0)
json.dump(paires,open(sys.argv[7],'w'),indent=0)
print('nommés',len(out),'écartés (sans nom)',len(miss),miss,'\ncôté .l/.r contraire à la position',incoh,'\npaires BP3D',len(paires),'\ndoublons numérotés',sum(1 for n,c in cnt.items() if c>1))
from collections import Counter; print(Counter(r for _,r in out.values()))
