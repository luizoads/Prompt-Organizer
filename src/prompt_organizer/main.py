"""Interface de linha de comando e coordenação do fluxo."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .classifier import classify
from .formatter import build_markdown
from .parser import InputFileError, read_request
from .templates import TEMPLATE_TYPES, get_template

EXIT_OK = 0
EXIT_INPUT_ERROR = 1
EXIT_USAGE_ERROR = 2
EXIT_OUTPUT_ERROR = 3
EXIT_CANCELLED = 4

OUTPUT_EXTENSION = ".md"


class OutputError(Exception):
    """Problema com o caminho ou a escrita do arquivo de saída."""


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Transforma um pedido em texto livre (.txt) em um prompt "
        "estruturado em Markdown. Funciona offline, sem IA.",
    )
    parser.add_argument("input", type=Path, help="arquivo .txt com o pedido")
    parser.add_argument(
        "-o", "--output", type=Path,
        help="caminho do arquivo .md de saída (padrão: mesmo nome do .txt)",
    )
    parser.add_argument(
        "--type", dest="task_type", choices=TEMPLATE_TYPES,
        help="força um tipo de template, ignorando a classificação automática",
    )
    parser.add_argument(
        "-y", "--yes", action="store_true",
        help="sobrescreve o arquivo de saída sem pedir confirmação",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def resolve_output_path(input_path: Path, output_arg: Path | None) -> Path:
    if output_arg is None:
        return input_path.with_suffix(OUTPUT_EXTENSION)
    if output_arg.suffix.lower() != OUTPUT_EXTENSION:
        raise OutputError(
            f"O arquivo de saída '{output_arg}' deve ter a extensão {OUTPUT_EXTENSION}."
        )
    if output_arg.is_dir():
        raise OutputError(f"'{output_arg}' é um diretório, não um arquivo.")
    if not output_arg.parent.exists():
        raise OutputError(f"O diretório '{output_arg.parent}' não existe.")
    return output_arg


def confirm_overwrite(path: Path) -> bool:
    try:
        answer = input(f"O arquivo '{path}' já existe. Sobrescrever? [s/N]: ")
    except EOFError:
        return False
    return answer.strip().casefold() in {"s", "sim", "y", "yes"}


def choose_task_type(text: str, manual_type: str | None) -> tuple[str, str]:
    """Devolve (tipo, origem). A escolha manual prevalece sobre a automática."""
    if manual_type is not None:
        return manual_type, "escolhido manualmente"
    return classify(text).task_type, "detectado automaticamente"


def _write_output(path: Path, content: str) -> None:
    try:
        path.write_text(content, encoding="utf-8", newline="\n")
    except OSError as error:
        raise OutputError(
            f"Não foi possível gravar '{path}': {error.strerror or error}."
        ) from None


def run(args: argparse.Namespace) -> int:
    try:
        text = read_request(args.input)
    except InputFileError as error:
        print(f"Erro: {error}", file=sys.stderr)
        return EXIT_INPUT_ERROR

    try:
        output_path = resolve_output_path(args.input, args.output)
        if output_path.exists() and not args.yes and not confirm_overwrite(output_path):
            print("Operação cancelada. Nenhum arquivo foi alterado.", file=sys.stderr)
            return EXIT_CANCELLED
        task_type, origin = choose_task_type(text, args.task_type)
        _write_output(output_path, build_markdown(text, get_template(task_type)))
    except OutputError as error:
        print(f"Erro: {error}", file=sys.stderr)
        return EXIT_OUTPUT_ERROR

    print(f"Template: {task_type} ({origin})")
    print(f"Prompt gerado com sucesso: {output_path}")
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exit_info:
        return int(exit_info.code or 0)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
