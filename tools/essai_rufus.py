#!/usr/bin/env python3
"""Essai Rufus : réponse sur la vincristine, avant (sigles épelés) et après (sens des sigles dits)."""
import asyncio, os, subprocess
import edge_tts
V = "fr-FR-HenriNeural"
DEBUT = "Voici ce que disent mes fiches sur la vincristine, ses indications. "
FIN = " Ce sont des doses indicatives, d'après les fiches : vérifiez sur la notice du produit utilisé avant de prescrire."
AVANT = DEBUT + ("Leucémie aiguë lymphoblastique, en induction. Lymphomes, C H O P, C O P P. Lymphome de Burkitt, tumeur de Vilms, "
  "rhabdomyosarcome, neuroblastome, myélome, sarcome de Kaposi. Purpura thrombopénique réfractaire, usage spécialisé.") + FIN
APRES = DEBUT + ("Alors, la vincristine est d'abord utilisée dans la leucémie aiguë lymphoblastique, pendant la phase d'induction. "
  "On la retrouve ensuite dans les lymphomes, avec deux associations de chimiothérapie. "
  "La première réunit le cyclophosphamide, la doxorubicine, la vincristine et la prednisone. "
  "La seconde réunit le cyclophosphamide, la vincristine, la procarbazine et la prednisone. "
  "Voilà pour les lymphomes. Elle sert aussi dans le lymphome de Burkitt, la tumeur de Vilms, le rhabdomyosarcome, "
  "le neuroblastome, le myélome et le sarcome de Kaposi. "
  "Enfin, dans le purpura thrombopénique réfractaire, mais c'est un usage spécialisé.") + FIN
async def one(nom, text):
    raw = f"essai/{nom}.raw.mp3"
    await edge_tts.Communicate(text, V, rate="-10%").save(raw)
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",raw,"-af","loudnorm=I=-14:TP=-1.0:LRA=9","-ar","24000","-ac","1","-b:a","48k",f"essai/{nom}.mp3"])
    os.remove(raw); print("ok", nom, flush=True)
TXT = ("Non, pas de sel en excès chez un hypertendu. Voilà l'essentiel. Le sel retient l'eau dans le corps, "
  "le volume de sang augmente, et la tension monte. On conseille donc moins de cinq grammes de sel par jour, "
  "soit environ une petite cuillère à café, en comptant le sel caché dans les aliments préparés et les bouillons. "
  "Alors, en pratique : saler très peu à la cuisson, ne pas resaler à table, et goûter avant de saler. "
  "Ce sont des repères généraux : adaptez-les au patient, surtout s'il a une insuffisance rénale ou cardiaque.")
async def main():
    os.makedirs("essai", exist_ok=True)
    await one("rufus-henri-sel", TXT)
asyncio.run(main())
