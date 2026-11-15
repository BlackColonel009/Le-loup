# Finition du Loup Blanc — Horreur

La vidéo `assets/village/horror/white_wolf_devour_clean.mp4` est sélectionnée pour toute carte dévorée par le Loup Blanc en Horreur, sans restriction sur le rôle de la victime.

- Attaque personnelle : la cause `white_wolf` sélectionne directement cette vidéo.
- Chasse normale quand il est le seul loup vivant : le moteur joint `devour_predator: white_wolf` à l’événement, tout en conservant la cause `night`. Les protections, les statistiques et les règles de victoire ne sont pas modifiées.
- Chasse d’une meute qui contient d’autres loups : la vidéo normale de la meute reste utilisée.
- Les préférences de réduction des animations, les cartes non révélées et le repli si le pack vidéo n’est pas installé restent respectés.

La composition de la meute est relevée avant de retirer les morts simultanées. La vidéo est sélectionnée côté application à partir de l’événement reçu, sans déduire les rôles cachés sur le téléphone.

Validation : 6 tests ciblés passent, dont la sélection sur toutes les cartes et la chasse du dernier Loup Blanc. L’analyse des fichiers Flutter modifiés est sans erreur. Le scénario plus ancien `expanded_roles_smoke.dart` échoue sur « Alpha stops after a wolf death » ; cet échec est reproduit dans une copie isolée sans la modification d’attribution de la finition.

Le remplacement du média est dans le pack `horror-devour`. Le correctif de sélection et d’attribution nécessite aussi un nouveau build de l’application et le déploiement du moteur Dart côté serveur.
