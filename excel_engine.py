# excel_engine.py — OpenPyXL Excel BBS & Estimation Export
import os, math
from datetime import date

try:
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

from config import BAR_DIAS, APP_NAME, COMPANY, unit_weight

def _fill(c): return PatternFill("solid", fgColor=c)
def _bdr(c="B0BEC5"):
    s = Side(style="thin", color=c)
    return Border(left=s, right=s, top=s, bottom=s)

def _cell(ws, r, c, val, bg="FFFFFF", fg="000000", bold=False,
          size=10, halign="center", wrap=False, nf=None, span=None):
    cell = ws.cell(row=r, column=c, value=val)
    cell.fill = _fill(bg)
    cell.font = Font(name="Calibri", size=size, bold=bold, color=fg)
    cell.alignment = Alignment(horizontal=halign, vertical="center", wrap_text=wrap)
    cell.border = _bdr()
    if nf: cell.number_format = nf
    if span and span > 1:
        ws.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c+span-1)
    return cell

BBS_HDRS = [
    ("S.No",5),("Bar\nMark",8),("Shape\nCode",7),("φ(mm)",6),
    ("Spacing\n(mm)",8),("A(mm)",9),("B(mm)",9),("C(mm)",7),
    ("Cover(mm)",7),("No.of\nBars",7),("Cut\nLen(mm)",11),
    ("Cut\nLen(m)",10),("UnitWt\n(kg/m)",9),("TotalWt\n(kg)",10),("Remarks",16),
]

def export_bbs_excel(entries, project_info, filepath, member_filter=None):
    if not HAS_OPENPYXL: raise ImportError("pip install openpyxl")
    wb = Workbook(); ws = wb.active; ws.title = "BBS"
    ws.sheet_view.showGridLines = False; NC = len(BBS_HDRS)
    _cell(ws,1,1,f"BAR BENDING SCHEDULE — {project_info.get('name','')}",
          "0D47A1","FFFFFF",True,14,"center",True,span=NC)
    ws.row_dimensions[1].height = 32
    info = (f"Project: {project_info.get('name','')}  │  "
            f"Chainage: {project_info.get('chainage','')}  │  "
            f"Prepared: {project_info.get('prepared_by',COMPANY)}  │  Date: {date.today()}")
    _cell(ws,2,1,info,"1565C0","FFFFFF",False,9,"left",True,span=NC)
    ws.row_dimensions[2].height = 18
    _cell(ws,3,1,"As per IS SP 34:1987","1976D2","E3F2FD",False,8,"center",span=NC)
    for j,(_, w) in enumerate(BBS_HDRS,1):
        ws.column_dimensions[get_column_letter(j)].width = w
    if member_filter:
        entries = [e for e in entries if e.get("member_type") == member_filter]
    members = {}
    for e in entries:
        members.setdefault(e.get("member_type","General"), []).append(e)
    cr = 4; grand = 0.0
    for mt, bars in members.items():
        _cell(ws,cr,1,f"▸  {mt.upper()}","1A237E","FFFFFF",True,11,"left",span=NC)
        ws.row_dimensions[cr].height = 24; cr += 1
        for j,(h,_) in enumerate(BBS_HDRS,1):
            _cell(ws,cr,j,h,"0D47A1","FFFFFF",True,9,"center",True)
        ws.row_dimensions[cr].height = 30; cr += 1; ds = cr; st = 0.0
        for idx, bar in enumerate(bars, 1):
            bg = "FFFFFF" if idx%2==0 else "F5F7FA"
            dia = int(bar.get("diameter",12))
            cut_mm = float(bar.get("cutting_len",0))
            cut_m = round(cut_mm/1000,3); uwt = unit_weight(dia)
            nos = int(bar.get("num_bars",1)); tot = round(cut_m*nos*uwt,2); st += tot
            vals = [idx,bar.get("bar_mark",""),bar.get("shape_code","01"),dia,
                    bar.get("spacing","."),round(float(bar.get("dim_A",0))),
                    round(float(bar.get("dim_B",0))) if float(bar.get("dim_B",0))>0 else "",
                    round(float(bar.get("dim_C",0))) if float(bar.get("dim_C",0))>0 else "",
                    round(float(bar.get("cover",25))),nos,round(cut_mm),cut_m,uwt,tot,
                    bar.get("remarks","")]
            fmts = {12:"#,##0.000",13:"#,##0.000",14:"#,##0.00"}
            for j,v in enumerate(vals,1):
                if j in {11,12,13,14}: bc,fc = "E8F5E9","1B5E20"
                elif j <= 10: bc,fc = ("FFF9C4" if idx%2==0 else "FFF8E1"),"0D47A1"
                else: bc,fc = bg,"000000"
                _cell(ws,cr,j,v,bc,fc,j<=2,9,"center",j==15,fmts.get(j))
            ws.row_dimensions[cr].height = 18; cr += 1
        _cell(ws,cr,1,f"TOTAL — {mt}","0D47A1","FFFFFF",True,10,"center",span=NC-1)
        tc = ws.cell(row=cr,column=NC)
        tc.value = f"=SUM({get_column_letter(NC)}{ds}:{get_column_letter(NC)}{cr-1})"
        tc.fill=_fill("FFD54F"); tc.font=Font(name="Calibri",size=12,bold=True,color="4E342E")
        tc.border=_bdr(); tc.number_format="#,##0.00"; tc.alignment=Alignment(horizontal="center",vertical="center")
        ws.row_dimensions[cr].height = 22; grand += st; cr += 2
    _cell(ws,cr,1,"GRAND TOTAL STEEL","0D47A1","FFFFFF",True,13,"center",span=NC-1)
    gt = ws.cell(row=cr,column=NC); gt.value=round(grand,2)
    gt.fill=_fill("FF6F00"); gt.font=Font(name="Calibri",size=14,bold=True,color="FFFFFF")
    gt.border=_bdr("FF6F00"); gt.number_format="#,##0.00"
    gt.alignment=Alignment(horizontal="center",vertical="center")
    ws.row_dimensions[cr].height = 28; cr += 1
    _cell(ws,cr,1,"TOTAL IN TONNES","1565C0","FFFFFF",True,11,"center",span=NC-1)
    tn = ws.cell(row=cr,column=NC); tn.value=round(grand/1000,3)
    tn.fill=_fill("FFD54F"); tn.font=Font(name="Calibri",size=12,bold=True,color="4E342E")
    tn.border=_bdr(); tn.number_format="#,##0.000"
    tn.alignment=Alignment(horizontal="center",vertical="center")
    cr += 2
    _cell(ws,cr,1,f"Generated by {APP_NAME} — {COMPANY} — {date.today()}",
          "ECEFF1","78909C",False,8,"center",span=NC)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    wb.save(filepath); return filepath, grand

def export_estimation_excel(data, filepath):
    if not HAS_OPENPYXL: raise ImportError("pip install openpyxl")
    wb = Workbook(); ws = wb.active; ws.title = "Estimation"
    ws.sheet_view.showGridLines = False
    _cell(ws,1,1,f"MATERIAL ESTIMATION — {data.get('member_type','')}",
          "0D47A1","FFFFFF",True,14,"center",True,span=4)
    ws.row_dimensions[1].height = 32
    _cell(ws,2,1,f"Date: {date.today()}  │  {COMPANY}","1565C0","FFFFFF",False,9,"center",span=4)
    for j,(h,w) in enumerate([("PARAMETER",28),("VALUE",16),("UNIT",8),("NOTES",20)],1):
        _cell(ws,3,j,h,"0D47A1","FFFFFF",True,10,"center")
        ws.column_dimensions[get_column_letter(j)].width = w
    rows = data.get("rows",[]); r = 4
    for param,val,unit,note,style in rows:
        if style == "header":
            _cell(ws,r,1,param,"1A237E","FFFFFF",True,10,"left",span=4)
        elif style == "quantity":
            _cell(ws,r,1,param,"E8F5E9","1B5E20",False,10,"left")
            _cell(ws,r,2,val,"E8F5E9","1B5E20",True,10,"center",nf="#,##0.000")
            _cell(ws,r,3,unit,"E8F5E9","1B5E20",False,9,"center")
            _cell(ws,r,4,note,"E8F5E9","546E7A",False,9,"left")
        elif style == "cost":
            _cell(ws,r,1,param,"FFF3E0","E65100",False,10,"left")
            _cell(ws,r,2,val,"FFF3E0","E65100",True,10,"center",nf="₹ #,##0.00")
            _cell(ws,r,3,unit,"FFF3E0","E65100",False,9,"center")
            _cell(ws,r,4,note,"FFF3E0","BF360C",False,9,"left")
        elif style == "total":
            _cell(ws,r,1,param,"0D47A1","FFFFFF",True,12,"center",span=2)
            _cell(ws,r,3,val,"FF6F00","FFFFFF",True,14,"center",nf="₹ #,##0")
            _cell(ws,r,4,unit,"FF6F00","FFFFFF",True,10,"center")
            ws.row_dimensions[r].height = 28
        else:
            bg = "FFFFFF" if r%2==0 else "F5F7FA"
            _cell(ws,r,1,param,bg,"37474F",False,10,"left")
            _cell(ws,r,2,val,bg,"37474F",False,10,"center")
            _cell(ws,r,3,unit,bg,"78909C",False,9,"center")
            _cell(ws,r,4,note,bg,"90A4AE",False,9,"left")
        r += 1
    r += 1
    _cell(ws,r,1,f"Generated by {APP_NAME} — {COMPANY}","ECEFF1","78909C",False,8,"center",span=4)
    wb.save(filepath); return filepath

def export_boq_excel(bbs_entries, project_info, filepath):
    if not HAS_OPENPYXL: raise ImportError("pip install openpyxl")
    wb = Workbook(); ws = wb.active; ws.title = "BOQ Summary"
    ws.sheet_view.showGridLines = False; NC = 7
    _cell(ws,1,1,f"BILL OF QUANTITIES — {project_info.get('name','')}",
          "0D47A1","FFFFFF",True,14,"center",True,span=NC)
    ws.row_dimensions[1].height = 32
    _cell(ws,2,1,f"Chainage: {project_info.get('chainage','')}  │  Date: {date.today()}",
          "1565C0","FFFFFF",False,9,"center",span=NC)
    hdrs = [("S.No",6),("Description",30),("Unit",8),("Quantity",12),
            ("Rate(₹)",12),("Amount(₹)",14),("Remarks",16)]
    for j,(h,w) in enumerate(hdrs,1):
        _cell(ws,3,j,h,"0D47A1","FFFFFF",True,10,"center",True)
        ws.column_dimensions[get_column_letter(j)].width = w
    r = 4; _cell(ws,r,1,"A. REINFORCEMENT STEEL","1A237E","FFFFFF",True,11,"left",span=NC); r+=1
    dia_totals = {}
    for e in bbs_entries:
        d = int(e.get("diameter",12)); w = float(e.get("total_weight",0))
        dia_totals[d] = dia_totals.get(d,0) + w
    sno = 1; stot = 0
    for d in sorted(dia_totals.keys()):
        qty = round(dia_totals[d],2); rate = 75; amt = round(qty*rate,2); stot += amt
        bg = "FFFFFF" if sno%2==0 else "F5F7FA"
        _cell(ws,r,1,sno,bg,"37474F"); _cell(ws,r,2,f"TMT Fe500 — φ{d}mm",bg,"37474F",False,10,"left")
        _cell(ws,r,3,"kg",bg,"37474F"); _cell(ws,r,4,qty,bg,"0D47A1",True,10,nf="#,##0.00")
        _cell(ws,r,5,rate,bg,"37474F",nf="#,##0.00"); _cell(ws,r,6,amt,bg,"1B5E20",True,10,nf="₹ #,##0.00")
        _cell(ws,r,7,f"d²/162={unit_weight(d)} kg/m",bg,"78909C",False,9,"left")
        r += 1; sno += 1
    _cell(ws,r,1,"STEEL SUB-TOTAL","E8F5E9","1B5E20",True,11,"center",span=5)
    _cell(ws,r,6,stot,"FFD54F","4E342E",True,12,nf="₹ #,##0.00"); r += 2
    _cell(ws,r,1,"GRAND TOTAL","0D47A1","FFFFFF",True,13,"center",span=5)
    _cell(ws,r,6,stot,"FF6F00","FFFFFF",True,14,nf="₹ #,##0.00")
    ws.row_dimensions[r].height = 28
    wb.save(filepath); return filepath

def import_bbs_from_excel(filepath):
    if not HAS_OPENPYXL: raise ImportError("pip install openpyxl")
    wb = load_workbook(filepath, data_only=True); entries = []
    for ws in wb.worksheets:
        hr = None; cm = {}
        for r in range(1, min(ws.max_row+1, 15)):
            for c in range(1, min(ws.max_column+1, 20)):
                v = str(ws.cell(r,c).value or "").lower().strip()
                if any(k in v for k in ["mark","desig"]): cm["mark"]=c; hr=r
                elif any(k in v for k in ["dia","diameter"]): cm["dia"]=c
                elif any(k in v for k in ["nos","number"]): cm["nos"]=c
                elif "spacing" in v: cm["spacing"]=c
                elif any(k in v for k in ["cutting","cut len"]): cm["cutting"]=c
                elif any(k in v for k in ["total wt","weight"]): cm["weight"]=c
            if hr: break
        if not hr or "mark" not in cm: continue
        for r in range(hr+1, ws.max_row+1):
            mv = ws.cell(r,cm.get("mark",1)).value
            if not mv or str(mv).strip()=="" or any(k in str(mv).upper() for k in ["TOTAL","GRAND"]): continue
            try:
                entries.append({"bar_mark":str(mv).strip(),
                    "diameter":int(float(ws.cell(r,cm.get("dia",2)).value or 12)),
                    "num_bars":int(float(ws.cell(r,cm.get("nos",3)).value or 1)),
                    "spacing":str(ws.cell(r,cm.get("spacing",4)).value or "."),
                    "cutting_len":float(ws.cell(r,cm.get("cutting",5)).value or 0),
                    "total_weight":float(ws.cell(r,cm.get("weight",6)).value or 0),
                    "member_type":ws.title, "shape_code":"01"})
            except: continue
    wb.close(); return entries
