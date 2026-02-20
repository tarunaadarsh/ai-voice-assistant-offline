import pyaudio
import json
import re
from vosk import Model, KaldiRecognizer
from datetime import datetime

from intents import detect_intent, is_wake_word, STOP_WORD

# ================= CONFIG =================
RATE = 16000
CHUNK = 4000
MODEL_PATH = "vosk-model-small-hi-0.22"

# ================= LOCAL DATA =================
LOCAL_PROFILE = {
    "area": "कुन्द्रथुर",
    "city": "चेन्नई",
    "state": "तमिलनाडु"
}

LOCAL_WEATHER = {
    "temperature": "32°C",
    "condition": "धूप",
    "humidity": "60%"
}

LOCAL_LANDMARKS = [
    "कुन्द्रथुर मुरुगन मंदिर",
    "मंगडु",
    "पोरुर",
    "मदनंदपुरम",
    "श्री रामचंद्र अस्पताल"
]

EMERGENCY_NUMBERS = {
    "पुलिस": "100",
    "एम्बुलेंस": "108",
    "आग": "101"
}

HINDI_DAYS = {
    "Monday": "सोमवार",
    "Tuesday": "मंगलवार",
    "Wednesday": "बुधवार",
    "Thursday": "गुरुवार",
    "Friday": "शुक्रवार",
    "Saturday": "शनिवार",
    "Sunday": "रविवार"
}

from speech_output import speak


# ================= UTILS =================
def normalize(text):
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


# ================= INTENT HANDLERS =================
def handle_time():
    now = datetime.now().strftime("%H:%M")
    return f"अभी समय {now} है"


def handle_date():
    today = datetime.now().strftime("%d-%m-%Y")
    return f"आज की तारीख {today} है"


def handle_day():
    day_en = datetime.now().strftime("%A")
    day_hi = HINDI_DAYS.get(day_en, day_en)
    return f"आज {day_hi} है"


def handle_weather():
    return (
        f"{LOCAL_PROFILE['area']} में मौसम {LOCAL_WEATHER['condition']} है, "
        f"नमी {LOCAL_WEATHER['humidity']} है"
    )


def handle_temperature():
    return (
        f"{LOCAL_PROFILE['area']} में तापमान "
        f"{LOCAL_WEATHER['temperature']} है"
    )


def handle_location():
    return (
        f"आप {LOCAL_PROFILE['area']}, "
        f"{LOCAL_PROFILE['city']}, {LOCAL_PROFILE['state']} में हैं"
    )


def handle_hospital():
    return "नज़दीकी अस्पताल: श्री रामचंद्र अस्पताल, पोरुर"


def handle_temple():
    return "नज़दीकी मंदिर: कुन्द्रथुर मुरुगन मंदिर"


def handle_bus_stand():
    return "नज़दीकी बस स्टैंड: कुन्द्रथुर बस स्टैंड"


def handle_identity():
    return (
        "मैं श्रुति एआई हूँ, एक पूरी तरह ऑफलाइन हिंदी वॉइस असिस्टेंट "
        "जो आपकी प्राइवेसी का सम्मान करता है"
    )


def handle_capability():
    return (
        "मैं समय, तारीख, दिन, मौसम, तापमान, लोकेशन, "
        "नज़दीकी अस्पताल, मंदिर, बस स्टैंड, और आपातकालीन "
        "जानकारी दे सकता हूँ। आवाज़ नियंत्रण भी कर सकता हूँ।"
    )


def handle_help():
    return (
        "आप मुझसे पूछ सकते हैं: समय, तारीख, दिन, मौसम, "
        "तापमान, लोकेशन, अस्पताल, मंदिर, बस स्टैंड, "
        "आवाज़ कम या बढ़ाओ, और बहुत कुछ।"
    )


def handle_volume_down():
    try:
        subprocess.call(["amixer", "set", "Master", "10%-"])
        return "आवाज़ कम कर दी गई है"
    except Exception:
        return "आवाज़ नियंत्रण उपलब्ध नहीं है"


def handle_volume_up():
    try:
        subprocess.call(["amixer", "set", "Master", "10%+"])
        return "आवाज़ बढ़ा दी गई है"
    except Exception:
        return "आवाज़ नियंत्रण उपलब्ध नहीं है"


def handle_stop():
    return "ठीक है, मैं बंद हो रहा हूँ"


def handle_start():
    return "मैं तैयार हूँ, बताइए क्या करना है"


def handle_news():
    return "यह प्रणाली ऑफलाइन मोड में है, समाचार उपलब्ध नहीं हैं।"


def handle_thanks():
    return "आपका स्वागत है"


def handle_greeting():
    return "नमस्ते, मैं श्रुति एआई हूँ। आपकी कैसे मदद कर सकता हूँ?"


def handle_landmark():
    return "नज़दीकी स्थान हैं: " + ", ".join(LOCAL_LANDMARKS)


def handle_emergency(text):
    for key, number in EMERGENCY_NUMBERS.items():
        if key in text:
            return f"{key} का नंबर {number} है"
    return "आपातकालीन नंबर: पुलिस 100, एम्बुलेंस 108, आग 101"


# Map intent names to handler functions
INTENT_HANDLERS = {
    "TIME":        handle_time,
    "DATE":        handle_date,
    "DAY":         handle_day,
    "WEATHER":     handle_weather,
    "TEMPERATURE": handle_temperature,
    "LOCATION":    handle_location,
    "HOSPITAL":    handle_hospital,
    "TEMPLE":      handle_temple,
    "BUS_STAND":   handle_bus_stand,
    "LANDMARK":    handle_landmark,
    "IDENTITY":    handle_identity,
    "CAPABILITY":  handle_capability,
    "HELP":        handle_help,
    "VOLUME_DOWN": handle_volume_down,
    "VOLUME_UP":   handle_volume_up,
    "STOP":        handle_stop,
    "START":       handle_start,
    "NEWS":        handle_news,
    "THANKS":      handle_thanks,
    "GREETING":    handle_greeting,
}


def chatbot_reply(text):
    """Process normalized text and return a response."""
    text = normalize(text)
    intent = detect_intent(text)

    # Emergency needs the text to find which service
    if intent == "EMERGENCY":
        return handle_emergency(text)

    handler = INTENT_HANDLERS.get(intent)
    if handler:
        return handler()
    return "माफ़ कीजिए, मैं समझ नहीं पाया"


# ================= MAIN =================
def main():
    print("🔁 श्रुति एआई सक्रिय हो रहा है...")
    print("📦 Hindi Vosk Model लोड हो रहा है...")

    model = Model(MODEL_PATH)
    recognizer = KaldiRecognizer(model, RATE)

    audio = pyaudio.PyAudio()
    stream = audio.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=RATE,
        input=True,
        frames_per_buffer=CHUNK
    )

    ACTIVATION_MSG = "मैं श्रुति एआई हूँ, बताइए आपको क्या चाहिए?"

    print("🎧 'नमस्ते श्रुति' बोलकर शुरू करें या सीधे कमांड बोलें")
    print(f"❌ '{STOP_WORD}' बोलकर बंद करें\n")

    try:
        while True:
            data = stream.read(CHUNK, exception_on_overflow=False)

            if not recognizer.AcceptWaveform(data):
                continue

            result = json.loads(recognizer.Result())
            user_text = result.get("text", "").strip()

            if not user_text:
                continue

            print(f"\n🧑 User : {user_text}")

            # ── Check for wake word first ──
            if is_wake_word(user_text):
                print("🟢 Wake word detected!")
                stream.stop_stream()
                speak(ACTIVATION_MSG)
                stream.start_stream()
                print("🎤 अब अपना सवाल बोलें...")

                # Listen for one command after activation
                while True:
                    data = stream.read(CHUNK, exception_on_overflow=False)
                    if not recognizer.AcceptWaveform(data):
                        continue
                    result = json.loads(recognizer.Result())
                    cmd_text = result.get("text", "").strip()
                    if not cmd_text:
                        continue

                    print(f"\n🧑 User : {cmd_text}")
                    reply = chatbot_reply(cmd_text)
                    print(f"🤖 Bot  : {reply}")

                    stream.stop_stream()
                    speak(reply)
                    stream.start_stream()

                    if STOP_WORD in cmd_text or "रुको" in cmd_text:
                        raise KeyboardInterrupt

                    print("\n🎧 पैसिव मोड... 'नमस्ते श्रुति' बोलें या कमांड बोलें\n")
                    break
                continue

            # ── Direct command (no wake word needed) ──
            reply = chatbot_reply(user_text)
            print(f"🤖 Bot  : {reply}")

            stream.stop_stream()
            speak(reply)
            stream.start_stream()

            if STOP_WORD in user_text or "रुको" in user_text:
                break

    except KeyboardInterrupt:
        pass

    finally:
        stream.stop_stream()
        stream.close()
        audio.terminate()
        print("\n✅ श्रुति एआई बंद हो गया")


if __name__ == "__main__":
    main()

