# Intégration des ressources du 11 novembre 2026

## Source retenue

Le dossier de référence est `C:\Users\hp\Downloads\GLB_CREATION`.
La maison choisie est désormais `house_of_mg.glb`, conformément à la dernière
instruction. Elle remplace `medieval cottage 3d model.glb`. Le nouveau modèle
possède bien une texture de couleur, conservée dans l’import Unity ; il ne reçoit
pas la recoloration provisoire de l’ancien fichier non texturé.

## Première intégration

- Maison choisie exportée vers `MaisonFinale.fbx`, avec son fichier Blender éditable.
- Nouvelle verdure exportée vers `SolHerbe.fbx` ; modèle source de 7,6 millions de faces réduit pour le jeu.
- Terre exportée vers `SolTerre.fbx`. Sa texture habille les chemins courbes avec des coordonnées communes pour leurs raccordements.
- Les surfaces de terrain utilisent les textures des modèles, sans répéter leurs millions de faces : albédo de verdure et projection supérieure de la terre. `bake_ground_surfaces.py` prépare ces surfaces.
- Puits exporté vers `PuitsSerpents.fbx` et placé au sud-ouest de la clairière.
- Cobra exporté vers `SerpentPuits.fbx`, disponible pour la future cinématique ; aucune condamnation animée n’est encore créée.
- Atlas de vortex et d’explosion copiés dans `Assets/Resources/Effects`.
- Lecture des atlas sur 6 colonnes : 3 lignes pour le vortex et 4 pour l’explosion ; éclairage orange associé.
- Rubine utilise aussi sa pose accroupie existante pendant la récupération d’endurance.

Les fichiers Blender et FBX sont générés par `ArtSource/import_reference_assets.py`.
Les textures disponibles sont conservées ; les sources du dossier Downloads restent intactes.

## Mobilier déjà retrouvé dans le projet

Les ressources importées comprennent table, chaise, cheminée, parquet, dallage,
buffet, fauteuil, bibliothèque, coffre, armoire et frigo. Les scènes sources sont
`Maison_Modules_Tripo.blend`, `Maison_Mobilier_Tripo.blend` et `Maison_Kit_Final.blend`.
Une table et quatre chaises sont déjà installées dans la cuisine actuelle.
Les trois niveaux sont maintenant reconstruits dans Unity sur une emprise commune
de 24 × 20 m. La salle du conseil est une annexe de 16 × 12 m, reliée au hall par
un passage de 2,8 m. Le grenier se trouve à +3,20 m et le sous-sol à −3,20 m.
Le mobilier importé est réutilisé ; les escaliers disposent de marches visibles,
de rampes de collision et de garde-corps. Chaque étage possède son éclairage.

## Animations : inventaire et travail restant

Rubine possède notamment `Female_Bend_Over_Pick_Up_Inspect`, `CrouchLookAroundBow`,
`Walk_Backward`, `Walk_to_Sit`, `Sit_to_Stand_Transition_F`, marche, course et danse.
Pèlerine possède trois variantes `Weapon_Combo`, des gestes, marche et course ;
le projet ajoute déjà un lancer de canne.
Les GLB des loups fournissent une animation de déplacement ; le projet possède
également le script `animate_wolves.py` pour les animations ajoutées.

Une première version des contacts articulés est maintenant superposée aux
animations importées : mains sur les meubles, marche arrière lors de la traction,
bassin et jambes en position assise sur les jeux du jardin. La pose de descente
du toboggan commence après l’ascension ; la montée utilise encore la locomotion.

Le marteau `Meshy_AI_Ironwood_Hammer_1110232922_texture.glb` est importé en `Marteau`.
Pèlerine le tient à droite et conserve la canne à gauche. Le combo comporte quatre
frappes : les deux balayages, l’uppercut puis le saut avec aplatissement. Une pression
pendant la frappe prépare le coup suivant ; une pause interrompt la chaîne. Chaque
coup inflige une demi-vie, avec son, onomatopée et réaction ; l’aplatissement d’un
loup vivant dure provisoirement 1,3 seconde. La canne extensible ramène le loup à
portée, en respectant les collisions. Commandes : `F` marteau, `Y` attraper, `G` missile.

Il reste à créer ou adapter et vérifier visuellement :

- polissage des poses de prise, poussée et traction ; véritable portage encore à créer ;
- animation de montée au toboggan et réglage final des contacts du jardin ;
- polissage et transitions du combo, réactions et aplatissement du loup ;
- hurlement volontaire et onomatopées ;
- décoration détaillée des niveaux et polissage des transitions de visibilité ;
- téléportations des troncs et séquence du conseil au puits ;
- réglage final des couleurs, des ombres et des lumières nocturnes.

Les planches générées par IA sont des références artistiques ; la fluidité des
atlas et les contours détourés nécessitent encore une vérification visuelle en jeu.

## Vérifications réalisées

Compilation Unity et génération des prefabs réussies. Le contrôle en mode Play
de la copie isolée se termine par `FINAL_MAP_CHECK_OK` : présence des cinq modèles,
puits extérieur, chargement du vortex, lancement de l’explosion, passage dans la
maison, camouflage dans les herbes, abattage et collecte du bois.
La capture après correction des surfaces est dans `output/previews/clairiere-11nov.png`.
Le journal est `unity/SoireeDeMereGrand/Logs/reference-integration-surface.log`.
L’éditeur signale aussi son erreur préexistante d’indexation `UnityEditor.Search.SearchDatabase`,
sans échec du contrôle de jeu.

Le contrôle supplémentaire se termine par `CHARACTER_ANIMATION_CHECK_OK` :
les deux mains atteignent le meuble, le bassin suit la balançoire, la canne ramène
le loup à portée, les quatre coups retirent chacun une demi-vie, l’uppercut le
projette visuellement, le dernier coup l’aplatit puis il retrouve sa forme normale.
La maison `house_of_mg` a aussi été contrôlée sur une capture Unity.
Journal : `unity/SoireeDeMereGrand/Logs/character-animation-check.log`.

Le contrôle `InteriorLayoutCheck` vérifie les deux escaliers dans les deux sens,
le passage du hall vers le conseil, ses vingt places et la sortie du conseil
vers le jardin. Les trois PNG cotés sont capturés par la caméra Unity, sans
génération d’image IA. Le vote et le rassemblement multijoueur restent à intégrer.
