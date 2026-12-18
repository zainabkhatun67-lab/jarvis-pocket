
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import hashlib
import threading
import queue
import json
import time

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "jarvis_threat_database.txt"
REPORT_FILE = BASE_DIR / "jarvis_scan_report.json"

BG = "#050b18"
PANEL = "#091629"
NEON = "#00d9ff"
WHITE = "#eafaff"
GREEN = "#00ff9d"
YELLOW = "#ffcc55"
RED = "#ff5555"

# These extensions deserve caution, but are NOT proof of malware.
CAUTION_EXTENSIONS = {
    ".exe", ".dll", ".scr", ".bat", ".cmd",
    ".ps1", ".vbs", ".js", ".msi", ".com"
}


def load_database():
    DATABASE.touch(exist_ok=True)

    hashes = set()

    try:
        with DATABASE.open("r", encoding="utf-8") as file:
            for line in file:
                value = line.strip().lower()

                if len(value) == 64 and all(
                    char in "0123456789abcdef" for char in value
                ):
                    hashes.add(value)
    except OSError:
        pass

    return hashes


def calculate_sha256(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        while True:
            chunk = file.read(1024 * 1024)

            if not chunk:
                break

            digest.update(chunk)

    return digest.hexdigest()


class JarvisSecurity:

    def __init__(self, root):

        self.root = root
        self.window = None

        self.events = queue.Queue()
        self.cancel_event = threading.Event()

        self.scanning = False
        self.scan_results = []

        self.database_hashes = load_database()

        self.build_window()
        self.root.after(150, self.check_events)

    def build_window(self):

        self.window = tk.Toplevel(self.root)

        self.window.title("JARVIS CYBER DEFENSE")
        self.window.geometry("850x620")
        self.window.minsize(650, 480)
        self.window.configure(bg=BG)

        header = tk.Frame(self.window, bg=BG)
        header.pack(fill="x", padx=20, pady=15)

        tk.Label(
            header,
            text="J.A.R.V.I.S",
            bg=BG,
            fg=NEON,
            font=("Segoe UI", 22, "bold")
        ).pack(side="left")

        tk.Label(
            header,
            text="CYBER DEFENSE v1.0",
            bg=BG,
            fg=GREEN,
            font=("Segoe UI", 10, "bold")
        ).pack(side="right")

        self.status = tk.Label(
            self.window,
            text="● SECURITY ENGINE READY",
            bg=BG,
            fg=GREEN,
            font=("Segoe UI", 11, "bold")
        )

        self.status.pack(pady=8)

        # Information panel

        info = tk.Frame(
            self.window,
            bg=PANEL,
            highlightbackground="#07506e",
            highlightthickness=1
        )

        info.pack(fill="x", padx=20, pady=10)

        tk.Label(
            info,
            text="LOCAL FILE SCANNER",
            bg=PANEL,
            fg=NEON,
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", padx=15, pady=(12, 5))

        tk.Label(
            info,
            text=(
                "Scans files using SHA-256 fingerprints and a local "
                "known-threat database.\n"
                "It does not execute, delete, or modify scanned files."
            ),
            bg=PANEL,
            fg=WHITE,
            justify="left",
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=15, pady=(0, 12))

        self.database_label = tk.Label(
            info,
            text="Known threat fingerprints: " +
                 str(len(self.database_hashes)),
            bg=PANEL,
            fg=YELLOW,
            font=("Segoe UI", 10)
        )

        self.database_label.pack(anchor="w", padx=15, pady=(0, 12))

        # Buttons

        buttons = tk.Frame(self.window, bg=BG)
        buttons.pack(fill="x", padx=20, pady=10)

        self.file_button = tk.Button(
            buttons,
            text="SCAN FILE",
            command=self.scan_file,
            bg="#007fa3",
            fg="white",
            activebackground=NEON,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10
        )

        self.file_button.pack(side="left", padx=5)

        self.folder_button = tk.Button(
            buttons,
            text="SCAN FOLDER",
            command=self.scan_folder,
            bg="#007fa3",
            fg="white",
            activebackground=NEON,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10
        )

        self.folder_button.pack(side="left", padx=5)

        self.cancel_button = tk.Button(
            buttons,
            text="CANCEL",
            command=self.cancel_scan,
            bg="#713b3b",
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
            state="disabled"
        )

        self.cancel_button.pack(side="right", padx=5)

        # Progress

        self.progress = ttk.Progressbar(
            self.window,
            mode="indeterminate"
        )

        self.progress.pack(fill="x", padx=25, pady=8)

        # Results

        results_frame = tk.Frame(self.window, bg=BG)
        results_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        tk.Label(
            results_frame,
            text="SCAN RESULTS",
            bg=BG,
            fg=NEON,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=5)

        self.results = tk.Text(
            results_frame,
            bg="#07101e",
            fg=WHITE,
            insertbackground=WHITE,
            font=("Consolas", 9),
            wrap="word",
            relief="flat",
            padx=10,
            pady=10
        )

        self.results.pack(fill="both", expand=True)

        self.results.tag_configure("safe", foreground=GREEN)
        self.results.tag_configure("warning", foreground=YELLOW)
        self.results.tag_configure("danger", foreground=RED)
        self.results.tag_configure("normal", foreground=WHITE)

        self.write(
            "JARVIS SECURITY ENGINE INITIALIZED\n"
            "Ready to scan.\n\n",
            "safe"
        )

        if not self.database_hashes:
            self.write(
                "NOTICE: The local threat database is empty.\n"
                "A clean result cannot prove a file is safe.\n\n",
                "warning"
            )

    def write(self, text, tag="normal"):
        self.results.insert("end", text, tag)
        self.results.see("end")

    def set_scanning(self, active):

        self.scanning = active

        state = "disabled" if active else "normal"

        self.file_button.config(state=state)
        self.folder_button.config(state=state)

        self.cancel_button.config(
            state="normal" if active else "disabled"
        )

        if active:
            self.status.config(
                text="● SCANNING...",
                fg=YELLOW
            )
            self.progress.start(12)
        else:
            self.progress.stop()
            self.status.config(
                text="● SECURITY ENGINE READY",
                fg=GREEN
            )

    def scan_file(self):

        path = filedialog.askopenfilename(
            title="Select a file to scan"
        )

        if path:
            self.start_scan([Path(path)])

    def scan_folder(self):

        folder = filedialog.askdirectory(
            title="Select a folder to scan"
        )

        if not folder:
            return

        selected = Path(folder)

        if not messagebox.askyesno(
            "Confirm folder scan",
            "Scan files inside this folder and its subfolders?\n\n"
            + str(selected)
        ):
            return

        self.write(
            "\nCollecting file list...\n",
            "normal"
        )

        threading.Thread(
            target=self.collect_folder,
            args=(selected,),
            daemon=True
        ).start()

    def collect_folder(self, folder):

        files = []

        try:
            for path in folder.rglob("*"):

                if self.cancel_event.is_set():
                    break

                try:
                    if path.is_file():
                        files.append(path)
                except OSError:
                    continue

        except OSError as error:
            self.events.put(("error", str(error)))
            return

        self.events.put(("folder_ready", files))

    def start_scan(self, files):

        if self.scanning:
            return

        self.cancel_event.clear()
        self.scan_results = []

        self.results.delete("1.0", "end")

        self.set_scanning(True)

        self.write(
            "JARVIS FILE SCAN STARTED\n\n",
            "safe"
        )

        threading.Thread(
            target=self.scan_worker,
            args=(files,),
            daemon=True
        ).start()

    def scan_worker(self, files):

        total = len(files)
        scanned = 0
        matched = 0
        warnings = 0

        for path in files:

            if self.cancel_event.is_set():
                break

            try:

                if not path.is_file():
                    continue

                file_hash = calculate_sha256(path)

                known_match = (
                    file_hash in self.database_hashes
                )

                extension_warning = (
                    path.suffix.lower() in CAUTION_EXTENSIONS
                )

                if known_match:
                    verdict = "KNOWN THREAT MATCH"
                    matched += 1

                elif extension_warning:
                    verdict = "CAUTION: EXECUTABLE FILE TYPE"
                    warnings += 1

                else:
                    verdict = "NO KNOWN HASH MATCH"

                result = {
                    "file": str(path),
                    "sha256": file_hash,
                    "verdict": verdict
                }

                self.scan_results.append(result)

                self.events.put(("result", result))

                scanned += 1

            except (OSError, PermissionError) as error:

                self.events.put((
                    "skipped",
                    str(path) + " - " + str(error)
                ))

        summary = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "files_scanned": scanned,
            "known_threat_matches": matched,
            "extension_warnings": warnings,
            "cancelled": self.cancel_event.is_set(),
            "results": self.scan_results
        }

        try:
            REPORT_FILE.write_text(
                json.dumps(summary, indent=2),
                encoding="utf-8"
            )
        except OSError:
            pass

        self.events.put(("finished", summary))

    def cancel_scan(self):

        if self.scanning:
            self.cancel_event.set()

            self.status.config(
                text="● CANCELLING...",
                fg=YELLOW
            )

    def check_events(self):

        try:

            while True:

                event, data = self.events.get_nowait()

                if event == "result":

                    verdict = data["verdict"]

                    if verdict == "KNOWN THREAT MATCH":
                        tag = "danger"

                    elif verdict.startswith("CAUTION"):
                        tag = "warning"

                    else:
                        tag = "safe"

                    self.write(
                        verdict + "\n"
                        + data["file"] + "\n"
                        + "SHA256: " + data["sha256"] + "\n\n",
                        tag
                    )

                elif event == "skipped":

                    self.write(
                        "SKIPPED: " + data + "\n",
                        "warning"
                    )

                elif event == "error":

                    self.write(
                        "ERROR: " + data + "\n",
                        "danger"
                    )

                    self.set_scanning(False)

                elif event == "folder_ready":

                    if self.cancel_event.is_set():
                        self.set_scanning(False)
                    elif not data:
                        self.write(
                            "No files found.\n",
                            "warning"
                        )
                        self.set_scanning(False)
                    else:
                        self.start_scan(data)

                elif event == "finished":

                    self.set_scanning(False)

                    self.write(
                        "\n========== SCAN SUMMARY ==========\n",
                        "safe"
                    )

                    self.write(
                        "Files scanned: "
                        + str(data["files_scanned"]) + "\n"
                    )

                    self.write(
                        "Known threat matches: "
                        + str(data["known_threat_matches"]) + "\n",
                        "danger" if data["known_threat_matches"] else "safe"
                    )

                    self.write(
                        "File-type cautions: "
                        + str(data["extension_warnings"]) + "\n",
                        "warning"
                    )

                    if data["cancelled"]:
                        self.write(
                            "Scan cancelled by user.\n",
                            "warning"
                        )

                    self.write(
                        "\nReport saved to:\n"
                        + str(REPORT_FILE) + "\n",
                        "safe"
                    )

                    if data["known_threat_matches"]:
                        self.write(
                            "\nWARNING: Known hash matches found. "
                            "Do not open these files. Ask a trusted "
                            "adult or technician to investigate them.\n",
                            "danger"
                        )

        except queue.Empty:
            pass

        self.root.after(150, self.check_events)


def launch_security_window(root):
    return JarvisSecurity(root)


if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    app = JarvisSecurity(root)

    root.mainloop()
