from pathlib import Path
import pandas as pd
import plotly.graph_objects as go

root=Path(__file__).resolve().parent
d=pd.read_csv(root/'results/quarterly_analysis.csv')
d['date']=pd.PeriodIndex(d.label,freq='Q').to_timestamp()
purple='#653494';teal='#007C83';ink='#26324A'
def line_chart(columns,title,ylabel):
    f=go.Figure()
    for col,name,color,dash in columns:
        f.add_trace(go.Scatter(x=d.date,y=d[col],name=name,mode='lines',line={'color':color,'width':3,'dash':dash},customdata=d.label,hovertemplate='%{customdata}<br>'+name+': %{y:.2f}<extra></extra>'))
    f.update_layout(title={'text':title,'font':{'size':24}},height=530,margin={'l':65,'r':25,'t':75,'b':55},template='plotly_white',font={'family':'IBM Plex Sans, Arial, sans-serif','size':15,'color':ink},paper_bgcolor='white',plot_bgcolor='white',legend={'orientation':'h','y':1.15,'x':0},hovermode='x unified',yaxis={'title':ylabel,'gridcolor':'#E4E9EF','zeroline':False},xaxis={'title':None,'tickformat':'%Y','rangeslider':{'visible':True,'thickness':.08},'rangeselector':{'buttons':[{'step':'all','label':'All quarters'},{'count':5,'step':'year','stepmode':'backward','label':'Last 5 years'}]}})
    return f
a=line_chart([('rppi_base','Housing prices',purple,'solid'),('resident_earnings_mop_base','Resident earnings',teal,'dash')],'Prices and earnings','Index, 2013Q1 = 100')
b=line_chart([('peninsula_rppi_base','Macao Peninsula',purple,'solid'),('islands_rppi_base','Taipa & Coloane',teal,'dash')],'Regional price changes','Each region: 2013Q1 = 100')
c=line_chart([('pressure','Relative price index',purple,'solid')],'Housing prices relative to resident earnings','Relative index, 2013Q1 = 100')
c.add_hline(y=100,line={'color':'#8A95A4','dash':'dot','width':1})
for f in [a,b,c]: f.update_layout(title=None)
blocks=[f.to_html(full_html=False,include_plotlyjs=(i==0),config={'displaylogo':False,'responsive':True,'toImageButtonOptions':{'format':'png','scale':2}}) for i,f in enumerate([a,b,c])]
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Macao housing and resident earnings</title><style>
@font-face{font-family:Plex;src:url('assets/fonts/IBMPlexSans-Regular.ttf')}@font-face{font-family:Plex;src:url('assets/fonts/IBMPlexSans-SemiBold.ttf');font-weight:600}
*{box-sizing:border-box}body{margin:0;background:#fff;color:#26324A;font-family:Plex,Arial,sans-serif}main{max-width:1120px;margin:auto;padding:52px 30px 65px}header{max-width:850px}small{font-size:14px;color:#653494}h1{font-size:clamp(34px,5vw,56px);line-height:1.08;font-weight:600;letter-spacing:-.025em;margin:20px 0}p{font-size:18px;line-height:1.6;max-width:850px}h2{font-size:28px;line-height:1.2;letter-spacing:-.02em;margin:18px 0 6px;font-weight:600}section{padding:24px 0 35px;border-bottom:1px solid #dfe5ed}.note{font-size:15px;color:#576579}a{color:#653494}.result{font-size:27px;line-height:1.4;font-weight:600;margin:26px 0 10px}footer{margin-top:40px;font-size:14px;line-height:1.6}@media(max-width:600px){main{padding:28px 16px}.result{font-size:23px}}
</style><main><header><small>CISC7204 · CLASS K TEAM 04 · QUARTERLY STUDY</small><h1>Macao housing prices<br>and resident earnings</h1><p>Explore 52 official quarters, from 2013Q1 to 2025Q4. Hover to read the values. Drag the range selector to compare a shorter period.</p><p class="result">After the 2018 price peak: prices −29.1%; resident earnings 0% at the endpoints.</p><p class="note">The price correction lowers the relative index. It does not measure what a household can afford.</p></header>'''
captions=[
 'Both series are rebased separately to their 2013Q1 value. This compares their changes, not their original units. Earnings are median monthly employment earnings of employed residents, measured in MOP.',
 'The Peninsula peaked in 2018Q3; Taipa and Coloane peaked in 2021Q4. The curves compare index changes, not absolute prices per square metre. No neighbourhood data are inferred.',
 'Relative index = 100 × rebased price index / rebased earnings index. It ends at 81.32 in 2025Q4, or 18.7% below the 2013Q1 base. This is not a price-to-income multiple, mortgage burden or affordability threshold.'
]
for heading,block,caption in zip(['Prices and earnings','Regional price changes','Housing prices relative to resident earnings'],blocks,captions):html+='<section><h2>'+heading+'</h2>'+block+'<p class="note">'+caption+'</p></section>'
html+='''<footer>Source: <a href="https://www.dsec.gov.mo/ts/#!/step1/en-US">DSEC Time Series Database</a>, indicators 65050, 65051, 65052 and 55057. Current revised snapshot retrieved 12 November 2026, Macao time. Nominal values. Quarterly endpoints differ from annual averages.<br>The accompanying report and notebook contain the dynamic model, diagnostics, temporal validation, separate 2026 update and limitations. ChatGPT assisted with code, analysis and drafting.</footer></main></html>'''
(root/'Quarterly_Explorer.html').write_text(html)
print('Created offline explorer:',round(len(html)/1e6,2),'MB')
