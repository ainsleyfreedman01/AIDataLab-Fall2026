# Geographic Distribution of K–12 AI Privacy Specificity

These materials visualize the average number of explicitly named PII categories in K–12 AI policy privacy excerpts by state.

## Files
- `us_privacy_specificity_percent.png`: state-level percentage map, ready for slides.
- `us_privacy_specificity_average_count.png`: state-level average count map.
- `us_privacy_specificity_report.pdf`: two-page percentage map and state-by-state table.
- `us_privacy_specificity_interactive.html`: hover map; download and open it in a browser (GitHub does not run HTML on its website).
- `state_privacy_percentages.csv`: state-level summaries and sample counts.
- `make_state_privacy_map.py`: original map-generation script.

## Methodology
Percentage = average number of PII categories named per analyzable document in the state / 29 tracked PII categories * 100. 205 inventoried documents; 184 had analyzable privacy passages. Kansas and Nebraska have no analyzable passages in the current inventory: **No Data is not 0%**. 0% means a usable excerpt exists but did not name any tracked categories.

Sources: `PII and AI Tools/pii_and_tools_by_document.csv` and `Privacy Passages` in this repository. State and district documents are combined, and coverage is uneven across jurisdictions. Results describe excerpt specificity, not privacy quality, legal compliance, or implementation.
