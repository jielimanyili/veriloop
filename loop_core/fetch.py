"""Fetch a challenge URL and extract readable text for requirement parsing."""
from __future__ import annotations

import re

import requests


def fetch_text(url: str) -> str:
    import html2text

    resp = requests.get(
        url, timeout=60, headers={"User-Agent": "veriloop/0.1 (+https://github.com/veriloop)"}
    )
    resp.raise_for_status()
    h = html2text.HTML2Text()
    h.ignore_links = True
    h.ignore_images = True
    h.body_width = 0
    text = h.handle(resp.text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text
