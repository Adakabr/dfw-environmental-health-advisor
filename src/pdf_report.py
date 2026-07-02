# pdf_report.py
# Generates a one-page PDF assessment report from session data.
# Called only by app.py — the terminal version (src/main.py) is unaffected.
#
# Requires: reportlab (pip install reportlab)

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)
import io


# ---------------------------------------------------------------------------
# Internal style factory
# ---------------------------------------------------------------------------

def _build_styles():
    base = getSampleStyleSheet()

    title = ParagraphStyle(
        "ReportTitle",
        parent=base["Normal"],
        fontName="Helvetica-Bold",
        fontSize=15,
        textColor=HexColor("#1a1a2e"),
        spaceAfter=3,
    )
    subtitle = ParagraphStyle(
        "ReportSubtitle",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=9,
        textColor=HexColor("#555555"),
        spaceAfter=2,
    )
    section = ParagraphStyle(
        "Section",
        parent=base["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=HexColor("#2b6cb0"),
        spaceBefore=12,
        spaceAfter=4,
    )
    body = ParagraphStyle(
        "Body",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        spaceAfter=3,
    )
    bold = ParagraphStyle(
        "Bold",
        parent=base["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        spaceAfter=3,
    )
    small = ParagraphStyle(
        "Small",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        textColor=HexColor("#666666"),
        leading=11,
        spaceAfter=2,
    )
    return title, subtitle, section, body, bold, small


def _row_table(data, col_widths):
    """Build a two-column label/value table with alternating row shading."""
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("FONTNAME",     (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",     (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE",     (0, 0), (-1, -1), 9),
        ("TEXTCOLOR",    (0, 0), (-1, -1), HexColor("#1a1a2e")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [HexColor("#f8f9fa"), white]),
        ("GRID",         (0, 0), (-1, -1), 0.4, HexColor("#dee2e6")),
        ("LEFTPADDING",  (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
    ]))
    return t


# ---------------------------------------------------------------------------
# Public function
# ---------------------------------------------------------------------------

def generate_pdf(session_data, recommendation):
    """
    Generate a PDF assessment report.

    Parameters:
        session_data (dict): The complete session dict assembled by app.py.
        recommendation (dict): The recommendation dict from get_recommendation().

    Returns:
        bytes: PDF file content, or None if generation fails.
    """
    try:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.85 * inch,
            leftMargin=0.85 * inch,
            topMargin=0.85 * inch,
            bottomMargin=0.75 * inch,
        )

        title_s, subtitle_s, section_s, body_s, bold_s, small_s = _build_styles()

        # Content width: 8.5 - 2*0.85 = 6.8 inches
        col_label = 1.9 * inch
        col_value = 4.9 * inch

        ts = session_data["timestamp"].strftime("%B %d, %Y at %I:%M %p")
        lat = session_data.get("latitude", "")
        lon = session_data.get("longitude", "")
        coord_str = (
            f"{lat:.4f}° N, {abs(lon):.4f}° W"
            if isinstance(lat, float) and isinstance(lon, float)
            else ""
        )

        story = []

        # ── Title block ──────────────────────────────────────────────────
        story.append(Paragraph("DFW Environmental Health Risk Advisor", title_s))
        story.append(Paragraph("Environmental Health Assessment Report", subtitle_s))
        story.append(Paragraph(f"Generated: {ts}", subtitle_s))
        story.append(HRFlowable(
            width="100%", thickness=1.2,
            color=HexColor("#2b6cb0"), spaceAfter=8,
        ))

        # ── Location ─────────────────────────────────────────────────────
        story.append(Paragraph("Location", section_s))
        story.append(_row_table([
            ["Location",     session_data.get("location_name", "")],
            ["Coordinates",  coord_str],
            ["Input entered", session_data.get("location_raw", "")],
        ], [col_label, col_value]))

        # ── Air Quality ──────────────────────────────────────────────────
        story.append(Paragraph("Air Quality", section_s))
        story.append(_row_table([
            ["AQI Value",          str(session_data.get("aqi_value", ""))],
            ["AQI Category",       session_data.get("aqi_category", "")],
            ["Dominant Pollutant", session_data.get("dominant_pollutant", "")],
            ["Data Source",        session_data.get("air_quality_source", "")],
        ], [col_label, col_value]))

        # ── Heat Conditions ──────────────────────────────────────────────
        story.append(Paragraph("Heat Conditions", section_s))
        story.append(_row_table([
            ["Temperature",       f"{session_data.get('temperature_f', '')}°F"],
            ["Relative Humidity", f"{session_data.get('relative_humidity', '')}%"],
            ["Heat Index",        f"{session_data.get('heat_index_f', '')}°F"],
            ["Heat Risk",         session_data.get("heat_risk", "")],
        ], [col_label, col_value]))

        # ── Risk Assessment ──────────────────────────────────────────────
        story.append(Paragraph("Risk Assessment", section_s))
        story.append(_row_table([
            ["Compound Risk",         session_data.get("environmental_compound_risk", "")],
            ["Personalized Caution",  session_data.get("personalized_caution", "")],
        ], [col_label, col_value]))
        story.append(Paragraph(
            "Environmental Compound Risk is a project-defined index based on AQI category "
            "and heat index. It is not an official EPA, NWS, NOAA, or CDC regulatory index.",
            small_s,
        ))

        # ── Your Profile ─────────────────────────────────────────────────
        story.append(Paragraph("Your Profile", section_s))
        story.append(_row_table([
            ["Health Profile",    session_data.get("health_label", "")],
            ["Planned Activity",  session_data.get("activity_label", "")],
        ], [col_label, col_value]))

        # ── Recommendation ───────────────────────────────────────────────
        tier_title = recommendation.get("tier_title", session_data.get("tier_title", ""))
        story.append(Paragraph(f"Recommendation — {tier_title}", section_s))
        story.append(Paragraph(recommendation.get("base_message", ""), body_s))
        story.append(Paragraph(
            f"Health note: {recommendation.get('health_context', '')}", body_s
        ))
        story.append(Paragraph(
            f"Activity guidance: {recommendation.get('activity_guidance', '')}", body_s
        ))

        # ── Disclaimer ───────────────────────────────────────────────────
        story.append(Spacer(1, 0.18 * inch))
        story.append(HRFlowable(
            width="100%", thickness=0.5,
            color=HexColor("#cccccc"), spaceAfter=5,
        ))
        story.append(Paragraph(
            "Disclaimer: This report is for educational and demonstration purposes only. "
            "It is not medical advice and is not an official EPA, NWS, NOAA, or CDC "
            "warning product. During emergencies or severe weather events, consult official "
            "sources such as AirNow (airnow.gov) and NWS (weather.gov).",
            small_s,
        ))

        doc.build(story)
        buffer.seek(0)
        return buffer.read()

    except Exception:
        return None
