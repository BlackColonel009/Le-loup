# Raccords d'animation — contrôle du 14 novembre 2026

L'utilisateur a signalé une réaction tardive de Rubine aux attaques des loups, des poses figées après certains clips et un décalage des émotes au repos.

## Ce qui a été joué et observé

- Play Mode Unity, 20 images successives par attaque à environ 0,1 s d'intervalle : `output/previews/personnages-refonte/loups/continuite/sequence-morsure.png` et `sequence-frappe.png`. Les feuilles se lisent de gauche à droite, puis de haut en bas.
- La morsure commence à réagir à l'image 9 ; la frappe du loup maléfique à l'image 16. Le premier examen visuel a révélé un recul instantané de Rubine et un bond du loup trop profond. Le recul initial a été réduit et réparti sur la réaction ; l'avancée du loup s'arrête avant le centre de Rubine. Les feuilles d'images ont été régénérées après ces changements.
- `Looking` de Rubine a été joué dans la scène Unity : trois captures entrée, milieu et retour au repos sous `output/previews/personnages-refonte/rubine/continuite/`. Aucun déplacement de la racine du personnage pendant l'émote.
- Rugissement et flexion du loup maléfique rendus dans `output/previews/personnages-refonte/loups/continuite/mutant-roar.png` et `mutant-flex.png`.

## Corrections et portée

`NewWolfTarget.cs` fait commencer une réaction courte dès l'impact et étale le recul. `NewWolfPlayable.cs` limite le bond et utilise le colliseur pour le contact des coups du loup maléfique. `RubineLocomotionMotor.cs`, `NewRubineEmoteWheel.cs` et `NewMutantAnimation.cs` raccordent progressivement les émotes et conservent leur pose pendant la sortie. `AnimationContinuityFix.cs` génère des copies alignées des clips dans `Assets/Resources/`; aucun FBX original n'a été modifié.

Contrôles ciblés après le dernier changement : `WOLF_PLAYMODE_VERIFIED`, `MUTANT_VERIFIED`, `RUBINE_LOOKING_CONTINUITY_VERIFIED`, `MUTANT_IDLE_CONTINUITY_VERIFIED`, `CONTINUITY_ALIGNMENT_VERIFIED`. Ces marqueurs vérifient les actions et les racines ; ils ne prouvent pas que chaque contact de main ou de museau est parfait à toutes les distances et sous tous les angles. Les séquences montrées sont celles des scènes d'essai Unity, pas une validation du jeu complet sur Android.

## Reprise ciblée du contact de la frappe

Relecture image par image : le dégât de la frappe simple du loup maléfique était déclenché vers 0,53 s, quand sa main était déjà à 0,69 m du colliseur de Rubine. Le premier contact est vers 0,27 s. `NewWolfPlayable.cs` déclenche désormais cette frappe à 0,25 s (première image Unity après ce seuil). Nouvelle lecture Play Mode : impact à l'image 8, main à 0,022 m du colliseur au lieu de 0,691 m ; Rubine commence son recul au même moment. Aperçu régénéré : `output/previews/personnages-refonte/loups/continuite/sequence-frappe.png`. La morsure a été rejouée dans le même contrôle, impact image 9. Ce constat concerne la frappe simple de face à la distance de la scène d'essai ; le balayage reste à vérifier précisément, ainsi que le ressenti du joueur.

## Saut lourd et loups au repos

Le saut lourd du loup maléfique a été rejoué sur 20 vues successives. Le premier contact d'un membre avec le colliseur de Rubine arrive vers 1,3 à 1,4 s, alors que les dégâts partaient à 2,8 s. L'impact est maintenant déclenché vers 1,4 s (image 43 à 30 images/s), avec perte de deux cœurs et début du recul pendant la descente. Aperçu Unity : `output/previews/personnages-refonte/loups/continuite/sequence-saut-lourd.png`. Dans cet essai frontal, le modèle du loup passe encore très près de Rubine à l'atterrissage ; le confort visuel sous d'autres angles reste à juger en jeu.

Les émotes « Looking » de Rubine et rugissement/flexion du loup maléfique étaient déjà alignées et leur retour au repos avait été testé en Play Mode (`RUBINE_LOOKING_CONTINUITY_VERIFIED`, `MUTANT_IDLE_CONTINUITY_VERIFIED`). Les loups gris et Alpha tournent désormais légèrement la tête à gauche puis à droite après 10 s immobiles, font une pause et reprennent le cycle. Contrôle Unity : `WOLF_IDLE_LOOK_VERIFIED`, racine immobile ; six captures `gris-repos-*.png` et `alpha-repos-*.png` dans le même dossier. La pose corporelle de repos provient encore du clip de marche fourni ; une pose quadrupède dédiée serait préférable pour des pattes parfaitement posées.
