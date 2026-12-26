"""Live HTTP smoke, using the synthetic handoff input and real Pellet evidence."""
import json
import os
from pathlib import Path
import urllib.request

root = Path(__file__).resolve().parents[1]
body = json.loads((root / 'evaluation/acceptance/T3.json').read_text(encoding='utf-8'))['input']
url = os.environ.get('ZAKAT_URL', 'http://127.0.0.1:8000')
request = urllib.request.Request(url + '/v1/tasks/T3', json.dumps(body).encode(), {'Content-Type':'application/json'})
with urllib.request.urlopen(request, timeout=180) as response:
    result = json.load(response)
folder = root / 'evaluation/windows-native'
folder.mkdir(exist_ok=True)
(folder / 'T3-http.json').write_text(json.dumps(dict(input=body,result=result),ensure_ascii=False,indent=2),encoding='utf-8')
calc = result['assessments'][0]['calculations'][0]
assert calc['raw_result']['value'] == '65.3'
assert calc['raw_result']['unit'] == 'KG_PADDY'
assert 'P10' in calc['parameter_ids']
phases = [x for x in result['audit']['pellet'] if any(y[1:] == ['applicableRate','P10'] for y in x['observed'])]
assert phases, 'P10 must be returned by Pellet'
for phase in phases:
    assert phase['engine'] == 'Pellet' and phase['consistent'] and phase['rules'] == 55
    assert not any(y[1] == 'applicableRate' for y in phase['assertions'])
with urllib.request.urlopen(url) as response:
    assert response.status == 200 and b'<html' in response.read().lower()
print('PASS HTTP web + T3: 65.3 KG_PADDY, applicableRate P10 returned by Pellet')
