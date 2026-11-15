# Loup aplati · validation visuelle

## Source et préparation

Le GLB fourni est `C:/Users/hp/Downloads/Meshy_AI_Flattened_Wolf_1111160919_image-to-3d-texture.glb`.
Il contient un modèle statique de 335 614 triangles, sans squelette ni clip.
Les images couleur et normales sont en 4096 × 4096, la carte métal/rugosité
en 2048 × 2048. Leurs octets JPEG sont extraits directement du GLB.

`tools/unity/prepare_flattened_wolf.py` prépare le fichier éditable
`unity/SoireeDeMereGrand/ArtSource/Loup_Aplati_Original.blend` et le FBX
`Assets/QualityReview/LoupAplati/LoupAplati.fbx`. Les matériaux du fichier Blender
proviennent de l’import GLB et ses images originales sont empaquetées.
Aucune décimation, réduction des images ou réencodage des textures n’est appliqué.
Les dimensions, empreintes SHA-256 et paramètres de matériaux sont consignés dans
`Assets/QualityReview/LoupAplati/source-proof.json`.

## Aperçu Unity

Ouvrir `Assets/QualityReview/LoupAplati/Validation_Loup_Aplati.unity`, puis Play.
Le menu `Mère-grand > Validation graphique > 4 — Loup aplati` reconstruit cette scène.
Espace ou le bouton Rejouer lance l’essai. Clic droit et molette règlent la caméra.

`FlattenedWolfReviewSetup.cs` assemble le Loup normal du projet et le nouveau modèle.
L’importeur conserve le nombre de triangles, les dimensions des textures et les
facteurs PBR de la source. Le modèle aplati est mis à l’échelle uniformément.
`FlattenedWolfReviewStage.cs` pilote l’impact, 1,3 seconde sous forme aplatie,
puis le retour à la silhouette normale avec un léger rebond. Ce mouvement est
une mise en scène Unity, distincte des modèles et des animations d’origine.

Le rendu a été validé par l’utilisateur. Le quatrième coup du combo de Pèlerine
utilise désormais `Resources/GameArt/LoupAplati.prefab`. La mise en forme et la
durée du retour sont partagées avec l’aperçu dans `WolfFlattening.cs`.
Un Loup survivant reprend sa forme normale. Un coup décisif laisse le modèle
aplati comme corps. La réinitialisation masque l’état aplati et restaure les
proportions du modèle normal. Ces cas sont contrôlés par
`ShawlMetamorphosisReview.BuildAndCheck`, qui écrit
`FLATTENED_WOLF_COMBAT_WIRING_OK` dans le journal Unity.

Les captures Unity se trouvent dans `output/previews/loup-aplati`.
