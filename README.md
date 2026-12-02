# Qamh Vendor Validation (Groq starter implementation)

Python service for extracting fictional supplier registrations, validating fields, looking up existing vendors, and writing approval-ready JSON. A human at Qamh still approves every record.

## AI Provider Note

The original assignment specified Google's Gemini API.
During development, I faced difficulties obtaining and configuring
a usable Gemini API key within the available access limitations.

Therefore, I used Groq as an alternative provider with the
openai/gpt-oss-120b model to implement and test the extraction workflow.

The application currently uses GROQ_API_KEY.
This is a provider substitution and not an implementation using Gemini.

## Setup
1. Python 3.11+
2. `python -m venv .venv` then activate it.
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add `GROQ_API_KEY`.
5. Check `config.json`: model name, rate limit and paid-tier prices.
6. Run `python -m src.main`.

## Flow
`registration files -> LLM extraction -> Pydantic validation -> vendor lookup -> Python rules/decision -> approved/rejected/errors + logs`

## Important compatibility note
The assignment specifies Gemini via `google-genai`, Gemini structured output with a Pydantic response schema, and model-declared function calling. This starter is configured for Groq and uses JSON mode followed by Pydantic validation; it does **not** yet implement model-initiated function calling or Gemini's native response schema. If the rubric is strict, switch `llm_client.py` to Gemini and implement its function-calling round trip before submission. Do not claim those requirements are complete.

## Rules
Implements initial checks for R1-R7, R8 conflicts, R9 vendor matching, R10 same-run tax ID and R11 suspicious instructions. Review `data/validation_rules.md` against all edge cases before final submission.

## Known limitations
- Groq JSON mode is not identical to Gemini Pydantic structured output.
- Lookup currently expects vendor CSV columns `vendor_id`, `legal_name`, `tax_id`, `iban`, `status`; confirm exact headers.
- Retry/backoff and multi-round model tool calling need completion and mocked tests.
- Cost prices are placeholders; replace with the actual paid-tier rates for the selected model.
- Run the required 3 sample registrations first, inspect output, then run all 20.
