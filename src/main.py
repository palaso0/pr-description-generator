import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.config import settings
from src.pipeline.orchestrator import PROrchestrator
from src.pipeline.vector_store import seed_vector_store
from src.tracing.langsmith_setup import setup_tracing

console = Console()


def print_pr_description(pr):
    table = Table(title="Generated PR Description", title_style="bold blue")
    table.add_column("Field", style="bold cyan", width=20)
    table.add_column("Value", style="white")

    table.add_row("Title", pr.title)
    table.add_row("Summary", pr.summary)
    table.add_row("Changes", "\n".join(f"  • {c}" for c in pr.changes))
    table.add_row("Testing", "\n".join(f"  • {t}" for t in pr.testing))
    table.add_row("Rollback", pr.rollback_plan)
    table.add_row("Related Issues", ", ".join(pr.related_issues))
    table.add_row("Risks", "\n".join(f"  ⚠ {r}" for r in pr.risks))

    console.print(table)


def main():
    setup_tracing()

    console.print(Panel.fit(
        "[bold blue]PR Description Generator[/bold blue]\n"
        "[dim]From Prototype to Production-Ready LLM Features[/dim]",
        border_style="blue",
    ))

    seed_vector_store()
    orchestrator = PROrchestrator()

    interactive = True

    if interactive:
        console.print("\n[bold]Enter PR details[/bold] (press Enter to skip)")
        ticket_key = console.input("[cyan]Jira ticket[/cyan] (e.g., PROJ-123): ").strip() or None
        diff = None

        diff_input = console.input("[cyan]Paste diff[/cyan] (or press Enter to auto-detect): ").strip()
        if diff_input:
            diff = diff_input

        base_branch = console.input("[cyan]Base branch[/cyan] (default: main): ").strip() or "main"

        console.print("\n[bold yellow]Generating PR description...[/bold yellow]")
        try:
            pr = orchestrator.generate(
                ticket_key=ticket_key,
                diff=diff,
                base_branch=base_branch,
            )
            print_pr_description(pr)
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}", style="red")
    else:
        pr = orchestrator.generate(
            ticket_key="PROJ-123",
            base_branch="main",
        )
        print_pr_description(pr)


if __name__ == "__main__":
    main()
