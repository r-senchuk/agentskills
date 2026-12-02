#!/usr/bin/env python3
"""Collect a bounded set of public, same-origin HTML pages; not an indexing test."""
import argparse
import json
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import deque
from html.parser import HTMLParser

AGENT = 'SiteReviewBot'
MAX_BYTES = 2_000_000


def origin(url):
    p = urllib.parse.urlsplit(url)
    port = p.port
    if port is None:
        port = 443 if p.scheme == 'https' else 80
    return p.scheme, p.hostname, port


def same_origin_target(url, reference, allowed_origin):
    try:
        target, _ = urllib.parse.urldefrag(urllib.parse.urljoin(url, reference))
        parts = urllib.parse.urlsplit(target)
        if parts.username is not None or parts.password is not None:
            return None
        if origin(target) == allowed_origin:
            return target
    except ValueError:
        pass
    return None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.meta, self.canonical, self.headings = [], [], [], []
        self.title = ''
        self.current = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'meta':
            self.meta.append({k: a[k] for k in ('name', 'property', 'content') if k in a})
        if tag == 'link' and 'canonical' in (a.get('rel') or '').lower().split():
            self.canonical.append(a.get('href'))
        if tag == 'title' or tag in ('h1', 'h2'):
            self.current = tag
            if tag != 'title':
                self.headings.append({'tag': tag, 'text': ''})

    def handle_data(self, data):
        if self.current == 'title':
            self.title += data
        elif self.current in ('h1', 'h2') and self.headings:
            self.headings[-1]['text'] += data

    def handle_endtag(self, tag):
        if tag == self.current:
            self.current = None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('url')
    ap.add_argument('--limit', type=int, default=50, choices=range(1, 51), metavar='1..50')
    args = ap.parse_args()
    try:
        start, _ = urllib.parse.urldefrag(args.url)
        parts = urllib.parse.urlsplit(start)
        allowed_origin = origin(start)
    except ValueError as exc:
        ap.error(f'invalid URL: {exc}')
    if (parts.scheme not in ('http', 'https') or not parts.hostname
            or parts.username is not None or parts.password is not None):
        ap.error('URL must be an http(s) origin without credentials')
    base = f'{parts.scheme}://{parts.netloc}'
    opener = urllib.request.build_opener(NoRedirect)

    def fetch(url):
        request = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': 'text/html, text/plain;q=0.9'})
        try:
            with opener.open(request, timeout=10) as response:
                body = response.read(MAX_BYTES + 1)
                return response.status, {k.lower(): v for k, v in response.headers.items()}, body
        except urllib.error.HTTPError as e:
            with e:
                return e.code, {k.lower(): v for k, v in e.headers.items()}, b''

    result = {'site': base, 'robots': None, 'pages': [], 'errors': [], 'limitations': ['Raw HTML only; no JavaScript rendering or indexing verification.']}
    try:
        status, headers, data = fetch(base + '/robots.txt')
        result['robots'] = {'status': status}
        if status == 404:
            data = b''
        elif status != 200 or len(data) > MAX_BYTES:
            raise ValueError('robots.txt unavailable or too large')
        robots = urllib.robotparser.RobotFileParser()
        robots.parse(data.decode('utf-8', 'replace').splitlines())
    except (OSError, ValueError) as e:
        result['errors'].append(f'robots.txt: {e}; collection stopped')
        print(json.dumps(result, indent=2))
        return
    pending, seen, queued = deque([start]), set(), {start}
    attempts = 0
    dropped = 0

    def enqueue(url):
        nonlocal dropped
        if url in seen or url in queued:
            return
        if len(pending) >= args.limit:
            dropped += 1
            return
        pending.append(url)
        queued.add(url)

    while pending and attempts < args.limit:
        url = pending.popleft()
        queued.discard(url)
        if url in seen:
            continue
        seen.add(url)
        if not robots.can_fetch(AGENT, url):
            result['errors'].append(f'robots disallows {url}')
            continue
        try:
            attempts += 1
            status, headers, data = fetch(url)
            row = {'url': url, 'status': status, 'location': headers.get('location'), 'content_type': headers.get('content-type'), 'x_robots_tag': headers.get('x-robots-tag')}
            if 300 <= status < 400 and row['location']:
                target = same_origin_target(url, row['location'], allowed_origin)
                if target is not None:
                    enqueue(target)
            elif status == 200 and 'text/html' in (row['content_type'] or '').lower():
                if len(data) > MAX_BYTES:
                    row['truncated'] = True
                    data = data[:MAX_BYTES]
                page = Page()
                page.feed(data.decode('utf-8', 'replace'))
                row.update(title=page.title.strip(), meta=page.meta, canonical=page.canonical, headings=page.headings)
                for link in page.links:
                    target = same_origin_target(url, link, allowed_origin)
                    if target is not None:
                        enqueue(target)
            result['pages'].append(row)
        except (OSError, ValueError) as e:
            result['errors'].append(f'{url}: {e}')
    result['page_attempts'] = attempts
    result['attempt_limit_reached'] = attempts >= args.limit and bool(pending or dropped)
    result['remaining_discovered'] = len(pending)
    result['discovery_dropped'] = dropped
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
