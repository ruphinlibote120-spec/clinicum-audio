#!/usr/bin/env python3
"""Met à jour les textes de lecture des fiches listées par tools/obsoletes.json (voir tools/obsoletes.js) :
tools/sujets.json et tools/h2.json (ces fiches seulement), textes/NNN.json (règles de lecture actuelles de prep.py),
les fiches dont l’audio publié a été fait avec d’anciennes règles de lecture,
et tools/lot_correction.json (liste lue par le workflow « Audios correction »)."""
import json, os, subprocess, sys, tempfile, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
TAG = "ariane3-c3"   # voix Ariane, corrections de lecture du 10 déc. 2026 + lieux de la RDC (15 déc.)
ob = json.load(open("tools/obsoletes.json"))
ids = ob["ids"]
IX = json.load(open("audio/index.json"))
S = json.load(open("tools/sujets.json"))
H2 = json.load(open("tools/h2.json"))
for k, row in ob["sujets"].items(): S[int(k)] = row
for k, v in ob["h2"].items(): H2[k] = v
json.dump(S, open("tools/sujets.json", "w"), ensure_ascii=False)
json.dump(H2, open("tools/h2.json", "w"), ensure_ascii=False, indent=0)
tmp = tempfile.mkdtemp()
subprocess.check_call([sys.executable, os.path.join(R, "tools/prep.py")], cwd=tmp)
# Fiche à refaire : fiche modifiée, ou audio publié qui ne correspond pas à son texte actuel (autre étiquette ou autre empreinte),
# ou texte qui change avec les règles de lecture actuelles (lexique, lieux de la RDC...).
relire = []
for k, e in sorted(IX.items(), key=lambda x: int(x[0])):
    i = int(k)
    if i in ids: continue
    cur = json.load(open(f"textes/{i:03d}.json"))
    new = json.load(open(os.path.join(tmp, "out", f"{i:03d}.json")))
    if new["chapters"] != cur["chapters"] or e.get("v", "") != cur.get("v", "") or e.get("hash") != cur.get("hash"):
        relire.append(i)
for i in sorted(ids + relire):
    rec = json.load(open(os.path.join(tmp, "out", f"{i:03d}.json")))
    rec["v"] = TAG
    json.dump(rec, open(f"textes/{i:03d}.json", "w"), ensure_ascii=False)
shutil.rmtree(tmp)
lot = sorted(ids + relire)
json.dump(lot, open("tools/lot_correction.json", "w"))
print("fiches modifiées :", len(ids), "| audio à refaire (lecture) :", len(relire), "| lot :", len(lot))
