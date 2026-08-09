"""Korean -> English term substitution for search.

Every source API indexes metadata in English (or the source institution's
own language), so a bare Korean query like "고흐" returns nothing even
though the collections themselves are full of van Gogh paintings. Rather
than claim full Korean full-text search (which none of these public APIs
actually support), we translate a curated list of well-known artist/style
names before dispatching to the adapters. Anything not in this map is sent
through unchanged — and the UI tells the user English terms search best.
"""
import re

KO_TO_EN = {
    "고흐": "van gogh",
    "반고흐": "van gogh",
    "빈센트 반 고흐": "van gogh",
    "모네": "monet",
    "클로드 모네": "monet",
    "피카소": "picasso",
    "파블로 피카소": "picasso",
    "렘브란트": "rembrandt",
    "램브란트": "rembrandt",
    "다빈치": "da vinci",
    "레오나르도 다빈치": "leonardo da vinci",
    "클림트": "klimt",
    "구스타프 클림트": "klimt",
    "세잔": "cezanne",
    "폴 세잔": "cezanne",
    "르누아르": "renoir",
    "마티스": "matisse",
    "앙리 마티스": "matisse",
    "뭉크": "munch",
    "에드바르 뭉크": "munch",
    "베르메르": "vermeer",
    "요하네스 베르메르": "vermeer",
    "달리": "dali",
    "살바도르 달리": "dali",
    "고갱": "gauguin",
    "폴 고갱": "gauguin",
    "드가": "degas",
    "에드가 드가": "degas",
    "터너": "turner",
    "카라바조": "caravaggio",
    "라파엘로": "raphael",
    "미켈란젤로": "michelangelo",
    "칸딘스키": "kandinsky",
    "샤갈": "chagall",
    "마르크 샤갈": "chagall",
    "로댕": "rodin",
    "오귀스트 로댕": "rodin",
    "자화상": "self-portrait",
    "풍경화": "landscape",
    "정물화": "still life",
    "인상주의": "impressionism",
    "초상화": "portrait",
    "해바라기": "sunflowers",
    "별이 빛나는 밤": "starry night",
}

_HANGUL = re.compile(r"[가-힣]")


def translate_for_search(query: str) -> str:
    """Return an English-biased query if we recognize Korean art terms."""
    if not _HANGUL.search(query):
        return query
    q = query.strip()
    if q in KO_TO_EN:
        return KO_TO_EN[q]
    for ko, en in KO_TO_EN.items():
        if ko in q:
            return en
    return query
