
import tkinter as tk
import sys
import math
import threading
import subprocess
import colorsys
import json
import queue
import time
import importlib
import hashlib
import os
from tkinter import filedialog, messagebox
from pathlib import Path

try:
    from knowledge_engine import search_knowledge
except ImportError:
    def search_knowledge(question):
        return []


# =====================================================
# CONFIGURATION
# =====================================================

BG = "#050b18"
PANEL = "#091629"
NEON = "#00d9ff"
BLUE = "#168cff"
WHITE = "#eafaff"
MUTED = "#66849c"
GREEN = "#00ff9d"

ANIMATION_DURATION = 2.0
FRAME_MS = 16

FULL_HEIGHT = 520
COMPACT_HEIGHT = 135


# =====================================================
# USB-FRIENDLY PATH DETECTION
# =====================================================

if getattr(sys, "frozen", False):

    EXE_DIR = Path(sys.executable).resolve().parent

    possible_locations = [
        EXE_DIR,
        EXE_DIR.parent,
        EXE_DIR.parent.parent
    ]

    BASE_DIR = EXE_DIR

    for location in possible_locations:
        if (
            (location / "llama-b13361-bin-win-cpu-x64" / "llama.exe").is_file()
            and (location / "models").is_dir()
        ):
            BASE_DIR = location
            break

else:
    BASE_DIR = Path(__file__).resolve().parent


if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


LLAMA_EXE = BASE_DIR / "llama-b13361-bin-win-cpu-x64" / "llama.exe"
MODEL_DIR = BASE_DIR / "models"
THEME_FILE = BASE_DIR / "jarvis_theme.json"

MODULES = [
    "AI CHAT",
    "JUNK CLEANER",
    "SECURITY",
    "FILE MANAGER",
    "PC MANAGER",
    "SETTINGS"
]

DEFAULT_THEME = {
    "primary": "#00d9ff",
    "secondary": "#168cff",
    "background": "#050b18",
    "panel": "#091629",
    "text": "#eafaff"
}

PRESETS = {
    "BLUE": DEFAULT_THEME.copy(),

    "GREEN": {
        "primary": "#00FF88",
        "secondary": "#009955",
        "background": "#04140D",
        "panel": "#09251A",
        "text": "#E5FFF0"
    },

    "RED": {
        "primary": "#FF334F",
        "secondary": "#AA102B",
        "background": "#18070B",
        "panel": "#2A0D16",
        "text": "#FFE8EC"
    },

    "YELLOW": {
        "primary": "#FFD600",
        "secondary": "#C49B00",
        "background": "#171405",
        "panel": "#29230B",
        "text": "#FFFBE5"
    },

    "PURPLE": {
        "primary": "#B266FF",
        "secondary": "#7135B5",
        "background": "#10071C",
        "panel": "#211034",
        "text": "#F5E9FF"
    },

    "PINK": {
        "primary": "#FF69B4",
        "secondary": "#D63384",
        "background": "#190914",
        "panel": "#2B1022",
        "text": "#FFEAF5"
    }
}


# =====================================================
# THEME STORAGE
# =====================================================

def load_theme():

    try:
        with open(THEME_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)

        theme = DEFAULT_THEME.copy()

        if isinstance(saved, dict):
            for key in theme:
                if key in saved and isinstance(saved[key], str):
                    theme[key] = saved[key]

        return theme

    except (OSError, ValueError, TypeError):
        return DEFAULT_THEME.copy()


def save_theme(theme):

    try:
        with open(THEME_FILE, "w", encoding="utf-8") as file:
            json.dump(theme, file, indent=4)

    except OSError as error:
        print("Theme save error:", error)


# =====================================================
# HOLOGRAM
# =====================================================

class Hologram(tk.Canvas):

    def __init__(self, parent, app):

        super().__init__(
            parent,
            bg=BG,
            height=FULL_HEIGHT,
            highlightthickness=0
        )

        self.app = app

        self.angle = 0.0
        self.progress = 0.0
        self.target = 0.0

        self.animation_start = None
        self.animation_from = 0.0

        self.animation_from_height = FULL_HEIGHT
        self.animation_to_height = FULL_HEIGHT

        self.cx = 550
        self.cy = 260

        self.modules = []
        self.arcs = []

        self.bind("<Configure>", self.resize_canvas)
        self.bind("<Button-1>", self.handle_orb_click)

        self.after(100, self.create_design)
        self.after(FRAME_MS, self.animate)

    def create_design(self):

        self.delete("all")

        self.cx = self.winfo_width() / 2
        self.cy = self.winfo_height() / 2

        self.core_glow = self.create_oval(
            0, 0, 0, 0,
            outline="#064d70",
            width=9
        )

        self.core = self.create_oval(
            0, 0, 0, 0,
            outline=NEON,
            width=3,
            fill=BG
        )

        self.core_inner = self.create_oval(
            0, 0, 0, 0,
            outline=BLUE,
            width=2
        )

        self.core_text = self.create_text(
            0, 0,
            text="J.A.R.V.I.S",
            fill=WHITE,
            font=("Segoe UI", 20, "bold")
        )

        self.core_subtitle = self.create_text(
            0, 0,
            text="PERSONAL AI SYSTEM",
            fill=NEON,
            font=("Segoe UI", 9)
        )

        self.orbit = self.create_oval(
            0, 0, 0, 0,
            outline="#087a9c",
            width=2
        )

        self.orbit_inner = self.create_oval(
            0, 0, 0, 0,
            outline="#07506e",
            width=1
        )

        self.modules = []

        for index, name in enumerate(MODULES):

            glow = self.create_oval(
                0, 0, 0, 0,
                outline="#075c80",
                width=3
            )

            body = self.create_oval(
                0, 0, 0, 0,
                fill=PANEL,
                outline=NEON,
                width=2
            )

            dot = self.create_oval(
                0, 0, 0, 0,
                fill=NEON,
                outline=""
            )

            label = self.create_text(
                0, 0,
                text=name,
                fill=WHITE,
                font=("Segoe UI", 9, "bold")
            )

            self.modules.append({
                "glow": glow,
                "body": body,
                "dot": dot,
                "label": label,
                "index": index
            })

        self.arcs = []

        for i in range(3):

            arc = self.create_arc(
                0, 0, 0, 0,
                start=i * 120,
                extent=75,
                style="arc",
                outline=NEON,
                width=2
            )

            self.arcs.append(arc)

        self.draw_frame()

    def resize_canvas(self, event):

        if hasattr(self, "core"):

            self.cx = event.width / 2
            self.cy = event.height / 2

            self.draw_frame()

    def get_orbit_radius(self):

        width = max(1, self.winfo_width())
        height = max(1, self.winfo_height())

        horizontal_limit = width / 2 - 38
        vertical_limit = height / 2 - 55

        return max(
            0,
            min(205, horizontal_limit, vertical_limit)
        )

    def handle_orb_click(self, event):

        if self.progress > 0.02:
            return

        for module in self.modules:

            x1, y1, x2, y2 = self.coords(module["body"])

            if x1 <= event.x <= x2 and y1 <= event.y <= y2:

                self.app.open_module(
                    MODULES[module["index"]]
                )

                return

    def set_compact(self, enabled=True):

        new_target = 1.0 if enabled else 0.0

        if new_target == self.target and self.animation_start is None:
            return

        self.animation_from = self.progress
        self.target = new_target
        self.animation_start = time.monotonic()

        if enabled:

            self.animation_from_height = max(
                COMPACT_HEIGHT,
                self.winfo_height()
            )

            self.animation_to_height = COMPACT_HEIGHT

            self.pack_configure(
                fill="x",
                expand=False
            )

        else:

            self.pack_configure(
                fill="both",
                expand=True
            )

            self.config(height=FULL_HEIGHT)

            self.root_update()

            self.animation_from_height = FULL_HEIGHT
            self.animation_to_height = FULL_HEIGHT

            self.cx = self.winfo_width() / 2
            self.cy = self.winfo_height() / 2

            self.draw_frame()

    def root_update(self):

        try:
            self.app.root.update_idletasks()
        except tk.TclError:
            pass

    def animate(self):

        if self.animation_start is not None:

            elapsed = time.monotonic() - self.animation_start

            amount = min(
                1.0,
                elapsed / ANIMATION_DURATION
            )

            eased = amount * amount * (3 - 2 * amount)

            self.progress = (
                self.animation_from
                + (self.target - self.animation_from) * eased
            )

            if self.target == 1.0:

                height = (
                    self.animation_from_height
                    + (
                        self.animation_to_height
                        - self.animation_from_height
                    ) * eased
                )

                self.config(height=max(1, int(height)))

            if amount >= 1.0:

                self.progress = self.target
                self.animation_start = None

                if self.target == 1.0:
                    self.finish_compact()
                else:
                    self.finish_expand()

        if self.progress < 0.98:
            self.angle += 0.025

        self.draw_frame()

        try:
            self.after(FRAME_MS, self.animate)
        except tk.TclError:
            pass

    def finish_compact(self):

        self.config(height=COMPACT_HEIGHT)
        self.cy = self.winfo_height() / 2
        self.draw_frame()

    def finish_expand(self):

        self.pack_configure(
            fill="both",
            expand=True
        )

        self.config(height=FULL_HEIGHT)

        self.root_update()

        self.cx = self.winfo_width() / 2
        self.cy = self.winfo_height() / 2

        self.draw_frame()

    def apply_colours(self):

        self.configure(bg=BG)

        if not hasattr(self, "core"):
            return

        self.itemconfigure(self.core, outline=NEON, fill=BG)
        self.itemconfigure(self.core_glow, outline=BLUE)
        self.itemconfigure(self.core_inner, outline=BLUE)
        self.itemconfigure(self.core_text, fill=WHITE)
        self.itemconfigure(self.core_subtitle, fill=NEON)
        self.itemconfigure(self.orbit, outline=BLUE)
        self.itemconfigure(self.orbit_inner, outline=BLUE)

        for module in self.modules:

            self.itemconfigure(
                module["body"],
                fill=PANEL,
                outline=NEON
            )

            self.itemconfigure(module["glow"], outline=BLUE)
            self.itemconfigure(module["dot"], fill=NEON)
            self.itemconfigure(module["label"], fill=WHITE)

        for arc in self.arcs:
            self.itemconfigure(arc, outline=NEON)

        self.draw_frame()

    def draw_frame(self):

        if not hasattr(self, "core"):
            return

        p = self.progress

        cx = self.cx
        cy = self.cy

        max_orbit = self.get_orbit_radius()

        radius = 88 - 53 * p

        self.coords(
            self.core,
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius
        )

        self.coords(
            self.core_glow,
            cx - radius - 8,
            cy - radius - 8,
            cx + radius + 8,
            cy + radius + 8
        )

        self.coords(
            self.core_inner,
            cx - radius * 0.75,
            cy - radius * 0.75,
            cx + radius * 0.75,
            cy + radius * 0.75
        )

        self.coords(self.core_text, cx, cy)

        self.itemconfigure(
            self.core_text,
            font=(
                "Segoe UI",
                max(9, int(20 - 10 * p)),
                "bold"
            )
        )

        self.coords(
            self.core_subtitle,
            cx,
            cy + 34 * (1 - p)
        )

        self.itemconfigure(
            self.core_subtitle,
            state="hidden" if p > 0.7 else "normal"
        )

        orbit_radius = max_orbit * (1 - p)

        self.coords(
            self.orbit,
            cx - orbit_radius,
            cy - orbit_radius,
            cx + orbit_radius,
            cy + orbit_radius
        )

        self.coords(
            self.orbit_inner,
            cx - orbit_radius * 0.85,
            cy - orbit_radius * 0.85,
            cx + orbit_radius * 0.85,
            cy + orbit_radius * 0.85
        )

        module_radius = max(0.5, 29 * (1 - p))

        for module in self.modules:

            i = module["index"]
            angle = self.angle + i * math.pi / 3

            x = cx + math.cos(angle) * orbit_radius
            y = cy + math.sin(angle) * orbit_radius

            r = module_radius

            self.coords(
                module["body"],
                x - r,
                y - r,
                x + r,
                y + r
            )

            self.coords(
                module["glow"],
                x - r - 5,
                y - r - 5,
                x + r + 5,
                y + r + 5
            )

            self.coords(
                module["dot"],
                x - r * 0.3,
                y - r * 0.3,
                x + r * 0.3,
                y + r * 0.3
            )

            self.coords(
                module["label"],
                x,
                y + r + 13
            )

            hidden = p > 0.96

            for key in ("body", "glow", "dot", "label"):

                self.itemconfigure(
                    module[key],
                    state="hidden" if hidden else "normal"
                )

        arc_radius = 110 - 55 * p

        for i, arc in enumerate(self.arcs):

            self.coords(
                arc,
                cx - arc_radius,
                cy - arc_radius,
                cx + arc_radius,
                cy + arc_radius
            )

            self.itemconfigure(
                arc,
                start=self.angle * 30 + i * 120,
                extent=75
            )


# =====================================================
# RIGHT CLICK TEXT MENU
# =====================================================

def install_text_menu(widget, editable=True):

    menu = tk.Menu(widget, tearoff=0)

    def copy():
        widget.event_generate("<<Copy>>")

    def paste():
        if editable:
            widget.event_generate("<<Paste>>")

    def cut():
        if editable:
            widget.event_generate("<<Cut>>")

    def delete_selection():
        if not editable:
            return

        try:
            if isinstance(widget, tk.Text):
                widget.delete("sel.first", "sel.last")
            else:
                widget.delete("sel.first", "sel.last")
        except tk.TclError:
            pass

    def select_all():

        if isinstance(widget, tk.Text):
            widget.tag_add("sel", "1.0", "end-1c")
        else:
            widget.select_range(0, "end")

    menu.add_command(label="Copy", command=copy)

    if editable:
        menu.add_command(label="Paste", command=paste)
        menu.add_command(label="Cut", command=cut)
        menu.add_command(label="Delete", command=delete_selection)

    menu.add_separator()
    menu.add_command(label="Select All", command=select_all)

    def show_menu(event):
        menu.tk_popup(event.x_root, event.y_root)
        return "break"

    widget.bind("<Button-3>", show_menu)


# =====================================================
# MAIN JARVIS APPLICATION
# =====================================================

class JarvisApp:

    def __init__(self, root):

        global BG, PANEL, NEON, BLUE, WHITE

        self.root = root
        self.theme = load_theme()

        BG = self.theme["background"]
        PANEL = self.theme["panel"]
        NEON = self.theme["primary"]
        BLUE = self.theme["secondary"]
        WHITE = self.theme["text"]

        root.title("PROJECT USB JARVIS")
        root.geometry("1100x750")
        root.minsize(750, 550)
        root.configure(bg=BG)

        self.active_module = None
        self.busy = False

        self.rainbow_running = False
        self.rainbow_job = None
        self.rainbow_hue = 0.0
        self.rainbow_button = None

        self.speech_queue = queue.Queue()

        self.header = tk.Frame(root, bg=BG)
        self.header.pack(fill="x", padx=22, pady=12)

        self.logo = tk.Label(
            self.header,
            text="J.A.R.V.I.S",
            bg=BG,
            fg=NEON,
            font=("Segoe UI", 21, "bold")
        )
        self.logo.pack(side="left")

        self.status = tk.Label(
            self.header,
            text="● SYSTEM ONLINE",
            bg=BG,
            fg=GREEN,
            font=("Segoe UI", 10)
        )
        self.status.pack(side="right")

        self.holo = Hologram(root, self)
        self.holo.pack(fill="both", expand=True)

        # Shared scrollable page for every module.

        self.content_view = tk.Frame(root, bg=PANEL)

        self.content_canvas = tk.Canvas(
            self.content_view,
            bg=PANEL,
            highlightthickness=0,
            borderwidth=0
        )

        self.content_scrollbar = tk.Scrollbar(
            self.content_view,
            orient="vertical",
            command=self.content_canvas.yview
        )

        self.content_canvas.configure(
            yscrollcommand=self.content_scrollbar.set
        )

        self.content_scrollbar.pack(side="right", fill="y")
        self.content_canvas.pack(side="left", fill="both", expand=True)

        self.content = tk.Frame(self.content_canvas, bg=PANEL)

        self.content_window = self.content_canvas.create_window(
            (0, 0),
            window=self.content,
            anchor="nw"
        )

        self.content.bind(
            "<Configure>",
            self.update_content_scrollregion
        )

        self.content_canvas.bind(
            "<Configure>",
            self.resize_content_window
        )

        self.content_view.pack_forget()
        self._wheel_bound = False

        self.root.after(300, self.check_speech)

    def update_content_scrollregion(self, event=None):

        try:
            self.content_canvas.configure(
                scrollregion=self.content_canvas.bbox("all")
            )
        except tk.TclError:
            pass

    def resize_content_window(self, event):

        try:
            self.content_canvas.itemconfigure(
                self.content_window,
                width=event.width
            )
        except tk.TclError:
            pass

    def _scroll_page(self, event):

        if self.active_module is None:
            return

        try:
            if getattr(event, "delta", 0):
                amount = -1 if event.delta > 0 else 1
                units = max(1, abs(event.delta) // 120)
                self.content_canvas.yview_scroll(amount * units, "units")

            elif getattr(event, "num", None) == 4:
                self.content_canvas.yview_scroll(-3, "units")

            elif getattr(event, "num", None) == 5:
                self.content_canvas.yview_scroll(3, "units")

        except tk.TclError:
            pass

        return "break"

    def bind_page_scrolling(self):

        if self._wheel_bound:
            return

        self.root.bind_all("<MouseWheel>", self._scroll_page)
        self.root.bind_all("<Button-4>", self._scroll_page)
        self.root.bind_all("<Button-5>", self._scroll_page)

        self._wheel_bound = True

    def unbind_page_scrolling(self):

        if not self._wheel_bound:
            return

        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")

        self._wheel_bound = False

    # -------------------------------------------------
    # THEME ENGINE
    # -------------------------------------------------

    def apply_theme_to_gui(self):

        global BG, PANEL, NEON, BLUE, WHITE

        BG = self.theme["background"]
        PANEL = self.theme["panel"]
        NEON = self.theme["primary"]
        BLUE = self.theme["secondary"]
        WHITE = self.theme["text"]

        self.root.configure(bg=BG)
        self.header.configure(bg=BG)
        self.content.configure(bg=PANEL)
        self.content_view.configure(bg=PANEL)
        self.content_canvas.configure(bg=PANEL)

        self.logo.configure(bg=BG, fg=NEON)

        if self.status.cget("text") == "● SYSTEM ONLINE":
            self.status.configure(bg=BG, fg=GREEN)
        else:
            self.status.configure(bg=BG)

        self.holo.apply_colours()
        self.update_widget_colours(self.content)

    def update_widget_colours(self, parent):

        for widget in parent.winfo_children():

            try:

                kind = widget.winfo_class()

                if kind in ("Frame", "Labelframe"):
                    widget.configure(bg=PANEL)

                elif kind == "Label":

                    current_text = widget.cget("text")

                    if "MODULE CONNECTION" in current_text:
                        widget.configure(bg=PANEL, fg="#ffcc55")
                    else:
                        widget.configure(bg=PANEL, fg=WHITE)

                elif kind == "Button":

                    widget.configure(
                        bg=BLUE,
                        fg=WHITE,
                        activebackground=NEON,
                        activeforeground=WHITE
                    )

                elif kind in ("Entry", "Text"):

                    widget.configure(
                        bg=BG,
                        fg=WHITE,
                        insertbackground=WHITE
                    )

                elif kind == "Scale":

                    widget.configure(
                        bg=PANEL,
                        fg=WHITE,
                        troughcolor=BLUE
                    )

            except tk.TclError:
                pass

            self.update_widget_colours(widget)

    def set_theme(self, theme):

        self.stop_rainbow()
        self.theme = theme.copy()
        save_theme(self.theme)
        self.apply_theme_to_gui()

    # -------------------------------------------------
    # NAVIGATION
    # -------------------------------------------------

    def open_module(self, name):

        if self.active_module is not None:
            return

        self.active_module = name
        self.holo.set_compact(True)

        self.content_view.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 12)
        )

        self.content_canvas.yview_moveto(0)
        self.bind_page_scrolling()

        self.root.after(
            250,
            lambda: self.build_module_screen(name)
        )

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def back_to_hologram(self):

        self.clear_content()
        self.unbind_page_scrolling()

        self.content_view.pack_forget()
        self.content_canvas.yview_moveto(0)

        self.active_module = None

        self.holo.pack_forget()
        self.holo.pack(fill="both", expand=True)

        self.root.update_idletasks()
        self.holo.set_compact(False)

    def add_back_button(self, parent):

        tk.Button(
            parent,
            text="← BACK TO HOLOGRAM",
            bg="#10243a",
            fg=NEON,
            activebackground=BLUE,
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            command=self.back_to_hologram
        ).pack(anchor="w", padx=15, pady=12)

    def add_heading(self, parent, title, subtitle=""):

        tk.Label(
            parent,
            text=title,
            bg=PANEL,
            fg=NEON,
            font=("Segoe UI", 19, "bold")
        ).pack(pady=(15, 5))

        if subtitle:
            tk.Label(
                parent,
                text=subtitle,
                bg=PANEL,
                fg=MUTED,
                font=("Segoe UI", 10)
            ).pack(pady=(0, 15))

    def build_module_screen(self, name):

        if self.active_module != name:
            return

        self.clear_content()

        if name == "AI CHAT":
            self.build_chat_screen()

        elif name == "SETTINGS":
            self.build_settings_screen()

        elif name == "SECURITY":
            self.build_security_screen()

        elif name in ("JUNK CLEANER", "FILE MANAGER", "PC MANAGER"):
            self.build_connected_module_screen(name)

        else:
            self.build_placeholder_screen(name)

    # -------------------------------------------------
    # AI CHAT
    # -------------------------------------------------

    def build_chat_screen(self):

        self.add_back_button(self.content)

        self.add_heading(
            self.content,
            "JARVIS AI CHAT",
            "OFFLINE KNOWLEDGE ENGINE"
        )

        self.chat = tk.Text(
            self.content,
            bg="#07101e",
            fg=WHITE,
            insertbackground=WHITE,
            font=("Segoe UI", 11),
            wrap="word",
            relief="flat",
            padx=12,
            pady=12,
            height=10,
            exportselection=False
        )

        self.chat.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=8
        )

        self.chat.tag_configure(
            "user",
            foreground=NEON,
            font=("Segoe UI", 10, "bold")
        )

        self.chat.tag_configure("jarvis", foreground=WHITE)
        self.chat.tag_configure("source", foreground=MUTED)

        install_text_menu(self.chat, editable=False)

        bottom = tk.Frame(self.content, bg=PANEL)
        bottom.pack(fill="x", padx=15, pady=12)

        self.entry = tk.Entry(
            bottom,
            bg="#10243a",
            fg=WHITE,
            insertbackground=WHITE,
            font=("Segoe UI", 12),
            relief="flat"
        )

        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=12,
            padx=(0, 10)
        )

        self.entry.bind("<Return>", self.submit)
        install_text_menu(self.entry)

        self.send_button = tk.Button(
            bottom,
            text="SEND",
            bg="#007fa3",
            fg="white",
            activebackground=NEON,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            command=self.submit
        )

        self.send_button.pack(
            side="right",
            ipadx=20,
            ipady=9
        )

        self.entry.focus_set()

    def add_message(self, name, message, tag):

        self.chat.insert("end", name + "\n", tag)
        self.chat.insert("end", message + "\n\n", tag)
        self.chat.see("end")

    def submit(self, event=None):

        if self.active_module != "AI CHAT":
            return "break"

        question = self.entry.get().strip()

        if not question or self.busy:
            return "break"

        self.entry.delete(0, "end")

        self.add_message("YOU", question, "user")

        self.busy = True

        self.status.config(
            text="● THINKING...",
            fg="#ffcc55"
        )

        self.send_button.config(state="disabled")

        threading.Thread(
            target=self.process_question,
            args=(question,),
            daemon=True
        ).start()

        return "break"

    # -------------------------------------------------
    # OFFLINE MODEL
    # -------------------------------------------------

    def get_model(self):

        if not MODEL_DIR.exists():
            return None

        preferred = [
            "qwen2.5-0.5b-instruct-q4_k_m.gguf",
            "qwen2.5-0.5b-instruct-q4_0.gguf",
            "qwen2.5-0.5b-instruct-q5_k_m.gguf",
            "qwen2.5-0.5b-instruct-fp16.gguf",
        ]

        for filename in preferred:

            candidate = MODEL_DIR / filename

            if candidate.is_file():
                return candidate

        try:
            models = sorted(
                MODEL_DIR.glob("*.gguf"),
                key=lambda item: item.stat().st_size
            )
        except OSError:
            return None

        return models[0] if models else None

    def ask_local_ai(self, question, knowledge):

        model = self.get_model()

        if not LLAMA_EXE.exists():
            raise FileNotFoundError(
                "llama.exe was not found:\n" + str(LLAMA_EXE)
            )

        if model is None:
            raise FileNotFoundError(
                "No GGUF model found in the models folder."
            )

        context = ""

        if knowledge:
            context = (
                "\nRelevant offline Knowledge Library information:\n"
                + knowledge + "\n"
            )

        # Qwen instruction format.
        prompt = (
            "<|im_start|>system\n"
            "You are JARVIS, a helpful offline AI assistant. "
            "Answer clearly and simply. Use provided library information "
            "when relevant. If unsure, say so. Do not pretend to have "
            "internet access.<|im_end|>\n"
            + context
            + "<|im_start|>user\n"
            + question
            + "<|im_end|>\n"
            + "<|im_start|>assistant\n"
        )

        command = [
            str(LLAMA_EXE),
            "cli",
            "-m", str(model),
            "-p", prompt,
            "-n", "160",
            "-c", "512",
            "-t", "2",
            "-st",
            "--simple-io",
            "--no-display-prompt"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=300,
            cwd=str(BASE_DIR)
        )

        if result.returncode != 0:

            raise RuntimeError(
                result.stderr[-2000:]
                or result.stdout[-2000:]
                or "Local AI engine error."
            )

        answer = result.stdout.strip()

        for token in (
            "<|im_start|>",
            "<|im_end|>",
            "<|endoftext|>"
        ):
            answer = answer.replace(token, "")

        answer = answer.strip()

        if not answer:
            raise RuntimeError("The AI returned an empty answer.")

        return answer

    def process_question(self, question):

        answer = ""
        source = "Local AI"

        try:

            knowledge = ""

            try:

                results = search_knowledge(question)

                if results:

                    knowledge = "\n\n".join(
                        str(item.get("content", ""))[:1500]
                        for item in results[:2]
                    )

                    source = "Local AI + Knowledge Library"

            except Exception as knowledge_error:

                source = "Local AI (Knowledge Library unavailable)"
                print("Knowledge search warning:", knowledge_error)

            answer = self.ask_local_ai(question, knowledge)

        except Exception as error:

            answer = (
                "I could not run the local AI model.\n\n"
                "Error: " + str(error)
            )

            source = "System"

        try:
            self.root.after(
                0,
                lambda a=answer, s=source: self.display_answer(a, s)
            )
        except tk.TclError:
            pass

    def display_answer(self, answer, source):

        if self.active_module != "AI CHAT":
            self.busy = False
            return

        self.add_message("JARVIS", answer, "jarvis")

        self.chat.insert(
            "end",
            "SOURCE: " + source + "\n\n",
            "source"
        )

        self.chat.see("end")

        self.status.config(
            text="● SYSTEM ONLINE",
            fg=GREEN
        )

        self.busy = False
        self.send_button.config(state="normal")

        if source != "System":
            self.speech_queue.put(answer)

    # -------------------------------------------------
    # VOICE
    # -------------------------------------------------

    def check_speech(self):

        try:

            answer = self.speech_queue.get_nowait()

            threading.Thread(
                target=self.speak_answer,
                args=(answer,),
                daemon=True
            ).start()

        except queue.Empty:
            pass

        try:
            self.root.after(300, self.check_speech)
        except tk.TclError:
            pass

    def speak_answer(self, answer):

        try:

            import pyttsx3

            engine = pyttsx3.init()
            engine.setProperty("rate", 165)
            engine.say(answer)
            engine.runAndWait()
            engine.stop()

        except Exception as error:
            print("Voice error:", error)

    # -------------------------------------------------
    # RAINBOW ENGINE
    # -------------------------------------------------

    def stop_rainbow(self):

        self.rainbow_running = False

        if self.rainbow_job is not None:

            try:
                self.root.after_cancel(self.rainbow_job)
            except tk.TclError:
                pass

            self.rainbow_job = None

        if self.rainbow_button is not None:

            try:
                self.rainbow_button.config(
                    text="🌈 START RAINBOW"
                )
            except tk.TclError:
                self.rainbow_button = None

    def start_rainbow(self):

        if self.rainbow_running:
            return

        self.rainbow_running = True

        if self.rainbow_button is not None:

            try:
                self.rainbow_button.config(
                    text="STOP RAINBOW"
                )
            except tk.TclError:
                self.rainbow_button = None

        def animate_rainbow():

            if not self.rainbow_running:
                self.rainbow_job = None
                return

            r, g, b = colorsys.hsv_to_rgb(
                self.rainbow_hue,
                1,
                1
            )

            colour = "#{:02X}{:02X}{:02X}".format(
                int(r * 255),
                int(g * 255),
                int(b * 255)
            )

            self.theme["primary"] = colour
            self.theme["secondary"] = colour

            self.apply_theme_to_gui()

            self.rainbow_hue = (
                self.rainbow_hue + 0.008
            ) % 1.0

            self.rainbow_job = self.root.after(
                80,
                animate_rainbow
            )

        animate_rainbow()

    # -------------------------------------------------
    # SETTINGS SCREEN
    # -------------------------------------------------

    def build_settings_screen(self):

        self.add_back_button(self.content)

        self.add_heading(
            self.content,
            "THEME STUDIO",
            "CHOOSE YOUR JARVIS COLOUR"
        )

        preset_frame = tk.Frame(self.content, bg=PANEL)
        preset_frame.pack(pady=8)

        for index, (name, theme) in enumerate(PRESETS.items()):

            tk.Button(
                preset_frame,
                text=name,
                width=12,
                bg=theme["secondary"],
                fg=theme["text"],
                activebackground=theme["primary"],
                activeforeground="white",
                relief="flat",
                font=("Segoe UI", 10, "bold"),
                command=lambda t=theme: self.set_theme(t)
            ).grid(
                row=index // 3,
                column=index % 3,
                padx=6,
                pady=6,
                ipadx=5,
                ipady=8
            )

        tk.Label(
            self.content,
            text="CUSTOM RGB COLOUR",
            bg=PANEL,
            fg=NEON,
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(12, 4))

        rgb_frame = tk.Frame(self.content, bg=PANEL)
        rgb_frame.pack(pady=5)

        self.rgb_sliders = {}

        def rgb_changed(value=None):

            if len(self.rgb_sliders) != 3:
                return

            r = int(self.rgb_sliders["RED"].get())
            g = int(self.rgb_sliders["GREEN"].get())
            b = int(self.rgb_sliders["BLUE"].get())

            colour = "#{:02X}{:02X}{:02X}".format(r, g, b)

            theme = self.theme.copy()
            theme["primary"] = colour
            theme["secondary"] = colour

            self.set_theme(theme)

        try:

            saved_colour = self.theme["primary"]

            initial_rgb = (
                int(saved_colour[1:3], 16),
                int(saved_colour[3:5], 16),
                int(saved_colour[5:7], 16)
            )

        except (KeyError, TypeError, ValueError):
            initial_rgb = (0, 217, 255)

        for name, value in zip(
            ("RED", "GREEN", "BLUE"),
            initial_rgb
        ):

            line = tk.Frame(rgb_frame, bg=PANEL)
            line.pack(fill="x", pady=2)

            tk.Label(
                line,
                text=name,
                width=8,
                bg=PANEL,
                fg=WHITE
            ).pack(side="left")

            slider = tk.Scale(
                line,
                from_=0,
                to=255,
                orient="horizontal",
                length=230,
                bg=PANEL,
                fg=WHITE,
                troughcolor="#18304D",
                highlightthickness=0,
                command=rgb_changed
            )

            self.rgb_sliders[name] = slider
            slider.pack(side="right")
            slider.set(value)

        self.rainbow_button = tk.Button(
            self.content,
            text="🌈 START RAINBOW",
            bg="#18243A",
            fg="white",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            command=self.toggle_rainbow
        )

        self.rainbow_button.pack(
            pady=10,
            ipadx=15,
            ipady=7
        )

        if self.rainbow_running:
            self.rainbow_button.config(text="STOP RAINBOW")

        def reset_theme():

            self.stop_rainbow()
            self.set_theme(DEFAULT_THEME.copy())

            for name, value in [
                ("RED", 0),
                ("GREEN", 217),
                ("BLUE", 255)
            ]:
                self.rgb_sliders[name].set(value)

        tk.Button(
            self.content,
            text="↺ RESET TO ORIGINAL BLUE",
            bg="#30394A",
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            command=reset_theme
        ).pack(pady=5)

        back_button = self.content.winfo_children()[0]

        def settings_back():

            save_theme(self.theme)
            self.back_to_hologram()

        back_button.configure(command=settings_back)

    def toggle_rainbow(self):

        if self.rainbow_running:
            self.stop_rainbow()
            save_theme(self.theme)
        else:
            self.start_rainbow()

    # -------------------------------------------------
    # EMBEDDED SECURITY SCANNER
    # -------------------------------------------------

    def build_security_screen(self):

        self.add_back_button(self.content)

        self.add_heading(
            self.content,
            "JARVIS SECURITY",
            "READ-ONLY SHA-256 FILE SCANNER"
        )

        info = tk.Label(
            self.content,
            text=(
                "Choose a file or folder to scan. JARVIS only reads files; "
                "it does not delete, quarantine, or run them.\n"
                "A clean result is not proof that a file is safe."
            ),
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 9),
            justify="center",
            wraplength=850
        )

        info.pack(padx=15, pady=(0, 8))

        controls = tk.Frame(self.content, bg=PANEL)
        controls.pack(fill="x", padx=15, pady=6)

        self.security_status = tk.Label(
            controls,
            text="● SECURITY ENGINE READY",
            bg=PANEL,
            fg=GREEN,
            font=("Segoe UI", 10, "bold")
        )

        self.security_status.pack(side="left", padx=6)

        self.security_cancel = threading.Event()
        self.security_busy = False

        self.security_output = tk.Text(
            self.content,
            bg="#07101e",
            fg=WHITE,
            insertbackground=WHITE,
            font=("Consolas", 9),
            wrap="word",
            relief="flat",
            height=12,
            padx=10,
            pady=10
        )

        self.security_output.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=8
        )

        self.security_output.tag_configure("good", foreground=GREEN)
        self.security_output.tag_configure("warn", foreground="#ffcc55")
        self.security_output.tag_configure("bad", foreground="#ff6666")

        self.security_output.insert(
            "end",
            "JARVIS SECURITY INITIALIZED\n"
            "Known-threat database: jarvis_threat_database.txt\n"
            "The local database may be incomplete.\n\n",
            "good"
        )

        buttons = tk.Frame(self.content, bg=PANEL)
        buttons.pack(fill="x", padx=15, pady=(0, 12))

        self.security_file_button = tk.Button(
            buttons,
            text="SCAN FILE",
            bg=BLUE,
            fg=WHITE,
            activebackground=NEON,
            relief="flat",
            command=self.security_choose_file
        )

        self.security_file_button.pack(
            side="left",
            padx=5,
            ipadx=12,
            ipady=6
        )

        self.security_folder_button = tk.Button(
            buttons,
            text="SCAN FOLDER",
            bg=BLUE,
            fg=WHITE,
            activebackground=NEON,
            relief="flat",
            command=self.security_choose_folder
        )

        self.security_folder_button.pack(
            side="left",
            padx=5,
            ipadx=12,
            ipady=6
        )

        self.security_cancel_button = tk.Button(
            buttons,
            text="CANCEL",
            bg="#713b3b",
            fg=WHITE,
            relief="flat",
            state="disabled",
            command=self.security_cancel_scan
        )

        self.security_cancel_button.pack(
            side="left",
            padx=5,
            ipadx=12,
            ipady=6
        )

        self.security_report_button = tk.Button(
            buttons,
            text="OPEN REPORT",
            bg="#263b55",
            fg=WHITE,
            relief="flat",
            command=self.security_open_report
        )

        self.security_report_button.pack(
            side="right",
            padx=5,
            ipadx=12,
            ipady=6
        )

    def security_write(self, message, tag=None):

        if (
            not hasattr(self, "security_output")
            or not self.security_output.winfo_exists()
        ):
            return

        self.security_output.insert("end", message, tag or "good")
        self.security_output.see("end")

    def security_choose_file(self):

        filename = filedialog.askopenfilename(
            parent=self.root,
            title="Choose a file to scan"
        )

        if filename:
            self.security_start_scan([Path(filename)])

    def security_choose_folder(self):

        folder = filedialog.askdirectory(
            parent=self.root,
            title="Choose a folder to scan"
        )

        if not folder:
            return

        if not messagebox.askyesno(
            "Confirm scan",
            "Scan files in this folder and its subfolders?\n\n" + folder,
            parent=self.root
        ):
            return

        self.security_write("\nCollecting files...\n")
        self.security_set_busy(True)

        threading.Thread(
            target=self.security_collect_folder,
            args=(Path(folder),),
            daemon=True
        ).start()

    def security_collect_folder(self, folder):

        paths = []

        try:

            for path in folder.rglob("*"):

                if self.security_cancel.is_set():
                    break

                try:

                    if path.is_file() and not path.is_symlink():
                        paths.append(path)

                except OSError:
                    continue

            self.root.after(
                0,
                lambda items=paths: self.security_start_collected(items)
            )

        except Exception as error:

            self.root.after(
                0,
                lambda e=str(error): self.security_finish_error(e)
            )

    def security_start_collected(self, paths):

        if self.active_module != "SECURITY":
            return

        if self.security_cancel.is_set():

            self.security_set_busy(False)
            self.security_write("Scan cancelled.\n", "warn")

        elif not paths:

            self.security_set_busy(False)
            self.security_write(
                "No files found in the selected folder.\n",
                "warn"
            )

        else:

            self.security_start_scan(paths, already_busy=True)

    def security_start_scan(self, paths, already_busy=False):

        if self.security_busy and not already_busy:
            return

        self.security_cancel.clear()
        self.security_set_busy(True)

        self.security_output.delete("1.0", "end")
        self.security_write("JARVIS FILE SCAN STARTED\n\n")

        threading.Thread(
            target=self.security_scan_worker,
            args=(paths,),
            daemon=True
        ).start()

    def security_set_busy(self, active):

        self.security_busy = active
        state = "disabled" if active else "normal"

        for name in (
            "security_file_button",
            "security_folder_button"
        ):

            widget = getattr(self, name, None)

            if widget is not None and widget.winfo_exists():
                widget.config(state=state)

        if (
            hasattr(self, "security_cancel_button")
            and self.security_cancel_button.winfo_exists()
        ):

            self.security_cancel_button.config(
                state="normal" if active else "disabled"
            )

        if (
            hasattr(self, "security_status")
            and self.security_status.winfo_exists()
        ):

            self.security_status.config(
                text="● SCANNING..." if active else "● SECURITY ENGINE READY",
                fg="#ffcc55" if active else GREEN
            )

    def security_cancel_scan(self):

        if self.security_busy:

            self.security_cancel.set()

            self.security_status.config(
                text="● CANCELLING...",
                fg="#ffcc55"
            )

    def security_scan_worker(self, paths):

        database = BASE_DIR / "jarvis_threat_database.txt"
        report = BASE_DIR / "jarvis_scan_report.json"

        known = set()

        try:

            if database.exists():

                for line in database.read_text(
                    encoding="utf-8",
                    errors="ignore"
                ).splitlines():

                    value = line.strip().lower()

                    if (
                        len(value) == 64
                        and all(ch in "0123456789abcdef" for ch in value)
                    ):
                        known.add(value)

        except OSError:
            pass

        results = []

        scanned = 0
        matches = 0
        cautions = 0
        skipped = 0

        caution_ext = {
            ".exe", ".dll", ".scr", ".bat", ".cmd",
            ".ps1", ".vbs", ".js", ".msi", ".com"
        }

        for path in paths:

            if self.security_cancel.is_set():
                break

            try:

                if not path.is_file() or path.is_symlink():
                    continue

                digest = hashlib.sha256()

                with path.open("rb") as stream:

                    while True:

                        chunk = stream.read(1024 * 1024)

                        if not chunk:
                            break

                        digest.update(chunk)

                sha = digest.hexdigest()

                if sha in known:

                    verdict = "KNOWN THREAT HASH MATCH"
                    matches += 1

                elif path.suffix.lower() in caution_ext:

                    verdict = (
                        "CAUTION: EXECUTABLE FILE TYPE "
                        "(not proof of malware)"
                    )

                    cautions += 1

                else:

                    verdict = (
                        "NO KNOWN HASH MATCH "
                        "(not proof of safety)"
                    )

                results.append({
                    "file": str(path),
                    "sha256": sha,
                    "verdict": verdict
                })

                scanned += 1

                self.root.after(
                    0,
                    lambda v=verdict, f=str(path), h=sha:
                    self.security_display_result(v, f, h)
                )

            except (OSError, PermissionError):
                skipped += 1

        summary = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "files_scanned": scanned,
            "known_threat_matches": matches,
            "extension_warnings": cautions,
            "skipped": skipped,
            "cancelled": self.security_cancel.is_set(),
            "results": results
        }

        try:
            report.write_text(
                json.dumps(summary, indent=2),
                encoding="utf-8"
            )
        except OSError:
            pass

        self.root.after(
            0,
            lambda data=summary: self.security_finish_scan(data)
        )

    def security_display_result(self, verdict, filename, sha):

        if self.active_module != "SECURITY":
            return

        tag = (
            "bad" if verdict.startswith("KNOWN THREAT")
            else "warn" if verdict.startswith("CAUTION")
            else "good"
        )

        self.security_write(
            verdict + "\n"
            + filename + "\n"
            + "SHA256: " + sha + "\n\n",
            tag
        )

    def security_finish_scan(self, summary):

        self.security_set_busy(False)

        if self.active_module != "SECURITY":
            return

        self.security_write(
            "\n========== SCAN SUMMARY ==========\n"
            f"Files scanned: {summary['files_scanned']}\n"
            f"Known hash matches: {summary['known_threat_matches']}\n"
            f"File-type cautions: {summary['extension_warnings']}\n"
            f"Skipped: {summary['skipped']}\n"
            + ("Scan cancelled.\n" if summary["cancelled"] else "")
            + "Report: "
            + str(BASE_DIR / "jarvis_scan_report.json")
            + "\n",
            "warn" if (
                summary["known_threat_matches"]
                or summary["extension_warnings"]
            ) else "good"
        )

    def security_finish_error(self, error):

        self.security_set_busy(False)
        self.security_write("Scanner error: " + error + "\n", "bad")

    def security_open_report(self):

        report = BASE_DIR / "jarvis_scan_report.json"

        if not report.exists():

            messagebox.showinfo(
                "JARVIS Security",
                "No scan report exists yet.",
                parent=self.root
            )

            return

        try:
            os.startfile(str(report))

        except OSError as error:

            messagebox.showerror(
                "JARVIS Security",
                str(error),
                parent=self.root
            )

    # -------------------------------------------------
    # OTHER MODULES
    # -------------------------------------------------

    def build_connected_module_screen(self, name):

        self.add_back_button(self.content)

        self.add_heading(
            self.content,
            name,
            {
                "JUNK CLEANER": "SAFE TEMPORARY FILE CLEANUP",
                "FILE MANAGER": "BROWSE AND MANAGE YOUR FILES",
                "PC MANAGER": "LIVE COMPUTER HARDWARE INFORMATION"
            }.get(name, "JARVIS MODULE")
        )

        try:

            if name == "JUNK CLEANER":

                module = importlib.import_module("jarvis_cleaner")
                cleaner_class = getattr(module, "JarvisCleaner")

                self.cleaner_module = cleaner_class(
                    self.content,
                    embedded=True
                )

            elif name == "FILE MANAGER":

                module = importlib.import_module("jarvis_file_manager")
                manager_class = getattr(module, "JarvisFileManager")

                self.file_manager_module = manager_class(
                    self.content,
                    embedded=True
                )

            elif name == "PC MANAGER":

                module = importlib.import_module("jarvis_pc_manager")
                manager_class = getattr(module, "PCManager")

                self.pc_manager_module = manager_class(
                    self.content,
                    embedded=True
                )

            else:
                raise ValueError("Unknown embedded module: " + name)

        except Exception as error:

            tk.Label(
                self.content,
                text="MODULE COULD NOT LOAD",
                bg=PANEL,
                fg="#ffcc55",
                font=("Segoe UI", 13, "bold")
            ).pack(pady=15)

            tk.Label(
                self.content,
                text=type(error).__name__ + ": " + str(error),
                bg=PANEL,
                fg=WHITE,
                font=("Consolas", 9),
                justify="left",
                wraplength=850
            ).pack(padx=18, pady=8)

    def launch_existing_module(self, name):

        try:

            if name == "JUNK CLEANER":

                module = importlib.import_module("jarvis_cleaner")
                launcher = getattr(module, "launch_cleaner", None)

                if callable(launcher):
                    launcher(self.root)

                else:

                    cleaner_class = getattr(
                        module,
                        "JarvisCleaner",
                        None
                    )

                    if cleaner_class is None:
                        raise AttributeError(
                            "jarvis_cleaner.py needs JarvisCleaner(root) "
                            "or launch_cleaner(root)."
                        )

                    cleaner_window = tk.Toplevel(self.root)
                    cleaner_class(cleaner_window)

            elif name == "SECURITY":

                module = importlib.import_module("jarvis_security")

                launcher = getattr(
                    module,
                    "launch_security_window",
                    None
                )

                if callable(launcher):
                    launcher(self.root)

                else:

                    security_class = getattr(
                        module,
                        "JarvisSecurity",
                        None
                    )

                    if security_class is None:
                        raise AttributeError(
                            "jarvis_security.py needs "
                            "JarvisSecurity(root) or "
                            "launch_security_window(root)."
                        )

                    security_class(self.root)

            elif name == "FILE MANAGER":

                module = importlib.import_module("jarvis_file_manager")

                launcher = getattr(
                    module,
                    "launch_file_manager",
                    None
                )

                if callable(launcher):
                    launcher(self.root)

                else:

                    manager_class = getattr(
                        module,
                        "JarvisFileManager",
                        None
                    )

                    if manager_class is None:
                        raise AttributeError(
                            "jarvis_file_manager.py needs "
                            "JarvisFileManager(root) or "
                            "launch_file_manager(root)."
                        )

                    manager_class(self.root)

            elif name == "PC MANAGER":

                module = importlib.import_module("jarvis_pc_manager")

                launcher = getattr(
                    module,
                    "launch_pc_manager",
                    None
                )

                if callable(launcher):
                    launcher(self.root)

                else:

                    manager_class = getattr(
                        module,
                        "PCManager",
                        None
                    )

                    if manager_class is None:
                        raise AttributeError(
                            "jarvis_pc_manager.py needs "
                            "PCManager(root) or "
                            "launch_pc_manager(root)."
                        )

                    manager_class(self.root)

            else:
                raise ValueError("Unknown module: " + name)

            return True, "OK"

        except Exception as error:

            return False, (
                "Could not start " + name + ".\n\n"
                + type(error).__name__ + ": " + str(error)
            )

    def build_placeholder_screen(self, name):

        self.add_back_button(self.content)

        descriptions = {
            "JUNK CLEANER": "Temporary-file cleanup module.",
            "SECURITY": "JARVIS supplementary file scanner.",
            "FILE MANAGER": "Browse and manage your files.",
            "PC MANAGER": "View your computer's system information."
        }

        self.add_heading(
            self.content,
            name,
            descriptions.get(name, "JARVIS module")
        )

        tk.Label(
            self.content,
            text="MODULE CONNECTION PENDING",
            bg=PANEL,
            fg="#ffcc55",
            font=("Segoe UI", 13, "bold")
        ).pack(pady=15)

        tk.Label(
            self.content,
            text=(
                "This screen is inside the main JARVIS window.\n\n"
                "The standalone module needs to be integrated "
                "here before its controls can run."
            ),
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 11),
            justify="center"
        ).pack(pady=12)


# =====================================================
# START JARVIS
# =====================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = JarvisApp(root)

    root.mainloop()
