"""The categories and tags of "Exploring with AI", read from dist/ai-categories.js, which the site loads too.

Each concept sits in one category (concepts.py "category"), the field it belongs to: its article is listed
under it in the site's list of articles, and the writer takes turns among the categories. A concept can
also carry tags (concepts.py "tags"): topic tags, threads across the categories such as evaluation
metrics, and experience tags, which link the article to the entry of Hector's work or research it draws on.
"""
import json
from pathlib import Path

from concepts import CONCEPTS

SOURCE = Path(__file__).resolve().parents[2] / "dist" / "ai-categories.js"
CATEGORIES_NAME = "window.fieldnotesAICategories = "
TAGS_NAME = "window.fieldnotesAITags = "
# Filed under when a review names no known concept.
FALLBACK = "ml-foundations"


def read(path=SOURCE, name=CATEGORIES_NAME):
    """{key: {"zh-Hant": label, "en": label, ...}}, in the order of the site's list of articles."""
    script = path.read_text()
    items, _ = json.JSONDecoder().raw_decode(script, script.index(name) + len(name))
    return {item["key"]: item for item in items}


CATEGORIES = read()
TAGS = read(name=TAGS_NAME)


def filed(concept_key):
    """Where a concept's article goes, {"category": key, "tags": [key, ...]}, or None for a concept concepts.py
    does not list."""
    concept = next((c for c in CONCEPTS if c["key"] == concept_key), None)
    return {"category": concept["category"], "tags": list(concept["tags"])} if concept else None


def label(key, locale="zh-Hant"):
    """How a category is named: 電腦視覺."""
    return CATEGORIES[key][locale]


def tag_label(key, locale="zh-Hant"):
    """How a tag is named: 評估指標, or for an experience tag, the place: 工研院."""
    return TAGS[key][locale]
