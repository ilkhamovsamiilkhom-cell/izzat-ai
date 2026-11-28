"""Wake-word loop for the Izzat AI macOS voice assistant."""

import re

from brain import Brain, BrainError
from voice import VoiceAssistant, VoiceError


_WAKE_WORD = re.compile(r"\b(?:hey\s+)?izzat\b", re.IGNORECASE)


def main() -> None:
    try:
        voice = VoiceAssistant()
    except VoiceError as exc:
        print("Voice setup error: {}".format(exc))
        return

    brain = Brain()
    print("Izzat AI is ready. Say 'Izzat' to wake it, or press Ctrl+C to exit.")

    try:
        while True:
            heard = voice.listen()
            if not heard or not _WAKE_WORD.search(heard):
                continue

            voice.speak("Yes, I am listening")
            command = voice.listen(timeout=8, phrase_time_limit=15)
            if not command:
                voice.speak("I did not hear a command.")
                continue
            if command.strip().casefold() in {"exit", "quit", "stop", "goodbye"}:
                voice.speak("Goodbye")
                break

            try:
                answer = brain.process(command)
            except BrainError as exc:
                print("Assistant error: {}".format(exc))
                voice.speak("I could not complete that request.")
                continue
            voice.speak(answer)
    except KeyboardInterrupt:
        print("\nIzzat AI stopped.")
    except VoiceError as exc:
        print("\nVoice error: {}".format(exc))


if __name__ == "__main__":
    main()
