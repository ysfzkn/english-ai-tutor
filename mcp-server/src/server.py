"""MCP Server implementation with language learning tools.

Provides tools for dictionary lookup, grammar checking,
exercise generation, and audio synthesis.
"""

import json
from typing import Any

from mcp.server import Server
from mcp.types import TextContent, Tool

from src.tools.dictionary import DictionaryTool
from src.tools.grammar import GrammarTool
from src.tools.exercise import ExerciseTool

# Initialize MCP server
app = Server("english-tutor-mcp")

# Initialize tools
dictionary_tool = DictionaryTool()
grammar_tool = GrammarTool()
exercise_tool = ExerciseTool()

# Tool definitions
TOOLS = [
    Tool(
        name="dictionary_lookup",
        description="Look up word definition, pronunciation, examples, and etymology",
        inputSchema={
            "type": "object",
            "properties": {
                "word": {
                    "type": "string",
                    "description": "The word to look up",
                },
                "include_examples": {
                    "type": "boolean",
                    "default": True,
                    "description": "Include usage examples",
                },
                "include_pronunciation": {
                    "type": "boolean",
                    "default": True,
                    "description": "Include phonetic pronunciation",
                },
            },
            "required": ["word"],
        },
    ),
    Tool(
        name="grammar_check",
        description="Check text for grammar errors and suggest corrections",
        inputSchema={
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "Text to check for grammar errors",
                },
                "level": {
                    "type": "string",
                    "enum": ["A1", "A2", "B1", "B2", "C1", "C2"],
                    "description": "CEFR level for appropriate feedback",
                },
            },
            "required": ["text"],
        },
    ),
    Tool(
        name="generate_exercise",
        description="Generate language learning exercises",
        inputSchema={
            "type": "object",
            "properties": {
                "type": {
                    "type": "string",
                    "enum": ["fill_blank", "multiple_choice", "matching", "reorder", "transform"],
                    "description": "Type of exercise to generate",
                },
                "topic": {
                    "type": "string",
                    "description": "Topic or theme for the exercise",
                },
                "level": {
                    "type": "string",
                    "enum": ["A1", "A2", "B1", "B2", "C1", "C2"],
                    "description": "CEFR difficulty level",
                },
                "skill": {
                    "type": "string",
                    "enum": ["grammar", "vocabulary", "reading"],
                    "description": "Skill focus for the exercise",
                },
                "count": {
                    "type": "integer",
                    "default": 5,
                    "description": "Number of questions to generate",
                },
            },
            "required": ["type", "level"],
        },
    ),
    Tool(
        name="conjugate_verb",
        description="Get all conjugations of an English verb",
        inputSchema={
            "type": "object",
            "properties": {
                "verb": {
                    "type": "string",
                    "description": "Base form of the verb",
                },
                "tenses": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Specific tenses to include",
                },
            },
            "required": ["verb"],
        },
    ),
    Tool(
        name="translate",
        description="Translate text between English and Turkish",
        inputSchema={
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "Text to translate",
                },
                "source_language": {
                    "type": "string",
                    "enum": ["en", "tr"],
                    "default": "en",
                },
                "target_language": {
                    "type": "string",
                    "enum": ["en", "tr"],
                    "default": "tr",
                },
            },
            "required": ["text"],
        },
    ),
]


@app.list_tools()
async def list_tools() -> list[Tool]:
    """Return list of available tools."""
    return TOOLS


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Execute a tool and return results."""
    handlers = {
        "dictionary_lookup": dictionary_tool.lookup,
        "grammar_check": grammar_tool.check,
        "generate_exercise": exercise_tool.generate,
        "conjugate_verb": _conjugate_verb,
        "translate": _translate,
    }

    handler = handlers.get(name)
    if not handler:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]

    try:
        result = await handler(arguments)
        return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {e!s}")]


async def _conjugate_verb(args: dict[str, Any]) -> dict[str, Any]:
    """Conjugate an English verb."""
    verb = args["verb"].lower()

    # Common irregular verbs
    irregulars = {
        "be": {"past": "was/were", "past_participle": "been", "present_participle": "being"},
        "have": {"past": "had", "past_participle": "had", "present_participle": "having"},
        "do": {"past": "did", "past_participle": "done", "present_participle": "doing"},
        "go": {"past": "went", "past_participle": "gone", "present_participle": "going"},
        "make": {"past": "made", "past_participle": "made", "present_participle": "making"},
        "take": {"past": "took", "past_participle": "taken", "present_participle": "taking"},
        "come": {"past": "came", "past_participle": "come", "present_participle": "coming"},
        "see": {"past": "saw", "past_participle": "seen", "present_participle": "seeing"},
        "get": {"past": "got", "past_participle": "gotten/got", "present_participle": "getting"},
        "know": {"past": "knew", "past_participle": "known", "present_participle": "knowing"},
    }

    if verb in irregulars:
        forms = irregulars[verb]
    else:
        # Regular verb conjugation rules
        if verb.endswith("e"):
            past = verb + "d"
            present_participle = verb[:-1] + "ing"
        elif verb.endswith("y") and verb[-2] not in "aeiou":
            past = verb[:-1] + "ied"
            present_participle = verb + "ing"
        elif len(verb) >= 3 and verb[-1] not in "aeiouwxy" and verb[-2] in "aeiou":
            past = verb + verb[-1] + "ed"
            present_participle = verb + verb[-1] + "ing"
        else:
            past = verb + "ed"
            present_participle = verb + "ing"

        forms = {
            "past": past,
            "past_participle": past,
            "present_participle": present_participle,
        }

    return {
        "verb": verb,
        "base": verb,
        "third_person": verb + "s" if not verb.endswith(("s", "sh", "ch", "x", "o")) else verb + "es",
        **forms,
        "tenses": {
            "present_simple": f"I {verb}, he/she {verb}s",
            "past_simple": f"I {forms['past']}",
            "present_continuous": f"I am {forms['present_participle']}",
            "present_perfect": f"I have {forms['past_participle']}",
            "past_continuous": f"I was {forms['present_participle']}",
        },
    }


async def _translate(args: dict[str, Any]) -> dict[str, Any]:
    """Placeholder translation function."""
    # In production, integrate with a translation API
    return {
        "original": args["text"],
        "source_language": args.get("source_language", "en"),
        "target_language": args.get("target_language", "tr"),
        "note": "Translation service integration pending",
    }


def main() -> None:
    """Run the MCP server."""
    import asyncio
    from mcp.server.stdio import stdio_server

    async def run():
        async with stdio_server() as (read_stream, write_stream):
            await app.run(read_stream, write_stream, app.create_initialization_options())

    asyncio.run(run())


if __name__ == "__main__":
    main()
