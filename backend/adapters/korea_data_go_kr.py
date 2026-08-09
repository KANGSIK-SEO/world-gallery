"""National Museum of Korea (국립중앙박물관) relic-info open API, via data.go.kr.

The exact field names on data.go.kr services occasionally change between
service revisions, so this adapter is defensive: any request/parse failure
falls back to sample data rather than raising. Get a free key at
https://www.data.go.kr/data/15121515/openapi.do and set DATA_GO_KR_KEY.
"""
import httpx
from .base import Adapter, Artwork
from .. import config

SEARCH_URL = "http://www.emuseum.go.kr/openapi/relic/list"  # e-Museum unified Korean museum API

_SAMPLE = [
    Artwork(
        source="korea", source_id="sample-1", title="金冠 (Gold Crown)",
        artist="Unknown (Silla period)", year="5th–6th century",
        institution="National Museum of Korea (국립중앙박물관)", institution_country="South Korea",
        image_url=None, thumbnail_url=None, license="Public data, verify usage terms (sample)",
        is_public_domain=False, source_url="https://www.museum.go.kr/", wikidata_qid=None,
        is_sample=True,
    ),
]


class KoreaMuseumAdapter(Adapter):
    key = "korea"
    label = "Korean National Museums (e-Museum / data.go.kr)"
    label_ko = "국립중앙박물관 · e뮤지엄 (한국 공공데이터)"
    needs_key = True
    homepage = "https://www.emuseum.go.kr/"

    def is_configured(self) -> bool:
        return bool(config.DATA_GO_KR_KEY)

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        if not self.is_configured():
            return _SAMPLE[:limit]
        try:
            async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
                r = await client.get(
                    SEARCH_URL,
                    params={
                        "serviceKey": config.DATA_GO_KR_KEY,
                        "sRelicName": query,
                        "numOfRows": limit,
                        "pageNo": 1,
                        "type": "json",
                    },
                )
                r.raise_for_status()
                data = r.json()
                items = (
                    data.get("response", {}).get("body", {}).get("items", {}).get("item", [])
                )
                if isinstance(items, dict):
                    items = [items]
        except (httpx.HTTPError, ValueError):
            return _SAMPLE[:2]

        results = []
        for d in items:
            results.append(
                Artwork(
                    source=self.key,
                    source_id=str(d.get("relicId", d.get("id", ""))),
                    title=d.get("relicName") or d.get("title") or "Untitled",
                    artist=d.get("author") or "Unknown",
                    year=d.get("era") or d.get("period") or "",
                    institution=d.get("museumName") or "Korean National Museum",
                    institution_country="South Korea",
                    image_url=d.get("imageUrl"),
                    thumbnail_url=d.get("thumbUrl") or d.get("imageUrl"),
                    license="Public data — verify usage terms on emuseum.go.kr",
                    is_public_domain=False,
                    source_url=d.get("detailUrl") or self.homepage,
                    wikidata_qid=None,
                )
            )
        return results or _SAMPLE[:2]
