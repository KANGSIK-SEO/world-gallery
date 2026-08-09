import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "https://collectionapi.metmuseum.org/public/collection/v1/search"
OBJECT_URL = "https://collectionapi.metmuseum.org/public/collection/v1/objects/{id}"


class MetAdapter(Adapter):
    key = "met"
    label = "The Metropolitan Museum of Art"
    label_ko = "메트로폴리탄 미술관 (뉴욕)"
    needs_key = False
    homepage = "https://www.metmuseum.org/art/collection"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
            r = await client.get(SEARCH_URL, params={"q": query, "hasImages": "true"})
            r.raise_for_status()
            ids = (r.json().get("objectIDs") or [])[:limit]
            if not ids:
                return []
            results = []
            for obj_id in ids:
                try:
                    resp = await client.get(OBJECT_URL.format(id=obj_id))
                    resp.raise_for_status()
                    d = resp.json()
                except httpx.HTTPError:
                    continue
                is_pd = bool(d.get("isPublicDomain"))
                results.append(
                    Artwork(
                        source=self.key,
                        source_id=str(d.get("objectID")),
                        title=d.get("title") or "Untitled",
                        artist=d.get("artistDisplayName") or "Unknown artist",
                        year=d.get("objectDate") or "",
                        institution="The Metropolitan Museum of Art",
                        institution_country="United States",
                        # primaryImage is full original resolution (often 5-20MB) — far too
                        # slow for a search grid, so use the web-sized image for display and
                        # let people click through to the Met's own page for full res.
                        image_url=d.get("primaryImageSmall") or d.get("primaryImage") or None,
                        thumbnail_url=d.get("primaryImageSmall") or None,
                        license="CC0 (Public Domain)" if is_pd else "All Rights Reserved / Unknown",
                        is_public_domain=is_pd,
                        source_url=d.get("objectURL") or self.homepage,
                        wikidata_qid=None,
                    )
                )
            return results
