#!/usr/bin/env python3
"""Essai de voix : même extrait médical lu par plusieurs voix françaises (hommes et femmes)."""
import asyncio, json, os, subprocess
import edge_tts
VOIX = [("henri","fr-FR-HenriNeural"),("remy","fr-FR-RemyMultilingualNeural"),("antoine","fr-CA-AntoineNeural"),
        ("jean","fr-CA-JeanNeural"),("gaetan","fr-BE-GaetanNeural"),("vivienne","fr-FR-VivienneMultilingualNeural"),
        ("denise","fr-FR-DeniseNeural"),("ariane-actuelle","fr-CH-ArianeNeural")]
d = json.load(open("textes/000.json"))
ch = [c for c in d["chapters"] if c["key"] == "pts"][0]
text = ch["text"][:900].rsplit(". ", 1)[0] + "."
async def one(nom, v):
    raw = f"essai/voix-{nom}.raw.mp3"
    await edge_tts.Communicate(text, v, rate="-10%").save(raw)
    subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",raw,"-af","loudnorm=I=-14:TP=-1.0:LRA=9","-ar","24000","-ac","1","-b:a","48k",f"essai/voix-{nom}.mp3"])
    os.remove(raw); print("ok", nom, v, flush=True)
async def main():
    os.makedirs("essai", exist_ok=True)
    for n, v in VOIX:
        try: await one(n, v)
        except Exception as e: print("échec", n, v, e, flush=True)
asyncio.run(main())
