# Recalage commun : un seul champ de déplacement pour toutes les couches Z-Anatomy (mêmes ancres : os + doubles BP3D de chaque couche),
# pour que les couches restent exactement emboîtées entre elles comme dans Z-Anatomy.
# Usage : python3 za_commun.py SORTIE_DOSSIER couche1:SQ0.json:NOMS.json:PAIRES.json [couche2:...]
# Produit SORTIE_DOSSIER/commun_in.json, commun_noms.json, commun_paires.json ; za_recale.py s'exécute dessus, puis za_commun_split.py.
import sys,json
out=sys.argv[1];SQ={};NO={};PA={}
for spec in sys.argv[2:]:
    c,sq,no,pa=spec.split(':');S=json.load(open(sq));N=json.load(open(no));P=json.load(open(pa))
    for k,v in S.items(): SQ[k]=v; NO[k]=dict(N[k],za=c+'|'+N[k]['za'],couche=c)
    for z,f in P.items(): PA[c+'|'+z]=f
json.dump(SQ,open(out+'/commun_in.json','w'));json.dump(NO,open(out+'/commun_noms.json','w'),ensure_ascii=False);json.dump(PA,open(out+'/commun_paires.json','w'))
print('pièces',len(SQ),'paires',len(PA))
