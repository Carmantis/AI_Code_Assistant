import os
import re
import json
from typing import Dict, Any
import httpx
from pydantic import BaseModel
from promt import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

PROVIDER = os.getenv("PROVIDER", "ollama").lower().strip()
USE_MOCK = os.getenv("USE_MOCK_MODEL", "0") == "1"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:14b")

class Generation(BaseModel):
    original: str
    commented: str
    test: str

def _build_user_prompt(code: str) -> str:
    return USER_PROMPT_TEMPLATE.format(code=code)

def _extract_json(text: str) -> Dict[str, Any]:
    """Be liberal in what we accept: strip fences, then try JSON; else grab the first {...} blob."""
    t = (text or "").strip()
    t = re.sub(r"^```(?:json)?\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        m = re.search(r"\{[\s\S]*\}", t)
        if not m:
            raise ValueError("Model did not return JSON.")
        return json.loads(m.group(0))

# model.py

def _call_ollama(code: str) -> Dict[str, Any]:
    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "format": "json",
        "keep_alive": 0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(code)},
        ],
        "options": {
            "temperature": 0.0,

            # === GPU & suorituskykyasetukset TÄHÄN: ===
            "num_gpu": 999,     # offloadaa mahdollisimman paljon GPU:lle
            # "gpu_layers": 999,

            # VRAM-budjetin mukaan säädettävät:
            "num_ctx": 4096,    # kontekstin pituus
            "num_batch": 64,    # batch-koko; pienennä jos tulee OOM
        },
    }
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat"
    with httpx.Client(timeout=60.0) as client:
        r = client.post(url, json=payload)
        r.raise_for_status()
        data = r.json()
        content = (data.get("message") or {}).get("content", "")
        return _extract_json(content)


def _mock_reply(code: str) -> Dict[str, Any]:
    return {
        "original": code,
        "commented": (
            '"""Example function that adds two integers."""\n' + code
            if "def " in code else
            '"""Example script that prints a greeting."""\n' + code
        ),
        "test": (
            "def test_example():\n    assert True\n"
        ),
    }

def reply(code: str) -> Dict[str, Any]:
    if USE_MOCK or PROVIDER != "ollama":
        raw = _mock_reply(code)
    else:
        raw = _call_ollama(code)

    raw["original"] = code
    raw.setdefault("commented", code)
    raw.setdefault("test", "def test_generated():\n    assert True\n")

    return Generation(**raw).model_dump()