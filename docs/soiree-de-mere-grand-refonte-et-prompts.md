# Refonte de la maison, du combat et du conseil

Demandes du 11 novembre 2026. Ce document actualise la conception. Il décrit le travail à intégrer après validation des nouvelles références.

## Corrections retenues

- Extérieur de la maison à remplacer entièrement avec le modèle 3D choisi. La disposition de la clairière suit l’illustration fournie. L’architecture extérieure peut suivre le GLB de la maison.
- Intérieur, sous-sol et grenier à reconstruire ensemble à partir de trois plans cohérents. Le mobilier 3D existant sera replacé dans ces espaces.
- Troncs creux utilisés comme tunnels. Une Rubine qui les utilise ressort par un autre tronc choisi aléatoirement. Cet accès est réservé à la forme Rubine.
- Couleurs plus éclatantes, en particulier la cape de Rubine et les vêtements de Pèlerine. Comparer le rendu aux GLB sources et corriger les textures exportées, les matériaux, l’éclairage et les réglages de couleur.
- Sol et chemins à reprendre. Les courbes doivent être continues, les bords réguliers et les jonctions propres. L’illustration guide leur disposition.
- Lanternes extérieures avec un éclairage 3D suffisamment fort pour éclairer le sol et produire des ombres lisibles la nuit. Flammes de la lanterne portée et du Loup en feu animées en 2D.
- Rubine demande des animations avec contact des mains pour soulever, porter, tirer et pousser un meuble de face ou de dos, puis s’accroupir et reprendre son souffle lorsqu’elle est épuisée.
- Balançoire et toboggan demandent des poses assises et des animations raccordées à l’assise, aux cordes, à l’échelle et à la pente.

### Pèlerine et ses armes

Le marteau est manié de la main droite et repose sur l’épaule droite au repos. La canne est tenue de l’autre main.

La canne peut s’étirer, saisir un Loup qui fuit et le ramener à portée du marteau. Les coups de marteau provoquent une réaction de douleur, un son et un déplacement dans la direction de l’impact.

Les pressions rapides sur l’attaque enchaînent quatre mouvements.

1. Balayage du marteau de droite à gauche.
2. Retour de gauche à droite.
3. Frappe de bas en haut qui projette le Loup dans les airs.
4. Saut de Pèlerine et frappe sur la tête qui aplatit le Loup au sol.

Les dégâts, les fenêtres d’enchaînement et la durée de l’aplatissement sont à régler lors de l’intégration.

L’attaque spéciale projette la canne comme un missile, avec un vortex de flammes autour du manche qui la propulse. Elle poursuit un Loup qui fuit. À courte distance, l’impact le repousse avant l’explosion. L’explosion est un effet 2D coloré accompagné d’un éclairage sur le décor nocturne. La canne revient à Pèlerine. Le délai de réutilisation demandé est de sept secondes. Le point de départ précis de ce délai sera fixé avec l’animation.

Les impacts affichent des onomatopées animées près de leur source, notamment « PAW », « POW » et « FIOUUU ».

### Loups et conseil

- Un cri de Loup proche affiche « AWOUUUU » dans l’espace, avec une écriture animée, pour signaler sa proximité.
- Un joueur Loup peut déclencher ce cri pour appeler la meute lorsqu’il repère une proie.
- Une forme de fantôme de Loup est prévue après son élimination. Ses interactions seront précisées.
- À la fin du compte à rebours nocturne en multijoueur, les joueurs sont regroupés dans la salle de réunion de Mère-grand ou dans le jardin.
- Discussion et vote reprennent le chat, les stickers et les usages du conseil du village de Mordeviel. Les joueurs se placent autour de la table.
- Le joueur condamné est envoyé au puits aux serpents dans une cinématique. L’utilisateur prépare cette animation.
- Une nouvelle nuit commence s’il reste des Loups. La disparition du dernier Loup déclenche la résolution de victoire.
- Pour la première version, le serpent apparaît dans la cinématique du puits.

## Prompts pour les plans de Gemini

Les dimensions suivantes sont des propositions de travail pour accueillir vingt joueurs. Les trois niveaux partagent une emprise de 24 mètres est-ouest sur 20 mètres nord-sud. Les portes principales mesurent environ 2 mètres de large, les couloirs au moins 2,5 mètres et les escaliers 3 mètres. Conserver les mêmes emplacements de cages d’escalier d’un plan à l’autre.

Générer d’abord le rez-de-chaussée. Joindre ensuite son image aux demandes de sous-sol et de grenier pour conserver l’alignement.

### 1. Rez-de-chaussée, architecture seule

```text
Crée un plan architectural de référence pour l’intérieur de la grande maison de Mère-grand dans un jeu vidéo de conte fantastique en 3D. Emprise rectangulaire de 24 m sur 20 m, nord en haut. Style cartoon soigné, couleurs chaudes et éclatantes, enduit crème et poutres de chêne.

Montre une vue de dessus orthographique complète et une petite vue en coupe isométrique du même bâtiment. Au sud, place l’entrée principale au milieu, donnant sur un hall spacieux. Organise une grande cuisine à l’ouest, un salon à l’est, une grange ou réserve au nord-ouest et un accès à une annexe de réunion au nord. Ajoute une porte vers le jardin sur le côté ouest.

Place la cage d’escalier principale dans le quart nord-est et une seconde cage d’escalier à l’ouest. Elles desservent les autres niveaux. Prévois plusieurs parcours en boucle, des passages de 2,5 m minimum, des portes de 2 m et des escaliers de 3 m. Les pièces doivent permettre à plusieurs joueurs de se croiser et au Loup de poursuivre Rubine.

Représente uniquement l’architecture, les sols, les murs, les ouvertures et les escaliers. Les pièces sont vides. Aucun meuble, appareil ménager, accessoire, personnage ou décoration mobile. Ajoute une grille métrique, les dimensions principales et des noms de pièces lisibles en français.
```

### 2. Sous-sol, architecture seule

```text
À partir du plan du rez-de-chaussée joint, crée le plan cohérent du sous-sol de la maison de Mère-grand. Conserve exactement l’emprise de 24 m sur 20 m, le nord et les deux cages d’escalier. Place ce niveau environ 3,2 m sous le rez-de-chaussée.

Présente une vue de dessus orthographique et une coupe isométrique du même sous-sol. Prévois une grande cave centrale, une réserve ouest, un atelier vide à l’est et des couloirs formant une boucle entre les deux escaliers. Les espaces de circulation doivent être praticables par vingt joueurs, avec des passages de 2,5 m minimum et une hauteur utile de 2,8 m.

Ambiance de conte fantastique, maçonnerie de pierre chaude, quelques poutres en bois, matériaux lisibles et couleurs accueillantes malgré l’ambiance souterraine. Représente seulement l’architecture, les sols, les ouvertures et les escaliers. Aucun mobilier, caisse, outil, personnage ou accessoire. Ajoute des repères d’alignement avec le rez-de-chaussée, une grille métrique et des légendes en français.
```

### 3. Grenier, architecture seule

```text
À partir du plan du rez-de-chaussée joint, crée le plan du grenier de la maison de Mère-grand. Conserve l’emprise de 24 m sur 20 m et les positions exactes des deux cages d’escalier. Ce niveau est situé environ 3,2 m au-dessus du rez-de-chaussée.

Montre une vue de dessus complète avec le toit retiré et une coupe isométrique présentant les volumes sous les pentes du toit. Prévois un grand espace central traversant, deux alcôves latérales et une circulation en boucle entre les escaliers. Le centre est haut et dégagé. Les trajets jouables gardent au moins 2,3 m de hauteur utile et 2,5 m de largeur. Signale clairement les zones basses sous les pentes.

Style de conte cartoon soigné, parquet de chêne chaleureux, charpente apparente, petites lucarnes et couleurs lumineuses. Architecture vide, sans coffre, lit, armoire, meuble, personnage ou objet. Ajoute une grille métrique, les hauteurs, les ouvertures d’escalier et des noms de zones en français.
```

### 4. Salle de réunion, architecture seule

```text
Crée la référence architecturale d’une salle de réunion attenante à la maison de Mère-grand, pour vingt personnages chibi dans un jeu 3D de conte fantastique. Pièce de 16 m sur 12 m, avec au moins 3,5 m de hauteur.

Présente une vue de dessus et une coupe isométrique cohérentes. Prévois un vaste centre libre pour recevoir une grande table de conseil et vingt sièges qui seront ajoutés séparément. Garde une circulation périphérique de 2,5 m. Une double porte rejoint le hall de la maison, une autre rejoint le jardin. Ajoute de grandes fenêtres, un plafond à poutres et des murs crème.

Couleurs vives et chaleureuses, ambiance conviviale qui peut devenir tendue lors du vote. Montre uniquement l’architecture et les sols. Aucun meuble, table, siège, personnage, panneau d’interface ou décoration mobile.
```

## Prompts pour les éléments 3D manquants

La table de réunion et les sièges peuvent être assemblés à partir du mobilier existant. Rubine, Pèlerine, les Loups, la canne et les marteaux fournis servent de base aux nouvelles animations.

### 5. Puits aux serpents

```text
Create one textured 3D stone well for a fairy-tale woodland game cinematic. Use a polished stylized look, hand-painted materials and rich natural colors matching a rustic grandmother's cottage.

The circular opening is 2.5 meters wide inside. The thick stone rim rises 1.1 meters above ground. Include a genuinely hollow cylindrical shaft extending 4 meters down, with visible inner stone walls. Keep the opening completely clear for a character to fall through. Add a little moss, worn stone edges and a few small cracks.

Keep the stone rim, shaft and bottom as separate meshes. No roof, bucket, rope, cover, snake, character, scenery platform or text. Finish the inside and outside for close-up cinematic shots.
```

### 6. Serpent du puits, pour la cinématique

```text
Create one complete textured 3D fantasy snake for a humorous fairy-tale game cinematic. Bright deep-green scales, a warm yellow belly, large amber eyes, expressive eyebrows and a broad recognizable head. It should look dangerous and mischievous in the same cartoon world as a chibi wolf and grandmother.

The body is about 5 meters long and 0.4 meters thick, tapering naturally to the tail. Use a loose, elongated S pose with space between the bends so the whole body can be seen and rigged. The mouth is slightly open, showing two stylized fangs and a small forked tongue. Preserve the complete underside.

Use detailed scale textures and game-friendly geometry. No well, terrain, display base, victim, blood or text.
```

### 7. Fantôme de Loup

```text
Using the attached game wolf as the exact character reference, create its ghost form as a standalone textured 3D model. Preserve the head, ears, muzzle, fur silhouette and recognizable expression. Use luminous icy blue and pale turquoise colors.

The upper body keeps the wolf's identity. The lower body narrows into a soft curling ghost tail, ready to float. Keep the eyes and body as separate meshes. Use a neutral pose suitable for animation. The glow and transparency will be adjusted in the game engine. No scenery, platform, smoke cloud hiding the body, character duplication or text.
```

## Prompts d’images et d’effets 2D pour Gemini

Les effets sont à fournir en PNG avec transparence. Les éclairages projetés sur les personnages et le décor seront ajoutés dans Unity.

### 8. Référence du Loup aplati

```text
En utilisant l’image jointe du Loup du jeu comme référence exacte, représente le même Loup aplati au sol après un coup de marteau cartoon. Conserve ses couleurs, sa fourrure, ses oreilles, son museau et sa queue.

Son corps forme une silhouette très large et mince, comme une galette souple. Sa tête reste reconnaissable, avec une expression étourdie et comique. Ses pattes sont écartées et quelques petites étoiles tournent au-dessus de lui. Humour de dessin animé, sans blessure réaliste ni sang.

Montre une vue de trois quarts et une petite vue de profil du même état aplati, sur un fond uni neutre. Image de référence pour animer la déformation de son modèle 3D existant. Aucun marteau, personnage supplémentaire, décor ou texte.
```

### 9. Flammes 2D pour le piège et la lanterne

```text
Crée une spritesheet de flammes cartoon animées sur fond transparent, en PNG, de 1024 × 1024 pixels. Dispose exactement 16 images dans une grille régulière de 4 × 4 cases de 256 pixels, sans bordure ni numéro.

La même flamme danse sur place, avec un cœur jaune doré, des courbes orange et des pointes rouge vif. Les formes sont nettes et élégantes, assorties à un conte fantastique chibi. L’animation boucle sans rupture. Garde la base de la flamme au même endroit et toute la flamme dans chaque case.

Pas de bûche, torche, lanterne, personnage, sol, fond noir ou ombre peinte. Les bords extérieurs se fondent dans la transparence.
```

### 10. Vortex de feu autour de la canne

Joindre l’illustration de la canne enflammée fournie le 11 novembre.

```text
Utilise l’illustration jointe comme référence pour créer uniquement l’effet de feu en spirale qui entoure et propulse la canne de Mère-grand. Crée une spritesheet PNG transparente de 1024 × 1024 pixels, composée de 16 cases égales en grille 4 × 4.

L’effet est horizontal. Plusieurs anneaux de flammes orange, rouge et jaune tournent et se tordent autour d’un axe central laissé transparent pour accueillir la canne 3D. Une traînée de feu s’échappe vers l’arrière. Aspect puissant, vif et comique, avec quelques braises bien lisibles.

Anime la rotation et la turbulence sur les 16 cases, avec une boucle fluide et un cadrage stable. Aucun morceau de canne, personnage, décor, annotation, numéro ou fond opaque.
```

### 11. Explosion cartoon de la canne

```text
Crée une explosion magique cartoon animée en spritesheet PNG transparente de 1024 × 1024 pixels, avec exactement 16 cases égales disposées en grille 4 × 4, lues de gauche à droite puis de haut en bas.

L’animation commence par un petit éclair jaune doré, s’étend en une explosion orange et rouge avec une couronne rose corail, puis laisse quelques étincelles et une petite fumée crème qui disparaissent. Le centre reste au même endroit. L’expansion puis la disparition doivent être lisibles sur les 16 images.

Style de bande dessinée fantastique, couleurs éclatantes, silhouettes propres et bords transparents. Aucun personnage, arme, mot, numéro, fond noir ou décor. L’éclairage de l’environnement sera ajouté dans le moteur de jeu.
```

### 12. Texture vive pour le sol de la clairière

```text
Crée une texture de couleur de sol herbeux pour un jeu 3D de conte fantastique, vue parfaitement du dessus et répétable sans raccord visible sur ses quatre bords. Format carré 2048 × 2048 pixels.

Herbe courte vert tendre et vert pomme, petites variations jaune-vert, quelques trèfles discrets et de rares touches de terre chaude. Palette lumineuse et accueillante, style peint à la main, détails lisibles à distance. Répartis les variations sans motif central ni tache dominante.

Éclairage neutre et uniforme, sans ombre directionnelle, relief en perspective, objet, chemin, rocher, bâtiment, personnage ou texte. Cette image servira de texture de couleur pour le terrain 3D existant.
```

### 13. Texture de terre pour les chemins

```text
Crée une texture de couleur de terre battue pour les chemins d’un jeu 3D de conte fantastique. Vue parfaitement du dessus, format carré 2048 × 2048 pixels, répétable sur les quatre bords.

Terre brun miel et ocre doux, grain fin, variations naturelles discrètes et quelques minuscules cailloux. Aspect chaleureux, peint à la main et légèrement usé par les passages. Texture régulière et lisible, adaptée à des chemins larges et courbes.

Éclairage uniforme. Aucun tracé de chemin intégré dans l’image, bordure, herbe, grande pierre, empreinte, objet, texte ou ombre directionnelle. Les contours, courbes et raccords des chemins seront construits dans Blender et Unity.
```

## Éléments à réaliser directement sur les modèles et dans Unity

- Animation du marteau sur l’épaule droite, saisie extensible de la canne, quatre frappes et réactions du Loup.
- Déformation du Loup aplati à partir du modèle existant.
- Animations de poussée, traction, portage, fatigue, balançoire et toboggan sur le rig de Rubine.
- Onomatopées en texte animé dans l’espace. Unity pourra écrire « PAW », « POW », « FIOUUU » et « AWOUUUU » avec des lettres nettes et des tailles adaptées à la caméra.
- Animation lettre par lettre du cri et déclenchement volontaire de l’appel de meute.
- Assemblage de la table et des vingt places du conseil avec le mobilier existant.
- Effets de lumière associés aux flammes, aux lanternes et à l’explosion.
- Reprise des couleurs des personnages et de la lisibilité nocturne.
- Chat, stickers, vote, téléportations de réunion et transitions de partie raccordés aux services de Mordeviel.
