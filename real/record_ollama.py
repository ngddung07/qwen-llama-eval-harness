"""Record a local Ollama model with record.py, forcing replies to match a JSON schema.

Usage: python3 real/record_ollama.py MODEL HARDWARE OUTPUT.json [CASES.json]
Set QUESTION_TIMEOUT to change the limit of 60 seconds per question.
"""

import json
import os
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from record import NoRedirect, record

BASE = "http://127.0.0.1:11434"
SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
    },
    "required": ["answer", "confidence"],
    "additionalProperties": False,
}


def call(path, body=None, timeout=30):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data, {"Content-Type": "application/json"})
    with urllib.request.build_opener(NoRedirect).open(req, timeout=timeout) as response:
        return json.load(response)


def request(body, timeout=30):
    body = {
        **body,
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "prediction", "schema": SCHEMA, "strict": True},
        },
    }
    return call("/v1/chat/completions", body, timeout)


def main():
    model, hardware, output = sys.argv[1:4]
    cases_path = Path(sys.argv[4]) if len(sys.argv) > 4 else HERE / "cases.json"
    digest = next(m["digest"] for m in call("/api/tags")["models"] if m["name"] == model)
    # Load the model first, so the first latency is not the load time.
    # A cold load from disk can take longer than one question is allowed.
    request({"model": model, "messages": [{"role": "user", "content": "hi"}], "temperature": 0}, timeout=300)
    cases = json.loads(cases_path.read_text())
    limit = float(os.environ.get("QUESTION_TIMEOUT", 60))
    result, rows, skipped = None, [], []
    for case in cases:
        # One case at a time, so a slow or broken reply costs one question, not the whole run.
        # A skipped question keeps its label and gets no record: coverage drops.
        try:
            result = record([case], BASE + "/v1/chat/completions", model, digest[:12], hardware,
                            lambda body: request(body, limit))
        except (TimeoutError, json.JSONDecodeError) as exc:
            skipped.append({"id": case["id"], "reason": type(exc).__name__})
            print("skipped", case["id"], type(exc).__name__, flush=True)
            continue
        rows += result["records"]
    if result is None:
        sys.exit("no question was answered")
    result["records"] = rows
    result["labels"] = {c["id"]: c["expected"] for c in cases}
    result["skipped"] = skipped
    result["manifest"]["question_timeout_s"] = f"{limit:g}"
    result["manifest"]["prompt_revision"] += "+json-schema"
    Path(output).write_text(json.dumps(result, indent=2) + "\n")
    print("recorded", len(rows), "skipped", len(skipped), "->", output)


if __name__ == "__main__":
    main()
