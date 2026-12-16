param([Parameter(Mandatory=$true)][string]$Dossier,[Parameter(Mandatory=$true)][string]$Sortie,[int]$ImagesParSeconde=15)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$files=@(Get-ChildItem -LiteralPath $Dossier -Filter 'frame-*.png' -File | Sort-Object Name)
if(!$files.Count){throw 'Aucune image trouvée.'}
$image=[System.Drawing.Image]::FromFile($files[0].FullName)
try{$width=$image.Width;$height=$image.Height}finally{$image.Dispose()}
$stream=[IO.File]::Open($Sortie,[IO.FileMode]::Create,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
$writer=[IO.BinaryWriter]::new($stream)
function FourCC([string]$x){$writer.Write([Text.Encoding]::ASCII.GetBytes($x))}
function U32([long]$x){$writer.Write([uint32]$x)}
function PatchSize([long]$offset,[long]$size){$pos=$stream.Position;$stream.Position=$offset;U32 $size;$stream.Position=$pos}
try{
    FourCC 'RIFF';$riffSize=$stream.Position;U32 0;FourCC 'AVI '
    FourCC 'LIST';$hdrlSize=$stream.Position;U32 0;$hdrlStart=$stream.Position;FourCC 'hdrl'
    FourCC 'avih';U32 56;U32 ([math]::Floor(1000000/$ImagesParSeconde));U32 0;U32 0;U32 16;U32 $files.Count;U32 0;U32 1;U32 ($width*$height*3);U32 $width;U32 $height;1..4|ForEach-Object {U32 0}
    FourCC 'LIST';$strlSize=$stream.Position;U32 0;$strlStart=$stream.Position;FourCC 'strl'
    FourCC 'strh';U32 56;FourCC 'vids';FourCC 'MJPG';U32 0;$writer.Write([uint16]0);$writer.Write([uint16]0);U32 0;U32 1;U32 $ImagesParSeconde;U32 0;U32 $files.Count;U32 ($width*$height*3);U32 4294967295;U32 0;$writer.Write([int16]0);$writer.Write([int16]0);$writer.Write([int16]$width);$writer.Write([int16]$height)
    FourCC 'strf';U32 40;U32 40;$writer.Write([int32]$width);$writer.Write([int32]$height);$writer.Write([uint16]1);$writer.Write([uint16]24);FourCC 'MJPG';U32 ($width*$height*3);U32 0;U32 0;U32 0;U32 0
    PatchSize $strlSize ($stream.Position-$strlStart);PatchSize $hdrlSize ($stream.Position-$hdrlStart)
    FourCC 'LIST';$moviSize=$stream.Position;U32 0;$moviStart=$stream.Position;FourCC 'movi'
    $index=[Collections.Generic.List[object]]::new()
    foreach($file in $files){
        $image=[System.Drawing.Image]::FromFile($file.FullName);$buffer=[IO.MemoryStream]::new()
        try{$image.Save($buffer,[System.Drawing.Imaging.ImageFormat]::Jpeg);$bytes=$buffer.ToArray()}finally{$image.Dispose();$buffer.Dispose()}
        $offset=$stream.Position-$moviStart;FourCC '00dc';U32 $bytes.Length;$writer.Write($bytes);if($bytes.Length%2){$writer.Write([byte]0)}
        $index.Add(@($offset,$bytes.Length))
    }
    PatchSize $moviSize ($stream.Position-$moviStart)
    FourCC 'idx1';U32 ($index.Count*16);foreach($entry in $index){FourCC '00dc';U32 16;U32 $entry[0];U32 $entry[1]}
    PatchSize $riffSize ($stream.Length-8)
}finally{$writer.Dispose();$stream.Dispose()}
Write-Host "VIDEO_UNITY_CREEE $Sortie · $($files.Count) images à $ImagesParSeconde i/s"
