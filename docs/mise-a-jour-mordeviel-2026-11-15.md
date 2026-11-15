# Mise à jour Mordeviel — 15 novembre 2026

Statut : code local et vérifications ciblées. Aucun déploiement, push ou APK livré dans cette étape.

## Salvateur

Le défaut signalé (mort par les loups dans les trois éditions) n’a pas été reproduit avec le moteur actuel. Aucun changement de règle de protection n’a été effectué pour prétendre le corriger.

- Sept nouveaux tests contrôlent la protection normale Classique, Intense et Horreur, la protection de soi-même, son expiration, l’interdiction de deux nuits consécutives sur la même cible et l’attaque supplémentaire de l’Alpha.
- Cinq essais avec de vrais sockets contrôlent la protection normale des trois éditions, le renforcement Intense et le sacrifice Horreur : la cible survit dans tous les cas ; le sacrifice tue le Gardien à sa place.
- La protection normale ne bloque pas le poison ou le tir personnel du Loup Blanc, conformément aux règles existantes. Vérifier l’historique de la partie affectée et la version réellement utilisée sur le serveur pour poursuivre le diagnostic si cela se reproduit.

## Chat, préparation et bots

- « Je suis prêt » remonte avant les informations et la liste des joueurs, dans Village, Préparation et Actions.
- La discussion publique du Conseil reste accessible durant la partie, y compris la nuit. Les canaux privés restent dans Discussions avec leurs contrôles d’accès.
- L’ouverture d’un nouveau vote remet la conversation à zéro ; les messages restent ensuite visibles après le vote et pendant la nuit suivante. Les anciens identifiants de citation sont invalidés à la remise à zéro.
- Les joueurs éliminés et le MDJ restent en lecture. La pause et la fermeture volontaire de la parole par le MDJ empêchent l’écriture.
- Les bots distinguent conseil et conversation libre. Salutations ciblées, réponse à un salut collectif par un interlocuteur désigné, mentions/réponses, humeur, rire et réactions taquines aux insultes. Un « pourquoi » après une insulte reprend le contexte de la plaisanterie.
- Catalogue de phrases et mots-clés locaux, sans service LLM. Temporisation, plafonds de réponses et filtrage des stickers limitent les boucles entre bots.

## Salons quotidiens

- Le Veilleur / Classique, Le Stratège / Intense et Le Fossoyeur / Horreur sont créés automatiquement par le serveur.
- Chaque nouvelle session choisit une capacité de 4 à 20, imposée aussi par le serveur Dart. La composition aléatoire reste valide et comporte moins de pouvoirs dans les petites tables.
- Chaque humain doit utiliser un compte vérifié. Réserver une place ne consomme pas la partie ; le départ de cette place en attente la libère.
- Deux minutes de présence continue d’un humain connecté et prêt déclenchent le remplissage. Une table pleine d’humains prêts démarre sans attendre.
- Au lancement, les places non prêtes sont retirées sans consommer leur accès. L’admission humaine est verrouillée avant le remplissage ; les bots reçoivent des autorisations privées à usage unique pour entrer dans le salon verrouillé.
- La participation est consommée par compte, thème et date au lancement effectif, avec transaction SQLite. Une session commencée avant minuit et lancée après minuit consomme le jour du lancement.
- Reconnexion avec le compte et le jeton de session d’origine, sans nouvelle participation. Les entrées sans résultat sont restituées à la fermeture définitive ou au redémarrage.
- Le jour est calculé côté serveur à minuit UTC, correspondant à Lomé. Chaque thème est indépendant.
- Le MDJ gère les rôles, nuits, réactions, élection, débats, votes, sentences et résultat. Les actions humaines ont une fenêtre nocturne de 45 s ; les débats et votes disposent de 60 s. Les appels sans action en attente peuvent se terminer plus tôt après leur présentation. Les échanges privés humains gardent leur fenêtre.
- Les Lunes réutilisent les barèmes existants et le paiement idempotent. Les défis réservés aux tables humaines restent exclus lorsqu’il y a des bots. Aucun compte MDJ fictif ne perçoit de Lunes.
- Le résultat reste accessible deux minutes avant qu’une nouvelle session soit créée pour les joueurs suivants. Une session en attente reste disponible sans expiration de six heures ; une partie bloquée au-delà de la durée maximale du moteur est fermée et remboursée en accès.
- Le salon affiche les places prévues, les humains prêts, le délai et l’accès du jour avant l’entrée. Ce sont des métadonnées publiques, sans données privées de rôles.

## Accueil

Le raccourci Défis & récompenses reste fixé au-dessus du défilement. Le bouton Mère-grand reçoit deux chaînes, un cadenas qui se secoue et des étincelles. Toute la surface reste cliquable et ouvre l’affiche existante. Aucun modèle ou fichier Unity n’est changé.

Aperçu réel des widgets Flutter en 390 × 844 : [accueil après défilement](design/mordeviel/accueil-mise-a-jour-2026-11-15.png). Vérifications de disposition également en 844 × 390 ; ce ne sont pas des captures d’un APK installé.

## Vérifications effectuées

- 43 tests Python passent : salons quotidiens, intégration avec vrai moteur Dart, bots existants, cycle en ligne, fonctions sociales et Lunes. La simulation accélère les attentes du contrôleur tout en conservant le moteur réel et ses résultats.
- 42 tests Flutter passent : accueil, portrait/paysage, bouton décoré cliquable, discussion publique nocturne, séparation des canaux privés, bots et protection du Salvateur.
- Cinq essais WebSocket Salvateur passent, couvrant les trois éditions et les deux pouvoirs spéciaux.
- Les tests de variantes de cartes et de citations de messages ont également été exécutés pendant la mise au point.
- Analyse Flutter et Ruff sans erreur. Pytest signale des avertissements de dépendance Starlette/httpx et de fermeture de pipes de sous-processus sur Windows ; aucun test en échec. Ces avertissements ne constituent pas une validation de production Linux.

## Fichiers de cette mise à jour

- Moteur : `packages/local_host/lib/src/night_game.dart`, `server.dart`, `client.dart`, `test_bots.dart`, `bot_dialogue.dart` et `packages/local_host/bin/online_worker.dart`.
- Serveur : `backend/src/mordeviel_api/daily_rooms.py`, `online.py`, `main.py`, `social.py` et `backend/.env.example`.
- Interface : `apps/mordeviel/lib/main.dart`, `lobby_native.dart`, `events/mere_grand_teaser_button.dart`, `social/daily_room_info.dart`, `social/online_hub.dart`, `village/village_chat.dart`, `village_guidance.dart`, `village_navigation.dart`.
- Vérifications : `apps/mordeviel/test/guardian_pack_regression_test.dart`, `public_chat_lifecycle_test.dart`, `home_update_test.dart`, `bot_dialogue_test.dart`, `village_guidance_test.dart` ; `packages/local_host/tool/guardian_chat_network_smoke.dart` ; `backend/tests/test_daily_rooms.py`, `conftest.py`.

Les modifications précédentes de la finition du Loup Blanc et les travaux Unity présents dans le répertoire sont conservés ; ils ne constituent pas des changements de cette mise à jour.

## Mise en service

Déployer ensemble le backend et `packages/local_host`, puis redémarrer le service API existant `legendeofwolf.service`. Le service conserve un seul worker API, comme sa configuration actuelle. Dart doit être disponible via `MORDEVIEL_DART` ou le PATH. `MORDEVIEL_DAILY_ROOMS=1` active les trois tables (valeur par défaut) ; `0` les désactive au prochain démarrage. La base communauté doit rester sur son volume persistant.

Reconstruire et distribuer l’application pour les changements d’interface. La version de publication administrateur et la version de l’APK restent à synchroniser au moment de cette distribution ; elles n’ont pas été augmentées ici.
