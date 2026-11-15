# Animations sauvegardées avant remplacement de Rubine

12 novembre 2026. L'utilisateur va fournir une nouvelle Rubine 3D avec les os des mains et des doigts. Les mouvements de la Rubine actuelle sont conservés indépendamment de son maillage dans `unity/SoireeDeMereGrand/ArtSource/AnimationsSauvegardeesRubine/`.

- `Rubine_Animations_Pour_Nouveau_Modele.zip` : archive sans compression supplémentaire, 18 actions du FBX original exportées séparément, neuf FBX d'animations supplémentaires fournis sans modification, quatre essais d'interactions distincts et un essai de mouvement des mains ; `manifest.json` donne les noms, tailles, cadres, statuts et SHA-256.
- Les 18 fichiers de base (`Walking.fbx`, `Running.fbx`, `open_door.fbx`, etc.) contiennent le squelette d'origine de 32 os et les mouvements, sans maillage ni texture. Ils ont été exportés depuis `Meshy_AI_Little_Red_Riding_Hood_20261111_animated_mixamo_All_animation.fbx` sans modifier ce source.
- `AnimationsFournies/` : neuf FBX copiés à l'identique, avec vérification SHA-256. Ils ont leur propre squelette et demanderont un transfert vers la nouvelle Rubine.
- `EssaisInteractions/` : `Torche`, `Porte`, `Cachette_Tronc`, `Cachette_Herbes`. Ce sont des essais préparés dans Blender, pas des animations visuellement approuvées. La glissade animée abandonnée n'est pas dans le lot.
- `Rubine_Doigts_Prototype_2_Mains.fbx` : démonstration des doigts sur l'ancien rig modifié, avec 63 os au total. Elle servira de référence pour les commandes ; les os de la nouvelle Rubine pourront avoir d'autres noms et proportions.

Vérification : 18 actions retrouvées dans le FBX d'origine et exportées séparément (`RUBINE_ANIMATIONS_EXTRACTED 18`). Cinq exports représentatifs ont été réimportés dans Blender avec un seul squelette de 32 os et une action chacun. L'essai des mains a été réimporté avec 63 os et une action. L'archive contient 33 entrées et son intégrité ZIP est vérifiée (`RUBINE_MOTION_BUNDLE_OK`).

Au retour du nouveau modèle : examiner son rig et son échelle, transférer les mouvements corporels, raccorder les nouveaux os des doigts, puis vérifier à l'image les appuis, les contacts et les transitions avant de remplacer le prefab jouable. Les animations originales et les fichiers Blender précédents restent disponibles comme références.
