# La Clairière de Grand-mère — prompts Gemini pour les cartes et les modèles 3D

Génère d’abord la carte extérieure. Joins-la ensuite aux prompts de la carte intérieure et de la maison isolée pour garder la même architecture. Les trois images servent de référence pour l’assemblage dans Blender. Les prompts de décomposition préparent ensuite des images séparées à utiliser dans Tripo ou Meshy. Tu peux joindre l’illustration du Domaine de Pèlerine pour le style. [Illustration de référence](references/soiree-de-mere-grand/domaine-de-pelerine.jpg)

## Prompt 1 — carte extérieure

> Crée une carte d’environnement 3D pour **La Clairière de Grand-mère**, le premier terrain de jeu de La Soirée de Mère-grand. Format paysage 16:9 en haute résolution. Fais une vue orthographique presque de dessus, avec juste assez d’inclinaison pour lire le volume de la maison, des arbres et du terrain. Garde le nord en haut de l’image et rends le contour de la carte lisible. Cette image servira à placer les volumes et les passages dans Blender.
>
> La clairière est vaste, conçue comme un terrain de poursuite et d’exploration pour environ vingt joueurs. Donne de l’espace aux chemins, aux changements de direction et aux groupes de joueurs. Dessine au moins trois grandes boucles praticables qui relient la clairière, la maison, le verger et la forêt. Répartis plusieurs endroits où les joueurs pourraient apparaître, dans des zones ouvertes et éloignées les unes des autres. Les troncs, les rochers et les buissons laissent des passages entre eux. Prévois des raccourcis et des routes de repli autour des obstacles.
>
> Au nord-ouest du centre se trouve la grande maison de Grand-mère, une bâtisse en bois et pierre de conte avec façade tournée vers le sud, grande porte principale visible, fenêtres chaleureuses et toit lisible. Sur son côté ouest, montre la porte verte qui donne sur le jardin. Le jardin est accessible depuis l’extérieur et contient des massifs de jolies fleurs, une balançoire en bois et un toboggan. Laisse de la place autour des jeux.
>
> À l’est de la maison, place un verger avec une lanterne près du sentier. Au nord-est du verger, montre une mare avec berge peu profonde, cœur d’eau profonde, roseaux et plusieurs points de sortie lisibles. Un chemin sec contourne la mare. La forêt s’étend au-delà de la lisière avec des sentiers praticables, des troncs creux et des zones de hautes herbes ou d’ombre propices au camouflage. Intègre une zone de collecte de bois et quelques cachettes de plein air bien réparties.
>
> Direction artistique de conte chibi 3D, formes arrondies, bois chaleureux, pierre et végétation stylisées. Utilise une lumière douce de jour et des couleurs différentes pour les chemins, l’eau et les zones jouables. Réserve les annotations à quelques repères français courts. Présente la carte comme un plan de niveau que l’on peut reconstruire, avec des bâtiments et des accessoires faciles à isoler visuellement.
>
> Dessine clairement les éléments qui feront l’objet de références individuelles ensuite. Prévois un arbre feuillu entier, un conifère, un tronc creux, un gros buisson, une touffe de hautes herbes, un rocher de berge, la lanterne, la balançoire et le toboggan. Donne à chaque élément une silhouette et des matières reconnaissables d’une image à l’autre.

## Prompt 2 — carte intérieure de la grande maison

> Crée une planche d’architecture pour **l’intérieur jouable de la Maison de Grand-mère**, à partir de la carte extérieure jointe. Format paysage 16:9 en haute résolution. Garde le nord en haut et reprends l’orientation de la maison jointe, en particulier **la porte principale au sud** et **la porte verte du jardin à l’ouest**. Montre les pièces en vues orthographiques de dessus, toits et plafonds retirés, avec des murs coupés bas pour voir les meubles et les passages. La planche sert de guide pour reconstruire les pièces, ouvertures et niveaux dans Blender.
>
> Donne la plus grande place de la planche au **rez-de-chaussée**. Depuis la porte principale, dessine un grand hall dégagé. Il distribue des cuisines spacieuses, le salon, la grange attenante et le départ du grand escalier vers le grenier. La porte verte qui donne sur le jardin part du côté ouest de la cuisine. Identifie clairement les deux portes extérieures. Prévois de grandes ouvertures et plusieurs boucles intérieures reliant le hall, les cuisines, le salon et la grange. Les joueurs peuvent se croiser et contourner un meuble ou un poursuivant.
>
> Place dans les pièces un frigo, des armoires, des placards, des tables et des chaises. Laisse des distances plausibles pour pousser ou tirer les meubles. Dessine un rideau où se cacher derrière, un espace sous une table, un placard et une armoire utilisables. Garde une aire dégagée devant le frigo pour la mécanique du piège. Mets en évidence les seuils où Rubine pourrait piéger une porte au feu, et des tronçons de sol où elle pourrait poser des billes. Représente les emplacements de ces pièges comme des repères discrets dans la légende.
>
> Sur le côté de la planche, dessine deux plans séparés à la même orientation. En haut, le **grenier** relié à l’escalier principal, avec des coffres, des poutres et un passage dégagé. En bas, le **sous-sol** avec une armoire et des caisses, un parcours de fuite en boucle et **deux escaliers distincts**. Le premier remonte à la grange, le second près du salon. Fais correspondre leurs positions entre les plans et indique les liaisons avec des flèches ou des repères numérotés. Respecte l’alignement des niveaux pour que l’on puisse reconstruire les volumes.
>
> Reprends les matières de la maison extérieure et le style chibi de conte. Différencie les pièces par la couleur du sol et les meubles. Utilise une petite légende avec des libellés français courts tels que Hall, Cuisine, Salon, Grange, Grenier, Sous-sol et Jardin. Donne la priorité à la lisibilité de la circulation, des ouvertures et des meubles manipulables.
>
> Fais ressortir les jonctions du décor à reconstruire. On doit pouvoir repérer les battants et cadres de porte, les cloisons, les planchers, les escaliers, le corps et la porte du frigo, les meubles séparés et la tringle du rideau. Réserve les références isolées de chaque pièce à des images de suivi.

## Prompt 3 — maison de Grand-mère isolée

> À partir des cartes jointes, crée une image de référence de la **grande Maison de Grand-mère**. Représente la maison seule, entière, en trois-quarts avant depuis le sud-ouest, sur fond gris clair uni. Montre la façade sud avec la grande entrée et le côté ouest avec la porte verte du jardin. Garde l’emplacement de la grange attenante, des fenêtres, du toit et des ouvertures compatible avec les plans intérieurs joints.
>
> C’est une grande bâtisse de conte chibi en bois et pierre, avec des formes généreuses, un grenier sous le toit, des soubassements de pierre et des fenêtres chaleureuses. Garde le volume assez vaste pour accueillir le hall, les cuisines, le salon et les circulations. Donne des proportions cohérentes aux portes et aux fenêtres. Éclaire uniformément les matériaux et cadre la maison entière avec une marge autour du toit et du socle.
>
> Fais apparaître des lignes de jonction nettes entre le socle, les murs, la toiture, la cheminée, les cadres et les battants. Le toit forme un ensemble identifiable qui pourra être modélisé et posé séparément dans Blender. Les portes ont une épaisseur lisible, un côté charnière clair et une poignée distincte. Réserve le cadre à la maison seule.

Pour compléter cette référence, joins l’image de la maison validée et envoie ce prompt **une fois par angle**, en remplaçant `[ANGLE]`.

> Reprends exactement la maison jointe. Génère une seule image de **[ANGLE]** sur le même fond gris clair, à échelle et éclairage constants. Garde les mêmes dimensions, ouvertures, matériaux, couleurs et jonctions. Cadre le bâtiment entier. Les vues serviront à reconstruire une seule et même maison.

Angles utiles pour la maison : **façade sud**, **profil ouest**, **façade nord** et **profil est**. La vue de trois-quarts reste la référence d’ensemble.

## Prompt 4 — isoler un objet ou un module

Joins l’image où l’élément est le plus visible. Remplace `[ÉLÉMENT]` et `[ANGLE]`, puis lance **une génération par objet et par vue**. Commence par une vue de trois-quarts, puis joins cette image validée pour demander les autres angles du même objet.

> Isole **[ÉLÉMENT]** à partir de la carte ou de l’image de référence jointe. Génère une seule image carrée en **[ANGLE]**, avec cet élément seul, entier et centré, sur un fond gris clair uniforme. Utilise un éclairage doux et régulier. Reprends exactement sa forme, sa couleur, son style chibi, sa matière et ses proportions. Reconstitue les parties masquées par le décor en cohérence avec l’objet visible. Donne une épaisseur lisible et des silhouettes nettes. Cadre l’objet avec une petite marge de tous les côtés. Réserve tout l’espace visuel à cet objet.

| Référence à joindre | Éléments à demander séparément |
|---|---|
| Carte extérieure | Arbre feuillu, conifère, tronc creux, buisson, hautes herbes, rocher, roseaux, lanterne, balançoire, toboggan |
| Maison isolée | Module de mur en pierre et bois, module avec ouverture de fenêtre, toiture, cheminée, cadre de porte, battant principal, battant vert du jardin |
| Carte intérieure | Frigo, table, chaise, armoire, placard, rideau, canapé, caisse, coffre, section de plancher, volée d’escalier et garde-corps |

### Pièces mobiles et variantes à générer séparément

| Élément | Références à préparer |
|---|---|
| Porte principale | Battant intact, cadre, puis planches cassées séparées. Garde la même largeur, la même hauteur et le même côté de charnière sur les références compatibles. |
| Porte verte du jardin | Battant et cadre séparés. Ajoute une vue de profil du battant pour lire son épaisseur et la charnière. |
| Frigo piégé | Corps du frigo avec cavité visible, puis porte seule. Ajoute une vue du frigo assemblé et ouvert pour le placement. |
| Armoire et placard | Corps seul avec rangement visible, battant seul et image assemblée. Prépare des débris séparés pour les versions détruites. |
| Rideau et balançoire | Pour le rideau, sépare le tissu de la tringle. Pour la balançoire, sépare le portique de l’assise et de ses cordes. |
| Table destructible | Une référence intacte, puis des morceaux séparés assortis pour l’état cassé. |

Envoie à Tripo ou Meshy **l’image isolée de l’objet**. Pour une génération avec plusieurs vues, utilise des angles cohérents de ce même objet dans le même état. Le frigo ouvert, sa porte seule et les débris d’une porte sont des références distinctes à garder séparées. [Tripo Image to 3D](https://www.tripo3d.ai/product-doc/model-generation/image-to-3d) · [Meshy Image to 3D](https://docs.meshy.ai/en/webapp/image-to-3d)
