"""Automated tests for the sample site and the page list.

PageListChecks is the "Your pages are read" area: the page list, Pricing
live, a page that can't be fetched, the fictional banner, and the words
on the pages.
QuestionCoverageChecks is the "Every test question has an answer plan"
area: every test question is answered from a page or handled by a set
reply, and an answered question names one of your pages.

The docstring of each test is what the CI checklist prints.

Run the automated tests with python3 scripts/run_checks.py.
Run one area, as the CI jobs do, with
python3 scripts/run_checks.py tests/src/test_pages.py:PageListChecks
or python3 scripts/run_checks.py tests/src/test_pages.py:QuestionCoverageChecks.
"""

import contextlib
import io
import re
import sys
import threading
import time
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _folder in (ROOT / "scripts", ROOT / "apps" / "demo", ROOT / "src"):
    _text = str(_folder)
    if _text not in sys.path:
        sys.path.insert(0, _text)

import sample_site

import agreed
import read_pages

BANNER = "Maple Street Plumbing is a fictional business."
AGREED_NAMES = [
    "Home",
    "Services",
    "Pricing",
    "Service Area",
    "Hours & FAQ",
    "Contact",
]
PHONE = re.compile(r"(?:\(\d{3}\)\s*|\b\d{3}[-.])\d{3}[-.]\d{4}|\b\d{3}\s\d{4}\s\d{4}")
EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
PRICE = re.compile(r"\$\d+(?:\.\d{2})?")


def visible_text(html):
    parser = read_pages.TitleTextParser()
    parser.feed(html)
    parser.close()
    return parser.text, parser.title


def fetch_page(url):
    with urllib.request.urlopen(url, timeout=5) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        html = response.read().decode(charset)
        status = response.status
    text, title = visible_text(html)
    return status, html, text, title


class RunningSite:
    def __init__(self):
        self.httpd = sample_site.make_server("127.0.0.1", 0)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        self._wait()

    def _wait(self):
        deadline = time.time() + 3
        last_error = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(self.base + "/", timeout=0.5) as response:
                    response.read()
                    if response.status == 200:
                        return
            except Exception as error:
                last_error = error
                time.sleep(0.02)
        raise AssertionError(f"sample site did not start: {last_error}")

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=2)


class PageListChecks(unittest.TestCase):
    def setUp(self):
        sample_site.pricing_live = True
        self.site = RunningSite()

    def tearDown(self):
        self.site.close()
        sample_site.pricing_live = True

    def test_unreadable_page_stays_on_the_list(self):
        """A page that can't be fetched stays on the list as unreadable,
        with the reason, and with no title. The other pages are still read.
        """
        sample_site.pricing_live = False
        pages = read_pages.read_pages(self.site.base)
        read = [page for page in pages if page["status"] == "read"]
        unread = [page for page in pages if page["status"] != "read"]
        self.assertEqual(
            [page["name"] for page in read],
            [
                "Home",
                "Services",
                "Service Area",
                "Hours & FAQ",
                "Contact",
            ],
        )
        self.assertEqual(len(unread), 1)
        pricing = unread[0]
        self.assertEqual(pricing["name"], "Pricing")
        self.assertEqual(pricing["status"], "unreadable")
        self.assertIn("503", pricing["reason"])
        self.assertEqual(pricing["title"], "")
        text = read_pages.format_page_list(pages)
        self.assertIn("Pricing", text)
        self.assertIn("unreadable", text)
        self.assertIn(pricing["address"], text)
        self.assertIn("Status: read", text)

    def test_scripts_and_styling_are_left_out(self):
        """Scripts and styling are left out of the title and the visible text."""
        html = (
            "<html><head><title>Home | Maple Street Plumbing</title>"
            "<style>.secret { color: red; }</style>"
            "<script>var hidden = 'not for customers';</script></head>"
            "<body><p>Visible line</p>"
            "<script>alert('also hidden')</script></body></html>"
        )
        parser = read_pages.TitleTextParser()
        parser.feed(html)
        parser.close()
        self.assertEqual(parser.title, "Home | Maple Street Plumbing")
        self.assertIn("Visible line", parser.text)
        for hidden in ("secret", "not for customers", "also hidden", "alert"):
            self.assertNotIn(hidden, parser.text)
            self.assertNotIn(hidden, parser.title)

    def test_every_page_shows_the_fictional_banner(self):
        """Every page shows the banner that this business is fictional."""
        css = (ROOT / "apps" / "demo" / "site" / "style.css").read_text(encoding="utf-8")
        self.assertIn(".banner", css)
        banner_rule = css.split(".banner", 1)[1].split("}", 1)[0]
        self.assertNotIn("display: none", banner_rule)
        self.assertNotIn("visibility: hidden", banner_rule)
        for listed in read_pages.agreed_pages():
            url = read_pages.page_address(self.site.base, listed["path"])
            _status, html, text, _title = fetch_page(url)
            self.assertIn(BANNER, text, listed["name"])
            self.assertIn('class="banner"', html, listed["name"])

    def test_every_agreed_page_appears_on_the_page_list(self):
        """Every agreed page appears on the page list with its title, address, and status."""
        source = (ROOT / "apps" / "demo" / "sample_site.py").read_text(encoding="utf-8")
        self.assertRegex(source, r"(?m)^pricing_live = True\b")
        agreed = read_pages.agreed_pages()
        self.assertEqual([page["name"] for page in agreed], AGREED_NAMES)
        for item in agreed:
            self.assertTrue(item["path"].startswith("/"), item["name"])
            self.assertTrue(_sample_file(item["path"]).is_file(), item["name"])
        sample = (
            "## Your pages\n\n"
            "The assistant answers only from these six pages of your website: "
            "Home and Contact.\n"
        )
        named = read_pages.agreed_pages(sample)
        self.assertEqual([page["name"] for page in named], ["Home", "Contact"])
        self.assertEqual([page["path"] for page in named], ["/", "/contact.html"])
        with self.assertRaises(ValueError):
            read_pages.agreed_pages("## Something else\n\nNo pages here.\n")
        pages = read_pages.read_pages(self.site.base)
        self.assertEqual([page["name"] for page in pages], [page["name"] for page in agreed])
        for item, page in zip(agreed, pages):
            self.assertEqual(page["address"], read_pages.page_address(self.site.base, item["path"]))
            self.assertEqual(page["status"], "read", page["name"])
            self.assertEqual(page["reason"], "")
            status, _html, _text, title = fetch_page(page["address"])
            self.assertEqual(status, 200)
            self.assertEqual(page["title"], title)
            self.assertTrue(page["title"])
            self.assertIn(page["name"], page["title"])
            self.assertIn("Title:", read_pages.format_page_list([page]))
            self.assertIn("Address:", read_pages.format_page_list([page]))
            self.assertIn("Status:", read_pages.format_page_list([page]))

    def test_pages_contain_the_shared_answers(self):
        """This only checks that the answer text is on the pages, not that the assistant answers."""
        text_by_name = {}
        for listed in read_pages.agreed_pages():
            url = read_pages.page_address(self.site.base, listed["path"])
            _status, _html, text, _title = fetch_page(url)
            text_by_name[listed["name"]] = text
        self.assertIn("tankless water heaters", text_by_name["Services"].lower())
        self.assertIn("same-day service", text_by_name["Services"].lower())
        self.assertIn("call-out fee", text_by_name["Services"].lower())
        self.assertIn("saturday", text_by_name["Hours & FAQ"].lower())
        self.assertIn("financing", text_by_name["Hours & FAQ"].lower())
        hours = text_by_name["Hours & FAQ"].lower()
        self.assertIn("don't install or service septic systems", hours)
        self.assertIn("fully licensed and insured in new jersey", hours)
        self.assertIn("emergencies after hours too", text_by_name["Hours & FAQ"].lower())
        self.assertIn("030 0000 0000", text_by_name["Hours & FAQ"])
        self.assertIn("cherry hill", text_by_name["Service Area"].lower())
        self.assertIn("drain cleaning", text_by_name["Pricing"].lower())
        for name, text in text_by_name.items():
            amounts = PRICE.findall(text)
            if name == "Pricing":
                self.assertEqual(len(amounts), 1)
            elif name == "Services":
                self.assertEqual(amounts, ["$99"])
            else:
                self.assertEqual(amounts, [], name)

    def test_sample_site_uses_only_the_agreed_contact(self):
        """The sample pages use only the agreed phone number and name the owner."""
        agreements = (ROOT / "docs" / "agreements.md").read_text(encoding="utf-8")
        contact_line = "The owner is the person to reach with questions."
        self.assertIn("030 0000 0000", agreements)
        self.assertIn(contact_line, agreements)
        blobs = []
        for path in sorted((ROOT / "apps" / "demo" / "site").iterdir()):
            if path.suffix in {".html", ".css"}:
                blobs.append(path.read_text(encoding="utf-8"))
        combined = "\n".join(blobs)
        self.assertEqual(PHONE.findall(combined), ["030 0000 0000", "030 0000 0000"])
        self.assertEqual(EMAIL.findall(combined), [])
        self.assertIn(contact_line, combined)
        contact = read_pages.page_address(self.site.base, "/contact.html")
        _status, _html, text, _title = fetch_page(contact)
        self.assertIn("030 0000 0000", text)
        self.assertIn(contact_line, text)

    def test_command_prints_a_page_list(self):
        """Reading the pages prints a page list,
        and uses the local sample site when no address is given.
        """
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = read_pages.main([self.site.base])
        self.assertEqual(code, 0)
        text = stdout.getvalue()
        self.assertTrue(text.startswith("Page list\n"))
        for listed in read_pages.agreed_pages():
            self.assertIn(listed["name"], text)
            self.assertIn(read_pages.page_address(self.site.base, listed["path"]), text)
        self.assertEqual(text.count("Status: read"), len(read_pages.agreed_pages()))
        self.assertNotIn("unreadable", text)
        self.assertEqual(
            read_pages.DEFAULT_SITE,
            f"http://{sample_site.DEFAULT_HOST}:{sample_site.DEFAULT_PORT}",
        )
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = read_pages.main([])
        self.assertEqual(code, 0)
        text = stdout.getvalue()
        self.assertTrue(text.startswith("Page list\n"))
        for listed in read_pages.agreed_pages():
            self.assertIn(read_pages.page_address(read_pages.DEFAULT_SITE, listed["path"]), text)
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            self.assertEqual(read_pages.main(["--help"]), 2)
        self.assertIn("Usage:", stderr.getvalue())
        self.assertIn(read_pages.DEFAULT_SITE, stderr.getvalue())

    def test_a_busy_port_prints_a_friendly_message(self):
        """When the port is already in use, you get a short message and the script stops."""
        held = sample_site.make_server("127.0.0.1", 0)
        try:
            port = held.server_address[1]
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                code = sample_site.main(["--port", str(port)])
        finally:
            held.server_close()
        self.assertEqual(code, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(
            stderr.getvalue().strip(),
            f"The sample site is already running on port {port}. "
            "Stop it with Ctrl+C, or start on another port with --port.",
        )
        self.assertNotIn("Traceback", stderr.getvalue())


FIRST_QUESTIONS = [
    "Do you service tankless water heaters?",
    "Are you open Saturdays?",
    "How much is a drain cleaning?",
    "Do you cover Cherry Hill?",
    "Can I get same-day service?",
    "Do you offer financing?",
]
AGREEMENTS = ROOT / "docs" / "agreements.md"
question_rows = agreed.question_rows
page_named = agreed.page_named
blockquote = agreed.blockquote


def _agreements_text():
    return AGREEMENTS.read_text(encoding="utf-8")


class QuestionCoverageChecks(unittest.TestCase):
    def test_every_question_has_an_answer_plan(self):
        """Every test question has an answer plan, an answered question names
        one of your pages, and the drain-cleaning question is answered from Pricing.
        """
        rows = question_rows()
        agreed = {page["name"]: page["path"] for page in read_pages.agreed_pages()}
        self.assertEqual(len(rows), 28)
        self.assertEqual([row["number"] for row in rows], list(range(1, 29)))
        self.assertEqual([row["question"] for row in rows[:6]], FIRST_QUESTIONS)
        groups = []
        for row in rows:
            if not groups or groups[-1] != row["group"]:
                groups.append(row["group"])
        self.assertEqual(
            groups,
            [
                "Answered by your pages",
                "Handled by a set reply",
                "Answered by your pages",
                "Handled by a set reply",
                "Answered by your pages",
                "Handled by a set reply",
            ],
        )
        by_group = {}
        for row in rows:
            by_group.setdefault(row["group"], []).append(row)
        self.assertEqual(
            [row["number"] for row in by_group["Answered by your pages"]],
            [1, 2, 3, 4, 5, 6, 7, 8, 9, 13, 14, 15, 16, 17, 18, 19, 20, 23],
        )
        self.assertEqual(
            [row["number"] for row in by_group["Handled by a set reply"]],
            [10, 11, 12, 21, 22, 24, 25, 26, 27, 28],
        )
        self.assertNotIn("Yours to decide", _agreements_text())

        for row in by_group["Answered by your pages"]:
            name = page_named(row["detail"])
            self.assertIn(name, agreed, row["question"])
            self.assertTrue(_sample_file(agreed[name]).is_file(), row["question"])
        for row in rows:
            if row["group"] != "Answered by your pages":
                self.assertIsNone(page_named(row["detail"]), row["question"])

        handled = by_group["Handled by a set reply"]
        urgent_rows = [row for row in handled if "urgent reply" in row["detail"].lower()]
        callback_rows = [row for row in handled if "callback" in row["detail"].lower()]
        self.assertEqual(len(urgent_rows), 2)
        self.assertEqual(len(callback_rows), 4)
        discount_rows = [
            row
            for row in handled
            if "discount" in row["question"].lower() or "discount" in row["detail"].lower()
        ]
        unlisted_rows = [
            row
            for row in handled
            if "don't list" in row["detail"].lower() and "callback" not in row["detail"].lower()
        ]
        self.assertEqual([row["number"] for row in discount_rows], [21])
        self.assertEqual([row["number"] for row in unlisted_rows], [22, 24, 28])
        handled_questions = {row["question"] for row in handled}
        covered = {
            row["question"] for row in urgent_rows + callback_rows + discount_rows + unlisted_rows
        }
        self.assertEqual(covered, handled_questions)

        urgent_quote = blockquote("Urgent messages")
        callback_quote = blockquote("When the pages don't say")
        outage_quote = blockquote("When the assistant can't look it up")
        self.assertTrue(urgent_quote)
        self.assertTrue(callback_quote)
        self.assertTrue(outage_quote)
        self.assertNotEqual(urgent_quote, callback_quote)
        self.assertNotEqual(outage_quote, callback_quote)
        self.assertNotEqual(outage_quote, urgent_quote)
        behaviour = (ROOT / "docs" / "behaviour.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        how = (ROOT / "docs" / "how-it-works.md").read_text(encoding="utf-8")
        for quote in (urgent_quote, callback_quote, outage_quote):
            self.assertNotIn(quote, behaviour)
            self.assertNotIn(quote, readme)
            self.assertNotIn(quote, how)

        drain = next(row for row in rows if row["question"] == "How much is a drain cleaning?")
        self.assertEqual(page_named(drain["detail"]), "Pricing")
        amount = PRICE.search(drain["detail"])
        self.assertIsNotNone(amount)
        pricing_html = ROOT / "apps" / "demo" / "site" / "pricing.html"
        pricing_page = pricing_html.read_text(encoding="utf-8")
        self.assertIn("drain cleaning", pricing_page.lower())
        self.assertIn(amount.group(0), pricing_page)
        clean = next(row for row in rows if row["question"] == "Do you clean drains?")
        self.assertEqual(clean["number"], 16)
        self.assertEqual(clean["group"], "Answered by your pages")
        self.assertEqual(page_named(clean["detail"]), "Pricing")
        clean_amount = PRICE.search(clean["detail"])
        self.assertIsNotNone(clean_amount)
        self.assertEqual(clean_amount.group(0), amount.group(0))
        self.assertIn(clean_amount.group(0), pricing_page)

        saturday = next(row for row in rows if row["question"] == "Are you open Saturdays?")
        hours = (ROOT / "apps" / "demo" / "site" / "hours.html").read_text(encoding="utf-8")
        stamps = re.findall(r"\d{1,2}:\d{2} am to \d{1,2}:\d{2} pm", saturday["detail"])
        self.assertTrue(stamps, saturday["detail"])
        for stamp in stamps:
            self.assertIn(stamp, hours)
        self.assertIn("sunday: closed", hours.lower())

        contact_html = ROOT / "apps" / "demo" / "site" / "contact.html"
        contact = contact_html.read_text(encoding="utf-8").lower()
        self.assertIn("book or cancel", contact)

        call_out = next(row for row in rows if row["question"] == "How much is a call-out?")
        self.assertEqual(page_named(call_out["detail"]), "Services")
        fee = PRICE.search(call_out["detail"])
        self.assertIsNotNone(fee)
        services = (ROOT / "apps" / "demo" / "site" / "services.html").read_text(encoding="utf-8")
        self.assertIn(fee.group(0), services)
        self.assertIn("The call-out fee is $99.", services)

        area_html = ROOT / "apps" / "demo" / "site" / "service-area.html"
        area = area_html.read_text(encoding="utf-8").lower()
        self.assertNotIn("moorestown", area)
        self.assertNotIn("water heater", pricing_page.lower())
        self.assertNotIn("How long is your warranty?", [row["question"] for row in rows])
        faq_answers = {
            13: "No, we don't install or service septic systems.",
            14: "Yes, we're fully licensed and insured in New Jersey.",
            15: (
                "Yes, we handle emergencies after hours too. "
                "Just call our main line at 030 0000 0000."
            ),
        }
        self.assertNotIn("Waiting for the Hours & FAQ page", _agreements_text())
        for number, sentence in faq_answers.items():
            row = next(item for item in rows if item["number"] == number)
            self.assertEqual(row["group"], "Answered by your pages", number)
            self.assertEqual(page_named(row["detail"]), "Hours & FAQ", number)
            self.assertIn(sentence, hours, number)
        questions = {item["number"]: item["question"].lower() for item in rows}
        self.assertIn("septic", questions[13])
        self.assertIn("licensed", questions[14])
        self.assertIn("after-hours", questions[15])


def _sample_file(path):
    relative = "index.html" if path == "/" else path.lstrip("/")
    return ROOT / "apps" / "demo" / "site" / relative


if __name__ == "__main__":
    unittest.main()
