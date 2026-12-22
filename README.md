# Ticket Summarizer API (FastAPI)

A REST API that summarizes customer support tickets using an LLM, validates structured responses with Pydantic, and provides a safe fallback when the LLM returns invalid output or fails.

## Features

- FastAPI REST endpoint: `POST /summarize-ticket`
- Pydantic request and response validation.
- Structured LLM prompts with JSON output.
- Automatic retry when the LLM returns invalid JSON.
- Safe fallback summary when LLM requests fail.
- Pytest test cases for validation, retries, and failures.

## API Endpoint

**POST** `/summarize-ticket`

### Request

```json
{
  "ticket_id": "T-101",
  "text": "Customer was charged twice for the same subscription."
}
```

### Response

```json
{
  "ticket_id": "T-101",
  "summary": "Customer was charged twice.",
  "category": "billing",
  "priority": "high",
  "action_items": ["Review duplicate payment"],
  "source": "llm",
  "needs_review": false
}
```

## Installation

```bash
python -m pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app:app --reload
```

Open Swagger documentation:

`http://127.0.0.1:8000/docs`

## Run Tests

```bash
pytest -q
```

No API key is required for the automated tests because the LLM is mocked.

## LLM Configuration

Configure these environment variables to connect an OpenAI-compatible LLM API:

- `LLM_BASE_URL`
- `LLM_API_KEY`
- `LLM_MODEL`

Without these variables, the endpoint uses its fallback response.

## Edge Cases Tested

1. Invalid input: blank text, missing fields, extra fields, or text exceeding the length limit. Expected: HTTP 422.
2. Invalid LLM output: malformed JSON or incorrect response schema. Expected: retry followed by fallback if necessary.
3. LLM provider failure: timeout, connection error, or HTTP error. Expected: safe fallback response.

## Technologies Used

Python, FastAPI, Pydantic, HTTPX, Pytest, and LLM APIs.

## Author

Pankaj Gangurde

GitHub: https://github.com/Pankaj0028

