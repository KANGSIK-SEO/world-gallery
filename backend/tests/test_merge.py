from backend.adapters.base import Artwork
from backend.merge import merge_artworks


def _artwork(**overrides):
    base = dict(
        source="met",
        source_id="1",
        title="Test Artwork",
        artist="Test Artist",
        year="1900",
        institution="Test Museum",
        image_url=None,
        license="Unknown",
        is_public_domain=False,
        source_url="https://example.org/1",
        wikidata_qid=None,
        is_sample=False,
    )
    base.update(overrides)
    return Artwork(**base)


def test_distinct_sources_without_qid_are_not_merged():
    a = _artwork(source="met", source_id="1")
    b = _artwork(source="aic", source_id="1")  # same source_id, different source
    merged = merge_artworks([a, b])
    assert len(merged) == 2


def test_same_qid_across_sources_is_merged():
    a = _artwork(source="met", source_id="1", wikidata_qid="Q123", image_url=None)
    b = _artwork(source="wikidata", source_id="Q123", wikidata_qid="Q123", image_url="https://img/x.jpg")
    merged = merge_artworks([a, b])
    assert len(merged) == 1
    # the richer record (has an image) should win
    assert merged[0]["source"] == "wikidata"
    assert merged[0]["also_in"] == ["met"]


def test_richness_prefers_record_with_image_and_known_artist():
    poor = _artwork(source="met", source_id="1", wikidata_qid="Q9", artist="Unknown artist", image_url=None)
    rich = _artwork(source="aic", source_id="9", wikidata_qid="Q9", artist="Rembrandt", image_url="https://img/y.jpg")
    merged = merge_artworks([poor, rich])
    assert len(merged) == 1
    assert merged[0]["artist"] == "Rembrandt"
    assert merged[0]["image_url"] == "https://img/y.jpg"


def test_empty_input_returns_empty_list():
    assert merge_artworks([]) == []


def test_duplicate_key_records_dedupe_key_field():
    a = _artwork(source="met", source_id="42")
    merged = merge_artworks([a])
    assert merged[0]["dedupe_key"] == "met:42"
