import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://openaccess-api.clevelandart.org/api/artworks/"


class ClevelandAdapter(Adapter):
    key = "cleveland"
    label = "Cleveland Museum of Art"
    label_ko = "클리블랜드 미술관"
    needs_key = False
    homepage = "https://www.clevelandart.org/art/collection"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        params = {"q": query, "limit": limit, "has_image": 1}
        async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
            r = await client.get(SEARCH_URL, params=params)
            r.raise_for_status()
            data = r.json().get("data") or []
        results = []
        for d in data:
            creators = d.get("creators") or []
            artist = creators[0]["description"] if creators else "Unknown artist"
            images = d.get("images") or {}
            web = images.get("web") or {}
            license_status = (d.get("share_license_status") or "").upper()
            is_cc0 = license_status == "CC0"
            results.append(
                Artwork(
                    source=self.key,
                    source_id=str(d.get("id")),
                    title=d.get("title") or "Untitled",
                    artist=artist,
                    year=d.get("creation_date") or "",
                    institution="Cleveland Museum of Art",
                    institution_country="United States",
                    image_url=web.get("url"),
                    thumbnail_url=web.get("url"),
                    license="CC0 (Open Access)" if is_cc0 else (license_status or "Unknown"),
                    is_public_domain=is_cc0,
                    source_url=d.get("url") or self.homepage,
                    wikidata_qid=None,
                )
            )
        return results
