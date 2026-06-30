from typing import Optional
from pydantic import BaseModel


class JiraTicket(BaseModel):
    key: str
    summary: str
    description: str
    issue_type: str
    priority: str
    status: str
    assignee: Optional[str] = None
    labels: list[str] = []


class MockJiraClient:
    """Mock Jira client for prototyping. Swap with real Jira API in production."""

    def __init__(self, url: str = "", email: str = "", token: str = ""):
        self._mock_tickets = {
            "PROJ-123": JiraTicket(
                key="PROJ-123",
                summary="Add user authentication rate limiting",
                description="""Implement rate limiting for the login endpoint to prevent brute force attacks.

Acceptance Criteria:
- Max 5 login attempts per minute per IP
- Return 429 status code when rate limit exceeded
- Use Redis for distributed rate limiting
- Configurable limits via environment variables

Technical Notes:
- Use django-ratelimit or similar middleware
- Store rate limit counters in Redis with 60s TTL
- Add proper error responses with Retry-After header""",
                issue_type="Story",
                priority="High",
                status="In Progress",
                labels=["backend", "security", "auth"],
            ),
            "PROJ-456": JiraTicket(
                key="PROJ-456",
                summary="Refactor payment processing service",
                description="""Extract payment processing into a standalone microservice.

Motivation:
The current monolithic payment code is tightly coupled and hard to test.

Changes needed:
1. Create new payment-service module
2. Move all Stripe integration code
3. Add idempotency keys for retry safety
4. Implement webhook signature verification""",
                issue_type="Tech Debt",
                priority="Medium",
                status="Backlog",
                labels=["backend", "payments", "refactor"],
            ),
        }

    def get_ticket(self, ticket_key: Optional[str]) -> Optional[JiraTicket]:
        if not ticket_key:
            return None
        return self._mock_tickets.get(ticket_key.upper())

    def search_related_tickets(self, query: Optional[str], max_results: int = 5) -> list[JiraTicket]:
        if not query:
            return []
        results = []
        query_lower = query.lower()
        for ticket in self._mock_tickets.values():
            if query_lower in ticket.summary.lower() or query_lower in ticket.description.lower():
                results.append(ticket)
                if len(results) >= max_results:
                    break
        return results
