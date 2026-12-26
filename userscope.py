#!/usr/bin/env python3
"""
UserScope - Username Intelligence & OSINT Tool
Discover. Search. Identify.
Developed by Rayan Marshan
"""

import argparse
import asyncio
import sys
from typing import List, Optional

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from config import ALL_CATEGORIES, AppConfig
from exporter import export_html, export_json, export_txt
from platforms import (
    ALL_PLATFORMS,
    PlatformSpec,
    filter_platforms,
    get_platforms_by_category,
)
from scanner import (
    STATUS_FOUND,
    STATUS_NOT_FOUND,
    STATUS_UNKNOWN,
    ScanReport,
    ScanResult,
    run_scan,
)
from utils import format_duration, load_history, save_history_entry, validate_username

console = Console()

ASCII_BANNER = r"""[bold bright_green]
 _   _               ____                       
| | | |___  ___ _ __/ ___|  ___ ___  _ __   ___ 
| | | / __|/ _ \ '__\___ \ / __/ _ \| '_ \ / _ \
| |_| \__ \  __/ |   ___) | (_| (_) | |_) |  __/
 \___/|___/\___|_|  |____/ \___\___/| .__/ \___|
                                    |_|         
[/bold bright_green]"""


def show_banner() -> None:
    """Display the UserScope ASCII banner and developer information."""
    console.clear()
    console.print(ASCII_BANNER)
    info = (
        "[bold white]USER SCOPE[/bold white]  [dim]|[/dim]  "
        "[bold bright_green]Discover. Search. Identify.[/bold bright_green]\n"
        "[grey70]Username Intelligence & OSINT Tool[/grey70]\n"
        "[grey70]Developed by [bold white]Rayan Marshan[/bold white][/grey70]\n"
        "[dim]Instagram: @rayanmarshann  |  TikTok: @rayan_marshan  |  YouTube: @rayan_marshan[/dim]"
    )
    console.print(Panel(info, border_style="bright_green", box=box.ROUNDED))


def show_main_menu() -> str:
    """Display the main terminal menu and return the user's choice."""
    menu_text = (
        "[bold bright_green][1][/bold bright_green] [white]Scan All Platforms[/white]\n"
        "[bold bright_green][2][/bold bright_green] [white]Scan Selected Platforms[/white]\n"
        "[bold bright_green][3][/bold bright_green] [white]View Supported Platforms[/white]\n"
        "[bold bright_green][4][/bold bright_green] [white]View Previous Results[/white]\n"
        "[bold bright_green][5][/bold bright_green] [white]Export Report[/white]\n"
        "[bold bright_green][6][/bold bright_green] [white]Settings[/white]\n"
        "[bold red][0][/bold red] [white]Exit[/white]"
    )
    console.print(Panel(menu_text, title="[bold bright_green]Main Menu[/bold bright_green]", border_style="grey37"))
    return Prompt.ask("[bold bright_green]Select an option[/bold bright_green]", default="1").strip()


def prompt_username() -> Optional[str]:
    """Prompt the user for a valid target username."""
    while True:
        raw = Prompt.ask("\n[bold bright_green]Enter target username[/bold bright_green] (or 'back' to cancel)").strip()
        if raw.lower() == "back":
            return None
        valid, err = validate_username(raw)
        if valid:
            return raw
        console.print(f"[bold red]Invalid username:[/bold red] {err}")


def _format_status(status: str) -> str:
    """Return Rich-formatted status badge."""
    if status == STATUS_FOUND:
        return "[bold bright_green]FOUND[/bold bright_green]"
    if status == STATUS_NOT_FOUND:
        return "[grey58]NOT FOUND[/grey58]"
    return "[bold yellow]UNKNOWN[/bold yellow]"


def print_report_summary(report: ScanReport) -> None:
    """Display the final scan summary table."""
    summary = Table(title="[bold bright_green]Scan Summary[/bold bright_green]", box=box.ROUNDED, border_style="bright_green")
    summary.add_column("Metric", style="bold white")
    summary.add_column("Value", style="bright_green")

    summary.add_row("Username Searched", report.username)
    summary.add_row("Total Platforms Checked", str(report.total_checked))
    summary.add_row("Accounts Found", f"[bold bright_green]{report.found_count}[/bold bright_green]")
    summary.add_row("Accounts Not Found", f"[grey70]{report.not_found_count}[/grey70]")
    summary.add_row("Unknown Results", f"[bold yellow]{report.unknown_count}[/bold yellow]")
    summary.add_row("Total Scan Duration", format_duration(report.duration))
    if report.cancelled:
        summary.add_row("Status", "[bold red]Cancelled by User[/bold red]")

    console.print()
    console.print(summary)


def execute_scan(username: str, platforms: List[PlatformSpec], config: AppConfig) -> Optional[ScanReport]:
    """Run an async scan with live Rich progress and streaming results."""
    if not platforms:
        console.print("[bold red]No platforms selected or enabled for scanning.[/bold red]")
        return None

    console.print(
        f"\n[bold bright_green]Starting scan[/bold bright_green] for [bold white]{username}[/bold white] "
        f"across [bold white]{len(platforms)}[/bold white] platforms "
        f"(concurrency={config.max_concurrency}, timeout={config.timeout}s)...\n"
        "[dim]Press Ctrl+C to safely stop the scan.[/dim]\n"
    )

    results_table = Table(box=box.SIMPLE_HEAD, border_style="grey37")
    results_table.add_column("Platform", style="bold white", width=16)
    results_table.add_column("Status", width=12)
    results_table.add_column("HTTP", width=6)
    results_table.add_column("Time", width=9)
    results_table.add_column("Method", style="grey70", width=15)
    results_table.add_column("Profile URL", style="cyan")

    progress = Progress(
        SpinnerColumn(style="bright_green"),
        TextColumn("[bold bright_green]{task.description}[/bold bright_green]"),
        BarColumn(bar_width=36, complete_style="bright_green", finished_style="bright_green"),
        TaskProgressColumn(),
        TimeElapsedColumn(),
        console=console,
    )

    async def _runner() -> ScanReport:
        cancel_event = asyncio.Event()
        task_id = progress.add_task(f"Scanning {username}", total=len(platforms))

        def on_result(res: ScanResult) -> None:
            progress.advance(task_id, 1)
            if res.status == STATUS_NOT_FOUND and not config.show_not_found:
                return
            if res.status == STATUS_UNKNOWN and not config.show_unknown:
                return
            http_str = str(res.http_status) if res.http_status is not None else "N/A"
            results_table.add_row(
                res.platform,
                _format_status(res.status),
                http_str,
                format_duration(res.response_time),
                res.method,
                res.profile_url,
            )

        with progress:
            try:
                return await run_scan(
                    username=username,
                    platforms=platforms,
                    max_concurrency=config.max_concurrency,
                    timeout=config.timeout,
                    on_result=on_result,
                    cancel_event=cancel_event,
                )
            except KeyboardInterrupt:
                cancel_event.set()
                raise

    try:
        report = asyncio.run(_runner())
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Scan interrupted by user.[/bold yellow]")
        return None

    console.print()
    console.print(results_table)
    print_report_summary(report)

    save_history_entry(
        {
            "username": report.username,
            "timestamp": report.timestamp,
            "total_checked": report.total_checked,
            "found_count": report.found_count,
            "not_found_count": report.not_found_count,
            "unknown_count": report.unknown_count,
            "duration": round(report.duration, 2),
        }
    )
    return report


def handle_export(report: Optional[ScanReport], config: AppConfig) -> None:
    """Export a ScanReport to JSON, TXT, or HTML."""
    if report is None:
        console.print("[bold red]No scan report available in memory. Run a scan first.[/bold red]")
        return

    fmt = Prompt.ask(
        "[bold bright_green]Export format[/bold bright_green]",
        choices=["json", "txt", "html", "all", "cancel"],
        default="json",
    )
    if fmt == "cancel":
        return

    exported = []
    if fmt in ("json", "all"):
        exported.append(export_json(report, config.results_dir))
    if fmt in ("txt", "all"):
        exported.append(export_txt(report, config.results_dir))
    if fmt in ("html", "all"):
        exported.append(export_html(report, config.results_dir))

    for path in exported:
        console.print(f"[bold bright_green]Saved:[/bold bright_green] [white]{path}[/white]")


def view_supported_platforms() -> None:
    """Display all supported platforms grouped by category."""
    grouped = get_platforms_by_category()
    table = Table(
        title=f"[bold bright_green]Supported Platforms ({len(ALL_PLATFORMS)} Total)[/bold bright_green]",
        box=box.ROUNDED,
        border_style="bright_green",
    )
    table.add_column("Category", style="bold bright_green")
    table.add_column("Platform", style="bold white")
    table.add_column("Method", style="grey70")
    table.add_column("URL Template", style="cyan")

    for category, specs in grouped.items():
        for spec in specs:
            table.add_row(category, spec.name, spec.method, spec.url_template)

    console.print()
    console.print(table)


def select_platforms_interactive() -> List[PlatformSpec]:
    """Allow the user to select specific categories or platform names."""
    grouped = get_platforms_by_category()
    console.print("\n[bold bright_green]Available Categories:[/bold bright_green]")
    categories = list(grouped.keys())
    for idx, cat in enumerate(categories, start=1):
        console.print(f"  [bright_green][{idx}][/bright_green] {cat} ({len(grouped[cat])} platforms)")

    console.print(
        "\n[dim]Enter category numbers (e.g. 1,3) OR comma-separated platform names (e.g. GitHub,Instagram):[/dim]"
    )
    raw = Prompt.ask("[bold bright_green]Selection[/bold bright_green]").strip()
    if not raw:
        return []

    tokens = [t.strip() for t in raw.split(",") if t.strip()]
    selected_cats: List[str] = []
    selected_names: List[str] = []

    for tok in tokens:
        if tok.isdigit():
            idx = int(tok) - 1
            if 0 <= idx < len(categories):
                selected_cats.append(categories[idx])
        else:
            selected_names.append(tok)

    chosen: List[PlatformSpec] = []
    if selected_cats:
        chosen.extend(filter_platforms(categories=selected_cats))
    if selected_names:
        by_name = filter_platforms(selected_names=selected_names)
        existing = {p.name for p in chosen}
        for p in by_name:
            if p.name not in existing:
                chosen.append(p)
    return chosen


def view_previous_results() -> None:
    """Display local scan history from data/history.json."""
    history = load_history()
    if not history:
        console.print("\n[grey70]No previous scan history found.[/grey70]")
        return

    table = Table(
        title="[bold bright_green]Previous Scan History[/bold bright_green]",
        box=box.ROUNDED,
        border_style="bright_green",
    )
    table.add_column("Timestamp", style="grey70")
    table.add_column("Username", style="bold white")
    table.add_column("Checked", justify="right")
    table.add_column("Found", style="bright_green", justify="right")
    table.add_column("Not Found", style="grey58", justify="right")
    table.add_column("Unknown", style="yellow", justify="right")
    table.add_column("Duration", justify="right")

    for entry in history[:20]:
        table.add_row(
            str(entry.get("timestamp", "")),
            str(entry.get("username", "")),
            str(entry.get("total_checked", 0)),
            str(entry.get("found_count", 0)),
            str(entry.get("not_found_count", 0)),
            str(entry.get("unknown_count", 0)),
            f"{entry.get('duration', 0)} s",
        )

    console.print()
    console.print(table)


def manage_settings(config: AppConfig) -> None:
    """Interactive settings menu."""
    while True:
        table = Table(title="[bold bright_green]Settings[/bold bright_green]", box=box.ROUNDED, border_style="grey37")
        table.add_column("Option", style="bold bright_green")
        table.add_column("Setting", style="white")
        table.add_column("Current Value", style="cyan")

        table.add_row("1", "Max Concurrent Scans", str(config.max_concurrency))
        table.add_row("2", "Request Timeout (seconds)", str(config.timeout))
        table.add_row("3", "Results Directory", config.results_dir)
        table.add_row("4", "Show NOT FOUND in Live Table", str(config.show_not_found))
        table.add_row("5", "Show UNKNOWN in Live Table", str(config.show_unknown))
        table.add_row("6", "Enabled Categories", ", ".join(config.enabled_categories))
        table.add_row("0", "Back to Main Menu", "")

        console.print()
        console.print(table)
        choice = Prompt.ask("[bold bright_green]Select setting to modify[/bold bright_green]", default="0").strip()

        if choice == "0":
            break
        elif choice == "1":
            val = IntPrompt.ask("Enter max concurrency (1-50)", default=config.max_concurrency)
            config.max_concurrency = max(1, min(50, val))
        elif choice == "2":
            raw = Prompt.ask("Enter timeout in seconds (2-60)", default=str(config.timeout))
            try:
                config.timeout = max(2.0, min(60.0, float(raw)))
            except ValueError:
                console.print("[bold red]Invalid number.[/bold red]")
        elif choice == "3":
            new_dir = Prompt.ask("Enter results directory path", default=config.results_dir).strip()
            if new_dir:
                config.results_dir = new_dir
                config.ensure_directories()
        elif choice == "4":
            config.show_not_found = Confirm.ask("Show NOT FOUND results in live table?", default=config.show_not_found)
        elif choice == "5":
            config.show_unknown = Confirm.ask("Show UNKNOWN results in live table?", default=config.show_unknown)
        elif choice == "6":
            console.print("Available:", ", ".join(ALL_CATEGORIES))
            raw = Prompt.ask("Enter comma-separated categories to enable", default=", ".join(config.enabled_categories))
            cats = [c.strip() for c in raw.split(",") if c.strip() in ALL_CATEGORIES]
            if cats:
                config.enabled_categories = cats
            else:
                console.print("[bold red]No valid categories provided. Keeping previous.[/bold red]")

        config.save()
        console.print("[bold bright_green]Settings saved.[/bold bright_green]")


def main() -> None:
    """Entry point for UserScope CLI."""
    parser = argparse.ArgumentParser(
        description="UserScope - Username Intelligence & OSINT Tool by Rayan Marshan"
    )
    parser.add_argument("-u", "--username", help="Target username to scan immediately")
    parser.add_argument(
        "-e",
        "--export",
        choices=["json", "txt", "html"],
        help="Automatically export report in the specified format",
    )
    args = parser.parse_args()

    config = AppConfig.load()
    last_report: Optional[ScanReport] = None

    if args.username:
        show_banner()
        valid, err = validate_username(args.username)
        if not valid:
            console.print(f"[bold red]Invalid username:[/bold red] {err}")
            sys.exit(1)
        platforms = filter_platforms(
            categories=config.enabled_categories,
            disabled_names=config.disabled_platforms,
        )
        last_report = execute_scan(args.username, platforms, config)
        if last_report and args.export:
            if args.export == "json":
                console.print(f"[bright_green]Saved:[/bright_green] {export_json(last_report, config.results_dir)}")
            elif args.export == "txt":
                console.print(f"[bright_green]Saved:[/bright_green] {export_txt(last_report, config.results_dir)}")
            elif args.export == "html":
                console.print(f"[bright_green]Saved:[/bright_green] {export_html(last_report, config.results_dir)}")
        return

    show_banner()
    while True:
        choice = show_main_menu()
        if choice == "1":
            username = prompt_username()
            if username:
                platforms = filter_platforms(
                    categories=config.enabled_categories,
                    disabled_names=config.disabled_platforms,
                )
                report = execute_scan(username, platforms, config)
                if report:
                    last_report = report
                    if Confirm.ask("\n[bold bright_green]Export this report now?[/bold bright_green]", default=False):
                        handle_export(last_report, config)
        elif choice == "2":
            platforms = select_platforms_interactive()
            if platforms:
                username = prompt_username()
                if username:
                    report = execute_scan(username, platforms, config)
                    if report:
                        last_report = report
                        if Confirm.ask("\n[bold bright_green]Export this report now?[/bold bright_green]", default=False):
                            handle_export(last_report, config)
            else:
                console.print("[bold yellow]No matching platforms selected.[/bold yellow]")
        elif choice == "3":
            view_supported_platforms()
        elif choice == "4":
            view_previous_results()
        elif choice == "5":
            handle_export(last_report, config)
        elif choice == "6":
            manage_settings(config)
        elif choice == "0":
            console.print("\n[bold bright_green]Exiting UserScope. Stay ethical.[/bold bright_green]")
            break
        else:
            console.print("[bold red]Invalid option. Please choose 0-6.[/bold red]")


if __name__ == "__main__":
    main()
