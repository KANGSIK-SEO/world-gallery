"""Cross-source duplicate merging.

Per the project's stated criterion, we deduplicate on Wikidata QID when an
adapter can supply one (the only reliable cross-institution identifier
available without a full entity-resolution model), and otherwise treat each
(source, institution-id) pair as unique. When two records share a dedupe
key, we keep the richer one (has image > has artist > has year) and record
the alternate sources it was seen in, so the UI can show "also in: ...".
"""
from .adapters.base import Artwork


def _richness(a: Artwork) -> tuple:
    return (
        bool(a.image_url),
        a.artist != "Unknown artist" and a.artist != "Unknown maker",
        bool(a.year),
        not a.is_sample,
    )


def merge_artworks(artworks: list[Artwork]) -> list[dict]:
    groups: dict[str, list[Artwork]] = {}
    for a in artworks:
        groups.setdefault(a.dedupe_key, []).append(a)

    merged = []
    for key, items in groups.items():
        best = max(items, key=_richness)
        d = best.to_dict()
        d["also_in"] = sorted({i.source for i in items if i.source != best.source})
        d["dedupe_key"] = key
        merged.append(d)
    return merged
