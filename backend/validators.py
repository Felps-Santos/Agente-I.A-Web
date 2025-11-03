import re

# Conjunto de caracteres permitidos em uma fórmula CPC
ALLOWED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ()¬∧∨→↔ ")

def is_cpc_formula(s: str) -> bool:
    """
    Verifica se a string é uma fórmula válida no Cálculo Proposicional Clássico.
    Regras básicas:
    - Contém apenas caracteres permitidos.
    - Tem pelo menos uma letra proposicional (A-Z).
    - Parênteses estão balanceados.
    """
    if any(ch not in ALLOWED for ch in s):
        return False

    if not re.search(r"[A-Z]", s):
        return False

    bal = 0
    for ch in s:
        if ch == "(":
            bal += 1
        elif ch == ")":
            bal -= 1
        if bal < 0:
            return False
    return bal == 0

def sanitize_ascii_ops(s: str) -> str:
    """
    Converte conectivos ASCII em símbolos lógicos.
    Exemplo:
    -> →, <-> ↔, ~ ¬, & ∧, | ∨
    """
    return (
        s.replace("->", "→")
         .replace("<->", "↔")
         .replace("~", "¬")
         .replace("&", "∧")
         .replace("|", "∨")
    )
