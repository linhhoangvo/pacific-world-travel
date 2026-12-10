#!/usr/bin/env python3
"""Build Pacific World Travel CMS articles without modifying legacy article pages."""
from pathlib import Path
import html, re
import yaml, markdown

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "content" / "posts"
LIST = ROOT / "journal.html"
TEMPLATE = ROOT / "journal-perfect-golf-day-da-nang-hoi-an.html"
START, END = "<!-- CMS GENERATED START -->", "<!-- CMS GENERATED END -->"

def esc(s):
    return html.escape(str(s or ""), quote=True)

def main():
    original = TEMPLATE.read_text(encoding="utf-8")
    before, rest = original.split("<main>", 1)
    _, after = rest.rsplit("</main>", 1)
    listing = LIST.read_text(encoding="utf-8")
    listing = re.sub(re.escape(START) + r".*?" + re.escape(END), "", listing, flags=re.S)
    cards = {"golf": [], "business": [], "mice": []}
    posts = sorted(POSTS.glob("*.md")) if POSTS.exists() else []
    for file in posts:
        raw = file.read_text(encoding="utf-8")
        matched = re.match(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", raw, flags=re.S)
        if not matched:
            raise ValueError(f"Missing front matter in {file}")
        meta = yaml.safe_load(matched.group(1)) or {}
        title = str(meta.get("title") or file.stem)
        description = str(meta.get("description") or "")
        category = str(meta.get("category") or "Travel advice")
        photo = str(meta.get("image") or "")
        if not photo:
            raise ValueError(f"Featured image required for {file}")
        slug = re.sub("[^a-z0-9-]", "-", file.stem.lower()).strip("-")
        page = f"journal-{slug}.html"
        content = markdown.markdown(matched.group(2), extensions=["extra", "sane_lists"])
        article = ('<article class="journal-article"><a class="breadcrumb" href="journal.html">← Back to the Journal</a>'
            '<div class="journal-kicker">' + esc(category) + ' · Vietnam</div>'
            '<h1>' + esc(title) + '</h1><p class="journal-article-lead">' + esc(description) + '</p>'
            '<img class="journal-feature" src="' + esc(photo) + '" alt="' + esc(title) + '">'
            '<div class="journal-copy">' + content +
            '<div class="journal-cta"><h2>Planning a journey to Vietnam?</h2>'
            '<p>Tell us the dates, destinations and travellers you have in mind.</p>'
            '<a href="contact.html">Start a conversation →</a></div>'
            '<a class="journal-back" href="journal.html">← Explore more stories</a></div></article>')
        head = re.sub(r"<title>.*?</title>", lambda _: "<title>" + esc(title)
                      + " | Pacific World Travel</title>", before, count=1, flags=re.S)
        head = re.sub(r'<meta name="description" content="[^"]*">',
                      lambda _: '<meta name="description" content="' + esc(description) + '">',
                      head, count=1)
        (ROOT / page).write_text(head + '<main>' + article + '</main>' + after, encoding="utf-8")
        if f'href="{page}"' in listing:
            continue
        label = category.lower()
        key = ("golf" if "golf" in label else "mice"
               if any(term in label for term in ("meeting", "incentive", "mice", "event", "retreat"))
               else "business")
        service = {"golf": "Golf Travel", "business": "Business Travel", "mice": "MICE & Incentives"}[key]
        cards[key].append(
            f'<article class="card"><figure><img loading="lazy" src="{esc(photo)}" alt="{esc(title)}" width="800" height="533"></figure>'
            f'<div class="card-copy"><p class="eyebrow">{esc(service)}</p><h3><a href="{esc(page)}">{esc(title)}</a></h3>'
            f'<p>{esc(description)}</p><a class="story-link" href="{esc(page)}">Read {esc(title)} →</a></div></article>')
    for key, entries in cards.items():
        anchor = f"<!-- CMS {key.upper()} CARDS -->"
        if anchor not in listing:
            raise ValueError(f"Could not locate the Journal {key} article grid")
        if entries:
            listing = listing.replace(anchor, anchor + START + "".join(entries) + END, 1)
    LIST.write_text(listing, encoding="utf-8")
    print(f"Generated {len(posts)} CMS articles")

if __name__ == "__main__":
    main()
