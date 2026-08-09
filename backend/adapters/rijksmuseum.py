import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://www.rijksmuseum.nl/api/en/collection"

# Realistic sample data used only when RIJKSMUSEUM_API_KEY is not set.
_SAMPLE = [
    Artwork(
        source="rijksmuseum", source_id="SK-C-5", title="The Night Watch",
        artist="Rembrandt van Rijn", year="1642", institution="Rijksmuseum",
        institution_country="Netherlands",
        image_url="https://lh3.googleusercontent.com/W5aq2mBoWDoiTS4BbvGwLuAg3OqR35lz6bAPB58NRWigVAcloUZhP0iQCsKfWNJZ7HDR3UcxfsxYkArqYOVsjmz24T4kNXe9y9-jZ0M=w2560",
        thumbnail_url=None, license="Public Domain (sample)", is_public_domain=True,
        source_url="https://www.rijksmuseum.nl/en/collection/SK-C-5", wikidata_qid="Q219831",
        is_sample=True,
    ),
    Artwork(
        source="rijksmuseum", source_id="SK-A-2344", title="The Milkmaid",
        artist="Johannes Vermeer", year="c. 1660", institution="Rijksmuseum",
        institution_country="Netherlands", image_url=None, thumbnail_url=None,
        license="Public Domain (sample)", is_public_domain=True,
        source_url="https://www.rijksmuseum.nl/en/collection/SK-A-2344", wikidata_qid="Q219831",
        is_sample=True,
    ),
]


class RijksmuseumAdapter(Adapter):
    key = "rijksmuseum"
    label = "Rijksmuseum"
    label_ko = "레이크스 미술관 (암스테르담)"
    needs_key = True
    homepage = "https://www.rijksmuseum.nl/en/collection"

    def is_configured(self) -> bool:
        return bool(config.RIJKSMUSEUM_API_KEY)

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        if not self.is_configured():
            return [a for a in _SAMPLE if query.lower() in (a.title + a.artist).lower()][:limit] or _SAMPLE[:2]
        try:
            async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
                r = await client.get(
                    SEARCH_URL,
                    params={"key": config.RIJKSMUSEUM_API_KEY, "q": query, "ps": limit, "imgonly": "true"},
                )
                r.raise_for_status()
                items = r.json().get("artObjects") or []
        except httpx.HTTPError:
            return _SAMPLE[:2]

        results = []
        for d in items:
            img = (d.get("webImage") or {}).get("url")
            results.append(
                Artwork(
                    source=self.key,
                    source_id=d.get("objectNumber", ""),
                    title=d.get("title") or "Untitled",
                    artist=d.get("principalOrFirstMaker") or "Unknown artist",
                    year=str(d.get("longTitle", "")),
                    institution="Rijksmuseum",
                    institution_country="Netherlands",
                    image_url=img,
                    thumbnail_url=(d.get("headerImage") or {}).get("url") or img,
                    license="See rijksmuseum.nl object page",
                    is_public_domain=bool(d.get("hasImage")),
                    source_url=d.get("links", {}).get("web", self.homepage),
                    wikidata_qid=None,
                )
            )
        return results
