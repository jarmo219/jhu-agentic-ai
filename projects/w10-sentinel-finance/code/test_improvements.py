"""Run with: python -m unittest -v"""
import unittest

from improvements import (Chunk, TinyIndex, false_gaps, label_context,
                          lower_claim_contradictions, search_with_coverage, soften)

ALIASES = {"AUR": ("AUR", "Aurora"), "BOR": ("BOR", "Borealis"), "COB": ("COB", "Cobalt")}
INDEX = TinyIndex(
    [Chunk("AUR", f"Aurora AI initiatives and AI strategy {i}") for i in range(3)]
    + [Chunk("COB", "New silicon for running models on small devices")])
RULES = {r"\bproven\b": "reported", r"\bcures\b": "may help with"}


class CoverageTests(unittest.TestCase):
    QUERY = "Compare the AI initiatives of Aurora and Cobalt"

    def test_plain_search_misses_a_named_company(self):
        self.assertNotIn("COB", {c.source for c in INDEX.search(self.QUERY, 3)})

    def test_missed_company_is_added(self):
        chunks, added, unavailable = search_with_coverage(INDEX, self.QUERY, ALIASES, k=3)
        self.assertEqual((added, unavailable), (["COB"], []))
        self.assertIn("[COB report]", label_context(chunks))

    def test_company_without_a_document_is_reported(self):
        self.assertEqual(search_with_coverage(INDEX, "Tell me about Borealis", ALIASES)[2], ["BOR"])

    def test_part_of_a_word_is_not_a_company(self):
        self.assertEqual(search_with_coverage(INDEX, "Is this auroral light?", ALIASES, k=1)[1:], ([], []))


class SoftenTests(unittest.TestCase):
    def test_positive_claim_is_softened(self):
        self.assertEqual(soften("It is proven to work.", RULES), "It is reported to work.")

    def test_negative_claim_keeps_its_meaning(self):
        for text in ("It is not proven to work.", "It isn't proven.", "No tea cures insomnia."):
            self.assertEqual(soften(text, RULES), text)

    def test_negative_only_applies_to_its_own_clause(self):
        self.assertEqual(soften("It is not cheap, but it cures insomnia.", RULES),
                         "It is not cheap, but it may help with insomnia.")


class AnswerCheckTests(unittest.TestCase):
    def test_false_gap_is_caught(self):
        self.assertEqual(false_gaps("Cobalt was not detailed in the reports.", INDEX, ALIASES), ["COB"])

    def test_real_gap_is_allowed(self):
        self.assertEqual(false_gaps("Borealis was not covered in the reports.", INDEX, ALIASES), [])

    def test_ranking_that_contradicts_its_figures(self):
        values = {"AUR": 90, "BOR": 27, "COB": 79}
        self.assertEqual(lower_claim_contradictions(["AUR", "BOR", "COB"], values, "COB"), ["BOR"])
        self.assertEqual(lower_claim_contradictions(["AUR", "COB", "BOR"], values, "BOR"), [])


if __name__ == "__main__":
    unittest.main()
