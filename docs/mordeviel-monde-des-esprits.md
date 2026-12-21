# Mordeviel · Monde des esprits / Spirit World

## 0.4.7 — Vérifications locales du 17 décembre 2026

Le scénario Dart a contrôlé les accès de spectateur, la confidentialité, les déplacements, le verrouillage des choix, le Chasseur et le calcul du bonus. Les 21 tests Flutter ciblés ont réussi. Côté backend, 25 tests ont réussi et 2 ont été ignorés. Le reçu de fin de partie indique le bonus de bronze.

Aperçus Flutter avec dix joueurs simulés dans D:/Mordeviel_Unity/Mordeviel/esprits-carte.png et esprits-chat.png. Les fichiers sont locaux. Vérification Android et essai multijoueur réel encore nécessaires. Le mode spectateur Unity de Mère-grand est distinct.


Huit idées validées. Première étape intégrée dans les sources en français et anglais. Le MDJ choisit avant le départ entre spectateur classique (par défaut) et Monde des esprits. Prévenir les joueurs du risque de divulgation hors jeu. Les vivants ne reçoivent aucune donnée des esprits. Attendre les dernières actions du Chasseur, du maire et du Bouc émissaire. Sulfuron qui échappe à la mort reste vivant.

## Première étape

1. **Vision des morts / Spirit sight**. Une icône apparaît près du pseudo lorsque le rôle est révélé. Toucher une icône pour consulter le rôle et les pouvoirs. Les rôles suivent les transformations.
2. **Chat de l’au-delà / Afterlife chat**. Jour et nuit entre morts uniquement, y compris des réactions des bots éliminés. À enrichir avec leurs tempéraments et des conversations plus longues.
3. **Déplacements / Roaming**. Toucher la carte pour traverser le village, les maisons, le puits et le feu, et rejoindre d’autres esprits. Les vivants gardent les animations d’origine. Suivi automatique d’un autre esprit envisagé.
4. **Pronostics / Predictions**. Camp vainqueur et nombre de nuits restantes, choix verrouillés. Proposition de barème en ligne de 5 Lunes de bronze par réussite, maximum 10 par compte et partie, versées au résultat. Pas de gain en local. À étendre à la prochaine victime nocturne, au condamné du conseil et à la protection du Salvateur.

## Suites proposées, non activées

5. **Maisons hantées / Haunted houses**. Secousses, chauves-souris, crâne sur le toit, fumée violette, tomates spectrales et « BOOO ! » entre esprits seulement.
6. **Spectacle nocturne / Night watch**. Rejouer les actions après résolution. Montrer les loups, la Voyante, la Sorcière, le Salvateur, la Petite Fille et le Loup Blanc. Fermer les pronostics correspondants avant la révélation.
7. **Défis / Spirit challenges**. Observer 10 fins après élimination pour un sticker fantôme, réussir 5 pronostics pour 200 Lunes de bronze, prédire 10 victoires pour un avatar médium, rencontrer 20 fantômes pour une bordure spectrale et réussir 3 pronostics consécutifs pour un sticker légendaire.
8. **Ambiance / Spirit realm**. Brume violette et bleue, village désaturé, lucioles, musique, murmures et Sage spirituel. Voix française « Ton souffle s’est éteint… mais ton histoire ne s’achève pas ici. Bienvenue parmi les esprits de Mordeviel. » Voix anglaise “Your breath has faded… but your story doesn’t end here. Welcome among the spirits of Mordeviel.”

Les trois salons quotidiens activent ce mode. Dans un salon manuel, le MDJ l’active avant la distribution. Les pronostics sont disponibles le jour et pendant le sommeil du village. Pour la nuit finale, choisir la nuit courante ou l’une des cinq suivantes. Le serveur ajoute le champ spirit_bonus aux reçus à son initialisation. Les répliques des bots sont des variantes locales, sans appel à Ollama.

## Vérification avant publication

Avec deux morts et deux vivants, comparer les vues, tester les langues, la reconnexion, le changement de phase et la fin. Vérifier le solde après synchronisation répétée. Mettre à jour le moteur Dart et le backend avant le client. Aucun déploiement automatique.

## Règle obligatoire pour chaque nouvelle carte

Avant validation, créer une icône originale distincte avec ImageGen, conserver les positions existantes dans la planche et associer son identifiant à une case unique dans SpiritSeal.symbols. Vérifier son camp, sa bordure et son nom français et anglais dans Découvrir les cartes → Icônes Mordeviel. Contrôler la lisibilité sur la carte et dans le chat privé, sans transmettre le rôle aux vivants. Exécuter spirit_world_test.dart avant livraison.

La planche assets/cards/spirit-seals.png contient les 19 rôles et la clé publique du maire. Or pour le village, rouge pour la meute, violet pour les solitaires et argent pour la fonction de maire. Le rose des Amoureux prime sur le camp lorsque le moteur signale ce lien aux esprits.


## Mise à jour du salon des fantômes

- Dans le village, le bouton Prêt reste au-dessus de la zone défilante avant la distribution. Le bouton spectral apparaît uniquement pour un joueur éliminé admis dans le Monde des esprits. Le MDJ et les vivants ne voient ni ce bouton ni les messages privés.
- Le Passeur est une invitation automatique locale à la première ouverture de la carte en spectateur. Le badge s’anime et le texte disparaît après cinq secondes. Le compteur reste visible jusqu’à ouverture. Une flèche ou le retour Android replie la discussion. Les pronostics restent dans le panneau.
- Les stickers utilisent le sélecteur habituel et le canal privé spirit.chat. Le moteur vérifie les identifiants de stickers. Chaque message porte sur le salon en cours. Les aperçus sur la carte ne sont pas des notifications Android.
- Le moteur mémorise les cartes appelées pendant toute la partie. Un nouvel esprit voit la sienne, les appels passés et les morts publiquement révélés. Les nouveaux sceaux apparaissent successivement. Une carte échangée doit être reconnue à son nouvel emplacement. L’appel des loups ordinaires ne démasque pas le Loup Blanc, le Père ni le Grand Méchant Loup. Les rôles sans appel restent cachés jusqu’à révélation publique. Le Maire reste public. Les informations sur les éditions et les camps suivent le même filtre privé.
- Mettre à jour le moteur en ligne avant de distribuer le client. Les anciens moteurs transmettent encore tous les rôles. Tester sur deux téléphones la perte de connexion, le clavier, le bouton retour et le passage à la partie suivante.

Contrôles locaux sur D avec le scénario packages/local_host/tool/spirit_smoke.dart et les tests Flutter spirit_world_test.dart. Les captures simulées de la zone de carte et du panneau sont dans D:/Mordeviel_Unity/Mordeviel/Apercus/Esprits. Aucun déploiement.
