import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://api.artic.edu/api/v1/artworks/search"
IIIF_BASE = "https://www.artic.edu/iiif/2/{id}/full/843,/0/default.jpg"


class ArtInstituteChicagoAdapter(Adapter):
    key = "aic"
    label = "Art Institute of Chicago"
    label_ko = "시카고 미술관"
    needs_key = False
    homepage = "https://www.artic.edu/collection"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        params = {
            "q": query,
            "limit": limit,
            "fields": "id,title,artist_display,date_display,image_id,is_public_domain",
        }
        async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
            r = await client.get(SEARCH_URL, params=params)
            r.raise_for_status()
            data = r.json().get("data") or []
        results = []
        for d in data:
            image_id = d.get("image_id")
            img = IIIF_BASE.format(id=image_id) if image_id else None
            is_pd = bool(d.get("is_public_domain"))
            results.append(
                Artwork(
                    source=self.key,
                    source_id=str(d.get("id")),
                    title=d.get("title") or "Untitled",
                    artist=(d.get("artist_display") or "Unknown artist").split("\n")[0],
                    year=d.get("date_display") or "",
                    institution="Art Institute of Chicago",
                    institution_country="United States",
                    image_url=img,
                    thumbnail_url=img,
                    license="CC0 (Public Domain)" if is_pd else "All Rights Reserved / Unknown",
                    is_public_domain=is_pd,
                    source_url=f"https://www.artic.edu/artworks/{d.get('id')}",
                    wikidata_qid=None,
                )
            )
        return results
