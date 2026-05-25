# shape_drawing.py — Matplotlib Reinforcement Shape Diagrams
import math

# Matplotlib is optional — only needed for draw_shape() file export.
# draw_shape_to_tk() uses pure Tkinter Canvas and needs no external libs.
HAS_MPL = False
plt = None
patches = None
np = None

try:
    import numpy as _np
    np = _np
except ImportError:
    pass

try:
    import matplotlib as _mpl
    # Use Agg only if no display backend is set yet
    import matplotlib.pyplot as _plt
    import matplotlib.patches as _patches
    plt = _plt
    patches = _patches
    HAS_MPL = True
except ImportError:
    pass

from config import SHAPES

BAR_COLOR = "#0D47A1"
DIM_COLOR = "#C62828"
FILL_COLOR = "#E3F2FD"
BG_COLOR = "#FAFAFA"

def draw_shape(shape_code, dia=16, A=1000, B=400, C=200, save_path=None, figsize=(6,3)):
    """Draw reinforcement bar shape and return fig or save to file."""
    if not HAS_MPL:
        return None
    code = str(shape_code).strip().zfill(2)
    fig, ax = plt.subplots(1, 1, figsize=figsize, facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.set_aspect('equal')
    ax.axis('off')
    lw = max(2.5, dia / 6)
    shape_info = SHAPES.get(code, SHAPES["01"])
    title = f"Shape {code} — {shape_info['name']}"
    formula = f"Cut Length = {shape_info['formula']}"

    def bar(x1,y1,x2,y2):
        ax.plot([x1,x2],[y1,y2], color=BAR_COLOR, linewidth=lw, solid_capstyle='round', zorder=3)

    def dim(x1,y1,x2,y2,label,offset=0.08,horiz=True):
        ax.annotate('', xy=(x2,y2), xytext=(x1,y1),
            arrowprops=dict(arrowstyle='<->', color=DIM_COLOR, lw=1.2))
        if horiz:
            ax.text((x1+x2)/2, y1-offset, label, ha='center', va='top',
                    fontsize=9, fontweight='bold', color=DIM_COLOR)
        else:
            ax.text(x1+offset, (y1+y2)/2, label, ha='left', va='center',
                    fontsize=9, fontweight='bold', color=DIM_COLOR, rotation=90)

    def hook(x, y, dx, dy, r=0.06):
        theta = np.linspace(0, np.pi, 20)
        if dx > 0:
            cx, cy = x+r, y
            hx = cx + r*np.cos(theta+np.pi)
            hy = cy + r*np.sin(theta)
        elif dx < 0:
            cx, cy = x-r, y
            hx = cx + r*np.cos(-theta)
            hy = cy + r*np.sin(-theta)
        elif dy > 0:
            cx, cy = x, y+r
            hx = cx + r*np.cos(theta+np.pi/2)
            hy = cy + r*np.sin(theta+np.pi/2)
        else:
            cx, cy = x, y-r
            hx = cx + r*np.cos(theta-np.pi/2)
            hy = cy + r*np.sin(theta-np.pi/2)
        ax.plot(hx, hy, color=BAR_COLOR, linewidth=lw, solid_capstyle='round', zorder=3)

    def note(x, y, txt, size=7):
        ax.text(x, y, txt, fontsize=size, color='#546E7A', ha='left', va='top',
                style='italic')

    # Normalize dimensions for display
    mx = max(A, B, C, 1)
    a, b, c = A/mx, B/mx, C/mx

    if code == "01":
        bar(0.1, 0.5, 0.1+a*0.8, 0.5)
        dim(0.1, 0.35, 0.1+a*0.8, 0.35, f"A={A}")
        note(0.1, 0.2, f"L = A = {A} mm")

    elif code == "02":
        end = 0.1+a*0.7
        bar(0.1, 0.5, end, 0.5)
        hook(end, 0.5, 1, 0, 0.06)
        dim(0.1, 0.35, end, 0.35, f"A={A}")
        note(0.1, 0.2, f"L = A + 9φ = {A} + {9*dia} = {A+9*dia} mm")

    elif code == "03":
        start, end = 0.18, 0.18+a*0.64
        bar(start, 0.5, end, 0.5)
        hook(start, 0.5, -1, 0, 0.05)
        hook(end, 0.5, 1, 0, 0.05)
        dim(start, 0.35, end, 0.35, f"A={A}")
        note(0.1, 0.2, f"L = A + 2×9φ = {A+2*9*dia} mm")

    elif code == "04":
        x1 = 0.1; bx = 0.1+a*0.6; yt = 0.7; yb = 0.7-b*0.5
        bar(x1, yt, bx, yt)
        bar(bx, yt, bx, yb)
        dim(x1, yt+0.08, bx, yt+0.08, f"A={A}")
        dim(bx+0.08, yt, bx+0.08, yb, f"B={B}", 0.08, False)
        note(0.1, 0.12, f"L = A+B−0.57d = {round(A+B-0.57*dia)} mm")

    elif code == "05":
        x1 = 0.15; bx = 0.15+a*0.55; yt = 0.7; yb = 0.7-b*0.5
        bar(x1, yt, bx, yt)
        bar(bx, yt, bx, yb)
        hook(x1, yt, -1, 0, 0.04)
        dim(x1, yt+0.08, bx, yt+0.08, f"A={A}")
        dim(bx+0.08, yt, bx+0.08, yb, f"B={B}", 0.08, False)
        note(0.1, 0.1, f"L = A+B+9φ−0.57d = {round(A+B+9*dia-0.57*dia)} mm")

    elif code == "06":
        x1, x2 = 0.15, 0.15+a*0.7; yt = 0.75; yb = 0.75-b*0.5
        bar(x1, yt, x1, yb); bar(x1, yb, x2, yb); bar(x2, yb, x2, yt)
        hook(x1, yt, 0, 1, 0.04); hook(x2, yt, 0, 1, 0.04)
        dim(x1, yb-0.08, x2, yb-0.08, f"A={A}")
        dim(x2+0.08, yt, x2+0.08, yb, f"B={B}", 0.08, False)
        note(0.1, 0.1, f"L = A+2B+2×9φ = {A+2*B+2*9*dia} mm")

    elif code == "07":
        mg = 0.15; x1, x2 = mg, mg+a*0.7; y1 = 0.75; y2 = 0.75-b*0.55
        bar(x1,y1,x2,y1); bar(x2,y1,x2,y2); bar(x2,y2,x1,y2); bar(x1,y2,x1,y1)
        bar(x1,y1,x1-0.04,y1+0.04); bar(x1+0.03,y1,x1+0.07,y1+0.04)
        dim(x1, y2-0.08, x2, y2-0.08, f"A={A}")
        dim(x2+0.08, y1, x2+0.08, y2, f"B={B}", 0.08, False)
        note(0.1, 0.08, f"L = 2(A+B)+20d = {2*(A+B)+20*dia} mm")
        ax.text(x1+0.02, y1+0.05, "135°", fontsize=6, color=DIM_COLOR)

    elif code == "08":
        cx, cy = 0.5, 0.5; s = a*0.3
        x1,x2,y1,y2 = cx-s,cx+s,cy-s,cy+s
        bar(x1,y1,x2,y1); bar(x2,y1,x2,y2); bar(x2,y2,x1,y2); bar(x1,y2,x1,y1)
        bar(x1,y1,x1-0.04,y1-0.04); bar(x1+0.03,y1,x1+0.07,y1-0.04)
        dim(x1, y2+0.08, x2, y2+0.08, f"A={A}")
        note(0.1, 0.08, f"L = 4A+20d = {4*A+20*dia} mm")

    elif code == "09":
        x1=0.1; xb1=0.35; xb2=0.65; x2=0.9; yt=0.65; yb=0.35
        bar(x1,yt,xb1,yt); bar(xb1,yt,xb2,yb); bar(xb2,yb,x2,yb)
        dim(x1, yt+0.08, xb1, yt+0.08, f"A={A}")
        dim(xb2, yb-0.08, x2, yb-0.08, f"B={B}")
        ax.text(0.48, 0.52, f"C={C}", fontsize=8, color=DIM_COLOR, fontweight='bold', rotation=-45)
        note(0.1, 0.15, f"L = A+0.42C+B = {round(A+0.42*C+B)} mm")

    elif code == "10":
        x1, x2 = 0.2, 0.2+b*0.6; yt = 0.7; yb = 0.7-a*0.45
        bar(x1,yt,x1,yb); bar(x1,yb,x2,yb); bar(x2,yb,x2,yt)
        dim(x1, yb-0.08, x2, yb-0.08, f"B={B}")
        dim(x2+0.08, yt, x2+0.08, yb, f"A={A}", 0.08, False)
        note(0.1, 0.1, f"L = 2A+B+2×4.5d = {round(2*A+B+2*4.5*dia)} mm")

    elif code == "11":
        cx, cy = 0.5, 0.5; rx, ry = 0.25, 0.12
        for i in range(3):
            e = patches.Ellipse((cx, cy+i*0.06), 2*rx, 2*ry,
                fill=False, edgecolor=BAR_COLOR, linewidth=lw, zorder=3)
            ax.add_patch(e)
        ax.text(cx+rx+0.05, cy, "D", fontsize=9, fontweight='bold', color=DIM_COLOR)
        note(0.05, 0.1, f"L = N×π(D+d)+8d = {round(A*math.pi*(B+dia)+8*dia)} mm")

    elif code == "12":
        xl,xr = 0.1, 0.9; yt = 0.7; yb = 0.3; xt1 = 0.25; xt2 = 0.75
        bar(xl,yb,xr,yb); bar(xl,yb,xt1,yt); bar(xt1,yt,xt2,yt); bar(xt2,yt,xr,yb)
        hook(xt1,yt,-1,0,0.03); hook(xt2,yt,1,0,0.03)
        dim(xl, yb-0.08, xr, yb-0.08, f"A={A}")
        dim(xt1, yt+0.08, xt2, yt+0.08, f"C={C}")
        ax.text(0.14, 0.52, f"B={B}", fontsize=8, color=DIM_COLOR, fontweight='bold', rotation=60)
        note(0.1, 0.1, f"L = A+2B+C+2×9φ = {A+2*B+C+2*9*dia} mm")

    elif code == "13":
        x1=0.1; xb=0.45; x2=0.9; yt=0.65; yb=0.35
        bar(x1,yb,xb,yb); bar(xb,yb,xb+0.1,yt); bar(xb+0.1,yt,x2,yt)
        dim(x1, yb-0.08, xb, yb-0.08, f"A={A}")
        dim(xb+0.1, yt+0.08, x2, yt+0.08, f"B={B}")
        ax.text(xb+0.02, 0.52, f"h={C}", fontsize=8, color=DIM_COLOR, fontweight='bold', rotation=70)
        ax.text(xb+0.06, yb+0.02, "45°", fontsize=7, color=DIM_COLOR)
        note(0.1, 0.12, f"L = A+0.42h+B = {round(A+0.42*C+B)} mm")

    elif code == "14":
        cx = 0.5; leg_h = a*0.3; arm_l = b*0.25; top_l = c*0.2
        y_base = 0.2; y_top = y_base+leg_h
        x_left = cx-top_l/2-arm_l; x_right = cx+top_l/2+arm_l
        bar(x_left, y_base, x_left, y_top)
        bar(x_left, y_top, cx-top_l/2, y_top)
        bar(cx-top_l/2, y_top, cx+top_l/2, y_top)
        bar(cx+top_l/2, y_top, x_right, y_top)
        bar(x_right, y_top, x_right, y_base)
        dim(x_left-0.06, y_base, x_left-0.06, y_top, f"A={A}", 0.06, False)
        note(0.1, 0.08, f"L = 2A+2B+C = {2*A+2*B+C} mm")
    else:
        ax.text(0.5, 0.5, f"Shape {code}\nNot yet drawn", ha='center', va='center',
                fontsize=12, color='#90A4AE')

    # Title and formula
    ax.set_title(title, fontsize=10, fontweight='bold', color=BAR_COLOR, pad=8)
    ax.text(0.5, -0.02, formula, transform=ax.transAxes, ha='center',
            fontsize=8, color='#546E7A', style='italic')
    sp_ref = shape_info.get('sp_ref', '')
    if sp_ref:
        ax.text(0.98, 0.98, f"SP34:{sp_ref}", transform=ax.transAxes,
                ha='right', va='top', fontsize=6, color='#B0BEC5')

    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.05, 1.05)
    plt.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches='tight',
                    facecolor=BG_COLOR, edgecolor='none')
        plt.close(fig)
        return save_path
    return fig

def draw_shape_to_tk(shape_code, dia, A, B, C, canvas_widget):
    """Draw shape directly onto a tkinter Canvas widget."""
    canvas_widget.delete("all")
    canvas_widget.update_idletasks()
    W = canvas_widget.winfo_width() or 500
    H = canvas_widget.winfo_height() or 250
    if W < 50: W = 500
    if H < 50: H = 250

    code = str(shape_code).strip().zfill(2)
    shape_info = SHAPES.get(code, SHAPES["01"])
    LW = max(3, dia/5)

    def bar_l(x1,y1,x2,y2):
        canvas_widget.create_line(x1,y1,x2,y2, fill=BAR_COLOR, width=LW,
                                   capstyle="round")

    def dim_l(x1,y1,x2,y2,label,horiz=True):
        canvas_widget.create_line(x1,y1,x2,y2, fill=DIM_COLOR, width=1,
                                   arrow="both", arrowshape=(6,8,3))
        if horiz:
            mx, my = (x1+x2)/2, y1-14
        else:
            mx, my = x1+14, (y1+y2)/2
        canvas_widget.create_text(mx, my, text=label,
            font=("Consolas",8,"bold"), fill=DIM_COLOR)

    def hook_u(x,y,dx,r=18):
        if dx > 0:
            pts = [(x,y),(x+r,y),(x+r,y-r),(x,y-r)]
        else:
            pts = [(x,y),(x-r,y),(x-r,y-r),(x,y-r)]
        for i in range(len(pts)-1):
            canvas_widget.create_line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],
                fill=BAR_COLOR, width=LW, capstyle="round")

    cx, cy = W//2, H//2

    if code == "01":
        bar_l(40, cy, W-40, cy)
        dim_l(40, cy+25, W-40, cy+25, f"A={A}")
    elif code == "02":
        bar_l(40, cy, W-60, cy); hook_u(W-60, cy, 1)
        dim_l(40, cy+25, W-60, cy+25, f"A={A}")
    elif code == "03":
        bar_l(60, cy, W-60, cy); hook_u(60, cy, -1); hook_u(W-60, cy, 1)
        dim_l(60, cy+25, W-60, cy+25, f"A={A}")
    elif code == "04":
        bx = W-100; yt = cy-40; yb = cy+40
        bar_l(40, yt, bx, yt); bar_l(bx, yt, bx, yb)
        dim_l(40, yt-18, bx, yt-18, f"A={A}")
        dim_l(bx+18, yt, bx+18, yb, f"B={B}", False)
    elif code == "05":
        bx = W-100; yt = cy-40; yb = cy+40
        bar_l(50, yt, bx, yt); bar_l(bx, yt, bx, yb); hook_u(50, yt, -1, 15)
        dim_l(50, yt-18, bx, yt-18, f"A={A}")
        dim_l(bx+18, yt, bx+18, yb, f"B={B}", False)
    elif code == "06":
        x1,x2 = 50, W-50; yt = cy-50; yb = cy+20
        bar_l(x1,yt,x1,yb); bar_l(x1,yb,x2,yb); bar_l(x2,yb,x2,yt)
        hook_u(x1, yt, 1, 14); hook_u(x2, yt, 1, 14)
        dim_l(x1, yb+22, x2, yb+22, f"A={A}")
        dim_l(x2+18, yt, x2+18, yb, f"B={B}", False)
    elif code == "07":
        mg=40; x1,x2,y1,y2 = mg, W-mg, cy-45, cy+35
        bar_l(x1,y1,x2,y1); bar_l(x2,y1,x2,y2); bar_l(x2,y2,x1,y2); bar_l(x1,y2,x1,y1)
        bar_l(x1,y1,x1-10,y1-10); bar_l(x1+8,y1,x1+18,y1-10)
        dim_l(x1, y2+22, x2, y2+22, f"A={A}")
        dim_l(x2+18, y1, x2+18, y2, f"B={B}", False)
    elif code == "08":
        s = min((W-100)//2, (H-60)//2)
        x1,x2,y1,y2 = cx-s, cx+s, cy-s, cy+s
        bar_l(x1,y1,x2,y1); bar_l(x2,y1,x2,y2); bar_l(x2,y2,x1,y2); bar_l(x1,y2,x1,y1)
        bar_l(x1,y1,x1-10,y1-10); bar_l(x1+8,y1,x1+18,y1-10)
        dim_l(x1, y2+22, x2, y2+22, f"A={A}")
    elif code == "09":
        x1=30; xb1=W//2-50; xb2=W//2+50; x2=W-30; yt=cy-30; yb=cy+30
        bar_l(x1,yt,xb1,yt); bar_l(xb1,yt,xb2,yb); bar_l(xb2,yb,x2,yb)
        dim_l(x1, yt-18, xb1, yt-18, f"A={A}")
        dim_l(xb2, yb+22, x2, yb+22, f"B={B}")
        canvas_widget.create_text((xb1+xb2)//2-15, cy, text=f"C={C}",
            font=("Consolas",8,"bold"), fill=DIM_COLOR)
    elif code == "10":
        x1,x2 = 50, W-50; ty = cy-35; by = cy+40
        bar_l(x1,ty,x1,by); bar_l(x1,by,x2,by); bar_l(x2,by,x2,ty)
        dim_l(x1, by+22, x2, by+22, f"B={B}")
        dim_l(x2+18, ty, x2+18, by, f"A={A}", False)
    elif code == "11":
        rx = min(W//2-50, 80); ry = min(H//2-30, 35)
        for i in range(3):
            canvas_widget.create_oval(cx-rx, cy+(i-1)*18-ry, cx+rx, cy+(i-1)*18+ry,
                outline=BAR_COLOR, width=LW)
        canvas_widget.create_text(cx+rx+15, cy, text="D", font=("Consolas",9,"bold"), fill=DIM_COLOR)
    elif code == "12":
        xl,xr = 40, W-40; yt = cy-40; yb = cy+30; xt1 = xl+55; xt2 = xr-55
        bar_l(xl,yb,xr,yb); bar_l(xl,yb,xt1,yt); bar_l(xt1,yt,xt2,yt); bar_l(xt2,yt,xr,yb)
        hook_u(xt1, yt, -1, 12); hook_u(xt2, yt, 1, 12)
        dim_l(xl, yb+22, xr, yb+22, f"A={A}")
        dim_l(xt1, yt-18, xt2, yt-18, f"C={C}")
    elif code == "13":
        xb = W//2-20; yt = cy-30; yb = cy+30
        bar_l(40, yb, xb, yb); bar_l(xb, yb, xb+40, yt); bar_l(xb+40, yt, W-30, yt)
        dim_l(40, yb+22, xb, yb+22, f"A={A}")
        dim_l(xb+40, yt-18, W-30, yt-18, f"B={B}")
    elif code == "14":
        leg = 60; arm = 40; top = 80
        y_base = cy+40; y_top = cy-40
        x_l = cx-top//2-arm; x_r = cx+top//2+arm
        bar_l(x_l,y_base,x_l,y_top); bar_l(x_l,y_top,cx-top//2,y_top)
        bar_l(cx-top//2,y_top,cx+top//2,y_top)
        bar_l(cx+top//2,y_top,x_r,y_top); bar_l(x_r,y_top,x_r,y_base)
        dim_l(x_l-15, y_base, x_l-15, y_top, f"A={A}", False)
    else:
        canvas_widget.create_text(cx, cy, text=f"Shape {code}",
            font=("Segoe UI",14,"bold"), fill="#90A4AE")

    # Title
    canvas_widget.create_text(W//2, 12, text=f"Shape {code} — {shape_info['name']}",
        font=("Segoe UI",9,"bold"), fill=BAR_COLOR)
    # Formula
    cut = shape_info["calc"](dia, A, B, C)
    canvas_widget.create_text(W//2, H-12,
        text=f"{shape_info['formula']}  =  {round(cut)} mm  │  SP34:{shape_info.get('sp_ref','')}",
        font=("Consolas",7), fill="#78909C")
