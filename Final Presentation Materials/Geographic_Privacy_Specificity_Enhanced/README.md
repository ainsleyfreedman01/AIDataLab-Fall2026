# Geographic Privacy Specificity — enhanced edition

Open `us_privacy_specificity_interactive.html` in a browser after unzipping. It is self-contained and works offline: select a state, hover or click the map, and switch among three metrics. Small jurisdictions can also be selected by buttons or dropdown. The complete table updates with the metric. No server or internet connection is required.

On phones, the selectors stack and state details appear below the full-width map. State abbreviations and map values use separate, centered lines positioned at the area centroid of each state's largest polygon (falling back to an interior point if the centroid is outside). Labels are fitted to the boundary and omitted when they cannot fit legibly; all jurisdictions remain available through the selector, map interactions, and table. Hawaii is shown in a labeled, enlarged inset. Missing-data values in the interactive page display as `N/A`. Map values use one decimal place; details and the table retain two. Label colors adapt to the state's fill for contrast.

For print: use the SVG (vector) or 4800 × 2700 PNG (300 dpi at 16 × 9 inches). The PDF contains three maps and two state data tables. State labels show one decimal place; the HTML and CSV retain greater precision. Small northeastern jurisdictions are listed separately to avoid overlapping labels.

## Metrics

Hawaii's interactive inset uses a dark coastline for visibility on light fills, with its name and selected value outside the islands and connected by a leader line. Its fill still uses the same data scale as other states.

Selecting a jurisdiction highlights it on the map. On smaller screens, tapping a state, using a small-jurisdiction button, or changing the state selector also scrolls to the updated details. Use "Back to map" to return. Desktop hover previews do not trigger scrolling.

The all-jurisdictions table has sortable column-header buttons for state, reviewed-document count, and the selected metric. Press a heading again to reverse its order. Metric N/A entries remain last; numerical ties use alphabetical state order. Sorting is preserved when switching metrics.

A short explanation below the selectors updates with the selected metric. Expand "What do the three metrics mean?" for all definitions, calculation examples, and interpretation caveats.

- Percent specificity: mean named categories per reviewed document / 29 × 100.
- Mean count: mean number of named categories per reviewed document.
- Any PII: share of reviewed documents naming at least one tracked category.

Data are the original uploaded state-level snapshot: 205 inventoried documents, 184 reviewed, 49 of 51 jurisdictions with usable excerpts. Kansas and Nebraska are NA, not zero. State and district documents are combined; sample sizes vary. Specificity does not measure legal compliance, implementation, or protection strength. The gold Georgia outline is a local spotlight, not a separate scale.

Source: https://github.com/ainsleyfreedman01/AIDataLab-Fall2026 — PII and AI Tools/pii_and_tools_by_document.csv. The original uploaded snapshot and projected state boundaries are bundled; the script does not fetch new data.

## Reproduce
Python 3: `python -m pip install matplotlib shapely` then `python make_state_privacy_map.py`. Keep the CSV and JSON in the same folder. `original_map_script.py` is retained for reference; use the enhanced script to reproduce this package.

Keep `privacy_explorer_template.html` alongside the generator when rebuilding. It supplies the responsive layout and interactions; the generated interactive HTML embeds everything and does not need the template to open.

The source-linked version, `us_privacy_specificity_interactive (1).html`, uses the same responsive layout, fitted labels, Hawaii outline/external label, N/A formatting, mobile selection navigation, sortable columns, and metric explanations. Rebuilding also updates that version when present, preserving its embedded metric data and policy-document index, source links, and policy-level filter.

For public sharing, host the HTML on a static website such as GitHub Pages, test the resulting public URL, then create a QR code for your poster. Local browser checks do not replace testing the deployed URL.

## GitHub Pages

The [Pages workflow](../../.github/workflows/pages.yml) publishes the source-linked version as the website's `index.html`. Only that standalone HTML is included in the deployment; PDF links continue to open the reviewed excerpts on GitHub.

Public URL: https://ainsleyfreedman01.github.io/AIDataLab-Fall2026/

GitHub Pages must use **GitHub Actions** as its deployment source in the repository's Settings > Pages. Pushing changes to the source-linked HTML on `main` automatically redeploys the site. The workflow can also be run manually from Actions.
