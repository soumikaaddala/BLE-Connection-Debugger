
import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

PROJECT_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

SCRIPTS = {
    "Device Discovery": "device_scanner.py",
    "Connection Manager": "connection_manager.py",
    "Repeated Connection Test": "connection_tester.py",
    "Disconnection Test": "disconnection_tester.py",
    "Automatic Reconnection": "reconnection_tester.py",
    "Failure Simulator": "failure_simulator.py",
    "Log Collector": "log_collector.py",
    "Failure Analyzer": "failure_analyzer.py",
    "PDF Report Generator": "pdf_report_generator.py"
}


# -----------------------------------
# RUN A PYTHON MODULE
# -----------------------------------

def run_module(module_name):

    filename = SCRIPTS.get(module_name)

    if filename is None:
        messagebox.showerror(
            "Error",
            "Unknown module selected."
        )
        return

    script_path = os.path.join(
        PROJECT_DIR,
        filename
    )

    if not os.path.isfile(script_path):

        messagebox.showerror(
            "File not found",
            f"Could not find:\n{filename}\n\n"
            "Check that the file is in your project folder."
        )
        return

    try:

        # Open a separate Windows terminal.
        # This allows interactive scripts to accept keyboard input.
        subprocess.Popen(
            [
                "cmd.exe",
                "/k",
                sys.executable,
                script_path
            ],
            cwd=PROJECT_DIR,
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )

        status_label.config(
            text=f"Started: {module_name}",
            fg="#15803D"
        )

    except Exception as error:

        messagebox.showerror(
            "Execution Error",
            str(error)
        )


# -----------------------------------
# OPEN GENERATED FILES
# -----------------------------------

def open_file(filename):

    file_path = os.path.join(
        PROJECT_DIR,
        filename
    )

    if not os.path.isfile(file_path):

        messagebox.showwarning(
            "File not available",
            f"{filename} has not been generated yet."
        )
        return

    try:

        os.startfile(file_path)

    except Exception as error:

        messagebox.showerror(
            "Open Error",
            str(error)
        )


# -----------------------------------
# CREATE DASHBOARD
# -----------------------------------

root = tk.Tk()

root.title("BLE Connection Debugger")

root.geometry("850x700")

root.minsize(760, 620)

root.configure(bg="#F1F5F9")


# -----------------------------------
# HEADER
# -----------------------------------

header = tk.Frame(
    root,
    bg="#172554",
    padx=25,
    pady=22
)

header.pack(fill="x")

title = tk.Label(
    header,
    text="BLE CONNECTION DEBUGGER",
    font=("Segoe UI", 20, "bold"),
    bg="#172554",
    fg="white"
)

title.pack(anchor="w")

subtitle = tk.Label(
    header,
    text="Bluetooth Testing | Failure Detection | Automated Analysis",
    font=("Segoe UI", 10),
    bg="#172554",
    fg="#BFDBFE"
)

subtitle.pack(anchor="w", pady=(5, 0))


# -----------------------------------
# MAIN CONTENT
# -----------------------------------

main_frame = tk.Frame(
    root,
    bg="#F1F5F9",
    padx=25,
    pady=20
)

main_frame.pack(fill="both", expand=True)


def section_title(text):

    label = tk.Label(
        main_frame,
        text=text,
        font=("Segoe UI", 13, "bold"),
        bg="#F1F5F9",
        fg="#172554"
    )

    label.pack(anchor="w", pady=(10, 8))


def create_button(parent, text, command, color="#2563EB"):

    button = tk.Button(
        parent,
        text=text,
        command=command,
        font=("Segoe UI", 10, "bold"),
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=12,
        width=25
    )

    return button


# -----------------------------------
# BLE TESTING BUTTONS
# -----------------------------------

section_title("1. BLE Testing")

testing_frame = tk.Frame(
    main_frame,
    bg="#F1F5F9"
)

testing_frame.pack(fill="x")

testing_modules = [
    "Device Discovery",
    "Connection Manager",
    "Repeated Connection Test",
    "Disconnection Test",
    "Automatic Reconnection",
    "Failure Simulator"
]

for index, module in enumerate(testing_modules):

    button = create_button(
        testing_frame,
        module,
        lambda name=module: run_module(name)
    )

    button.grid(
        row=index // 2,
        column=index % 2,
        padx=7,
        pady=6,
        sticky="ew"
    )

testing_frame.columnconfigure(0, weight=1)
testing_frame.columnconfigure(1, weight=1)


# -----------------------------------
# LOGGING AND ANALYSIS
# -----------------------------------

section_title("2. Logging and Analysis")

analysis_frame = tk.Frame(
    main_frame,
    bg="#F1F5F9"
)

analysis_frame.pack(fill="x")

analysis_modules = [
    "Log Collector",
    "Failure Analyzer",
    "PDF Report Generator"
]

for index, module in enumerate(analysis_modules):

    button = create_button(
        analysis_frame,
        module,
        lambda name=module: run_module(name),
        color="#0F766E"
    )

    button.grid(
        row=0,
        column=index,
        padx=7,
        pady=6,
        sticky="ew"
    )

for column in range(3):
    analysis_frame.columnconfigure(column, weight=1)


# -----------------------------------
# GENERATED REPORTS
# -----------------------------------

section_title("3. View Generated Files")

reports_frame = tk.Frame(
    main_frame,
    bg="#F1F5F9"
)

reports_frame.pack(fill="x")

report_files = [
    ("Open Text Logs", "ble_debugger.log"),
    ("Open JSON Events", "ble_events.jsonl"),
    ("Open Analysis Report", "ble_analysis_report.txt"),
    ("Open PDF Report", "BLE_Debugging_Report.pdf")
]

for index, (label, filename) in enumerate(report_files):

    button = create_button(
        reports_frame,
        label,
        lambda name=filename: open_file(name),
        color="#475569"
    )

    button.grid(
        row=index // 2,
        column=index % 2,
        padx=7,
        pady=6,
        sticky="ew"
    )

reports_frame.columnconfigure(0, weight=1)
reports_frame.columnconfigure(1, weight=1)


# -----------------------------------
# STATUS BAR
# -----------------------------------

status_label = tk.Label(
    root,
    text="Ready. Select a module to begin.",
    font=("Segoe UI", 9),
    bg="#E2E8F0",
    fg="#334155",
    anchor="w",
    padx=20,
    pady=12
)

status_label.pack(fill="x")


# -----------------------------------
# START APPLICATION
# -----------------------------------

root.mainloop()
