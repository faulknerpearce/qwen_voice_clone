"""
Voice Cloning Module

Provides functionality to create voice clones using the Qwen voice enrollment API.
"""

import base64
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Tuple

import requests

from config import (
    DASHSCOPE_API_KEY,
    VOICE_ENROLLMENT_MODEL,
    TARGET_MODEL,
    DASHSCOPE_API_URL,
    AUDIO_FORMAT,
)


def convert_to_mono_wav(src: str) -> Tuple[str, str]:
    """
    Converts any audio file to a mono 24 kHz WAV using ffmpeg.

    The Qwen voice enrollment API requires:
    - Mono channel
    - Sample rate >= 24 kHz
    - Duration 10-20 seconds recommended

    Args:
        src: Path to the source audio file

    Returns:
        Tuple of (temp_file_path, mime_type)

    Raises:
        RuntimeError: If ffmpeg conversion fails
    """
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()

    result = subprocess.run(
        ["ffmpeg", "-y", "-i", src, "-ac", "1", "-ar", "24000", tmp.name],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"ffmpeg conversion failed:\n{result.stderr}\n"
            "Install ffmpeg: brew install ffmpeg (macOS) or apt-get install ffmpeg (Linux)"
        )

    return tmp.name, AUDIO_FORMAT


def create_voice_clone(
    source_file: str,
    voice_name: str = "voice",
    target_model: str = None,
    language: str = "en",
) -> str:
    """
    Create a voice clone from a source audio file.

    Args:
        source_file: Path to the source audio file (any format supported by ffmpeg)
        voice_name: Name to assign to the cloned voice
        target_model: Target model for voice cloning (defaults to config.TARGET_MODEL)
        language: Language code for the voice (default: "en")

    Returns:
        The voice ID of the created voice clone

    Raises:
        FileNotFoundError: If the source file doesn't exist
        RuntimeError: If the API request fails
    """
    if target_model is None:
        target_model = TARGET_MODEL

    source_path = Path(source_file)
    if not source_path.exists():
        raise FileNotFoundError(f"Audio file not found: {source_file}")

    # Convert to mono WAV (API requirement)
    print(f"Converting '{source_file}' to mono 24 kHz WAV...")
    tmp_wav, audio_mime = convert_to_mono_wav(source_file)

    try:
        # Read and encode audio file
        with open(tmp_wav, "rb") as f:
            audio_b64 = base64.b64encode(f.read()).decode()

        # Create data URI
        data_uri = f"data:{audio_mime};base64,{audio_b64}"

        # Prepare API payload
        payload = {
            "model": VOICE_ENROLLMENT_MODEL,
            "input": {
                "action": "create",
                "target_model": target_model,
                "preferred_name": voice_name,
                "language": language,
                "audio": {"data": data_uri},
            },
        }

        headers = {
            "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
            "Content-Type": "application/json",
        }

        # Submit voice clone request
        print("Submitting voice clone request...")
        response = requests.post(DASHSCOPE_API_URL, json=payload, headers=headers)
        result = response.json()

        if response.status_code == 200:
            voice_id = result["output"]["voice"]
            print("\nVoice clone created successfully!")
            print(f"Persistent Voice ID: {voice_id}")
            print(f"Target Model: {target_model}")
            return voice_id
        else:
            raise RuntimeError(f"API error: {result}")

    finally:
        # Clean up temp file
        os.unlink(tmp_wav)
