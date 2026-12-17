# Clinicum — audios

Dépôt réservé aux fichiers audio de lecture des sujets médicaux de l'application Clinicum.
Il ne contient aucun dossier patient, aucun secret et aucun code de l'application.

Contenu indicatif, à vérifier avant tout usage clinique.

## Animations anatomiques (dossier `animations/`)

Vidéos MP4 pédagogiques (720×1280, 20 images/s) des signes, manœuvres et réflexes du dictionnaire médical de Clinicum.
`animations/index.json` liste les vidéos publiées (identifiant, terme, taille, durée, statut). L'application les télécharge à la demande et les conserve sur le téléphone.
Aucun dossier patient, aucun secret, aucun code de l'application. Schémas pédagogiques : à valider médicalement avant tout usage clinique.

## Visualisation 3D (dossier `visualisation3d/`)

Modèles 3D du corps humain (squelette, 247 pièces nommées en français) pour la rubrique « Visualisation 3D » de Clinicum : téléchargés en bloc, conservés sur le téléphone, affichés sans connexion.
Source : BodyParts3D, © DBCLS (Japon), licence CC BY 4.0 ; simplifiés, compressés et traduits. Détails et format : `visualisation3d/LISEZMOI.md`.

## Illustrations médicales (dossier `illustrations/`)

Figures pédagogiques (JPEG qualité 95, résolution d’origine BioRender : 1024 px de large ; le partogramme est dessiné par code en 2048 px) affichées dans les fiches des sujets médicaux.
`illustrations/index.json` liste les figures publiées (identifiant, titre, sujet, fichier, taille, dimensions). L'application les télécharge à la demande (écran « Téléchargements ») et les conserve sur le téléphone ; les fiches affichent alors la version haute qualité, même sans connexion.
Illustrations créées avec BioRender (sauf le partogramme, dessiné par code), légendes en français ; schémas simplifiés à faire relire par un spécialiste avant tout usage clinique.

## Audios devenus obsolètes (fiche modifiée)

À relancer après chaque lot d'enrichissement des fiches :
1. `node tools/obsoletes.js <chemin>/www/index.html` : liste les fiches dont le texte a changé depuis leur audio (même empreinte que l'application) ; avec `--ecrire`, prépare `tools/obsoletes.json`.
2. `python3 tools/textes_maj.py` : met à jour `tools/sujets.json`, `tools/h2.json`, `textes/NNN.json` et `tools/lot_correction.json` pour ces fiches seulement.
3. `python3 tools/verifier_textes.py` : repère les défauts de lecture (sigles, unités, « dose », « plus », Cushing, nombres, phrases longues) avant la génération.
4. Lancer le workflow « Audios correction » (voix Ariane) : l'application propose ensuite la mise à jour de chaque audio.
