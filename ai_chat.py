import tkinter as tk
from tkinter import ttk
import threading
from groq import Groq

BG       = "#1e1e2e"
PANEL    = "#2a2a3d"
ACCENT   = "#f97316"
TEXT     = "#e2e8f0"
MUTED    = "#94a3b8"
ENTRY_BG = "#16213e"
SUCCESS  = "#22c55e"

from config import API_KEY

class AIChatWindow(tk.Toplevel):
    def __init__(self, parent, customer_info=None):
        super().__init__(parent)
        self.title("🤖 AI Mechanic Assistant")
        self.geometry("600x700")
        self.configure(bg=BG)
        self.resizable(False, False)

        self._client = Groq(api_key=API_KEY)
        self._history = []
        self._customer_info = customer_info

        self._build_ui()
        self._send_welcome()

    def _build_ui(self):

        # ── Header ──
        hdr = tk.Frame(self, bg=PANEL)
        hdr.pack(fill="x")

        tk.Label(hdr, text="🤖  AI Mechanic Assistant",
                 font=("Arial", 14, "bold"),
                 bg=PANEL, fg=ACCENT).pack(side="left", padx=15, pady=12)

        tk.Label(hdr, text="Powered by Bike Service Center",
                 font=("Arial", 9),
                 bg=PANEL, fg=MUTED).pack(side="right", padx=15)

        # ── Chat Area ──
        chat_frame = tk.Frame(self, bg=BG)
        chat_frame.pack(fill="both", expand=True, padx=15, pady=10)

        self._chat_box = tk.Text(
            chat_frame,
            font=("Arial", 11),
            bg=ENTRY_BG, fg=TEXT,
            relief="flat", wrap="word",
            state="disabled",
            padx=10, pady=10
        )
        self._chat_box.pack(side="left", fill="both", expand=True)

        vsb = ttk.Scrollbar(chat_frame, orient="vertical",
                            command=self._chat_box.yview)
        self._chat_box.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        # Text colors
        self._chat_box.tag_configure("user",
            foreground=ACCENT, font=("Arial", 11, "bold"))
        self._chat_box.tag_configure("ai",
            foreground=TEXT, font=("Arial", 11))
        self._chat_box.tag_configure("thinking",
            foreground=MUTED, font=("Arial", 10, "italic"))
        self._chat_box.tag_configure("error",
            foreground="#ef4444", font=("Arial", 10))

        # ── Input Area ──
        input_frame = tk.Frame(self, bg=PANEL)
        input_frame.pack(fill="x", padx=15, pady=(0, 15))

        self._input = tk.Entry(
            input_frame,
            font=("Arial", 12),
            bg=ENTRY_BG, fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=MUTED,
            highlightcolor=ACCENT
        )
        self._input.pack(side="left", fill="x",
                         expand=True, padx=(10, 8), pady=10)
        self._input.bind("<Return>", lambda e: self._send_message())
        self._input.focus()

        tk.Button(input_frame, text="Send ➤",
                  command=self._send_message,
                  font=("Arial", 11, "bold"),
                  bg=ACCENT, fg="white",
                  activebackground=SUCCESS,
                  bd=0, padx=14, pady=6,
                  cursor="hand2", relief="flat"
                  ).pack(side="right", padx=(0, 10))

        # ── Quick Questions ──
        q_frame = tk.Frame(self, bg=BG)
        q_frame.pack(fill="x", padx=15, pady=(0, 10))

        tk.Label(q_frame, text="Quick:",
                 font=("Arial", 9),
                 bg=BG, fg=MUTED).pack(side="left")

        quick_questions = [
            "Oil change কখন লাগে?",
            "Brake problem এর লক্ষণ?",
            "Engine noise কেন হয়?",
        ]
        for q in quick_questions:
            tk.Button(q_frame, text=q,
                      command=lambda x=q: self._quick_ask(x),
                      font=("Arial", 9),
                      bg=PANEL, fg=TEXT,
                      bd=0, padx=8, pady=3,
                      cursor="hand2", relief="flat"
                      ).pack(side="left", padx=4)

    def _append_chat(self, sender, message, tag):
        self._chat_box.configure(state="normal")
        self._chat_box.insert("end", f"{sender}\n", tag)
        self._chat_box.insert("end", f"{message}\n\n", "ai")
        self._chat_box.configure(state="disabled")
        self._chat_box.see("end")

    def _send_welcome(self):
        welcome = (
            "Hello! I am your AI Mechanic Assistant.\n"
            "Feel free to ask any bike-related questions, including:\n"
            "• Service and Maintenance Guidance\n"
            "• Bike Problems and Troubleshooting\n"
            "• Repair and Cost Estimates"
        )
        self._append_chat("🤖 Assistant", welcome, "ai")

    def _send_message(self):
        msg = self._input.get().strip()
        if not msg:
            return

        self._input.delete(0, tk.END)
        self._append_chat("👤 You", msg, "user")

        # Thinking indicator
        self._chat_box.configure(state="normal")
        self._chat_box.insert("end", "🤖 Thinking...\n\n", "thinking")
        self._chat_box.configure(state="disabled")
        self._chat_box.see("end")

        # Background thread এ API call
        threading.Thread(
            target=self._get_ai_response,
            args=(msg,),
            daemon=True
        ).start()

    def _get_ai_response(self, user_message):
        try:
            self._history.append({
                "role": "user",
                "content": user_message
            })

            response = self._client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert bike mechanic assistant.
                        Detect the language of the user's message and always reply in the same language.
                        If the user writes in Bengali, reply in Bengali.
                        If the user writes in English, reply in English.
                        Give short, clear and helpful answers.
                        Help with bike service, repair, and maintenance topics.
                        When mentioning cost, use Indian Rupee (Rs.).
"""
                    }
                ] + self._history,
                max_tokens=1000
            )

            ai_reply = response.choices[0].message.content

            self._history.append({
                "role": "assistant",
                "content": ai_reply
            })

            self.after(0, self._update_chat, ai_reply)

        except Exception as e:
            self.after(0, self._show_error, str(e))

    def _update_chat(self, reply):
        self._chat_box.configure(state="normal")
        content = self._chat_box.get("1.0", "end")
        content = content.replace("🤖 Thinking...\n\n", "")
        self._chat_box.delete("1.0", "end")
        self._chat_box.insert("1.0", content)
        self._chat_box.configure(state="disabled")

        self._append_chat("🤖 Assistant", reply, "ai")

    def _show_error(self, error):
        self._chat_box.configure(state="normal")
        content = self._chat_box.get("1.0", "end")
        content = content.replace("🤖 Thinking...\n\n", "")
        self._chat_box.delete("1.0", "end")
        self._chat_box.insert("1.0", content)
        self._chat_box.configure(state="disabled")

        self._append_chat("❌ Error", error, "error")

    def _quick_ask(self, question):
        self._input.delete(0, tk.END)
        self._input.insert(0, question)
        self._send_message()