# Mes cartes mixtes / My mixed cards

Depuis l’avatar de l’accueil ou le profil communautaire, ouvrir **Mes cartes mixtes**. Choisir une édition pour chaque rôle et pour le Maire. Toucher la fiche pour lire ses pouvoirs, puis enregistrer. Réinitialiser demande également d’enregistrer.

Le MDJ choisit **Mixte** à la création en ligne ou dans les réglages du salon. Le décor est Classique. Le profil définit les éditions, pas les effectifs. Un rôle ajouté plus tard reprend son édition. Les ajustements par exemplaire restent dans le salon. Une édition pure efface les ajustements du salon uniquement.

La synchronisation nécessite une connexion au compte, y compris pour charger le profil en salon local. Sans choix enregistré, les cartes sont Classiques. Une édition expirée revient en Classique au chargement. Le serveur contrôle aussi les droits au lancement. Si un accès vient d’expirer, recharger Mixte avant la distribution.

## English

Open **My mixed cards** from your home avatar or community profile. Choose an edition for each role and the Mayor. Tap a card to read its powers. Save your choices, including after a reset.

As host, select **Mixed** when creating an online room or in room settings. Choose role counts separately. Changes to individual copies only apply to this room. Switching to a single edition clears room overrides. Loading your account requires an internet connection. Missing or expired choices default to Classic.

## Déploiement

Mettre à jour ensemble le serveur Python et le moteur Dart avant de distribuer l’APK. La table mixed_cards est créée au démarrage. GET et PUT /community/mixed-cards utilisent la session du compte. Les nouveaux libellés sont intégrés en français et anglais. Aucun changement de pack média.

## Interface validée et préparation MDJ

Le carnet de joueur et le profil communautaire ouvrent le même éditeur. Le guide bilingue du Sage se déplie à la demande. Les compteurs cuivre, bleu et violet récapitulent les éditions des 19 rôles et du Maire. La carte se retourne lors d’un changement. Le bouton de sauvegarde reste accessible.

La préparation du MDJ propose Salon, Éditions, Composition et Règles. Le compteur de joueurs prêts et le nombre de cartes restent visibles dans le pied de page. Rappeler prévient les retardataires. Lancer la partie ouvre la confirmation dès que la composition est valide et les joueurs prêts.

Les contrôles portent sur les trois éditions, la Voyante mixte, le retour au Classique, la séparation des comptes, les droits du Maire, l’expiration et les onglets. Captures Flutter simulées en français et anglais aux formats 390 × 844 et 340 × 740 dans D:/Mordeviel_Unity/Mordeviel/Apercus/CartesMixtes. Validation sur téléphone et déploiement à faire.

## Vérification des packs et vignettes

Depuis la liste des salons, le contrôle précède la connexion aux salons quotidiens. Une entrée par code ou invitation vérifie les réglages reçus du salon. La confirmation Prêt contrôle de nouveau les packs requis. Si le MDJ ajoute une édition pendant un téléchargement, les nouvelles dépendances sont vérifiées avant confirmation. Le joueur peut ouvrir la rubrique Téléchargements avec les packs manquants prioritaires. Annuler ne confirme pas le joueur.

Les cartes Intense et Horreur utilisent leurs propres fichiers dans Composition / Lineup. En mode Mixte, la personnalisation de chaque exemplaire prime sur le choix du rôle puis sur le décor. Les éditions distinctes d’un même rôle sont représentées par des vignettes superposées. Les vidéos de dévoration et les poses de victoire restent facultatives.

Les contrôles locaux vérifient la présence et la taille des fichiers selon le catalogue installé. Pour la publication, tester sur Android depuis un compte sans packs, puis avec un téléchargement interrompu et après une reprise.
