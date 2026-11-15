# Reprise obligatoire — interactions de Rubine

12 novembre 2026. Lire ce document avant de reprendre les interactions, puis vérifier les fichiers sources. Les noms donnés par l’utilisateur définissent les fonctions. Ne pas inventer une autre utilisation à partir d’un montage rapide.

## Corrections explicites de l’utilisateur

- Décision ultérieure du 12 novembre : supprimer la scène animée de glissade/sortie des tâches à réaliser. L'utilisateur produira cette séquence en vidéo. Les mentions de glissade animée ci-dessous décrivent désormais les anciens essais, pas le plan courant. Le raccord vidéo sera traité séparément.

- Aucune ancienne direction graphique ni ancien décor/accessoire à réutiliser : seulement la logique des scripts. Les nouvelles ressources fournies font référence.
- Torche : vraie prise dans la main, bras levé, torche tenue devant et éloignée du corps. Animer la prise et la levée ; ne pas simplement déplacer un objet près du buste ou le maintenir à côté du personnage sans geste adapté.
- `tron cachette.glb` : cachette, fonction distincte du déplacement rapide.
- `Tron de teleportation vers un autre tron.glb` : tronc **debout**. Rubine **monte**, puis **saute dans son creux**. Une **séquence de glissade séparée** est jouée ; elle ressort ensuite par **un autre tronc ailleurs sur la carte**. Ce n’est ni un tronc couché à traverser ni un simple déplacement instantané entre deux extrémités du même objet.
- Utiliser les animations déjà fournies et inspecter leurs mouvements avant d’annoncer une méthode. Les neuf fichiers du dossier nommé `Anim_blend` sont des FBX, déjà copiés dans le projet.
- Fournir de vraies vidéos Blender, distinguer présentation Blender et test Unity. Ne pas présenter un test logique comme validation graphique.

## Sources réellement retrouvées

Livraison : `C:/Users/hp/Downloads/new perso`.

Environnement : `forets_callioux_lanterne/3D`, **14 GLB** au contrôle de cette reprise :

| Nom exact | Fonction à respecter |
|---|---|
| `tron cachette.glb` | Cachette de Rubine |
| `Tron de teleportation vers un autre tron.glb` | Entrée debout d’un transport vers un autre tronc |
| `Tronc Tombé (Détail Sol).glb` | Détail au sol ; ne pas confondre avec le transport |
| `Souche d'Arbre (Détail Sol).glb` | Détail au sol |
| `Grand Arbre Feuillu (Chêne Noueux).glb` | Arbre |
| `Grand Arbre Feuillu (Majestueux Élancé).glb` | Arbre |
| `Sapin Sombre (Conifère Dense).glb` | Arbre |
| `Sapin Sombre (Élancé).glb` | Arbre |
| `Buisson Dense (Rond et Touffu).glb` | Buisson |
| `Buisson Sauvage (Irrégulier).glb` | Buisson |
| `Rocher (Gros Arrondi).glb` | Rocher |
| `Pierre Allongée (Verticale).glb` | Pierre verticale |
| `Petit Rocher (Plat).glb` | Pierre au sol |
| `Lanterne sur Poteau (Signalétique).glb` | Lanterne sur poteau |

Torche : `perso/GLB/Meshy_AI_Stylized_Torch_1112003801_image-to-3d-texture.glb`. Archive FBX correspondante dans `perso/fbs/Meshy_AI_Stylized_Torch_20261111_image-to-3d-texture_fbx.zip`.

Rubine : GLB texturé `perso/GLB/Meshy_AI_Little_Red_Riding_Hoo_1111232554_image-to-3d-texture.glb`, archive animée `perso/fbs/Meshy_AI_Little_Red_Riding_Hood_20261111_animated_mixamo_All_animation.zip`. Préparation riggée déjà conservée sous `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine`.

En-tête JSON du GLB de Rubine contrôlé directement pendant cette reprise : un maillage, aucune skin et aucune animation embarquée dans ce fichier précis. Les 18 animations livrées avec Rubine sont conservées dans son FBX et dans les préparations Blender ; ne pas conclure à leur absence en examinant seulement le GLB statique.

## Animations vérifiées dans l’inventaire Blender

Copie projet : `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/AnimationsFournies`. Original : `Downloads/new perso/Anim_blend`. L’inventaire existant a été relu et les fichiers présents contrôlés.

| Fichier | Images source | Usage à examiner |
|---|---|---|
| `Freehang Climb.fbx` | 1–117 | Montée et franchissement du bord du tronc |
| `Jumping Up.fbx` | 1–26 | Impulsion et saut dans le creux |
| `Crouched Sneaking Left.fbx` | 1–39 | Déplacement accroupi, selon l’interaction |
| `Sneak Walk.fbx` | 1–28 | Déplacement discret |
| `Push Start.fbx` | 1–143 | Poussée à examiner |
| `Running To Turn.fbx` | 1–69 | Demi-tour déjà utilisé pour la locomotion |
| `Wiping Sweat.fbx` | 1–80 | Fatigue |
| `Swimming.fbx` | 1–137 | Nage |
| `Kick To The Groin.fbx` | 1–105 | Action de combat à examiner séparément |

Ces fichiers ont un squelette de **65 os** ; Rubine préparée a **32 os**. Ils nécessitent un raccord/retargeting vérifié sur Rubine. Un nom de fichier adapté ne prouve pas à lui seul que le clip est correctement intégré.

La Rubine FBX conserve **18 actions** : `Boom_Dance`, `Boxing_Warmup`, `Carry_Heavy_Object_Walk_inplace`, `Dead`, `Excited_Walk_F`, `Female_Crouch_Pick_Fruit_Basket_Stand`, `Female_Crouch_Pick_Throw_Forward`, `Knock_Down_1`, `Left_Hand_Bitten_Step_Back`, `open_door_2`, `open_door`, `run_fast_8`, `run_fast_9`, `Run_to_Walk_Transition`, `Running`, `Strangled_and_Fall_Forward`, `Walking_Woman`, `Walking`.

Pas de clip intitulé « glissade » retrouvé dans ces inventaires. Inspecter les mouvements disponibles et travailler la transition/le clip nécessaire ; ne pas annoncer qu’une pose accroupie figée constitue une glissade terminée.

## Résultats rejetés et état réel

Les vidéos `rubine-interactions-blender.mp4`, `rubine-torche-blender.mp4`, `rubine-porte-blender.mp4`, `rubine-cachette-blender.mp4`, `rubine-tronc-blender.mp4` sous `output/previews/personnages-refonte/rubine/interactions` sont **rejetées**. La présentation Blender `Rubine_Interactions_Presentation.blend` et le script `render_rubine_interactions_blender.py` reproduisent ce montage rejeté ; ne pas les relancer comme référence finale.

La scène `Assets/QualityReview/RubineInteractions/Validation_Rubine_Interactions.unity` et sa génération `RubineInteractionReview.cs` restent une étude rejetée : leurs tests logiques ne valident pas la prise de torche ni le transport demandé. Il faut remplacer le comportement de trajet horizontal dans `RubineInteractions.cs` et l’orientation des troncs dans le générateur.

Les deux FBX `FreehangClimb.fbx` et `JumpingUp.fbx` ont été copiés sous `Assets/QualityReview/RubineInteractions` pendant la reprise corrective. Ils ne sont pas encore retargetés/testés sur Rubine et la nouvelle séquence n’est pas réalisée.

Les sources GLB/FBX, textures et anciennes scènes sont conservées. Aucun allègement supplémentaire autorisé. Aucun ancien design à réinstaller.

## Contrôle obligatoire avant le prochain résultat

1. Ouvrir les nouveaux modèles et vérifier leur orientation, le creux et les points de contact.
2. Examiner `Freehang Climb` et `Jumping Up` sur Rubine, ainsi que ses clips existants utiles.
3. Préparer une prise/levée de torche crédible, bras et main réellement posés.
4. Assembler montée → saut dans le tronc debout → glissade séparée → sortie par un second tronc distant.
5. Examiner des images clés du mouvement avant le rendu vidéo. Signaler immédiatement tout défaut au lieu de présenter un mouvement provisoire comme terminé.

## Reprise corrective réalisée — 12 novembre 2026

L'état ci-dessus décrit le montage rejeté. La nouvelle préparation utilise désormais les clips fournis adaptés aux 32 os de Rubine, avec corrections de contacts : `Rubine_Contacts_Corriges.blend`, export `RubineContactActions.fbx` et scène `Validation_Rubine_Contacts_Corriges.unity`. Le tronc reste debout ; montée, saut, scène de glissade séparée et sortie distante sont assemblés. Le repli des bras dans le creux a été corrigé après examen des images.

Les nouvelles vidéos sont exclusivement sous `output/previews/personnages-refonte/rubine/corrections/v2`. La présentation utilise une porte, des herbes et une rampe techniques neuves. Les modèles fournis et leurs textures natives sont préservés. Voir `docs/soiree-de-mere-grand-rubine-contacts-corriges.md` pour les fichiers, les contrôles et les limites. Cette réalisation n'est pas encore une validation utilisateur ni une carte finale.
