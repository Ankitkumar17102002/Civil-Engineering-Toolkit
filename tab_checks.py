# tabs/tab_checks.py — Quick Member Checks Tab
import tkinter as tk
from tkinter import ttk, messagebox
import math
from config import BAR_DIAS, BAR_AREAS
from engineering import (check_beam_steel, check_column_steel, check_slab_steel,
                         check_stirrup_spacing, calc_ld, calc_lap)

BG="#0F1923"; CARD="#1E3247"; INP="#253D54"; ACC="#4FC3F7"
FG="#E8EDF2"; MUT="#8B9DB5"; SUC="#66BB6A"; GRN="#1B3A2A"; ERR="#EF5350"

def create_tab(notebook):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="  ✅ Member Checks  ")

    canvas = tk.Canvas(frame, highlightthickness=0)
    sb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y"); canvas.pack(side="left", fill="both", expand=True)
    inner = tk.Frame(canvas, bg=BG)
    cwin = canvas.create_window((0,0), window=inner, anchor="nw")
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(cwin, width=e.width))

    tk.Label(inner, text="QUICK MEMBER CHECKS — IS 456", font=("Segoe UI",16,"bold"),
             bg=BG, fg=ACC).pack(pady=(20,14))
    wrap = tk.Frame(inner, bg=BG); wrap.pack(fill="x", padx=24)
    fy_opts = ["250 — Fe250","415 — Fe415","500 — Fe500"]
    fck_opts = ["15 — M15","20 — M20","25 — M25","30 — M30","35 — M35","40 — M40"]

    def card(parent, title):
        outer = tk.Frame(parent, bg="#2D4A66", padx=1, pady=1)
        f = tk.Frame(outer, bg=CARD, padx=16, pady=12)
        f.pack(fill="both", expand=True)
        tk.Label(f, text=title, font=("Segoe UI",11,"bold"), bg=CARD, fg=ACC).pack(anchor="w", pady=(0,8))
        return outer, f

    def make_check(parent, title, inputs_def, results_def, calc_fn):
        o, f = card(parent, title); o.pack(fill="x", pady=6)
        ivars = {}
        for lbl, default, opts in inputs_def:
            row = tk.Frame(f, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, font=("Segoe UI",10), bg=CARD, fg=FG, width=28, anchor="w").pack(side="left")
            var = tk.StringVar(value=default)
            if opts:
                ttk.Combobox(row, textvariable=var, values=opts, width=14, state="readonly",
                             font=("Segoe UI",10)).pack(side="left", padx=4)
            else:
                tk.Entry(row, textvariable=var, width=14, font=("Segoe UI",10), bg=INP,
                         fg=FG, relief="flat", bd=0, insertbackground=ACC).pack(side="left", padx=4)
            ivars[lbl] = var
        tk.Frame(f, height=1, bg="#2D4A66").pack(fill="x", pady=4)
        rvars = {}
        for lbl, unit in results_def:
            row = tk.Frame(f, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, font=("Segoe UI",10), bg=CARD, fg=FG, width=28, anchor="w").pack(side="left")
            var = tk.StringVar(value="—")
            tk.Label(row, textvariable=var, font=("Segoe UI",11,"bold"), bg=GRN, fg=SUC,
                     width=14, relief="flat", pady=3, anchor="center").pack(side="left", padx=4)
            if unit:
                tk.Label(row, text=unit, font=("Segoe UI",9), bg=CARD, fg=MUT).pack(side="left")
            rvars[lbl] = var

        def do_check():
            try: calc_fn(ivars, rvars)
            except Exception as e: messagebox.showerror("Error", str(e))

        tk.Button(f, text="✓ Check", command=do_check, bg=ACC, fg="#0F1923",
                  font=("Segoe UI",10,"bold"), width=14, relief="flat", pady=4, cursor="hand2", bd=0).pack(pady=6)

    # Beam check
    def beam_calc(iv, rv):
        b=float(iv["Width b (mm)"].get()); d=float(iv["Eff. depth d (mm)"].get())
        Ast=float(iv["Ast provided (mm²)"].get()); fy=float(iv["fy (N/mm²)"].get().split()[0])
        r = check_beam_steel(b, d, Ast, fy)
        rv["pt provided (%)"].set(f"{r['pt']:.3f}")
        rv["pt min (%)"].set(f"{r['pt_min']:.3f}")
        rv["pt max (%)"].set(f"{r['pt_max']:.1f}")
        rv["Ast min (mm²)"].set(f"{r['Ast_min']:.1f}")
        rv["Ast max (mm²)"].set(f"{r['Ast_max']:.1f}")
        rv["Status"].set(f"✅ {r['status']}" if r['status']=="OK" else f"❌ {r['status']}")

    make_check(wrap, "🏗  BEAM STEEL CHECK (IS 456 cl 26.5.1)",
        [("Width b (mm)","230",None),("Eff. depth d (mm)","400",None),
         ("Ast provided (mm²)","804",None),("fy (N/mm²)","415 — Fe415",fy_opts)],
        [("pt provided (%)","%"),("pt min (%)","%"),("pt max (%)","%"),
         ("Ast min (mm²)","mm²"),("Ast max (mm²)","mm²"),("Status","")], beam_calc)

    # Column check
    def col_calc(iv, rv):
        b=float(iv["Width b (mm)"].get()); D=float(iv["Depth D (mm)"].get())
        Asc=float(iv["Asc provided (mm²)"].get())
        r = check_column_steel(b, D, Asc)
        rv["psc provided (%)"].set(f"{r['psc']:.3f}")
        rv["psc min (%)"].set(f"{r['psc_min']:.1f}")
        rv["psc max (%)"].set(f"{r['psc_max']:.1f}")
        rv["Asc min (mm²)"].set(f"{r['Asc_min']:.1f}")
        rv["Asc max (mm²)"].set(f"{r['Asc_max']:.1f}")
        rv["Status"].set(f"✅ {r['status']}" if r['status']=="OK" else f"❌ {r['status']}")

    make_check(wrap, "🏛  COLUMN STEEL CHECK (IS 456 cl 26.5.3)",
        [("Width b (mm)","300",None),("Depth D (mm)","400",None),("Asc provided (mm²)","1256",None)],
        [("psc provided (%)","%"),("psc min (%)","%"),("psc max (%)","%"),
         ("Asc min (mm²)","mm²"),("Asc max (mm²)","mm²"),("Status","")], col_calc)

    # Slab check
    def slab_calc(iv, rv):
        D=float(iv["Slab thickness D (mm)"].get()); fy=float(iv["fy (N/mm²)"].get().split()[0])
        r = check_slab_steel(D, fy)
        rv["Min pt (%)"].set(f"{r['pt_min']:.2f}")
        rv["Ast min/m (mm²/m)"].set(f"{r['Ast_min_per_m']:.1f}")

    make_check(wrap, "🧱  SLAB MINIMUM STEEL (IS 456 cl 26.5.2.1)",
        [("Slab thickness D (mm)","125",None),("fy (N/mm²)","415 — Fe415",fy_opts)],
        [("Min pt (%)","%"),("Ast min/m (mm²/m)","mm²/m")], slab_calc)

    # Stirrup check
    def stirrup_calc(iv, rv):
        d=float(iv["Eff. depth d (mm)"].get()); sv=float(iv["Stirrup spacing sv (mm)"].get())
        r = check_stirrup_spacing(d, sv)
        rv["Max spacing 0.75d (mm)"].set(f"{r['sv_max_075d']:.0f}")
        rv["Governing max (mm)"].set(f"{r['sv_governing']:.0f}")
        rv["Status"].set(f"✅ {r['status']}" if r['status']=="OK" else f"❌ {r['status']}")

    make_check(wrap, "🔩  STIRRUP SPACING CHECK (IS 456 cl 26.5.1.5)",
        [("Eff. depth d (mm)","400",None),("Stirrup spacing sv (mm)","150",None)],
        [("Max spacing 0.75d (mm)","mm"),("Governing max (mm)","mm"),("Status","")], stirrup_calc)

    # Footing check
    def footing_calc(iv, rv):
        L=float(iv["Length L (m)"].get()); B=float(iv["Width B (m)"].get())
        D=float(iv["Depth D (mm)"].get()); cover=float(iv["Cover (mm)"].get())
        dia=int(iv["Main bar φ (mm)"].get()); nb=int(iv["Bars each way"].get())
        fy=int(iv["fy (N/mm²)"].get().split()[0]); fck=int(iv["fck (N/mm²)"].get().split()[0])
        eff_d = D-cover-dia/2
        bar_len = round(L*1000-2*cover+2*16*dia, 0)
        ast = nb * math.pi * dia**2 / 4
        pt = 100*ast/(B*1000*eff_d)
        ld = calc_ld(dia, fy, fck)
        wt = round(2*nb*bar_len*dia**2/162/1000, 2)
        rv["Eff. depth (mm)"].set(f"{eff_d:.0f}")
        rv["Bar length (mm)"].set(f"{bar_len:.0f}")
        rv["Ld required (mm)"].set(f"{ld:.0f}")
        rv["Ast provided (mm²)"].set(f"{ast:.1f}")
        rv["pt (%)"].set(f"{pt:.3f}")
        rv["Approx steel (kg)"].set(f"{wt:.2f}")

    make_check(wrap, "🏠  FOOTING CHECK (IS 456 cl 34)",
        [("Length L (m)","2.0",None),("Width B (m)","2.0",None),("Depth D (mm)","500",None),
         ("Cover (mm)","50",None),("Main bar φ (mm)","16",[str(d) for d in BAR_DIAS]),
         ("Bars each way","8",None),("fy (N/mm²)","415 — Fe415",fy_opts),
         ("fck (N/mm²)","20 — M20",fck_opts)],
        [("Eff. depth (mm)","mm"),("Bar length (mm)","mm"),("Ld required (mm)","mm"),
         ("Ast provided (mm²)","mm²"),("pt (%)",""),("Approx steel (kg)","kg")], footing_calc)

    return frame
