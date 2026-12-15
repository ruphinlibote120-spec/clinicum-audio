#!/usr/bin/env python3
"""Met à jour les textes de lecture des fiches listées par tools/obsoletes.json (voir tools/obsoletes.js) :
tools/sujets.json et tools/h2.json (ces fiches seulement), textes/NNN.json (règles de lecture actuelles de prep.py),
et tools/lot_correction.json (liste lue par le workflow « Audios correction »)."""
import json, os, subprocess, sys, tempfile, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
TAG = "ariane3-c2"   # voix Ariane, corrections de lecture du 10 déc. 2026
ob = json.load(open("tools/obsoletes.json"))
ids = ob["ids"]
S = json.load(open("tools/sujets.json"))
H2 = json.load(open("tools/h2.json"))
for k, row in ob["sujets"].items(): S[int(k)] = row
for k, v in ob["h2"].items(): H2[k] = v
json.dump(S, open("tools/sujets.json", "w"), ensure_ascii=False)
json.dump(H2, open("tools/h2.json", "w"), ensure_ascii=False, indent=0)
tmp = tempfile.mkdtemp()
subprocess.check_call([sys.executable, os.path.join(R, "tools/prep.py")], cwd=tmp)
for i in ids:
    rec = json.load(open(os.path.join(tmp, "out", f"{i:03d}.json")))
    rec["v"] = TAG
    json.dump(rec, open(f"textes/{i:03d}.json", "w"), ensure_ascii=False)
shutil.rmtree(tmp)
json.dump(ids, open("tools/lot_correction.json", "w"))
print("textes mis à jour :", len(ids), "| lot_correction.json :", ids)
