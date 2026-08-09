"""Environment-based configuration. No API keys are ever hard-coded here."""
import os
from pathlib import Path

# Load .env if present (project root, not committed to git).
try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass


def env(name: str) -> str | None:
    val = os.environ.get(name)
    return val if val else None


# Keys are OPTIONAL. Adapters that need a key fall back to clearly-marked
# sample data when the corresponding variable is not set.
SMITHSONIAN_API_KEY = env("SMITHSONIAN_API_KEY")
HARVARD_API_KEY = env("HARVARD_API_KEY")
EUROPEANA_API_KEY = env("EUROPEANA_API_KEY")
RIJKSMUSEUM_API_KEY = env("RIJKSMUSEUM_API_KEY")
DPLA_API_KEY = env("DPLA_API_KEY")
DIGITALNZ_API_KEY = env("DIGITALNZ_API_KEY")
DATA_GO_KR_KEY = env("DATA_GO_KR_KEY")

HTTP_TIMEOUT = float(env("HTTP_TIMEOUT") or 6.0)

# Some upstream APIs (Met, Wikimedia) reject the default httpx UA string as
# bot traffic; a descriptive UA identifying the app fixes it and follows
# Wikimedia's own UA policy.
DEFAULT_HEADERS = {
    "User-Agent": "WorldGalleryMVP/0.1 (home-gallery educational demo; contact: kangsikseoul@gmail.com)"
}
