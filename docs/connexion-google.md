# Connexion Google sur Android — 16 décembre 2026

Le bouton « Continuer avec Google » ouvre le sélecteur Google du téléphone.

- Nouveau joueur — choisir un pseudo unique de 2 à 24 caractères et confirmer un mot de passe Mordeviel de 8 à 128 caractères. Annuler avant validation ne crée aucun profil. Pour une adresse externe à Gmail sans domaine Google Workspace attesté, confirmer aussi le code reçu par e-mail.
- Compte existant — à la première association avec la même adresse vérifiée, confirmer le mot de passe Mordeviel. Le changement d’adresse dans le profil supprime l’association.
- Connexions suivantes — Google ou pseudo et mot de passe donnent accès au même profil. L’inscription classique reste disponible.

## Activation

Projet Google Cloud dédié `mordeviel-517908`. Le client Web public à utiliser sur Contabo est

```dotenv
MORDEVIEL_GOOGLE_WEB_CLIENT_ID=696242444754-uer42gclkrukhuvn84tj1n4u22old5ev.apps.googleusercontent.com
```

1. Dans Google Cloud, configurer le consentement Google Auth Platform. En mode test, ajouter les adresses des testeurs.
2. Créer un client OAuth Android pour `com.mordeviel.mordeviel` avec le SHA-1 du certificat qui signe l’APK installé. Pour Essai, utiliser un client distinct avec le suffixe `.essai` et son propre SHA-1. Pour Google Play, enregistrer aussi le certificat de signature de l’application fourni par Play.
3. Créer un client OAuth de type **Application Web** dans le même projet. Dans `/var/www/Le-loup/backend/.env`, renseigner `MORDEVIEL_GOOGLE_WEB_CLIENT_ID` avec son identifiant public en `.apps.googleusercontent.com`. Aucun secret OAuth dans l’APK.
4. Après déploiement des sources, sauvegarder la base de la communauté puis installer les dépendances et redémarrer le service.

```bash
cd /var/www/Le-loup/backend
venv/bin/python -m pip install -e .
sudo systemctl restart legendeofwolf.service
curl -fsS http://127.0.0.1:8090/community/google/config
```

5. Recompiler l’APK avec `.\Compiler_Mordeviel_Android.cmd -Release`. Le pack Unity reste inchangé. Pour lire le SHA-1 depuis cet APK dans PowerShell :

```powershell
$android = 'D:\Unity\Hub\Editor\6000.3.28f1\Editor\Data\PlaybackEngines\AndroidPlayer'
$env:JAVA_HOME = "$android\OpenJDK"
& "$android\SDK\build-tools\36.0.0\apksigner.bat" verify --print-certs 'D:\MG1\Mordeviel\Livraisons\Mordeviel-release.apk'
```

Relever la ligne « certificate SHA-1 digest » pour le client Android.

## Validation

Le 16 décembre 2026, la route publique `/community/google/config` a renvoyé HTTP 200 avec le bon identifiant Web sur Contabo. Ce contrôle confirme la configuration chargée. Il reste à tester un vrai jeton Google avec la version Android 0.4.5+5.

Trois tests API réussis avec identité Google simulée, dont l’inscription et la reconnexion par les deux méthodes. Vérification réelle du jeton, sélecteur Android, annulation, association initiale, reconnexion et conservation du profil à contrôler sur téléphone après configuration.
