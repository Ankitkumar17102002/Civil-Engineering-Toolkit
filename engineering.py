# ══════════════════════════════════════════════════════════════════
#  engineering.py — IS SP 34:1987 Pure Engineering Calculation Engine
# ══════════════════════════════════════════════════════════════════

import math
from config import (
    BOND_STRESS_PLAIN, BAR_AREAS, BAR_WEIGHTS, BAR_DIAS,
    SHAPES, COVER_REQUIREMENTS, MIX_DATA, VALIDATION, unit_weight
)


# ── Bond Stress ───────────────────────────────────────────────────

def tau_bd(fck, bar_type="Deformed", zone="Tension"):
    """Design bond stress τbd (IS 456 cl 26.2.1.1)"""
    base = BOND_STRESS_PLAIN.get(fck, 1.2)
    if bar_type == "Deformed":
        base *= 1.6
    if zone == "Compression":
        base *= 1.25
    return round(base, 3)


# ── Development Length ────────────────────────────────────────────

def calc_ld(dia, fy=415, fck=20, bar_type="Deformed", zone="Tension"):
    """
    Development Length Ld (IS 456 cl 26.2.1)
    Ld = φ × σs / (4 × τbd)
    σs = 0.87fy
    """
    sigma_s = 0.87 * fy
    tbd = tau_bd(fck, bar_type, zone)
    ld = (dia * sigma_s) / (4 * tbd)
    return round(ld, 1)


# ── Lap Length ────────────────────────────────────────────────────

def calc_lap(dia, fy=415, fck=20, bar_type="Deformed", lap_zone="Flexural Tension"):
    """
    Lap Length (IS 456 cl 26.2.5.1)
    - Flexural Tension: max(Ld, 30d)
    - Direct Tension:   max(2Ld, 30d)
    - Compression:      max(Ld_comp, 24d)
    """
    if lap_zone == "Compression":
        ld = calc_ld(dia, fy, fck, bar_type, "Compression")
        return round(max(ld, 24 * dia), 0)
    elif lap_zone == "Direct Tension":
        ld = calc_ld(dia, fy, fck, bar_type, "Tension")
        return round(max(2 * ld, 30 * dia), 0)
    else:  # Flexural Tension
        ld = calc_ld(dia, fy, fck, bar_type, "Tension")
        return round(max(ld, 30 * dia), 0)


# ── Anchorage Length ──────────────────────────────────────────────

def anchorage_hook(dia):
    """Standard 180° U-hook = 16φ (IS 456 cl 26.2.2.1)"""
    return 16 * dia

def anchorage_bend(dia, angle=90):
    """
    Anchorage for bends (IS 456 cl 26.2.2.1):
    45° → 4d, 90° → 8d, 135° → 12d, 180° → 16d
    """
    return {45: 4, 90: 8, 135: 12, 180: 16}.get(angle, 8) * dia


# ── Bend Deduction (IS SP 34:1987 Table 4) ───────────────────────

def bend_deduction(dia, angle=90):
    """
    Bend deduction per bend (mm)
    90° → 2d, 135° → 3d, 180° → 4d
    For bars φ > 20mm → multiply by 1.25
    """
    factor = {45: 1, 90: 2, 135: 3, 180: 4}.get(angle, 2)
    ded = factor * dia
    if dia > 20:
        ded *= 1.25
    return round(ded, 1)


# ── Minimum Bend Radius ──────────────────────────────────────────

def min_bend_radius(dia):
    """
    Minimum bend radius (IS 456 cl 26.2.2.6)
    φ ≤ 20mm → 4d, φ > 20mm → 5d
    """
    return 4 * dia if dia <= 20 else 5 * dia


# ── Cutting Length Calculation ────────────────────────────────────

def cutting_length(shape_code, dia, A=0, B=0, C=0):
    """
    Calculate cutting length based on IS SP 34:1987 shape codes.
    Returns cutting length in mm.
    """
    code = str(shape_code).strip().zfill(2)
    shape = SHAPES.get(code)
    if shape:
        return round(shape["calc"](dia, A, B, C), 1)
    return A  # fallback


# ── Number of Bars from Spacing ──────────────────────────────────

def bars_from_spacing(total_length_mm, spacing_mm, cover_mm=0):
    """
    Calculate number of bars from member length and spacing.
    N = floor((L - 2×cover) / spacing) + 1
    """
    if spacing_mm <= 0:
        return 0
    effective = total_length_mm - 2 * cover_mm
    if effective <= 0:
        return 1
    return int(math.floor(effective / spacing_mm)) + 1


# ── Weight Calculations ──────────────────────────────────────────

def bar_weight(dia, length_mm, count=1):
    """
    Total weight = (length_m) × count × unit_weight
    """
    length_m = length_mm / 1000
    uwt = unit_weight(dia)
    return round(length_m * count * uwt, 2)


def binding_wire_kg(steel_weight_kg):
    """Binding wire ≈ 1% of steel weight"""
    return round(steel_weight_kg * 0.01, 2)


# ── Concrete Quantity ─────────────────────────────────────────────

def concrete_volume(length_m, width_m, depth_m, count=1):
    """Volume in m³"""
    return round(length_m * width_m * depth_m * count, 3)


def formwork_area(length_m, width_m, depth_m, member_type="Beam", count=1):
    """
    Formwork area in m² (approximate).
    Beam: 2 sides + bottom = 2×D×L + b×L
    Column: 4 sides = 4×b×L (L=height)
    Slab: bottom = L×B
    Footing: 4 sides = 2(L+B)×D
    """
    if member_type in ("Beam",):
        area = (2 * depth_m + width_m) * length_m
    elif member_type in ("Column",):
        area = 4 * width_m * length_m
    elif member_type in ("Slab", "Deck Slab"):
        area = length_m * width_m
    elif member_type in ("Footing", "Pile Cap"):
        area = 2 * (length_m + width_m) * depth_m
    else:
        area = (2 * depth_m + width_m) * length_m
    return round(area * count, 2)


def mix_quantities(fck, volume_m3):
    """
    Material quantities for given concrete grade and volume.
    Returns dict with cement_bags, sand_m3, aggregate_m3, water_L
    """
    data = MIX_DATA.get(fck, MIX_DATA[20])
    return {
        "cement_bags":   round(data["cement_bags"] * volume_m3, 1),
        "sand_m3":       round(data["sand_m3"] * volume_m3, 3),
        "aggregate_m3":  round(data["agg_m3"] * volume_m3, 3),
        "water_L":       round(data["water_L"] * volume_m3, 0),
        "mix_ratio":     data["ratio"],
        "wc_ratio":      data["wc"],
    }


# ── Steel Percentage Estimation ───────────────────────────────────

def estimate_steel_kg(volume_m3, steel_percent=1.5):
    """Approximate steel from concrete volume and assumed %"""
    return round(steel_percent / 100 * volume_m3 * 7850, 1)


# ── Cost Estimation ──────────────────────────────────────────────

def cost_estimate(cement_bags, sand_m3, agg_m3, steel_kg, formwork_m2,
                  volume_m3, rates=None):
    """
    Full cost estimation with material + labour + contingency + GST.
    """
    from config import DEFAULT_RATES
    r = rates or DEFAULT_RATES

    c_cement    = round(cement_bags * r.get("cement_bag", 380), 2)
    c_sand      = round(sand_m3 * r.get("sand_m3", 800), 2)
    c_aggregate = round(agg_m3 * r.get("aggregate_m3", 1200), 2)
    c_steel     = round(steel_kg * r.get("steel_kg", 75), 2)
    c_formwork  = round(formwork_m2 * r.get("formwork_m2", 250), 2)
    c_labour    = round(volume_m3 * r.get("labour_m3", 1800), 2)
    c_wire      = round(binding_wire_kg(steel_kg) * r.get("binding_wire_kg", 85), 2)

    subtotal    = c_cement + c_sand + c_aggregate + c_steel + c_formwork + c_labour + c_wire
    contingency = round(subtotal * 0.05, 2)
    gst         = round((subtotal + contingency) * 0.18, 2)
    grand_total = round(subtotal + contingency + gst, 2)

    return {
        "cement":      c_cement,
        "sand":        c_sand,
        "aggregate":   c_aggregate,
        "steel":       c_steel,
        "formwork":    c_formwork,
        "labour":      c_labour,
        "binding_wire": c_wire,
        "subtotal":    subtotal,
        "contingency": contingency,
        "gst":         gst,
        "grand_total": grand_total,
    }


# ── Error Detection / Validation ──────────────────────────────────

def validate_bar_entry(dia, spacing, cover, member_type="Beam",
                       fy=415, fck=20, lap_provided=0, num_bars=0,
                       member_width=0):
    """
    Validate reinforcement detailing per IS 456.
    Returns list of (severity, message) tuples.
    severity: "error", "warning", "info"
    """
    errors = []

    # Check valid diameter
    if dia not in BAR_DIAS:
        errors.append(("error", f"φ{dia} is not a standard bar diameter. Use {BAR_DIAS}"))

    # Check cover
    min_cov = COVER_REQUIREMENTS.get(member_type, 25)
    if cover < min_cov:
        errors.append(("error", f"Cover {cover}mm < minimum {min_cov}mm for {member_type} (IS 456 Table 16)"))
    if cover > 75:
        errors.append(("warning", f"Cover {cover}mm is unusually high. Verify requirement."))

    # Check spacing
    if spacing > 0:
        min_sp = max(dia, 25)  # IS 456 cl 26.3.3
        if spacing < min_sp:
            errors.append(("error", f"Spacing {spacing}mm < minimum {min_sp}mm (IS 456 cl 26.3.3)"))
        if member_type in ("Slab", "Deck Slab") and spacing > 300:
            errors.append(("warning", f"Spacing {spacing}mm > 300mm max for slab (IS 456 cl 26.3.3b)"))
        if member_type == "Beam" and spacing > 300:
            errors.append(("warning", f"Spacing {spacing}mm > 300mm max for beam"))

    # Check lap length
    if lap_provided > 0:
        lap_req = calc_lap(dia, fy, fck)
        if lap_provided < lap_req:
            errors.append(("error", f"Lap {lap_provided}mm < required {lap_req}mm (IS 456 cl 26.2.5)"))

    # Check bar congestion
    if num_bars > 0 and member_width > 0:
        min_needed = num_bars * dia + (num_bars - 1) * max(dia, 25) + 2 * cover
        if min_needed > member_width:
            errors.append(("error",
                f"Cannot fit {num_bars} φ{dia} bars in {member_width}mm width. "
                f"Minimum width needed: {min_needed}mm"))

    return errors


# ── Quick Member Checks ──────────────────────────────────────────

def check_beam_steel(b, d, Ast, fy=415):
    """Check beam steel percentage limits (IS 456 cl 26.5.1)"""
    pt = 100 * Ast / (b * d)
    pt_min = max(0.85 * 100 / fy, 0.20)
    pt_max = 4.0
    status = "OK" if pt_min <= pt <= pt_max else "FAIL"
    return {
        "pt": round(pt, 3),
        "pt_min": round(pt_min, 3),
        "pt_max": pt_max,
        "Ast_min": round(pt_min * b * d / 100, 1),
        "Ast_max": round(pt_max * b * d / 100, 1),
        "status": status,
    }


def check_column_steel(b, D, Asc):
    """Check column steel percentage limits (IS 456 cl 26.5.3)"""
    Ag = b * D
    psc = 100 * Asc / Ag
    status = "OK" if 0.8 <= psc <= 6.0 else "FAIL"
    return {
        "psc": round(psc, 3),
        "psc_min": 0.8,
        "psc_max": 6.0,
        "Asc_min": round(0.8 * Ag / 100, 1),
        "Asc_max": round(6.0 * Ag / 100, 1),
        "status": status,
    }


def check_slab_steel(D, fy=415):
    """Minimum steel for slab (IS 456 cl 26.5.2.1)"""
    pt_min = 0.12 if fy >= 415 else 0.15
    Ast_min = round(pt_min * 1000 * D / 100, 1)
    return {"pt_min": pt_min, "Ast_min_per_m": Ast_min}


def check_stirrup_spacing(d, sv):
    """
    Stirrup spacing check (IS 456 cl 26.5.1.5)
    max = min(0.75d, 300mm)
    """
    max_s = min(0.75 * d, 300)
    status = "OK" if sv <= max_s else "FAIL"
    return {
        "sv_provided": sv,
        "sv_max_075d": round(0.75 * d, 0),
        "sv_max_limit": 300,
        "sv_governing": round(max_s, 0),
        "status": status,
    }
