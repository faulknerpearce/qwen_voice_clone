#!/usr/bin/env python3
"""
Create Voice Clone - CLI Entry Point

Creates a voice clone from a source audio file using Qwen voice enrollment.

Usage:
    python scripts/create_voice_clone.py <source_audio_file> [voice_name]

Example:
    python scripts/create_voice_clone.py seeds/my_voice.wav my_voice
"""

import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from voice_clone import create_voice_clone
from config import SEEDS_DIR, TARGET_MODEL


def main():
    """Main entry point for voice clone creation."""
    if len(sys.argv) < 2:
        print("Usage: python scripts/create_voice_clone.py <source_audio_file> [voice_name]")
        print("\nExample:")
        print("  python scripts/create_voice_clone.py seeds/my_voice.wav my_voice")
        print("\nAvailable seed files:")
        for seed in SEEDS_DIR.glob("*.wav"):
            print(f"  - {seed.name}")
        sys.exit(1)

    source_file = sys.argv[1]
    voice_name = sys.argv[2] if len(sys.argv) > 2 else "voice"

    # Resolve source file path
    source_path = Path(source_file)
    if not source_path.is_absolute():
        # Try relative to current directory first
        if not source_path.exists():
            # Try relative to seeds directory
            source_path = SEEDS_DIR / source_file

    if not source_path.exists():
        print(f"Error: Audio file not found: {source_file}")
        print("\nAvailable seed files:")
        for seed in SEEDS_DIR.glob("*.wav"):
            print(f"  - {seed.name}")
        sys.exit(1)

    try:
        voice_id = create_voice_clone(
            source_file=str(source_path),
            voice_name=voice_name,
            target_model=TARGET_MODEL,
        )
        print(
            f"\nCopy the Voice ID above into src/config.py or use it with generate_audio.py"
        )
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
