"""
ShrutiAI — Futuristic Desktop UI
Google Assistant-inspired voice assistant interface.
Run: python app.py
"""

import tkinter as tk
import threading
import json
import math
import time
import random
import pyaudio
from vosk import Model, KaldiRecognizer

from intents import detect_intent, is_wake_word, STOP_WORD
from hindi_chatbot import (
    chatbot_reply, normalize, speak,
    RATE, CHUNK, MODEL_PATH
)

# ═══════════════════════ THEME ═══════════════════════

BG          = "#0A0A0F"
BG_DARK     = "#06060A"
SURFACE     = "#12121A"
CARD_USER   = "#1A1A2E"
CARD_BOT    = "#0F1A3E"
WHITE       = "#E8ECF4"
DIM         = "#5A5E72"
BRIGHT_DIM  = "#8890A8"

# Google-style orb colors per state
COLORS = {
    "idle":      ("#3B82F6", "#1D4ED8", "#1E40AF"),   # Blue
    "active":    ("#10B981", "#059669", "#047857"),     # Green
    "listening": ("#6366F1", "#4F46E5", "#4338CA"),    # Indigo/Purple
    "speaking":  ("#F59E0B", "#D97706", "#B45309"),    # Amber
    "loading":   ("#6B7280", "#4B5563", "#374151"),    # Grey
}

STATUS_HINDI = {
    "idle":      "बोलिए...",
    "active":    "सक्रिय",
    "listening": "सुन रहा हूँ...",
    "speaking":  "बोल रहा है...",
    "loading":   "लोड हो रहा है...",
}


# ═══════════════════════ PARTICLE ═══════════════════════

class Particle:
    """Floating background particle for ambient effect."""
    def __init__(self, canvas_w, canvas_h):
        self.x = random.uniform(0, canvas_w)
        self.y = random.uniform(0, canvas_h)
        self.r = random.uniform(1, 3)
        self.dx = random.uniform(-0.3, 0.3)
        self.dy = random.uniform(-0.3, 0.3)
        self.alpha = random.uniform(0.2, 0.6)
        self.w = canvas_w
        self.h = canvas_h

    def update(self):
        self.x += self.dx
        self.y += self.dy
        if self.x < 0: self.x = self.w
        if self.x > self.w: self.x = 0
        if self.y < 0: self.y = self.h
        if self.y > self.h: self.y = 0


# ═══════════════════════ APP ═══════════════════════

class ShrutiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ShrutiAI")
        self.root.configure(bg=BG)
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda e: self.quit_app())
        self.root.bind("<F11>", lambda e: self._toggle_fs())

        self.running = True
        self._fs = True
        self._state = "loading"
        self._tick = 0
        self._wave_data = [0.0] * 16  # Waveform bar heights
        self._target_wave = [0.0] * 16
        self._user_msg = ""
        self._bot_msg = ""

        self._build_ui()
        self._animate()

        threading.Thread(target=self._assistant_loop, daemon=True).start()

    # ══════════════════ BUILD UI ══════════════════

    def _build_ui(self):
        # ─── Main canvas (full window) ───
        self.canvas = tk.Canvas(
            self.root, bg=BG, highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Get screen dimensions
        self.root.update_idletasks()
        self.W = self.root.winfo_screenwidth()
        self.H = self.root.winfo_screenheight()

        # Particles
        self.particles = [Particle(self.W, self.H) for _ in range(30)]
        self._particle_ids = []

        # ─── Title ───
        self.canvas.create_text(
            self.W // 2, 50,
            text="ShrutiAI",
            font=("Helvetica", 48, "bold"),
            fill="#3B82F6", tags="title"
        )
        self.canvas.create_text(
            self.W // 2, 95,
            text="ऑफलाइन हिंदी वॉइस असिस्टेंट",
            font=("Helvetica", 14), fill=DIM, tags="subtitle"
        )

        # ─── Central orb area ───
        self.orb_cx = self.W // 2
        self.orb_cy = self.H // 2 - 40
        self.orb_r = 70

        # Animated ring items (multiple layers)
        self._ring_ids = []
        for i in range(5):
            rid = self.canvas.create_oval(0, 0, 0, 0,
                outline="", width=2, tags="ring")
            self._ring_ids.append(rid)

        # Core orb (gradient illusion with layered circles)
        self._orb_layers = []
        for i in range(6):
            oid = self.canvas.create_oval(0, 0, 0, 0,
                fill="", outline="", tags="orb")
            self._orb_layers.append(oid)

        # Orb glow
        self._orb_glow = self.canvas.create_oval(0, 0, 0, 0,
            fill="", outline="", tags="glow")

        # ─── Waveform bars ───
        self._bar_ids = []
        bar_count = 16
        bar_width = 6
        bar_gap = 5
        total_w = bar_count * (bar_width + bar_gap)
        bar_start_x = self.orb_cx - total_w // 2
        bar_y = self.orb_cy + self.orb_r + 50

        for i in range(bar_count):
            bx = bar_start_x + i * (bar_width + bar_gap)
            bid = self.canvas.create_rectangle(
                bx, bar_y, bx + bar_width, bar_y,
                fill="#3B82F6", outline="", tags="bar"
            )
            self._bar_ids.append(bid)

        # ─── Status text ───
        self._status_id = self.canvas.create_text(
            self.W // 2, bar_y + 40,
            text="● " + STATUS_HINDI["loading"],
            font=("Helvetica", 18, "bold"),
            fill=DIM, tags="status"
        )

        # ─── Conversation cards ───
        card_w = min(700, self.W - 120)
        card_x = (self.W - card_w) // 2
        card_y = bar_y + 75

        # User card background
        self.canvas.create_rectangle(
            card_x, card_y, card_x + card_w, card_y + 70,
            fill=CARD_USER, outline="#1E2040", width=1,
            tags="user_card"
        )
        self.canvas.create_text(
            card_x + 20, card_y + 14,
            text="🧑  आपने कहा", font=("Helvetica", 10),
            fill=DIM, anchor="w", tags="user_header"
        )
        self._user_text_id = self.canvas.create_text(
            card_x + 20, card_y + 44,
            text="—", font=("Helvetica", 18),
            fill=WHITE, anchor="w", width=card_w - 40,
            tags="user_text"
        )

        # Bot card background
        bot_y = card_y + 82
        self.canvas.create_rectangle(
            card_x, bot_y, card_x + card_w, bot_y + 70,
            fill=CARD_BOT, outline="#0F2050", width=1,
            tags="bot_card"
        )
        self.canvas.create_text(
            card_x + 20, bot_y + 14,
            text="🤖  श्रुति", font=("Helvetica", 10),
            fill="#60A5FA", anchor="w", tags="bot_header"
        )
        self._bot_text_id = self.canvas.create_text(
            card_x + 20, bot_y + 44,
            text="—", font=("Helvetica", 18),
            fill="#10B981", anchor="w", width=card_w - 40,
            tags="bot_text"
        )

        # ─── Exit button ───
        btn_y = self.H - 55
        self._exit_bg = self.canvas.create_rectangle(
            self.W // 2 - 70, btn_y - 18,
            self.W // 2 + 70, btn_y + 18,
            fill="#DC2626", outline="", tags="exit_btn"
        )
        self._exit_txt = self.canvas.create_text(
            self.W // 2, btn_y,
            text="✕  बंद करें", font=("Helvetica", 13, "bold"),
            fill=WHITE, tags="exit_btn"
        )
        self.canvas.tag_bind("exit_btn", "<Button-1>", lambda e: self.quit_app())
        self.canvas.tag_bind("exit_btn", "<Enter>",
            lambda e: self.canvas.itemconfig(self._exit_bg, fill="#B91C1C"))
        self.canvas.tag_bind("exit_btn", "<Leave>",
            lambda e: self.canvas.itemconfig(self._exit_bg, fill="#DC2626"))

        # Footer
        self.canvas.create_text(
            self.W // 2, self.H - 18,
            text="Esc = बाहर  |  F11 = विंडो मोड",
            font=("Helvetica", 9), fill="#3A3E52"
        )

    # ══════════════════ ANIMATION ══════════════════

    def _animate(self):
        if not self.running:
            return

        self._tick += 1
        t = self._tick * 0.04
        state = self._state
        c1, c2, c3 = COLORS.get(state, COLORS["idle"])
        cx, cy, R = self.orb_cx, self.orb_cy, self.orb_r

        # ── Floating particles ──
        for pid in self._particle_ids:
            self.canvas.delete(pid)
        self._particle_ids.clear()

        for p in self.particles:
            p.update()
            gray = int(40 + 20 * p.alpha)
            color = f"#{gray:02x}{gray:02x}{int(gray * 1.3):02x}"
            pid = self.canvas.create_oval(
                p.x - p.r, p.y - p.r, p.x + p.r, p.y + p.r,
                fill=color, outline="", tags="particle"
            )
            self._particle_ids.append(pid)
            self.canvas.tag_lower("particle")

        # ── Pulsing rings ──
        for i, rid in enumerate(self._ring_ids):
            phase = t + i * 0.7
            pulse = 1.0 + 0.15 * math.sin(phase)
            r = (R + 15 + i * 18) * pulse
            self.canvas.coords(rid, cx - r, cy - r, cx + r, cy + r)
            alpha = max(0.05, 0.4 - i * 0.08)
            ring_c = self._lerp_color(BG, c1, alpha)
            w = max(1, 3 - i * 0.5)
            self.canvas.itemconfig(rid, outline=ring_c, width=w)

        # ── Core orb (layered gradient) ──
        for i, oid in enumerate(self._orb_layers):
            frac = i / len(self._orb_layers)
            br = R * (1.0 - frac * 0.6)
            wobble = 2 * math.sin(t * 1.5 + i)
            color = self._lerp_color(c3, c1, frac)
            self.canvas.coords(oid,
                cx - br + wobble, cy - br,
                cx + br + wobble, cy + br)
            self.canvas.itemconfig(oid, fill=color, outline="")

        # ── Orb glow ──
        gr = R + 25 + 5 * math.sin(t)
        glow_c = self._lerp_color(BG, c1, 0.15)
        self.canvas.coords(self._orb_glow,
            cx - gr, cy - gr, cx + gr, cy + gr)
        self.canvas.itemconfig(self._orb_glow, fill=glow_c, outline="")
        self.canvas.tag_lower("glow")
        self.canvas.tag_lower("particle")

        # ── Waveform bars ──
        bar_y_base = cy + R + 50
        is_active = state in ("listening", "speaking", "active")

        for i in range(len(self._bar_ids)):
            if is_active:
                self._target_wave[i] = random.uniform(8, 45)
            else:
                self._target_wave[i] = random.uniform(2, 6)

            # Smooth lerp
            self._wave_data[i] += (self._target_wave[i] - self._wave_data[i]) * 0.15
            h = self._wave_data[i]

            bx1, _, bx2, _ = self.canvas.coords(self._bar_ids[i])
            self.canvas.coords(self._bar_ids[i],
                bx1, bar_y_base - h, bx2, bar_y_base + h)

            bar_color = self._lerp_color(c2, c1, abs(math.sin(t + i * 0.3)))
            self.canvas.itemconfig(self._bar_ids[i], fill=bar_color)

        # ── Status text ──
        self.canvas.itemconfig(self._status_id,
            text="● " + STATUS_HINDI.get(state, ""),
            fill=c1)

        # ── Title color pulse ──
        title_c = self._lerp_color("#3B82F6", c1, 0.5 + 0.5 * math.sin(t * 0.5))
        self.canvas.itemconfig("title", fill=title_c)

        # Schedule next frame (~30 fps)
        self.root.after(33, self._animate)

    # ══════════════════ COLOR UTILS ══════════════════

    @staticmethod
    def _lerp_color(hex1, hex2, t):
        """Linear interpolate between two hex colors."""
        t = max(0, min(1, t))
        r1, g1, b1 = int(hex1[1:3], 16), int(hex1[3:5], 16), int(hex1[5:7], 16)
        r2, g2, b2 = int(hex2[1:3], 16), int(hex2[3:5], 16), int(hex2[5:7], 16)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ══════════════════ UI SETTERS ══════════════════

    def _set_state(self, state):
        self._state = state

    def _set_user(self, text):
        self.root.after(0, lambda: self.canvas.itemconfig(
            self._user_text_id, text=text))

    def _set_bot(self, text):
        self.root.after(0, lambda: self.canvas.itemconfig(
            self._bot_text_id, text=text))

    def _toggle_fs(self):
        self._fs = not self._fs
        self.root.attributes("-fullscreen", self._fs)

    # ══════════════════ ASSISTANT LOOP ══════════════════

    def _assistant_loop(self):
        try:
            model = Model(MODEL_PATH)
            recognizer = KaldiRecognizer(model, RATE)
        except Exception as e:
            self._set_bot(f"Model error: {e}")
            return

        try:
            audio = pyaudio.PyAudio()
            stream = audio.open(
                format=pyaudio.paInt16, channels=1,
                rate=RATE, input=True,
                frames_per_buffer=CHUNK
            )
        except Exception as e:
            self._set_bot(f"Mic error: {e}")
            return

        ACTIVATION_MSG = "मैं श्रुति एआई हूँ, बताइए आपको क्या चाहिए?"
        self._set_state("idle")

        try:
            while self.running:
                data = stream.read(CHUNK, exception_on_overflow=False)
                if not recognizer.AcceptWaveform(data):
                    continue

                result = json.loads(recognizer.Result())
                user_text = result.get("text", "").strip()
                if not user_text:
                    continue

                self._set_user(user_text)

                # ── Wake word ──
                if is_wake_word(user_text):
                    self._set_state("active")
                    self._set_bot(ACTIVATION_MSG)

                    stream.stop_stream()
                    speak(ACTIVATION_MSG)
                    stream.start_stream()

                    self._set_state("listening")

                    while self.running:
                        data = stream.read(CHUNK, exception_on_overflow=False)
                        if not recognizer.AcceptWaveform(data):
                            continue
                        result = json.loads(recognizer.Result())
                        cmd = result.get("text", "").strip()
                        if not cmd:
                            continue

                        self._set_user(cmd)
                        reply = chatbot_reply(cmd)

                        self._set_state("speaking")
                        self._set_bot(reply)

                        stream.stop_stream()
                        speak(reply)
                        stream.start_stream()

                        if STOP_WORD in cmd or "रुको" in cmd:
                            self.root.after(600, self.quit_app)
                            return
                        break

                    self._set_state("idle")
                    continue

                # ── Direct command ──
                self._set_state("listening")
                reply = chatbot_reply(user_text)

                self._set_state("speaking")
                self._set_bot(reply)

                stream.stop_stream()
                speak(reply)
                stream.start_stream()

                if STOP_WORD in user_text or "रुको" in user_text:
                    self.root.after(600, self.quit_app)
                    return

                self._set_state("idle")

        except Exception:
            pass
        finally:
            stream.stop_stream()
            stream.close()
            audio.terminate()

    # ══════════════════ QUIT ══════════════════

    def quit_app(self):
        self.running = False
        try:
            self.root.destroy()
        except Exception:
            pass


def main():
    root = tk.Tk()
    ShrutiApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
