#!/usr/bin/env python3
"""Met à jour les textes de lecture des fiches listées par tools/obsoletes.json (voir tools/obsoletes.js) :
tools/sujets.json et tools/h2.json (ces fiches seulement), textes/NNN.json (règles de lecture actuelles de prep.py),
les fiches dont l’audio publié a été fait avec d’anciennes règles de lecture,
et tools/lot_correction.json (liste lue par le workflow « Audios correction »)."""
import json, os, subprocess, sys, tempfile, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
TAG = "ariane3-c2"   # voix Ariane, corrections de lecture du 10 déc. 2026
ob = json.load(open("tools/obsoletes.json"))
ids = ob["ids"]
# audios publiés avec d'anciennes règles de lecture (étiquette différente), ou textes déjà mis à jour mais pas encore lus : refaits aussi
IX = json.load(open("audio/index.json"))
def _h(i):
    return json.load(open(f"textes/{i:03d}.json")).get("hash")
relire = sorted(int(k) for k, e in IX.items() if int(k) not in ids and (e.get("v", "") != TAG or e.get("hash") != _h(int(k))))
S = json.load(open("tools/sujets.json"))
H2 = json.load(open("tools/h2.json"))
for k, row in ob["sujets"].items(): S[int(k)] = row
for k, v in ob["h2"].items(): H2[k] = v
json.dump(S, open("tools/sujets.json", "w"), ensure_ascii=False)
json.dump(H2, open("tools/h2.json", "w"), ensure_ascii=False, indent=0)
tmp = tempfile.mkdtemp()
subprocess.check_call([sys.executable, os.path.join(R, "tools/prep.py")], cwd=tmp)
for i in sorted(ids + relire):
    rec = json.load(open(os.path.join(tmp, "out", f"{i:03d}.json")))
    rec["v"] = TAG
    json.dump(rec, open(f"textes/{i:03d}.json", "w"), ensure_ascii=False)
shutil.rmtree(tmp)
lot = sorted(ids + relire)
json.dump(lot, open("tools/lot_correction.json", "w"))
print("fiches modifiées :", len(ids), "| ancienne lecture :", len(relire), "| lot :", len(lot))
