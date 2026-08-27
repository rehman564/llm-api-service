import os
import json
from datetime import datetime

LOGS_DIR = "logs"
CALLS_LOG = os.path.join(LOGS_DIR, "calls.jsonl")
QUARANTINE_LOG = os.path.join(LOGS_DIR, "quarantine.jsonl")

os.makedirs(LOGS_DIR, exist_ok=True)

def log_call(latency_ms: float, prompt_tokens: int, completion_tokens: int, status: str):
    # OpenRouter free models ki cost $0 hoti hai
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "latency_ms": round(latency_ms, 2),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "estimated_cost_usd": 0.0,
        "status": status
    }
    with open(CALLS_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

def log_quarantine(raw_response: str, reason: str):
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "raw_response": raw_response,
        "quarantine_reason": reason
    }
    with open(QUARANTINE_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")