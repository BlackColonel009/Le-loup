# Propositions et direction de La Soirée de Mère-grand

## Accueil de l’application — 15 novembre 2026

Demande autorisée et implémentée localement : raccourci Défis & récompenses fixé hors du défilement ; bouton Soirée de Mère-grand avec chaînes, cadenas secoué et étincelles, conservant l’ouverture de l’affiche. Vérifications Flutter en portrait et paysage, sans modification de scène Unity ni de ressources de personnages. Détails : `docs/mise-a-jour-mordeviel-2026-11-15.md`. Statut : code testé localement ; nouveau build et déploiement à effectuer.

## Bond et dévoration du loup — contrôle visuel du 13 novembre 2026

Ajout demandé : bond déclenchable depuis 3 m, feinte de Rubine orientée par l'analogue (salto avant/arrière) et bref ralenti uniquement si le bond est évité dans la fenêtre de temps. Statut : **portée de 3 m codée et compilation C# réussie dans la scène d'essai, validation Play Mode en attente ; feinte et ralenti non intégrés faute de clip adapté vérifié**. Deux lancements Unity en arrière-plan se sont arrêtés avant l'ouverture de la scène (code 1, sans résultat de test). Aucun salto correspondant n'a été trouvé dans les animations locales. Chercher et prévisualiser une animation compatible avec le rig de Rubine avant de l'assembler.

Mise à jour après réception des FBX `Jumping.fbx` et `Jump Over.fbx` : les deux portent le squelette Rubine à 67 os et le même maillage à 9 380 sommets. Les poses Blender ont été inspectées. `Jumping` est une acrobatie avant ; `Jump Over` comprend le saut, une réception basse et une reprise. Les copies sources intactes sont dans `ArtSource/RefontePersonnages/RubineNouvelle/FeinteEtFranchissement/`, les clips Unity dans `Assets/Resources/RubineMoves/`. L'ancien `JumpingUp.fbx` utilisé comme franchissement a été copié dans `archives/soiree-de-mere-grand/2026-11-13-ancien-franchissement/` ; il reste actif pour le saut du tronc. La scène Rubine charge les nouveaux clips au démarrage. Statut : **compilation C# réussie, vérification Play Mode indisponible tant que le verrou Unity est détenu par un autre processus**. Le ralenti de l'esquive réussie reste à relier au loup. Une vraie rotation arrière nécessite un clip arrière distinct ; l'analogue inverse actuellement la direction du saut avant.

Statut : **en cours, non validé visuellement**. Les six clips de bond/prise (gris, Alpha et maléfique) sont créés dans Blender, importés dans Unity et liés aux rigs. Le bouton Morsure accepte un appui pendant la récupération et le rejoue ensuite ; le dégât attend la proximité de la gueule. Les clips de Rubine utilisés pour la réaction et l'accroupissement ont été copiés sans translation `RootT` afin de garder le maillage près du volume de collision. Le Play Mode vérifie les déclenchements et les dégâts, mais les captures à l'impact montrent encore une prise peu lisible sur les cheveux/épaule et une dévoration où les volumes se croisent. Ne pas considérer le test logique comme une validation de l'animation. Voir `docs/soiree-de-mere-grand-loups-essai-13nov.md`.

## Loups jouables — essai technique du 13 novembre 2026

Mise à jour course/morsure du 13 novembre : trois clips de galop ont été créés dans Blender sur copies des rigs fournis, puis intégrés avec une transition selon la vitesse. La condition de vitesse au clic a été retirée ; morsure à portée après approche, avec courte attente du clic. Scène Unity reconstruite ; Play Mode en arrière-plan confirme les trois chemins d'os, la course et une morsure après approche réelle, sans déplacer Rubine. Statut : **techniquement vérifié, validation visuelle utilisateur attendue**. Voir `docs/soiree-de-mere-grand-loups-essai-13nov.md` et l'APNG Blender `output/review/wolf-run/gris-galop-blender.png`.

Retour utilisateur « Rien du tout » sur la morsure : le bouton de la scène d'essai reçoit désormais l'appui souris/tactile sans attendre le relâchement ; une attaque à moins de 2 m oriente et rapproche brièvement le loup, sans dégât avant contact et sans traverser un obstacle. Messages visibles d'état et d'échec. Deux contrôles Play Mode réussis sur le même bouton : après approche en course et après arrêt à 0 m/s. Statut : **correction technique vérifiée ; validation manuelle du joueur encore attendue**.

État initial avant la correction de la course et de la morsure : **scène d'essai Unity fonctionnelle ; mâchoires ajoutées et prêtes pour le test de l'utilisateur**. Les trois modèles fournis et leurs textures natives 4K sans compression ont été importés ; l'état de partie commun gère pierre Alpha (20 s), cœur (15 s, vitesse ×2) et malédiction Alpha exclusive jusqu'à la fin de nuit. La scène `Assets/Refonte/Essai_Loups_Jouable.unity` propose clavier et analogue, morsure en course, choix contextuel « Dévorer », prise, secousse, projection et reprise du contrôle si Rubine survit. Chaque copie de travail possède désormais `jaw` et `mouth_grip` : la gueule s'ouvre pour mordre, revient en position de prise et se rouvre pour relâcher Rubine. Le dernier contrôle Play Mode vérifie accélération, freinage, dégâts, formes, durées, exclusivité et contact torse–gueule à environ 4 cm. Les GLB, textures et animations d'origine restent intacts. Cet état initial utilisait encore le clip `Walking` accéléré ; la mise à jour ci-dessus le remplace par une foulée de galop. La validation visuelle reste attendue. Voir `docs/soiree-de-mere-grand-loups-essai-13nov.md`.

## Bouton d’accueil Mère-grand — demande différée du 13 novembre 2026

Statut : **enregistré pour une mise à jour ultérieure, non implémenté**.
Ajouter une chaîne et un cadenas animés au bouton de l’application, avec secousses,
mouvement des chaînes et étincelles, pour susciter la curiosité. Le clic doit
continuer d’ouvrir l’affiche actuelle. Cette demande concerne l’accueil Flutter,
sans reprise de la scène Unity. Les autres points différés (raccourci Défis &
récompenses flottant et trois salons à MDJ automatique) sont consignés dans
[la note de mise à jour](docs/prochaine-mise-a-jour-2026-11-13.md).

## Cape dorsale de Rubine — 13 novembre 2026

Le pan arrière a été séparé sur une **copie** du GLB fourni ; capuche, col et corps restent distincts et les images originales ne sont pas réencodées. La copie Blender `ArtSource/RefontePersonnages/RubineNouvelle/Rubine_Cape_Dos_Animee.blend` contient une déformation `Cape_Soulevee`, exportée dans `Assets/Refonte/RubineNouvelle/Rubine_Cape_Dos_Animee.fbx`. Le haut conserve les poids d'os d'origine pour rester joint au col ; le bas passe progressivement aux poids du torse. Unity anime uniquement cette déformation selon la vitesse avec retour amorti à l'arrêt. Rendus Blender de face/dos/profil et vidéo `output/previews/personnages-refonte/rubine/cape/rubine-cape-dos-blender.mp4` ; sprint/arrêt/contrôles vérifiés dans Unity et build Windows actualisé. Statut : **aperçu à valider par l'utilisateur**. Il s'agit d'un pan skinné avec blendshape, sans nouvelle simulation physique de tissu. Voir `docs/soiree-de-mere-grand-rubine-cape-dorsale.md`.

## Sens de la prise de torche — 13 novembre 2026

L'utilisateur a corrigé le gros plan précédent : sur la vue latérale fournie, les quatre doigts doivent être à droite du manche et le pouce à gauche. La prise Unity a été retournée par pronation de l'avant-bras (180°), avec une transition adoucie ; le poignet reste dans l'axe. Le manche a été recentré dans la paume pour éviter un contact au seul bord de la main. Gros plans de face et de côté rendus, maintien vérifié pendant le déplacement, test des actions et build Windows réussis. Statut : **nouvelle prise à présenter et à valider**, sans passer à la flamme avant cette validation.

## Main fermée sur la torche — 13 novembre 2026

Correction demandée après le gros plan précédent : les doigts ne se refermaient pas suffisamment autour du manche. L'axe de flexion local utilisé dans `NewRubineActions.cs` était incorrect. Le nouvel axe replie les quatre doigts contre le manche, avec le pouce opposé, sans casser le poignet. La prise a été examinée de face, de côté et pendant le déplacement dans Unity ; l'essai des actions et le build Windows ont été rejoués. Sources GLB, textures et FBX inchangés. **Statut : nouveau gros plan à valider par l'utilisateur avant de poursuivre la flamme.**

## Correction pose d'attente et torche — 12 novembre 2026

L'utilisateur a fourni `move_wait.glb` et demandé que Rubine se tienne droite lorsqu'elle s'arrête. Source copiée sans modification dans `ArtSource/RefontePersonnages/RubineNouvelle/`. Le clip `wait` de 144 images a été préparé dans `Assets/Refonte/RubineNouvelle/Rubine_Attente.fbx` puis raccordé au repos du moteur ; le ralentissement existant fond vers cette pose. Rubine garde la pose droite quand la torche est activée, avec le bras gauche et les doigts animés séparément. Le manche est désormais centré entre les articulations du pouce et de l'index, après vérification en gros plan. Le tronc de transport fourni est abaissé à 1,30 m dans la scène d'essai ; sa source GLB reste intacte. Vérifications Unity des actions et de la locomotion réussies, build Windows actualisé. **Statut : aperçu à valider par l'utilisateur.** Proposition pour la flamme : une planche d'images transparentes animée au bout de la torche avec lumière vacillante ; attendre la validation visuelle avant d'ajouter ce nouvel effet.

## Nouvelle Rubine jouable — 12 novembre 2026, état présenté

La nouvelle Rubine issue de `Rubine_3D.glb` remplace l'ancien modèle dans `Assets/Refonte/Essai_Rubine_Jouable.unity`. Ses cartes sources natives sont conservées sans réencodage. Les clips FBX `run`, `climb` et `dig` sont repris ; `Walking`, `Run_to_Walk_Transition`, `RunningToTurn` et `JumpingUp` sont réutilisés pour marche, ralentissement/arrêt/reprise, demi-tour et saut. Le contrôle analogue, la pause et le retour au salon ont été vérifiés. Un build Windows a été produit avec accueil puis salon. La torche fournie est liée à la main gauche du nouveau rig ; les 15 articulations des doigts gauches se ferment pendant le port. La montée et le saut dans le tronc fourni ont été rejoués et capturés. `dig` est réservé par `BeginDayWork` aux tâches `lanterne`, `piège` et `réparation` ; les tâches de la future carte n'y sont pas encore raccordées. Statut : **aperçu à valider par l'utilisateur**. Points ouverts : la flamme source apparaît sombre en capture ; la fin du saut revient provisoirement au pied du tronc en attendant la vidéo de transport de l'utilisateur. Détails et aperçus : `docs/soiree-de-mere-grand-nouvelle-rubine-jouable.md`.

Mis à jour le 11 novembre 2026.

## État des interactions de Rubine — 12 novembre 2026

Nouvelles sources reçues : `Downloads/new perso/perso/GLB/Rubine_3D.glb` et `fbs/Rubine_fbx.zip`. Copiées sans réencodage dans `ArtSource/RefontePersonnages/RubineNouvelle/`. Inspection Blender : GLB 65 os dont chaînes complètes de doigts, zéro animation ; FBX 67 os (les mêmes 65 plus deux yeux), neuf clips `afraid`, `agree`, `climb`, `defeat_03`, `dig`, `dive`, `run`, `swagger`, `swim`. Même hiérarchie des 65 os, repère importé tourné. Maillages différents (GLB 22 369 sommets principaux, FBX 9 488) ; couleur GLB native 4K, ancienne Rubine 8K. Statut : inventaire réalisé, aucun remplacement dans la scène Unity, actions à vérifier visuellement sur le GLB. Voir `docs/rubine-nouvelle-glb-fbx-inspection.md`.

Décision utilisateur : remplacer le modèle 3D de Rubine par une nouvelle version qui possédera directement les os des mains et des doigts. Avant son arrivée, sauvegarder les animations existantes. Réalisé : `ArtSource/AnimationsSauvegardeesRubine/Rubine_Animations_Pour_Nouveau_Modele.zip` et `manifest.json` ; 18 animations originales séparées, neuf FBX supplémentaires copiés, quatre essais d'interactions sans glissade, un essai de doigts. Sources et textures d'origine conservées. Statut : bibliothèque prête pour examiner et adapter la nouvelle Rubine. Voir `docs/rubine-animations-sauvegardees-pour-nouveau-modele.md`.

Nouvelle étape demandée : refonte des deux mains de Rubine, doigts indépendants et réutilisation de la structure pour Pèlerine après validation. Copie Blender `ArtSource/InteractionsRubine/Rubine_Mains_Articulees.blend` préparée. Le corps d'origine de la variante contact a été rétabli avec ses poids (10 008/10 008 sommets pondérés après retrait local des anciennes mains). Chaque main possède quatre doigts à trois phalanges et un pouce à deux phalanges, soit 14 os de doigts par main. Démonstration Blender : ouverture, mouvements indépendants, fermeture sur la torche, relâchement. Statut : aperçu visuel à examiner et validation utilisateur attendue avant transfert Unity/Pèlerine. Les sources GLB/FBX et les textures ne sont pas modifiées.

**Nouvelle décision utilisateur : la glissade et la sortie cinématiques seront réalisées par une vidéo fournie par l'utilisateur.** Retirer cette scène animée du travail à produire ; les anciens essais restent historiques. Le raccord de la vidéo au transport sera traité ultérieurement.

**Étape actuelle autorisée : marche de Rubine jouable dans Unity avec analogue et interface.** Relier l'accueil et le salon existants à un essai local sur terrain neutre, sans réintroduire de carte archivée. Réutiliser les mouvements validés, permettre pause/reprise et retour au salon. Les doigts restent différés. La validation porte d'abord sur la prise en main ; la synchronisation des déplacements multijoueurs reste une étape distincte.

Résultat : `Assets/Refonte/Essai_Rubine_Jouable.unity` préparée et contrôlée dans Unity en arrière-plan. Entrée « Essayer Rubine » depuis l'accueil/salon, analogue, clavier, pause et retour. Test de pointeur réel réussi : marche, course, arrêt, pause et retour à l'accueil. Vidéo Unity sous `output/previews/interface/rubine-jouable/rubine-jouable-unity.mp4`. Détails et limites dans `docs/soiree-de-mere-grand-rubine-essai-jouable.md`. Statut : attend l'essai et la validation utilisateur.

Précision utilisateur : l'application Windows lancée doit commencer par la présentation et le salon déjà conçus, puis permettre de jouer Rubine. Le démarrage direct sur le terrain d'essai est écarté. Ajouter une entrée dans le salon en phase attribuée et conserver l'accès à l'essai local depuis l'accueil.

Application Windows compilée sous `output/builds/Rubine-Essai/Rubine-Essai.exe`, accueil en première scène, essai Rubine accessible depuis l'accueil ou le salon. `RUBINE_WINDOWS_BUILD_OK` dans `.tmp/rubine-windows-build-final.log`. Démarrage de contrôle en arrière-plan sans erreur moteur ; attend l'essai visuel et la validation utilisateur.

L'utilisateur confirme vouloir utiliser les 18 animations du FBX original. Proposition de répartition (à valider, pas encore intégrée en totalité) : Walking/Walking_Woman pour les variantes de marche ; Running pour la course normale ; run_fast_8/run_fast_9 pour sprint et fuite ; Run_to_Walk_Transition pour ralentir ; Excited_Walk_F pour une marche joyeuse ; Carry_Heavy_Object_Walk_inplace pour transporter un objet lourd ; Female_Crouch_Pick_Fruit_Basket_Stand pour la cueillette avec arrêt ; Female_Crouch_Pick_Throw_Forward pour ramasser puis lancer ; open_door/open_door_2 pour deux ouvertures adaptées à la porte ; Left_Hand_Bitten_Step_Back pour une morsure à gauche ; Knock_Down_1 pour un renversement non mortel ; Dead pour la mort ; Strangled_and_Fall_Forward pour une défaite par saisie au cou si cette interaction est retenue ; Boxing_Warmup pour une préparation au combat si ce mécanisme est retenu ; Boom_Dance pour une célébration. Les animations adaptées/assemblées complètent les transitions, le demi-tour, le ramassage en mouvement, le port de torche, les cachettes et le trajet entre troncs. Les clips supplémentaires de montée, saut et déplacement accroupi viennent des ressources fournies ; ne pas les présenter comme des créations originales. La glissade a une posture composée, encore à finaliser. Priorité au corps avant les doigts.

**Priorité décidée par l'utilisateur : terminer toutes les animations corporelles avant de reprendre les doigts.** Suspendre les retouches de mains et conserver les essais existants comme non validés. État confirmé des réalisations validées : marche, course, ralentissement/arrêt/reprise, demi-tour et ramassage automatique en mouvement. Ouverture de porte, cachettes, parcours des troncs et port de torche sont préparés mais restent à finaliser ou à valider visuellement ; les contrôles fonctionnels ne valent pas validation graphique. Procéder ensuite par animation corporelle, avec un aperçu concret et des vérifications ciblées.

Suite à la demande sur les bras et la torche : conserver les longueurs du modèle chibi, améliorer la fermeture de la main sur une copie. Fermeture progressive des quatre doigts et opposition du pouce préparées par `refine_rubine_torch_grip.py`, avec affinage local du maillage de main et correction des poids au poignet. Aucun allègement, aucune modification des textures sources. Présentation dédiée : `output/previews/personnages-refonte/rubine/doigts`. Cette prise reste à valider visuellement par l'utilisateur.

Retour utilisateur : prise des doigts jugée « pas mal », axe du poignet rejeté. Recherche CCHST/OSHA confirmant le principe de poignet neutre. Correction par `correct_rubine_neutral_wrist.py` après le post-traitement des doigts : main alignée sur l'avant-bras, orientation obtenue par rotation de l'avant-bras, torche attachée à cette prise. Nouvel aperçu dans `output/previews/personnages-refonte/rubine/poignet-droit`. Correction à présenter, sans déclarer la validation utilisateur acquise.

Précision suivante : tourner la prise vers l'intérieur, pouce orienté vers la poitrine gauche. Variante préparée `Rubine_Torche_Pouce_Interieur.blend`, rotation progressive de 45° de l'ensemble avant-bras/main, poignet conservé droit et doigts fermés. Aperçu dédié `output/previews/personnages-refonte/rubine/pouce-interieur`. Export Unity actualisé avec cette variante ; validation utilisateur encore attendue.

Retour décisif avec image Gemini : l'utilisateur demande une main saine, pleine, quatre doigts distincts et un pouce opposé ; les mains aplaties et pliées sont rejetées. Reprise locale par volumes arrondis et phalanges articulées dans `Rubine_Main_Prise_Naturelle.blend`, script `build_rubine_healthy_grip.py`. Aperçus sous `main-naturelle`. Étape de forme à présenter avant son raccord Unity ; ne pas considérer les anciennes prises comme validées. L'utilisateur exige de limiter fortement les essais et la consommation de quota.

Nouvelle préparation Blender et Unity réalisée avec les animations fournies, retargetées puis corrigées aux contacts. Torche levée et lumineuse, ouverture de porte, deux cachettes, montée et saut dans un tronc debout, glissade dans une scène séparée et sortie distante. Vidéos réelles dans `output/previews/personnages-refonte/rubine/corrections/v2`, détails dans `docs/soiree-de-mere-grand-rubine-contacts-corriges.md`. Statut : présentation corrigée à valider ; aucun ancien design réintroduit, aucun allègement autorisé ou appliqué. Rejouer soi-même et corriger les défauts visibles avant toute présentation. La carte finale reste à reconstruire, après validation de cette partie.

## Décision de reprise

L’utilisateur demande une refonte complète de la carte et de sa présentation.
Le travail reprendra à son retour, après la réinitialisation de son quota.
La priorité est un mini-jeu agréable à contrôler, avec un gameplay compréhensible
et un rendu cohérent. La référence de caméra et de lisibilité est League of Legends,
adaptée aux personnages chibi de Rubine, Pèlerine et du Loup.

Retirer de la scène de travail le décor actuel, la maison, les arbres, les lanternes
et les autres éléments de la carte. Conserver une copie de la scène précédente
et les ressources sources pour permettre la réutilisation et les comparaisons.
Reconstruire ensuite chaque partie séparément.

## Méthode demandée

- Exécuter une tâche précise à la fois et terminer cette étape avant la suivante.
- Montrer un résultat concret dans Unity ou Blender et attendre sa validation explicite.
- Travailler rapidement, avec des changements ciblés et des vérifications utiles au résultat.
- Donner une direction artistique concrète et proposer des améliorations visuelles.
- Présenter tôt un aperçu pour corriger la direction avant de consacrer du temps à la finition.
- Préserver les modèles et leurs cartes originales, aux résolutions natives.
- Conserver les propositions futures dans ce fichier, avec leur statut.

## Ordre proposé à confirmer à la reprise

1. Préparer la scène de travail vide et régler la caméra en hauteur, inclinée et stable.
2. Construire un sol de test simple et vérifier le déplacement d’un personnage.
3. Rendre jouable une poursuite courte entre Rubine et le Loup, avec des distances lisibles.
4. Vérifier la cachette, la capture et le retour visuel de ces actions.
5. Vérifier Pèlerine et ses interactions de combat, étape par étape.
6. Refaire la maison comme premier élément de décor jouable.
7. Ajouter les chemins, puis les arbres, puis les lanternes, chacun comme étape distincte.
8. Ajuster les lumières, les effets atmosphériques et les finitions après validation du jeu.

Cet ordre est une proposition de préparation. Chaque étape reçoit son accord
avant la poursuite du travail.

## Propositions graphiques enregistrées

### Caméra en hauteur

Statut — direction appréciée, réglages à valider.

Caméra 3D inclinée qui suit doucement le personnage. Montrer suffisamment de terrain
devant le joueur pour anticiper une poursuite, repérer une cachette et choisir une sortie.
Prévoir la lisibilité sur téléphone en paysage.

### Composition de la clairière

Statut — proposition à mettre en place progressivement.

La maison de Pèlerine sert de repère central. Les chemins guident le regard
et les arbres encadrent les zones jouables. Les éléments situés entre la caméra
et le personnage peuvent s’effacer visuellement pour garder l’action lisible.

### Nuit et lumières

Statut — proposition à tester après la base jouable.

Une nuit bleu profond, avec des lumières chaudes aux fenêtres et aux lanternes.
La torche de Rubine éclaire le sol et les objets proches. Une brume légère
peut occuper les creux du terrain.

### Lisibilité des personnages

Statut — proposition à tester avec la caméra retenue.

Utiliser des ombres de contact et un éclairage doux sur les contours pour détacher
les personnages du décor. Garder leurs couleurs reconnaissables pendant les poursuites.
Conserver les textures originales des personnages et leurs résolutions natives.

### Impacts et transformations

Statut — effets à examiner séparément pendant la refonte.

Un coup de marteau peut soulever poussière et feuilles, marquer une courte pause
au contact et provoquer une petite secousse de caméra. Chaque métamorphose doit
avoir une préparation, un moment fort et une retombée lisibles.

Le Loup aplati fourni a été validé et son branchement au quatrième coup a été préparé.
L’appel de Pèlerine avec un châle tourbillonnant dispose d’une scène d’aperçu.
Le retour à Rubine, la transformation violente en Alpha et le retour au Loup simple
restent des étapes de validation à programmer avec l’utilisateur.

### Première image de référence

Statut — proposition graphique appréciée, à construire par étapes.

Une vue de la clairière avec Rubine près de la maison permettra de fixer la caméra,
les couleurs et la lumière après la reconstruction des éléments nécessaires.
Cette image servira de référence aux étapes suivantes.

## Attaques spéciales ajoutées au fonctionnement

Statut — règles demandées par l’utilisateur, intégration et vidéos à traiter par étapes.

- Pèlerine — L’Ultime Revanche de Mémé, attaque Canne-Missile Magistrale.
  Vortex de flammes, poursuite guidée, explosion, Loup aplati et retour de la canne.
  Une finition pour l’impact non mortel, une autre pour l’impact mortel.
- Loup Alpha — La Coluche de la Meute, attaque Hurlement de Destruction Totale.
  Hurlement AWOUUU et destruction des pièges, cachettes, portes, tables, armoires,
  hautes herbes et arbres dans un rayon de 10 mètres. Une vidéo extérieure
  et une vidéo intérieure, choisies selon sa position au déclenchement.

Les détails et les points d’équilibrage à finaliser sont consignés dans
`docs/soiree-de-mere-grand-fonctionnement.md`.

Les quatre vidéos sources sont stockées dans `media/soiree-de-mere-grand/finitions`.
Le manifeste conserve leurs empreintes et usages. `finition_net_pelerine.mp4`
est provisoirement associé à la finition mortelle appelée « end » par l’utilisateur.
`finition_canne_pelerine.mp4` sert à frapper et éloigner le Loup vivant.

## Titres comics des coups spéciaux

Statut — direction fournie par l’utilisateur, rendu Unity à valider.

Canne-Missile Magistrale utilise des lettres bombées, inclinées vers l’avant,
en or et orange feu, avec contour noir épais et liseré blanc lumineux.
Hurlement de Destruction Totale utilise des lettres massives et acérées,
rouge sang et violet, traversées d’impacts d’ondes de choc blancs.

Apparition à l’ouverture de la cinématique avec un rebond d’échelle
0 → 1,2 → 1,0 en 0,2 seconde et une vibration légère du texte.
Placement en haut ou au tiers inférieur selon le cadrage, avec les onomatopées
POW, PAW et FIOUUU et les sons correspondants. Les détails sont consignés dans
`docs/soiree-de-mere-grand-fonctionnement.md`.

## Prochaines propositions

### Archivage effectif de l’ancienne génération — 12 novembre 2026

À la demande explicite de l’utilisateur, anciens personnages, scènes, cartes, décors, accessoires, textures, sons/effets et fichiers Blender de l’ancien Domaine déplacés hors du projet actif vers `archives/soiree-de-mere-grand/2026-11-12-ancienne-generation`. 1 351 fichiers déplacés, 3 473 283 506 octets en incluant les anciens doublons de la copie Unity de test ; fichiers `.meta` conservés, empreintes SHA-256 vérifiées avant/après. Les scripts de gameplay restent actifs : pièges, portes, cachettes, dégâts, pouvoirs, endurance et réseau local. Les menus/générateurs de validation graphique anciens sont archivés pour éviter une réintroduction accidentelle.

Nouvelles ressources Rubine, nouvelles livraisons et interfaces récentes conservées. Nouvelle scène de travail `Assets/Refonte/Travail_Refonte.unity` sans personnage ni décor, caméra/lumière techniques uniquement ; remplace le Domaine au démarrage et dans les scènes de build. Vérification Unity en arrière-plan réussie : `.tmp/refonte-archive-check.log`, marqueur `REFONTE_ARCHIVE_CHECK_OK`, sortie 0. Aperçu réel `output/previews/refonte/scene-vide-apres-archive.png`. L’archivage ne valide pas les interactions précédemment rejetées. Voir `docs/soiree-de-mere-grand-archivage-ancienne-generation.md`.

### Correction exigée des interactions — noms et fonctions des GLB

Consignes détaillées et inventaire vérifié enregistrés dans `REPRISE_INTERACTIONS_RUBINE.md`, à lire obligatoirement avant de reprendre. Contrôle : 14 GLB d’environnement, neuf FBX supplémentaires, 18 actions de Rubine. L’écart de squelette 65/32 os et le statut rejeté des aperçus sont explicités.

L’utilisateur rejette les aperçus des interactions : torche collée au corps et tronc de téléportation couché ne correspondent pas à ses consignes. Les noms de fichiers font référence : `tron cachette.glb` pour la cachette, `Tron de teleportation vers un autre tron.glb` debout pour le transport. Séquence demandée : montée, saut dans le creux, scène de glissade distincte, sortie par un autre tronc en un autre endroit de la carte. Exploiter `Freehang Climb.fbx`, `Jumping Up.fbx` et les clips de Rubine livrés ; vérifier les mouvements sur Rubine avant tout nouvel aperçu. Les vidéos `rubine-interactions-blender.mp4` et les quatre extraits précédents sont rejetés et ne constituent pas une référence validée. La torche nécessite une véritable pose de prise et de levée, éloignée du corps.

### Rubine — interactions, 12 novembre 2026

Demande active : torche, portes, cachette et déplacement rapide dans le tronc, avant Pèlerine. L’utilisateur exige de réutiliser seulement les scripts antérieurs, aucun ancien design graphique, et demande des vidéos Blender. Nouvelles sources utilisées : torche `Meshy_AI_Stylized_Torch_1112003801_image-to-3d-texture.glb`, `tron cachette.glb`, `Tron de teleportation vers un autre tron.glb`. Copies intactes et préparations sous `ArtSource/InteractionsRubine`. Aucun modèle de porte ancien repris : simple battant technique neutre.

Scène assemblée par script Unity : `Assets/QualityReview/RubineInteractions/Validation_Rubine_Interactions.unity`, menu 11 — Rubine · interactions. Torche attachée à la main, extinction dans la cachette ; ouverture/fermeture et protection du passage occupé ; entrée/sortie de cachette ; traversée guidée du tronc dans les deux sens. Contrôle isolé réussi sur 320 images moteur : `.tmp/rubine-interactions-grip.log`, `RUBINE_INTERACTIONS_VERIFY_OK`. Les textures originales restent à leur résolution native, sans décimation.

Présentation Blender distincte : `ArtSource/InteractionsRubine/Rubine_Interactions_Presentation.blend`. La glissade utilise provisoirement un fragment accroupi fourni ; ce n’est pas encore un clip de glissade travaillé. Ajustements de contact mains/porte, entrée corporelle de cachette, géométrie exacte du passage et pose de glissade restent à finaliser visuellement. Ne pas déclarer les quatre interactions graphiquement terminées sur la seule base des tests logiques. Détails : `docs/soiree-de-mere-grand-rubine-interactions.md`.

### Mise à jour visages — 12 novembre 2026, poursuite autorisée des étapes 1 à 5

L’utilisateur autorise la poursuite sans validations intermédiaires et demande de recevoir les faces. La méthode retenue est l’échange de têtes fournies. Nouveau montage de référence : `ArtSource/RefontePersonnages/Rubine/Mood/Rubine_Moods_Runtime_Review.blend`. Neutre, clignement fermé, fatigue, peur, douleur, sourire original récupéré et mort aux yeux fermés. Les coupes de bustes et transformations de bind sont préparées ; aucune nouvelle décimation. Le montage initial `Rubine_Mood_Tetes_Variantes_Review.blend` n’avait pas correctement séparé les bustes : utiliser le nouveau montage.

Les sources GLB et images natives sont conservées. Export FBX et 18 cartes copiées octet pour octet sous `Assets/QualityReview/RubineMoods`. Une scène Unity dédiée et un contrôleur d’états sont ajoutés. Priorité mort > douleur > peur > fatigue > sourire > clignement > neutre. Le clip de chute fourni sert à l’essai de mort. Le raccord aux signaux du prototype reste conditionné à la présence du composant de visages sur son personnage ; la carte précédente et son personnage ne sont pas remplacés automatiquement.

Coût identifié : 4 853 811 triangles stockés (dont doublon de la tête fermée pour mort), jusqu’à 1 341 272 triangles visibles avec peur et corps. 18 images uniques, estimation RGBA sans mipmaps : 912 Mio, avant choix de format GPU ; aucune mesure de performances téléphone réalisée. Toute optimisation supplémentaire doit conserver les originaux et faire l’objet d’un accord. État des tests et fichiers : `docs/soiree-de-mere-grand-rubine-humeurs-unity.md`.

Test final réussi dans Unity isolé : 463 images moteur, huit changements d’état, trois fruits ramassés, clip fourni de chute lu jusqu’à sa fin puis reprise. Capture finale examinée : `unity-441-Dead.png`. Scène livrée : `Assets/QualityReview/RubineMoods/Validation_Rubine_Humeurs.unity`. Sources GLB, préparation Blender et scène assemblée par code restent distinctes. L’utilisateur envisage de terminer le jeu avant l’allègement Android : possibilité expliquée, avec proposition d’un contrôle Android précoce sans altération des sources. Aucun allègement supplémentaire autorisé par cette question.

Ajouter ici les idées au fil des échanges en précisant si elles sont proposées,
validées, réalisées ou à revoir. Tenir compte de la dernière décision de l’utilisateur.

## 11 novembre 2026 — priorité interface et mouvements

Demandes utilisateur enregistrées, réalisation en plusieurs validations.
- Étape actuelle : proposer des maquettes paysage de l’accueil, du salon, de la partie et du conseil. Images de conception uniquement, avant modification de Unity.
- Interface mobile lisible : zones tactiles espacées, hiérarchie claire, inventaire de boosts représentés par des fruits sur le côté de l’écran, jamais au-dessus des personnages.
- À réaliser ensuite : véritables clips de combo animés dans Blender. Quatrième frappe avec anticipation, saut puissant, jambes largement écartées façon cartoon, frappe descendante et réception précise.
- Le Loup bot doit fuir Pèlerine dès qu’elle approche après la transformation de Rubine.
- Corriger l’arrêt de la course après ramassage d’un boost : locomotion continue, aucune pose figée pendant le déplacement.
- Intégrer ensuite les vidéos de finition et les annonces de techniques, avec validation de chaque étape.
- La refonte complète du décor vient après ces étapes.

Direction proposée pour les maquettes : conte nocturne chibi, panneaux prune sombre, accents or et vert sauge, commandes tactiles sobres. Accueil avec personnage central, salon préservant les identités, HUD dégagé et conseil avec candidats lisibles. À valider visuellement.

## Direction visuelle validée — interfaces et future carte

L’utilisateur valide la planche `docs/design/soiree-de-mere-grand/interfaces-reference-validee.png` et demande de construire le jeu dans cette direction. Référence pour la future refonte de la carte et des interfaces : conte nocturne chibi 3D, végétation et chemins lisibles, éclairage chaleureux, UI prune/or/sauge, commandes tactiles espacées, boosts fruits sur le côté.
La planche est une maquette générée, pas un aperçu Unity ni une modification des modèles fournis. Préserver les modèles/textures sources lors de son adaptation. La carte sera reconstruite progressivement après les étapes personnages, actions et interface convenues.
Étape suivante demandée : maquettes de l’attaque Loup → Rubine, de la métamorphose Rubine → Pèlerine et du grand saut/frappe de marteau de Pèlerine sur le Loup. Ces scènes restent à valider avant réalisation.

Maquette complémentaire demandée — transformation du personnage joueur Loup en Loup Alpha. Fichier `docs/design/soiree-de-mere-grand/gameplay-transformation-loup-alpha-proposition.png`. Statut : proposition à valider. Illustre une séquence rapprochée de transformation ; pour le déplacement normal conserver la caméra inclinée avec une vue plus large. Les boutons et durées chiffrées de la maquette sont illustratifs et ne changent pas les règles validées.

Planche des actions générée : `docs/design/soiree-de-mere-grand/gameplay-rubine-pelerine-proposition.png`. Attaque du Loup, métamorphose de Pèlerine, saut jambes écartées et impact cartoon. Statut : proposition visuelle à valider. Les cœurs/durées/boutons dessinés sont illustratifs ; conserver les règles convenues, notamment l’invulnérabilité de Pèlerine avec des cœurs acier dans la réalisation. Les gros plans d’action n’imposent pas le cadrage de locomotion normal.

## Conservation des maquettes de gameplay demandée par l’utilisateur

Les deux planches de gameplay sont conservées avec la référence d’interface :
- `docs/design/soiree-de-mere-grand/gameplay-rubine-pelerine-proposition.png`
- `docs/design/soiree-de-mere-grand/gameplay-transformation-loup-alpha-proposition.png`

L’utilisateur demande explicitement leur conservation. Elles servent de références de discussion pour les animations, effets et interfaces. Cette conservation ne signifie pas que les clips Blender, les scènes Unity ou les environnements correspondants sont déjà réalisés. Garder les sources personnages validées et adapter la mise en scène à leurs proportions.

## Plan de suivi convenu — personnages avant carte

Plan détaillé enregistré dans `docs/soiree-de-mere-grand-plan-personnages.md` à la demande de l’utilisateur. Ce document devient le suivi de cette refonte : Rubine, Pèlerine, Loup/Alpha, boucle complète avec interface et finitions, puis reconstruction de la carte. Conserver les anciens scripts utiles et les sources, travailler les clips dans Blender, présenter chaque étape et attendre sa validation explicite. Prochaine action : état de Rubine et de son squelette, puis course après validation.

## Nouvelles références personnages destinées à Meshy

Trois images générées à la demande de l’utilisateur dans `docs/design/soiree-de-mere-grand/personnages-meshy` : Rubine, Pèlerine et Loup normal. Sources et variantes existantes conservées. Étape suivante : validation des images, puis génération Meshy de Rubine et inspection du GLB texturé avant préparation de son squelette. Ces images ne sont pas des modèles 3D ni des animations.

## Préparation de l’accueil pendant la génération Meshy

L’utilisateur prépare les modèles et leur rigging pendant la préparation de l’interface. Un fond d’accueil illustré sans texte ni boutons est conservé dans `docs/design/soiree-de-mere-grand/accueil-fond-illustre-v1.png`, pour l’assemblage ultérieur de vrais contrôles Unity. Ce fond n’est pas une nouvelle carte jouable. L’interface Unity reste à assembler et à montrer pour validation.

Correction prioritaire du Loup Alpha : la V1 est trop enfantine. V2 proposée et conservée dans `docs/design/soiree-de-mere-grand/personnages-meshy/loup-alpha-reference-v2-menacant.png`. Le jeu doit aussi parler aux adultes, et l’Alpha doit inspirer la peur par sa silhouette et son expression. Validation de la V2 en attente.

## Direction Alpha actualisée

L’utilisateur demande un Alpha noir aux yeux rouge lumineux. Référence V3 conservée dans `docs/design/soiree-de-mere-grand/personnages-meshy/loup-alpha-reference-v3-noir-yeux-rouges.png`. Préserver la silhouette menaçante de la V2, avec cette nouvelle palette. Image de référence uniquement ; modèle et émission lumineuse Unity non réalisés à ce stade.

## Alpha V3 — référence validée

Validation explicite de l’utilisateur : Alpha noir, yeux rouge lumineux, silhouette menaçante. Utiliser `docs/design/soiree-de-mere-grand/personnages-meshy/loup-alpha-reference-v3-noir-yeux-rouges.png` pour le prochain modèle Alpha Meshy. Ne pas confondre cette validation graphique avec la validation du futur modèle ou de ses animations.

## Accueil Unity — première réalisation à valider

Scène `unity/SoireeDeMereGrand/Assets/QualityReview/Interface/Accueil_MereGrand.unity`, accessible par Mère-grand → Validation graphique → 6 — Accueil mobile. Vrais contrôles UI Toolkit, polices du projet, boutons prune/or/sauge à dégradés, zone sûre et signature. Fond illustré statique, sans modification de la carte ni des personnages sources. Capture réelle Unity : `output/previews/interface/accueil-unity.png`.

Créer/Rejoindre/Jouer ouvrent les formulaires du service de salons locaux existant dans DomainePrototype. La présence du backend Mordeviel ne constitue pas une liaison en ligne du mini-jeu 3D : ce raccordement reste à réaliser. Autres rubriques : panneaux de présentation, sans fausses données. Détails et fichiers dans `docs/soiree-de-mere-grand-interface-accueil.md`.

Vérification isolée : compilation et capture réussies, huit destinations de panneaux vérifiées. Journal `.tmp/mere-grand-home-verified.log`, marqueur MEREGRAND_HOME_CAPTURE_OK. L’éditeur conserve son exception d’indexation UnityEditor.Search préexistante, distincte du fonctionnement de l’interface. Prochaine étape après validation explicite de l’accueil : présentation du salon dans la même direction artistique.

## Accueil Unity validé

L’utilisateur valide l’accueil rendu dans Unity (« oui ça marche »). Étape suivante autorisée : écran de salon dans le même thème prune/or/sauge, réutilisant les services locaux existants, avec participants, états prêts, invitations et commandes du MDJ. La validation de l’accueil ne valide pas encore le futur rendu du salon.

## Salon Unity — réalisation en attente de validation

Nouvel écran relié directement à l’accueil, sans charger le décor du prototype. Réutilise LocalLobbyServer et LocalLobbyClient pour créer/rejoindre, confirmer Prêt, régler la composition et effectuer le placement existant. Les illustrations Rubine sont temporaires en attendant les modèles préparés par l’utilisateur. Code et adresse copiables, confirmation de départ/fermeture, aucune identité de Loup dévoilée dans la grille.

Capture réelle Unity `output/previews/interface/salon-unity.png`. Vérification avec quatre clients locaux et trois états prêts : MEREGRAND_LOBBY_FOUR_CLIENTS_READY_OK dans `.tmp/mere-grand-lobby-final.log`. Pas un test entre téléphones ni une synchronisation 3D en ligne.

Ouvrir par Mère-grand → Validation graphique → 7 — Salon mobile, puis Play. Fichiers et limites détaillés dans `docs/soiree-de-mere-grand-interface-salon.md`. Attendre la validation explicite du salon avant la prochaine partie de l’interface.

## Salon validé — 11 novembre 2026

L’utilisateur valide explicitement le rendu du salon Unity (« oui »). La direction des boutons, de la grille des participants et de la liste latérale est retenue. Cette validation visuelle ne constitue pas un test multijoueur sur téléphones ni une validation de la connexion Internet ou du gameplay 3D synchronisé.

Prochaine étape d’interface proposée : HUD en partie, avec vies, inventaire de boosts fruits sur le côté, joystick et commandes tactiles espacées, adaptées à Rubine/Pèlerine/Loup/Alpha. Préserver les scripts utiles et les règles convenues, montrer l’aperçu Unity avant de passer à la suite. Les modèles et animations restent un chantier distinct en attente des ressources préparées par l’utilisateur.

## Réception des modèles fournis — Rubine examinée en premier

Livraison dans `C:/Users/hp/Downloads/new perso`. Quatre GLB et quatre archives FBX : Rubine, Pèlerine, Loup gris, Alpha noir. Les nouveaux GLB sont tous en 4K ; l’ancienne Rubine 8K reste conservée. Le sous-dossier forets_callioux_lanterne contient actuellement des références JPG, pas encore des modèles 3D.

Rubine préparée dans `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine` : GLB original, extraction FBX/textures et fichier Blender à deux scènes. Aucun personnage remplacé dans Unity. Rubine possède 13 220 triangles, un rig de 32 os et 18 actions, dont marche, courses, ramassage, portes, morsure, chute. Tous les sommets du FBX ont des poids ; la qualité de leurs déformations reste à examiner en mouvement. Empreintes des textures GLB vérifiées sans réencodage.

Aperçus réels Blender dans `output/previews/personnages-refonte/rubine`. Détails et fichiers dans `docs/soiree-de-mere-grand-rubine-nouveaux-modeles.md`. Attendre la validation explicite de l’apparence de Rubine, puis régler marche/course avant de passer à Pèlerine. Les actions importées sont fournies par l’utilisateur et ne doivent pas être présentées comme des animations créées par Codex.

## Apparence de Rubine validée

L’utilisateur valide explicitement le rendu de la nouvelle Rubine. Étape active : examen et préparation des clips de marche/course fournis, avec aperçu Blender de leurs mouvements avant intégration. Préserver les clips sources, les textures et la géométrie. Pas encore de validation de la locomotion ni d’autorisation de passer au personnage suivant.

## Rubine — marche/course proposées pour validation

Comparaison native Blender préparée après validation de son apparence. Les actions fournies Walking et Running ont des positions de pieds/bassin continues aux extrémités des boucles. Les variantes run_fast_8 et run_fast_9 contiennent des déplacements intégrés ; elles ne sont pas répétées brutes dans ce premier aperçu. Aucune clé source ni texture n’a été réécrite.

Scène `Rubine_Marche_Course_Comparaison` dans `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Rubine_Marche_Course_Review.blend`. Deux copies de présentation et bandes NLA répétées, sol neutre. L’orientation du montage a été corrigée sans toucher aux sources.

Vidéo de présentation `output/previews/personnages-refonte/rubine/marche-course.mp4`, 64 images à 30 i/s rendues par Blender. Marqueur RUBINE_LOCOMOTION_PREVIEW_OK dans `.tmp/rubine-locomotion-final.log`. Détails/fichiers dans `docs/soiree-de-mere-grand-rubine-locomotion.md`. Attendre la validation explicite des mouvements avant raccordement au contrôleur Unity. Aucune nouvelle animation de marche/course créée : les clips fournis bouclent déjà correctement.

## Rubine — marche et course validées

L’utilisateur valide Walking et Running. Il demande d’exploiter les animations diversifiées fournies pour le ralentissement au relâchement de l’analogue, les changements de direction et les interactions. Bibliothèque supplémentaire dans `C:/Users/hp/Downloads/new perso/Anim_blend` ; fichiers FBX à examiner/adaper aux squelettes, malgré le nom du dossier. Étape active : locomotion de Rubine et transitions, sans passer aux autres personnages ni à la refonte de carte.

Les éléments 3D de forêt sont maintenant livrés dans `forets_callioux_lanterne/3D`, dont les deux troncs nommés pour cachette et déplacement rapide. Le tronc de déplacement doit permettre à Rubine de glisser jusqu’à l’autre côté lorsqu’elle y saute. Préserver ces sources et réserver leur intégration à l’étape de la carte.

## Contrôle Unity de Rubine — transitions proposées

La marche et la course sont validées. Scène indépendante `Assets/QualityReview/RubineLocomotion/Validation_Rubine_Locomotion.unity`, ouverte par Mère-grand → Validation graphique → 8 — Rubine · locomotion. Analogue partiel/marche, analogue complet/course, ralentissement au relâchement puis fondu au repos, demi-tour avec Running To Turn adapté depuis le squelette de 65 os vers Rubine (32 os). Les entrées restent actives pendant les transitions. Ancien prototype et carte inchangés.

Vérification en mode Play : marche, course, inversion, arrêt et reprise. Marqueur RUBINE_LOCOMOTION_CONTROL_OK braking=True resume=True turn=True dans `.tmp/rubine-locomotion-unity-final.log`. Vidéo réelle `output/previews/personnages-refonte/rubine/controle-unity.mp4`. Attendre la validation visuelle des transitions ; ce contrôle ne valide pas encore les contacts de pieds en toute situation, les boosts, la torche ou les interactions de carte.

Bibliothèque Anim_blend examinée : neuf FBX avec rig Mixamo 65 os, copiés sans conversion dans ArtSource/RefontePersonnages/AnimationsFournies. Seul Running To Turn utilisé à ce stade ; autres usages consignés pour plus tard. Dix GLB d’environnement reçus, dont cachette et tronc de glissade, conservés pour l’étape de carte. Fichiers et limites dans `docs/soiree-de-mere-grand-rubine-controle-unity.md`.

## Correction de l’aperçu Unity de Rubine après retour utilisateur

L’utilisateur rejette le premier aperçu : le personnage semblait figé. Le précédent contrôle mesurait correctement le déplacement mais ne contrôlait pas la peau animée. Diagnostic : les cuisses/bras variaient bien, mais les 210 rendus étaient générés pendant une seule image Unity (`Time.frameCount=20`), ce qui laissait le rendu du maillage animé en cache. Ce premier aperçu n’est pas une validation des mouvements.

Correction dans `Assets/Editor/RubineLocomotionReview.cs` : capture distribuée sur des images moteur distinctes, contrôle des rotations locales de cuisse/bras, déformation des sommets via BakeMesh et continuité de l’avancement réel des images Unity. Vue de contrôle trois-quarts avant distincte de la caméra qui pilote les entrées. Sol quadrillé généré uniquement pour lire les déplacements et appuis.

Contrôle final : RUBINE_SKELETON_AND_SKIN_OK, cuisse ~53,8°, bras ~85,5°, déformation maximale locale du maillage ~0,84 m, 209 intervalles d’images moteur. Rendus de plusieurs poses examinés ; alternance des jambes et mouvements des bras visibles. Nouvelle vidéo `output/previews/personnages-refonte/rubine/controle-membres-corrige.mp4`. L’ancien chemin controle-unity.mp4 est également remplacé par cette séquence corrigée pour éviter de réutiliser l’aperçu erroné. Les FBX et les clips fournis restent inchangés. Attendre la validation de cette nouvelle présentation.

## Contrôle corrigé de Rubine validé — 12 novembre 2026

L’utilisateur valide explicitement la nouvelle séquence `controle-membres-corrige.mp4` (« voilà je valide »). Validation de la marche/course contrôlées, du ralentissement et du demi-tour montrés dans cet aperçu, après correction de la capture du maillage animé. Ne pas réutiliser le premier aperçu rejeté.

Prochaine étape proposée sur Rubine : ramassage et utilisation des boosts sans interrompre son contrôle ni figer sa locomotion. Exploiter les animations fournies, adapter le mélange si nécessaire, présenter le résultat dans une scène isolée et attendre sa validation avant la suite. Les autres interactions, personnages et la carte restent des étapes distinctes.

## Rubine — ramassage en course proposé à la validation

Scène `Assets/QualityReview/RubineLocomotion/Validation_Rubine_Ramassage.unity`, menu Mère-grand → Validation graphique → 9 — Rubine · ramassage en course. Le segment de saisie de Female_Crouch_Pick_Throw_Forward (environ 0,4 à 1,6 s) est mélangé au buste/tête/bras droit ; les jambes et le contrôle du déplacement restent actifs. Aucun fichier d’animation source réécrit.

Trois fruits de contrôle créés par code rejoignent la main puis incrémentent une seule fois le compteur latéral. Icône/nombre sur le côté, pas au-dessus de la tête. La détection automatique de proximité et le rendu du geste sont proposés à la validation. Les vrais effets de boosts et leur synchronisation réseau restent distincts.

Vérification : RUBINE_PICKUP_CONTROL_OK count=3 started=3 minimumSpeed=2,333333 legMotion=38,31006 ; vraie séquence de 209 intervalles moteur, squelette et maillage animés. Plusieurs poses et progression du compteur examinées. Vidéo `output/previews/personnages-refonte/rubine/ramassage-en-course.mp4`. Détails/fichiers dans `docs/soiree-de-mere-grand-rubine-ramassage.md`. Attendre validation explicite avant la prochaine interaction.

## Ramassage automatique validé — 12 novembre 2026

L’utilisateur retient le ramassage automatique à proximité, devant Rubine, en marchant ou en courant (« on fait cela ainsi d’abord »). La scène de ramassage présentée est validée comme base de ce comportement.

Nouvelle demande à examiner : remplacer le sourire permanent par des expressions adaptées — peur, fatigue et mort (yeux fermés ou blancs, griffures). Préserver le réalisme et l’identité de la tête. Première étape : audit des contrôles faciaux puis proposition de méthode avant les réalisations visuelles successives.

## Rubine — constat facial et méthode proposée

L’examen Blender confirme : aucun shape key ni rig facial dédié aux yeux/paupières/mâchoire sur le modèle actuel. Les os Head/Neck/headfront ne fournissent pas les expressions demandées. Proposition dans `docs/soiree-de-mere-grand-rubine-expressions.md` : préparer une copie avec visage neutre et clignement, puis peur, fatigue, mort (yeux fermés ou blancs), griffures en couche séparée. Préserver l’identité et les textures originales ; une préparation locale des lèvres et paupières peut être nécessaire. Validation de chaque rendu avant le raccordement aux événements Unity. Rien de facial n’est encore sculpté ou intégré.

## Expressions étendues à Pèlerine et au Loup

L’utilisateur demande également les expressions pour Pèlerine et le Loup, avec adaptation de la forme Alpha. Ajouter ce travail à leurs étapes de personnage, après examen de leurs contrôles faciaux réels. Intentions proposées : détermination/effort pour Pèlerine ; prédation, attaque, peur face à Pèlerine et défaite pour le Loup ; agressivité/hurlement pour l’Alpha noir aux yeux rouges. Les expressions exactes et les rendus restent à valider séparément. Conserver l’ordre de travail et commencer par la tête neutre/clignement de Rubine.

## Première étude du visage de Rubine — 12 novembre 2026

Copie Blender `Rubine_Visage_Neutre_Clignement.blend` préparée avec surfaces distinctes de fermeture de bouche et paupières animées. Sources GLB/FBX et images natives préservées. Étude non validée : raccords de matière et contours circulaires des paupières encore visibles en gros plan. La compression directe de la bouche, qui déformait le menton, a été écartée. Aucun raccordement Unity ; aucune expression des autres personnages commencée. Voir `docs/soiree-de-mere-grand-rubine-expressions.md`. Présenter l’aperçu réel avant la suite.

Bouche de Rubine : cache bombé refusé par l’utilisateur. Essai direct sur les lèvres dans Rubine_Bouche_Neutre_Directe.blend ; lissage encore défectueux, pas validé ni intégré. Éviter de multiplier les rendus automatiques sans gain visuel.

## Expressions GLB fournies — audit et aperçu, 12 novembre 2026

Cinq bustes statiques Meshy (neutre, clignement, fatigue, peur, douleur) trouvés dans Downloads/new perso/perso/GLB/mood. Copie intacte, contrôle des octets des textures, import Blender et aperçu réel terminés. 7 812 008 triangles, géométries différentes, aucun rig ni morph target : pas de conversion directe en blendshapes et pas d’intégration mobile telle quelle. Blocage signalé immédiatement à l’utilisateur. Aucune réduction autorisée ni appliquée. Scène Rubine_Mood_Sources_Review.blend sous ArtSource/RefontePersonnages/Rubine/Mood ; aperçu output/previews/personnages-refonte/rubine/mood/expressions-fournies.png. Statut : sources contrôlées, intégration Unity non réalisée, neutre/raccord à valider avant suite. Détails docs/soiree-de-mere-grand-rubine-moods-fournis.md.

## Raccord de la tête neutre fourni — 12 novembre 2026

Autorisation explicite obtenue pour alléger une copie de la tête neutre. Copie assemblée dans Rubine_Neutre_Raccord_Review.blend : nouvelle tête 95 865 triangles, corps original copié sans ancienne tête 7 664 triangles ; textures natives et matériaux préservés, sources intactes. Premier essai à 20k défectueux (fissures/coupe de capuche haute) signalé immédiatement et rejeté. Coutures UV protégées, normales originales transférées, raccord au col corrigé. Aperçus réels sous output/previews/personnages-refonte/rubine/mood/neutre-raccord-*.png. Quelques facettes restent visibles en très gros plan. Statut : neutre raccordé en Blender, validation d’apparence attendue, aucun changement Unity ni autre expression réalisée. La réduction n’est pas une retopologie faciale. Détails et fichiers : docs/soiree-de-mere-grand-rubine-raccord-neutre.md.

## Neutre et clignement validés — 12 novembre 2026

Validation du raccord neutre obtenue (« ok bien »), puis validation de l’aperçu du clignement par l’utilisateur. Les cinq GLB indépendants ne sont toujours pas des morph targets compatibles. Le prototype validé est `Rubine_Clignement_Tetes_Fournies_Review.blend` : tête blink complète fournie pendant la fermeture, puis retour à la tête neutre au repos. Il s’agit donc d’un échange de têtes, pas d’un rig facial unique. Textures et matériaux PBR natifs conservés ; aucune réduction supplémentaire du blink (812 861 triangles), sources intactes. Les variations de forme/bouche/capuche restent une limite connue ; ce n’est pas encore un budget mobile final. Aucun changement Unity et aucune autre émotion commencée. Fichiers et limites : docs/soiree-de-mere-grand-rubine-clignement-fourni.md. Étape suivante : préparer la prochaine expression après définition et validation de sa méthode.

## Transport par deux troncs — 13 novembre 2026

Nouvelle direction de l'utilisateur : Rubine grimpe sur le premier tronc debout, se tient droite un instant au sommet, saute dans le creux, puis la vidéo de transition qu'il créera joue quelques secondes ; Rubine saute ensuite hors d'un second tronc. La scène d'essai Unity contient les deux troncs issus de la ressource fournie, les étapes et un champ `TransportVideo` encore vide. Le contrôle en arrière-plan a vérifié la montée, la pause, l'entrée et la sortie simulée, avec captures. Statut : chorégraphie proposée à validation ; lecture de la vraie vidéo et son raccord restent à vérifier quand l'utilisateur l'aura fournie. Ne pas réintroduire la glissade animée Unity ni le retour au pied du premier tronc.

## Clips jour/nuit et cape remontée — 13 novembre 2026

L'utilisateur fournit `teleportation_journey.mp4` pour la journée et `teleportation_night.mp4` pour la nuit. Les deux sont copiés sans réencodage dans `Assets/Refonte/Transport/`, choisis par `NewRubineActions.SetNight(bool)` et testables dans l'essai par N. Les images ont été capturées dans Unity en plein écran, et la fin naturelle du clip de jour déclenche la sortie. Le cycle de la carte refondue n'est pas encore raccordé ; l'essai permet de choisir le mode. À réception de la validation visuelle, ce point de raccord sera utilisé par le gameplay jour/nuit.

L'utilisateur valide la première cape et demande que tout son pan dorsal se soulève jusqu'à la jonction sous le cou. Copie dérivée `Rubine_Cape_Cou_Animee.blend` et FBX créés, forme plus étendue, poids de course/sauts amplifiés. Captures Blender et vidéo AVI rendue dans Blender, puis captures Unity de sprint/arrêt contrôlées. Ancien dérivé préservé. Statut : nouvelle cape à valider visuellement avant une étape distincte.

## Travail, nage et franchissement demandés — 13 novembre 2026

L'utilisateur passe à l'animation `dig` pour placer les pièges et réparer, puis demande port/traction d'objet, nage dans la mare, saut en longueur et collision/chute ; il fournira ensuite des modèles de cadavres de Rubine. Les anciens scripts de réparation/jauge, pièges, frigo, déplacement de meubles, endurance, vie/mort et nuit sont conservés comme logique, sans réimporter leurs graphismes. Priorité de cette partie : réparation et pose de piège raccordées au nouveau Rubine avec `dig`, jauge 3 s, piège 2 s, repères techniques neutres. Vérifications Unity réussies, vidéo du geste réellement rendue dans Blender et build jouable actualisé ; aperçus et limites dans `docs/soiree-de-mere-grand-rubine-travail-dig.md`. Statut : résultat à présenter pour validation avant la partie suivante, conformément à `AGENTS.md`.

Clips réellement retrouvés pour la suite : `swim` dans le FBX animé nouveau ; `Carry_Heavy_Object_Walk_inplace`, `Push Start`, `Knock_Down_1`, `Strangled_and_Fall_Forward` dans les sources sauvegardées. Leur présence ne vaut pas retargeting validé. La poussée existe ; une traction propre et le saut en longueur restent à préparer après contrôle visuel. Aucun modèle de cadavre n'est encore intégré.

## Cape couvrante pendant les mouvements — 13 novembre 2026

Correction demandée avant la nage et le port/traction : la cape laissait voir une grande ouverture dans le dos pendant les animations, sauf à l'arrêt. Cause trouvée : les poids du haut de la cape suivaient surtout les bras. Copie dérivée `Rubine_Cape_Fermee.blend` et FBX intégrés à l'essai Unity : poids sur le torse et jonction sous la capuche prolongée. Captures Unity et vidéos Blender de `dig` et de la course vérifiées ; statut : en attente de validation visuelle de l'utilisateur. Voir `docs/soiree-de-mere-grand-rubine-cape-dorsale.md`.

## Nage et franchissement des cadavres — 13 novembre 2026

La cape appréciée a été sauvegardée avant l'essai de correction au repos dans `archives/soiree-de-mere-grand/2026-11-13-cape-validee-avant-repos/`. Le renfort essayé créait des croisements ; il a été écarté. L'utilisateur a ensuite demandé de poursuivre avec la nage et le saut au-dessus des corps du dossier `C:/Users/hp/Downloads/new perso/die`.

Le clip `swim` du nouveau FBX anime Rubine dans une mare technique de l'essai Unity, avec contrôle à l'analogue, entrée/sortie automatiques et torche éteinte dans l'eau. Les deux GLB couchés `Rubine en décomposition` et `OS de Rubine` sont conservés comme sources puis exportés en FBX avec images 4K originales extraites sans réencodage. Le clip fourni `JumpingUp` entraîne un franchissement dont la hauteur suit celle du corps ; touche Espace et bouton Franchir. Deux franchissements, la nage et les régressions de réparation, pièges, locomotion, cape, torche et transport passent. Vidéo Blender de nage, vidéo Unity du franchissement et build Windows actualisés. Statut : à valider visuellement avant la prochaine partie. Voir `docs/soiree-de-mere-grand-rubine-nage-franchissement.md`.

## Cadavres interactifs et pièces — 13 novembre 2026

Correction de l'essai : le bouton Franchir recouvrait Réparer et l'appui trop tôt était refusé. Le bouton est déplacé et la demande de saut gardée brièvement en mémoire. `JumpingUp` est suivi de la roulade `dive`, puis la course redevient possible. La collision avec un cadavre déclenche la partie chute de `defeat_03` et une relevée uniquement à la course ; en marche, Rubine est seulement bloquée. Les poses rendues ont conduit à remplacer un mauvais recalage vertical par un alignement sur la limite du maillage visible. Vérification en jeu des trois parcours réussie ; captures Unity sous `output/previews/personnages-refonte/rubine/cadavres-corriges/`.

À proximité du corps, `Examiner [F]` lance `dig` puis montre le nom et l'image originale. L'examen donne une fois 25 % des pièces de bronze que la Rubine morte avait récoltées, arrondies à l'entier inférieur ; le solde est affiché. Les montants 40 et 24 de la scène d'essai sont fictifs et servent au test. Le raccord au vrai portefeuille d'un joueur mort reste à faire avec le système de partie. La méthode `RecordDeath` reçoit déjà le nom, le solde et le portrait au moment de la création du cadavre. Vérification Unity : gains 10 puis 6, aucun second gain, solde final 16. Statut : essai jouable, validation visuelle de l'utilisateur attendue.

## Émotes, cape au repos et artefacts — 13 novembre 2026

La roue d'émotes de Rubine utilise `Boom_Dance` fourni et `swagger` du nouveau FBX ; le bouton `[M]` la rend accessible dans l'essai jouable. Les émotions de dialogue restent prévues en portraits 2D (portrait selon peur, joie, fatigue, etc.), avec Rubine 3D neutre en déplacement. Ce système de portraits n'est pas encore branché.

La cape validée en mouvement est préservée. Pour le repos, une copie dérivée conserve le corps original complet et réattribue les poids du vêtement dorsal au torse. Le rendu Unity de dos, de profil, en course et pendant `dig` a été contrôlé ; le repos n'a plus les trous triangulaires de l'essai précédent. Source GLB, UV et texture 8K restent intacts. L'utilisateur a autorisé cette correction au repos.

Les cinq GLB du dossier `boost` sont conservés ; FBX de préparation et textures natives non réencodées sont intégrés séparément. Canne dorée : transformation temporaire Rubine → Pèlerine. Capuche bleue : invisibilité temporaire. Pierre rouge : Alpha 20 s. Cœur rouge puis violet : Alpha 15 s et vitesse ×2. Bras maudit : un seul Alpha jusqu'à la fin de la nuit ; les autres loups restent ordinaires. Ramassage, rotation, halos, boutons de Rubine et règles de partie sont codés. Les règles isolées et le ramassage dans Unity passent. Le modèle animé fourni de Pèlerine a un avatar Humanoid valide ; le test en mode jeu confirme que la canne active sa forme visible et masque Rubine. La capuche masque Rubine et expose une condition de non-détection pour les futurs loups. Le Loup jouable et la synchronisation de partie ne sont pas encore raccordés à ces règles.

### Correction après retour visuel de l’utilisateur — 13 novembre 2026

La capture utilisateur a montré le buste comprimé. Le clip d’attente transféré depuis un autre personnage déformait le haut du corps ; la variante de poids du dos ouvrait encore le vêtement. Ces essais sont écartés de la scène active. La scène utilise maintenant `Rubine_Cape_Repos_Originale.fbx`, issu du GLB fourni sans retouche du corps, et `Rubine_Repos_Neutre.fbx`, pose issue du propre squelette de Rubine. Le pan séparé couvre le dos au repos et reste animé en mouvement. Les captures Unity de face et de dos sous `output/previews/personnages-refonte/rubine/cape-repos-dos-corrige/` montrent le buste normal et le dos fermé.

Les cinq artefacts ont été rapprochés dans le champ devant Rubine. Leurs anneaux sont des maillages animés qui tournent et pulsent ; la version `LineRenderer` faisait planter le rendu Unity. Les identifiants Unity des ressources de boost ont été synchronisés avec la scène construite. Les boutons Réparer et Piège affichent une raison visible lorsqu’une action est refusée. Vérifications en mode jeu : anneaux animés, un piège posé et une réparation terminée.

### Boosts de ramassage légers et Particle System — 13 novembre 2026

L'utilisateur autorise la baisse de qualité des objets de boost destinés au ramassage et demande de confier les animations d'aura au Particle System natif de Unity. Cinq FBX dérivés sous `Assets/Refonte/Boost/LOD/` totalisent 149 996 triangles contre 9 344 639 dans les sources. Les GLB, les premiers FBX et les images restent intacts. Les anneaux par maillage animé et le script d'effet précédent sont remplacés dans la scène par des Particle Systems (couronnes, poussière, éclairs) et une Animation Unity native pour la rotation et le flottement des objets. Le script de pickup garde uniquement le gameplay. Le module intégré `com.unity.modules.particlesystem` a dû être activé : Unity supprimait auparavant les composants au chargement. Test en jeu : particules émises et rotation effective ; validation visuelle utilisateur encore attendue. La réduction des textures à 1024 a été rejetée par le contrôle automatique et annulée.

### Invisibilité de Rubine — précision du 13 novembre 2026

Après ramassage de la cape d'invisibilité, Rubine reste légèrement translucide uniquement pour les joueurs de Rubine pendant la nuit. Seul le contour de la silhouette a un effet bleu néon animé ; l'intérieur du personnage ne reçoit pas de halo bleu. Les joueurs loups ne voient ni Rubine ni son contour. La visibilité dépend de l'observateur et du moment de la partie, pas d'une opacité unique partagée. Statut : règle visuelle consignée ; implémentation et vérification Unity à faire.


### Nouvelle Rubine et cape séparée — contrôle initial du 13 novembre 2026

Trois archives Tripo reçues et conservées sans changement dans ArtSource/RefontePersonnages/RubineSansCape20261113. Rubine sans cape : 65 os avec doigts, 18 756 faces, aucune animation. Pèlerine : 65 os Mixamo, 18 605 faces. Cape séparée : statique, sans squelette, 1 883 306 faces. Les textures natives 4K et 2K sont préservées. Le montage Blender texturé montre un dos couvert, mais des cheveux traversent légèrement la capuche. Ancienne scène jouable intacte. Statut : aperçu initial à valider avant attache de cape et remplacement Unity. Voir docs/rubine-sans-cape-tripo-13nov.md.


Correction demandée après comparaison aux images de référence : la première cape était trop basse et trop longue. Copie Blender/FBX dérivée remontée de 0,045 m et ourlet raccourci sans supprimer de géométrie ni modifier les textures. Aperçus de face et de dos sous output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov/cape-ajustee-*.png. Ancienne scène Unity intacte ; rigging de la cape non commencé en attente de validation visuelle de cette forme. Voir docs/rubine-sans-cape-tripo-13nov.md.


Deuxième correction demandée : capuche plus petite et relevée. Copie Rubine_Cape_Capuche_Ajustee.blend/.fbx, ouverture comprise, rendus capuche-reduite-face.png et capuche-reduite-dos.png inspectés dans Blender. Source et ancienne variante gardées. Statut : forme à valider, squelette de la cape encore absent ; aucune scène Unity modifiée.


Troisième correction de l'assemblage Rubine/cape : le nœud et le col ont été remontés sur une nouvelle copie dérivée, Rubine_Cape_Noeud_Sous_Cou.blend/.fbx. Le sommet de la capuche et l'ourlet restent en place. Rendus Blender noeud-sous-cou-face.png et noeud-sous-cou-dos.png inspectés. Sources et scène Unity conservées ; attente de validation de la forme avant rigging.


Après validation utilisateur du placement, cape liée sur copie au rig de Rubine : capuche pondérée sur Head, col sur UpperChest, trois nouveaux os Cape_Back_Upper/Middle/Hem pour le pan. Rubine_Cape_Riggee.blend/.fbx préservent les 941 647 sommets, UV et textures sources. FBX réimporté et contrôlé, vidéos Blender face/dos de 30 images sous output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov/. Statut : squelette prêt en Blender, animation de contrôle visuel à valider ; intégration Unity et clips du jeu encore à vérifier. Voir docs/rubine-sans-cape-tripo-13nov.md.


Décision utilisateur : au lieu de déformer davantage la cape, supprimer sur une copie les cheveux arrière qui la traversent. Variante Rubine_Cape_Riggee_Cheveux_Arriere_Retires.blend/.fbx : 2 466 faces cachées retirées du corps capé, cape et textures inchangées, modèle source sans cape avec chevelure intacte. Rendus Blender face/profil/dos/dos tête tournée et vues trois quarts vérifiés. FBX réimporté avec rig et pondérations intacts. Statut : apparence à valider avant intégration Unity ; la scène jouable n'est pas modifiée. Voir docs/rubine-sans-cape-tripo-13nov.md.


Après correction utilisateur, les bras doivent sortir sous la cape sans la traverser, y compris quand Rubine lève la torche. Shape keys latérales rejetées après rendu car elles tordaient le vêtement. Nouvelle copie Rubine_Cape_Pans_Derriere_Bras.blend/.fbx : pans latéraux repositionnés derrière les bras, capuche/col/noeud/dos conservés. Poses Blender face/dos/trois quarts au repos, bras gauche et droit levés vérifiées ; FBX réimporté avec rig et textures. Statut : aperçu de placement à valider ; vérification des clips de jeu et de la torche réelle encore nécessaire avant intégration Unity. Voir docs/rubine-sans-cape-tripo-13nov.md.


13 novembre 2026 — Rubine Tripo / cape : copie de travail de la cape réduite de 1 883 306 à 250 000 faces (script tools/unity/optimize_rubine_cape_for_unity.py), FBX source et textures natifs conservés. Variante 469 168 faces avec groupe de protection écartée après contrôle visuel (capuche déchirée). Assemblage Unity du rig commun sans/avec cape construit en arrière-plan ; collecte = cape portée, activation = invisibilité avec cape, expiration = retour sans cape. Statut : import et construction Unity réussis ; raccord sous col au dos encore visible sur l'aperçu, validation visuelle utilisateur en attente.

13 novembre 2026 — Invisibilité et réception du franchissement, statut : intégrés dans Assets/Refonte/Essai_Rubine_Jouable.unity, contrôle visuel utilisateur en attente. Ramassage de la cape = cape portée ; activation = opacité locale 0,22 pendant 10 s ; contour bleu animé limité à la silhouette pour Rubine la nuit ; vue loup masquée ; expiration = retour sans cape. La roulade issue du clip dive avance de 1,3 m après le saut, garde le contact au sol et restitue la vitesse d'entrée en course. Vérification Unity en arrière-plan : RUBINE_EFFECT_LANDING_OK advance=1,3 speed=3,2 ; images sous output/previews/personnages-refonte/rubine/invisibilite-roulade-13nov/. Fichiers modifiés : Assets/NewRubineWardrobe.cs, Assets/NewRubineActions.cs, Assets/RubineLocomotionMotor.cs, Assets/Editor/NewRubinePlayableReview.cs, Assets/Refonte/RubineTripo/RubineInvisible.shader, RubineNeonOutline.shader et .mat, scène Essai_Rubine_Jouable.unity. Test manuel à faire dans Unity.

13 novembre 2026 — Prochain chantier demandé par l'utilisateur : Loup gris, Alpha et Loup maléfique, puis mort/dépouille/fantôme de Rubine, Pèlerine, carte finale. Plan détaillé et règles corrigées : docs/soiree-de-mere-grand-plan-loups-mort-fantome.md. Statut : plan consigné uniquement, aucun développement du Loup commencé ; attendre le signal de l'utilisateur avant l'implémentation. Priorité future : audit des vrais rigs/animations des loups puis Loup gris jouable et course. Point ouvert : chemin du fichier 3D du Loup maléfique, que l'utilisateur fournira. Clarification reçue : les fantômes observent et ne votent pas ; le puits est décidé par les vivants.

13 novembre 2026 — Ressources précisées pour le plan uniquement : Loup maléfique = C:/Users/hp/Downloads/new perso/perso/GLB/Meshy_AI_alpha_werewolf_20261111_animated_Walking.glb ; fantôme Rubine = C:/Users/hp/Downloads/new perso/ghost/rubine_ghost.glb ; fantôme Loup = C:/Users/hp/Downloads/new perso/ghost/wolf_ghost.glb ; torche légendaire = C:/Users/hp/Downloads/new perso/boost/boost_torch_shield.glb. Cette dernière crée pour 30 s une sphère lumineuse étincelante qui protège jusqu'à six Rubines et bloque/brûle les Loups à son contact. Fichiers présents sur disque, non importés. Statut : plan mis à jour, attendre le feu vert de l'utilisateur avant tout développement.

13 novembre 2026 — Torche légendaire : présentation de ramassage identique aux autres boosts, avec aura jaune et rotation ; effets visuels via Particle System. Ajouté au plan loups/mort/fantôme. Statut : plan uniquement, aucune intégration Unity lancée.

13 novembre 2026 — Hache de farming fournie : C:/Users/hp/Downloads/new perso/farming/hache_farming.glb. À prévoir après les interactions du Loup : Rubine récolte du bois de jour, l'inventaire conserve cette ressource, puis la dépense pour réparer les portes et meubles endommagés par le Loup, en reprenant les scripts de dégâts et jauges de réparation. Source vérifiée sur disque. Statut : plan uniquement ; aucune importation ni animation commencée.

13 novembre 2026 — Coffres ajoutés au plan : C:/Users/hp/Downloads/new perso/tresors_bronze_boost/coffre simple fermer.glb et treasure chest 3d model.glb. Inspection des GLB et rendus Blender temporaires : premier = coffre simple fermé ; second = plusieurs designs dans un maillage unique, sans animation d'ouverture. Référence png/coffres.png : états ouvert/fermé, simple et premium, variantes couvertes de mousse/roche réservées à la forêt et jamais aux maisons. Placement aléatoire par zones ; coffres de bronze les plus nombreux ; premium rares avec boost aléatoire compatible avec le personnage ouvreur, attribué une fois. Statut : plan uniquement, aucun import Unity ni réduction des modèles.
13 novembre 2026 — Loups, commandes d'attaque et d'artefacts : correction appliquée à l'essai Unity. Ramassage = inventaire ; activation des trois pouvoirs avec boutons ou touches 1/2/3, malédiction réservée à la nuit. Morsure à contact avec courte mise en attente de la pression et collision de Rubine d'essai. Statut : compilation ciblée et règles des boosts vérifiées ; Play Mode visuel et validation utilisateur encore attendus, l'éditeur Unity ouvert bloquant le lancement batch sur ce projet.

14 novembre 2026 — Transformations et nouveau loup maléfique : effets Rubine→Pèlerine (contour or, bulle de particules, fumée, retour par bouffée) et loup (fumée sombre, anneaux rouges/violets, éclairs anguleux émis par Particle System, retour par bouffée) intégrés aux scènes d'essai. Le changement de modèle se produit pendant la fumée. Pèlerine a été redressée dans son assemblage Unity. Le loup quadrupède précédemment nommé « Maléfique » est remplacé uniquement pour cette forme par le modèle bipède de `Mutant Walking.fbx`, avec sa couleur et sa normale natives 4K extraites sans réencodage. Les sept autres animations fournies ont été exportées en FBX d'armature seule avec le même squelette Mixamo de 65 os ; la nage intégrée au FBX principal est conservée. Marche, course, rugissement après transformation ou 10 secondes d'immobilité, puis flexion après une pause de 10 secondes, frappe, balayage sur double appui, attaque sautée et mort sont branchés ; ce loup ne dévore pas. Frappe et balayage : un cœur ; attaque sautée : deux cœurs au contact final et Rubine est repoussée. Rubine lance Looking après 10 secondes immobile puis attend 15 secondes entre les répétitions. Statut : Play Mode batch et captures vérifiés pour les transformations, les dégâts et la mort ; validation visuelle utilisateur à recueillir avant la suite. Les modèles gris et Alpha ainsi que les GLB originaux restent intacts. Voir `docs/soiree-de-mere-grand-transformations-mutant-14nov.md`.

14 novembre 2026 — Retour utilisateur : la marche du loup maléfique recule à chaque boucle. Cause mesurée dans les clips fournis : dérive de hanche de 0,65 m en marche et 0,72 m en course. Copies d'animation « InPlace » créées avec retour exact de la hanche au point initial, sans modifier les FBX sources, chargées par `NewMutantAnimation`. Vérification Blender acquise ; scène Unity reconstruite et Play Mode `MUTANT_INPLACE_CLIPS_READY` puis `MUTANT_VERIFIED` réussis. Le ressenti au contrôle manuel reste à valider. Les attaques ont été auditées : dégâts et séquences déjà testés, mais collision de griffe sur le vrai contact, second impact éventuel du balayage, verrouillage de la victime et dégâts aux obstacles restent à développer. Six maquettes de HUD par personnage suivant la direction prune/or/sauge validée ont été produites, avec ciblage/recentrage, actions de Rubine, Pèlerine, loups Gris et Alpha, et loup maléfique. Statut : maquettes à soumettre à validation explicite, aucune animation supplémentaire de Pèlerine engagée. Voir `docs/soiree-de-mere-grand-hud-personnages-14nov.md`.

14 novembre 2026 — Maquettes HUD validées par l'utilisateur et intégrées aux scènes Unity jouables Rubine et loups. Boutons d'actions existantes reliés, ciblage local et recentrage, interface Pèlerine et hurlement marqués en attente de leurs mécaniques. Contrôles Play Mode Rubine et loup réussis. Voir docs/soiree-de-mere-grand-hud-personnages-14nov.md.

14 novembre 2026 — CORRECTION DEMANDÉE PAR L'UTILISATEUR : les six maquettes de docs/design/soiree-de-mere-grand/hud-smartphone-reference-validee.png sont la référence exacte de l'interface tactile smartphone (analogues, boutons circulaires et emplacements par rôle). Le HUD PC des scènes d'essai n'est pas fidèle et n'a pas été validé sur Android ; ne plus le déclarer terminé. Reproduire ces maquettes dans Unity, vérifier sur format téléphone et montrer une capture avant toute affirmation d'intégration mobile. Voir docs/soiree-de-mere-grand-hud-personnages-14nov.md.

14 novembre 2026 — Raccords d'animation : Rubine réagit dès le contact des morsures/frappes ; nouvelle réaction courte debout issue de sa pose neutre, sans utiliser la chute de 3,27 s pour les dégâts légers. Looking et les émotes Roar/Flex du loup maléfique ont des copies alignées sur leur racine de repos et des fondus d'entrée/sortie. Les sources FBX sont conservées. Tests Unity WOLF_PLAYMODE_VERIFIED, MUTANT_VERIFIED, RUBINE_LOOKING_CONTINUITY_VERIFIED et MUTANT_IDLE_CONTINUITY_VERIFIED réussis ; captures dans output/previews/personnages-refonte. Validation manuelle du ressenti en jeu à recueillir avant une autre étape.

14 novembre 2026 — Contrôle autonome image par image en Play Mode Unity : morsure et frappe du loup maléfique rejouées (20 images chacune). Recul instantané et bond trop profond détectés puis corrigés ; feuilles d'images dans output/previews/personnages-refonte/loups/continuite. Tests WOLF_PLAYMODE_VERIFIED et MUTANT_VERIFIED repassés. Les contacts précis de la main et du museau selon les angles restent à valider visuellement avec l'utilisateur. Voir docs/soiree-de-mere-grand-raccords-animations-14nov.md.
14 novembre 2026 — Frappe simple du loup maléfique recalée sur le contact de sa main : en Play Mode, écart main/Rubine passé de 0,691 m à 0,022 m à l'impact, désormais image 8 ; feuille sequence-frappe.png régénérée. Statut : résultat soumis à validation visuelle de l'utilisateur. Prochaine partie après validation explicite : animations de Pèlerine. Balayage et attaque sautée non couverts par ce contrôle.
14 novembre 2026 — Frappe simple validée par l'utilisateur. Saut lourd du loup maléfique recalé : impact à 1,4 s au lieu de 2,8 s, deux cœurs retirés pendant la descente, séquence Unity rendue sous output/previews/personnages-refonte/loups/continuite/sequence-saut-lourd.png. Regards de tête au repos ajoutés aux loups gris et Alpha ; contrôle WOLF_IDLE_LOOK_VERIFIED et captures gris-repos/alpha-repos. Looking de Rubine et Roar/Flex du loup maléfique déjà alignés/testés. Statut : aperçu soumis à validation ; Pèlerine ensuite. Limite : la pose corporelle des loups quadrupèdes au repos est encore tirée du clip de marche.
14 novembre 2026 — Quatre animations fournies par l'utilisateur copiées sans modification dans Assets/Resources/RubineMoves : degats, Roll Kicking, Brutal Assassination et anim_ceuillette. Le postprocesseur NewRubineImporter désactivait l'import des nouveaux noms ; liste corrigée, puis quatre clips humanoïdes vérifiés dans Unity. Morsure/griffe utilisent degats ; saut lourd déclenche des Particle Systems sur environ 5 m, projette Rubine survivante avec Roll Kicking puis la relève ; mort choisit aléatoirement le clip existant ou Brutal Assassination. Cueillette complète raccordée au collecteur de fruits de jour, 7,1 s ; test Play Mode RUBINE_HARVEST_VERIFIED (1 fruit). Feuille de saut sous output/previews/personnages-refonte/loups/continuite/sequence-saut-lourd.png. Statut : intégration technique vérifiée dans les scènes d'essai ; placement des fruits dans la carte finale encore à faire.

14 novembre 2026 — Paquets de fruits Asset Store retrouvés dans le cache Unity puis importés sans réencodage. Quatre modèles fournis placés dans Essai_Rubine_Jouable : pommes rouge et verte, avocat, pastèque. Sacoche et vie de trois cœurs de base plus trois bonus vérifiées ; menu ouvert/fermé en Play Mode. Aperçu Unity en portrait sous docs/design/soiree-de-mere-grand/fruits-unity-apercu-portrait.png, sans HUD et sans validation Android. Placement dans la carte finale près des arbres à faire lorsque cette carte sera prête. Dix-huit clips Pèlerine importés et validés comme animations humanoïdes, actions pas encore raccordées. Voir docs/soiree-de-mere-grand-fruits-14nov.md. Statut : étape fruits à soumettre à validation.

15 novembre 2026 — L'utilisateur valide toutes les étapes. Les 18 clips Pèlerine sont raccordés à la transformation et au HUD ; repos, course, pas verrouillés, combos marteau, coup de pied, canne avec salto et projectile guidé. Modèle loup_applatit fourni utilisé à la fin du combo x3, instance mise à l'échelle sans changer les sources. Scène séparée Essai_Pelerine_Combat et aperçus Unity créés. Les contrôles Play Mode repos/course/combo et combat loup/canne passent. Limites : aucun marteau 3D fourni ; nage Pèlerine retargetée depuis Rubine car son FBX n'en contient pas ; multijoueur et HUD Android pas validés. Voir docs/soiree-de-mere-grand-pelerine-jouable-15nov.md. Statut : intégration jouable en scène d'essai, aperçu soumis à validation visuelle.

15 novembre 2026 — Correction des commandes après retour utilisateur : la cueillette se déclenche uniquement par « Ramasser » à moins d'un mètre ou `G`, jamais par simple passage. Les attaques des loups ne recalculent plus leur déplacement vers Rubine ; poing/balayage du maléfique sur place et bond/saut lourd droit devant. Play Mode contrôlé pour fruit, loup gris et maléfique. Pèlerine passe à 30 s pour les essais et le combat a été rejoué. Voir docs/soiree-de-mere-grand-commandes-directes-15nov.md. Statut : correction intégrée aux scènes d'essai.

15 novembre 2026 — Pèlerine agrandie à 1,22 m dans les scènes jouables ; canne et marteau fournis dans `new perso/arm` importés sans réduction et équipés en main droite. La scène `Essai_Pelerine_Combat` contient un loup de test qui patrouille sans lire les commandes du joueur. Vérification Play Mode et aperçus Unity dans `output/previews/personnages-refonte/pelerine`. Statut : scène d'essai intégrée, prise des armes à valider visuellement par l'utilisateur ; HUD Android toujours non vérifié.

15 novembre 2026 — Retour utilisateur : les mains et bras de Pèlerine restent trop près du corps pendant les animations. Correction Unity de 8° sur les deux épaules pendant repos/déplacements avec fondu, sans modifier les clips d'attaque. Script Blender pour copier et cuire l'action correspondante : `tools/blender/pelerine_ecarter_bras.py`. Essai Blender sur `Standing Idle` : écart des mains augmenté de 1,86 cm à gauche et 1,4 cm à droite, copie `.blend` sauvegardée. Statut : Blender vérifié ; Play Mode Unity encore à contrôler car le projet est ouvert par une autre instance.

15 novembre 2026 — Combo marteau repris : anciennes attaques x1/x2 archivées, deux segments du combo x3 fournis puis nouveau saut frappé au sol ; tête du marteau agrandie sur copie, loup aplati orienté ventre au sol sans écraser son maillage, réactions de tête/torse pour gris et Alpha, réaction humanoïde de Rubine pour le maléfique, lettres POW/PAW, compteur, voix française provisoire, onde de choc et poussière Particle System. Contrôle Play Mode antérieur : trois contacts, loup à plat, canne guidée. Après le signalement que le loup ne se relevait pas, la remise en forme a été déplacée de l'initialisation vers `Update`. L'utilisateur demande d'arrêter les tests et de les faire lui-même. Statut : correctifs intégrés en code ; dernier rendu des particules, retour du loup et synchronisation entre deux clients réseau restent à vérifier manuellement. Voir `docs/soiree-de-mere-grand-pelerine-jouable-15nov.md`.

15 novembre 2026 — Direction demandée : mettre les personnages en pause et bâtir la carte de la Clairière de Mère-grand pour les tester. Commencer par l'environnement, la verdure, les arbres et la mare étendue avec canards et crapaud ; construire ensuite la maison avec rez-de-chaussée, grenier, sous-sol, mobilier, portes et fenêtres. Le ZIP `medieval-fantasy-book.zip` a été inspecté en arrière-plan : diorama de livre avec château central, forêt, champs et rivière, maillage principal regroupé malgré 2 160 îlots, textures 512 px, sept animations. Aperçu Blender et inventaire dans `docs/clairiere-mere-grand-template-livre-15nov.md`. Statut : **analyse à discuter/valider**, aucune importation du template dans Unity, aucun ancien décor réactivé.

15 novembre 2026 — Clarification validée : le livre fantastique sera une présentation 3D tournante à l'entrée de partie, avec choix du lieu d'apparition par joueur ; la carte jouable est un espace distinct. Plusieurs joueurs peuvent choisir le même départ. La forêt couvrira environ 70 % du niveau et contiendra des labyrinthes ; conserver la rivière, créer une mare étendue avec canards et crapaud, puis placer la maison de Mère-grand. L'utilisateur fournira arbres, roches, troncs, maison et autres éléments. Après l'environnement et l'extérieur de la maison, traiter son intérieur (rez-de-chaussée, grenier, sous-sol). Statut : direction enregistrée, attente des packs, sans construction Unity pour l'instant. Voir `docs/clairiere-mere-grand-template-livre-15nov.md`.
15 novembre 2026 — Proposition de plan vue de dessus de la Clairière de Mère-grand, à valider avant assemblage Unity : forêt environ 70 %, deux labyrinthes, rivière et deux ponts, mare indépendante sur l'autre rive accessible par pont, maison et jardin, quatre secteurs de départ non exclusifs, quatre paires de troncs de transport (huit troncs). Inventaires ciblés des dossiers `forets_callioux_lanterne` et `maison`. Maison et balançoire trouvées ; toboggan autonome non trouvé. Voir `docs/clairiere-mere-grand-plan-vue-dessus-15nov.md` et `docs/design/soiree-de-mere-grand/plan-clairiere-vue-dessus.svg`.
15 novembre 2026 — Plan validé. Première conception 3D du livre terminée dans Blender et rendue sous deux angles ; le paysage miniature reprend le plan, et le livre possède une rotation sur 160 images. Attente de validation de cette maquette avant assemblage de la vraie carte Unity. Les coffres fermés d'argent seront nombreux dans la forêt/labyrinthes, les coffres spéciaux rares ; placement à discuter après le paysage. Voir `docs/clairiere-mere-grand-livre-3d-15nov.md`.
15 novembre 2026 — Livre 3D corrigé après retour utilisateur : la large partie noire sous la carte n'était pas voulue. Pages en parchemin agrandies et couverture visible brune sur la copie Blender ; rendus images 1 et 50 vérifiés. Le ZIP d'origine reste intact.

15 novembre 2026 — Décision ultérieure du même jour : l'utilisateur préfère finalement la première version du livre. Couverture sombre rétablie dans le script, le fichier Blender et le rendu image 1 ; l'ancien rendu image 50 de la variante brune ne représente plus la version courante. Statut : restauré.

15 novembre 2026 — Carte extérieure : assemblage Blender et scène Unity distincte créés à partir des arbres, de la maison, de la balançoire, de la tuile de terre et de la texture d'herbe fournis. Labyrinthes exclusivement composés des arbres 3D fournis. Nuit demandée suffisamment sombre pour valoriser la torche : éclairage froid faible, lanternes chaudes et lumière locale de la torche ; contrôleur relié à `NewRubineActions.NightChanged`. Statut : captures Unity de jour et de nuit produites, validation du paysage par l'utilisateur en attente. Voir `docs/clairiere-mere-grand-carte-exterieure-15nov.md`. Les interfaces des personnages restent celles des maquettes validées ; la carte n'a pas encore de test HUD smartphone ni de gameplay relié.

15 novembre 2026 — Direction actualisée de la carte : l'utilisateur veut convertir tout le décor en 2D, y compris la maison, en gardant seuls les personnages en 3D. Les modèles et textures 3D sources sont conservés. Premier plan détaillé du labyrinthe nord : `docs/design/soiree-de-mere-grand/labyrinthe-nord-cartographie-proposition.svg` (entrée, sortie, tronc de transport, arbres muraux, pierres et fleurs, traversée vérifiée). Sprites de décor dérivés des GLB dans `Assets/Refonte/ClairiereMap/2D/Sprites`, et copie Unity 2D séparée de la scène 3D ; phase de comparaison visuelle en cours. Ne pas confondre ces sprites 2D avec une scène smartphone déjà optimisée ou jouable.

15 novembre 2026 — Correction utilisateur : le livre de présentation reste en 3D ; dans la carte jouable, la maison intégrale et les personnages restent en 3D, tout le reste du décor est en 2D. Deux labyrinthes demandés, avec arbres, buissons, lanternes, pierres et fleurs lisibles de jour comme de nuit. Les deux plans accessibles sont intégrés dans `Clairiere_Exterieur_2D.unity` avec collisions et éclairage. Statut : scène de paysage Unity, placée dans les scènes de build ; personnages et interactions encore à raccorder, test smartphone non effectué. Voir `docs/clairiere-mere-grand-version-2d-15nov.md`. La phrase précédente « maison en 2D » est annulée par cette correction.

15 novembre 2026 — Retour utilisateur : carte trop petite et arbres mélangés à la rivière. La copie Unity 2D passe à 180 × 130 m, rivière prolongée, zones de labyrinthes et maison espacées ; suppression/repositionnement des arbres et lanternes trop proches du cours d'eau. Le livre 3D et les assets sources ne changent pas. Statut : scène Unity et captures régénérées, contrôle de l'écart aux berges effectué.

15 novembre 2026 — Forêt : demande de tendre vers 70 % de carte boisée, avec arbres de plusieurs formes, pierres, buissons et fleurs visibles. Les quatre modèles d'arbres fournis servent de source à des sprites 2D de tailles/miroirs variés ; leur nombre est augmenté par placement déterministe hors rivière, mare, maison, chemins et labyrinthes. Massif de fleurs de sous-bois bleu, crème et rose généré en 2D avec transparence pour remplacer le dessin provisoire ; sources 3D conservées. Statut : densification Unity en cours de contrôle visuel, performance Android encore non mesurée.

15 novembre 2026 — Contrôle de la forêt densifiée dans Unity : 322 arbres libres supplémentaires, 55 pierres, 90 buissons et 185 massifs floraux supplémentaires. Les deux labyrinthes gardent leurs murs végétaux et leurs lanternes. Captures de jour et de nuit vérifiées ; la source de fleurs 2D transparente est `Assets/Refonte/ClairiereMap/2D/Sprites/FleursSousBois.png`. Statut : scène Unity mise à jour, cible visuelle de forêt dominante à soumettre à validation ; pourcentage exact de canopée et fluidité Android non mesurés.

15 novembre 2026 — Jardin et labyrinthes : retour utilisateur validant les fleurs et l'implantation générale, mais rejetant les petits buissons comme murs. Remplacement par grands arbres alternés avec chaînes, maintien des collisions, ajout de pierres, de lanternes aux bords des chemins et dans le jardin. Ensemble composite balançoire/toboggan retiré de la copie Unity 2D, deux découpes distinctes installées. Maison conservée en 3D ; sources intactes. Statut : vérification visuelle Unity en cours ; gameplay et Android à tester ultérieurement. Voir `docs/clairiere-mere-grand-version-2d-15nov.md`.

15 novembre 2026 — Essai Rubine sur la nouvelle clairière : le bouton « Essayer Rubine » charge maintenant la scène d'essai existante puis `Clairiere_Exterieur_2D.unity` en mode additif. `ClairierePracticeBridge` masque les repères de l'ancienne scène, place Rubine devant la maison et garde son contrôleur, sa caméra et son HUD. `ClairiereMiniMap` dessine une carte 2D en parchemin à partir des positions des arbres, chemins, lanternes et troncs de la scène ; un bouton l'agrandit et suspend le mouvement, avec un repère rouge suivant Rubine. Statut : code préparé, contrôle Play Mode non exécuté car la revue automatique de l'autorisation Unity a échoué sur la limite d'usage. Ce n'est ni une validation visuelle ni un test Android. Contrôle ciblé à relancer dès que l'exécution Unity en arrière-plan est de nouveau autorisée.
