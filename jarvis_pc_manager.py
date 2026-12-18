
import tkinter as tk
import platform
import shutil
import ctypes
import winreg
import subprocess
import json

BG = "#06111f"
PANEL = "#0b2033"
BLUE = "#20cfff"
TEXT = "#d9f5ff"
MUTED = "#7799ad"


class MEMORYSTATUS(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class FILETIME(ctypes.Structure):
    _fields_ = [
        ("dwLowDateTime", ctypes.c_ulong),
        ("dwHighDateTime", ctypes.c_ulong)
    ]


def filetime_value(ft):
    return (ft.dwHighDateTime << 32) + ft.dwLowDateTime


def powershell_json(command):
    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            creationflags=getattr(
                subprocess, "CREATE_NO_WINDOW", 0
            )
        )

        if result.returncode != 0 or not result.stdout.strip():
            return []

        data = json.loads(result.stdout)

        if isinstance(data, dict):
            return [data]

        return data if isinstance(data, list) else []

    except Exception:
        return []


class PCManager:

    def __init__(self, root, embedded=False):
        self.root = root
        self.embedded = embedded

        if embedded:
            # Use the JARVIS content frame; preserve its BACK button.
            self.window = root
            self.window.configure(bg=BG)
        else:
            self.window = tk.Toplevel(root)
            self.window.title("JARVIS | PC MANAGER")
            self.window.geometry("760x700")
            self.window.configure(bg=BG)
            self.window.minsize(620, 550)

        self.previous_cpu = None
        self.hardware = {}
        self.active = True
        self.update_job = None
        self.detect_job = None

        self.build_ui()

        self.detect_job = self.window.after(300, self.detect_hardware)
        self.update_stats()

    def stop(self):
        self.active = False
        if self.detect_job is not None:
            try:
                self.window.after_cancel(self.detect_job)
            except tk.TclError:
                pass
            self.detect_job = None
        if self.update_job is not None:
            try:
                self.window.after_cancel(self.update_job)
            except tk.TclError:
                pass
            self.update_job = None

    def build_ui(self):

        tk.Label(
            self.window,
            text="LIVE HARDWARE IDENTIFICATION SYSTEM",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=BG
        ).pack(pady=(4, 8))

        self.cpu_value = self.make_card("CPU USAGE")
        self.ram_value = self.make_card("RAM")
        self.disk_value = self.make_card("STORAGE")
        self.processor_value = self.make_card("PROCESSOR")
        self.gpu_value = self.make_card("GRAPHICS CARD")
        self.vram_value = self.make_card("GRAPHICS MEMORY")
        self.board_value = self.make_card("MOTHERBOARD")
        self.windows_value = self.make_card("OPERATING SYSTEM")

        tk.Button(
            self.window,
            text="REFRESH HARDWARE INFORMATION",
            command=self.detect_hardware,
            bg="#087da5",
            fg="white",
            relief="flat",
            padx=20,
            pady=10
        ).pack(pady=12)

        self.status = tk.Label(
            self.window,
            text="JARVIS SYSTEM MONITOR ACTIVE",
            font=("Segoe UI", 9, "bold"),
            fg=BLUE,
            bg=BG
        )
        self.status.pack(pady=8)

    def make_card(self, heading):

        card = tk.Frame(
            self.window,
            bg=PANEL,
            highlightbackground="#155477",
            highlightthickness=1
        )
        card.pack(fill="x", padx=30, pady=4)

        tk.Label(
            card,
            text=heading,
            font=("Segoe UI", 8, "bold"),
            fg=BLUE,
            bg=PANEL
        ).pack(anchor="w", padx=12, pady=(6, 1))

        value = tk.Label(
            card,
            text="Detecting...",
            font=("Segoe UI", 10),
            fg=TEXT,
            bg=PANEL,
            wraplength=650,
            justify="left"
        )
        value.pack(anchor="w", padx=12, pady=(0, 6))

        return value

    def get_cpu_usage(self):

        try:
            idle = FILETIME()
            kernel = FILETIME()
            user = FILETIME()

            result = ctypes.windll.kernel32.GetSystemTimes(
                ctypes.byref(idle),
                ctypes.byref(kernel),
                ctypes.byref(user)
            )

            if not result:
                return "Unavailable"

            current = (
                filetime_value(idle),
                filetime_value(kernel),
                filetime_value(user)
            )

            if self.previous_cpu is None:
                self.previous_cpu = current
                return "Measuring..."

            old = self.previous_cpu
            self.previous_cpu = current

            idle_delta = current[0] - old[0]
            kernel_delta = current[1] - old[1]
            user_delta = current[2] - old[2]

            total = kernel_delta + user_delta

            if total <= 0:
                return "Calculating..."

            usage = 100 * (total - idle_delta) / total
            return f"{usage:.1f}%"

        except Exception:
            return "Unavailable"

    def get_ram(self):

        try:
            memory = MEMORYSTATUS()
            memory.dwLength = ctypes.sizeof(memory)

            ctypes.windll.kernel32.GlobalMemoryStatusEx(
                ctypes.byref(memory)
            )

            total = memory.ullTotalPhys / (1024 ** 3)
            available = memory.ullAvailPhys / (1024 ** 3)
            used = total - available

            return (
                f"{memory.dwMemoryLoad}% used | "
                f"{used:.2f} GB / {total:.2f} GB | "
                f"{available:.2f} GB available"
            )

        except Exception:
            return "Unavailable"

    def get_disk(self):

        try:
            usage = shutil.disk_usage("C:\\")

            total = usage.total / (1024 ** 3)
            free = usage.free / (1024 ** 3)
            used = total - free

            return (
                f"{used:.1f} GB used / {total:.1f} GB | "
                f"{free:.1f} GB free"
            )

        except Exception:
            return "Unavailable"

    def detect_hardware(self):

        self.status.config(text="DETECTING HARDWARE...")
        self.window.update_idletasks()

        # Processor
        try:
            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
            ) as key:
                processor, _ = winreg.QueryValueEx(
                    key, "ProcessorNameString"
                )
                self.processor_value.config(text=processor.strip())
        except Exception:
            self.processor_value.config(text="Unknown")

        # GPU and graphics memory
        gpu_command = (
            "Get-CimInstance Win32_VideoController | "
            "Select-Object Name, AdapterRAM | "
            "ConvertTo-Json -Compress"
        )

        gpu_data = powershell_json(gpu_command)

        if gpu_data:
            names = []
            memories = []

            for gpu in gpu_data:
                name = gpu.get("Name") or "Unknown GPU"
                names.append(name)

                ram = gpu.get("AdapterRAM")

                if isinstance(ram, (int, float)) and ram > 0:
                    memories.append(
                        f"{name}: {ram / (1024 ** 3):.2f} GB reported"
                    )
                else:
                    memories.append(
                        f"{name}: Not reported"
                    )

            self.gpu_value.config(text="\n".join(names))
            self.vram_value.config(text="\n".join(memories))

        else:
            self.gpu_value.config(text="Detection unavailable")
            self.vram_value.config(text="Not reported")

        # Motherboard
        board_command = (
            "Get-CimInstance Win32_BaseBoard | "
            "Select-Object Manufacturer, Product, Version | "
            "ConvertTo-Json -Compress"
        )

        board_data = powershell_json(board_command)

        if board_data:
            board = board_data[0]

            manufacturer = board.get("Manufacturer") or "Unknown"
            product = board.get("Product") or "Unknown"
            version = board.get("Version") or "Unknown"

            self.board_value.config(
                text=(
                    f"Manufacturer: {manufacturer}\n"
                    f"Model: {product}\n"
                    f"Version: {version}"
                )
            )
        else:
            self.board_value.config(text="Detection unavailable")

        self.windows_value.config(
            text=(
                f"{platform.system()} {platform.release()} | "
                f"{platform.machine()}"
            )
        )

        self.status.config(text="HARDWARE DETECTION COMPLETE")

    def update_stats(self):

        if not self.active:
            return
        try:
            if not self.window.winfo_exists() or not self.cpu_value.winfo_exists():
                return
        except tk.TclError:
            return

        self.cpu_value.config(text=self.get_cpu_usage())
        self.ram_value.config(text=self.get_ram())
        self.disk_value.config(text=self.get_disk())

        if self.active and self.window.winfo_exists():
            self.update_job = self.window.after(1000, self.update_stats)


def launch_pc_manager(root):
    return PCManager(root)


if __name__ == "__main__":
    main = tk.Tk()
    main.withdraw()

    launch_pc_manager(main)
    main.mainloop()
