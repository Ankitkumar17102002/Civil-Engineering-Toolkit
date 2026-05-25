# tabs/tab_reference.py — SP 34 Reference Tables Tab
import tkinter as tk
from tkinter import ttk
import math
from config import (BAR_DIAS, BAR_AREAS, BOND_STRESS_PLAIN, COVER_REQUIREMENTS,
                    MIX_DATA, unit_weight)
from engineering import tau_bd, calc_ld, calc_lap

BG="#0F1923"; CARD="#1E3247"; ACC="#4FC3F7"; FG="#E8EDF2"; MUT="#8B9DB5"

def create_tab(notebook):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="  📖 Reference  ")

    top = tk.Frame(frame, bg="#0D47A1", pady=8); top.pack(fill="x")
    tk.Label(top, text="  QUICK REFERENCE TABLES — IS SP 34:1987",
             font=("Segoe UI",14,"bold"), bg="#0D47A1", fg="white").pack(side="left")

    nb2 = ttk.Notebook(frame); nb2.pack(fill="both", expand=True, padx=6, pady=6)

    style = ttk.Style()
    style.configure("Ref.Treeview", font=("Segoe UI",9), rowheight=22)
    style.configure("Ref.Treeview.Heading", font=("Segoe UI",9,"bold"))

    def make_table(parent, tab_name, headers, rows, col_widths=None):
        t = ttk.Frame(parent); parent.add(t, text=tab_name)
        tv = ttk.Treeview(t, columns=headers, show="headings", height=22, style="Ref.Treeview")
        for i, h in enumerate(headers):
            w = col_widths[i] if col_widths else 80
            tv.heading(h, text=h); tv.column(h, width=w, anchor="center")
        for i, row in enumerate(rows):
            tv.insert("","end", values=row, tags=("even" if i%2==0 else "odd",))
        tv.tag_configure("even", background="#1A2A3A", foreground="#E8EDF2")
        tv.tag_configure("odd", background="#1E3247", foreground="#E8EDF2")
        sb = ttk.Scrollbar(t, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); tv.pack(fill="both", expand=True)

    dias = [8,10,12,16,20,25,28,32,36]
    fck_list = [15,20,25,30,35,40]

    # Bar Properties
    make_table(nb2, "Bar Properties",
        ["φ(mm)","Area(mm²)","Perim(mm)","Wt/m(kg)","6m(kg)","12m(kg)","Hook 16φ"],
        [(d, round(math.pi*d**2/4,1), round(math.pi*d,1), unit_weight(d),
          round(unit_weight(d)*6,2), round(unit_weight(d)*12,2), 16*d) for d in BAR_DIAS],
        [55,80,80,75,70,70,80])

    # Ld Fe415
    make_table(nb2, "Ld Fe415 Def.Ten.",
        ["φ(mm)"]+[f"M{f}" for f in fck_list],
        [[d]+[int(round(calc_ld(d,415,f))) for f in fck_list] for d in dias],
        [55]+[65]*6)

    # Ld Fe500
    make_table(nb2, "Ld Fe500 Def.Ten.",
        ["φ(mm)"]+[f"M{f}" for f in fck_list],
        [[d]+[int(round(calc_ld(d,500,f))) for f in fck_list] for d in dias],
        [55]+[65]*6)

    # Lap Fe415
    make_table(nb2, "Lap Fe415",
        ["φ(mm)"]+[f"M{f}" for f in fck_list],
        [[d]+[int(round(calc_lap(d,415,f))) for f in fck_list] for d in dias],
        [55]+[65]*6)

    # Cover
    make_table(nb2, "Cover Req.",
        ["Member","Min Cover(mm)","φ8","φ12","φ16","φ20","φ25","φ32"],
        [(m, b)+tuple(max(b,d) for d in [8,12,16,20,25,32])
         for m, b in COVER_REQUIREMENTS.items()],
        [160,80]+[50]*6)

    # Concrete Mix
    make_table(nb2, "Concrete Mix",
        ["Grade","Mix Ratio","Cement(bags/m³)","Sand(m³)","Agg(m³)","Water(L)","w/c"],
        [(f"M{fck}", d["ratio"], d["cement_bags"], d["sand_m3"],
          d["agg_m3"], d["water_L"], d["wc"]) for fck, d in MIX_DATA.items()],
        [60,90,110,70,70,70,60])

    # Bond Stress
    make_table(nb2, "Bond Stress τbd",
        ["Type","M15","M20","M25","M30","M35","M40"],
        [("Plain Ten",1.0,1.2,1.4,1.5,1.7,1.9),
         ("Deformed Ten ×1.6",1.6,1.92,2.24,2.4,2.72,3.04),
         ("Plain Comp ×1.25",1.25,1.5,1.75,1.875,2.125,2.375),
         ("Deformed Comp",2.0,2.4,2.8,3.0,3.4,3.8)],
        [160]+[65]*6)

    # Anchorage
    make_table(nb2, "Anchorage & Hook",
        ["φ(mm)","U-Hook 16φ","45° 4φ","90° 8φ","135° 12φ","Min Bend R","Wt/m(kg)"],
        [(d, 16*d, 4*d, 8*d, 12*d, 4*d if d<=20 else 5*d, unit_weight(d))
         for d in BAR_DIAS],
        [55,80,65,65,75,85,75])

    # Bundled Bars
    make_table(nb2, "Bundled Bars",
        ["φ(mm)","2-Bar Eq","3-Bar Eq","Ld ×2bar","Ld ×3bar","Ld ×4bar"],
        [(d, f"{round(math.sqrt(4*BAR_AREAS.get(d,0)*2/math.pi),1)}",
             f"{round(math.sqrt(4*BAR_AREAS.get(d,0)*3/math.pi),1)}",
             "×1.10","×1.20","×1.33") for d in dias],
        [55]+[80]*5)

    return frame
