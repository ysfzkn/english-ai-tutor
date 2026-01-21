"""Grammar checking tool using LanguageTool API."""

from typing import Any

import httpx

LANGUAGETOOL_API_URL = "https://api.languagetool.org/v2/check"


class GrammarTool:
    """Checks text for grammar errors and suggests corrections."""

    def __init__(self, timeout: int = 15) -> None:
        self.timeout = timeout

    async def check(self, args: dict[str, Any]) -> dict[str, Any]:
        """Check text for grammar errors.

        Args:
            args: Dictionary containing 'text' and optional 'level'.

        Returns:
            List of errors with corrections and explanations.
        """
        text = args["text"]
        level = args.get("level", "B1")

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    LANGUAGETOOL_API_URL,
                    data={
                        "text": text,
                        "language": "en-US",
                        "enabledCategories": "GRAMMAR,TYPOS,PUNCTUATION,STYLE",
                    },
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as e:
                return {"error": f"API error: {e.response.status_code}", "text": text}
            except httpx.RequestError as e:
                return {"error": f"Request failed: {e}", "text": text}

        data = response.json()
        errors = []

        for match in data.get("matches", []):
            error = {
                "message": match.get("message", ""),
                "context": match.get("context", {}).get("text", ""),
                "offset": match.get("offset", 0),
                "length": match.get("length", 0),
                "replacements": [
                    r.get("value", "") for r in match.get("replacements", [])[:3]
                ],
                "rule": {
                    "id": match.get("rule", {}).get("id", ""),
                    "category": match.get("rule", {}).get("category", {}).get("name", ""),
                },
            }

            # Add level-appropriate explanation
            error["explanation"] = self._get_explanation(error, level)
            errors.append(error)

        # Generate corrected text
        corrected_text = self._apply_corrections(text, errors)

        return {
            "original_text": text,
            "corrected_text": corrected_text,
            "error_count": len(errors),
            "errors": errors,
            "level_feedback": self._get_level_feedback(errors, level),
        }

    def _get_explanation(self, error: dict[str, Any], level: str) -> str:
        """Generate level-appropriate explanation for an error."""
        category = error["rule"]["category"]
        message = error["message"]

        # Simpler explanations for lower levels
        if level in ["A1", "A2"]:
            return f"Hata: {message}"

        return message

    def _apply_corrections(self, text: str, errors: list[dict[str, Any]]) -> str:
        """Apply corrections to generate corrected text."""
        if not errors:
            return text

        # Sort by offset descending to apply from end
        sorted_errors = sorted(errors, key=lambda e: e["offset"], reverse=True)

        result = text
        for error in sorted_errors:
            if error["replacements"]:
                start = error["offset"]
                end = start + error["length"]
                result = result[:start] + error["replacements"][0] + result[end:]

        return result

    def _get_level_feedback(self, errors: list[dict[str, Any]], level: str) -> str:
        """Generate overall feedback based on error patterns."""
        if not errors:
            return "Excellent! No grammar errors found."

        error_count = len(errors)
        categories = [e["rule"]["category"] for e in errors]

        if error_count <= 2:
            return f"Good effort! Just {error_count} small issue(s) to fix."
        elif error_count <= 5:
            return f"Keep practicing! Found {error_count} areas for improvement."
        else:
            # Identify most common error type
            from collections import Counter
            most_common = Counter(categories).most_common(1)[0][0]
            return f"Focus on {most_common}. Found {error_count} issues - practice will help!"

    async def check_sentence(self, sentence: str) -> dict[str, Any]:
        """Quick check for a single sentence."""
        return await self.check({"text": sentence, "level": "B1"})
