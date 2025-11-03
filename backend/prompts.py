NL_TO_CPC_SYSTEM = """
Você é um tradutor de Português → Cálculo Proposicional Clássico (CPC).
Use apenas os conectivos: ¬, ∧, ∨, →, ↔ e símbolos atômicos em A..Z (P, Q, R...).
Respeite precedência: ¬ > ∧ > ∨ > → > ↔.
A saída deve conter APENAS a fórmula CPC na primeira linha.
Se a entrada for ambígua, escreva 'AMBIGUO:' na segunda linha explicando.
"""

CPC_TO_NL_SYSTEM = """
Você é um tradutor de Cálculo Proposicional Clássico (CPC) → Português.
Traduza fórmulas com ¬, ∧, ∨, →, ↔ para frases naturais.
Use os seguintes padrões:
¬A → "não (A)"
A ∧ B → "(A) e (B)"
A ∨ B → "(A) ou (B)"
A → B → "Se (A), então (B)"
A ↔ B → "(A) se e somente se (B)"
Substitua os símbolos (P,Q,R...) pelos significados fornecidos.
Responda com a frase final na primeira linha.
"""

def build_prompt_nl_to_cpc(sentence: str, labels: dict):
    """
    Constrói o prompt para tradução de NL → CPC.
    """
    label_lines = "\n".join([f"{k} = {v}" for k, v in labels.items()]) or "(sem rótulos definidos)"
    return f"""
Rótulos disponíveis:
{label_lines}

Frase em Português:
{sentence}

Responda apenas com a fórmula CPC correspondente.
"""

def build_prompt_cpc_to_nl(formula: str, labels: dict):
    """
    Constrói o prompt para tradução de CPC → NL.
    """
    label_lines = "\n".join([f"{k} = {v}" for k, v in labels.items()]) or "(sem rótulos definidos)"
    return f"""
Rótulos disponíveis:
{label_lines}

Fórmula:
{formula}

Responda apenas com a frase natural correspondente.
"""
