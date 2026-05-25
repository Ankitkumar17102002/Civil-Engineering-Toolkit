# tabs/tab_calculator.py — IS SP 34 Calculator Tab
import tkinter as tk
from tkinter import ttk, messagebox
from engineering import tau_bd, calc_ld, calc_lap, anchorage_bend, anchorage_hook
from config import BAR_DIAS, COVER_REQUIREMENTS

def create_tab(notebook):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="  🔢 Calculator  ")

    canvas = tk.Canvas(frame, highlightthickness=0)
    sb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    inner = tk.Frame(canvas, bg="#0F1923")
    cwin = canvas.create_window((0, 0), window=inner, anchor="nw")
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(cwin, width=e.width))
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

    BG = "#0F1923"; CARD = "#1E3247"; INP = "#253D54"; ACC = "#4FC3F7"
    FG = "#E8EDF2"; MUT = "#8B9DB5"; SUC = "#66BB6A"; GRN_BG = "#1B3A2A"

    # Title
    tk.Label(inner, text="IS SP 34:1987 — Engineering Calculator", font=("Segoe UI",16,"bold"),
             bg=BG, fg=ACC).pack(pady=(20,4))
    tk.Label(inner, text="Development Length │ Lap Length │ Anchorage │ Cover",
             font=("Segoe UI",9), bg=BG, fg=MUT).pack(pady=(0,16))

    wrap = tk.Frame(inner, bg=BG); wrap.pack(fill="x", padx=24)

    def card(parent, title):
        outer = tk.Frame(parent, bg="#2D4A66", padx=1, pady=1)
        inner_f = tk.Frame(outer, bg=CARD, padx=16, pady=12)
        inner_f.pack(fill="both", expand=True)
        tk.Label(inner_f, text=title, font=("Segoe UI",11,"bold"), bg=CARD, fg=ACC).pack(anchor="w", pady=(0,8))
        return outer, inner_f

    def lbl_dd(parent, label, options, default, w=18):
        row = tk.Frame(parent, bg=CARD); row.pack(fill="x", pady=3)
        tk.Label(row, text=label, font=("Segoe UI",10), bg=CARD, fg=FG, width=34, anchor="w").pack(side="left")
        var = tk.StringVar(value=default)
        cb = ttk.Combobox(row, textvariable=var, values=options, width=w, state="readonly", font=("Segoe UI",10))
        cb.pack(side="left", padx=4)
        return var

    def res_field(parent, label, unit="mm"):
        row = tk.Frame(parent, bg=CARD); row.pack(fill="x", pady=2)
        tk.Label(row, text=label, font=("Segoe UI",10), bg=CARD, fg=FG, width=34, anchor="w").pack(side="left")
        var = tk.StringVar(value="—")
        tk.Label(row, textvariable=var, font=("Segoe UI",11,"bold"), bg=GRN_BG, fg=SUC,
                 width=14, relief="flat", pady=4, anchor="center").pack(side="left", padx=4)
        tk.Label(row, text=unit, font=("Segoe UI",9), bg=CARD, fg=MUT).pack(side="left")
        return var

    # Input Card
    o1, f1 = card(wrap, "📥  INPUT PARAMETERS"); o1.pack(fill="x", pady=6)
    dia_v = lbl_dd(f1, "Bar Diameter φ (mm)", [str(d) for d in BAR_DIAS], "16")
    fy_v = lbl_dd(f1, "Steel Grade fy (N/mm²)",
                  ["250 — Fe250","415 — Fe415 (TMT)","500 — Fe500 (TMT)","550 — Fe550"], "415 — Fe415 (TMT)")
    fck_v = lbl_dd(f1, "Concrete Grade fck (N/mm²)",
                   ["15 — M15","20 — M20","25 — M25","30 — M30","35 — M35","40 — M40"], "20 — M20")
    bt_v = lbl_dd(f1, "Bar Type", ["Plain","Deformed"], "Deformed")

    # Development Length Card
    o2, f2 = card(wrap, "📤  DEVELOPMENT LENGTH (cl 4.2.2)"); o2.pack(fill="x", pady=6)
    r_tau = res_field(f2, "Design Bond Stress τbd", "N/mm²")
    r_ldt = res_field(f2, "Ld — Tension")
    r_ldc = res_field(f2, "Ld — Compression")
    r_ldm = res_field(f2, "Ld — Tension (m)", "m")

    # Lap Length Card
    o3, f3 = card(wrap, "📤  LAP LENGTH (cl 4.4.1)"); o3.pack(fill="x", pady=6)
    r_lft = res_field(f3, "Lap — Flexural Tension max(Ld,30φ)")
    r_ldt2 = res_field(f3, "Lap — Direct Tension max(2Ld,30φ)")
    r_lc = res_field(f3, "Lap — Compression max(Ld_c,24φ)")

    # Anchorage Card
    o4, f4 = card(wrap, "📤  ANCHORAGE (cl 4.3.1.2)"); o4.pack(fill="x", pady=6)
    r_hook = res_field(f4, "Standard U-Hook = 16φ")
    r_b45 = res_field(f4, "45° Bend = 4φ")
    r_b90 = res_field(f4, "90° Bend = 8φ")
    r_b135 = res_field(f4, "135° Bend = 12φ")

    # Cover Card
    o5, f5 = card(wrap, "📤  CONCRETE COVER (IS 456 Table 16)"); o5.pack(fill="x", pady=6)
    cover_vars = {}
    for m in COVER_REQUIREMENTS:
        cover_vars[m] = res_field(f5, f"  {m}")

    status_v = tk.StringVar(value="")
    tk.Label(inner, textvariable=status_v, font=("Segoe UI",10), bg=BG, fg=SUC).pack(pady=6)

    def calculate():
        try:
            dia = int(dia_v.get()); fy = int(fy_v.get().split()[0])
            fck = int(fck_v.get().split()[0]); bt = bt_v.get()
            r_tau.set(f"{tau_bd(fck,bt,'Tension'):.3f}")
            r_ldt.set(f"{calc_ld(dia,fy,fck,bt,'Tension'):.0f}")
            r_ldc.set(f"{calc_ld(dia,fy,fck,bt,'Compression'):.0f}")
            r_ldm.set(f"{calc_ld(dia,fy,fck,bt,'Tension')/1000:.3f}")
            r_lft.set(f"{calc_lap(dia,fy,fck,bt,'Flexural Tension'):.0f}")
            r_ldt2.set(f"{calc_lap(dia,fy,fck,bt,'Direct Tension'):.0f}")
            r_lc.set(f"{calc_lap(dia,fy,fck,bt,'Compression'):.0f}")
            r_hook.set(str(anchorage_hook(dia)))
            r_b45.set(str(anchorage_bend(dia,45)))
            r_b90.set(str(anchorage_bend(dia,90)))
            r_b135.set(str(anchorage_bend(dia,135)))
            for m, rv in cover_vars.items():
                rv.set(str(max(COVER_REQUIREMENTS[m], dia)))
            status_v.set(f"✅  φ{dia} │ fy={fy} │ fck={fck} │ {bt}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    btn_f = tk.Frame(inner, bg=BG); btn_f.pack(pady=12)
    tk.Button(btn_f, text="⚡  CALCULATE ALL", command=calculate, bg=ACC, fg="#0F1923",
              font=("Segoe UI",11,"bold"), width=22, relief="flat", padx=10, pady=8,
              cursor="hand2", activebackground="#29B6F6", bd=0).pack()

    return frame
