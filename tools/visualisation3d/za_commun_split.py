# Sépare la sortie du recalage commun en un fichier par couche.
# Usage : python3 za_commun_split.py COMMUN_OUT.json COMMUN_NOMS.json couche:SORTIE.json [...]
import sys,json
O=json.load(open(sys.argv[1]));N=json.load(open(sys.argv[2]))
for spec in sys.argv[3:]:
    c,f=spec.split(':');S={k:v for k,v in O.items() if N[k]['couche']==c}
    json.dump(S,open(f,'w'));print(c,len(S))
