from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from core.loader import load_contracts
from ai.analyzer import analyze_contract
from ai.mock_analyzer import analyze_contract_mock
from config import SEVERITY_ORDER

console = Console()


def run_analysis(target_path: str, skip_tests: bool = True, dry_run: bool = False) -> list[dict]:
    """
    Full pipeline:
    1. Discover all .sol files
    2. Optionally skip test/mock files
    3. Run Claude AI analysis on each contract
    4. Return merged, severity-sorted findings
    """
    contracts = load_contracts(target_path)

    if skip_tests:
        contracts = [
            c for c in contracts
            if not _is_test_file(c)
        ]

    if not contracts:
        console.print("[yellow]No Solidity contracts found.[/yellow]")
        return []

    console.print(f"\n[bold cyan]Found {len(contracts)} contract(s) to analyze[/bold cyan]\n")

    all_findings = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        for contract in contracts:
            name = Path(contract).name
            task = progress.add_task(f"Analyzing [bold]{name}[/bold]...", total=None)
            try:
                findings = analyze_contract_mock(contract) if dry_run else analyze_contract(contract)
                all_findings.extend(findings)
                progress.update(task, description=f"[green]✓[/green] {name} — {len(findings)} finding(s)")
            except Exception as e:
                progress.update(task, description=f"[red]✗[/red] {name} — error: {e}")
            finally:
                progress.stop_task(task)

    all_findings.sort(key=lambda f: _severity_rank(f.get("severity", "INFORMATIONAL")))
    return all_findings


def _severity_rank(severity: str) -> int:
    try:
        return SEVERITY_ORDER.index(severity.upper())
    except ValueError:
        return len(SEVERITY_ORDER)


def _is_test_file(path: str) -> bool:
    lower = path.lower()
    return any(seg in lower for seg in ["/test/", "/tests/", "/mock/", "/mocks/", ".t.sol"])
