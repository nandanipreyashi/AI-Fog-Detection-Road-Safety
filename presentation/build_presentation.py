"""Generate an elite 20-slide widescreen PowerPoint (.pptx) for FogGuard AI (Team CHICAGO777)."""

from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(r"C:\Users\nanda\Ai -fog project clg")
PRES_DIR = ROOT / "presentation"
ASSETS = PRES_DIR / "assets"
OUTPUT_PPTX = PRES_DIR / "AI_Fog_Detection_Road_Safety_CHICAGO777.pptx"

# Palette — Dark Tech / NVIDIA & Apple Keynote Inspired
BG_DARK = RGBColor(6, 11, 22)         # #060B16
BG_CARD = RGBColor(13, 23, 43)        # #0D172B
BG_CARD_ALT = RGBColor(18, 32, 58)    # #12203A
BORDER_SUBTLE = RGBColor(34, 58, 94)  # #223A5E
CYAN = RGBColor(0, 229, 255)          # #00E5FF
BLUE = RGBColor(56, 189, 248)         # #38BDF8
VIOLET = RGBColor(129, 140, 248)      # #818CF8
WHITE = RGBColor(248, 250, 252)       # #F8FAFC
SLATE = RGBColor(148, 163, 184)       # #94A3B8
MUTED = RGBColor(100, 116, 139)       # #64748B
EMERALD = RGBColor(16, 185, 129)      # #10B981
AMBER = RGBColor(245, 158, 11)        # #F59E0B
CRIMSON = RGBColor(239, 68, 68)       # #EF4444

FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_bg(slide, color: RGBColor = BG_DARK) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor | None = BG_CARD,
    border_color: RGBColor | None = BORDER_SUBTLE,
    border_pt: float = 1.0,
    rounded: bool = True,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        shp.adjustments[0] = 0.06
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size: int = 14,
    color: RGBColor = WHITE,
    bold: bool = False,
    italic: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    font_name: str = FONT_MAIN,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: List[str],
    size: int = 13,
    color: RGBColor = SLATE,
    bullet_prefix: str = "▸ ",
    space_after: int = 8,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(2)
    tf.margin_bottom = Pt(2)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r_pre = p.add_run()
        r_pre.text = bullet_prefix
        r_pre.font.name = FONT_MAIN
        r_pre.font.size = Pt(size)
        r_pre.font.bold = True
        r_pre.font.color.rgb = CYAN

        r_txt = p.add_run()
        r_txt.text = item
        r_txt.font.name = FONT_MAIN
        r_txt.font.size = Pt(size)
        r_txt.font.color.rgb = color
    return tb


def add_chrome(slide, slide_num: int, eyebrow: str, title: str, subtitle: str = "") -> None:
    """Consistent dark-tech header and footer across content slides."""
    set_bg(slide, BG_DARK)
    # Top subtle accent bar
    add_rect(slide, 0, 0, 13.333, 0.05, fill_color=CYAN, border_color=None, rounded=False)

    # Eyebrow & Team Pill
    add_text(slide, 0.65, 0.28, 8.5, 0.28, eyebrow.upper(), size=10, color=CYAN, bold=True, font_name=FONT_MONO)
    pill = add_rect(slide, 10.95, 0.26, 1.75, 0.30, fill_color=BG_CARD_ALT, border_color=CYAN, border_pt=0.8)
    pill.adjustments[0] = 0.5
    add_text(slide, 10.95, 0.26, 1.75, 0.30, "TEAM CHICAGO777", size=9, color=CYAN, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)

    # Main Slide Title
    add_text(slide, 0.65, 0.54, 12.0, 0.50, title, size=25, color=WHITE, bold=True)
    if subtitle:
        add_text(slide, 0.65, 1.03, 12.0, 0.32, subtitle, size=12, color=SLATE)

    # Divider line
    div_y = 1.38 if subtitle else 1.12
    add_rect(slide, 0.65, div_y, 12.03, 0.015, fill_color=BORDER_SUBTLE, border_color=None, rounded=False)

    # Footer
    add_rect(slide, 0.65, 7.05, 12.03, 0.012, fill_color=BORDER_SUBTLE, border_color=None, rounded=False)
    add_text(slide, 0.65, 7.10, 8.5, 0.28, "AI-Based Fog Detection and Road Safety System  |  Team CHICAGO777", size=9, color=MUTED)
    add_text(slide, 11.4, 7.10, 1.28, 0.28, f"{slide_num:02d} / 20", size=9, color=BLUE, bold=True, align=PP_ALIGN.RIGHT, font_name=FONT_MONO)


def add_notes(slide, meaning: str, concepts: str, script: str) -> None:
    notes = slide.notes_slide.notes_text_frame
    notes.text = (
        f"WHAT THIS SLIDE MEANS:\n{meaning}\n\n"
        f"KEY TECHNICAL CONCEPTS TO HIGHLIGHT:\n{concepts}\n\n"
        f"SPEAKING SCRIPT (30–50 SEC):\n{script}"
    )


def add_arrow_right(slide, left: float, top: float, width: float = 0.32, height: float = 0.26, color: RGBColor = CYAN):
    arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(width), Inches(height))
    arr.fill.solid()
    arr.fill.fore_color.rgb = color
    arr.line.fill.background()
    return arr


def build_deck() -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — CINEMATIC TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, BG_DARK)
    s1.shapes.add_picture(str(ASSETS / "hero_fog_highway.jpg"), Inches(0), Inches(0), width=SLIDE_W, height=SLIDE_H)
    # Dark scrim on left for crystal-clear typography
    scrim = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(7.4), SLIDE_H)
    scrim.fill.solid()
    scrim.fill.fore_color.rgb = RGBColor(5, 9, 18)
    scrim.fill.fore_color.brightness = 0.0
    scrim.line.fill.background()
    # Make scrim semi-transparent via XML alpha
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls
    solid_fill = scrim.fill._xPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}solidFill")
    srgb = solid_fill[0]
    srgb.append(parse_xml(f'<a:alpha {nsdecls("a")} val="82000"/>'))

    add_rect(s1, 0.75, 1.35, 0.08, 4.45, fill_color=CYAN, border_color=None, rounded=False)
    badge = add_rect(s1, 1.05, 1.35, 3.25, 0.36, fill_color=BG_CARD_ALT, border_color=CYAN, border_pt=1.0)
    badge.adjustments[0] = 0.5
    add_text(s1, 1.05, 1.35, 3.25, 0.36, "INTELLIGENT TRANSPORTATION AI", size=10, color=CYAN, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)

    add_text(s1, 1.05, 1.92, 7.1, 1.45, "AI-BASED FOG DETECTION\nAND ROAD SAFETY SYSTEM", size=33, color=WHITE, bold=True)
    add_text(s1, 1.05, 3.48, 6.4, 0.78, "Intelligent Visibility Analysis Using Machine Learning\nand Computer Vision", size=17, color=BLUE)

    # Team Pill
    add_rect(s1, 1.05, 4.52, 3.1, 0.62, fill_color=BG_CARD, border_color=CYAN, border_pt=1.2)
    add_text(s1, 1.22, 4.58, 2.8, 0.22, "PRESENTED BY TEAM", size=9, color=SLATE, bold=True, font_name=FONT_MONO)
    add_text(s1, 1.22, 4.80, 2.8, 0.30, "CHICAGO777", size=16, color=CYAN, bold=True, font_name=FONT_MONO)

    # Domain Tags
    tags = ["Artificial Intelligence", "Computer Vision", "Random Forest ML", "Road Safety"]
    tx = 1.05
    for tg in tags:
        w = 1.68
        p = add_rect(s1, tx, 5.48, w, 0.34, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE, border_pt=0.8)
        p.adjustments[0] = 0.5
        add_text(s1, tx, 5.48, w, 0.34, tg, size=9.5, color=SLATE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        tx += w + 0.14

    add_notes(
        s1,
        "Title slide introducing the AI-Based Fog Detection and Road Safety System by Team CHICAGO777.",
        "Computer Vision, Supervised Machine Learning, Visibility Telemetry, Decision Support.",
        "Good morning Ma'am and respected faculty members. We are Team CHICAGO777, and today we present our project: the AI-Based Fog Detection and Road Safety System. Our goal is to use Computer Vision and Machine Learning to automatically analyze road images, classify fog visibility into Clear, Moderate, or Heavy Fog, and generate actionable safety recommendations."
    )

    # =========================================================================
    # SLIDE 2 — THE PROBLEM
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, 2, "02 // Problem Statement", "WHEN VISIBILITY DROPS, RISK RISES.",
               "Dense winter fog obscures road geometry and compresses reaction time beyond what regional weather reports capture.")

    # Split-Screen Comparison
    add_rect(s2, 0.65, 1.58, 5.85, 3.65, fill_color=BG_CARD, border_color=EMERALD, border_pt=1.3)
    s2.shapes.add_picture(str(ASSETS / "real_clear_highway.jpg"), Inches(0.80), Inches(1.72), width=Inches(5.55), height=Inches(3.05))
    add_rect(s2, 0.80, 4.35, 2.2, 0.32, fill_color=EMERALD, border_color=None)
    add_text(s2, 0.80, 4.35, 2.2, 0.32, "CLEAR VISIBILITY", size=10, color=BG_DARK, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s2, 0.80, 4.84, 5.55, 0.32, "Crisp lane lines, distant traffic cues, high edge contrast", size=11, color=SLATE)

    add_rect(s2, 6.83, 1.58, 5.85, 3.65, fill_color=BG_CARD, border_color=CRIMSON, border_pt=1.3)
    s2.shapes.add_picture(str(ASSETS / "real_fog_highway.jpg"), Inches(6.98), Inches(1.72), width=Inches(5.55), height=Inches(3.05))
    add_rect(s2, 6.98, 4.35, 2.2, 0.32, fill_color=CRIMSON, border_color=None)
    add_text(s2, 6.98, 4.35, 2.2, 0.32, "FOGGY CORRIDOR", size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s2, 6.98, 4.84, 5.55, 0.32, "Washed-out horizon, faint taillights, obscured road edges", size=11, color=SLATE)

    # 4 Concise Problem Cards below
    prob_cards = [
        ("Reduced Visibility", "Scattered light creates a bright veil over distant hazards."),
        ("Difficult Perception", "Lane markings, signs, and vehicles lose sharp contrast."),
        ("Uncertain Conditions", "Fog density shifts rapidly across highway micro-climates."),
        ("Coarse Weather Data", "City-wide weather forecasts lack per-road camera detail."),
    ]
    px = 0.65
    for title, desc in prob_cards:
        add_rect(s2, px, 5.42, 2.88, 1.42, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE)
        add_rect(s2, px + 0.16, 5.56, 0.45, 0.05, fill_color=CRIMSON, border_color=None, rounded=False)
        add_text(s2, px + 0.16, 5.68, 2.56, 0.30, title, size=13, color=WHITE, bold=True)
        add_text(s2, px + 0.16, 6.00, 2.56, 0.72, desc, size=10.5, color=SLATE)
        px += 3.05

    add_notes(
        s2,
        "Explains why highway fog is hazardous and why camera-level analysis solves a gap left by general weather forecasts.",
        "Atmospheric light scattering, contrast attenuation, localized micro-climate fog.",
        "As you can see in this side-by-side comparison, fog drastically reduces contrast and hides lane boundaries and vehicles ahead. Relying only on regional weather reports doesn't tell us the exact visibility on a specific stretch of highway. That gap is what our image-based analysis addresses."
    )

    # =========================================================================
    # SLIDE 3 — WHY THIS PROJECT MATTERS
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, 3, "03 // Motivation & Impact", "TURNING ROAD IMAGES INTO ACTIONABLE INSIGHTS.",
               "Bridging raw highway camera frames and structured visibility guidance through reproducible Computer Vision.")

    matters = [
        ("01", "Automated Image Analysis", "Extracts quantitative optical metrics directly from standard road photos without specialized LiDAR hardware.", CYAN),
        ("02", "Early Poor-Visibility Alerts", "Flags moderate and dense fog conditions consistently so drivers or operators receive timely caution cues.", AMBER),
        ("03", "Consistent Classification", "Replaces subjective human guesswork with deterministic feature thresholds learned by a Random Forest ensemble.", BLUE),
        ("04", "Safety-Oriented Guidance", "Maps predicted visibility tiers directly to speed, following-distance, and headlight recommendations.", EMERALD),
    ]
    positions = [(0.65, 1.65), (6.80, 1.65), (0.65, 3.85), (6.80, 3.85)]
    for (num, ttl, desc, col), (x, y) in zip(matters, positions):
        add_rect(s3, x, y, 5.88, 1.95, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_rect(s3, x + 0.22, y + 0.24, 0.56, 0.56, fill_color=BG_CARD_ALT, border_color=col, border_pt=1.2)
        add_text(s3, x + 0.22, y + 0.24, 0.56, 0.56, num, size=14, color=col, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)
        add_text(s3, x + 0.94, y + 0.24, 4.7, 0.35, ttl, size=16, color=WHITE, bold=True)
        add_text(s3, x + 0.94, y + 0.66, 4.7, 1.05, desc, size=12, color=SLATE)

    # Honest Prototype Disclaimer Box
    add_rect(s3, 0.65, 6.02, 12.03, 0.80, fill_color=RGBColor(24, 20, 16), border_color=AMBER, border_pt=1.0)
    add_text(s3, 0.85, 6.12, 11.6, 0.60,
             "PROTOTYPE SCOPE NOTE: This system is an academic decision-support prototype. It assists visibility awareness and does not claim to prevent accidents or replace certified automotive sensors or official meteorological warnings.",
             size=11, color=RGBColor(253, 230, 138))

    add_notes(
        s3,
        "Explains the practical value of image-based fog classification while maintaining strict engineering honesty.",
        "Decision-support prototype, deterministic CV features, non-certified scope.",
        "Why does this project matter? Using ordinary camera imagery, our pipeline automatically extracts visibility indicators and maps them to consistent safety alerts—such as using low-beam fog lamps and reducing speed. Importantly, we frame this honestly as a decision-support prototype rather than a certified vehicle safety system."
    )

    # =========================================================================
    # SLIDE 4 — PROJECT OBJECTIVES
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, 4, "04 // Project Objectives", "FIVE CORE ENGINEERING OBJECTIVES.",
               "Each objective maps directly to a verified module in our Python ML pipeline and browser web application.")

    objectives = [
        ("01", "Detect Fog\nfrom Imagery", "Process uploaded road photos and identify atmospheric haze presence.", CYAN),
        ("02", "Three-Tier\nClassification", "Categorize visibility cleanly into Clear, Moderate Fog, and Heavy Fog.", BLUE),
        ("03", "Extract CV\nFeatures", "Compute Brightness, Contrast, Saturation, Sobel Edges, and atmospheric cues.", VIOLET),
        ("04", "Visibility\nSafety Alerts", "Deliver speed, spacing, and lighting advice matched to fog severity.", AMBER),
        ("05", "Accessible\nWeb Platform", "Deploy zero-backend ML inference publicly via GitHub Pages.", EMERALD),
    ]
    ox = 0.65
    for num, ttl, desc, col in objectives:
        add_rect(s4, ox, 1.85, 2.26, 4.55, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_rect(s4, ox, 1.85, 2.26, 0.08, fill_color=col, border_color=None, rounded=False)
        circ = s4.shapes.add_shape(MSO_SHAPE.OVAL, Inches(ox + 0.73), Inches(2.22), Inches(0.80), Inches(0.80))
        circ.fill.solid()
        circ.fill.fore_color.rgb = BG_CARD_ALT
        circ.line.color.rgb = col
        circ.line.width = Pt(1.8)
        add_text(s4, ox + 0.73, 2.22, 0.80, 0.80, num, size=18, color=col, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)
        add_text(s4, ox + 0.16, 3.22, 1.94, 0.85, ttl, size=15, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_rect(s4, ox + 0.68, 4.18, 0.90, 0.03, fill_color=col, border_color=None, rounded=False)
        add_text(s4, ox + 0.18, 4.38, 1.90, 1.65, desc, size=11.5, color=SLATE, align=PP_ALIGN.CENTER)
        ox += 2.44

    add_notes(
        s4,
        "Summarizes the five core objectives of the AI-Based Fog Detection and Road Safety System.",
        "3-class taxonomy, feature engineering, safety telemetry, static web deployment.",
        "Our project is organized around five clear objectives: first, detecting fog directly from road images; second, classifying it into three severity levels; third, extracting interpretable Computer Vision features; fourth, generating road-safety guidance; and fifth, deploying the entire system as an accessible web application."
    )

    # =========================================================================
    # SLIDE 5 — PROPOSED SOLUTION
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, 5, "05 // Proposed Solution", "FROM IMAGE INPUT TO INTELLIGENT FOG CLASSIFICATION.",
               "An automated 6-stage pipeline connecting pixel-level image processing to Random Forest safety telemetry.")

    stages = [
        ("01", "Road Image\nUpload", "User uploads JPG/PNG or picks sample frame", CYAN),
        ("02", "Image\nPreprocessing", "Validate format & resize to 320×240 RGB", BLUE),
        ("03", "Feature\nExtraction", "Compute 8 CV & atmospheric metrics", VIOLET),
        ("04", "Random Forest\nClassifier", "75 tuned decision trees vote on class", BLUE),
        ("05", "Prediction &\nConfidence", "Output fog tier & class probabilities", EMERALD),
        ("06", "Road Safety\nGuidance", "Display speed, gap & headlight advice", AMBER),
    ]
    sx = 0.65
    for idx, (num, ttl, desc, col) in enumerate(stages):
        add_rect(s5, sx, 2.25, 1.76, 2.85, fill_color=BG_CARD, border_color=col, border_pt=1.2)
        add_text(s5, sx + 0.12, 2.40, 1.52, 0.28, f"STEP {num}", size=10, color=col, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
        add_text(s5, sx + 0.10, 2.82, 1.56, 0.80, ttl, size=13.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_rect(s5, sx + 0.38, 3.72, 1.00, 0.02, fill_color=BORDER_SUBTLE, border_color=None, rounded=False)
        add_text(s5, sx + 0.12, 3.88, 1.52, 1.05, desc, size=10.5, color=SLATE, align=PP_ALIGN.CENTER)
        if idx < len(stages) - 1:
            add_arrow_right(s5, sx + 1.80, 3.55, width=0.22, height=0.22, color=CYAN)
        sx += 2.05

    add_rect(s5, 0.65, 5.45, 12.03, 1.22, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE)
    add_text(s5, 0.88, 5.60, 11.5, 0.30, "KEY ARCHITECTURAL ADVANTAGE — ZERO-BACKEND PARITY", size=11, color=CYAN, bold=True, font_name=FONT_MONO)
    add_text(s5, 0.88, 5.92, 11.5, 0.60,
             "The exact same preprocessing and feature extraction mathematics run in both Python (OpenCV/NumPy training) and browser JavaScript (Canvas API inference), enabling instant predictions on GitHub Pages without a remote Python server.",
             size=12, color=SLATE)

    add_notes(
        s5,
        "Walks through the 6-stage horizontal data flow from user upload to safety guidance.",
        "End-to-end pipeline, Python-to-JavaScript parity, static deployment.",
        "This slide shows our complete end-to-end solution in six stages. Once a user uploads a road image, it is standardized to 320 by 240 pixels, converted into eight Computer Vision features, and passed to our trained 75-tree Random Forest classifier. The model outputs the fog category, vote confidence, and tailored road-safety guidance—all running directly in the browser."
    )

    # =========================================================================
    # SLIDE 6 — SYSTEM ARCHITECTURE
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, 6, "06 // Technical Architecture", "SYSTEM ARCHITECTURE & DATA FLOW.",
               "Modular separation between offline Python model training and client-side browser inference.")

    # Left/Top Training Pipeline Box
    add_rect(s6, 0.65, 1.62, 12.03, 1.50, fill_color=BG_CARD_ALT, border_color=VIOLET, border_pt=1.0)
    add_text(s6, 0.85, 1.72, 6.0, 0.28, "OFFLINE TRAINING & EXPORT LAYER (PYTHON / COLAB)", size=10, color=VIOLET, bold=True, font_name=FONT_MONO)
    train_nodes = [
        ("Labeled Dataset\n(360 Images)", "SHA-256 + dHash"),
        ("CV Extractor\n(src/features.py)", "8 Numerical Cues"),
        ("Random Forest\n(scikit-learn)", "5-Fold GridSearch"),
        ("JSON Exporter\n(rf_model.json)", "75 Trees (116.6 KB)"),
    ]
    tx = 0.85
    for idx, (n_t, n_s) in enumerate(train_nodes):
        add_rect(s6, tx, 2.08, 2.55, 0.86, fill_color=BG_CARD, border_color=VIOLET, border_pt=0.9)
        add_text(s6, tx + 0.10, 2.14, 2.35, 0.48, n_t, size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_text(s6, tx + 0.10, 2.64, 2.35, 0.24, n_s, size=9.5, color=SLATE, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
        if idx < 3:
            add_arrow_right(s6, tx + 2.63, 2.40, width=0.25, height=0.20, color=VIOLET)
        tx += 2.98

    # Downward connector from JSON Exporter to ML Classifier below
    down_arr = s6.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(10.85), Inches(3.16), Inches(0.26), Inches(0.32))
    down_arr.fill.solid()
    down_arr.fill.fore_color.rgb = CYAN
    down_arr.line.fill.background()

    # Main Inference Architecture Layer (6 core blocks in 2 rows of 3)
    add_rect(s6, 0.65, 3.55, 12.03, 3.25, fill_color=BG_CARD, border_color=CYAN, border_pt=1.2)
    add_text(s6, 0.85, 3.66, 7.0, 0.28, "ONLINE BROWSER INFERENCE LAYER (HTML / CSS / JS — GITHUB PAGES)", size=10, color=CYAN, bold=True, font_name=FONT_MONO)

    inf_blocks = [
        ("1. INPUT", "Road Image Upload\nor Sample Scene", CYAN),
        ("2. PREPROCESSING", "Validate, RGB Convert,\nResize 320×240", BLUE),
        ("3. FEATURE EXTRACTION", "Brightness, Contrast,\nSaturation, Edges +4", VIOLET),
        ("4. ML CLASSIFIER", "Browser Random Forest\n(75 Exported Trees)", CYAN),
        ("5. OUTPUT", "Clear / Moderate Fog /\nHeavy Fog + Confidence", EMERALD),
        ("6. USER INTERFACE", "Preview, CV Lenses &\nSafety Advisory HUD", AMBER),
    ]
    for idx, (hdr, body, col) in enumerate(inf_blocks):
        row = idx // 3
        col_i = idx % 3
        bx = 0.90 + col_i * 3.95
        by = 4.05 + row * 1.32
        add_rect(s6, bx, by, 3.50, 1.12, fill_color=BG_CARD_ALT, border_color=col, border_pt=1.1)
        add_text(s6, bx + 0.14, by + 0.10, 3.22, 0.26, hdr, size=10.5, color=col, bold=True, font_name=FONT_MONO)
        add_text(s6, bx + 0.14, by + 0.40, 3.22, 0.62, body, size=11.5, color=WHITE)
        if col_i < 2:
            add_arrow_right(s6, bx + 3.56, by + 0.45, width=0.30, height=0.22, color=CYAN)

    add_notes(
        s6,
        "Detailed system architecture separating Python model training from browser-side inference.",
        "Offline training vs online inference, JSON tree serialization, Canvas preprocessing.",
        "Technically, our architecture has two clean layers. Top layer: offline training in Python or Google Colab using scikit-learn, which exports our 75 decision trees to rf_model.json. Bottom layer: the live GitHub Pages website, which preprocesses uploaded images in JavaScript, extracts the exact same features, runs the exported Random Forest, and displays the safety HUD."
    )

    # =========================================================================
    # SLIDE 7 — DATASET AND CLASSIFICATION
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, 7, "07 // Supervised Dataset", "DATASET TAXONOMY & THREE VISIBILITY CLASSES.",
               "Supervised learning from 360 labeled road scenes (120 per class) synthesized with Koschmieder atmospheric scattering.")

    cats = [
        ("CLEAR ROAD", "clear_highway / real_clear", "Unobstructed visibility; crisp lane lines, high edge density, and low Dark Channel haze.", "real_clear_highway.jpg", EMERALD, "β ∈ [0.00, 0.42]  |  120 Images"),
        ("MODERATE FOG", "moderate_mist / partial haze", "Partially obscured distant objects; softened horizon contrast and elevated airlight.", "real_moderate_highway.jpg", AMBER, "β ∈ [0.48, 1.65]  |  120 Images"),
        ("HEAVY FOG", "heavy_dense / low visibility", "Significantly reduced visibility; dense atmospheric veil and sharp drop in edge density.", "real_fog_highway.jpg", CRIMSON, "β ∈ [1.60, 4.20]  |  120 Images"),
    ]
    cx = 0.65
    for label, sub, desc, img_name, col, meta in cats:
        add_rect(s7, cx, 1.62, 3.82, 4.35, fill_color=BG_CARD, border_color=col, border_pt=1.3)
        s7.shapes.add_picture(str(ASSETS / img_name), Inches(cx + 0.16), Inches(1.78), width=Inches(3.50), height=Inches(2.05))
        add_rect(s7, cx + 0.16, 3.96, 1.85, 0.32, fill_color=col, border_color=None)
        add_text(s7, cx + 0.16, 3.96, 1.85, 0.32, label, size=10.5, color=BG_DARK if col != CRIMSON else WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s7, cx + 0.16, 4.38, 3.50, 0.95, desc, size=11.5, color=SLATE)
        add_text(s7, cx + 0.16, 5.45, 3.50, 0.30, meta, size=10, color=col, bold=True, font_name=FONT_MONO)
        cx += 4.10

    add_rect(s7, 0.65, 6.14, 12.03, 0.72, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE)
    add_text(s7, 0.85, 6.24, 11.6, 0.52,
             "SUPERVISED DATA HYGIENE: Every image passes SHA-256 byte-duplicate checks and 64-bit perceptual dHash near-duplicate filtering before a stratified 70% / 15% / 15% (252 / 54 / 54) split.",
             size=11, color=WHITE)

    add_notes(
        s7,
        "Defines the three visibility categories and explains supervised labeling plus dataset hygiene.",
        "Supervised learning, Koschmieder scattering parameter beta, SHA-256 & dHash deduplication.",
        "Our supervised classifier learns from three balanced classes: Clear Road, Moderate Fog, and Heavy Fog. To ensure diverse, leakage-free training data, we generated 360 highway scenes using the physical Koschmieder scattering model with varied skies and camera exposure, then verified uniqueness using SHA-256 and perceptual dHash before splitting 70/15/15."
    )

    # =========================================================================
    # SLIDE 8 — IMAGE PROCESSING
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, 8, "08 // Image Processing", "TEACHING THE COMPUTER TO READ VISUAL CONDITIONS.",
               "Standardizing arbitrary uploaded photographs into deterministic 320×240 tensors prior to feature math.")

    # Left column: 5 Preprocessing Steps
    prep_steps = [
        ("1. Unicode-Safe Loading", "Reads image byte buffers reliably across local & browser environments."),
        ("2. Format Validation", "Rejects empty, corrupted, or non-image uploads gracefully."),
        ("3. Resolution Standardizing", "Bilinear resize to 320×240 ensures scale-invariant edge density."),
        ("4. Color-Space Conversion", "Splits into RGB, ITU-R BT.601 Luminance (Y), and HSV Saturation."),
        ("5. Tensor Preparation", "Normalizes float32 matrices for Sobel, Laplacian, and Dark Channel filters."),
    ]
    py = 1.62
    for ttl, dsc in prep_steps:
        add_rect(s8, 0.65, py, 5.10, 0.92, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_text(s8, 0.85, py + 0.10, 4.70, 0.28, ttl, size=12.5, color=CYAN, bold=True)
        add_text(s8, 0.85, py + 0.40, 4.70, 0.44, dsc, size=10.5, color=SLATE)
        py += 1.04

    # Right column: Real Before & After Transformation Strip
    add_rect(s8, 6.05, 1.62, 6.63, 5.10, fill_color=BG_CARD_ALT, border_color=CYAN, border_pt=1.0)
    add_text(s8, 6.25, 1.74, 6.2, 0.30, "LIVE PIPELINE VISUALIZATION (REAL OUTPUTS)", size=10.5, color=CYAN, bold=True, font_name=FONT_MONO)

    vis_tiles = [
        ("real_clear_resized.png", "1. Resized RGB (320×240)", 6.28, 2.15),
        ("real_clear_gray.png", "2. BT.601 Luminance (Gray)", 9.48, 2.15),
        ("real_clear_sobel.png", "3. Clear Sobel Edges (22.3%)", 6.28, 4.45),
        ("real_fog_sobel.png", "4. Foggy Sobel Edges (6.0%)", 9.48, 4.45),
    ]
    for fname, cap, vx, vy in vis_tiles:
        s8.shapes.add_picture(str(ASSETS / fname), Inches(vx), Inches(vy), width=Inches(2.95), height=Inches(1.82))
        add_text(s8, vx, vy + 1.86, 2.95, 0.28, cap, size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)

    add_notes(
        s8,
        "Explains the preprocessing pipeline and shows actual transformed images from our codebase.",
        "320x240 standardization, ITU-R BT.601 grayscale, Sobel gradient edge loss.",
        "Before any Machine Learning happens, our preprocessing pipeline validates the uploaded image, resizes it to a standard 320 by 240 RGB frame, and converts it into grayscale luminance and edge maps. On the right, you can see real outputs from our code: notice how crisp road edges drop dramatically when fog rolls in."
    )

    # =========================================================================
    # SLIDE 9 — FEATURE EXTRACTION
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, 9, "09 // Feature Engineering", "QUANTIFYING FOG THROUGH COMPUTER VISION FEATURES.",
               "Four core statistical cues plus four atmospheric scattering priors engineered for high Python ↔ JS parity.")

    core_cards = [
        ("1. BRIGHTNESS", "μ(Y) = mean(0.299R + 0.587G + 0.114B)", "Measures overall light intensity; fog scatters sky airlight, lifting mean luminance.", CYAN),
        ("2. CONTRAST", "σ(Y) = std(Y)", "Measures dark-to-light spread; dense fog compresses pixel dynamic range.", BLUE),
        ("3. SATURATION", "S = 255 · (max − min) / max", "Measures color purity; fog washes out vivid greens, asphalt, and road signs.", VIOLET),
        ("4. EDGE DENSITY", "mean( √(Gx² + Gy²) > 80 )", "Fraction of strong 3×3 Sobel edges; lane lines and trees fade under haze.", EMERALD),
    ]
    for idx, (ttl, eq, desc, col) in enumerate(core_cards):
        cx = 0.65 + (idx % 2) * 3.72
        cy = 1.58 + (idx // 2) * 2.02
        add_rect(s9, cx, cy, 3.54, 1.86, fill_color=BG_CARD, border_color=col, border_pt=1.1)
        add_text(s9, cx + 0.16, cy + 0.12, 3.22, 0.28, ttl, size=12, color=col, bold=True)
        add_rect(s9, cx + 0.16, cy + 0.44, 3.22, 0.36, fill_color=BG_DARK, border_color=BORDER_SUBTLE, border_pt=0.6)
        add_text(s9, cx + 0.22, cy + 0.44, 3.10, 0.36, eq, size=9, color=WHITE, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)
        add_text(s9, cx + 0.16, cy + 0.88, 3.22, 0.88, desc, size=10.5, color=SLATE)

    # Right Panel: Visual Evidence + Bonus 4 Atmospheric Features
    add_rect(s9, 8.15, 1.58, 4.53, 3.88, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE)
    s9.shapes.add_picture(str(ASSETS / "luminance_shift.png"), Inches(8.30), Inches(1.70), width=Inches(4.23), height=Inches(2.18))
    add_text(s9, 8.32, 3.96, 4.20, 0.26, "UPGRADE: +4 ATMOSPHERIC SCATTERING FEATURES", size=9.5, color=CYAN, bold=True, font_name=FONT_MONO)
    add_bullets(s9, 8.32, 4.24, 4.20, 1.15, [
        "Dark Channel Prior (7×7 min RGB)",
        "Color Attenuation Prior (V − S)",
        "Laplacian Variance & Local RMS Contrast",
    ], size=10, color=WHITE, space_after=4)

    # Disclaimer strip at bottom
    add_rect(s9, 0.65, 5.66, 12.03, 1.10, fill_color=BG_CARD, border_color=AMBER, border_pt=0.9)
    add_text(s9, 0.85, 5.76, 11.6, 0.90,
             "IMPORTANT INTERPRETATION NOTE: No single feature alone proves fog exists — overcast skies or bright sun glare can raise brightness without fog. Combining edge density, Dark Channel Prior, and local RMS contrast lets the Random Forest separate bright clear days from real haze.",
             size=11, color=RGBColor(253, 230, 138))

    add_notes(
        s9,
        "Explains the 4 core features mathematically plus our 4 atmospheric CV upgrades.",
        "BT.601 Luminance, Sobel Edge Density, Dark Channel Prior, Color Attenuation Prior.",
        "Here is the heart of our Computer Vision module. We extract the four core features—Brightness, Contrast, Saturation, and Sobel Edge Density—and upgraded the pipeline with four physics-based atmospheric cues including Dark Channel Prior and Color Attenuation. As the histogram shows, fog compresses brightness into a narrow bright peak while erasing sharp edges."
    )

    # =========================================================================
    # SLIDE 10 — MACHINE LEARNING ALGORITHM
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, 10, "10 // Machine Learning Model", "RANDOM FOREST CLASSIFIER.",
               "An ensemble of 75 decorrelated decision trees trained via supervised learning on tabular CV features.")

    # Left: Why Random Forest
    add_rect(s10, 0.65, 1.62, 5.30, 5.12, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_text(s10, 0.88, 1.80, 4.8, 0.32, "WHY RANDOM FOREST?", size=14, color=CYAN, bold=True)
    add_bullets(s10, 0.88, 2.22, 4.8, 4.3, [
        "Supervised Ensemble: Combines 75 decision trees trained on bootstrapped dataset subsets.",
        "Handles Non-Linear Boundaries: Captures interactions like high brightness + low edge density.",
        "Resists Overfitting: Averaging diverse trees stabilizes predictions on noisy lighting.",
        "Transparent Importance: Reveals which CV cues drive visibility decisions.",
        "Zero-Backend Export: Serializes cleanly to 116.6 KB JSON for browser JS execution.",
    ], size=12, color=SLATE, space_after=11)

    # Right: Decision Tree Ensemble Diagram
    add_rect(s10, 6.20, 1.62, 6.48, 5.12, fill_color=BG_CARD_ALT, border_color=CYAN, border_pt=1.0)
    add_text(s10, 6.40, 1.76, 6.0, 0.28, "ENSEMBLE INFERENCE ARCHITECTURE (75 TREES)", size=10.5, color=CYAN, bold=True, font_name=FONT_MONO)

    # Input Feature Box
    add_rect(s10, 6.50, 2.15, 5.88, 0.56, fill_color=BG_DARK, border_color=BLUE, border_pt=1.0)
    add_text(s10, 6.50, 2.15, 5.88, 0.56, "8-Feature Vector: [Brightness, Contrast, Sat, Edges, DarkCh, CAP, LapVar, LocalRMS]", size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)

    # 3 Mini Trees
    tree_xs = [6.50, 8.54, 10.58]
    tree_labels = ["Tree #1\nCAP ≤ 94.2?", "Tree #2\nDarkCh ≤ 131?", "Tree #75\nEdges ≤ 0.03?"]
    tree_votes = ["Vote:\nHeavy Fog", "Vote:\nHeavy Fog", "Vote:\nModerate"]
    tree_cols = [CRIMSON, CRIMSON, AMBER]
    for tx, tlbl, tvote, tcol in zip(tree_xs, tree_labels, tree_votes, tree_cols):
        add_rect(s10, tx, 2.95, 1.80, 1.85, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_text(s10, tx + 0.08, 3.04, 1.64, 0.52, tlbl, size=10, color=BLUE, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
        # Mini branch nodes
        add_rect(s10, tx + 0.16, 3.66, 0.65, 0.34, fill_color=BG_DARK, border_color=SLATE, border_pt=0.6)
        add_text(s10, tx + 0.16, 3.66, 0.65, 0.34, "≤", size=9, color=SLATE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_rect(s10, tx + 0.99, 3.66, 0.65, 0.34, fill_color=BG_DARK, border_color=SLATE, border_pt=0.6)
        add_text(s10, tx + 0.99, 3.66, 0.65, 0.34, ">", size=9, color=SLATE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_rect(s10, tx + 0.22, 4.14, 1.36, 0.50, fill_color=BG_DARK, border_color=tcol, border_pt=1.0)
        add_text(s10, tx + 0.22, 4.14, 1.36, 0.50, tvote, size=9.5, color=tcol, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        # Downward connector from tree to aggregation
        d_tr = s10.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(tx + 0.81), Inches(4.83), Inches(0.18), Inches(0.22))
        d_tr.fill.solid(); d_tr.fill.fore_color.rgb = CYAN; d_tr.line.fill.background()

    # Aggregation Box
    add_rect(s10, 6.50, 5.10, 5.88, 0.65, fill_color=BG_DARK, border_color=CYAN, border_pt=1.2)
    add_text(s10, 6.50, 5.10, 5.88, 0.65, "Probability Aggregation  (Mean Leaf Vote Across All 75 Trees)", size=11.5, color=CYAN, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    d_agg = s10.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(9.35), Inches(5.77), Inches(0.18), Inches(0.16))
    d_agg.fill.solid(); d_agg.fill.fore_color.rgb = CRIMSON; d_agg.line.fill.background()

    add_rect(s10, 7.60, 5.95, 3.68, 0.52, fill_color=CRIMSON, border_color=None)
    add_text(s10, 7.60, 5.95, 3.68, 0.52, "FINAL CLASS + MODEL CONFIDENCE", size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_notes(
        s10,
        "Explains how Random Forest works as a decision-tree ensemble on extracted image features.",
        "Bagging, decision tree splits, ensemble voting, predict_proba aggregation.",
        "Why did we choose a Random Forest classifier? Rather than relying on a single brittle threshold, Random Forest trains 75 independent decision trees on subsets of our eight features. Each tree votes on whether the scene is Clear, Moderate Fog, or Heavy Fog, and the averaged vote yields both a stable prediction and an interpretable confidence score."
    )

    # =========================================================================
    # SLIDE 11 — MODEL TRAINING PIPELINE
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, 11, "11 // Training Methodology", "LEAKAGE-FREE MODEL TRAINING PIPELINE.",
               "Verified reproducible workflow from raw labeled folders to held-out evaluation and model export.")

    pipe_steps = [
        ("01", "Dataset Scan & Dedup", "360 images scanned; SHA-256 & dHash check prevents near-duplicate leakage.", CYAN),
        ("02", "Feature Matrix Build", "Extract 8 deterministic CV features per image into dataset/features_extracted.csv.", BLUE),
        ("03", "Stratified 70/15/15 Split", "Train: 252 (70%)  |  Validation: 54 (15%)  |  Held-Out Test: 54 (15%).", VIOLET),
        ("04", "5-Fold GridSearchCV", "Tunes n_estimators=75, max_depth=12, class_weight='balanced' on macro F1.", BLUE),
        ("05", "Unbiased Test Evaluation", "Evaluated once on unseen 54-image test split; computes confusion matrix & recall.", EMERALD),
        ("06", "Dual Artifact Export", "Saves rf_model.pkl (Python CLI) and rf_model.json (GitHub Pages browser engine).", CYAN),
    ]
    for idx, (num, ttl, desc, col) in enumerate(pipe_steps):
        col_i = idx % 2
        row_i = idx // 2
        bx = 0.65 + col_i * 6.15
        by = 1.65 + row_i * 1.48
        add_rect(s11, bx, by, 5.88, 1.24, fill_color=BG_CARD, border_color=col, border_pt=1.1)
        add_rect(s11, bx + 0.18, by + 0.24, 0.62, 0.72, fill_color=BG_CARD_ALT, border_color=col, border_pt=1.0)
        add_text(s11, bx + 0.18, by + 0.24, 0.62, 0.72, num, size=16, color=col, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)
        add_text(s11, bx + 0.96, by + 0.18, 4.72, 0.30, ttl, size=14, color=WHITE, bold=True)
        add_text(s11, bx + 0.96, by + 0.52, 4.72, 0.60, desc, size=11, color=SLATE)

    add_rect(s11, 0.65, 6.14, 12.03, 0.68, fill_color=BG_CARD_ALT, border_color=EMERALD, border_pt=1.0)
    add_text(s11, 0.85, 6.24, 11.6, 0.48,
             "AUTOMATED PARITY VERIFICATION (pytest): All 3 automated tests pass, confirming exact numerical equivalence between scikit-learn predict_proba() and the exported JSON tree traversal.",
             size=11, color=EMERALD, bold=True)

    add_notes(
        s11,
        "Details our confirmed 70/15/15 training pipeline, hyperparameter search, and leakage prevention.",
        "Stratified split, data leakage prevention, GridSearchCV, pytest parity check.",
        "To evaluate the model fairly, we strictly isolate our 54-image test split from training and tuning. After deduplicating images, we split 70% train, 15% validation, and 15% test, tune hyperparameters via 5-fold Stratified GridSearchCV, and verify via pytest that our exported JSON model matches scikit-learn predictions."
    )

    # =========================================================================
    # SLIDE 12 — PREDICTION AND RESULTS
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, 12, "12 // Inference Demonstration", "REAL PREDICTION & FEATURE ANALYTICS OUTPUT.",
               "Actual verified model inference output on unseen sample heavy_dense.jpg (via src/predict.py & Browser Engine).")

    # Left: Input Image & Process Summary
    add_rect(s12, 0.65, 1.62, 5.10, 5.12, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_text(s12, 0.85, 1.76, 4.7, 0.28, "TEST INPUT: assets/samples/heavy_dense.jpg", size=10, color=CYAN, bold=True, font_name=FONT_MONO)
    s12.shapes.add_picture(str(ASSETS / "heavy_dense.jpg"), Inches(0.85), Inches(2.12), width=Inches(4.70), height=Inches(3.25))
    add_text(s12, 0.85, 5.52, 4.70, 1.05,
             "Pipeline Steps:\n1. Decode & resize to 320×240 RGB\n2. Extract 8 CV metrics\n3. Traverse 75 trees → Average leaf votes",
             size=11, color=SLATE)

    # Right: Prediction HUD Card
    add_rect(s12, 6.00, 1.62, 6.68, 5.12, fill_color=BG_CARD_ALT, border_color=CRIMSON, border_pt=1.5)
    add_rect(s12, 6.24, 1.84, 6.20, 1.10, fill_color=RGBColor(42, 14, 22), border_color=CRIMSON, border_pt=1.2)
    add_text(s12, 6.44, 1.94, 3.8, 0.24, "CRITICAL LOW VISIBILITY", size=9.5, color=CRIMSON, bold=True, font_name=FONT_MONO)
    add_text(s12, 6.44, 2.20, 3.8, 0.45, "HEAVY FOG", size=26, color=WHITE, bold=True)
    add_text(s12, 10.10, 1.98, 2.15, 0.42, "100.0%", size=24, color=CRIMSON, bold=True, align=PP_ALIGN.RIGHT, font_name=FONT_MONO)
    add_text(s12, 9.60, 2.44, 2.65, 0.30, "Model Tree-Vote Confidence*", size=9, color=SLATE, align=PP_ALIGN.RIGHT)

    # Real Extracted Feature Grid (4 Core + 2 Top Atmospheric)
    real_feats = [
        ("Brightness", "184.79", "High scattered veil"),
        ("Contrast (σ)", "25.67", "Compressed range"),
        ("Saturation", "18.80", "Desaturated colors"),
        ("Edge Density", "0.0189", "Only 1.89% strong edges"),
        ("Dark Channel", "176.27", "Dense airlight haze"),
        ("Color Atten (V-S)", "175.43", "Strong haze index"),
    ]
    for idx, (fn, fv, fhint) in enumerate(real_feats):
        fx = 6.24 + (idx % 2) * 3.16
        fy = 3.14 + (idx // 2) * 0.90
        add_rect(s12, fx, fy, 3.02, 0.78, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_text(s12, fx + 0.14, fy + 0.10, 1.65, 0.26, fn, size=10.5, color=SLATE)
        add_text(s12, fx + 1.75, fy + 0.08, 1.14, 0.30, fv, size=13, color=CYAN, bold=True, align=PP_ALIGN.RIGHT, font_name=FONT_MONO)
        add_text(s12, fx + 0.14, fy + 0.44, 2.74, 0.24, fhint, size=9, color=MUTED)

    add_text(s12, 6.24, 5.92, 6.20, 0.68,
             "*Confidence Note: 100.0% represents Random Forest ensemble tree consensus (all 75 trees voted Heavy Fog), not a calibrated real-world meteorological probability.",
             size=10, color=RGBColor(253, 230, 138))

    add_notes(
        s12,
        "Demonstrates a real verified prediction from our trained model on heavy_dense.jpg.",
        "Model confidence vs physical probability, feature interpretability.",
        "When we pass an unseen dense fog image through our trained model, here is the real output: Brightness is elevated at 184.79, Saturation drops to 18.80, and Edge Density falls below 1.9%. All 75 decision trees vote Heavy Fog. Importantly, we clarify that this percentage is ensemble tree consensus, not a physical weather probability."
    )

    # =========================================================================
    # SLIDE 13 — ROAD SAFETY ALERT SYSTEM
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_chrome(s13, 13, "13 // Road Safety Decision Support", "THREE-TIER ROAD SAFETY ALERT SYSTEM.",
               "Translating AI visibility classifications into clear, actionable driving precautions.")

    alerts = [
        ("CLEAR", "NOMINAL VISIBILITY", EMERALD, "Est. > 500 m", "Maintain normal posted speeds & safe spacing.", [
            "Follow standard highway speed limits.",
            "Keep windshield clean for optical clarity.",
            "Stay alert near bridges & valley corridors.",
        ]),
        ("MODERATE FOG", "REDUCED VISIBILITY CAUTION", AMBER, "Est. 150–400 m", "Reduce speed by 25–35% & widen gap.", [
            "Increase following distance to 4–5 seconds.",
            "Use low-beam headlights or front fog lamps.",
            "Avoid unnecessary overtaking or lane shifts.",
        ]),
        ("HEAVY FOG", "CRITICAL LOW VISIBILITY", CRIMSON, "Est. < 150 m", "Crawl speed; prepare safe pull-over.", [
            "Slow down significantly & maximize gap.",
            "Use low beams + front & rear fog lights.",
            "Track edge markings; never use high beams.",
            "Follow local traffic & weather advisories.",
        ]),
    ]
    ax = 0.65
    for tier, sub, col, vis, headline, recs in alerts:
        add_rect(s13, ax, 1.65, 3.82, 5.10, fill_color=BG_CARD, border_color=col, border_pt=1.5)
        add_rect(s13, ax, 1.65, 3.82, 0.85, fill_color=col, border_color=None)
        txt_col = BG_DARK if col != CRIMSON else WHITE
        add_text(s13, ax + 0.16, 1.72, 3.50, 0.36, tier, size=18, color=txt_col, bold=True)
        add_text(s13, ax + 0.16, 2.10, 3.50, 0.26, sub, size=9.5, color=txt_col, bold=True, font_name=FONT_MONO)

        add_rect(s13, ax + 0.20, 2.68, 3.42, 0.42, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE)
        add_text(s13, ax + 0.30, 2.68, 3.22, 0.42, f"Visibility: {vis}", size=10.5, color=col, bold=True, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)

        add_text(s13, ax + 0.20, 3.24, 3.42, 0.56, headline, size=12, color=WHITE, bold=True)
        add_bullets(s13, ax + 0.20, 3.92, 3.42, 2.65, recs, size=11, color=SLATE, space_after=8)
        ax += 4.10

    add_notes(
        s13,
        "Showcases the three color-coded severity states and safety guidance generated by the dashboard.",
        "Severity tiers, low-beam vs high-beam scattering, safe following distance.",
        "Classification alone isn't enough without clear action. Our safety engine maps each prediction into three intuitive alert states: green for Clear, amber Caution for Moderate Fog, and red Critical Warning for Heavy Fog—reminding drivers to reduce speed, widen gaps, avoid high beams, and follow official advisories."
    )

    # =========================================================================
    # SLIDE 14 — WEB APPLICATION INTERFACE
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_chrome(s14, 14, "14 // Deployed Web Dashboard", "FOGGUARD AI — INTERACTIVE WEB INTERFACE.",
               "Verified client-side dashboard live on GitHub Pages (HTML5 / CSS3 / Modular ES6 JavaScript).")

    # Simulated Browser Window Mockup matching our real index.html
    add_rect(s14, 0.65, 1.58, 12.03, 5.20, fill_color=RGBColor(4, 8, 17), border_color=CYAN, border_pt=1.3)
    # Browser Top Bar
    add_rect(s14, 0.65, 1.58, 12.03, 0.42, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE, rounded=False)
    for idx, c in enumerate([CRIMSON, AMBER, EMERALD]):
        dot = s14.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.85 + idx * 0.22), Inches(1.72), Inches(0.13), Inches(0.13))
        dot.fill.solid(); dot.fill.fore_color.rgb = c; dot.line.fill.background()
    add_text(s14, 1.65, 1.64, 8.2, 0.28, "https://nandanipreyashi.github.io/AI-Fog-Detection-Road-Safety/", size=9.5, color=SLATE, font_name=FONT_MONO)
    add_text(s14, 9.80, 1.64, 2.70, 0.28, "● RF Online • 75 Trees", size=9.5, color=EMERALD, bold=True, align=PP_ALIGN.RIGHT, font_name=FONT_MONO)

    # Left Mockup Pane: Upload + CV Inspector Canvas
    add_rect(s14, 0.90, 2.16, 5.65, 4.42, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_rect(s14, 1.08, 2.30, 5.29, 0.62, fill_color=BG_DARK, border_color=CYAN, border_pt=0.8)
    add_text(s14, 1.08, 2.30, 5.29, 0.62, "Drag & Drop Road Image or Choose 1-Click Sample Scene", size=10.5, color=CYAN, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    # Lens tabs
    lenses = ["Original RGB", "Sobel Edges", "Dark Channel", "Histogram"]
    lx = 1.08
    for i, ln in enumerate(lenses):
        add_rect(s14, lx, 3.04, 1.24, 0.28, fill_color=BG_CARD_ALT if i == 1 else BG_DARK, border_color=CYAN if i == 1 else BORDER_SUBTLE, border_pt=0.8)
        add_text(s14, lx, 3.04, 1.24, 0.28, ln, size=8.5, color=CYAN if i == 1 else SLATE, bold=(i == 1), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        lx += 1.34
    s14.shapes.add_picture(str(ASSETS / "real_fog_sobel.png"), Inches(1.08), Inches(3.44), width=Inches(5.29), height=Inches(2.96))

    # Right Mockup Pane: Safety HUD + Features + Fog Lab Callout
    add_rect(s14, 6.75, 2.16, 5.68, 4.42, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
    add_rect(s14, 6.94, 2.30, 5.30, 0.88, fill_color=RGBColor(42, 14, 22), border_color=CRIMSON, border_pt=1.0)
    add_text(s14, 7.10, 2.38, 3.4, 0.22, "CRITICAL LOW VISIBILITY", size=8.5, color=CRIMSON, bold=True, font_name=FONT_MONO)
    add_text(s14, 7.10, 2.62, 3.6, 0.42, "Heavy Fog  |  100.0%", size=18, color=WHITE, bold=True)
    gauge_ring = s14.shapes.add_shape(MSO_SHAPE.DONUT, Inches(11.35), Inches(2.40), Inches(0.68), Inches(0.68))
    gauge_ring.fill.solid(); gauge_ring.fill.fore_color.rgb = CRIMSON; gauge_ring.line.fill.background()

    # Feature Cards inside Mockup
    add_text(s14, 6.94, 3.30, 5.3, 0.26, "EXTRACTED TELEMETRY & VERIFIED CAPABILITIES", size=9, color=BLUE, bold=True, font_name=FONT_MONO)
    ui_feats = [
        "✓ Drag-and-drop & 9 curated 1-click dataset scenes",
        "✓ 4-Lens Live Inspector (RGB, Sobel, Dark Channel, Histogram)",
        "✓ Interactive Koschmieder Fog Simulator Lab (live β slider)",
        "✓ Persistent Browser History (localStorage + CSV Export)",
        "✓ Dedicated Technical Theory & SVG Architecture page (about.html)",
    ]
    add_bullets(s14, 6.94, 3.64, 5.30, 2.70, ui_feats, size=11, color=WHITE, space_after=9)

    add_notes(
        s14,
        "Presents our actual verified web dashboard interface deployed on GitHub Pages.",
        "Zero-backend inference, 4-lens CV inspector, Koschmieder live simulator lab.",
        "Here is our live FogGuard AI dashboard, deployed publicly on GitHub Pages. Users can drag and drop any image or test nine built-in road scenes, switch between Original, Sobel Edge, Dark Channel Haze, and Histogram lenses, log history with CSV export, and even drag our interactive Koschmieder fog slider to watch predictions change live."
    )

    # =========================================================================
    # SLIDE 15 — TECHNOLOGY STACK
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_chrome(s15, 15, "15 // Engineering Stack", "TECHNOLOGY STACK & TOOLS.",
               "Combining Python data science with modern static web engineering for seamless public deployment.")

    stack = [
        ("PROGRAMMING", "Python 3.12 & ES6 JavaScript", "Core pipeline development, numerical algorithms, and client-side runtime.", CYAN),
        ("IMAGE PROCESSING", "OpenCV & NumPy + Canvas API", "Decoding, 320×240 resizing, Sobel edges, Laplacian & Dark Channel filters.", BLUE),
        ("DATA ANALYSIS", "Pandas, Matplotlib & Seaborn", "Dataset organization, deduplication metadata, confusion matrix & feature plots.", VIOLET),
        ("MACHINE LEARNING", "Scikit-learn & Random Forest", "Stratified splitting, 5-fold GridSearchCV, 6-model benchmark & joblib.", EMERALD),
        ("FRONTEND UI", "HTML5, CSS3 & Responsive HUD", "Glassmorphic dark-navy UI, SVG gauges, interactive sliders & localStorage.", AMBER),
        ("DEV & DEPLOYMENT", "Google Colab, GitHub & Pages", "Reproducible cloud notebook, 65+ commits, pytest suite & static hosting.", CYAN),
    ]
    for idx, (cat, tools, desc, col) in enumerate(stack):
        bx = 0.65 + (idx % 3) * 4.10
        by = 1.65 + (idx // 3) * 2.58
        add_rect(s15, bx, by, 3.82, 2.34, fill_color=BG_CARD, border_color=col, border_pt=1.1)
        add_rect(s15, bx + 0.20, by + 0.20, 1.85, 0.28, fill_color=BG_CARD_ALT, border_color=col, border_pt=0.8)
        add_text(s15, bx + 0.20, by + 0.20, 1.85, 0.28, cat, size=9, color=col, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)
        add_text(s15, bx + 0.20, by + 0.66, 3.42, 0.55, tools, size=14.5, color=WHITE, bold=True)
        add_text(s15, bx + 0.20, by + 1.28, 3.42, 0.88, desc, size=11, color=SLATE)

    add_notes(
        s15,
        "Groups every technology used across ML, Computer Vision, Frontend, and Deployment.",
        "Python, OpenCV, Scikit-learn, HTML/CSS/JS, Google Colab, GitHub Pages.",
        "Our technology stack spans the complete lifecycle: Python 3.12, OpenCV, NumPy, Pandas, and Scikit-learn power data preparation and Random Forest training; Matplotlib and Seaborn generate analytics; HTML5, CSS3, and modular JavaScript run the live dashboard; and Google Colab plus GitHub Pages handle reproducibility and public hosting."
    )

    # =========================================================================
    # SLIDE 16 — MODEL EVALUATION
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_chrome(s16, 16, "16 // Empirical Evaluation", "MODEL EVALUATION & HEAVY FOG RECALL.",
               "Unbiased evaluation on held-out test set (n = 54) prioritizing safety-critical Heavy Fog detection.")

    # Top KPI Strip
    kpis = [
        ("92.59%", "Held-Out Test Accuracy", CYAN),
        ("92.68%", "Macro F1-Score", BLUE),
        ("88.89%", "Heavy Fog Recall (Test)", EMERALD),
        ("0 Errors", "Heavy Fog → Clear Misclassified", EMERALD),
    ]
    kx = 0.65
    for val, lbl, col in kpis:
        add_rect(s16, kx, 1.56, 2.86, 1.02, fill_color=BG_CARD, border_color=col, border_pt=1.1)
        add_text(s16, kx + 0.14, 1.64, 2.58, 0.48, val, size=22, color=col, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
        add_text(s16, kx + 0.14, 2.16, 2.58, 0.30, lbl, size=10, color=SLATE, align=PP_ALIGN.CENTER)
        kx += 3.05

    # Real Confusion Matrix & Model Comparison Charts
    add_rect(s16, 0.65, 2.76, 5.88, 4.05, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE)
    s16.shapes.add_picture(str(ASSETS / "confusion_matrix.png"), Inches(0.82), Inches(2.86), width=Inches(5.54), height=Inches(3.48))
    add_text(s16, 0.82, 6.42, 5.54, 0.30, "Zero critical false negatives between Heavy Fog and Clear Road", size=10, color=SLATE, align=PP_ALIGN.CENTER)

    add_rect(s16, 6.80, 2.76, 5.88, 4.05, fill_color=BG_CARD_ALT, border_color=BORDER_SUBTLE)
    s16.shapes.add_picture(str(ASSETS / "model_comparison.png"), Inches(6.97), Inches(2.86), width=Inches(5.54), height=Inches(3.48))
    add_text(s16, 6.97, 6.42, 5.54, 0.30, "6-classifier validation benchmark (Val Heavy Fog Recall: 94.4%)", size=10, color=SLATE, align=PP_ALIGN.CENTER)

    add_notes(
        s16,
        "Reports our actual verified test metrics, confusion matrix, and classifier comparison.",
        "Accuracy, Precision, Recall, F1-score, Confusion Matrix, safety cost of false negatives.",
        "In a road-safety application, accuracy alone isn't enough—missing a Heavy Fog condition is dangerous, so Heavy Fog Recall is critical. On our unseen 54-image test set, Random Forest achieved 92.59% accuracy, 92.68% Macro F1, and 88.89% Heavy Fog Recall—with zero Heavy Fog scenes misclassified as Clear Road."
    )

    # =========================================================================
    # SLIDE 17 — LIMITATIONS
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_chrome(s17, 17, "17 // Critical Limitations", "HONEST ENGINEERING CONSTRAINTS.",
               "Understanding failure modes and domain boundaries is essential for responsible AI engineering.")

    limits = [
        ("01  Image Quality Sensitivity", "Compression artifacts, lens dirt, or motion blur reduce Laplacian sharpness and distort edge density."),
        ("02  Lighting & Shadow Effects", "Harsh shadows, twilight, or oncoming headlights shift brightness and contrast independently of fog."),
        ("03  Camera Hardware Variance", "Different dashcam sensors apply varying auto-exposure, gamma curves, and color saturation."),
        ("04  Synthetic Domain Gap", "Current training uses Koschmieder-synthesized highway scenes and needs real-world dashcam fine-tuning."),
        ("05  Discrete 3-Class Granularity", "Three qualitative categories cannot replace calibrated optical visibility distance in meters."),
        ("06  Not Certified Safety Hardware", "Prototype decision-support tool only; must never replace ADAS sensors or official weather alerts."),
    ]
    for idx, (ttl, dsc) in enumerate(limits):
        lx = 0.65 + (idx % 2) * 6.15
        ly = 1.65 + (idx // 2) * 1.72
        add_rect(s17, lx, ly, 5.88, 1.50, fill_color=BG_CARD, border_color=AMBER, border_pt=0.9)
        add_text(s17, lx + 0.20, ly + 0.16, 5.48, 0.34, ttl, size=13.5, color=AMBER, bold=True)
        add_text(s17, lx + 0.20, ly + 0.56, 5.48, 0.80, dsc, size=11.5, color=SLATE)

    add_notes(
        s17,
        "Candidly discusses technical limitations to show scientific maturity in front of examiners.",
        "Domain gap, sensor variance, lighting confounders, decision-support boundary.",
        "Every responsible AI project must clearly state its limitations. Our model can be influenced by camera auto-exposure, motion blur, or night glare, and was trained on physically synthesized highway scenes rather than large real-world dashcam corpora. Finally, a three-class prediction is an indicator, not a certified meter-level visibility sensor."
    )

    # =========================================================================
    # SLIDE 18 — FUTURE SCOPE
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    add_chrome(s18, 18, "18 // Future Roadmap", "FUTURE ENHANCEMENTS & SCALABILITY.",
               "Planned engineering upgrades to evolve FogGuard AI from a static prototype into real-world ITS telemetry.")

    roadmap = [
        ("PHASE 1", "Real-Time Camera Feed", "Connect live roadside CCTV or dashcam feeds via WebRTC for continuous monitoring.", CYAN),
        ("PHASE 2", "Video Stream Analysis", "Smooth frame-to-frame predictions across time to eliminate single-frame flicker.", BLUE),
        ("PHASE 3", "Weather API Fusion", "Cross-verify visual predictions against OpenWeatherMap / METAR humidity & visibility data.", VIOLET),
        ("PHASE 4", "Deep CNN Benchmarking", "Compare our Random Forest baseline against MobileNet/ResNet models on DAWN dataset.", EMERALD),
        ("PHASE 5", "Geo-Location Advisories", "Display corridor-specific fog alerts mapped to highway GPS coordinates.", AMBER),
        ("PHASE 6", "ITS Integration", "Feed anonymized visibility scores into smart highway variable-message signs.", CYAN),
    ]
    for idx, (ph, ttl, dsc, col) in enumerate(roadmap):
        rx = 0.65 + (idx % 3) * 4.10
        ry = 1.65 + (idx // 3) * 2.58
        add_rect(s18, rx, ry, 3.82, 2.34, fill_color=BG_CARD, border_color=col, border_pt=1.1)
        add_text(s18, rx + 0.20, ry + 0.18, 1.5, 0.28, ph, size=10, color=col, bold=True, font_name=FONT_MONO)
        add_text(s18, rx + 0.20, ry + 0.54, 3.42, 0.42, ttl, size=14.5, color=WHITE, bold=True)
        add_rect(s18, rx + 0.20, ry + 1.04, 1.2, 0.03, fill_color=col, border_color=None, rounded=False)
        add_text(s18, rx + 0.20, ry + 1.22, 3.42, 0.95, dsc, size=11, color=SLATE)

    add_notes(
        s18,
        "Outlines six clear future enhancements clearly labeled as planned/future work.",
        "WebRTC video, temporal smoothing, meteorological API fusion, CNN comparison.",
        "Looking ahead, we have mapped a clear six-step roadmap: adding live camera and video stream analysis, fusing meteorological weather APIs, benchmarking deep CNNs on real-world fog datasets like DAWN, and ultimately supporting location-aware intelligent transportation advisories."
    )

    # =========================================================================
    # SLIDE 19 — CONCLUSION
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    add_chrome(s19, 19, "19 // Conclusion", "MAKING ROAD VISIBILITY INTELLIGIBLE.",
               "Uniting Computer Vision, supervised Machine Learning, and static web deployment in one cohesive system.")

    conclusions = [
        ("End-to-End AI Prototype", "Successfully detects and classifies road fog into Clear, Moderate, and Heavy Fog."),
        ("Interpretable CV Pipeline", "Extracts 8 physically meaningful features with visual Sobel & Dark Channel overlays."),
        ("Verified ML Performance", "Tuned Random Forest reaches 92.59% test accuracy with zero Heavy-to-Clear misses."),
        ("Accessible Deployment", "Runs 100% client-side in JavaScript via exported JSON trees on GitHub Pages."),
        ("Practical Road Safety Focus", "Pairs predictions with clear, honest visibility guidance for highway awareness."),
    ]
    cy = 1.68
    for ttl, desc in conclusions:
        add_rect(s19, 0.65, cy, 12.03, 0.86, fill_color=BG_CARD, border_color=BORDER_SUBTLE)
        add_rect(s19, 0.65, cy, 0.09, 0.86, fill_color=CYAN, border_color=None, rounded=False)
        add_text(s19, 0.95, cy + 0.14, 3.55, 0.56, ttl, size=13.5, color=CYAN, bold=True, valign=MSO_ANCHOR.MIDDLE)
        add_text(s19, 4.65, cy + 0.14, 7.80, 0.56, desc, size=12.5, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
        cy += 1.00

    add_notes(
        s19,
        "Summarizes the key achievements and engineering takeaways of the project.",
        "Interpretable CV + Random Forest, zero-backend deployment, honest safety focus.",
        "To conclude, FogGuard AI demonstrates that combining interpretable Computer Vision features with a tuned Random Forest classifier can make road visibility assessment both automated and accessible. With 92.59% test accuracy and zero-backend GitHub Pages deployment, it provides a strong foundation for future intelligent transportation safety tools."
    )

    # =========================================================================
    # SLIDE 20 — THANK YOU
    # =========================================================================
    s20 = prs.slides.add_slide(blank)
    set_bg(s20, BG_DARK)
    s20.shapes.add_picture(str(ASSETS / "hero_fog_highway.jpg"), Inches(0), Inches(0), width=SLIDE_W, height=SLIDE_H)
    scrim20 = s20.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, SLIDE_H)
    scrim20.fill.solid()
    scrim20.fill.fore_color.rgb = RGBColor(5, 9, 18)
    scrim20.line.fill.background()
    sf20 = scrim20.fill._xPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}solidFill")
    sf20[0].append(parse_xml(f'<a:alpha {nsdecls("a")} val="76000"/>'))

    add_text(s20, 1.0, 1.90, 11.333, 0.95, "THANK YOU", size=52, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s20, 1.0, 2.95, 11.333, 0.55, "Team CHICAGO777", size=24, color=CYAN, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
    add_rect(s20, 5.16, 3.68, 3.0, 0.04, fill_color=CYAN, border_color=None, rounded=False)
    add_text(s20, 1.2, 3.92, 10.933, 0.65, "“From Visual Intelligence to Safer Road Decisions.”", size=20, color=SLATE, italic=True, align=PP_ALIGN.CENTER)

    add_rect(s20, 2.65, 4.95, 8.03, 1.15, fill_color=BG_CARD, border_color=CYAN, border_pt=1.0)
    add_text(s20, 2.85, 5.08, 7.63, 0.38, "GitHub Repo: github.com/nandanipreyashi/AI-Fog-Detection-Road-Safety", size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
    add_text(s20, 2.85, 5.50, 7.63, 0.38, "Live Demo: nandanipreyashi.github.io/AI-Fog-Detection-Road-Safety/", size=12, color=CYAN, align=PP_ALIGN.CENTER, font_name=FONT_MONO)

    add_notes(
        s20,
        "Closing thank-you slide inviting questions from the faculty and panel.",
        "Project URLs, Team CHICAGO777.",
        "Thank you for your time and attention! We are Team CHICAGO777, and our project code and live interactive demo are publicly available on GitHub Pages. We would now be happy to answer any questions or give a live walkthrough of the system."
    )

    prs.save(str(OUTPUT_PPTX))
    print(f"Saved 20-slide presentation to {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_deck()
