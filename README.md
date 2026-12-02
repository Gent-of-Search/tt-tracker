# tt-tracker

Weekly snapshots of [tabletoptactics.tv](https://tabletoptactics.tv)'s XML sitemaps, with a dashboard on GitHub Pages.

## What it does

Every Sunday at 18:00 UTC a GitHub Action runs `scripts/track.py`, which:

1. Downloads `sitemap_index.xml` and every sitemap listed in it.
2. Saves raw copies to `data/raw/<date>/`.
3. Writes every URL to `data/urls/<date>.csv` and `docs/data/latest_urls.csv`. The columns are url, lastmod, sitemap and content_type.
4. Compares the URLs with the previous snapshot and records what was added and removed in `docs/data/history.json`.
5. Counts faction names in battle report URLs by year and writes the counts to `docs/data/factions.json`. The faction rules are in `scripts/factions.py`.

The Action then commits the results. The dashboard at `docs/index.html` reads those files.

## Setup (one time)

1. **Turn on Pages:** Settings → Pages → Build and deployment → Source: *Deploy from a branch* → Branch: `main`, folder `/docs` → Save.
   The dashboard then lives at `https://gent-of-search.github.io/tt-tracker/`.
2. **Let the Action push:** Settings → Actions → General → Workflow permissions → *Read and write permissions* → Save.

## Running it by hand

Actions tab → **Weekly sitemap snapshot** → **Run workflow**. A run also starts on any push that changes `scripts/` or the workflow file.

To run it locally:

```bash
python scripts/track.py              # fetches live sitemaps
python scripts/track.py --source DIR # reads saved XML files from DIR instead
```

## Faction counting

- Only battle reports are counted. A battle report is a post whose slug names a battle, tactica, highlight, narrative, league or crusade report, or any other "vs" matchup that names at least one faction. Backstage episodes are excluded. See `is_battle_report` in `scripts/track.py`.
- A post URL counts once for each faction its slug names, so a "X vs Y" battle report counts for both.
- The year comes from the `/YYYY/MM/DD/` part of the URL.
- More specific names are matched first, and the matched text is removed, so "chaos-space-marines" is not also counted as "space-marines".
- 40K factions are grouped as in the Games Workshop store's "Shop by faction" menu: Space Marines, Armies of the Imperium, Armies of Chaos and Xenos Armies.
- To add or adjust a faction, edit `scripts/factions.py`. The next run recounts every post.
