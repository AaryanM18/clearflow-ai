
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


MAX_FILE_SIZE = 20 * 1024 * 1024


class PDFValidationError(Exception):
    """Raised when an uploaded PDF fails validation."""


class PDFService:

    @staticmethod
    def validate_pdf(
        filename: str,
        file_data: bytes
    ) -> dict:

        if not file_data:
            raise PDFValidationError("The file is empty.")

        if Path(filename).suffix.lower() != ".pdf":
            raise PDFValidationError(
                "Only PDF files are allowed."
            )

        if len(file_data) > MAX_FILE_SIZE:
            raise PDFValidationError(
                "File size exceeds the 20 MB limit."
            )

        if not file_data.startswith(b"%PDF-"):
            raise PDFValidationError(
                "The file is not a valid PDF."
            )

        try:
            reader = PdfReader(BytesIO(file_data))

            if reader.is_encrypted:
                raise PDFValidationError(
                    "Password-protected PDFs are not supported."
                )

            page_count = len(reader.pages)

            if page_count == 0:
                raise PDFValidationError(
                    "The PDF contains no pages."
                )

        except PDFValidationError:
            raise

        except Exception as exc:
            raise PDFValidationError(
                "The PDF is corrupted or unreadable."
            ) from exc

        return {
            "is_valid": True,
            "filename": filename,
            "file_size": len(file_data),
            "page_count": page_count,
            "mime_type": "application/pdf"
        }

    @staticmethod
    def extract_text(file_data: bytes) -> dict:
        """Extract text from each page of a PDF."""

        try:
            reader = PdfReader(BytesIO(file_data))

            if reader.is_encrypted:
                raise PDFValidationError(
                    "Encrypted PDFs are not supported."
                )

            pages = []
            empty_pages = []

            for page_number, page in enumerate(
                reader.pages, start=1
            ):
                text = (page.extract_text() or "").strip()

                if not text:
                    empty_pages.append(page_number)

                pages.append({
                    "page_number": page_number,
                    "text": text
                })

            full_text = "\n\n".join(
                page["text"] for page in pages
            ).strip()

            return {
                "page_count": len(pages),
                "pages": pages,
                "full_text": full_text,
                "character_count": len(full_text),
                "has_text": bool(full_text),
                "empty_pages": empty_pages,
                "needs_ocr_review": bool(empty_pages)
            }

        except PDFValidationError:
            raise

        except Exception as exc:
            raise PDFValidationError(
                "Unable to extract text from PDF."
            ) from exc
