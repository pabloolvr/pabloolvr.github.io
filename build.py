"""
Generates the site's pages. Run it after adding or editing a project:

    python build.py

What to edit:
    data/template.html           header, menu and everything shared by all pages
    data/page-main/*.html        the two project lists (covers)
    data/page-portfolio/*.html   the content of each project

What gets generated (do not edit, changes are overwritten):
    index.html, other-works/index.html and <project>/index.html

To add a project:
    1. Create data/page-portfolio/<name>.html
    2. Add its cover to a list in data/page-main, linking to "/<name>/"
    3. Optional: add a 1200x630 image for link previews at
       data/images/previews/<name>.jpg (the first screenshot is used without it)
    4. Run this script

To test locally, run "python -m http.server" and open http://localhost:8000
"""

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE_URL = "https://pabloolvr.github.io"
SITE_TITLE = "Pablo Oliveira"
SITE_DESCRIPTION = "Game developer interested in Gameplay Programming."
DESCRIPTION_LENGTH = 200

# list page -> its address
LISTS = {"portfolio": "/", "other-works": "/other-works/"}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def plain_text(markup):
    """Removes tags and extra spaces."""
    text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())
    return re.sub(r" ([.,;:!?])", r"\1", text)


def shorten(text):
    if len(text) <= DESCRIPTION_LENGTH:
        return text
    return text[:DESCRIPTION_LENGTH].rsplit(" ", 1)[0].rstrip(" ,.;:") + "..."


def find(pattern, content, what, name):
    match = re.search(pattern, content, re.S)
    if not match:
        raise SystemExit(f"{name}: could not find {what}")
    return match.group(1)


def image_tags(name, content):
    preview = f"data/images/previews/{name}.jpg"
    if not (ROOT / preview).exists():
        preview = find(r'<img[^>]*\ssrc="/?([^"]+)"', content, "a screenshot", name)
    return (
        f'<meta property="og:image" content="{SITE_URL}/{preview}">\n'
        f'    <meta name="twitter:card" content="summary_large_image">'
    )


def write_page(address, title, description, content, image=""):
    values = {
        "title": html.escape(title),
        "description": html.escape(description),
        "url": SITE_URL + address,
        "image": image,
        "portfolio-current": ' aria-current="page"' if address == "/" else "",
        "other-works-current": ' aria-current="page"' if address == "/other-works/" else "",
        "content": content.strip(),
    }
    page = re.sub(r"\{\{([a-z-]+)\}\}", lambda m: values[m.group(1)], read("data/template.html"))
    path = ROOT / address.strip("/") / "index.html"
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\r\n") as file:
        file.write(page)
    print("  " + address)


def main():
    projects = []
    for name, address in LISTS.items():
        content = read(f"data/page-main/{name}.html")
        # covers inside <!-- --> are hidden, so they get no page
        content = re.sub(r"<!--.*?-->\s*", "", content, flags=re.S)
        projects += re.findall(r'href="/([a-z0-9-]+)/"', content)
        title = SITE_TITLE if address == "/" else f"Other works | {SITE_TITLE}"
        write_page(address, title, SITE_DESCRIPTION, content)

    for name in projects:
        content = read(f"data/page-portfolio/{name}.html")
        title = plain_text(find(r"<h1[^>]*>(.*?)</h1>", content, "a title", name))
        text = plain_text(find(r'<p class="description">(.*?)</p>', content, "a description", name))
        write_page(f"/{name}/", f"{title} | {SITE_TITLE}", shorten(text), content, image_tags(name, content))

    print(f"Done: {len(projects)} projects.")


if __name__ == "__main__":
    main()
