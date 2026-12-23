# Shared settings for the isolated OPPO 3 build and its two publishers.
$oppo3Root='D:\Mordeviel_Unity\SoireeDeMereGrand\TestsTextures\OPPO3'
$oppo3Name='0.4.10'
$oppo3Code=10
function Get-Oppo3Delivery {
    if(!(Test-Path -LiteralPath "$oppo3Root\dernier.txt" -PathType Leaf)){throw "Aucune livraison OPPO 3 finalisee. Lancer Compiler_OPPO3.cmd avant publication."}
    $id=[IO.File]::ReadAllText("$oppo3Root\dernier.txt").Trim()
    if($id -cnotmatch '^clairiere-[0-9]{8}-[0-9]{6}-[0-9]{3}$'){throw 'Identifiant OPPO 3 invalide'}
    $dir="$oppo3Root\Livraisons\$id"
    $record=Get-Content -LiteralPath "$dir\oppo3.json" -Raw | ConvertFrom-Json
    $manifest=Get-Content -LiteralPath "$dir\pack.json" -Raw | ConvertFrom-Json
    if($record.pack -cne $id -or $manifest.version -cne $id -or $record.version -cne "$oppo3Name+$oppo3Code" -or
       $manifest.server -cne 'https://mordeviel.newtechnologiestg.com/content/meregrand' -or
       $manifest.compatibility -cnotmatch '^[a-f0-9]{64}$' -or !$manifest.parts.Count){throw 'Livraison OPPO 3 incoherente'}
    if((Get-FileHash -LiteralPath "$dir\Mordeviel-release.apk").Hash -ne $record.apk -or
       (Get-FileHash -LiteralPath "$dir\pack.json").Hash -ne $record.manifest){throw 'APK ou manifeste OPPO 3 modifie'}
    return $id
}
