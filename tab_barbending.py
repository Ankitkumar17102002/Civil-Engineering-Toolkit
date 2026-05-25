# tabs/tab_barbending.py — Bar Bending Shape + Cut Length Tab
import tkinter as tk
from tkinter import ttk, messagebox
from config import BAR_DIAS, SHAPES, unit_weight
from engineering import cutting_length
from shape_drawing import draw_shape_to_tk

BG = "#0F1923"; CARD = "#1E3247"; INP = "#253D54"; ACC = "#4FC3F7"
FG = "#E8EDF2"; MUT = "#8B9DB5"; SUC = "#66BB6A"; GRN_BG = "#1B3A2A"

def create_tab(notebook):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="  📐 Bar Bending  ")

    canvas = tk.Canvas(frame, highlightthickness=0)
    sb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y"); canvas.pack(side="left", fill="both", expand=True)
    inner = tk.Frame(canvas, bg=BG)
    cwin = canvas.create_window((0,0), window=inner, anchor="nw")
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(cwin, width=e.width))
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120),"units"))

    tk.Label(inner, text="BAR BENDING SHAPES — Cut Length Calculator", font=("Segoe UI",16,"bold"),
             bg=BG, fg=ACC).pack(pady=(20,4))
    tk.Label(inner, text="Select shape → enter dimensions → auto-calculate & draw",
             font=("Segoe UI",9), bg=BG, fg=MUT).pack(pady=(0,12))

    wrap = tk.Frame(inner, bg=BG); wrap.pack(fill="x", padx=24)

    def card(parent, title):
        outer = tk.Frame(parent, bg="#2D4A66", padx=1, pady=1)
        inner_f = tk.Frame(outer, bg=CARD, padx=16, pady=12)
        inner_f.pack(fill="both", expand=True)
        tk.Label(inner_f, text=title, font=("Segoe UI",11,"bold"), bg=CARD, fg=ACC).pack(anchor="w", pady=(0,8))
        return outer, inner_f

    # Shape selector
    o1, f1 = card(wrap, "📥  SELECT SHAPE & DIAMETER"); o1.pack(fill="x", pady=6)
    shape_names = [f"{k} — {v['name']}" for k, v in SHAPES.items()]
    shape_codes = list(SHAPES.keys())

    row1 = tk.Frame(f1, bg=CARD); row1.pack(fill="x", pady=3)
    tk.Label(row1, text="Bar Shape", font=("Segoe UI",10), bg=CARD, fg=FG, width=16, anchor="w").pack(side="left")
    shape_v = tk.StringVar(value=shape_names[0])
    ttk.Combobox(row1, textvariable=shape_v, values=shape_names, width=36, state="readonly",
                 font=("Segoe UI",10)).pack(side="left", padx=4)

    row2 = tk.Frame(f1, bg=CARD); row2.pack(fill="x", pady=3)
    tk.Label(row2, text="Bar Diameter φ (mm)", font=("Segoe UI",10), bg=CARD, fg=FG, width=16, anchor="w").pack(side="left")
    dia_v = tk.StringVar(value="16")
    ttk.Combobox(row2, textvariable=dia_v, values=[str(d) for d in BAR_DIAS], width=10,
                 state="readonly", font=("Segoe UI",10)).pack(side="left", padx=4)

    # Dimension inputs
    dim_frame = tk.Frame(f1, bg=CARD)
    dim_frame.pack(fill="x", pady=4)
    dim_vars = {}

    def refresh_dims(*_):
        for w in dim_frame.winfo_children(): w.destroy()
        dim_vars.clear()
        idx = shape_names.index(shape_v.get()) if shape_v.get() in shape_names else 0
        code = shape_codes[idx]
        params = SHAPES[code]["params"]
        for p in params:
            row = tk.Frame(dim_frame, bg=CARD); row.pack(fill="x", pady=2)
            tk.Label(row, text=f"  {p} (mm)", font=("Segoe UI",10), bg=CARD, fg=FG, width=16, anchor="w").pack(side="left")
            var = tk.StringVar(value="500")
            tk.Entry(row, textvariable=var, width=12, font=("Segoe UI",10), bg=INP,
                     fg=FG, relief="flat", bd=0, insertbackground=ACC).pack(side="left", padx=4)
            dim_vars[p] = var

    shape_v.trace_add("write", refresh_dims)
    refresh_dims()

    # Shape sketch
    o2, f2 = card(wrap, "🖊  BAR SHAPE SKETCH (SP 34:1987)"); o2.pack(fill="x", pady=6)
    sketch = tk.Canvas(f2, bg="#F8FBFF", height=220, relief="flat", bd=0, highlightthickness=1,
                       highlightbackground="#2D4A66")
    sketch.pack(fill="x", pady=4)

    # Results
    o3, f3 = card(wrap, "📤  CUT LENGTH & WEIGHT"); o3.pack(fill="x", pady=6)

    def res_field(parent, label, unit="mm"):
        row = tk.Frame(parent, bg=CARD); row.pack(fill="x", pady=2)
        tk.Label(row, text=label, font=("Segoe UI",10), bg=CARD, fg=FG, width=24, anchor="w").pack(side="left")
        var = tk.StringVar(value="—")
        tk.Label(row, textvariable=var, font=("Segoe UI",11,"bold"), bg=GRN_BG, fg=SUC,
                 width=14, relief="flat", pady=4, anchor="center").pack(side="left", padx=4)
        tk.Label(row, text=unit, font=("Segoe UI",9), bg=CARD, fg=MUT).pack(side="left")
        return var

    r_cut = res_field(f3, "Cut Length", "mm")
    r_cut_m = res_field(f3, "Cut Length", "m")
    r_uwt = res_field(f3, "Unit Weight", "kg/m")
    r_wt = res_field(f3, "Weight per bar", "kg")
    r_nos = res_field(f3, "No. of Bars", "nos")
    r_total = res_field(f3, "Total Weight", "kg")

    # No. of bars input
    nos_frame = tk.Frame(f3, bg=CARD); nos_frame.pack(fill="x", pady=3)
    tk.Label(nos_frame, text="Number of Bars", font=("Segoe UI",10), bg=CARD, fg=FG,
             width=24, anchor="w").pack(side="left")
    nos_v = tk.StringVar(value="10")
    tk.Entry(nos_frame, textvariable=nos_v, width=12, font=("Segoe UI",10), bg=INP,
             fg=FG, relief="flat", bd=0, insertbackground=ACC).pack(side="left", padx=4)

    formula_v = tk.StringVar(value="")
    tk.Label(f3, textvariable=formula_v, font=("Segoe UI",9,"italic"), bg=CARD, fg=MUT).pack(anchor="w", pady=2)

    status_v = tk.StringVar(value="")
    tk.Label(inner, textvariable=status_v, font=("Segoe UI",10), bg=BG, fg=SUC).pack(pady=4)

    def calculate():
        try:
            idx = shape_names.index(shape_v.get()) if shape_v.get() in shape_names else 0
            code = shape_codes[idx]
            shape = SHAPES[code]
            dia = int(dia_v.get())
            params = shape["params"]
            vals = [float(dim_vars[p].get() or 0) for p in params]
            A = vals[0] if len(vals) > 0 else 0
            B = vals[1] if len(vals) > 1 else 0
            C = vals[2] if len(vals) > 2 else 0
            cl = cutting_length(code, dia, A, B, C)
            uwt = unit_weight(dia)
            nos = int(nos_v.get() or 1)
            wt_each = round(cl/1000 * uwt, 3)
            total = round(wt_each * nos, 2)

            r_cut.set(f"{cl:.0f}")
            r_cut_m.set(f"{cl/1000:.3f}")
            r_uwt.set(f"{uwt:.3f}")
            r_wt.set(f"{wt_each:.3f}")
            r_nos.set(str(nos))
            r_total.set(f"{total:.2f}")
            formula_v.set(f"Formula: {shape['formula']}  │  φ{dia}  │  SP34:{shape.get('sp_ref','')}")
            status_v.set(f"✅  Shape {code} │ Cut = {cl:.0f} mm │ φ{dia} │ {nos} bars = {total:.2f} kg")

            sketch.update_idletasks()
            draw_shape_to_tk(code, dia, A, B, C, sketch)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    btn_f = tk.Frame(inner, bg=BG); btn_f.pack(pady=12)
    tk.Button(btn_f, text="⚡  CALCULATE & DRAW", command=calculate, bg=ACC, fg="#0F1923",
              font=("Segoe UI",11,"bold"), width=24, relief="flat", padx=10, pady=8,
              cursor="hand2", bd=0).pack()

    # Auto-recalc on diameter change
    def on_dia_change(*_):
        try: calculate()
        except: pass
    dia_v.trace_add("write", on_dia_change)

    return frame
