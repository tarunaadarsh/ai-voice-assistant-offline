# ShrutiAI -- Offline Hindi Voice Assistant

ShrutiAI is a fully offline, privacy-first Hindi voice assistant built for ARM-based embedded systems and desktop environments. It processes all speech recognition, natural language understanding, and text-to-speech synthesis entirely on-device, with zero cloud dependency.

---

## System Architecture

```
Microphone Input
      |
      v
+---------------------+
|   Vosk ASR Engine    |  <-- vosk-model-small-hi-0.22
|  (Speech-to-Text)    |
+---------------------+
      |
      v
+---------------------+
|  Intent Detection    |  <-- Keyword-based NLU (intents.py)
+---------------------+
      |
      v
+---------------------+
|  Response Engine     |  <-- hindi_chatbot.py
+---------------------+
      |
      v
+---------------------+
|  TTS Engine          |  <-- espeak-ng / piper-tts
|  (Text-to-Speech)    |
+---------------------+
      |
      v
   Speaker Output
```

---

## Core Components

| Module            | Responsibility                                                                 |
|-------------------|--------------------------------------------------------------------------------|
| `app.py`          | Desktop GUI application with animated orb interface (Tkinter canvas engine)    |
| `hindi_chatbot.py`| Core conversational engine -- intent routing, response generation, main loop   |
| `intents.py`      | Intent detection via keyword matching with prioritized multi-word triggers      |
| `speech_output.py`| Text-to-speech abstraction -- auto-selects piper-tts (Linux) or espeak-ng      |

---

## Supported Capabilities

| Domain              | Supported Queries                                                         |
|---------------------|---------------------------------------------------------------------------|
| Time and Date       | Current time, date, day of the week (Hindi locale)                        |
| Weather             | Local temperature and weather conditions (offline static data)            |
| Location Services   | Current area, nearest hospital, temple, bus stand, nearby landmarks       |
| Emergency Services  | Police (100), Ambulance (108), Fire (101) -- instant lookup               |
| System Control      | Volume adjustment, start/stop assistant                                   |
| Assistant Info      | Identity, capabilities, help guide                                        |
| Courtesy            | Greeting and acknowledgment responses                                     |

---

## Technology Stack

| Layer                  | Technology                                                              |
|------------------------|-------------------------------------------------------------------------|
| Speech Recognition     | Vosk ASR with Kaldi backend (`vosk-model-small-hi-0.22`)                |
| Natural Language       | Rule-based intent classification with keyword containment matching       |
| Text-to-Speech         | espeak-ng (Windows/fallback), piper-tts neural voice (Linux/ARM)        |
| Audio I/O              | PyAudio (PortAudio binding)                                             |
| User Interface         | Tkinter canvas with real-time animation engine (30 FPS render loop)     |
| Target Platform        | ARM Cortex-A (Raspberry Pi), x86-64 Desktop (Windows/Linux)            |

---

## Prerequisites

- Python 3.8 or higher
- espeak-ng (install separately: https://github.com/espeak-ng/espeak-ng)
- Working microphone and speaker/headphones

### Python Dependencies

```
vosk
pyaudio
```

---

## Setup Instructions

### 1. Install Dependencies

```bash
pip install vosk pyaudio
```

### 2. Download the Vosk Hindi Model

Download `vosk-model-small-hi-0.22` from https://alphacephei.com/vosk/models and extract it into the project root directory.

The directory structure must be:

```
project/
  app.py
  hindi_chatbot.py
  intents.py
  speech_output.py
  vosk-model-small-hi-0.22/
    am/
    conf/
    graph/
    ivector/
```

### 3. Run the Application

Desktop GUI mode:

```bash
python app.py
```

Terminal mode (headless / SSH):

```bash
python hindi_chatbot.py
```

---

## Usage

| Action                        | Voice Command                              |
|-------------------------------|--------------------------------------------|
| Activate assistant            | "Namaste Shruti" / "Shruti"                |
| Ask current time              | "Samay batao" / "Kitna baja hai"           |
| Ask today's date              | "Tareekh batao"                            |
| Ask day of the week           | "Aaj kaun sa din hai"                      |
| Check weather                 | "Mausam kaisa hai"                         |
| Check temperature             | "Tapmaan batao"                            |
| Find current location         | "Main kahan hoon"                          |
| Nearest hospital              | "Aspatal kahan hai"                        |
| Nearest temple                | "Mandir kahan hai"                         |
| Nearest bus stand             | "Bus stand kahan hai"                      |
| Emergency -- Police           | "Police ka number"                         |
| Emergency -- Ambulance        | "Ambulance ka number"                      |
| Emergency -- Fire             | "Aag lagi hai"                             |
| Volume control                | "Awaaz kam karo" / "Awaaz badhao"          |
| Shut down assistant           | "Band karo" / "Ruko"                       |

---

## GUI Controls

| Key         | Action                 |
|-------------|------------------------|
| Escape      | Exit the application   |
| F11         | Toggle fullscreen mode |

---

## Design Highlights

- **Zero Network Dependency**: All processing occurs on-device. No data leaves the system.
- **Low Latency**: Vosk provides real-time streaming ASR with sub-second recognition on ARM hardware.
- **Adaptive TTS**: Automatically selects the highest quality available TTS engine based on the host platform.
- **Animated Interface**: GPU-efficient canvas rendering with particle effects, pulsing orb, and real-time waveform visualization driven by assistant state.

---

## Project Structure

```
project/
  app.py              -- GUI application entry point
  hindi_chatbot.py     -- Conversational engine and CLI entry point
  intents.py           -- Intent definitions and detection logic
  speech_output.py     -- TTS engine abstraction layer
  README.md            -- Project documentation
```

---

## License

This project is developed for academic and research purposes.