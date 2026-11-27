# Shared Voice Library

This local voice library lets projects in this repository synthesize new speech
from a voice reference and a natural-language delivery instruction. It uses
Fun-CosyVoice 3, licensed under Apache-2.0, with its instruction-controlled
voice cloning and emotion/prosody support. The
[runtime source](https://github.com/FunAudioLLM/CosyVoice) and
[model weights](https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512)
are open-source Apache-2.0 releases; no paid speech API is used.

Voice samples stay under
`~/.local/share/application-projects/voice-library/profiles/`; model files and
the isolated runtime stay under the corresponding `~/.cache` and `~/.local`
directories. The library does not upload voice samples or generated speech.
Setup downloads the model from Hugging Face; expect several gigabytes of local
model data.

## Setup

Voice Studio provides a **Set up speech engine** button that installs the
runtime and downloads the model without requiring terminal commands. Keep
Voice Studio open while first-time setup runs; the model download is several
gigabytes and may take a while.

For scripted setup, install `uv` and run:

```sh
./setup.sh
```

The setup creates an isolated Python 3.10 CPU runtime, downloads the model, and
installs the local CosyVoice backend. No NVIDIA driver, CUDA, or GeForce GPU is
required; inference is private but can be slower on a CPU than on a supported
GPU. CPU inference uses up to four PyTorch worker threads. Dynamic int8
quantization was tested on an Intel i5 but did not improve generation time, so
the default keeps the original model precision to prioritize voice matching.

## Add a voice

```sh
./voice_library.py add --name "Chii Persona" --reference "/path/to/vocals.wav"
```

WAV, MP3, and other `ffmpeg`-readable formats are accepted. Only a 25-second
mono reference clip is saved locally, and the original source audio remains
untouched. CosyVoice uses the clip as a voice reference; it does not replay it
or require its lyrics as a transcript.

## Speak a phrase or list

```sh
./voice_library.py speak --profile chii-persona \
  --instruction "Speak with cheerful, enthusiastic energy and clear pronunciation." \
  --text "Your elf name is Holly!"

./voice_library.py batch --profile chii-persona \
  --instruction "Read this list in a serious, measured tone." \
  --text "$(cat phrases.txt)" --output-dir "$HOME/Music/Elf Names"
```

Each non-empty line is synthesized and played once. CPU-only generation can
take several minutes for a short phrase, depending on the processor.
`--output-dir` optionally saves WAV clips and refuses to overwrite existing
files. Instructions can describe emotions or delivery in your own words (for
example: excited, solemn,
gentle, curious, sad, playful, or reassuring); expression depends on the model
and the voice reference and cannot guarantee every nuance.

`list` prints the available local profile IDs for applications to populate
voice selectors.
