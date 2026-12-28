"""Run from this folder with: python -m unittest -v"""
import json
import unittest
from pathlib import Path

from missed_documents import missed_documents, warning

PLANS = {"Starter Plan Terms": ["Starter"], "Business Plan Terms": ["Business"],
         "Premier Plan Terms": ["Premier"], "Billing Guide": ["billing", "invoice"]}
NOTEBOOK = Path(__file__).parent.parent / "notebooks" / "round2_long_sources.ipynb"


def pilot_cases():
    """Read the ten round-two questions out of the notebook."""
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    source = next("".join(c["source"]) for c in cells if "CASES = json.loads" in "".join(c["source"]))
    return json.loads(source.split("r'''")[1].split("'''")[0])


class MissedDocumentTests(unittest.TestCase):
    QUESTION = "Compare the notice for the Starter, Business and Premier plans."

    def test_missed_document_is_reported(self):
        found = ["Starter Plan Terms", "Business Plan Terms", "Billing Guide"]
        self.assertEqual(missed_documents(self.QUESTION, PLANS, found), ["Premier Plan Terms"])

    def test_nothing_missed_gives_no_warning(self):
        self.assertEqual(warning(missed_documents(self.QUESTION, PLANS, list(PLANS))), "")

    def test_document_the_question_does_not_need_is_ignored(self):
        self.assertEqual(missed_documents("What is the Starter notice?", PLANS,
                                          ["Starter Plan Terms"]), [])

    def test_part_of_a_word_does_not_count(self):
        self.assertEqual(missed_documents("Who had the premiership?", PLANS, []), [])

    def test_misspelt_title_is_an_error_not_a_false_alarm(self):
        with self.assertRaises(ValueError):
            missed_documents(self.QUESTION, PLANS, ["Premier plan terms"])

    def test_on_the_pilot_questions(self):
        """It flags the two search-miss questions and none of the other eight."""
        flagged = {}
        for case in pilot_cases():
            titles = case.get("library") or list(case["sources"])
            library = {t: [t.split()[0]] for t in titles}       # "Dunlore Sustainability Report" -> "Dunlore"
            found = [t for t in titles if any(s.startswith(t) for s in case["sources"])]
            missed = missed_documents(case["question"], library, found)
            if missed:
                flagged[case["id"]] = missed
        self.assertEqual(flagged, {"R8": ["Dunlore Sustainability Report"], "R9": ["Premier Plan Terms"]})


if __name__ == "__main__":
    unittest.main()
