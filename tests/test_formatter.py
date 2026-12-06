"""Testes da montagem do Markdown e dos templates."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest

from prompt_organizer.formatter import build_markdown
from prompt_organizer.templates import TEMPLATE_TYPES, get_template

SECTIONS = (
    "## Objetivo",
    "## Contexto e pedido original",
    "## Diretrizes",
    "## Formato de saída esperado",
)


class BuildMarkdownTests(unittest.TestCase):
    def test_all_templates_have_all_sections(self):
        for key in TEMPLATE_TYPES:
            with self.subTest(key):
                md = build_markdown("pedido", get_template(key))
                for section in SECTIONS:
                    self.assertIn(section, md)

    def test_sections_are_in_order(self):
        md = build_markdown("pedido", get_template("general"))
        positions = [md.index(section) for section in SECTIONS]
        self.assertEqual(positions, sorted(positions))

    def test_general_template_guidelines(self):
        md = build_markdown("qualquer coisa", get_template("general"))
        self.assertIn("Solicite esclarecimentos", md)

    def test_original_request_is_preserved(self):
        original = "  Linha com acento: ação!\n\n# Não é título\n- não é lista\n  fim  "
        for key in TEMPLATE_TYPES:
            with self.subTest(key):
                md = build_markdown(original, get_template(key))
                self.assertIn(original, md)

    def test_original_with_code_fence_is_preserved(self):
        original = "Revise este código:\n```python\nprint('oi')\n```\n"
        md = build_markdown(original, get_template("review"))
        self.assertIn(original, md)
        self.assertIn("````text", md)

    def test_code_block_is_closed(self):
        md = build_markdown("texto", get_template("study"))
        self.assertEqual(md.count("```"), 2)

    def test_output_ends_with_single_newline(self):
        md = build_markdown("texto", get_template("summary"))
        self.assertTrue(md.endswith("\n"))
        self.assertFalse(md.endswith("\n\n"))

    def test_templates_have_distinct_titles(self):
        titles = {build_markdown("x", get_template(k)).splitlines()[0] for k in TEMPLATE_TYPES}
        self.assertEqual(len(titles), len(TEMPLATE_TYPES))


if __name__ == "__main__":
    unittest.main()
