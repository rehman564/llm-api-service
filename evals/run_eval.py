import json
import requests

API_URL = "http://127.0.0.1:8000/classify"

def run_evaluation():
    with open("evals/cases.json", "r", encoding="utf-8") as f:
        cases = json.load(f)

    total = len(cases)
    passed = 0

    print("--- Starting Evaluation Suite ---\n")

    for case in cases:
        payload = {"text": case["input"]}
        response = requests.post(API_URL, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            predicted = data.get("category")
            expected = case["expected_category"]

            if predicted == expected:
                print(f"✅ [{case['id']}] PASS | Expected: {expected} | Got: {predicted}")
                passed += 1
            else:
                print(f"❌ [{case['id']}] FAIL | Expected: {expected} | Got: {predicted}")
        else:
            print(f"⚠️ [{case['id']}] ERROR | HTTP Status: {response.status_code}")

    accuracy = (passed / total) * 100
    print(f"\n--- Accuracy: {accuracy:.1f}% ({passed}/{total} Passed) ---")

if __name__ == "__main__":
    run_evaluation()