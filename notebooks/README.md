# Notebook inventory and attribution

| Notebook | Role | Reproduction notes |
| --- | --- | --- |
| [Benchmark preparation runner](benchmark-preparation.ipynb) | Versioned benchmark retrieval, inventory audit, pilot scheduling and fixture tests | Run from the repository root. Retrieval requires access to the upstream repositories. |
| [Collaborative Colab archive](historical-collaborative-eda.ipynb) | Latest available 88-cell team version before the archive banner. Records collection, missing-value analysis, normalization and outlier plots, feature engineering, and early proxy-model evaluation. | Colab-specific paths and runtime files are historical. The local PDF name is a placeholder for a team-only reference. The old live inference cell is retained as text for context. Use the [final delivery guide](../research/final-delivery.md) for published results. |
| [Historical AA dataset acquisition](historical-aa-dataset-acquisition.ipynb) | Early example of fetching AA-Briefcase-Lite | Running the acquisition cell downloads upstream data. The archive includes the acquisition code and no cached download. |

Both archives strip stored outputs, execution counters, and Colab session metadata. They contain no copied benchmark tables, generated artifact files, or team documents. Earlier overlapping Colab versions and the original output-bearing copies remain local.

## Credit sources and confirmation

The September milestone marks initial collection and schema review as team work. It records Veda’s missing-value work, Fiorella’s outlier and normalization work, Princess and Jonathan’s feature engineering, and Veda and Mahnur’s EDA summaries as done. The October milestone marks Bisesh’s dataset restructuring, Jonathan and Princess’s evaluation planning, Veda’s early tuning, and Fiorella’s accuracy/F1 analysis as done. Those early modeling tasks are distinct from the final frozen-model experiments.

The November milestone lists planned benchmarking, results documentation, scoring verification, results analysis, paper/blog drafting, and presentation/repository tasks. Its rows were marked to-do. The README credits completed final work where repository evidence supports it. The project board links could not be independently inspected during this update. Confirm individual plot authorship, remaining handles, and any additional completed November contributions before publishing broader credits.
