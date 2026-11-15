"""Mix the 40-second story intro using the game's music and effects.

The original video stream is copied unchanged; its flawed audio is replaced.
"""

import hashlib
import json
from math import gcd
from pathlib import Path
import subprocess

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import resample_poly
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/intro-mordeviel-sorcier"
SOURCE = Path(r"C:\Users\hp\Downloads\gemini_generated_video_cbafa8a0.mp4")
FFMPEG = ROOT / ".tools/media_runtime/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
ASSETS = ROOT / "apps/mordeviel/assets/audio/classic"
RATE = 48000
DURATION = 40.04
N = round(RATE * DURATION)


def audio(path):
    if path.suffix.lower() == ".mp3":
        data = subprocess.run([
            str(FFMPEG), "-v", "error", "-i", str(path), "-f", "f32le",
            "-ac", "2", "-ar", str(RATE), "-"], check=True, capture_output=True).stdout
        return np.frombuffer(data, dtype="<f4").reshape(-1, 2).copy()
    arr, sr = sf.read(path, dtype="float32", always_2d=True)
    if sr != RATE:
        d = gcd(sr, RATE)
        arr = resample_poly(arr, RATE // d, sr // d, axis=0).astype(np.float32)
    if arr.shape[1] == 1:
        arr = np.repeat(arr, 2, axis=1)
    return arr


def place(mix, clip, second, peak, fade=0.04):
    clip = clip.copy()
    old_peak = float(np.max(np.abs(clip)))
    if old_peak < 0.001:
        raise ValueError("Silent clip")
    clip *= peak / old_peak
    edge = min(round(fade * RATE), len(clip) // 2)
    if edge:
        clip[:edge] *= np.linspace(0, 1, edge)[:, None]
        clip[-edge:] *= np.linspace(1, 0, edge)[:, None]
    start = round(second * RATE)
    stop = min(N, start + len(clip))
    mix[start:stop] += clip[:stop - start]
    return round((stop - start) / RATE, 3)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    score = audio(ASSETS / "moonlit_village.wav")[:N].copy()
    score *= 0.16 / max(0.001, float(np.max(np.abs(score))))
    # Music opens and closes more fully, yielding softly under each sentence.
    envelope = np.full(N, 0.52, dtype=np.float32)
    for a, b, level in [(0, 0.8, 0.7), (9.7, 11.3, 0.95),
                        (19.3, 21.5, 0.9), (31, 32.7, 0.95), (38.4, 40.04, 1.25)]:
        envelope[round(a * RATE):round(b * RATE)] = level
    envelope = gaussian_filter1d(envelope, sigma=RATE * .045)
    score *= envelope[:, None]
    mix = score

    voices = []
    for i, start in enumerate([0.12, 11.20, 21.55, 32.75], 1):
        clip = audio(OUT / f"voix-scene-{i}.wav")
        if i == 1:
            # The first take is 10.48 s; a 6% pace change fits its first chapter.
            clip = resample_poly(clip, 100, 106, axis=0).astype(np.float32)
        duration = place(mix, clip, start, 0.72, fade=.09)
        voices.append({"scene": i, "start": start, "duration": duration})

    effects = []
    for filename, start, peak, length in [
        ("thunder.wav", 6.5, .09, 3.5),
        ("curtain_tear.wav", 10.25, .11, 2.05),
        ("curtain_tear.wav", 20.45, .10, 2.05),
        ("wolf_howl.mp3", 16.7, .09, 3.2),
        ("sulfuron_fire.wav", 26.3, .10, 7.0),
        ("curtain_tear.wav", 31.25, .11, 2.05),
        ("claw_1.wav", 35.0, .15, .63),
    ]:
        clip = audio(ASSETS / filename)[:round(length * RATE)]
        duration = place(mix, clip, start, peak, fade=.05)
        effects.append({"asset": filename, "start": start, "duration": duration})

    # Keep a small safety margin for AAC encoding.
    peak = float(np.max(np.abs(mix)))
    if peak > .94:
        mix *= .94 / peak
    fade_out = round(.42 * RATE)
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    master = OUT / "mordeviel-intro-sorcier-mix.wav"
    sf.write(master, mix, RATE, subtype="PCM_24")
    target = OUT / "mordeviel-intro-sorcier.mp4"
    subprocess.run([
        str(FFMPEG), "-v", "error", "-y", "-i", str(SOURCE), "-i", str(master),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
        "-b:a", "192k", "-t", str(DURATION), "-movflags", "+faststart", str(target),
    ], check=True)
    manifest = {
        "source": str(SOURCE),
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "video_stream_copied": True,
        "original_audio_replaced": True,
        "music": "apps/mordeviel/assets/audio/classic/moonlit_village.wav",
        "voices": voices,
        "effects": effects,
        "master_peak": round(float(np.max(np.abs(mix))), 4),
        "video_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
    }
    (OUT / "mix-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"video": str(target), "peak": manifest["master_peak"],
                      "voices": voices}, ensure_ascii=False))


if __name__ == "__main__":
    main()
