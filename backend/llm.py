import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL_ID = os.getenv("HF_MODEL_ID", "google/flan-t5-large")
HF_ENDPOINT = f"https://api-inference.huggingface.co/models/{HF_MODEL_ID}"

if not HF_TOKEN:
    raise RuntimeError("❌ HF_TOKEN não configurado no .env")

HEADERS = {
    "Authorization": f"Bearer {HF_TOKEN}",
    "Content-Type": "application/json",
}

def _post_inference(payload: dict) -> dict:
    """
    Chama a Inference API e retorna o JSON (dict).
    Usa wait_for_model=True para acordar modelo grátis (cold start).
    """
    payload.setdefault("options", {})
    payload["options"]["wait_for_model"] = True  # útil em modelos free/‘sleeping’

    resp = requests.post(HF_ENDPOINT, headers=HEADERS, json=payload, timeout=60)
    if resp.status_code != 200:
        raise RuntimeError(f"HuggingFace {resp.status_code}: {resp.text}")
    try:
        return resp.json()
    except json.JSONDecodeError:
        raise RuntimeError(f"Resposta não-JSON da HuggingFace: {resp.text[:300]}")

def _extract_text(data: dict) -> str:
    """
    Extrai texto da resposta (varia por modelo).
    Tenta formatos comuns: {'generated_text': '...'} ou [{'generated_text': '...'}]
    e fallback para 'data[0]["summary_text"]' (alguns pipelines).
    """
    # lista com dicts (ex.: T5 na Inference API)
    if isinstance(data, list) and data:
        if isinstance(data[0], dict):
            if "generated_text" in data[0]:
                return (data[0]["generated_text"] or "").strip()
            if "summary_text" in data[0]:
                return (data[0]["summary_text"] or "").strip()
        return json.dumps(data)  # fallback bruto para debug

    # dict único
    if isinstance(data, dict):
        if "generated_text" in data:
            return (data["generated_text"] or "").strip()
        # alguns modelos retornam {"error": "..."}
        if "error" in data:
            raise RuntimeError(f"HF Error: {data['error']}")
        return json.dumps(data)

    return str(data)

def generate_chat(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
    """
    Implementa a mesma assinatura que você já usa no api.py.
    Para modelos estilo T5/FLAN, enviamos tudo no campo 'inputs' (um texto único).
    """
    # reforçamos a instrução de "apenas a primeira linha"
    merged = (
        f"{system_prompt.strip()}\n\n"
        "INSTRUÇÕES:\n"
        "- Responda apenas na primeira linha conforme solicitado.\n"
        "- Use os símbolos lógicos exatos quando for o caso.\n\n"
        "ENTRADA DO USUÁRIO:\n"
        f"{user_prompt.strip()}"
    )

    payload = {
        "inputs": merged,
        "parameters": {
            "max_new_tokens": 128,
            "temperature": max(0.0, min(temperature, 1.0)),
            "top_p": 0.9,
            "return_full_text": False,  # em T5 ajuda a não repetir o prompt
        },
    }

    data = _post_inference(payload)
    text = _extract_text(data)
    # garante algo na primeira linha
    first_line = text.splitlines()[0].strip() if text else ""
    return first_line or text
