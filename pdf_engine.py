# pdf_engine.py — ReportLab PDF BBS & Estimation Export
import os
from datetime import date

try:
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.units import mm, cm
    from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle, Paragraph,
                                     Spacer, PageBreak, Image)
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False

from config import APP_NAME, COMPANY, unit_weight

def export_bbs_pdf(entries, project_info, filepath):
    if not HAS_REPORTLAB: raise ImportError("pip install reportlab")
    doc = SimpleDocTemplate(filepath, pagesize=landscape(A4),
                            leftMargin=1*cm, rightMargin=1*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('BBSTitle', parent=styles['Title'],
        fontSize=16, textColor=colors.HexColor("#0D47A1"),
        spaceAfter=6, alignment=TA_CENTER)
    sub_style = ParagraphStyle('BBSSub', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor("#37474F"),
        spaceAfter=12, alignment=TA_CENTER)
    elements = []
    elements.append(Paragraph(
        f"BAR BENDING SCHEDULE — {project_info.get('name','Project')}", title_style))
    elements.append(Paragraph(
        f"Chainage: {project_info.get('chainage','')} │ "
        f"Prepared: {project_info.get('prepared_by',COMPANY)} │ "
        f"Date: {date.today()} │ IS SP 34:1987", sub_style))

    members = {}
    for e in entries:
        members.setdefault(e.get("member_type","General"), []).append(e)

    grand = 0.0
    for mt, bars in members.items():
        elements.append(Paragraph(f"<b>{mt.upper()}</b>",
            ParagraphStyle('SecHdr', fontSize=11, textColor=colors.HexColor("#1A237E"),
                           spaceAfter=4, spaceBefore=8)))
        hdrs = ["S.No","Bar Mark","Shape","φ(mm)","Spacing","A(mm)","B(mm)",
                "Nos","Cut(mm)","Cut(m)","UWt(kg/m)","TotWt(kg)","Remarks"]
        data = [hdrs]
        sec_total = 0.0
        for i, bar in enumerate(bars, 1):
            dia = int(bar.get("diameter",12))
            cut_mm = float(bar.get("cutting_len",0))
            cut_m = round(cut_mm/1000,3); uwt = unit_weight(dia)
            nos = int(bar.get("num_bars",1)); tot = round(cut_m*nos*uwt,2)
            sec_total += tot
            data.append([i, bar.get("bar_mark",""), bar.get("shape_code","01"),
                        dia, bar.get("spacing","."), round(float(bar.get("dim_A",0))),
                        round(float(bar.get("dim_B",0))) if float(bar.get("dim_B",0))>0 else "",
                        nos, round(cut_mm), cut_m, uwt, tot,
                        bar.get("remarks","")])
        data.append(["","","","","","","",f"TOTAL {mt}","","","",f"{sec_total:.2f} kg",""])
        grand += sec_total

        col_w = [25,45,35,30,35,40,35,30,45,40,45,50,60]
        tbl = Table(data, colWidths=[w*0.85 for w in col_w])
        style_cmds = [
            ('BACKGROUND',(0,0),(-1,0),colors.HexColor("#0D47A1")),
            ('TEXTCOLOR',(0,0),(-1,0),colors.white),
            ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(-1,0),7),
            ('FONTSIZE',(0,1),(-1,-1),7),
            ('ALIGN',(0,0),(-1,-1),'CENTER'),
            ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
            ('GRID',(0,0),(-1,-1),0.5,colors.HexColor("#B0BEC5")),
            ('ROWBACKGROUNDS',(0,1),(-1,-2),[colors.white,colors.HexColor("#F5F7FA")]),
            ('BACKGROUND',(0,-1),(-1,-1),colors.HexColor("#E8F5E9")),
            ('FONTNAME',(0,-1),(-1,-1),'Helvetica-Bold'),
            ('TOPPADDING',(0,0),(-1,-1),3),
            ('BOTTOMPADDING',(0,0),(-1,-1),3),
        ]
        tbl.setStyle(TableStyle(style_cmds))
        elements.append(tbl)
        elements.append(Spacer(1, 8))

    # Grand total
    gt_data = [["GRAND TOTAL STEEL WEIGHT", f"{grand:.2f} kg", f"{grand/1000:.3f} tonnes"]]
    gt_tbl = Table(gt_data, colWidths=[300, 120, 120])
    gt_tbl.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(0,0),colors.HexColor("#0D47A1")),
        ('TEXTCOLOR',(0,0),(0,0),colors.white),
        ('FONTNAME',(0,0),(-1,-1),'Helvetica-Bold'),
        ('FONTSIZE',(0,0),(-1,-1),11),
        ('BACKGROUND',(1,0),(1,0),colors.HexColor("#FF6F00")),
        ('TEXTCOLOR',(1,0),(1,0),colors.white),
        ('BACKGROUND',(2,0),(2,0),colors.HexColor("#FFD54F")),
        ('TEXTCOLOR',(2,0),(2,0),colors.HexColor("#4E342E")),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('TOPPADDING',(0,0),(-1,-1),8),
        ('BOTTOMPADDING',(0,0),(-1,-1),8),
    ]))
    elements.append(Spacer(1, 12))
    elements.append(gt_tbl)
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(
        f"Generated by {APP_NAME} — {COMPANY} — {date.today()}",
        ParagraphStyle('Footer', fontSize=7, textColor=colors.HexColor("#90A4AE"),
                       alignment=TA_CENTER)))

    doc.build(elements)
    return filepath, grand

def export_estimation_pdf(data, filepath):
    if not HAS_REPORTLAB: raise ImportError("pip install reportlab")
    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    elements = []
    elements.append(Paragraph(
        f"MATERIAL ESTIMATION — {data.get('member_type','')}",
        ParagraphStyle('Title2', fontSize=16, textColor=colors.HexColor("#0D47A1"),
                       spaceAfter=6, alignment=TA_CENTER, fontName='Helvetica-Bold')))
    elements.append(Paragraph(
        f"Date: {date.today()} │ {COMPANY}",
        ParagraphStyle('Sub2', fontSize=9, textColor=colors.HexColor("#546E7A"),
                       spaceAfter=16, alignment=TA_CENTER)))
    tbl_data = [["Parameter", "Value", "Unit"]]
    for param,val,unit,note,style in data.get("rows",[]):
        if style == "header":
            tbl_data.append([param, "", ""])
        else:
            tbl_data.append([param, str(val), unit])
    tbl = Table(tbl_data, colWidths=[220, 120, 60])
    cmds = [
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor("#0D47A1")),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
        ('FONTSIZE',(0,0),(-1,-1),9),
        ('ALIGN',(0,0),(0,-1),'LEFT'),
        ('ALIGN',(1,0),(-1,-1),'CENTER'),
        ('GRID',(0,0),(-1,-1),0.5,colors.HexColor("#B0BEC5")),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor("#F5F7FA")]),
        ('TOPPADDING',(0,0),(-1,-1),4),
        ('BOTTOMPADDING',(0,0),(-1,-1),4),
    ]
    for i,(_,_,_,_,s) in enumerate(data.get("rows",[]),1):
        if s == "header":
            cmds.append(('BACKGROUND',(0,i),(-1,i),colors.HexColor("#1A237E")))
            cmds.append(('TEXTCOLOR',(0,i),(-1,i),colors.white))
            cmds.append(('FONTNAME',(0,i),(-1,i),'Helvetica-Bold'))
        elif s == "total":
            cmds.append(('BACKGROUND',(0,i),(-1,i),colors.HexColor("#FF6F00")))
            cmds.append(('TEXTCOLOR',(0,i),(-1,i),colors.white))
            cmds.append(('FONTNAME',(0,i),(-1,i),'Helvetica-Bold'))
    tbl.setStyle(TableStyle(cmds))
    elements.append(tbl)
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(
        f"Generated by {APP_NAME} — {COMPANY}",
        ParagraphStyle('Ftr', fontSize=7, textColor=colors.HexColor("#90A4AE"),
                       alignment=TA_CENTER)))
    doc.build(elements); return filepath
