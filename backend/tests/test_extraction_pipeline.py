
from unittest.mock import Mock

from backend.tests.test_pdf_ai_extraction import (
    create_sample_invoice,
)

from backend.app.services.ai_service import (
    AIProvider,
    AIResponse,
    StructuredAIResponse,
)

from backend.app.services.extraction_service import (
    ExtractionService,
    ExtractionMode,
)

from backend.app.schemas.invoice_extraction import (
    DocumentExtractionResult,
)


def main():

    pdf_data = create_sample_invoice()

    # Create a simulated AI extraction response.
    sample_data = DocumentExtractionResult(
        document_type="COMMERCIAL_INVOICE",
        exporter={
            "company_name": "ABC Exports Pvt Ltd"
        },
        invoices=[
            {
                "invoice_number": "TEST-PDF-001",
                "invoice_terms": "FOB",
                "financials": {
                    "currency": "USD",
                    "total_invoice_value": "2450.00",
                },
            }
        ],
    )

    simulated_usage = AIResponse(
        text=sample_data.model_dump_json(),
        model="mock-model",
        provider="mock",
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
    )

    mock_response = StructuredAIResponse(
        data=sample_data,
        usage=simulated_usage,
    )

    mock_ai = Mock(spec=AIProvider)

    mock_ai.generate_structured.return_value = (
        mock_response
    )

    mock_ai.generate_from_pdf.return_value = (
        mock_response
    )

    service = ExtractionService(
        ai_provider=mock_ai
    )

    for mode in ExtractionMode:

        mock_ai.reset_mock()

        result = service.extract_document(
            filename="test_invoice.pdf",
            pdf_data=pdf_data,
            requested_mode=mode,
        )

        print("\nRequested mode:", mode.value)
        print("Selected mode:", result.decision.mode.value)
        print("Exporter:", result.data.exporter.company_name)
        print("Invoice:", result.data.invoices[0].invoice_number)
        print("Prompt version:", result.prompt_version)
        print("Employee review required:", result.requires_review)
        print("API tokens:", result.usage.total_tokens)

        assert result.requires_review is True

        assert result.data.invoices[0].invoice_number == (
            "TEST-PDF-001"
        )

        if mode == ExtractionMode.TEXT:

            mock_ai.generate_structured.assert_called_once()
            mock_ai.generate_from_pdf.assert_not_called()

            arguments = (
                mock_ai.generate_structured.call_args.kwargs
            )

            assert "--- PAGE 1 ---" in arguments["prompt"]

        else:

            mock_ai.generate_from_pdf.assert_called_once()
            mock_ai.generate_structured.assert_not_called()

        print("Pipeline test: PASSED")

    print("\nAll extraction pipeline tests passed.")


if __name__ == "__main__":
    main()
