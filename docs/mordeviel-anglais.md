# Mordeviel en anglais

## 23 décembre 2026 — pack anglais déployé sur Contabo

La version de référence de `language-en` est **`93b7b4591f6ac474`**. Le responsable du serveur a confirmé le déploiement après les étapes de contrôle. Son relevé SHA-256 correspond à l’archive locale. Les sorties finales de contrôle de l’API et des fichiers distants ne sont pas jointes. Les versions mentionnées plus bas sont historiques.

- Archive locale — `D:\Mordeviel_Unity\Mordeviel\English-Qwen\candidate\language-en-93b7b4591f6ac474.tar.gz` (92 846 341 octets).
- SHA-256 — `a1fca68242ca3a475b025ea98b058de3aa6374c32a020049cf724f86e27b4292`.
- 442 fichiers vérifiés dans l’archive locale, dont 438 WAV Qwen3-TTS, le dictionnaire et trois vidéos conservées. Les voix françaises et les packs de Mère-grand restent indépendants.
- 375 prises retenues par contrôle automatique, dont 44 par équivalence de transcription. Les 63 autres ont été écoutées et sélectionnées après comparaison et corrections ciblées, notamment pour le Joueur de flûte, la Sorcière, le Maire, le Salvateur et le Grand Méchant Loup.

Pour vérifier la version servie, interroger `GET /content/packs` avec l’en-tête `X-Mordeviel-Languages: 1`. Le serveur relit `language-en/active.json` à chaque requête. En cas de retour arrière, restaurer le manifeste sauvegardé avant activation en conservant les dossiers de versions. Ne pas écraser le catalogue global.

**À valider sur Android** — mettre à jour le pack déjà installé, puis tester les voix en partie Classique, Intense et Horreur, ainsi que la lecture hors ligne. Aucun nouvel APK prévu pour ce seul changement audio.

## Cartes mixtes, préparation MDJ et chat des esprits

Les nouveaux libellés français et anglais et les corrections de vocabulaire sont dans le client Flutter. Aucun nouveau média anglais. Le fichier ui.json de travail correspond à celui du pack dd9d2572892afd4c, dont l’archive locale a été vérifiée. Aucun besoin de régénérer le pack avant la compilation. Si Contabo sert une version antérieure, publier l’archive existante contenant les voix du Sage et la vidéo des Lunes. Vérifier GET /content/packs avec X-Mordeviel-Languages égal à 1. La version distante n’a pas été contrôlée. Les packs de Mère-grand restent indépendants.

## Bénédiction du Créateur — pack local dd9d2572892afd4c

Cette archive remplace la précédente et conserve la vidéo des Lunes. Les 442 entrées vérifiées incluent les voix anglaises `sage/loyalty.wav` et `sage/blessing.wav`. Les équivalents français et la planche `assets/rewards/blessing.png` sont embarqués. Archive sur D: dans Mordeviel_Unity/Mordeviel/English, SHA-256 `ef3d2284b7d01bed2d2db81c59566b3375e1af52dfe3beab66c601744a5895e6`.

Publier ensemble le backend, le pack et un nouvel APK. Les anciens APK appellent la même route mais ne présentent pas les nouveaux droits. Aucune mise en production à ce stade.

Le serveur crée creator_blessings au démarrage. L’ouverture du coffre accorde une fois par compte deux mois calendaires UTC (dernier jour si nécessaire), couvrant thèmes, cartes et voix Intense et Horreur. Les achats restent distincts. Si le compte a déjà reçu le coffre welcome, seuls les accès sont accordés. Sinon il reçoit aussi 1 800 Lunes d’or, 2 500 de bronze et jusqu’à trois stickers différents selon le stock non possédé. Le cadeau 0.3.5 reste séparé. La boutique et la collection affichent l’échéance locale. Un rappel en jeu apparaît à la première visite pendant les sept derniers jours sur chaque appareil.

Vérifications locales effectuées sur serveur de test et dans Flutter (360 × 780). À vérifier sur téléphone après distribution, notamment le son en sortie de coffre et les salons avec un compte ancien.

## Récompense de fin de partie — pack local 7115a75a4add12df

Le pack contient 440 entrées. La seule nouvelle ressource depuis 73be5e2335216728 est `coin_rain.mp4` (« Here's your reward. You've earned it. »). Conserver cette vidéo dans `D:/Mordeviel_Unity/Mordeviel/English/` pour les générations suivantes. Les images restent identiques et le doublage du Sage remplace les deux phrases françaises après séparation de la voix et des bruitages.

Publier le pack et distribuer un nouvel APK contenant le changement de `coin_reward_scene.dart`. Le français embarqué reste utilisé en français ou en l'absence de la vidéo anglaise. Tester le versement en anglais hors ligne après installation du pack, puis le retour au français. Archive locale `language-en-7115a75a4add12df.tar.gz` vérifiée, SHA-256 `4989f38a029e3407102222dd2bd0130e7eedb060b0300a6c827cc85575e01c04`. Aucun déploiement effectué.

## État du 16 décembre 2026 — première version locale

Le français reste la langue embarquée. Les préférences audio, de visite et d’introduction permettent de reconnaître une installation existante. Si aucune trace ne subsiste, le choix initial réapparaît. Changement dans les réglages audio, rubrique Langue. Le pack actif est protégé de la suppression.

Le pack Mordeviel `language-en` contient 438 fichiers, dont 436 WAV issus des profils de jeu, un dictionnaire de 2 877 entrées et la vidéo anglaise. Les voix de jeu sont des synthèses Windows avec traitements différents par personnage. Le narrateur de l'introduction utilise Qwen local. Les traductions Argos et les voix sont à relire et écouter avant diffusion. Les modèles de vote, les minuteries, le journal, les variantes de rôles et les répliques prédéfinies des bots passent par le dictionnaire anglais. Les pseudos et les messages humains sont conservés. Les réponses libres d’Ollama, les messages serveur hors catalogue et les textes intégrés aux images peuvent encore apparaître en français. Les extraits audio et les effets Horreur restent à évaluer sur téléphone. Le contenu Unity est indépendant.

### Distribution

Archive locale `D:\Mordeviel_Unity\Mordeviel\English\language-en-79ee01008fb981e3.tar.gz`. Elle contient uniquement le dossier language-en, son manifeste active.json et les fichiers de la version. Déployer le backend mis à jour puis extraire cette archive dans `backend/content/packs` ou dans la racine configurée par MORDEVIEL_CONTENT_ROOT. Ne pas remplacer catalog.json par le catalogue de test sur D:. Ne rien déposer dans content/meregrand. Vérifier la réponse de GET /content/packs avec l’en-tête X-Mordeviel-Languages égal à 1 puis sans cet en-tête pour les anciens clients. Distribuer ensuite l’APK mis à jour. Aucun déploiement effectué.

### Reproduction

Les prises de l’intro utilisent `tools/audio/create_intro_sorcier.py --english --take 1` et `tools/audio/score_intro.py CHEMIN_FFMPEG --english`. Le script `tools/audio/english_voices.ps1` écrit les voix de jeu sur D:. Les scripts translate_english.py et build_english.py dans tools/content prennent le répertoire English de D: en argument. Le premier requiert le modèle Argos fr-en 1.9, SentencePiece et CTranslate2. Le second ne touche pas au catalogue français. Pour le test de transfert Flutter passer `--dart-define=EN_PACK_TEST=D:/Mordeviel_Unity/Mordeviel/English/packs` dans la copie de test sur D:.

Plan proposé le 16 décembre 2026. Traductions et voix à valider avant production.

## 1. Préparer un parcours pilote

Inventorier les textes de Flutter, du catalogue partagé, des messages serveur et des images. Lister les annonces vocales par identifiant, édition, personnage, durée disponible et moment de déclenchement. Commencer par l’accueil, le Sage, le salon Classique et une nuit suivie d’un vote.

Proposer un anglais international. Conserver Mordeviel et les pseudos. Tester « Game Master » pour le MDJ, « Guardian » pour le Salvateur, « Elder » pour l’Ancien et « Gold Moons » pour les Lunes d’or. Valider le vocabulaire avec les règles sous les yeux.

## 2. Séparer langue et logique

Activer les traductions Flutter avec gen_l10n et les fichiers ARB français et anglais. Prévoir les pluriels et les variables. Détecter la langue du téléphone, conserver le français par défaut si elle est inconnue et mémoriser les préférences de texte, de voix et de sous-titres séparément.

Les rôles, actions, votes et récompenses gardent leurs identifiants. Envoyer les événements système sous forme de codes avec paramètres et traduire chez chaque joueur. Garder un texte de secours pour les anciennes versions. Conserver les messages humains tels quels et définir la langue des bots au niveau du salon.

## 3. Faire passer une audition au sorcier

Produire deux essais anglais de la première scène avec le même personnage, l’un posé, l’autre plus inquiétant. Valider la prononciation de Mordeviel, la diction et le jeu sur haut-parleur de téléphone. Proposition de texte à chronométrer avant enregistrement intégral.

| Temps | Narration pilote |
| --- | --- |
| 0–10 s | Mordeviel… A peaceful village, deep in a forgotten forest. But when night falls, the nightmare awakens. |
| 11–19 s | Wolves hide among the villagers and hunt each night. Some villagers have gifts that can hold them at bay. |
| 21–31 s | At dawn, the village mourns its dead. Debate. Trust no one… then vote. But beware. An innocent soul may burn. |
| 33–39 s | Will you be the hunter… or the prey? Let the hunt begin. |

Exporter musique et bruitages séparément de la narration. Recaler les baisses de volume sur les voix anglaises. Remplacer le texte incrusté « Entrer dans le village » par « Enter the village » sur le montage anglais. Vérifier la zone tactile et les sous-titres. Proposer la relecture après changement de langue sans imposer à nouveau la vidéo.

## 4. Étendre progressivement les voix

Après validation du pilote, produire les annonces du MDJ, les personnages et les fins de partie en Classique, puis Intense et Horreur. Préparer un pack vocal anglais téléchargeable avec manifeste, tailles et empreintes. Conserver les sons communs en un exemplaire. Si une voix manque, afficher le sous-titre et respecter la durée de la phase. Prévenir avant tout basculement audio vers le français.

## 5. Valider avant diffusion

Jouer une partie avec deux téléphones réglés dans des langues différentes. Comparer les phases, les votes et les gains. Tester les boutons étroits, les notifications, les appels vocaux, les interruptions, la reconnexion et le jeu hors ligne. Contrôler que les effets ne coupent jamais le narrateur. Faire relire et écouter par un anglophone. Étendre ensuite aux défis, à la boutique, au site, aux mails et au module Unity.


### Vérification locale du pack anglais du 16 décembre 2026

Version `43c3431aab4c2438`. Analyse Dart de lib sans anomalie et 70 tests Flutter ciblés réussis sur D:, dont le compteur initial du vote, le retour au français, le transfert interrompu et le redémarrage hors ligne. Aperçu Flutter simulé dans `D:/Mordeviel_Unity/Mordeviel/English/english-vote.png`. Validation Android et écoute en partie encore nécessaires. Aucun déploiement Contabo.

### Voix du Sage et prestige

Le pack `1c18304c819b96d1` ajoute les trois répliques anglaises dans `sage/` (level, title, immortal). Le français reste dans les ressources de l’application. Régénérer les prises avec `tools/audio/create_intro_sorcier.py --prestige D:/Mordeviel_Unity/Mordeviel/Temp --take 1`, puis ajouter `--english` pour la deuxième langue. Les prises doivent être traitées et renommées avant de reconstruire le pack. Distribuer la nouvelle version du pack avec la mise à jour. Un ancien pack conserve les sous-titres anglais et les effets communs sans basculer sur une voix française.

### Murmures du village

La version `aa445a781ed34013` contient aussi 24 pistes `whispers/0.wav` à `whispers/23.wav`. Une ancienne version sans ces pistes reste silencieuse lors des pauses en anglais. Tester le volume sur téléphone avant diffusion.

Le pack 79ee01008fb981e3 ajoute les deux annonces du coffre de bienvenue du Sage.

## 17 décembre 2026 — Ouverture anglaise du chasseur

Le chargement utilise opening.mp4 dans language-en. Le français embarqué reste disponible avec un ancien pack ou en français. La cinématique narrative sorcier.mp4 reste distincte. Conserver D:/Mordeviel_Unity/Mordeviel/English/opening.mp4 à côté de ui.json pour les prochaines générations via tools/content/build_english.py. La piste anglaise reprend le chasseur de référence et les images originales sans réencodage.

Version locale 73be5e2335216728, 439 entrées. Archive language-en-73be5e2335216728.tar.gz dans ce même dossier English, SHA-256 57a9ccf8bb3a9ec922ab3906360dd0219eb3d1dd2d9479a16d75bdd70461f726. Les 14 tests Flutter d’ouverture et transfert ont réussi. Prévoir le nouvel APK et la mise à jour du pack sur Contabo, puis un essai Android hors ligne. Aucun déploiement effectué.
 
## Régénération anglaise Qwen — en cours, hors production

Travail local dans D:/Mordeviel_Unity/Mordeviel/English-Qwen. Les 438 WAV du catalogue dd9d2572892afd4c comprennent 401 pistes des dix narrateurs, six de Sulfuron, sept du Sage et 24 murmures. Les références des narrateurs sont dans docs/audio-auditions. Le Sage reprend old_wizard, Sulfuron sa référence française et les murmures alternent ghost, cold_killer, old_witch et duke. Les trois vidéos restent distinctes. Vérifier leurs pistes intégrées avant publication. Ne pas remplacer leurs ambiances ni leurs bruitages par une voix seule.

- Le processus lancé écrit plan.json, render.log, errors.log et checks.json. Contrôler worker.pid et le processus Python enfant avant une reprise. Un fichier pause dans le dossier de travail arrête la boucle après la prise courante. Ne jamais lancer deux générations dans le même dossier.
- Pour reprendre depuis la racine du projet, utiliser le Python de .tools/audio/qwen_onnx/.venv, avec TEMP, TMP, HF_HOME sur D et les caches Python désactivés (-B). Exécuter tools/audio/english_qwen_batch.py avec le chemin du dossier English-Qwen puis le chemin de ffmpeg.exe. Deux essais maximum par réplique. Les prises brutes et normalisées sont séparées dans takes et review.
- tools/audio/check_english_qwen.py avec le chemin du dossier English-Qwen affiche la progression et écrit pronunciation-review.json. Comparer le texte et la transcription, écouter les prises, en particulier les noms, les rôles, les rires et les chiffres. Ne pas confondre transcription correcte et qualité de diction. Corriger les écarts avant assemblage. Le contrôle automatique peut rejeter des homophones corrects.
- L’option `--build` exige 438 prises retenues. Le registre `listened.json` associe les 63 sélections à l’écoute à leur empreinte SHA-256. Conserver aussi `edits/` pour les deux raccords du Joueur de flûte. La génération produit une archive séparée sur D: sans déploiement automatique.
