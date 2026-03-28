"""
TTS Callbacks Module

Provides callback handlers for Qwen TTS real-time streaming.
"""

import base64
import os
import threading
import wave
from typing import List, Optional

import dashscope
from dashscope.audio.qwen_tts_realtime import QwenTtsRealtimeCallback


class FileCallback(QwenTtsRealtimeCallback):
    """
    Callback handler that saves audio to a file.

    Use this when you want to generate audio without real-time playback.
    """

    def __init__(self, output_file: str):
        """
        Initialize the file callback.

        Args:
            output_file: Path to save the generated audio file
        """
        self.complete_event = threading.Event()
        self.close_event = threading.Event()
        self.output_file = output_file
        self.audio_frames: List[bytes] = []

    def on_open(self) -> None:
        print("[TTS] Connection established")

    def on_close(self, close_status_code: int, close_msg: str) -> None:
        print(f"[TTS] Connection closed code={close_status_code}, msg={close_msg}")
        self.close_event.set()

    def on_event(self, response: dict) -> None:
        """Handle TTS events."""
        try:
            event_type = response.get("type", "")

            if event_type == "session.created":
                print(f"[TTS] Session started: {response['session']['id']}")

            elif event_type == "response.audio.delta":
                audio_data = base64.b64decode(response["delta"])
                self.audio_frames.append(audio_data)

            elif event_type == "response.done":
                print("[TTS] Response complete")

            elif event_type == "session.finished":
                print("[TTS] Session finished")
                self._save_audio()
                self.complete_event.set()

        except Exception as e:
            print(f"[Error] Exception in callback: {e}")

    def _save_audio(self) -> None:
        """Save collected audio frames to file."""
        print(f"[TTS] Saving audio... collected {len(self.audio_frames)} frames")

        if self.audio_frames:
            with wave.open(self.output_file, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(24000)
                wf.writeframes(b"".join(self.audio_frames))

            print(f"[TTS] Audio saved to: {self.output_file}")
            print(f"[TTS] File size: {os.path.getsize(self.output_file)} bytes")
        else:
            print("[TTS] Warning: No audio frames collected")

    def wait_for_finished(self) -> None:
        """Wait for the TTS session to complete."""
        self.complete_event.wait()
        self.close_event.wait(timeout=5)


class StreamingCallback(QwenTtsRealtimeCallback):
    """
    Callback handler that streams audio in real-time and saves to file.

    Use this when you want to hear the audio as it's generated.
    Requires pyaudio to be installed.
    """

    def __init__(self, output_file: str):
        """
        Initialize the streaming callback.

        Args:
            output_file: Path to save the generated audio file
        """
        import pyaudio

        self.complete_event = threading.Event()
        self.close_event = threading.Event()
        self.output_file = output_file
        self.audio_frames: List[bytes] = []

        # Initialize audio streaming
        self._player = pyaudio.PyAudio()
        self._stream = self._player.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=24000,
            output=True,
        )

    def on_open(self) -> None:
        print("[TTS] Connection established")

    def on_close(self, close_status_code: int, close_msg: str) -> None:
        """Clean up audio resources on close."""
        self._stream.stop_stream()
        self._stream.close()
        self._player.terminate()
        print(f"[TTS] Connection closed code={close_status_code}, msg={close_msg}")
        self.close_event.set()

    def on_event(self, response: dict) -> None:
        """Handle TTS events with real-time playback."""
        try:
            event_type = response.get("type", "")

            if event_type == "session.created":
                print(f"[TTS] Session started: {response['session']['id']}")

            elif event_type == "response.audio.delta":
                audio_data = base64.b64decode(response["delta"])
                self.audio_frames.append(audio_data)
                # Stream audio in real-time
                self._stream.write(audio_data)

            elif event_type == "response.done":
                print("[TTS] Response complete")

            elif event_type == "session.finished":
                print("[TTS] Session finished")
                self._save_audio()
                self.complete_event.set()

        except Exception as e:
            print(f"[Error] Exception in callback: {e}")

    def _save_audio(self) -> None:
        """Save collected audio frames to file."""
        print(f"[TTS] Saving audio... collected {len(self.audio_frames)} frames")

        if self.audio_frames:
            with wave.open(self.output_file, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(24000)
                wf.writeframes(b"".join(self.audio_frames))

            print(f"[TTS] Audio saved to: {self.output_file}")
            print(f"[TTS] File size: {os.path.getsize(self.output_file)} bytes")
        else:
            print("[TTS] Warning: No audio frames collected")

    def wait_for_finished(self) -> None:
        """Wait for the TTS session to complete."""
        self.complete_event.wait()
        self.close_event.wait(timeout=5)
