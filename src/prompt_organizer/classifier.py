"""Classificação do tipo de tarefa por palavras-chave.

Este módulo não conhece templates nem Markdown: recebe um texto e devolve o
nome de uma categoria. Por isso pode ser substituído por outro sistema no
futuro sem afetar o restante do projeto.

Como funciona:
  1. O texto e as palavras-chave são normalizados (minúsculas, sem acentos).
  2. Cada palavra-chave é procurada como palavra/expressão completa.
  3. Cada palavra-chave encontrada soma seu peso à categoria (uma vez só).
     Palavras genéricas valem 1; palavras específicas valem 2; expressões
     valem 3.
  4. Vence a categoria de maior pontuação. Se houver empate no topo ou
     nenhuma pontuação, o resultado é "general".
"""

import re
import unicodedata
from dataclasses import dataclass, field

GENERAL = "general"
MIN_SCORE = 1

# Para ajustar a classificação, edite apenas este dicionário.
# As chaves podem ter acentos; a normalização é feita automaticamente.
KEYWORDS: dict[str, dict[str, int]] = {
    "study": {
        "me ensine": 3, "me explique": 3,
        "aprender": 2, "estudar": 2, "ensine": 2, "explique": 2,
        "compreender": 2, "aula": 2, "conceito": 2, "exercício": 2,
        "matéria": 2,
        "entender": 1,
    },
    "creation": {
        "redigir": 2, "redija": 2,
        "criar": 1, "crie": 1, "escrever": 1, "escreva": 1,
        "desenvolver": 1, "desenvolva": 1, "elaborar": 1, "elabore": 1,
        "produzir": 1, "produza": 1, "inventar": 1, "invente": 1,
        "construir": 1, "construa": 1,
    },
    "analysis": {
        "analisar": 2, "análise": 2, "comparar": 2, "compare": 2,
        "comparação": 2, "investigar": 2, "investigue": 2,
        "examinar": 2, "examine": 2, "interpretar": 2, "interprete": 2,
        "avaliar": 1, "avalie": 1,
    },
    "summary": {
        "principais pontos": 3,
        "resumir": 2, "resuma": 2, "resumo": 2, "sintetizar": 2,
        "sintetize": 2, "síntese": 2, "condensar": 2, "condense": 2,
    },
    "review": {
        "avaliar texto": 3,
        "revisar": 2, "revise": 2, "revisão": 2, "corrigir": 2,
        "corrija": 2, "aprimorar": 2, "aprimore": 2,
        "melhorar": 1, "melhore": 1, "verificar": 1, "verifique": 1,
    },
}


@dataclass(frozen=True)
class ClassificationResult:
    """Resultado da classificação, com dados para depuração."""

    task_type: str
    scores: dict[str, int] = field(default_factory=dict)
    matches: dict[str, list[str]] = field(default_factory=dict)


def normalize(text: str) -> str:
    """Minúsculas, sem acentos e com espaços simplificados."""
    decomposed = unicodedata.normalize("NFKD", text)
    without_accents = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", without_accents.casefold()).strip()


def _compile(term: str) -> re.Pattern[str]:
    escaped = re.escape(normalize(term)).replace(r"\ ", " ")
    return re.compile(rf"(?<!\w){escaped}(?!\w)")


def _score_category(normalized_text: str, terms: dict[str, int]) -> tuple[int, list[str]]:
    """Soma os pesos das palavras-chave encontradas em uma categoria.

    Termos maiores são testados primeiro e o trecho encontrado é "apagado",
    para que "me explique" não conte também como "explique".
    """
    working = normalized_text
    score = 0
    found: list[str] = []
    for term in sorted(terms, key=len, reverse=True):
        pattern = _compile(term)
        if pattern.search(working):
            score += terms[term]
            found.append(term)
            working = pattern.sub(" ", working)
    return score, found


def classify(text: str) -> ClassificationResult:
    """Identifica o tipo provável de tarefa do pedido."""
    normalized_text = normalize(text)
    scores: dict[str, int] = {}
    matches: dict[str, list[str]] = {}
    for category, terms in KEYWORDS.items():
        scores[category], matches[category] = _score_category(normalized_text, terms)

    ranked = sorted(scores.values(), reverse=True)
    best = ranked[0]
    tied = len(ranked) > 1 and ranked[0] == ranked[1]
    if best < MIN_SCORE or tied:
        return ClassificationResult(GENERAL, scores, matches)

    winner = next(name for name, value in scores.items() if value == best)
    return ClassificationResult(winner, scores, matches)
