
import json
import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


INPUT_FILE = "ble_analysis_report.json"
OUTPUT_FILE = "BLE_Debugging_Report.pdf"


def load_analysis():

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"{INPUT_FILE} not found. Run failure_analyzer.py first."
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def make_paragraph(text, style):
    # Escape text so special characters in BLE errors don't break the PDF.
    from xml.sax.saxutils import escape
    return Paragraph(escape(str(text)), style)


def generate_pdf(data):

    summary = data.get("summary", {})
    findings = data.get("findings", [])

    document = SimpleDocTemplate(
        OUTPUT_FILE,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=20,
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        spaceBefore=12,
        spaceAfter=7
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13
    )

    small_style = ParagraphStyle(
        "SmallText",
        parent=body_style,
        fontSize=8
    )

    story = []

    # Title
    story.append(
        Paragraph("BLE CONNECTION DEBUGGING REPORT", title_style)
    )

    story.append(
        Paragraph(
            "Automated Bluetooth Low Energy Test and Failure Analysis",
            ParagraphStyle(
                "Subtitle",
                parent=body_style,
                alignment=TA_CENTER
            )
        )
    )

    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph("1. Report Information", heading_style)
    )

    info_data = [
        ["Report generated", datetime.now().strftime("%d-%m-%Y %H:%M:%S")],
        ["Analysis timestamp", summary.get("analysis_time", "Not available")],
        ["Total recorded events", str(summary.get("total_events", 0))]
    ]

    info_table = Table(info_data, colWidths=[55 * mm, 105 * mm])

    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF7")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(info_table)

    # Summary
    story.append(
        Paragraph("2. Test Summary", heading_style)
    )

    severity = summary.get("severity_summary", {})

    summary_data = [
        ["Metric", "Result"],
        ["Total events", str(summary.get("total_events", 0))],
        ["Total findings", str(summary.get("total_findings", 0))],
        ["Successful connections", str(summary.get("successful_connections", 0))],
        ["Failed connections", str(summary.get("failed_connections", 0))],
        ["High severity findings", str(severity.get("HIGH", 0))],
        ["Medium severity findings", str(severity.get("MEDIUM", 0))],
        ["Low severity findings", str(severity.get("LOW", 0))]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[90 * mm, 70 * mm],
        repeatRows=1
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B5A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(summary_table)

    # Findings
    story.append(
        Paragraph("3. Detected Failures and Recommendations", heading_style)
    )

    if not findings:

        story.append(
            Paragraph(
                "No recognized failures were detected in the analyzed logs.",
                body_style
            )
        )

    for index, finding in enumerate(findings, start=1):

        story.append(
            Paragraph(
                f"Finding {index}: {finding.get('failure', 'Unknown failure')}",
                styles["Heading3"]
            )
        )

        details = [
            ["Field", "Details"],
            ["Timestamp", finding.get("timestamp", "Unknown")],
            ["Event", finding.get("event", "Unknown")],
            ["Severity", finding.get("severity", "Unknown")],
            ["Possible cause", finding.get("possible_cause", "Not available")],
            ["Recommendation", finding.get("recommendation", "Not available")],
            ["Evidence", json.dumps(finding.get("evidence", {}))]
        ]

        finding_table = Table(
            [
                [
                    make_paragraph(row[0], small_style),
                    make_paragraph(row[1], small_style)
                ]
                for row in details
            ],
            colWidths=[38 * mm, 122 * mm]
        )

        finding_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B5A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP")
        ]))

        story.append(finding_table)
        story.append(Spacer(1, 5 * mm))

    # Disclaimer
    story.append(Spacer(1, 8 * mm))
    story.append(
        Paragraph("4. Analysis Notes", heading_style)
    )

    story.append(
        Paragraph(
            "This report is generated using predefined diagnostic rules. "
            "Possible causes and recommendations are suggestions based on "
            "recorded events; they are not proof of the underlying hardware "
            "or radio fault. Further testing may be required.",
            body_style
        )
    )

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawString(
            18 * mm,
            10 * mm,
            "BLE Connection Debugging Tool"
        )
        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {doc.page}"
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    print("\nPDF report generated successfully!")
    print("File:", OUTPUT_FILE)


def main():

    try:
        data = load_analysis()
        generate_pdf(data)

    except Exception as error:
        print("\nPDF generation failed:", error)


if __name__ == "__main__":
    main()
