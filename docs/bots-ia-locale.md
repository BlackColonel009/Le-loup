# Bots de Mordeviel — pilote conversationnel local

## Échanges entre bots du salon quotidien Classique

Le moteur choisit parmi 32 dialogues de deux ou trois répliques, sans appel à Ollama. Les dix sujets sont les réveils sans victime, avec une ou plusieurs victimes, les votes à égalité, blancs, sans bulletin ou avec élimination, et les nuits ordinaires, pluvieuses ou orageuses. Les verdicts spéciaux restent sans commentaire. Aucun bulletin individuel, rôle ou pouvoir ne sert à écrire les répliques.

Deux bots vivants et connectés peuvent échanger dans le chat libre en présence d’un humain vivant et connecté. Une intervention humaine interrompt la discussion. Une pause, une déconnexion des interlocuteurs ou un changement de sujet l’arrêtent aussi. Au moins 40 secondes séparent la dernière réplique d’un échange et la préparation du suivant. Les affinités de discussion restent en mémoire pour cette table uniquement et ne modifient aucun vote.

Contrôle depuis `packages/local_host` avec `dart tool/check_village_chatter.dart`. Vérifier sur le serveur le rythme réel, le passage rapide au vote et la reprise de parole par un humain avant toute extension aux autres salons.

## 16 décembre 2026 — deuxième étape du pilote Classique

Les salutations simples, remerciements, rires et prises de nouvelles du chat libre utilisent des répliques locales. Une question après une salutation reste éligible à Ollama. La table garde en mémoire au plus 12 citations publiques par participant et par canal, limitées à 110 caractères. La mémoire disparaît avec la table. Une accusation directe reconnue au conseil suivie d’une défense explicite lors d’une nuit ultérieure peut déclencher une réaction propre au tempérament du bot.

Le temps accordé à Ollama est plafonné à 5 secondes en libre et 8 au conseil, même si le serveur est configuré à 20 secondes. Le délai de décision et le réseau s’ajoutent. Sur Contabo, après déploiement et redémarrage du service entre deux parties, contrôler les durées avec

```bash
sudo journalctl -u legendeofwolf.service -f | grep --line-buffered 'bot.chat source='
```

Le journal rapporte le temps de préparation en millisecondes sans texte ni pseudo. Les sources sont `quick` (réplique immédiate), `ollama` (modèle), `fallback` (secours) et `stale` (réponse devenue obsolète). Comparer la proportion de secours aux réponses du modèle avant toute extension. Contrôle local depuis packages/local_host avec `dart tool/check_chat_pilot.dart` et un serveur simulé.

## État

Le premier raccordement est facultatif et désactivé tant qu’aucun nom de modèle
n’est défini. Le moteur de jeu continue de décider quand un bot parle et garde
ses réponses actuelles en secours. Le chat libre répond aux messages ordinaires,
même sans mot-clé reconnu. Quand une discussion reste silencieuse 20 secondes,
un seul bot par chat prend l’initiative de poser une question à un joueur humain.
Au conseil, les réponses aux messages restent liées à une mention ou à une
réponse directe ; une relance d’ambiance peut survenir après 20 secondes de
silence.

Ollama rédige les réponses et les relances à partir du fil public récent. Les
quatre tempéraments — prudent, théâtral, joueur et direct — sont décrits en
français dans le prompt et influencent aussi les répliques de secours du chat
libre.

Le client Dart appelle l’API locale Ollama depuis le processus `online_worker`.
L’adresse doit être en boucle locale (`127.0.0.1`, `::1` ou `localhost`) : le
client refuse une adresse distante pour éviter d’envoyer les messages ailleurs.
Le modèle reçoit le dernier message, jusqu’à trois messages publics précédents et trois citations plus anciennes du même canal,
le canal, la phase et le tempérament du personnage. Il ne reçoit jamais le rôle
secret du bot, les rôles des autres joueurs, les capacités privées, les bulletins
ou les actions de jeu. En cas de serveur indisponible, d’erreur ou de délai
dépassé, la réplique prédéfinie est envoyée.

## Configuration serveur

Installer Ollama sur la même machine que l’API et le laisser écouter uniquement
sur l’interface locale. Après avoir vérifié la mémoire disponible, télécharger
un modèle compact compatible avec le français, puis définir dans l’environnement
du service Mordeviel :

```ini
MORDEVIEL_BOT_AI_URL=http://127.0.0.1:11434/api/chat
MORDEVIEL_BOT_AI_MODEL=<nom exact du modèle installé>
MORDEVIEL_BOT_AI_TIMEOUT_MS=20000
MORDEVIEL_BOT_AI_DAILY_THEME=classic
```

La variable `MORDEVIEL_BOT_AI_MODEL` vide désactive l’inférence. Le fichier
`backend/.env.example` documente ces variables. Ne pas mettre le modèle dans Git
et ne pas exposer le port Ollama sur Internet. Pendant le premier pilote, le
modèle ne répond que dans le salon quotidien correspondant à
`MORDEVIEL_BOT_AI_DAILY_THEME` (`classic`, `intense` ou `horror`) ; la valeur par
défaut est `classic`. Les salons libres et les deux autres salons quotidiens
gardent les répliques actuelles. La taille de contexte est limitée à 2048 jetons
et la génération à 36 jetons pour contenir le coût mémoire et la longueur des
réponses.

## Limites du premier jalon

- Il rédige les réponses et relances à partir du contexte public, mais le
  déclenchement des tours reste encadré par le moteur de dialogue.
- Il n’effectue pas d’action de jeu et ne reçoit pas les informations secrètes.
- Les réponses peuvent être plus lentes ; au-delà du délai configuré, le bot
  répond avec la ligne de secours.
- Le modèle et sa consommation mémoire doivent être choisis en fonction de la
  RAM réellement disponible sur le VPS avant activation.

La taille du fichier quantifié n’est pas la mémoire totale requise par le modèle
en exécution ; mesurer la mémoire au chargement puis pendant plusieurs réponses.
