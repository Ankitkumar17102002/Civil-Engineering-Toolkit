# tabs/tab_bbs.py — BBS Automation Tab
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
from datetime import date
from config import BAR_DIAS, MEMBER_TYPES, SHAPES, unit_weight
from engineering import cutting_length, validate_bar_entry
from database import (create_project, get_all_projects, add_bbs_entry,
                      get_bbs_entries, delete_bbs_entry, get_bbs_summary)

BG="#0F1923"; CARD="#1E3247"; INP="#253D54"; ACC="#4FC3F7"
FG="#E8EDF2"; MUT="#8B9DB5"; SUC="#66BB6A"; GRN="#1B3A2A"
WRN="#FFA726"; ERR="#EF5350"; GLD="#FFD54F"

def create_tab(notebook):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="  📋 BBS  ")
    state = {"project_id": None, "entries": []}

    # ── Top bar ───────────────────────────────────────────────
    top = tk.Frame(frame, bg="#0D47A1", pady=8); top.pack(fill="x")
    tk.Label(top, text="  BBS AUTOMATION — Bar Bending Schedule",
             font=("Segoe UI",14,"bold"), bg="#0D47A1", fg="white").pack(side="left")
    tk.Label(top, text="Sparsh Engineering │ IS SP34:1987  ",
             font=("Segoe UI",9,"italic"), bg="#0D47A1", fg="#90CAF9").pack(side="right")

    # ── Project panel ─────────────────────────────────────────
    pf = tk.Frame(frame, bg=CARD, padx=14, pady=8); pf.pack(fill="x")
    tk.Label(pf, text="PROJECT", font=("Segoe UI",11,"bold"), bg=CARD, fg=ACC).pack(anchor="w", pady=(0,4))
    pr = tk.Frame(pf, bg=CARD); pr.pack(fill="x")

    def pfield(parent, label, default="", w=22):
        tk.Label(parent, text=label, font=("Segoe UI",9), bg=CARD, fg=FG).pack(side="left", padx=(0,2))
        var = tk.StringVar(value=default)
        tk.Entry(parent, textvariable=var, width=w, font=("Segoe UI",10), bg=INP,
                 fg=FG, relief="flat", bd=0, insertbackground=ACC).pack(side="left", padx=(0,14))
        return var

    v_proj = pfield(pr, "Project:", "Bridge Ch 4+940")
    v_chain = pfield(pr, "Chainage:", "Ch 4+940 km", 14)
    v_prep = pfield(pr, "Prepared by:", "Sparsh Engineering", 16)

    # Create/load project
    def ensure_project():
        if state["project_id"]: return state["project_id"]
        projects = get_all_projects()
        name = v_proj.get().strip()
        for p in projects:
            if p["name"] == name:
                state["project_id"] = p["id"]
                return p["id"]
        pid = create_project(name, v_chain.get(), "", v_prep.get())
        state["project_id"] = pid
        return pid

    # ── Form panel ────────────────────────────────────────────
    ff = tk.Frame(frame, bg=CARD, padx=14, pady=10); ff.pack(fill="x")
    tk.Label(ff, text="BAR DATA INPUT", font=("Segoe UI",11,"bold"), bg=CARD, fg=ACC).pack(anchor="w", pady=(0,6))

    form = tk.Frame(ff, bg=CARD); form.pack(fill="x")
    form_vars = {}

    def ffield(parent, row, col, label, default="", w=10, dd=None):
        tk.Label(parent, text=label, font=("Segoe UI",9), bg=CARD, fg=FG, anchor="e").grid(
            row=row, column=col, sticky="e", padx=(8,2), pady=3)
        var = tk.StringVar(value=str(default))
        if dd:
            ttk.Combobox(parent, textvariable=var, values=dd, width=w, state="readonly",
                         font=("Segoe UI",10)).grid(row=row, column=col+1, sticky="w", padx=(0,4))
        else:
            tk.Entry(parent, textvariable=var, width=w+2, font=("Segoe UI",10), bg=INP,
                     fg=FG, relief="flat", bd=0, insertbackground=ACC).grid(
                row=row, column=col+1, sticky="w", padx=(0,4))
        return var

    form_vars["member"] = ffield(form, 0, 0, "Member Type", "Beam", 20, MEMBER_TYPES)
    form_vars["mark"] = ffield(form, 0, 2, "Bar Mark *", "T1")
    shape_names = [f"{k} — {v['name']}" for k,v in SHAPES.items()]
    form_vars["shape"] = ffield(form, 0, 4, "Shape Code", shape_names[0], 28, shape_names)
    form_vars["dia"] = ffield(form, 1, 0, "Bar Dia (mm)*", "16", 8, [str(d) for d in BAR_DIAS])
    form_vars["spacing"] = ffield(form, 1, 2, "Spacing (mm)", "150")
    form_vars["nos"] = ffield(form, 1, 4, "No. of Bars*", "10")
    form_vars["A"] = ffield(form, 2, 0, "A (mm) *", "1000")
    form_vars["B"] = ffield(form, 2, 2, "B (mm)", "400")
    form_vars["C"] = ffield(form, 2, 4, "C (mm)", "0")
    form_vars["cover"] = ffield(form, 3, 0, "Cover (mm)", "25")
    form_vars["remarks"] = ffield(form, 3, 2, "Remarks", "", 20)

    # Auto-calculated fields
    auto_f = tk.Frame(ff, bg=CARD); auto_f.pack(fill="x", pady=(6,0))
    r_cut = tk.StringVar(value="—"); r_uwt = tk.StringVar(value="—"); r_tot = tk.StringVar(value="—")

    def auto_lbl(parent, label, var, color=SUC):
        tk.Label(parent, text=label, font=("Segoe UI",9), bg=CARD, fg=MUT).pack(side="left", padx=(10,2))
        tk.Label(parent, textvariable=var, font=("Segoe UI",11,"bold"), bg=GRN, fg=color,
                 width=12, relief="flat", anchor="center").pack(side="left", padx=(0,8))

    auto_lbl(auto_f, "Cut Len (mm):", r_cut)
    auto_lbl(auto_f, "Unit Wt (kg/m):", r_uwt)
    auto_lbl(auto_f, "Total Wt (kg):", r_tot, GLD)

    # Error display
    err_v = tk.StringVar(value="")
    err_lbl = tk.Label(ff, textvariable=err_v, font=("Segoe UI",9), bg=CARD, fg=WRN,
                       wraplength=800, justify="left")
    err_lbl.pack(anchor="w", pady=(4,0))

    def auto_calc(*_):
        try:
            idx = shape_names.index(form_vars["shape"].get()) if form_vars["shape"].get() in shape_names else 0
            code = list(SHAPES.keys())[idx]
            dia = int(form_vars["dia"].get())
            A = float(form_vars["A"].get() or 0)
            B = float(form_vars["B"].get() or 0)
            C = float(form_vars["C"].get() or 0)
            nos = int(form_vars["nos"].get() or 1)
            cl = cutting_length(code, dia, A, B, C)
            uwt = unit_weight(dia)
            tot = round(cl/1000 * nos * uwt, 2)
            r_cut.set(f"{cl:.0f}")
            r_uwt.set(f"{uwt:.3f}")
            r_tot.set(f"{tot:.2f}")

            # Validation
            spacing = float(form_vars["spacing"].get() or 0)
            cover = float(form_vars["cover"].get() or 25)
            member = form_vars["member"].get()
            errors = validate_bar_entry(dia, spacing, cover, member)
            if errors:
                err_v.set(" │ ".join([f"{'⚠' if s=='warning' else '❌'} {m}" for s,m in errors]))
            else:
                err_v.set("")
        except:
            pass

    for key in ["A","B","C","dia","nos","spacing","cover","shape"]:
        form_vars[key].trace_add("write", auto_calc)
    auto_calc()

    # ── Buttons ───────────────────────────────────────────────
    bf = tk.Frame(frame, bg="#1A2A3A", pady=8); bf.pack(fill="x")

    def sbtn(text, cmd, color=ACC, w=18):
        return tk.Button(bf, text=text, command=cmd, bg=color, fg="#0F1923",
                         font=("Segoe UI",10,"bold"), width=w, relief="flat", pady=5,
                         cursor="hand2", bd=0)

    def add_row():
        try:
            pid = ensure_project()
            idx = shape_names.index(form_vars["shape"].get()) if form_vars["shape"].get() in shape_names else 0
            code = list(SHAPES.keys())[idx]
            dia = int(form_vars["dia"].get())
            A = float(form_vars["A"].get() or 0)
            B = float(form_vars["B"].get() or 0)
            C = float(form_vars["C"].get() or 0)
            nos = int(form_vars["nos"].get() or 1)
            cl = cutting_length(code, dia, A, B, C)
            uwt = unit_weight(dia)
            tot = round(cl/1000 * nos * uwt, 2)

            add_bbs_entry(pid, form_vars["member"].get(), form_vars["mark"].get().strip(),
                         code, dia, form_vars["spacing"].get(), A, B, C,
                         float(form_vars["cover"].get() or 25), nos, cl, uwt, tot,
                         form_vars["remarks"].get())
            refresh_table()
            status_v.set(f"✅ Added: {form_vars['mark'].get()} │ φ{dia} │ {tot} kg")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def export_excel():
        try:
            pid = ensure_project()
            entries = get_bbs_entries(pid)
            if not entries:
                messagebox.showinfo("Empty", "No entries to export"); return
            from excel_engine import export_bbs_excel, HAS_OPENPYXL
            if not HAS_OPENPYXL:
                messagebox.showerror("Missing", "pip install openpyxl"); return
            dl = os.path.join(os.path.expanduser("~"), "Downloads")
            path = os.path.join(dl, f"BBS_{v_proj.get().replace(' ','_')}_{date.today()}.xlsx")
            info = {"name": v_proj.get(), "chainage": v_chain.get(), "prepared_by": v_prep.get()}
            export_bbs_excel(entries, info, path)
            status_v.set(f"✅ Excel saved: {os.path.basename(path)}")
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    def export_pdf():
        try:
            pid = ensure_project()
            entries = get_bbs_entries(pid)
            if not entries:
                messagebox.showinfo("Empty", "No entries to export"); return
            from pdf_engine import export_bbs_pdf, HAS_REPORTLAB
            if not HAS_REPORTLAB:
                messagebox.showerror("Missing", "pip install reportlab"); return
            dl = os.path.join(os.path.expanduser("~"), "Downloads")
            path = os.path.join(dl, f"BBS_{v_proj.get().replace(' ','_')}_{date.today()}.pdf")
            info = {"name": v_proj.get(), "chainage": v_chain.get(), "prepared_by": v_prep.get()}
            export_bbs_pdf(entries, info, path)
            status_v.set(f"✅ PDF saved: {os.path.basename(path)}")
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    def delete_selected():
        sel = tree.selection()
        if not sel: return
        if messagebox.askyesno("Delete", f"Delete {len(sel)} row(s)?"):
            for item in sel:
                eid = tree.item(item)["values"][0]
                try: delete_bbs_entry(int(eid))
                except: pass
            refresh_table()

    def clear_form():
        for k in ["A","B","C","nos","spacing","cover","remarks"]:
            form_vars[k].set("0" if k in ("B","C","cover") else "")
        form_vars["mark"].set(""); r_cut.set("—"); r_uwt.set("—"); r_tot.set("—")

    sbtn("➕ ADD ROW", add_row, SUC, 14).pack(side="left", padx=6)
    sbtn("📊 EXCEL", export_excel, ACC, 10).pack(side="left", padx=4)
    sbtn("📄 PDF", export_pdf, "#AB47BC", 8).pack(side="left", padx=4)
    sbtn("🗑 DELETE", delete_selected, ERR, 10).pack(side="left", padx=4)
    sbtn("🔄 CLEAR", clear_form, MUT, 8).pack(side="left", padx=4)

    status_v = tk.StringVar(value="Ready — add bars to BBS")
    tk.Label(frame, textvariable=status_v, font=("Segoe UI",9,"bold"),
             bg=BG, fg=SUC, anchor="w", pady=4).pack(fill="x", padx=12)

    # ── Table ─────────────────────────────────────────────────
    tf = tk.Frame(frame, bg=BG); tf.pack(fill="both", expand=True)
    cols = ("ID","Member","Mark","Shape","φ(mm)","Spacing","A","B","C",
            "Cover","Nos","Cut(mm)","UWt","TotWt(kg)","Remarks")
    tree = ttk.Treeview(tf, columns=cols, show="headings", height=12)
    widths = [40,120,60,50,50,60,70,60,50,50,50,80,60,85,120]
    for c, w in zip(cols, widths):
        tree.heading(c, text=c)
        tree.column(c, width=w, anchor="center")
    tsb = ttk.Scrollbar(tf, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=tsb.set)
    tsb.pack(side="right", fill="y"); tree.pack(fill="both", expand=True)
    tree.tag_configure("even", background="#1A2A3A")
    tree.tag_configure("odd", background="#1E3247")

    # Summary bar
    summary_v = tk.StringVar(value="Total: 0 bars │ 0.00 kg │ 0.000 tonnes")
    tk.Label(frame, textvariable=summary_v, font=("Segoe UI",10,"bold"),
             bg="#0D2137", fg=GLD, pady=4).pack(fill="x")

    def refresh_table():
        for item in tree.get_children(): tree.delete(item)
        pid = state.get("project_id")
        if not pid: return
        entries = get_bbs_entries(pid)
        grand = 0.0
        for i, e in enumerate(entries):
            tw = float(e.get("total_weight", 0)); grand += tw
            tree.insert("", "end", values=(
                e["id"], e["member_type"], e["bar_mark"], e["shape_code"],
                e["diameter"], e["spacing"], round(e["dim_A"]),
                round(e["dim_B"]) if e["dim_B"] else "", round(e["dim_C"]) if e["dim_C"] else "",
                round(e["cover"]), e["num_bars"], round(e["cutting_len"]),
                e["unit_weight"], f"{tw:.2f}", e.get("remarks","")
            ), tags=("even" if i%2==0 else "odd",))
        summary_v.set(f"Total: {len(entries)} bars │ {grand:.2f} kg │ {grand/1000:.3f} tonnes")

    return frame
