Add-Type -AssemblyName System.Drawing

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$destination = Join-Path $projectRoot 'output\previews\interface\hud-personnages-14nov'
New-Item -ItemType Directory -Force -Path $destination | Out-Null
$fontCollection = [System.Drawing.Text.PrivateFontCollection]::new()
$fontCollection.AddFontFile((Join-Path $projectRoot 'unity\SoireeDeMereGrand\Assets\HomeUI\Fonts\display.ttf'))
$displayFont = $fontCollection.Families[0]
$fontCollection.AddFontFile((Join-Path $projectRoot 'unity\SoireeDeMereGrand\Assets\HomeUI\Fonts\body.ttf'))
$bodyFont = $fontCollection.Families[-1]

function ColorOf([int]$r,[int]$g,[int]$b,[int]$a=255) {
    [System.Drawing.Color]::FromArgb($a,$r,$g,$b)
}
$plum = ColorOf 35 20 38
$plumDeep = ColorOf 22 13 30
$gold = ColorOf 222 177 96
$cream = ColorOf 255 232 191
$sage = ColorOf 162 186 117
$muted = ColorOf 175 158 160
$red = ColorOf 191 53 62

function RoundedPath([float]$x,[float]$y,[float]$w,[float]$h,[float]$r) {
    $path = [System.Drawing.Drawing2D.GraphicsPath]::new()
    $d = $r * 2
    $path.AddArc($x,$y,$d,$d,180,90)
    $path.AddArc(($x+$w-$d),$y,$d,$d,270,90)
    $path.AddArc(($x+$w-$d),($y+$h-$d),$d,$d,0,90)
    $path.AddArc($x,($y+$h-$d),$d,$d,90,90)
    $path.CloseFigure()
    return $path
}
function Box($g,[float]$x,[float]$y,[float]$w,[float]$h,[float]$r,$fill,$border,[float]$width=2) {
    $path = RoundedPath $x $y $w $h $r
    $brush = [System.Drawing.SolidBrush]::new($fill)
    $pen = [System.Drawing.Pen]::new($border,$width)
    $g.FillPath($brush,$path)
    $g.DrawPath($pen,$path)
    $brush.Dispose();$pen.Dispose();$path.Dispose()
}
function TextAt($g,[string]$value,[float]$x,[float]$y,[float]$w,[float]$h,[float]$size,$color,[bool]$bold=$false,[bool]$center=$false,[bool]$display=$false) {
    $family = if($display){$displayFont}else{$bodyFont}
    $style = if($bold){[System.Drawing.FontStyle]::Bold}else{[System.Drawing.FontStyle]::Regular}
    $font = [System.Drawing.Font]::new($family,$size,$style,[System.Drawing.GraphicsUnit]::Pixel)
    $brush = [System.Drawing.SolidBrush]::new($color)
    $format = [System.Drawing.StringFormat]::new()
    $format.Alignment = if($center){[System.Drawing.StringAlignment]::Center}else{[System.Drawing.StringAlignment]::Near}
    $format.LineAlignment = [System.Drawing.StringAlignment]::Center
    $format.Trimming = [System.Drawing.StringTrimming]::EllipsisCharacter
    $g.DrawString($value,$font,$brush,[System.Drawing.RectangleF]::new($x,$y,$w,$h),$format)
    $format.Dispose();$brush.Dispose();$font.Dispose()
}
function CircleAction($g,[float]$x,[float]$y,[float]$r,[string]$glyph,[string]$label,$accent,[bool]$enabled=$true,[bool]$lit=$false) {
    $bg = if($enabled){ColorOf 42 24 44 235}else{ColorOf 54 50 55 225}
    $edge = if($enabled){$accent}else{ColorOf 107 102 110}
    $brush = [System.Drawing.SolidBrush]::new($bg)
    $pen = [System.Drawing.Pen]::new($edge,3)
    $g.FillEllipse($brush,($x-$r),($y-$r),($r*2),($r*2))
    $g.DrawEllipse($pen,($x-$r),($y-$r),($r*2),($r*2))
    if($lit){$g.DrawEllipse($pen,($x-$r+7),($y-$r+7),(($r-7)*2),(($r-7)*2))}
    $ink = if($enabled){$cream}else{$muted}
    TextAt $g $glyph ($x-$r) ($y-$r+8) ($r*2) 51 38 $ink $false $true $true
    TextAt $g $label ($x-$r-18) ($y+$r+3) ($r*2+36) 36 22 $ink $true $true
    $pen.Dispose();$brush.Dispose()
}
function Pill($g,[float]$x,[float]$y,[float]$w,[float]$h,[string]$label,$accent,[bool]$active=$true) {
    $fill = if($active){ColorOf 46 29 45 238}else{ColorOf 53 51 54 225}
    $edge = if($active){$accent}else{ColorOf 101 96 102}
    Box $g $x $y $w $h 18 $fill $edge 2
    $textColor = if($active){$cream}else{$muted}
    TextAt $g $label ($x+9) $y ($w-18) $h 23 $textColor $true $true
}
function Backdrop($g,[string]$file) {
    $bg = [System.Drawing.Image]::FromFile((Join-Path $projectRoot $file))
    $scale = [Math]::Max(1536.0/$bg.Width,864.0/$bg.Height)
    $sw = [int][Math]::Round(1536/$scale)
    $sh = [int][Math]::Round(864/$scale)
    $sx = [int](($bg.Width-$sw)/2)
    $sy = [int](($bg.Height-$sh)/2)
    $g.DrawImage($bg,[System.Drawing.Rectangle]::new(0,0,1536,864),[System.Drawing.Rectangle]::new($sx,$sy,$sw,$sh),[System.Drawing.GraphicsUnit]::Pixel)
    $veil = [System.Drawing.SolidBrush]::new((ColorOf 17 13 27 150))
    $g.FillRectangle($veil,0,0,1536,864)
    $veil.Dispose();$bg.Dispose()
    $gradient = [System.Drawing.Drawing2D.LinearGradientBrush]::new([System.Drawing.Rectangle]::new(0,650,1536,214),(ColorOf 20 12 27 0),(ColorOf 20 12 27 230),90)
    $g.FillRectangle($gradient,0,650,1536,214);$gradient.Dispose()
}
function Frame($g,[string]$role,[string]$subtitle,[string]$backdrop,$accent,[string]$resource) {
    Backdrop $g $backdrop
    Box $g 22 20 483 91 25 (ColorOf 31 19 38 231) $accent 2
    TextAt $g $role 48 27 430 46 34 $cream $true $false $true
    TextAt $g $subtitle 48 75 420 26 20 $sage
    Box $g 530 22 375 49 24 (ColorOf 31 19 38 226) $gold 2
    TextAt $g 'NUIT  •  01:42' 530 22 375 49 24 $cream $true $true
    Box $g 1090 22 415 91 24 (ColorOf 31 19 38 232) $accent 2
    TextAt $g $resource 1112 29 280 35 21 $cream $true
    TextAt $g 'Mini-carte  ·  clairière' 1112 69 280 27 18 $sage
    $mapFill = [System.Drawing.SolidBrush]::new((ColorOf 39 51 41 245))
    $mapPen = [System.Drawing.Pen]::new($gold,2)
    $g.FillEllipse($mapFill,1415,31,70,70)
    $g.DrawEllipse($mapPen,1415,31,70,70)
    $mapPen.Color = $sage
    $g.DrawLine($mapPen,1427,75,1445,56)
    $g.DrawLine($mapPen,1445,56,1473,67)
    $mapPen.Color = $red
    $targetDot = [System.Drawing.SolidBrush]::new($red)
    $g.FillEllipse($targetDot,1457,46,8,8)
    $mapPen.Color = $cream
    $g.DrawLine($mapPen,1448,78,1448,65)
    $g.DrawLine($mapPen,1448,65,1442,72)
    $g.DrawLine($mapPen,1448,65,1454,72)
    $targetDot.Dispose();$mapFill.Dispose();$mapPen.Dispose()
    Pill $g 1060 129 178 50 'CIBLER' $gold
    Pill $g 1250 129 255 50 'RECENTRER CAMÉRA' $gold
    Box $g 31 651 177 177 86 (ColorOf 30 22 39 175) $gold 3
    $stick = [System.Drawing.SolidBrush]::new((ColorOf 219 177 104 205))
    $g.FillEllipse($stick,88,707,63,63);$stick.Dispose()
    TextAt $g 'ANALOGUE' 39 816 160 35 19 $cream $true $true
    $banner = RoundedPath 20 840 1496 4 1
    $pen = [System.Drawing.Pen]::new($accent,2)
    $g.DrawPath($pen,$banner);$pen.Dispose();$banner.Dispose()
}
function TargetArrow($g,[string]$name,[bool]$visible=$true) {
    if(!$visible){return}
    Box $g 652 212 230 46 19 (ColorOf 41 23 42 240) $gold 2
    TextAt $g $name 663 215 208 39 23 $cream $true $true
    $points = [System.Drawing.Point[]]@(
        [System.Drawing.Point]::new(747,265),
        [System.Drawing.Point]::new(787,265),
        [System.Drawing.Point]::new(767,292))
    $brush = [System.Drawing.SolidBrush]::new($gold)
    $g.FillPolygon($brush,$points);$brush.Dispose()
}
function SaveHud([string]$file,[scriptblock]$draw) {
    $bmp = [System.Drawing.Bitmap]::new(1536,864)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    & $draw $g
    $bmp.Save((Join-Path $destination $file),[System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose();$bmp.Dispose()
    Write-Output (Join-Path $destination $file)
}

SaveHud '01-rubine-exploration.png' {
    param($g)
    Frame $g 'RUBINE' 'Exploration  ·  commandes permanentes' '.tmp\rubine-returned.png' $gold '♥  ♥  ♥    Bois 0/9  ·  Pièges 0'
    TargetArrow $g 'Loup  ·  8 m'
    Box $g 440 111 604 54 24 (ColorOf 53 27 43 242) $gold 2
    TextAt $g 'Plus de pièges disponibles  ·  récolter 9 bois' 455 116 572 43 21 $cream $true $true
    CircleAction $g 1142 739 53 'F' 'Feinte' $gold
    CircleAction $g 1271 697 60 'T' 'Torche' $gold
    CircleAction $g 1408 729 57 'P' 'Piège' $gold $false
    Pill $g 232 744 163 56 'ÉMOTES' $gold
}
SaveHud '02-rubine-contextes.png' {
    param($g)
    Frame $g 'RUBINE' 'Exemples de boutons conditionnels' '.tmp\rubine-returned.png' $gold '♥  ♥  ♥    Bois 6/9  ·  Pièges 1'
    TargetArrow $g 'Loup  ·  8 m'
    Box $g 48 158 555 434 25 (ColorOf 31 19 38 245) $gold 2
    TextAt $g 'ACTIONS À PROXIMITÉ' 73 168 500 50 30 $cream $true $false $true
    TextAt $g 'États illustrés séparément · jamais tous visibles ensemble.' 73 215 500 45 19 $sage
    Pill $g 76 276 230 54 'RÉPARER' $gold
    Pill $g 325 276 230 54 'EXAMINER' $gold
    Pill $g 76 348 230 54 'RAMASSER' $gold
    Pill $g 325 348 230 54 'COUPER' $gold
    Pill $g 76 420 479 54 'CONCEVOIR  ·  ouvrir le menu' $gold
    TextAt $g 'Porte · vie 45 %  |  réparer 3 bois · fabriquer 7' 76 490 475 47 19 $cream
    Box $g 78 544 468 21 9 (ColorOf 67 44 52) $gold 1
    $lifeBrush = [System.Drawing.SolidBrush]::new((ColorOf 191 80 67))
    $g.FillRectangle($lifeBrush,81,547,207,15)
    $lifeBrush.Dispose()
    Box $g 849 189 642 163 25 (ColorOf 31 19 38 245) $gold 2
    TextAt $g 'ARTÉFACTS RAMASSÉS' 869 200 600 42 28 $cream $true $false $true
    Pill $g 872 259 273 65 'CAPE  ·  Invisibilité' $gold
    Pill $g 1162 259 301 65 'CANNE  ·  Pèlerine' $gold
    CircleAction $g 1142 739 53 'F' 'Feinte' $gold
    CircleAction $g 1271 697 60 'T' 'Torche' $gold
    CircleAction $g 1408 729 57 'P' 'Piège' $gold
    Pill $g 232 744 163 56 'ÉMOTES' $gold
}
SaveHud '03-pelerine.png' {
    param($g)
    Frame $g 'PÈLERINE' 'Protection  ·  trois cœurs en acier' '.tmp\pelerine-revealed.png' $gold '◆  ◆  ◆    Marteau dégainé'
    TargetArrow $g 'Loup Alpha  ·  12 m'
    Box $g 46 164 555 174 22 (ColorOf 31 19 38 235) $gold 2
    TextAt $g 'LOUP À 12 M  ·  marteau dégainé automatiquement' 66 175 515 43 19 $sage $true
    TextAt $g 'MÊLÉE  ·  simple / double / maintien / combo' 66 219 515 43 21 $cream $true
    TextAt $g 'CANNE  ·  missile ciblé  |  cinématique : PASSER' 66 267 515 43 19 $sage
    CircleAction $g 1278 705 68 'M' 'Mêlée' $gold
    CircleAction $g 1430 713 58 'C' 'Canne' $gold
    Pill $g 262 744 182 56 'ÉMOTES' $gold
}
SaveHud '04-loup-gris.png' {
    param($g)
    Frame $g 'LOUP GRIS' 'Chasse  ·  morsure et dévoration' '.tmp\wolf-grey-unity.png' $gold 'Endurance 84 %  ·  1 cible'
    TargetArrow $g 'Rubine  ·  6 m'
    Box $g 46 173 493 143 22 (ColorOf 31 19 38 232) $gold 2
    TextAt $g 'La morsure brise aussi portes et meubles.' 67 183 451 50 21 $cream
    TextAt $g 'Rubine à terre : le bouton devient Dévorer.' 67 239 451 50 21 $sage
    CircleAction $g 1370 714 70 'M' 'Morsure' $gold
}
SaveHud '05-loup-alpha.png' {
    param($g)
    Frame $g 'LOUP ALPHA' 'Chasse  ·  puissance accrue' '.tmp\wolf-alpha-unity.png' $red 'Endurance 96 %  ·  Alpha 14 s'
    TargetArrow $g 'Rubine  ·  5 m'
    Box $g 46 173 493 143 22 (ColorOf 38 18 32 238) $red 2
    TextAt $g 'Morsure contre Rubine ou les obstacles.' 67 183 451 50 21 $cream
    TextAt $g 'À terre : Dévorer passe en surbrillance.' 67 239 451 50 21 $cream
    CircleAction $g 1370 714 70 'D' 'Dévorer' $red $true $true
}
SaveHud '06-loup-malefique.png' {
    param($g)
    Frame $g 'LOUP MALÉFIQUE' 'Loup garou  ·  aucune dévoration' '.tmp\mutant-transformed.png' $red 'Endurance 90 %  ·  Malédiction active'
    TargetArrow $g 'Rubine  ·  4 m'
    Box $g 44 168 556 148 22 (ColorOf 38 18 32 238) $red 2
    TextAt $g 'GRIFFE  ·  simple : un coup  |  double : deux coups' 64 180 520 54 22 $cream $true
    TextAt $g 'HURLEMENT  ·  signal sur la mini-carte des loups' 64 241 520 52 21 $cream
    CircleAction $g 1112 720 57 'H' 'Hurlement' $red
    CircleAction $g 1270 700 66 'G' 'Griffe' $red
    CircleAction $g 1423 717 60 'S' 'Saut lourd' $red
}

$overview = [System.Drawing.Bitmap]::new(2304,864)
$overviewGraphics = [System.Drawing.Graphics]::FromImage($overview)
$overviewGraphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$overviewGraphics.Clear($plumDeep)
$files = @('01-rubine-exploration.png','02-rubine-contextes.png','03-pelerine.png',
    '04-loup-gris.png','05-loup-alpha.png','06-loup-malefique.png')
for($i=0;$i -lt $files.Count;$i++) {
    $preview = [System.Drawing.Image]::FromFile((Join-Path $destination $files[$i]))
    $x = ($i%3)*768
    $y = [Math]::Floor($i/3)*432
    $overviewGraphics.DrawImage($preview,[System.Drawing.Rectangle]::new($x,$y,768,432))
    $preview.Dispose()
}
$overview.Save((Join-Path $destination '00-vue-ensemble.png'),[System.Drawing.Imaging.ImageFormat]::Png)
$overviewGraphics.Dispose();$overview.Dispose()
