#!/usr/bin/env python3
"""Build a consistently encoded UTM tracking URL without making a network request."""
from __future__ import annotations

import argparse
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="landing-page URL")
    parser.add_argument("--source", required=True)
    parser.add_argument("--medium", required=True)
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--content")
    parser.add_argument("--term")
    parser.add_argument("--replace-existing", action="store_true")
    args = parser.parse_args()
    parts = urlsplit(args.url)
    if not parts.scheme or not parts.netloc:
        parser.error("url must include a scheme and host, such as https://example.com/page")
    current = [] if args.replace_existing else [(key, value) for key, value in parse_qsl(parts.query, keep_blank_values=True) if not key.lower().startswith("utm_")]
    current.extend((key, value) for key, value in {"utm_source": args.source, "utm_medium": args.medium, "utm_campaign": args.campaign, "utm_content": args.content, "utm_term": args.term}.items() if value)
    print(urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(current), parts.fragment)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
