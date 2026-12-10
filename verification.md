# Verification

## Two traced numbers
I recomputed both in `model.ipynb` by reloading `model.joblib` and predicting on the test rows, without the app's code or `app_artifacts.joblib`. Both matched the app.

| Number in the app | Notebook cell | Route | Result |
|---|---|---|---|
| Cost at threshold 0.50: **€1,648,611** | 25 | `pd.crosstab` confusion matrix, then 4,174 missed cancellations × €311 + 1,127 walked guests × €311 | €1,648,611, matches |
| Online TA error rate: **38.4%** | 26 | Filtered test rows to Online TA and counted wrong predictions: 4,326 / 11,258 | 0.3843 (38.4%), matches |

## Leakage check
Without `deposit_type` (cell 18), test AUC drops from 0.799 to 0.782 and cost rises €92,367 to €1,740,978, still below the Non Refund rule's €1,781,408.

A small drop doesn't prove a feature is clean, and a big one wouldn't prove it's leaky. What matters is timing: `deposit_type` is set at booking, so it's known when I predict. The check also shows the model doesn't rely on it alone.

The leak I caught was `country` (cell 19). It's confirmed at check-in, and adding it pushes AUC from 0.799 to 0.846. I left it out.
