import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from validators import is_cpc_formula, sanitize_ascii_ops
from prompts import (
    build_prompt_nl_to_cpc,
    build_prompt_cpc_to_nl,
    NL_TO_CPC_SYSTEM,
    CPC_TO_NL_SYSTEM,
)
from llm import generate_chat

# Carrega variáveis do .env (DeepSeek)
load_dotenv()

# Criação do app FastAPI
app = FastAPI(title="AI Logic Agent API (DeepSeek)")

# Middleware CORS (permite conexão do React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # em produção, troque por ["https://seusite.vercel.app"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelos de entrada
class NLToCPCPayload(BaseModel):
    sentence: str
    labels: dict = {}
    chosen_mode: str = "NL→CPC"

class CPCToNLPayload(BaseModel):
    formula: str
    labels: dict = {}
    chosen_mode: str = "CPC→NL"

# Endpoint de saúde (teste rápido)
@app.get("/health")
def health():
    return {"ok": True}

# Conversão NL → CPC
@app.post("/nl-to-cpc")
def nl_to_cpc(body: NLToCPCPayload):
    if body.chosen_mode != "NL→CPC":
        raise HTTPException(400, detail="Modo escolhido (dropdown) é NL→CPC, mas payload não corresponde.")

    user_prompt = build_prompt_nl_to_cpc(body.sentence, body.labels)
    raw = generate_chat(NL_TO_CPC_SYSTEM, user_prompt)

    first_line = raw.splitlines()[0].strip()
    first_line = sanitize_ascii_ops(first_line)

    if not is_cpc_formula(first_line):
        return {
            "ok": False,
            "formula": first_line,
            "raw": raw,
            "error": "Fórmula inválida pelo validador local."
        }

    return {"ok": True, "formula": first_line, "raw": raw}

# Conversão CPC → NL
@app.post("/cpc-to-nl")
def cpc_to_nl(body: CPCToNLPayload):
    if body.chosen_mode != "CPC→NL":
        raise HTTPException(400, detail="Modo escolhido (dropdown) é CPC→NL, mas payload não corresponde.")

    formula = sanitize_ascii_ops(body.formula.strip())
    if not is_cpc_formula(formula):
        raise HTTPException(400, detail="Fórmula CPC inválida (símbolos/parênteses).")

    user_prompt = build_prompt_cpc_to_nl(formula, body.labels)
    raw = generate_chat(CPC_TO_NL_SYSTEM, user_prompt)
    sentence = raw.splitlines()[0].strip()

    return {"ok": True, "sentence": sentence, "raw": raw}
