# Rubine — expressions du visage proposées

12 novembre 2026. Nouvelle demande utilisateur après validation du ramassage automatique.

## État réel du modèle

Contrôle Blender du FBX préparé : aucun shape key et aucun contrôle dédié de paupière, œil ou mâchoire. Les os Neck, Head, HeadTop_End et headfront existent, mais ils ne constituent pas un jeu d’expressions prêt à utiliser. Le sourire du modèle ne change donc pas avec les animations corporelles actuelles.

## Direction proposée, pas encore réalisée

Préparer les expressions sur une nouvelle copie Blender du personnage validé. Garder les sources, les textures natives, la coiffure, la capuche et l’identité de la tête. Ajouter des déformations locales du visage (shape keys/blend shapes), en contrôlant leur qualité sous plusieurs angles. Ne pas remplacer la tête par plusieurs générations Meshy indépendantes.

Les lèvres, la bouche et les paupières peuvent demander un travail local de géométrie si la topologie issue de Meshy n’est pas adaptée. Ne pas promettre de simples curseurs sans préparer ces volumes. Conserver les images originales ; les effets de griffures et d’yeux blancs doivent être des couches/éléments distincts adaptés au visage.

| Expression | Intention |
|---|---|
| Neutre/vigilante | Bouche détendue, sourire permanent retiré, clignements discrets. Première référence à valider. |
| Peur | Sourcils relevés/rapprochés, yeux plus ouverts, bouche inquiète ; déclenchement lié à une menace visible ou une attaque, sans révéler un adversaire caché. |
| Fatigue | Paupières lourdes, bouche légèrement ouverte, respiration corporelle cohérente avec la baisse d’endurance. |
| Mort | Sourire supprimé, yeux fermés ; variante d’yeux blancs plus inquiétante possible. Expression synchronisée avec l’animation de mort fournie. |
| Blessures | Griffures séparées suivant le personnage, superposables aux expressions, sans écraser l’albédo original. |

Mélanger progressivement les expressions. La mort prime sur les autres états ; le sourire reste disponible pour les émotions et la victoire. Éviter les transitions brusques et la déformation de toute la tête pour modifier seulement la bouche ou les paupières.

## Ordre de validation proposé

1. Gros plan de la tête neutre et d’un clignement, dans Blender.
2. Expression de peur et transition depuis le neutre.
3. Fatigue et mort, puis variante d’yeux et griffures séparées.
4. Raccordement aux états réels dans Unity après validation des expressions.

L’audit initial n’avait modifié aucun personnage. La première étude séparée décrite ci-dessous a ensuite été réalisée.

## Extension validée aux autres personnages — 12 novembre 2026

L’utilisateur demande également ce travail facial pour Pèlerine et le Loup. Prévoir aussi la forme Alpha du Loup. Cette demande ajoute les expressions au périmètre des personnages ; elle ne valide pas encore les futures expressions ni leurs rendus.

Propositions à examiner après audit de leurs vrais modèles :
- Pèlerine : repos, détermination pendant la chasse, effort pendant les attaques, satisfaction après un coup ; réaction faciale sans contredire son invulnérabilité convenue.
- Loup : repos méfiant, regard de prédateur, attaque, peur/fuite face à Pèlerine, fatigue et défaite/aplatissement.
- Alpha : regard et grimace plus menaçants, hurlement et défaite, en conservant le pelage noir et les yeux rouges validés.

Examiner les contrôles existants de chaque modèle avant de choisir les déformations et matériaux. Ne pas supposer qu’ils possèdent le même rig facial que Rubine. Préserver les originaux, travailler sur des copies et valider chaque personnage séparément. Commencer par le neutre et le clignement de Rubine, conformément à la proposition précédente ; ne pas lancer simultanément les retouches des autres têtes.

## Première étude Blender — réalisation du 12 novembre 2026

Fichier de travail : `unity/SoireeDeMereGrand/ArtSource/RefontePersonnages/Rubine/Rubine_Visage_Neutre_Clignement.blend`, scène `Rubine_Visage_Neutre_Clignement`. Bouche fermée par une surface locale distincte et paupières courbes animées sur 60 images à 30 images/seconde. Les ajouts suivent l’os Head. Des matériaux dérivés masquent localement les détails ouverts d’origine ; les images sources natives ne sont pas réencodées. Les GLB, FBX, textures et le Blender source restent inchangés.

**Étude non validée, non intégrée à Unity.** Le rendu montre encore des raccords de matière et des contours de paupières trop circulaires en gros plan. La fermeture directe de la bouche par compression a été écartée : elle repliait le menton. Ne pas utiliser ces essais comme expressions finales et ne pas poursuivre peur/fatigue/mort avant validation de cette première partie.

Scripts ajoutés : `tools/unity/inspect_rubine_face_geometry.py`, `prepare_rubine_neutral_face.py`, `render_rubine_face_study.py`. Aperçus réels Blender dans `output/previews/personnages-refonte/rubine/visage/` : neutre de face, neutre de trois quarts, yeux fermés et vidéo de clignement. Aucun nouveau comportement facial n’est encore assemblé par les scripts Unity.

## Retour utilisateur : bouche bombée refusée

Le cache facial est rejeté. Nouvel essai isolé par `tools/unity/prepare_rubine_mouth_shape.py` dans `ArtSource/RefontePersonnages/Rubine/Rubine_Bouche_Neutre_Directe.blend` : modification locale des lèvres originales, sourire original conservé en shape key désactivé, aucun cache ajouté. Aperçus `bouche-directe-face.png` et `bouche-directe-trois-quarts.png` dans le dossier d’aperçus visage. Le relief bombé rapporté est supprimé, mais le lissage du bas du visage reste défectueux ; résultat non final et non validé. Aucun changement Unity. Les scripts de l’étude précédente ont également été modifiés pendant les essais de raccord, mais leurs résultats restent rejetés. GLB, FBX et textures sources inchangés. La reprise locale du maillage et du lissage reste à terminer ; ne pas annoncer une correction achevée.
