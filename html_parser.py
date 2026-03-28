#!/usr/bin/env python3
"""
HTML Parser Script
Liest und analysiert HTML-Dateien oder HTML von URLs.
"""

import sys
import argparse
from html.parser import HTMLParser
from urllib.request import urlopen
from urllib.error import URLError
from pathlib import Path


class HTMLReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.text_content = []
        self.links = []
        self.images = []
        self.current_tag = None

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.current_tag = tag
        attrs_dict = dict(attrs)

        if tag == "a" and "href" in attrs_dict:
            self.links.append(attrs_dict["href"])
        if tag == "img" and "src" in attrs_dict:
            self.images.append(attrs_dict.get("src", ""))

    def handle_data(self, data):
        text = data.strip()
        if text:
            self.text_content.append(text)

    def get_summary(self):
        from collections import Counter
        tag_counts = Counter(self.tags)
        return {
            "tag_counts": dict(tag_counts),
            "total_tags": len(self.tags),
            "text_blocks": len(self.text_content),
            "links": self.links,
            "images": self.images,
        }


def read_html_from_file(filepath: str) -> str:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Datei nicht gefunden: {filepath}")
    return path.read_text(encoding="utf-8")


def read_html_from_url(url: str) -> str:
    try:
        with urlopen(url, timeout=10) as response:
            return response.read().decode("utf-8")
    except URLError as e:
        raise RuntimeError(f"URL konnte nicht geladen werden: {e}")


def parse_html(html_content: str, verbose: bool = False) -> HTMLReader:
    parser = HTMLReader()
    parser.feed(html_content)
    return parser


def print_results(parser: HTMLReader, verbose: bool = False):
    summary = parser.get_summary()

    print("\n=== HTML Analyse ===")
    print(f"Gefundene Tags gesamt : {summary['total_tags']}")
    print(f"Text-Blöcke           : {summary['text_blocks']}")
    print(f"Links                 : {len(summary['links'])}")
    print(f"Bilder                : {len(summary['images'])}")

    print("\n--- Tag-Übersicht ---")
    for tag, count in sorted(summary["tag_counts"].items(), key=lambda x: -x[1]):
        print(f"  <{tag}>: {count}x")

    if summary["links"]:
        print("\n--- Links ---")
        for link in summary["links"]:
            print(f"  {link}")

    if summary["images"]:
        print("\n--- Bilder ---")
        for img in summary["images"]:
            print(f"  {img}")

    if verbose and parser.text_content:
        print("\n--- Text-Inhalt ---")
        for text in parser.text_content:
            print(f"  {text}")


def main():
    parser = argparse.ArgumentParser(
        description="HTML Parser - Liest HTML aus Datei oder URL"
    )
    parser.add_argument(
        "source",
        help="Pfad zur HTML-Datei oder URL (z.B. datei.html)",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Zeigt auch den Text-Inhalt an",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Gibt den rohen HTML-Code aus",
    )

    args = parser.parse_args()
    source = args.source

    try:
        if source.startswith("http://") or source.startswith("https://"):
            print(f"Lade HTML von URL: {source}")
            html_content = read_html_from_url(source)
        else:
            print(f"Lese HTML-Datei: {source}")
            html_content = read_html_from_file(source)

        if args.raw:
            print("\n=== Roher HTML-Code ===")
            print(html_content)
            return

        reader = parse_html(html_content, verbose=args.verbose)
        print_results(reader, verbose=args.verbose)

    except (FileNotFoundError, RuntimeError) as e:
        print(f"Fehler: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
