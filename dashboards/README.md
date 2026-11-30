# Dashboard

One Streamlit app with two sections in the top bar:

* **Data** – Explorer (categories, raw signal, rolling frequencies, segments), Data Comparison, Dataset Guide
  (what each dataset is, cluster centres, glossary), Noise Lab (what a noise rate does to the categories).
  Input data only; no estimator runs here except the scoring-target chart.
* **Experiments** – Runner (SLWE vs full/partial skipping, optional Hellinger gate, parameter sweeps),
  Noise Sweep (one configuration across noise rates), Run Comparison, Saved Runs.

    streamlit run dashboards/app.py

Saved runs go to `dashboards/saved_runs/` and noise sweeps to `dashboards/saved_sweeps/` (not in git;
`SLWE_WORKBENCH_OUTPUT` moves the runs). Noise uses the same generators and seeds as the experiments
(`experiments/common.py`), so a dashboard sweep and `heldout_full_skipping` agree.

| File | Content |
|---|---|
| `app.py` | navigation |
| `inputs.py` | adapters from `datasets` to the page objects (InputSequence, Study) |
| `explorer.py`, `figures.py` | Data Explorer and Data Comparison |
| `noise_pages.py`, `noise.py`, `guide.py`, `ui.py`, `probability.py` | Dataset Guide, Noise Lab, explanations, probability charts |
| `workbench/` | Runner, engine, run store, result views, noise sweep |
