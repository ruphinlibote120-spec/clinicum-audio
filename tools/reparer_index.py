#!/usr/bin/env python3
"""Répare audio/index.json à partir de ce qui est réellement publié :
1) ajoute l'entrée de chaque fiche dont les fichiers audio existent mais qui manque dans l'index (lots qui se sont écrasés) ;
2) remet dans chaque entrée l'empreinte 'h2' actuelle (tools/h2.json), celle que l'application compare à la fiche.
Ne touche à aucun fichier audio."""
import json, os, subprocess, sys
idx_path = "audio/index.json"
idx = json.load(open(idx_path))
H2 = json.load(open("tools/h2.json"))
VTAG = (json.load(open("tools/voice.json")) if os.path.exists("tools/voice.json") else {}).get("tag", "")
def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())
ajout, maj, manque = [], [], []
for d in sorted(x for x in os.listdir("audio") if x.isdigit()):
    fid = int(d); k = str(fid)
    if k in idx: continue
    r = json.load(open(f"textes/{fid:03d}.json"))
    info, ok = [], True
    for i, c in enumerate(r["chapters"]):
        f = f"audio/{d}/{i:02d}-{c['key']}.mp3"
        if not os.path.exists(f): ok = False; break
        info.append({"key": c["key"], "title": c["title"], "file": os.path.basename(f), "sec": round(dur(f), 1), "bytes": os.path.getsize(f)})
    if not ok: manque.append(fid); continue
    tag = r.get("v", VTAG)
    idx[k] = {"name": r["name"], "hash": r["hash"], "h2": H2[k]["h2"], **({"v": tag} if tag else {}), "chapters": info,
              "sec": round(sum(x["sec"] for x in info), 1), "bytes": sum(x["bytes"] for x in info)}
    ajout.append(fid)
for k, e in idx.items():
    if k in H2 and e.get("h2") != H2[k]["h2"]:
        e["h2"] = H2[k]["h2"]; maj.append(int(k))
json.dump(idx, open(idx_path, "w"), ensure_ascii=False, indent=0)
print("entrées ajoutées:", len(ajout), ajout[:3], "...", ajout[-3:] if ajout else "")
print("empreintes h2 remises à jour:", sorted(maj))
print("fichiers incomplets (non ajoutés):", manque)
