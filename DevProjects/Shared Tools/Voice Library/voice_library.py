#!/usr/bin/env python3
"""Local voice profiles and instruction-controlled speech synthesis."""

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path


HOME = Path.home()
DATA_HOME = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share"))
CACHE_HOME = Path(os.environ.get("XDG_CACHE_HOME", HOME / ".cache"))
VOICE_HOME = DATA_HOME / "application-projects/voice-library"
PROFILE_HOME = VOICE_HOME / "profiles"
COSYVOICE_SOURCE = VOICE_HOME / "cosyvoice-source"
MODEL_HOME = CACHE_HOME / "application-projects/voice-library/cosyvoice3"
RUNTIME_PYTHON = VOICE_HOME / "runtime-cosyvoice/bin/python"
MODEL_ID = "FunAudioLLM/Fun-CosyVoice3-0.5B-2512"
MODEL_REVISION = "29e01c4e8d000f4bcd70751be16fa94bf3d85a18"
COSYVOICE_REVISION = "074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc"
_active_player = None

MODEL_FILES = (
    "cosyvoice3.yaml",
    "campplus.onnx",
    "speech_tokenizer_v3.onnx",
    "llm.pt",
    "flow.pt",
    "hift.pt",
    "CosyVoice-BlankEN/*",
)


def profile_id(name):
    normalized = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    value = re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")
    if not value:
        raise ValueError("The voice name must contain at least one letter or number.")
    return value


def validate_profile_id(value):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
        raise ValueError("Profile IDs may contain lowercase letters, numbers, and hyphens.")
    return value


def run_in_runtime():
    if not RUNTIME_PYTHON.is_file():
        raise FileNotFoundError("Voice runtime is missing; install uv and run setup.sh.")
    if Path(sys.executable).resolve() != RUNTIME_PYTHON.resolve():
        os.execv(
            str(RUNTIME_PYTHON),
            [str(RUNTIME_PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]],
        )


def setup_models():
    run_in_runtime()
    from huggingface_hub import snapshot_download

    MODEL_HOME.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id=MODEL_ID,
        revision=MODEL_REVISION,
        local_dir=str(MODEL_HOME),
        allow_patterns=list(MODEL_FILES),
    )


def engine_status():
    required = (
        RUNTIME_PYTHON,
        COSYVOICE_SOURCE / "cosyvoice/cli/cosyvoice.py",
        MODEL_HOME / "cosyvoice3.yaml",
        MODEL_HOME / "llm.pt",
        MODEL_HOME / "flow.pt",
        MODEL_HOME / "hift.pt",
        MODEL_HOME / "speech_tokenizer_v3.onnx",
        MODEL_HOME / "campplus.onnx",
    )
    missing = [str(path) for path in required if not path.exists()]
    if not missing:
        result = subprocess.run(
            [str(RUNTIME_PYTHON), "-c", "import torch, torchaudio, onnxruntime"],
            capture_output=True,
            text=True,
        )
        if result.returncode:
            missing.append("Python runtime dependencies")
    if missing:
        print("Speech engine needs setup: " + ", ".join(missing), file=sys.stderr)
        return 1
    print("Speech engine is ready.")
    return 0


def add_profile(name, reference):
    profile_key = profile_id(name)
    source = Path(reference).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Reference audio does not exist: {source}")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to prepare a voice reference clip.")

    PROFILE_HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    profile_dir = PROFILE_HOME / profile_key
    if profile_dir.exists():
        raise FileExistsError(
            f"Voice profile '{profile_key}' already exists; existing data was preserved."
        )
    with tempfile.TemporaryDirectory(
        prefix=f".{profile_key}-", dir=PROFILE_HOME
    ) as temporary_dir:
        temporary_profile = Path(temporary_dir)
        reference_clip = temporary_profile / "reference.wav"
        subprocess.run(
            [
                ffmpeg,
                "-nostdin",
                "-v",
                "error",
                "-y",
                "-ss",
                "0",
                "-i",
                str(source),
                "-t",
                "25",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "24000",
                "-c:a",
                "pcm_s16le",
                str(reference_clip),
            ],
            check=True,
        )
        metadata = {"id": profile_key, "name": name, "reference": "reference.wav"}
        (temporary_profile / "profile.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        os.rename(temporary_dir, profile_dir)
    print(profile_key)


def list_profiles():
    if not PROFILE_HOME.is_dir():
        return
    for metadata_path in sorted(PROFILE_HOME.glob("*/profile.json")):
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        print(metadata["id"])


def _validate_text(text, instruction):
    if not text.strip():
        raise ValueError("Text to speak cannot be empty.")
    if len(text) > 1000:
        raise ValueError("Each phrase must be 1,000 characters or fewer.")
    if not instruction.strip():
        raise ValueError("Enter a delivery instruction, such as 'Speak naturally and clearly.'")
    if len(instruction) > 500:
        raise ValueError("Delivery instructions must be 500 characters or fewer.")


def _load_engine():
    run_in_runtime()
    if engine_status():
        raise FileNotFoundError("Voice engine is not ready; run setup.sh first.")

    import torch

    torch.set_num_threads(min(torch.get_num_threads(), 4))
    torch.set_num_interop_threads(1)
    sys.path.insert(0, str(COSYVOICE_SOURCE / "third_party/Matcha-TTS"))
    sys.path.insert(0, str(COSYVOICE_SOURCE))
    from cosyvoice.cli.cosyvoice import AutoModel

    return AutoModel(model_dir=str(MODEL_HOME))


def _synthesize_line(engine, profile_key, text, instruction, output_path):
    import torch
    import torchaudio

    profile_dir = PROFILE_HOME / profile_key
    metadata_path = profile_dir / "profile.json"
    if not metadata_path.is_file():
        raise FileNotFoundError(f"Voice profile not found: {profile_key}")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    reference = profile_dir / metadata["reference"]
    if not reference.is_file():
        raise FileNotFoundError(f"Voice reference audio is missing for profile: {profile_key}")

    instruction_prompt = f"You are a helpful assistant. {instruction.strip()}<|endofprompt|>"
    chunks = [
        result["tts_speech"].detach().cpu()
        for result in engine.inference_instruct2(
            text,
            instruction_prompt,
            str(reference),
            stream=False,
        )
    ]
    if not chunks:
        raise RuntimeError("The speech engine produced no audio for this phrase.")
    audio = torch.cat(chunks, dim=1)
    torchaudio.save(str(output_path), audio, engine.sample_rate)


def _play_audio(ffplay, audio_path):
    global _active_player
    _active_player = subprocess.Popen(
        [ffplay, "-nodisp", "-autoexit", "-loglevel", "error", str(audio_path)]
    )
    try:
        return_code = _active_player.wait()
    finally:
        _active_player = None
    if return_code:
        raise subprocess.CalledProcessError(return_code, ffplay)


def _handle_termination(signum, _frame):
    if _active_player is not None and _active_player.poll() is None:
        _active_player.terminate()
    raise SystemExit(128 + signum)


def _play_batch(profile_key, text, instruction, output_dir=None):
    validate_profile_id(profile_key)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        raise ValueError("Enter at least one non-empty phrase.")
    for line in lines:
        _validate_text(line, instruction)

    ffplay = shutil.which("ffplay")
    if not ffplay:
        raise RuntimeError("ffplay is required to play generated speech.")

    target_dir = Path(output_dir).expanduser().resolve() if output_dir else None
    if target_dir:
        target_dir.mkdir(parents=True, exist_ok=True)
        targets = [
            target_dir / f"phrase-{index:03d}.wav"
            for index in range(1, len(lines) + 1)
        ]
        existing = [str(path) for path in targets if path.exists()]
        if existing:
            raise FileExistsError(
                "Refusing to overwrite existing generated audio: " + ", ".join(existing)
            )
        temporary_parent = target_dir
    else:
        targets = []
        temporary_parent = None

    engine = _load_engine()
    with tempfile.TemporaryDirectory(
        prefix="voice-batch-", dir=temporary_parent
    ) as temporary_dir:
        for index, phrase in enumerate(lines, start=1):
            print(f"Generating phrase {index} of {len(lines)}", flush=True)
            generated_audio = Path(temporary_dir) / f"phrase-{index:03d}.wav"
            _synthesize_line(
                engine, profile_key, phrase, instruction, generated_audio
            )
            if target_dir:
                target = targets[index - 1]
                os.link(generated_audio, target)
                generated_audio = target
            print(f"Playing phrase {index} of {len(lines)}", flush=True)
            _play_audio(ffplay, generated_audio)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup-models", help="Download local CosyVoice 3 checkpoints")
    commands.add_parser("status", help="Check if the local speech engine is ready")
    commands.add_parser("list", help="List local voice profile IDs")
    add_command = commands.add_parser("add", help="Create a local voice profile")
    add_command.add_argument("--name", required=True)
    add_command.add_argument("--reference", required=True)
    speak_command = commands.add_parser("speak", help="Synthesize and play new speech")
    speak_command.add_argument("--profile", required=True)
    speak_command.add_argument("--text", required=True)
    speak_command.add_argument(
        "--instruction",
        default="Speak naturally and clearly.",
        help="Natural-language delivery and emotion instruction",
    )
    batch_command = commands.add_parser(
        "batch", help="Synthesize and play each non-empty line in a phrase list"
    )
    batch_command.add_argument("--profile", required=True)
    batch_command.add_argument("--text", required=True)
    batch_command.add_argument(
        "--instruction",
        default="Speak naturally and clearly.",
        help="Natural-language delivery and emotion instruction",
    )
    batch_command.add_argument("--output-dir")
    args = parser.parse_args()

    if args.command == "setup-models":
        setup_models()
    elif args.command == "status":
        return engine_status()
    elif args.command == "list":
        list_profiles()
    elif args.command == "add":
        add_profile(args.name, args.reference)
    elif args.command == "speak":
        _validate_text(args.text, args.instruction)
        _play_batch(args.profile, args.text, args.instruction)
    elif args.command == "batch":
        _play_batch(args.profile, args.text, args.instruction, args.output_dir)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, _handle_termination)
    main()
