from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box
from config import SEVERITY_ORDER

console = Console()

SEVERITY_COLORS = {
    "CRITICAL": "bold red",
    "HIGH": "bold yellow",
    "MEDIUM": "yellow",
    "LOW": "cyan",
    "INFORMATIONAL": "white",
}


def print_report(findings: list[dict]) -> None:
    """Print a rich summary table to the terminal."""
    if not findings:
        console.print("\n[bold green]✓ No vulnerabilities found.[/bold green]\n")
        return

    counts = {}
    for f in findings:
        sev = f.get("severity", "INFORMATIONAL").upper()
        counts[sev] = counts.get(sev, 0) + 1

    console.print()
    console.rule("[bold]Audit Summary[/bold]")
    for sev in SEVERITY_ORDER:
        if sev in counts:
            color = SEVERITY_COLORS.get(sev, "white")
            console.print(f"  [{color}]{sev}[/{color}]: {counts[sev]}")
    console.print()

    table = Table(box=box.ROUNDED, show_lines=True)
    table.add_column("ID", style="dim", width=6)
    table.add_column("Severity", width=14)
    table.add_column("Title", min_width=30)
    table.add_column("Contract", style="cyan")
    table.add_column("Function", style="cyan")

    for i, f in enumerate(findings, 1):
        sev = f.get("severity", "").upper()
        color = SEVERITY_COLORS.get(sev, "white")
        prefix = sev[0] if sev else "I"
        fid = f"{prefix}-{i:02d}"
        table.add_row(
            fid,
            f"[{color}]{sev}[/{color}]",
            f.get("title", "Untitled"),
            f.get("contract", "N/A"),
            f.get("function", "N/A"),
        )

    console.print(table)
    console.print()


def save_report(content: str, output_path: str) -> None:
    Path(output_path).write_text(content, encoding="utf-8")
    console.print(f"[bold green]✓ Report saved to:[/bold green] {output_path}\n")
