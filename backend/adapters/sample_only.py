"""Sample-only adapters for sources this MVP lists but does not yet call live.

Each of these has a real public API, but integrating it correctly (auth flow,
response schema, rate limits) was out of scope for this first pass. Rather
than silently omitting them, we surface them in the source list with
`is_sample=True` on every result so the UI can flag them clearly, per the
project requirement to distinguish real data from placeholders.
"""
from .base import Adapter, Artwork


class GettyAdapter(Adapter):
    key = "getty"
    label = "Getty Museum (Linked.Art)"
    label_ko = "게티 미술관"
    needs_key = False
    homepage = "https://data.getty.edu/museum/collection/"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        return [
            Artwork(
                source=self.key, source_id="sample-getty-1",
                title="Irises", artist="Vincent van Gogh", year="1889",
                institution="J. Paul Getty Museum", institution_country="United States",
                license="See getty.edu (sample — live Linked.Art integration pending)",
                is_public_domain=False,
                source_url="https://www.getty.edu/art/collection/object/103RQ5", is_sample=True,
            )
        ][:limit]


class DPLAAdapter(Adapter):
    key = "dpla"
    label = "Digital Public Library of America"
    label_ko = "미국 디지털 공공도서관(DPLA)"
    needs_key = True
    homepage = "https://dp.la/"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        return [
            Artwork(
                source=self.key, source_id="sample-dpla-1",
                title=f'"{query}" — sample DPLA record', artist="Various contributing institutions",
                year="", institution="DPLA partner institution", institution_country="United States",
                license="Varies by item (sample — requires DPLA_API_KEY)", is_public_domain=False,
                source_url="https://dp.la/", is_sample=True,
            )
        ][:limit]


class DigitalNZAdapter(Adapter):
    key = "digitalnz"
    label = "DigitalNZ"
    label_ko = "디지털뉴질랜드(DigitalNZ)"
    needs_key = True
    homepage = "https://digitalnz.org/"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        return [
            Artwork(
                source=self.key, source_id="sample-dnz-1",
                title=f'"{query}" — sample DigitalNZ record', artist="Various New Zealand institutions",
                year="", institution="DigitalNZ partner", institution_country="New Zealand",
                license="Varies by item (sample — requires DIGITALNZ_API_KEY)", is_public_domain=False,
                source_url="https://digitalnz.org/", is_sample=True,
            )
        ][:limit]


class TePapaAdapter(Adapter):
    key = "tepapa"
    label = "Te Papa Tongarewa"
    label_ko = "테파파 국립박물관 (뉴질랜드)"
    needs_key = True
    homepage = "https://collections.tepapa.govt.nz/"

    async def search(self, query: str, limit: int = 8) -> list[Artwork]:
        return [
            Artwork(
                source=self.key, source_id="sample-tepapa-1",
                title=f'"{query}" — sample Te Papa record', artist="Unknown",
                year="", institution="Museum of New Zealand Te Papa Tongarewa",
                institution_country="New Zealand",
                license="Varies by item (sample — API registration pending)", is_public_domain=False,
                source_url="https://collections.tepapa.govt.nz/", is_sample=True,
            )
        ][:limit]
