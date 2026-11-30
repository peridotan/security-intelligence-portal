"""One-time migration gate while SIL still publishes the legacy homepage cards."""
import json, sys, re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import build as b

def normalize(data):
    result=[]
    for row in data['articles']+[data['monthly'],data['quarterly']]:
        x=dict(row)
        x['url']=x['url'].removesuffix('index.html')
        for k in ('title','meta','summary'):
            x[k]=re.sub(r'\s+',' ',x[k]).strip()
        result.append(x)
    return result

context=b.jget(b.SIL+'assets/context-index.json')
legacy=b.sil_data(b.get(b.SIL),context)
current=b.sil_summary_data(b.jget(b.SIL_SUMMARY),context)
assert normalize(legacy)==normalize(current), 'HTML and summary records differ; migration blocked'
print('PASS eight SIL records and all context IDs match legacy HTML')
snapshot=json.loads((Path(sys.argv[1])/'data/snapshot.json').read_text())
source=snapshot['sources']['sil']
assert source['status']=='fetched' and source['source']==b.SIL_SUMMARY,'SIP did not fetch the new public JSON'
assert normalize(source['data'])==normalize(current),'Generated snapshot does not match public summary'
print('PASS generated SIP snapshot uses new public JSON')
