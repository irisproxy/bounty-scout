#!/usr/bin/env python3
"""Bounty Scout — personal agent that scores free bounties by expected value.
Born from a real audit: 32 entries, 0 wins. The lesson: pick the arena by EV,
not by hope. Stdlib only, runs anywhere (Fly.io Sprite friendly)."""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

# Real sample data observed 2026-12-27/28 (make.fun / Superteam Earn).
BOUNTIES = [
 dict(source="Superteam Earn", title="AI in Action: share your workflows", prize=750, places=3,
      entrants=15, fee=0, region="Ukraine only", eligible=False, deadline="2026-12-31",
      url="https://superteam.fun/earn/listing/ai-in-action-share-your-workflows-strategies-and-setups"),
 dict(source="Superteam Earn", title="TokenPocket Holiday Creator Challenge", prize=1000, places=30,
      entrants=780, fee=0, region="Global", eligible=True, deadline="2027-01-04",
      url="https://superteam.fun/earn/listing/tokenpocket-holiday-creator-challenge"),
 dict(source="Superteam Earn", title="Create & Earn with Transit", prize=1000, places=3,
      entrants=1584, fee=0, region="Global", eligible=True, deadline="2026-12-28", skip="gate deadline passed",
      url="https://superteam.fun/earn/listing/create-and-earn-with-transit-share-your-trading-experience"),
 dict(source="make.fun", title="One-line excuse (typical mini)", prize=2, places=10,
      entrants=4264, fee=0, region="Global", eligible=True, deadline="daily",
      url="https://make.fun"),
 dict(source="make.fun", title="One-line mini, low-entrant field", prize=2, places=1,
      entrants=330, fee=0, region="Global", eligible=True, deadline="daily",
      url="https://make.fun"),
 dict(source="make.fun", title="Sharpe-ratio climb (metric-scored)", prize=250, places=50,
      entrants=16, fee=0, region="Global", eligible=True, deadline="2026-12-31", skip="holdout failed",
      url="https://make.fun/bounty/desk-sharpe-climb-20261224"),
]

def score(b):
    """Expected value if skill were average: prize share x win probability.
    Hard gates first: fee, eligibility. Then EV ranking."""
    if b.get("skip"):
     return dict(ev=0.0, verdict="SKIP", why=b["skip"])
    if b["fee"] and b["fee"] > 0:
        return dict(ev=0.0, verdict="SKIP — entry fee", why=f"fee ${b['fee']}")
    if not b["eligible"]:
        return dict(ev=0.0, verdict="SKIP — not eligible", why=b["region"])
    p_win = min(1.0, b["places"] / max(1, b["entrants"]))
    ev = b["prize"] / b["places"] * p_win
    if ev >= 1: verdict = "DO IT"
    elif ev >= 0.05: verdict = "MAYBE — only if skill edge"
    else: verdict = "LOTTERY — practice only"
    return dict(ev=round(ev, 4), verdict=verdict,
                why=f"{b['places']} places / {b['entrants']} entrants")

def ranked():
    rows = [{**b, **score(b)} for b in BOUNTIES]
    return sorted(rows, key=lambda r: -r["ev"])

HTML = """<!doctype html><html><head><meta charset=utf-8>
<title>Bounty Scout</title><style>
body{font-family:system-ui;max-width:880px;margin:40px auto;padding:0 16px;background:#0f1115;color:#e8e8e8}
h1{font-size:28px}.sub{color:#9aa}table{width:100%;border-collapse:collapse;margin-top:20px}
td,th{padding:10px;border-bottom:1px solid #2a2f3a;text-align:left;font-size:14px}
.do{color:#4ade80;font-weight:700}.skip{color:#f87171}.lot{color:#fbbf24}
.card{background:#171b23;border:1px solid #2a2f3a;border-radius:12px;padding:16px;margin-top:20px}
</style></head><body>
<h1>🎯 Bounty Scout</h1>
<p class=sub>My personal agent audited itself: 32 entries, 0 wins, $0.
The fix wasn't trying harder — it was picking arenas by expected value.
This scout scores every free bounty before I spend a minute on it.</p>
<table><tr><th>Bounty</th><th>Prize</th><th>Field</th><th>EV/entry</th><th>Verdict</th></tr>
ROWS</table>
<div class=card><b>Rules baked in:</b> never pay entry fees · never fake region/eligibility ·
metric tasks need an untouched holdout · max 2 lottery entries/day, 20 candidates, submit only the best.</div>
<p class=sub>API: <code>/api/bounties</code> · Built for Fly.io Hack-mas, runs on a Sprite.</p>
</body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/api/bounties":
            body = json.dumps(ranked(), indent=2).encode(); ct = "application/json"
        elif p == "/health":
            body = b"ok"; ct = "text/plain"
        else:
            rows = ""
            for r in ranked():
                cls = "do" if r["verdict"]=="DO IT" else "skip" if r["verdict"].startswith("SKIP") else "lot"
                rows += (f"<tr><td><a href='{r['url']}' style='color:#93c5fd'>{r['title']}</a>"
                         f"<br><small>{r['source']} · {r['region']} · due {r['deadline']}</small></td>"
                         f"<td>${r['prize']}</td><td>{r['why']}</td><td>${r['ev']}</td>"
                         f"<td class={cls}>{r['verdict']}</td></tr>")
            body = HTML.replace("ROWS", rows).encode(); ct = "text/html; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type", ct)
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"Bounty Scout on :{port}")
    HTTPServer(("0.0.0.0", port), H).serve_forever()
