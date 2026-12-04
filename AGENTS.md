# Préférence de travail

## Stockage Unity — instruction prioritaire utilisateur

Les compilations et caches du projet doivent utiliser le disque D:, notamment `D:\Mordeviel_Unity\SoireeDeMereGrand`. Ne pas créer de build sous C:, même temporairement. Contrôler la destination effective et les éventuelles variables d'environnement avant chaque compilation. `Library` et `obj` sont redirigés vers D: ; Unity peut supprimer la jonction `Temp` à l'arrêt, vérifier et rétablir cette jonction avant chaque lancement, en préservant les sauvegardes de récupération. Utiliser `Ouvrir_Unity.cmd` / `Compiler_Jeu.cmd` et leurs temporaires sur D:. Les scènes, sources, GLB et Blender restent à leurs emplacements. Cette consigne s'applique à toutes les discussions travaillant sur ce projet.

Faire les analyses rapidement et privilégier les vérifications ciblées pour économiser le quota.

## Parcours Unity de référence

Depuis le 2 décembre 2026, démarrer dans `Assets/QualityReview/Interface/Accueil_MereGrand.unity`, lancer Play et choisir **Visite libre · carte et maison**. Raccorder et vérifier chaque modification de gameplay dans ce parcours. Les scènes isolées sont archivées sous `Archives/Scenes_Unity`. Cette décision remplace les anciens points d’entrée prescrits ci-dessous. Voir `docs/soiree-de-mere-grand-avancement.md`.

# Validation visuelle de La Soirée de Mère-grand

L'interface de jeu sur smartphone doit reprendre fidèlement les six maquettes validées dans `docs/design/soiree-de-mere-grand/hud-smartphone-reference-validee.png` : disposition tactile des analogues et boutons circulaires, bandeaux, couleurs, états et panneaux propres à Rubine, Pèlerine et aux trois loups. Les captures PC des scènes d'essai ne valident pas le rendu smartphone. Vérifier l'interface à la résolution et dans la zone sûre d'un téléphone, puis montrer cette capture avant de dire qu'elle est intégrée sur Android. Distinguer sans ambiguïté maquette PNG, HUD de scène Unity et interface réellement testée sur smartphone.

Procéder partie par partie, par ajustements successifs. Présenter le résultat et attendre la validation explicite de l’utilisateur avant de passer à la partie suivante.
Préserver les modèles, textures, couleurs et animations fournis. Ne pas appliquer de réduction de géométrie, de résolution ou de compression supplémentaire sans accord explicite.
Loup fantôme : conserver la posture quadrupède et les rotations de `walking_gost_loup` du Blender fourni. Ne pas redresser son squelette à la verticale ni bloquer son torse comme celui de Rubine. Neutraliser seulement la progression globale horizontale qui double le déplacement à l'analogue ; préserver le mouvement vertical natif. Le repère de déplacement vertical du jeu ne définit pas la posture anatomique du modèle.
Indiquer les fichiers effectivement modifiés et fournir un aperçu vérifiable dans Unity ou Blender. Distinguer les sources GLB, les fichiers Blender préparés et les éléments assemblés par scripts Unity.

La référence graphique Pèlerine a été validée par l’utilisateur. Pour les personnages, conserver les images originales extraites des GLB sans réencodage, leurs résolutions natives et les propriétés de matériaux d’origine. Rubine possède une couleur 8K ; Pèlerine et les loups sont en 4K. Le pipeline des personnages doit préserver ces cartes lors des futurs exports et ne pas les remplacer par `save_render` ou une teinte grise.

# Direction et reprise de la refonte

Décision ultérieure du 12 novembre 2026 : la séquence cinématique de glissade/sortie sera réalisée en vidéo par l'utilisateur ; ne plus développer sa scène animée. Priorité actuelle : essai de marche jouable de Rubine dans Unity avec analogue et interface existante. Terminer le corps avant de reprendre les doigts.

Lire `idée_codex.md` à la reprise de La Soirée de Mère-grand et y consigner les propositions futures avec leur statut.
L’utilisateur demande de repartir d’une scène de travail vidée de son décor, de sa maison, de ses arbres, de ses lanternes et des autres éléments de la carte, puis de reconstruire un élément à la fois. Préserver les ressources sources et une copie de la scène précédente.
La direction est un jeu 3D vu de haut avec une caméra inclinée et une lisibilité inspirées de League of Legends, adapté aux personnages chibi du projet.
Prioriser le contrôle des personnages et un gameplay agréable. Chaque étape doit produire un résultat concret, être terminée et recevoir une validation explicite avant la suivante. Privilégier des tâches précises, rapides et des contrôles ciblés, ainsi que des propositions graphiques concrètes.
Le 11 novembre 2026, l’utilisateur a demandé d’enregistrer cette direction et de reprendre la refonte après la réinitialisation de son quota, à son retour.

Le 12 novembre 2026, l’utilisateur précise : ne réutiliser aucun ancien design graphique ; reprendre seulement la logique des scripts précédents. Utiliser les nouveaux modèles fournis. Les objets techniques neutres des scènes d’essai ne constituent pas des propositions de décor final. Fournir des vidéos réellement rendues dans Blender pour examiner les nouvelles interactions, en distinguant ces présentations des tests Unity.

Respecter les noms des GLB d’environnement : `tron cachette.glb` sert à se cacher ; `Tron de teleportation vers un autre tron.glb` reste debout et sert au transport vers un autre lieu de la carte. Pour ce dernier : montée avec les animations fournies, saut dans le creux, séquence de glissade distincte, sortie par un autre tronc. Ne pas le coucher pour en faire un tunnel horizontal. La torche doit être réellement tenue, bras levé et éloignée du buste ; un accessoire simplement collé au corps n’est pas acceptable.

Avant toute reprise de ces interactions, lire `REPRISE_INTERACTIONS_RUBINE.md`, vérifier les noms et le contenu réel des ressources, puis examiner les animations fournies sur Rubine. Les aperçus d’interactions rejetés ne doivent pas être réutilisés comme référence validée.

Rejouer soi-même les animations et examiner le maillage rendu avant présentation : appuis, prise des accessoires, contacts, traversées de géométrie et transitions. Corriger les défauts visibles avant de solliciter la validation. Un contrôle logique réussi ne suffit pas à valider un mouvement ; ne pas présenter un personnage qui coule dans le sol ou s'effondre comme un résultat prêt.

Pour tenir la torche, conserver la main dans le prolongement de l'avant-bras. Ne pas casser ou tourner latéralement le poignet pour redresser l'accessoire ; orienter la prise avec le bras et la rotation de l'avant-bras. Conserver la fermeture des doigts et le contact du manche durant la levée.

Les anciens personnages, cartes et ressources graphiques ont été déplacés hors du projet Unity actif dans `archives/soiree-de-mere-grand/2026-11-12-ancienne-generation`. Ne pas les réimporter, ni relancer leurs générateurs graphiques. Les scripts de gameplay, dont pièges/portes/dégâts/pouvoirs, restent conservés pour adaptation. Voir `docs/soiree-de-mere-grand-archivage-ancienne-generation.md` pour le périmètre et la restauration.
