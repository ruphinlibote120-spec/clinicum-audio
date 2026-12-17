# Sélection des os BodyParts3D (archive isa) + noms français (nomenclature actuelle, ancien nom)
# Usage : noms_bp3d.py REGISTRE DOSSIER_OBJ SORTIE.json
import json, re, sys
ORD = {'first':1,'second':2,'third':3,'fourth':4,'fifth':5,'sixth':6,'seventh':7,'eighth':8,'ninth':9,'tenth':10,'eleventh':11,'twelfth':12}
def o(n, f=False): return ('1re' if f else '1er') if n == 1 else f'{n}e'
DOIGT = {'thumb':'du pouce','index finger':"de l'index",'middle finger':'du majeur','ring finger':"de l'annulaire",'little finger':"de l'auriculaire"}
ORTEIL = {'big toe':'du gros orteil','second toe':'du 2e orteil','third toe':'du 3e orteil','fourth toe':'du 4e orteil','little toe':'du 5e orteil'}
SIMPLE = {  # anglais -> (français, ancien nom, féminin, région)
 'frontal bone':('Os frontal','',0,'Tête'),'parietal bone':('Os pariétal','',0,'Tête'),'occipital bone':('Os occipital','',0,'Tête'),
 'temporal bone':('Os temporal','',0,'Tête'),'sphenoid bone':('Os sphénoïde','',0,'Tête'),'ethmoid':('Os ethmoïde','',0,'Tête'),
 'nasal bone':('Os nasal','os propre du nez',0,'Tête'),'zygomatic bone':('Os zygomatique','os malaire',0,'Tête'),
 'lacrimal bone':('Os lacrymal','unguis',0,'Tête'),'palatine bone':('Os palatin','',0,'Tête'),'vomer':('Vomer','',0,'Tête'),
 'inferior nasal concha':('Cornet nasal inférieur','',0,'Tête'),'maxilla':('Maxillaire','maxillaire supérieur',0,'Tête'),
 'mandible':('Mandibule','maxillaire inférieur',1,'Tête'),'hyoid bone':('Os hyoïde','',0,'Tête'),
 'atlas':('Atlas (1re vertèbre cervicale, C1)','',0,'Colonne vertébrale'),'axis':('Axis (2e vertèbre cervicale, C2)','',0,'Colonne vertébrale'),
 'sacrum':('Sacrum','',0,'Colonne vertébrale'),
 'manubrium':('Manubrium sternal','poignée du sternum',0,'Thorax'),'body of sternum':('Corps du sternum','',0,'Thorax'),
 'xiphoid process':('Processus xiphoïde','appendice xiphoïde',0,'Thorax'),
 'clavicle':('Clavicule','',1,'Membre supérieur'),'scapula':('Scapula','omoplate',1,'Membre supérieur'),
 'humerus':('Humérus','',0,'Membre supérieur'),'radius':('Radius','',0,'Membre supérieur'),'ulna':('Ulna','cubitus',1,'Membre supérieur'),
 'scaphoid':('Scaphoïde','',0,'Main'),'lunate':('Lunatum','semi-lunaire',0,'Main'),'triquetral':('Triquétrum','pyramidal',0,'Main'),
 'pisiform':('Pisiforme','',0,'Main'),'trapezium':('Trapèze','',0,'Main'),'trapezoid':('Trapézoïde','',0,'Main'),
 'capitate':('Capitatum','grand os',0,'Main'),'hamate':('Hamatum','os crochu',0,'Main'),
 'hip bone':('Os coxal','os iliaque',0,'Membre inférieur'),'femur':('Fémur','',0,'Membre inférieur'),
 'patella':('Patella','rotule',1,'Membre inférieur'),'tibia':('Tibia','',0,'Membre inférieur'),'fibula':('Fibula','péroné',1,'Membre inférieur'),
 'talus':('Talus','astragale',0,'Pied'),'calcaneus':('Calcanéus','calcanéum',0,'Pied'),'cuboid bone':('Cuboïde','',0,'Pied'),
 'medial cuneiform bone':('Cunéiforme médial','1er cunéiforme',0,'Pied'),'intermediate cuneiform bone':('Cunéiforme intermédiaire','2e cunéiforme',0,'Pied'),
 'lateral cuneiform bone':('Cunéiforme latéral','3e cunéiforme',0,'Pied'),
}
DENT = {'central secondary incisor':('Incisive centrale',1),'lateral secondary incisor':('Incisive latérale',1),'secondary canine':('Canine',1),
 'first secondary premolar':('1re prémolaire',1),'second secondary premolar':('2e prémolaire',1),'first secondary molar':('1re molaire',1),'second secondary molar':('2e molaire',1)}
def cote(s, f): return '' if not s else (' droite' if f else ' droit') if s == 'right' else ' gauche'
def traduire(en):
    e = en.lower(); side = ''
    m = re.match(r'(left|right) (.*)', e)
    if m: side, e = m.group(1), m.group(2)
    if e in SIMPLE:
        fr, anc, f, reg = SIMPLE[e]; return fr + cote(side, f), anc, reg
    m = re.match(r'(\w+) (cervical|thoracic|lumbar) vertebra$', e)
    if m:
        n = ORD[m.group(1)]; t = {'cervical':('cervicale','C'),'thoracic':('thoracique','T'),'lumbar':('lombaire','L')}[m.group(2)]
        return f'{o(n,1)} vertèbre {t[0]} ({t[1]}{n})', 'vertèbre dorsale' if t[1]=='T' else '', 'Colonne vertébrale'
    m = re.match(r'(\w+) rib$', e)
    if m: return f'{o(ORD[m.group(1)],1)} côte' + cote(side, 1), '', 'Thorax'
    m = re.match(r'(\w+) costal cartilage$', e)
    if m: return f'Cartilage costal de la {o(ORD[m.group(1)],1)} côte' + cote(side, 1), '', 'Thorax'
    m = re.match(r'(\w+) (metacarpal|metatarsal) bone$', e)
    if m: return f"{o(ORD[m.group(1)])} {'métacarpien' if m.group(2)=='metacarpal' else 'métatarsien'}" + cote(side, 0), '', 'Main' if m.group(2)=='metacarpal' else 'Pied'
    m = re.match(r'(proximal|middle|distal) phalanx of (left|right) (.*)$', e)
    if m:
        p = {'proximal':('Phalange proximale','1re phalange'),'middle':('Phalange moyenne','2e phalange'),'distal':('Phalange distale','phalangette')}[m.group(1)]
        d = m.group(3); main = d in DOIGT
        return f"{p[0]} {(DOIGT if main else ORTEIL)[d]} {'de la main' if main else 'du pied'}" + cote(m.group(2), 1 if main else 0).replace(' droit',' droit').replace('e droite',' droite'), p[1], 'Main' if main else 'Pied'
    m = re.match(r'navicular bone of (left|right) foot$', e)
    if m: return 'Naviculaire' + cote(m.group(1), 0), 'scaphoïde tarsien', 'Pied'
    m = re.match(r'sesamoid bone of (left|right) foot$', e)
    if m: return 'Os sésamoïde du pied' + cote(m.group(1), 0), '', 'Pied'
    m = re.match(r'(upper|lower) (.*) tooth$', e)
    if m and m.group(2) in DENT:
        fr = DENT[m.group(2)][0] + (' supérieure' if m.group(1)=='upper' else ' inférieure') + cote(side, 1)
        return fr, '', 'Tête'
    return None
if __name__ == '__main__':
    R = json.load(open(sys.argv[1])); out = {}; vus = {}; rejet = []
    for fj, v in sorted(R.items()):
        if not v['nom']: continue
        t = traduire(v['nom'])
        if not t: continue
        b = open(f"{sys.argv[2]}/{fj}", errors='ignore').read(900)
        bounds = re.search(r'Bounds\(mm\): (.*)', b).group(1)
        key = (v['nom'], bounds)
        if key in vus: rejet.append(fj); continue   # même pièce en double (ex. os hyoïde)
        vus[key] = fj
        out[fj[:-4]] = {'nom': t[0], 'ancien': t[1], 'region': t[2], 'en': v['nom'], '_x': sum(map(float, re.findall(r'-?[\d.]+', bounds)[0::3])) / 2}
    # deux sésamoïdes de l'hallux par pied : médial (plus près de la ligne médiane) et latéral
    from collections import defaultdict
    dbl = defaultdict(list)
    for k, x in out.items(): dbl[x['nom']].append(k)
    for nom, ks in dbl.items():
        if len(ks) == 2 and nom.startswith('Os sésamoïde du pied'):
            ks.sort(key=lambda k: abs(out[k]['_x']))
            for k, q in zip(ks, ('médial', 'latéral')): out[k]['nom'] = nom.replace('Os sésamoïde du', f'Os sésamoïde {q} du')
        elif len(ks) > 1: print('NOM EN DOUBLE', nom, ks)
    for x in out.values(): x.pop('_x', None)
    json.dump(out, open(sys.argv[3], 'w'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(out), 'pièces ; doublons écartés :', rejet); print(Counter(x['region'] for x in out.values()))
