"""Common schema every museum adapter normalizes into."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Artwork:
    source: str                 # adapter key, e.g. "met", "aic", "wikidata"
    source_id: str              # ID within that source's own system
    title: str
    artist: str = "Unknown artist"
    year: str = ""
    institution: str = ""
    institution_country: str = ""
    image_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    license: str = "Unknown"    # "CC0" | "Public Domain" | "CC BY" | "All Rights Reserved" | "Unknown"
    is_public_domain: bool = False
    source_url: str = ""
    wikidata_qid: Optional[str] = None
    is_sample: bool = False     # True => not a live API response, clearly-marked realistic sample data

    @property
    def dedupe_key(self) -> str:
        """Key used for cross-source duplicate merging.

        Wikidata QID is the strongest cross-institution identifier we have
        access to without a full entity-resolution pipeline, so we prefer it
        when an adapter can supply one. Otherwise the artwork is only
        guaranteed unique within its own source, so we fall back to
        "<source>:<institution id>".
        """
        if self.wikidata_qid:
            return f"qid:{self.wikidata_qid}"
        return f"{self.source}:{self.source_id}"

    def to_dict(self) -> dict:
        return asdict(self)


class Adapter:
    """Base interface every museum/data-source adapter implements."""

    key: str = "base"
    label: str = "Base"
    label_ko: str = "베이스"
    needs_key: bool = False
    homepage: str = ""

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        raise NotImplementedError

    def is_configured(self) -> bool:
        """Whether this adapter can hit the live API (vs. sample fallback)."""
        return True
