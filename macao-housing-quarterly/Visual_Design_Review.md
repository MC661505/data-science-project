## Visual design review: the course checklist

The final-project instructions ask whether each visual is truthful, functional, beautiful and insightful. The notes below apply that checklist to the actual figures. Beauty here means readable, restrained design, rather than an objective aesthetic score. The criteria are attributed to Alberto Cairo in the CISC7204 Moodle instructions.

### Common-base trends

**Truthful:** All 52 genuine quarters remain visible; each series starts at 100 in 2013Q1. A shared index axis avoids engineering a dual-axis relationship.

**Functional:** It compares cumulative change across two different original units.

**Beautiful:** Purple and teal are reinforced by different line styles, with restrained gridlines and readable source notes.

**Insightful:** Earnings grew 37.9% and prices 12.2%, while the full curve reveals a price rise followed by a correction. The full-period relative index fell 18.7%.

### Quarterly growth heatmap

**Truthful:** Every quarter is retained. Cells show 100 times the log difference, with a single diverging colour scale. The first cell is missing, not zero.

**Functional:** It makes consecutive declines and reversals easy to locate.

**Beautiful:** Signed numeric labels supplement colour. The neutral centre and consistent cell size support scanning.

**Insightful:** Repeated negative quarters in 2022-2025 show a sustained correction. A small positive final quarter cannot undo the preceding losses.

### Regional trends

**Truthful:** Both regional series use 2013Q1 = 100. Peak dates are explicit and differ across regions. The plot compares growth, not monetary property prices.

**Functional:** It identifies different regional timing on a common scale.

**Beautiful:** Distinct line styles, direct legends and a shared axis reduce visual ambiguity.

**Insightful:** The Peninsula peak was 2018Q3; Taipa and Coloane peaked in 2021Q4. Their peak-to-end declines of 30.5% and 25.7% cover different intervals.

### Peak comparison and log decomposition

**Truthful:** The 2018Q3 maximum is chosen retrospectively. The price and earnings log contributions sum to the total relative-index change; the decomposition is arithmetic, not causal.

**Functional:** It separates a change in prices from a change in endpoint earnings.

**Beautiful:** Consistent series colours and labelled panels distinguish the observed paths from their numerical decomposition.

**Insightful:** From 2018Q3 to 2025Q4, prices fell 29.1% while median earnings were MOP 20,000 at both endpoints. The relative-index decline over that interval comes from prices.

### Model coefficients

**Truthful:** Points and 95% Newey-West HAC intervals are shown, with n = 50, four lags and a zero reference. The earnings interval crossing zero is retained.

**Functional:** It compares conditional associations and their uncertainty.

**Beautiful:** Position on one coefficient scale is primary; colours and distinct markers support identification.

**Insightful:** The price estimate is 0.387. The earnings estimate is 0.217, with interval -0.047 to 0.481. This is uncertain evidence, not proof of no relationship.

### Residual diagnostics

**Truthful:** All residuals and the ACF are retained. The bounds are approximate white-noise bounds; isolated departures and early large residuals remain visible.

**Functional:** It checks whether the model leaves time patterns in the errors.

**Beautiful:** Aligned panels and clear time and lag labels make the diagnostic readable.

**Insightful:** The full-period augmented model has Ljung-Box p = 0.755, but that screen does not establish independence or predictive usefulness.

### Temporal forecast errors

**Truthful:** Models use the same target and periods. Selection uses 20 validation forecasts; eight later forecasts evaluate it. The later test does not choose a replacement.

**Functional:** It tests predictive usefulness against simple benchmarks.

**Beautiful:** Validation and later-test results remain separately labelled on a common loss scale.

**Insightful:** No-change wins validation. AR(1) does better later. Adding earnings worsens validation MAE and gives almost no later MAE improvement.

### Sensitivity

**Truthful:** Bandwidth and sample checks are shown, including contrary evidence. A positive 2017-onward interval is accompanied by residual autocorrelation p = 0.012.

**Functional:** It assesses dependence on reasonable modelling choices.

**Beautiful:** Readable interval labels and a zero reference make the uncertainty comparable.

**Insightful:** The earnings conclusion is sensitive to the period. The shorter-sample positive result is fragile and cannot be treated as robust confirmation.

