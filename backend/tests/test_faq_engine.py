from backend.faq import faq_engine


def test_museum_specific_question_is_answered_directly():
    result = faq_engine.answer("메트로폴리탄 입장료 얼마야?", lang="ko")
    assert result["matched"] is True
    assert result["ambiguous"] is False
    assert result["museum"] == "met"
    assert result["category"] == "admission"
    assert "입장" in result["answer"] or "Met" in result["answer"]


def test_ambiguous_question_without_museum_asks_for_clarification():
    result = faq_engine.answer("입장료 얼마야?", lang="ko")
    assert result["matched"] is False
    assert result["ambiguous"] is True
    assert "?" in result["answer"] or "가요" in result["answer"]


def test_unrelated_question_falls_back_honestly_instead_of_guessing():
    result = faq_engine.answer("오늘 날씨 어때?", lang="ko")
    assert result["matched"] is False
    assert result["ambiguous"] is False
    # must not fabricate an answer — the fallback text should show up verbatim
    assert result["answer"] == faq_engine.FALLBACK_KO


def test_verified_live_entry_carries_its_confidence_level():
    result = faq_engine.answer("What are the Rijksmuseum opening hours?", lang="en")
    assert result["matched"] is True
    assert result["confidence"] == "verified_live"
    assert result["source_url"]


def test_general_knowledge_entry_includes_reconfirm_caveat():
    result = faq_engine.answer("메트로폴리탄 관람 시간 알려줘", lang="ko")
    assert result["matched"] is True
    assert result["confidence"] == "general_knowledge"
    assert "확인" in result["answer"]


def test_english_and_korean_return_different_language_text():
    ko = faq_engine.answer("Rijksmuseum hours", lang="ko")
    en = faq_engine.answer("Rijksmuseum hours", lang="en")
    assert ko["answer"] != en["answer"]
