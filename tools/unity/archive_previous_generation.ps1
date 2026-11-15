param([switch]$Execute)
$ErrorActionPreference='Stop'
$workspaceRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$projectRelative='unity\SoireeDeMereGrand'
$archiveRelative='archives\soiree-de-mere-grand\2026-11-12-ancienne-generation'
$archiveRoot=[IO.Path]::GetFullPath((Join-Path $workspaceRoot $archiveRelative))
if(-not $archiveRoot.StartsWith($workspaceRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)){throw 'Archive outside workspace'}
if(Test-Path -LiteralPath $archiveRoot){throw 'Archive already exists; inspect before repeating'}
$items=[Collections.Generic.List[string]]::new()
$legacy=@('Assets\ImportedArt','Assets\Resources\Effects','Assets\Resources\GameArt','Assets\Resources\Maison','Assets\Resources\Sounds','Assets\Resources\Terrain',
 'Assets\QualityReview\Armes','Assets\QualityReview\LoupAplati','Assets\QualityReview\Metamorphoses','Assets\QualityReview\Pelerine','Assets\QualityReview\Personnages',
 'Assets\DomainePrototype.unity','Assets\CharacterCamouflage.shader','Assets\FireAtlas.shader','Assets\PondWater.shader','Assets\Scenery.shader',
 'Assets\Editor\CharacterTextureValidation.cs','Assets\Editor\FlattenedWolfReviewSetup.cs','Assets\Editor\GameArtImporter.cs',
 'Assets\Editor\PelerineReviewSetup.cs','Assets\Editor\ShawlMetamorphosisReview.cs','Assets\Editor\WeaponQualityValidation.cs')
foreach($project in @($projectRelative,'.tmp\flat-review-unity')){
    foreach($entry in $legacy){
        $relative=Join-Path $project $entry
        foreach($candidate in @($relative,($relative+'.meta'))){if(Test-Path -LiteralPath (Join-Path $workspaceRoot $candidate)){$items.Add($candidate)}}
    }
}
foreach($file in Get-ChildItem -LiteralPath (Join-Path $workspaceRoot ($projectRelative+'\ArtSource')) -File){$items.Add($projectRelative+'\ArtSource\'+$file.Name)}
$cache=$projectRelative+'\ArtSource\__pycache__';if(Test-Path -LiteralPath (Join-Path $workspaceRoot $cache)){$items.Add($cache)}
$records=[Collections.Generic.List[object]]::new()
foreach($relative in $items){
    $source=[IO.Path]::GetFullPath((Join-Path $workspaceRoot $relative))
    $destination=[IO.Path]::GetFullPath((Join-Path $archiveRoot $relative))
    if(-not $source.StartsWith($workspaceRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)){throw 'Source outside workspace'}
    if(-not $destination.StartsWith($archiveRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)){throw 'Destination outside archive'}
    $files=if((Get-Item -LiteralPath $source).PSIsContainer){@(Get-ChildItem -LiteralPath $source -File -Recurse)}else{@(Get-Item -LiteralPath $source)}
    foreach($file in $files){
        $records.Add([pscustomobject]@{source=$file.FullName.Substring($workspaceRoot.Length+1);bytes=$file.Length;sha256=(Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash})
    }
}
[pscustomobject]@{targets=$items.Count;files=$records.Count;bytes=($records|Measure-Object bytes -Sum).Sum;execute=[bool]$Execute}|ConvertTo-Json
if(-not $Execute){$items;exit 0}
New-Item -ItemType Directory -Path $archiveRoot|Out-Null
$configBackup=Join-Path $archiveRoot 'configuration-avant'
New-Item -ItemType Directory -Path $configBackup|Out-Null
Copy-Item -LiteralPath (Join-Path $workspaceRoot ($projectRelative+'\ProjectSettings\EditorBuildSettings.asset')) -Destination (Join-Path $configBackup 'EditorBuildSettings.asset')
Copy-Item -LiteralPath (Join-Path $workspaceRoot ($projectRelative+'\README.md')) -Destination (Join-Path $configBackup 'README.md')
foreach($relative in $items){
    $source=Join-Path $workspaceRoot $relative;$destination=Join-Path $archiveRoot $relative
    New-Item -ItemType Directory -Path (Split-Path $destination -Parent) -Force|Out-Null
    Move-Item -LiteralPath $source -Destination $destination
}
foreach($record in $records){
    $archived=Join-Path $archiveRoot $record.source
    if((Get-FileHash -LiteralPath $archived -Algorithm SHA256).Hash -ne $record.sha256){throw ('Hash mismatch: '+$record.source)}
}
$manifest=[pscustomobject]@{date='2026-11-12';reason='User requested archival of previous characters, maps and associated graphics; reusable runtime scripts retained';items=$records}
[IO.File]::WriteAllText((Join-Path $archiveRoot 'manifest.json'),($manifest|ConvertTo-Json -Depth 5),[Text.UTF8Encoding]::new($false))
'ARCHIVE_PREVIOUS_GENERATION_OK'
