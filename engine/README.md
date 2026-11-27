# Lake-style horror shorts engine (Twistverse)

Locked house style: night split-view lake (Kurzgesagt-like flat vector, Skia), narrator = Kokoro blend 60% af_heart + 40% af_nicole (speed 0.95).

- `kz.py` – Skia toolkit (gradients, glows, camera, rounded `person()` character, captions, render loop)
- `lakekit.py` – palettes (dusk, night, dawn, winter, day), sky/land/underwater/surface, creature, boat, voice variants
- `talekit.py` – standalone tale engine: props (raft, dock, buoy, church, ice, skater, diver, fisher…), voice (incl. distant/below voices), timeline, captions, end card, sound, two-process render (`python3 tXX.py build`)
- `t01…t10_*.py` – the 10 standalone tales (10:00 slot)
- `stillwater.py`, `thinice.py` – series Part 1s (18:00 slot)

Setup: `pip install skia-python kokoro-onnx soundfile scipy`, model files `kokoro-v1.0.int8.onnx` + `voices-v1.0.bin` from the GitHub release thewh1teagle/kokoro-onnx model-files-v1.0 in `/home/claude/tts/`. Fonts: Poppins Bold.
Output videos go to the repo root; Metricool fetches them via raw.githubusercontent.com URLs.
