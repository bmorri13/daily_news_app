"""The daily job from the feeds to the public API, with the real libraries."""
from conftest import ADMIN_TOKEN, ARTICLE, CLAUDE_KEY, Internet

CATEGORIES = {"cyber", "ai", "cloud", "crypto"}
ADMIN = {"X-Admin-Token": ADMIN_TOKEN}


def test_healthy_and_scheduled(client):
    from app.main import scheduler

    assert client.get("/health").json()["status"] == "healthy"
    assert {job.id for job in scheduler.get_jobs()} == {"daily_fetch", "daily_newsletter"}


def test_triggers_need_the_token(client):
    for path in ("/api/fetch/trigger", "/api/newsletter/trigger"):
        assert client.post(path).status_code == 401
        assert client.post(path, headers={"X-Admin-Token": "wrong"}).status_code == 401


def test_daily_fetch(client):
    # The test client returns once the background job is done.
    log_id = client.post("/api/fetch/trigger", headers=ADMIN).json()["log_id"]
    log = client.get(f"/api/fetch/logs/{log_id}").json()
    assert (log["status"], log["articles_fetched"], log["articles_processed"]) == ("completed", 4, 4)

    path, headers, request = Internet.claude_requests[0]
    assert path.split("?")[0] == "/v1/messages"
    assert headers["Authorization"] == f"Bearer {CLAUDE_KEY}"
    assert request["model"] == "claude-sonnet-5-6"
    # Without the beta header the API rejects `fallbacks`.
    assert (request["fallbacks"], headers["anthropic-beta"]) == ("default", "server-side-fallback-2026-07-01")

    digest = client.get("/api/digest").json()
    assert digest["total_articles"] == 4
    assert set(digest["categories"]) == CATEGORIES
    story = digest["categories"]["cyber"][0]
    assert story["title"] == "Test story from cyber & co"
    assert story["source_name"] == "cyber source"
    assert story["summary"] == ARTICLE["summary"]
    assert story["key_points"] == ARTICLE["key_points"]
    assert story["relevance_score"] == 0.9

    assert client.get("/api/digest/dates").json()["dates"] == [digest["date"]]
    assert client.get("/api/categories/ai").json()["total"] == 1
    assert len(client.get("/api/articles").json()) == 4
    assert client.get(f"/api/articles/{story['id']}").json()["ai_tags"] == ["testing"]
    assert client.get("/api/stats").json()["last_fetch"]["status"] == "completed"


def test_the_same_articles_are_stored_once(client):
    log_id = client.post("/api/fetch/trigger", headers=ADMIN).json()["log_id"]
    assert client.get(f"/api/fetch/logs/{log_id}").json()["articles_fetched"] == 0


def test_newsletter_is_summarized_and_cleaned(client):
    assert client.post("/api/newsletter/trigger", headers=ADMIN).status_code == 200
    issue = client.get("/api/newsletter/latest").json()
    assert issue["title"] == "Newsletter & friends"
    assert issue["processed"] and issue["executive_summary"].startswith("## Key Themes")
    assert '<h2 class="issue">Issue body</h2>' in issue["content"]
    assert "https://example.com/good" in issue["content"]
    assert "steal" not in issue["content"]


def test_a_story_claude_declines_keeps_its_title(client, monkeypatch):
    from app.ai_processor import AIProcessor
    from app.models import Article

    monkeypatch.setattr(Internet, "claude_declines", True)
    processor = AIProcessor(db=None)
    story = processor.process_article(Article(id=1, title="New malware", category="cyber", content="Details."))
    assert story.processed and story.summary == "New malware"
    assert (processor.stats["llm_calls"], processor.stats["llm_errors"]) == (1, 1)
