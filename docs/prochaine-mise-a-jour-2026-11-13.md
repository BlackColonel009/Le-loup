# Prochaine mise à jour — demandes enregistrées le 13 novembre 2026

Statut au 15 novembre 2026 : **implémenté et testé localement ; déploiement serveur et nouveau build de l’application à effectuer**.
Les demandes enregistrées ont été reprises à la demande explicite de l’utilisateur.

## 1. Trois salons en ligne avec MDJ automatique

Statut : **implémenté côté serveur et affichage Flutter**.

- Un salon Classique, un salon Intense et un salon Horreur, chacun dirigé par un bot MDJ sur le serveur.
- Une participation par compte, par salon et par jour ; le joueur peut ensuite passer aux deux autres salons puis revenir le lendemain.
- Pour chaque partie, le MDJ choisit aléatoirement une capacité entre 4 et 20 joueurs.
- Afficher dans le salon le nombre de joueurs nécessaire pour démarrer.
- Si au moins un joueur humain est connecté et prêt pendant plus de deux minutes, compléter les places manquantes avec des bots.
- Le MDJ choisit une composition de rôles aléatoire valide, lance la partie et dirige automatiquement la suite.
- Conserver les conditions de Lunes d’or des joueurs en fin de partie : résultat, édition et nombre de nuits.
- Objectif : permettre de jouer et de gagner des pièces même lorsque peu d’humains sont en ligne.

Validés par l’utilisateur le 15 novembre : Le Veilleur (Classique), Le Stratège (Intense), Le Fossoyeur (Horreur) ; consommation au lancement réel ; reconnexion à la même session ; restitution sans résultat après interruption ; remise à zéro à minuit à Lomé. Un salon complet d’humains prêts démarre immédiatement.

## 2. Raccourci « Défis & récompenses » flottant sur l’accueil

Statut : **implémenté en haut de l’accueil, hors de la zone qui défile**.

- Le raccourci reste fixé à l’écran lorsque le joueur fait défiler l’accueil.
- Il doit rester visible et accessible pendant le défilement, au lieu de disparaître avec le contenu.
- Préserver son accès aux défis et récompenses.
- Déterminer sa position exacte lors de l’essai visuel, sans masquer les autres boutons ou la navigation.

## 3. Bouton « La Soirée de Mère-grand » avec chaînes animées

Statut : **implémenté dans Flutter, avec respect des mouvements réduits et de l’arrière-plan**.

- Décorer le bouton d’une chaîne et d’un cadenas, dans l’esprit des cartes verrouillées.
- Animer les secousses du cadenas et les mouvements des chaînes, avec des étincelles provoquées par leurs mouvements.
- Conserver le comportement actuel au clic : ouvrir l’affiche de l’événement.
- Le cadenas sert à attirer la curiosité ; il ne doit pas bloquer l’ouverture de l’affiche.
- Garder l’affiche et les ressources existantes ; cette demande ne lance pas une nouvelle étape de reconstruction de la scène Unity.

## Reprise

Voir [les détails techniques et les vérifications](mise-a-jour-mordeviel-2026-11-15.md). La capture de l’accueil est un rendu de widgets Flutter à la taille d’un téléphone ; ce n’est pas un test d’APK installé ni une modification de la scène Unity.
