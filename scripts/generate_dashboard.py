"""Aggregate JUnit XML and Cobertura coverage XML into an HTML QA dashboard."""

from __future__ import annotations

import argparse
import html
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


def parse_junit_files(input_dir: Path) -> list[dict]:
    """Parse all junit-*.xml files under input_dir."""
    suites: list[dict] = []
    for xml_path in sorted(input_dir.rglob("junit*.xml")):
        tree = ET.parse(xml_path)
        root = tree.getroot()
        elements = root.findall(".//testsuite") if root.tag == "testsuites" else [root]
        total = passed = failures = errors = skipped = 0
        duration = 0.0
        for suite in elements:
            t = int(suite.attrib.get("tests", 0))
            f = int(suite.attrib.get("failures", 0))
            e = int(suite.attrib.get("errors", 0))
            s = int(suite.attrib.get("skipped", 0))
            d = float(suite.attrib.get("time", 0.0))
            total += t
            failures += f
            errors += e
            skipped += s
            passed += max(t - f - e - s, 0)
            duration += d
        pass_rate = round((passed / total) * 100, 1) if total else 0.0
        suites.append(
            {
                "name": xml_path.stem.replace("junit-", "").upper(),
                "tests": total,
                "passed": passed,
                "failures": failures + errors,
                "skipped": skipped,
                "duration": round(duration, 2),
                "pass_rate": pass_rate,
            }
        )
    return suites


def parse_coverage(input_dir: Path) -> float | None:
    """Read overall line-rate percentage from coverage.xml if present."""
    for cov_path in sorted(input_dir.rglob("coverage*.xml")):
        root = ET.parse(cov_path).getroot()
        line_rate = root.attrib.get("line-rate")
        if line_rate is not None:
            return round(float(line_rate) * 100.0, 1)
    return None


def render_dashboard(suites: list[dict], coverage_pct: float | None) -> tuple[str, str]:
    """Build both standalone HTML dashboard and Markdown step summary."""
    total_tests = sum(s["tests"] for s in suites)
    total_passed = sum(s["passed"] for s in suites)
    total_failed = sum(s["failures"] for s in suites)
    total_time = round(sum(s["duration"] for s in suites), 2)
    overall_rate = round((total_passed / total_tests) * 100, 1) if total_tests else 0.0
    cov_text = f"{coverage_pct:.1f}%" if coverage_pct is not None else "N/A"
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    rows_html = "\n".join(
        f"<tr><td>{html.escape(s['name'])}</td><td>{s['tests']}</td><td>{s['passed']}</td>"
        f"<td>{s['failures']}</td><td>{s['skipped']}</td><td>{s['pass_rate']}%</td><td>{s['duration']}s</td></tr>"
        for s in suites
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>ShopCart QA Campaign Dashboard</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 2rem; background: #f8fafc; color: #0f172a; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
    .card {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 1rem; }}
    .val {{ font-size: 1.8rem; font-weight: 700; color: #2563eb; }}
    table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; overflow: hidden; }}
    th, td {{ padding: 0.75rem 1rem; border-bottom: 1px solid #e2e8f0; text-align: left; }}
    th {{ background: #0f172a; color: #fff; }}
  </style>
</head>
<body>
  <h1>ShopCart Automated QA Dashboard</h1>
  <p>Generated: {now_str}</p>
  <div class="cards">
    <div class="card"><div>Total Tests</div><div class="val">{total_tests}</div></div>
    <div class="card"><div>Pass Rate</div><div class="val">{overall_rate}%</div></div>
    <div class="card"><div>Code Coverage</div><div class="val">{cov_text}</div></div>
    <div class="card"><div>Total Duration</div><div class="val">{total_time}s</div></div>
    <div class="card"><div>Failures</div><div class="val">{total_failed}</div></div>
  </div>
  <table>
    <thead>
      <tr><th>Suite</th><th>Tests</th><th>Passed</th><th>Failed</th><th>Skipped</th><th>Pass Rate</th><th>Duration</th></tr>
    </thead>
    <tbody>{rows_html}</tbody>
  </table>
</body>
</html>"""

    md_lines = [
        "## ShopCart QA Dashboard",
        f"- **Total Tests:** {total_tests} | **Pass Rate:** {overall_rate}% | **Code Coverage:** {cov_text} | **Duration:** {total_time}s",
        "",
        "| Suite | Tests | Passed | Failed | Skipped | Pass Rate | Duration |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for s in suites:
        md_lines.append(
            f"| {s['name']} | {s['tests']} | {s['passed']} | {s['failures']} | {s['skipped']} | {s['pass_rate']}% | {s['duration']}s |"
        )
    return html_doc, "\n".join(md_lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-html", type=Path, required=True)
    parser.add_argument("--summary-md", type=Path, required=False)
    args = parser.parse_args()

    suites = parse_junit_files(args.input_dir)
    coverage_pct = parse_coverage(args.input_dir)
    html_doc, md_doc = render_dashboard(suites, coverage_pct)

    args.output_html.parent.mkdir(parents=True, exist_ok=True)
    args.output_html.write_text(html_doc, encoding="utf-8")
    if args.summary_md:
        args.summary_md.parent.mkdir(parents=True, exist_ok=True)
        with args.summary_md.open("a", encoding="utf-8") as fh:
            fh.write(md_doc)


if __name__ == "__main__":
    main()
