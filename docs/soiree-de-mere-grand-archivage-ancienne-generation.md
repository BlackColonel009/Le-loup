# Archivage de l’ancienne génération — 12 novembre 2026

Demande : retirer les anciens personnages, cartes et ressources associées de Unity actif ; garder les scripts de pièges et autres règles pour les adapter aux nouvelles ressources.

## Archive récupérable

`archives/soiree-de-mere-grand/2026-11-12-ancienne-generation`, hors `Assets` et hors du projet Unity. Aucun fichier supprimé. 1 351 fichiers déplacés, 3 473 283 506 octets, copie de test incluse. `manifest.json` contient les chemins d’origine, tailles et SHA-256 ; chaque fichier déplacé a été vérifié après déplacement. Les fichiers `.meta` préservent les GUID et associations de l’ancienne génération.

Les configurations précédentes sont copiées sous `configuration-avant` : README, scènes de build et dernière scène ouverte. La restauration reste manuelle et ne doit pas être effectuée pendant la refonte sans demande explicite.

## Déplacé hors du projet actif

- `Assets/ImportedArt` : anciens modèles, matériaux et textures.
- `Assets/Resources/GameArt`, `Maison`, `Terrain`, `Effects`, `Sounds` : anciens prefabs, carte, effets et sons associés.
- `Assets/QualityReview/Armes`, `LoupAplati`, `Metamorphoses`, `Pelerine`, `Personnages` : anciennes scènes et assets graphiques de validation.
- `Assets/DomainePrototype.unity` et son `.meta` : ancienne scène de carte.
- Anciens shaders graphiques `CharacterCamouflage`, `FireAtlas`, `PondWater`, `Scenery`.
- Générateurs et menus des anciennes validations : `CharacterTextureValidation`, `FlattenedWolfReviewSetup`, `GameArtImporter`, `PelerineReviewSetup`, `ShawlMetamorphosisReview`, `WeaponQualityValidation`.
- Tous les anciens fichiers directement sous `ArtSource` : Blender, sauvegardes `.blend1`, scripts de génération de ces anciens graphismes et cache Python. Les dossiers de nouvelles livraisons restent en place.
- Mêmes anciens dossiers dans `.tmp/flat-review-unity/Assets`, afin que la copie de test ne puisse pas les réintroduire.

## Conservé

- Scripts runtime de gameplay dans `Assets`, dont toute la classe partielle `DomainePrototype` : pièges, portes, cachettes, dégâts, pouvoirs, endurance, etc. Ils ne sont pas instanciés dans la scène vide. Certains contiennent encore l’ancien assemblage procédural ; seule leur logique doit être réutilisée, pas leurs appels de construction de carte.
- `LocalLobby` et les scripts réseau/contrôles utiles.
- `ArtSource/RefontePersonnages` : nouvelles ressources, Rubine et animations fournies.
- `ArtSource/InteractionsRubine` : nouvelles torche et troncs GLB copiés, préparations séparées.
- `Assets/QualityReview/RubineLocomotion`, `RubineMoods`, `RubineInteractions` : travail de la nouvelle génération. L’étude d’interactions demeure rejetée ; son existence ne vaut pas validation.
- `HomeUI` et `QualityReview/Interface` : accueil/salon récents, distincts des anciennes cartes.
- Shaders communs de rendu PBR et composition utilisés par la nouvelle Rubine : code technique conservé.
- Sources originales fournies dans Downloads : inchangées.

## Démarrage et vérification

Scène de départ et de build : `Assets/Refonte/Travail_Refonte.unity`. Elle contient seulement caméra et lumière techniques, aucun décor ni personnage. Le générateur d’ancien Domaine n’y est pas présent.

Menu `Mère-grand → Refonte → Scène de travail vide`, créé par `Assets/Editor/RefonteWorkspaceSetup.cs`. La scène vérifiée dans une copie isolée est recopiée dans le projet principal. Les réglages de build et la dernière scène ouverte du projet principal pointent vers cette scène.

Unity a compilé et terminé avec le code 0 : journal `.tmp/refonte-archive-check.log`, marqueur `REFONTE_ARCHIVE_CHECK_OK emptyScene=True oldAssets=False gameplayScriptsPreserved=True`. Aperçu réel vérifié : `output/previews/refonte/scene-vide-apres-archive.png`.

## Fichiers de suivi modifiés

`AGENTS.md`, `idée_codex.md`, `unity/SoireeDeMereGrand/README.md`, `ProjectSettings/EditorBuildSettings.asset`, `Library/LastSceneManagerSetup.txt`, ce document. Script d’archivage contrôlé : `tools/unity/archive_previous_generation.ps1` (refuse de réexécuter sur une archive existante).
