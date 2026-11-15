# Rubine : nage et franchissement des cadavres — 13 novembre 2026

## Version de cape préservée

La cape que l'utilisateur apprécie a été copiée avant tout nouvel essai dans `archives/soiree-de-mere-grand/2026-11-13-cape-validee-avant-repos/` avec les sommes SHA-256. L'essai de renfort pour les petits trous au repos donnait des croisements visibles ; il n'a pas été intégré. La scène jouable conserve `Rubine_Cape_Fermee.fbx`. La réparation et la pose de pièges avec `dig` sont inchangées.

## Nage

Le clip `swim` du FBX animé de la nouvelle Rubine est raccordé au contrôleur. La zone d'eau technique dans `Assets/Refonte/Essai_Rubine_Jouable.unity` déclenche et arrête automatiquement la nage ; l'analogue continue à diriger Rubine à vitesse réduite. La torche s'éteint à l'entrée dans l'eau. La surface translucide `Assets/Refonte/EauEssai.shader` sert uniquement à tester le mouvement, pas de décor définitif.

Contrôle visuel : `output/previews/personnages-refonte/rubine/nage-unity/nage-022.png` et `nage-045.png` dans Unity. `output/previews/personnages-refonte/rubine/nage/rubine-nage-blender.avi` contient 32 images de l'action fournie réellement rendues et relues dans Blender.

## Franchissement

Les GLB originaux `OS de Rubine.glb`, `Rubine en décomposition.glb` et `charognards.glb` ont été copiés sans modification depuis `C:/Users/hp/Downloads/new perso/die` vers `ArtSource/RefonteEnvironnement/Die/`. Les deux corps couchés sont exportés en FBX dérivés dans `Assets/Refonte/Die/` ; les JPEG et PNG de 4096 × 4096 ont été extraits à l'octet, sans réencodage. Aucun allègement géométrique ou compression de texture n'a été appliqué. `charognards.glb` reste une source, sans apparition dans l'essai.

Dans la scène d'essai, les deux corps ont un volume de collision qui bloque le passage ordinaire. Près de l'un d'eux, **Espace** ou le bouton **Franchir** déclenche le clip fourni `JumpingUp` avec une trajectoire horizontale et une arche calculée selon la hauteur réelle du corps. La cape se soulève durant ce geste. Le contrôle revient après l'atterrissage. La vidéo `output/previews/personnages-refonte/rubine/franchissement/rubine-franchissement-unity.avi` montre 25 images capturées dans Unity ; elle n'est pas présentée comme un rendu Blender. Les captures `saut-0-012.png` et `saut-1-012.png` montrent le passage au-dessus de chaque corps.

## Vérifications et état

- `RUBINE_SWIM_OK` : clip actif, déplacement à l'analogue, sortie de l'eau, torche éteinte.
- `RUBINE_VAULT_OK corpses=2` : sommet à 0,781 m au-dessus du corps de 0,543 m ; sommet à 0,718 m au-dessus des os de 0,214 m ; atterrissages de l'autre côté, contrôleur réactivé.
- `RUBINE_WORK_OK`, `RUBINE_PLAYABLE_VERIFY_OK`, `RUBINE_CAPE_MOTION_OK` et `NEW_RUBINE_ACTIONS_OK` : réparation, pièges, locomotion, torche et transport inchangés dans les contrôles.
- `RUBINE_WINDOWS_BUILD_OK` : `output/builds/Rubine-Essai/Rubine-Essai.exe` actualisé.

La mare est un repère d'essai ; le franchissement utilise une trajectoire associée au clip de saut fourni. La réaction à un choc sans saut et les décors définitifs ne font pas partie de cette étape. **Statut : résultat jouable à valider visuellement avant la suite.**
