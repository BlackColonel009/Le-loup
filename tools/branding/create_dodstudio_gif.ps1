Add-Type -AssemblyName System.Drawing

$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$folder = Join-Path $root 'output/previews/dodstudio'
$paths = @(Get-ChildItem -LiteralPath (Join-Path $folder 'frames') -Filter 'frame-*.png' -File | Sort-Object Name | Select-Object -ExpandProperty FullName)
if ($paths.Count -ne 47) { throw "47 images attendues, $($paths.Count) trouvées." }
$output = Join-Path $folder 'presentation-dodstudio.gif'
$codec = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -EQ 'image/gif'
$flag = [Drawing.Imaging.Encoder]::SaveFlag
$parameters = [Drawing.Imaging.EncoderParameters]::new(1)
$first = [Drawing.Bitmap]::new($paths[0])
try {
    $delays = [byte[]]::new(4 * $paths.Count)
    for ($i = 0; $i -lt $paths.Count; $i++) {
        [BitConverter]::GetBytes([int]17).CopyTo($delays, $i * 4)
    }
    $timing = [System.Runtime.Serialization.FormatterServices]::GetUninitializedObject([Drawing.Imaging.PropertyItem])
    $timing.Id = 0x5100
    $timing.Type = 4
    $timing.Len = $delays.Length
    $timing.Value = $delays
    $first.SetPropertyItem($timing)
    $loop = [System.Runtime.Serialization.FormatterServices]::GetUninitializedObject([Drawing.Imaging.PropertyItem])
    $loop.Id = 0x5101
    $loop.Type = 3
    $loop.Len = 2
    $loop.Value = [byte[]]@(0, 0)
    $first.SetPropertyItem($loop)

    $parameters.Param[0] = [Drawing.Imaging.EncoderParameter]::new($flag, [long][Drawing.Imaging.EncoderValue]::MultiFrame)
    $first.Save($output, $codec, $parameters)
    for ($i = 1; $i -lt $paths.Count; $i++) {
        $frame = [Drawing.Bitmap]::new($paths[$i])
        try {
            $parameters.Param[0] = [Drawing.Imaging.EncoderParameter]::new($flag, [long][Drawing.Imaging.EncoderValue]::FrameDimensionTime)
            $first.SaveAdd($frame, $parameters)
        } finally {
            $frame.Dispose()
        }
    }
    $parameters.Param[0] = [Drawing.Imaging.EncoderParameter]::new($flag, [long][Drawing.Imaging.EncoderValue]::Flush)
    $first.SaveAdd($parameters)
} finally {
    $first.Dispose()
    $parameters.Dispose()
}
Get-Item -LiteralPath $output | Select-Object FullName,Length
