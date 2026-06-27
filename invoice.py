from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import date
import os


def generate_invoice(customer_data, service_data, output_path="invoice.pdf"):
    """
    customer_data = (id, name, phone, bike_no, km)
    service_data  = [(date, work, cost), ...]
    """

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=40, leftMargin=40,
        topMargin=40,   bottomMargin=40
    )

    styles = getSampleStyleSheet()
    elements = []

    # ── Title Style ──
    title_style = ParagraphStyle(
        "title",
        parent=styles["Heading1"],
        fontSize=22,
        textColor=colors.HexColor("#f97316"),
        spaceAfter=4
    )
    sub_style = ParagraphStyle(
        "sub",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#94a3b8"),
        spaceAfter=2
    )
    label_style = ParagraphStyle(
        "label",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.HexColor("#1e1e2e"),
        spaceAfter=4
    )

    # ── Header ──
    elements.append(Paragraph("BikeServ", title_style))
    elements.append(Paragraph("Bike Service Management System", sub_style))
    elements.append(Paragraph(f"Invoice Date: {date.today().isoformat()}", sub_style))
    elements.append(Spacer(1, 20))

    # ── Customer Info Table ──
    elements.append(Paragraph("Customer Details", styles["Heading2"]))
    elements.append(Spacer(1, 6))

    cust_data = [
        ["Name",    customer_data[1]],
        ["Phone",   customer_data[2]],
        ["Bike No", customer_data[3]],
        ["KM",      str(customer_data[4])],
    ]

    cust_table = Table(cust_data, colWidths=[120, 350])
    cust_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f97316")),
        ("TEXTCOLOR",  (0, 0), (0, -1), colors.white),
        ("FONTNAME",   (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE",   (0, 0), (-1, -1), 11),
        ("BACKGROUND", (1, 0), (1, -1), colors.HexColor("#f0f0f0")),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("PADDING",    (0, 0), (-1, -1), 8),
    ]))
    elements.append(cust_table)
    elements.append(Spacer(1, 20))

    # ── Service History Table ──
    elements.append(Paragraph("Service History", styles["Heading2"]))
    elements.append(Spacer(1, 6))

    svc_header = [["#", "Date", "Work Done", "Cost Rs."]]
    svc_rows = []
    total = 0

    for i, row in enumerate(service_data):
        svc_rows.append([
            str(i + 1),
            row[0],
            row[1],
            f"Rs.{float(row[2]):,.0f}"
        ])
        total += float(row[2])

    # Total row
    svc_rows.append(["", "", "TOTAL", f"Rs.{total:,.0f}"])

    svc_table = Table(
        svc_header + svc_rows,
        colWidths=[30, 100, 280, 80]
    )
    svc_table.setStyle(TableStyle([
        # Header row
        ("BACKGROUND", (0, 0), (-1, 0),  colors.HexColor("#1e1e2e")),
        ("TEXTCOLOR",  (0, 0), (-1, 0),  colors.white),
        ("FONTNAME",   (0, 0), (-1, 0),  "Helvetica-Bold"),

        # Data rows
        ("FONTSIZE",   (0, 0), (-1, -1), 10),
        ("GRID",       (0, 0), (-1, -2), 0.5, colors.HexColor("#cccccc")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2),
         [colors.white, colors.HexColor("#f5f5f5")]),

        # Total row
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#f97316")),
        ("TEXTCOLOR",  (0, -1), (-1, -1), colors.white),
        ("FONTNAME",   (0, -1), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE",   (0, -1), (-1, -1), 12),

        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(svc_table)
    elements.append(Spacer(1, 30))

    # ── Footer ──
    elements.append(Paragraph(
        "Thank you for using this ",
        ParagraphStyle("footer", parent=styles["Normal"],
                       fontSize=11, textColor=colors.HexColor("#f97316"))
    ))

    doc.build(elements)
    return output_path