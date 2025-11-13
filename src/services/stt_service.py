# src/services/stt_service.py

import whisper
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import tempfile
import os

from src.utils.config import WHISPER_MODEL, ENERGY_THRESHOLD, RECORD_TIMEOUT, PHRASE_TIMEOUT

class VoiceListener:
    def __init__(self):
        print("Initializing Whisper STT service...")
        self.model = whisper.load_model(WHISPER_MODEL)
        self.temp_dir = tempfile.mkdtemp()
        self.audio_path = os.path.join(self.temp_dir, "temp_audio.wav")
        self.samplerate = 16000  # Whisper works best with 16kHz
        self.phrase_time = None
        print(f"Whisper '{WHISPER_MODEL}' model loaded. Ready to listen.")

    def listen_for_voice(self):
        """
        Listens for a voice command and returns the transcribed text.
        """
        print("\nListening for a command...")

        audio_data = []
        is_speaking = False

        with sd.InputStream(samplerate=self.samplerate, channels=1, dtype='int16') as stream:
            while True:
                audio_chunk, overflowed = stream.read(1024)
                # Simple energy calculation
                energy = np.linalg.norm(audio_chunk) / 100.0

                if is_speaking:
                    audio_data.append(audio_chunk)
                    if energy < ENERGY_THRESHOLD:
                        if self.phrase_time is None:
                            self.phrase_time = np.datetime64('now')

                        time_since_last_sound = (np.datetime64('now') - self.phrase_time).astype('timedelta64[s]').astype(float)
                        if time_since_last_sound > PHRASE_TIMEOUT:
                            print("Silence detected, processing command...")
                            break
                    else:
                        self.phrase_time = None

                elif energy > ENERGY_THRESHOLD:
                    print("Speaking detected!")
                    is_speaking = True
                    audio_data.append(audio_chunk)

        if not audio_data:
            print("No audio recorded.")
            return None

        full_audio = np.concatenate(audio_data, axis=0)
        write(self.audio_path, self.samplerate, full_audio)

        try:
            result = self.model.transcribe(self.audio_path, fp16=False)
            text = result['text'].strip()
            if text: # Only return if transcription is not empty
                print(f"Transcription: '{text}'")
                return text
            else:
                return None
        except Exception as e:
            print(f"Error during transcription: {e}")
            return None