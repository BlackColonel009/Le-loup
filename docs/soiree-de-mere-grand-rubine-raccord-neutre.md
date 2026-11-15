# Rubine — tête neutre raccordée au corps

12 novembre 2026. Autorisation explicite de l’utilisateur : alléger une COPIE de la tête neutre, conserver les sources/textures, préparer seulement le raccord avant validation visuelle.

## Fichiers créés/modifiés

- `tools/unity/prepare_rubine_neutral_head_attachment.py` : préparation reproductible Blender.
- `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood/Rubine_Neutre_Raccord_Review.blend` : scène dérivée `Rubine · tête neutre raccordée · validation`.
- `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood/raccord-neutre.json` : mesures et empreintes des images.
- `output/previews/personnages-refonte/rubine/mood/neutre-raccord-corps.png`, `neutre-raccord-visage.png`, `neutre-raccord-trois-quarts.png` : rendus réels Blender.
- Ce document et `idée_codex.md` : suivi de l’étape.

## Travail effectif

Le GLB neutre fourni reste intact. Sa tête est séparée du buste sur une copie, mise à l’échelle et alignée sur le corps original. La copie du corps est coupée pour retirer l’ancienne tête, sans modifier le modèle source ou ses animations. Nouvelle tête pondérée à 100 % sur `mixamorig:Head`, avec le modificateur Armature du squelette existant. Raccord rigide de tête à cette étape, pas de rig facial.

La partie de tête prélevée compte 1 142 215 triangles avant allègement et 95 865 après. Corps conservé : 7 664 triangles. Total de la copie assemblée : 103 529 triangles. Le premier essai à 20 000 triangles créait des fissures et une coupe trop haute ; problème signalé immédiatement, essai rejeté. La copie actuelle préserve les coutures UV (43 813 sommets protégés), récupère les normales du modèle fourni et conserve davantage de géométrie pour sa qualité visuelle. Cette densité n’est pas présentée comme budget mobile final validé.

Textures embarquées originales de la tête : 4096×4096 et 2048×2048. Empreintes de leurs octets conservées avant/après traitement. Aucun réencodage, redimensionnement ou changement des propriétés des matériaux. Les modèles GLB, FBX, textures et fichier Blender source ne sont pas réécrits.

## Validation et limites

Rendus de face, corps entier et trois quarts examinés. Coupe de capuche abaissée et raccord au col corrigé. Pas de cache facial ajouté : la bouche est celle de la tête neutre fournie. Des facettes restent visibles en très gros plan ; ne pas prétendre à une finition finale validée.

Statut : raccord neutre préparé, validation utilisateur attendue. Aucun export/import ni script Unity modifié. Aucun blendshape ni clignement, fatigue, peur ou douleur préparé à cette étape ; la décimation n’est pas une retopologie faciale. Le mouvement en jeu et le budget mobile restent à contrôler après validation de l’apparence du raccord.
