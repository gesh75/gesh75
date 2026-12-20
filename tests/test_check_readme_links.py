"""Unit tests for scripts/check_readme_links.py. Zero real network calls."""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_readme_links as links  # noqa: E402


def _resp(status: int, url: str):
    resp = mock.MagicMock()
    resp.status = status
    resp.url = url
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


def _http_error(url: str, code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(url, code, "error", hdrs={}, fp=io.BytesIO(b""))


class UrlsFromTests(unittest.TestCase):
    def test_standard_markdown_links(self):
        text = "See [Example](https://example.com/path) and [Docs](https://example.com/docs)."
        self.assertEqual(
            links.urls_from(text),
            ["https://example.com/path", "https://example.com/docs"],
        )

    def test_deduplication_preserves_order(self):
        text = (
            "https://example.com/a https://example.com/b "
            "https://example.com/a https://example.com/b https://example.com/c"
        )
        self.assertEqual(
            links.urls_from(text),
            ["https://example.com/a", "https://example.com/b", "https://example.com/c"],
        )

    def test_trailing_punctuation_stripped(self):
        text = (
            "https://example.com/a, https://example.com/b; "
            "https://example.com/c: https://example.com/d."
        )
        self.assertEqual(
            links.urls_from(text),
            [
                "https://example.com/a",
                "https://example.com/b",
                "https://example.com/c",
                "https://example.com/d",
            ],
        )

    def test_backticks_and_bold_markers_stripped(self):
        text = (
            "`https://example.com/code` **https://example.com/bold** "
            "__https://example.com/under__ *https://example.com/star* "
            "https://example.com/path_"
        )
        self.assertEqual(
            links.urls_from(text),
            [
                "https://example.com/code",
                "https://example.com/bold",
                "https://example.com/under",
                "https://example.com/star",
                # A single trailing underscore is part of the URL path,
                # not a Markdown marker, so it is preserved.
                "https://example.com/path_",
            ],
        )

    def test_balanced_parentheses_kept(self):
        text = "https://en.wikipedia.org/wiki/PC_Tools_(Central_Point_Software)"
        self.assertEqual(links.urls_from(text), [text])

    def test_markdown_link_with_balanced_parentheses(self):
        text = "[wiki](https://en.wikipedia.org/wiki/X_(y)) and https://example.com/a)."
        self.assertEqual(
            links.urls_from(text),
            ["https://en.wikipedia.org/wiki/X_(y)", "https://example.com/a"],
        )

    def test_balanced_parentheses_with_trailing_period(self):
        text = "[wiki](https://en.wikipedia.org/wiki/X_(y))."
        self.assertEqual(
            links.urls_from(text), ["https://en.wikipedia.org/wiki/X_(y)"]
        )


class HostTests(unittest.TestCase):
    def test_host_of_lowercases(self):
        self.assertEqual(links.host_of("https://WWW.Example.COM/Path"), "www.example.com")

    def test_host_of_missing_host(self):
        self.assertEqual(links.host_of("not-a-url"), "")

    def test_skip_hosts_value(self):
        self.assertEqual(links.SKIP_HOSTS, ("linkedin.com", "x.com", "twitter.com"))

    def test_skipped_hosts(self):
        for url in (
            "https://linkedin.com/in/georgi-gaydarov/",
            "https://www.linkedin.com/in/georgi-gaydarov/",
            "https://WWW.LINKEDIN.COM/in/georgi-gaydarov/",
            "https://x.com/gesh755",
            "https://www.x.com/gesh755",
            "https://twitter.com/gesh755",
            "https://sub.twitter.com/gesh755",
        ):
            with self.subTest(url=url):
                self.assertTrue(links.is_skipped_host(links.host_of(url)))

    def test_non_skipped_hosts(self):
        for url in (
            "https://example.com/",
            "https://notlinkedin.com/",
            "https://linkedin.com.evil.example/",
            "https://github.com/gesh75/gesh75",
        ):
            with self.subTest(url=url):
                self.assertFalse(links.is_skipped_host(links.host_of(url)))


class CheckTests(unittest.TestCase):
    URL = "https://example.com/"

    def _methods(self, mock_urlopen):
        return [call.args[0].get_method() for call in mock_urlopen.call_args_list]

    def test_head_200(self):
        with (
            mock.patch(
                "check_readme_links.urllib.request.urlopen",
                side_effect=[_resp(200, self.URL)],
            ) as mock_urlopen,
            mock.patch("check_readme_links.time.sleep") as mock_sleep,
        ):
            self.assertEqual(links.check(self.URL), (200, self.URL))
        self.assertEqual(self._methods(mock_urlopen), ["HEAD"])
        mock_sleep.assert_not_called()

    def test_get_fallback_codes(self):
        for code in (400, 403, 405, 501, 999):
            with self.subTest(code=code):
                with (
                    mock.patch(
                        "check_readme_links.urllib.request.urlopen",
                        side_effect=[_http_error(self.URL, code), _resp(200, self.URL)],
                    ) as mock_urlopen,
                    mock.patch("check_readme_links.time.sleep"),
                ):
                    self.assertEqual(links.check(self.URL), (200, self.URL))
                self.assertEqual(self._methods(mock_urlopen), ["HEAD", "GET"])

    def test_get_fallback_transport_error_returns_zero_without_raising(self):
        # Every attempt hits the same fallback transport failure; after
        # the retries are exhausted check() returns (0, ...) instead of
        # raising.
        with (
            mock.patch(
                "check_readme_links.urllib.request.urlopen",
                side_effect=[
                    _http_error(self.URL, 405),
                    urllib.error.URLError("boom"),
                    _http_error(self.URL, 405),
                    urllib.error.URLError("boom"),
                    _http_error(self.URL, 405),
                    urllib.error.URLError("boom"),
                ],
            ) as mock_urlopen,
            mock.patch("check_readme_links.time.sleep") as mock_sleep,
        ):
            status, detail = links.check(self.URL)
        self.assertEqual(status, 0)
        self.assertTrue(detail.startswith("URLError:"), detail)
        self.assertIn("boom", detail)
        self.assertEqual(mock_urlopen.call_count, 6)
        self.assertEqual([call.args[0] for call in mock_sleep.call_args_list], [1, 2])

    def test_get_fallback_transport_error_retries_and_succeeds(self):
        with (
            mock.patch(
                "check_readme_links.urllib.request.urlopen",
                side_effect=[
                    _http_error(self.URL, 405),
                    urllib.error.URLError("flaky"),
                    _resp(200, self.URL),
                ],
            ) as mock_urlopen,
            mock.patch("check_readme_links.time.sleep") as mock_sleep,
        ):
            self.assertEqual(links.check(self.URL), (200, self.URL))
        self.assertEqual(self._methods(mock_urlopen), ["HEAD", "GET", "HEAD"])
        mock_sleep.assert_called_once_with(1)

    def test_retry_succeeds_after_transient_503(self):
        with (
            mock.patch(
                "check_readme_links.urllib.request.urlopen",
                side_effect=[_http_error(self.URL, 503), _resp(200, self.URL)],
            ) as mock_urlopen,
            mock.patch("check_readme_links.time.sleep") as mock_sleep,
        ):
            self.assertEqual(links.check(self.URL), (200, self.URL))
        self.assertEqual(mock_urlopen.call_count, 2)
        mock_sleep.assert_called_once_with(1)

    def test_retry_exhausted_returns_transient_status(self):
        with (
            mock.patch(
                "check_readme_links.urllib.request.urlopen",
                side_effect=[_http_error(self.URL, 503)] * 3,
            ) as mock_urlopen,
            mock.patch("check_readme_links.time.sleep") as mock_sleep,
        ):
            self.assertEqual(links.check(self.URL), (503, self.URL))
        self.assertEqual(mock_urlopen.call_count, 3)
        self.assertEqual([call.args[0] for call in mock_sleep.call_args_list], [1, 2])

    def test_head_transport_error_retries(self):
        with (
            mock.patch(
                "check_readme_links.urllib.request.urlopen",
                side_effect=[urllib.error.URLError("flaky"), _resp(200, self.URL)],
            ),
            mock.patch("check_readme_links.time.sleep") as mock_sleep,
        ):
            self.assertEqual(links.check(self.URL), (200, self.URL))
        mock_sleep.assert_called_once_with(1)

    def test_permanent_404_fails_without_retry(self):
        with (
            mock.patch(
                "check_readme_links.urllib.request.urlopen",
                side_effect=[_http_error(self.URL, 404)],
            ) as mock_urlopen,
            mock.patch("check_readme_links.time.sleep") as mock_sleep,
        ):
            self.assertEqual(links.check(self.URL), (404, self.URL))
        self.assertEqual(mock_urlopen.call_count, 1)
        mock_sleep.assert_not_called()


class MainTests(unittest.TestCase):
    def _run_main(self, readme_text, check_results):
        tmp = tempfile.NamedTemporaryFile(
            "w", suffix=".md", delete=False, encoding="utf-8"
        )
        try:
            tmp.write(readme_text)
            tmp.close()
            out = io.StringIO()
            with (
                mock.patch.object(links, "README", Path(tmp.name)),
                mock.patch.object(links, "check", side_effect=lambda url: check_results[url]),
                contextlib.redirect_stdout(out),
            ):
                code = links.main()
            return code, out.getvalue()
        finally:
            Path(tmp.name).unlink(missing_ok=True)

    def test_redirect_is_warn_not_failure(self):
        code, out = self._run_main(
            "[old](https://example.com/old)",
            {"https://example.com/old": (200, "https://example.com/new")},
        )
        self.assertEqual(code, 0)
        self.assertIn("WARN", out)
        self.assertIn("redirect", out)
        self.assertIn("https://example.com/new", out)

    def test_http_is_warn_not_failure(self):
        code, out = self._run_main(
            "http://example.com/",
            {"http://example.com/": (200, "http://example.com/")},
        )
        self.assertEqual(code, 0)
        self.assertIn("WARN", out)
        self.assertIn("http://", out)

    def test_failure_status_exits_1(self):
        code, out = self._run_main(
            "https://example.com/missing",
            {"https://example.com/missing": (404, "https://example.com/missing")},
        )
        self.assertEqual(code, 1)
        self.assertIn("FAIL 404", out)


if __name__ == "__main__":
    unittest.main()
