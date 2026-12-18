
import os
import time
import logging
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from datetime import datetime

# ==========================================
# PROJECT USB JARVIS - SAFE AUTO CLEANER
# ==========================================

APP_DIR = Path(__file__).resolve().parent
LOG_FILE = APP_DIR / "jarvis_cleanup.log"

# Only these disposable file extensions are eligible.
SAFE_EXTENSIONS = {".tmp", ".temp"}

# Files must be older than 7 days.
MINIMUM_AGE_DAYS = 7
MINIMUM_AGE_SECONDS = MINIMUM_AGE_DAYS * 24 * 60 * 60

# Only the current Windows user's TEMP directory.
TEMP_FOLDER = Path(os.environ.get("TEMP", "")).resolve()

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    encoding="utf-8"
)


class JarvisCleaner:

    def __init__(self, root, embedded=False):
        self.root = root
        self.embedded = embedded
        if not embedded:
            self.root.title("JARVIS | Auto Cleaner")
            self.root.geometry("720x510")
            self.root.minsize(600, 430)
        self.root.configure(bg="#07111f")

        self.total_found = 0
        self.total_cleaned = 0
        self.space_freed = 0
        self.active = True

        self.build_interface()

        # Opening the screen only scans; deletion requires CLEAN NOW.
        self.scan_job = self.root.after(300, self.scan_only)

    def stop(self):
        self.active = False
        if getattr(self, "scan_job", None) is not None:
            try:
                self.root.after_cancel(self.scan_job)
            except tk.TclError:
                pass
            self.scan_job = None

    def build_interface(self):

        title = tk.Label(
            self.root,
            text="J.A.R.V.I.S  //  AUTO CLEANER",
            font=("Segoe UI", 20, "bold"),
            fg="#20cfff",
            bg="#07111f"
        )
        title.pack(pady=(20, 5))

        subtitle = tk.Label(
            self.root,
            text="SAFE TEMPORARY FILE MANAGEMENT SYSTEM",
            font=("Segoe UI", 9),
            fg="#7396ad",
            bg="#07111f"
        )
        subtitle.pack(pady=(0, 18))

        self.status = tk.Label(
            self.root,
            text="INITIALIZING...",
            font=("Segoe UI", 12, "bold"),
            fg="#20cfff",
            bg="#07111f"
        )
        self.status.pack(pady=10)

        self.progress = ttk.Progressbar(
            self.root,
            mode="indeterminate",
            length=450
        )
        self.progress.pack(pady=12)

        self.stats = tk.Label(
            self.root,
            text="Files found: 0     Files cleaned: 0     Space freed: 0 MB",
            font=("Segoe UI", 10),
            fg="white",
            bg="#07111f"
        )
        self.stats.pack(pady=12)

        self.output = tk.Text(
            self.root,
            height=12,
            width=78,
            bg="#0b1c2c",
            fg="#b8eaff",
            insertbackground="white",
            font=("Consolas", 9),
            relief="flat",
            padx=10,
            pady=10
        )
        self.output.pack(padx=20, pady=10, fill="both", expand=True)

        button_frame = tk.Frame(self.root, bg="#07111f")
        button_frame.pack(pady=15)

        tk.Button(
            button_frame,
            text="SCAN AGAIN",
            command=self.scan_only,
            bg="#123b59",
            fg="white",
            activebackground="#17618b",
            relief="flat",
            padx=20,
            pady=9
        ).pack(side="left", padx=8)

        tk.Button(
            button_frame,
            text="CLEAN NOW",
            command=self.clean_now,
            bg="#087da5",
            fg="white",
            activebackground="#079dcc",
            relief="flat",
            padx=20,
            pady=9
        ).pack(side="left", padx=8)

        footer = tk.Label(
            self.root,
            text="Personal files and Windows system folders are excluded.",
            font=("Segoe UI", 8),
            fg="#7396ad",
            bg="#07111f"
        )
        footer.pack(pady=(0, 12))

    def write(self, message):
        self.output.insert("end", message + "\n")
        self.output.see("end")

    def update_stats(self):
        mb = self.space_freed / (1024 * 1024)

        self.stats.config(
            text=(
                f"Files found: {self.total_found}     "
                f"Files cleaned: {self.total_cleaned}     "
                f"Space freed: {mb:.2f} MB"
            )
        )

    def get_safe_files(self):
        candidates = []

        if not TEMP_FOLDER.exists() or not TEMP_FOLDER.is_dir():
            self.write("User TEMP folder is unavailable.")
            return candidates

        now = time.time()

        # Only direct files inside the user's TEMP folder.
        # No recursive folder traversal.
        try:
            for item in TEMP_FOLDER.iterdir():

                try:
                    if item.is_symlink():
                        continue

                    if not item.is_file():
                        continue

                    if item.suffix.lower() not in SAFE_EXTENSIONS:
                        continue

                    details = item.stat()

                    if now - details.st_mtime < MINIMUM_AGE_SECONDS:
                        continue

                    candidates.append((item, details.st_size))

                except (OSError, PermissionError):
                    continue

        except (OSError, PermissionError):
            self.write("Cannot access the TEMP folder.")
        
        return candidates

    def scan_only(self):
        self.output.delete("1.0", "end")
        self.status.config(text="SCANNING TEMPORARY FILES...")
        self.progress.start(10)
        self.root.update_idletasks()

        files = self.get_safe_files()

        self.progress.stop()
        self.total_found = len(files)

        total_bytes = sum(size for _, size in files)

        self.write("JARVIS SCAN COMPLETE")
        self.write("----------------------------------")
        self.write(f"Eligible files found: {len(files)}")
        self.write(f"Potential space: {total_bytes / 1048576:.2f} MB")
        self.write("")
        self.write("Only old .tmp and .temp files are considered.")
        self.write("Personal folders are not scanned.")

        self.status.config(text="SCAN COMPLETE")
        self.update_stats()

    def automatic_cleanup(self):
        self.output.delete("1.0", "end")
        self.status.config(text="AUTO CLEANER ACTIVE")
        self.progress.start(10)
        self.root.update_idletasks()

        self.write("JARVIS AUTO CLEANER STARTED")
        self.write("----------------------------------")
        self.write("Checking eligible temporary files...")

        self.clean_files()

    def clean_now(self):
        self.output.delete("1.0", "end")
        self.status.config(text="CLEANING...")
        self.progress.start(10)
        self.root.update_idletasks()

        self.write("MANUAL CLEANUP STARTED")
        self.write("----------------------------------")

        self.clean_files()

    def clean_files(self):
        files = self.get_safe_files()

        self.total_found = len(files)
        self.total_cleaned = 0
        self.space_freed = 0

        self.write(f"Eligible files found: {len(files)}")

        for path, size in files:
            try:
                # Recheck before deletion.
                if path.is_symlink() or not path.is_file():
                    continue

                if path.parent.resolve() != TEMP_FOLDER:
                    continue

                if path.suffix.lower() not in SAFE_EXTENSIONS:
                    continue

                if time.time() - path.stat().st_mtime < MINIMUM_AGE_SECONDS:
                    continue

                path.unlink()

                self.total_cleaned += 1
                self.space_freed += size

                logging.info(
                    "Deleted temporary file: %s | Bytes: %s",
                    path.name,
                    size
                )

            except (OSError, PermissionError) as error:
                logging.info(
                    "Skipped file: %s | Reason: %s",
                    path.name,
                    error
                )

        self.progress.stop()

        self.write("")
        self.write("CLEANUP FINISHED")
        self.write("----------------------------------")
        self.write(f"Files removed: {self.total_cleaned}")
        self.write(
            f"Space freed: {self.space_freed / 1048576:.2f} MB"
        )
        self.write("Skipped files were left untouched.")
        self.write(f"Cleanup log: {LOG_FILE.name}")

        self.status.config(text="CLEANUP COMPLETE")
        self.update_stats()


if __name__ == "__main__":
    window = tk.Tk()
    app = JarvisCleaner(window)
    window.mainloop()
