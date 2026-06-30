# PR Description Generator

A production-ready RAG-based LLM system that automatically generates pull request descriptions from Jira tickets and code diffs.

## Architecture

![Architecture Diagram](assets/architecture.png)

## Features

- **RAG with Self-Querying**: Retrieves relevant past PRs and technical docs, filtered by component, ticket type, or language
- **Contextual Compression**: Extracts only the relevant portions of retrieved documents, saving tokens and reducing latency
- **Structured Output**: Generates PR descriptions with consistent fields (title, summary, changes, testing, rollback plan, risks)
- **LangSmith Tracing**: Built-in observability for debugging and iteration tracking
- **Edge Case Handling**: Graceful fallbacks for empty results, missing tickets, and unavailable git repos

## Quick Start

```bash
# Clone and install
cd pr-description-generator
pip install -r requirements.txt

# Set up your API key
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run the prototype
python src/main.py
```

## Running Tests

```bash
pytest tests/ -v
```

## Advanced Optimizations

| Technique | Location | Benefit |
|-----------|----------|---------|
| Self-Querying Retriever | `src/rag/self_query.py` | Filters by metadata (component, type, language) |
| Contextual Compression | `src/rag/retriever.py` | Reduces token usage by extracting relevant snippets |
| Structured Output Parser | `src/pipeline/output_parser.py` | Ensures consistent PR format |

## Production Readiness Checklist

- [ ] Replace `MockJiraClient` with real Jira API integration
- [ ] Add authentication and API key management
- [ ] Implement rate limiting and cost tracking
- [ ] Add monitoring with LangSmith dashboards
- [ ] Set up CI/CD pipeline for automated testing
- [ ] Add prompt injection sanitization
- [ ] Implement caching layer for repeated queries
- [ ] Add A/B testing framework for prompt variants

## Trade-offs

**Why gpt-4o-mini over Claude 3.5 Sonnet?**
- 20x cheaper ($0.15/M tokens vs $3.00/M)
- Faster inference (lower latency for interactive use)
- Sufficient quality for structured text generation

**Vector Store Fallback Strategy**
1. Primary: Contextual compression retriever
2. Fallback: Self-querying retriever (no compression)
3. Last resort: LLM generates based on diff + ticket alone
