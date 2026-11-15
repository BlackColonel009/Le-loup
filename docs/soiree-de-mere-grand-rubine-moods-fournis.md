# Rubine — expressions GLB fournies le 12 novembre 2026

## Vérification ciblée effectuée

Les cinq GLB ont été trouvés dans `C:/Users/hp/Downloads/new perso/perso/GLB/mood`, copiés à l’identique dans `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Mood` puis importés dans `Rubine_Mood_Sources_Review.blend` par `tools/unity/review_rubine_moods.py`.

Les empreintes des GLB et des octets des images embarquées sont vérifiées. Textures natives 4096×4096 et 2048×2048 conservées, matériaux importés sans modification. Aucune réduction de géométrie, résolution ou compression. Aperçu Blender réel : `output/previews/personnages-refonte/rubine/mood/expressions-fournies.png`. Détails : `Mood/compatibilite.json`.

| Expression | Sommets | Triangles |
|---|---:|---:|
| Neutre | 868639 | 1612748 |
| Clignement | 728358 | 1355402 |
| Fatigue | 782073 | 1457530 |
| Peur | 1091738 | 1993612 |
| Douleur | 752220 | 1392716 |

Total : 7812008 triangles. Aucun squelette, aucune animation de clignement et aucun morph target fournis : ce sont cinq bustes statiques indépendants, avec proportions, vêtements et géométries différents. Ils ne peuvent pas être directement affectés comme blendshapes au même visage.

## État réel et problème signalé

Import et affichage Blender réussis. Intégration aux états de jeu Unity NON réalisée. Le problème de topologie et le coût mobile ont été signalés dès l’audit, avant la préparation de l’aperçu. Ne pas annoncer ces bustes comme expressions fonctionnelles dans le jeu.

Prochaine étape proposée, non autorisée au titre d’une réduction de géométrie : préparer une tête commune adaptée à l’animation à partir du neutre, avec transfert des expressions ; ou étudier des têtes interchangeables après séparation des bustes et raccord au cou. Un simple échange des bustes complets n’est pas retenu comme intégration propre. La préparation mobile nécessite une géométrie adaptée ; toute réduction des sources ou de copies demande l’accord explicite conformément à AGENTS.md. Valider le neutre et le raccord avant la suite. Originaux préservés.
