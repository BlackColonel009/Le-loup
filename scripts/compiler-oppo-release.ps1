#requires -Version 7.0
param([switch]$Verifier,[switch]$Mordeviel)
$ErrorActionPreference='Stop'
$Profil='1K'
$workspace=Split-Path $PSScriptRoot -Parent
$run='D:\Mordeviel_Unity\SoireeDeMereGrand\TestsTextures\1K\20261213-144434-779'
$stage="$run\UnityProject"
$base='D:\MG1\ReleaseOPPO'
$delivery="$base\Livraisons"
$work='D:\Mordeviel_Unity\SoireeDeMereGrand\TestsTextures\ReleaseOPPO'
$essaiWork=$work
$essaiBase=$base
if($Mordeviel){
    $base='D:\MG1\Mordeviel'
    $delivery="$base\Livraisons"
    $work='D:\Mordeviel_Unity\Mordeviel\Release'
}
$app="$work\apps\mordeviel"
$exportRoot="$work\UnityAsLibrary"
$env:TEMP="$run\TempProcessus"
$env:TMP=$env:TEMP
$env:DOTNET_CLI_HOME=$env:TEMP
$env:MEREGRAND_PACK_SERVER='https://mordeviel.newtechnologiestg.com/content/meregrand'
$store="$base\Signature\oppo-tests.p12"
$aliasName='mordeviel-tests'
$subject='Mordeviel Tests'
$package='com.mordeviel.mordeviel.essai'
if($Mordeviel){
    $store="$base\Signature\mordeviel.p12"
    $aliasName='mordeviel'
    $subject='Mordeviel Release'
    $package='com.mordeviel.mordeviel'
    $version='clairiere-20261215-135536-716'
    $pinnedExport="$essaiWork\UnityAsLibrary\Unity-20261215-140353"
    $manifest=Get-Content "$essaiBase\Livraisons\$version\pack.json" -Raw | ConvertFrom-Json
    if($manifest.version -ne $version -or $manifest.server -ne $env:MEREGRAND_PACK_SERVER -or
       !(Test-Path "$pinnedExport\unityLibrary\src\main\assets") -or !(Test-Path "$pinnedExport\unityLibrary\build.gradle")){
       throw 'Export Unity ou pack Essai du 15 décembre indisponible.'
    }
}
$previous=@{}
function Set-ScopedFile($path,$value){
    $previous[$path]=[IO.File]::ReadAllBytes($path)
    [IO.File]::WriteAllText($path,$value)
}
function Replace-Once([string]$source,[string]$old,[string]$new){
    if(!$source.Contains($old) -or $source.IndexOf($old) -ne $source.LastIndexOf($old)){throw "Motif de release inattendu : $old"}
    return $source.Replace($old,$new)
}
$unityRoot = 'D:\Unity\Hub\Editor\6000.3.28f1\Editor'
$unity = Join-Path $unityRoot 'Unity.exe'
$storage = 'D:\Mordeviel_Unity\SoireeDeMereGrand'
$testRoot = Join-Path $storage 'TestsTextures'
$lock = $null
$unityProcess = $null
    $env:GRADLE_USER_HOME = 'D:\MG1\Gradle'
    $env:BEE_CACHE_DIRECTORY = Join-Path $run 'BeeCache'
    $env:UPM_CACHE_ROOT = Join-Path $run 'UpmCache'
    $env:PUB_CACHE = 'D:\Mordeviel_Unity\Mordeviel\Cache\Pub'
    $env:ANDROID_HOME = Join-Path $unityRoot 'Data\PlaybackEngines\AndroidPlayer\SDK'
    $env:ANDROID_SDK_ROOT = $env:ANDROID_HOME
    $env:ANDROID_NDK_HOME = Join-Path $unityRoot 'Data\PlaybackEngines\AndroidPlayer\NDK'
    $env:JAVA_HOME = Join-Path $unityRoot 'Data\PlaybackEngines\AndroidPlayer\OpenJDK'
    $env:MEREGRAND_TEST_TEXTURE_SIZE = if ($Profil -eq '1K') { '1024' } else { '2048' }

$env:MEREGRAND_TEST_OUTPUT=$work
$env:MORDEVIEL_ANDROID_BUILD_DIR="$work\FlutterBuild"
$env:MEREGRAND_INCLUDE_UNITY='1'
$env:JAVA_HOME=Join-Path $unityRoot 'Data\PlaybackEngines\AndroidPlayer\OpenJDK'
$env:PATH="$env:JAVA_HOME\bin;$env:PATH"
$tools="$env:ANDROID_HOME\build-tools\36.0.0"
$kt="$env:JAVA_HOME\bin\keytool.exe"
$lib="$stage\Assets\Editor\MereGrandAndroidLibraryBuild.cs"
$loader="$stage\Assets\MereGrandVisitPack.cs"
$builder="$stage\Assets\Editor\MereGrandVisitPackBuild.cs"
$gradleSrc="$workspace\apps\mordeviel\android\app\build.gradle.kts"
$template="$workspace\scripts\unity\MereGrandAndroidLibraryBuild.cs.template"
foreach($p in @($unity,$kt,$lib,$loader,$builder,$template,$gradleSrc,"$tools\apksigner.bat","$tools\aapt.exe","$stage\AndroidBuildScenes.txt","$stage\Assets\Editor\MereGrandPackTestTextures.cs","$env:PUB_CACHE\hosted\pub.dev\jni-1.1.0","$env:ANDROID_NDK_HOME",'C:\bibliotheque\flutter\bin\flutter.bat',"$workspace\gameplay_concept\COMPILATION_CHECKLIST.md")){
    if(!(Test-Path -LiteralPath $p)){throw "Absent : $p"}
}
foreach($path in @($stage,$base,$run,$env:TEMP,$env:GRADLE_USER_HOME,$env:PUB_CACHE,$env:BEE_CACHE_DIRECTORY,$env:UPM_CACHE_ROOT,$work,$app,$exportRoot,$delivery,$env:MORDEVIEL_ANDROID_BUILD_DIR,"$stage\Library","$stage\obj","$run\UnityProjectTemp","$base\Signature")){
    if(!$path.StartsWith('D:\')){throw $path}
    for($dir=[IO.DirectoryInfo]::new($path);$dir;$dir=$dir.Parent){
        if($dir.Exists -and $dir.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "Redirection inattendue : $dir"}
    }
}
$free=([IO.DriveInfo]::new('D')).AvailableFreeSpace
if($free -lt 45GB -and !$Mordeviel){throw '45 Gio libres requis sur D:'}
if($free -lt 10GB){throw 'Espace libre insuffisant sur D:'}
if(!$Mordeviel){
$loaderText=[IO.File]::ReadAllText($loader)
$loaderText=Replace-Once $loaderText 'manifest.server = "http://127.0.0.1:9";' 'manifest.server = ContentCatalog;'
$loaderText=$loaderText.Replace('MEREGRAND_TEST_LOCAL_ONLY','RELEASE_PINNED_MANIFEST')
if(!$loaderText.Contains($env:MEREGRAND_PACK_SERVER)){throw 'Adresse du catalogue incorrecte'}
$buildText=Replace-Once ([IO.File]::ReadAllText($builder)) 'BatchSourceBytes = 80L' 'BatchSourceBytes = 32L'
if(!$buildText.Contains('CheckOppoMedia();') -or !$buildText.Contains('HouseColours')){throw 'Contrôles médias et maison manquants'}
$exportCs=Replace-Once ([IO.File]::ReadAllText($template)) 'BuildOptions.Development | BuildOptions.DetailedBuildReport' 'BuildOptions.DetailedBuildReport'
$exportCs=Replace-Once $exportCs 'D:\Mordeviel_Unity\SoireeDeMereGrand\Builds\Android\UnityAsLibrary' $exportRoot
}
$releaseBlock=@'
    signingConfigs {
        create("oppoRelease") {
            storeFile = file(System.getenv("OPPO_STORE"))
            storePassword = System.getenv("OPPO_PASSWORD")
            keyAlias = "mordeviel-tests"
            keyPassword = System.getenv("OPPO_PASSWORD")
            storeType = "PKCS12"
        }
    }
    buildTypes {
        release {
            applicationIdSuffix = ".essai"
            isDebuggable = false
            isMinifyEnabled = false
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("oppoRelease")
        }
    }
'@
if($Mordeviel){
    $releaseBlock=$releaseBlock.Replace('applicationIdSuffix = ".essai"','').Replace('mordeviel-tests',$aliasName)
}
$g=[IO.File]::ReadAllText($gradleSrc)
$g=[regex]::Replace($g,'(?s)    buildTypes \{\s+release \{[^{}]*\}\s*\}',$releaseBlock)
if(!$g.Contains('signingConfigs.getByName("oppoRelease")') -or $g.Contains('signingConfigs.getByName("debug")')){throw 'Signature release non configurée'}
if($Verifier){Write-Host ("Précontrôle OK. D: {0:N1} Gio. Cible $package" -f ($free/1GB));return}
New-Item -ItemType Directory -Force -Path $testRoot | Out-Null
try {
    Write-Host "Attente du verrou de compilation partagé : $Profil"
    while (!$lock) {
        try { $lock = [IO.File]::Open((Join-Path $testRoot 'compilation.lock'), [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None) }
        catch [IO.IOException] { Start-Sleep -Seconds 5 }
    }
    if (Get-Process Unity,bee_backend,il2cpp -ErrorAction SilentlyContinue) { throw 'Fermer Unity et attendre la fin des autres compilations avant ce test.' }

    foreach($p in @($work,$app,$delivery,$env:TEMP,"$base\Signature","$work\packages")){New-Item -ItemType Directory -Path $p -Force|Out-Null}
    $env:OPPO_STORE=$store
    $newKey=!(Test-Path -LiteralPath $store)
    if($Mordeviel -and $newKey){
        Write-Host "Si Mordeviel est déjà distribué, rétablir sa clé de signature existante dans $store avant de poursuivre."
        if((Read-Host 'Pour créer une nouvelle identité de signature, saisir NOUVELLE') -cne 'NOUVELLE'){throw 'Création annulée'}
    }
    $env:OPPO_PASSWORD=Read-Host "Mot de passe de signature $subject (12 caractères ASCII minimum, à conserver)" -MaskInput
    if($env:OPPO_PASSWORD -notmatch '^[ -~]{12,}$'){throw 'Mot de passe invalide'}
    if($newKey){
        if((Test-Path "$base\dernier.txt")){throw 'Clé manquante. Rétablir la clé de test précédente.'}
        if((Read-Host 'Confirmer le nouveau mot de passe' -MaskInput) -cne $env:OPPO_PASSWORD){throw 'Mots de passe différents'}
        & $kt -genkeypair -alias $aliasName -keyalg RSA -keysize 3072 -validity 10000 -storetype PKCS12 -keystore $store -storepass:env OPPO_PASSWORD -dname "CN=$subject"
        if($LASTEXITCODE){throw 'Création de clé impossible'}
    }
    & $kt -list -alias $aliasName -keystore $store -storetype PKCS12 -storepass:env OPPO_PASSWORD |Out-Null
    if($LASTEXITCODE){throw 'Clé ou mot de passe invalide'}
    $pw=$env:OPPO_PASSWORD
    Remove-Item Env:OPPO_PASSWORD
    if($Mordeviel){
        New-Item -ItemType Directory -Force -Path $exportRoot | Out-Null
        [IO.File]::WriteAllText("$exportRoot\current.txt",$pinnedExport)
    }else{
    Set-ScopedFile $loader $loaderText
    Set-ScopedFile $builder $buildText
    Set-ScopedFile $lib $exportCs
    function Invoke-TestUnity([string]$method,[string]$name,[string]$marker) {
        $projectTemp = Join-Path $stage 'Temp'
        $tempTarget = Join-Path $run 'UnityProjectTemp'
        New-Item -ItemType Directory -Force -Path $tempTarget | Out-Null
        if (!(Test-Path -LiteralPath $projectTemp)) { New-Item -ItemType Junction -Path $projectTemp -Target $tempTarget | Out-Null }
        $tempItem = Get-Item -LiteralPath $projectTemp -Force
        if ($tempItem.LinkType -ne 'Junction' -or [IO.Path]::GetFullPath($tempItem.Target) -ne [IO.Path]::GetFullPath($tempTarget)) { throw 'Jonction Temp Unity inattendue.' }
        $log = Join-Path $work ($name + '.log')
        $script:unityProcess = Start-Process -FilePath $unity -WindowStyle Hidden -PassThru -ArgumentList @('-batchmode','-nographics','-projectPath',('"'+$stage+'"'),'-buildTarget','Android','-executeMethod',$method,'-logFile',('"'+$log+'"'),'-giCustomCacheLocation',('"'+(Join-Path $run 'GiCache')+'"'))
        $proc = $script:unityProcess
        while (!$proc.WaitForExit(5000)) {
            if (([IO.DriveInfo]::new('D')).AvailableFreeSpace -lt 10GB) { Stop-Process -Id $proc.Id -Force; throw 'Arrêt du test : moins de 10 Gio libres sur D:.' }
        }
        if ($proc.ExitCode -ne 0 -or !(Select-String -LiteralPath $log -SimpleMatch $marker -Quiet)) { throw "Étape Unity échouée : $log" }
    }

    $packRoot="$work\PacksVisite"
    $old=@(Get-ChildItem $packRoot -Directory -ErrorAction SilentlyContinue|ForEach-Object Name)
    Invoke-TestUnity 'MereGrandPackTestTextures.Build' 'pack' 'MEREGRAND_ANDROID_PACK_BATCH_OK'
    $fresh=@(Get-ChildItem $packRoot -Directory |Where-Object {$_.Name -notin $old -and (Test-Path "$($_.FullName)\pack.json")})
    if($fresh.Count -ne 1){throw 'Nouveau pack introuvable ou ambigu'}
    $pack=$fresh[0]
    $manifest = Get-Content -LiteralPath (Join-Path $pack.FullName 'pack.json') -Raw | ConvertFrom-Json
    if ($manifest.version -ne $pack.Name) { throw 'La version du manifeste ne correspond pas au dossier du pack.' }
    if($manifest.server -ne $env:MEREGRAND_PACK_SERVER -or $manifest.version -notmatch '^clairiere-\d{8}-\d{6}-\d{3}$'){throw 'Manifeste non publiable'}
    $env:MEREGRAND_UNITY_PACK_DIR = $pack.FullName
    Write-Host 'Export Unity de test...'
    Invoke-TestUnity 'MereGrandAndroidLibraryBuild.Export' 'export' 'MEREGRAND_UNITY_LIBRARY_OK'
    }
    Write-Host 'Copie isolée de Mordeviel sur D:...'
    & robocopy.exe (Join-Path $workspace 'apps\mordeviel') $app /E /XJ /XD build .dart_tool .git .tmp /R:1 /W:1 /NFL /NDL /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copie Flutter échouée : $LASTEXITCODE" }
    & robocopy.exe (Join-Path $workspace 'packages\local_host') (Join-Path $work 'packages\local_host') /E /XJ /XD build .dart_tool .git /R:1 /W:1 /NFL /NDL /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copie du module local échouée : $LASTEXITCODE" }
    $appGradle = Join-Path $app 'android\app\build.gradle.kts'
    $gradleText = $g
    $ndkSetting = 'ndkVersion = "27.2.12479018"' + "`n    " + 'ndkPath = "D:/Unity/Hub/Editor/6000.3.28f1/Editor/Data/PlaybackEngines/AndroidPlayer/NDK"'
    if ($gradleText.Contains('ndkVersion = flutter.ndkVersion')) {
        $gradleText = $gradleText.Replace('ndkVersion = flutter.ndkVersion', $ndkSetting)
    } elseif (!$gradleText.Contains($ndkSetting)) { throw 'Réglage NDK Flutter introuvable ou inattendu.' }
    [IO.File]::WriteAllText($appGradle, $gradleText, [Text.UTF8Encoding]::new($false))
    # The installed Unity NDK is also needed by the native JNI dependency.
    # Change a test-local copy only, leaving the shared Pub cache untouched.
    $jniSource = Join-Path $env:PUB_CACHE 'hosted\pub.dev\jni-1.1.0'
    if (!(Test-Path -LiteralPath (Join-Path $jniSource 'android\build.gradle'))) { throw 'Plugin JNI 1.1.0 introuvable dans le cache Pub.' }
    $jniCopy = Join-Path $work 'packages\jni'
    & robocopy.exe $jniSource $jniCopy /E /XJ /R:1 /W:1 /NFL /NDL /NP |Out-Null
    if($LASTEXITCODE -ge 8){throw 'Copie JNI échouée'}
    $jniGradle = Join-Path $jniCopy 'android\build.gradle'
    $jniText = [IO.File]::ReadAllText($jniGradle)
    if ($jniText.Contains('ndkVersion = flutter.ndkVersion')) {
        $jniText = $jniText.Replace('ndkVersion = flutter.ndkVersion', $ndkSetting)
    } elseif (!$jniText.Contains($ndkSetting)) { throw 'Réglage NDK JNI inattendu.' }
    [IO.File]::WriteAllText($jniGradle, $jniText, [Text.UTF8Encoding]::new($false))
    $overrides = Join-Path $app 'pubspec_overrides.yaml'
    $overrideText = "dependency_overrides:`n  jni:`n    path: ../../packages/jni`n"
    if (Test-Path -LiteralPath $overrides) {
        if ([IO.File]::ReadAllText($overrides) -ne $overrideText) { throw 'Le fichier pubspec_overrides.yaml existant a un contenu différent.' }
    } else { [IO.File]::WriteAllText($overrides, $overrideText, [Text.UTF8Encoding]::new($false)) }
    $settings = Join-Path $app 'android\settings.gradle.kts'
    $text = Get-Content -LiteralPath $settings -Raw
    $oldPointer = 'D:/Mordeviel_Unity/SoireeDeMereGrand/Builds/Android/UnityAsLibrary/current.txt'
    $newPointer = (Join-Path $exportRoot 'current.txt') -replace '\\','/'
    if ($text.Contains($oldPointer)) {
        $text.Replace($oldPointer, $newPointer) | Set-Content -LiteralPath $settings -Encoding UTF8
    } elseif (!$text.Contains($newPointer)) { throw 'Pointeur Unity Flutter introuvable ou inattendu.' }
    New-Item -ItemType Directory -Path $env:MORDEVIEL_ANDROID_BUILD_DIR -Force | Out-Null
    $buildLink = Join-Path $app 'build'
    if (Test-Path -LiteralPath $buildLink) {
        $linkItem = Get-Item -LiteralPath $buildLink -Force
        if (!($linkItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            [IO.Path]::GetFullPath($linkItem.Target) -ne [IO.Path]::GetFullPath($env:MORDEVIEL_ANDROID_BUILD_DIR)) {
            throw "Destination build Flutter inattendue : $buildLink"
        }
    } else { New-Item -ItemType Junction -Path $buildLink -Target $env:MORDEVIEL_ANDROID_BUILD_DIR | Out-Null }

    $xml="$app\android\app\src\main\AndroidManifest.xml"
    if(!$Mordeviel){[IO.File]::WriteAllText($xml,([IO.File]::ReadAllText($xml).Replace('android:label="Mordeviel"','android:label="Mordeviel Essai"')))}
    if(!(Test-Path "$exportRoot\current.txt")){throw 'Export Unity absent'}
    $env:OPPO_PASSWORD=$pw
    Push-Location $app
    try {
        & 'C:\bibliotheque\flutter\bin\flutter.bat' build apk --release --target-platform android-arm64
        if($LASTEXITCODE){throw "Build release échoué : $LASTEXITCODE"}
    } finally {Pop-Location;Remove-Item Env:OPPO_PASSWORD -ErrorAction SilentlyContinue}
    $apk="$env:MORDEVIEL_ANDROID_BUILD_DIR\app\outputs\flutter-apk\app-release.apk"
    $check=& "$tools\apksigner.bat" verify --print-certs $apk
    if($LASTEXITCODE -or !($check -match "CN=$subject") -or ($check -match 'Android Debug')){throw 'Signature release invalide'}
    $badging=& "$tools\aapt.exe" dump badging $apk
    if($LASTEXITCODE -or ($badging -match 'application-debuggable') -or !($badging -match "package: name='$([regex]::Escape($package))'")){throw 'Identité ou indicateur debug inattendu'}
    if($Mordeviel){
        Copy-Item -LiteralPath $apk -Destination "$delivery\Mordeviel-release.apk"
        [IO.File]::WriteAllText("$base\dernier.txt",$version)
        Write-Host "APK release : $delivery\Mordeviel-release.apk | Pack existant : $version"
        return
    }
    $version=$manifest.version
    $dest="$delivery\$version"
    New-Item -ItemType Directory -Path $dest|Out-Null
    Copy-Item -LiteralPath $apk -Destination "$dest\Mordeviel-Essai-release.apk"
    Copy-Item -LiteralPath "$packRoot\$version\pack.json" -Destination "$dest\pack.json"
    $checks=foreach($part in $manifest.parts){
        if($part.name -notmatch '^[\w./ ()-]+$' -or $part.name -match '(^/|\.\.)'){throw $part.name}
        $local=Join-Path $pack.FullName $part.name
        if((Get-Item -LiteralPath $local).Length -ne $part.bytes -or (Get-FileHash -LiteralPath $local).Hash -ne $part.sha256){throw "Partie incorrecte $($part.name)"}
        "$($part.sha256.ToLowerInvariant())  $($part.name)"
    }
    $checks+= "$((Get-FileHash "$dest\pack.json").Hash.ToLowerInvariant())  pack.json"
    [IO.File]::WriteAllText("$dest\SHA256SUMS",($checks -join [char]10)+[char]10)
    $list=@('pack.json')+@($manifest.parts.name)
    [IO.File]::WriteAllText("$dest\parts.txt",($list -join [char]10)+[char]10)
    $archive="$dest\pack.tar.candidate"
    Remove-Item -LiteralPath $archive -Force -ErrorAction SilentlyContinue
    & tar.exe -cf $archive -C $pack.FullName -T "$dest\parts.txt"
    if($LASTEXITCODE){throw 'Archivage des parties incomplet'}
    & tar.exe -rf $archive -C $dest SHA256SUMS
    if($LASTEXITCODE){throw 'Ajout des sommes de contrôle incomplet'}
    $actual=@(& tar.exe -tf $archive)
    if($LASTEXITCODE -or (Compare-Object ($list+@('SHA256SUMS')) $actual)){throw 'Archive incomplète'}
    $verify=Join-Path $dest ('.verification-'+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $verify | Out-Null
    & tar.exe -xf $archive -C $verify
    if($LASTEXITCODE){throw 'Extraction de vérification impossible'}
    if((Get-FileHash (Join-Path $verify 'pack.json')).Hash -ne (Get-FileHash "$dest\pack.json").Hash){throw 'Manifeste archive altere'}
    foreach($part in $manifest.parts){
        if((Get-FileHash (Join-Path $verify $part.name)).Hash -ne $part.sha256){throw "Donnee archive alteree : $($part.name)"}
    }
    if((Get-FileHash (Join-Path $verify 'SHA256SUMS')).Hash -ne (Get-FileHash "$dest\SHA256SUMS").Hash){throw 'SHA256SUMS archive altere'}
    Remove-Item -LiteralPath $verify -Recurse -Force
    Move-Item -LiteralPath $archive -Destination "$dest\pack.tar" -Force
    $pointer=Join-Path $base 'dernier.txt'
    $pointerTemp="$pointer.tmp"
    [IO.File]::WriteAllText($pointerTemp,$version,[Text.UTF8Encoding]::new($false))
    Move-Item -LiteralPath $pointerTemp -Destination $pointer -Force
    Write-Host "Livraison vérifiée : $dest | $($manifest.parts.Count) parties"
} finally {
    Remove-Item Env:OPPO_PASSWORD -ErrorAction SilentlyContinue
    $pw=$null
    if($unityProcess -and !$unityProcess.HasExited){Stop-Process -Id $unityProcess.Id -Force;$unityProcess.WaitForExit()}
    foreach($path in $previous.Keys){[IO.File]::WriteAllBytes($path,$previous[$path])}
    if($lock){$lock.Dispose()}
}
