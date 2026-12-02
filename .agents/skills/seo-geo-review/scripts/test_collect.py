import contextlib
import importlib.util
import io
import json
import sys
import unittest
import urllib.error
from unittest.mock import patch
from pathlib import Path

spec = importlib.util.spec_from_file_location('collect', Path(__file__).parent / 'collect.py')
collect = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collect)

class Response:
    def __init__(self, status, headers, body):
        self.status, self.headers, self.body = status, headers, body
    def read(self, size): return self.body[:size]
    def __enter__(self): return self
    def __exit__(self, *args): pass

class CollectorTests(unittest.TestCase):
    def run_collector(self, handler, limit=50):
        calls = []
        class Opener:
            def open(self, request, timeout):
                calls.append(request.full_url)
                return handler(request.full_url)
        output = io.StringIO()
        with patch.object(collect.urllib.request, 'build_opener', return_value=Opener()), patch.object(sys, 'argv', ['collect', 'https://example.test/', '--limit', str(limit)]), contextlib.redirect_stdout(output):
            collect.main()
        return json.loads(output.getvalue()), calls

    def test_failures_consume_attempt_budget_and_discovery_is_bounded(self):
        def handler(url):
            if url.endswith('/robots.txt'): return Response(200, {}, b'User-agent: *\nAllow: /')
            if url.endswith('/'):
                links = ''.join(f'<a href="/fail-{i}">x</a>' for i in range(100)).encode()
                return Response(200, {'content-type': 'text/html'}, links)
            raise OSError('network failure')
        result, calls = self.run_collector(handler, 2)
        self.assertEqual(len(calls), 3)  # One robots request plus two page attempts.
        self.assertEqual(result['page_attempts'], 2)
        self.assertTrue(result['attempt_limit_reached'])
        self.assertGreater(result['discovery_dropped'], 0)
        self.assertTrue(any('network failure' in x for x in result['errors']))

    def test_lowercase_headers_and_http_error_redirect(self):
        def handler(url):
            if url.endswith('/robots.txt'): return Response(200, {}, b'User-agent: *\nAllow: /')
            if url.endswith('/'):
                return Response(200, {'content-type': 'text/html', 'x-robots-tag': 'noindex'}, b'<title>Home</title><a href="/redirect">Next</a>')
            if url.endswith('/redirect'):
                raise urllib.error.HTTPError(url, 302, 'redirect', {'location': '/target'}, None)
            return Response(200, {'content-type': 'text/html'}, b'<title>Target</title>')
        result, _ = self.run_collector(handler)
        self.assertEqual(result['pages'][0]['title'], 'Home')
        self.assertEqual(result['pages'][0]['x_robots_tag'], 'noindex')
        self.assertEqual(result['pages'][1]['location'], '/target')
        self.assertEqual(result['pages'][2]['title'], 'Target')

    def test_bad_links_do_not_interrupt_valid_discovery(self):
        def handler(url):
            if url.endswith('/robots.txt'):
                return Response(200, {}, b'User-agent: *\nAllow: /')
            if url.endswith('/'):
                return Response(200, {'content-type': 'text/html'}, b"""
                    <title>Home</title><link rel>
                    <link rel="canonical" href="https://example.test/">
                    <a href="https://[malformed">Malformed host</a>
                    <a href="https://example.test:invalid/no">Malformed port</a>
                    <a href="https://name@example.test/no">Embedded credentials</a>
                    <a href="https://other.example/no">Other origin</a>
                    <a href="/valid#part">Valid</a>
                    <a href="/redirect">Redirect</a>
                """)
            if url.endswith('/redirect'):
                return Response(302, {'location': 'https://other.example/no'}, b'')
            return Response(200, {'content-type': 'text/html'}, b'<title>Valid</title>')

        result, calls = self.run_collector(handler)
        self.assertEqual(calls, [
            'https://example.test/robots.txt', 'https://example.test/',
            'https://example.test/valid', 'https://example.test/redirect',
        ])
        self.assertEqual(result['pages'][0]['canonical'], ['https://example.test/'])
        self.assertEqual(result['pages'][1]['title'], 'Valid')


if __name__ == '__main__':
    unittest.main()
