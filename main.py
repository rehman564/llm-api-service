import os
import json
import time
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from openai import OpenAI
from src.llm.schema import InputRequest, ClassificationOutput, CategoryEnum, UrgencyEnum
from src.llm.logger import log_call, log_quarantine

load_dotenv()

app = FastAPI()

client = OpenAI(
    base_url=os.environ.get("LLM_BASE_URL"),
    api_key=os.environ.get("LLM_API_KEY")
)

def load_prompt():
    prompt_path = os.path.join("prompts", "classify-v1.md")
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()

def clean_json_string(text: str) -> str:
    """Markdown code blocks (` ```json `) ko strip karta hai"""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
        text = text.rsplit("```", 1)[0]
    return text.strip()

@app.post("/classify", response_model=ClassificationOutput)
def classify_message(payload: InputRequest):
    # Stub Mode
    if os.environ.get("LLM_STUB") == "1":
        return ClassificationOutput(
            category=CategoryEnum.BUG,
            urgency=UrgencyEnum.HIGH,
            confidence=0.95,
            reason="Stubbed response for testing without calling LLM."
        )

    system_prompt = load_prompt()
    max_retries = 2
    timeout_seconds = 10.0

    for attempt in range(max_retries + 1):
        start_time = time.time()
        try:
            response = client.chat.completions.create(
                model=os.environ.get("LLM_MODEL"),
                temperature=0.0,
                timeout=timeout_seconds,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": json.dumps({"text": payload.text})}
                ]
            )
            
            latency = (time.time() - start_time) * 1000
            raw_content = response.choices[0].message.content or ""
            
            usage = response.usage
            prompt_tokens = usage.prompt_tokens if usage else 0
            completion_tokens = usage.completion_tokens if usage else 0

            # Step 1: Clean Markdown
            cleaned_json = clean_json_string(raw_content)

            # Step 2: JSON Parsing & Schema Validation
            try:
                parsed_dict = json.loads(cleaned_json)
                validated_output = ClassificationOutput(**parsed_dict)
                
                # Success log
                log_call(latency, prompt_tokens, completion_tokens, status="success")
                return validated_output

            except Exception as val_err:
                # Validation fail - Quarantine me daalo
                log_quarantine(raw_content, f"Validation Failed: {str(val_err)}")
                log_call(latency, prompt_tokens, completion_tokens, status="validation_error")

        except Exception as api_err:
            latency = (time.time() - start_time) * 1000
            log_call(latency, 0, 0, status=f"api_error: {str(api_err)}")
            if attempt < max_retries:
                time.sleep(1) # Simple exponential backoff retry
                continue

    # Fallback response agar retries bhi fail ho jayen
    return ClassificationOutput(
        category=CategoryEnum.OTHER,
        urgency=UrgencyEnum.LOW,
        confidence=0.0,
        reason="Fallback response triggered due to processing failure."
    )