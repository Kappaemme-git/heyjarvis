import subprocess
import speech_recognition as sr
import time
import difflib
import os
from pyfiglet import figlet_format

SPOTIFY_URI = "spotify:track:2iEGj7kAwH7HAa5epwYwLB"
CODEX_APP = "Codex"
MIC_NAME = "Microfono MacBook Air"

last_trigger_time = 0
cooldown_seconds = 8

RESET = "\033[0m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"


def clear_screen():
    os.system("clear")


def show_banner():
    clear_screen()
    banner = figlet_format("JARVIS", font="standard")
    print(f"{CYAN}{banner}{RESET}")
    print(f"{YELLOW}Mic:{RESET} {MIC_NAME}")
    print(f"{YELLOW}Say:{RESET} Jarvis")
    print()
    print(f"{GREEN}Jarvis is listening...{RESET}")
    print(f"{RED}Press Ctrl + C to exit{RESET}")
    print()


def get_microphone():
    names = sr.Microphone.list_microphone_names()
    for i, name in enumerate(names):
        if MIC_NAME.lower() in name.lower():
            return sr.Microphone(device_index=i)
    return sr.Microphone()


def play_spotify_track():
    script = f'''
    tell application "Spotify"
        activate
        play track "{SPOTIFY_URI}"
    end tell
    '''
    subprocess.run(["osascript", "-e", script], check=False)


def trigger_actions():
    subprocess.run(["open", "-a", CODEX_APP], check=False)
    play_spotify_track()


def normalize_text(text: str) -> str:
    return text.lower().strip()


def heard_trigger(text: str) -> bool:
    text = normalize_text(text)
    words = text.split()

    if "jarvis" in text or "giarvis" in text:
        return True

    for word in words:
        score = difflib.SequenceMatcher(None, word, "jarvis").ratio()
        if score >= 0.72:
            return True

    return False


def main():
    global last_trigger_time

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 180
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 1.0
    recognizer.non_speaking_duration = 0.5

    mic = get_microphone()

    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=2)

    show_banner()

    while True:
        try:
            with mic as source:
                audio = recognizer.listen(source, timeout=None, phrase_time_limit=4)

            text = None
            try:
                text = recognizer.recognize_google(audio, language="en-US")
            except sr.UnknownValueError:
                try:
                    text = recognizer.recognize_google(audio, language="it-IT")
                except sr.UnknownValueError:
                    text = None

            if not text:
                continue

            now = time.time()
            if heard_trigger(text) and now - last_trigger_time > cooldown_seconds:
                print(f"{CYAN}Welcome back, sir.{RESET}")
                trigger_actions()
                last_trigger_time = now

        except sr.RequestError as e:
            print(f"{RED}Speech recognition error: {e}{RESET}")
            time.sleep(2)
        except KeyboardInterrupt:
            print(f"\n{RED}Jarvis shutting down.{RESET}")
            break


if __name__ == "__main__":
    main()
