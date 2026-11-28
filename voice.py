"""macOS speech input and output helpers."""

import subprocess
from typing import Optional


class VoiceError(RuntimeError):
    """Raised when speech input or output cannot be used."""


class VoiceAssistant:
    """SpeechRecognition microphone input with offline PocketSphinx decoding."""

    def __init__(self) -> None:
        try:
            import speech_recognition as sr
        except ImportError as exc:
            raise VoiceError(
                "SpeechRecognition is missing. Install dependencies with "
                "'python -m pip install -r requirements.txt'."
            ) from exc

        self._sr = sr
        self._recognizer = sr.Recognizer()

    def listen(
        self, timeout: int = 5, phrase_time_limit: int = 8
    ) -> Optional[str]:
        """Listen once and return recognized text, or None when no speech is heard."""
        try:
            with self._sr.Microphone() as source:
                audio = self._recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=phrase_time_limit
                )
        except self._sr.WaitTimeoutError:
            return None
        except (OSError, AttributeError) as exc:
            raise VoiceError(
                "Could not access a microphone. Check macOS microphone permissions "
                "for Terminal or VS Code, and confirm a microphone is connected."
            ) from exc

        try:
            return self._recognizer.recognize_sphinx(audio).strip()
        except self._sr.UnknownValueError:
            return None
        except self._sr.RequestError as exc:
            raise VoiceError(
                "Offline speech recognition is unavailable. Install PocketSphinx "
                "with 'python -m pip install pocketsphinx'."
            ) from exc

    @staticmethod
    def speak(text: str) -> None:
        """Speak text using the macOS built-in `say` command."""
        try:
            subprocess.run(["say", text], check=True)
        except FileNotFoundError as exc:
            raise VoiceError("The macOS 'say' command is not available.") from exc
        except subprocess.CalledProcessError as exc:
            raise VoiceError("macOS could not speak the response.") from exc