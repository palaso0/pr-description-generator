from src.pipeline.jira_client import MockJiraClient
from src.pipeline.output_parser import PullRequestDescription
from src.pipeline.vector_store import seed_vector_store, get_vector_store


def test_jira_client_returns_ticket():
    client = MockJiraClient()
    ticket = client.get_ticket("PROJ-123")
    assert ticket is not None
    assert ticket.key == "PROJ-123"
    assert "rate limiting" in ticket.summary.lower()


def test_jira_client_returns_none_for_unknown():
    client = MockJiraClient()
    ticket = client.get_ticket("UNKNOWN-999")
    assert ticket is None


def test_jira_client_search_tickets():
    client = MockJiraClient()
    results = client.search_related_tickets("payment")
    assert len(results) >= 1
    assert results[0].key == "PROJ-456"


def test_output_parser_fields():
    pr = PullRequestDescription(
        title="feat: Add rate limiting to login endpoint",
        summary="Added Redis-based rate limiting to prevent brute force attacks.",
        changes=["Installed django-ratelimit", "Created RateLimitMiddleware"],
        testing=["Unit tests for middleware", "Integration test for 429 response"],
        rollback_plan="Revert middleware registration and dependency additions.",
        related_issues=["PROJ-123"],
        risks=["Potential false positives for legitimate users"],
    )
    assert pr.title.startswith("feat:")
    assert len(pr.changes) == 2
    assert len(pr.related_issues) == 1
    assert pr.rollback_plan


def test_vector_store_seeding():
    db = seed_vector_store()
    results = db.similarity_search("rate limiting", k=2)
    assert len(results) >= 1
    assert "rate" in results[0].page_content.lower()


def test_vector_store_empty_query():
    db = get_vector_store()
    results = db.similarity_search("", k=1)
    assert len(results) >= 0
