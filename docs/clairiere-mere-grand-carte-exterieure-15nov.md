# Clairière de Mère-grand — extérieur assemblé

Statut : scène Unity de carte extérieure construite et capturée dans l'éditeur. Cette scène est un assemblage de paysage pour validation visuelle ; elle n'est pas encore le niveau jouable avec personnages, HUD ni contrôle Android.

## Résultats à examiner

- `output/previews/clairiere-mere-grand/clairiere-carte-exterieur-blender.png` : rendu de l'assemblage Blender.
- `output/previews/clairiere-mere-grand/clairiere-carte-unity.png` : vue générale de jour, rendue dans Unity.
- `output/previews/clairiere-mere-grand/clairiere-carte-nuit-unity.png` : vue nocturne générale, rendue dans Unity avec une torche d'essai temporaire.
- `output/previews/clairiere-mere-grand/clairiere-torche-nuit-unity.png` : vue nocturne rapprochée pour apprécier le contraste de la torche. La torche d'essai sert à la capture et n'est pas un personnage jouable placé dans cette scène.

## Assemblage et ressources

- `unity/SoireeDeMereGrand/Assets/Refonte/ClairiereMap/Clairiere_Exterieur.unity` : vraie scène Unity séparée de la présentation du livre et des scènes de personnages.
- `unity/SoireeDeMereGrand/ArtSource/ClairiereMap/Clairiere_Exterieur_Assemblage.blend` : fichier Blender de travail.
- `tools/blender/build_clairiere_real_map.py` : assemblage Blender ; `tools/blender/export_clairiere_unity_sources.py` : exports FBX et extraction des textures originales ; `unity/SoireeDeMereGrand/Assets/Editor/ClairiereExteriorBuilder.cs` : construction et captures Unity.
- Végétation de la carte Unity : 42 arbres libres et deux labyrinthes de 20 arbres chacun, uniquement avec quatre modèles d'arbres 3D fournis. Le labyrinthe nord utilise les deux sapins ; celui de l'est utilise les deux arbres feuillus.
- Maison et balançoire : modèles fournis. Rivière, deux ponts et mare distincte : volumes de scène assemblés. Sol : carte couleur 4K du pavé d'herbe fourni, répétée sur un plan ; les tuiles de terre utilisent le modèle fourni. Le FBX source de l'herbe, très dense, reste intact dans `ArtSource/ClairiereMap/GrassTileSource` : aucun maillage ni texture source n'a été réduit. Les textures des GLB sont extraites sans réencodage.
- Les lanternes utilisent le GLB fourni « Lanterne sur Poteau (Signalétique) » et sept points lumineux chauds.

## Nuit

`unity/SoireeDeMereGrand/Assets/ClairiereDayNightLighting.cs` relie la lumière ambiante, une faible lumière froide, le brouillard et les lanternes à l'événement `NewRubineActions.NightChanged` lorsqu'un personnage équipé de ce contrôleur se trouve dans la scène. La nuit réduit nettement la lumière générale, laissant les formes lointaines discernables ; la torche existante garde sa lumière chaude locale. La capture rapprochée utilise temporairement les paramètres lumineux de cette torche (intensité 2, portée 4 m). Les couleurs et textures des assets ne sont pas altérées.

## Étapes suivantes après validation du paysage

Les quatre paires de troncs de transport, les animaux de la mare, les coffres, le toboggan, les interactions et la jonction au gameplay ne sont pas encore assemblés dans cette scène. L'intérieur de la maison suivra l'extérieur. La référence HUD smartphone est `docs/design/soiree-de-mere-grand/hud-smartphone-reference-validee.png` ; aucune capture de cette carte ne constitue un test d'interface Android.
