import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://api.europeana.eu/record/v2/search.json"

_SAMPLE = [
    Artwork(
        source="europeana", source_id="sample-1", title="Girl with a Pearl Earring",
        artist="Johannes Vermeer", year="c. 1665", institution="Mauritshuis (via Europeana)",
        institution_country="Netherlands", image_url=None, thumbnail_url=None,
        license="Public Domain (sample)", is_public_domain=True,
        source_url="https://www.europeana.eu/en/search?query=vermeer", wikidata_qid=None,
        is_sample=True,
    ),
]


class EuropeanaAdapter(Adapter):
    key = "europeana"
    label = "Europeana (3,000+ European institutions)"
    label_ko = "유로피아나 (유럽 3천여 기관 통합)"
    needs_key = True
    homepage = "https://www.europeana.eu/"

    def is_configured(self) -> bool:
        return bool(config.EUROPEANA_API_KEY)

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        if not self.is_configured():
            return _SAMPLE[:limit]
        try:
            async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
                r = await client.get(
                    SEARCH_URL,
                    params={
                        "wskey": config.EUROPEANA_API_KEY,
                        "query": f"{query} AND what:painting",
                        "rows": limit,
                        "media": "true",
                    },
                )
                r.raise_for_status()
                items = r.json().get("items") or []
        except httpx.HTTPError:
            return _SAMPLE[:2]

        results = []
        for d in items:
            title_list = d.get("title") or ["Untitled"]
            creator_list = d.get("dcCreator") or ["Unknown artist"]
            results.append(
                Artwork(
                    source=self.key,
                    source_id=d.get("id", ""),
                    title=title_list[0],
                    artist=creator_list[0] if creator_list else "Unknown artist",
                    year=(d.get("year") or [""])[0] if d.get("year") else "",
                    institution=(d.get("dataProvider") or [""])[0],
                    institution_country=(d.get("country") or [""])[0] if d.get("country") else "",
                    image_url=d.get("edmPreview", [None])[0] if d.get("edmPreview") else None,
                    thumbnail_url=d.get("edmPreview", [None])[0] if d.get("edmPreview") else None,
                    license=(d.get("rights") or [""])[0] if d.get("rights") else "See europeana.eu record",
                    is_public_domain="creativecommons.org/publicdomain" in str(d.get("rights", "")),
                    source_url=f"https://www.europeana.eu/item{d.get('id', '')}",
                    wikidata_qid=None,
                )
            )
        return results
