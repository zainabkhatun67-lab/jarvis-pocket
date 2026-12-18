
import tkinter as tk
import json
import colorsys
from pathlib import Path

# ==================================
# JARVIS THEME STUDIO
# ==================================

SETTINGS_FILE = Path(__file__).with_name("jarvis_theme.json")

DEFAULT_THEME = {
    "primary": "#00BFFF",
    "secondary": "#0066CC",
    "background": "#050B18",
    "panel": "#0B1930",
    "text": "#E5F7FF"
}

THEMES = {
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
    }
}


def load_theme():
    try:
        with open(SETTINGS_FILE, "r") as file:
            saved = json.load(file)

        theme = DEFAULT_THEME.copy()
        theme.update(saved)

        return theme

    except (OSError, ValueError, TypeError):
        return DEFAULT_THEME.copy()


def save_theme(theme):
    try:
        with open(SETTINGS_FILE, "w") as file:
            json.dump(theme, file, indent=4)
    except OSError as error:
        print("JARVIS: Could not save theme:", error)


def launch_settings_window(root, apply_theme_callback=None):

    window = tk.Toplevel(root)
    window.title("JARVIS THEME STUDIO")
    window.geometry("560x720")
    window.configure(bg="#050B18")
    window.resizable(False, False)

    current_theme = load_theme()

    rainbow_running = False
    rainbow_job = None
    updating_sliders = False

    # ==================================
    # HEADER
    # ==================================

    title = tk.Label(
        window,
        text="J.A.R.V.I.S",
        font=("Segoe UI", 25, "bold"),
        fg=current_theme["primary"],
        bg="#050B18"
    )
    title.pack(pady=(18, 0))

    subtitle = tk.Label(
        window,
        text="THEME CONTROL CENTER",
        font=("Segoe UI", 10),
        fg="#8BA9C7",
        bg="#050B18"
    )
    subtitle.pack(pady=(0, 15))

    # ==================================
    # PREVIEW
    # ==================================

    preview = tk.Frame(
        window,
        bg=current_theme["panel"],
        height=110,
        highlightthickness=2,
        highlightbackground=current_theme["primary"]
    )
    preview.pack(fill="x", padx=30, pady=10)
    preview.pack_propagate(False)

    preview_label = tk.Label(
        preview,
        text="SYSTEM COLOUR PREVIEW",
        font=("Segoe UI", 15, "bold"),
        bg=current_theme["panel"],
        fg=current_theme["primary"]
    )
    preview_label.pack(expand=True)

    # ==================================
    # APPLY THEME
    # ==================================

    def apply_theme(theme, save=True):

        nonlocal current_theme

        current_theme = theme.copy()

        preview.configure(
            bg=current_theme["panel"],
            highlightbackground=current_theme["primary"]
        )

        preview_label.configure(
            bg=current_theme["panel"],
            fg=current_theme["primary"]
        )

        title.configure(fg=current_theme["primary"])

        if save:
            save_theme(current_theme)

        if apply_theme_callback:
            try:
                apply_theme_callback(current_theme.copy())
            except Exception as error:
                print("JARVIS theme callback error:", error)

    # ==================================
    # RAINBOW CONTROL
    # ==================================

    def stop_rainbow():

        nonlocal rainbow_running, rainbow_job

        rainbow_running = False

        if rainbow_job is not None:

            try:
                window.after_cancel(rainbow_job)
            except tk.TclError:
                pass

            rainbow_job = None

    def start_rainbow():

        nonlocal rainbow_running, rainbow_job

        stop_rainbow()

        rainbow_running = True

        hue = [0.0]

        def animate():

            nonlocal rainbow_job

            if not rainbow_running:
                return

            if not window.winfo_exists():
                return

            r, g, b = colorsys.hsv_to_rgb(
                hue[0], 1, 1
            )

            colour = "#{:02X}{:02X}{:02X}".format(
                int(r * 255),
                int(g * 255),
                int(b * 255)
            )

            theme = current_theme.copy()

            theme["primary"] = colour
            theme["secondary"] = colour

            apply_theme(theme, save=False)

            hue[0] = (hue[0] + 0.008) % 1.0

            rainbow_job = window.after(80, animate)

        animate()

    # ==================================
    # PRESET THEMES
    # ==================================

    tk.Label(
        window,
        text="PRESET THEMES",
        font=("Segoe UI", 12, "bold"),
        fg="white",
        bg="#050B18"
    ).pack(pady=(15, 8))

    preset_frame = tk.Frame(
        window,
        bg="#050B18"
    )
    preset_frame.pack()

    def choose_preset(name):

        stop_rainbow()

        theme = THEMES[name].copy()

        apply_theme(theme)

        update_sliders_from_theme()

    for name, colour in [
        ("BLUE", "#00BFFF"),
        ("GREEN", "#00FF88"),
        ("RED", "#FF334F")
    ]:

        tk.Button(
            preset_frame,
            text=name,
            width=12,
            font=("Segoe UI", 10, "bold"),
            bg="#10233D",
            fg=colour,
            activebackground="#203A58",
            activeforeground="white",
            relief="flat",
            command=lambda n=name: choose_preset(n)
        ).pack(side="left", padx=6)

    # ==================================
    # RAINBOW BUTTON
    # ==================================

    tk.Button(
        window,
        text="🌈  ACTIVATE RAINBOW MODE",
        font=("Segoe UI", 12, "bold"),
        bg="#18243A",
        fg="white",
        activebackground="#304568",
        relief="flat",
        command=start_rainbow
    ).pack(pady=18)

    # ==================================
    # RGB SLIDERS
    # ==================================

    tk.Label(
        window,
        text="CUSTOM RGB COLOUR",
        font=("Segoe UI", 12, "bold"),
        fg="white",
        bg="#050B18"
    ).pack(pady=8)

    sliders = {}

    def update_sliders_from_theme():

        nonlocal updating_sliders

        colour = current_theme["primary"]

        try:
            red = int(colour[1:3], 16)
            green = int(colour[3:5], 16)
            blue = int(colour[5:7], 16)
        except (ValueError, TypeError):
            red, green, blue = 0, 191, 255

        updating_sliders = True

        sliders["RED"].set(red)
        sliders["GREEN"].set(green)
        sliders["BLUE"].set(blue)

        updating_sliders = False

    def update_rgb(value=None):

        if updating_sliders:
            return

        stop_rainbow()

        red = int(sliders["RED"].get())
        green = int(sliders["GREEN"].get())
        blue = int(sliders["BLUE"].get())

        colour = "#{:02X}{:02X}{:02X}".format(
            red, green, blue
        )

        theme = current_theme.copy()

        theme["primary"] = colour
        theme["secondary"] = colour

        apply_theme(theme)

    for name, default in [
        ("RED", 0),
        ("GREEN", 191),
        ("BLUE", 255)
    ]:

        line = tk.Frame(
            window,
            bg="#050B18"
        )
        line.pack(fill="x", padx=35, pady=5)

        tk.Label(
            line,
            text=name,
            width=9,
            anchor="w",
            font=("Segoe UI", 10, "bold"),
            fg="white",
            bg="#050B18"
        ).pack(side="left")

        slider = tk.Scale(
            line,
            from_=0,
            to=255,
            orient="horizontal",
            length=330,
            bg="#050B18",
            fg="white",
            troughcolor="#18304D",
            highlightthickness=0,
            command=update_rgb
        )

        slider.set(default)
        slider.pack(side="right")

        sliders[name] = slider

    # ==================================
    # RESET TO DEFAULT
    # ==================================

    def reset_to_default():

        stop_rainbow()

        theme = DEFAULT_THEME.copy()

        updating = True

        sliders["RED"].set(0)
        sliders["GREEN"].set(191)
        sliders["BLUE"].set(255)

        apply_theme(theme)

    tk.Button(
        window,
        text="↺  RESET TO DEFAULT",
        font=("Segoe UI", 11, "bold"),
        bg="#30394A",
        fg="white",
        activebackground="#46566D",
        relief="flat",
        command=reset_to_default
    ).pack(pady=15)

    # ==================================
    # SAVE AND CLOSE
    # ==================================

    def close_window():

        stop_rainbow()

        save_theme(current_theme)

        window.destroy()

    tk.Button(
        window,
        text="SAVE THEME & CLOSE",
        font=("Segoe UI", 12, "bold"),
        bg="#0066AA",
        fg="white",
        activebackground="#0088CC",
        relief="flat",
        command=close_window
    ).pack(pady=8)

    window.protocol(
        "WM_DELETE_WINDOW",
        close_window
    )

    # Load saved theme and update sliders.
    update_sliders_from_theme()
    apply_theme(current_theme, save=False)


# ==================================
# STANDALONE TEST
# ==================================

if __name__ == "__main__":

    app = tk.Tk()
    app.withdraw()

    launch_settings_window(app)

    app.mainloop()
