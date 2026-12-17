"""Render the Mordeviel story intro with the approved old wizard voice.

Uses the local Qwen Base model and the already approved old_wizard reference.
Outputs are kept separate from the game's installed assets.
"""

import hashlib
import json
import os
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/intro-mordeviel-sorcier"
RUNTIME = ROOT / ".tools/audio/qwen_onnx"
REFERENCE = ROOT / "docs/audio-auditions/old_wizard.wav"
LINES = [
    "Mordeviel… Un village paisible, niché au cœur d’une forêt oubliée. Mais à la nuit tombée, le cauchemar s’éveille.",
    "Les loups se cachent parmi les villageois et chassent chaque nuit. Certains possèdent des dons pour leur résister.",
    "Au lever du jour, le village pleure ses morts. Débattez, méfiez-vous… puis votez. Mais prenez garde : un innocent peut brûler.",
    "Serez-vous le chasseur… ou la proie ? Que la traque commence.",
]


def main():
    global OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", type=int, choices=range(1, 5))
    parser.add_argument("--take", type=int, default=0)
    parser.add_argument("--english", action="store_true")
    parser.add_argument("--prestige", type=Path, help="Render bilingual Sage cues on D:")
    parser.add_argument("--welcome", action="store_true", help="Welcome chest lines with --prestige")
    args = parser.parse_args()
    if args.welcome and not args.prestige:
        parser.error("--welcome requires --prestige")
    if args.prestige:
        if args.prestige.resolve().drive.upper() != "D:":
            raise ValueError("Prestige audio output must be on D:")
        OUT = args.prestige / ("welcome" if args.welcome else "sage")
    if args.english:
        OUT = OUT / "en"
    if args.take:
        OUT = OUT / f"prise-{args.take}"
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    sys.path.insert(0, str(RUNTIME))
    from inference import Pipeline
    from transformers import AutoTokenizer
    from local_neural import save

    metadata = json.loads(REFERENCE.with_suffix(".json").read_text(encoding="utf-8"))
    if not metadata.get("approved"):
        raise ValueError("The old wizard reference must be approved")
    OUT.mkdir(parents=True, exist_ok=True)
    model = RUNTIME / "base"
    print("Loading approved old wizard voice...", flush=True)
    pipe = Pipeline(str(model / "cpu_int4"), tts_dir=str(model))
    pipe._tok = AutoTokenizer.from_pretrained(
        str(model), trust_remote_code=False, local_files_only=True,
        fix_mistral_regex=True)
    manifest_path = OUT / "voix-manifest.json"
    report = json.loads(manifest_path.read_text(encoding="utf-8"))["scenes"] if manifest_path.exists() else []
    english = [
        "Mordeviel… A peaceful village, hidden deep in a forgotten forest. But at nightfall, the nightmare awakens.",
        "Wolves hide among the villagers and hunt each night. Some villagers have the power to fight back.",
        "At dawn, the village mourns its dead. Debate, be wary… then vote. But beware. An innocent soul may burn.",
        "Will you be the hunter… or the prey? Let the hunt begin.",
    ]
    lines = english if args.english else LINES
    if args.prestige:
        lines = [
            "Your journey continues. You have reached a new level.",
            "The village will remember your name. A new legend begins.",
            "The wolves howl in your honor. You are now an Immortal of Mordeviel.",
        ] if args.english else [
            "Ton voyage continue. Tu viens de franchir un nouveau niveau.",
            "Le village se souviendra de ton nom… Une nouvelle légende s’écrit.",
            "Les loups hurlent en ton honneur… Tu es désormais un Immortel de Mordeviel.",
        ]
    if args.welcome:
        lines = [
            "Welcome to Mordeviel. I am the village elder. This chest is yours. Go on, open it.",
            "Eighteen hundred golden moons, twenty-five hundred bronze moons, and three mystery stickers. Spend them wisely.",
        ] if args.english else [
            "Bienvenue à Mordeviel. Je suis le Sage du village. Ce coffre est à toi… Ouvre-le.",
            "Mille huit cents lunes d’or, deux mille cinq cents lunes de bronze et trois stickers surprise. Fais-en bon usage !",
        ]
    for i, line in enumerate(lines, 1):
        if args.scene and args.scene != i:
            continue
        target = OUT / f"voix-scene-{i}.wav"
        seed = 13112026 + i + args.take * 100
        print(f"Scene {i}: {line}", flush=True)
        codes = pipe.generate(
            line, language="English" if args.english else "French", ref_audio=str(REFERENCE),
            ref_text=metadata["text"], max_new_tokens=350, seed=seed)
        if not 0 < len(codes) < 350:
            raise ValueError(f"Scene {i} did not finish normally")
        details = save(pipe.decode_chunked(codes[None]), target)
        report = [entry for entry in report if entry["scene"] != i]
        report.append({"scene": i, "text": line, "seed": seed, **details})
        report.sort(key=lambda entry: entry["scene"])
        print(f"Scene {i}: {details['seconds']} s", flush=True)
        manifest_path.write_text(json.dumps({
            "reference": str(REFERENCE.relative_to(ROOT)),
            "reference_sha256": hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),
            "engine": json.loads((model / "source.json").read_text(encoding="utf-8")),
            "scenes": report,
        }, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
