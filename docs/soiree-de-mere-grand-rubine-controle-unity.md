# Rubine — contrôle Unity et transitions

12 novembre 2026. Marche et course validées par l’utilisateur. Cette étape prépare leur contrôle dans une scène isolée, sans remplacer le personnage du prototype ni reconstruire la carte.

## Sources et adaptation

La livraison supplémentaire `C:/Users/hp/Downloads/new perso/Anim_blend` contient neuf **FBX**, avec un squelette Mixamo de 65 os. Rubine utilise son squelette fourni de 32 os. Les sources sont copiées sans conversion dans `ArtSource/RefontePersonnages/AnimationsFournies`, avec empreintes et inventaire JSON.

Unity reconnaît les avatars de Rubine et de Running To Turn comme humanoïdes valides. Le système humanoïde adapte les mouvements entre leurs squelettes. Les fichiers FBX sources et les clés d’animation ne sont pas réécrits par ce travail.

| Animation ajoutée | Usage envisagé |
|---|---|
| Running To Turn | Demi-tour en course, essayé dans cette étape. |
| Sneak Walk | Déplacement furtif, à intégrer et valider plus tard. |
| Crouched Sneaking Left | Déplacement latéral accroupi, plus tard. |
| Jumping Up | Saut, notamment entrée du futur tronc de déplacement ; plus tard. |
| Freehang Climb | Escalade, selon les obstacles futurs. |
| Push Start | Début de poussée d’un objet, plus tard. |
| Swimming | Nage, plus tard. |
| Wiping Sweat | Fatigue ou repos, plus tard. |
| Kick To The Groin | Mouvement comique éventuel ; aucune nouvelle compétence de combat décidée. |

Cette liste distingue présence des ressources et intégration réelle. Seul Running To Turn est utilisé parmi les nouveaux FBX dans cette étape.

## Contrôles proposés

Scène **Assets/QualityReview/RubineLocomotion/Validation_Rubine_Locomotion.unity**.

Menu Unity **Mère-grand → Validation graphique → 8 — Rubine · locomotion**, puis Play.

- Analogue partiellement poussé : marche.
- Analogue à fond : course.
- Relâchement : vitesse progressivement réduite, avec Run_to_Walk_Transition puis fondu vers une pose de repos.
- Inversion marquée en course : portion de pivot de Running To Turn, avec rotation progressive du personnage.
- Nouvelle direction ou reprise d’entrée : le contrôle reste actif pendant les transitions.
- Clavier : ZQSD, WASD ou flèches.

Run_to_Walk_Transition n’est pas une animation d’arrêt complet : c’est une transition course/marche. Le fondu final vers le repos et le temps de freinage sont des réglages de contrôle proposés, à valider visuellement. Le pivot fourni comprend un élan initial ; la portion de rotation est sélectionnée à partir de l’observation de ses images sources.

Le moteur gère la vitesse et les collisions. Les déplacements intégrés aux clips sont extraits pour éviter une seconde translation du modèle. Les animations n’imposent pas un verrou de déplacement pendant leur durée. Les cycles de marche et course partagent une phase de lecture pour leur mélange.

Les vitesses, durées de fondu et seuils de pivot restent des réglages de cette scène de validation. Ne pas considérer cette première proposition comme un calibrage définitif des contacts de pieds ou des collisions de tous les costumes.

## Vérification ciblée

Une séquence automatisée en mode Play effectue marche, course, inversion, relâchement et reprise. Elle contrôle l’absence de saut de position important, le ralentissement jusqu’au repos, la reprise et le déclenchement du pivot. Les rendus de la caméra sont enregistrés pour validation visuelle.

Vidéo corrigée : `output/previews/personnages-refonte/rubine/controle-membres-corrige.mp4`. Le chemin `controle-unity.mp4` pointe également vers la nouvelle séquence.

Marqueur : `RUBINE_LOCOMOTION_CONTROL_OK braking=True resume=True turn=True`.

### Défaut du premier aperçu et correction

Le premier aperçu a été rejeté par l’utilisateur : Rubine semblait figée. Les poses du squelette variaient mais la capture calculait toutes les images pendant un seul frame moteur. Le maillage rendu restait en cache. Le test de déplacement seul ne pouvait pas détecter ce défaut ; sa réussite ne validait donc pas les mouvements visibles.

La capture s’effectue maintenant sur des frames Unity distincts. Elle vérifie également les rotations locales des membres et la déformation locale des sommets via BakeMesh. Le nouveau contrôle mesure environ 53,8° de variation de cuisse, 85,5° de bras et 0,84 m de variation maximale de sommet dans l’espace du maillage, sur 209 intervalles de frames moteur. Le contrôle échoue si le squelette, le maillage ou l’avancement des frames reste figé.

Les nouvelles poses ont été examinées en vue trois-quarts avant pour voir les bras et les jambes. Cette caméra de vérification est distincte de la caméra utilisée pour les commandes ; elle ne change pas leur orientation. Le sol quadrillé sert uniquement à lire les déplacements et les appuis. Les contacts des pieds et de la cape ne sont pas déclarés parfaits par ces mesures ; la validation visuelle reste nécessaire.

Cette correction porte sur le rendu de l’aperçu et son contrôle. Elle ne réécrit pas les animations fournies et ne constitue pas la création de nouveaux mouvements.

Ce test ne remplace pas l’essai tactile par l’utilisateur et ne valide pas encore les interactions avec les boosts, la torche ou la carte. L’interface visible en Play sert au contrôle ; le HUD complet conforme aux maquettes reste une étape distincte.

## Préservation des ressources

La scène utilise les FBX fournis, trois images 4K extraites du GLB et le shader PBR de contrôle déjà présent. Les PNG sont copiés sans réencodage. La compression des textures, du maillage et des animations est désactivée. Les options de fusion de sommets et d’optimisation des os sont désactivées ; l’import n’applique pas de seuil d’élimination des poids.

Les scènes et personnages de l’ancien prototype sont conservés. Aucun modèle Blender source ni aucune animation fournie n’est écrasé.

## Fichiers ajoutés pour cette étape

- `Assets/RubineLocomotionMotor.cs` : déplacement et mélange des animations.
- `Assets/RubineLocomotionInput.cs` : analogue de contrôle, clavier et caméra.
- `Assets/Editor/RubineLocomotionReview.cs` : import préservé, génération de scène et contrôle ciblé.
- `Assets/QualityReview/RubineLocomotion/` : copies des FBX Rubine/RunningToTurn et des trois images originales, matériau et scène générés, métadonnées.
- `ArtSource/RefontePersonnages/AnimationsFournies/` : neuf FBX fournis et inventaire.
- `tools/unity/inventory_extra_animations.py` : examen sans conversion des animations.
- Présente documentation et aperçus.

## Environnements reçus

Dix GLB d’environnement sont désormais présents dans `C:/Users/hp/Downloads/new perso/forets_callioux_lanterne/3D`. Ils ne sont pas importés dans cette étape de personnage.

Les fonctions demandées pour les deux troncs sont enregistrées :

- **tron cachette.glb** : cachette pour Rubine.
- **Tron de teleportation vers un autre tron.glb** : Rubine saute dans l’entrée puis glisse rapidement vers un autre côté de la carte pour se déplacer ou fuir. Le nom du fichier ne remplace pas cette description par un simple changement instantané de position.

Les points d’entrée/sortie, collisions et animations seront travaillés lors de l’étape de carte. Aucune intégration de ces interactions n’est annoncée comme terminée.

**Statut : contrôle et transitions à valider avant la suite du travail sur Rubine.**

## Validation utilisateur — 12 novembre 2026

L’utilisateur valide explicitement la nouvelle séquence corrigée (« voilà je valide »). Cette présentation du contrôle de Rubine est retenue. La validation ne couvre pas encore les boosts, la torche, les cachettes, les autres personnages ou la carte.
