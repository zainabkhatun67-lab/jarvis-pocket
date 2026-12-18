
import os
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

BG = "#07111f"
PANEL = "#0d1b2c"
BLUE = "#18bfff"
WHITE = "#eaf7ff"
MUTED = "#91a9bd"
SELECTED = "#16496a"


class JarvisFileManager:

    def __init__(self, root=None, embedded=False):
        self.embedded = embedded
        self.window = root if embedded else (tk.Toplevel(root) if root else tk.Tk())
        if not embedded:
            self.window.title("JARVIS - My Files")
            self.window.geometry("900x650")
            self.window.minsize(650, 450)
        self.window.configure(bg=BG)

        self.current_path = None
        self.home_mode = True
        self.items = []
        self.selected = set()
        self.clipboard_items = []
        self.clipboard_mode = None
        self.card_widgets = {}

        self.build_ui()
        self.show_home()

    # ---------------- INTERFACE ----------------

    def build_ui(self):

        header = tk.Frame(self.window, bg=BG)
        header.pack(fill="x", padx=22, pady=(18, 10))

        tk.Label(
            header,
            text="J.A.R.V.I.S",
            font=("Segoe UI", 22, "bold"),
            fg=BLUE,
            bg=BG
        ).pack(side="left")

        tk.Label(
            header,
            text="  MY FILES",
            font=("Segoe UI", 12, "bold"),
            fg=WHITE,
            bg=BG
        ).pack(side="left", pady=(7, 0))

        nav = tk.Frame(self.window, bg=PANEL)
        nav.pack(fill="x", padx=22, pady=8)

        self.make_button(
            nav, "← BACK", self.go_back
        ).pack(side="left", padx=8, pady=8)

        self.make_button(
            nav, "⌂ HOME", self.show_home
        ).pack(side="left", padx=5, pady=8)

        self.location = tk.Label(
            nav,
            text="HOME",
            font=("Segoe UI", 10),
            fg=MUTED,
            bg=PANEL
        )
        self.location.pack(side="left", padx=15)

        search_frame = tk.Frame(self.window, bg=PANEL)
        search_frame.pack(fill="x", padx=22, pady=8)

        tk.Label(
            search_frame,
            text="⌕",
            font=("Segoe UI", 18),
            fg=BLUE,
            bg=PANEL
        ).pack(side="left", padx=10)

        self.search_entry = tk.Entry(
            search_frame,
            font=("Segoe UI", 12),
            bg=PANEL,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat"
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            pady=12
        )

        self.search_entry.insert(0, "Search this folder...")
        self.search_entry.bind("<Return>", self.search)

        tk.Button(
            search_frame,
            text="SEARCH",
            command=self.search,
            bg=BLUE,
            fg="#00111e",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12
        ).pack(side="right", padx=10)

        self.heading = tk.Label(
            self.window,
            text="WHERE DO YOU WANT TO GO?",
            font=("Segoe UI", 13, "bold"),
            fg=WHITE,
            bg=BG
        )
        self.heading.pack(anchor="w", padx=28, pady=(18, 10))

        self.content = tk.Frame(self.window, bg=BG)
        self.content.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=(0, 20)
        )

        self.create_scroll_area()

    def make_button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=PANEL,
            fg=BLUE,
            activebackground=BLUE,
            activeforeground=BG,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        )

    # ---------------- SCROLLING ----------------

    def create_scroll_area(self):

        self.canvas = tk.Canvas(
            self.content,
            bg=BG,
            highlightthickness=0
        )

        self.scrollbar = tk.Scrollbar(
            self.content,
            orient="vertical",
            command=self.canvas.yview
        )

        self.scroll_area = tk.Frame(
            self.canvas,
            bg=BG
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scroll_area,
            anchor="nw"
        )

        self.scroll_area.bind(
            "<Configure>",
            lambda event: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.configure(
            yscrollcommand=self.scrollbar.set
        )

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(
                self.canvas_window,
                width=event.width
            )
        )

        self.canvas.bind_all("<MouseWheel>", self.mouse_scroll)

    def mouse_scroll(self, event):

        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(
                int(-event.delta / 120 * 3),
                "units"
            )

    def clear_content(self):

        for widget in self.scroll_area.winfo_children():
            widget.destroy()

        self.selected.clear()
        self.card_widgets.clear()
        self.canvas.yview_moveto(0)

    # ---------------- HOME ----------------

    def show_home(self):

        self.home_mode = True
        self.current_path = None

        self.location.config(text="HOME")
        self.heading.config(text="WHERE DO YOU WANT TO GO?")

        self.clear_content()

        home = Path.home()

        shortcuts = [
            ("📁", "Documents", home / "Documents"),
            ("📥", "Downloads", home / "Downloads"),
            ("🖼️", "Pictures", home / "Pictures"),
            ("🖥️", "Desktop", home / "Desktop"),
            ("💽", "This PC", None)
        ]

        self.show_icon_grid(shortcuts, allow_actions=False)

    # ---------------- ICON GRID ----------------

    def show_icon_grid(self, entries, allow_actions=True):

        self.clear_content()
        self.items = entries

        for index, (emoji, name, path) in enumerate(entries):

            card = tk.Frame(
                self.scroll_area,
                bg=PANEL,
                highlightbackground="#173c58",
                highlightthickness=1
            )

            card.grid(
                row=index // 4,
                column=index % 4,
                padx=10,
                pady=12,
                sticky="nsew"
            )

            self.scroll_area.grid_columnconfigure(
                index % 4,
                weight=1
            )

            icon = tk.Label(
                card,
                text=emoji,
                font=("Segoe UI Emoji", 36),
                fg=BLUE,
                bg=PANEL
            )
            icon.pack(pady=(16, 4))

            label = tk.Label(
                card,
                text=name,
                font=("Segoe UI", 10, "bold"),
                fg=WHITE,
                bg=PANEL,
                wraplength=130
            )
            label.pack(pady=(0, 15))

            self.card_widgets[path] = (card, icon, label)

            for widget in (card, icon, label):

                widget.bind(
                    "<Button-1>",
                    lambda event, p=path:
                    self.select_item(p)
                )

                widget.bind(
                    "<Double-Button-1>",
                    lambda event, p=path, n=name:
                    self.open_item(p, n)
                )

                if allow_actions:
                    widget.bind(
                        "<Button-3>",
                        lambda event, p=path:
                        self.show_item_menu(event, p)
                    )

                widget.config(cursor="hand2")

        self.scroll_area.bind(
            "<Button-3>",
            self.show_background_menu
        )

    # ---------------- SELECTION ----------------

    def select_item(self, path):

        if path is None:
            return

        self.selected = {path}
        self.update_selection_display()

    def update_selection_display(self):

        for path, widgets in self.card_widgets.items():

            card, icon, label = widgets

            color = SELECTED if path in self.selected else PANEL

            card.config(bg=color)
            icon.config(bg=color)
            label.config(bg=color)

    def select_all(self):

        self.selected = {
            path for emoji, name, path in self.items
            if isinstance(path, Path)
        }

        self.update_selection_display()

    # ---------------- OPEN FILES ----------------

    def open_item(self, path, name):

        if path is None:
            self.show_drives()
            return

        if not path.exists():
            messagebox.showinfo(
                "JARVIS",
                name + " was not found."
            )
            return

        if path.is_dir():

            self.current_path = path
            self.home_mode = False

            self.location.config(text=str(path))
            self.heading.config(text=name.upper())

            self.load_folder(path)

        else:
            try:
                os.startfile(str(path))
            except Exception as error:
                messagebox.showerror("JARVIS", str(error))

    # ---------------- OPEN WITH ----------------

    def show_windows_open_with(self, path):

        if not path or not path.is_file():
            messagebox.showinfo(
                "JARVIS",
                "Open With is available for files only."
            )
            return

        try:
            subprocess.Popen([
                "rundll32.exe",
                "shell32.dll,OpenAs_RunDLL",
                str(path)
            ])

        except Exception as error:
            messagebox.showerror(
                "JARVIS",
                "Could not open the Windows app chooser:\n" + str(error)
            )

    # ---------------- DRIVES ----------------

    def show_drives(self):

        drives = []

        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":

            path = Path(letter + ":\\")

            if path.exists():
                drives.append(
                    ("💽", letter + " Drive", path)
                )

        self.location.config(text="THIS PC")
        self.heading.config(text="YOUR DRIVES")

        self.home_mode = False
        self.current_path = None

        self.show_icon_grid(drives, allow_actions=False)

    # ---------------- LOAD FILES ----------------

    def load_folder(self, path):

        entries = []

        try:
            folders = sorted(
                path.iterdir(),
                key=lambda p: (
                    not p.is_dir(),
                    p.name.lower()
                )
            )

        except (PermissionError, OSError) as error:
            messagebox.showerror("JARVIS", str(error))
            return

        for item in folders:

            if item.name.startswith("$"):
                continue

            if item.is_dir():
                emoji = "📁"

            else:
                suffix = item.suffix.lower()

                if suffix in [".png", ".jpg", ".jpeg", ".gif", ".webp"]:
                    emoji = "🖼️"

                elif suffix in [".mp3", ".wav", ".mp4"]:
                    emoji = "🎵"

                elif suffix in [".txt", ".pdf", ".doc", ".docx"]:
                    emoji = "📄"

                elif suffix in [".exe", ".msi"]:
                    emoji = "⚙️"

                else:
                    emoji = "📦"

            entries.append((emoji, item.name, item))

        if not entries:

            self.clear_content()
            self.items = []

            tk.Label(
                self.scroll_area,
                text="This folder is empty.",
                fg=MUTED,
                bg=BG,
                font=("Segoe UI", 13)
            ).pack(pady=35)

            return

        self.show_icon_grid(entries)

    # ---------------- BACK ----------------

    def go_back(self):

        if self.home_mode:
            return

        if self.current_path is None:
            self.show_home()
            return

        parent = self.current_path.parent

        if parent == self.current_path:
            self.show_drives()
            return

        self.open_item(parent, parent.name)

    # ---------------- SEARCH ----------------

    def search(self, event=None):

        if self.home_mode or self.current_path is None:

            messagebox.showinfo(
                "JARVIS",
                "Open a folder before searching."
            )
            return

        query = self.search_entry.get().strip().lower()

        if not query or query == "Search this folder...":
            self.load_folder(self.current_path)
            return

        try:
            matches = [
                p for p in self.current_path.iterdir()
                if query in p.name.lower()
            ]

        except (PermissionError, OSError):
            matches = []

        results = []

        for item in matches:
            emoji = "📁" if item.is_dir() else "📄"
            results.append((emoji, item.name, item))

        self.heading.config(text="SEARCH RESULTS")
        self.show_icon_grid(results)

    # ---------------- RIGHT CLICK MENUS ----------------

    def show_item_menu(self, event, path):

        if path not in self.selected:
            self.selected = {path}
            self.update_selection_display()

        menu = tk.Menu(
            self.window,
            tearoff=0,
            bg=PANEL,
            fg=WHITE,
            activebackground=BLUE,
            activeforeground=BG
        )

        menu.add_command(
            label="Open",
            command=lambda: self.open_item(path, path.name)
        )

        menu.add_command(
            label="Open With...",
            command=lambda: self.show_windows_open_with(path)
        )

        menu.add_separator()

        menu.add_command(
            label="Copy",
            command=self.copy_items
        )

        menu.add_command(
            label="Cut",
            command=self.cut_items
        )

        menu.add_command(
            label="Delete",
            command=self.delete_items
        )

        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def show_background_menu(self, event):

        menu = tk.Menu(
            self.window,
            tearoff=0,
            bg=PANEL,
            fg=WHITE,
            activebackground=BLUE,
            activeforeground=BG
        )

        menu.add_command(
            label="Paste",
            command=self.paste_items,
            state=(
                "normal"
                if self.current_path and self.clipboard_items
                else "disabled"
            )
        )

        menu.add_command(
            label="Select All",
            command=self.select_all,
            state="normal" if self.items else "disabled"
        )

        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    # ---------------- COPY AND CUT ----------------

    def copy_items(self):

        if not self.selected:
            return

        self.clipboard_items = list(self.selected)
        self.clipboard_mode = "copy"

    def cut_items(self):

        if not self.selected:
            return

        self.clipboard_items = list(self.selected)
        self.clipboard_mode = "cut"

    # ---------------- PASTE ----------------

    def unique_destination(self, destination):

        if not destination.exists():
            return destination

        base = destination.stem
        suffix = destination.suffix
        parent = destination.parent

        number = 1

        while True:

            candidate = parent / f"{base} ({number}){suffix}"

            if not candidate.exists():
                return candidate

            number += 1

    def paste_items(self):

        if not self.current_path or not self.clipboard_items:
            return

        completed = 0

        for source in self.clipboard_items[:]:

            try:
                source = Path(source)

                if not source.exists():
                    continue

                destination = self.current_path / source.name

                if source.resolve() == self.current_path.resolve():
                    continue

                if source.is_dir():

                    try:
                        self.current_path.resolve().relative_to(
                            source.resolve()
                        )
                        continue

                    except ValueError:
                        pass

                destination = self.unique_destination(destination)

                if self.clipboard_mode == "cut":

                    shutil.move(
                        str(source),
                        str(destination)
                    )

                elif source.is_dir():

                    shutil.copytree(
                        str(source),
                        str(destination)
                    )

                else:

                    shutil.copy2(
                        str(source),
                        str(destination)
                    )

                completed += 1

            except Exception as error:

                messagebox.showerror(
                    "JARVIS",
                    str(error)
                )

        if self.clipboard_mode == "cut":
            self.clipboard_items = []
            self.clipboard_mode = None

        self.load_folder(self.current_path)

        messagebox.showinfo(
            "JARVIS",
            f"Finished! {completed} item(s) pasted."
        )

    # ---------------- DELETE ----------------

    def delete_items(self):

        if not self.selected:
            return

        answer = messagebox.askyesno(
            "Confirm Delete",
            f"Delete {len(self.selected)} selected item(s)?\n\n"
            "This permanently deletes them."
        )

        if not answer:
            return

        for path in list(self.selected):

            try:
                path = Path(path)

                if path.is_dir():
                    shutil.rmtree(path)

                elif path.exists():
                    path.unlink()

            except Exception as error:

                messagebox.showerror(
                    "JARVIS",
                    str(error)
                )

        self.load_folder(self.current_path)


def launch_file_manager(root):
    JarvisFileManager(root)


if __name__ == "__main__":
    app = JarvisFileManager()
    app.window.mainloop()
