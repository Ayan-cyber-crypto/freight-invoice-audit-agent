from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet


def generate_report(
    contract,
    invoice,
    shipment,
    audit_results,
    output_path
):

    styles = getSampleStyleSheet()

    doc = SimpleDocTemplate(output_path)

    elements = []

    # ---------------- Title ----------------

    elements.append(
        Paragraph("<b>Freight Invoice Audit Report</b>", styles["Title"])
    )

    elements.append(Spacer(1, 20))

    # ---------------- Contract ----------------

    elements.append(
        Paragraph("<b>Contract Information</b>", styles["Heading2"])
    )

    elements.append(
        Paragraph(f"Contract ID : {contract.contract_id}", styles["BodyText"])
    )

    elements.append(
        Paragraph(f"Carrier : {contract.carrier_name}", styles["BodyText"])
    )

    elements.append(
        Paragraph(f"Origin : {contract.origin}", styles["BodyText"])
    )

    elements.append(
        Paragraph(f"Destination : {contract.destination}", styles["BodyText"])
    )

    elements.append(Spacer(1, 15))

    # ---------------- Invoice ----------------

    elements.append(
        Paragraph("<b>Invoice Information</b>", styles["Heading2"])
    )

    elements.append(
        Paragraph(f"Invoice Number : {invoice.invoice_number}", styles["BodyText"])
    )

    elements.append(
        Paragraph(f"Shipment ID : {invoice.shipment_id}", styles["BodyText"])
    )

    elements.append(
        Paragraph(f"Total Amount : {invoice.total_amount}", styles["BodyText"])
    )

    elements.append(Spacer(1, 15))

    # ---------------- Shipment ----------------

    elements.append(
        Paragraph("<b>Shipment Information</b>", styles["Heading2"])
    )

    elements.append(
        Paragraph(f"Shipment ID : {shipment.shipment_id}", styles["BodyText"])
    )

    elements.append(
        Paragraph(f"Actual Weight : {shipment.actual_weight}", styles["BodyText"])
    )

    elements.append(Spacer(1, 15))

    # ---------------- Audit Results ----------------

    elements.append(
        Paragraph("<b>Audit Results</b>", styles["Heading2"])
    )

    failed = 0

    for result in audit_results:

        if result["status"] == "FAILED":
            failed += 1

        elements.append(
            Paragraph(
                f"<b>{result['rule']}</b>",
                styles["Heading3"]
            )
        )

        elements.append(
            Paragraph(
                f"Status : {result['status']}",
                styles["BodyText"]
            )
        )

        elements.append(
            Paragraph(
                f"Expected : {result.get('expected')}",
                styles["BodyText"]
            )
        )

        elements.append(
            Paragraph(
                f"Actual : {result.get('actual')}",
                styles["BodyText"]
            )
        )

        elements.append(
            Paragraph(
                f"Difference : {result.get('difference')}",
                styles["BodyText"]
            )
        )

        elements.append(
            Paragraph(
                f"Reason : {result.get('message')}",
                styles["BodyText"]
            )
        )

        elements.append(
            Paragraph(
                f"AI Explanation : {result.get('ai_explanation')}",
                styles["BodyText"]
            )
        )

        elements.append(Spacer(1, 12))

    # ---------------- Overall Status ----------------

    overall = "FAILED" if failed else "PASSED"

    elements.append(
        Paragraph("<b>Overall Audit Status</b>", styles["Heading2"])
    )

    elements.append(
        Paragraph(overall, styles["BodyText"])
    )

    doc.build(elements)