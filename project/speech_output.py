# speech_output.py
# Offline Hindi TTS
# Uses espeak-ng with optimized parameters for best voice quality
# On Linux/RPi: auto-uses piper-tts for natural neural voice

import subprocess
import os
import sys
import tempfile
import shutil
import time

ENABLE_TTS = True

_TMP_DIR = tempfile.gettempdir()
_TMP_TEXT = os.path.join(_TMP_DIR, "shruti_tts.txt")
_TMP_WAV = os.path.join(_TMP_DIR, "shruti_tts.wav")

IS_WINDOWS = sys.platform == "win32"

# espeak-ng path
if IS_WINDOWS:
    ESPEAK_PATH = r"C:\Program Files\eSpeak NG\espeak-ng.exe"
else:
    ESPEAK_PATH = "espeak-ng"

# Piper voice (Linux/RPi only — natural neural voice)
PIPER_VOICE = "hi_IN-swara-medium"


# ───────── Engine: piper-tts (Linux/RPi — best quality) ─────────

def _has_piper():
    return shutil.which("piper") is not None


def _speak_piper(text):
    cmd = f'echo "{text}" | piper --model {PIPER_VOICE} --output_file {_TMP_WAV}'
    result = subprocess.run(cmd, shell=True, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(f"Piper: {result.stderr.decode()}")
    subprocess.call(["aplay", "-q", _TMP_WAV])


# ───────── Engine: espeak-ng (optimized for clarity) ─────────

def _speak_espeak(text):
    """espeak-ng with tuned parameters for clearer Hindi speech."""
    with open(_TMP_TEXT, "w", encoding="utf-8") as f:
        f.write(text)

    subprocess.call([
        ESPEAK_PATH,
        "-v", "hi",           # Standard Hindi voice (no variant = cleaner)
        "-s", "155",          # Natural pace
        "-p", "45",           # Balanced pitch
        "-a", "200",          # Full volume
        "-f", _TMP_TEXT
    ])


# ───────── Auto-detect best engine ─────────

TTS_ENGINE = "espeak"

if not IS_WINDOWS and _has_piper():
    TTS_ENGINE = "piper"
    print("🔊 TTS Engine: piper-tts (natural neural voice)")
else:
    print("🔊 TTS Engine: espeak-ng (optimized offline Hindi)")


# ───────── Public API ─────────

def speak(text):
    """Speak text using the best available offline TTS engine."""
    if not ENABLE_TTS or not text:
        return
    try:
        if TTS_ENGINE == "piper":
            _speak_piper(text)
        else:
            _speak_espeak(text)
    except Exception as e:
        try:
            _speak_espeak(text)
        except Exception:
            print(f"TTS Error: {e}")
