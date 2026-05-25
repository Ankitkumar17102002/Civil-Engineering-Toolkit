# ══════════════════════════════════════════════════════════════════
#  main.py — Sparsh BBS Pro — Main Application Entry Point
#
#  HOW TO RUN:
#    pip install -r requirements.txt
#    python main.py
#
#  TABS:
#    1. 🔢 Calculator    — Ld, lap, anchorage, cover
#    2. 📐 Bar Bending   — Shape selector, sketch, cut-length
#    3. 📋 BBS           — Bar bending schedule automation
#    4. 🏗 Estimation    — Concrete, steel & cost estimation
#    5. ✅ Member Checks — Beam, column, slab, footing checks
#    6. 📖 Reference     — SP 34 lookup tables
# ══════════════════════════════════════════════════════════════════

import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys
import threading
from datetime import date, datetime

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import APP_NAME, APP_VERSION, APP_SUBTITLE, COMPANY, DB_PATH
from database import init_db, create_backup, get_setting, set_setting

# ── Theme Configuration ───────────────────────────────────────────
BG        = "#0F1923"
BG2       = "#1A2A3A"
CARD      = "#1E3247"
ACC       = "#4FC3F7"
ACC_HVR   = "#29B6F6"
FG        = "#E8EDF2"
MUT       = "#8B9DB5"
SUC       = "#66BB6A"
WRN       = "#FFA726"
ERR       = "#EF5350"
GLD       = "#FFD54F"
BORDER    = "#2D4A66"
HDR_BG    = "#0D47A1"


def configure_styles():
    """Configure ttk styles for the dark theme."""
    style = ttk.Style()
    style.theme_use("clam")

    # Notebook
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab",
                    background=CARD, foreground=FG,
                    font=("Segoe UI", 10, "bold"),
                    padding=[14, 7], borderwidth=0)
    style.map("TNotebook.Tab",
              background=[("selected", HDR_BG)],
              foreground=[("selected", "white")])

    # Frame
    style.configure("TFrame", background=BG)

    # Treeview
    style.configure("Treeview",
                    background=CARD, foreground=FG, fieldbackground=CARD,
                    font=("Segoe UI", 9), rowheight=22, borderwidth=0)
    style.configure("Treeview.Heading",
                    background=HDR_BG, foreground="white",
                    font=("Segoe UI", 9, "bold"))
    style.map("Treeview",
              background=[("selected", "#1565C0")],
              foreground=[("selected", "white")])

    # Scrollbar
    style.configure("Vertical.TScrollbar",
                    background=BORDER, troughcolor=BG,
                    borderwidth=0, arrowsize=14)

    # Combobox
    style.map("TCombobox",
              fieldbackground=[("readonly", "#253D54")],
              foreground=[("readonly", FG)])


def create_header(root):
    """Create the application header bar."""
    header = tk.Frame(root, bg=HDR_BG, pady=0)
    header.pack(fill="x")

    # Left: Logo + Title
    left = tk.Frame(header, bg=HDR_BG)
    left.pack(side="left", padx=12)

    tk.Label(left, text="◆", font=("Segoe UI", 18), bg=HDR_BG, fg=GLD).pack(side="left", padx=(0, 6))
    title_f = tk.Frame(left, bg=HDR_BG)
    title_f.pack(side="left")
    tk.Label(title_f, text=APP_NAME, font=("Segoe UI", 13, "bold"),
             bg=HDR_BG, fg="white").pack(anchor="w")
    tk.Label(title_f, text=APP_SUBTITLE, font=("Segoe UI", 8),
             bg=HDR_BG, fg="#90CAF9").pack(anchor="w")

    # Right: Standards + Version
    right = tk.Frame(header, bg=HDR_BG)
    right.pack(side="right", padx=12)
    tk.Label(right, text="IS 456 │ SP 34:1987 │ IRC:112",
             font=("Segoe UI", 8, "italic"), bg=HDR_BG, fg="#90CAF9").pack(anchor="e")
    tk.Label(right, text=f"v{APP_VERSION} │ {COMPANY}",
             font=("Segoe UI", 8), bg=HDR_BG, fg="#64B5F6").pack(anchor="e")

    return header


def create_footer(root):
    """Create the status/footer bar."""
    footer = tk.Frame(root, bg="#0A1929", pady=3)
    footer.pack(fill="x", side="bottom")

    # Library status
    libs = []
    try:
        import openpyxl; libs.append("✅ openpyxl")
    except ImportError:
        libs.append("⚠ openpyxl")
    try:
        import reportlab; libs.append("✅ reportlab")
    except ImportError:
        libs.append("⚠ reportlab")
    try:
        import matplotlib; libs.append("✅ matplotlib")
    except ImportError:
        libs.append("⚠ matplotlib")
    try:
        import pandas; libs.append("✅ pandas")
    except ImportError:
        libs.append("⚠ pandas")
    try:
        from PIL import Image; libs.append("✅ pillow")
    except ImportError:
        libs.append("⚠ pillow")

    all_ok = all("✅" in l for l in libs)
    color = SUC if all_ok else WRN

    tk.Label(footer,
             text=f"  {' │ '.join(libs)}  │  {date.today()}",
             font=("Segoe UI", 8), bg="#0A1929", fg=color).pack(side="left")

    tk.Label(footer,
             text="For reference only — verify with qualified engineer  ",
             font=("Segoe UI", 8), bg="#0A1929", fg="#546E7A").pack(side="right")

    return footer


def auto_backup():
    """Create automatic backup on startup."""
    try:
        last = get_setting("last_backup", "")
        today = date.today().isoformat()
        if last != today:
            path = create_backup()
            if path:
                set_setting("last_backup", today)
    except Exception:
        pass


def main():
    # Initialize database
    init_db()

    # Auto backup
    threading.Thread(target=auto_backup, daemon=True).start()

    # Create main window
    root = tk.Tk()
    root.title(f"{APP_NAME} — {APP_SUBTITLE} │ {COMPANY}")
    root.geometry("1200x800")
    root.configure(bg=BG)
    root.resizable(True, True)

    # Try to set window icon
    try:
        root.iconbitmap(default="")
    except Exception:
        pass

    # Configure styles
    configure_styles()

    # Header
    create_header(root)

    # Main notebook
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    # Import and create tabs
    try:
        from tabs.tab_calculator import create_tab as calc_tab
        calc_tab(notebook)
    except Exception as e:
        print(f"Calculator tab error: {e}")

    try:
        from tabs.tab_barbending import create_tab as bb_tab
        bb_tab(notebook)
    except Exception as e:
        print(f"Bar Bending tab error: {e}")

    try:
        from tabs.tab_bbs import create_tab as bbs_tab
        bbs_tab(notebook)
    except Exception as e:
        print(f"BBS tab error: {e}")

    try:
        from tabs.tab_estimation import create_tab as est_tab
        est_tab(notebook)
    except Exception as e:
        print(f"Estimation tab error: {e}")

    try:
        from tabs.tab_checks import create_tab as chk_tab
        chk_tab(notebook)
    except Exception as e:
        print(f"Checks tab error: {e}")

    try:
        from tabs.tab_reference import create_tab as ref_tab
        ref_tab(notebook)
    except Exception as e:
        print(f"Reference tab error: {e}")

    # Footer
    create_footer(root)

    # Center window on screen
    root.update_idletasks()
    w = root.winfo_width(); h = root.winfo_height()
    sw = root.winfo_screenwidth(); sh = root.winfo_screenheight()
    x = (sw - w) // 2; y = (sh - h) // 2
    root.geometry(f"{w}x{h}+{x}+{y}")

    # Start main loop
    root.mainloop()


if __name__ == "__main__":
    main()
