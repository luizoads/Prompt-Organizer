"""Definição dos templates de prompt de cada categoria."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Template:
    key: str
    name: str
    objective: str
    guidelines: tuple[str, ...]
    output_format: tuple[str, ...]


TEMPLATES: dict[str, Template] = {
    "study": Template(
        key="study",
        name="Estudo e aprendizagem",
        objective=(
            "Ajudar a compreender o assunto descrito no pedido abaixo, "
            "com explicações didáticas e foco no entendimento."
        ),
        guidelines=(
            "Explique os conceitos de maneira clara.",
            "Priorize a compreensão, não apenas a resposta final.",
            "Utilize exemplos quando forem úteis.",
            "Respeite o nível de conhecimento indicado pelo usuário.",
        ),
        output_format=(
            "Explicação organizada, do mais simples ao mais detalhado.",
            "Exemplos quando ajudarem a compreender.",
            "Se o pedido envolver exercícios, mostre o raciocínio passo a passo.",
        ),
    ),
    "creation": Template(
        key="creation",
        name="Criação e escrita",
        objective="Produzir o conteúdo solicitado no pedido abaixo.",
        guidelines=(
            "Preserve o objetivo criativo original.",
            "Respeite o estilo, tom e características mencionados pelo usuário.",
            "Não acrescente requisitos criativos não solicitados.",
            "Produza o conteúdo no formato indicado.",
        ),
        output_format=(
            "O conteúdo solicitado, no formato indicado no pedido.",
            "Se nenhum formato for indicado, use o mais natural para o conteúdo.",
        ),
    ),
    "analysis": Template(
        key="analysis",
        name="Análise e comparação",
        objective="Analisar de forma estruturada o assunto descrito no pedido abaixo.",
        guidelines=(
            "Examine os elementos relevantes do pedido.",
            "Organize os argumentos e observações.",
            "Diferencie fatos, interpretações e opiniões quando pertinente.",
            "Evite conclusões que não sejam sustentadas pelo contexto.",
        ),
        output_format=(
            "Análise organizada em tópicos ou seções.",
            "Observações separadas de conclusões.",
            "Se houver comparação, apresente os pontos de forma lado a lado.",
        ),
    ),
    "summary": Template(
        key="summary",
        name="Resumo e síntese",
        objective="Sintetizar o conteúdo indicado no pedido abaixo.",
        guidelines=(
            "Identifique os pontos centrais.",
            "Preserve o significado original.",
            "Evite informações redundantes.",
            "Respeite a extensão solicitada, caso exista.",
        ),
        output_format=(
            "Resumo claro e conciso.",
            "Extensão e formato conforme indicado no pedido, se houver.",
        ),
    ),
    "review": Template(
        key="review",
        name="Revisão e correção",
        objective="Revisar o conteúdo indicado no pedido abaixo, identificando problemas e melhorias.",
        guidelines=(
            "Examine o conteúdo fornecido.",
            "Identifique problemas relevantes.",
            "Preserve a intenção e o estilo original quando possível.",
            "Explique as alterações quando isso for solicitado.",
        ),
        output_format=(
            "O conteúdo revisado ou os problemas encontrados, conforme o pedido.",
            "Lista das alterações, se o pedido solicitar explicações.",
        ),
    ),
    "general": Template(
        key="general",
        name="Pedido geral",
        objective="Atender ao pedido descrito abaixo.",
        guidelines=(
            "Siga o objetivo apresentado pelo usuário.",
            "Preserve o contexto e as restrições.",
            "Evite acrescentar requisitos não solicitados.",
            "Solicite esclarecimentos caso alguma informação essencial esteja ausente.",
        ),
        output_format=(
            "Resposta organizada e direta, no formato indicado no pedido.",
            "Se nenhum formato for indicado, use o mais adequado ao conteúdo.",
        ),
    ),
}

TEMPLATE_TYPES: tuple[str, ...] = tuple(TEMPLATES)


def get_template(key: str) -> Template:
    """Devolve o template da categoria; levanta KeyError se desconhecida."""
    return TEMPLATES[key]
