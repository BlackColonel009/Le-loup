# Références personnages pour Meshy — 11 novembre 2026

Images générées avec imagegen à la demande de l’utilisateur, à partir des maquettes du jeu. Propositions à valider, sans remplacement des anciens modèles ni modification des sources GLB.

- rubine-reference-v1.png : capuche rouge, cheveux bruns, tunique crème, bottes brunes, mains libres, pose bras écartés.
- pelerine-reference-v1.png : chignon gris, lunettes rondes, châle vert sauge, robe prune, tablier crème, bottes, mains libres.
- loup-reference-v1.png : quadrupède gris normal, yeux ambre, poitrine claire, queue touffue, quatre pattes visibles.

## Consignes de génération des images

Prompts de conception : personnage unique en pied, fond gris clair uni, éclairage de studio doux, volumes chibi cohérents avec les maquettes validées, silhouette dégagée, aucun texte, décor ou effet magique. Humanoïdes avec bras écartés et pieds séparés. Loup en trois-quarts, quatre pattes séparées. Aucun accessoire tenu pour éviter sa fusion avec les mains. Canne, marteau et torche à préparer séparément.

## Première étape utilisateur

Commencer par Rubine seule dans Meshy. Générer un modèle texturé à partir de son image. Examiner sa silhouette sur tous les côtés, les mains, les bottes et la séparation cape/corps. Fournir le GLB texturé obtenu pour inspection avant le rigging et les animations. Ne pas considérer le modèle comme prêt à animer sur la seule base du rendu de face.

Préserver les exports originaux et les textures reçues, sans réencodage ni réduction supplémentaire. La forme Alpha sera une étape distincte après validation du Loup normal.

- loup-alpha-reference-v1.png : évolution quadrupède du Loup gris, épaules et pattes renforcées, crinière sculptée, mêmes couleurs, sans effet magique. Référence Meshy à valider.

## Correction Alpha — version adulte et menaçante

La version `loup-alpha-reference-v1.png` est jugée trop enfantine par l’utilisateur. Nouvelle proposition `loup-alpha-reference-v2-menacant.png` : regard étroit, museau adulte, mâchoire menaçante et crocs apparents, épaules dominantes, crinière anguleuse. Fond uni, quadrupède, sans effets. En attente de validation. Utiliser cette V2 plutôt que la V1 pour la prochaine validation Meshy si elle convient.

## Alpha noir aux yeux rouges

Dernière direction demandée : pelage noir et yeux rouge lumineux, silhouette adulte menaçante conservée. Image générée avec imagegen, enregistrée sans réencodage dans `loup-alpha-reference-v3-noir-yeux-rouges.png`. Nouvelle référence proposée pour Meshy ; versions précédentes conservées. Le véritable effet lumineux des yeux dans Unity devra être préparé séparément après inspection du modèle.

## Validation explicite du Loup Alpha

L’utilisateur valide la V3 noire aux yeux rouge lumineux (« c’est bien celui-là »). Référence graphique retenue pour la génération du modèle 3D : `loup-alpha-reference-v3-noir-yeux-rouges.png`. Les V1 et V2 sont conservées comme historique, sans être les références à utiliser pour la génération. Cette validation concerne l’image et la direction graphique, pas un modèle 3D, son rigging ou ses animations.
