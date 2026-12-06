"""Testes da classificação por palavras-chave."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest

from prompt_organizer.classifier import GENERAL, KEYWORDS, classify, normalize
from prompt_organizer.templates import TEMPLATES


class NormalizeTests(unittest.TestCase):
    def test_removes_accents_and_case(self):
        self.assertEqual(normalize("  ANÁLISE   Crítica "), "analise critica")


class ClassifyTests(unittest.TestCase):
    def kind(self, text):
        return classify(text).task_type

    def test_typical_requests(self):
        cases = {
            "study": "Quero aprender o conceito de recursão. Me explique com exemplos.",
            "creation": "Escreva um conto de terror curto sobre um farol.",
            "analysis": "Preciso analisar e comparar dois modelos de negócio.",
            "summary": "Resuma o texto abaixo destacando os principais pontos.",
            "review": "Revise e corrija meu texto, por favor.",
        }
        for expected, text in cases.items():
            with self.subTest(expected):
                self.assertEqual(self.kind(text), expected)

    def test_unknown_request_is_general(self):
        self.assertEqual(self.kind("Qual a capital da Austrália?"), GENERAL)

    def test_empty_text_is_general(self):
        self.assertEqual(self.kind("   "), GENERAL)

    def test_ignores_case(self):
        self.assertEqual(self.kind("RESUMA ESTE ARTIGO"), "summary")

    def test_ignores_accents_in_both_directions(self):
        self.assertEqual(self.kind("Faca uma analise do mercado"), "analysis")
        self.assertEqual(self.kind("Faça uma ANÁLISE do mercado"), "analysis")
        self.assertEqual(self.kind("Preciso de um resumo"), "summary")
        self.assertEqual(self.kind("Preciso de um RESUMO"), "summary")

    def test_matches_whole_words_only(self):
        # "aula" aparece dentro de "saulado", mas não como palavra.
        self.assertEqual(self.kind("o saulado chegou"), GENERAL)
        self.assertEqual(self.kind("sobre a aula de hoje"), "study")

    def test_multiword_expression(self):
        self.assertEqual(self.kind("Liste os principais pontos"), "summary")

    def test_expression_is_not_double_counted(self):
        scores = classify("me explique isso").scores
        self.assertEqual(scores["study"], 3)

    def test_tie_returns_general(self):
        result = classify("Explique e resuma")
        self.assertEqual(result.scores["study"], result.scores["summary"])
        self.assertEqual(result.task_type, GENERAL)

    def test_specific_word_beats_generic_word(self):
        # "crie" (genérica, 1) perde para "resumo" (específica, 2).
        self.assertEqual(self.kind("Crie um resumo do capítulo"), "summary")

    def test_review_expression_beats_generic_analysis_word(self):
        # "avaliar" sozinha é de análise (1); "avaliar texto" é de revisão (3).
        self.assertEqual(self.kind("Quero avaliar este dado"), "analysis")
        self.assertEqual(self.kind("Quero avaliar texto meu"), "review")

    def test_repeated_keyword_counts_once(self):
        self.assertEqual(classify("resumo resumo resumo").scores["summary"], 2)

    def test_result_exposes_matches(self):
        self.assertIn("resumir", classify("Preciso resumir isto").matches["summary"])


class KeywordTableTests(unittest.TestCase):
    def test_categories_have_templates(self):
        for category in KEYWORDS:
            self.assertIn(category, TEMPLATES)
        self.assertIn(GENERAL, TEMPLATES)

    def test_weights_are_positive(self):
        for terms in KEYWORDS.values():
            for weight in terms.values():
                self.assertGreater(weight, 0)


if __name__ == "__main__":
    unittest.main()
