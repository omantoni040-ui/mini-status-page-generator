#!/usr/bin/env python3
"""Generate a polished static status page from a JSON config."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

STATUS_LABELS = {
    "operational": "Operational",
    "degraded": "Degraded",
    "outage": "Outage",
    "maintenance": "Maintenance",
}
STATUS_CLASSES = {
    "operational": "ok",
    "degraded": "warn",
    "outage": "bad",
    "maintenance": "warn",
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def normalize_status(status: str) -> str:
    status = status.lower().strip()
    return status if status in STATUS_LABELS else "degraded"


def overall_status(services: list[dict]) -> str:
    statuses = {normalize_status(service.get("status", "degraded")) for service in services}
    if "outage" in statuses:
        return "outage"
    if "degraded" in statuses or "maintenance" in statuses:
        return "degraded"
    return "operational"


def render_service(service: dict) -> str:
    status = normalize_status(service.get("status", "degraded"))
    label = STATUS_LABELS[status]
    css_class = STATUS_CLASSES[status]
    uptime = max(0, min(100, int(service.get("uptime", 0))))
    gradient = (
        "linear-gradient(90deg,var(--warn),var(--blue))"
        if css_class == "warn"
        else "linear-gradient(90deg,var(--bad),var(--warn))"
        if css_class == "bad"
        else "linear-gradient(90deg,var(--ok),var(--blue))"
    )
    return f"""
      <article class="card">
        <div>
          <div class="service-name">{esc(service.get('name', 'Unnamed service'))}</div>
          <div class="service-desc">{esc(service.get('description', 'No description'))}</div>
          <div class="bar"><i style="width:{uptime}%; background:{gradient}"></i></div>
        </div>
        <span class="badge {css_class}">{label}</span>
      </article>
    """


def render_incident(incident: dict) -> str:
    return f"""
      <article class="incident">
        <time>{esc(incident.get('time', 'Unknown time'))}</time>
        <h3>{esc(incident.get('title', 'Untitled incident'))}</h3>
        <p>{esc(incident.get('description', 'No details provided.'))}</p>
      </article>
    """


def render_html(config: dict) -> str:
    services = list(config.get("services", []))
    incidents = list(config.get("incidents", []))
    current_status = overall_status(services)
    status_class = STATUS_CLASSES[current_status]
    status_text = config.get("overall_message") or STATUS_LABELS[current_status]
    open_incidents = sum(
        1 for service in services if normalize_status(service.get("status", "degraded")) == "outage"
    )
    service_cards = "\n".join(render_service(service) for service in services)
    incident_cards = "\n".join(render_incident(incident) for incident in incidents)
    if not incident_cards:
        incident_cards = """
      <article class="incident">
        <time>Now</time>
        <h3>No recent incidents</h3>
        <p>Everything is running normally.</p>
      </article>
        """

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(config.get('title', 'Service Status'))}</title>
  <style>
    :root {{
      --bg: #070a12; --panel: #0f172a; --text: #e5e7eb; --muted: #94a3b8;
      --line: rgba(148, 163, 184, .22); --ok: #22c55e; --warn: #f59e0b;
      --bad: #ef4444; --blue: #38bdf8;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: var(--text); background: radial-gradient(circle at 20% 0%, rgba(56, 189, 248, .22), transparent 30%), radial-gradient(circle at 85% 8%, rgba(34, 197, 94, .16), transparent 26%), var(--bg); min-height: 100vh; }}
    .wrap {{ max-width: 1080px; margin: 0 auto; padding: 32px 18px 56px; }}
    header {{ display: grid; gap: 18px; grid-template-columns: 1fr auto; align-items: start; margin-bottom: 26px; }}
    .eyebrow {{ color: var(--blue); font-weight: 700; letter-spacing: .14em; font-size: 12px; text-transform: uppercase; }}
    h1 {{ margin: 8px 0 10px; font-size: clamp(34px, 6vw, 64px); line-height: .94; letter-spacing: -0.05em; }}
    .sub {{ color: var(--muted); max-width: 680px; font-size: 17px; line-height: 1.6; }}
    .overall {{ min-width: 230px; border: 1px solid rgba(34, 197, 94, .35); background: rgba(15, 23, 42, .82); border-radius: 24px; padding: 18px; box-shadow: 0 20px 80px rgba(0,0,0,.35); }}
    .status-pill {{ display: inline-flex; align-items: center; gap: 8px; padding: 8px 12px; border-radius: 999px; background: rgba(34, 197, 94, .12); color: #bbf7d0; font-size: 13px; font-weight: 700; }}
    .status-pill.warn {{ background: rgba(245,158,11,.14); color: #fde68a; }}
    .status-pill.bad {{ background: rgba(239,68,68,.14); color: #fecaca; }}
    .dot {{ width: 9px; height: 9px; border-radius: 99px; background: var(--ok); box-shadow: 0 0 20px var(--ok); }}
    .status-pill.warn .dot {{ background: var(--warn); box-shadow: 0 0 20px var(--warn); }}
    .status-pill.bad .dot {{ background: var(--bad); box-shadow: 0 0 20px var(--bad); }}
    .overall strong {{ display: block; font-size: 34px; margin-top: 14px; letter-spacing: -0.04em; }}
    .overall span:last-child {{ color: var(--muted); font-size: 13px; }}
    .grid {{ display: grid; gap: 14px; grid-template-columns: repeat(3, 1fr); margin: 22px 0; }}
    .metric, .card, .incident {{ border: 1px solid var(--line); background: rgba(15, 23, 42, .72); border-radius: 22px; box-shadow: 0 18px 60px rgba(0,0,0,.24); }}
    .metric {{ padding: 18px; }} .metric .label {{ color: var(--muted); font-size: 13px; }} .metric .value {{ font-size: 30px; font-weight: 800; margin-top: 8px; letter-spacing: -0.04em; }}
    .services {{ display: grid; gap: 14px; margin-top: 18px; }}
    .card {{ padding: 18px; display: grid; grid-template-columns: 1fr auto; gap: 16px; align-items: center; }}
    .service-name {{ font-size: 18px; font-weight: 800; }} .service-desc {{ color: var(--muted); margin-top: 4px; font-size: 14px; }}
    .badge {{ border-radius: 999px; padding: 8px 12px; font-weight: 800; font-size: 13px; }}
    .badge.ok {{ background: rgba(34,197,94,.13); color: #bbf7d0; }} .badge.warn {{ background: rgba(245,158,11,.14); color: #fde68a; }} .badge.bad {{ background: rgba(239,68,68,.14); color: #fecaca; }}
    .bar {{ height: 9px; background: rgba(148,163,184,.16); border-radius: 99px; overflow: hidden; margin-top: 12px; }} .bar > i {{ display:block; height:100%; border-radius: 99px; }}
    .section-title {{ margin: 30px 0 12px; display:flex; align-items:end; justify-content:space-between; gap: 14px; }}
    .section-title h2 {{ margin:0; font-size: 24px; letter-spacing: -0.03em; }} .section-title p {{ margin:0; color: var(--muted); font-size: 13px; }}
    .incident {{ padding: 18px; margin-top: 12px; }} .incident time {{ color: var(--muted); font-size: 13px; }} .incident h3 {{ margin: 8px 0 8px; }} .incident p {{ color: var(--muted); margin: 0; line-height: 1.55; }}
    footer {{ color: var(--muted); font-size: 13px; margin-top: 28px; }}
    @media (max-width: 780px) {{ header, .grid, .card {{ grid-template-columns: 1fr; }} .overall {{ min-width: 0; }} }}
  </style>
</head>
<body>
  <main class="wrap">
    <header>
      <div>
        <div class="eyebrow">Generated Status Page</div>
        <h1>{esc(config.get('title', 'Service Status'))}</h1>
        <p class="sub">{esc(config.get('subtitle', 'A static status page generated from JSON.'))}</p>
      </div>
      <aside class="overall">
        <span class="status-pill {status_class}"><i class="dot"></i>{esc(status_text)}</span>
        <strong>{esc(config.get('uptime_30d', 'N/A'))}</strong>
        <span>30-day uptime</span>
      </aside>
    </header>
    <section class="grid">
      <div class="metric"><div class="label">Services</div><div class="value">{len(services)}</div></div>
      <div class="metric"><div class="label">Open incidents</div><div class="value">{open_incidents}</div></div>
      <div class="metric"><div class="label">Avg latency</div><div class="value">{esc(config.get('avg_latency', 'N/A'))}</div></div>
    </section>
    <div class="section-title"><h2>Service health</h2><p>Last checked {esc(config.get('last_checked', 'recently'))}</p></div>
    <section class="services">{service_cards}</section>
    <div class="section-title"><h2>Recent incidents</h2><p>Generated from config</p></div>
    {incident_cards}
    <footer>Generated by Mini Status Page Generator.</footer>
  </main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a static status page from JSON")
    parser.add_argument("--config", default="status.example.json", help="Input JSON config")
    parser.add_argument("--out", default="public/status.html", help="Output HTML path")
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_html(config), encoding="utf-8")
    print(f"Generated {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
