# Rubine — têtes interchangeables, 12 novembre 2026

L’utilisateur a autorisé les étapes 1 à 5 sans pauses de validation. Les images de faces sont livrées pendant le travail.

## Préparation

- GLB : sources intactes sous `ArtSource/RefontePersonnages/Rubine/Mood`.
- Blender préparé : `Rubine_Moods_Runtime_Review.blend`, scène `Rubine · humeurs interchangeables`, images 1 à 7 : neutre, blink fermé, fatigue, peur, douleur, sourire original, mort aux yeux fermés.
- Le sourire original est prélevé sur une copie de la scène FBX originale. La mort réutilise la tête blink fermée, maintenue ; aucune nouvelle expression de mort sculptée ni griffure créée.
- FBX et images Unity : `Assets/QualityReview/RubineMoods`. Images originales extraites sans réencodage, avec empreintes et dimensions dans `manifest.json`. Facteurs PBR relus directement dans les GLB. Aucun allègement supplémentaire.
- Le premier montage `Rubine_Mood_Tetes_Variantes_Review.blend` est dépassé : il conservait des bustes complets et des transformations de liaison incorrectes.

## Assemblage Unity

Menu `Mère-grand → Validation graphique → 10 — Rubine · humeurs`, scène `Assets/QualityReview/RubineMoods/Validation_Rubine_Humeurs.unity`.

`RubineMoodReview.cs` assemble par code le rig exporté, les matériaux natifs et les clips fournis de locomotion, ramassage et chute `Strangled_and_Fall_Forward`. `RubineMoodController` active un seul renderer de tête, priorité mort, douleur, peur, fatigue, sourire puis clignement. Le clignement Unity est un échange bref de tête fermée ; l’ouverture de paupières du prototype Blender précédent reste conservée dans son fichier séparé.

Le contrôleur reçoit vie, endurance, menace visible, dégâts et satisfaction. `DomainePrototype.RubineMoods.cs` raccorde les signaux existants si un composant facial est présent sur Rubine. Il ne remplace pas le personnage de la carte précédente. Le Loup doit déjà être révélé pour provoquer la peur. Les boutons de la scène isolée permettent d’inspecter chaque variante.

## Vérification et coût

Vérifications exécutées dans `.tmp/flat-review-unity`, copie isolée, en arrière-plan. Première vérification : 175 images moteur distinctes, mouvement de cuisse 55,45°, trois fruits collectés et huit changements d’état. Journal `.tmp/rubine-moods-unity.log`, marqueur `RUBINE_MOOD_VERIFY_OK`. Une exception d’indexation `UnityEditor.Search` préexistante est distincte de ces contrôles.

La vérification finale avec facteurs PBR natifs a réussi sur 240 images. Le contrôle prolongé jusqu’à la fin de la chute et à la reprise a également réussi : `.tmp/rubine-moods-unity-death.log`, marqueur `RUBINE_MOOD_VERIFY_OK states=8 legMotion=100,9416 pickups=3 frames=463`. Le rendu final de chute `unity-441-Dead.png` montre le personnage au sol ; il a été examiné. La scène vérifiée est recopiée dans le projet principal. Le personnage de l’ancienne carte n’est pas remplacé : le raccord aux événements y est optionnel tant que le nouveau composant n’y est pas installé.

Géométrie : corps 7 664 ; neutre 95 865 ; blink 812 861 ; fatigue 922 420 ; peur 1 333 608 ; douleur 862 470 ; sourire 6 062 ; mort 812 861 triangles. Une tête visible à la fois, toutes les ressources restent stockées. 18 images uniques, 130,49 Mio de fichiers, environ 912 Mio en RGBA non compressé sans mipmaps. Cette estimation n’est pas une mesure GPU ni un test téléphone. Aucun budget mobile final validé.

## Fichiers créés ou modifiés pendant cette étape

- `tools/unity/review_rubine_fear_attachment.py`, `build_rubine_mood_runtime.py`, `rubine_mood_material_factors.py`.
- `Assets/RubineMoodController.cs`, `RubineMoodReviewControls.cs`, `Editor/RubineMoodReview.cs`, `DomainePrototype.RubineMoods.cs`.
- `Assets/RubineLocomotionMotor.cs` : lecture du clip de chute et arrêt du mouvement pendant l’état mort.
- `Assets/DomainePrototype.cs` : appel du raccord optionnel des états.
- `Assets/QualityReview/RubineMoods` : FBX, images natives, manifeste, matériaux, scène et métadonnées.
- `ArtSource/RefontePersonnages/Rubine/Mood/Rubine_Peur_Raccord_Review.blend`, `raccord-peur.json`, `Rubine_Moods_Runtime_Review.blend`.
- Rendus réels dans `output/previews/personnages-refonte/rubine/mood` : peur face/trois quarts ; fatigue, douleur, sourire et yeux fermés ; captures Unity `unity-*.png`.
- Ce document et `idée_codex.md`.
