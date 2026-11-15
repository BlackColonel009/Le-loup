# Réception des nouveaux personnages — Rubine en premier

Livraison repérée dans `C:/Users/hp/Downloads/new perso`.

## Inventaire

Le sous-dossier `perso/GLB` contient les GLB texturés de Rubine, Pèlerine, du Loup gris et de l’Alpha noir. `perso/fbs` contient leurs archives FBX avec textures et animations.

Les quatre nouveaux GLB possèdent des textures natives 4096 × 4096. Cette livraison diffère de l’ancienne Rubine 8K, qui reste conservée. Aucune texture n’a été agrandie, réduite ou réencodée.

| Source GLB | Triangles | Textures natives |
|---|---:|---|
| Rubine | 13 220 | 4K |
| Pèlerine | 12 313 | 4K |
| Loup gris | 8 776 | 4K |
| Alpha noir | 11 604 | 4K |

Le dossier `forets_callioux_lanterne` contient actuellement quatorze images JPG de référence. Aucun fichier GLB ou FBX d’environnement n’a été repéré dans la livraison au moment du contrôle. Le décor n’a pas été importé ni reconstruit.

L’inventaire avec chemins, tailles, textures, matériaux et empreintes est enregistré dans `docs/design/soiree-de-mere-grand/personnages-meshy/livraison-3d-inventaire.json`.

## Sources de Rubine préparées

Dossier de travail : `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine`.

- GLB original copié sans conversion.
- FBX et textures de l’archive Rubine extraits sans réencodage.
- Images du GLB extraites octet pour octet dans `TexturesGLB`.
- `Rubine_Source_Et_Rig_Review.blend` : fichier Blender de contrôle.
- `review-report.json` : résultats détaillés.

Les archives originales restent dans Downloads. Aucun ancien personnage du jeu n’a été remplacé. Aucun nouveau prefab Unity n’a été créé dans cette étape.

## Contrôle de Rubine dans Blender

- GLB statique : 13 220 triangles, UV présents.
- FBX animé : 13 220 triangles, UV présents et modificateur d’armature.
- Squelette SmartRigArmature de 32 os, structure Mixamo.
- Les 18 859 sommets du FBX ont au moins un poids positif. Ce contrôle n’atteste pas encore la qualité de chaque déformation.
- 18 actions importées, cadence de scène 30 images par seconde.
- Empreintes des images empaquetées du GLB vérifiées contre les octets sources.
- Pas de réduction de géométrie, d’application de modificateur ou de réécriture des animations.

Le nombre de sommets diffère légèrement entre GLB et FBX (18 847 / 18 859), mais le nombre de triangles est identique. Ce sont les deux exports fournis ; ils n’ont pas été simplifiés par le pipeline.

## Animations fournies pour Rubine

| Action du FBX | Usage potentiel, à vérifier |
|---|---|
| Walking | Marche |
| Walking_Woman | Variante de marche |
| Running | Course |
| run_fast_8 | Variante de course rapide |
| run_fast_9 | Variante de course rapide |
| Run_to_Walk_Transition | Transition course/marche |
| Excited_Walk_F | Marche expressive |
| Female_Crouch_Pick_Fruit_Basket_Stand | Ramassage accroupi |
| Female_Crouch_Pick_Throw_Forward | Ramassage/lancer |
| open_door | Ouverture de porte |
| open_door_2 | Variante d’ouverture |
| Left_Hand_Bitten_Step_Back | Réaction à une morsure |
| Knock_Down_1 | Chute |
| Dead | Élimination |
| Strangled_and_Fall_Forward | Chute, usage à décider |
| Carry_Heavy_Object_Walk_inplace | Transport d’un objet lourd |
| Boxing_Warmup | Usage éventuel à décider |
| Boom_Dance | Émotion/danse éventuelle |

Il s’agit des animations fournies par l’utilisateur, pas de nouvelles animations réalisées dans Blender par Codex. Leur présence ne garantit pas les transitions ni les contacts avec le décor.

## Aperçu et validation

Ouvrir `Rubine_Source_Et_Rig_Review.blend` et choisir la scène :

- **Rubine_GLB_Original** : modèle texturé statique.
- **Rubine_FBX_Rig_Animations** : squelette et actions du FBX ; l’action Running est active à la première image lors de l’import.

Captures réelles Blender :

- `output/previews/personnages-refonte/rubine/source-glb.png`.
- `output/previews/personnages-refonte/rubine/fbx-rig.png`.

Ces captures ont un éclairage de contrôle ; il ne s’agit pas d’images générées. Aucun éclairage de cette scène n’est enregistré dans les textures sources.

**État : apparence validée explicitement par l’utilisateur.** L’examen de la marche et de la course est décrit dans `soiree-de-mere-grand-rubine-locomotion.md`. Attendre la validation de cette partie avant de passer au personnage suivant.

## Outils ajoutés

- `tools/unity/inventory_character_delivery.py` : inventaire et préparation sans conversion des sources Rubine.
- `tools/unity/review_rubine_delivery.py` : import Blender séparé GLB/FBX, rapport et captures.

Les étapes suivantes doivent préserver les originaux et ne pas réutiliser d’ancien exporteur qui simplifie automatiquement les maillages.
