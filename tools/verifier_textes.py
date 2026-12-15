#!/usr/bin/env python3
"""Repère les défauts de lecture dans les textes des audios, AVANT la génération.
Usage : python3 tools/verifier_textes.py [ids...]   (par défaut : tools/lot_correction.json)
Contrôles : sigles restés en capitales, unités abrégées après un chiffre, barre oblique, « dose » sans z,
« plus » sans s là où il se prononce, Cushing non respelé, « par H », mots anglais courants, phrases trop longues.
Code de sortie 1 s'il reste des défauts bloquants."""
import json, re, sys, collections
ids = [int(x) for x in sys.argv[1:]] or json.load(open("tools/lot_correction.json"))
OK_CAPS = {"I", "II", "III"}
CHK = [
 ("sigle en capitales", re.compile(r"\b[A-Z]{2,}[0-9]*\b"), True),
 ("unité abrégée", re.compile(r"\d\s?(?:mg|µg|g|kg|mL|dL|L|h|j|UI|mmHg|mmol|cm|mm|min|bpm)\b"), True),
 ("barre oblique", re.compile(r"/"), True),
 ("« dose » sans z", re.compile(r"\bdoses?\b", re.I), True),
 ("« plus » sans s prononcé", re.compile(r"(?:(?<!plus )\b(?:ou|en|de|et)\s+plus\b(?!\s+(?:en plus|tôt|de|d’|d'|que|en|grand|petit|souvent|tard|fréquent|loin|haut|bas|fort|rapide)))|(?:\d\s+plus\s+\d)"), True),
 ("Cushing non respelé", re.compile(r"\bCushing\b"), True),
 ("nombre au singulier", re.compile(r"(?<![\d,])\b(?:[2-9]|\d{2,}|\d{1,3}(?: \d{3})+) (?:milligramme|gramme|kilo|millilitre|litre|heure|jour|comprimé|minute)\b"), True),
 ("lieu de la RDC lu avec « u »", re.compile(r"\b(?:Ituri|Kivu|Bandundu|Lualaba|Sankuru|Tshuapa|Kwilu|Uélé|Uele|Ubangi|Bukavu|Lubumbashi|Mbuji|Butembo|Bunia|Uvira|Kindu|Aru|Durba|Bulape|Yambuku|Lubero|Rutshuru|Djugu|Kamituga|Muanda|Bumba|Bundibugyo)\b"), True),
 ("« par H »", re.compile(r"\bpar [Hh]\b(?! [a-z]{1,2}\b)"), True),
 ("barre lue « ou » devant une durée (« fois ou j »)", re.compile(r"\bou (?:j|sem|min)\b|\bou h\b(?! [a-z]{1,2}\b)|\b(?:fois|carré|kilo|grammes?|milligrammes?|comprimés?|gouttes?|prises?|unités?) ou (?:jour|jours|heure|semaine|mois|an)\b"), True),
 ("mot anglais", re.compile(r"\b(?:and|the|with|of|for|without|score of|level|follow-up|screening)\b"), False),
]
LONG = 380
bad = collections.defaultdict(list); n = 0
for i in ids:
    r = json.load(open(f"textes/{i:03d}.json"))
    for c in r["chapters"]:
        t = c["text"]
        for nom, rx, _ in CHK:
            for m in rx.finditer(t):
                if nom == "sigle en capitales" and m.group(0) in OK_CAPS: continue
                bad[nom].append((i, c["key"], t[max(0, m.start()-40):m.end()+40]))
        for ph in re.split(r"(?<=[.!?])\s", t):
            if len(ph) > LONG: bad["phrase longue (avertissement)"].append((i, c["key"], f"{len(ph)} car. : {ph[:80]}"))
    n += 1
print("Fiches contrôlées :", n)
bloq = 0
for nom, lst in bad.items():
    b = next((x[2] for x in CHK if x[0] == nom), not nom.endswith("(avertissement)"))
    bloq += len(lst) if b else 0
    print(f"\n{nom} : {len(lst)}")
    for i, k, ex in lst[:15]: print(f"  {i:03d} [{k}] …{ex}…")
print("\nDéfauts bloquants :", bloq)
sys.exit(1 if bloq else 0)
