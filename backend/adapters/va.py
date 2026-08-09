import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://api.vam.ac.uk/v2/objects/search"


class VAAdapter(Adapter):
    key = "va"
    label = "Victoria and Albert Museum"
    label_ko = "빅토리아 앤 알버트 박물관 (런던)"
    needs_key = False
    homepage = "https://collections.vam.ac.uk/"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        params = {"q": query, "page_size": limit}
        async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
            r = await client.get(SEARCH_URL, params=params)
            r.raise_for_status()
            records = r.json().get("records") or []
        results = []
        for d in records:
            maker = d.get("_primaryMaker") or {}
            artist = maker.get("name") or "Unknown maker"
            images = d.get("_images") or {}
            base = images.get("_iiif_image_base_url")
            img = f"{base}full/full/0/default.jpg" if base else images.get("_primary_thumbnail")
            system_number = d.get("systemNumber")
            results.append(
                Artwork(
                    source=self.key,
                    source_id=str(system_number),
                    title=d.get("_primaryTitle") or d.get("objectType") or "Untitled",
                    artist=artist,
                    year=d.get("_primaryDate") or "",
                    institution="Victoria and Albert Museum",
                    institution_country="United Kingdom",
                    image_url=img,
                    thumbnail_url=images.get("_primary_thumbnail"),
                    license="See record (V&A rights vary by object)",
                    is_public_domain=False,
                    source_url=f"https://collections.vam.ac.uk/item/{system_number}",
                    wikidata_qid=None,
                )
            )
        return results
