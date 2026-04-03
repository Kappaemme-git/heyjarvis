import subprocess
import speech_recognition as sr
import time
import difflib

SPOTIFY_URI = "spotify:track:2iEGj7kAwH7HAa5epwYwLB"
CODEX_APP = "Codex"

last_trigger_time = 0
cooldown_seconds = 8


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

    mic = sr.Microphone(device_index=2)

    with mic as source:
        print("Jarvis in ascolto...'")
        recognizer.adjust_for_ambient_noise(source, duration=2)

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

            print("Hai detto:", text)

            now = time.time()
            if heard_trigger(text) and now - last_trigger_time > cooldown_seconds:
                print("Jarvis è pronto all'azione")
                trigger_actions()
                last_trigger_time = now

        except sr.RequestError as e:
            print("Errore servizio riconoscimento vocale:", e)
            time.sleep(2)
        except KeyboardInterrupt:
            print("\nChiusura Jarvis.")
            break


if __name__ == "__main__":
    main()