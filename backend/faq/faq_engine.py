"""Small retrieval-based FAQ engine — no external LLM call, no API key needed.

Deliberately simple (substring keyword scoring, not embeddings) so behavior
is fully inspectable and never invents facts: if nothing scores, or if the
question is ambiguous across museums, we say so instead of guessing.
"""
from .faq_data import FAQS

MUSEUM_ALIASES = {
    "met": ["met", "metropolitan museum", "메트로폴리탄", "메트미술관", "메트 미술관"],
    "moma": ["moma", "museum of modern art", "현대미술관", "모마"],
    "aic": ["art institute of chicago", "시카고 미술관", "시카고미술관"],
    "rijksmuseum": ["rijksmuseum", "rijks museum", "레이크스", "레이크스미술관"],
    "smithsonian": ["smithsonian", "스미소니언"],
    "britishmuseum": ["british museum", "영국박물관", "브리티시 뮤지엄", "브리티시뮤지엄"],
    "louvre": ["louvre", "루브르"],
    "nmk": ["national museum of korea", "국립중앙박물관", "중앙박물관"],
}

MUSEUM_LABELS = {
    "met": ("The Met", "메트로폴리탄 미술관"),
    "moma": ("MoMA", "MoMA"),
    "aic": ("Art Institute of Chicago", "시카고 미술관"),
    "rijksmuseum": ("Rijksmuseum", "레이크스 미술관"),
    "smithsonian": ("Smithsonian", "스미소니언"),
    "britishmuseum": ("British Museum", "영국박물관"),
    "louvre": ("Louvre", "루브르 박물관"),
    "nmk": ("National Museum of Korea", "국립중앙박물관"),
}

FALLBACK_EN = (
    "I don't have a verified answer for that yet, so I don't want to guess. "
    "Please rephrase with the museum's name (e.g. \"Met admission price\"), "
    "or contact that museum's official visitor services directly."
)
FALLBACK_KO = (
    "아직 확인된 답변이 없어 추측해서 안내드리지 않겠습니다. "
    "미술관 이름을 함께 말씀해 주시거나(예: \"메트로폴리탄 입장료\"), "
    "해당 미술관의 공식 방문자 안내 채널로 직접 문의해 주세요."
)

AMBIGUOUS_EN = "Which museum are you asking about? I can help with: {names}."
AMBIGUOUS_KO = "어느 미술관에 대해 궁금하신가요? 다음 미술관에 대해 안내해드릴 수 있어요: {names}."


def _detect_museum(q: str) -> str | None:
    ql = q.lower()
    for museum, aliases in MUSEUM_ALIASES.items():
        for alias in aliases:
            if alias.lower() in ql:
                return museum
    return None


def _score(entry: dict, q: str, museum_hint: str | None) -> int:
    ql = q.lower()
    score = 0
    for kw in entry["keywords_en"] + entry["keywords_ko"]:
        if kw.lower() in ql:
            score += 1
    if museum_hint and entry["museum"] == museum_hint:
        score += 5
    return score


def answer(question: str, lang: str = "ko") -> dict:
    lang = "ko" if lang not in ("ko", "en") else lang
    museum_hint = _detect_museum(question)

    scored = [(entry, _score(entry, question, museum_hint)) for entry in FAQS]
    scored = [(e, s) for e, s in scored if s > 0]

    if not scored:
        return {
            "answer": FALLBACK_KO if lang == "ko" else FALLBACK_EN,
            "matched": False,
            "ambiguous": False,
            "source_url": None,
            "as_of": None,
            "confidence": None,
        }

    scored.sort(key=lambda pair: pair[1], reverse=True)
    top_score = scored[0][1]
    top_entries = [e for e, s in scored if s == top_score]

    museums_in_top = {e["museum"] for e in top_entries if e["museum"] != "general"}
    if not museum_hint and len(museums_in_top) > 1:
        names = ", ".join(
            MUSEUM_LABELS.get(m, (m, m))[0 if lang == "en" else 1] for m in sorted(museums_in_top)
        )
        template = AMBIGUOUS_KO if lang == "ko" else AMBIGUOUS_EN
        return {
            "answer": template.format(names=names),
            "matched": False,
            "ambiguous": True,
            "source_url": None,
            "as_of": None,
            "confidence": None,
        }

    best = top_entries[0]
    text = best["answer_ko"] if lang == "ko" else best["answer_en"]
    if best["confidence"] == "general_knowledge":
        caveat = (
            " (정확한 최신 정보는 공식 사이트에서 다시 확인해 주세요.)"
            if lang == "ko"
            else " (Please re-confirm current details on the official site.)"
        )
        text += caveat

    return {
        "answer": text,
        "matched": True,
        "ambiguous": False,
        "museum": best["museum"],
        "category": best["category"],
        "source_url": best["source_url"] or None,
        "as_of": best["as_of"],
        "confidence": best["confidence"],
    }
