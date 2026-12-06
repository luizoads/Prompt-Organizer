"""Montagem do Markdown final."""

import re

from .templates import Template


def _fence_for(text: str) -> str:
    """Cerca de código mais longa que qualquer sequência de crases no texto."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    return "`" * max(3, longest + 1)


def _bullets(items: tuple[str, ...]) -> str:
    return "\n".join(f"- {item}" for item in items)


def build_markdown(request_text: str, template: Template) -> str:
    """Monta o prompt estruturado.

    O pedido original é inserido integralmente em um bloco de código, para
    que nenhuma formatação Markdown do texto seja interpretada ou alterada.
    """
    fence = _fence_for(request_text)
    body = request_text if request_text.endswith("\n") else request_text + "\n"
    return (
        f"# Prompt: {template.name}\n\n"
        f"## Objetivo\n\n{template.objective}\n\n"
        "## Contexto e pedido original\n\n"
        "Pedido do usuário, preservado sem alterações:\n\n"
        f"{fence}text\n{body}{fence}\n\n"
        f"## Diretrizes\n\n{_bullets(template.guidelines)}\n\n"
        f"## Formato de saída esperado\n\n{_bullets(template.output_format)}\n"
    )
