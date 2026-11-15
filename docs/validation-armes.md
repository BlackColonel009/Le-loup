# Validation de la canne et du marteau

## Sources et qualité

- Canne : `Meshy_AI_wooden_cane_3d_1111000138_image-to-3d-texture.glb`.
- Marteau : `Meshy_AI_Ironwood_Hammer_1110232922_texture.glb`.
- Images originales extraites sans réencodage : couleur, normales, métal/rugosité.
- Canne : couleur et normales 4096 × 4096 ; métal/rugosité 2048 × 2048.
- Marteau : trois cartes 2048 × 2048, conformément à son GLB, sans agrandissement artificiel.
- Compression Unity désactivée, facteurs du GLB respectés, aucune teinte grise ajoutée.
- Géométrie restaurée sans décimation : 78 008 triangles pour la canne et 197 409 pour le marteau.

Les empreintes des images sont dans `Assets/ImportedArt/weapon-source-proof.json` ;
les comptes de géométrie sont dans `Assets/ImportedArt/weapon-mesh-proof.json`.

## Mouvement

Les points `GripAnchor` des armes sont alignés sur les paumes, pas seulement sur
les poignets. Le marteau est porté à droite ; la canne reste à gauche.
Le lancer comporte une préparation du bras, une impulsion, un détachement depuis
la position visible de la main et un retour de la main au repos. Les jambes restent
posées pendant ce geste ; les objectifs des bras tiennent compte de leur longueur.

La canne conserve son modèle et son échelle lors du départ. Le projectile suit
le loup, tourne sur son axe, porte le vortex 2D fourni et une lumière mobile.
L’impact déclenche l’explosion et le recul du loup, plus marqué à courte distance.
La canne revient visiblement à la main ; le délai de sept secondes commence
à sa récupération. Elle ne réinflige pas de dégâts pendant son retour.

Les gestes sont pilotés par les contacts articulés dans Unity, superposés à une
pose stable. Le clip Blender historique `Lancer de canne` n’a pas été réécrit :
il n’est plus utilisé pour ce lancer. Les clips originaux du personnage restent
disponibles. Les anciens combos génériques qui déformaient la robe ne servent
plus de base aux frappes actuelles.

## Essai direct

Scène : `Assets/QualityReview/Armes/Validation_Armes.unity`.
Menu : `Mère-grand > Validation graphique > 3 — Canne et marteau`.
Lancer Play : Pèlerine et la cible sont déjà en place. Cette cible d’essai se
régénère ; ce comportement est propre à cette scène.

- G : lancer / fusée.
- F répété : combo au marteau.
- Y : attraper le loup.
- R : réinitialiser l’essai, y compris le délai de réutilisation.
- Clic droit et molette : caméra.

Fichiers Blender des armes : `ArtSource/Canne_Qualite.blend` et
`ArtSource/Marteau_Qualite.blend`, ouverts en aperçu des matériaux.

## Contrôles

Le contrôle Unity vérifie les empreintes et dimensions des six images, l’absence
de compression, le nombre de triangles, les contacts des paumes, la préparation
avant le départ, la libération depuis la main levée, le suivi d’une cible déplacée,
les dégâts, le retour visible, le délai de sept secondes, une frappe au marteau et
le recul à courte distance.

Le dernier contrôle se termine par `WEAPON_REVIEW_CHECK_OK` dans
`Logs/weapon-complete-check.log`. Il vérifie aussi les quatre coups successifs,
l’aplatissement du loup et le saut final sans double décalage vertical.
Les captures Unity sont dans `output/previews/armes`.
L’indexeur de l’éditeur conserve son exception préexistante
`UnityEditor.Search.SearchDatabase`, sans échec de ces contrôles.

Le rendu et le naturel du geste restent à valider par l’utilisateur avant de
passer aux autres animations. Les contrôles automatiques ne remplacent pas cette validation.
