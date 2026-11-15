# Qualité des personnages : référence Pèlerine validée

Les quatre prefabs utilisés par la carte (`Rubine`, `MereGrand`, `Loup`, `LoupAlpha`)
utilisent maintenant les cartes originales extraites directement des GLB.
Les fichiers FBX et leurs animations n’ont pas été réexportés pour cette opération.

| Personnage | Couleur | Autres cartes présentes dans le GLB |
| --- | --- | --- |
| Rubine | 8192 × 8192 | Normales et métal/rugosité 4096 × 4096 |
| Pèlerine | 4096 × 4096 | Normales et métal/rugosité 4096 × 4096 |
| Loup | 4096 × 4096 | Émission 4096 × 4096 |
| Alpha | 4096 × 4096 | Émission 4096 × 4096 |

Les cartes absentes des sources ne sont pas inventées. La couleur du matériau
respecte le facteur du GLB (blanc pour les quatre modèles), sans la teinte grise
appliquée auparavant. Les textures sont sans compression, à leur résolution
native ; les UV et la géométrie des FBX existants sont conservés. La compression
d’animation est désactivée à l’import, sans création de nouvelles animations.
Le camouflage du loup dispose d’une variante transparente conservant ses cartes.

## Accès dans Unity

- Carte habituelle : `Assets/DomainePrototype.unity`.
- Comparaison sous un même éclairage : `Assets/QualityReview/Personnages/Validation_Personnages.unity`.
- Menu de reconstruction : `Mère-grand > Validation graphique > 2 — Tous les personnages`.

Dans la scène de comparaison, les boutons sélectionnent chaque personnage,
le clic gauche permet de tourner et la molette de zoomer.

## Preuves et contrôles

`Assets/ImportedArt/character-source-proof.json` conserve les empreintes SHA-256
des GLB et de chaque image originale ainsi que leurs dimensions.
Le contrôle Unity vérifie ces empreintes, les résolutions réellement importées,
la compression désactivée et la présence des clips sur les quatre prefabs.

Résultats : `ALL_CHARACTER_TEXTURES_VALIDATED` et `FINAL_MAP_CHECK_OK`.
Journaux : `Logs/character-original-textures.log` et `Logs/character-textures-game-check.log`.
L’indexeur de l’éditeur signale encore son exception préexistante
`UnityEditor.Search.SearchDatabase`, sans échec du contrôle de jeu.

L’éclairage de la carte peut modifier les couleurs perçues ; sa refonte reste
une étape distincte. Les modifications des animations restent à traiter ensuite.
