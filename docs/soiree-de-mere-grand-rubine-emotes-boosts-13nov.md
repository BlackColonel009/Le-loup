# Rubine : émotes, cape au repos et artefacts — 13 novembre 2026

## Scène jouable

`unity/SoireeDeMereGrand/Assets/Refonte/Essai_Rubine_Jouable.unity` contient la nouvelle Rubine, la cape corrigée au repos, cinq artefacts issus des GLB fournis et la forme animée de Pèlerine. La scène précédente a été copiée dans `archives/soiree-de-mere-grand/2026-11-13-scene-avant-emotes-boosts/`. Le build Windows est dans `output/builds/Rubine-Essai/`.

- `[M]` ouvre la roue d'émotes : `Boom_Dance` fourni et `swagger` du nouveau FBX. L'émote laisse ensuite la locomotion reprendre.
- La cape validée pendant les mouvements reste séparée. Au repos, le corps complet dérivé de la Rubine originale couvre le dos, avec les poids du vêtement dorsal rapprochés du torse. Aucune texture ou géométrie source n'a été réduite.
- Les cinq GLB originaux sont conservés dans `unity/SoireeDeMereGrand/ArtSource/RefonteEnvironnement/Boost/`. Les FBX de préparation et les images natives extraites sans réencodage sont dans `Assets/Refonte/Boost/` ; `manifest.json` associe les noms des ressources. Ils tournent et portent une lumière et un halo selon leur type.
- Canne dorée : ramassage puis `[P]` transforme Rubine en Pèlerine pendant 10 s dans cet essai. Pèlerine utilise le FBX animé fourni avec ses cartes 4K natives distinctes. Capuche bleue : `[C]` rend Rubine invisible pendant 10 s, avec un état de non-détection exposé aux futurs contrôleurs de loups.
- Pierre Alpha : 20 s. Cœur Alpha : 15 s et vitesse ×2. Bras maudit : Alpha exclusif jusqu'à la fin de la nuit ; les autres loups ne peuvent pas devenir Alpha. Ces règles, le ramassage et le multiplicateur sont dans `NewBoostSession.cs` et `NewWolfBoostCollector.cs`. Le nouveau Loup jouable n'est pas encore dans cette scène ; l'application du multiplicateur au déplacement et la synchronisation multijoueur attendent son contrôleur.

## Vérifications ciblées

- `RUBINE_CAPE_REST_OK` : dos couvert au repos, pan animé en course et pendant `dig`. Aperçus Unity dans `output/previews/personnages-refonte/rubine/cape-repos/unity/`.
- `NEW_EMOTE_OK`, `NEW_HOOD_INVISIBLE_OK`, `NEW_BOOST_PICKUP_OK cane=1 hood=1 pelerineVisual=True` : mode jeu Unity. Les cinq artefacts ont chacun une image Unity sous `output/previews/personnages-refonte/boosts/`.
- `NEW_BOOST_RULES_OK` : durées, vitesse ×2 et exclusivité du bras maudit vérifiées.
- Les captures forcées du dernier contrôle font planter le rendu Unity sur cette machine ; le contrôle du modèle de Pèlerine est donc un contrôle d'activation et de rendu présent, pas encore une image visuelle validée par l'utilisateur. La scène et le build permettent de l'examiner directement.

Les humeurs de Rubine restent prévues sous forme de portraits 2D contextuels dans les dialogues et l'interface. Cette étape n'implémente pas encore les portraits.

## Correction après le contrôle utilisateur

La capture du 13 novembre a révélé un buste comprimé et l'absence des boosts dans le projet ouvert. Le clip d'attente transféré a été remplacé par `Rubine_Repos_Neutre.fbx`, créé avec le squelette de la Rubine fournie. La scène assemble `Rubine_Cape_Repos_Originale.fbx` : le corps original reste visible au repos et le pan de cape séparé couvre son dos ; en mouvement, le corps séparé et la cape animée prennent le relais. La variante à poids retouchés est écartée. Aperçus Unity : `output/previews/personnages-refonte/rubine/cape-repos-dos-corrige/repos-face.png` et `repos-dos.png`.

Les cinq artefacts sont maintenant proches du départ et visibles ensemble dans `boosts-depart.png` du même dossier. Les anneaux sont des maillages animés qui tournent et pulsent. Leurs matériaux, FBX, textures et identifiants Unity ont été raccordés à la scène du projet principal. Réparer et Piège indiquent clairement pourquoi une action est refusée ; la jauge et le texte ne sont plus recouverts par l'inventaire. Contrôle ciblé en mode jeu : cinq boosts présents à moins de quatre mètres, pulsation de l'anneau mesurée, piège posé, réparation terminée. La scène antérieure est sauvegardée sous `archives/soiree-de-mere-grand/2026-11-13-avant-correction-buste/`.

## Boosts légers et effets natifs Unity

Après autorisation de l'utilisateur, cinq copies de ramassage ont été dérivées des GLB originaux avec environ 30 000 triangles chacune. Le total passe de 9 344 639 à 149 996 triangles. Les GLB, les premiers FBX et les images fournies restent conservés ; la scène utilise désormais les FBX sous `Assets/Refonte/Boost/LOD/`. Les textures gardent leur résolution et leur import sans compression supplémentaire.

Le module intégré `com.unity.modules.particlesystem` a été activé dans `Packages/manifest.json`. Les deux couronnes, les poussières colorées et les éclairs noirs du bras maudit sont des composants Particle System configurés dans la scène par `NewBoostVisualBuilder.cs`. L'objet tourne et flotte avec le composant Animation de Unity et `Boost_Rotation.anim`. `NewBoostPickup.cs` ne gère plus que le ramassage. Le contrôle en mode jeu a constaté des particules émises et une rotation effective ; aperçu dans `output/previews/personnages-refonte/rubine/cape-repos-dos-corrige/boosts-depart.png`.

Une tentative de réduction des textures des boosts à 1024 a été refusée par le contrôle automatique, faute d'accord jugé suffisamment explicite sur les images. Cette modification a été annulée avant le test et le build final. La baisse de coût actuelle concerne uniquement la géométrie de copies de ramassage et les effets.
