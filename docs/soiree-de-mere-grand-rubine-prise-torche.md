# Rubine — doigts et prise de torche

## Refonte des deux mains — 12 novembre 2026

Nouvelle copie Blender : `ArtSource/InteractionsRubine/Rubine_Mains_Articulees.blend`, construite avec `tools/unity/finish_rubine_articulated_hands.py`. La main gauche volumique préparée est conservée, son équivalent droit est ajouté et les anciennes extrémités plates sont retirées de la copie du corps. Le corps source de la variante contact est rétabli avec les poids conservés ; contrôle Blender : 10 008 sommets sur 10 008 restent pondérés. Le rig compte 14 os de doigts par main (trois pour chacun des quatre doigts, deux pour le pouce).

Images 1 à 72 pour l'aperçu : ouverture, flexion indépendante, fermeture autour de la torche, relâchement. Les deux mains ont des commandes distinctes. Le rendu réel Blender est dans `output/previews/personnages-refonte/rubine/mains-articulees/rubine-deux-mains-blender.mp4` ; il est créé par `tools/unity/render_rubine_two_hands.py`. C'est une copie Blender de Rubine avec nouveau rig, pas encore un nouveau prefab Unity. La forme du poignet et la prise sur différents accessoires restent à examiner visuellement avec l'utilisateur avant de transférer le rig à Pèlerine ou aux scènes Unity.

Les corps, matériaux et images des GLB/FBX fournis restent intacts. Les nouvelles surfaces de main utilisent la couleur peau de la carte native ; la normale peinte pour les anciennes mains n'est pas réutilisée sur leur nouvelle géométrie.

Demande du 12 novembre 2026 : expliquer l'impression de bras courts et animer les doigts pour tenir la torche.

Les longueurs des os fournis sont conservées : environ 15 cm pour le bras et 19 cm pour l'avant-bras dans l'échelle actuelle. Les proportions chibi, la tête volumineuse et le coude plié expliquent l'impression de bras courts. Bras détendu, la main descend normalement sous la taille ; aucune modification de proportions n'a été appliquée.

La copie `ArtSource/InteractionsRubine/Rubine_Contacts_Corriges.blend` reçoit une fermeture progressive des quatre doigts (`Prise_Left`), suivie d'une opposition du pouce (`Opposition_Pouce_Left`). Le maillage de la main a été subdivisé localement pour permettre la courbure ; la copie du corps passe à 11 848 sommets Blender. Les poids du poignet et de la main sont corrigés pour limiter les étirements. Les modèles sources, les textures, les UV et la longueur des bras sont conservés. Aucun allègement.

Le post-traitement `tools/unity/refine_rubine_torch_grip.py` se lance après `author_rubine_contact_animations.py`, avant `export_rubine_contact_clips.py`. Relancer le générateur initial sans ce post-traitement rétablirait l'ancienne prise. Le script est réexécutable sans ajouter de nouvelles subdivisions à chaque passage.

## Correction de l'axe du poignet après retour utilisateur

La première prise a été jugée « pas mal », mais le poignet tournant latéralement a été rejeté. L'orientation mondiale imposée à la main dans le générateur initial créait une forte déviation par rapport à l'avant-bras. La main doit rester dans le prolongement de celui-ci ; la prise est orientée par le bras et la rotation de l'avant-bras.

Références consultées : [CCHST — conception des outils à main](https://www.ccohs.ca/oshanswers/ergonomics/handtools/tooldesign.html) et [OSHA — mains et poignets](https://www.osha.gov/etools/electrical-contractors/supplemental-information/solutions/tasks-hand). Ces références soutiennent le principe de poignet neutre lors d'une prise ; l'adaptation à Rubine est un choix d'animation.

Ordre de préparation désormais requis : génération des contacts → `refine_rubine_torch_grip.py` → `correct_rubine_neutral_wrist.py` → export FBX. Le correctif ne concerne que les 72 images de levée/port de torche. Les longueurs des os, les autres interactions et les textures sources sont conservées. La torche suit la prise neutre, avec une légère inclinaison naturelle liée à celle de l'avant-bras. Le calcul de son orientation de référence dans `RubineContactInteractions.cs` est adapté en conséquence.

La mesure Blender des axes longitudinaux donne une déviation corrigée inférieure à la précision d'affichage sur les 72 images ; données dans `poignet-droit/alignement.json`. Le contrôle Unity `VerifyGrip` vérifie aussi que l'écart entre l'axe de la paume et l'avant-bras reste inférieur à 2 degrés dans la pose tenue. Nouveaux résultats sous `output/previews/personnages-refonte/rubine/poignet-droit` ; journal `.tmp/rubine-neutral-wrist-unity.log`. Cette correction reste à valider par l'utilisateur.

## Orientation vers la poitrine gauche

À la demande suivante, la prise tourne vers l'intérieur. Nouvelle préparation indépendante : `ArtSource/InteractionsRubine/Rubine_Torche_Pouce_Interieur.blend`, produite par `tools/unity/rotate_rubine_grip_inward.py` depuis la préparation à poignet droit. Rotation progressive de 45° de l'ensemble avant-bras/main autour de l'axe de la prise : la main garde sa relation neutre avec l'avant-bras et la torche suit les doigts. Aucun changement de longueur des membres ni de texture.

Export de cette variante : `export_rubine_contact_clips.py -- --inward`. Rendu : `render_rubine_grip_detail.py -- --video --inward`. L'export FBX partagé et la scène Unity de contacts correspondent désormais à cette variante ; la préparation Blender neutre précédente reste disponible. `RubineContactInteractions.cs` calibre l'attache sur l'axe de la main pour conserver la prise lors de la rotation.

Aperçus sous `output/previews/personnages-refonte/rubine/pouce-interieur`, journal ciblé `.tmp/rubine-inward-unity.log`. Vérifier cette variante avant toute nouvelle modification. Les anciennes vidéos restent des étapes précédentes, pas la présentation de ce nouvel angle.

Contrôle Unity obtenu : `RUBINE_GRIP_VERIFY_OK fingers=100 thumb=100 readable=True shapes=3 wristDegrees=0`. La mesure utilise l'axe de la main calculé depuis les matrices de liaison du maillage, et non l'os auxiliaire animé `Bone_029`. Capture Unity examinée et vidéo Blender de 3 secondes : `rubine-pouce-interieur-blender.mp4`.

## Forme saine de la main — reprise après l'image de référence

L'utilisateur rejette les plis et doigts aplatis, indépendamment de l'orientation. Référence : `C:/Users/hp/Downloads/Gemini_Generated_Image_xsigbxsigbxsigbx.jpg`. Nouveau fichier Blender dérivé : `Rubine_Main_Prise_Naturelle.blend`. Le script `build_rubine_healthy_grip.py` reconstruit uniquement la main gauche de cette copie : paume pleine, quatre doigts arrondis séparés, pouce opposé et articulations. Les modèles sources ne sont pas remplacés. Les nouvelles surfaces utilisent une zone de couleur peau de l'image native, sans réencodage ; la normale peinte pour l'ancienne main n'est pas appliquée à cette nouvelle géométrie. Les matériaux et cartes des sources restent intacts.

Présentation dédiée sous `output/previews/personnages-refonte/rubine/main-naturelle`. Cette nouvelle forme n'est pas encore intégrée dans Unity : faire valider la forme avant ce raccord, conformément au travail partie par partie. Les vérifications logiques des versions précédentes ne constituent pas une validation de ces mains. L'utilisateur demande une réalisation ciblée et rapide et refuse la multiplication d'essais coûteux.

L'export dérivé `Assets/QualityReview/RubineInteractions/ContactAnimations/RubineContactActions.fbx` est actualisé. `Assets/RubineContactInteractions.cs` anime les poids de fermeture plutôt que d'appliquer immédiatement une main fermée ; il tient compte de la forme du pouce pour calculer l'ancrage. `Assets/Editor/RubineContactReview.cs` ajoute `VerifyGrip`, contrôle ciblé de l'import et des poids de prise, avec capture du rendu Unity. Scène : `Assets/QualityReview/RubineInteractions/Validation_Rubine_Contacts_Corriges.unity`.

La torche suit aussi la rotation du poignet pendant la levée, avec un décalage de prise constant dans l'espace de la main, dans Blender comme dans Unity. La position de la lumière suit l'accessoire. Le contrôle ciblé est consigné dans `.tmp/rubine-grip-unity-final.log` ; la capture correspondante est `doigts/unity-prise-detail.png`.

Résultat du contrôle : `RUBINE_GRIP_VERIFY_OK fingers=100 thumb=100 readable=True shapes=3`. Images de fermeture et de maintien examinées. Le journal contient aussi une exception préexistante du moteur de recherche de l'éditeur (`UnityEditor.Search`), distincte de ce contrôle de prise. Vidéo dédiée : `doigts/rubine-prise-doigts-blender.mp4`, 72 images à 24 i/s, soit 3 secondes.

Aperçus dédiés : `output/previews/personnages-refonte/rubine/doigts`, réalisés par `tools/unity/render_rubine_grip_detail.py`. Ils montrent cette nouvelle prise ; les anciennes vidéos globales ne montrent pas cette dernière modification. L'affichage reste celui du modèle chibi fourni, pas une main humaine photoréaliste. Validation utilisateur attendue avant d'autres changements de proportions.
