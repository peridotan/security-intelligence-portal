"""Build a public-only portal snapshot. No secrets or private data are requested."""
import argparse, json, re, sys
from pathlib import Path
from shutil import copyfile
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
BASE='https://peridotan.github.io/'
SIL=BASE+'security-intelligence-library/'
VID=BASE+'vulnerability-intelligence-dashboard/'
TID=BASE+'threat-investigation-dashboard/'
PORTAL=BASE+'security-intelligence-portal/'
SIL_SUMMARY=SIL+'assets/portal-summary.json'
URLS={'sil':SIL_SUMMARY,'kev':VID+'data/exploited.json','emerging':VID+'data/emerging.json','tid':TID+'data/dashboard.json'}
CVE=re.compile(r'CVE-\d{4}-\d{4,}$')
def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def get(url):
    with urlopen(Request(url,headers={'User-Agent':'Security-Intelligence-Portal/0.2','Accept':'application/json,text/html'}),timeout=35) as r:
        if not r.geturl().startswith(BASE): raise ValueError('Unexpected redirect')
        data=r.read(80_000_001)
        if len(data)>80_000_000: raise ValueError('Response exceeds limit')
        return data.decode('utf-8')
def jget(url): return json.loads(get(url))
def date(value):
    if not isinstance(value,str): raise ValueError('Missing timestamp')
    d=datetime.fromisoformat(value.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('Missing timezone')
    return d.isoformat()
def safe_link(href):
    u=urljoin(SIL,href); p=urlsplit(u)
    if not u.startswith(SIL) or p.query or p.fragment or p.username or p.password: raise ValueError('Unsupported SIL URL')
    return u
def card(x):
    a=x.select_one('.sil-card-title'); m=x.select_one('.sil-card-meta'); p=x.select_one('p')
    if not a or not m: raise ValueError('Card structure changed')
    return {'title':a.get_text(' ',strip=True),'url':safe_link(a['href']),'meta':m.get_text(' ',strip=True),'summary':p.get_text(' ',strip=True) if p else ''}
def sil_data(html,context):
    soup=BeautifulSoup(html,'html.parser')
    # Category navigation cards are not intelligence articles and have no card metadata.
    cards=[card(x) for x in soup.select('article.sil-card') if x.select_one('.sil-card-title') and not x.find_parent(class_='sil-category-cards')]
    categories=('ai-security/','cybersecurity/','identity-security/','regulation/','risk-management/')
    articles=[x for x in cards if x['url'][len(SIL):].startswith(categories)][:6]
    monthly=[x for x in cards if re.fullmatch(r'monthly/\d{4}-\d{2}/(?:index\.html)?',x['url'][len(SIL):])]
    quarterly=[x for x in cards if re.fullmatch(r'quarterly/\d{4}-q[1-4]/(?:index\.html)?',x['url'][len(SIL):])]
    if len(articles)!=6 or len({x['url'] for x in articles})!=6 or not monthly or not quarterly: raise ValueError('Expected SIL cards missing')
    if context.get('schema_version')!='1.1' or not isinstance(context.get('articles'),dict): raise ValueError('Context index schema changed')
    for x in articles:
        key=x['url'][len(SIL):].removesuffix('index.html'); c=context['articles'].get(key,{})
        x['context']={k:[v for v in c.get(k,[]) if isinstance(v,str) and re.fullmatch(p,v)] for k,p in [('actors',r'G\d{4}'),('techniques',r'T\d{4}(?:\.\d{3})?'),('cves',r'CVE-\d{4}-\d{4,}')]}
    return {'articles':articles,'monthly':monthly[0],'quarterly':quarterly[0]}
def sil_summary_data(summary,context):
    """Consume stable public records; never parse the SIL homepage at runtime."""
    if not isinstance(summary,dict) or set(summary)!={'schema_version','articles','monthly','quarterly'} or summary['schema_version']!='1.0':
        raise ValueError('Invalid SIL summary schema')
    if not isinstance(summary['articles'],list) or len(summary['articles'])!=6:
        raise ValueError('Expected six SIL themes')
    if not isinstance(context,dict) or context.get('schema_version')!='1.1' or not isinstance(context.get('articles'),dict):
        raise ValueError('Context index schema changed')
    seen=set()
    def convert(row,pattern):
        fields={'path','title','meta','summary'}
        if not isinstance(row,dict) or set(row)!=fields or any(not isinstance(row[k],str) for k in fields):
            raise ValueError('Invalid SIL summary record')
        path=row['path']
        if not re.fullmatch(pattern,path) or path in seen or not row['title'].strip() or not row['meta'].strip():
            raise ValueError('Invalid or duplicate SIL summary path')
        seen.add(path)
        return {'url':safe_link(path),**{k:row[k] for k in ('title','meta','summary')}}
    articles=[convert(row,r'(?:ai-security|cybersecurity|identity-security|regulation|risk-management)/[a-z0-9][a-z0-9_-]*/') for row in summary['articles']]
    monthly=convert(summary['monthly'],r'monthly/\d{4}-(?:0[1-9]|1[0-2])/')
    quarterly=convert(summary['quarterly'],r'quarterly/\d{4}-q[1-4]/')
    for row in articles:
        c=context['articles'].get(row['url'][len(SIL):],{})
        if not isinstance(c,dict):
            raise ValueError('Invalid article context')
        row['context']={}
        for k,p in [('actors',r'G\d{4}'),('techniques',r'T\d{4}(?:\.\d{3})?'),('cves',r'CVE-\d{4}-\d{4,}')]:
            values=c.get(k,[])
            if not isinstance(values,list) or any(not isinstance(v,str) or not re.fullmatch(p,v) for v in values):
                raise ValueError('Invalid article context identifiers')
            row['context'][k]=values
    return {'articles':articles,'monthly':monthly,'quarterly':quarterly}

def vid_data(d,kev):
    m=d.get('metadata',{}); rows=d.get('vulnerabilities')
    if m.get('placeholder') or not isinstance(rows,list) or not rows: raise ValueError('Missing or placeholder VID data')
    out={'count':len(rows),'generated_at':date(m.get('generatedAt'))}
    if kev:
        out['recent']=[{'id':x['cveID'],'date':x['dateAdded']} for x in sorted((r for r in rows if isinstance(r,dict) and CVE.fullmatch(str(r.get('cveID',''))) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(r.get('dateAdded','')))),key=lambda x:x['dateAdded'],reverse=True)[:3]]
    return out
def tid_data(d):
    m=d.get('meta',{}); a=d.get('actors'); t=d.get('techniques')
    if m.get('placeholder') or not isinstance(a,list) or not a or not isinstance(t,list) or not t: raise ValueError('Missing or placeholder TID data')
    return {'actors':len(a),'techniques':len(t),'version':str(m.get('collection_version') or m.get('attack_spec_version') or '不明'),'generated_at':date(m.get('generated_at'))}
def collect(previous, loaders, attempted_at=None):
    attempted_at=attempted_at or now(); result={'schema_version':'1.0','attempted_at':attempted_at,'sources':{}}
    for key,load in loaders.items():
        try: result['sources'][key]={'status':'fetched','checked_at':attempted_at,'source':URLS[key],'data':load()}
        except Exception as exc:
            old=(previous or {}).get('sources',{}).get(key,{})
            if old.get('data') is None: raise RuntimeError(f'{key}: no verified fallback ({type(exc).__name__})') from exc
            result['sources'][key]={'status':'retained','checked_at':old['checked_at'],'source':old['source'],'data':old['data'],'error':type(exc).__name__}
    return result
def validate(s):
    if s.get('schema_version')!='1.0' or set(s.get('sources',{}))!=set(URLS): raise ValueError('Invalid snapshot schema')
    date(s['attempted_at'])
    for k,v in s['sources'].items():
        allowed_sources={URLS[k],SIL} if k=='sil' else {URLS[k]}
        if v['source'] not in allowed_sources or v['status'] not in ('fetched','retained'): raise ValueError('Invalid source')
        date(v['checked_at']); d=v['data']
        if k=='sil':
            if len(d['articles'])!=6: raise ValueError('Invalid article count')
            for c in d['articles']+[d['monthly'],d['quarterly']]:
                if safe_link(c['url'])!=c['url'] or not all(isinstance(c[x],str) for x in ('title','meta','summary')): raise ValueError('Invalid card')
        else:
            date(d['generated_at'])
            for n in (['count'] if k!='tid' else ['actors','techniques']):
                if type(d[n]) is not int or d[n]<=0: raise ValueError('Invalid count')
    return s
def render(snapshot,out):
    validate(snapshot); out.mkdir(parents=True,exist_ok=True); (out/'data').mkdir(exist_ok=True)
    payload=json.dumps(snapshot,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    template=(ROOT/'template.html').read_text(); html=template.replace('/* SNAPSHOT */null',payload)
    if html==template: raise ValueError('Missing snapshot insertion point')
    (out/'sis-design').mkdir(exist_ok=True)
    copyfile(ROOT/'sis-design/suite-ui-overlay-v1.0.0-rc2.css',out/'sis-design/suite-ui-overlay-v1.0.0-rc2.css')
    (out/'index.html').write_text(html,encoding='utf-8');(out/'data/snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=ROOT/'site');p.add_argument('--previous',type=Path);p.add_argument('--fixture',type=Path);a=p.parse_args()
    if a.fixture: snapshot=validate(json.loads(a.fixture.read_text()))
    else:
        previous=None
        if a.previous: previous=validate(json.loads(a.previous.read_text()))
        else:
            try: previous=validate(jget(PORTAL+'data/snapshot.json'))
            except HTTPError as e:
                if e.code!=404: raise
            # Other errors must abort: never overwrite an existing unknown snapshot.
        loaders={'sil':lambda:sil_summary_data(jget(SIL_SUMMARY),jget(SIL+'assets/context-index.json')),'kev':lambda:vid_data(jget(URLS['kev']),True),'emerging':lambda:vid_data(jget(URLS['emerging']),False),'tid':lambda:tid_data(jget(URLS['tid']))}
        snapshot=collect(previous,loaders)
    render(snapshot,a.output)
    print({k:v['status'] for k,v in snapshot['sources'].items()})
if __name__=='__main__': main()
