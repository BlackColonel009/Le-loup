# Transformations et loup maléfique — 14 novembre 2026

Statut : scène d'essai Unity intégrée, Play Mode automatique vérifié, validation visuelle de l'utilisateur attendue.

## Ressources et assemblage

- Sources conservées : `C:/Users/hp/Downloads/new perso/animation/animation_mutant/*.fbx` et GLB du personnage. Aucun modèle ou texture source n'a été modifié.
- Préparation Blender en arrière-plan : `Assets/Refonte/LoupsNouveaux/Mutant/Mutant_Walking_Source.fbx` contient le modèle bipède ; les sept `*_Animation.fbx` contiennent seulement l'armature et le clip voulu, avec 65 os communs. `Mutant_Basecolor.png` et `Mutant_Normal.png` sont les données 4K extraites directement des FBX, sans réencodage.
- Assemblage Unity : `Assets/Refonte/Essai_Loups_Jouable.unity`, généré par `NewWolfPlayableReview.Build`. La malédiction sélectionne le bipède nommé « Maléfique » ; les formes Gris et Alpha gardent leurs modèles. Les effets de transformation sont des Particle Systems et une lumière Unity, pilotés par `NewTransformationFx`.
- Essai Rubine : `Assets/Refonte/Essai_Rubine_Jouable.unity` avec effets or, changement Rubine/Pèlerine dans la fumée et retour par bouffée.

## Commandes dans l'essai loups

- Ramasser le bras maudit en approchant, puis touche `3` pour devenir le loup maléfique la nuit.
- `Espace` ou bouton Frapper : `Mutant Punch`. Double appui rapide : `Mutant Swiping` après la première frappe. Chaque coup enlève un cœur.
- `J` ou bouton Attaque sautée : `Jump Attack`, deux cœurs au contact final.
- Le loup maléfique ne propose jamais Dévorer. Sa mort joue `Mutant Dying` via `KillMutant()` ; la scène d'essai ne possède pas encore de mécanisme de dégâts infligés au loup.
- `Mutant Roaring` joue après révélation et après 10 secondes immobile. Après 10 secondes supplémentaires, `Mutant Flexing Muscles` joue ; le cycle se répète. La nage fournie est affectée au contrôleur et peut être activée par `Swimming` quand la mare sera branchée.

## Vérifications

- `TransformationFxVerification.Verify` : transformation Rubine/Pèlerine et retour, succès `TRANSFORMATION_FX_VERIFIED`.
- `NewMutantVerification.Verify` : modèle bipède, frappes, double appui, saut, absence de dévoration et clip de mort, succès `MUTANT_VERIFIED`.
- Captures Unity dans `.tmp/` : `rubine-gold-outline.png`, `pelerine-revealed.png`, `pelerine-return-puff.png`, `mutant-transformation-bolts.png`, `mutant-transformation-smoke.png`, `mutant-punch.png`, `mutant-swiping.png`, `mutant-jump-attack.png`, `mutant-dying.png`.

Les captures proviennent des scènes Unity assemblées, et non de rendus Blender. La scène reste un terrain technique d'essai, sans décor final. La validation manuelle du ressenti des commandes et des contacts est la prochaine étape de cette partie.
