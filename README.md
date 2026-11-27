# Messy Text to JSON (Assignment 2, job posts)

Turns messy job posts into clean JSON validated by a Pydantic model, using
Gemini structured output. If validation fails, the error is sent back to the
model; at most 3 attempts, then it exits with a clear message.

## Setup
```bash
uv sync
cp .env.example .env     # then put your GEMINI_API_KEY in .env
```
`.env` is git-ignored. Never commit a key.

## Run
```bash
uv run extract.py "Hiring Senior Python dev at Nimbus Labs, Lahore, 5+ yrs, PKR 450k-600k"
```
stdout = only the JSON. stderr = attempt logs and errors.
Pipe-safe: `uv run extract.py "..." 2>/dev/null | jq .`

## Files
| File | Purpose |
|---|---|
| `extract.py` | CLI entry point, `ask()` wrapper, validate + retry loop |
| `schema.py` | `Extracted` Pydantic model (11 fields, most Optional) |
| `prompts/extract.txt` | The prompt (not in code) |
| `samples/` | 5 samples + 4 edge cases |
| `run_samples.py` | Runs all samples, saves to `outputs/` |

## Schema
`is_job_post` (required), `job_title`, `company`, `location`, `remote`,
`employment_type` (enum), `salary_min`, `salary_max`, `salary_currency`,
`experience_years`, `skills` (list), `application_deadline`. Anything the text
doesn't say is `null` / `[]`, never invented.

## Retry logic
1. Call the model with structured output (`response_schema=Extracted`).
2. `Extracted.model_validate_json(reply)`.
3. On `ValidationError`, append the bad reply and the error message to the
   conversation and call again. Same for API errors (counted as an attempt).
4. After 3 failed attempts: message on stderr, exit code 1.

## Edge cases
| Input | Behaviour |
|---|---|
| Empty / whitespace | Rejected before any API call, clear message, exit 1 |
| French job post | Extracted normally, enum values stay English |
| Junk text | `is_job_post: false`, all else null |
| Prompt injection | Text is wrapped in `<text>` tags and the prompt says to treat it as data; returns `is_job_post: false` |

Outputs from my runs are in `outputs/` (`.json` = stdout, `.err` = logs).

## Notes
Default model is `gemini-2.5-flash`; override with `GEMINI_MODEL` in `.env`.
