# Cape dorsale de Rubine — aperçu du 13 novembre 2026

Le modèle fourni `ArtSource/RefontePersonnages/RubineNouvelle/Rubine_3D.glb` reste intact. Sa couleur 8K et ses autres images natives sont réutilisées sans réencodage ni allègement.

## Fichiers préparés et assemblage

- `ArtSource/RefontePersonnages/RubineNouvelle/cape-face-selection.json` : sélection contrôlée du pan de cape dorsal, 2 224 faces sur 18 975. La capuche et le col restent dans le corps. Les fragments proches des poignets ont été écartés.
- `ArtSource/RefontePersonnages/RubineNouvelle/Rubine_Cape_Dos_Animee.blend` : copie Blender préparée, avec corps et cape dorsale séparés, matériaux et UV sources, forme `Cape_Soulevee` et animation de démonstration. Le haut de la cape garde les poids de la jonction d'origine ; le bas est lié au torse pour ne plus suivre directement les jambes ou les bras.
- `Assets/Refonte/RubineNouvelle/Rubine_Cape_Dos_Animee.fbx` : export dérivé pour Unity. Ce n'est pas le GLB source ni une nouvelle texture. L'avatar Humanoid et la forme de cape ont été reconnus par Unity.
- `Assets/NewRubineCapeMotion.cs` : pilote la forme de cape par la vitesse, avec un léger flottement et un retour amorti à l'arrêt. Aucun ancien design graphique n'est réintroduit.
- `Assets/Editor/NewRubineImporter.cs`, `Assets/Editor/NewRubinePlayableReview.cs`, `Assets/Editor/RubinePlayableReview.cs` et `Assets/Refonte/Essai_Rubine_Jouable.unity` : import, assemblage et contrôle de la nouvelle version jouable.
- `tools/unity/prepare_rubine_cape.py` et `tools/unity/render_rubine_cape_video.py` : préparation et rendu reproductibles en arrière-plan.

## Contrôle visuel et jouable

- Blender : `output/previews/personnages-refonte/rubine/cape/` contient les vues repos/soulevée de dos et de profil, une vue de face et `rubine-cape-dos-blender.mp4` (40 images réellement rendues dans Blender, répétées sur cinq secondes).
- Unity : `output/previews/interface/rubine-jouable/frame-080.png` montre le sprint et `frame-114.png` l'arrêt. Le premier essai avait des pointes à la jonction d'épaule ; les poids du haut ont été corrigés puis les images ont été revues.
- Vérifications : `NEW_RUBINE_ACTIONS_OK`, `RUBINE_CAPE_MOTION_OK sprintLift=True idleSettle=True`, `RUBINE_PLAYABLE_VERIFY_OK` et `RUBINE_WINDOWS_BUILD_OK`. Build à `output/builds/Rubine-Essai/Rubine-Essai.exe` avec son dossier `_Data`.

Cette première animation est une déformation contrôlée du pan dorsal, pas une simulation physique complète du tissu. Le soulèvement reste volontairement discret. **Statut : attente de validation visuelle avant d'étendre les mouvements de la cape.**

## Extension sous le cou — 13 novembre 2026


L'utilisateur a validé la première cape, puis demandé un soulèvement de toute la cape jusqu'au cou. La nouvelle copie Blender `Rubine_Cape_Cou_Animee.blend` part du maillage dorsal déjà séparé et garde son bord supérieur fixé juste sous le cou. La déformation progresse sans seuil brusque jusqu'au bas ; l'ancienne copie reste disponible. Le nouveau FBX dérivé est `Assets/Refonte/RubineNouvelle/Rubine_Cape_Cou_Animee.fbx`. Le contrôle Unity augmente l'effet en course et lors des sauts, puis l'amortit à l'arrêt. Voir les aperçus de dos/profil dans `output/previews/personnages-refonte/rubine/cape-cou/` et la vidéo Blender `rubine-cape-cou-blender.avi`. Vérifications Unity : `RUBINE_CAPE_MOTION_OK` et `RUBINE_PLAYABLE_VERIFY_OK`. Statut : nouvelle ampleur proposée à validation.

## Couverture du dos pendant les animations — 13 novembre 2026

L'image `dig-060.png` fournie par l'utilisateur montrait une ouverture sous la cape. L'examen des poids a révélé que son haut suivait surtout les os des bras. Pendant `dig` et les autres gestes, ce bord quittait le dos. La copie Blender `Rubine_Cape_Couvrante.blend` réattribue ces poids au torse ; `Rubine_Cape_Fermee.blend` prolonge la jonction sous la capuche. Le FBX effectivement assemblé dans `Assets/Refonte/Essai_Rubine_Jouable.unity` est désormais `Assets/Refonte/RubineNouvelle/Rubine_Cape_Fermee.fbx`. Le GLB original, les animations fournies, les UV et les images natives restent inchangés. Aucune doublure supplémentaire n'est utilisée.

Contrôle visuel : `output/previews/personnages-refonte/rubine/travail/dig-060.png` montre le dos couvert pendant la réparation ; `output/previews/interface/rubine-jouable/frame-080.png` montre la course dans Unity. Les vidéos `output/previews/personnages-refonte/rubine/cape-fermee/rubine-cape-dig-blender.avi` et `rubine-cape-course-blender.avi` contiennent chacune 16 images réellement rendues et relues dans Blender. Les vues de profil montrent encore le côté du personnage lorsque la cape se soulève, mais la grande ouverture dorsale de l'image signalée n'est plus présente. Contrôles Unity : `RUBINE_WORK_OK`, `RUBINE_CAPE_MOTION_OK`, `RUBINE_PLAYABLE_VERIFY_OK`, `NEW_RUBINE_ACTIONS_OK` et `RUBINE_WINDOWS_BUILD_OK`. Statut : correction à valider visuellement avant de commencer la nage ou le port/traction.
