# Clairière de Mère-grand — première conception 3D du livre

Statut : maquette Blender rendue. L'utilisateur a retenu la première version du livre, à couverture sombre. L'extérieur de la carte est ensuite assemblé dans une scène Unity distincte.

## Livrables vérifiables

- `unity/SoireeDeMereGrand/ArtSource/ClairiereBook/Clairiere_Livre_Concept.blend` : base physique du livre isolée du FBX fourni, diorama reconstruit et animation de rotation à 160 images autour de l'axe vertical. Le ZIP d'origine reste intact ; les fichiers FBX et textures extraits sont conservés dans `Original`.
- `output/previews/clairiere-mere-grand/clairiere-livre-concept.png` : rendu Blender à l'image 1.
- `output/previews/clairiere-mere-grand/clairiere-livre-rotation-frame50.png` : ancien rendu de contrôle à l'image 50, antérieur au retour à la couverture sombre ; ne pas le présenter comme version actuelle.
- `tools/blender/build_clairiere_book.py` : reconstruction reproductible en arrière-plan.

## Composition et sources

Le livre reprend le plan validé : forêt dominante et deux labyrinthes de haies, rivière avec deux ponts, mare indépendante sur l'autre rive, maison à l'est avec jardin et balançoire, quatre secteurs d'apparition et quatre paires de troncs de transport représentées par des marqueurs colorés. Une reliure ajoutée raccorde le livre d'origine dont les deux pages présentaient une fente visible en rotation.

Après comparaison, l'utilisateur a préféré le livre précédent. Le script et le rendu de l'image 1 ont retrouvé sa couverture sombre ; les pages en parchemin et la couverture brune de l'essai intermédiaire ont été retirées. Le FBX source et ses textures restent intacts dans `Original`.

La maison et la balançoire proviennent directement de `new perso/maison`. Le chêne et le sapin proviennent directement de `forets_callioux_lanterne/3D` et sont réutilisés en instances sans réduction de leurs maillages ni textures. Des arbres géométriques simples complètent **la miniature de présentation** ; ils ne sont pas des remplacements validés pour les arbres de la future carte jouable. Les animaux de la mare et le toboggan ne sont pas placés dans cette version ; le toboggan n'a pas été trouvé comme asset distinct.

Les coffres seront distribués une fois le paysage de la carte jouable établi : coffres d'argent fermés plus nombreux dans la forêt et les labyrinthes, coffres spéciaux fermés rares. Leur placement et leurs interactions seront examinés après la carte et le paysage, conformément à la demande de l'utilisateur.

Cette étape est un **fichier Blender et deux rendus Blender**, pas une scène Unity ni un test smartphone. Ne pas déclarer la carte jouable intégrée. La disposition et les volumes du livre doivent être validés avant l'assemblage de l'environnement Unity.
