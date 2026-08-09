from backend.ko_artist_map import translate_for_search


def test_pure_korean_artist_name_is_translated():
    assert translate_for_search("고흐") == "van gogh"


def test_korean_name_embedded_in_longer_phrase_is_translated():
    # "고흐" matches before "자화상" is reached (first substring hit wins).
    assert translate_for_search("반 고흐 자화상") == "van gogh"


def test_english_query_passes_through_unchanged():
    assert translate_for_search("van gogh") == "van gogh"


def test_unrecognized_korean_text_passes_through_unchanged():
    assert translate_for_search("알수없는작가") == "알수없는작가"


def test_empty_string_is_handled():
    assert translate_for_search("") == ""
