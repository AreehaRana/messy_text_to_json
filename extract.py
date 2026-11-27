"""Usage: uv run extract.py "your messy text here"

Prints ONLY the validated JSON to stdout. Logs and errors go to stderr.
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from schema import Extracted

MAX_ATTEMPTS = 3
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
PROMPT_PATH = Path(__file__).parent / "prompts" / "extract.txt"


def log(msg: str) -> None:
    print(msg, file=sys.stderr)


def ask(client: genai.Client, system_prompt: str, contents: list) -> str:
    """One model call with structured output. Returns the raw JSON text."""
    response = client.models.generate_content(
        model=MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=Extracted,
            temperature=0,
        ),
    )
    return response.text or ""


def extract(text: str) -> Extracted:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("Error: GEMINI_API_KEY is not set (put it in .env).")

    client = genai.Client(api_key=api_key)
    system_prompt = PROMPT_PATH.read_text(encoding="utf-8")

    contents = [
        types.Content(role="user", parts=[types.Part(text=f"<text>\n{text}\n</text>")])
    ]

    last_error = "unknown error"
    for attempt in range(1, MAX_ATTEMPTS + 1):
        log(f"[attempt {attempt}/{MAX_ATTEMPTS}] calling {MODEL}")
        try:
            raw = ask(client, system_prompt, contents)
        except Exception as e:  # network / API error
            last_error = f"API error: {e}"
            log(f"[attempt {attempt}] {last_error}")
            continue

        try:
            result = Extracted.model_validate_json(raw)
            log(f"[attempt {attempt}] validation passed")
            return result
        except ValidationError as e:
            last_error = str(e)
            log(f"[attempt {attempt}] validation failed:\n{last_error}")
            # Send the bad reply AND the error back so the model can fix it.
            contents.append(types.Content(role="model", parts=[types.Part(text=raw)]))
            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part(
                            text="Your reply failed validation with this error:\n"
                            f"{last_error}\n"
                            "Return corrected JSON that matches the schema exactly."
                        )
                    ],
                )
            )

    raise SystemExit(
        f"Error: no valid JSON after {MAX_ATTEMPTS} attempts. Last error: {last_error}"
    )


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit('Usage: uv run extract.py "your messy text here"')
    text = sys.argv[1]
    if not text.strip():
        raise SystemExit("Error: input text is empty.")
    result = extract(text)
    print(result.model_dump_json(indent=2))  # the only thing on stdout


if __name__ == "__main__":
    main()
