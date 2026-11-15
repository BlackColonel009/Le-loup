# Salon mobile — deuxième étape de l’interface

11 novembre 2026. Accueil validé par l’utilisateur. Salon à valider séparément.

## Présentation

Le salon reprend les polices, dégradés et boutons prune/or/sauge de l’accueil. Il affiche une grille des participants et une liste latérale défilante, les états prêt/en attente, le nombre de joueurs, le code et l’adresse locale.

Tous les participants apparaissent en Rubine avant le lancement. Les images sont les références illustrées du projet, pas les nouveaux personnages 3D riggés en cours de préparation. Aucun camp secret n’est révélé dans cette grille.

## Connexions et commandes

Les contrôles utilisent directement `LocalLobbyServer` et `LocalLobbyClient`, conservés sans réécriture du protocole :

- Formulaire de création avec pseudo et choix MDJ joueur ou observateur.
- Formulaire d’entrée avec pseudo, adresse IPv4/port et code à six chiffres.
- État prêt validé par le serveur.
- Nombre de Loups modifiable par le MDJ ; le service existant réinitialise les confirmations après changement.
- Invitation copiée avec adresse et code, sans secret d’administration.
- Lancement, sélection des trois départs du prototype et confirmation par le MDJ.
- Rôle individuel reçu du serveur affiché uniquement sur l’appareil concerné après attribution.
- Confirmation avant fermeture ou départ ; libération des connexions et du serveur quand l’écran est quitté ou désactivé.
- Messages de validation et de connexion visibles dans l’interface.

Ce sont des salons sur réseau local. La nouvelle interface n’établit pas de liaison Internet au backend Mordeviel et ne synchronise pas encore les déplacements 3D entre joueurs. La dernière étape du salon l’indique explicitement.

Le nouveau salon s’ouvre directement dans l’accueil, sans charger ni modifier la carte du prototype. Les anciens écrans et scripts du prototype sont conservés.

## Ouvrir dans Unity

Dans le projet `unity/SoireeDeMereGrand`, choisir **Mère-grand → Validation graphique → 7 — Salon mobile**, puis **Play**. Cette scène ouvre le formulaire de création ; elle ne crée pas de salon sans saisie et confirmation.

Depuis l’accueil, les boutons Jouer/Créer/Rejoindre ouvrent également ces formulaires.

## Fichiers modifiés ou ajoutés pour cette étape

- `Assets/MereGrandLobbyScreen.cs` : nouvel adaptateur de présentation du service local, formulaires et cycle de vie.
- `Assets/MereGrandHome.cs` : ouverture/fermeture du nouveau salon et destination initiale facultative.
- `Assets/HomeUI/Home.uss` : styles du salon et des formulaires, liste défilante.
- `Assets/Editor/MereGrandHomeReview.cs` : ouverture de la scène et capture de contrôle avec connexions locales.
- `Assets/QualityReview/Interface/Salon_MereGrand.unity` : scène de validation.
- `Assets/QualityReview/Interface/Accueil_MereGrand.unity` : régénérée pour les nouvelles références sérialisées.
- Métadonnées Unity associées.

Aucune modification des sources GLB, des fichiers Blender, des textures de personnages ou du protocole réseau.

## Vérification ciblée

Le contrôle Unity ouvre un serveur et quatre clients locaux sur le même ordinateur : Logan, Rubis, Luna, Milo. Trois confirmations sont envoyées et vérifiées dans l’état du serveur avant la capture. Ces noms servent uniquement à la validation automatisée ; ils ne remplissent pas les salons des utilisateurs.

Aperçu réel : `output/previews/interface/salon-unity.png`. Marqueur de contrôle : `MEREGRAND_LOBBY_FOUR_CLIENTS_READY_OK`. Cette vérification ne remplace pas un essai entre téléphones ni un test de partie 3D multijoueur.

Attendre la validation visuelle explicite avant de passer à la prochaine partie de l’interface.

## Validation utilisateur

Le 11 novembre 2026, l’utilisateur valide explicitement le rendu du salon Unity. La validation concerne sa présentation. Les limites de connexion et de test ci-dessus restent applicables.
