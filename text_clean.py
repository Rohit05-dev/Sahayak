"""
Fixes a common PDF-extraction artifact seen in the NDMA documents, where
certain fonts cause words to extract with spaces between every letter,
e.g. "Ca p aCi t y De v e l o pMeNt" instead of "Capacity Development".

This matters because leaving it as-is would quietly hurt retrieval quality
(TF-IDF/embeddings would treat "Ca", "p", "aCi", "t", "y" as unrelated
tokens instead of the word "Capacity").
"""

import re

# Matches runs of 4+ single (non-space) characters separated by single spaces
_SPACED_RUN = re.compile(r"(?:(?<=\s)|^)((?:\S ){3,}\S)(?=\s|$)")


def fix_spaced_words(text: str) -> str:
    def collapse(match):
        return match.group(1).replace(" ", "")
    return _SPACED_RUN.sub(collapse, text)


def clean_text(text: str) -> str:
    text = fix_spaced_words(text)
    # normalize whitespace
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


if __name__ == "__main__":
    sample = "Ca p aCi t y De v e l o pMeNt\n55\nother facilities to promote proper maintenance"
    print(clean_text(sample))
