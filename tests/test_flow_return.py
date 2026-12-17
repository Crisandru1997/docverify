import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from flow_return import return_url


class FlowReturnTests(unittest.TestCase):
    def test_ordinary_return_unchanged(self):
        self.assertEqual(return_url("https://shop.example", "abc123"),
                         "https://shop.example?token=abc123")

    def test_opaque_values_round_trip(self):
        for token in ("", "abc+123/==", "uno dos", "F#1&2", "a%20b", "áé"):
            with self.subTest(token=token):
                url = urlsplit(return_url("https://shop.example/plans", token))
                self.assertEqual((url.scheme, url.netloc, url.path, url.fragment),
                                 ("https", "shop.example", "/plans", ""))
                self.assertEqual(parse_qsl(url.query, keep_blank_values=True), [("token", token)])

    def test_keep_configured_query_and_fragment(self):
        url = return_url("http://localhost:3000/plans?lang=es&token=old#summary", "new")
        self.assertEqual(url, "http://localhost:3000/plans?lang=es&token=new#summary")

    def test_require_configured_origin(self):
        for base in ("", "/plans", "file:///tmp"):
            with self.assertRaises(ValueError):
                return_url(base, "abc")
