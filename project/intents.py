# intents.py

STOP_WORD = "बंद"

WAKE_PHRASES = ["नमस्ते श्रुति", "namaste shruti"]
WAKE_KEYWORDS = ["श्रुति", "shruti"]

# Intent keywords — order matters: more specific multi-word triggers first
# Includes user-specified triggers PLUS extra variations for Vosk recognition
INTENTS = {
    # ── Control ──
    "STOP":        ["बंद", "रुको", "रुक"],
    "START":       ["शुरू"],

    # ── System Volume ──
    "VOLUME_DOWN": ["आवाज़ कम"],
    "VOLUME_UP":   ["आवाज़ बढ़"],

    # ── Assistant (multi-word triggers first) ──
    "IDENTITY":    ["तुम कौन", "आप कौन", "कौन हो", "क्या हो",
                    "नाम क्या", "तुम्हारा नाम", "आपका नाम", "नाम"],
    "CAPABILITY":  ["क्या कर सकते", "क्षमता"],
    "HELP":        ["मदद", "help", "सहायता"],

    # ── Time & Date ──
    "TIME":        ["समय", "टाइम", "घड़ी", "कितना बजा", "time", "बजे"],
    "DATE":        ["तारीख", "डेट", "date"],
    "DAY":         ["दिन", "वार", "कौन सा दिन"],

    # ── Weather ──
    "WEATHER":     ["मौसम", "weather", "बारिश", "गर्मी", "धूप"],
    "TEMPERATURE": ["तापमान", "डिग्री"],

    # ── Local Info (BEFORE Location so specific places match first) ──
    "HOSPITAL":    ["अस्पताल"],
    "TEMPLE":      ["मंदिर"],
    "BUS_STAND":   ["बस स्टैंड", "बस स्टेशन", "बस"],
    "LANDMARK":    ["नज़दीकी", "पास", "लैंडमार्क", "आसपास"],

    # ── Emergency ──
    "EMERGENCY":   ["पुलिस", "एम्बुलेंस", "आग"],

    # ── Location (generic — after specific places) ──
    "LOCATION":    ["कहाँ", "कहा", "लोकेशन", "जगह", "स्थान", "किधर"],

    # ── News ──
    "NEWS":        ["समाचार", "न्यूज़", "सुर्खियाँ"],

    # ── Courtesy ──
    "GREETING":    ["नमस्ते", "हेलो", "सुप्रभात", "शुभ"],
    "THANKS":      ["धन्यवाद", "थैंक", "शुक्रिया"],
}

EMERGENCY_NUMBERS = {
    "पुलिस": "100",
    "एम्बुलेंस": "108",
    "आग": "101",
}


def detect_intent(text):
    """Keyword containment matching — returns first matching intent."""
    for intent, keywords in INTENTS.items():
        for kw in keywords:
            if kw in text:
                return intent
    return "UNKNOWN"


def is_wake_word(text):
    """Check if the text contains the wake phrase or wake keyword."""
    for phrase in WAKE_PHRASES:
        if phrase in text:
            return True
    for kw in WAKE_KEYWORDS:
        if kw in text:
            return True
    return False
