"""Run the app against a local stand-in for the internet: the RSS feeds, the
newsletter page and the Claude API. Nothing here leaves the machine, and no
API credit is spent.
"""
import json
import os
import pathlib
import sys
import tempfile
import threading
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

CLAUDE_KEY = "test-key"
ADMIN_TOKEN = "test-admin-token"

# The tests write to the database, so DATABASE_URL is never used: it may be the live one.
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", f"sqlite:///{tempfile.mkdtemp()}/news.db"
)
os.environ["ANTHROPIC_API_KEY"] = CLAUDE_KEY
os.environ["ADMIN_TOKEN"] = ADMIN_TOKEN
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

ARTICLE = {
    "summary": "A summary written by the stand-in.",
    "key_points": ["First point", "Second point", "Third point"],
    "tags": ["testing"],
    "sentiment": "neutral",
    "relevance_score": 0.9,
}
NEWSLETTER = "## Key Themes\n- **Testing** without the internet\n\n## Actionable Takeaways\n- Update often"
NEWSLETTER_HTML = (
    '<h2 class="issue">Issue body</h2><p onclick="steal()">Hello '
    '<a href="javascript:steal()">bad</a> <a href="https://example.com/good">good</a></p>'
    "<script>steal()</script>"
)


class Internet(BaseHTTPRequestHandler):
    claude_requests = []
    claude_declines = False

    def log_message(self, *args):
        pass

    def reply(self, body, content_type):
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        published = format_datetime(datetime.now(timezone.utc) - timedelta(hours=1))
        host = f"http://{self.headers['Host']}"
        name = self.path.strip("/").removesuffix(".xml")
        if name == "newsletter":
            title, body = "Newsletter &amp; friends", NEWSLETTER_HTML
        else:
            title, body = f"Test story from {name} &amp; co", "<p>What happened.</p>"
        self.reply(
            '<?xml version="1.0"?><rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">'
            f"<channel><title>{name}</title><link>{host}</link><item><title>{title}</title>"
            f"<link>{host}/read/{name}</link><pubDate>{published}</pubDate>"
            f"<content:encoded><![CDATA[{body}]]></content:encoded></item></channel></rss>",
            "application/rss+xml",
        )

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.claude_requests.append((self.path, self.headers, request))
        newsletter = "newsletter" in request["messages"][0]["content"]
        # Current models think first, so the text is not the first block.
        content = [
            {"type": "thinking", "thinking": "", "signature": "test"},
            {"type": "text", "text": NEWSLETTER if newsletter else json.dumps(ARTICLE)},
        ]
        self.reply(
            json.dumps({
                "id": "msg_test",
                "type": "message",
                "role": "assistant",
                "model": request["model"],
                "content": [] if self.claude_declines else content,
                "stop_reason": "refusal" if self.claude_declines else "end_turn",
                "stop_details": {"type": "refusal", "category": "cyber", "explanation": None}
                if self.claude_declines else None,
                "stop_sequence": None,
                "usage": {"input_tokens": 10, "output_tokens": 5},
            }),
            "application/json",
        )


@pytest.fixture(scope="session")
def client():
    """The running app, with every address it calls pointing at the stand-in."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), Internet)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    os.environ["ANTHROPIC_BASE_URL"] = base

    from fastapi.testclient import TestClient

    from app import config, main, newsletter_fetcher

    for category, sources in config.RSS_SOURCES.items():
        sources[:] = [{"name": f"{category} source", "url": base, "feed_url": f"{base}/{category}.xml"}]
    newsletter_fetcher.NewsletterFetcher.FEED_URL = f"{base}/newsletter.xml"

    with TestClient(main.app) as c:
        yield c
    server.shutdown()
