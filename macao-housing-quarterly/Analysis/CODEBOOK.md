# Data dictionary

Core input: quarterly_inputs.csv. 52 calendar quarters, 2013Q1-2025Q4.
Separate input: external_2026_inputs.csv. 2026Q1-Q3, excluded from core model selection.

| Field | Meaning | Unit |
|---|---|---|
| year | Calendar year | Integer |
| quarter | Calendar quarter, 1-4 | Integer |
| rppi | Overall Residential Property Price Index | Official base 2011 = 100 |
| peninsula_rppi | Macao Peninsula RPPI | Official base 2011 = 100 |
| islands_rppi | Taipa and Coloane RPPI | Official base 2011 = 100 |
| resident_earnings_mop | Median monthly employment earnings of employed residents | MOP |

Derived fields in results/quarterly_analysis.csv: *_log is the natural logarithm; *_growth is 100 times its first difference in log percentage points; *_base rebases the series to 2013Q1 = 100. price_lag and earnings_lag are the preceding quarterly log changes. pressure is 100 times the ratio of the two rebased indices. q2-q4 are calendar-quarter indicators. No gaps are filled.

The raw request and response files preserve the downloaded DSEC snapshot. Indicator IDs are 65050 (overall), 65051 (Peninsula), 65052 (Taipa and Coloane) and 55057 (resident earnings). Revisions and source hashes are documented in raw/ and results/. Earnings concern individuals, not households. RPPI is not the transaction price of a typical flat.
