# Data-Driven Football — Shot vs. Pass Analysis

## What is this project about?

The central question of this project is simple but non-trivial:

> **When a player has the ball in the wide channels inside the penalty area — is it better to shoot or to pass?**

To answer it, we use publicly available StatsBomb event data and calculate the **expected goal value** of both options, then compare them on equal footing.

---

## The Research Question

When a player receives the ball in the dangerous wide channels (see pitch diagram below), they typically have two constructive options:

1. **Shoot directly** from that position.
2. **Pass** (e.g. a cutback or cross) to a teammate, who then shoots.

Shooting from a wide angle produces a low xG. But passing might create a much higher-quality chance — the question is whether it happens often enough to outweigh the direct shot.

### How we compare them

- **Direct shot**: take the average xG of all shots taken directly from the zone.
- **Pass → Shot**: take the average xG of shots that followed a pass from the zone *within the same possession*, then multiply by the probability that a pass from the zone actually leads to a shot at all.

```
Effective xG (pass) = avg_xG(shot after pass) × P(shot | pass from zone)
```

If `Effective xG (pass) > avg xG (direct shot)` → passing is the better decision.

---

## The Zone — Where on the Pitch?

The analysis focuses on two symmetric **wide channels inside the penalty area**, just outside the 6-yard box. These are the prime cutback zones.

StatsBomb uses a **120 × 80** coordinate system (x = length, y = width).

```
        x=102          x=114  x=120
         |               |      |
y= 0 ----+---------------+------+---- (touchline)
         |               |      |
y=18 ----+           +---+------+---- (top of penalty area)
         |           |   |######|
         |  PENALTY  |   |#ZONE#+
y=30 ----+   AREA    |   |######+---- (top of 6-yard box)
         |           |   |      |
y=36 ----+           |   +======+---- GOAL (top post)
         |           |   |      |
         |           |   | GOAL |
         |           |   |      |
y=44 ----+           |   +======+---- GOAL (bottom post)
         |           |   |      |
y=50 ----+           |   |######+---- (bottom of 6-yard box)
         |           |   |#ZONE#+
y=62 ----+           +---+######+---- (bottom of penalty area)
         |               |      |
y=80 ----+---------------+------+---- (touchline)
```

| Zone   | x range  | y range | Description                  |
|--------|----------|---------|------------------------------|
| Zone 1 | 114–120  | 18–30   | Wide channel — left side     |
| Zone 2 | 114–120  | 50–62   | Wide channel — right side    |

These zones are ideal for **cutbacks** — passes pulled back from the byline towards arriving runners.

Reference: [Developing New Metrics: Cutbacks — Analytics FC](https://analyticsfc.co.uk/blog/2021/04/28/developing-new-metrics-cutbacks/)

---

## Data Source

Data comes from the **StatsBomb Open Data** repository:
[github.com/statsbomb/open-data](https://github.com/statsbomb/open-data)

Leagues analysed:

| League           | Competition ID | Seasons        |
|------------------|----------------|----------------|
| La Liga          | 11             | 90 (20/21), 42 (19/20)    |
| Ligue 1          | 7              | 235 (22/23), 108 (21/22)  |
| Premier League   | 2              | 27 (15/16)                |
| Serie A          | 12             | 27 (15/16)                |

---

## Pipeline

```
StatsBomb JSON files
        │
        ▼
[1] extract_shots_and_passes_possesion_based.py
        │  Reads match + event JSONs
        │  Filters events in the target zones
        │  Links passes → shots within same possession
        │  Outputs: NDJSON file (one event per line)
        │
        ▼
[2] Load to staging table (stg.events)
        │  Raw JSONB rows
        │
        ▼
[3] Transform into public.events
        │  Typed columns: xG, coordinates, timestamps, etc.
        │  Event types: Pass | Shot_direct_from_zone | Shot_after_pass_from_zone
        │
        ▼
[4] SQL analysis
        │  avg(xG) per event type
        │  shot rate after zone passes
        │  Effective xG comparison
```

---

## Event Types

The pipeline produces three types of events:

| Event type                   | Meaning                                                                          |
|------------------------------|----------------------------------------------------------------------------------|
| `Pass`                       | A pass made from within the zone (no shot followed in the same possession, or shot came from another possession) |
| `Shot_direct_from_zone`      | A shot taken directly from within the zone                                       |
| `Shot_after_pass_from_zone`  | A shot taken after a pass from the zone, within the same possession sequence     |

**Possession-based linking**: A possession sequence ends when the ball changes team (no time limit). A shot is linked to a zone pass only if it happens within the same possession, by the same team, after the pass index.

---

## Key Findings (so far)

Results from La Liga + Serie A combined:

| Event type                  | Avg xG  | Count |
|-----------------------------|---------|-------|
| `Shot_direct_from_zone`     | 0.0485  | 417   |
| `Shot_after_pass_from_zone` | 0.1591  | 1 140 |
| `Pass` (no shot)            | —       | 3 918 |

Shot rate after zone pass: **1 140 / 5 058 = 22.5%**

```
Effective xG (pass) = 0.1591 × 0.225 = 0.0358
Direct shot xG                        = 0.0485

0.0358 < 0.0485 → Direct shot slightly better on average
```

However, this varies significantly by team and context. Inter Milan data showed the opposite result.

---

## Database

- **Hosting**: CockroachDB (Aiven cloud)
- **Client**: DBeaver
- **Schema**: `stg.events` (raw JSONB staging) → `public.events` (typed, analysis-ready)

Key columns in `public.events`:

```sql
event_type      -- Pass | Shot_direct_from_zone | Shot_after_pass_from_zone
location_x/y    -- Position on pitch (StatsBomb 120x80 grid)
xg              -- Expected Goals value (shots only)
team, player    -- Who performed the action
play_pattern    -- Regular play / counter-attack / set piece etc.
```

---

## Limitations & Next Steps

- **Possession definition**: any change of ball ownership ends the sequence. This means rebounds and momentarily-intercepted balls are not linked.
- **No defenders considered**: future versions should weight by number of defenders between passer and goal.
- **No phase of play distinction**: counter-attacks and set-piece situations are mixed with open play.

Planned extensions:

- Split by play pattern (counter-attack vs. open play)
- Factor in the number of defenders in the penalty area
- Map optimal passing destinations (where is best to pass *to* from the zone?)
- Explore correlation between defenders in box and xG (spread defence → higher xG)

---

## Project Structure

```
DataDrivenFootball/
├── shot_vs_pass/
│   ├── statsbomb_git_shots/
│   │   ├── extract_shots_and_passes_possesion_based.py   # Main extraction script
│   │   ├── convert_matches_to_ndjson.py                  # Match data converter
│   │   ├── json_generated/                               # Output NDJSON files per league
│   │   └── test_data/                                    # Sample data for development
│   ├── _sql_ddls/                                        # Table CREATE scripts
│   ├── _sql_dmls/                                        # INSERT / COPY scripts
│   └── json_matches/                                     # Raw StatsBomb match JSONs
```
