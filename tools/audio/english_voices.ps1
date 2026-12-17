$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$ff=(Get-ChildItem "$root/backend/.venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg*.exe")[0].FullName
$lines=Get-Content "$PSScriptRoot/english_cues.json" -Raw | ConvertFrom-Json
$out='D:\Mordeviel_Unity\Mordeviel\English'
$env:TEMP='D:\Mordeviel_Unity\Mordeviel\Temp'
$env:TMP=$env:TEMP
$voices=@{
classic_male=@('George',1,1,'anull')
classic_female=@('Hazel',1,1,'anull')
intense_male=@('George',0,.93,'aecho=0.8:0.8:55:0.16')
intense_female=@('Susan',0,.94,'aecho=0.8:0.8:70:0.17')
duke=@('George',-1,.96,'equalizer=f=190:t=q:w=1:g=4')
old_wizard=@('George',-1,.89,'aecho=0.8:0.8:105:0.23')
old_witch=@('Hazel',-1,.91,'aecho=0.8:0.8:85:0.25')
werewolf=@('George',0,.78,'equalizer=f=115:t=q:w=1:g=5,aecho=0.8:0.8:49:0.33')
ghost=@('Susan',-1,1.06,'aecho=0.8:0.8:130|270:0.32|0.2')
cold_killer=@('George',-1,.98,'highpass=f=155,aecho=0.8:0.8:36:0.12')
sulfuron=@('George',2,1.15,'aecho=0.8:0.8:60:0.16')
}
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
try{
foreach($id in $voices.Keys){
  $name,$rate,$pitch,$filter=$voices[$id]
  $s.SelectVoice("Microsoft $name")
  $s.Rate=$rate
  $folder=if($id -eq 'sulfuron'){"characters/$id"}else{"neural/$id"}
  $dir="$out/$folder"
  New-Item -ItemType Directory -Force -Path $dir | Out-Null
  foreach($file in Get-ChildItem "$root/apps/mordeviel/assets/audio/classic/$folder/*.wav"){
    $cue=$file.BaseName
    $line=$lines.$cue
    if(!$line){throw $cue}
    $s.SetOutputToWaveFile("$env:TEMP/english-voice.wav")
    $s.Speak($line)
    $s.SetOutputToNull()
    $hz=[int](24000*$pitch)
    & $ff -v error -y -i "$env:TEMP/english-voice.wav" -af "aresample=24000,asetrate=$hz,aresample=24000,$filter,loudnorm=I=-17:TP=-2:LRA=8" -ar 24000 -ac 1 "$dir/$cue.wav"
    if($LASTEXITCODE){throw $cue}
  }
  Write-Output $id
}
}finally{$s.Dispose()}
