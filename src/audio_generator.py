"""
Audio Generator Module

Provides the AudioGenerator class for synthesizing speech using Qwen TTS.
"""

import re
import time
from pathlib import Path
from typing import List, Optional, Union

import dashscope
from dashscope.audio.qwen_tts_realtime import (
    QwenTtsRealtime,
    AudioFormat,
)

from config import (
    DASHSCOPE_API_KEY,
    TARGET_MODEL,
    DASHSCOPE_WS_URL,
    TEXT_CHUNK_SEPARATOR,
    SENTENCE_SPLIT_PATTERN,
    STREAMING_CHUNK_DELAY,
    OUTPUTS_DIR,
)
from callbacks import FileCallback, StreamingCallback


class AudioGenerator:
    """
    Generate audio from text using Qwen TTS with voice cloning.

    Supports both file-only output and real-time streaming playback.

    Example:
        # File-only output
        generator = AudioGenerator(voice_id="your-voice-id")
        generator.generate("Hello world", "output.wav")

        # Streaming playback
        generator = AudioGenerator(voice_id="your-voice-id", streaming=True)
        generator.generate("Hello world", "output.wav")
    """

    def __init__(
        self,
        voice_id: str,
        target_model: Optional[str] = None,
        streaming: bool = False,
        output_dir: Optional[Path] = None,
    ):
        """
        Initialize the audio generator.

        Args:
            voice_id: Voice ID from create_voice_clone.py
            target_model: Target TTS model (defaults to config.TARGET_MODEL)
            streaming: If True, play audio in real-time as it's generated
            output_dir: Directory for output files (defaults to config.OUTPUTS_DIR)
        """
        if not DASHSCOPE_API_KEY:
            raise ValueError(
                "DASHSCOPE_API_KEY environment variable not set. "
                "Copy .env.example to .env and add your API key."
            )

        dashscope.api_key = DASHSCOPE_API_KEY

        self.voice_id = voice_id
        self.target_model = target_model or TARGET_MODEL
        self.streaming = streaming
        self.output_dir = output_dir or OUTPUTS_DIR
        self.output_dir.mkdir(exist_ok=True)

        self._session_id: Optional[str] = None
        self._first_audio_delay: Optional[float] = None

    def _split_text(self, text: str, by_sentences: bool = False) -> List[str]:
        """
        Split text into chunks for synthesis.

        Args:
            text: Input text to split
            by_sentences: If True, split by sentences; otherwise by paragraphs

        Returns:
            List of text chunks
        """
        if by_sentences:
            # Split by sentences for better streaming
            chunks = re.split(SENTENCE_SPLIT_PATTERN, text)
        else:
            # Split by paragraphs for better prosody
            chunks = [p.strip() for p in text.split(TEXT_CHUNK_SEPARATOR)]

        return [chunk for chunk in chunks if chunk.strip()]

    def generate(
        self,
        text: Union[str, Path],
        output_file: str,
        by_sentences: bool = False,
    ) -> dict:
        """
        Generate audio from text.

        Args:
            text: Text string or path to text file to synthesize
            output_file: Output filename (will be saved to output_dir)
            by_sentences: If True, split by sentences; otherwise by paragraphs

        Returns:
            Dictionary with session metrics (session_id, first_audio_delay)
        """
        # Resolve output path
        output_path = self.output_dir / output_file

        # Load text from file if path provided
        if isinstance(text, Path) or (
            isinstance(text, str) and Path(text).exists()
        ):
            text_path = Path(text)
            print(f"Reading text from: {text_path}")
            full_text = text_path.read_text().strip()
        else:
            full_text = str(text).strip()

        # Split text into chunks
        text_chunks = self._split_text(full_text, by_sentences=by_sentences)
        print(f"Split text into {len(text_chunks)} chunks")

        # Select callback based on streaming mode
        if self.streaming:
            callback = StreamingCallback(str(output_path))
        else:
            callback = FileCallback(str(output_path))

        # Initialize TTS
        print(f"[System] Initializing Qwen TTS Realtime with voice: {self.voice_id}")
        qwen_tts_realtime = QwenTtsRealtime(
            model=self.target_model,
            callback=callback,
            url=DASHSCOPE_WS_URL,
        )

        # Connect and configure session
        qwen_tts_realtime.connect()
        qwen_tts_realtime.update_session(
            voice=self.voice_id,
            response_format=AudioFormat.PCM_24000HZ_MONO_16BIT,
            mode="server_commit",
        )

        # Send text chunks
        for text_chunk in text_chunks:
            print(f"[Send text]: {text_chunk}")
            qwen_tts_realtime.append_text(text_chunk)
            if self.streaming:
                time.sleep(STREAMING_CHUNK_DELAY)

        # Finish and wait
        qwen_tts_realtime.finish()
        time.sleep(0.5)  # Allow final audio frames to be processed
        callback.wait_for_finished()
        time.sleep(0.2)  # Allow WebSocket to close cleanly

        # Store metrics
        self._session_id = qwen_tts_realtime.get_session_id()
        self._first_audio_delay = qwen_tts_realtime.get_first_audio_delay()

        # Print metrics
        print(
            f"\n[Metric] session_id={self._session_id}, "
            f"first_audio_delay={self._first_audio_delay}s"
        )

        return {
            "session_id": self._session_id,
            "first_audio_delay": self._first_audio_delay,
            "output_file": str(output_path),
        }

    @property
    def session_id(self) -> Optional[str]:
        """Get the last session ID."""
        return self._session_id

    @property
    def first_audio_delay(self) -> Optional[float]:
        """Get the first audio delay from the last session."""
        return self._first_audio_delay
