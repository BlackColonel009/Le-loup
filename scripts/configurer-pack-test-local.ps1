param([Parameter(Mandatory=$true)][string]$Stage)
$ErrorActionPreference = 'Stop'
$root = 'D:\Mordeviel_Unity\SoireeDeMereGrand\'
$stagePath = [IO.Path]::GetFullPath($Stage).TrimEnd('\')
if (!$stagePath.StartsWith($root, [StringComparison]::OrdinalIgnoreCase) -or !(Test-Path -LiteralPath (Join-Path $stagePath 'AndroidBuildScenes.txt') -PathType Leaf)) { throw 'Projet Android de test sur D: introuvable.' }
$source = Join-Path $stagePath 'Assets\MereGrandVisitPack.cs'
if (!(Test-Path -LiteralPath $source -PathType Leaf)) { throw 'Code de chargement du pack absent.' }
$text = [IO.File]::ReadAllText($source)
if ($text.Contains('MEREGRAND_TEST_LOCAL_ONLY')) { Write-Host 'Chargement local deja configure.'; return }
$pattern = '(?s)        var fallback = JsonUtility\.FromJson<MereGrandVisitPackManifest>\(embeddedJson\);.*?        if \(!ValidManifest\(manifest\)\) manifest = fallback;'
$matches = [regex]::Matches($text, $pattern)
if ($matches.Count -ne 1) { throw 'Chargement du manifeste inattendu ; aucune modification.' }
$replacement = @'
        // MEREGRAND_TEST_LOCAL_ONLY : le manifeste du pack de test est embarque dans cet APK.
        manifest = JsonUtility.FromJson<MereGrandVisitPackManifest>(embeddedJson);
        yield return null;
'@
$updated = [regex]::Replace($text, $pattern, [System.Text.RegularExpressions.MatchEvaluator]{ param($m) $replacement }, 1)
$production = '        manifest.server = ContentCatalog;'
if (([regex]::Matches($updated, [regex]::Escape($production))).Count -ne 1) { throw 'Affectation serveur inattendue ; aucune modification.' }
$updated = $updated.Replace($production, '        manifest.server = "http://127.0.0.1:9"; // Pack absent : ne jamais utiliser le serveur de production.')
[IO.File]::WriteAllText($source, $updated, [Text.UTF8Encoding]::new($false))
Write-Host 'APK de test configure pour le manifeste embarque et le pack copie sur le telephone.'
