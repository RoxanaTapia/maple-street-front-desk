"""Automated tests for the demo page layout, language toggle, and reply cards.

DemoPolishChecks is the "The demo page layout and language toggle" area.
The docstring of each test is what the checklist prints.

Run one area with
python3 scripts/run_checks.py tests/apps/demo/test_demo_polish.py:DemoPolishChecks.
"""

import sys
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for _folder in (ROOT / "scripts", ROOT / "apps" / "demo", ROOT / "src"):
    _text = str(_folder)
    if _text not in sys.path:
        sys.path.insert(0, _text)

import demo_chat

PAGE = ROOT / "apps" / "demo" / "chat" / "index.html"
SCRIPT = ROOT / "apps" / "demo" / "chat" / "chat.js"
STYLE = ROOT / "apps" / "demo" / "chat" / "style.css"
STORY = ROOT / "apps" / "demo" / "chat" / "maple-tour-story.jpg"


class _Demo:
    def __init__(self):
        self.server = demo_chat.make_server("127.0.0.1", 0, "http://127.0.0.1:9")
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        host, port = self.server.server_address[:2]
        self.url = f"http://{host}:{port}"
        deadline = time.time() + 3
        last_error = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(self.url + "/", timeout=0.5) as response:
                    response.read()
                    if response.status == 200:
                        return
            except Exception as error:
                last_error = error
                time.sleep(0.02)
        raise AssertionError(f"demo did not start: {last_error}")

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def get(self, path):
        try:
            with urllib.request.urlopen(self.url + path, timeout=5) as response:
                return response.status, response.headers.get("Content-Type", ""), response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.headers.get("Content-Type", ""), error.read()


class DemoPolishChecks(unittest.TestCase):
    def setUp(self):
        self.page = PAGE.read_text(encoding="utf-8")
        self.script = SCRIPT.read_text(encoding="utf-8")
        self.style = STYLE.read_text(encoding="utf-8")

    def test_the_page_uses_a_two_column_layout_on_a_wide_screen(self):
        """A wide screen shows the story on the left and the chat on the right."""
        self.assertNotIn("100dvh", self.style)
        self.assertNotIn("body {", self.style)
        self.assertIn("@media (min-width: 800px)", self.style)
        wide = self.style.split("@media (min-width: 800px)", 1)[1]
        self.assertIn("grid-template-columns: minmax(0, 1fr) minmax(0, 1fr)", wide)
        self.assertIn("overflow-y: auto", wide)
        self.assertIn('src="/maple-tour-story.jpg"', self.page)
        self.assertIn("object-fit: cover", self.style)
        self.assertIn("coral-rule", self.page)
        self.assertIn("Customer questions answered, even after hours.", self.page)
        self.assertIn("Want this for your business?", self.page)
        self.assertIn('<span class="dk-product">Maple Street Front Desk</span>', self.page)
        self.assertIn('<h1 id="hero-heading"', self.page)

    def test_the_language_toggle_switches_the_page_copy(self):
        """The language toggle starts in English and can switch the page copy to German."""
        self.assertIn('data-set-lang="en"', self.page)
        self.assertIn('data-set-lang="de"', self.page)
        self.assertIn('aria-pressed="true"', self.page)
        self.assertIn("Kundenfragen beantwortet, auch nach Feierabend.", self.script)
        self.assertIn("KI-Empfang · Fiktives Demo-Unternehmen", self.script)
        self.assertIn("Portfolio-Demo · fiktives Unternehmen · Beispieldaten", self.script)
        self.assertIn("Anderes Beispiel testen", self.script)
        self.assertIn("Zurücksetzen", self.script)
        self.assertIn("Fragen Sie nach Öffnungszeiten, Preisen oder einem Notfall...", self.script)
        self.assertIn(
            "Während der Entwicklung arbeite ich mit Beispiel- oder anonymisierten Dateien",
            self.script,
        )
        self.assertIn("ohne Anbieterbindung.", self.script)
        self.assertIn("applyLang", self.script)
        self.assertIn('localStorage.setItem("rt_lang"', self.script)
        self.assertIn("min-width: 44px", self.style)
        self.assertIn(
            "This portfolio demo is built by Roxana Tapia for Maple Street Plumbing, "
            "a fictional business created for this walkthrough.",
            self.page,
        )
        self.assertNotIn("Roxana Tapia's shell", self.page)
        self.assertNotIn("Roxana Tapia's shell", self.script)
        self.assertNotIn(
            "Maple Street Plumbing is a fictional business made for this demo.",
            self.page,
        )
        self.assertIn(
            "Diese Portfolio-Demo wurde von Roxana Tapia für Maple Street Plumbing erstellt, "
            "ein fiktives Unternehmen für diesen Rundgang.",
            self.script,
        )
        self.assertIn("Notfall-Regel · ohne KI", self.script)
        self.assertIn("Antwort in ", self.script)
        self.assertIn("Antwort unter 0,1 s", self.script)
        self.assertIn('seconds.toFixed(1).replace(".", ",") + " s"', self.script)
        self.assertIn("refreshReplyMeta", self.script)
        self.assertIn("Der Live-Chat antwortet auf Englisch.", self.script)
        self.assertIn('id="en-replies-note"', self.page)
        self.assertIn(':root[data-theme="dark"] .dk-chips button', self.style)
        self.assertIn(':root[data-theme="dark"] .case-chips button', self.style)
        self.assertIn("border: 1px solid rgba(251, 245, 242, 0.22)", self.style)
        self.assertIn(
            ':root[data-theme="dark"] .case-chips button:hover:not(:disabled)',
            self.style,
        )
        self.assertIn("rgba(251, 245, 242, 0.08)", self.style)
        self.assertNotIn("#F48F84", self.style)

    def test_urgent_and_off_topic_replies_use_their_own_cards(self):
        """An urgent reply and an off-topic reply each get their own card."""
        self.assertIn("is-urgent", self.script)
        self.assertIn("is-offtopic", self.script)
        self.assertIn("--color-danger-bg", self.style)
        self.assertIn("--color-danger", self.style)
        self.assertIn("--color-warning-bg", self.style)
        self.assertIn("--color-warning", self.style)
        self.assertIn("status-pill", self.style)
        self.assertIn(".phone.is-live .case-chips button {\n  min-height: 44px;", self.style)
        self.assertIn("var max = 120;", self.script)
        self.assertIn(
            "Senior AI Engineer · KI-Lösungen für Dokumente · Ex-Zalando · M.Sc. TU Berlin",
            self.script,
        )
        self.assertIn("call-cta", self.style)
        self.assertIn("This sounds urgent.", self.script)
        off_topic = "I can help with Maple Street Plumbing. What do you need help with?"
        self.assertIn(off_topic, self.script)

    def test_the_composer_and_reduced_motion_status_are_in_place(self):
        """The message box grows, and reduced motion still shows a checking line."""
        self.assertIn(
            'placeholder="Ask about hours, prices, or an urgent leak..."',
            self.page,
        )
        self.assertIn("resize: none", self.style)
        self.assertNotIn("resize: vertical", self.style)
        self.assertIn("growBox", self.script)
        self.assertIn("Checking Maple Street's pages...", self.script)
        self.assertIn("prefers-reduced-motion: reduce", self.script)
        self.assertNotIn("display: none !important", self.style)

    def test_the_tour_story_image_is_served(self):
        """The tour story image is served from this demo."""
        demo = _Demo()
        try:
            status, content_type, body = demo.get("/maple-tour-story.jpg")
            self.assertEqual(status, 200)
            self.assertIn("image/jpeg", content_type)
            self.assertEqual(body, STORY.read_bytes())
            page_status, _kind, page = demo.get("/")
            self.assertEqual(page_status, 200)
            self.assertIn(b"/maple-tour-story.jpg", page)
        finally:
            demo.close()


if __name__ == "__main__":
    unittest.main()
