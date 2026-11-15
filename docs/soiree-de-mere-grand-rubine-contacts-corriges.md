# Rubine — interactions corrigées, 12 novembre 2026

Préparation réalisée en arrière-plan, sans utiliser l'interface de l'utilisateur. Présentation distincte de la carte finale ; validation utilisateur encore attendue.

## Sources et mouvements

Les GLB Torch, HideLog et SlideLog restent les nouveaux modèles fournis. Les images extraites gardent leurs octets et leurs résolutions natives. Aucun allègement des sources. La ressource portable fournie est une torche ; la lanterne sur poteau reste un élément fixe.

`Freehang Climb`, `Jumping Up` et `Crouched Sneaking Left` ont été adaptés du squelette fourni de 65 os aux 32 os de Rubine. `Walking` et `open_door` proviennent de sa bibliothèque existante. Des corrections de contacts par IK, des appuis et une prise des doigts sur une copie du corps complètent ces clips. La glissade assise est préparée spécifiquement ; aucun clip source de glissade n'a été trouvé.

La torche est levée devant le corps, tenue à la main ; sa flamme et sa lumière chaude varient. La porte technique est actionnée à la poignée. Les troncs restent debout : montée et saisie du bord, saut dans le creux, glissade dans une scène de transit séparée, puis sortie par un second tronc distant. Le tronc cachette est orienté selon son ouverture réelle. L'herbe est un support technique nouvellement généré, pas un ancien décor restauré.

## Blender et Unity

- Blender préparé : `unity/SoireeDeMereGrand/ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend`, timeline de 480 images à 24 i/s, cinq chapitres.
- Export dérivé : `Assets/QualityReview/RubineInteractions/ContactAnimations/RubineContactActions.fbx` et `timeline.json`.
- Assemblage Unity : `Assets/QualityReview/RubineInteractions/Validation_Rubine_Contacts_Corriges.unity`, menu **Mère-grand → Validation graphique → 11 — Rubine · contacts corrigés**.
- Contrôles : T pour la lumière, E pour interagir/sortir, commandes tactiles dans la scène.

La locomotion normale garde son rig humanoïde. Les interactions utilisent une copie du rig générique pour restituer les poses Blender sans la renormalisation humanoïde qui provoquait l'enfoncement. Les deux rendus alternent sans remplacer les sources. La tête neutre reprend ses matériaux et ses os correspondants.

Les cachettes masquent le personnage aux caméras autres que celle du propriétaire ; ce comportement local ne constitue pas une synchronisation réseau validée. La porte, l'herbe et le support de glissade sont des objets techniques. La scène de travail vide de la refonte reste le point de départ de la carte.

## Vérifications et fichiers

Relecture des images du corps animé dans Blender et Unity, corrections successives des contacts, des pieds, de l'ouverture du tronc cachette et du repli des bras lors du passage dans le creux. Les captures Unity sont distribuées sur des images moteur distinctes.

Le contrôle Unity rejoue 855 images et vérifie ouverture, lumière, entrée/sortie des deux cachettes, passage dans la scène de transit et arrivée près du second tronc. Journal final : `.tmp/rubine-contacts-final-release-3.log`, marqueur obtenu `RUBINE_CONTACT_VERIFY_OK door=True lamp=True logHide=True grassHide=True transitScene=True distantExit=True frames=855`. Le maillage de la copie exportée reste lisible pour calculer la prise à partir de ses os et de sa forme de doigts ; les erreurs d'accès rencontrées pendant la préparation sont corrigées dans ce dernier contrôle. Ce contrôle fonctionnel ne remplace pas l'examen visuel et ne valide pas tout le jeu, le réseau ou Android.

Fichiers de réalisation : `tools/unity/prepare_rubine_supplied_motion_review.py`, `author_rubine_contact_animations.py`, `export_rubine_contact_clips.py`, `render_rubine_corrected_preview.py` ; `Assets/RubineContactInteractions.cs`, `RubineLocomotionMotor.cs`, `TorchSourceFlame.shader`, `Assets/Editor/RubineContactReview.cs`. Les modèles préparés et leurs exports restent dans `ArtSource/InteractionsRubine` et `Assets/QualityReview/RubineInteractions`.

Les six vidéos Blender corrigées sont sous `output/previews/personnages-refonte/rubine/corrections/v2/`, dont `rubine-ensemble-corrige.mp4` (20 s). Les anciennes vidéos du dossier `interactions` restent rejetées.
