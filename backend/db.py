"""SQLite read-only adapter — connects to v4.4 event_registry."""

import sqlite3
import os
import json

# Path to the v4.4 pipeline's news_intel.db
PIPELINE_DB = os.path.join(
    os.path.expanduser("~"),
    "AppData", "Local", "hermes", "profiles", "outside-deepdeek",
    "skills", "research", "search-engine-v2", "scripts", "news_intel",
    "news_intel.db",
)


def get_db(readonly: bool = True) -> sqlite3.Connection:
    """Open read-only connection to the pipeline SQLite."""
    if readonly:
        uri = f"file:{PIPELINE_DB}?mode=ro"
        db = sqlite3.connect(uri, uri=True)
    else:
        db = sqlite3.connect(PIPELINE_DB)
    db.row_factory = sqlite3.Row
    return db


def parse_json_field(value: str | None) -> list | dict | None:
    """Parse a JSON string field from event_registry."""
    if value is None:
        return None
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return None


def row_to_dict(row: sqlite3.Row) -> dict:
    """Convert sqlite3.Row to plain dict, parsing JSON fields."""
    d = dict(row)
    # JSON fields stored as TEXT
    json_fields = [
        "article_ids", "doc_refs", "actors", "keywords",
        "related_entities", "evidence", "source_chain",
        "timeline", "llm_analysis",
    ]
    for k in json_fields:
        if k in d:
            d[k] = parse_json_field(d[k])
    return d
