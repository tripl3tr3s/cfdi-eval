# Offline checks

Runs in this folder use mock models and make no API calls. They test the harness, graders and summary end to end.
They are not model results. Live model runs are in `results/raw/`.

- `mock-demo/`: `mock/reference` (answers with the reference, must score 100%) and `mock/noisy` (corrupts one value
  in about 40% of answers), 5 trials, both conditions. See "Offline check" in the top-level README.
