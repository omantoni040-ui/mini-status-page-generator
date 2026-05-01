# Mini Status Page Generator

Generate a polished static status page from a simple JSON file.

This is useful for small VPS operators, SaaS builders, reseller dashboards, API projects, workers, domains, and personal infrastructure pages that need a clean public status page without a database.

## Features

- JSON-driven service list
- operational / degraded / outage / maintenance states
- 30-day uptime summary
- latency summary
- incident history
- responsive dark UI
- single static HTML output
- dependency-free Python
- GitHub Actions smoke test

## Quick start

```bash
python3 statusgen.py --config status.example.json --out public/status.html
```

Preview locally:

```bash
python3 -m http.server 8000 -d public
```

Open:

```text
http://localhost:8000/status.html
```

## Example config

```json
{
  "title": "Jerr Cloud Status",
  "overall_message": "All systems operational",
  "uptime_30d": "99.98%",
  "services": [
    {
      "name": "Main Website",
      "description": "Landing page and public web routes",
      "status": "operational",
      "uptime": 99
    }
  ]
}
```

## Status values

Supported service status values:

- `operational`
- `degraded`
- `outage`
- `maintenance`

## Deploy idea

The generated `public/status.html` can be published with GitHub Pages, Cloudflare Pages, Netlify, Nginx, or any static file server.

## Safety model

The generator is local and read-only except for writing the output HTML file. It does not connect to production services or modify infrastructure.
