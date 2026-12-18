
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import lru_cache
from typing import TypeVar

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()

SchemaType = TypeVar("SchemaType", bound=BaseModel)

MAX_PDF_SIZE = 20 * 1024 * 1024
MAX_OUTPUT_TOKENS = 16384


class AIServiceError(Exception):
    """Raised when an AI operation fails."""


@dataclass(frozen=True)
class AIResponse:
    text: str
    model: str
    provider: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


@dataclass(frozen=True)
class StructuredAIResponse:
    data: BaseModel
    usage: AIResponse


class AIProvider(ABC):
    """Common interface for supported AI providers."""

    @abstractmethod
    def generate_text(
        self,
        prompt: str,
        max_output_tokens: int = 2048,
    ) -> AIResponse:
        pass

    @abstractmethod
    def generate_structured(
        self,
        prompt: str,
        response_schema: type[SchemaType],
        system_instruction: str | None = None,
        max_output_tokens: int = 8192,
    ) -> StructuredAIResponse:
        pass

    @abstractmethod
    def generate_from_pdf(
        self,
        pdf_data: bytes,
        prompt: str,
        response_schema: type[SchemaType],
        system_instruction: str | None = None,
        max_output_tokens: int = 8192,
    ) -> StructuredAIResponse:
        pass


class GeminiProvider(AIProvider):
    """Google Gemini implementation."""

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv("GEMINI_MODEL")

        if not api_key:
            raise AIServiceError(
                "GEMINI_API_KEY is not configured."
            )

        if not self.model:
            raise AIServiceError(
                "GEMINI_MODEL is not configured."
            )

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=120000
            ),
        )

    @staticmethod
    def _validate_request(
        prompt: str,
        max_output_tokens: int,
    ) -> None:

        if not prompt.strip():
            raise AIServiceError(
                "Prompt cannot be empty."
            )

        if not 1 <= max_output_tokens <= MAX_OUTPUT_TOKENS:
            raise AIServiceError(
                "Invalid output token limit."
            )

    def _build_response(
        self,
        response,
    ) -> AIResponse:

        candidates = response.candidates or []

        if not candidates:
            raise AIServiceError(
                "AI returned no response candidates."
            )

        finish_reason = candidates[0].finish_reason

        if finish_reason != types.FinishReason.STOP:
            raise AIServiceError(
                f"AI response incomplete: {finish_reason}"
            )

        if not response.text:
            raise AIServiceError(
                "AI returned an empty response."
            )

        usage = response.usage_metadata

        return AIResponse(
            text=response.text,
            model=self.model,
            provider="gemini",
            input_tokens=(
                usage.prompt_token_count or 0
                if usage else 0
            ),
            output_tokens=(
                usage.candidates_token_count or 0
                if usage else 0
            ),
            total_tokens=(
                usage.total_token_count or 0
                if usage else 0
            ),
        )

    def generate_text(
        self,
        prompt: str,
        max_output_tokens: int = 2048,
    ) -> AIResponse:

        self._validate_request(
            prompt,
            max_output_tokens,
        )

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.0,
                    max_output_tokens=max_output_tokens,
                ),
            )

            return self._build_response(response)

        except AIServiceError:
            raise

        except Exception as exc:
            raise AIServiceError(
                "Gemini text request failed."
            ) from exc

    def _generate_structured_response(
        self,
        contents,
        response_schema: type[SchemaType],
        system_instruction: str | None,
        max_output_tokens: int,
    ) -> StructuredAIResponse:

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    temperature=0.0,
                    max_output_tokens=max_output_tokens,
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_json_schema=response_schema.model_json_schema(),
                ),
            )

            ai_response = self._build_response(response)

            validated_data = response_schema.model_validate_json(
                ai_response.text
            )

            return StructuredAIResponse(
                data=validated_data,
                usage=ai_response,
            )

        except AIServiceError:
            raise

        except Exception as exc:
            raise AIServiceError(
                "Gemini structured request or validation failed."
            ) from exc

    def generate_structured(
        self,
        prompt: str,
        response_schema: type[SchemaType],
        system_instruction: str | None = None,
        max_output_tokens: int = 8192,
    ) -> StructuredAIResponse:

        self._validate_request(
            prompt,
            max_output_tokens,
        )

        return self._generate_structured_response(
            contents=prompt,
            response_schema=response_schema,
            system_instruction=system_instruction,
            max_output_tokens=max_output_tokens,
        )

    def generate_from_pdf(
        self,
        pdf_data: bytes,
        prompt: str,
        response_schema: type[SchemaType],
        system_instruction: str | None = None,
        max_output_tokens: int = 8192,
    ) -> StructuredAIResponse:

        self._validate_request(
            prompt,
            max_output_tokens,
        )

        if not pdf_data:
            raise AIServiceError(
                "PDF data cannot be empty."
            )

        if len(pdf_data) > MAX_PDF_SIZE:
            raise AIServiceError(
                "PDF exceeds the maximum allowed size."
            )

        if not pdf_data.startswith(b"%PDF-"):
            raise AIServiceError(
                "Invalid PDF file."
            )

        pdf_part = types.Part.from_bytes(
            data=pdf_data,
            mime_type="application/pdf",
        )

        contents = [
            pdf_part,
            prompt,
        ]

        return self._generate_structured_response(
            contents=contents,
            response_schema=response_schema,
            system_instruction=system_instruction,
            max_output_tokens=max_output_tokens,
        )


@lru_cache(maxsize=1)
def get_ai_service() -> AIProvider:
    return GeminiProvider()
