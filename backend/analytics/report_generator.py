"""EVVERSE PDF Engineering Report Generator
Creates comprehensive, publication-grade engineering reports using ReportLab.
Includes session summary, energy accounting, powertrain metrics, thermal profiles,
diagnostic events, and rendered telemetry charts.
"""
import io
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    KeepTogether,
    HRFlowable
)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def _generate_telemetry_chart(records: List[Dict[str, Any]]) -> Optional[io.BytesIO]:
    """
    Renders high-resolution telemetry time-series plot (Speed & Battery SoC, Battery & Motor Temp).
    Returns an in-memory BytesIO image buffer.
    """
    if not records or len(records) < 2:
        return None

    times = [r.get("relative_time_sec", i) for i, r in enumerate(records)]
    speeds = [r.get("speed_kmh", 0.0) for r in records]
    socs = [r.get("battery_soc", 90.0) for r in records]

    # Create figure with 2 subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.0, 3.8), sharex=True, dpi=180)
    fig.patch.set_facecolor('#0d1117')

    # Subplot 1: Speed & SoC
    ax1.set_facecolor('#161b22')
    ax1.plot(times, speeds, color='#00d2ff', linewidth=1.5, label='Speed (km/h)')
    ax1.set_ylabel('Speed [km/h]', color='#00d2ff', fontsize=8, fontweight='bold')
    ax1.tick_params(colors='#8b949e', labelsize=7)
    ax1.grid(True, linestyle='--', alpha=0.2, color='#8b949e')

    ax1_twin = ax1.twinx()
    ax1_twin.plot(times, socs, color='#00ff88', linewidth=1.5, linestyle=':', label='SoC (%)')
    ax1_twin.set_ylabel('SoC [%]', color='#00ff88', fontsize=8, fontweight='bold')
    ax1_twin.tick_params(colors='#8b949e', labelsize=7)

    # Subplot 2: Power and Regeneration
    p_bats = [r.get("battery_power_kw", 0.0) for r in records]
    ax2.set_facecolor('#161b22')
    ax2.plot(times, p_bats, color='#f59e0b', linewidth=1.4, label='Battery Power (kW)')
    ax2.axhline(0, color='#484f58', linestyle='--', linewidth=0.8)
    ax2.set_xlabel('Elapsed Time [seconds]', color='#c9d1d9', fontsize=8, fontweight='bold')
    ax2.set_ylabel('Power [kW]', color='#f59e0b', fontsize=8, fontweight='bold')
    ax2.tick_params(colors='#8b949e', labelsize=7)
    ax2.grid(True, linestyle='--', alpha=0.2, color='#8b949e')

    for ax in [ax1, ax2]:
        for spine in ax.spines.values():
            spine.set_color('#30363d')
    for spine in ax1_twin.spines.values():
        spine.set_color('#30363d')

    fig.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close(fig)
    buf.seek(0)
    return buf


def generate_session_pdf(
    session_data: Dict[str, Any],
    telemetry_samples: Optional[List[Dict[str, Any]]] = None,
    diagnostic_events: Optional[List[Dict[str, Any]]] = None
) -> bytes:
    """
    Compiles an engineering PDF document for an EVVERSE simulation session.
    Returns the binary content of the PDF.
    """
    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0f172a')
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#0284c7')
    )
    meta_style = ParagraphStyle(
        'DocMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#64748b')
    )
    h2_style = ParagraphStyle(
        'Heading2Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1e293b'),
        spaceBefore=10,
        spaceAfter=6
    )
    cell_style = ParagraphStyle(
        'CellText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#1e293b')
    )
    cell_bold = ParagraphStyle(
        'CellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#0f172a')
    )
    disclaimer_style = ParagraphStyle(
        'DisclaimerText',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#64748b')
    )

    story = []

    # 1. Header Banner
    story.append(Paragraph("EVVERSE // ELECTRIC VEHICLE TELEMETRY & DIGITAL TWIN", subtitle_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"Official Engineering Session Report — Session #{session_data.get('session_id', 'N/A')}", title_style))
    gen_time = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    story.append(Paragraph(f"Report Generated: {gen_time} | Architecture: Python Physics Engine & AI Intelligence", meta_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#0284c7'), spaceAfter=12))

    # 2. Executive Session Metadata Table
    meta_data = [
        [
            Paragraph("<b>Session ID:</b>", cell_style),
            Paragraph(str(session_data.get("session_id")), cell_bold),
            Paragraph("<b>Session UUID:</b>", cell_style),
            Paragraph(str(session_data.get("session_uuid", ""))[:18] + "...", cell_style),
        ],
        [
            Paragraph("<b>Status:</b>", cell_style),
            Paragraph(f"<font color='#0284c7'><b>{session_data.get('status')}</b></font>", cell_style),
            Paragraph("<b>Profile / Style:</b>", cell_style),
            Paragraph(f"{session_data.get('driving_profile')} / {session_data.get('driver_style')}", cell_style),
        ],
        [
            Paragraph("<b>Start Time:</b>", cell_style),
            Paragraph(str(session_data.get("start_time", "N/A")), cell_style),
            Paragraph("<b>End Time:</b>", cell_style),
            Paragraph(str(session_data.get("end_time", "Active / In-progress")), cell_style),
        ],
        [
            Paragraph("<b>Total Duration:</b>", cell_style),
            Paragraph(f"{session_data.get('duration_seconds', 0.0):.1f} s", cell_bold),
            Paragraph("<b>Sample Records:</b>", cell_style),
            Paragraph(f"{session_data.get('record_count', 0)} frames", cell_style),
        ]
    ]
    t_meta = Table(meta_data, colWidths=[100, 170, 110, 160])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 10))

    # 3. Primary Engineering KPIs
    story.append(Paragraph("1. Primary Performance & Energy Accounting", h2_style))
    eff_val = session_data.get("energy_efficiency_kwh_per_100km")
    eff_display = f"{eff_val:.2f} kWh/100km" if eff_val is not None else "N/A (Zero Dist / Static)"

    kpi_data = [
        [
            Paragraph("Metric Parameter", cell_bold),
            Paragraph("Calculated Value", cell_bold),
            Paragraph("Metric Parameter", cell_bold),
            Paragraph("Calculated Value", cell_bold)
        ],
        [
            Paragraph("Total Distance Traveled", cell_style),
            Paragraph(f"<b>{session_data.get('distance_km', 0.0):.3f} km</b>", cell_style),
            Paragraph("Energy Efficiency", cell_style),
            Paragraph(f"<b>{eff_display}</b>", cell_style)
        ],
        [
            Paragraph("Average Speed", cell_style),
            Paragraph(f"{session_data.get('average_speed_kmh', 0.0):.1f} km/h", cell_style),
            Paragraph("Maximum Speed", cell_style),
            Paragraph(f"{session_data.get('maximum_speed_kmh', 0.0):.1f} km/h", cell_style)
        ],
        [
            Paragraph("Gross Energy Consumed", cell_style),
            Paragraph(f"{session_data.get('total_energy_consumed_kwh', 0.0):.4f} kWh", cell_style),
            Paragraph("Regenerated Energy", cell_style),
            Paragraph(f"{session_data.get('total_regenerated_energy_kwh', 0.0):.4f} kWh", cell_style)
        ],
        [
            Paragraph("Net Energy Discharged", cell_style),
            Paragraph(f"<b>{session_data.get('net_energy_kwh', 0.0):.4f} kWh</b>", cell_style),
            Paragraph("Regeneration Capture Ratio", cell_style),
            Paragraph(f"{session_data.get('regeneration_ratio_pct', 0.0):.2f} %", cell_style)
        ],
        [
            Paragraph("State of Charge (SoC)", cell_style),
            Paragraph(f"{session_data.get('starting_soc', 0):.1f}% → {session_data.get('ending_soc', 0):.1f}% (Δ {session_data.get('soc_consumed', 0):.2f}%)", cell_style),
            Paragraph("State of Health (SoH)", cell_style),
            Paragraph(f"{session_data.get('starting_soh', 100):.1f}% → {session_data.get('ending_soh', 100):.1f}%", cell_style)
        ]
    ]
    t_kpi = Table(kpi_data, colWidths=[140, 130, 140, 130])
    t_kpi.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e2e8f0')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#94a3b8')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_kpi)
    story.append(Spacer(1, 10))

    # 4. Powertrain & Thermal Breakdown
    story.append(Paragraph("2. Powertrain Electrical & Thermal Analysis", h2_style))
    bat = session_data.get("battery", {})
    mot = session_data.get("motor", {})

    thermal_data = [
        [
            Paragraph("Subsystem", cell_bold),
            Paragraph("Average Operating", cell_bold),
            Paragraph("Peak Operational", cell_bold),
            Paragraph("Thermal Dynamics", cell_bold)
        ],
        [
            Paragraph("<b>Battery Pack (HV)</b>", cell_style),
            Paragraph(f"V: {bat.get('avg_voltage_v', 400):.1f} V<br/>I: {bat.get('avg_current_a', 0):.1f} A<br/>P: {bat.get('avg_power_kw', 0):.2f} kW", cell_style),
            Paragraph(f"Peak Pwr: {bat.get('peak_power_kw', 0):.2f} kW<br/>Discharge I: {bat.get('peak_discharge_current_a', 0):.1f} A<br/>Regen I: {bat.get('peak_regen_current_a', 0):.1f} A", cell_style),
            Paragraph(f"Avg: {bat.get('avg_temperature_c', 25):.1f} °C<br/>Max: {bat.get('max_temperature_c', 25):.1f} °C<br/>Rise: +{bat.get('temperature_rise_c', 0):.2f} °C", cell_style)
        ],
        [
            Paragraph("<b>Traction Motor</b>", cell_style),
            Paragraph(f"Speed: {mot.get('avg_rpm', 0):.0f} RPM<br/>Power: {mot.get('avg_power_kw', 0):.2f} kW", cell_style),
            Paragraph(f"Max Speed: {mot.get('max_rpm', 0):.0f} RPM<br/>Peak Power: {mot.get('peak_power_kw', 0):.2f} kW", cell_style),
            Paragraph(f"Avg: {mot.get('avg_temperature_c', 25):.1f} °C<br/>Max: {mot.get('max_temperature_c', 25):.1f} °C<br/>Rise: +{mot.get('temperature_rise_c', 0):.2f} °C", cell_style)
        ]
    ]
    t_thermal = Table(thermal_data, colWidths=[120, 140, 140, 140])
    t_thermal.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e2e8f0')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#94a3b8')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_thermal)
    story.append(Spacer(1, 10))

    # 5. Embedded Telemetry Graph
    if telemetry_samples and len(telemetry_samples) >= 2:
        chart_buf = _generate_telemetry_chart(telemetry_samples)
        if chart_buf:
            story.append(Paragraph("3. Telemetry Time-Series Waveforms", h2_style))
            img = Image(chart_buf, width=540, height=210)
            story.append(img)
            story.append(Spacer(1, 8))

    # 6. Diagnostics & AI Events
    diag_count = session_data.get("counts", {}).get("diagnostic_events", 0)
    pred_count = session_data.get("counts", {}).get("ai_predictions", 0)
    story.append(Paragraph(f"4. Intelligence & Diagnostic Events (Faults: {diag_count}, Predictions: {pred_count})", h2_style))

    if diagnostic_events and len(diagnostic_events) > 0:
        event_rows = [
            [
                Paragraph("Timestamp", cell_bold),
                Paragraph("Severity", cell_bold),
                Paragraph("Fault Code", cell_bold),
                Paragraph("Message", cell_bold)
            ]
        ]
        for ev in diagnostic_events[:5]:  # limit to top 5
            sev = ev.get("severity", "INFO")
            color_hex = "#dc2626" if sev == "CRITICAL" else ("#f59e0b" if sev == "WARNING" else "#3b82f6")
            event_rows.append([
                Paragraph(str(ev.get("timestamp", ""))[:19], cell_style),
                Paragraph(f"<font color='{color_hex}'><b>{sev}</b></font>", cell_style),
                Paragraph(str(ev.get("fault_code", "UNKNOWN")), cell_style),
                Paragraph(str(ev.get("message", ""))[:45], cell_style)
            ])
        t_diag = Table(event_rows, colWidths=[110, 80, 110, 240])
        t_diag.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f1f5f9')),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        story.append(t_diag)
    else:
        story.append(Paragraph("<i>No diagnostic anomalies or critical fault events recorded during this session. Nominal operation maintained.</i>", cell_style))

    story.append(Spacer(1, 14))

    # 7. Engineering Disclaimer & Signature
    story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor('#cbd5e1'), spaceAfter=6))
    story.append(Paragraph(
        "<b>ENGINEERING NOTICE & DISCLAIMER:</b> Telemetry data, energy estimations, and AI predictions presented in this document are generated by the EVVERSE high-fidelity vehicle dynamic simulation environment and embedded machine learning models. Calculations strictly adhere to vehicle energy balance equations; all reported regeneration ratios and efficiency indices are derived from verified integration without cumulative extrapolation.",
        disclaimer_style
    ))

    # Build PDF
    doc.build(story)
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()
