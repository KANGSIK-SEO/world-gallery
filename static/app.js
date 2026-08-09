(() => {
  "use strict";

  const I18N = {
    ko: {
      tagline: "방에서 즐기는 세계 미술관 — 공공 오픈 데이터로 만든 상설 전시",
      h1: "세계 미술관을<br>한 곳에서 검색하세요",
      lede: "메트로폴리탄, 시카고 미술관, 클리블랜드 미술관, 레이크스 미술관, 빅토리아 앤 알버트, 위키데이터를 비롯한 전 세계 공공 미술 API를 하나의 화면에서 통합 검색합니다.",
      searchPlaceholder: "작가, 작품, 시대를 입력하세요 (예: van gogh, 고흐, monet)",
      searchBtn: "검색",
      searchHint: "<b>Tip.</b> 대부분의 컬렉션 API는 영문 색인입니다. 한국어 작가명 일부(고흐, 모네, 클림트 등)는 자동으로 영문 변환되어 검색됩니다.",
      sourcesLabel: "데이터 출처",
      featuredLabel: "추천 작품",
      resultsLabel: (q) => `‘${q}’ 검색 결과`,
      deskTitle: "미술관에 물어보기",
      deskSub: "관람 시간, 입장료, 예약, 환불, 접근성, 사진 촬영 등 방문 안내를 물어보세요. 모르는 내용은 추측하지 않고 공식 확인을 안내해 드립니다.",
      askPlaceholder: "예: 메트로폴리탄 입장료 얼마야?",
      askBtn: "질문",
      tryLabel: "예시 질문",
      deskDisclaim: "이 안내는 공식 자료를 요약한 참고 정보이며, 요금·시간 등은 방문 전 반드시 해당 미술관 공식 홈페이지에서 다시 확인해 주세요.",
      footAbout: "소개", footAbout1: "공공 미술관 오픈 API를 통합한 개인 프로젝트 MVP입니다.",
      footAbout2: "일부 소스는 키가 없어 샘플 데이터로 표시됩니다 (카드에 점선 테두리 표시).",
      footRights: "권리 및 라이선스", footRights1: "각 작품의 license 값을 확인 후 재사용하세요.",
      footRights2: "붉은 테두리 배지(PD/CC0)만 상업적 재사용에 안전합니다.",
      footContact: "문의",
      loading: "검색 중…",
      askLoading: "확인하는 중…",
      noResults: "결과가 없습니다. 다른 검색어를 시도해 보세요.",
      alsoIn: "다른 소스에도 있음",
      sampleBadge: "샘플 데이터",
      pdBadge: "PD / CC0",
      sourceLink: "원문 보기",
      translatedNote: (q) => `“${q}” → 영문 검색어로 변환되어 검색되었습니다.`,
      chips: ["메트로폴리탄 관람 시간", "루브르 예약 필요한가요?", "영국박물관 입장료", "국립중앙박물관 촬영 가능한가요?", "티켓 환불 되나요?"],
      verified: "공식 페이지 실확인",
      general: "일반 안내 — 공식 사이트 재확인 권장",
    },
    en: {
      tagline: "A home-viewing gallery, built from public open art data",
      h1: "Search the world&rsquo;s<br>museums in one place",
      lede: "One unified search across The Met, Art Institute of Chicago, Cleveland Museum of Art, Rijksmuseum, V&amp;A, Wikidata, and other public museum APIs worldwide.",
      searchPlaceholder: "Search an artist, artwork, or era (e.g. van gogh, monet)",
      searchBtn: "Search",
      searchHint: "<b>Tip.</b> Most collection APIs are indexed in English. A handful of Korean artist names (고흐, 모네, 클림트…) are auto-translated for you.",
      sourcesLabel: "Data Sources",
      featuredLabel: "Featured Works",
      resultsLabel: (q) => `Results for “${q}”`,
      deskTitle: "Ask the Museum",
      deskSub: "Ask about hours, admission, reservations, refunds, accessibility, or photography policy. If we're not sure, we'll say so instead of guessing.",
      askPlaceholder: "e.g. What's the Met's admission price?",
      askBtn: "Ask",
      tryLabel: "Try Asking",
      deskDisclaim: "These are reference summaries of official information. Please re-confirm current prices and hours on the museum's own website before you visit.",
      footAbout: "About", footAbout1: "A personal MVP project unifying public museum open APIs.",
      footAbout2: "Sources without a configured key are shown as sample data (dashed border on the card).",
      footRights: "Rights &amp; License", footRights1: "Check each artwork's license field before reuse.",
      footRights2: "Only red-bordered PD/CC0 badges are safe for commercial reuse.",
      footContact: "Contact",
      loading: "Searching…",
      askLoading: "Checking…",
      noResults: "No results — try a different search term.",
      alsoIn: "Also found in",
      sampleBadge: "Sample data",
      pdBadge: "PD / CC0",
      sourceLink: "View source",
      translatedNote: (q) => `Searched using the English term for “${q}”.`,
      chips: ["Met opening hours", "Do I need a Louvre reservation?", "British Museum admission", "Can I take photos at the National Museum of Korea?", "Can I get a refund on my ticket?"],
      verified: "Verified on the official page",
      general: "General guidance — please re-confirm on the official site",
    },
  };

  let lang = "ko";
  let lastQuery = null;

  const $ = (sel) => document.querySelector(sel);
  const t = (key) => I18N[lang][key];

  function applyStaticI18n() {
    document.documentElement.lang = lang;
    document.body.toggleAttribute("data-en", lang === "en");
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      const val = I18N[lang][key];
      if (typeof val === "string") el.innerHTML = val;
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      el.setAttribute("placeholder", I18N[lang][key]);
    });
    document.title = lang === "ko"
      ? "World Gallery — 방에서 즐기는 세계 미술관"
      : "World Gallery — museums from your room";
    renderChips();
    renderSourceStrip();
    if (lastQuery) {
      $("#results-label").innerHTML = t("resultsLabel")(escapeHtml(lastQuery));
    } else {
      $("#results-label").textContent = t("featuredLabel");
    }
  }

  function setLang(l) {
    lang = l;
    $("#btn-ko").classList.toggle("active", l === "ko");
    $("#btn-en").classList.toggle("active", l === "en");
    applyStaticI18n();
  }

  $("#btn-ko").addEventListener("click", () => setLang("ko"));
  $("#btn-en").addEventListener("click", () => setLang("en"));

  // ---------------- Sources strip ----------------
  let sourcesData = [];

  function renderSourceStrip() {
    const strip = $("#source-strip");
    strip.innerHTML = sourcesData.map((s) => {
      const label = lang === "ko" ? s.label_ko : s.label_en;
      const cls = s.live ? "tag" : "tag sample";
      const dot = s.live ? '<span class="dot-live">●</span> ' : "○ ";
      return `<span class="${cls}">${dot}${label}</span>`;
    }).join("");
  }

  async function loadSources() {
    try {
      const res = await fetch("/api/sources");
      sourcesData = await res.json();
      renderSourceStrip();
    } catch (e) {
      $("#source-strip").textContent = "";
    }
  }

  // ---------------- Search / results ----------------
  function artworkCard(a) {
    // referrerpolicy="no-referrer": some museum CDNs (e.g. AIC's IIIF host) hotlink-block
    // based on the Referer header and reject our localhost origin outright.
    const img = a.image_url
      ? `<img src="${a.image_url}" alt="${escapeHtml(a.title)}" loading="lazy" referrerpolicy="no-referrer" onerror="this.closest('.imgwrap').innerHTML='<div class=&quot;noimg&quot;>${lang === "ko" ? "이미지를 불러올 수 없음" : "IMAGE UNAVAILABLE"}</div>'">`
      : `<div class="noimg">${lang === "ko" ? "이미지 없음" : "NO IMAGE"}</div>`;
    const badges = [];
    if (a.is_public_domain) badges.push(`<span class="badge pd">${t("pdBadge")}</span>`);
    if (a.is_sample) badges.push(`<span class="badge sample">${t("sampleBadge")}</span>`);
    const alsoIn = (a.also_in && a.also_in.length)
      ? `<div class="institution">${t("alsoIn")}: ${a.also_in.join(", ")}</div>` : "";
    return `
      <article class="card ${a.is_sample ? "sample" : ""}">
        <div class="imgwrap">${img}</div>
        <div class="meta">
          <p class="institution">${escapeHtml(a.institution || a.source)}</p>
          <h3 class="title">${escapeHtml(a.title)}</h3>
          <p class="artist">${escapeHtml(a.artist)}${a.year ? " · " + escapeHtml(a.year) : ""}</p>
          ${alsoIn}
          <div class="badges">${badges.join("")}</div>
          ${a.source_url ? `<a class="src-link" href="${a.source_url}" target="_blank" rel="noopener">${t("sourceLink")} →</a>` : ""}
        </div>
      </article>`;
  }

  function escapeHtml(s) {
    return String(s ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  async function runSearch(q, { isFeatured = false } = {}) {
    const resultsEl = $("#results");
    const noteEl = $("#results-note");
    resultsEl.innerHTML = "";
    noteEl.textContent = t("loading");

    lastQuery = isFeatured ? null : q;
    $("#results-label").innerHTML = isFeatured ? t("featuredLabel") : t("resultsLabel")(escapeHtml(q));

    try {
      const res = await fetch(`/api/search?q=${encodeURIComponent(q)}&limit=6`);
      const data = await res.json();
      if (!data.results || !data.results.length) {
        noteEl.textContent = t("noResults");
        return;
      }
      resultsEl.innerHTML = data.results.map(artworkCard).join("");
      noteEl.textContent = data.translated_query ? t("translatedNote")(q) : "";
    } catch (e) {
      noteEl.textContent = lang === "ko" ? "검색 중 오류가 발생했습니다." : "Something went wrong while searching.";
    }
  }

  const FEATURED_SEEDS = ["van gogh", "monet", "rembrandt", "hokusai", "vermeer", "sculpture"];

  $("#search-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const q = $("#search-input").value.trim();
    if (q) runSearch(q);
  });

  // ---------------- Ask the Museum ----------------
  function renderChips() {
    const row = $("#chip-row");
    row.innerHTML = t("chips").map((c) => `<button type="button" class="chip">${escapeHtml(c)}</button>`).join("");
    row.querySelectorAll(".chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        $("#ask-input").value = btn.textContent;
        askQuestion(btn.textContent);
      });
    });
  }

  function qaBlock(question, answerData) {
    const meta = [];
    if (answerData.confidence === "verified_live") meta.push(t("verified"));
    else if (answerData.confidence === "general_knowledge") meta.push(t("general"));
    if (answerData.as_of) meta.push(`as of ${answerData.as_of}`);
    const src = answerData.source_url
      ? ` · <a href="${answerData.source_url}" target="_blank" rel="noopener">${t("sourceLink")}</a>` : "";
    return `
      <div class="qa">
        <div class="q">${escapeHtml(question)}</div>
        <div class="a">${escapeHtml(answerData.answer)}</div>
        ${meta.length || src ? `<div class="a-meta">${meta.join(" · ")}${src}</div>` : ""}
      </div>`;
  }

  async function askQuestion(question) {
    const transcript = $("#transcript");
    const pendingId = "pending-" + Date.now();
    transcript.insertAdjacentHTML("afterbegin", `
      <div class="qa" id="${pendingId}">
        <div class="q">${escapeHtml(question)}</div>
        <div class="a">${t("askLoading")}</div>
      </div>`);
    try {
      const res = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, lang }),
      });
      const data = await res.json();
      document.getElementById(pendingId).outerHTML = qaBlock(question, data);
    } catch (e) {
      document.getElementById(pendingId).outerHTML = qaBlock(question, {
        answer: lang === "ko" ? "일시적인 오류가 발생했습니다. 잠시 후 다시 시도해 주세요." : "Something went wrong. Please try again shortly.",
      });
    }
  }

  $("#ask-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const q = $("#ask-input").value.trim();
    if (!q) return;
    askQuestion(q);
    $("#ask-input").value = "";
  });

  // ---------------- Init ----------------
  applyStaticI18n();
  loadSources();
  runSearch(FEATURED_SEEDS[Math.floor(Math.random() * FEATURED_SEEDS.length)], { isFeatured: true });
})();
