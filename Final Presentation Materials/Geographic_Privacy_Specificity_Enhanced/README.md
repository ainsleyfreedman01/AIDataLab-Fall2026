# Geographic Privacy Specificity — enhanced edition

Open `us_privacy_specificity_interactive.html` in a browser after unzipping. It is self-contained and works offline: select a state, hover or click the map, and switch among three metrics. Small jurisdictions can also be selected by buttons or dropdown. The complete table updates with the metric. No server or internet connection is required.

For print: use the SVG (vector) or 4800 × 2700 PNG (300 dpi at 16 × 9 inches). The PDF contains three maps and two state data tables. State labels show one decimal place; the HTML and CSV retain greater precision. Small northeastern jurisdictions are listed separately to avoid overlapping labels.

## Metrics
- Percent specificity: mean named categories per reviewed document / 29 × 100.
- Mean count: mean number of named categories per reviewed document.
- Any PII: share of reviewed documents naming at least one tracked category.

Data are the original uploaded state-level snapshot: 205 inventoried documents, 184 reviewed, 49 of 51 jurisdictions with usable excerpts. Kansas and Nebraska are NA, not zero. State and district documents are combined; sample sizes vary. Specificity does not measure legal compliance, implementation, or protection strength. The gold Georgia outline is a local spotlight, not a separate scale.

Source: https://github.com/ainsleyfreedman01/AIDataLab-Fall2026 — PII and AI Tools/pii_and_tools_by_document.csv. The original uploaded snapshot and projected state boundaries are bundled; the script does not fetch new data.

## Reproduce
Python 3: `python -m pip install matplotlib shapely` then `python make_state_privacy_map.py`. Keep the CSV and JSON in the same folder. `original_map_script.py` is retained for reference; use the enhanced script to reproduce this package.

For public sharing, host the HTML on a static website such as GitHub Pages, test the resulting public URL, then create a QR code for your poster. The HTML has not been deployed or tested in a live browser in this environment.
