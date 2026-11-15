# Nouvelle Rubine et cape séparée — contrôle initial, 13 novembre 2026

## Fichiers reçus et préservés

Les archives `rubine_sans_cape.zip`, `cape_rubine.zip` et `pelerine.zip` de `C:/Users/hp/Downloads/new perso/perso/fbs/` ont été copiées et extraites sans modification dans `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/RubineSansCape20261113/`. Les sources FBX et les images sont inchangées. Aucune scène Unity jouable n'a encore été remplacée.

## Inventaire Blender en arrière-plan

| Élément | Maillage | Squelette | Textures fournies | Animation embarquée |
| --- | ---: | --- | --- | --- |
| `rubine_sans_cape` | 18 756 faces | 65 os, dont les chaînes des dix doigts | couleur 4096², normale 2048² | aucune |
| `cape_rubine` | 1 883 306 faces | aucun | couleur, métal, normale, rugosité 4096² | aucune |
| `pelerine` | 18 605 faces | 65 os Mixamo, doigts inclus | couleur 4096², normale 2048² | aucune |

Rubine et Pèlerine ont des squelettes humanoïdes de conventions différentes ; le transfert des clips existants demandera un contrôle des avatars Unity, puis un examen des appuis, de la prise de torche et des doigts. La cape est indépendante, mais non skinnée. Son maillage très dense interdit un remplacement direct sans contrôle de performance. Aucune réduction de géométrie ni des textures n'a été appliquée.

## Contrôle visuel

La cape et le corps ont été superposés aux dimensions natives. Vue de face et de dos avec textures sources sous `output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov/`. Le dos est entièrement couvert et les ouvertures de la cape laissent apparaître bras et jambes. Quelques mèches traversent le sommet et l'arrière de la capuche ; il faudra corriger leur contact avant l'intégration jouable. Ce sont des rendus Blender de pose statique, pas une validation de mouvements Unity.

## Suite après validation de cette étape

Préparer sur copie l'attache et les déformations de la cape, raccorder le nouveau corps à la bibliothèque d'animations, vérifier les contacts sur les actions fournies, puis intégrer une scène Unity d'essai séparée. Préserver l'ancienne scène et les anciens assets pendant la validation.

## Correction de placement après comparaison aux références utilisateur

Le premier assemblage avait la capuche trop basse, le nœud trop descendu et le pan presque jusqu'aux pieds. Sur une **copie dérivée**, la cape a été remontée de 0,045 m et la partie sous le col raccourcie progressivement à 65 % de sa hauteur précédente. L'arrière de la capuche est légèrement élargi pour laisser passer les cheveux sans changer l'ouverture du visage. Aucun sommet, UV ni texture n'a été supprimé ou rééchantillonné.

Copie Blender : `ArtSource/RefontePersonnages/RubineSansCape20261113/assemblage/Rubine_Cape_Ajustee_Reference.blend` ; export dérivé : `Rubine_Cape_Ajustee_Reference.fbx` dans le même dossier ; script reproductible : `tools/unity/fit_new_rubine_cape.py`. Aperçus texturés : `output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov/cape-ajustee-face.png` et `cape-ajustee-dos.png`. Le nœud est désormais près du cou et l'ourlet au-dessus des bottes. Ces images montrent une **pose statique Blender** ; la cape reste sans squelette et n'est pas encore insérée dans la scène Unity. Statut : correction d'apparence à valider avant l'étape d'animation.

## Deuxième correction de la capuche

L'utilisateur demande une capuche encore légèrement plus petite et plus haute. Nouvelle copie dérivée `assemblage/Rubine_Cape_Capuche_Ajustee.blend` et `.fbx` : la zone de capuche, y compris l'ouverture, est rétrécie progressivement de 6,5 % en largeur et 5,5 % en profondeur, puis relevée jusqu'à 0,022 m ; le nœud et l'ourlet restent à leur niveau. Les rendus Blender texturés `capuche-reduite-face.png` et `capuche-reduite-dos.png` ont été inspectés. Sources Tripo, première variante ajustée, UV, textures et scène Unity inchangés. La capuche et la cape n'ont toujours pas de squelette : aucune animation ni validation Unity n'est revendiquée à ce stade. Statut : nouvelle forme présentée pour validation visuelle.

## Troisième correction : nœud sous le cou

La comparaison à `rubine.png` montre que le nœud devait encore remonter. Une troisième copie dérivée, `assemblage/Rubine_Cape_Noeud_Sous_Cou.blend` et `.fbx`, relève progressivement le col et le nœud jusqu'à 0,042 m sans remonter le sommet de la capuche ni l'ourlet. Rendus Blender de face et de dos inspectés : `noeud-sous-cou-face.png` et `noeud-sous-cou-dos.png`. Le nœud est désormais juste sous le menton, au-dessus de l'ouverture de la tunique. Sources, variantes précédentes, textures et scène Unity préservées. Statut : forme à valider ; la cape n'est toujours pas riggée.

## Squelette de la cape après validation du placement

L'utilisateur a validé le niveau de la cape et demandé son squelette. `tools/unity/rig_new_rubine_cape.py` importe le corps riggé Tripo et la copie de cape validée, puis lie cette dernière **au même squelette**. Le haut de la capuche suit l'os `Head`, le col suit `UpperChest`. Trois nouveaux os reliés au haut du torse commandent le pan dorsal : `Cape_Back_Upper`, `Cape_Back_Middle`, `Cape_Back_Hem`. Les poids sont répartis progressivement entre ces zones et attribués à chacun des 941 647 sommets. La géométrie (1 883 306 faces), les UV et les images source restent intactes.

Fichiers dérivés : `assemblage/Rubine_Cape_Riggee.blend` et `.fbx`. Réimport du FBX dans Blender : un squelette, deux maillages, nouveaux os présents, tous les sommets de cape pondérés et six images résolues ; `CAPE_RIG_EXPORT_OK`. Rendus au repos et en flexion/rotation de tête sous `output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov/cape-riggee-*.png`. `tools/unity/render_rigged_cape_motion.py` a rendu 30 images par vue, assemblées en `cape-squelette-face.avi` et `cape-squelette-dos.avi`. Les deux vidéos ont été relues par Blender (`BLENDER_AVI_VERIFIED`, 30 images chacune).

Ces mouvements sont **des poses de contrôle du squelette**, pas les clips de marche/course du jeu. Le FBX riggé n'est pas encore intégré dans la scène Unity et les contacts dans toutes les animations fournies restent à vérifier avant remplacement du personnage jouable. Statut : squelette de cape préparé et démonstration Blender à valider.

### Défaut constaté au dos après retour utilisateur

Les vues de dos révèlent que la chevelure traverse l'arrière de la capuche. Une inspection des sommets situe les cheveux à environ 0,15–0,18 m derrière le centre de la tête, tandis que la paroi arrière du vêtement ne va qu'à environ 0,09 m à hauteur moyenne : il s'agit d'un conflit de géométrie, pas d'un défaut de nom d'os. Deux essais dérivés ont été rejetés après rendu Blender : élargir la paroi arrière produit des bourrelets rouges ; rentrer les cheveux dévoile une couture interne, et le raccord ajouté ressemble à une boule rouge. Aucun de ces essais n'a remplacé la version du squelette ci-dessus ni la scène Unity. Il faut un ajustement propre de la géométrie arrière de la capuche et vérifier à nouveau les rotations de tête avant de considérer le rig comme prêt pour le jeu.

### Décision utilisateur : retirer les cheveux cachés par la cape

L'utilisateur autorise explicitement la suppression des cheveux qui traversent l'arrière de la capuche. `tools/unity/trim_rubine_hair_under_hood.py` reprend le rig validé sur une **copie** et retire les polygones arrière de la tête cachés par le vêtement : 2 466 faces du corps, 16 290 restantes ; aucune face de la cape n'est supprimée. Sorties : `assemblage/Rubine_Cape_Riggee_Cheveux_Arriere_Retires.blend` et `.fbx`. Le corps source **sans cape conserve tous ses cheveux** ; il doit rester le modèle à utiliser lorsque Rubine ne porte pas la cape. Les images de texture ne sont pas modifiées.

Rendus Blender contrôlés de face, profil, dos et dos tête tournée : `output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov/cheveux-arriere-retires-*.png`. Le dos ne montre plus de cheveux qui traversent la capuche ; le visage et les mèches visibles de face restent présents. Réimport du FBX dérivé : squelette et deux maillages présents, 70 os importés dont les trois os de cape, 16 290 faces pour le corps et 1 883 306 pour la cape, tous les sommets pondérés (`TRIMMED_HAIR_FBX_OK`). Les plis et coutures rouges visibles au dos sont la géométrie de la cape fournie ; ce contrôle ne les retouche pas. La scène Unity active n'est pas encore remplacée. Statut : variante capée préparée pour validation visuelle avant raccordement des animations dans Unity.

### Passage libre des bras et pose de torche

L'utilisateur précise que les bras ne doivent jamais traverser la cape ; les pans doivent se dégager vers le bas et rester derrière les bras, y compris pour le bras gauche levé avec la torche. Les poses de contrôle ont confirmé que la version précédente cachait le haut du bras. Un essai de deux shape keys latérales a été **rejeté** : le déplacement local tordait le col et les pans. Il n'est pas retenu pour le jeu.

La copie `assemblage/Rubine_Cape_Pans_Derriere_Bras.blend` et `.fbx` place les pans latéraux derrière la trajectoire des bras dès le repos ; col, nœud, capuche, tissu dorsal, corps source et textures sont préservés. Script : `tools/unity/preview_cape_side_panels.py`. Rendus Blender vérifiés au repos, bras gauche levé devant pour la future torche, bras droit levé, de face, de dos et en trois quarts : `output/previews/personnages-refonte/rubine/nouveaux-modeles-13nov/pans-derriere-bras-*.png`. Le bras et la main restent visibles devant le tissu dans ces poses ; le pan dorsal reste derrière. Réimport du FBX : un rig, deux maillages, os de cape présents, tous les sommets pondérés, textures résolues (`CAPE_SIDE_EXPORT_OK`). Aucun nouveau squelette de doigts ni objet de torche n'a été ajouté à cette démonstration. Le passage dans les clips réels et dans Unity reste à contrôler avant de promettre l'absence de traversée dans toutes les actions. Statut : nouvel écartement visuel à valider ; scène jouable Unity inchangée.
