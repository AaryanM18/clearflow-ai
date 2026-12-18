
from io import BytesIO
from decimal import Decimal

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from backend.app.services.ai_service import get_ai_service
from backend.app.services.pdf_service import PDFService

from backend.app.schemas.invoice_extraction import (
    DocumentExtractionResult,
)

from backend.app.prompts.invoice_extraction_prompt import (
    INVOICE_EXTRACTION_SYSTEM_PROMPT,
    build_pdf_extraction_prompt,
)


def create_sample_invoice() -> bytes:
    """Generate a fictional commercial invoice PDF."""

    buffer = BytesIO()

    pdf = canvas.Canvas(
        buffer,
        pagesize=A4,
    )

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 790, "ABC EXPORTS PVT LTD")

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 760, "COMMERCIAL INVOICE")

    pdf.setFont("Helvetica", 11)

    details = [
        "Exporter: ABC Exports Pvt Ltd",
        "Invoice Number: TEST-PDF-001",
        "Invoice Date: 18 December 2026",
        "Consignee: Global Trading Ltd",
        "Final Destination Country: United Kingdom",
        "Invoice Terms: FOB",
        "Currency: USD",
    ]

    y = 730

    for line in details:
        pdf.drawString(50, y, line)
        y -= 22

    y -= 15

    pdf.setFont("Helvetica-Bold", 10)

    columns = [
        (50, "Product"),
        (220, "HSN"),
        (290, "Qty"),
        (340, "Unit"),
        (390, "Rate"),
        (470, "Value"),
    ]

    for x, heading in columns:
        pdf.drawString(x, y, heading)

    y -= 10
    pdf.line(50, y, 545, y)

    pdf.setFont("Helvetica", 10)

    rows = [
        (
            "Cotton T-shirts",
            "610910",
            "100",
            "PCS",
            "15.00",
            "1500.00",
        ),
        (
            "Cotton shirts",
            "620520",
            "50",
            "PCS",
            "20.00",
            "1000.00",
        ),
    ]

    for row in rows:
        y -= 25

        for (x, _), value in zip(columns, row):
            pdf.drawString(x, y, value)

    y -= 20
    pdf.line(50, y, 545, y)

    y -= 30

    financial_details = [
        "Total Product Value: USD 2500.00",
        "Packing Charges: USD 50.00",
        "Discount: USD 100.00",
        "Total Invoice Value: USD 2450.00",
    ]

    for line in financial_details:
        pdf.drawString(50, y, line)
        y -= 25

    pdf.save()

    buffer.seek(0)

    return buffer.read()


def main():
    print("Creating fictional invoice PDF...")

    pdf_data = create_sample_invoice()

    validation = PDFService.validate_pdf(
        filename="test_invoice.pdf",
        file_data=pdf_data,
    )

    print("PDF validation:", validation)
    print("PDF size:", len(pdf_data), "bytes")

    ai = get_ai_service()

    print("\nSending PDF to Gemini...")

    response = ai.generate_from_pdf(
        pdf_data=pdf_data,
        prompt=build_pdf_extraction_prompt(),
        response_schema=DocumentExtractionResult,
        system_instruction=(
            INVOICE_EXTRACTION_SYSTEM_PROMPT
        ),
        max_output_tokens=8192,
    )

    result = response.data

    print("\nExtracted JSON:")
    print(result.model_dump_json(indent=2))

    print("\nRunning accuracy checks...")

    assert len(result.invoices) == 1, (
        "Expected exactly one invoice."
    )

    invoice = result.invoices[0]
    financials = invoice.financials

    assert result.exporter.company_name == (
        "ABC Exports Pvt Ltd"
    )

    assert invoice.invoice_number == "TEST-PDF-001"
    assert invoice.invoice_terms == "FOB"
    assert financials.currency == "USD"

    assert len(invoice.items) == 2, (
        "Expected exactly two products."
    )

    assert financials.total_product_value == Decimal(
        "2500.00"
    )

    assert financials.packing_charges == Decimal(
        "50.00"
    )

    assert financials.discount == Decimal(
        "100.00"
    )

    assert financials.total_invoice_value == Decimal(
        "2450.00"
    )

    assert financials.freight is None
    assert financials.insurance is None
    assert financials.fob_value is None
    assert result.exporter.ad_code is None

    products = {
        item.hsn_ritc_code: item
        for item in invoice.items
    }

    assert "610910" in products
    assert "620520" in products

    assert products["610910"].quantity == Decimal("100")
    assert products["620520"].quantity == Decimal("50")

    assert products["610910"].rate == Decimal("15.00")
    assert products["620520"].rate == Decimal("20.00")

    assert products["610910"].product_value == Decimal(
        "1500.00"
    )

    assert products["620520"].product_value == Decimal(
        "1000.00"
    )


    assert invoice.buyer_name is None, (
        "Buyer name was incorrectly inferred."
    )

    assert result.consignee.country is None, (
        "Consignee country was incorrectly inferred."
    )

    assert all(
        item.serial_number is None
        for item in invoice.items
    ), "Product serial numbers were invented."

    assert result.document_type == (
        "COMMERCIAL_INVOICE"
    ), "Document type is not normalized."

    assert result.consignee.name == "Global Trading Ltd"

    assert result.cargo.final_destination_country == (
        "United Kingdom"
    )

    print("All accuracy checks passed.")

    print("\n--- AI Usage ---")
    print("Provider:", response.usage.provider)
    print("Model:", response.usage.model)
    print("Input tokens:", response.usage.input_tokens)
    print("Output tokens:", response.usage.output_tokens)
    print("Total tokens:", response.usage.total_tokens)

    print("\nDirect PDF extraction test completed.")


if __name__ == "__main__":
    main()
