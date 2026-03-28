#!/usr/bin/env python3
"""
Generate Audio - CLI Entry Point

Generates audio from text using Qwen TTS with a cloned voice.

Usage:
    python scripts/generate_audio.py [options] <text_file>

Options:
    --voice, -v      Voice ID or name from config (default: aseryx)
    --output, -o     Output filename (default: auto-generated)
    --streaming, -s  Enable real-time audio playback
    --sentences      Split text by sentences instead of paragraphs

Examples:
    # Use default voice (aseryx)
    python scripts/generate_audio.py inputs/text_to_synthesize.txt

    # Use specific voice by name
    python scripts/generate_audio.py -v austin inputs/text_to_synthesize.txt

    # Use custom voice ID
    python scripts/generate_audio.py -v qwen-tts-vc-... inputs/text_to_synthesize.txt

    # Enable streaming playback
    python scripts/generate_audio.py -s inputs/text_to_synthesize.txt

Available voices (from config):
    austin, tylah, nicole, indian, asian, nlw, aseryx
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from audio_generator import AudioGenerator
from config import VOICE_IDS, DEFAULT_VOICE, OUTPUTS_DIR


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate audio from text using Qwen TTS",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument(
        "text_file",
        nargs="?",
        type=Path,
        default=None,
        help="Path to text file to synthesize",
    )

    parser.add_argument(
        "--voice",
        "-v",
        type=str,
        default=DEFAULT_VOICE,
        help=f"Voice ID or name (default: {DEFAULT_VOICE})",
    )

    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output filename (default: auto-generated with timestamp)",
    )

    parser.add_argument(
        "--streaming",
        "-s",
        action="store_true",
        help="Enable real-time audio playback (requires pyaudio)",
    )

    parser.add_argument(
        "--sentences",
        action="store_true",
        help="Split text by sentences instead of paragraphs",
    )

    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List available voices and exit",
    )

    return parser.parse_args()


def get_voice_id(voice_arg: str) -> str:
    """
    Resolve voice argument to voice ID.

    Args:
        voice_arg: Voice name (e.g., 'austin') or full voice ID

    Returns:
        Full voice ID string
    """
    # Check if it's a named voice in config
    if voice_arg in VOICE_IDS:
        return VOICE_IDS[voice_arg]

    # Assume it's already a voice ID
    if voice_arg.startswith("qwen-tts-"):
        return voice_arg

    # Unknown voice
    raise ValueError(
        f"Unknown voice: {voice_arg}\n"
        f"Available voices: {', '.join(VOICE_IDS.keys())}"
    )


def generate_output_filename(voice_name: str) -> str:
    """Generate a timestamped output filename."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{voice_name}_{timestamp}.wav"


def main():
    """Main entry point for audio generation."""
    args = parse_args()

    # List voices if requested
    if args.list_voices:
        print("Available voices:")
        for name, voice_id in VOICE_IDS.items():
            marker = " (default)" if name == DEFAULT_VOICE else ""
            print(f"  {name}{marker}: {voice_id}")
        sys.exit(0)

    # Check for text file
    if args.text_file is None:
        print("Error: text_file is required")
        print("\nUsage: python src/scripts/generate_audio.py [options] <text_file>")
        print("\nUse --list-voices to see available voices")
        sys.exit(1)

    # Resolve text file path
    text_path = args.text_file
    if not text_path.is_absolute():
        # Try relative to current directory first
        if not text_path.exists():
            print(f"Error: Text file not found: {text_path}")
            sys.exit(1)

    if not text_path.exists():
        print(f"Error: Text file not found: {text_path}")
        sys.exit(1)

    # Resolve voice ID
    try:
        voice_id = get_voice_id(args.voice)
        print(f"Using voice: {args.voice}")
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    # Generate output filename
    output_file = args.output or generate_output_filename(args.voice)

    # Create generator and synthesize
    try:
        generator = AudioGenerator(
            voice_id=voice_id,
            streaming=args.streaming,
        )

        result = generator.generate(
            text=text_path,
            output_file=output_file,
            by_sentences=args.sentences,
        )

        print(f"\nAudio generated successfully: {result['output_file']}")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
