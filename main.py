import typer
from pathlib import Path
from typing import Optional
from rich.console import Console
from core.runner import run_analysis
from output.report import print_report, save_report
from output.formatters import get_formatter, FORMATTERS

app = typer.Typer(
    name="bajaga-audit",
    help="AI-powered smart contract security auditor for Code4rena, Sherlock, Immunefi, and Cantina.",
    add_completion=False,
)
console = Console()


@app.command()
def audit(
    path: str = typer.Argument(..., help="Path to the smart contract repository or file"),
    platform: str = typer.Option(
        "generic",
        "--platform", "-p",
        help=f"Report format. Choices: {', '.join(FORMATTERS.keys())}",
    ),
    output: Optional[str] = typer.Option(
        None,
        "--output", "-o",
        help="Save report to this file (e.g. report.md). If omitted, prints to terminal.",
    ),
    project: Optional[str] = typer.Option(
        None,
        "--project",
        help="Project name to use in the report. Defaults to directory name.",
    ),
    include_tests: bool = typer.Option(
        False,
        "--include-tests",
        help="Include test/mock files in analysis (skipped by default).",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        help="Run without an API key using mock findings. Use this to test the pipeline.",
    ),
):
    """
    Audit a Solidity repository and generate a submission-ready security report.

    Examples:

        python main.py audit ./my-contest-repo --platform sherlock

        python main.py audit ./contracts --platform code4rena --output report.md

        python main.py audit ./src --platform immunefi --project MyProtocol
    """
    target = Path(path)
    if not target.exists():
        console.print(f"[red]Error: path '{path}' does not exist.[/red]")
        raise typer.Exit(1)

    project_name = project or target.resolve().name

    console.print(f"\n[bold]bajaga-audit-tool[/bold] | Project: [cyan]{project_name}[/cyan] | Platform: [cyan]{platform}[/cyan]")
    if dry_run:
        console.print("[bold yellow]⚠ DRY-RUN MODE — mock findings, no API key used[/bold yellow]")

    findings = run_analysis(str(target), skip_tests=not include_tests, dry_run=dry_run)

    print_report(findings)

    if findings:
        formatter = get_formatter(platform)
        report_content = formatter.format(findings, project_name)

        if output:
            save_report(report_content, output)
        else:
            console.rule("[bold]Full Report[/bold]")
            console.print(report_content)
    else:
        console.print("[bold green]Clean audit — no vulnerabilities detected.[/bold green]\n")


@app.command()
def platforms():
    """List all supported report platforms."""
    console.print("\n[bold]Supported platforms:[/bold]\n")
    descriptions = {
        "code4rena": "Code4rena competitive audit format",
        "sherlock": "Sherlock Watson submission format",
        "immunefi": "Immunefi bug bounty report format",
        "cantina": "Cantina security review format",
        "generic": "Plain markdown (no platform-specific style)",
    }
    for name, desc in descriptions.items():
        console.print(f"  [cyan]{name:<12}[/cyan] {desc}")
    console.print()


if __name__ == "__main__":
    app()
