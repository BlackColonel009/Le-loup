# Les premiers pas dans Mordeviel

## 0.4.7 — Accueil et ouverture à vérifier sur Android

La jauge suit le compteur XP cumulé affiché. Violet et rose jusqu’à 25 %, bleu au-delà et sous 50 %, vert dès 50 %, or dès 80 %. Le bouton Boutique reste fixe sur l’accueil uniquement. Son badge NEW est rouge et le sac oscille pendant 620 ms toutes les 12 secondes au premier plan, sauf réduction des animations.

Vérifier Défis, Boutique, Jouer et Découvrir les cartes sur petit écran. L’ouverture courte du chasseur utilise le [pack anglais](mordeviel-anglais.md) si opening.mp4 est disponible en anglais. La vidéo du sorcier reste distincte. Le [Monde des esprits](mordeviel-monde-des-esprits.md) est accessible depuis la carte après élimination définitive dans les salons compatibles.


## 16 décembre 2026 — La légende du sorcier

La vidéo locale `assets/branding/opening/sorcier.mp4` précède la visite du Sage. Le montage conserve le flux vidéo d'origine. Les quatre nouvelles prises proviennent de `tools/audio/create_intro_sorcier.py --take 1`. Relancer `tools/audio/score_intro.py` avec le chemin de FFmpeg pour refaire la bande-son.

La fin, « Passer » et « Entrer dans le village » activent la relecture en haut de l'accueil. Le retour système et les erreurs ne valident pas le visionnage. L'invité utilise les préférences locales. Une lecture terminée en invité peut être reprise comme acquise à la première connexion dans la même session. Déployer les routes GET et POST `/community/intro` avec le serveur pour synchroniser entre appareils.

Sept tests Flutter et un test API ciblé réussis. Écoute et lecture Android à valider avant les niveaux et titres.

## 1. Une entrée cinématique — premier rendu validé

Conserver l’intro, le hurlement, le logo et la voix « Bienvenue dans Mordeviel Legendary… Que la traque commence ». Prolonger l’entrée par une vue de la forêt et du village. Prévoir quelques yeux jaunes furtifs entre les arbres. Les commandes restent disponibles pendant les fondus.

## 2. Un village habité — première étape validée

L’heure locale du téléphone guide la lumière extérieure. Le matin doit rassurer, la nuit inquiéter. Animer le brouillard, la fumée des cheminées, les fenêtres et les lucioles. Revenir par moments à la table de jeu d’origine avec ses bougies et sa cheminée. Pour la suite, essayer une silhouette rare et des changements de météo. Respecter la réduction des animations.

## 3. Coffre de bienvenue — intégré localement

Nouveaux comptes vérifiés après mise à jour serveur, inscription classique ou Google. Le Sage présente le coffre en français ou anglais. Ouverture unique depuis l’accueil ou la bourse. 1 800 Lunes d’or, 2 500 Lunes de bronze et trois stickers aléatoires distincts parmi les récompenses non possédées hors sticker du défi de bienvenue, dans la limite du stock restant. Cadeau du Créateur et défi de bienvenue indépendants. Tests serveur et Flutter locaux, validation Android et déploiement en attente.

## 4. Une visite guidée — réalisée dans Flutter, validation visuelle en attente

Le profil `currentGuide` dans `apps/mordeviel/lib/design/village_guide.dart` regroupe nom, textes, proportions et image des quatre poses en grille 2 × 2. La visite apparaît une fois par installation après le hurlement d’accueil, y compris pour une installation existante lors de la première ouverture de cette mise à jour. La passer ou la terminer réserve les autres fenêtres de bienvenue au prochain lancement. Le bouton « Revoir la visite du village » reste disponible. Les salons, les cartes, la communauté et le retour à l’accueil sont proposés à la fin. Le choix des salons laisse le joueur sélectionner le Classique et confirmer sa participation.

Le Sage, l’Ancien du village en chibi, salue de la main. « Je suis le Sage, l’Ancien de ce village. Je connais chaque sentier de la forêt… mais j’ignore encore à qui faire confiance. Et toi, comment dois-je t’appeler ? » Utiliser le pseudo déjà connu si le joueur est connecté.

Prévoir quatre poses en pied (saluer, montrer, réfléchir, féliciter). Séparer le profil du guide, ses images par pose et ses textes du déroulement des étapes. Un autre personnage pourra reprendre la visite sans modifier la navigation. Proposer les règles, une première partie avec bots, la communauté ou l’exploration libre. Permettre de passer et de revoir la visite.

## 5. Accueil — intégré localement le 17 décembre 2026

Le bouton doré ouvre le jeu en ligne. Le mode local garde un accès direct. La carte de prestige des comptes connectés ouvre la galerie de titres. Le raccourci des défis reste fixe. Le fond animé, les murmures et la Soirée de Mère-grand sont conservés. Aperçus Flutter avec données de test dans D:/Mordeviel_Unity/Mordeviel/home-fr.png et home-en.png. Validation sur téléphone à venir.

## 6. Vie de la communauté — intégrée localement le 17 décembre 2026

Le résumé social fournit les places de salons publics accessibles hors salons quotidiens, les victoires village ou meute et les titres gagnés en partie publique sans bots. Les annonces de titres exigent des statistiques publiques. Les invitations indiquent le pseudo du MDJ public, le nombre de places et un bouton Rejoindre. Elles apparaissent dans la discussion communautaire par ordre chronologique et sur l’accueil sous les accès local et cartes. Toucher le corps de la bulle d’accueil ouvre la discussion. Après le choix de l’identité en jeu, le serveur vérifie la disponibilité via l’identifiant unique du salon avant de fournir le code. Les résultats de partie et titres restent anonymes. Les résultats expirent après dix minutes. Rotation toutes les 30 secondes au rafraîchissement du résumé. Sans nouvelle, la devise du jeu est affichée. Déploiement reporté à la demande du propriétaire.

## 7. Une histoire personnelle — progression intégrée localement le 16 décembre 2026

Le serveur calcule 100 XP par partie terminée et enregistrée, victoire ou défaite, avec ou sans bots, joueur ou MDJ. Le rapprochement des statistiques humaines, statistiques avec bots, défis admissibles et récompenses de partie utilise un identifiant de partie unique par compte. Seuls les historiques conservés et associés à ce compte sont récupérables. Les Lunes restent indépendantes.

Le passage au niveau suivant coûte 100 XP aux niveaux 1 à 10, puis 100 XP supplémentaires par tranche de dix niveaux. Le niveau plafonne à 100. Le profil conserve le total des XP. Le titre le plus élevé est équipé par défaut. Toucher la carte de prestige permet de choisir un titre acquis ou de réactiver la sélection automatique. La visibilité suit celle des statistiques sociales.

| Niveau | Parties cumulées | Titre | Trophée |
|---|---|---|---|
| 1 | 0 | Nouveau villageois | Cuivre |
| 5 | 4 | Habitant de Mordeviel | Bronze |
| 10 | 9 | Veilleur nocturne | Argent |
| 20 | 28 | Survivant de la pleine lune | Platine |
| 30 | 57 | Chasseur d’ombres | Or |
| 40 | 96 | Maître du mensonge | Or royal |
| 50 | 145 | Terreur du village | Rubis |
| 60 | 204 | Gardien des secrets | Émeraude |
| 75 | 312 | Seigneur de la nuit | Améthyste |
| 90 | 441 | Légende de Mordeviel | Diamant |
| 100 | 540 | Immortel de Mordeviel | Saphir |

Profils via GET /social/me et /social/profiles/{target}. Choix via POST /social/prestige avec tier égal au niveau du titre ou 0 pour le mode automatique. Galerie Flutter testée à 320 × 680. Validation Android et déploiement en attente. Le rôle favori, les exploits et l’historique détaillé restent des propositions.

### Cérémonie de prestige

Après la présentation des Lunes, le client demande une fois le résultat de progression de la partie via POST /social/prestige/events/{match_id}. Le serveur supprime cet événement à la lecture. Un incident réseau après consommation peut donc faire manquer la présentation, sans retirer les XP. Les parties historiques contribuent au niveau sans rejouer les cérémonies passées.

L’écran anime les XP puis montre le titre et le trophée lors d’un déblocage. Au premier passage à 100, un court hurlement, un carillon et la narration du Sage accompagnent le loup en saphir. Les parties suivantes affichent uniquement le gain. Le bouton Continuer permet de quitter la scène. Les réglages de narration, des effets et de réduction des animations sont pris en compte.

Aperçus de la scène Flutter en portrait sur D: avec montage audio séparé. L’écoute sur appareil Android reste à vérifier.

## 8. Les murmures du village — audio intégré localement

24 phrases par langue, 16 communes, 4 de jour (6 h à 18 h), 4 de nuit. Quatre timbres par langue à partir de trois voix Windows locales. Le script `tools/audio/village_whispers.ps1` régénère les pistes françaises intégrées et les versions anglaises sur D: avant reconstruction du pack.

Premier tirage après 45 à 90 secondes sans interaction. Délai de 3 à 5 minutes entre deux départs et 3 maximum par instance d’accueil. Les 14 dernières phrases sont exclues, ainsi que le dernier timbre. Historique et délai conservés localement. Interrupteur dans les réglages audio. Le toucher, le changement de langue, le passage en arrière-plan et la sortie de l’accueil interrompent la voix. Le décor conserve ses mouvements existants.

22 tests Flutter ciblés réussis, dont rotation sur 10 000 tirages, interruption au toucher et téléchargement hors ligne. Écoute Android en attente.
