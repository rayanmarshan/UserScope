"""
Report exporter for UserScope.
Supports exporting scan reports to JSON, TXT, and HTML formats.
"""

import html
import json
from datetime import datetime
from pathlib import Path

from scanner import STATUS_FOUND, STATUS_NOT_FOUND, ScanReport
from utils import format_duration


def _build_filepath(results_dir: str, username: str, ext: str) -> Path:
    """Generate a timestamped output file path inside results_dir."""
    out_dir = Path(results_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_user = "".join(c if c.isalnum() or c in "._-" else "_" for c in username)
    return out_dir / f"userscope_{safe_user}_{stamp}.{ext}"


def export_json(report: ScanReport, results_dir: str) -> Path:
    """Export the scan report as formatted JSON."""
    filepath = _build_filepath(results_dir, report.username, "json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(report.to_dict(), f, indent=4)
    return filepath


def export_txt(report: ScanReport, results_dir: str) -> Path:
    """Export the scan report as a clean plain-text report."""
    filepath = _build_filepath(results_dir, report.username, "txt")
    lines = [
        "=" * 72,
        "USERSCOPE - USERNAME INTELLIGENCE REPORT",
        "Discover. Search. Identify. | Developed by Rayan Marshan",
        "=" * 72,
        f"Username Searched     : {report.username}",
        f"Scan Timestamp        : {report.timestamp}",
        f"Total Platforms       : {report.total_checked}",
        f"Accounts Found        : {report.found_count}",
        f"Accounts Not Found    : {report.not_found_count}",
        f"Unknown Results       : {report.unknown_count}",
        f"Total Scan Duration   : {format_duration(report.duration)}",
        f"Scan Cancelled        : {'Yes' if report.cancelled else 'No'}",
        "=" * 72,
        "",
    ]

    for r in report.results:
        http_str = str(r.http_status) if r.http_status is not None else "N/A"
        lines.append(
            f"[{r.status:<9}] {r.platform:<18} | HTTP: {http_str:<4} | "
            f"{format_duration(r.response_time):<8} | {r.method:<15} | {r.profile_url}"
        )

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return filepath


def export_html(report: ScanReport, results_dir: str) -> Path:
    """Export the scan report as a styled dark-theme HTML report."""
    filepath = _build_filepath(results_dir, report.username, "html")
    rows_html = []
    for r in report.results:
        if r.status == STATUS_FOUND:
            badge_cls = "found"
        elif r.status == STATUS_NOT_FOUND:
            badge_cls = "not-found"
        else:
            badge_cls = "unknown"

        http_str = str(r.http_status) if r.http_status is not None else "N/A"
        url_escaped = html.escape(r.profile_url)
        rows_html.append(
            f"""
            <tr>
                <td>{html.escape(r.platform)}</td>
                <td>{html.escape(r.category)}</td>
                <td><span class="badge {badge_cls}">{html.escape(r.status)}</span></td>
                <td>{http_str}</td>
                <td>{html.escape(format_duration(r.response_time))}</td>
                <td>{html.escape(r.method)}</td>
                <td><a href="{url_escaped}" target="_blank" rel="noopener">{url_escaped}</a></td>
            </tr>
            """
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>UserScope Report - {html.escape(report.username)}</title>
<style>
  body {{ background: #0a0e12; color: #e2e8f0; font-family: 'Segoe UI', Consolas, monospace; margin: 0; padding: 24px; }}
  .container {{ max-width: 1200px; margin: 0 auto; }}
  h1 {{ color: #39ff14; margin-bottom: 4px; }}
  .subtitle {{ color: #94a3b8; margin-bottom: 20px; }}
  .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 24px; }}
  .card {{ background: #111820; border: 1px solid #1e293b; border-radius: 6px; padding: 12px 16px; }}
  .card .label {{ color: #94a3b8; font-size: 12px; text-transform: uppercase; }}
  .card .value {{ color: #39ff14; font-size: 20px; font-weight: bold; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; background: #111820; border: 1px solid #1e293b; }}
  th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid #1e293b; font-size: 13px; }}
  th {{ background: #0f172a; color: #39ff14; text-transform: uppercase; font-size: 12px; }}
  a {{ color: #38bdf8; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .badge {{ padding: 3px 8px; border-radius: 4px; font-weight: bold; font-size: 11px; }}
  .found {{ background: rgba(57, 255, 20, 0.15); color: #39ff14; border: 1px solid #39ff14; }}
  .not-found {{ background: rgba(148, 163, 184, 0.15); color: #94a3b8; border: 1px solid #475569; }}
  .unknown {{ background: rgba(250, 204, 21, 0.15); color: #facc15; border: 1px solid #eab308; }}
</style>
</head>
<body>
<div class="container">
  <h1>USERSCOPE // OSINT REPORT</h1>
  <div class="subtitle">Discover. Search. Identify. &mdash; Developed by Rayan Marshan</div>
  <div class="summary">
    <div class="card"><div class="label">Username</div><div class="value">{html.escape(report.username)}</div></div>
    <div class="card"><div class="label">Total Checked</div><div class="value">{report.total_checked}</div></div>
    <div class="card"><div class="label">Found</div><div class="value">{report.found_count}</div></div>
    <div class="card"><div class="label">Not Found</div><div class="value">{report.not_found_count}</div></div>
    <div class="card"><div class="label">Unknown</div><div class="value">{report.unknown_count}</div></div>
    <div class="card"><div class="label">Duration</div><div class="value">{html.escape(format_duration(report.duration))}</div></div>
  </div>
  <table>
    <thead>
      <tr>
        <th>Platform</th>
        <th>Category</th>
        <th>Status</th>
        <th>HTTP</th>
        <th>Response Time</th>
        <th>Method</th>
        <th>Profile URL</th>
      </tr>
    </thead>
    <tbody>
      {"".join(rows_html)}
    </tbody>
  </table>
</div>
</body>
</html>
"""
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return filepath
