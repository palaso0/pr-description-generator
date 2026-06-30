import pytest

from src.pipeline.jira_client import MockJiraClient
from src.pipeline.git_client import GitClient
from src.pipeline.output_parser import PullRequestDescription
from src.rag.retriever import retrieve_with_compression
from src.rag.self_query import build_self_query_retriever


def test_jira_empty_ticket_key():
    client = MockJiraClient()
    ticket = client.get_ticket("")
    assert ticket is None
    ticket = client.get_ticket(None)  # type: ignore
    assert ticket is None


def test_git_client_no_repo():
    client = GitClient(repo_path="/tmp/nonexistent-repo-12345")
    diff = client.get_diff()
    assert diff == ""
    files = client.get_changed_files()
    assert files == []
    commits = client.get_commit_messages()
    assert commits == []


def test_output_parser_empty_fields():
    pr = PullRequestDescription(
        title="",
        summary="",
        changes=[],
        testing=[],
        rollback_plan="",
        related_issues=[],
        risks=[],
    )
    assert pr.title == ""
    assert pr.changes == []


def test_retriever_empty_query():
    try:
        results = retrieve_with_compression("", top_k=1)
        assert len(results) >= 0
    except Exception as e:
        pytest.fail(f"Empty query raised unexpected exception: {e}")


def test_self_query_empty_query():
    try:
        retriever = build_self_query_retriever(top_k=1)
        results = retriever.invoke("")
        assert len(results) >= 0
    except Exception as e:
        pytest.fail(f"Empty self-query raised unexpected exception: {e}")


def test_self_query_no_match():
    retriever = build_self_query_retriever(top_k=1)
    results = retriever.invoke("xyznonexistent12345")
    assert len(results) == 0
