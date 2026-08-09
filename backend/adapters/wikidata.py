"""Wikidata adapter.

Two-step lookup instead of a single SPARQL query: the Wikidata Query
Service times out on broad `wdt:P31/wdt:P279*` + label-CONTAINS scans, while
the indexed wbsearchentities endpoint returns candidates in well under a
second. We then batch-fetch claims for those candidates and keep only the
ones whose P31 (instance of) is a recognized visual-artwork type.
"""
import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://www.wikidata.org/w/api.php"
COMMONS_FILEPATH = "https://commons.wikimedia.org/wiki/Special:FilePath/{name}"

# instance-of QIDs treated as "this is a visual artwork"
ARTWORK_TYPES = {
    "Q3305213",   # painting
    "Q93184",     # drawing
    "Q860861",    # sculpture
    "Q11060274",  # print
    "Q125191",    # photograph
    "Q838948",    # work of art (generic)
    "Q17537576",  # creative work (very generic, kept last-resort)
}


def _first_claim_value(claims: dict, prop: str):
    vals = claims.get(prop) or []
    for c in vals:
        dv = c.get("mainsnak", {}).get("datavalue")
        if dv:
            return dv["value"]
    return None


class WikidataAdapter(Adapter):
    key = "wikidata"
    label = "Wikidata"
    label_ko = "위키데이터 (전 세계 통합 데이터)"
    needs_key = False
    homepage = "https://www.wikidata.org/"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
            r = await client.get(
                SEARCH_URL,
                params={
                    "action": "wbsearchentities",
                    "search": query,
                    "language": "en",
                    "format": "json",
                    "limit": min(limit * 3, 25),
                    "type": "item",
                },
            )
            r.raise_for_status()
            candidates = [x["id"] for x in r.json().get("search", [])]
            if not candidates:
                return []

            r2 = await client.get(
                SEARCH_URL,
                params={
                    "action": "wbgetentities",
                    "ids": "|".join(candidates),
                    "props": "claims|labels",
                    "languages": "en",
                    "format": "json",
                },
            )
            r2.raise_for_status()
            entities = r2.json().get("entities", {})

            artworks = []
            related_ids = set()
            for qid in candidates:
                ent = entities.get(qid, {})
                claims = ent.get("claims", {})
                p31 = {
                    c["mainsnak"]["datavalue"]["value"]["id"]
                    for c in claims.get("P31", [])
                    if c.get("mainsnak", {}).get("datavalue")
                }
                if not p31 & ARTWORK_TYPES:
                    continue
                creator = _first_claim_value(claims, "P170")
                inst = _first_claim_value(claims, "P195")
                if creator:
                    related_ids.add(creator["id"])
                if inst:
                    related_ids.add(inst["id"])
                artworks.append((qid, ent, claims, creator, inst))
                if len(artworks) >= limit:
                    break

            related_labels = {}
            if related_ids:
                r3 = await client.get(
                    SEARCH_URL,
                    params={
                        "action": "wbgetentities",
                        "ids": "|".join(related_ids),
                        "props": "labels",
                        "languages": "en",
                        "format": "json",
                    },
                )
                r3.raise_for_status()
                for rid, rent in r3.json().get("entities", {}).items():
                    related_labels[rid] = rent.get("labels", {}).get("en", {}).get("value", rid)

        results = []
        for qid, ent, claims, creator, inst in artworks:
            title = ent.get("labels", {}).get("en", {}).get("value") or query
            image_val = _first_claim_value(claims, "P18")
            image_url = COMMONS_FILEPATH.format(name=image_val.replace(" ", "_")) if image_val else None
            date_val = _first_claim_value(claims, "P571")
            year = date_val.get("time", "").lstrip("+").split("-")[0] if isinstance(date_val, dict) else ""
            results.append(
                Artwork(
                    source=self.key,
                    source_id=qid,
                    title=title,
                    artist=related_labels.get(creator["id"], "Unknown artist") if creator else "Unknown artist",
                    year=year,
                    institution=related_labels.get(inst["id"], "") if inst else "",
                    institution_country="",
                    image_url=image_url,
                    thumbnail_url=image_url,
                    license="See Wikimedia Commons file page for image rights",
                    is_public_domain=False,
                    source_url=f"https://www.wikidata.org/wiki/{qid}",
                    wikidata_qid=qid,
                )
            )
        return results
