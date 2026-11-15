# Rubine : réparation et pose de piège avec `dig` — 13 novembre 2026

## Sources conservées

Le clip `dig` provient du FBX animé fourni `Rubine_Nouvelles_Animations.fbx`. Le personnage reste le dérivé actuel `Rubine_Cape_Cou_Animee.fbx`, issu du GLB utilisateur. Aucun ancien personnage ni ancien décor n'a été réimporté. La scène active d'essai est `Assets/Refonte/Essai_Rubine_Jouable.unity`.

La logique de référence se trouve encore dans `DomainePrototype.Day.cs` (réparation de 3 s et jauge) et `DomainePrototype.Traps.cs` (Barrage, Plantes, Bain glacé, Billes, espacement des pièges). Ces anciens scripts sont conservés ; le nouvel essai utilise `NewRubineWorkGameplay.cs` pour raccorder leurs règles au nouveau modèle. Le cylindre de réparation et le disque du piège sont des repères techniques neutres, pas des propositions de design final. Les dégâts causés au Loup par les pièges attendent la reconstruction de son gameplay dans la nouvelle carte.

## Essai jouable

- Approcher Rubine du repère blanc puis appuyer sur **R** ou « Réparer » : `dig` s'exécute durant 3 s, avec une jauge en pourcentage. La réparation ne démarre pas la nuit.
- Appuyer sur **1, 2, 3 ou B** pour poser respectivement Barrage, Plantes, Bain glacé ou Billes : `dig` s'exécute durant 2 s, puis le repère apparaît devant Rubine. Un type déjà posé ou un placement trop proche d'un autre piège ou de la réparation est refusé.
- La torche se range pendant le travail puis revient à son état précédent. Le retour à la pose de repos est fondu sur 0,2 s.

## Contrôle

`RUBINE_WORK_OK repairGauge=True repairComplete=True trapPlaced=True` dans Unity en arrière-plan. Les captures `output/previews/personnages-refonte/rubine/travail/dig-060.png`, `dig-135.png` et `dig-175.png` montrent la réparation, la pose et son résultat. Les pieds observés restent au-dessus du sol ; la cape n'a pas de déchirure visible. Les contrôles `RUBINE_CAPE_MOTION_OK`, `RUBINE_PLAYABLE_VERIFY_OK` et `NEW_RUBINE_ACTIONS_OK` passent après le raccordement. Build Windows : `output/builds/Rubine-Essai/Rubine-Essai.exe`.

La préparation Blender `ArtSource/RefontePersonnages/RubineNouvelle/Rubine_Dig_Review.blend` applique le clip fourni au nouveau rig. Les vues `dig-blender-024.png` et `dig-blender-048.png` sont réellement rendues dans Blender. La vidéo `output/previews/personnages-refonte/rubine/travail/rubine-dig-blender.avi` contient 72 images réellement rendues dans Blender, à 24 images/s ; Blender l'a relue et a confirmé les 72 images.

## Animations repérées pour la suite

Le nouveau FBX contient `swim` pour la mare. Les sources sauvegardées contiennent `Carry_Heavy_Object_Walk_inplace` pour porter un objet et `Push Start.fbx` pour la poussée ; la traction demandée nécessitera une adaptation ou un geste nouveau après examen de ces mouvements. `Knock_Down_1.fbx` et `Strangled_and_Fall_Forward.fbx` sont des candidats à examiner pour l'obstacle et la chute. Le saut `Jumping Up.fbx` est un saut vertical ; aucun saut en longueur validé n'a encore été raccordé. Les futurs cadavres de Rubine seront examinés lorsqu'ils seront fournis, sans substitut graphique créé ici.

Statut : réparation et pose proposées à la validation visuelle ; nage, port/traction, obstacle/chute et système de vie/endurance/frigo restent des étapes distinctes selon `AGENTS.md`.

## Fichiers de cette étape

Modifiés : `Assets/NewRubineActions.cs`, `Assets/RubineLocomotionMotor.cs`, `Assets/Editor/NewRubinePlayableReview.cs`, `Assets/Refonte/Essai_Rubine_Jouable.unity`, `idée_codex.md`. Créés : `Assets/NewRubineWorkGameplay.cs`, `Assets/Editor/RubineDigPoseReview.cs`, `ArtSource/RefontePersonnages/RubineNouvelle/Rubine_Dig_Review.blend`, `tools/unity/render_rubine_dig_blender.py`, `tools/unity/render_rubine_dig_video_frames.py`, ce document. `tools/unity/pack_rubine_cape_avi.py` et `tools/unity/check_cape_avi.py` ont été adaptés pour vérifier la vidéo AVI. Le build et les aperçus sous `output/` ont été actualisés. Sources GLB, textures natives et FBX d'animations inchangés.
