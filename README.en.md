# World Gallery

A home-viewing gallery over worldwide public art APIs, with a small "Ask
the Museum" visitor-FAQ assistant. Editorial, NY-gallery-wall design.
Korean/English UI.

## Quick start

```bash
python3.12 -m venv .venv       # 3.13/3.14 currently break pydantic-core wheels — use 3.12
./.venv/bin/pip install -r backend/requirements.txt
cp .env.example .env           # optional — fill in any API keys you have
./.venv/bin/python -m uvicorn backend.main:app --reload --port 8077
```

Open http://127.0.0.1:8077/

Run tests: `./.venv/bin/python -m pytest backend/tests -v`

## Deploy (Render)

This repo includes a `render.yaml` blueprint — Render will auto-detect it.

1. Push this repo to GitHub (already done if you're reading this on GitHub).
2. Go to https://dashboard.render.com/blueprints → **New Blueprint Instance** →
   connect this repo. Render reads `render.yaml` and provisions the web
   service automatically (free plan, Python 3.12, `uvicorn backend.main:app`).
3. Optionally set any of the API keys from `.env.example` as environment
   variables in the Render dashboard (Settings → Environment) — everything
   works without them, just with sample data for those sources.
4. First deploy takes a couple of minutes; Render gives you a
   `https://<service-name>.onrender.com` URL when it's live.

The free plan spins down after 15 minutes idle and takes ~30-50s to wake up
on the next request — normal for a free-tier demo, not a bug.

## Architecture

```
backend/
  adapters/        one file per museum/data source, normalized to Artwork
  merge.py         cross-source dedup (Wikidata QID, else source+institution id)
  faq/              curated visitor-FAQ knowledge base + keyword retrieval engine
  ko_artist_map.py  KO -> EN term substitution (collection APIs are English-indexed)
  cache.py          in-process TTL cache for /api/search
  rate_limit.py     per-IP fixed-window limiter for /api/*
  main.py           FastAPI app: /api/search, /api/ask, /api/sources, /api/img, static frontend
static/
  index.html / style.css / app.js   vanilla frontend, no build step
```

**Adapter pattern.** Every source implements `Adapter.search(query, limit) ->
list[Artwork]`. Live, keyless: Met, Art Institute of Chicago, Cleveland
Museum of Art, V&A, Wikidata. Live-with-a-key (fall back to sample data if
unset): Rijksmuseum, Smithsonian, Harvard, Europeana, Korean National
Museums. Sample-only for now (real API exists, integration not finished):
Getty, DPLA, DigitalNZ, Te Papa. `/api/sources` reports which is which; the
frontend shows sample results with a dashed border and a "샘플 데이터" /
"Sample data" badge — never silently presented as live.

**Merge.** Cross-source duplicates are grouped by Wikidata QID when an
adapter can supply one; otherwise each `(source, institution id)` pair is
treated as unique. This is the strongest identifier available without a
full entity-resolution pipeline — documented as a known limitation, not
hidden.

**Image proxy.** AIC's IIIF CDN hotlink-blocks cross-origin `<img>` requests
at the Cloudflare/Fetch-Metadata level (confirmed: direct browser
navigation works, embedded `<img>` does not, even with
`referrerpolicy="no-referrer"`), and requests from non-browser HTTP clients
(curl, httpx) get the same block regardless of headers. `/api/img` proxies
a fixed allowlist of known image hosts through our backend so the browser
never talks to them directly; unlisted hosts get a 400 (not an open
proxy — SSRF-safe). Cleveland, V&A, Met, and Wikimedia Commons all proxy
successfully. AIC's own CDN blocks even our server-side proxy request —
in that case the frontend degrades to a text label ("이미지를 불러올 수
없음" / "IMAGE UNAVAILABLE") instead of a broken image icon; the artwork's
metadata and source link still work.

**FAQ chatbot.** Not an LLM call — a small keyword-scored retrieval engine
over a hand-written FAQ dataset (`backend/faq/faq_data.py`). Every entry
carries a `confidence` (`verified_live` if we fetched the official page
during this build, `general_knowledge` otherwise), a `source_url`, and an
`as_of` date; general-knowledge answers always append a re-confirm caveat.
Ambiguous questions ("입장료 얼마야?" with no museum named) get a
clarifying question, not a guess. Unmatched questions get an explicit "I
don't know, ask the museum directly" fallback — never a fabricated answer.
Most museum FAQ/visit-info pages (artic.edu, moma.org, britishmuseum.org,
museum.go.kr) return 403/429 to automated fetchers, so this is a curated
summary dataset, not a live crawl — documented in the module docstring.

## Non-functional notes

- **Scalability.** The app is stateless (no sessions, no local writes), so
  it scales horizontally behind a load balancer as-is. The TTL cache and
  rate limiter are in-process; running multiple workers would need those
  moved to a shared store (Redis) to enforce limits/cache hits across
  processes — noted in each module's docstring.
- **Availability.** Each adapter's `search()` is wrapped individually in
  `asyncio.gather`, so one flaky upstream (timeout, 403, malformed JSON)
  degrades to "no results from that source" rather than failing the whole
  request. `/api/health` for liveness checks.
- **Security.** No secrets in code — all API keys via env vars
  (`.env`, gitignored). `/api/img` is an allowlisted proxy, not an open
  one. CORS defaults to `*` for easy local cloning but is overridable via
  `ALLOWED_ORIGINS`. All user-supplied text rendered client-side goes
  through `escapeHtml()` before hitting `innerHTML`. Query/body params are
  length- and range-bounded (`Query(..., max_length=200)`,
  `limit: le=20`, etc.) so a client can't force an oversized fan-out.
  `/api/search` and `/api/ask` are rate-limited per IP.
- **Testing.** `backend/tests/` covers merge/dedup logic, the FAQ engine's
  matching + ambiguity + fallback behavior, the KO→EN translation map, and
  the API layer via `TestClient` with a fake adapter (no network calls in
  CI). Run with `pytest backend/tests -v`.

## Known limitations (intentional, not oversights)

- Full-text search quality varies per source's own search engine — e.g.
  the Met's API returns loosely-related results for artists it holds no
  work by (confirmed: `q=klimt` returns Egyptian funerary texts as
  "matches"). That's the Met's ranking, not a bug here.
- Korean search only works well for the artist/term list in
  `ko_artist_map.py`; everything else passes through unchanged because none
  of these collection APIs index Korean metadata.
- Getty, DPLA, DigitalNZ, and Te Papa are wired into the UI and `/api/sources`
  but return sample data only — real integration was out of scope for this
  pass.
