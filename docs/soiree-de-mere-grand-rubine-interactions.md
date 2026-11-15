# Rubine — interactions sur terrain neutre

**ÉTUDE REJETÉE PAR L’UTILISATEUR.** La torche et le tronc couché présentés ci-dessous ne respectent pas la demande. Lire `../../REPRISE_INTERACTIONS_RUBINE.md` pour reprendre. Les tests logiques rapportés plus bas ne valident pas ces choix graphiques ni la séquence de transport. Les anciens fichiers sont conservés comme historique uniquement.

12 novembre 2026. L’utilisateur autorise le travail sur torche, porte, cachette et tronc, avec vidéos Blender. Aucun ancien décor, porte ou accessoire repris : seule la logique antérieure sert de référence.

## Sources et fichiers préparés

Les trois GLB nouvellement fournis sont copiés sans modification sous `ArtSource/InteractionsRubine` : torche, tronc cachette, tronc de déplacement rapide. `prepare_rubine_interaction_props.py` prépare les Blender séparés et exports FBX, avec extraction des images originales par octets et empreintes SHA-256. Aucun réencodage ou allègement. Les textures du tronc de glissade incluent une PNG ; elles restent natives.

`Rubine_Interactions_Presentation.blend` et la vidéo résultante sont une présentation Blender des modèles et clips fournis. Ce n’est pas une capture du jeu Unity. La porte est un battant neutre créé par code, sans proposition graphique finale.

Vidéos livrées sous `output/previews/personnages-refonte/rubine/interactions` : `rubine-torche-blender.mp4`, `rubine-porte-blender.mp4`, `rubine-cachette-blender.mp4`, `rubine-tronc-blender.mp4` (2 secondes chacune). Montage `rubine-interactions-blender.mp4` (8 secondes). 128 images réellement rendues par Blender, 640×480, 16 i/s ; seules les prévisualisations vidéo sont encodées. Des images de chaque séquence et le décodage du montage ont été vérifiés. Les rendus conservent les modèles et textures sources ; la résolution de prévisualisation ne modifie pas les ressources.

## Fonctionnement Unity

Scène `Assets/QualityReview/RubineInteractions/Validation_Rubine_Interactions.unity`, menu `Mère-grand → Validation graphique → 11 — Rubine · interactions`.

- T ou bouton Torche : allumer/éteindre le nouveau modèle ; lumière locale, suivi de la main gauche en conservant la torche verticale.
- E ou bouton contextuel près de la porte : ouverture/fermeture. La fermeture est refusée si Rubine occupe le passage. Geste fourni `open_door` mélangé sur le bras droit.
- E près du tronc cachette : entrée ; E pour sortir. Torche éteinte, tous les renderers du personnage masqués, y compris les têtes. Retour possible au bout de 25 secondes. Le délai de réutilisation de 3 secondes est un réglage technique local, pas un nouvel équilibrage final.
- E près d’une extrémité du tronc de déplacement : trajet guidé vers l’autre extrémité, utilisable dans les deux sens. Le point de sortie est contrôlé contre les colliders solides. Pose provisoire accroupie tirée d’un fragment d’animation fournie, sans prétendre avoir créé un clip de glissade.

La scène précédente et les sources sont conservées. Aucun décor complet ni personnage Pèlerine/Loup travaillé pendant cette étape. Pas d’essai Android ni réseau.

## Vérifications ciblées et limites

Le test en arrière-plan dans `.tmp/flat-review-unity` a contrôlé sur 320 images moteur : maintien de torche allumée pendant le déplacement, porte ouverte puis refermée, refus de fermeture sur Rubine, cachette masquant les renderers et éteignant la torche, sortie, trajet complet puis retour dans le tronc, déverrouillage de la locomotion. Marqueur `RUBINE_INTERACTIONS_VERIFY_OK torch=True door=True hidden=True slides=2 frames=320` dans `.tmp/rubine-interactions-grip.log`. Une exception UnityEditor.Search d’indexation préexistante reste distincte du test.

Les tests logiques ne valident pas tous les contacts graphiques : alignement exact main/poignée, entrée corporelle animée dans la cachette, passage à travers la géométrie exacte du tronc et clip de glissade dédié restent à ajuster. Les troncs sont très denses (environ 1,9 million de triangles chacun), conservés intacts.

## Fichiers effectivement modifiés ou créés

- `Assets/RubineLocomotionMotor.cs` : pose d’interaction verrouillée et mélange du geste de porte sur bras droit.
- `Assets/RubineInteractions.cs` : torche, porte, cachette, trajet et boutons tactiles.
- `Assets/Editor/RubineInteractionReview.cs` : assemblage de la scène et contrôle automatisé.
- `Assets/QualityReview/RubineInteractions` : trois FBX, images natives, manifeste, matériaux, scène et métadonnées.
- `ArtSource/InteractionsRubine` : trois sources GLB copiées, trois Blender préparés, présentation Blender.
- `tools/unity/prepare_rubine_interaction_props.py`, `render_rubine_interactions_blender.py`.
- `output/previews/personnages-refonte/rubine/interactions` : captures Unity, images et vidéos Blender.
- `AGENTS.md`, `idée_codex.md` et ce document : direction et état enregistrés.
