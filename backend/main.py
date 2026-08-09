"""World Gallery — a home-viewing gallery over worldwide public art APIs,
plus a small "Ask the Museum" visitor-FAQ assistant.

Run: uvicorn backend.main:app --reload --port 8077  (from the project root)
"""
import asyncio
import os
from pathlib import Path
from urllib.parse import urlparse

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from .adapters import REGISTRY
from .merge import merge_artworks
from .faq import answer as faq_answer
from .ko_artist_map import translate_for_search
from .cache import TTLCache
from .rate_limit import RateLimitMiddleware
from . import config

APP_ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = APP_ROOT / "static"

app = FastAPI(title="World Gallery API")

# CORS is wide open by default because this is meant to be cloned and run
# locally. Set ALLOWED_ORIGINS (comma-separated) before exposing this
# publicly, e.g. ALLOWED_ORIGINS=https://yourdomain.com
_allowed_origins_env = os.environ.get("ALLOWED_ORIGINS")
ALLOWED_ORIGINS = [o.strip() for o in _allowed_origins_env.split(",")] if _allowed_origins_env else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
# A single /api/search call fans out to ~14 upstream APIs, so this endpoint
# needs its own ceiling independent of generic infra rate limiting —
# otherwise one abusive client can amplify into a denial-of-service against
# the museums' own APIs, not just ours.
app.add_middleware(RateLimitMiddleware, limit=60, window_seconds=60, paths=("/api/search", "/api/ask", "/api/img"))

search_cache = TTLCache(ttl_seconds=300)


# Some museum CDNs (notably AIC's IIIF host) hotlink-block image requests
# that carry a foreign Referer header, which breaks plain <img src="..."> in
# a browser even though our own server-side httpx calls succeed fine. We
# proxy known-safe image hosts through our own backend so the browser never
# talks to them directly. This is a fixed allowlist, not an open proxy, to
# avoid turning /api/img into an SSRF vector.
PROXIED_IMAGE_HOSTS = {
    "images.metmuseum.org",
    "www.artic.edu",
    "openaccess-cdn.clevelandart.org",
    "framemark.vam.ac.uk",
    "commons.wikimedia.org",
    "upload.wikimedia.org",
    "lh3.googleusercontent.com",
    "images.si.edu",
    "ids.si.edu",
    "nrs.harvard.edu",
    "www.rijksmuseum.nl",
}


def _proxied(url: str | None) -> str | None:
    if not url:
        return url
    host = urlparse(url).hostname or ""
    if host in PROXIED_IMAGE_HOSTS:
        from urllib.parse import quote

        return f"/api/img?u={quote(url, safe='')}"
    return url


@app.get("/api/img")
async def img_proxy(u: str):
    host = urlparse(u).hostname or ""
    if host not in PROXIED_IMAGE_HOSTS:
        raise HTTPException(status_code=400, detail="host not allowed")
    try:
        async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT, headers=config.DEFAULT_HEADERS) as client:
            r = await client.get(u, follow_redirects=True)
            r.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="upstream image fetch failed")
    content_type = r.headers.get("content-type", "image/jpeg")
    return Response(content=r.content, media_type=content_type, headers={"Cache-Control": "public, max-age=86400"})


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/sources")
async def sources():
    return [
        {
            "key": a.key,
            "label_en": a.label,
            "label_ko": a.label_ko,
            "needs_key": a.needs_key,
            "live": a.is_configured(),
            "homepage": a.homepage,
        }
        for a in REGISTRY
    ]


@app.get("/api/search")
async def search(q: str = Query(..., min_length=1, max_length=200), limit: int = Query(6, ge=1, le=20)):
    effective_q = translate_for_search(q)

    cache_key = f"{effective_q.lower()}::{limit}"
    cached = search_cache.get(cache_key)
    if cached is not None:
        merged = cached
    else:
        async def run_one(adapter):
            try:
                return await adapter.search(effective_q, limit=limit)
            except Exception:
                # A single flaky upstream must never break the whole search —
                # degrade gracefully to "no results from this source" instead.
                return []

        results_by_source = await asyncio.gather(*(run_one(a) for a in REGISTRY))
        flat = [art for group in results_by_source for art in group]
        merged = merge_artworks(flat)
        merged.sort(key=lambda d: (d["is_sample"], not bool(d["image_url"])))
        search_cache.set(cache_key, merged)

    # Proxy rewriting happens outside the cached value so PROXIED_IMAGE_HOSTS
    # changes (or a future switch to signed/expiring proxy URLs) take effect
    # immediately without needing a cache flush.
    results = []
    for d in merged:
        d = dict(d)
        d["image_url"] = _proxied(d["image_url"])
        d["thumbnail_url"] = _proxied(d["thumbnail_url"])
        results.append(d)

    return {
        "query": q,
        "translated_query": effective_q if effective_q != q else None,
        "count": len(results),
        "results": results,
    }


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)
    lang: str = "ko"


@app.post("/api/ask")
async def ask(req: AskRequest):
    lang = req.lang if req.lang in ("ko", "en") else "ko"
    return faq_answer(req.question, lang)


# ---- static frontend ----
app.mount("/assets", StaticFiles(directory=str(STATIC_DIR)), name="assets")


@app.get("/")
async def index():
    return FileResponse(str(STATIC_DIR / "index.html"))
