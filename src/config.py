"""
Qwen Voice Clone Configuration

All configuration settings for the voice cloning and audio generation system.
Voice IDs, model names, audio settings, and API endpoints are centralized here.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file (if exists)
load_dotenv()

# Base directories
# config.py is at src/config.py, so we go up 1 level to reach project root
BASE_DIR = Path(__file__).resolve().parent.parent
SEEDS_DIR = BASE_DIR / "seeds"
OUTPUTS_DIR = BASE_DIR / "outputs"
INPUTS_DIR = BASE_DIR / "inputs"

# Ensure output directory exists
OUTPUTS_DIR.mkdir(exist_ok=True)

# API Configuration
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
if not DASHSCOPE_API_KEY:
    raise ValueError(
        "DASHSCOPE_API_KEY environment variable not set. "
        "Copy .env.example to .env and add your API key."
    )

# Model Configuration
TARGET_MODEL = "qwen3-tts-vc-realtime-2026-01-15"
VOICE_ENROLLMENT_MODEL = "qwen-voice-enrollment"

# API Endpoints
DASHSCOPE_API_URL = "https://dashscope-intl.aliyuncs.com/api/v1/services/audio/tts/customization"
DASHSCOPE_WS_URL = "wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime"

# Audio Configuration
SAMPLE_RATE = 24000
CHANNELS = 1
SAMPLE_WIDTH = 2  # 16-bit audio
AUDIO_FORMAT = "audio/wav"

# Voice IDs - Named voices for easy selection
VOICE_IDS = {
    "austin": "qwen-tts-vc-austin-voice-20260308112328421-3292",
    "tylah": "qwen-tts-vc-austin-voice-20260308123852354-244d",
    "nicole": "qwen-tts-vc-austin-voice-20260308125523273-f2e5",
    "indian": "qwen-tts-vc-austin-voice-20260308113357568-670d",
    "asian": "qwen-tts-vc-austin-voice-20260308114043232-1368",
    "nlw": "qwen-tts-vc-austin-voice-20260309091308224-38c0",
    "aseryx": "qwen-tts-vc-austin-voice-20260320095856899-0eeb",
}

# Default voice for audio generation
DEFAULT_VOICE = "aseryx"

# Text processing configuration
TEXT_CHUNK_SEPARATOR = "\n\n"  # Split by paragraphs for better prosody
SENTENCE_SPLIT_PATTERN = r"(?<=[.!?])\s+"  # For sentence-level splitting

# Streaming configuration (for real-time playback)
STREAMING_CHUNK_DELAY = 0.1  # seconds between text chunks
