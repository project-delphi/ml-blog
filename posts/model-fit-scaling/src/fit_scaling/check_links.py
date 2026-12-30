"""Check every link, image and script of the rendered pages.

    python -m fit_scaling.check_links _site
    python -m fit_scaling.check_links _site --external   # also ask the other web sites

A local link must lead to a file, and to an anchor that exists in it. Links to other web
sites are counted, and with ``--external`` they are requested once each.
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urlsplit

# Some sites turn robots away with these. The page is there all the same.
SHY = {401, 403, 405, 406, 418, 429}


class Page(HTMLParser):
    """The links that leave a page and the anchors that it offers."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.anchors: set[str] = set()

    def handle_starttag(
        self, tag: str, attributes: list[tuple[str, str | None]]
    ) -> None:
        """Collect what one tag points at and what it can be reached by."""
        for name, value in attributes:
            if name in ("id", "name") and value:
                self.anchors.add(value)
            elif name in ("href", "src") and value:
                self.links.append(value)


def read(path: Path) -> Page:
    """Parse one page."""
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    return page


def local_faults(site: Path, pages: dict[Path, Page]) -> list[str]:
    """Links inside the site that lead nowhere."""
    faults = []
    for path, page in pages.items():
        for link in page.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc:
                continue
            target, anchor = urldefrag(link)
            place = path
            if target:
                clean = unquote(urlsplit(target).path)
                start = site if clean.startswith("/") else path.parent
                place = (start / clean.lstrip("/")).resolve()
                if place.is_dir():
                    place = place / "index.html"
            if not place.exists():
                faults.append(f"{path.name}: {link} leads to no file")
            elif (
                anchor
                and place in pages
                and unquote(anchor) not in pages[place].anchors
            ):
                faults.append(f"{path.name}: {link} leads to no such anchor")
    return faults


def ask(url: str) -> str | None:
    """Request one page of another site; None when it answers."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=30):
            return None
    except urllib.error.HTTPError as error:
        return None if error.code in SHY else f"{url} answers {error.code}"
    except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
        return f"{url} does not answer: {error}"


def main() -> None:
    """Read the command line, check, and exit with 1 when a link is broken."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("site", type=Path)
    parser.add_argument("--external", action="store_true")
    options = parser.parse_args()
    site = options.site.resolve()
    pages = {path.resolve(): read(path) for path in sorted(site.rglob("*.html"))}
    if not pages:
        sys.exit(f"no pages in {site}: render them first")
    faults = local_faults(site, pages)
    away = sorted(
        {
            urldefrag(link)[0]
            for page in pages.values()
            for link in page.links
            if urlsplit(link).scheme in ("http", "https")
        }
    )
    if options.external:
        with ThreadPoolExecutor(8) as pool:
            faults += [fault for fault in pool.map(ask, away) if fault]
    print("\n".join(faults))
    links = sum(len(page.links) for page in pages.values())
    asked = "requested" if options.external else "not requested"
    print(
        f"{len(pages)} pages, {links} links, {len(away)} pages of other sites ({asked}), "
        f"{len(faults)} broken"
    )
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main()
