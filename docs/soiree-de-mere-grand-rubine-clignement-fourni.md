# Rubine — aperçu du clignement à partir des modèles fournis

12 novembre 2026. Le raccord neutre et l’aperçu du clignement ont été validés par l’utilisateur ; cette étape est terminée.

## Résultat préparé

Fichier actif : `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood/Rubine_Clignement_Tetes_Fournies_Review.blend`, scène `Rubine · clignement têtes fournies · validation`. La propriété animée de scène `Clignement` va de 0 à 1 : neutre ouvert, fermeture, courte pause, réouverture. Tête et paupières suivent l’os Head de Rubine. Le corps et sa bouche neutre ne sont pas remodelés ; pendant le clignement, la tête complète fournie possède cependant ses propres proportions et sa propre bouche.

Méthode réelle : tête neutre au repos, tête complète du GLB « blink » pendant le clignement, forme de paupières d’ouverture sur cette dernière et visibilité des yeux neutres dans l’ouverture. Il ne s’agit PAS d’un rig facial unique obtenu automatiquement à partir des cinq GLB.

Les essais d’ajout local de paupières laissaient des contours visibles ; ils ont été rejetés. Le passage à la tête complète fournie a été retenu et validé avec l’aperçu. Des variations de capuche, de mâchoire et de bouche subsistent entre les deux têtes indépendantes : cette méthode reste un prototype d’échange de têtes, pas un rig facial unique.

## Préservation et limites

GLB sources et copie neutre validée inchangés. Images embarquées originales 4K/2K non réencodées, non redimensionnées. Matériaux PBR copiés avec leurs liens et valeurs natifs, adaptation de visibilité à la sortie uniquement. Aucune décimation supplémentaire du modèle blink : la tête prélevée compte 812 861 triangles. Ce prototype n’est donc PAS un budget mobile final ni une intégration Unity prête à déployer.

Aucun fichier Unity modifié. Fatigue, peur et douleur non préparées. La préparation de l’expression suivante doit faire l’objet d’une étape séparée et d’une validation explicite.

## Fichiers effectivement créés

- `tools/unity/prepare_rubine_native_head_blink.py` : méthode active, têtes fournies.
- `tools/unity/render_rubine_supplied_blink.py` : rendu des images réelles de l’animation active.
- `tools/unity/prepare_rubine_supplied_blink.py` : essai local rejeté, non destiné à l’intégration.
- Sous `ArtSource/RefontePersonnages/Rubine/Mood` : `Rubine_Clignement_Tetes_Fournies_Review.blend` et `clignement-tetes-fournies.json` actifs ; `Rubine_Clignement_Fourni_Review.blend` et `clignement-fourni.json` sont les essais locaux rejetés.
- Sous `output/previews/personnages-refonte/rubine/mood` : `clignement-natif-ouvert.png`, `clignement-natif-ferme.png`, aperçu vidéo `clignement-natif.mp4`. Les images `clignement-fourni-*` appartiennent aux essais rejetés.
- Ce document et `idée_codex.md` : état et limites enregistrés.
