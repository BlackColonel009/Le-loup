# Essai jouable de Rubine — 12 novembre 2026

Étape demandée : essayer les déplacements dans Unity avec une interface utilisable, avant les autres interactions et les doigts. La séquence cinématique de glissade/sortie sera remplacée par une vidéo de l'utilisateur ; ses anciens essais ne sont pas intégrés à cette scène.

## Essayer

Une application Windows autonome est compilée sous `output/builds/Rubine-Essai/Rubine-Essai.exe`. Elle démarre sur la présentation `Accueil_MereGrand` : bouton Jouer vers le salon existant, puis entrée **ENTRER DANS L’ESSAI DE RUBINE** une fois le rôle Rubine attribué. Le bouton **Essayer Rubine** dans l'accueil et le salon permet également d'accéder immédiatement au contrôle local. Le retour depuis l'essai restaure l'écran précédent.

Lancer `Rubine-Essai.exe` dans ce dossier, en conservant `Rubine-Essai_Data`, `UnityPlayer.dll` et les autres fichiers à côté de lui. La compilation Windows 64 bits a réussi (`RUBINE_WINDOWS_BUILD_OK`, 281 109 311 octets selon Unity). Le lancement de contrôle sans interface graphique a chargé les assemblages et le moteur physique sans erreur ; il ne remplace pas un essai visuel par le joueur.

Ouvrir `Assets/Refonte/Essai_Rubine_Jouable.unity`, puis Play. Le menu `Mère-grand > Jouer > Essai Rubine` permet aussi de préparer/ouvrir cette scène.

Depuis les scènes existantes Accueil_MereGrand ou Salon_MereGrand, cliquer sur **Essayer Rubine** en mode Play. L'essai se charge à côté du salon : ses connexions restent actives. Pause puis Retour restaure l'écran précédent. En ouverture directe de l'essai, Retour ouvre l'accueil.

- Analogue à gauche, tactile ou glisser avec le bouton gauche de souris : déplacement progressif.
- À mi-course : marche ; à fond : course ; relâcher : ralentissement et arrêt.
- ZQSD, WASD ou flèches : déplacement à pleine amplitude.
- Pause ou Échap : figer/reprendre l'essai. Perte de focus : arrêt de la commande et mise en pause.
- Caméra inclinée en suivi, portrait et état de déplacement ; terrain neutre borné. Aucun décor final proposé.

## Vérification effectuée

Unity 6000.3.28f1, exécuté en arrière-plan dans la copie isolée `.tmp/flat-review-unity`. Le test ouvre l'accueil, déclenche son entrée d'essai, envoie des événements de pointeur au véritable analogue et vérifie marche (1,33 m/s), course (3,2 m/s), déplacement effectif, arrêt au relâchement, pause immobile, reprise et retour à l'accueil.

Marqueur : `RUBINE_PLAYABLE_VERIFY_OK pointerWalk=1,333333 pointerRun=3,2 release=True pause=True return=True` dans `.tmp/rubine-playable.log`. Une exception préexistante de l'indexeur UnityEditor.Search apparaît au démarrage ; le contrôle de jeu aboutit. Les captures de marche/course ont été examinées. Vidéo Unity réelle : `output/previews/interface/rubine-jouable/rubine-jouable-unity.mp4`.

L'essai tactile sur téléphone et le retour depuis un salon avec plusieurs appareils ne sont pas validés par ce contrôle local. Aucun déplacement multijoueur synchronisé n'est ajouté. Le HUD complet (vie, boosts, interactions, minimap) reste à raccorder à ses systèmes lors des étapes correspondantes. Cette interface est limitée aux commandes utilisables pour cet essai.

## Fichiers effectivement modifiés ou ajoutés

- `Assets/MereGrandHome.cs` : entrée d'essai à l'accueil.
- `Assets/MereGrandLobbyScreen.cs` : entrée depuis le formulaire et le salon.
- `Assets/RubineLocomotionInput.cs` : présentation jouable, pause/reprise, retour et libération de l'analogue à la perte de focus.
- `Assets/RubinePracticeSession.cs` et métadonnée : ouverture additive et restauration de l'écran précédent.
- `Assets/Editor/RubinePlayableReview.cs` et métadonnée : préparation de scène et vérification ciblée.
- `Assets/Editor/RubinePlayableReview.cs` : compilation de l'application Windows autonome avec présentation au démarrage.
- `Assets/Refonte/Essai_Rubine_Jouable.unity` et métadonnée : scène assemblée à partir de la locomotion validée, avec limites physiques.
- `ProjectSettings/EditorBuildSettings.asset` : scènes d'essai et d'interface accessibles au chargement ; scène de travail initiale conservée.
- `AGENTS.md`, `idée_codex.md`, `REPRISE_INTERACTIONS_RUBINE.md` et cette documentation : décisions et état.

Les chemins Assets et ProjectSettings sont relatifs à `unity/SoireeDeMereGrand`. Le moteur d'animation existant, les sources GLB/FBX, les fichiers Blender et les textures de personnages ne sont pas modifiés par cette étape. Les anciennes scènes d'interactions restent des essais historiques et ne sont pas chargées ici.

Statut : prêt pour l'essai utilisateur ; validation de la prise en main attendue avant l'étape suivante.
