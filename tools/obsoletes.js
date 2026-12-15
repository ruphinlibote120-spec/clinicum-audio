#!/usr/bin/env node
// Repère les audios devenus obsolètes : la fiche a changé depuis que son audio a été fait.
// Même empreinte que l'application (claHash, FNV-1a sur le nom + toutes les lignes des sections).
// Usage : node tools/obsoletes.js <chemin vers www/index.html de Clinicum> [--ecrire]
//   sans --ecrire : affiche seulement la liste (rien n'est modifié) ;
//   avec --ecrire : écrit tools/obsoletes.json (fiches à refaire, leur contenu actuel et leur nouvelle empreinte).
// Ensuite : python3 tools/textes_maj.py (textes de lecture), python3 tools/verifier_textes.py (défauts de lecture),
// puis lancer le workflow « Audios correction ».
const fs = require('fs');
const html = process.argv[2], ecrire = process.argv.includes('--ecrire');
if (!html) { console.error('Usage : node tools/obsoletes.js <www/index.html> [--ecrire]'); process.exit(2); }
const H = fs.readFileSync(html, 'utf8');
const ligne = (nom) => { const L = H.split('\n').find(l => l.startsWith('var ' + nom + '=')); if (!L) throw new Error(nom + ' introuvable'); return L.slice(nom.length + 5).replace(/;\s*$/, ''); };
const SJD = JSON.parse(ligne('SJD'));
const SJL = Function('return ' + ligne('SJL'))();
const zw = s => String(s).replace(/[​‌]/g, '');
function claHash(r) {
  const parts = [zw(r[0])]; SJL.forEach(s => (r[4][s[0]] || []).forEach(l => parts.push(zw(l))));
  let h = 0x811c9dc5; for (const b of Buffer.from(parts.join('\n'), 'utf8')) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; }
  return ('00000000' + h.toString(16)).slice(-8);
}
const IX = JSON.parse(fs.readFileSync('audio/index.json', 'utf8'));
const obs = [], renommes = [], sans = [];
SJD.forEach((r, i) => {
  const e = IX[String(i)];
  if (!e) { sans.push(i); return; }
  if (e.name !== r[0]) renommes.push(i);            // l'ordre des fiches a changé : à traiter à la main
  else if (e.h2 !== claHash(r)) obs.push(i);
});
console.log('Fiches dans l’application :', SJD.length, '| avec audio :', Object.keys(IX).length);
console.log('Audios obsolètes (fiche modifiée) :', obs.length);
obs.forEach(i => console.log('  ' + String(i).padStart(3, '0') + '  ' + SJD[i][0]));
if (renommes.length) { console.log('ATTENTION, nom différent à la même place (ordre changé ?) :', renommes.join(', ')); }
console.log('Fiches sans audio publié :', sans.length);
if (!ecrire || renommes.length) process.exit(renommes.length ? 1 : 0);
const out = { ids: obs, sujets: {}, h2: {} };
for (const i of obs) { out.sujets[i] = SJD[i].slice(0, 5); out.h2[i] = { name: SJD[i][0], h2: claHash(SJD[i]) }; }
fs.writeFileSync('tools/obsoletes.json', JSON.stringify(out));
console.log('Écrit : tools/obsoletes.json (' + obs.length + ' fiches). Suite : python3 tools/textes_maj.py');
