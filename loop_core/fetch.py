"""Fetch a challenge URL: extract readable text, and snapshot the original content."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import requests

_USER_AGENT = "veriloop/0.1 (+https://github.com/jielimanyili/veriloop)"


def _html2text(html: str) -> str:
    import html2text

    h = html2text.HTML2Text()
    h.ignore_links = True
    h.ignore_images = True
    h.body_width = 0
    return re.sub(r"\n{3,}", "\n\n", h.handle(html)).strip()


def fetch_text(url: str) -> str:
    resp = requests.get(url, timeout=60, headers={"User-Agent": _USER_AGENT})
    resp.raise_for_status()
    return _html2text(resp.text)


def snapshot(url: str, out_dir: str | Path, text: str | None = None) -> dict:
    """Capture the original content: raw HTML, extracted text, and provenance.

    Saves to `out_dir`:
      - challenge.html   (raw original HTML, byte-for-byte)
      - challenge.md     (extracted text; extracted here if `text` is None)
      - provenance.json  (url, final_url, fetched_at, sha256 hashes, headers)

    Returns the provenance dict.
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    resp = requests.get(url, timeout=60, headers={"User-Agent": _USER_AGENT})
    resp.raise_for_status()

    html = resp.text
    if text is None:
        text = _html2text(html)

    (out / "challenge.html").write_text(html, encoding="utf-8")
    (out / "challenge.md").write_text(text, encoding="utf-8")

    prov = {
        "url": url,
        "final_url": resp.url,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": resp.status_code,
        "content_type": resp.headers.get("Content-Type", ""),
        "html_bytes": len(html.encode("utf-8")),
        "md_chars": len(text),
        "sha256_html": hashlib.sha256(html.encode("utf-8")).hexdigest(),
        "sha256_md": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }
    (out / "provenance.json").write_text(json.dumps(prov, indent=2) + "\n", encoding="utf-8")
    return prov

