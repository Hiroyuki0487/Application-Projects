# Voice Studio

Voice Studio is a separate Gambas desktop app for the shared local voice
library. Use **Set up speech engine** the first time, then import WAV, MP3, or
other audio as a voice reference. Enter one phrase per line to synthesize and
play a batch; importing a sample selects its new voice profile automatically.
CPU-only synthesis can take several minutes for a short phrase on this laptop.

The sample is used only to extract a short voice reference; it is not replayed.
Samples and model files remain in the local user data/cache folders described
in `DevProjects/Shared Tools/Voice Library/README.md`.

Import one sample per distinct voice, not one sample per emotion. The editable
delivery instruction can describe a tone such as enthusiastic, serious, gentle,
sad, playful, curious, or reassuring and applies to the whole phrase list.

For a future Waze voice-pack export, each phrase must be a separate MP3 no
larger than 0.8 MB. The current GUI does not yet create Waze-ready MP3 files.
