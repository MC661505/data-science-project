from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm, LinearSegmentedColormap
from matplotlib import font_manager
import statsmodels.api as sm
from statsmodels.graphics.tsaplots import plot_acf

root=Path(__file__).resolve().parent
out=root/'figures'; out.mkdir(exist_ok=True)
fonts=root/'assets/fonts'
for f in fonts.glob('*.ttf'): font_manager.fontManager.addfont(str(f))
plt.rcParams.update({'font.family':'IBM Plex Sans','font.size':15,'axes.titlesize':21,
    'axes.labelsize':14,'axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':'#B6C0CD','axes.labelcolor':'#26324A','text.color':'#26324A',
    'xtick.color':'#576579','ytick.color':'#576579','grid.color':'#E4E9EF',
    'figure.facecolor':'white','axes.facecolor':'white','pdf.fonttype':42})
purple='#653494';teal='#007C83';grey='#7D899A';orange='#AF4E28';ink='#26324A'
d=pd.read_csv(root/'results/quarterly_analysis.csv')
x=np.arange(len(d)); ticks=[0,8,16,24,32,40,51]
manifest=[]
def save(fig,name,description):
    fig.savefig(out/f'{name}.png',dpi=170,facecolor='white')
    fig.savefig(out/f'{name}.pdf',facecolor='white')
    plt.close(fig)
    manifest.append({'file':name,'description':description,'source':'quarterly_inputs.csv; DSEC 65050/65051/65052/55057',
        'transformation':'See figures.py and analyze.py','uncertainty':'None for observed official index values; HAC intervals for coefficients'})

fig,ax=plt.subplots(figsize=(12.2,5.3),layout='constrained')
ax.plot(x,d.rppi_base,color=purple,lw=3,label='Housing prices',marker='o',markevery=4,ms=4)
ax.plot(x,d.resident_earnings_mop_base,color=teal,lw=3,ls='--',label='Resident earnings',marker='s',markevery=4,ms=4)
ax.set(xticks=ticks,xticklabels=d.label.iloc[ticks],ylabel='Index (2013Q1 = 100)',ylim=(85,170))
ax.axvline(22,color=grey,ls=':',lw=1);ax.annotate('2018Q3 price peak',xy=(22,d.rppi_base.iloc[22]),xytext=(26,161),fontsize=13,arrowprops={'arrowstyle':'-','color':grey})
ax.legend(frameon=False,loc='lower left');ax.grid(axis='y')
save(fig,'01_quarterly_trends','52 observed quarters; both series rebased to their own 2013Q1 value. Quarterly endpoints differ from annual averages.')

fig,ax=plt.subplots(figsize=(11.5,5.6),layout='constrained')
heat=d.pivot(index='year',columns='quarter',values='rppi_growth')
cmap=LinearSegmentedColormap.from_list('signed',[purple,'#F5F6F8',teal]);cmap.set_bad('#D9DFE7')
mx=float(np.nanmax(np.abs(heat.values)))
im=ax.imshow(heat,cmap=cmap,norm=TwoSlopeNorm(vmin=-mx,vcenter=0,vmax=mx),aspect='auto')
for i in range(heat.shape[0]):
    for j in range(4):
        val=heat.iloc[i,j]
        ax.text(j,i,'n/a' if pd.isna(val) else f'{val:+.1f}',ha='center',va='center',fontsize=12,
           color='white' if abs(val if not pd.isna(val) else 0)>mx*.6 else ink)
ax.set(xticks=range(4),xticklabels=['Q1','Q2','Q3','Q4'],yticks=range(13),yticklabels=heat.index)
ax.spines[['left','bottom']].set_visible(False)
fig.colorbar(im,ax=ax,label='Quarter-on-quarter change (100 x log ratio)',shrink=.85,pad=.04)
save(fig,'02_price_heatmap','Each cell is an observed quarterly log change. 2013Q1 is missing because the study starts there; missing is not zero. A common symmetric colour scale is used.')

fig,ax=plt.subplots(figsize=(12.2,5.3),layout='constrained')
for col,name,color,ls in [('peninsula_rppi_base','Macao Peninsula',purple,'-'),('islands_rppi_base','Taipa & Coloane',teal,'--')]:
    ax.plot(x,d[col],color=color,lw=3,label=name,ls=ls)
ax.set(xticks=ticks,xticklabels=d.label.iloc[ticks],ylabel='Index (each region: 2013Q1 = 100)',ylim=(90,175))
ax.legend(frameon=False,loc='lower left');ax.grid(axis='y')
save(fig,'03_regions','Two official regional series, each rebased separately. Regional index levels do not measure absolute price per square metre. No neighbourhood observations are invented.')

fig,axes=plt.subplots(1,2,figsize=(12.2,5.3),layout='constrained')
sub=d[d.t>=22]
axes[0].plot(sub.t,100*sub.rppi/sub.rppi.iloc[0],color=purple,lw=3,label='Housing prices')
axes[0].plot(sub.t,100*sub.resident_earnings_mop/sub.resident_earnings_mop.iloc[0],color=teal,lw=3,ls='--',label='Resident earnings')
axes[0].set(xticks=[22,32,40,51],xticklabels=['2018Q3','2021Q1','2023Q1','2025Q4'],ylabel='2018Q3 = 100',ylim=(65,115))
axes[0].legend(frameon=False,fontsize=12,loc='lower left');axes[0].grid(axis='y')
decomp=pd.read_csv(root/'results/decomposition.csv').iloc[:2]
yy=np.array([1,0])
axes[1].barh(yy+.13,decomp.price_log_contribution,height=.24,color=purple,label='Price contribution')
axes[1].barh(yy-.13,decomp.earnings_log_contribution,height=.24,color=teal,label='Earnings contribution')
axes[1].axvline(0,color=grey,lw=1)
axes[1].set(yticks=yy,yticklabels=['2013Q1 to 2025Q4','2018Q3 to 2025Q4'],xlabel='Contribution to log relative-index change',xlim=(-40,18))
axes[1].legend(frameon=False,fontsize=11,loc='lower left')
save(fig,'04_correction_decomposition','Exact arithmetic identity: 100 delta log(P/E) = 100 delta log P - 100 delta log E. These are log-point contributions, not causal effects. The 2018Q3 peak is selected retrospectively.')

coef=pd.read_csv(root/'results/coefficients.csv')
fig,ax=plt.subplots(figsize=(11.8,4.4),layout='constrained')
c=coef[(coef.model=='AR(1) + earnings') & (coef.term!='const')].copy()
for i,(_,r) in enumerate(c.iterrows()):
    ax.errorbar(r.coefficient,1-i,xerr=[[r.coefficient-r.ci_low],[r.ci_high-r.coefficient]],fmt='o',color=purple if i==0 else teal,ms=11,lw=3,capsize=6)
    ax.text(.63,1-i,f'{r.coefficient:.3f}  [{r.ci_low:.3f}, {r.ci_high:.3f}]',va='center',fontsize=13)
ax.axvline(0,color=grey,lw=1,ls='--');ax.set(yticks=[1,0],yticklabels=['Previous price change','Previous earnings change'],xlabel='Coefficient with 95% HAC interval',xlim=(-.12,1.1),ylim=(-.6,1.6));ax.grid(axis='x')
save(fig,'05_coefficients','Dynamic OLS on 50 quarterly changes. Newey-West HAC 4 lags, finite-sample correction and t critical values. Coefficients are conditional associations, not causal elasticities.')

sample=d.dropna(subset=['price_lag','earnings_lag']).copy();sample['const']=1.
fit=sm.OLS(sample.rppi_growth,sample[['const','price_lag','earnings_lag']]).fit()
fig,axes=plt.subplots(1,2,figsize=(12.2,4.8),layout='constrained')
axes[0].plot(range(len(sample)),fit.resid,color=purple,lw=1.8,marker='o',ms=3)
axes[0].axhline(0,color=grey,ls='--');axes[0].set(xlabel='Quarter in estimation sample',ylabel='Residual (log percentage points)',title='Residuals over time')
plot_acf(fit.resid,lags=8,zero=False,ax=axes[1],color=teal,title='Residual autocorrelation',alpha=.05)
axes[1].set(xlabel='Quarter lag',ylabel='Autocorrelation')
save(fig,'06_residuals','Full-period dynamic-regression residuals. ACF bands are approximate 95% white-noise bounds. Ljung-Box lag 4 p=0.755; this is a diagnostic screen, not proof of independence.')

scores=pd.read_csv(root/'results/model_comparison.csv');order=['No change','Mean change','AR(1)','AR(1) + earnings','AR(1) + earnings + seasons']
fig,axes=plt.subplots(1,2,figsize=(12.2,4.8),layout='constrained')
for ax,split,title in zip(axes,['validation','holdout'],['Selection window: 2019-2023','Later test: 2024-2025']):
    s=scores[scores.split==split].set_index('model').loc[order]
    y=np.arange(len(s));ax.hlines(y,0,s.mae,color='#CCD5DF',lw=2);ax.scatter(s.mae,y,color=[purple,grey,teal,teal,grey],s=75,zorder=3)
    for j,val in enumerate(s.mae):ax.text(val+.06,j,f'{val:.2f}',va='center',fontsize=12)
    labels=['No change','Mean change','AR(1)','AR(1) + earnings','AR(1) + earnings\n+ seasons']
    ax.set(yticks=y,yticklabels=labels,xlim=(0,3.4),xlabel='MAE (log percentage points)',title=title)
    ax.tick_params(axis='y',labelsize=12)
    ax.invert_yaxis();ax.grid(axis='x')
save(fig,'07_model_comparison','20 expanding-window validation predictions and 8 later test predictions. No-change wins the selection window. The later period has a different ranking; no model was reselected using that period. Latest revised data, not historical vintages.')

sens=pd.read_csv(root/'results/robustness.csv')
fig,ax=plt.subplots(figsize=(11.8,4.5),layout='constrained')
for i,r in sens.iterrows():
    ax.errorbar(r.coefficient,i,xerr=[[r.coefficient-r.ci_low],[r.ci_high-r.coefficient]],fmt='o',ms=9,lw=2.5,capsize=5,color=purple if i<3 else orange)
ax.axvline(0,color=grey,ls='--');ax.set(yticks=range(len(sens)),yticklabels=sens.specification,xlabel='Lagged earnings coefficient and 95% interval',xlim=(-.12,.56));ax.invert_yaxis();ax.grid(axis='x')
save(fig,'08_robustness','HAC bandwidth and 2017-onward sample sensitivity. The shorter sample has residual autocorrelation (Ljung-Box p=0.012), so its positive interval is not presented as robust confirmation. Multiple exploratory checks, no significance-star selection.')

(out/'figure_manifest.json').write_text(json.dumps(manifest,indent=2))
print('Exported',len(manifest),'figures in PNG and PDF.')
