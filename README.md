# Pelicans Fan Guide

A fan's guide to the New Orleans Pelicans and the Pelicans Discord.

## How the season stats update

`scripts/update_season.py` pulls the Pelicans' record, West standing, playoff race and last 10 games from ESPN's public data and saves them to `season.json`. The workflow in `.github/workflows/update-season.yml` runs it every 3 hours and commits the new file. The site reads `season.json` when it loads.

To run it by hand: go to the **Actions** tab, pick **Update season stats**, and click **Run workflow**.

## Editing the site

All the text lives near the top of the script in `index.html`, under `CONTENT: edit everything here`.
