"""The categories of "Exploring with AI", read from dist/ai-categories.js, which the site loads too.

Each concept carries one or more categories (concepts.py "categories"): its article is listed on each of
their tabs, with a tag for each under its title. The first is its main category: it decides when the concept
is written, and a link to the article opens its tab.
"""
import json
from pathlib import Path

from concepts import CONCEPTS

SOURCE = Path(__file__).resolve().parents[2] / "dist" / "ai-categories.js"
ASSIGNMENT = "window.fieldnotesAICategories = "
# Filed under when a review names no known concept.
FALLBACK = "fundamentals"


def read(path=SOURCE):
    """{key: {"zh-Hant": label, "en": label}}, in the order of the site's tabs."""
    script = path.read_text()
    categories, _ = json.JSONDecoder().raw_decode(script, script.index(ASSIGNMENT) + len(ASSIGNMENT))
    return {category["key"]: category for category in categories}


CATEGORIES = read()


def filed(concept_key):
    """The categories of a concept's article, its main one first, or None for a concept concepts.py does not list."""
    return next((list(c["categories"]) for c in CONCEPTS if c["key"] == concept_key), None)


def label(key, locale="zh-Hant"):
    """How a category is named: AI 應用."""
    return CATEGORIES[key][locale]
