$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$ff=(Get-ChildItem "$root/backend/.venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg*.exe")[0].FullName
$work='D:/Mordeviel_Unity/Mordeviel/Temp'
$env:TEMP=$env:TMP=$work
# 0..15 all day, 16..19 daylight, 20..23 night. Four alternating speakers.
$lines=@(
'Tu hésites encore ?|Still hesitating?',
'Le vent connaît ton nom.|The wind knows your name.',
'Ils attendent ton retour.|They await your return.',
'Quelque chose bouge derrière les pins.|Something stirs behind the pines.',
'Approche… écoute un peu.|Come closer… listen.',
'Même les murs ont des oreilles.|Even these walls have ears.',
'À qui feras-tu confiance ?|Who will you trust?',
'Le vieux puits garde ses secrets.|The old well keeps its secrets.',
'Tu as entendu ça ?|Did you hear that?',
'Un masque peut en cacher un autre.|One mask may hide another.',
'Regarde bien les fenêtres.|Look closely at the windows.',
'La forêt se souvient de chaque pas.|The forest remembers every footstep.',
'Une ombre… juste derrière toi.|A shadow… right behind you.',
'Chut… les arbres écoutent.|Hush… the trees are listening.',
'Certains sourires cachent des crocs.|Some smiles hide fangs.',
'Le sentier disparaît dans la brume.|The path fades into the mist.',
'Le soleil ne révèle pas tout.|Sunlight cannot reveal everything.',
'Qui a laissé ces traces dans la rosée ?|Who left those tracks in the dew?',
'La place est bien calme, aujourd''hui.|The square is so quiet today.',
'Les loups aussi savent marcher au soleil.|Wolves can walk in daylight too.',
'La lune nous observe.|The moon is watching us.',
'Ce soir, garde ta lanterne allumée.|Keep your lantern lit tonight.',
'Dans le noir, même les loups se taisent.|In the dark, even wolves fall silent.',
'La nuit est tombée… ferme les volets.|Night has fallen… close the shutters.'
)
$profiles=@(
@('Julie','Susan',-2,1.04,'highpass=f=260,aecho=0.88:0.8:110|245:0.26|0.13'),
@('Paul','George',-2,0.85,'lowpass=f=4600,aecho=0.9:0.85:74|165:0.22|0.1'),
@('Hortense','Hazel',-1,0.94,'highpass=f=155,aecho=0.9:0.85:87|177:0.16|0.08'),
@('Paul','George',-1,1.01,'highpass=f=330,lowpass=f=4000,aecho=0.88:0.84:48|130|330:0.25|0.15|0.12')
)
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
try{
foreach($lang in 0,1){
$dir=if($lang){"D:/Mordeviel_Unity/Mordeviel/English/whispers"}else{"$root/apps/mordeviel/assets/audio/classic/whispers"}
New-Item -Force -ItemType Directory $dir | Out-Null
for($i=0;$i -lt $lines.Count;$i++){
$p=$profiles[$i%4]
$s.SelectVoice("Microsoft "+$p[$lang])
$s.Rate=$p[2]
$s.SetOutputToWaveFile("$work/whisper.wav")
$s.Speak($lines[$i].Split('|')[$lang])
$s.SetOutputToNull()
$hz=[int](24000*$p[3])
$fx=$p[4]
& $ff -v error -y -i "$work/whisper.wav" -af "aresample=24000,asetrate=$hz,aresample=24000,afade=t=in:d=0.08,$fx,loudnorm=I=-23:TP=-4:LRA=8" -ar 24000 -ac 1 "$dir/$i.wav"
if($LASTEXITCODE){throw "Audio $i"}
}
}
} finally {$s.Dispose()}
