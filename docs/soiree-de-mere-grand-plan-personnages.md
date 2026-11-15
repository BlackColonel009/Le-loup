# La Soirée de Mère-grand — plan de réalisation des personnages

Plan convenu avec l’utilisateur le 11 novembre 2026.

## Objectif et ordre de travail

Terminer Rubine, Pèlerine et le Loup avec leurs animations sur une scène de test avant de reconstruire la carte. La forme Alpha fait partie du travail sur le Loup.

Réutiliser les scripts utiles de l’ancienne création : déplacements, personnages, pièges, pouvoirs et dégâts. Examiner leur fonctionnement avant de les adapter aux nouveaux personnages. Le reste sera refait progressivement, y compris les personnages selon les validations visuelles.

Préserver les anciennes scènes, les modèles et leurs textures sources. Aucune réduction de géométrie, de résolution ou compression supplémentaire sans accord explicite. Pour les personnages existants, conserver les images originales extraites des GLB et les matériaux d’origine : couleur Rubine en 8K, Pèlerine et Loups en 4K. Ne pas écraser ces sources lors de la préparation de nouvelles versions.

## Méthode et validation

- Une étape précise à la fois, avec des vérifications ciblées.
- Présenter un aperçu réel dans Blender ou Unity et attendre la validation explicite avant de poursuivre.
- Distinguer les sources GLB, les fichiers Blender préparés, les clips réellement animés et les éléments assemblés par scripts Unity.
- Les maquettes sont une direction artistique ; elles ne prouvent pas que les animations ou interfaces sont réalisées.
- Pour les attaques, préparer de véritables clips travaillés dans Blender. Unity gère leur déclenchement, les déplacements nécessaires, les contacts, les dégâts et les effets.
- Conserver les règles de jeu convenues. Ne pas transformer les chiffres ou boutons illustratifs des maquettes en nouvelles règles sans décision.

## Références visuelles

- [Interfaces validées](design/soiree-de-mere-grand/interfaces-reference-validee.png).
- [Actions Rubine et Pèlerine — proposition](design/soiree-de-mere-grand/gameplay-rubine-pelerine-proposition.png).
- [Transformation Alpha — proposition](design/soiree-de-mere-grand/gameplay-transformation-loup-alpha-proposition.png).
- [Fonctionnement du jeu](soiree-de-mere-grand-fonctionnement.md).

Direction : conte nocturne chibi 3D, interfaces prune/or/vert sauge, commandes tactiles espacées, boosts sous forme de fruits sur le côté de l’écran. Caméra de déplacement en hauteur et inclinée, avec des chemins et adversaires lisibles. Les plans rapprochés des maquettes de techniques ne remplacent pas ce cadrage normal.

## 1. Préparer les personnages

Pour chaque personnage, un par un :

- [ ] Vérifier et valider le modèle, les textures et les proportions.
- [ ] Vérifier le squelette et les articulations.
- [ ] Vérifier les déformations pendant les mouvements.
- [ ] Préparer les points d’attache de la torche, du marteau et de la canne selon le personnage.
- [ ] Présenter le résultat avant de poursuivre ses animations.

Commencer par Rubine : modèle et squelette, puis course.

## 2. Terminer Rubine

| État | Animation | Résultat attendu |
|---|---|---|
| À faire | Attente | Respiration et petits mouvements naturels. |
| À faire | Marche et course | Déplacements souples, changements de direction fluides. |
| À valider | Ramassage | Scène Unity préparée : saisie du fruit sans verrouiller la locomotion, compteur latéral. Voir soiree-de-mere-grand-rubine-ramassage.md. |
| À faire | Torche | Prise et orientation correctes pendant les déplacements. |
| À faire | Cachette | Entrée, attente et sortie lisibles. |
| À faire | Dégâts et élimination | Réaction lisible, puis apparition de son âme selon les règles du jeu. |
| À faire | Transformation | Passage progressif vers Pèlerine. |

- [ ] Rubine jouable seule sur un terrain neutre.
- [ ] Validation explicite de l’utilisateur.

## 3. Terminer Pèlerine

| État | Animation | Résultat attendu |
|---|---|---|
| À faire | Apparition | Fin de métamorphose sans changement brutal. |
| À faire | Attente et déplacement | Démarche expressive et énergique, cohérente avec son arme. |
| À faire | Combo marteau | Deux balayages, un uppercut, puis la frappe sautée. |
| À faire | Grand saut et frappe | Anticipation marquée, impulsion puissante, jambes largement écartées façon cartoon, frappe descendante et réception précise. |
| À faire | Canne-Missile Magistrale | Préparation, lancer, suivi et récupération de la canne. |
| À faire | Retour en Rubine | Métamorphose progressive et reprise du déplacement. |

Valider chaque coup séparément, puis le combo complet. Éviter les mouvements raides et les déformations de la robe. Préserver l’invulnérabilité de Pèlerine et représenter ses cœurs en acier.

- [ ] Aperçus des clips Blender.
- [ ] Validation des coups et du combo.
- [ ] Vérification des contacts et du rythme dans Unity.
- [ ] Validation explicite de l’utilisateur.

## 4. Terminer le Loup et sa forme Alpha

| État | Animation ou comportement | Résultat attendu |
|---|---|---|
| À faire | Attente, marche et course | Locomotion crédible à quatre pattes. |
| À faire | Poursuite et attaque | Approche, préparation, morsure et récupération. |
| À faire | Fuite de Pèlerine | Demi-tour et fuite dès qu’elle approche ; le bot ne continue pas à la poursuivre après transformation. |
| À faire | Dégâts | Réactions adaptées aux coups reçus. |
| À faire | Aplatissement | Impact, forme aplatie, puis récupération si le Loup reste vivant. |
| À faire | Transformation Alpha | Métamorphose puissante sans remplacement brutal. |
| À faire | Actions Alpha | Course, attaque et Hurlement de Destruction Totale. |
| À faire | Retour au Loup | Transition progressive vers sa forme normale. |

- [ ] Le Loup poursuit Rubine et fuit Pèlerine.
- [ ] Les impacts et transformations restent lisibles.
- [ ] Validation explicite de l’utilisateur.

## 5. Assembler la boucle complète

Sur une scène simple, sans décor définitif :

**Course → fruit → transformation → fuite du Loup → combat → retour à la forme normale.**

- [ ] Déplacement et transitions fluides, notamment après ramassage.
- [ ] Commandes tactiles lisibles et espacées.
- [ ] Boosts sous forme de fruits sur le côté, jamais au-dessus des personnages.
- [ ] Sons et titres d’attaques synchronisés.
- [ ] Vidéos de finition reliées au bon contexte et au résultat réel de l’attaque.
- [ ] Dégâts synchronisés aux impacts visibles, sans double application pendant les vidéos.
- [ ] Validation de la boucle complète par l’utilisateur.

Les vidéos sont conservées dans `media/soiree-de-mere-grand/finitions`. Consulter leur manifeste avant intégration. L’association de `finition_net_pelerine.mp4` à la finition mortelle appelée « end » reste à confirmer ; ne pas la considérer comme définitivement validée.

## 6. Reconstruire la carte après validation des personnages

Conserver une copie de la scène précédente, puis reconstruire la scène de travail élément par élément :

1. Sol et caméra.
2. Chemins.
3. Maison.
4. Cachettes.
5. Pièges et connexion aux scripts conservés.
6. Végétation.
7. Éclairage et finitions.

Chaque élément doit être terminé, présenté et validé avant le suivant.

## Suivi de reprise

**Prochaine action : examiner Rubine et son squelette, présenter l’état réel, puis travailler sa course après validation.**

Les cases et états « À faire » sont des objectifs de cette refonte. Ils ne signifient pas que le projet ne possède aucun ancien script ou aucune ancienne animation. Faire l’inventaire ciblé et réutiliser ce qui convient avant toute reconstruction.

| Étape | État | Validation utilisateur |
|---|---|---|
| Préparation Rubine | Nouveaux GLB/FBX examinés ; aperçu Blender préparé | Apparence validée |
| Animations Rubine | Marche/course fournies validées ; contrôle Unity et transitions préparés | Ralentissement et demi-tour en attente de validation |
| Pèlerine et combo | À faire | En attente |
| Loup et Alpha | À faire | En attente |
| Boucle complète et interface | À faire | En attente |
| Carte | Après validation des étapes précédentes | En attente |
