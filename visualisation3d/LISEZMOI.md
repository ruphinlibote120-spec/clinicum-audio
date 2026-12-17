# Visualisation 3D de Clinicum

Modèles 3D du corps humain téléchargés en bloc par la rubrique « Visualisation 3D » de l'application, puis conservés sur le téléphone.

## Contenu

- `squelette.c3d` : squelette humain, 247 pièces (os, dents, cartilages costaux), noms en français, rangées par région.
- `index.json` : liste des paquets publiés (identifiant, titre, fichier, taille en octets, nombre de pièces, empreinte SHA-1).

## Source et licence

Modèles 3D : **BodyParts3D**, © The Database Center for Life Science (DBCLS, Japon), licence Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/.

Modifications faites pour Clinicum : sélection des pièces du squelette, simplification des maillages (environ 60 % des triangles conservés), quantification et compression (meshoptimizer), noms traduits en français avec les anciens noms usuels.

Crédit dans l'application : icône Clinicum — By Dr Ruphin LIBOTE MAETA ; Modèles 3D : BodyParts3D, © DBCLS (Japon), licence CC BY 4.0.

## Format `.c3d`

1. 4 octets : longueur L de l'en-tête (entier non signé, petit-boutiste).
2. L octets : en-tête JSON (UTF-8) : `q.m` (minimum x, y, z en mm), `q.s` (pas de quantification en mm), `p` (pièces : `id`, `n` nom, `a` ancien nom, `r` région, `vc` sommets, `ic` indices, `is` taille d'un indice, `vo`/`vl` et `io`/`il` position et longueur des données après l'en-tête).
3. Données : positions Uint16 x 4 (encodeVertexBuffer, 8 octets) et indices de triangles (encodeIndexBuffer) de chaque pièce.

Axes : millimètres, Z vers le haut, face antérieure vers −Y, gauche du patient vers +X.

Schémas pédagogiques : l'anatomie réelle varie d'une personne à l'autre.
