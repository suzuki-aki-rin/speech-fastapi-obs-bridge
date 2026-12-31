"""This module provides a Translator class for translating text.

The Translator class encapsulates the logic for translating text using different APIs.

Examples:

  translator = Translator(source_lang="en", target_lang="ja")
  result_dict = await translator.translate_as_dict("Hello, world!")
  print("Dict result:", result_dict)

  result_json = await translator.translate_as_json("Hello, world!")
  print("JSON result:", result_json)k
"""

import json
import httpx
import logging
import asyncio

from app.api.plamo_translator import translate as plamo_translator

#  SECTION:=============================================================
#            Logger
#  =====================================================================

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


#  SECTION:=============================================================
#            Class
#  =====================================================================


class Translator:
    """Class for translating text using different APIs."""

    def __init__(
        self,
        source_lang: str,
        target_lang: str,
        api_type: str,
        api_url: str = "",
        result_type: str = "translated",
        api_key: str | None = None,
    ):
        """Initialize the Translator object with language settings and API type."""
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.api_type = api_type
        self.api_url = api_url
        self.result_type = result_type
        self.api_key = api_key

    #  SECTION:=============================================================
    #            Functions, helper
    #  =====================================================================

    def _make_result_dict(
        self, original_text: str, translated_text: str | None
    ) -> dict:
        """Create a dictionary with translation data."""
        return {
            "translated_text": translated_text,
            "original_text": original_text,
            "source_language": self.source_lang,
            "target_language": self.target_lang,
            "type": self.result_type,
        }

    #  SECTION:=============================================================
    #            Functions
    #  =====================================================================

    async def call_api(self, text: str) -> str | None:
        """Call the underlying translation API and return the translated text.

        Args:
          text (str): The text to translate.
        Returns:
          str: The translated text or None if the API call fails.
        """
        # API: gas, google application script returns a text that is translated.
        # The parameters: original text, source lang, target lang.
        match self.api_type:
            case "gas":
                params = {
                    "text": text,
                    "source": self.source_lang.lower(),
                    "target": self.target_lang.lower(),
                }
                try:
                    async with httpx.AsyncClient(follow_redirects=True) as client:
                        response = await client.get(self.api_url, params=params)
                        response.raise_for_status()
                        return response.text
                except httpx.HTTPError as e:
                    logger.error(f"HTTP request failed: {e}")
                    return None
                except Exception as e:
                    logger.error(f"API request failed: {e}")
                    return None
            case "plamo":
                # Changes self.source_lang : ja or en into Japanese or English
                def format_country_code(code: str) -> str:
                    match code:
                        case "ja":
                            return "Japanese"
                        case "en":
                            return "English"
                        case _:
                            return ""

                source_lang = format_country_code(self.source_lang)
                target_lang = format_country_code(self.target_lang)

                if source_lang and target_lang:
                    result: list[str] = await plamo_translator(
                        [text], self.api_url, source=source_lang, target=target_lang
                    )
                    return result[0]
                else:
                    raise ValueError("Unsupported Language")
            case _:
                raise ValueError("Unsupported API type")

    def to_json(self, original_text: str, translated_text: str | None) -> str:
        """
        Serialize the translation result dictionary to a JSON string.

        Args:
            original_text (str): The original text.
            translated_text (str): The translated text or None.

        Returns:
            str: The JSON string representation of the translation result dictionary.
        """
        result = self._make_result_dict(original_text, translated_text)
        return json.dumps(result, ensure_ascii=False)

    async def translate_as_json(self, text: str) -> str:
        """
        Translate text and return the result as a JSON string.

        Args:
            text (str): The text to translate.

        Returns:
            str: The JSON string representation of the translation result dictionary.
        """
        translated_text = await self.call_api(text)
        return self.to_json(text, translated_text)

    async def translate_as_dict(self, text: str) -> dict:
        """
        Translate text and return the result as a Python dictionary.

        Args:
            text (str): The text to translate.

        Returns:
            dict: The translation result dictionary.
        """
        translated_text = await self.call_api(text)
        return self._make_result_dict(text, translated_text)


# =================
# Usage examples
# =================


async def main():
    from app.config.app_config import app_config

    logging.basicConfig(
        level=logging.DEBUG,
    )

    trans = app_config.translation
    translator = Translator(
        source_lang="ja",
        target_lang="en",
        api_type=trans.api_type,
        api_url=trans.api_url,
    )

    # Get result as dictionary
    # result_dict = await translator.translate_as_dict("Hello, how are you today?")
    result_dict = await translator.translate_as_dict("なぜですか")
    print("Dict result:", result_dict)

    # # Get result as JSON string
    # result_json = await translator.translate_as_json("Hello, how are you today?")
    # print("JSON result:", result_json)
    #


if __name__ == "__main__":
    asyncio.run(main())
