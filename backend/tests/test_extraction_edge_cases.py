
from io import BytesIO
from unittest.mock import Mock

from pypdf import PdfReader, PdfWriter

from backend.tests.test_pdf_ai_extraction import (
    create_sample_invoice,
)

from backend.app.services.pdf_service import (
    PDFValidationError,
)

from backend.app.services.ai_service import (
    AIProvider,
    AIServiceError,
)

from backend.app.services.extraction_service import (
    ExtractionService,
    ExtractionMode,
)


def create_blank_pdf():

    writer = PdfWriter()

    writer.add_blank_page(
        width=595,
        height=842,
    )

    buffer = BytesIO()
    writer.write(buffer)

    return buffer.getvalue()


def create_mixed_pdf():

    writer = PdfWriter()

    reader = PdfReader(
        BytesIO(create_sample_invoice())
    )

    writer.add_page(reader.pages[0])

    writer.add_blank_page(
        width=595,
        height=842,
    )

    buffer = BytesIO()
    writer.write(buffer)

    return buffer.getvalue()


def create_encrypted_pdf():

    writer = PdfWriter()

    reader = PdfReader(
        BytesIO(create_sample_invoice())
    )

    writer.add_page(reader.pages[0])

    writer.encrypt("test-password")

    buffer = BytesIO()
    writer.write(buffer)

    return buffer.getvalue()


def main():

    mock_ai = Mock(spec=AIProvider)

    service = ExtractionService(
        ai_provider=mock_ai
    )

    valid_pdf = create_sample_invoice()

    invalid_cases = [
        (
            "Empty PDF",
            "empty.pdf",
            b"",
        ),
        (
            "Corrupted PDF",
            "corrupted.pdf",
            b"%PDF-1.4\nInvalid content",
        ),
        (
            "Incorrect extension",
            "invoice.txt",
            valid_pdf,
        ),
        (
            "Password-protected PDF",
            "encrypted.pdf",
            create_encrypted_pdf(),
        ),
    ]

    print("\n--- PDF Validation Tests ---")

    for name, filename, data in invalid_cases:

        mock_ai.reset_mock()

        try:

            service.extract_document(
                filename=filename,
                pdf_data=data,
            )

        except PDFValidationError as exc:

            mock_ai.generate_structured.assert_not_called()
            mock_ai.generate_from_pdf.assert_not_called()

            print(f"{name}: PASSED")
            print(f"Reason: {exc}")

        else:

            raise AssertionError(
                f"{name}: Invalid PDF was accepted."
            )

    print("\n--- Extraction Routing Tests ---")

    blank_decision = (
        service.determine_extraction_mode(
            pdf_data=create_blank_pdf(),
        )
    )

    assert blank_decision.mode == (
        ExtractionMode.DIRECT_PDF
    )

    print("Blank PDF routing: PASSED")
    print("Reason:", blank_decision.reason)

    mixed_decision = (
        service.determine_extraction_mode(
            pdf_data=create_mixed_pdf(),
        )
    )

    assert mixed_decision.mode == (
        ExtractionMode.DIRECT_PDF
    )

    assert mixed_decision.page_count == 2

    print("Mixed PDF routing: PASSED")
    print("Reason:", mixed_decision.reason)

    print("\n--- AI Failure Test ---")

    mock_ai.reset_mock()

    mock_ai.generate_from_pdf.side_effect = (
        AIServiceError(
            "Simulated Gemini server unavailable."
        )
    )

    try:

        service.extract_document(
            filename="invoice.pdf",
            pdf_data=valid_pdf,
        )

    except AIServiceError as exc:

        mock_ai.generate_from_pdf.assert_called_once()
        mock_ai.generate_structured.assert_not_called()

        print("AI failure propagation: PASSED")
        print("Reason:", exc)

    else:

        raise AssertionError(
            "AI failure was silently ignored."
        )

    print("\nAll extraction edge-case tests passed.")
    print("Actual AI API requests: 0")


if __name__ == "__main__":
    main()
