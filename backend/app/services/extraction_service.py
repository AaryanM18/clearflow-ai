
from dataclasses import dataclass
from enum import Enum

from backend.app.services.pdf_service import PDFService

from backend.app.services.ai_service import (
    AIProvider,
    AIResponse,
    get_ai_service,
)

from backend.app.schemas.invoice_extraction import (
    DocumentExtractionResult,
)

from backend.app.prompts.invoice_extraction_prompt import (
    PROMPT_VERSION,
    INVOICE_EXTRACTION_SYSTEM_PROMPT,
    build_invoice_extraction_prompt,
    build_pdf_extraction_prompt,
)


class ExtractionMode(str, Enum):
    AUTO = "auto"
    TEXT = "text"
    DIRECT_PDF = "direct_pdf"


@dataclass(frozen=True)
class ExtractionDecision:
    mode: ExtractionMode
    reason: str
    page_count: int
    character_count: int


@dataclass(frozen=True)
class ExtractionResult:
    data: DocumentExtractionResult
    decision: ExtractionDecision
    usage: AIResponse
    prompt_version: str
    requires_review: bool = True


class ExtractionService:
    """Coordinates the complete document extraction process."""

    MIN_CHARACTERS_PER_PAGE = 100

    def __init__(
        self,
        ai_provider: AIProvider | None = None,
    ):
        self.ai_provider = ai_provider

    @classmethod
    def _select_mode(
        cls,
        result: dict,
        requested_mode: ExtractionMode,
    ) -> ExtractionDecision:

        page_count = result["page_count"]
        character_count = result["character_count"]

        if requested_mode == ExtractionMode.DIRECT_PDF:
            mode = ExtractionMode.DIRECT_PDF
            reason = "Direct PDF mode explicitly requested."

        elif not result["has_text"]:
            mode = ExtractionMode.DIRECT_PDF
            reason = "No readable text detected."

        elif result["needs_ocr_review"]:
            mode = ExtractionMode.DIRECT_PDF
            reason = "One or more pages contain no text."

        elif requested_mode == ExtractionMode.TEXT:
            mode = ExtractionMode.TEXT
            reason = "Text extraction explicitly requested."

        elif (
            character_count / max(page_count, 1)
            < cls.MIN_CHARACTERS_PER_PAGE
        ):
            mode = ExtractionMode.DIRECT_PDF
            reason = "Insufficient readable text."

        else:
            mode = ExtractionMode.DIRECT_PDF
            reason = (
                "Readable text detected, but invoice "
                "layout requires conservative handling."
            )

        return ExtractionDecision(
            mode=mode,
            reason=reason,
            page_count=page_count,
            character_count=character_count,
        )

    @classmethod
    def determine_extraction_mode(
        cls,
        pdf_data: bytes,
        requested_mode: ExtractionMode = ExtractionMode.AUTO,
    ) -> ExtractionDecision:

        result = PDFService.extract_text(pdf_data)

        return cls._select_mode(
            result=result,
            requested_mode=requested_mode,
        )

    @staticmethod
    def _build_page_labelled_text(
        pages: list[dict],
    ) -> str:

        sections = []

        for page in pages:
            sections.append(
                f"--- PAGE {page['page_number']} ---\n"
                f"{page['text']}"
            )

        return "\n\n".join(sections)

    def extract_document(
        self,
        filename: str,
        pdf_data: bytes,
        requested_mode: ExtractionMode = ExtractionMode.AUTO,
    ) -> ExtractionResult:

        # Step 1: Validate the original PDF.
        PDFService.validate_pdf(
            filename=filename,
            file_data=pdf_data,
        )

        # Step 2: Extract local text.
        text_result = PDFService.extract_text(pdf_data)

        # Step 3: Select the extraction method.
        decision = self._select_mode(
            result=text_result,
            requested_mode=requested_mode,
        )

        # Step 4: Initialize the AI provider when needed.
        ai = (
            self.ai_provider
            if self.ai_provider is not None
            else get_ai_service()
        )

        # Step 5: Execute the selected extraction method.
        if decision.mode == ExtractionMode.TEXT:

            document_text = self._build_page_labelled_text(
                text_result["pages"]
            )

            response = ai.generate_structured(
                prompt=build_invoice_extraction_prompt(
                    document_text
                ),
                response_schema=DocumentExtractionResult,
                system_instruction=(
                    INVOICE_EXTRACTION_SYSTEM_PROMPT
                ),
                max_output_tokens=8192,
            )

        else:

            response = ai.generate_from_pdf(
                pdf_data=pdf_data,
                prompt=build_pdf_extraction_prompt(),
                response_schema=DocumentExtractionResult,
                system_instruction=(
                    INVOICE_EXTRACTION_SYSTEM_PROMPT
                ),
                max_output_tokens=8192,
            )

        # Step 6: Validate the extracted information.
        validated_data = (
            DocumentExtractionResult.model_validate(
                response.data.model_dump()
            )
        )

        # Step 7: Return data and processing metadata.
        return ExtractionResult(
            data=validated_data,
            decision=decision,
            usage=response.usage,
            prompt_version=PROMPT_VERSION,
            requires_review=True,
        )
