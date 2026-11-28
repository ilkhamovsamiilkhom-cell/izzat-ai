"""Command handling and local Ollama integration."""

import json
import re
import subprocess
from datetime import datetime
from typing import Dict, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "llama3.2"

_APP_NAMES: Dict[str, str] = {
    "safari": "Safari",
    "vs code": "Visual Studio Code",
    "visual studio code": "Visual Studio Code",
    "code": "Visual Studio Code",
    "terminal": "Terminal",
}


class BrainError(RuntimeError):
    """Raised when an OS action or local model request fails."""


class Brain:
    """Routes a small allowlist of macOS actions; other prompts go to Ollama."""

    def __init__(
        self, model: str = DEFAULT_MODEL, ollama_url: str = OLLAMA_URL
    ) -> None:
        self.model = model
        self.ollama_url = ollama_url

    def process(self, command: str) -> str:
        command = command.strip()
        if not command:
            return "I did not hear a command."

        normalized = re.sub(r"\s+", " ", command.casefold())
        if self._is_time_question(normalized):
            time = datetime.now().astimezone().strftime("%I:%M %p").lstrip("0")
            return "It is {}.".format(time)

        app = self._app_to_open(normalized)
        if app:
            try:
                subprocess.run(["open", "-a", app], check=True)
            except FileNotFoundError as exc:
                raise BrainError("The macOS 'open' command is not available.") from exc
            except subprocess.CalledProcessError as exc:
                raise BrainError("Could not open {}.".format(app)) from exc
            return "Opening {}.".format(app)

        return self._ask_ollama(command)

    @staticmethod
    def _is_time_question(command: str) -> bool:
        return any(
            phrase in command
            for phrase in (
                "what time",
                "current time",
                "tell me the time",
                "soat nech",
                "soat qancha",
                "vaqt nech",
            )
        )

    @staticmethod
    def _app_to_open(command: str) -> Optional[str]:
        for alias, app in _APP_NAMES.items():
            if re.search(r"\bopen\s+{}\b".format(re.escape(alias)), command):
                return app
            if re.search(
                r"\b{}\s*(?:ni)?\s+och\b".format(re.escape(alias)), command
            ):
                return app
        return None

    def _ask_ollama(self, prompt: str) -> str:
        payload = json.dumps(
            {"model": self.model, "prompt": prompt, "stream": False}
        ).encode("utf-8")
        request = Request(
            self.ollama_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise BrainError(
                "Ollama returned HTTP {}. Check the local Ollama server and model.".format(
                    exc.code
                )
            ) from exc
        except (URLError, TimeoutError) as exc:
            raise BrainError(
                "Could not connect to Ollama at {}. Start Ollama and make sure "
                "the '{}' model is installed.".format(self.ollama_url, self.model)
            ) from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise BrainError("Ollama returned an invalid response.") from exc

        answer = result.get("response")
        if not isinstance(answer, str) or not answer.strip():
            raise BrainError("Ollama returned an empty response.")
        return answer.strip()
