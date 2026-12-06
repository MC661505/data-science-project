from pathlib import Path
import json
import hashlib
from datetime import datetime, timezone
import requests
import pandas as pd

root = Path(__file__).resolve().parent
raw = root / 'raw'
raw.mkdir(parents=True, exist_ok=True)
url = 'https://www.dsec.gov.mo/TimeSeriesApi/App/IndicatorValue/LatestSameEndPeriodv3'
payload = {'indicator_ids': [65050, 65051, 65052, 55057], 'language': 'en-US',
           'types': ['VAL'] * 4, 'dataPeriods': ['QUARTERLY'], 'fromYear': 2013, 'toYear': 2025}
response = requests.post(url, json=payload, timeout=60)
response.raise_for_status()
(raw / 'quarterly_response.json').write_bytes(response.content)
(raw / 'request.json').write_text(json.dumps({'url': url, 'method': 'POST (read-only data query)',
    'payload': payload, 'retrieved_utc': datetime.now(timezone.utc).isoformat(),
    'sha256': hashlib.sha256(response.content).hexdigest()}, indent=2))
data = response.json()
names = {65050: 'rppi', 65051: 'peninsula_rppi', 65052: 'islands_rppi', 55057: 'resident_earnings_mop'}
frames = []
for series in data['Value']:
    rows = []
    for x in series['dsecIndicatorData']:
        if x.get('PeriodID') not in (21, 22, 23, 24):
            continue
        rows.append({'year': x['Year'], 'quarter': x['PeriodID'] - 20,
                     names[series['indicatorId']]: x['IndicatorValue']})
    print(names[series['indicatorId']], 'observations:', len(rows))
    frame = pd.DataFrame(rows).set_index(['year', 'quarter'])
    frames.append(frame)
joined = pd.concat(frames, axis=1).sort_index().reset_index()
joined.to_csv(root / 'quarterly_inputs.csv', index=False)
print('Joined dimensions:', joined.shape, 'Missing:', joined.isna().sum().to_dict())

# Separate current-year extension; never mixed into the 2013-2025 fitting sample.
external_payload = dict(payload, fromYear=2026, toYear=2026)
external_response = requests.post(url, json=external_payload, timeout=60)
external_response.raise_for_status()
(raw / 'external_2026_response.json').write_bytes(external_response.content)
(raw / 'external_2026_request.json').write_text(json.dumps({'url':url,'payload':external_payload,
    'retrieved_utc':datetime.now(timezone.utc).isoformat(),
    'sha256':hashlib.sha256(external_response.content).hexdigest()},indent=2))
external_frames=[]
for series in external_response.json()['Value']:
    rows=[{'year':x['Year'],'quarter':x['PeriodID']-20,names[series['indicatorId']]:x['IndicatorValue']}
          for x in series['dsecIndicatorData'] if x.get('PeriodID') in (21,22,23,24)]
    external_frames.append(pd.DataFrame(rows).set_index(['year','quarter']))
extension=pd.concat(external_frames,axis=1).sort_index().dropna().reset_index()
extension.to_csv(root/'external_2026_inputs.csv',index=False)
print('Separate 2026 complete quarters:',len(extension))
