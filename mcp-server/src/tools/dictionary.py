"""Dictionary lookup tool using Free Dictionary API."""

from typing import Any

import httpx

DICTIONARY_API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en"


class DictionaryTool:
    """Provides word definitions, pronunciations, and examples."""

    def __init__(self, timeout: int = 10) -> None:
        self.timeout = timeout

    async def lookup(self, args: dict[str, Any]) -> dict[str, Any]:
        """Look up a word in the dictionary.

        Args:
            args: Dictionary containing 'word' and optional flags.

        Returns:
            Word data including definition, pronunciation, and examples.
        """
        word = args["word"].lower().strip()
        include_examples = args.get("include_examples", True)
        include_pronunciation = args.get("include_pronunciation", True)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.get(f"{DICTIONARY_API_URL}/{word}")
                response.raise_for_status()
            except httpx.HTTPStatusError:
                return {"error": f"Word '{word}' not found", "word": word}
            except httpx.RequestError as e:
                return {"error": f"Request failed: {e}", "word": word}

        data = response.json()
        if not data:
            return {"error": f"No data for '{word}'", "word": word}

        entry = data[0]
        result: dict[str, Any] = {
            "word": entry.get("word", word),
            "phonetic": entry.get("phonetic", ""),
        }

        # Extract phonetics with audio
        if include_pronunciation:
            phonetics = []
            for p in entry.get("phonetics", []):
                phonetic_entry = {"text": p.get("text", "")}
                if audio := p.get("audio"):
                    phonetic_entry["audio"] = audio
                if phonetic_entry["text"] or "audio" in phonetic_entry:
                    phonetics.append(phonetic_entry)
            result["phonetics"] = phonetics

        # Extract meanings
        meanings = []
        for meaning in entry.get("meanings", []):
            meaning_entry = {
                "partOfSpeech": meaning.get("partOfSpeech", ""),
                "definitions": [],
            }

            for definition in meaning.get("definitions", [])[:3]:
                def_entry: dict[str, Any] = {
                    "definition": definition.get("definition", ""),
                }

                if include_examples and (example := definition.get("example")):
                    def_entry["example"] = example

                if synonyms := definition.get("synonyms", [])[:5]:
                    def_entry["synonyms"] = synonyms

                if antonyms := definition.get("antonyms", [])[:5]:
                    def_entry["antonyms"] = antonyms

                meaning_entry["definitions"].append(def_entry)

            meanings.append(meaning_entry)

        result["meanings"] = meanings

        # Add word origin if available
        if origin := entry.get("origin"):
            result["origin"] = origin

        return result

    async def get_synonyms(self, word: str) -> list[str]:
        """Get synonyms for a word."""
        result = await self.lookup({"word": word, "include_examples": False})

        if "error" in result:
            return []

        synonyms = []
        for meaning in result.get("meanings", []):
            for definition in meaning.get("definitions", []):
                synonyms.extend(definition.get("synonyms", []))

        return list(set(synonyms))[:10]

    async def get_antonyms(self, word: str) -> list[str]:
        """Get antonyms for a word."""
        result = await self.lookup({"word": word, "include_examples": False})

        if "error" in result:
            return []

        antonyms = []
        for meaning in result.get("meanings", []):
            for definition in meaning.get("definitions", []):
                antonyms.extend(definition.get("antonyms", []))

        return list(set(antonyms))[:10]
