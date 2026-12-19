"""The categories of "Exploring with AI", read from dist/ai-categories.js, which the site loads too.

Each concept is filed under one category (concepts.py "category"), the tab its article is shown
under, and may tag others ("tags"), which the article links to at its end.
"""
import json
from pathlib import Path

from concepts import CONCEPTS

SOURCE = Path(__file__).resolve().parents[2] / "dist" / "ai-categories.js"
ASSIGNMENT = "window.fieldnotesAICategories = "
# Filed under when a review names no known concept.
FALLBACK = "ai-fundamentals"


def read(path=SOURCE):
    """{key: {"zh-Hant": label, "en": label, "group": {"zh-Hant": title, "en": title} or None}}, in the site's order."""
    script = path.read_text()
    groups, _ = json.JSONDecoder().raw_decode(script, script.index(ASSIGNMENT) + len(ASSIGNMENT))
    return {category["key"]: {**category, "group": group.get("title")}
            for group in groups for category in group["categories"]}


CATEGORIES = read()


def filed(concept_key):
    """The category and tags of a concept's article, or None for a concept concepts.py does not list."""
    concept = next((c for c in CONCEPTS if c["key"] == concept_key), None)
    return (concept["category"], list(concept.get("tags", ()))) if concept else None


def label(key, locale="zh-Hant"):
    """How the review email names a category, with its group: 職務與專案 › SimplyLive."""
    category = CATEGORIES[key]
    group = category["group"]
    return (f"{group[locale]} › " if group else "") + category[locale]
