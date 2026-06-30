from pathlib import Path

from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document

from src.config import settings


CHROMA_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "chroma_db"


def get_embeddings():
    return OpenAIEmbeddings(model=settings.embedding_model, api_key=settings.openai_api_key)


def get_vector_store(collection_name: str = "pr_context"):
    return Chroma(
        collection_name=collection_name,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR),
    )


def seed_vector_store():
    """Seed the vector store with sample documents for the prototype."""
    docs = [
        Document(
            page_content="""The login endpoint should validate credentials against the user database.
Use Django REST Framework's TokenAuthentication. Tokens expire after 24 hours.
Failed login attempts should be logged to the security audit trail.
Rate limiting is handled via django-ratelimit with Redis backend.""",
            metadata={
                "component": "auth",
                "ticket": "PROJ-123",
                "type": "technical_doc",
                "language": "python",
            },
        ),
        Document(
            page_content="""Payment processing flow: 1) Validate request signature 2) Idempotency check
3) Process via Stripe API 4) Store transaction record 5) Emit webhook event.
Idempotency key is the SHA256 of (merchant_id + amount + timestamp).
Retry logic uses exponential backoff: 1s, 2s, 4s, 8s max.""",
            metadata={
                "component": "payments",
                "ticket": "PROJ-456",
                "type": "technical_doc",
                "language": "python",
            },
        ),
        Document(
            page_content="""PR Title: feat: Add Redis-based rate limiting to auth endpoints
PR Description:
## Summary
Added configurable rate limiting to the login endpoint using Redis.

## Changes
- Installed django-ratelimit and redis-py dependencies
- Created RateLimitMiddleware with configurable limits
- Added REDIS_URL to settings
- Rate limit: 5 requests/min per IP on /api/login/
- Returns 429 with Retry-After header on limit exceeded

## Testing
- Unit tests for middleware with mock Redis
- Integration test verifying 429 response after 5 rapid requests
- Verified Redis key TTL matches configured window

## Rollback
Revert dependency additions and middleware registration in settings.""",
            metadata={
                "component": "auth",
                "ticket": "PROJ-123",
                "type": "pr_example",
                "language": "markdown",
            },
        ),
        Document(
            page_content="""PR Title: refactor: Extract payment processing into microservice
PR Description:
## Summary
Extracted payment processing from the monolith into a dedicated payment-service.

## Changes
- Created payment-service module with FastAPI
- Moved Stripe integration to new service
- Added idempotency key support for all payment operations
- Implemented webhook signature verification
- Added comprehensive OpenAPI specs

## Migration Strategy
- Feature flag: PAYMENT_SERVICE_ENABLED
- Gradual traffic shifting via API gateway
- Dual-write for 2 weeks to verify consistency

## Testing
- Contract tests between monolith and payment-service
- Chaos engineering: killed service, verified graceful degradation""",
            metadata={
                "component": "payments",
                "ticket": "PROJ-456",
                "type": "pr_example",
                "language": "markdown",
            },
        ),
    ]

    db = get_vector_store()
    db.add_documents(docs)
    return db
