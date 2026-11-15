# Clairière de Mère-grand — analyse du template « medieval-fantasy-book »

Statut au 15 novembre 2026 : analyse du ZIP uniquement. Aucun élément du template n'a été importé dans la scène Unity de la nouvelle carte. Les personnages sont mis en pause pendant la conception de l'environnement.

## Contenu vérifié

- `source/TEST2.fbx` : diorama en forme de livre ouvert, avec château central, forêt, chemins, rivière/cascade, moulins, petites maisons et champs. Sept objets Blender importés : le maillage principal `Scene`, deux drapeaux, deux roues de moulin, la cascade et un groupe de cerfs.
- Le maillage principal a 32 962 sommets et 50 783 faces. Il contient 2 160 îlots géométriques déconnectés malgré son regroupement sous un seul objet. Une séparation brute produirait donc des milliers d'objets ; le regroupement par fonction devra être guidé manuellement.
- Les trois JPEG fournis sont `texture.jpg` (512×512), `text_alpha.jpg` (512×148) et `text_glow.jpg` (512×148). Sept actions FBX couvrent les images 1 à 301, principalement drapeaux, roues et cascade. L'une des roues apparaît détachée dans le rendu et demande une vérification de son pivot si elle est réutilisée.
- Aperçu réellement rendu dans Blender : `output/previews/clairiere-mere-grand/medieval-fantasy-book-inspection.png`.

## Lecture pour notre carte

Le template fournit une composition : masse bâtie au centre, forêt à gauche, champs et petites maisons à droite, chemins en boucle et cours d'eau traversant. La grande maison jouable de Mère-grand prendra la place du pôle central lors de la conception. La mare étendue avec canards et crapaud, les couloirs de poursuite et les accès à la maison restent à définir selon les règles de `docs/soiree-de-mere-grand-cartes-3d.md`.

Le château et les maisons du template n'ont pas d'intérieur jouable identifié ni de portes ou fenêtres indépendantes. La maison demandée comportera rez-de-chaussée, grenier et sous-sol, reliés par des escaliers praticables ; mobilier, portes et fenêtres devront être des éléments séparés. Le cadre de livre n'établit pas les limites de la carte jouable.

La source originale `C:/Users/hp/Downloads/GLB_CREATION/duck family 3d model.glb` existe encore. Une ancienne préparation des animaux est archivée, avec cane, caneton et grenouille ; elle ne sera pas reprise comme décor final sans validation de son aspect. Les animations et la logique déjà présentes pour la mare seront examinées au moment d'assembler cet élément.

## Direction validée ensuite par l'utilisateur

Le livre fantastique servira de **présentation 3D interactive de la carte** au moment de rejoindre la partie : il tourne, montre les lieux et permet à chaque joueur de choisir son point d'apparition. Il ne constitue pas le terrain sur lequel les personnages se déplacent. La sélection conserve la règle déjà prévue dans `docs/soiree-de-mere-grand-cartes-3d.md` : plusieurs joueurs peuvent choisir le même endroit et y apparaître ensemble.

Sur la carte jouable, la forêt occupera environ **70 %** de l'espace et comprendra des labyrinthes. Conserver la rivière comme élément du paysage, ajouter une mare étendue avec canards et crapaud, puis placer la maison de Mère-grand. La maison sera fournie par l'utilisateur avec les packs d'arbres, roches, troncs et autres éléments de forêt. Construire et examiner l'environnement et l'extérieur de la maison avant de passer à son rez-de-chaussée, son grenier et son sous-sol.

Statut : direction et ordre de travail consignés ; en attente des nouveaux packs. Aucun objet du livre ou de l'ancienne carte n'a été placé dans la carte jouable.
