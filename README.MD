# LLM Customer Support Message Classifier API

A production-ready FastAPI service that integrates OpenRouter LLMs to classify customer support messages into categories and urgency levels with structured JSON output, fallback handling, and evaluation tests.

## Features
- **FastAPI Backend**: Clean and fast REST API endpoints.
- **Pydantic Validation**: Strict output schema enforcement.
- **Stub Mode**: Support for local offline testing using `LLM_STUB=1`.
- **Versioned Prompts**: Isolated prompt files in `prompts/classify-v1.md`.
- **Resilience & Retry**: Automatic retry mechanism and standard fallback outputs on API failures.
- **Logging & Quarantine**: Logs API call metrics to `logs/calls.jsonl` and invalid responses to `logs/quarantine.jsonl`.
- **Evaluation Suite**: Built-in evaluation test cases achieving 100% classification accuracy.

---

## Project Structure

```text
ai-api-assignment/
├── evals/
│   ├── cases.json
│   └── run_eval.py
├── logs/
│   ├── calls.jsonl
│   └── quarantine.jsonl
├── prompts/
│   └── classify-v1.md
├── src/
│   └── llm/
│       ├── hello.py
│       ├── logger.py
│       └── schema.py
├── .env.example
├── .gitignore
├── JOB-CARD.md
├── main.py
├── README.md
└── requirements.txt