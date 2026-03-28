# Qwen Voice Clone

Voice cloning and audio generation tools using Qwen TTS.

## Quick Start

### 1. Set Up Virtual Environment

```bash
python3 -m venv qwen-tts-venv
source qwen-tts-venv/bin/activate  # macOS/Linux
```

### 2. Install Dependencies

```bash
pip3 install -r requirements.txt
```

### 3. Set Up Environment

```bash
cp .env.example .env
# Edit .env and add your DASHSCOPE_API_KEY
```

Get your API key from: https://dashscope.console.aliyun.com/

### 4. Create a Voice Clone

```bash
# Full command
python3 scripts/create_voice_clone.py seeds/austin_seed.wav my_voice

# Or use the shortcut
./clone seeds/austin_seed.wav my_voice
```

This will output a Voice ID. Add it to `src/config.py` under `VOICE_IDS`.

### 5. Generate Audio

```bash
# List available voices
python3 scripts/generate_audio.py --list-voices
./generate --list-voices

# Generate audio with default voice
python3 scripts/generate_audio.py inputs/text_to_synthesize.txt
./generate inputs/text_to_synthesize.txt

# Use a specific voice
python3 scripts/generate_audio.py -v austin inputs/text_to_synthesize.txt
./generate -v austin inputs/text_to_synthesize.txt

# Enable real-time playback
python3 scripts/generate_audio.py -s inputs/text_to_synthesize.txt
./generate -s inputs/text_to_synthesize.txt
```

Output files are saved to `outputs/`.

## Project Structure

```
qwen-voice-clone/
├── src/                          # All source code
│   ├── __init__.py
│   ├── config.py                 # Voice IDs, model config, API settings
│   ├── voice_clone.py            # Voice cloning logic
│   ├── audio_generator.py        # Audio generation logic
│   └── callbacks.py              # TTS callbacks
├── scripts/                      # CLI entry points
│   ├── create_voice_clone.py     # CLI: Create voice clones
│   └── generate_audio.py         # CLI: Generate audio
├── inputs/                       # Text content files for synthesis
├── seeds/                        # Source audio files for cloning
├── outputs/                      # Generated audio files
├── clone                         # Shortcut: ./clone
├── generate                      # Shortcut: ./generate
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Configuration

### Voice IDs

Edit `src/config.py` to add or modify voices:

```python
VOICE_IDS = {
    "austin": "qwen-tts-vc-austin-voice-20260308112328421-3292",
    "tylah": "qwen-tts-vc-austin-voice-20260308123852354-244d",
    # Add your voices here
}
```

### Environment Variables

Required environment variable:
- `DASHSCOPE_API_KEY`: Your DashScope API key

## Requirements

- Python 3.10+
- ffmpeg: `brew install ffmpeg`
- pyaudio (optional, for real-time playback): `brew install portaudio && pip3 install pyaudio`
