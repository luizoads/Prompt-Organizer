"""Testes da interface de linha de comando (fluxo completo)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import contextlib
import io
import tempfile
import unittest
from unittest import mock

from prompt_organizer.main import (
    EXIT_CANCELLED,
    EXIT_INPUT_ERROR,
    EXIT_OK,
    EXIT_OUTPUT_ERROR,
    EXIT_USAGE_ERROR,
    main,
)

REQUEST = "Resuma o texto a seguir, com os principais pontos: ação e emoção."


class CliTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.input = self.dir / "pedido.txt"
        self.input.write_text(REQUEST, encoding="utf-8")

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()

    def test_default_output_name(self):
        code, out, _ = self.run_cli(self.input)
        self.assertEqual(code, EXIT_OK)
        output = self.dir / "pedido.md"
        self.assertTrue(output.exists())
        self.assertIn(str(output), out)
        content = output.read_text(encoding="utf-8")
        self.assertIn(REQUEST, content)
        self.assertIn("Resumo e síntese", content)

    def test_custom_output_path(self):
        target = self.dir / "meu_prompt.md"
        code, out, _ = self.run_cli(self.input, "-o", target)
        self.assertEqual(code, EXIT_OK)
        self.assertTrue(target.exists())
        self.assertFalse((self.dir / "pedido.md").exists())
        self.assertIn(str(target), out)

    def test_manual_type_overrides_classifier(self):
        code, out, _ = self.run_cli(self.input, "--type", "creation")
        self.assertEqual(code, EXIT_OK)
        content = (self.dir / "pedido.md").read_text(encoding="utf-8")
        self.assertIn("Criação e escrita", content)
        self.assertNotIn("Resumo e síntese", content)
        self.assertIn("manualmente", out)

    def test_invalid_manual_type(self):
        code, _, err = self.run_cli(self.input, "--type", "xyz")
        self.assertEqual(code, EXIT_USAGE_ERROR)
        self.assertIn("invalid choice", err)

    def test_missing_input(self):
        code, _, err = self.run_cli(self.dir / "nada.txt")
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertIn("não foi encontrado", err)

    def test_wrong_extension(self):
        wrong = self.dir / "pedido.md"
        wrong.write_text("x", encoding="utf-8")
        code, _, err = self.run_cli(wrong)
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertIn(".txt", err)

    def test_empty_input(self):
        self.input.write_text("  \n", encoding="utf-8")
        code, _, err = self.run_cli(self.input)
        self.assertEqual(code, EXIT_INPUT_ERROR)
        self.assertIn("vazio", err)
        self.assertFalse((self.dir / "pedido.md").exists())

    def test_output_with_wrong_extension(self):
        code, _, err = self.run_cli(self.input, "-o", self.dir / "saida.txt")
        self.assertEqual(code, EXIT_OUTPUT_ERROR)
        self.assertIn(".md", err)

    def test_output_directory_missing(self):
        code, _, _ = self.run_cli(self.input, "-o", self.dir / "nao" / "existe.md")
        self.assertEqual(code, EXIT_OUTPUT_ERROR)

    def test_overwrite_confirmed(self):
        output = self.dir / "pedido.md"
        output.write_text("antigo", encoding="utf-8")
        with mock.patch("builtins.input", return_value="s"):
            code, _, _ = self.run_cli(self.input)
        self.assertEqual(code, EXIT_OK)
        self.assertIn(REQUEST, output.read_text(encoding="utf-8"))

    def test_overwrite_declined_keeps_file(self):
        output = self.dir / "pedido.md"
        output.write_text("antigo", encoding="utf-8")
        with mock.patch("builtins.input", return_value=""):
            code, _, _ = self.run_cli(self.input)
        self.assertEqual(code, EXIT_CANCELLED)
        self.assertEqual(output.read_text(encoding="utf-8"), "antigo")

    def test_overwrite_without_terminal_is_declined(self):
        output = self.dir / "pedido.md"
        output.write_text("antigo", encoding="utf-8")
        with mock.patch("builtins.input", side_effect=EOFError):
            code, _, _ = self.run_cli(self.input)
        self.assertEqual(code, EXIT_CANCELLED)
        self.assertEqual(output.read_text(encoding="utf-8"), "antigo")

    def test_yes_flag_skips_confirmation(self):
        output = self.dir / "pedido.md"
        output.write_text("antigo", encoding="utf-8")
        with mock.patch("builtins.input", side_effect=AssertionError("não deve perguntar")):
            code, _, _ = self.run_cli(self.input, "--yes")
        self.assertEqual(code, EXIT_OK)
        self.assertIn(REQUEST, output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
