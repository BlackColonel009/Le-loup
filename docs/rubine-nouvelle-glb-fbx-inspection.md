# Nouvelle Rubine — inspection des sources GLB et FBX

12 novembre 2026. Sources nouvelles reçues dans `C:/Users/hp/Downloads/new perso/perso` : `GLB/Rubine_3D.glb` et `fbs/Rubine_fbx.zip`. Copies intactes dans `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineNouvelle/`. Le JSON `source-files.json` conserve tailles et SHA-256. Rien n'a remplacé la Rubine jouable dans Unity.

## GLB : apparence et rig

`Rubine_3D.glb` contient un personnage skinné à un squelette de 65 os, avec les cinq chaînes de doigts de chaque main (40 nœuds nommés doigts, extrémités incluses). La main possède pouce, index, majeur, annulaire et auriculaire avec os proximaux, intermédiaires et distaux. Aucun clip d'animation n'est embarqué dans ce GLB. Le maillage principal importé dans Blender compte 22 369 sommets ; un objet auxiliaire `Icosphere` de 42 sommets est également présent et doit être examiné avant intégration. Sa texture couleur native est en 4096×4096 ; normale et RM en 2048×2048. Ces résolutions diffèrent de la couleur 8K de l'ancienne Rubine et doivent être conservées telles que fournies, sans réencodage.

## FBX : animations

Le ZIP contient un FBX animé, les images d'origine et des cartes de matériaux. Le FBX s'importe avec un maillage de 9 488 sommets et un rig de 67 os. Il porte neuf actions : `afraid` (1–63), `agree` (1–97), `climb` (1–84), `defeat_03` (1–134), `dig` (1–394), `dive` (1–66), `run` (1–31), `swagger` (1–89), `swim` (1–138). Les noms décrivent les clips ; leur qualité visuelle sur Rubine n'est pas encore validée.

Les 65 os du GLB existent dans le FBX avec les mêmes noms et la même hiérarchie. Le FBX ajoute `Left_Eye` et `Right_Eye`. Leurs positions de repos sont exprimées selon des axes importés différemment dans Blender : pour les os comparés, `(x, y, z)` du GLB correspond à `(y, −x, z)` dans le FBX. Il faut donc transférer les actions avec la conversion de repère, et non coller directement les rotations numériques. Les deux maillages diffèrent : utiliser l'apparence du GLB et les actions du FBX après vérification, sans remplacer la géométrie du GLB par celle du FBX.

Les 18 anciennes animations et les autres mouvements ont déjà été conservés dans `ArtSource/AnimationsSauvegardeesRubine/`. Une fois la nouvelle Rubine choisie comme base, transférer d'abord une marche et une action à doigts, inspecter le rendu, puis adapter les autres clips par étapes. Les expressions faciales restent un sujet séparé.

Inventaire technique complet : `ArtSource/RefontePersonnages/RubineNouvelle/inspection.json`.
