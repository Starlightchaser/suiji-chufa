"""Render one portable inspiration card from JSON and an optional local photo."""

import argparse
import base64
import json
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import urlsplit


ASSETS = Path(__file__).resolve().parents[1] / "assets"
IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def link(url, label):
    address = urlsplit(url)
    if address.scheme not in {"http", "https"} or not address.hostname:
        raise ValueError(f"Expected an HTTP(S) source link: {url}")
    return f'<a href="{escape(url)}">{escape(label)}</a>'


def render_section(label, entries, source_count):
    if not entries:
        return ""

    items = []
    for entry in entries:
        source_ids = entry["sources"]
        if not source_ids or any(
            type(number) is not int or not 1 <= number <= source_count
            for number in source_ids
        ):
            raise ValueError(f"Invalid source numbers for {entry['title']}")
        citations = "".join(
            f'<a href="#source-{number}" aria-label="出处 {number}">[{number}]</a>'
            for number in source_ids
        )
        tip = entry.get("tip")
        tip_html = f'<p class="tip">{escape(tip)}</p>' if tip else ""
        items.append(
            f'<article class="experience"><h3>{escape(entry["title"])}</h3>'
            f'<p>{escape(entry["body"])}<sup>{citations}</sup></p>{tip_html}</article>'
        )
    return f"<section><h2>{label}</h2>{''.join(items)}</section>"


def render_photo(photo, directory):
    if not photo:
        return ""

    path = directory / photo["file"]
    mime = IMAGE_TYPES.get(path.suffix.lower())
    if mime is None:
        raise ValueError("Use a local JPG, PNG, or WebP photo.")
    image = base64.b64encode(path.read_bytes()).decode("ascii")
    caption = escape(photo["caption"])
    attribution = escape(photo.get("author", ""))
    if photo.get("source_url"):
        attribution = link(photo["source_url"], photo.get("author", "原图"))
    license_label = photo.get("license")
    if photo.get("license_url"):
        license_label = link(photo["license_url"], photo["license"])
    elif license_label:
        license_label = escape(license_label)
    credit = "".join(f" · {part}" for part in (attribution, license_label) if part)
    return (
        f'<figure><img src="data:{mime};base64,{image}" alt="{caption}">'
        f"<figcaption>{caption}{credit}</figcaption></figure>"
    )


def render(input_path):
    card = json.loads(input_path.read_text(encoding="utf-8-sig"))
    sources = card.get("sources", [])
    items = [
        f'<li id="source-{number}">{link(source["url"], source["title"])}</li>'
        for number, source in enumerate(sources, start=1)
    ]
    footer = f'<footer><strong>出处</strong><ol>{"".join(items)}</ol></footer>' if items else ""
    template = Template((ASSETS / "card.html").read_text(encoding="utf-8"))
    return template.substitute(
        destination=escape(card["destination"]),
        region=escape(card["region"]),
        headline=escape(card["headline"]),
        photo=render_photo(card.get("photo"), input_path.parent),
        experiences=render_section("值得做的事", card.get("experiences"), len(sources)),
        extras=render_section("还可以", card.get("extras"), len(sources)),
        sources=footer,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        html = render(args.input)
        args.output.write_text(html, encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
