# Clairière de Mère-grand — proposition de carte vue de dessus

Statut : proposition d'implantation soumise à validation, sans modification de scène Unity.

Plan : [vue de dessus](design/soiree-de-mere-grand/plan-clairiere-vue-dessus.svg).

## Répartition

- Environ 70 % du terrain en forêt : deux labyrinthes de végétation et de rochers, au nord-ouest et au sud-est, reliés par plusieurs sentiers en boucle pour les poursuites.
- Rivière traversant l'ouest du niveau, conservée comme dans le livre de présentation ; deux ponts pour éviter un cul-de-sac. Mare étendue indépendante du cours d'eau, sur la rive opposée à la maison, avec canards et crapauds. Un pont permet de traverser la rivière pour rejoindre la mare.
- Maison de Mère-grand dans une clairière à l'est, avec jardin, balançoire et emplacement du toboggan. Son intérieur sera traité après la carte extérieure.
- Quatre secteurs de départ proposés : forêt nord, chemin central, maison, rive de la mare. Plusieurs joueurs peuvent sélectionner le même secteur.
- Le `tron cachette.glb` sert à se cacher. Quatre paires, soit huit instances de `Tron de teleportation vers un autre tron.glb`, sont réparties dans la forêt (A, B, C, D sur le plan). Chaque paire mène vers un secteur distinct pour varier les destinations. Rubine monte sur le tronc, se tient dessus et saute dans le creux ; la séquence de glissade sera la vidéo de l'utilisateur.

## Ressources vérifiées

`C:/Users/hp/Downloads/new perso/forets_callioux_lanterne/3D` contient quatorze GLB : deux grands feuillus, deux sapins, deux buissons, trois rochers/pierres, une souche, un tronc tombé, une lanterne et les deux types de troncs interactifs. Conserver leurs modèles et textures d'origine.

`C:/Users/hp/Downloads/new perso/maison` contient `Meshy_AI_house_of_mg_1115114656_texture.glb` et `que la balancoire.glb`, ainsi que des portes, fenêtres, sol, toit et autres éléments. Aucun fichier distinct nommé « toboggan » n'a été trouvé dans `new perso`. Le GLB de maison expose un seul maillage : ses éléments internes ne sont pas identifiables par leurs noms de nœuds. L'emplacement du toboggan est prévu sur le plan ; vérifier visuellement s'il est présent dans le modèle, sinon attendre son asset.

Le livre fantastique reste une présentation 3D tournante de la carte pour choisir le secteur d'apparition ; il n'est pas le terrain jouable.

Plan validé par l'utilisateur le 15 novembre 2026. La première maquette 3D du livre est décrite dans `clairiere-mere-grand-livre-3d-15nov.md`. Les coffres seront abordés après le paysage : coffres d'argent fermés nombreux, coffres spéciaux fermés rares dans la forêt et les labyrinthes.
