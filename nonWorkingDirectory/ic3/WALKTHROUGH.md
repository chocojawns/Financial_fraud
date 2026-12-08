# Follow the program in six steps

Start at `main()` near the bottom of `ic3_analysis.py`. It calls the steps in
order and prints the same numbered steps in your terminal.

1. **Read and check the data.** `load()` in `ic3_data.py` reads the five IC3
   reports. It keeps category names, counts, dollars, source pages, and evidence.
   It reads each column separately, joins wrapped labels, and saves overlapping
   descriptors separately. It also reads the overall state tables from the same
   PDFs, excluding age/crypto subgroups and offender tables. It checks missing values, units, duplicates, and
   table-of-contents mistakes.
2. **Calculate measurements.** `add_metrics()` calculates loss per count and
   year-to-year changes. `category_trends()` calculates five-year growth only
   when the necessary observations are available. The audit CSVs show the gaps.
3. **Rank the latest year.** The program takes the ten highest and lowest
   reported loss amounts. These are financial rankings, not safety rankings.
4. **Compare k values.** `cluster_categories()` takes count and loss per count,
   applies `log1p`, and standardizes them. For each k from 2 through at most 8,
   it fits k-means and calculates silhouette scores. Five fixed seeds check
   stability. The highest mean score selects the best tested k. The score table
   is printed so the decision is visible.
5. **Save tables and graphs.** `save_results()` writes the calculation tables.
   `plot_outputs()` draws the seven category graphs. `save_state_outputs()` writes
   state calculations and three more graphs. `save_research_json()` combines the
   evidence and computed results in one JSON file.
6. **Write the explanation.** `write_report()` puts the findings, definitions,
   caveats, examples, and proposed next steps in `ANALYSIS.md`. If a key is supplied,
   `analyze_with_openai()` sends calculated results for a separate AI draft.

## The main math

- **Loss per source count:** reported dollars divided by reported count.
- **Annual growth percentage:** `(new / old - 1) * 100`.
- **CAGR:** `((last / first) ** (1 / number_of_intervals) - 1) * 100`.
  Five annual observations have four year-to-year intervals.
- **Frequency contribution:** change in count times average loss per count.
- **Severity contribution:** change in loss per count times average count.
  The two contributions add to the dollar change; they do not establish causation.

Zero or missing denominators stay undefined. Missing years are not filled in.
Victim counts and complaint counts are not silently combined. Label matching
does not establish that substantive definitions stayed constant.

## Which file should I read?

- `ic3_analysis.py`: research calculations, clustering, graphs, and six-step flow.
- `ic3_data.py`: PDF reading and source-data checks.
- `ic3_states.py`: overall state-table extraction, state math and plots.
- `ic3_ai.py`: combined JSON and optional OpenAI commentary.
- The generated CSVs: the actual numbers behind the graphs.

No command-line options are required. An OpenAI key is used only for optional
AI commentary; calculations and graphs work without it. The code is deliberately
expanded into named variables and ordinary loops where that makes the logic
easier to follow. More readable does not necessarily mean fewer lines.
