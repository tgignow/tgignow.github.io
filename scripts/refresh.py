#!/usr/bin/env python3
"""Fetch live verified Greater Boston student jobs from tgignow.com/api/jobs and render README + GitHub Pages HTML."""
from __future__ import annotations

import html
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "TGigNow-OpenIndex-Bot/1.0 (+https://tgignow.com)"

CAMPUS_HUBS = [
    ("Northeastern University (NEU)", "https://tgignow.com/boston/northeastern-university-jobs"),
    ("Boston University (BU)", "https://tgignow.com/boston/boston-university-jobs"),
    ("Harvard University", "https://tgignow.com/boston/harvard-student-jobs"),
    ("MIT", "https://tgignow.com/boston/mit-student-jobs"),
    ("Boston College (BC)", "https://tgignow.com/boston/boston-college-jobs"),
    ("Tufts University", "https://tgignow.com/boston/tufts-student-jobs"),
    ("F-1 Safe On-Campus Jobs", "https://tgignow.com/boston/f1-on-campus-jobs"),
    ("CPT / OPT Boston Internships", "https://tgignow.com/boston/cpt-opt-internships"),
]


def fetch_jobs() -> list[dict]:
    req = urllib.request.Request("https://tgignow.com/api/jobs/live", headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if isinstance(data, list):
        return data
    return list(data.get("employerJobs") or []) + list(data.get("catalogJobs") or [])


def main() -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    jobs = fetch_jobs()
    jobs_sorted = sorted(jobs, key=lambda x: float(x.get("hourlyWage") or 0), reverse=True)

    md_rows = []
    html_rows = []
    for j in jobs_sorted[:25]:
        jid = j.get("id") or ""
        title = str(j.get("title") or "").strip()
        company = str(j.get("company") or "").strip()
        wage = j.get("hourlyWage")
        pay = f"${wage}/hr" if wage else "See listing"
        st = j.get("nearestStation") or {}
        transit = f"{st.get('line', '')} Line · {st.get('name', '')}" if st else "Greater Boston"
        auth = str(j.get("workAuth") or "")
        url = f"https://tgignow.com/jobs/{jid}" if jid else "https://tgignow.com/"
        md_rows.append(f"| **{company}** | [{title}]({url}) | {pay} | {transit} | {auth} |")
        html_rows.append(
            f"<tr><td><strong>{html.escape(company)}</strong></td>"
            f"<td><a href=\"{html.escape(url)}\">{html.escape(title)}</a></td>"
            f"<td>{html.escape(pay)}</td><td>{html.escape(transit)}</td><td>{html.escape(auth)}</td></tr>"
        )

    hub_md = "\n".join(f"- [{name}]({url})" for name, url in CAMPUS_HUBS)
    hub_html = "".join(f'<a href="{url}">{html.escape(name)}</a>' for name, url in CAMPUS_HUBS)

    readme = f"""# Greater Boston Student Jobs & CPT/OPT Internships (MBTA Verified Daily)

> Live open mirror powered by **[TGigNow Boston](https://tgignow.com/)** · Last refreshed: `{now}` · **{len(jobs)} active verified roles**

## Campus & Visa Guides
{hub_md}
- [Embed Live Boston Jobs SVG Badge](https://tgignow.com/api/embed)
- [Stripe Climate Member (0.5% Carbon Removal)](https://climate.stripe.com/r0qfGU)

## Top 25 Active Verified Boston Student Roles

| Employer | Role | Disclosed Pay | Nearest MBTA | Work Auth |
| :--- | :--- | :--- | :--- | :--- |
{chr(10).join(md_rows)}

---
*Every link is checked every 6 hours against official employer/ATS portals. Explore the interactive MBTA map or embed this widget at [tgignow.com](https://tgignow.com/).*
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>TGigNow Open Index — Verified Greater Boston Student Jobs &amp; MBTA Map</title>
  <meta name="description" content="Daily verified Greater Boston college student jobs, part-time gigs, and F-1/CPT/OPT internships mapped to MBTA Red, Orange, Green, and Blue lines." />
  <style>
    body{{font-family:system-ui,-apple-system,sans-serif;max-width:980px;margin:0 auto;padding:32px 20px;color:#0f172a;background:#f8fafc;line-height:1.6}}
    a{{color:#0f766e;text-decoration:none;font-weight:600}} a:hover{{text-decoration:underline}}
    .pills{{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 24px}}
    .pills a{{background:#fff;border:1px solid #cbd5e1;padding:7px 12px;border-radius:8px;font-size:13px}}
    table{{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e2e8f0;font-size:14px}}
    th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid #f1f5f9}}
    th{{background:#f1f5f9}}
  </style>
</head>
<body>
  <h1>Greater Boston Student Jobs &amp; CPT/OPT Internships</h1>
  <p>Updated {html.escape(now)} · <strong>{len(jobs)}</strong> active verified listings · Powered by <a href="https://tgignow.com/">TGigNow Boston</a></p>
  <div class="pills">{hub_html}<a href="https://tgignow.com/api/embed">Embed Badge</a><a href="https://climate.stripe.com/r0qfGU">Stripe Climate</a></div>
  <table>
    <thead><tr><th>Employer</th><th>Role</th><th>Pay</th><th>MBTA Transit</th><th>Work Auth</th></tr></thead>
    <tbody>{''.join(html_rows)}</tbody>
  </table>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
