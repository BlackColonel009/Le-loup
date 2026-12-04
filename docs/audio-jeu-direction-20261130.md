# Musique, sons et voix de La Soirée de Mère-grand

## 3 décembre 2026 — Phases musicales synchronisées aux chronos

Les durées par défaut sont 300 s de jour et 210 s de nuit ; le créateur du salon peut les modifier avant de lancer la partie. Le lecteur musical n'utilise pas ces constantes pour décider du passage : il lit le temps restant de l'horloge locale ou les échéances serveur avec la durée de nuit choisie dans le salon. `Night Escape` joue le jour, `Night Lights` pendant la nuit au-dessus de 60 s restantes, et `suspense_last_minute.ogg` joue seul de 60 s à zéro. À l'aube, la musique de jour démarre immédiatement. Les fondus de quatre secondes entre ces pistes ont été retirés pour ne pas les prolonger dans la phase suivante ; le ciel garde sa transition visuelle. La journée locale commence une fois la carte chargée. En réseau, la musique de jour reprend dès l'aube, y compris pendant le conseil ; le verdict vidéo peut la couper pour garder les voix audibles. Une nuit configurée à 60 s ou moins utilise le suspense dès son début.

Raccord modifié dans `MereGrandNightMusic.cs`, `ClairierePracticeBridge.cs`, `NewRubineActions.cs`, `RubinePracticeSession.cs` et `MereGrandFirstDaySession.cs`. Le contrôle `Editor/MereGrandDayMusicReview.cs` vérifie les durées configurables, les bascules à 61 s, 60 s et zéro, puis un cycle automatique de 2 s par phase ; son exécution Play reste à faire après libération des processus Unity actuels. L'assembly runtime a compilé sans erreur sur D: lors d'un autre contrôle du projet à 14:17. Les OGG et leurs empreintes restent inchangés.

## 3 décembre 2026 — Night Escape sur la carte de jour

La piste 03 `NightEscape.ogg`, déjà utilisée à l'accueil et au salon, est désormais chargée aussi par `MereGrandNightMusic` dans la scène jouable. Elle suit le jour en Visite libre et pendant les phases jouables de jour du salon. La lecture commence à la position atteinte par la musique d'accueil lors de l'entrée sur la carte ; le lecteur d'accueil s'arrête alors. La synchronisation plus récente décrite ci-dessus remplace les fondus entre pistes : `Night Lights` démarre à la nuit, le suspense prend le relais à 60 s restantes, puis `Night Escape` revient immédiatement à l'aube. Pendant le chargement réseau et la vidéo du verdict, le lecteur de la carte reste silencieux ; au conseil, la musique du jour peut jouer. La pause immédiate à la mort, la reprise du fantôme et le curseur Musique s'appliquent aux trois pistes. Les sons du jeu restent sur leur réglage indépendant.

`MUSIQUE_JOUR_CYCLE_OK` : essai Unity PC depuis Accueil → Visite libre, activation et volume des trois sources successifs, retour au jour, pause et reprise vérifiés. Le contrôle automatisé sans fenêtre a démarré l'accueil directement ; il ne valide pas le départ audiovisuel sur « Présentes... », l'écoute subjective, un vrai salon LAN ni Android. Rapport : `output/previews/audio-day-20261203/controle.txt`. Aucun fichier OGG modifié. Scripts modifiés : `MereGrandNightMusic.cs`, `MereGrandWelcomeMusic.cs`, `RubinePracticeSession.cs`, `MereGrandFirstDaySession.cs`, `MereGrandAudioSettings.cs`. Contrôle ajouté : `Editor/MereGrandDayMusicReview.cs`. Le lanceur `Ouvrir_Unity.cmd` accepte un `-ExecuteMethod` optionnel pour les contrôles ciblés, sans changer son ouverture ordinaire ; tous ses caches et temporaires restent sur D:.

## 2 décembre 2026 — Deuxième partie : rivière et mare

Les OGG 27 (`son_de_riviere`), 31 (`son_pres_de_la_marre_journee`) et 32 (`son_pres_de_la_marre_nuit`) ont été copiés sans réencodage vers `Assets/StreamingAssets/MereGrandAudio/Water/` sous les noms `river.ogg`, `pond_day.ogg` et `pond_night.ogg`. Chaque SHA-256 correspond à l'original externe.

`ClairierePracticeBridge` installe `ClairiereWaterAmbience` dans la visite libre après l'initialisation des vraies surfaces de nage. Des rayons sondent ces maillages sans lire leurs sommets non accessibles ; la distance horizontale approximative règle le volume, nul au-delà de 28 m pour la rivière et 22 m pour la mare. Les deux ambiances de mare se fondent selon `NewRubineActions.IsNight`. Les boucles sont en 2D et suivent la position du joueur actif (Rubine ou son avatar loup) ; les OGG originaux ne sont pas modifiés.

Statut : fichiers copiés et contrôlés, syntaxe C# sans erreur. La distance, les volumes, le passage jour/nuit et l'écoute restent à vérifier en Play Mode par Accueil → Visite libre. Android et réseau non testés. Les sons de coffres, d'alerte et de portes restent pour les parties suivantes.

## 2 décembre 2026 — Première partie des nouveaux sons : pas

Quatre OGG fournis dans `D:/Téléchargements/new perso/Son & musique/convertion en ogg/` ont été copiés sans réencodage, avec SHA-256 identique, vers `Assets/StreamingAssets/MereGrandAudio/Footsteps/` : piste 25 → `human_forest.ogg`, 26 → `wolf_forest.ogg`, 29 → `wolf_wood.ogg`, 30 → `human_wood.ogg`. Les originaux restent dans le dossier fourni.

`MereGrandFootstepAudio` est assuré sur le moteur Rubine et sur le contrôleur des trois formes de loup. La boucle est spatiale, choisie selon extérieur/maison (`MaisonVisit.CurrentLevel`) et démarrée uniquement si le personnage se déplace réellement au sol. Elle s'arrête à l'arrêt, à la nage, à la mort, pendant les menus ou après un téléport. Sa hauteur augmente progressivement avec la vitesse mesurée, jusqu'à ×1,5 à la vitesse de course ; volume initial 0,55, sans modification du fichier OGG. Pèlerine dans le moteur Rubine conserve les pas humains.

Statut : quatre copies contrôlées par empreinte et syntaxe C# ciblée sans erreur. L'utilisateur a validé cette partie et demandé de continuer. **Lecture et équilibre audio dans Accueil → Visite libre non encore vérifiés en Play Mode** ; raccord réseau et Android non validés.

30 novembre 2026 — Première partie : repérage de l'existant. **À valider par l'utilisateur avant de passer à l'intégration audio.** Aucun média ni réglage de jeu n'a été modifié.

## Périmètre

Ce suivi couvre uniquement la musique, les ambiances, les bruitages et les voix de **La Soirée de Mère-grand** dans Unity. Chaque ajout sera présenté et validé séparément.

## État vérifié dans les fichiers

| Couche | Existant | Point à traiter ensuite |
| --- | --- | --- |
| Jeu 3D Unity | Des sons ponctuels sont raccordés dans les scripts `Assets/` : mare, loup, combat, interactions et audio des vidéos de présentation. Deux répliques de combat portent le nom `provisoire`. | Faire un inventaire par scène et définir une régie commune pour musique, ambiance, effets et voix avant de nouveaux raccords. |
| Médias | Les fichiers Unity repérés sont sous `unity/SoireeDeMereGrand/Assets/Resources/` et `Assets/Refonte/`. | Distinguer les sons validés des provisoires et les médias réellement présents dans le paquet joué. |

## Proposition de première réalisation

Commencer par **la musique et l'ambiance de la scène Unity jouable de La Soirée de Mère-grand** : choisir les moments de lecture, l'enchaînement jour/nuit et le volume par rapport aux voix. Préparer un essai audible dans Unity, puis demander la validation avant les bruitages et les voix.

Statut : repérage terminé ; choix musical et intégration non commencés, en attente de validation de ce périmètre.

## Dossier audio fourni le 30 novembre

Source externe examinée en lecture seule : `D:/Téléchargements/new perso/Son & musique/convertion en ogg/`.

- 38 fichiers `.ogg`, aucun sous-dossier, 9 366 251 octets au total ; les 38 en-têtes portent la signature OGG.
- Pistes 01 à 04 : quatre morceaux nommés `chuch combat`, `labyrinthe`, `Night Escape` et `Night Lights`.
- Pistes 05 à 20 : seize fichiers dont les noms désignent principalement des cris et répliques de loups, Pèlerine et Rubine.
- Pistes 21 à 38 : dix-huit fichiers dont les noms désignent principalement des effets et ambiances (repas, portes, pas, rivière, mare, coffre, artefacts, coups et attaques).

Ce classement découle des noms de fichiers : le contenu sonore, les durées, les niveaux et les boucles n'ont pas encore été écoutés ou validés. Aucun fichier n'a été copié ni importé dans Unity.

## Vérification de l'import Unity

Contrôle ciblé de `unity/SoireeDeMereGrand/Assets/` le 30 novembre : **aucun des 38 fichiers OGG fournis n'y figure**, et aucun fichier audio présent dans `Assets` ne porte le même nom de base. La scène de départ `Assets/Refonte/Travail_Refonte.unity` ne contient qu'un `AudioListener` dans les références audio textuelles vérifiées.

Cinq WAV existent toutefois déjà dans le projet Unity actif : `Canards.wav`, `Grenouille.wav`, `LoupHurlement.wav`, `loup_reaction_provisoire.wav` et `pelerine_prends_ca_provisoire.wav`. Les scripts Unity utilisent certains de ces sons. L'absence d'import des 38 OGG ne signifie donc pas que le jeu Unity est entièrement muet. Ce contrôle de noms et fichiers ne prouve pas si un WAV existant reprend le même enregistrement qu'un OGG fourni ; aucune comparaison auditive ou de signal n'a été effectuée.

Statut : vérification des fichiers terminée ; aucune importation ni modification Unity.

## Décision utilisateur — musique d'accueil

Au démarrage de La Soirée de Mère-grand, jouer `soireedemeregrang.03.Night Escape.ogg` comme musique d'accueil. La piste boucle après chaque fin pendant l'attente de connexion des joueurs au salon et jusqu'à leur entrée dans le jeu. Une vidéo de présentation peut couper cette musique ; lorsque la vidéo s'estompe, la musique continue pendant la phase d'attente. Elle ne doit pas se superposer à la bande son de la vidéo. L'arrêt de cette boucle correspond à l'entrée effective de tous les joueurs dans la partie jouable.

Statut : règle audio définie par l'utilisateur, non importée ni raccordée dans Unity. Le comportement précis de reprise temporelle après une vidéo (position conservée ou redémarrage de la piste) reste à fixer lors de l'essai audible.

## Raccord de la musique d'accueil

La piste 03 est copiée octet pour octet sous `unity/SoireeDeMereGrand/Assets/StreamingAssets/MereGrandAudio/NightEscape.ogg` (SHA-256 source et copie : `FA1990A2C76865B3E722161FAF7DA01A7FDBA837E5DB6D9D8BCE8F5B2A0808C8`). Le conteneur OGG n'est ni réencodé ni recompressé.

`MereGrandWelcomeMusic.cs` charge cette piste au démarrage de l'accueil, la joue en boucle pendant le salon et l'attente, la met en pause au lancement effectif d'une vidéo de rôle et reprend à la position conservée à la fin ou à la fermeture de la vidéo. `MereGrandFirstDaySession.cs` l'arrête au début effectif de la phase jouable et la relance en cas de retour au salon. Le script de présentation et l'accueil sont raccordés à cette régie. Les MP4 et leurs pistes son ne sont pas modifiés.

Fichiers modifiés ou ajoutés : `Assets/MereGrandHome.cs`, `Assets/MereGrandRolePresentation.cs`, `Assets/MereGrandFirstDaySession.cs`, `Assets/MereGrandWelcomeMusic.cs` et sa méta, `Assets/StreamingAssets/MereGrandAudio/` avec `NightEscape.ogg` et les métas. Aucun autre OGG du dossier fourni n'a été copié.

Statut : raccord écrit et copie vérifiée par empreinte. Le lancement de Unity en mode batch a échoué avant compilation à cause d'un verrou sur `Library/SourceAssetDB` et d'un délai de licence ; aucune écoute Play Mode ni validation Android n'est acquise. Journal : `.tmp/welcome-music-unity.log`. La vérification audible dans Unity reste nécessaire avant de présenter cette étape comme validée en jeu.

## Correction du 1er décembre — départ sur « Présentes... »

La demande précise le moment de départ : **la musique doit commencer au premier affichage de « Présentes... » dans l'introduction DoDstudio**, pas dès l'activation de l'écran d'accueil. `MereGrandWelcomeMusic.Prepare()` charge la piste en silence ; l'introduction attend que ce préchargement soit prêt avant d'afficher le texte. `DoDStudioPresentation` émet `PresentsShown` lors du premier rendu du texte, et `MereGrandHome` appelle alors `Begin()`. L'événement est émis une seule fois par introduction. Si le fichier est illisible, l'introduction continue avec une erreur de journal au lieu de rester bloquée. Les accès directs de vérification qui sautent l'introduction ne lancent pas la musique avant un écran « Présentes... ».

Fichiers modifiés pour cette correction : `Assets/Refonte/Studio/DoDStudioPresentation.cs`, `Assets/MereGrandHome.cs`, `Assets/MereGrandWelcomeMusic.cs`, ce document et `idée_codex.md`. OGG et vidéos inchangés. Statut : déclenchement déplacé dans le code ; compilation et écoute du moment exact en Play Mode non encore confirmées. Plusieurs processus Unity sont ouverts ; le contrôle de fenêtre disponible n'a pas montré l'éditeur sélectionné, donc aucune capture/écoute Unity fiable n'a été obtenue.

## 1er décembre — paroles et sons de mort de Rubine

Décision utilisateur et raccords préparés :

| Moment du jeu | OGG source | Déclenchement dans le code |
| --- | --- | --- |
| Rubine commence à examiner un cadavre | `soireedemeregrang.14.A la vue d'un cadavre.ogg` | Après acceptation de `BeginDayWork("examiner")` sur un vrai cadavre proche. |
| Rubine mange | `soireedemeregrang.20.miam_miam_rubine.ogg` | Pendant l'action `eating_food`, 1,1 s après son démarrage, quand les mains approchent de la bouche. |
| Un coup mortel fait tomber Rubine | `soireedemeregrang.17.cri-d'agonie.ogg` | Au passage des cœurs à zéro par dégâts, juste avant `SetDead(true)` qui démarre la mort ; pas pour la noyade. |
| Le panneau « VOUS ÊTES MORT ! » apparaît | `soireedemeregrang.19.Game-over-rubine.ogg` | À la construction du panneau de mort de Rubine, y compris par noyade. |
| Fond sonore du même panneau | `soireedemeregrand.05.game over.ogg` | En même temps que la réplique de game over ; arrêt lors du passage au fantôme ou du retour à la vie. |
| Écran de mort d’un Loup | `soireedemeregrand.01.game over loup.ogg` | À l’apparition du texte, en jeu et au verdict du puits selon le camp réel du condamné. Voix au premier plan et fond commun à 25 %. |

Les cinq OGG sont copiés sous `Assets/StreamingAssets/MereGrandAudio/Rubine/`, leurs empreintes SHA-256 correspondent aux fichiers fournis ; pas de réencodage ni de compression ajoutée. `MereGrandRubineAudio.cs` les charge pour le seul joueur Rubine local et protège le panneau de mort d'une répétition. Les scripts d'examen, de sacoche, de vie et d'après-vie déclenchent les sons une fois par action acceptée.

L'action Blender `eating_food` fournie (frames 5 à 350, 24 fps) reste inchangée. Le FBX initial dans `Assets/Resources/RubineEating/` était vide d'armature et d'animation car l'armature masquée du Blender source n'avait pas été sélectionnée à l'export ; il désactivait le bouton Manger via `CanBeginEating`. Le FBX de cette destination a été réexporté depuis le Blender préparé, sans modifier celui-ci ni le FBX conservé dans `Assets/Refonte/ChatManger20261129/`. Un réimport Blender du nouveau FBX confirme 67 os, 679 courbes et une action sur les images 6 à 141. L'importeur Unity le configure en Humanoid sur l'avatar Rubine validé, avec `animationCompression: 0`. Le moteur joue les 5,65 premières secondes du geste sur le haut du corps pendant que la locomotion reste disponible ; la voix part à 1,1 s, quand les mains approchent de la bouche. Aperçus réellement rendus depuis le Blender source aux frames 5, 60 et 125 : `output/previews/rubine-audio-eating-20261201/`. Ces images valident le mouvement du **source Blender**, pas son retargeting dans Unity.

Fichiers de code modifiés/ajoutés : `MereGrandRubineAudio.cs`, `RubineLocomotionMotor.cs`, `RubineFruitBag.cs`, `RubineFruitBag.UI.cs`, `RubineHealth.cs`, `NewRubineCadaverInspect.cs`, `MereGrandAfterlife.cs`, `Editor/RubineEatingImporter.cs` ; cinq OGG et métas, FBX d'animation réexporté et méta. Aucun modèle ni texture de personnage modifié.

Statut : syntaxe C# ciblée sans erreur et code Unity de lecture/synchronisation préparé. La méta du FBX copié confirme l'import Humanoid sans compression, sans erreur d'import textuelle ; le rendu retargeté et l'écoute Play Mode ne sont **pas** validés. Deux tentatives batch ont été arrêtées avant compilation par le verrou `Library/SourceAssetDB` et un délai de licence (`output/rubine-audio-compile.log`, `output/rubine-audio-compile-2.log`). L'export vidéo Blender avec bande son n'a pas démarré car cette installation refuse `FFMPEG` comme format de sortie ; les trois PNG rendus et l'OGG source restent les aperçus disponibles. Contrôler les contacts des mains, la lecture des cinq sons et la synchronisation dans Unity avant validation utilisateur de cette partie ; Android physique non testé.

Suite : le son de manger est déclenché par l'horloge de l'animation à 1,1 s, une seule fois, et non par le simple clic. Les cinq OGG copiés sont décodables dans Blender ; leurs durées mesurées à 24 images/s sont respectivement 149, 62, 53, 51 et 120 images pour examen, manger, cri, voix game over et fond game over. La voix de manger se termine ainsi avant la fin des 5,65 s de geste.

La consommation de fruit exige désormais que l'action de manger soit disponible et libre avant de débiter le fruit ou d'ajouter le demi-cœur ; le bouton Manger reflète cet état. Ceci évite un soin silencieux sans geste si l'import du clip manque ou si une autre interaction occupe Rubine. La couche de geste ne verrouille toujours pas la locomotion une fois lancée.

Dernier contrôle ciblé : les cinq OGG gardent des SHA-256 identiques à leurs sources. Après le retour utilisateur « bouton Manger désactivé », le FBX vide a été remplacé par un export contenant l'animation réelle et contrôlé par réimport Blender. L'assemblage final, le retargeting et l'écoute en Play Mode restent à vérifier dans Unity avant d'affirmer une synchronisation visuelle en jeu. Il faut sortir du Play Mode, laisser Unity réimporter le FBX et relancer la scène pour tester le bouton.

2 décembre 2026 — Précision utilisateur : le geste de manger doit être visible sur la Rubine 3D de l'aperçu de la sacoche en « visite libre ». `BagPreviewStudio` ne jouait jusqu'ici que la pose de repos de sa copie 3D. Il superpose maintenant le clip de manger sur cette copie et cale son temps sur `RubineLocomotionMotor.EatingElapsed`, pendant que la sacoche reste ouverte. Le test `RubineBagReview` attend 1,2 s après le clic et prépare `01b-manger-rubine.png` pour le contrôle visuel Unity. Cette nouvelle capture n'a pas encore été produite : un autre éditeur tient le projet ouvert et la tentative batch s'est arrêtée avant compilation.

Pour que le cri accompagne réellement la chute visible, le panneau de mort de Rubine attend maintenant la fin de son animation (progression 95 %, secours à 5 s). La voix game over et le fond démarrent à l'apparition du panneau, qui reste cinq secondes ; le fond s'arrête au passage en fantôme. La noyade n'émet pas le cri de coup mortel mais suit la même présentation du panneau. Le loup conserve son parcours de mort existant. `Editor/MereGrandSpectralReview.cs` attend désormais le vrai panneau avant sa capture. Cette chronologie Unity et les volumes restent à contrôler en Play Mode.

## 2 décembre 2026 — Coffres, alerte et portes

L'utilisateur a demandé de poursuivre tous les sons restants et de les tester ensemble. Les cinq fichiers ont été copiés octet pour octet depuis `D:\Téléchargements\new perso\Son & musique\convertion en ogg\` :

| Fichier source | Copie Unity | Déclenchement |
| --- | --- | --- |
| `soireedemeregrang.18.crier-pour-allerter les rubine.ogg` | `Rubine/alert.ogg` | Clic d'alerte accepté et réception chez les autres Rubines proches de la partie. |
| `soireedemeregrang.22.son_d'_ouverture de porte.ogg` | `Interactions/door_open.ogg` | Début d'ouverture des portes et trappes. |
| `soireedemeregrang.23.son_de_fermerture_de_porte.ogg` | `Interactions/door_close.ogg` | Début de fermeture des portes et trappes. |
| `soireedemeregrang.33.son_reccup_artefacte_loup.ogg` | `Interactions/wolf_chest.ogg` | Coffre effectivement ouvert par un loup. |
| `soireedemeregrang.34.son_reccup_artéfacte_rubine.ogg` | `Interactions/rubine_chest.ogg` | Coffre effectivement ouvert par Rubine. |

Les SHA-256 source et copie sont identiques, dans l'ordre du tableau : `A630F52E92E79A4261207A6BC7A3EE42EDDAB7F5835AE55425E667D060076C6A`, `B44ABE521217E105C5809248EE9EE802CB3B4A1C3966A1372D646CF989EF09C2`, `0815B1D619C18B2811DB36D42327B6197C2345F4D173C9FB4D5A52AB56D08CFC`, `DF3DEC7821770FC7691886A4985934E4984D9BDF694F51875B9BF0CDE69ADDB2`, `E882B1D1EDE22EE539FBFEA28BD564BA280628AEFD9877AD916095B1CB638776`.

`TreasureChest.TryOpen` déclenche le son après attribution du gain et ouverture visuelle. `MaisonInteractable.SetOpen` déclenche le son seulement lors d'un changement d'état des objets `Door` ou `Hatch`, ce qui comprend les portes de la maison et les portails de jardin raccordés. `MereGrandInteractionAudio` charge une seule fois les quatre OGG spatiaux et emploie six sources indépendantes pour les ouvertures simultanées. Le cri est ajouté au chargeur de voix de Rubine ; il joue localement sur le bouton et sur la réception d'un nouvel `AlertAt` réseau. Le serveur existant exclut l'émettrice et limite les destinataires aux Rubines à 50 m.

Fichiers C# modifiés : `Assets/MereGrandRubineAudio.cs`, `Assets/NewCharacterHud.RubineAlert.cs`, `Assets/MereGrandFirstDaySession.cs`, `Assets/Refonte/Coffres/TreasureChestGameplay.cs`, `Assets/Refonte/Coffres/TreasureChest.cs`, `Assets/MaisonInteractions/MaisonInteractable.cs`, `Assets/ClairiereGardenGates.cs`. Ajout : `Assets/MereGrandInteractionAudio.cs` et sa méta, cinq OGG et leurs métas, dossier `Interactions/` et sa méta. La syntaxe de ces huit C# est vérifiée sans erreur. Aucun essai audible Unity, réseau réel, Android ou build n'a été effectué pour cette série ; l'utilisateur va tester l'ensemble depuis l'accueil et la visite libre.

## 2 décembre 2026 — Musique de nuit et suspense

Deux OGG supplémentaires sont copiés octet pour octet depuis le dossier source fourni : `soireedemeregrang.04.Night Lights.ogg` → `Assets/StreamingAssets/MereGrandAudio/NightLights.ogg` (SHA-256 `DB71A7A5ED0776586E7DCC123DCB736377D640A5D0872A9B00149A01056E54CE`) et `soireedemeregrang.01.chuch combat_remix.01.ogg` → `Assets/StreamingAssets/MereGrandAudio/suspense_last_minute.ogg` (SHA-256 `1EED79387AE2FC2F6B555E8C30B42886E8F0304EBEDFCC6B3E87665414D7D505`). La variante `chuch combat.ogg` n'est pas utilisée.

`MereGrandNightMusic.cs` est installé par `ClairierePracticeBridge.Connect` dans la scène jouable, pour la visite libre et le salon. Depuis la synchronisation du 3 décembre décrite en tête de ce document, chaque piste commence et s'arrête aux limites exactes de sa phase ; la transition de `ClairiereSkyAtmosphere` ne commande plus la musique. Chaque piste boucle pendant sa plage. En partie réseau, le décompte vient du temps serveur estimé du salon ; les observateurs reçoivent aussi l'ambiance. L'accueil garde sa musique distincte et celle-ci est arrêtée à l'entrée effective en jeu.

Fichiers du raccord initial : `Assets/ClairierePracticeBridge.cs`, `Assets/MereGrandFirstDaySession.cs`, `Assets/MereGrandAfterlife.cs`, ce suivi, le tableau de bord et `idée_codex.md` ; ajout de `Assets/MereGrandNightMusic.cs` et sa méta, deux OGG et leurs métas. La règle ultérieure de pause à la mort et reprise au fantôme est décrite ci-dessous. Syntaxe C# ciblée sans erreur et empreintes des copies identiques. Aucun essai audible Unity, réseau réel, Android ou build encore effectué pour cette étape ; vérifier le fondu jour → nuit, le seuil à 60 s et le retour au jour dans Accueil → Visite libre.

## 2 décembre 2026 — Deux réglages audio dans les Paramètres

L'accueil et l'icône Paramètres du HUD utilisent les mêmes contrôles : Musique et Sons du jeu ont chacun un curseur de 0 à 100 % et un bouton Couper/Réactiver. `MereGrandAudioSettings.cs` conserve niveaux et coupures dans `PlayerPrefs`. Le curseur Sons du jeu pilote `AudioListener.volume`, donc également les sons produits par les autres composants du jeu et les vidéos. Les sources de musique d'accueil et de nuit utilisent `ignoreListenerVolume` et le volume Musique séparé ; leurs fondus conservent leur progression quand le curseur change. La catégorie Sons du jeu inclut les voix, pas, eau, coffres, portes, faune, effets et bande son vidéo. Le panneau HUD devient défilable et place les deux réglages audio avant les commandes de disposition et de caméra.

Fichiers Unity : ajout de `Assets/MereGrandAudioSettings.cs` et sa méta ; modifications de `Assets/MereGrandHome.cs`, `Assets/NewCharacterHud.cs`, `Assets/NewCharacterHud.Responsive.cs`, `Assets/MereGrandWelcomeMusic.cs`, `Assets/MereGrandNightMusic.cs`, `Assets/MereGrandRedMoonVideo.cs` (vidéo de lune rouge passée par une `AudioSource` afin de suivre Sons du jeu). Aucun OGG ni ressource graphique modifié. Syntaxe C# des sept scripts vérifiée sans erreur. Deux ouvertures ordinaires ont affiché « File access error », puis l'ouverture autorisée a importé les scripts et compilé `Assembly-CSharp.dll` sans erreur C# ; journal `D:/Mordeviel_Unity/SoireeDeMereGrand/Logs/Unity-Ouvrir.log`. L'éditeur n'a pas présenté de fenêtre utilisable ; aucune capture de l'interface mobile ni écoute n'est validée. Après fermeture, le lanceur a recopié/vérifié le contenu de `Temp` et rétabli sa jonction sur D:. Contrôler les deux curseurs à l'accueil et en jeu via `Accueil_MereGrand.unity` → Play → Visite libre.

## 2 décembre 2026 — Mort et reprise par le fantôme

Le lecteur musical du cycle est créé comme objet indépendant dans la scène jouable, afin que la transformation Rubine → loup ne l'arrête pas lorsque le corps de Rubine est désactivé. `MereGrandFirstDaySession` transmet l'horloge réseau à ce lecteur. `MereGrandAfterlife.BeginDeath` met en pause les pistes musicales en cours immédiatement ; la mort et ses voix restent dans « Sons du jeu ». Le fond `game over` de Rubine joue à 25 % de son volume antérieur, tandis que la voix reste à son niveau normal. Quand `ContinueAsGhost` termine la création du fantôme, le lecteur reprend la piste encore pertinente à sa position précédente, ou choisit la nouvelle piste si la phase a changé. Une restauration avant la sortie du fantôme reprend aussi la musique. La visite libre arrête désormais la musique d'accueil à l'entrée effective dans le jeu et la reprend au retour à l'accueil. Depuis le 3 décembre, Night Escape sert aussi de musique de jour sur la carte ; voir la section récente en tête de ce suivi.

Fichiers C# modifiés : `Assets/MereGrandNightMusic.cs`, `Assets/MereGrandAfterlife.cs`, `Assets/MereGrandRubineAudio.cs`, `Assets/ClairierePracticeBridge.cs`, `Assets/MereGrandFirstDaySession.cs`, `Assets/RubinePracticeSession.cs`. Aucun OGG modifié. Syntaxe ciblée sans erreur et compilation Unity `Assembly-CSharp.dll` achevée sans erreur C# dans `D:/Mordeviel_Unity/SoireeDeMereGrand/Logs/Unity-Ouvrir.log`. L'éditeur n'a pas présenté de fenêtre Play exploitable ; l'arrêt au dernier coup, l'équilibre voix/fond et la reprise fantôme en visite libre et en salon restent à écouter. Pas de build ni de validation Android. `Temp` a été remis sur D: après ce contrôle.

## 3 décembre 2026 — Signaux de chasse et coffres

- Appel de la meute : fichier 06 fourni, lecture partagée à l’échelle du salon. Rugissement du Maléfique calé sur les huit secondes de voix.
- Pas nocturnes : les boucles de bois et de forêt existantes servent aussi aux personnages distants. L’indicateur de proximité est réservé à la chasse nocturne.
- Coffre enchanté : fichier 24 fourni, murmure spatialisé jusqu’à 6 m tant que le coffre est fermé.
