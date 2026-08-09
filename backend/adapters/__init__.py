from .base import Adapter, Artwork
from .met import MetAdapter
from .aic import ArtInstituteChicagoAdapter
from .cleveland import ClevelandAdapter
from .va import VAAdapter
from .wikidata import WikidataAdapter
from .rijksmuseum import RijksmuseumAdapter
from .smithsonian import SmithsonianAdapter
from .harvard import HarvardAdapter
from .europeana import EuropeanaAdapter
from .korea_data_go_kr import KoreaMuseumAdapter
from .sample_only import GettyAdapter, DPLAAdapter, DigitalNZAdapter, TePapaAdapter

REGISTRY: list[Adapter] = [
    MetAdapter(),
    ArtInstituteChicagoAdapter(),
    ClevelandAdapter(),
    VAAdapter(),
    WikidataAdapter(),
    RijksmuseumAdapter(),
    SmithsonianAdapter(),
    HarvardAdapter(),
    EuropeanaAdapter(),
    KoreaMuseumAdapter(),
    GettyAdapter(),
    DPLAAdapter(),
    DigitalNZAdapter(),
    TePapaAdapter(),
]

__all__ = ["Adapter", "Artwork", "REGISTRY"]
