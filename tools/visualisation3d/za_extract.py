# Extrait des objets d'un OBJ Z-Anatomy (Blender) vers le repère BodyParts3D (mm, Z haut, avant = -Y)
# Usage : python3 za_extract.py OBJ SORTIE.json [matériaux exclus séparés par des virgules]
import sys, json, re
src, out = sys.argv[1], sys.argv[2]
EXCL = set((sys.argv[3] if len(sys.argv) > 3 else 'Bone,Suture,Cartilage,Teeth').split(','))
T = (0.0, -98.0, -75.0)   # décalage calé sur les reins (maillages identiques dans les deux sources)
V = []; objs = {}; cur = None; mat = None
def clean(n):
    n = re.split(r'_Generated_Mesh|_grp1|_BezierCurve|_Anatomy_of|_Cone', n)[0]
    return n
for l in open(src):
    if l.startswith('v '):
        x, y, z = map(float, l.split()[1:4])
        V.append((x * 1000 + T[0], -z * 1000 + T[1], y * 1000 + T[2]))
    elif l.startswith('o '):
        cur = clean(l[2:].strip()); mat = None
    elif l.startswith('usemtl '):
        mat = l.split()[1]
    elif l.startswith('f '):
        if mat in EXCL: continue
        o = objs.setdefault(cur, {'m': mat, 'f': []})
        p = [int(s.split('/')[0]) - 1 for s in l.split()[1:]]
        for i in range(1, len(p) - 1): o['f'] += [p[0], p[i], p[i + 1]]
res = {}
for n, o in objs.items():
    used = sorted(set(o['f'])); mp = {g: i for i, g in enumerate(used)}
    v = [c for g in used for c in V[g]]
    res[n] = {'m': o['m'], 'v': v, 'f': [mp[g] for g in o['f']]}
json.dump(res, open(out, 'w'))
for n, o in sorted(res.items(), key=lambda a: a[1]['m']):
    v = o['v']; xs, ys, zs = v[0::3], v[1::3], v[2::3]
    print(f"{o['m']:16s} {n:55s} tri {len(o['f'])//3:7d}  c=({sum(xs)/len(xs):.0f},{sum(ys)/len(ys):.0f},{sum(zs)/len(zs):.0f})")
