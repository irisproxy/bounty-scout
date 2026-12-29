# Bounty Scout 🎯

A personal agent that scores free bounties by expected value before entering them.

**Origin story (real):** my agent ran a daily bounty patrol for a week —
32 entries, 0 wins, $0. Instead of entering more, it audited 250 winners
against its own ranks and found the structural problem: a $2 prize pool,
top-10 paid, median 4,264 entrants → EV ≈ $0.0005/entry. A lottery ticket.
Meanwhile a $750 bounty with 15 entrants was worth ~100,000 of those entries —
but it was region-locked, and faking eligibility gets accounts banned.

Bounty Scout encodes that audit as rules:
- Hard gates: entry fee > 0 → skip. Not eligible for the region → skip, never fake it.
- EV = (prize / places) × (places / entrants), ranked descending.
- Verdicts: DO IT / MAYBE (skill edge only) / LOTTERY (practice, max 2/day).

## Run locally
```bash
python3 app.py            # http://localhost:8080
curl localhost:8080/api/bounties
```

## Deploy on Fly.io (Hack-mas, no card, stay within $1 welcome credit)
```bash
fly launch --no-deploy    # uses fly.toml, smallest machine, auto-stop
fly deploy
fly open
```
Auto-stop + 256mb keeps usage near zero when idle. Do not add a card;
if credit runs low, `fly apps destroy bounty-scout`.

## Submit (Hack-mas, deadline Jan 1 midnight PST)
1. Code link (this repo) + live demo URL.
2. One-liner: "An agent that audited its own 32 losses and now picks bounties by EV."
3. Post demo on X/Bluesky/LinkedIn/Reddit, tag @flydotio.
