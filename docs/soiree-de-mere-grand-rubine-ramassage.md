# Rubine — ramassage sans figer la course

12 novembre 2026. Le contrôle corrigé de la locomotion est validé. Cette étape prépare uniquement le geste de collecte et son retour visuel dans une scène isolée.

## Geste fourni utilisé

L’action **Female_Crouch_Pick_Throw_Forward**, fournie dans le FBX de Rubine, comporte une préparation, une saisie puis un lancer. L’examen Blender a repéré la saisie dans sa première partie.

Le contrôle lit la portion approximativement comprise entre 0,4 et 1,6 seconde, sans réécrire les clés sources et sans jouer le lancer. Un masque humanoïde applique ce passage au buste, à la tête et au bras droit. Les jambes et le bras gauche conservent leur locomotion. Le geste entre et sort progressivement du mélange.

Le moteur continue à lire l’analogue et déplacer le personnage pendant toute la collecte. Aucun compteur de durée d’action ne bloque la marche/course. Relâcher l’analogue reste possible et reprend le comportement de ralentissement validé ; le repousser reprend le déplacement immédiatement.

## Fruits et compteur

Trois pommes de contrôle sont placées sur le sol de test. Leur géométrie est créée par code pour cette scène ; ce ne sont pas des modèles d’environnement fournis ni une nouvelle ressource à obtenir dans Meshy.

La collecte commence à proximité et devant Rubine. Le fruit suit une courte trajectoire vers la main pendant le geste, puis disparaît au contact et incrémente le compteur une seule fois. Un fruit déjà réservé ou collecté n’est pas recompté. Une désactivation avant contact annule la réservation et remet le fruit à sa position de départ.

L’icône de fruit et son nombre restent dans un cartouche prune/or sur le côté de l’écran. Le compteur produit une légère impulsion lors d’un ajout ; aucune icône d’inventaire ne reste au-dessus de la tête.

Les fruits et leur compteur servent à valider le ramassage. L’activation de la capuche, de Pèlerine ou d’autres effets et la synchronisation multijoueur ne sont pas réalisées par cette scène. Le choix de collecte automatique à proximité est une proposition de contrôle à valider, pas une modification définitive de toutes les interactions du jeu.

## Ouvrir dans Unity

**Mère-grand → Validation graphique → 9 — Rubine · ramassage en course**, puis **Play**.

Scène : `Assets/QualityReview/RubineLocomotion/Validation_Rubine_Ramassage.unity`.

Avancer à l’analogue ou au clavier vers les trois fruits. La scène utilise le même contrôleur et le même modèle que l’étape validée. L’interface est une interface de contrôle, pas le HUD final complet.

Vidéo réelle Unity : `output/previews/personnages-refonte/rubine/ramassage-en-course.mp4`.

## Vérifications ciblées

La capture enregistre de vraies images moteur successives et vérifie les os ainsi que la déformation du maillage, pour éviter le défaut de l’ancien aperçu figé.

Le scénario comporte course, ramassages, un bref relâchement/reprise pendant le premier geste, arrêt et reprise finale. Résultats du contrôle :

- Trois débuts de collecte et trois crédits, sans duplication.
- Vitesse minimale d’environ 2,33 m/s pendant les gestes lorsque l’entrée de course est maintenue dans ce scénario.
- Variation de cuisse mesurée pendant la collecte supérieure à 38°.
- Arrêt et reprise du déplacement vérifiés.
- 209 intervalles d’images moteur pour la vidéo ; maillage déformé avec les os.
- Compteur 0 → 1 → 2 → 3 et poses de plusieurs images examinés visuellement.

Marqueur : `RUBINE_PICKUP_CONTROL_OK count=3 started=3`, journal `.tmp/rubine-ramassage.log`.

Ces contrôles ne déclarent pas les contacts de pieds, de doigts et de vêtements parfaits dans toutes les situations. Le rendu et le comportement proposés attendent leur validation utilisateur.

## Fichiers effectivement modifiés ou ajoutés

- `Assets/RubineLocomotionMotor.cs` : geste de ramassage optionnel sur une couche masquée, locomotion toujours active.
- `Assets/RubinePickupCollector.cs` : détection de proximité, trajectoire vers la main, crédit unique et annulation.
- `Assets/RubinePickupFruit.cs` : état réservé/collecté des fruits de contrôle.
- `Assets/RubineLocomotionInput.cs` : compteur latéral et impulsion visuelle.
- `Assets/RubineReviewComposite.shader` : assemblage de la scène et de l’interface pour la vidéo de contrôle.
- `Assets/Editor/RubineLocomotionReview.cs` : scène et vérification du ramassage, géométrie de pomme créée par code, capture de l’interface.
- `Assets/QualityReview/RubineLocomotion/Validation_Rubine_Ramassage.unity`, maillage `ReviewApple.asset`, trois matériaux de fruit et métadonnées associées.
- Vidéo, images de présentation et présente documentation.

Aucun GLB, FBX, fichier Blender source ou image de texture de personnage n’a été modifié. Les animations demeurent celles fournies par l’utilisateur ; leur sélection et leur mélange sont assemblés par les scripts Unity.

**Statut : ramassage en course à valider avant de poursuivre les interactions de Rubine.**

## Validation utilisateur — 12 novembre 2026

L’utilisateur retient le ramassage automatique à proximité, en marchant ou en courant (« on fait cela ainsi d’abord »). Cette base de comportement est validée. La demande suivante concerne les expressions de Rubine ; elle est décrite dans `soiree-de-mere-grand-rubine-expressions.md`.
