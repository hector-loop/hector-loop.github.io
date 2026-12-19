"""The categories of "Exploring with AI", read from dist/ai-categories.js, which the site loads too.

Each concept is filed under one category (concepts.py "category"), the tab its article is shown under.
"""
import json
from pathlib import Path

from concepts import CONCEPTS

SOURCE = Path(__file__).resolve().parents[2] / "dist" / "ai-categories.js"
ASSIGNMENT = "window.fieldnotesAICategories = "
# Filed under when a review names no known concept.
FALLBACK = "others"


def read(path=SOURCE):
    """{key: {"zh-Hant": label, "en": label}}, in the order of the site's tabs."""
    script = path.read_text()
    categories, _ = json.JSONDecoder().raw_decode(script, script.index(ASSIGNMENT) + len(ASSIGNMENT))
    return {category["key"]: category for category in categories}


CATEGORIES = read()


def filed(concept_key):
    """The category of a concept's article, or None for a concept concepts.py does not list."""
    return next((c["category"] for c in CONCEPTS if c["key"] == concept_key), None)


def label(key, locale="zh-Hant"):
    """How a category is named: AI 應用."""
    return CATEGORIES[key][locale]
