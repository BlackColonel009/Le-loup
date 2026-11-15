# Rubine — validation de la marche et de la course

L’apparence de Rubine a été explicitement validée par l’utilisateur. Cette étape porte sur ses mouvements fournis ; la validation du modèle ne vaut pas validation de la locomotion.

## Résultat de l’examen ciblé

| Clip fourni | Intervalle source | Cadence | Durée d’un cycle | Observation |
|---|---|---|---|---|
| Walking | 1–32 | 30 i/s | 1,033 s | Boucle en place, positions des pieds et du bassin identiques aux extrémités à la précision numérique. |
| Running | 1–20 | 30 i/s | 0,633 s | Boucle en place, même continuité mesurée. |
| Walking_Woman | 1–30 | 30 i/s | 0,967 s | Autre boucle disponible, non retenue pour ce premier aperçu. |
| run_fast_8 | 1–22 | 30 i/s | 0,7 s | Déplacement intégré d’environ 1,24 unité Blender sur le bassin ; ne pas répéter brut pour un contrôleur en place. |
| run_fast_9 | 1–20 | 30 i/s | 0,633 s | Déplacement intégré d’environ 1,69 unité Blender ; même réserve. |
| Run_to_Walk_Transition | 1–69 | 30 i/s | 2,267 s | Transition avec déplacement intégré, pas une boucle à répéter. |

Les mesures complètes sont dans `ArtSource/RefontePersonnages/Rubine/locomotion-analysis.json`. Elles concernent les clips fournis et ne prouvent pas encore l’absence de glissement des pieds dans le contrôleur Unity.

## Préparation Blender

Fichier `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Rubine_Marche_Course_Review.blend`.

Scène **Rubine_Marche_Course_Comparaison** : marche à gauche, course à droite, sur un sol neutre. Deux copies de présentation utilisent les actions originales via des bandes NLA répétées. Les maillages, les textures et les clés des actions sources sont conservés sans réduction, réencodage ou réécriture.

La répétition tient compte de l’image terminale commune au début de chaque cycle. Les deux modèles disposent d’un décalage de présentation constant pour que leur point le plus bas touche le sol de contrôle. Ce placement ne modifie pas les clés d’animation et ne constitue pas une correction de contacts dans Unity.

Les premières images de comparaison présentaient une orientation incorrecte des copies. Le montage a été corrigé en conservant explicitement les matrices locales et l’inverse du parent des objets FBX. Les sources et le fichier de contrôle initial n’étaient pas affectés.

## Aperçu vérifiable

Ouvrir le fichier Blender, choisir la scène de comparaison et lancer la lecture de la timeline. Les deux actions sont répétées sur des bandes NLA ; le fichier original `Rubine_Source_Et_Rig_Review.blend` reste distinct.

Vidéo de présentation : `output/previews/personnages-refonte/rubine/marche-course.mp4`.

Images de rendu Blender : `output/previews/personnages-refonte/rubine/locomotion/001.png` à `064.png`. Ce sont des rendus des modèles et des actions fournis, pas des images générées par IA.

## Fichiers ajoutés

- `tools/unity/review_rubine_locomotion.py` : mesures sans modification des sources.
- `tools/unity/preview_rubine_locomotion.py` : scène comparative et rendu.
- `ArtSource/RefontePersonnages/Rubine/locomotion-analysis.json` : mesures.
- `ArtSource/RefontePersonnages/Rubine/locomotion-review.json` : actions utilisées et décalages de présentation.
- `ArtSource/RefontePersonnages/Rubine/Rubine_Marche_Course_Review.blend` : scène de travail native.
- Aperçus et présente documentation.

## État et suite

**Walking et Running validés explicitement par l’utilisateur comme bases de locomotion.** Aucune nouvelle animation de marche/course n’a été créée : les deux sources bouclent déjà correctement. Le raccordement au contrôle Unity et les transitions sont décrits dans `soiree-de-mere-grand-rubine-controle-unity.md` et attendent leur propre validation.

Après accord, relier les deux mouvements aux déplacements réels : vitesse de lecture adaptée au déplacement, transitions sans pose figée et continuité pendant le ramassage. Les collisions avec la cape, les interactions, la torche et la transformation restent des vérifications distinctes. Ne pas passer au personnage suivant avant la validation des étapes convenues.
