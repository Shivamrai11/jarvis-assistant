"""Entry point. Run: python main.py   (or: python main.py --text to type instead)."""
import re
import sys

import openai

import config
import skills
from brain import Brain

WAKE = re.compile(r"\b(" + "|".join(config.WAKE_WORDS) + r")\b")
STOP_PHRASES = {"goodbye", "shut down assistant", "exit"}


def extract_command(heard):
    """None if no wake word; otherwise the words after it (may be empty)."""
    match = WAKE.search(heard)
    return heard[match.end():].strip(" ,.!?") if match else None


def main():
    if not config.API_KEY:
        sys.exit("No API key. Copy .env.example to .env and paste your key into it.")
    skills.load_all()
    brain = Brain()
    text_mode = "--text" in sys.argv

    if text_mode:
        voice, say = None, lambda t: print(f"JARVIS: {t}")
    else:
        from voice import Voice
        voice = Voice()
        say = voice.speak

    say(f"At your service, {config.ADDRESS_AS}.")
    while True:
        if text_mode:
            command = input("You: ").strip()
        else:
            command = extract_command(voice.listen())
            if command is None:
                continue
            if not command:  # only the wake word was said
                say(f"Yes, {config.ADDRESS_AS}?")
                command = voice.listen(timeout=6)
            print(f"You: {command}")
        if not command:
            continue
        if command.lower() in STOP_PHRASES:
            say(f"Goodbye, {config.ADDRESS_AS}.")
            break
        try:
            say(brain.ask(command))
        except openai.APIError as exc:
            print(f"API error: {exc}")
            say("I'm having trouble reaching my brain. Please check the terminal.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
