# Nouvelle Rubine jouable — contrôle du 12 novembre 2026

## Sources et assemblage

- Source du personnage : `ArtSource/RefontePersonnages/RubineNouvelle/Rubine_3D.glb`. Copie et textures natives intactes. Le FBX préparé `Assets/Refonte/RubineNouvelle/Rubine_Nouvelle_Rig.fbx` provient de ce GLB ; l'Icosphere annexe n'est pas utilisée.
- Source des clips supplémentaires : `ArtSource/RefontePersonnages/RubineNouvelle/Rubine_fbx.zip`. Le FBX d'animations a été copié dans `Assets/Refonte/RubineNouvelle/Rubine_Nouvelles_Animations.fbx`. Son maillage différent n'est pas affiché.
- Pose d'attente fournie ensuite : `ArtSource/RefontePersonnages/RubineNouvelle/move_wait.glb`, copiée sans modification depuis le fichier utilisateur. Son clip `wait` de 144 images est préparé dans `Assets/Refonte/RubineNouvelle/Rubine_Attente.fbx` ; le maillage de ce second fichier n'est pas affiché.
- Scène assemblée par scripts Unity : `Assets/Refonte/Essai_Rubine_Jouable.unity`. Copie préalable de la scène à `ArtSource/RefontePersonnages/RubineNouvelle/AvantRemplacement/Essai_Rubine_Jouable_ancienne.unity`.
- Les matériaux du personnage utilisent les trois images extraites du GLB sans réencodage, avec import Unity non compressé. Aucun ancien design graphique n'est réintroduit.

## Actions

| Action | Clip / commande | État |
|---|---|---|
| Marcher, courir | `Walking`, `run` ; analogue | Testés dans Unity |
| Ralentir, arrêter, reprendre | `Run_to_Walk_Transition` fond vers `wait` ; relâcher/reprendre l'analogue | Testés dans Unity ; Rubine se tient droite à l'arrêt |
| Demi-tour | `RunningToTurn` | Relié au moteur de locomotion |
| Porter et lever la torche | Bras gauche et doigts du nouveau rig ; bouton « Torche [T] » | Manche recentré entre pouce et index ; gros plan Unity produit ; flamme source encore sombre |
| Monter sur le tronc de transport debout | `climb` ; bouton « Monter / sauter [E] » près du tronc | Tronc d'essai à 1,30 m ; capture Unity produite |
| Se tenir debout sur le bord | `wait` pendant 1 seconde après la montée | Capture Unity produite ; transition de pose adoucie |
| Sauter dans le creux | `JumpingUp` après la pause debout | Capture Unity produite |
| Vidéos de transport et sortie du second tronc | `teleportation_journey.mp4` de jour, `teleportation_night.mp4` de nuit, puis `JumpingUp` | Deux clips fournis intégrés et affichés dans Unity ; sortie après lecture |
| Travail de jour : lanternes, pièges, réparations | `dig` via `BeginDayWork` | Point d'entrée vérifié ; tâches de carte à relier |

Les deux vidéos fournies sont assignées aux champs `DayTransportVideo` et `NightTransportVideo` du composant `NewRubineActions`. Le mode est choisi avant l'entrée dans le tronc. Dans la scène d'essai, le bouton « Mode : Jour/Nuit » ou la touche N permet de vérifier les deux variantes ; `SetNight(bool)` est le point de raccord au futur système de journée/nuit de la carte refondue. Le clip de jour dure 10 secondes selon Unity. Rubine surgit du second tronc à la fin naturelle de la vidéo. La sortie n'est pas une scène de glissade animée par Unity.

## Vérification

- Unity en arrière-plan : `RUBINE_PLAYABLE_VERIFY_OK pointerWalk=1,333333 pointerRun=3,2 release=True pause=True return=True`.
- Unity en arrière-plan : `NEW_RUBINE_ACTIONS_OK torch=True climb=True stand=True jumpIn=True dayVideo=True nightVideo=True jumpOut=True dayDig=True fingers=15`.
- Build Windows : `RUBINE_WINDOWS_BUILD_OK` ; scènes dans l'ordre accueil, essai Rubine, salon. Fichier `output/builds/Rubine-Essai/Rubine-Essai.exe` et son dossier `_Data`.
- Captures : `output/previews/personnages-refonte/rubine/nouvelle/torche.png`, `montee.png`, `saut.png`, `dig-jour.png` ; marche/course : `output/previews/interface/rubine-jouable/`.
- Nouveau contrôle : `repos.png` et `prise-detail.png` dans le dossier d'aperçus de la nouvelle Rubine ; les images `frame-090.png`, `frame-100.png` et `frame-114.png` du dossier interface montrent course, ralentissement et arrêt droit. Le test analogue et le build Windows ont été rejoués après ces changements.

Le contrôle visuel de la torche confirme des doigts au contact du manche avec le bras écarté. L'utilisateur doit encore valider leur forme et leur serrage. La flamme 3D fournie reste sombre ; option proposée : une planche d'images 2D transparentes animée au bout de la torche avec lumière vacillante, sans remplacer le manche 3D ni réduire les textures fournies.

## Correction de la prise — 13 novembre 2026

Après le retour de l'utilisateur, la flexion des phalanges a été déplacée vers le bon axe local. Les doigts se replient désormais autour du manche plutôt que de descendre parallèlement à celui-ci. Le point du manche reste entre pouce et index. Contrôle visuel Unity : `prise-detail.png` (face), `prise-cote.png` (côté) et `prise-course.png` (déplacement), dans `output/previews/personnages-refonte/rubine/nouvelle/`. `NEW_RUBINE_ACTIONS_OK` et `RUBINE_WINDOWS_BUILD_OK` après correction. Fichiers modifiés : `Assets/NewRubineActions.cs`, `Assets/Editor/NewRubinePlayableReview.cs`, `Assets/Refonte/Essai_Rubine_Jouable.unity` et ce document. Sources graphiques et animations non modifiées. Statut : attente de validation visuelle de la prise.

Correction suivante de l'utilisateur : la vue de côté montrait encore les quatre doigts du mauvais côté. L'avant-bras est désormais tourné pour placer les quatre doigts à droite et le pouce à gauche sur cette vue. Le manche est recentré dans la paume ; la rotation de prise est adoucie. Les nouveaux `prise-detail.png`, `prise-cote.png` et `prise-course.png` remplacent les aperçus précédents. La scène et le build Windows ont été actualisés après vérification. Statut : attente de validation du nouvel aperçu.

## Deux troncs et transition vidéo — 13 novembre 2026

À la demande de l'utilisateur, Rubine grimpe, se tient debout une seconde sur le bord du premier tronc, saute dans son creux, puis ressort en sautant du second tronc. Le modèle de tronc est la ressource fournie, dupliquée dans la scène Unity. Le champ `TransportVideo` est prêt pour la vidéo que l'utilisateur créera. Sans clip, l'essai attend deux secondes puis continue ; aucune fausse séquence de glissade n'est présentée. Les passages entre clips d'interaction sont fondus sur 0,22 seconde.

Captures Unity vérifiées : `montee.png`, `debout-tronc.png`, `saut.png`, `sortie-second-tronc.png` sous `output/previews/personnages-refonte/rubine/nouvelle/`. Contrôle en arrière-plan : `NEW_RUBINE_ACTIONS_OK torch=True climb=True stand=True jumpIn=True videoSlot=True jumpOut=True dayDig=True fingers=15`. Le build Windows a été reconstruit : `RUBINE_WINDOWS_BUILD_OK`. La lecture d'une vraie vidéo et son cadrage restent à tester à réception du fichier. Aucune vidéo Blender de ce nouvel enchaînement n'a encore été rendue ; ces images sont des captures Unity.

Fichiers modifiés pour cette étape : `Assets/NewRubineActions.cs`, `Assets/RubineLocomotionMotor.cs`, `Assets/Editor/NewRubinePlayableReview.cs`, `Assets/Refonte/Essai_Rubine_Jouable.unity`, `Packages/manifest.json`, ce document et `idée_codex.md`. Les sources GLB, les images natives et les clips FBX n'ont pas été modifiés.

## Vidéos de jour/nuit et cape jusqu'au cou — 13 novembre 2026

Les deux MP4 utilisateur sont copiés à l'identique dans `Assets/Refonte/Transport/`. Leur sélection de jour/nuit, leur image plein écran et le saut de sortie ont été vérifiés dans Unity. `VideoPlayer.Prepare()` précède la lecture pour éviter un premier écran vide ; les commandes sont masquées pendant le clip. Le clip de jour a été laissé jusqu'à sa fin naturelle en contrôle automatisé (`RUBINE_TRANSPORT_VIDEO_ENDED`). Le clip de nuit a été contrôlé visuellement puis avancé par le contrôle automatisé après affichage d'une image. L'UI de la scène d'essai fournit N pour changer le mode ; la carte refondue n'a pas encore de cycle jour/nuit automatique branché.

La copie dérivée `ArtSource/RefontePersonnages/RubineNouvelle/Rubine_Cape_Cou_Animee.blend` et son FBX Unity étendent la forme de soulèvement du bord sous le cou jusqu'au bas de la cape. L'ancien dérivé reste intact. Le poids Unity de la forme augmente pendant le sprint et les deux sauts, avec retour amorti à l'arrêt. Captures Blender dans `output/previews/personnages-refonte/rubine/cape-cou/`, aperçu animé réellement rendu dans Blender `rubine-cape-cou-blender.avi` (28 images, 640 × 640, 24 i/s). Captures Unity du sprint et de l'arrêt dans `output/previews/interface/rubine-jouable/` ; `RUBINE_CAPE_MOTION_OK` et `RUBINE_PLAYABLE_VERIFY_OK`.

Fichiers de cette étape : `Assets/NewRubineActions.cs`, `Assets/NewRubineCapeMotion.cs`, `Assets/Editor/NewRubinePlayableReview.cs`, `Assets/Editor/NewRubineImporter.cs`, `Assets/Refonte/Essai_Rubine_Jouable.unity`, `Assets/Refonte/Transport/`, `Assets/Refonte/RubineNouvelle/Rubine_Cape_Cou_Animee.fbx`, les deux scripts Blender de préparation/rendu et ce document. Sources GLB, textures et vidéos originales non modifiées. Statut : aperçus de la cape et des vidéos soumis à validation.
