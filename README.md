# README

## Running

Requires Python 3 or a way to serve a basic html page locally, a web browser, and an internet connection (D3 v7 is loaded from d3js.org). Or, you can simply view it on [GitHub Pages](https://mtgambeloak.github.io/dataviz-a3/)!

From the folder containing this README:

    python3 -m http.server 8000

Then open:

- Visualization 1: http://localhost:8000/v1/
- Visualization 2: http://localhost:8000/v2/

Opening the HTML files directly will not load the data.

## Contents

| Path | Description |
| --- | --- |
| `v1/index.html` | Visualization 1 |
| `v2/index.html` | Visualization 2 |
| `trends_common_2023-11.csv` | Data for visualization 1 |
| `data/topics_2025.csv` | Visualization 2: topics and their categories |
| `data/edges_2025.csv` | Visualization 2: monthly links between topics |
| `data/activity_2025.csv` | Visualization 2: monthly activity per topic |
| `process_year.py` | Builds the visualization 2 data from Wikipedia Clickstream |

## Regenerating the data (optional)

The final data is already included.

    python3 process_year.py 2025

This downloads 12 monthly English Wikipedia Clickstream dumps (about 6 GB) from
https://dumps.wikimedia.org/other/clickstream/ and rewrites the three CSV files in `data/`.
