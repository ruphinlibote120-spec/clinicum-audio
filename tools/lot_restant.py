#!/usr/bin/env python3
"""Compte les fiches du lot dont l'audio n'est pas encore à jour (index : même hash et même v que textes/NNN.json).
Usage : python3 tools/lot_restant.py [tools/lot_correction.json]  → affiche le nombre restant."""
import json, os, sys
lot = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'tools/lot_correction.json'))
ids = lot.get('ids', lot) if isinstance(lot, dict) else lot
ix = json.load(open('audio/index.json'))
n = 0
for i in ids:
    p = 'textes/%03d.json' % int(i)
    if not os.path.exists(p):
        continue
    t = json.load(open(p)); e = ix.get(str(i), {})
    if not (e.get('hash') == t.get('hash') and e.get('v') == t.get('v')):
        n += 1
print(n)
