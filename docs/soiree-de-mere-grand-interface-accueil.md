# Accueil mobile — première étape de l’interface

11 novembre 2026. Réalisation de la direction validée dans une scène Unity séparée, en attente de validation visuelle. La carte de jeu n’a pas été reconstruite.

## Ouvrir et vérifier dans Unity

Dans le projet `unity/SoireeDeMereGrand`, choisir **Mère-grand → Validation graphique → 6 — Accueil mobile**, puis **Play**.

La commande génère ou ouvre `Assets/QualityReview/Interface/Accueil_MereGrand.unity`. Elle demande d’enregistrer la scène précédente si nécessaire. Elle ne remplace pas la scène du prototype ni l’ordre des scènes de démarrage.

Tester en paysage, notamment en 16:9 et avec une largeur supplémentaire. L’interface utilise un panneau de référence 1280 × 720 et respecte la zone sûre du téléphone. Le fond est une illustration statique ; ce n’est pas une scène 3D jouable.

## Contenu de cette étape

- Titre avec la police Cormorant Garamond et textes en Source Sans 3, reprises du projet avec leurs licences.
- Palette prune, or et sauge, dégradés et fins contours de boutons, séparation ornementale.
- Jouer, Créer un salon et Rejoindre.
- Personnages, Défis, Collection, aide et paramètres.
- Trois références d’apparence, remplacées ultérieurement par les ressources validées selon le besoin.
- Apparition progressive, retour visuel d’appui, focus clavier et fermeture des panneaux.
- Signature by Logan R.D.

## Connexions réellement présentes

En mode normal, Jouer/Créer/Rejoindre ouvrent désormais le nouvel écran de salon directement depuis l’accueil. Créer ou Rejoindre sélectionnent le formulaire correspondant. Le pseudo reste demandé avant la création ou la connexion ; cliquer sur l’accueil ne crée pas silencieusement un salon. Le nouveau salon réutilise le transport local existant sans charger le décor du prototype.

Ce branchement utilise `LocalLobbyServer` et `LocalLobbyClient` existants. Ce sont des connexions TCP sur réseau local. Aucun raccordement du mini-jeu 3D au backend en ligne de Mordeviel n’a été établi dans cette étape. Ne pas présenter le salon local comme un salon Internet.

Les autres rubriques ouvrent des panneaux de présentation explicitant leur état. Aucun défi, inventaire ou réglage fictif n’est enregistré. `Navigate` permet de relier ultérieurement les écrans validés via l’inspecteur. `PreviewOnly` permet de vérifier l’accueil sans quitter la scène.

## Fichiers de réalisation

- `Assets/MereGrandHome.cs` : contrôles UI Toolkit, zone sûre, panneaux et navigation.
- `Assets/HomeUI/Home.uss` : styles, couleurs, dimensions et transitions.
- `Assets/HomeUI/HomeTheme.tss` et `HomePanel.asset` : configuration UI Toolkit.
- `Assets/HomeUI/Art/` : fond et références PNG conservés sans réencodage ; trois textures de boutons créées par code. Import sans compression supplémentaire ni réduction de dimensions.
- `Assets/HomeUI/Fonts/` : polices existantes et licences.
- `Assets/Editor/MereGrandHomeReview.cs` : préparation de scène et capture de contrôle.
- `Assets/QualityReview/Interface/Accueil_MereGrand.unity` : scène de présentation.
- `Assets/DomainePrototype.cs` et `DomainePrototype.LocalLobby.cs` : consommation de la demande d’entrée venant de l’accueil et sélection du formulaire existant.
- `Packages/manifest.json` et `packages-lock.json` : activation du module Unity UI Toolkit et de ses dépendances intégrées.

Aucun GLB, fichier Blender, maillage, matériau ou texture source de personnage n’a été modifié.

## Validation et suite

L’aperçu vérifiable est `output/previews/interface/accueil-unity.png`, rendu dans Unity sur une copie isolée du projet. Le contrôle passe par les huit destinations de boutons et vérifie l’ouverture/fermeture des panneaux. Cela ne constitue pas un test multijoueur sur téléphones.

L’accueil est validé par l’utilisateur. Le nouvel écran de salon est décrit dans `soiree-de-mere-grand-interface-salon.md` et attend sa propre validation. La connexion Internet et la nouvelle carte restent des étapes distinctes.
