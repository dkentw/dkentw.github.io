"""Check local links and image assets in the generated Astro site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit, urljoin
import sys

ROOT = Path("dist").resolve()
ORIGIN = "https://dkentw.github.io"
errors = []


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for attr in ("href", "src", "poster"):
            if attrs.get(attr):
                self.links.append((tag, attr, attrs[attr]))
        if tag == "meta" and attrs.get("property") == "og:image":
            if attrs.get("content"):
                self.links.append((tag, "content", attrs["content"]))
        if tag == "img" and "alt" not in attrs:
            errors.append(f"{self.filename}: image missing alt attribute")


def check(page, value):
    relative = page.relative_to(ROOT).as_posix()
    base = ORIGIN + "/" + relative
    url = urlsplit(urljoin(base, value))
    if url.scheme not in ("http", "https") or url.netloc != urlsplit(ORIGIN).netloc:
        return
    path = (ROOT / unquote(url.path).lstrip("/")).resolve()
    if not path.is_relative_to(ROOT):
        errors.append(f"{relative}: invalid local path {value}")
        return
    if path.is_file() or (path / "index.html").is_file():
        return
    if path.with_suffix(".html").is_file() and not url.path.endswith("/"):
        return
    errors.append(f"{relative}: missing local target {value}")


pages = sorted(ROOT.rglob("*.html"))
if not pages:
    sys.exit("No generated HTML files found in dist")

for page in pages:
    parser = Page()
    parser.filename = page.relative_to(ROOT)
    parser.feed(page.read_text(encoding="utf-8"))
    parser.close()
    for tag, attr, value in parser.links:
        check(page, value)

if errors:
    print("\n".join(sorted(set(errors))))
    sys.exit(1)

print(f"Validated local links and image attributes in {len(pages)} HTML pages.")
