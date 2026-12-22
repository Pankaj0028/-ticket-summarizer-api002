# Ticket Summarizer (FastAPI)

`POST /summarize-ticket` takes `{ticket_id, text}` and returns a structured summary.

## Run
    pip install -r requirements.txt
    export LLM_BASE_URL=...  LLM_API_KEY=...  LLM_MODEL=...   # any OpenAI-compatible API
    uvicorn app:app --reload      # docs at http://127.0.0.1:8000/docs
    pytest -q                     # no API key needed

Without the three variables, the endpoint still responds using the fallback.

## Design
- Pydantic validates both the request and the model's output.
- Ticket text is JSON-encoded and declared as data, which reduces (not eliminates) prompt injection.
- Invalid output gets one repair retry. Failed calls get one retry.
- After that, a truncated copy of the ticket is returned with `source="fallback"` and `needs_review=true`.

## Example response
    {"ticket_id": "T-1", "summary": "Charged twice.", "category": "billing",
     "priority": "high", "action_items": ["Refund duplicate"],
     "source": "llm", "needs_review": false}

## Edge cases (Postman / pytest)
| Case | Input or condition | Expected |
|---|---|---|
| Bad input | blank text, over 8000 chars, missing or extra field | 422, no LLM call |
| Bad LLM output | prose, or `priority: "URGENT"` | retry, then 200 fallback |
| Provider failure | timeout, connection or HTTP error | 200 fallback |

## Not included
Authentication, rate limiting, PII redaction and backoff between retries.
