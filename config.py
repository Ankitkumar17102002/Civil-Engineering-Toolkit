# ══════════════════════════════════════════════════════════════════
#  config.py — Constants, IS SP 34:1987 Data, Theme & Color System
# ══════════════════════════════════════════════════════════════════

import os, math
from datetime import date

APP_NAME = "Sparsh BBS Pro"
APP_VERSION = "2.0.0"
APP_SUBTITLE = "IS SP 34:1987 — AI-Powered Bar Bending Schedule & Estimation"
COMPANY = "Sparsh Engineering Pvt. Ltd."

# ── Database ──────────────────────────────────────────────────────
DB_DIR = os.path.join(os.path.expanduser("~"), ".sparsh_bbs")
DB_PATH = os.path.join(DB_DIR, "sparsh_bbs.db")
BACKUP_DIR = os.path.join(DB_DIR, "backups")
TEMPLATES_DIR = os.path.join(DB_DIR, "templates")

for d in [DB_DIR, BACKUP_DIR, TEMPLATES_DIR]:
    os.makedirs(d, exist_ok=True)

# ── Theme Colors ──────────────────────────────────────────────────
DARK = {
    "bg":           "#0F1923",
    "bg_secondary": "#1A2A3A",
    "bg_card":      "#1E3247",
    "bg_input":     "#253D54",
    "bg_hover":     "#2A4A66",
    "fg":           "#E8EDF2",
    "fg_muted":     "#8B9DB5",
    "fg_dim":       "#5A6F85",
    "accent":       "#4FC3F7",
    "accent_hover": "#29B6F6",
    "success":      "#66BB6A",
    "success_bg":   "#1B3A2A",
    "warning":      "#FFA726",
    "warning_bg":   "#3A2E1B",
    "error":        "#EF5350",
    "error_bg":     "#3A1B1B",
    "gold":         "#FFD54F",
    "purple":       "#AB47BC",
    "teal":         "#26A69A",
    "border":       "#2D4A66",
    "highlight":    "#0D47A1",
    "table_even":   "#1A2A3A",
    "table_odd":    "#1E3247",
    "table_header": "#0D47A1",
    "gradient_start": "#1A237E",
    "gradient_end":   "#0D47A1",
}

LIGHT = {
    "bg":           "#F5F7FA",
    "bg_secondary": "#FFFFFF",
    "bg_card":      "#FFFFFF",
    "bg_input":     "#FFF9C4",
    "bg_hover":     "#E3F2FD",
    "fg":           "#1C2833",
    "fg_muted":     "#717D7E",
    "fg_dim":       "#AEB6BF",
    "accent":       "#1565C0",
    "accent_hover": "#0D47A1",
    "success":      "#2E7D32",
    "success_bg":   "#E8F5E9",
    "warning":      "#E65100",
    "warning_bg":   "#FFF3E0",
    "error":        "#C62828",
    "error_bg":     "#FFEBEE",
    "gold":         "#F9A825",
    "purple":       "#6A1B9A",
    "teal":         "#00796B",
    "border":       "#CFD8DC",
    "highlight":    "#E3F2FD",
    "table_even":   "#FFFFFF",
    "table_odd":    "#F5F7FA",
    "table_header": "#1565C0",
    "gradient_start": "#1565C0",
    "gradient_end":   "#42A5F5",
}

# ── Bar Diameters & Properties ────────────────────────────────────
BAR_DIAS = [6, 8, 10, 12, 16, 18, 20, 22, 25, 28, 32, 36, 40]

BAR_AREAS = {
    6: 28.27,   8: 50.27,   10: 78.54,  12: 113.10,
    16: 201.06, 18: 254.47, 20: 314.16, 22: 380.13,
    25: 490.87, 28: 615.75, 32: 804.25, 36: 1017.88,
    40: 1256.64
}

def unit_weight(dia):
    """Weight per metre (kg/m) = d² / 162"""
    return round(dia ** 2 / 162, 3)

BAR_WEIGHTS = {d: unit_weight(d) for d in BAR_DIAS}

# ── Bond Stress τbd (IS 456 Table 6.1) ────────────────────────────
BOND_STRESS_PLAIN = {
    15: 1.0, 20: 1.2, 25: 1.4, 30: 1.5, 35: 1.7, 40: 1.9, 45: 2.1, 50: 2.2
}

# ── Shape Codes (IS SP 34:1987) ───────────────────────────────────
SHAPES = {
    "01": {
        "name": "Straight Bar",
        "formula": "A",
        "params": ["A"],
        "sp_ref": "Table 5.1",
        "calc": lambda d, A, B=0, C=0: A,
    },
    "02": {
        "name": "Hook One End (180°)",
        "formula": "A + 9φ",
        "params": ["A"],
        "sp_ref": "Table 5.1",
        "calc": lambda d, A, B=0, C=0: A + 9 * d,
    },
    "03": {
        "name": "Hooks Both Ends",
        "formula": "A + 2×9φ",
        "params": ["A"],
        "sp_ref": "Table 5.1",
        "calc": lambda d, A, B=0, C=0: A + 2 * 9 * d,
    },
    "04": {
        "name": "L-Shape (90° bend)",
        "formula": "A + B − 0.57d",
        "params": ["A", "B"],
        "sp_ref": "Table 5.2",
        "calc": lambda d, A, B=0, C=0: A + B - 0.57 * d,
    },
    "05": {
        "name": "L-Shape + Hook",
        "formula": "A + B + 9φ − 0.57d",
        "params": ["A", "B"],
        "sp_ref": "Table 5.2",
        "calc": lambda d, A, B=0, C=0: A + B + 9 * d - 0.57 * d,
    },
    "06": {
        "name": "U-Shape / Open Stirrup",
        "formula": "A + 2B + 2×9φ",
        "params": ["A", "B"],
        "sp_ref": "Table 5.6",
        "calc": lambda d, A, B=0, C=0: A + 2 * B + 2 * 9 * d,
    },
    "07": {
        "name": "Closed Rectangular Stirrup",
        "formula": "2(A+B) + 2×10d (135° hook)",
        "params": ["A", "B"],
        "sp_ref": "Table 5.6",
        "calc": lambda d, A, B=0, C=0: 2 * (A + B) + 2 * 10 * d,
    },
    "08": {
        "name": "Closed Square Stirrup",
        "formula": "4A + 2×10d",
        "params": ["A"],
        "sp_ref": "Table 5.6",
        "calc": lambda d, A, B=0, C=0: 4 * A + 2 * 10 * d,
    },
    "09": {
        "name": "Crank / Z-Bar",
        "formula": "A + 0.42×crank + B",
        "params": ["A", "B", "Crank Height"],
        "sp_ref": "Table 5.3",
        "calc": lambda d, A, B=0, C=0: A + B + 0.42 * C,
    },
    "10": {
        "name": "U-Bar / Hairpin",
        "formula": "2A + B + 2×4.5d",
        "params": ["A", "B"],
        "sp_ref": "Table 5.5",
        "calc": lambda d, A, B=0, C=0: 2 * A + B + 2 * 4.5 * d,
    },
    "11": {
        "name": "Helical / Spiral",
        "formula": "N × π(D+d) + 8d",
        "params": ["Turns (N)", "Inner Dia (D)"],
        "sp_ref": "Table 5.7",
        "calc": lambda d, A, B=0, C=0: A * math.pi * (B + d) + 8 * d,
    },
    "12": {
        "name": "Trapezoidal Stirrup",
        "formula": "A + 2B + C + 2×9φ",
        "params": ["A (bottom)", "B (leg)", "C (top)"],
        "sp_ref": "Table 5.6",
        "calc": lambda d, A, B=0, C=0: A + 2 * B + C + 2 * 9 * d,
    },
    "13": {
        "name": "Bent-Up Bar (45°)",
        "formula": "A + 0.42h + B",
        "params": ["A", "B", "Bend Height h"],
        "sp_ref": "Table 5.3",
        "calc": lambda d, A, B=0, C=0: A + 0.42 * C + B,
    },
    "14": {
        "name": "Chair Bar",
        "formula": "2A + 2B + C",
        "params": ["A (leg)", "B (arm)", "C (top)"],
        "sp_ref": "—",
        "calc": lambda d, A, B=0, C=0: 2 * A + 2 * B + C,
    },
}

# ── Cover Requirements (IS 456 Table 16) ──────────────────────────
COVER_REQUIREMENTS = {
    "Slab":                     15,
    "Beam":                     25,
    "Column":                   40,
    "Footing (soil contact)":   50,
    "Retaining Wall":           30,
    "Pile (normal)":            40,
    "Pile (aggressive soil)":   50,
    "Foundation (aggressive)":  75,
    "Wall":                     25,
    "Staircase":                15,
}

# ── Concrete Mix Design Data ──────────────────────────────────────
MIX_DATA = {
    15: {"ratio": "1:2:4",        "cement_bags": 6.4,  "sand_m3": 0.44, "agg_m3": 0.88, "water_L": 185, "wc": 0.60},
    20: {"ratio": "1:1.5:3",      "cement_bags": 8.0,  "sand_m3": 0.40, "agg_m3": 0.80, "water_L": 180, "wc": 0.55},
    25: {"ratio": "1:1:2",        "cement_bags": 9.2,  "sand_m3": 0.38, "agg_m3": 0.76, "water_L": 175, "wc": 0.50},
    30: {"ratio": "Design Mix",   "cement_bags": 10.8, "sand_m3": 0.35, "agg_m3": 0.70, "water_L": 165, "wc": 0.45},
    35: {"ratio": "Design Mix",   "cement_bags": 12.0, "sand_m3": 0.32, "agg_m3": 0.64, "water_L": 155, "wc": 0.42},
    40: {"ratio": "Design Mix",   "cement_bags": 13.5, "sand_m3": 0.30, "agg_m3": 0.60, "water_L": 145, "wc": 0.40},
    45: {"ratio": "Design Mix",   "cement_bags": 14.5, "sand_m3": 0.28, "agg_m3": 0.56, "water_L": 140, "wc": 0.38},
    50: {"ratio": "Design Mix",   "cement_bags": 15.5, "sand_m3": 0.26, "agg_m3": 0.52, "water_L": 135, "wc": 0.36},
}

# ── Unit Rates (₹) ────────────────────────────────────────────────
DEFAULT_RATES = {
    "cement_bag":     380,
    "sand_m3":        800,
    "aggregate_m3":  1200,
    "steel_kg":        75,
    "formwork_m2":    250,
    "labour_m3":     1800,
    "binding_wire_kg": 85,
    "spacer_pc":       15,
}

# ── Member Types ──────────────────────────────────────────────────
MEMBER_TYPES = [
    "Beam", "Column", "Slab", "Footing", "Retaining Wall",
    "Staircase", "Pile Cap", "Pile", "Abutment", "Pier",
    "Deck Slab", "T-Girder (Outer)", "T-Girder (Inner)",
    "Cross Girder (End)", "Cross Girder (Inner)",
    "Box Culvert", "Wing Wall", "Parapet Wall",
]

# ── Validation Limits ─────────────────────────────────────────────
VALIDATION = {
    "min_spacing_factor": 1.0,      # min spacing >= 1× max bar dia
    "max_spacing_slab":   300,      # mm
    "max_spacing_beam":   300,      # mm (or 0.75d)
    "min_cover":          15,       # mm
    "max_cover":          75,       # mm
    "min_lap_factor":     30,       # 30d for Fe415 tension
    "pt_min_beam":        0.20,     # %
    "pt_max_beam":        4.00,     # %
    "pt_min_column":      0.80,     # %
    "pt_max_column":      6.00,     # %
    "pt_min_slab_415":    0.12,     # %
    "pt_min_slab_250":    0.15,     # %
    "max_bend_radius":    4,        # 4d for d≤20, 5d for d>20
}
