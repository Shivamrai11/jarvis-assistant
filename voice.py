"""Speech in (SpeechRecognition) and speech out (edge-tts)."""
import asyncio
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import edge_tts
import pygame
import speech_recognition as sr

import config


class Voice:
    def __init__(self):
        pygame.mixer.init()
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.8
        self.mic = sr.Microphone()
        with self.mic as source:
            print("Calibrating microphone, stay quiet for a second...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

    def listen(self, timeout=None, limit=12):
        """Return what was heard in lower case, or '' if nothing was understood."""
        try:
            with self.mic as source:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=limit)
            return self.recognizer.recognize_google(audio, language=config.STT_LANGUAGE).lower()
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return ""
        except sr.RequestError as exc:
            print(f"Speech service unreachable: {exc}")
            return ""

    def speak(self, text):
        """Speak sentence by sentence, preparing the next while one plays."""
        print(f"JARVIS: {text}")
        sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        try:
            with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(2) as pool:
                jobs = [pool.submit(self._synthesise, s, Path(folder) / f"{i}.mp3")
                        for i, s in enumerate(sentences)]
                for job in jobs:
                    self._play(job.result())
        except Exception as exc:  # text is already printed, so carry on
            print(f"Voice output failed: {exc}")

    @staticmethod
    def _synthesise(text, path):
        asyncio.run(edge_tts.Communicate(text, config.TTS_VOICE).save(str(path)))
        return path

    @staticmethod
    def _play(path):
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.wait(50)
        pygame.mixer.music.unload()  # releases the file so it can be deleted
