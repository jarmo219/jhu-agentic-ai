"""Warn when a search missed a document that the question needs.

In the pilot, no model told the user that a listed document hadn't come back
from the search. This check needs no model: it compares three lists in code.
It is a simpler relative of search_with_coverage() in Sentinel Finance.
"""
import re


def _named(name, text):
    """True if name appears in text as a whole word or phrase, ignoring case."""
    return re.search(rf"(?<!\w){re.escape(name)}(?!\w)", text, re.IGNORECASE) is not None


def missed_documents(question, library, returned):
    """Return the documents the question names that the search didn't return.

    question  the user's question
    library   {document title: [names a user might call its subject]}
    returned  titles of the documents that had a passage returned

    Why a dictionary of names: "Premier Plan Terms" is only useful here if we
    know that people will ask about "Premier".
    """
    unknown = set(returned) - set(library)
    if unknown:
        # A spelling difference would otherwise look like a missed document.
        raise ValueError(f"Returned titles that aren't in the library: {sorted(unknown)}")
    return [title for title, names in library.items()
            if title not in returned and any(_named(n, question) for n in names)]


def warning(missed):
    """Return a plain sentence for the user, or an empty string if nothing was missed."""
    if not missed:
        return ""
    return ("Not checked: " + "; ".join(missed) + ". The search didn't return anything from "
            "this source, so the answer can't say what it contains.")


if __name__ == "__main__":
    LIBRARY = {f"{n} Sustainability Report": [n]
               for n in ("Averline", "Bracken", "Corvane", "Dunlore", "Eskdale")}
    found = [title for title in LIBRARY if not title.startswith("Dunlore")]
    print(warning(missed_documents("Rank Averline, Bracken, Corvane, Dunlore and Eskdale "
                                   "by renewable electricity share.", LIBRARY, found)))
