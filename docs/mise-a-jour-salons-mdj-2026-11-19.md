# Salons MDJ, discussions et alertes de carte — 19 novembre 2026

## Comportement

- Les salons quotidiens Classique, Intense et Horreur affichent un chrono fixe en haut de la navigation, y compris depuis les discussions et les actions. Le serveur diffuse désormais le démarrage du délai d’attente aux connexions des joueurs. L’horloge est synchronisée au serveur ; en cas de déconnexion ou de pause, le chrono indique son indisponibilité.
- Pendant le débat de jour, **Continuer** permet de lancer le scrutin dès que tous les humains vivants et connectés ont confirmé. Un seul humain suffit s’il est seul avec les bots. Le bouton ne saute ni les votes, ni les pouvoirs, ni les résultats. Les confirmations sont liées à la phase et au siège authentifié ; une ancienne confirmation ne vaut pas pour le conseil suivant.
- Les bots partagent une mémoire des salutations par table. Le retour du conseil ne les fait plus resaluer automatiquement les mêmes humains. Un message général du chat libre reçoit une seule réponse, qui mentionne son auteur. Les mentions et les réponses à un message permettent toujours de choisir un autre bot. Les bots du chat libre ne réagissent plus automatiquement aux réponses de leurs camarades.
- Les échanges reconnaissent les salutations, le bien-être, les préférences sur le jeu et les rôles, les demandes de conseils et certaines suites de conversation. Les répliques varient et conservent les accords de genre. Il s’agit de dialogues locaux à intentions et phrases préparées, sans service d’IA externe.
- Les effets déjà visibles sur la carte pour le participant (protection, Petite Fille et réactions de maisons) peuvent faire apparaître « Quelque chose se trame sur la carte… Venez voir ! ». Un appui ouvre le village. Le bandeau disparaît après cinq secondes et ne se répète pas pour le même événement. Les données du MDJ et celles des autres joueurs ne sont pas consultées par un joueur ordinaire.

## Fichiers de production modifiés

- `backend/src/mordeviel_api/daily_rooms.py` : décompte, confirmations, passage anticipé au vote et diffusion d’état.
- `backend/src/mordeviel_api/online.py` : identification du siège et traitement authentifié de `day.continue`.
- `packages/local_host/bin/online_worker.dart`, `packages/local_host/lib/src/server.dart` : commande privée de diffusion de l’état quotidien.
- `packages/local_host/lib/src/bot_dialogue.dart`, `packages/local_host/lib/src/test_bots.dart` : mémoire publique partagée et dialogues.
- `apps/mordeviel/lib/social/daily_room_status_bar.dart` : chrono et bouton Continuer.
- `apps/mordeviel/lib/village/village_activity_notice.dart`, `apps/mordeviel/lib/village/village_navigation.dart` : détection autorisée des effets et bandeau temporaire.
- `apps/mordeviel/lib/lobby_native.dart` : branchement des nouveaux contrôles.

## Vérification et livraison

- Tests Python : dix cas passent, dont lancement et fin de partie avec le vrai moteur Dart, diffusion WebSocket du chrono, maintien des récompenses et confirmations depuis quatre comptes distincts.
- Tests Flutter ciblés : 24 cas passent pour les dialogues, la navigation et les nouveaux contrôles ; tailles 390 × 844, 320 × 568 et 844 × 390 avec zones sûres simulées pour le nouveau bandeau.
- Aperçus générés par le moteur de rendu Flutter : `apps/mordeviel/build/previews/daily-room-day-phone.png` et `daily-room-lobby-phone.png`. Ce sont des captures de tests Flutter, pas des captures d’un APK exécuté sur un téléphone physique.
- Pour rendre ces changements disponibles : mettre à jour le backend et les scripts Dart de son moteur, redémarrer le service, puis reconstruire et distribuer l’APK Flutter. Aucun déploiement serveur ni build Android n’est effectué par cette modification.
- Les ressources, scènes et scripts Unity de La Soirée de Mère-grand ne sont pas concernés.
