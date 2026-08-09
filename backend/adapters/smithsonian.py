import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://api.si.edu/openaccess/api/v1.0/search"

_SAMPLE = [
    Artwork(
        source="smithsonian", source_id="saam_1968.155.1", title="Watson and the Shark (study)",
        artist="John Singleton Copley", year="c. 1778", institution="Smithsonian American Art Museum",
        institution_country="United States", image_url=None, thumbnail_url=None,
        license="CC0 (sample)", is_public_domain=True,
        source_url="https://www.si.edu/object/saam_1968.155.1", wikidata_qid=None, is_sample=True,
    ),
]


class SmithsonianAdapter(Adapter):
    key = "smithsonian"
    label = "Smithsonian Open Access (21 museums)"
    label_ko = "스미소니언 오픈 액세스 (21개 박물관)"
    needs_key = True
    homepage = "https://www.si.edu/openaccess"

    def is_configured(self) -> bool:
        return bool(config.SMITHSONIAN_API_KEY)

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        if not self.is_configured():
            return _SAMPLE[:limit]
        try:
            async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
                r = await client.get(
                    SEARCH_URL,
                    params={"q": query, "api_key": config.SMITHSONIAN_API_KEY, "rows": limit},
                )
                r.raise_for_status()
                rows = r.json().get("response", {}).get("rows") or []
        except httpx.HTTPError:
            return _SAMPLE[:2]

        results = []
        for d in rows:
            content = d.get("content", {})
            descriptive = content.get("descriptiveNonRepeating", {})
            indexed = content.get("indexedStructured", {})
            title = descriptive.get("title", {}).get("content") if isinstance(descriptive.get("title"), dict) else descriptive.get("title")
            media = (descriptive.get("online_media") or {}).get("media") or []
            img = media[0].get("content") if media else None
            names = indexed.get("name") or []
            results.append(
                Artwork(
                    source=self.key,
                    source_id=d.get("id", ""),
                    title=title or "Untitled",
                    artist=names[0] if names else "Unknown artist",
                    year=", ".join(indexed.get("date") or []) or "",
                    institution=descriptive.get("data_source") or "Smithsonian",
                    institution_country="United States",
                    image_url=img,
                    thumbnail_url=img,
                    license="See si.edu object page (CC0 where marked)",
                    is_public_domain="CC0" in str(descriptive.get("guid", "")),
                    source_url=descriptive.get("record_link") or self.homepage,
                    wikidata_qid=None,
                )
            )
        return results
