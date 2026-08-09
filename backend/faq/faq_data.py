"""Curated visitor-FAQ knowledge base.

This is NOT a live scrape. Most target museum sites (artic.edu, moma.org,
britishmuseum.org, museum.go.kr) return 403/429 to automated fetchers, so
building a reliable live crawler was not feasible for this MVP. Instead each
entry below is a short, hand-written summary (never a verbatim copy of the
source page) with:
  - `confidence`: "verified_live" (we fetched the official page during this
    build) or "general_knowledge" (stable policy facts, not independently
    re-verified today — the answer explicitly tells the user to confirm).
  - `source_url`: the official page to check for current numbers.
  - `as_of`: the date this entry was last checked/written.

Every answer returned to a user must keep the confirm-on-official-site
caveat for volatile facts (hours, prices) — enforced in faq_engine.py, not
just here.
"""

AS_OF = "2026-08-10"

FAQS = [
    # ---------------- Rijksmuseum (verified live during this build) ----------------
    {
        "id": "rijks-hours",
        "museum": "rijksmuseum", "museum_en": "Rijksmuseum (Amsterdam)", "museum_ko": "레이크스 미술관 (암스테르담)",
        "category": "hours",
        "keywords_en": ["hours", "open", "opening", "close", "time"],
        "keywords_ko": ["시간", "개관", "운영시간", "몇시"],
        "answer_en": "The Rijksmuseum is open daily, 9:00–17:00.",
        "answer_ko": "레이크스 미술관은 매일 09:00~17:00 운영합니다.",
        "source_url": "https://www.rijksmuseum.nl/en/plan-your-visit", "as_of": AS_OF, "confidence": "verified_live",
    },
    {
        "id": "rijks-admission",
        "museum": "rijksmuseum", "museum_en": "Rijksmuseum (Amsterdam)", "museum_ko": "레이크스 미술관 (암스테르담)",
        "category": "admission",
        "keywords_en": ["admission", "ticket", "price", "cost", "fee"],
        "keywords_ko": ["입장료", "가격", "요금", "티켓"],
        "answer_en": "Adult admission is €25; visitors 18 and under enter free.",
        "answer_ko": "성인 입장료는 25유로이며, 18세 이하는 무료입니다.",
        "source_url": "https://www.rijksmuseum.nl/en/plan-your-visit", "as_of": AS_OF, "confidence": "verified_live",
    },
    {
        "id": "rijks-reservation",
        "museum": "rijksmuseum", "museum_en": "Rijksmuseum (Amsterdam)", "museum_ko": "레이크스 미술관 (암스테르담)",
        "category": "reservation",
        "keywords_en": ["reservation", "book", "timed entry", "advance"],
        "keywords_ko": ["예약", "사전예약", "시간지정"],
        "answer_en": "A timed-entry ticket booked in advance is required for every visitor, including Museumkaart (annual pass) holders.",
        "answer_ko": "연간회원권(Museumkaart) 소지자를 포함한 모든 방문객은 시간대가 지정된 사전 예약 티켓이 필수입니다.",
        "source_url": "https://www.rijksmuseum.nl/en/plan-your-visit", "as_of": AS_OF, "confidence": "verified_live",
    },

    # ---------------- The Met (New York) ----------------
    {
        "id": "met-hours",
        "museum": "met", "museum_en": "The Metropolitan Museum of Art (New York)", "museum_ko": "메트로폴리탄 미술관 (뉴욕)",
        "category": "hours",
        "keywords_en": ["hours", "open", "opening", "close", "time"],
        "keywords_ko": ["시간", "개관", "운영시간", "몇시"],
        "answer_en": "The Met is typically open daily except Wednesdays, generally 10:00–17:00 with later closing on some days. Holiday closures apply (e.g. Thanksgiving, Dec 25, Jan 1, first Monday in May).",
        "answer_ko": "메트로폴리탄 미술관은 보통 수요일을 제외하고 매일 개관하며, 대체로 10:00~17:00이고 요일에 따라 더 늦게까지 여는 날도 있습니다. 추수감사절·12월 25일·1월 1일·5월 첫째 월요일은 휴관합니다.",
        "source_url": "https://www.metmuseum.org/plan-your-visit", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "met-admission",
        "museum": "met", "museum_en": "The Metropolitan Museum of Art (New York)", "museum_ko": "메트로폴리탄 미술관 (뉴욕)",
        "category": "admission",
        "keywords_en": ["admission", "ticket", "price", "cost", "fee", "pay what you wish"],
        "keywords_ko": ["입장료", "가격", "요금", "티켓"],
        "answer_en": "General admission is charged for visitors who don't live in New York State; NY State residents and NY/NJ/CT students may pay-what-you-wish. Admission also covers The Met Cloisters the same day.",
        "answer_ko": "뉴욕주 거주자가 아닌 방문객은 정가 입장료를 내며, 뉴욕주 거주자와 뉴욕/뉴저지/코네티컷 학생은 원하는 금액을 낼 수 있는 'pay-what-you-wish' 정책이 적용됩니다. 같은 날 메트 클로이스터스(The Met Cloisters)도 함께 관람할 수 있습니다.",
        "source_url": "https://www.metmuseum.org/plan-your-visit", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "met-photography",
        "museum": "met", "museum_en": "The Metropolitan Museum of Art (New York)", "museum_ko": "메트로폴리탄 미술관 (뉴욕)",
        "category": "photography",
        "keywords_en": ["photo", "photography", "camera", "picture", "flash"],
        "keywords_ko": ["사진", "촬영", "카메라", "플래시"],
        "answer_en": "Personal, non-flash photography is generally permitted in the Met's galleries for private, non-commercial use, but is restricted in special exhibitions and for some individual objects with copyright/loan restrictions.",
        "answer_ko": "일반 갤러리에서는 개인적·비상업적 목적의 플래시 없는 사진 촬영이 대체로 허용되지만, 특별 전시나 저작권·대여 제한이 있는 일부 작품은 촬영이 제한됩니다.",
        "source_url": "https://www.metmuseum.org/policies", "as_of": AS_OF, "confidence": "general_knowledge",
    },

    # ---------------- MoMA (New York) ----------------
    {
        "id": "moma-hours",
        "museum": "moma", "museum_en": "Museum of Modern Art (New York)", "museum_ko": "뉴욕 현대미술관 (MoMA)",
        "category": "hours",
        "keywords_en": ["hours", "open", "opening", "close", "time"],
        "keywords_ko": ["시간", "개관", "운영시간", "몇시"],
        "answer_en": "MoMA is typically open daily, generally 10:30–17:30 with extended hours some evenings; closed on Thanksgiving and December 25.",
        "answer_ko": "MoMA는 보통 매일 개관하며 대체로 10:30~17:30이고 일부 요일 저녁에는 연장 운영합니다. 추수감사절과 12월 25일은 휴관입니다.",
        "source_url": "https://www.moma.org/visit/", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "moma-admission",
        "museum": "moma", "museum_en": "Museum of Modern Art (New York)", "museum_ko": "뉴욕 현대미술관 (MoMA)",
        "category": "admission",
        "keywords_en": ["admission", "ticket", "price", "cost", "fee", "free"],
        "keywords_ko": ["입장료", "가격", "요금", "티켓", "무료"],
        "answer_en": "MoMA charges general admission; members and children under 16 (accompanied by an adult) enter free, and there are periodic free-admission hours for specific bank/corporate cardholders.",
        "answer_ko": "MoMA는 일반 입장료를 받으며 회원과 16세 미만(보호자 동반) 아동은 무료입니다. 특정 카드사 제휴로 정해진 시간대 무료 입장 프로그램이 운영되기도 합니다.",
        "source_url": "https://www.moma.org/visit/", "as_of": AS_OF, "confidence": "general_knowledge",
    },

    # ---------------- Art Institute of Chicago ----------------
    {
        "id": "aic-hours",
        "museum": "aic", "museum_en": "Art Institute of Chicago", "museum_ko": "시카고 미술관",
        "category": "hours",
        "keywords_en": ["hours", "open", "opening", "close", "time"],
        "keywords_ko": ["시간", "개관", "운영시간", "몇시"],
        "answer_en": "The Art Institute of Chicago is typically open daily except some Wednesdays, generally 11:00–17:00 with an extended evening on Thursdays.",
        "answer_ko": "시카고 미술관은 보통 일부 수요일을 제외하고 매일 개관하며 대체로 11:00~17:00이고 목요일에는 저녁까지 연장 운영합니다.",
        "source_url": "https://www.artic.edu/visit", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "aic-accessibility",
        "museum": "aic", "museum_en": "Art Institute of Chicago", "museum_ko": "시카고 미술관",
        "category": "accessibility",
        "keywords_en": ["accessibility", "wheelchair", "disability", "accessible"],
        "keywords_ko": ["접근성", "휠체어", "장애인"],
        "answer_en": "The museum offers wheelchair-accessible entrances, elevators, wheelchair loans, and programs for visitors who are blind/low vision or deaf/hard of hearing.",
        "answer_ko": "휠체어 접근 가능 출입구, 엘리베이터, 휠체어 대여, 시각·청각 장애 방문객을 위한 프로그램을 제공합니다.",
        "source_url": "https://www.artic.edu/visit/accessibility", "as_of": AS_OF, "confidence": "general_knowledge",
    },

    # ---------------- Smithsonian ----------------
    {
        "id": "si-admission",
        "museum": "smithsonian", "museum_en": "Smithsonian museums (Washington, D.C.)", "museum_ko": "스미소니언 박물관 (워싱턴 D.C.)",
        "category": "admission",
        "keywords_en": ["admission", "ticket", "price", "cost", "fee", "free"],
        "keywords_ko": ["입장료", "가격", "요금", "티켓", "무료"],
        "answer_en": "General admission to nearly all Smithsonian museums in Washington, D.C. is free; a few special exhibits or the National Zoo's paid experiences may differ.",
        "answer_ko": "워싱턴 D.C.의 스미소니언 박물관은 대부분 일반 입장이 무료이며, 일부 특별전이나 동물원 유료 프로그램은 예외일 수 있습니다.",
        "source_url": "https://www.si.edu/visit", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "si-copyright",
        "museum": "smithsonian", "museum_en": "Smithsonian museums (Washington, D.C.)", "museum_ko": "스미소니언 박물관 (워싱턴 D.C.)",
        "category": "photography",
        "keywords_en": ["copyright", "cc0", "public domain", "license", "reuse", "photo", "photography"],
        "keywords_ko": ["저작권", "라이선스", "재사용", "공용", "사진", "촬영"],
        "answer_en": "Smithsonian Open Access releases 5M+ collection items under CC0 (no rights reserved) for reuse including commercially; items outside Open Access may still be copyrighted — check each object's rights statement.",
        "answer_ko": "스미소니언 오픈 액세스는 510만여 개 소장품을 CC0(저작권 없음)로 공개해 상업적 이용을 포함한 재사용이 가능합니다. 다만 오픈 액세스 대상이 아닌 자료는 저작권이 있을 수 있으니 개별 항목의 권리 정보를 확인해야 합니다.",
        "source_url": "https://www.si.edu/openaccess", "as_of": AS_OF, "confidence": "general_knowledge",
    },

    # ---------------- British Museum ----------------
    {
        "id": "bm-admission",
        "museum": "britishmuseum", "museum_en": "British Museum (London)", "museum_ko": "영국박물관 (런던)",
        "category": "admission",
        "keywords_en": ["admission", "ticket", "price", "cost", "fee", "free"],
        "keywords_ko": ["입장료", "가격", "요금", "티켓", "무료"],
        "answer_en": "General admission to the British Museum's permanent collection is free; some special/ticketed exhibitions charge a fee and are recommended to book in advance.",
        "answer_ko": "영국박물관 상설 컬렉션은 무료 입장이며, 일부 유료 특별전은 사전 예매를 권장합니다.",
        "source_url": "https://www.britishmuseum.org/visit", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "bm-hours",
        "museum": "britishmuseum", "museum_en": "British Museum (London)", "museum_ko": "영국박물관 (런던)",
        "category": "hours",
        "keywords_en": ["hours", "open", "opening", "close", "time"],
        "keywords_ko": ["시간", "개관", "운영시간", "몇시"],
        "answer_en": "The British Museum is typically open daily, generally 10:00–17:00 with a late evening on Fridays.",
        "answer_ko": "영국박물관은 보통 매일 개관하며 대체로 10:00~17:00이고 금요일에는 저녁까지 연장 운영합니다.",
        "source_url": "https://www.britishmuseum.org/visit", "as_of": AS_OF, "confidence": "general_knowledge",
    },

    # ---------------- Louvre ----------------
    {
        "id": "louvre-hours",
        "museum": "louvre", "museum_en": "Musée du Louvre (Paris)", "museum_ko": "루브르 박물관 (파리)",
        "category": "hours",
        "keywords_en": ["hours", "open", "opening", "close", "time"],
        "keywords_ko": ["시간", "개관", "운영시간", "몇시"],
        "answer_en": "The Louvre is closed on Tuesdays; on open days it is generally 9:00–18:00 with a late evening on Fridays.",
        "answer_ko": "루브르 박물관은 화요일 휴관이며, 개관일에는 대체로 09:00~18:00이고 금요일에는 저녁까지 연장 운영합니다.",
        "source_url": "https://www.louvre.fr/en/visit", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "louvre-reservation",
        "museum": "louvre", "museum_en": "Musée du Louvre (Paris)", "museum_ko": "루브르 박물관 (파리)",
        "category": "reservation",
        "keywords_en": ["reservation", "book", "timed entry", "advance"],
        "keywords_ko": ["예약", "사전예약", "시간지정"],
        "answer_en": "Advance online booking of a timed slot is strongly recommended (and effectively required at busy times) since walk-up capacity is limited.",
        "answer_ko": "현장 대기 입장 인원이 제한적이므로 시간대 지정 온라인 사전 예약을 강력히 권장하며, 혼잡한 시기에는 사실상 필수입니다.",
        "source_url": "https://www.louvre.fr/en/visit", "as_of": AS_OF, "confidence": "general_knowledge",
    },

    # ---------------- National Museum of Korea ----------------
    {
        "id": "nmk-admission",
        "museum": "nmk", "museum_en": "National Museum of Korea (Seoul)", "museum_ko": "국립중앙박물관 (서울)",
        "category": "admission",
        "keywords_en": ["admission", "ticket", "price", "cost", "fee", "free"],
        "keywords_ko": ["입장료", "가격", "요금", "티켓", "무료"],
        "answer_en": "The permanent exhibition halls of the National Museum of Korea are free to enter; special exhibitions typically charge a separate fee.",
        "answer_ko": "국립중앙박물관 상설전시관은 무료로 관람할 수 있으며, 특별전시는 대체로 별도 요금이 있습니다.",
        "source_url": "https://www.museum.go.kr/", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "nmk-hours",
        "museum": "nmk", "museum_en": "National Museum of Korea (Seoul)", "museum_ko": "국립중앙박물관 (서울)",
        "category": "hours",
        "keywords_en": ["hours", "open", "opening", "close", "time"],
        "keywords_ko": ["시간", "개관", "운영시간", "몇시"],
        "answer_en": "The National Museum of Korea is closed on Mondays; on open days it is generally 10:00–18:00, with later closing on some Wednesdays/Saturdays.",
        "answer_ko": "국립중앙박물관은 월요일 휴관이며, 개관일에는 대체로 10:00~18:00이고 일부 수·토요일은 야간 연장 개관합니다.",
        "source_url": "https://www.museum.go.kr/", "as_of": AS_OF, "confidence": "general_knowledge",
    },

    # ---------------- General / cross-cutting ----------------
    {
        "id": "general-refund",
        "museum": "general", "museum_en": "General guidance", "museum_ko": "공통 안내",
        "category": "refund",
        "keywords_en": ["refund", "cancel", "cancellation", "reschedule", "exchange"],
        "keywords_ko": ["환불", "취소", "변경", "교환"],
        "answer_en": "Refund and cancellation policies differ by museum and by ticket type (timed-entry vs. flexible, member vs. general). Most museums allow free cancellation up to 24–48 hours before your slot for standard tickets, but special exhibitions and third-party resellers may be non-refundable. Always check the specific policy shown at checkout on the museum's own ticketing page.",
        "answer_ko": "환불·취소 정책은 미술관과 티켓 종류(시간지정 vs 자유입장, 회원 vs 일반)에 따라 다릅니다. 대부분 일반 티켓은 방문 24~48시간 전까지 무료 취소가 가능하지만, 특별전이나 제3자 판매처 티켓은 환불이 불가할 수 있습니다. 반드시 결제 시 미술관 자체 예매 페이지에 표시된 정책을 확인하세요.",
        "source_url": "", "as_of": AS_OF, "confidence": "general_knowledge",
    },
    {
        "id": "general-license",
        "museum": "general", "museum_en": "General guidance", "museum_ko": "공통 안내",
        "category": "photography",
        "keywords_en": ["cc0", "public domain", "commercial use", "download image", "license"],
        "keywords_ko": ["상업적", "이미지 다운로드", "라이선스", "재사용"],
        "answer_en": "\"API access is public\" and \"the image is free to use\" are different things. Only use an artwork image commercially (or redistribute it) if its individual rights statement says CC0/Public Domain — check the `license` field returned with each search result and the museum's own object page before reuse.",
        "answer_ko": "\"API가 공개되어 있다\"는 것과 \"이미지를 자유롭게 써도 된다\"는 것은 다릅니다. 검색 결과의 license 항목과 미술관 원본 페이지에서 CC0/퍼블릭 도메인으로 명시된 경우에만 상업적 이용·재배포가 가능합니다.",
        "source_url": "", "as_of": AS_OF, "confidence": "general_knowledge",
    },
]
