from pathlib import Path
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox, het_breuschpagan
from statsmodels.stats.stattools import durbin_watson
from statsmodels.tsa.stattools import adfuller

root = Path(__file__).resolve().parent
out = root / 'results'
out.mkdir(exist_ok=True)
# These choices precede model fitting. The holdout does not choose the model.
design = {
 'question': 'Do past earnings changes improve one-quarter-ahead property-price forecasts?',
 'data': '52 official non-overlapping calendar quarters, 2013Q1-2025Q4',
 'target': '100 * difference(log(overall RPPI)); log percentage points',
 'validation': 'Expanding window, 2019Q1-2023Q4 (20 forecasts)',
 'holdout': '2024Q1-2025Q4 (8 forecasts); never used for model selection',
 'selection': 'Lowest validation MAE; among models within 5 percent of lowest MAE, choose fewest estimated coefficients.',
 'covariance': 'Newey-West HAC, 4 lags, small-sample correction, t reference',
 'scope': 'Exploratory association and backtesting with the latest revised data, not causal or real-time forecasting.',
 'candidates': {'No change': [], 'Mean change': ['const'], 'AR(1)': ['const', 'price_lag'],
                'AR(1) + earnings': ['const', 'price_lag', 'earnings_lag'],
                'AR(1) + earnings + seasons': ['const', 'price_lag', 'earnings_lag', 'q2', 'q3', 'q4']}}
(out / 'analysis_design.json').write_text(json.dumps(design, indent=2))
d = pd.read_csv(root / 'quarterly_inputs.csv')
assert len(d) == 52 and not d.isna().any().any() and not d.duplicated(['year','quarter']).any()
d['period'] = pd.PeriodIndex(d.year.astype(str) + 'Q' + d.quarter.astype(str), freq='Q')
assert (d.period.astype('int64').diff().dropna() == 1).all()
d['label'] = d.period.astype(str)
d['t'] = np.arange(len(d))
d['const'] = 1.
for col in ['rppi', 'peninsula_rppi', 'islands_rppi', 'resident_earnings_mop']:
    assert (d[col] > 0).all()
    d[col + '_log'] = np.log(d[col])
    d[col + '_growth'] = 100 * d[col + '_log'].diff()
    d[col + '_base'] = 100 * d[col] / d[col].iloc[0]
d['price_lag'] = d.rppi_growth.shift(1)
d['earnings_lag'] = d.resident_earnings_mop_growth.shift(1)
for q in [2,3,4]: d[f'q{q}'] = (d.quarter == q).astype(float)
d['pressure'] = 100 * d.rppi_base / d.resident_earnings_mop_base
d.to_csv(out / 'quarterly_analysis.csv', index=False)
model_data = d.dropna(subset=['rppi_growth','price_lag','earnings_lag']).copy()
forecasts = []
for name, columns in design['candidates'].items():
    for period in pd.period_range('2019Q1', '2025Q4', freq='Q'):
        train = model_data.loc[model_data.period < period]
        test = model_data.loc[model_data.period == period]
        assert len(test) == 1 and train.period.max() < period
        if columns:
            fitted = sm.OLS(train.rppi_growth, train[columns]).fit()
            pred = float(fitted.predict(test[columns]).iloc[0])
        else: pred = 0.
        actual = float(test.rppi_growth.iloc[0])
        forecasts.append({'model':name, 'quarter':str(period), 'training_n':len(train),
            'actual':actual, 'predicted':pred, 'error':actual-pred,
            'split':'validation' if period.year <= 2023 else 'holdout'})
f = pd.DataFrame(forecasts)
f.to_csv(out / 'rolling_predictions.csv', index=False)
scores = []
for (name, split), g in f.groupby(['model','split'], sort=False):
    scores.append({'model':name,'split':split,'n':len(g),'mae':g.error.abs().mean(),
        'rmse':np.sqrt(np.mean(g.error**2)), 'parameters':len(design['candidates'][name])})
scores = pd.DataFrame(scores)
v = scores[scores.split == 'validation'].copy()
eligible = v[v.mae <= v.mae.min()*1.05].sort_values(['parameters','mae'])
chosen = eligible.iloc[0].model
scores.to_csv(out / 'model_comparison.csv', index=False)

specs = {
 'Levels OLS (diagnostic only)': ('rppi_log', ['const','resident_earnings_mop_log'], d),
 'Levels plus trend (diagnostic only)': ('rppi_log', ['const','resident_earnings_mop_log','t'], d),
 'Changes OLS': ('rppi_growth',['const','resident_earnings_mop_growth'],d.dropna()),
 'AR(1)': ('rppi_growth',['const','price_lag'],model_data),
 'AR(1) + earnings': ('rppi_growth',['const','price_lag','earnings_lag'],model_data),
 'AR(1) + earnings from 2017': ('rppi_growth',['const','price_lag','earnings_lag'],model_data[model_data.year>=2017])}
rows=[]; diagnostics=[]; fits={}
for name,(y,cols,sample) in specs.items():
    fit=sm.OLS(sample[y],sample[cols]).fit()
    robust=fit.get_robustcov_results(cov_type='HAC',maxlags=4,use_correction=True,use_t=True)
    ci=robust.conf_int()
    for i,col in enumerate(cols):
        rows.append({'model':name,'term':col,'n':int(fit.nobs),'coefficient':robust.params[i],
          'se_hac':robust.bse[i],'ci_low':ci[i,0],'ci_high':ci[i,1],'p_hac':robust.pvalues[i],
          'r_squared':fit.rsquared,'adjusted_r_squared':fit.rsquared_adj})
    lb=acorr_ljungbox(fit.resid,lags=[4],return_df=True)
    diagnostics.append({'model':name,'n':int(fit.nobs),'durbin_watson':durbin_watson(fit.resid),
       'ljung_box_lag4_p':float(lb.lb_pvalue.iloc[0]),'breusch_pagan_p':float(het_breuschpagan(fit.resid,sample[cols])[1]),
       'max_cooks_distance':float(fit.get_influence().cooks_distance[0].max())})
    fits[name] = fit
pd.DataFrame(rows).to_csv(out / 'coefficients.csv',index=False)
pd.DataFrame(diagnostics).to_csv(out / 'diagnostics.csv',index=False)

loo=[]
for index in model_data.index:
    s=model_data.drop(index)
    fit=sm.OLS(s.rppi_growth,s[['const','price_lag','earnings_lag']]).fit()
    loo.append({'omitted_quarter':d.loc[index,'label'],'earnings_coefficient':fit.params.earnings_lag})
pd.DataFrame(loo).to_csv(out / 'influence_sensitivity.csv',index=False)
sens=[]
for lag in [1,4,8]:
    fit=fits['AR(1) + earnings'].get_robustcov_results(cov_type='HAC',maxlags=lag,use_correction=True,use_t=True)
    ci=fit.conf_int()[2]
    sens.append({'specification':f'Full period; HAC {lag}','coefficient':fit.params[2], 'ci_low':ci[0],'ci_high':ci[1]})
fit=fits['AR(1) + earnings from 2017'].get_robustcov_results(cov_type='HAC',maxlags=4,use_correction=True,use_t=True)
ci=fit.conf_int()[2]
sens.append({'specification':'From 2017; HAC 4','coefficient':fit.params[2],'ci_low':ci[0],'ci_high':ci[1]})
pd.DataFrame(sens).to_csv(out/'robustness.csv',index=False)

peak_idx=d.rppi.idxmax(); peak=d.loc[peak_idx]; end=d.iloc[-1]
decomposition=[]
for start,end_label in [('2013Q1','2025Q4'),(str(peak.period),'2025Q4'),('2022Q1','2025Q4')]:
    a=d.loc[d.label==start].iloc[0]; b=d.loc[d.label==end_label].iloc[0]
    pc=100*np.log(b.rppi/a.rppi); ec=-100*np.log(b.resident_earnings_mop/a.resident_earnings_mop)
    decomposition.append({'start':start,'end':end_label,'price_pct':100*(b.rppi/a.rppi-1),
      'earnings_pct':100*(b.resident_earnings_mop/a.resident_earnings_mop-1),
      'pressure_pct':100*(b.pressure/a.pressure-1),'price_log_contribution':pc,
      'earnings_log_contribution':ec,'total_log_change':pc+ec,
      'price_share_of_log_change':pc/(pc+ec)})
pd.DataFrame(decomposition).to_csv(out / 'decomposition.csv',index=False)
region=[]
for col in ['rppi','peninsula_rppi','islands_rppi']:
    rpeak=d.loc[d[col].idxmax()]
    region.append({'region':col,'peak_quarter':rpeak.label,'peak_value':rpeak[col],'end_value':end[col],
      'peak_to_end_pct':100*(end[col]/rpeak[col]-1),'2013q1_to_end_pct':100*(end[col]/d[col].iloc[0]-1)})
pd.DataFrame(region).to_csv(out / 'regional_comparison.csv',index=False)
adf=[]
for col in ['rppi_log','resident_earnings_mop_log','rppi_growth','resident_earnings_mop_growth']:
    a=adfuller(d[col].dropna(),maxlag=4,autolag='AIC',result_object=False)
    adf.append({'series':col,'statistic':a[0],'p_value':a[1],'lags':a[2],'n':a[3]})
pd.DataFrame(adf).to_csv(out/'stationarity_screen.csv',index=False)
summary={'chosen_model':chosen,'data_n':len(d),'peak_quarter':peak.label,
  'peak_rppi':peak.rppi,'end_rppi':end.rppi,'end_earnings':end.resident_earnings_mop,
  'end_relative_index':end.pressure,'decomposition':decomposition,'regions':region,
  'model_scores':scores.to_dict('records'),'diagnostics':diagnostics,
  'earnings_loo_range':[min(x['earnings_coefficient'] for x in loo),max(x['earnings_coefficient'] for x in loo)]}
(out/'summary.json').write_text(json.dumps(summary,indent=2))

if (root/'external_2026_inputs.csv').exists():
    extension=pd.read_csv(root/'external_2026_inputs.csv')
    if len(extension):
        extended=pd.concat([d[['year','quarter','rppi','resident_earnings_mop']],extension[['year','quarter','rppi','resident_earnings_mop']]],ignore_index=True)
        extended['rppi_growth']=100*np.log(extended.rppi).diff()
        extended['price_lag']=extended.rppi_growth.shift(1)
        extended['earnings_lag']=(100*np.log(extended.resident_earnings_mop).diff()).shift(1)
        extended['const']=1.
        for q in [2,3,4]: extended[f'q{q}']=(extended.quarter==q).astype(float)
        tests=extended[extended.year==2026]
        ext=[]
        # All parameters frozen at end-2025; actual lagged values used each quarter.
        for name,cols in design['candidates'].items():
            fit=sm.OLS(model_data.rppi_growth,model_data[cols]).fit() if cols else None
            for _,row in tests.iterrows():
                pred=float(np.dot(row[cols].astype(float),fit.params)) if cols else 0.
                ext.append({'model':name,'quarter':f'2026Q{int(row.quarter)}','actual':row.rppi_growth,'predicted':pred,'error':row.rppi_growth-pred})
        pd.DataFrame(ext).to_csv(out/'external_2026_predictions.csv',index=False)
        last=extension.iloc[-1]
        summary['external_2026']={'n':len(extension),'last_quarter':f'2026Q{int(last.quarter)}','rppi':last.rppi,
            'earnings_mop':last.resident_earnings_mop,'price_vs_peak_pct':100*(last.rppi/peak.rppi-1),
            'earnings_vs_peak_pct':100*(last.resident_earnings_mop/peak.resident_earnings_mop-1)}
        (out/'summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
print(pd.DataFrame(rows).to_string(index=False))
