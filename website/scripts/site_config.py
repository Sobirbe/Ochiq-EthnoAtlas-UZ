"""Public address for the static build. Override only after connecting a domain."""
import os
import re
from urllib.parse import urlsplit

PAGES_URL = "https://sobirbe.github.io/Ochiq-EthnoAtlas-UZ/"
SITE_URL = os.environ.get("ETHNOATLAS_SITE_URL", PAGES_URL).rstrip("/") + "/"
if not re.fullmatch(r"https://[a-zA-Z0-9.-]+/(?:[a-zA-Z0-9_-]+/)*", SITE_URL):
    raise ValueError("Expected an HTTPS site URL without a query or fragment")
SITE_PATH = urlsplit(SITE_URL).path


def publish_links(text):
    return (text.replace(PAGES_URL, SITE_URL)
            .replace(PAGES_URL[8:-1], SITE_URL[8:-1]))
