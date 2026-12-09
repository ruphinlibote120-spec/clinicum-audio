#!/usr/bin/env python3
"""Essai de prononciation (voix Ariane) : « plus » avec s prononcé, « dose » avec z. Un fichier par mot, 4 variantes numérotées."""
import asyncio, json, os, subprocess
import edge_tts
VC = json.load(open("tools/voice.json")) if os.path.exists("tools/voice.json") else {}
VOICE = VC.get("voice") or "fr-CH-ArianeNeural"
RATE = VC.get("rate") or "+0%"
TESTS = {
 "plus": ["plus", "pluss", "plusse", "pluce"],
 "dose": ["dose", "doze", "dôze", "dauze"],
}
PHR = {
 "plus": ["Ceftriaxone {w} métronidazole pendant sept jours.", "Chez l'enfant de cinq ans ou {w}, et en {w} de la fièvre."],
 "dose": ["La {w} est de vingt milligrammes par kilo, en une {w} par jour.", "En cas de sur{w}, surveiller; les {w}s sont espacées."],
}
async def main():
    os.makedirs("essai", exist_ok=True)
    for nom, variantes in TESTS.items():
        parts = []
        for k, w in enumerate(variantes, 1):
            ph = " ".join(p.replace("{w}", w) for p in PHR[nom])
            parts.append(f"Variante {['un','deux','trois','quatre'][k-1]}. {ph}")
        text = " ... ".join(parts)
        raw = f"essai/pron-{nom}.raw.mp3"
        await edge_tts.Communicate(text, VOICE, rate=RATE).save(raw)
        subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",raw,"-af","loudnorm=I=-14:TP=-1.0:LRA=9","-ar","24000","-ac","1","-b:a","48k",f"essai/pron-{nom}.mp3"])
        os.remove(raw); print("ok", nom, flush=True)
asyncio.run(main())
