"""Dataset + lookup logic. The dataset is the product; this is its guardrail.

Every entry must carry a verification date, a source and a confidence level.
An entry without them is a rumor, and rumors are what make agents send users
hunting for buttons that do not exist on that surface.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

STATUSES = {"supported", "unsupported", "partial", "unknown"}
CONFIDENCE = {"high", "medium", "low"}
_SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


@dataclass
class Entry:
    platform: str
    surface: str
    feature: str
    status: str
    how: str | None
    verified_at: str
    source: str
    confidence: str
    notes: str = ""

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.platform, self.surface, self.feature)


def default_data_path() -> Path:
    # Repo layout: data/ sits beside src/. Installed layout: bundled copy.
    here = Path(__file__).resolve()
    for candidate in (here.parent / "surfaces.json",
                      here.parents[2] / "data" / "surfaces.json"):
        if candidate.exists():
            return candidate
    return here.parent / "surfaces.json"


def load_entries(path: str | Path | None = None) -> list[Entry]:
    raw = json.loads(Path(path or default_data_path()).read_text("utf-8"))
    return [Entry(**e) for e in raw["entries"]]


def validate_entries(entries: list[Entry]) -> list[str]:
    errors, seen = [], set()
    for e in entries:
        label = "/".join(e.key)
        for field in ("platform", "surface", "feature"):
            if not _SLUG.match(getattr(e, field)):
                errors.append(f"{label}: {field} must be kebab-case")
        if e.status not in STATUSES:
            errors.append(f"{label}: status {e.status!r} not in {sorted(STATUSES)}")
        if e.confidence not in CONFIDENCE:
            errors.append(f"{label}: confidence {e.confidence!r} invalid")
        try:
            date.fromisoformat(e.verified_at)
        except ValueError:
            errors.append(f"{label}: verified_at {e.verified_at!r} is not an ISO date")
        if len(e.source.strip()) < 10:
            errors.append(f"{label}: source too thin — say how this was verified")
        if e.status == "supported" and not (e.how and e.how.strip()):
            errors.append(f"{label}: supported entries must say how")
        if e.key in seen:
            errors.append(f"{label}: duplicate entry")
        seen.add(e.key)
    return errors


def check(entries: list[Entry], platform: str, feature: str,
          surface: str | None = None) -> list[Entry]:
    """All entries for a platform+feature, optionally narrowed to one surface.

    Returns every surface when surface is omitted, because 'supported
    somewhere' is exactly the answer that misleads: the entry point may
    exist in the app and not on the web.
    """
    return [e for e in entries
            if e.platform == platform and e.feature == feature
            and (surface is None or e.surface == surface)]


def stale_entries(entries: list[Entry], max_age_days: int = 90,
                  today: date | None = None) -> list[Entry]:
    today = today or date.today()
    return [e for e in entries
            if (today - date.fromisoformat(e.verified_at)).days > max_age_days]
