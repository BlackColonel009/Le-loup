# Cueillette et attaques sous contrôle du joueur — 15 novembre 2026

## Cause et correction

- `RubinePickupCollector` déclenchait la cueillette dès qu'un fruit entrait dans une portée croissant avec la vitesse de Rubine, puis tirait le modèle vers sa main. Cette recherche automatique a été remplacée par une portée fixe d'un mètre et une commande explicite. Le bouton « Ramasser » apparaît seulement près d'un fruit, le jour, quand Rubine est disponible. Le raccourci PC est `G`. Sans appui, le fruit reste en place.
- `NewWolfPlayable` remplaçait la direction de l'analogue par le vecteur vers Rubine, tournait le loup et le faisait avancer pendant les attaques. Les attaques partent désormais dans l'orientation du loup : poing et balayage sur place, saut lourd droit devant ; les loups gris et Alpha bondissent droit devant à partir de l'appui. Les dégâts ne sont appliqués qu'en cas de contact, ou dans l'onde de choc de cinq mètres pour le saut lourd.
- La transformation de Pèlerine dure 30 secondes pour l'essai jouable, à la demande de l'utilisateur.

## Vérification Unity en arrière-plan

- `.tmp/fruit-button-final.log` : `FRUIT_ACTION_VERIFIED` — bouton visible à proximité, fruit immobile sans appui, cueillette commencée après l'appui.
- `.tmp/wolf-mutant-control.log` : `WOLF_ACTION_VERIFIED` et `MUTANT_ACTIONS_VERIFIED` — loup gris, poing, balayage et saut lourd du maléfique sans poursuite ciblée.
- `.tmp/pelerine-30s-final.log` : `PELERINE_COMBAT_VERIFIED` et contrôle de durée à 30 secondes.

Les essais concernent les scènes Unity de travail. Le HUD Android n'a pas été vérifié sur téléphone dans cette passe.
