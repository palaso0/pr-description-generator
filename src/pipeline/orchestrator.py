from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.runnables import RunnablePassthrough

from src.config import settings
from src.pipeline.jira_client import MockJiraClient
from src.pipeline.git_client import GitClient
from src.pipeline.output_parser import PullRequestDescription
from src.rag.retriever import retrieve_with_compression
from src.rag.self_query import build_self_query_retriever


PROMPT_TEMPLATE = """You are a senior engineer generating a pull request description.
Write a clear, comprehensive PR description based on the context below.

## Jira Ticket
{ticket_context}

## Code Changes (Diff)
{diff_context}

## Commit Messages
{commit_messages}

## Relevant Context from Knowledge Base
{rag_context}

## Instructions
- Title must follow conventional commits (feat:, fix:, refactor:, chore:, etc.)
- Be specific about what changed and why
- Include testing strategy and edge cases considered
- Show rollback plan is practical

{format_instructions}
"""


class PROrchestrator:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            api_key=settings.openai_api_key,
        )
        self.jira = MockJiraClient()
        self.git = GitClient()
        self.parser = PydanticOutputParser(pydantic_object=PullRequestDescription)
        self._prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)

    def _get_ticket_context(self, ticket_key: str | None) -> str:
        if not ticket_key:
            return "No Jira ticket provided."
        ticket = self.jira.get_ticket(ticket_key)
        if not ticket:
            return f"Ticket {ticket_key} not found."
        return (
            f"Key: {ticket.key}\n"
            f"Type: {ticket.issue_type}\n"
            f"Priority: {ticket.priority}\n"
            f"Summary: {ticket.summary}\n"
            f"Description: {ticket.description}\n"
            f"Labels: {', '.join(ticket.labels)}"
        )

    def _get_diff_context(self, diff: str | None, base_branch: str) -> str:
        if diff:
            return diff
        return self.git.get_diff(base_branch=base_branch) or "No diff provided."

    def _get_rag_context(self, query: str) -> str:
        compressed_docs = retrieve_with_compression(query)
        if compressed_docs:
            return "\n\n".join(d.page_content for d in compressed_docs)
        fallback = build_self_query_retriever().invoke(query)
        if fallback:
            return "\n\n".join(d.page_content for d in fallback)
        return "No relevant context found in knowledge base."

    def generate(
        self,
        ticket_key: str | None = None,
        diff: str | None = None,
        base_branch: str = "main",
    ) -> PullRequestDescription:
        ticket_context = self._get_ticket_context(ticket_key)
        diff_context = self._get_diff_context(diff, base_branch)
        commit_messages = self.git.get_commit_messages(base_branch=base_branch)
        query = f"{ticket_context}\n{diff_context[:500]}"
        rag_context = self._get_rag_context(query)

        chain = (
            {
                "ticket_context": RunnablePassthrough(),
                "diff_context": RunnablePassthrough(),
                "commit_messages": RunnablePassthrough(),
                "rag_context": RunnablePassthrough(),
                "format_instructions": RunnablePassthrough(),
            }
            | self._prompt
            | self.llm
            | self.parser
        )

        result = chain.invoke({
            "ticket_context": ticket_context,
            "diff_context": diff_context,
            "commit_messages": "\n".join(commit_messages),
            "rag_context": rag_context,
            "format_instructions": self.parser.get_format_instructions(),
        })
        return result
