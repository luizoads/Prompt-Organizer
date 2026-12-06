"""Testes da leitura e validação do arquivo de entrada."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import tempfile
import unittest

from prompt_organizer.parser import (
    EmptyRequestError,
    FileMissingError,
    InvalidExtensionError,
    UnreadableFileError,
    read_request,
)


class ReadRequestTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def write(self, name, content, mode="w"):
        path = self.dir / name
        if mode == "wb":
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def test_reads_utf8_with_accents(self):
        path = self.write("pedido.txt", "Explique a fotossíntese — é fácil? ção ñ 日本")
        self.assertEqual(read_request(path), "Explique a fotossíntese — é fácil? ção ñ 日本")

    def test_preserves_content_exactly(self):
        text = "  linha 1\n\n   linha 2 com espaços   \n"
        self.assertEqual(read_request(self.write("a.txt", text)), text)

    def test_normalizes_windows_newlines(self):
        path = self.write("a.txt", b"a\r\nb\r\n", mode="wb")
        self.assertEqual(read_request(path), "a\nb\n")

    def test_accepts_utf8_bom(self):
        path = self.write("a.txt", "\ufeffolá".encode("utf-8"), mode="wb")
        self.assertEqual(read_request(path), "olá")

    def test_accepts_uppercase_extension(self):
        self.assertEqual(read_request(self.write("A.TXT", "oi")), "oi")

    def test_missing_file(self):
        with self.assertRaises(FileMissingError):
            read_request(self.dir / "nao_existe.txt")

    def test_directory_is_not_a_file(self):
        (self.dir / "pasta.txt").mkdir()
        with self.assertRaises(FileMissingError):
            read_request(self.dir / "pasta.txt")

    def test_invalid_extension(self):
        with self.assertRaises(InvalidExtensionError):
            read_request(self.write("pedido.md", "conteúdo"))

    def test_empty_file(self):
        with self.assertRaises(EmptyRequestError):
            read_request(self.write("vazio.txt", ""))

    def test_whitespace_only_file(self):
        with self.assertRaises(EmptyRequestError):
            read_request(self.write("espacos.txt", " \n\t  \n"))

    def test_invalid_utf8(self):
        path = self.write("latin.txt", "ação".encode("latin-1"), mode="wb")
        with self.assertRaises(UnreadableFileError):
            read_request(path)


if __name__ == "__main__":
    unittest.main()
