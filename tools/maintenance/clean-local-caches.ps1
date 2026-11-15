$ErrorActionPreference = 'Stop'
$freeBefore = (Get-PSDrive C).Free
$cutoff = (Get-Date).AddHours(-2)
$codeRunning = @(Get-Process Code -ErrorAction SilentlyContinue).Count -gt 0
$installers = @(Get-Process setup,vs_installer,vs_installershell,msiexec,WinRAR -ErrorAction SilentlyContinue)
$targets = @(
    @{Path='C:\Users\hp\AppData\Roaming\Code\Cache'; Temp=$false},
    @{Path='C:\Users\hp\AppData\Roaming\Code\CachedData'; Temp=$false},
    @{Path='C:\Users\hp\AppData\Roaming\Code\Code Cache'; Temp=$false},
    @{Path='C:\Users\hp\AppData\Roaming\Code\GPUCache'; Temp=$false},
    @{Path='C:\Users\hp\AppData\Local\Temp'; Temp=$true}
)
$results = @()
foreach ($target in $targets) {
    $root = [IO.Path]::GetFullPath($target.Path).TrimEnd('\')
    if (-not (Test-Path -LiteralPath $root -PathType Container)) { continue }
    $rootInfo = Get-Item -LiteralPath $root -Force
    if ($rootInfo.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Refusing linked root: $root" }
    $result = [ordered]@{Path=$root; DeletedBytes=[long]0; DeletedFiles=0; SkippedFiles=0; Status='Cleaned'}
    if ((-not $target.Temp -and $codeRunning) -or ($target.Temp -and $installers.Count -gt 0)) {
        $result.Status = 'Skipped: application or installer running'
        $results += [PSCustomObject]$result
        continue
    }
    $pending = [Collections.Generic.Stack[string]]::new()
    $pending.Push($root)
    while ($pending.Count -gt 0) {
        $folder = $pending.Pop()
        $children = @(Get-ChildItem -LiteralPath $folder -Force -ErrorAction SilentlyContinue)
        foreach ($entry in $children) {
            $resolved = [IO.Path]::GetFullPath($entry.FullName)
            if (-not $resolved.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Target escaped cleanup root' }
            if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) { continue }
            if ($entry.PSIsContainer) { $pending.Push($resolved); continue }
            if ($target.Temp -and $entry.LastWriteTime -ge $cutoff) { $result.SkippedFiles++; continue }
            try {
                # Leave files open in another application untouched.
                $probe = [IO.File]::Open($resolved,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::None)
                $probe.Dispose()
                $length = $entry.Length
                Remove-Item -LiteralPath $resolved -Force -ErrorAction Stop
                $result.DeletedBytes += $length
                $result.DeletedFiles++
            } catch { $result.SkippedFiles++ }
        }
    }
    $results += [PSCustomObject]$result
}
$report = [ordered]@{
    Time=(Get-Date).ToString('o')
    FreeBeforeBytes=$freeBefore
    FreeAfterBytes=(Get-PSDrive C).Free
    CodeRunning=$codeRunning
    InstallerProcesses=@($installers.ProcessName)
    Results=$results
}
$reportPath = 'C:\Users\hp\Documents\ChatGPT\Le loup\output\maintenance'
New-Item -ItemType Directory -Force -Path $reportPath | Out-Null
$json = $report | ConvertTo-Json -Depth 5
Set-Content -LiteralPath (Join-Path $reportPath 'cache-cleanup-report.json') -Value $json -Encoding utf8
$json
