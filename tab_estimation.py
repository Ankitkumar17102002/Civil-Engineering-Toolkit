# tabs/tab_estimation.py — Material Estimation & Cost Tab
import tkinter as tk
from tkinter import ttk, messagebox
import os
from datetime import date
from config import BAR_DIAS, MIX_DATA, DEFAULT_RATES, MEMBER_TYPES, unit_weight
from engineering import (concrete_volume, formwork_area, mix_quantities,
                         estimate_steel_kg, cost_estimate, binding_wire_kg)

BG    = "#0F1923"
CARD  = "#1E3247"
INP   = "#253D54"
ACC   = "#4FC3F7"
FG    = "#E8EDF2"
MUT   = "#8B9DB5"
SUC   = "#66BB6A"
GRN   = "#1B3A2A"
GLD   = "#FFD54F"
WRN   = "#FFA726"
ERR   = "#EF5350"


def create_tab(notebook):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="  🏗 Estimation  ")

    # ── Shared state ──────────────────────────────────────────
    state = {"project_id": None}

    # In-memory store for estimation rows (each entry is a dict)
    est_rows: list = []

    # ── Scrollable canvas ─────────────────────────────────────
    canvas = tk.Canvas(frame, highlightthickness=0)
    sb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    inner = tk.Frame(canvas, bg=BG)
    cwin  = canvas.create_window((0, 0), window=inner, anchor="nw")
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>",  lambda e: canvas.itemconfig(cwin, width=e.width))

    tk.Label(inner, text="MATERIAL ESTIMATION — Concrete, Steel & Cost",
             font=("Segoe UI", 16, "bold"), bg=BG, fg=ACC).pack(pady=(20, 4))
    tk.Label(inner, text="Enter member dimensions → ESTIMATE → ➕ ADD to table → export",
             font=("Segoe UI", 9), bg=BG, fg=MUT).pack(pady=(0, 12))
    wrap = tk.Frame(inner, bg=BG)
    wrap.pack(fill="x", padx=24)

    # ── Project header ────────────────────────────────────────
    pf = tk.Frame(wrap, bg=CARD, padx=14, pady=8)
    pf.pack(fill="x", pady=6)
    tk.Label(pf, text="PROJECT", font=("Segoe UI", 11, "bold"), bg=CARD, fg=ACC).pack(anchor="w", pady=(0, 4))
    pr = tk.Frame(pf, bg=CARD)
    pr.pack(fill="x")

    def pfield(parent, label, default="", w=22):
        tk.Label(parent, text=label, font=("Segoe UI", 9), bg=CARD, fg=FG).pack(side="left", padx=(0, 2))
        var = tk.StringVar(value=default)
        tk.Entry(parent, textvariable=var, width=w, font=("Segoe UI", 10),
                 bg=INP, fg=FG, relief="flat", bd=0,
                 insertbackground=ACC).pack(side="left", padx=(0, 14))
        return var

    v_proj  = pfield(pr, "Project:",     "Bridge Ch 4+940")
    v_chain = pfield(pr, "Chainage:",    "Ch 4+940 km", 14)
    v_prep  = pfield(pr, "Prepared by:", "Sparsh Engineering", 16)

    def ensure_project():
        if state["project_id"]:
            return state["project_id"]
        try:
            from database import get_all_projects, create_project
            projects = get_all_projects()
            name = v_proj.get().strip()
            for p in projects:
                if p["name"] == name:
                    state["project_id"] = p["id"]
                    return p["id"]
            pid = create_project(name, v_chain.get(), "", v_prep.get())
            state["project_id"] = pid
            return pid
        except ImportError:
            return None

    # ── Helper widgets ────────────────────────────────────────
    def card(parent, title):
        outer = tk.Frame(parent, bg="#2D4A66", padx=1, pady=1)
        f = tk.Frame(outer, bg=CARD, padx=16, pady=12)
        f.pack(fill="both", expand=True)
        tk.Label(f, text=title, font=("Segoe UI", 11, "bold"), bg=CARD, fg=ACC).pack(anchor="w", pady=(0, 8))
        return outer, f

    def lbl_dd(p, label, opts, default, w=18):
        row = tk.Frame(p, bg=CARD)
        row.pack(fill="x", pady=3)
        tk.Label(row, text=label, font=("Segoe UI", 10), bg=CARD, fg=FG,
                 width=30, anchor="w").pack(side="left")
        var = tk.StringVar(value=default)
        ttk.Combobox(row, textvariable=var, values=opts, width=w, state="readonly",
                     font=("Segoe UI", 10)).pack(side="left", padx=4)
        return var

    def lbl_entry(p, label, default="", w=14):
        row = tk.Frame(p, bg=CARD)
        row.pack(fill="x", pady=3)
        tk.Label(row, text=label, font=("Segoe UI", 10), bg=CARD, fg=FG,
                 width=30, anchor="w").pack(side="left")
        var = tk.StringVar(value=str(default))
        tk.Entry(row, textvariable=var, width=w, font=("Segoe UI", 10),
                 bg=INP, fg=FG, relief="flat", bd=0,
                 insertbackground=ACC).pack(side="left", padx=4)
        return var

    def res_field(p, label, unit=""):
        row = tk.Frame(p, bg=CARD)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label, font=("Segoe UI", 10), bg=CARD, fg=FG,
                 width=30, anchor="w").pack(side="left")
        var = tk.StringVar(value="—")
        tk.Label(row, textvariable=var, font=("Segoe UI", 11, "bold"),
                 bg=GRN, fg=SUC, width=14, relief="flat",
                 pady=4, anchor="center").pack(side="left", padx=4)
        if unit:
            tk.Label(row, text=unit, font=("Segoe UI", 9), bg=CARD, fg=MUT).pack(side="left")
        return var

    # ── Card 1 — Geometry ─────────────────────────────────────
    o1, f1 = card(wrap, "📥  MEMBER GEOMETRY")
    o1.pack(fill="x", pady=6)
    v_mem = lbl_dd(f1, "Member Type", MEMBER_TYPES[:8], "Beam")
    v_len = lbl_entry(f1, "Length / Height L (m)", "5.0")
    v_wid = lbl_entry(f1, "Width b (mm)", "230")
    v_dep = lbl_entry(f1, "Total Depth D (mm)", "450")
    v_num = lbl_entry(f1, "Number of Members", "1")
    v_fck = lbl_dd(f1, "Concrete Grade fck (N/mm²)",
                   ["15 — M15", "20 — M20", "25 — M25",
                    "30 — M30", "35 — M35", "40 — M40"], "20 — M20")

    # ── Card 2 — Rates ────────────────────────────────────────
    o2, f2 = card(wrap, "💰  UNIT RATES (₹)")
    o2.pack(fill="x", pady=6)
    v_r_cem  = lbl_entry(f2, "Cement (₹/bag)", "380")
    v_r_sand = lbl_entry(f2, "Sand (₹/m³)", "800")
    v_r_agg  = lbl_entry(f2, "Aggregate (₹/m³)", "1200")
    v_r_st   = lbl_entry(f2, "Steel (₹/kg)", "75")
    v_r_fw   = lbl_entry(f2, "Formwork (₹/m²)", "250")
    v_r_lab  = lbl_entry(f2, "Labour (₹/m³)", "1800")
    v_r_pt   = lbl_entry(f2, "Steel % (approx)", "1.5")

    # ── Card 3 — Quantities ───────────────────────────────────
    o3, f3 = card(wrap, "📤  QUANTITY ESTIMATES")
    o3.pack(fill="x", pady=6)
    r_vol   = res_field(f3, "Volume of Concrete",  "m³")
    r_fw    = res_field(f3, "Formwork Area",        "m²")
    r_cem   = res_field(f3, "Cement",               "bags")
    r_sand  = res_field(f3, "Sand",                 "m³")
    r_agg   = res_field(f3, "Coarse Aggregate",     "m³")
    r_water = res_field(f3, "Water",                "litres")
    r_steel = res_field(f3, "Steel (approx)",       "kg")
    r_wire  = res_field(f3, "Binding Wire",         "kg")
    mix_v   = tk.StringVar(value="")
    tk.Label(f3, textvariable=mix_v, font=("Segoe UI", 9, "italic"),
             bg=CARD, fg=WRN).pack(anchor="w", pady=2)

    # ── Card 4 — Cost ─────────────────────────────────────────
    o4, f4 = card(wrap, "💰  COST ESTIMATE")
    o4.pack(fill="x", pady=6)
    r_cc    = res_field(f4, "Cement Cost",        "₹")
    r_cs    = res_field(f4, "Sand Cost",          "₹")
    r_ca    = res_field(f4, "Aggregate Cost",     "₹")
    r_cst   = res_field(f4, "Steel Cost",         "₹")
    r_cfw   = res_field(f4, "Formwork Cost",      "₹")
    r_clab  = res_field(f4, "Labour Cost",        "₹")
    r_cwire = res_field(f4, "Binding Wire Cost",  "₹")
    tk.Frame(f4, height=1, bg="#2D4A66").pack(fill="x", pady=4)
    r_sub   = res_field(f4, "Sub-Total",          "₹")
    r_cont  = res_field(f4, "Contingency 5%",     "₹")
    r_gst   = res_field(f4, "GST 18%",            "₹")

    # Grand total
    gt_f     = tk.Frame(f4, bg="#FF6F00", padx=2, pady=2)
    gt_f.pack(fill="x", pady=6)
    gt_inner = tk.Frame(gt_f, bg="#0D47A1", padx=12, pady=8)
    gt_inner.pack(fill="x")
    tk.Label(gt_inner, text="GRAND TOTAL", font=("Segoe UI", 12, "bold"),
             bg="#0D47A1", fg="white").pack(side="left")
    r_total = tk.StringVar(value="₹ 0")
    tk.Label(gt_inner, textvariable=r_total, font=("Segoe UI", 16, "bold"),
             bg="#0D47A1", fg=GLD).pack(side="right")

    status_v = tk.StringVar(value="Ready — fill geometry then click ESTIMATE")
    tk.Label(inner, textvariable=status_v, font=("Segoe UI", 10),
             bg=BG, fg=SUC).pack(pady=(4, 0))

    # ── Last computed result cache ────────────────────────────
    _last = {}

    # ── Core compute (shared by ESTIMATE and ADD) ─────────────
    def _run_estimate():
        """Compute quantities + cost, update result widgets. Returns dict or None."""
        try:
            L   = float(v_len.get())
            b   = float(v_wid.get()) / 1000
            D   = float(v_dep.get()) / 1000
            n   = int(v_num.get())
            fck = int(v_fck.get().split()[0])
            pt  = float(v_r_pt.get()) / 100
            mem = v_mem.get()

            vol   = concrete_volume(L, b, D, n)
            fw    = formwork_area(L, b, D, mem, n)
            mq    = mix_quantities(fck, vol)
            steel = estimate_steel_kg(vol, pt * 100)
            wire  = binding_wire_kg(steel)

            # Update quantity display
            r_vol.set(f"{vol:.3f}")
            r_fw.set(f"{fw:.2f}")
            r_cem.set(f"{mq['cement_bags']:.1f}")
            r_sand.set(f"{mq['sand_m3']:.3f}")
            r_agg.set(f"{mq['aggregate_m3']:.3f}")
            r_water.set(f"{mq['water_L']:.0f}")
            r_steel.set(f"{steel:.1f}")
            r_wire.set(f"{wire:.2f}")
            mix_v.set(f"Mix: {mq['mix_ratio']} │ w/c ≈ {mq['wc_ratio']}")

            rates = {
                "cement_bag":      float(v_r_cem.get()),
                "sand_m3":         float(v_r_sand.get()),
                "aggregate_m3":    float(v_r_agg.get()),
                "steel_kg":        float(v_r_st.get()),
                "formwork_m2":     float(v_r_fw.get()),
                "labour_m3":       float(v_r_lab.get()),
                "binding_wire_kg": 85,
            }
            ce = cost_estimate(mq['cement_bags'], mq['sand_m3'], mq['aggregate_m3'],
                               steel, fw, vol, rates)

            # Update cost display
            r_cc.set(f"₹ {ce['cement']:,.0f}")
            r_cs.set(f"₹ {ce['sand']:,.0f}")
            r_ca.set(f"₹ {ce['aggregate']:,.0f}")
            r_cst.set(f"₹ {ce['steel']:,.0f}")
            r_cfw.set(f"₹ {ce['formwork']:,.0f}")
            r_clab.set(f"₹ {ce['labour']:,.0f}")
            r_cwire.set(f"₹ {ce['binding_wire']:,.0f}")
            r_sub.set(f"₹ {ce['subtotal']:,.0f}")
            r_cont.set(f"₹ {ce['contingency']:,.0f}")
            r_gst.set(f"₹ {ce['gst']:,.0f}")
            r_total.set(f"₹ {ce['grand_total']:,.0f}")

            result = {
                "member":       mem,
                "L":            L,
                "b_mm":         float(v_wid.get()),
                "D_mm":         float(v_dep.get()),
                "n":            n,
                "fck":          fck,
                "grade":        v_fck.get(),
                "vol":          vol,
                "fw":           fw,
                "cement_bags":  mq["cement_bags"],
                "sand_m3":      mq["sand_m3"],
                "aggregate_m3": mq["aggregate_m3"],
                "water_L":      mq["water_L"],
                "steel_kg":     steel,
                "wire_kg":      wire,
                "mix_ratio":    mq["mix_ratio"],
                "wc":           mq["wc_ratio"],
            }
            result.update(ce)   # adds cement, sand, aggregate, steel, formwork,
                                 # labour, binding_wire, subtotal, contingency, gst, grand_total

            _last.clear()
            _last.update(result)
            status_v.set(
                f"✅ Grand Total = ₹{ce['grand_total']:,.0f}  │  Click ➕ ADD to save to table"
            )
            return result

        except Exception as e:
            messagebox.showerror("Estimation Error", str(e))
            return None

    # ── Action: ESTIMATE (display only) ──────────────────────
    def estimate():
        _run_estimate()

    # ── Action: ADD row ───────────────────────────────────────
    def add_row():
        result = _run_estimate()
        if result is None:
            return
        est_rows.append(dict(result))
        refresh_table()
        status_v.set(
            f"✅ Added: {result['member']} │ Vol={result['vol']:.3f} m³ │ "
            f"Total=₹{result['grand_total']:,.0f}"
        )

    # ── Action: DELETE selected rows ──────────────────────────
    def delete_selected():
        sel = tree.selection()
        if not sel:
            return
        if messagebox.askyesno("Delete", f"Delete {len(sel)} selected row(s)?"):
            # derive 0-based indices from the '#' column value
            indices = sorted(
                [int(tree.item(item)["values"][0]) - 1 for item in sel],
                reverse=True,
            )
            for idx in indices:
                if 0 <= idx < len(est_rows):
                    est_rows.pop(idx)
            refresh_table()

    # ── Action: CLEAR form ────────────────────────────────────
    def clear_form():
        v_len.set("5.0"); v_wid.set("230"); v_dep.set("450")
        v_num.set("1");   v_r_pt.set("1.5")
        for rv in (r_vol, r_fw, r_cem, r_sand, r_agg, r_water, r_steel, r_wire,
                   r_cc, r_cs, r_ca, r_cst, r_cfw, r_clab, r_cwire,
                   r_sub, r_cont, r_gst):
            rv.set("—")
        r_total.set("₹ 0")
        mix_v.set("")
        status_v.set("Form cleared — ready for next member")

    # ── Build flat rows list for Excel / PDF engine ───────────
    def _build_export_rows(rows):
        out = []
        for r in rows:
            out += [
                ("── GEOMETRY ──",  "",              "",     "", "header"),
                ("Member Type",     r["member"],      "—",    "", "normal"),
                ("Length L",        r["L"],            "m",    "", "normal"),
                ("Width b",         r["b_mm"],         "mm",   "", "normal"),
                ("Depth D",         r["D_mm"],         "mm",   "", "normal"),
                ("No. of Members",  r["n"],            "—",    "", "normal"),
                ("Grade",           r["grade"],        "—",    "", "normal"),
                ("── QUANTITIES ──","",               "",     "", "header"),
                ("Concrete Volume", r["vol"],          "m³",   "", "quantity"),
                ("Formwork Area",   r["fw"],           "m²",   "", "quantity"),
                ("Cement",          r["cement_bags"],  "bags", "", "quantity"),
                ("Sand",            r["sand_m3"],      "m³",   "", "quantity"),
                ("Aggregate",       r["aggregate_m3"], "m³",   "", "quantity"),
                ("Water",           r["water_L"],      "L",    "", "quantity"),
                ("Steel",           r["steel_kg"],     "kg",   "", "quantity"),
                ("Binding Wire",    r["wire_kg"],      "kg",   "", "quantity"),
                ("── COST ──",      "",               "",     "", "header"),
                ("Cement Cost",     r["cement"],       "₹",    "", "cost"),
                ("Sand Cost",       r["sand"],         "₹",    "", "cost"),
                ("Aggregate Cost",  r["aggregate"],    "₹",    "", "cost"),
                ("Steel Cost",      r["steel"],        "₹",    "", "cost"),
                ("Formwork Cost",   r["formwork"],     "₹",    "", "cost"),
                ("Labour Cost",     r["labour"],       "₹",    "", "cost"),
                ("Binding Wire",    r["binding_wire"], "₹",    "", "cost"),
                ("Sub-Total",       r["subtotal"],     "₹",    "", "cost"),
                ("Contingency 5%",  r["contingency"],  "₹",    "", "cost"),
                ("GST 18%",         r["gst"],          "₹",    "", "cost"),
                ("GRAND TOTAL",     r["grand_total"],  "₹",    "", "total"),
                ("",                "",               "",     "", "blank"),
            ]
        return out

    # ── Action: EXCEL export ──────────────────────────────────
    def export_excel():
        source = est_rows if est_rows else ([_last] if _last else [])
        if not source:
            messagebox.showinfo("Empty", "No data to export.\nRun ESTIMATE first.")
            return
        try:
            from excel_engine import export_estimation_excel, HAS_OPENPYXL
            if not HAS_OPENPYXL:
                messagebox.showerror("Missing library", "Run:  pip install openpyxl")
                return
            dl   = os.path.join(os.path.expanduser("~"), "Downloads")
            tag  = source[0]["member"].replace(" ", "_")
            path = os.path.join(dl, f"Estimation_{tag}_{date.today()}.xlsx")
            est_data = {
                "member_type": source[0]["member"],
                "project":     v_proj.get(),
                "chainage":    v_chain.get(),
                "prepared_by": v_prep.get(),
                "rows":        _build_export_rows(source),
            }
            export_estimation_excel(est_data, path)
            status_v.set(f"✅ Excel saved: {os.path.basename(path)}")
            if os.name == "nt":
                os.startfile(path)
        except Exception as e:
            messagebox.showerror("Excel Export Error", str(e))

    # ── Action: PDF export ────────────────────────────────────
    def export_pdf():
        source = est_rows if est_rows else ([_last] if _last else [])
        if not source:
            messagebox.showinfo("Empty", "No data to export.\nRun ESTIMATE first.")
            return
        try:
            from pdf_engine import export_estimation_pdf, HAS_REPORTLAB
            if not HAS_REPORTLAB:
                messagebox.showerror("Missing library", "Run:  pip install reportlab")
                return
            dl   = os.path.join(os.path.expanduser("~"), "Downloads")
            tag  = source[0]["member"].replace(" ", "_")
            path = os.path.join(dl, f"Estimation_{tag}_{date.today()}.pdf")
            info = {
                "name":        v_proj.get(),
                "chainage":    v_chain.get(),
                "prepared_by": v_prep.get(),
            }
            export_estimation_pdf(source, info, path)
            status_v.set(f"✅ PDF saved: {os.path.basename(path)}")
            if os.name == "nt":
                os.startfile(path)
        except Exception as e:
            messagebox.showerror("PDF Export Error", str(e))

    # ── Button bar ────────────────────────────────────────────
    btn_f = tk.Frame(inner, bg=BG)
    btn_f.pack(pady=10)

    def sbtn(text, cmd, color=ACC, w=10):
        return tk.Button(btn_f, text=text, command=cmd,
                         bg=color, fg="#0F1923",
                         font=("Segoe UI", 10, "bold"), width=w,
                         relief="flat", pady=6, cursor="hand2", bd=0)

    tk.Button(btn_f, text="⚡  ESTIMATE", command=estimate,
              bg=ACC, fg="#0F1923", font=("Segoe UI", 11, "bold"), width=16,
              relief="flat", pady=8, cursor="hand2", bd=0).pack(side="left", padx=6)

    sbtn("➕ ADD",     add_row,          SUC,       10).pack(side="left", padx=4)
    sbtn("📊 EXCEL",  export_excel,      ACC,       10).pack(side="left", padx=4)
    sbtn("📄 PDF",    export_pdf,        "#AB47BC",  8).pack(side="left", padx=4)
    sbtn("🗑 DELETE", delete_selected,   ERR,       10).pack(side="left", padx=4)
    sbtn("🔄 CLEAR",  clear_form,        MUT,        8).pack(side="left", padx=4)

    # ── Estimation history table ──────────────────────────────
    tk.Label(inner, text="ESTIMATION TABLE",
             font=("Segoe UI", 11, "bold"), bg=BG, fg=ACC).pack(anchor="w", padx=28, pady=(14, 2))

    tf = tk.Frame(inner, bg=BG)
    tf.pack(fill="both", expand=True, padx=24, pady=(0, 4))

    COLS = ("#", "Member", "L(m)", "b(mm)", "D(mm)", "n", "Grade",
            "Vol(m³)", "FW(m²)", "Cement(bags)", "Sand(m³)",
            "Agg(m³)", "Steel(kg)", "Wire(kg)",
            "Sub-Total(₹)", "Cont(₹)", "GST(₹)", "Grand Total(₹)")
    WIDTHS = [32, 100, 55, 55, 55, 35, 70,
              70, 65, 100, 70,
              65, 72, 65,
              105, 78, 70, 115]

    tree = ttk.Treeview(tf, columns=COLS, show="headings", height=10)
    for col, w in zip(COLS, WIDTHS):
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="center", minwidth=w)

    tsb_h = ttk.Scrollbar(tf, orient="horizontal", command=tree.xview)
    tsb_v = ttk.Scrollbar(tf, orient="vertical",   command=tree.yview)
    tree.configure(xscrollcommand=tsb_h.set, yscrollcommand=tsb_v.set)
    tsb_v.pack(side="right",  fill="y")
    tree.pack(side="top",     fill="both", expand=True)
    tsb_h.pack(side="bottom", fill="x")

    tree.tag_configure("even", background="#1A2A3A")
    tree.tag_configure("odd",  background="#1E3247")

    # ── Summary bar ───────────────────────────────────────────
    summary_v = tk.StringVar(value="No entries yet")
    tk.Label(inner, textvariable=summary_v, font=("Segoe UI", 10, "bold"),
             bg="#0D2137", fg=GLD, pady=5).pack(fill="x", pady=(0, 8))

    def refresh_table():
        for item in tree.get_children():
            tree.delete(item)
        total_vol = total_steel = total_cost = 0.0
        for i, r in enumerate(est_rows):
            total_vol   += r.get("vol", 0)
            total_steel += r.get("steel_kg", 0)
            total_cost  += r.get("grand_total", 0)
            tree.insert("", "end", values=(
                i + 1,
                r["member"],
                f"{r['L']:.2f}",
                f"{r['b_mm']:.0f}",
                f"{r['D_mm']:.0f}",
                r["n"],
                r["grade"],
                f"{r['vol']:.3f}",
                f"{r['fw']:.2f}",
                f"{r['cement_bags']:.1f}",
                f"{r['sand_m3']:.3f}",
                f"{r['aggregate_m3']:.3f}",
                f"{r['steel_kg']:.1f}",
                f"{r['wire_kg']:.2f}",
                f"₹{r['subtotal']:,.0f}",
                f"₹{r['contingency']:,.0f}",
                f"₹{r['gst']:,.0f}",
                f"₹{r['grand_total']:,.0f}",
            ), tags=("even" if i % 2 == 0 else "odd",))

        if est_rows:
            summary_v.set(
                f"Members: {len(est_rows)}  │  "
                f"Total Volume: {total_vol:.3f} m³  │  "
                f"Total Steel: {total_steel:.1f} kg  │  "
                f"Grand Total: ₹{total_cost:,.0f}"
            )
        else:
            summary_v.set("No entries yet — use ➕ ADD after each estimate")

    return frame