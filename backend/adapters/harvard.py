import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://api.harvardartmuseums.org/object"

_SAMPLE = [
    Artwork(
        source="harvard", source_id="299843", title="Self-Portrait",
        artist="Vincent van Gogh", year="1886/1888", institution="Harvard Art Museums",
        institution_country="United States", image_url=None, thumbnail_url=None,
        license="See harvardartmuseums.org object page (sample)", is_public_domain=False,
        source_url="https://harvardartmuseums.org/collections/object/299843", wikidata_qid=None,
        is_sample=True,
    ),
]


class HarvardAdapter(Adapter):
    key = "harvard"
    label = "Harvard Art Museums"
    label_ko = "하버드 미술관"
    needs_key = True
    homepage = "https://harvardartmuseums.org/collections"

    def is_configured(self) -> bool:
        return bool(config.HARVARD_API_KEY)

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        if not self.is_configured():
            return _SAMPLE[:limit]
        try:
            async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
                r = await client.get(
                    SEARCH_URL,
                    params={
                        "apikey": config.HARVARD_API_KEY,
                        "q": query,
                        "size": limit,
                        "hasimage": 1,
                    },
                )
                r.raise_for_status()
                records = r.json().get("records") or []
        except httpx.HTTPError:
            return _SAMPLE[:2]

        results = []
        for d in records:
            people = d.get("people") or []
            artist = people[0]["name"] if people else "Unknown artist"
            results.append(
                Artwork(
                    source=self.key,
                    source_id=str(d.get("id")),
                    title=d.get("title") or "Untitled",
                    artist=artist,
                    year=d.get("dated") or "",
                    institution="Harvard Art Museums",
                    institution_country="United States",
                    image_url=d.get("primaryimageurl"),
                    thumbnail_url=d.get("primaryimageurl"),
                    license="See harvardartmuseums.org object page",
                    is_public_domain=False,
                    source_url=d.get("url") or self.homepage,
                    wikidata_qid=None,
                )
            )
        return results
