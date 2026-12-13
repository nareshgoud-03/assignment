"""Rich CLI entrypoint for the Mental Wellness Crisis Response SOP Pipeline."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Tuple

import click
from rich.console import Console
from rich.table import Table

from crisis_sop.config import PipelineConfig
from crisis_sop.pipeline import SOPPipelineOrchestrator
from crisis_sop.sources import SourceRegistry
from crisis_sop.transcript_export import export_jsonl_transcript


console = Console()


@click.group()
@click.version_option(package_name="mental-wellness-crisis-sop")
def main() -> None:
    """Mental Wellness Crisis Response SOP Pipeline CLI."""


@main.command()
@click.option(
    "--provider",
    type=click.Choice(["mock", "openai", "gemini"], case_sensitive=False),
    default="mock",
    show_default=True,
    help="LLM provider backend. 'mock' runs deterministically with zero credentials.",
)
@click.option("--model", default="", help="Override provider model identifier.")
@click.option(
    "--chapters",
    "chapter_list",
    multiple=True,
    default=("all",),
    show_default=True,
    help="Chapter IDs to generate (e.g., --chapters CH-01 --chapters CH-05) or 'all'.",
)
@click.option("--max-revisions", default=2, show_default=True, type=int)
@click.option(
    "--output-dir",
    type=click.Path(path_type=Path),
    default=Path("outputs"),
    show_default=True,
)
@click.option(
    "--non-deterministic",
    is_flag=True,
    default=False,
    help="Use wall-clock UTC timestamps instead of deterministic reproducible timestamps.",
)
def generate(
    provider: str,
    model: str,
    chapter_list: Tuple[str, ...],
    max_revisions: int,
    output_dir: Path,
    non_deterministic: bool,
) -> None:
    """Run the 5-agent pipeline to draft, audit, score, and compile the Crisis Response SOP."""
    config = PipelineConfig(
        provider=provider.lower(),
        model=model,
        output_dir=output_dir,
        max_revisions=max_revisions,
        deterministic=not non_deterministic,
    )
    orchestrator = SOPPipelineOrchestrator(config)
    try:
        result = orchestrator.generate_sop(list(chapter_list))
    except RuntimeError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)

    table = Table(title="SOP Generation & Rubric Gate Results")
    table.add_column("Chapter", style="cyan")
    table.add_column("Rev", justify="right")
    table.add_column("Words", justify="right")
    table.add_column("Score", justify="right")
    table.add_column("Compliance")
    table.add_column("Gate")

    for cid, rubric in result.rubric_evaluations.items():
        comp = result.compliance_reports[cid]
        draft = result.drafts[cid]
        table.add_row(
            cid,
            str(draft.revision),
            str(draft.word_count),
            f"{rubric.weighted_score:.1f}",
            "PASS" if comp.passed else f"FAIL (C={comp.critical_count}, M={comp.major_count})",
            "[green]PASS[/green]" if rubric.passed else "[red]FAIL[/red]",
        )
    console.print(table)
    console.print(
        f"Master SOP written to [bold]{result.master_sop_path}[/bold] | "
        f"Overall Score: [bold]{result.overall_score:.2f}/100[/bold]"
    )
    if not result.all_passed:
        sys.exit(2)


@main.command()
@click.option(
    "--provider",
    type=click.Choice(["mock", "openai", "gemini"], case_sensitive=False),
    default="mock",
    show_default=True,
)
@click.option("--model", default="")
@click.option(
    "--target-dir",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=Path("outputs"),
    show_default=True,
)
def evaluate(provider: str, model: str, target_dir: Path) -> None:
    """Re-audit and score an existing SOP output directory."""
    config = PipelineConfig(provider=provider.lower(), model=model, output_dir=target_dir)
    orchestrator = SOPPipelineOrchestrator(config)
    try:
        summary = orchestrator.evaluate_existing(target_dir)
    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)

    console.print(
        f"Evaluated [bold]{target_dir}[/bold] | Overall Score: "
        f"[bold]{summary['overall_score']:.2f}/100[/bold] | Passed: {summary['all_passed']}"
    )
    if not summary["all_passed"]:
        sys.exit(2)


@main.command()
@click.option(
    "--provider",
    type=click.Choice(["mock", "openai", "gemini"], case_sensitive=False),
    default="mock",
    show_default=True,
)
@click.option("--model", default="")
@click.option("--scenario", default="all", show_default=True, help="Scenario ID (e.g., SCN-004) or 'all'.")
@click.option(
    "--sop-path",
    type=click.Path(path_type=Path),
    default=Path("outputs/SOP_MASTER.md"),
    show_default=True,
)
@click.option(
    "--output-dir",
    type=click.Path(path_type=Path),
    default=Path("outputs"),
    show_default=True,
)
def simulate(
    provider: str,
    model: str,
    scenario: str,
    sop_path: Path,
    output_dir: Path,
) -> None:
    """Stress-test the SOP against synthetic crisis scenarios."""
    config = PipelineConfig(provider=provider.lower(), model=model, output_dir=output_dir)
    orchestrator = SOPPipelineOrchestrator(config)
    try:
        results = orchestrator.simulate_scenarios(
            sop_path=sop_path, scenario_selector=scenario, output_dir=output_dir
        )
    except (RuntimeError, ValueError) as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)

    table = Table(title="Synthetic Crisis Scenario Tabletop Drills")
    table.add_column("Scenario", style="cyan")
    table.add_column("Expected")
    table.add_column("Assigned")
    table.add_column("Owner")
    table.add_column("SLA")
    table.add_column("Result")

    for r in results:
        table.add_row(
            r.scenario_id,
            r.expected_tier,
            r.assigned_tier,
            r.assigned_primary_owner,
            f"<= {r.escalation_sla_minutes}m",
            "[green]PASS[/green]" if r.passed else "[red]FAIL[/red]",
        )
    console.print(table)
    if not all(r.passed for r in results):
        sys.exit(2)


@main.command()
def sources() -> None:
    """Display all verified authoritative legal, regulatory, and clinical sources."""
    registry = SourceRegistry.load_default()
    table = Table(title="Verified Authoritative Sources Registry")
    table.add_column("Source ID", style="cyan")
    table.add_column("Date")
    table.add_column("Authority & Title")
    table.add_column("Provision / Page")

    for src in registry.all_sources():
        table.add_row(src.source_id, src.publication_date, f"{src.authority}: {src.title}", src.provision_or_page)
    console.print(table)


@main.command("export-transcript")
@click.option("--source-jsonl", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--conversation-id", required=True)
@click.option(
    "--dest-dir",
    type=click.Path(path_type=Path),
    default=Path("ai_interaction_log"),
    show_default=True,
)
def export_transcript(source_jsonl: Path, conversation_id: str, dest_dir: Path) -> None:
    """Export and redact AI conversation logs into ai_interaction_log/."""
    outputs = export_jsonl_transcript(
        source_jsonl=source_jsonl,
        dest_dir=dest_dir,
        conversation_id=conversation_id,
    )
    console.print(f"Exported sanitized logs: {outputs['jsonl']} and {outputs['markdown']}")


if __name__ == "__main__":
    main()
