import json
import logging

from openai import (
    AsyncOpenAI,
    APIConnectionError,
    APITimeoutError,
    APIStatusError,
    RateLimitError,
)
from pydantic import BaseModel, ValidationError

from app.config import (
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
)


logger = logging.getLogger(__name__)


class GeneratedWord(BaseModel):
    word: str
    translation: str
    example: str


class AIServiceError(Exception):
    pass


class AIService:
    def __init__(self) -> None:
        self.client = AsyncOpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1",
            timeout=30.0,
        )

    async def generate_word(
        self,
        excluded_words: list[str],
    ) -> GeneratedWord:

        excluded = (
            ", ".join(excluded_words)
            if excluded_words
            else "none"
        )

        prompt = f"""
Generate exactly one useful English word for a B1-B2 learner.

Do not use these words:
{excluded}

Return ONLY valid JSON:

{{
  "word": "example",
  "translation": "український переклад",
  "example": "Example sentence in English."
}}

Requirements:
- exactly one English word;
- Ukrainian translation;
- one short English example sentence;
- do not repeat excluded words;
- no Markdown;
- no additional text.
"""

        try:
            response = await self.client.chat.completions.create(
                model=OPENROUTER_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
            )

            content = response.choices[0].message.content

            if not content:
                raise AIServiceError(
                    "AI returned empty response"
                )

            data = json.loads(content)

            result = GeneratedWord.model_validate(data)

            result.word = result.word.strip().lower()
            result.translation = result.translation.strip()
            result.example = result.example.strip()

            return result

        except APITimeoutError as exc:
            logger.exception("AI request timed out")
            raise AIServiceError("AI timeout") from exc

        except APIConnectionError as exc:
            logger.exception("Cannot connect to AI API")
            raise AIServiceError("AI connection error") from exc

        except RateLimitError as exc:
            logger.exception("AI rate limit exceeded")
            raise AIServiceError("AI rate limit") from exc

        except APIStatusError as exc:
            logger.exception(
                "AI API returned status %s",
                exc.status_code,
            )
            raise AIServiceError("AI API error") from exc

        except (json.JSONDecodeError, ValidationError) as exc:
            logger.exception("AI returned invalid data")
            raise AIServiceError("Invalid AI response") from exc


ai_service = AIService()