# La Soirée de Mère-grand — loups, mort de Rubine et fantôme

Plan de travail du 13 novembre 2026. **Statut : essai technique des étapes 1 à 3 intégré dans une scène Unity distincte ; animation de course et contact de dévoration encore à finir et à valider visuellement.** Voir [le compte rendu de l'essai](soiree-de-mere-grand-loups-essai-13nov.md). Procéder dans cet ordre et présenter chaque étape dans Unity avant de passer à la suivante.

## Ressources et règles déjà présentes

- `C:/Users/hp/Downloads/new perso/perso/GLB/` contient les loups gris et noir. Le fichier `Meshy_AI_alpha_werewolf_20261111_animated_Walking.glb` est **le Loup maléfique**, selon la précision de l'utilisateur, malgré son nom contenant « alpha ». Les deux archives FBX du dossier `fbs/` contiennent chacune un personnage et un clip `Walking` ; elles ne fournissent pas de course, de morsure ou de dévoration. Examiner les rigs, animations intégrées et textures des trois GLB avant de créer ces mouvements. Préserver les GLB, les images 4K natives et les originaux.
- La logique de `NewBoostSession.cs` existe : pierre Alpha **20 s**, cœur Alpha **15 s** avec vitesse **×2**, bras maudit **Alpha exclusif jusqu'à la fin de la nuit**. `NewWolfBoostCollector.cs` expose le ramassage et le multiplicateur, mais n'est pas encore relié à un Loup jouable.
- Le fichier `malediction_de_l_alpha.jpg` est présent dans `boost/jpg/`. Vérifier si ce boost correspond au bras maudit déjà prévu ; le modèle de transformation maléfique est celui identifié ci-dessus.
- `C:/Users/hp/Downloads/new perso/boost/boost_torch_shield.glb` est la **torche légendaire de protection**. `C:/Users/hp/Downloads/new perso/ghost/rubine_ghost.glb` et `C:/Users/hp/Downloads/new perso/ghost/wolf_ghost.glb` sont les modèles des deux fantômes. Les trois fichiers ont été trouvés sur disque ; ils ne sont pas encore importés dans Unity.
- `C:/Users/hp/Downloads/new perso/farming/hache_farming.glb` est la **hache de récolte du bois** fournie. Le fichier est présent sur disque et n'est pas encore importé dans Unity.
- `C:/Users/hp/Downloads/new perso/tresors_bronze_boost/coffre simple fermer.glb` est un coffre simple fermé. `C:/Users/hp/Downloads/new perso/tresors_bronze_boost/treasure chest 3d model.glb` regroupe plusieurs variantes de coffres dans **un seul maillage** ; `png/coffres.png` montre les versions simples et premium, ouvertes et fermées, avec des formes végétalisées pour la forêt. Les deux GLB ont été inspectés par rendu Blender temporaire : ils n'ont aucune animation d'ouverture. Il faudra séparer les variantes sur des copies de travail, en gardant les GLB et textures originaux intacts.
- `NewRubineCadaverInspect.cs`, `NewRubineCadaverObstacle.cs` et `NewRubineBronzeWallet.cs` gèrent déjà l'examen d'un corps de démonstration et le gain unique de **25 %** des pièces récoltées. Ils ne gèrent pas encore la mort d'un vrai joueur, l'âge du cadavre ou la fermeture du butin à la décomposition.
- Les anciens personnages et décors restent archivés. Réutiliser seulement la logique pertinente des scripts. La scène de travail conserve les modèles approuvés de Rubine.

## 1. Loup gris jouable : locomotion

Importer le modèle fourni sans toucher aux textures. Mettre en jeu marche, course à quatre pattes, accélération, freinage, changement de direction et arrêt. L'analogue garde une réponse progressive ; les appuis et la vitesse réelle doivent suivre l'image. **Livrable :** essai Unity du Loup gris, vidéo Blender des mouvements nouveaux et mesures de vitesse/contacts. Validation visuelle avant le combat.

## 2. Morsure en course et dévoration contextuelle

La morsure ordinaire fonctionne en poursuite si la gueule atteint Rubine, sans téléportation ni attaque à travers un obstacle. Lorsque la cible est **à terre ou accroupie** et à portée, l'icône *Morsure* devient *Dévorer*. Le Loup saisit Rubine avec sa gueule, la soulève, la secoue de gauche à droite puis la projette. Synchroniser les deux personnages par points de contact sur la mâchoire et sur Rubine, avec une trajectoire d'atterrissage contrôlée. Si ses cœurs restent au-dessus de zéro, elle se relève et reprend librement le contrôle ; elle peut notamment repartir en courant. Une cible cachée ou invisible pour le Loup ne doit pas devenir sélectionnable par cet icône.

Conserver les dégâts déjà convenus : morsure du Loup **1 cœur**, attaque de l'Alpha **2 cœurs**. Ne pas inventer de dégâts supplémentaires pour la forme maléfique avant de l'avoir définie. **Livrable :** scènes de poursuite, morsure, prise, projection et survie ; examen image par image des contacts, du sol et de la reprise du contrôle.

## 3. Alpha et Loup maléfique

Réutiliser le même système de déplacement, de ciblage et d'attaques pour les trois formes ; adapter les clips aux rigs et proportions de chacune. Raccorder les deux pierres Alpha et le boost maudit au vrai Loup jouable. Le cœur conserve sa vitesse ×2, la pierre normale sa durée de 20 s, et l'artefact maudit son exclusivité pour la nuit. À l'obtention de `malediction_de_l_alpha`, présenter `C:/Users/hp/Downloads/new perso/perso/GLB/Meshy_AI_alpha_werewolf_20261111_animated_Walking.glb` comme **transformation maléfique du Loup**. Contrôler le retour de forme à l'expiration ou à la fin de nuit selon chaque boost. **Livrable :** trois formes jouables avec les mêmes interactions et des rendus distincts.

## 3 bis. Torche légendaire et sphère de protection

Importer `C:/Users/hp/Downloads/new perso/boost/boost_torch_shield.glb` comme boost distinct de la torche ordinaire. Avant ramassage, le présenter **comme les autres boosts, avec une aura jaune** et leur mouvement de présentation. Une Rubine qui la brandit éclaire fortement la nuit et crée une **sphère lumineuse étincelante** pendant **30 secondes**. Elle protège jusqu'à **six Rubines à la fois**. Les Loups, y compris Alpha et maléfique, **ne peuvent pas entrer dans la sphère** ; son contact les brûle. L'aura, le halo et les étincelles utilisent le Particle System de Unity, avec une limite de collision réellement appliquée dans le gameplay et partagée entre les joueurs. Tester la frontière de la sphère, l'entrée et la sortie de six Rubines, la morsure bloquée depuis l'extérieur, la brûlure au contact et la fin exacte des 30 s. Rayon, dégâts/rythme de brûlure et inclusion de la porteuse dans les six places restent à fixer avant l'équilibrage ; aucune valeur n'est inventée dans ce plan. **Livrable :** torche tenue correctement, lumière, protection et états synchronisés dans Unity.

## 3 ter. Hache, bois et réparations

Importer `C:/Users/hp/Downloads/new perso/farming/hache_farming.glb` comme outil tenu par Rubine. Créer et vérifier une animation de coupe avec prise des mains, contact de la lame, appuis stables et récupération du bois. Enregistrer le bois dans l'inventaire de la partie. Utiliser cette ressource pour **réparer les portes et les meubles endommagés par le Loup**, en raccordant les scripts de dégâts et la jauge de réparation déjà conservés. La réparation ne doit fonctionner que si l'objet est endommagé et que Rubine possède le bois requis ; la consommation doit être unique et synchronisée entre les joueurs. Le bois se récolte de jour et peut servir aux réparations nocturnes prévues. Les quantités récoltées et les coûts par objet restent à équilibrer, sans valeur inventée ici. **Livrable :** démonstration Unity complète, de la coupe à une porte puis un meuble réparés, avec vidéo Blender du geste de coupe.

## 3 quater. Coffres de bronze et coffres de boosts

Préparer les états **fermé** et **ouvert** des coffres simples et premium à partir des modèles et de la référence fournis. La variante simple en bois convient à l'intérieur ; les variantes couvertes de mousse, de végétation ou de roche sont **réservées à l'extérieur**, cachées dans la forêt, et ne doivent jamais apparaître dans une maison. Prévoir des emplacements aléatoires par partie, choisis seulement parmi les zones compatibles avec le modèle, sans chevaucher murs, passages ou autres objets. Les coffres de **pièces de bronze** sont les plus nombreux. Les coffres au design **premium** sont plus rares et peuvent contenir un boost aléatoire autorisé pour le personnage qui les ouvre : pouvoirs de Rubine pour Rubine, boosts de Loup pour Loup/Alpha/maléfique. Le contenu est fixé une seule fois par la partie et l'ouverture est partagée entre joueurs, sans tirage ou crédit répété. Le geste d'ouverture et le passage visuel fermé → ouvert restent à créer et à vérifier, puisque les GLB ne portent aucun clip d'ouverture. Ne pas réduire les maillages ou textures fournis sans accord. **Livrable :** essai Unity avec coffre simple intérieur, coffre forestier extérieur, coffre premium pour chaque type de personnage, récompense unique et vues ouvertes/fermées.

## 4. Vie, chute et mort de Rubine

Rubine a **3 cœurs**. À zéro, arrêter les actions et jouer son animation de mort. Son corps devient progressivement gris, le portrait d'humeur *mort* apparaît dans l'interface, et une mare de sang s'étend sous elle. Le corps gris est déjà examinable. Le fantôme apparaît et passe sous le contrôle du joueur éliminé. Cette séquence remplace l'ancienne règle qui faisait disparaître immédiatement le corps pour ne laisser que des os. **Livrable :** séquence complète dans Unity, sans déformation du modèle ni perte du lieu exact de la mort.

## 5. Corps frais, décomposition et consultation

Enregistrer pour chaque mort : identifiant du joueur, pseudo de partie, portrait, heure de mort de la partie, position et pièces récoltées avant la mort. La carte d'examen affiche le pseudo, l'image, le **temps écoulé depuis la mort** et l'état *corps frais* ou *décomposé*. Après **60 secondes**, remplacer visuellement le corps gris par le modèle fourni `Rubine en décomposition.glb`, au même endroit ; le cadavre reste sur le chemin. Les deux états sont examinables. Les **25 % des pièces** ne peuvent être récupérés **qu'une fois et seulement avant la décomposition**. Le minuteur et l'attribution des pièces doivent venir de l'état de partie partagé, afin qu'une reconnexion ou deux examens simultanés ne dupliquent pas le butin. **Livrable :** deux joueurs peuvent consulter le même corps ; un seul prélèvement est crédité, et aucun après 60 s.

## 6. Fantôme et information des joueurs

Employer `C:/Users/hp/Downloads/new perso/ghost/rubine_ghost.glb` pour Rubine éliminée et `C:/Users/hp/Downloads/new perso/ghost/wolf_ghost.glb` pour un Loup éliminé. Le fantôme se déplace librement sur la carte, sans collision ni action sur les objets. Le joueur perd l'accès au chat et aux attaques. Il voit les pseudos au-dessus des joueurs à toute heure ; les joueurs vivants ne voient les pseudos des autres vivants que **pendant le jour**. Les vivants ne voient pas le fantôme ; les autres éliminés peuvent le voir, conformément au plan antérieur. **Clarification de l'utilisateur : les fantômes observent et ne votent pas.** La sélection du coupable et la décision de le jeter au puits appartiennent aux joueurs vivants pendant le conseil. Ne pas créer de bouton de vote pour le fantôme ni révéler directement aux vivants l'identité du Loup par son interface.

## 7. Pèlerine, puis carte finale

Une fois le cycle Loup → attaque → mort/survie → corps → fantôme validé, reprendre Pèlerine et ses animations sur son modèle séparé, puis les pouvoirs déjà décrits (canne, protection, affrontement). Construire ensuite la carte définitive élément par élément autour de ces interactions. Conserver les scripts de pièges, portes, boosts et autres règles utiles, sans réintroduire les anciens décors graphiques.

## Ordre de validation

**Loup gris et course → morsure et prise → Alpha/maléfique → torche légendaire → hache/bois/réparations → coffres → mort de Rubine → corps et carte → fantômes → Pèlerine → carte finale.** Chaque flèche attend une démonstration vérifiable et la validation explicite de l'utilisateur.
