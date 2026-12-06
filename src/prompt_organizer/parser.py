"""Leitura e validação do arquivo de entrada."""

from pathlib import Path

ALLOWED_EXTENSION = ".txt"


class InputFileError(Exception):
    """Erro base para problemas com o arquivo de entrada."""


class FileMissingError(InputFileError):
    """O arquivo não existe (ou não é um arquivo comum)."""


class InvalidExtensionError(InputFileError):
    """O arquivo não possui a extensão .txt."""


class UnreadableFileError(InputFileError):
    """O arquivo não pôde ser lido ou não está em UTF-8."""


class EmptyRequestError(InputFileError):
    """O arquivo está vazio ou contém apenas espaços em branco."""


def validate_input_path(path: Path) -> None:
    """Verifica existência e extensão. Levanta InputFileError se inválido."""
    if not path.exists():
        raise FileMissingError(f"O arquivo '{path}' não foi encontrado.")
    if not path.is_file():
        raise FileMissingError(f"'{path}' não é um arquivo.")
    if path.suffix.lower() != ALLOWED_EXTENSION:
        raise InvalidExtensionError(
            f"O arquivo '{path}' não possui a extensão {ALLOWED_EXTENSION}."
        )


def _normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def read_request(path: Path) -> str:
    """Valida e lê o pedido em UTF-8.

    O conteúdo é devolvido sem nenhuma alteração, exceto a conversão das
    quebras de linha para "\\n" e a remoção de um BOM UTF-8 inicial.
    """
    validate_input_path(path)
    try:
        raw = path.read_bytes()
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise UnreadableFileError(
            f"O arquivo '{path}' não está codificado em UTF-8."
        ) from None
    except OSError as error:
        raise UnreadableFileError(
            f"Não foi possível ler '{path}': {error.strerror or error}."
        ) from None

    text = _normalize_newlines(text)
    if not text.strip():
        raise EmptyRequestError(f"O arquivo '{path}' está vazio.")
    return text
