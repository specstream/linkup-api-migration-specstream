import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "tests"))

import fake_linkup  # noqa: E402
import linkup_search  # noqa: E402

try:
    from linkup import LinkupClient
except ImportError:  # linkup-sdk is optional for the standard library client
    LinkupClient = None


class LinkupMigrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.base = fake_linkup.start()
        linkup_search.BASE = cls.base

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        fake_linkup.Handler.seen.clear()

    def test_same_path_body_and_header(self):
        linkup_search.search("series b", depth="fast", key="test-key", includeDomains=["news.example"], fromDate="2026-11-01")
        call = fake_linkup.Handler.seen[-1]
        self.assertEqual(call["path"], "/search")
        self.assertEqual(call["body"], {"q": "series b", "depth": "fast", "outputType": "searchResults",
                                        "includeDomains": ["news.example"], "fromDate": "2026-11-01"})
        self.assertEqual(call["auth"], "Bearer test-key")

    def test_results_read_empty_fields(self):
        found = linkup_search.results(linkup_search.search("series b", key="k"))
        self.assertEqual(found[1], {"name": "", "url": "https://fund.example/portfolio", "content": ""})
        self.assertEqual(linkup_search.results({}), [])
        self.assertEqual(linkup_search.results({"results": [{"url": "https://a.example", "name": None}]}),
                         [{"name": "", "url": "https://a.example", "content": ""}])

    def test_errors_keep_linkup_shape(self):
        with self.assertRaises(linkup_search.LinkupError) as caught:
            linkup_search.search("q", key="")
        self.assertEqual((caught.exception.status, caught.exception.code), (401, "MISSING_API_KEY"))
        with self.assertRaises(linkup_search.LinkupError) as caught:
            linkup_search.search("", key="k")
        self.assertEqual(caught.exception.code, "UNSUPPORTED_QUERY")

    def test_command_line_prints_answer(self):
        os.environ["SPECSTREAM_API_KEY"] = "k"
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(linkup_search.main(["series", "b"]), 0)
        self.assertIn("Answer: Twelve startups", out.getvalue())

    @unittest.skipIf(LinkupClient is None, "pip install linkup-sdk to test the official client")
    def test_official_sdk_with_base_url(self):
        client = LinkupClient(api_key="test-key", base_url=self.base)
        found = client.search(query="series b", depth="standard", output_type="searchResults")
        self.assertEqual(found.results[0].name, "Series B rounds in Europe, November 2026")
        answer = client.search(query="series b", depth="standard", output_type="sourcedAnswer")
        self.assertEqual(answer.answer, "Twelve startups")
        self.assertEqual(fake_linkup.Handler.seen[0]["auth"], "Bearer test-key")
        self.assertEqual(fake_linkup.Handler.seen[0]["path"], "/search")


if __name__ == "__main__":
    unittest.main()
