import tkinter as tk
from tkinter import font
import requests
from PIL import Image, ImageTk
from io import BytesIO
import threading
import random

BG = "#1a1a2e"
CARD = "#16213e"
ACCENT = "#f5a623"
TEXT = "#f0e6d3"
MUTED = "#6b7280"
BTN_BG = "#f5a623"
BTN_FG = "#1a1a2e"

QUIPS = [
    "Here's your duck, no strings attached.",
    "Freshly fetched from the pond.",
    "One duck, as requested. 🦆",
    "This duck is judging you.",
    "Quack.",
    "A duck a day keeps the doctor away.",
    "Certified premium duck.",
    "This one took a while to find. Worth it.",
    "The duck has arrived.",
    "Duck acquired. You're welcome.",
]

class DuckApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🦆 Daily Duck")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.root.geometry("480x620")
        icon = tk.PhotoImage(file="duck-icon.png")  # Make sure to have a duck_icon.png in the same directory
        self.root.iconphoto(True, icon)

        self._current_photo = None
        self._build_ui()
        self._fetch_duck()

    def _build_ui(self):
        # Title bar
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=30, pady=(28, 0))

        title_font = font.Font(family="Georgia", size=26, weight="bold")
        sub_font = font.Font(family="Georgia", size=11, slant="italic")
        btn_font = font.Font(family="Courier", size=13, weight="bold")
        quip_font = font.Font(family="Georgia", size=10, slant="italic")

        tk.Label(header, text="🦆  Daily Duck", font=title_font,
                 bg=BG, fg=ACCENT).pack(anchor="w")
        tk.Label(header, text="one duck at a time", font=sub_font,
                 bg=BG, fg=MUTED).pack(anchor="w")

        # Divider
        tk.Frame(self.root, height=1, bg=ACCENT).pack(fill="x", padx=30, pady=(14, 18))

        # Image card
        self.card = tk.Frame(self.root, bg=CARD, bd=0, highlightthickness=2,
                             highlightbackground=ACCENT)
        self.card.pack(padx=30)

        self.image_label = tk.Label(self.card, bg=CARD, width=420, height=340)
        self.image_label.pack(padx=0, pady=0)

        # Status / quip
        self.quip_var = tk.StringVar(value="Fetching your duck...")
        self.quip_label = tk.Label(self.root, textvariable=self.quip_var,
                                   font=quip_font, bg=BG, fg=MUTED,
                                   wraplength=380, justify="center")
        self.quip_label.pack(pady=(14, 4))

        # Source URL
        self.url_var = tk.StringVar(value="")
        self.url_label = tk.Label(self.root, textvariable=self.url_var,
                                  font=font.Font(family="Courier", size=8),
                                  bg=BG, fg="#3d4452", wraplength=400)
        self.url_label.pack()

        # Button
        self.btn = tk.Button(
            self.root,
            text="ANOTHER DUCK →",
            font=btn_font,
            bg=BTN_BG, fg=BTN_FG,
            activebackground="#d4891a",
            activeforeground=BTN_FG,
            relief="flat",
            padx=24, pady=10,
            cursor="hand2",
            command=self._on_button_click,
        )
        self.btn.pack(pady=(18, 0))

        # Counter
        self.count = 0
        self.count_var = tk.StringVar(value="ducks seen: 0")
        tk.Label(self.root, textvariable=self.count_var,
                 font=font.Font(family="Courier", size=9),
                 bg=BG, fg=MUTED).pack(pady=(8, 0))

    def _on_button_click(self):
        self.btn.config(state="disabled", text="fetching...")
        self.quip_var.set("One moment, duck incoming...")
        self._fetch_duck()

    def _fetch_duck(self):
        threading.Thread(target=self._load_duck, daemon=True).start()

    def _load_duck(self):
        try:
            # Get random duck URL
            resp = requests.get("https://random-d.uk/api/v2/random", timeout=8)
            resp.raise_for_status()
            data = resp.json()
            url = data["url"]

            # Download the image
            img_resp = requests.get(url, timeout=10)
            img_resp.raise_for_status()

            img = Image.open(BytesIO(img_resp.content))

            # Fit inside 420x340
            img.thumbnail((420, 340), Image.LANCZOS)

            photo = ImageTk.PhotoImage(img)
            self.root.after(0, self._update_ui, photo, url)

        except Exception as e:
            self.root.after(0, self._show_error, str(e))

    def _update_ui(self, photo, url):
        self._current_photo = photo
        self.image_label.config(image=photo)
        self.quip_var.set(random.choice(QUIPS))
        self.url_var.set(url)
        self.count += 1
        self.count_var.set(f"ducks seen: {self.count}")
        self.btn.config(state="normal", text="ANOTHER DUCK →")

    def _show_error(self, msg):
        self.quip_var.set(f"Duck escaped. ({msg})")
        self.btn.config(state="normal", text="TRY AGAIN →")


if __name__ == "__main__":
    root = tk.Tk()
    app = DuckApp(root)
    root.mainloop()