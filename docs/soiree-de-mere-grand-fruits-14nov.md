# Fruits fournis — 14 novembre 2026

- Sources retrouvées dans le cache Unity Asset Store : `Simple Foods.unitypackage` et `Food FREE - Low Poly 3D Models Pack.unitypackage`.
- Fichiers originaux importés sans modifier leur géométrie, texture ou compression dans `unity/SoireeDeMereGrand/Assets/Simple Foods` et `Assets/ithappy/Food_Free`.
- Quatre préfabriqués placés dans la scène technique `Assets/Refonte/Essai_Rubine_Jouable.unity` : pomme rouge (1 cœur), pomme verte (½ cœur), avocat (½ cœur), pastèque (1 cœur). Ce placement sert à l'essai de cueillette ; la carte finale et ses arbres restent à construire.
- La sacoche s'ouvre avec `B` ou son bouton. Rubine s'immobilise pendant le menu, sa vie y est affichée, et manger un fruit remplit la vie jusqu'à six cœurs, dont trois cœurs supplémentaires. Le clip `Looking` sert provisoirement d'émote du menu en attendant celui annoncé par l'utilisateur.
- Contrôles ciblés Unity : `RUBINE_FRUITS_READY`, `RUBINE_FRUITS_VERIFIED`, `RUBINE_FRUIT_PLAY_VERIFIED`. Aperçu du monde Unity en cadrage portrait : `docs/design/soiree-de-mere-grand/fruits-unity-apercu-portrait.png`. Cet aperçu n'inclut pas l'UI Toolkit et ne valide pas le HUD Android.
- Les dix-huit FBX fournis pour Pèlerine sont copiés sans modification dans `Assets/Refonte/PelerineNouvelle/AnimationsFournies` ; import humanoïde vérifié, raccord aux actions encore à faire après validation de l'étape des fruits.
