import sys, unittest, tempfile, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import build as b
T='2026-11-30T00:00:00+00:00'
def fixture_html():
    def c(path,title):return f'<article class="sil-card"><a class="sil-card-title" href="{path}">{title}</a><div class="sil-card-meta">Test meta</div><p>Test summary</p></article>'
    return ''.join(c(f'ai-security/test-{i}/',f'Test article {i}') for i in range(6))+c('monthly/2026-10/','October')+c('quarterly/2026-q3/','Q3')
def fixture_summary():
    def c(path,title):return {'path':path,'title':title,'meta':'Test meta','summary':'Test summary'}
    return {'schema_version':'1.0','articles':[c(f'ai-security/test-{i}/',f'Test article {i}') for i in range(6)],'monthly':c('monthly/2026-10/','October'),'quarterly':c('quarterly/2026-q3/','Q3')}
def loaders():
    return {'sil':lambda:b.sil_summary_data(fixture_summary(),{'schema_version':'1.1','articles':{'ai-security/test-0/':{'actors':[],'techniques':['T1078','T1190'],'cves':['CVE-2026-12345']}}}), 'kev':lambda:b.vid_data({'metadata':{'generatedAt':T},'vulnerabilities':[{'cveID':'CVE-2026-12345','dateAdded':'2026-11-29'}]},True),'emerging':lambda:b.vid_data({'metadata':{'generatedAt':T},'vulnerabilities':[{}]*2},False),'tid':lambda:b.tid_data({'meta':{'generated_at':T,'collection_version':'test'},'actors':[{}],'techniques':[{},{}]})}
def fail():raise ValueError('test failure')
class Tests(unittest.TestCase):
    def test_success(self):
        s=b.validate(b.collect(None,loaders(),T));self.assertEqual(s['sources']['kev']['data']['count'],1);self.assertEqual(len(s['sources']['sil']['data']['articles']),6)
    def test_retention(self):
        s=b.collect(None,loaders(),T);l=loaders();l['kev']=fail;new=b.validate(b.collect(s,l,'2026-12-01T00:00:00+00:00'));self.assertEqual(new['sources']['kev']['status'],'retained');self.assertEqual(new['sources']['kev']['checked_at'],T);self.assertEqual(new['sources']['kev']['data'],s['sources']['kev']['data']);self.assertEqual(new['sources']['tid']['status'],'fetched')
    def test_initial_failure(self):
        l=loaders();l['tid']=fail
        with self.assertRaises(RuntimeError):b.collect(None,l,T)
    def test_placeholder(self):
        with self.assertRaises(ValueError):b.vid_data({'metadata':{'placeholder':True},'vulnerabilities':[]},True)
        with self.assertRaises(ValueError):b.tid_data({'meta':{'placeholder':True},'actors':[],'techniques':[]})
    def test_sil_schema_change(self):
        with self.assertRaises(ValueError):b.sil_data('<html></html>',{'schema_version':'1.1','articles':{}})
        with self.assertRaises(ValueError):b.sil_data(fixture_html(),{'schema_version':'2.0','articles':{}})
    def test_category_navigation_cards_are_excluded(self):
        nav='<div class="sil-cards sil-category-cards"><article class="sil-card"><a class="sil-card-title" href="ai-security/">AI Security</a><p>Category navigation</p></article></div>'
        result=b.sil_data(nav+fixture_html(),{'schema_version':'1.1','articles':{}})
        self.assertEqual(len(result['articles']),6)
        self.assertEqual(result['articles'][0]['title'],'Test article 0')
        self.assertEqual(result['monthly']['title'],'October')
        self.assertEqual(result['quarterly']['title'],'Q3')
    def test_missing_metadata_on_intelligence_card_is_rejected(self):
        html=fixture_html().replace('<div class="sil-card-meta">Test meta</div>','',1)
        with self.assertRaises(ValueError):
            b.sil_data(html,{'schema_version':'1.1','articles':{}})
    def test_summary_matches_legacy(self):
        ctx={'schema_version':'1.1','articles':{'ai-security/test-0/':{'actors':[],'techniques':['T1078','T1190'],'cves':['CVE-2026-12345']}}}
        self.assertEqual(b.sil_summary_data(fixture_summary(),ctx),b.sil_data(fixture_html(),ctx))
    def test_summary_rejects_invalid_records(self):
        ctx={'schema_version':'1.1','articles':{}}
        for bad in ['../draft/','ai-security/test-0/?secret=1','https://example.org/','ai-security/../draft/']:
            data=fixture_summary();data['articles'][0]['path']=bad
            with self.subTest(bad=bad),self.assertRaises(ValueError):b.sil_summary_data(data,ctx)
        data=fixture_summary();data['articles'][1]=data['articles'][0]
        with self.assertRaises(ValueError):b.sil_summary_data(data,ctx)
        data=fixture_summary();data['articles'][0]['draft']='private'
        with self.assertRaises(ValueError):b.sil_summary_data(data,ctx)
        data=fixture_summary();data['schema_version']='2.0'
        with self.assertRaises(ValueError):b.sil_summary_data(data,ctx)
        data=fixture_summary();data['articles'].pop()
        with self.assertRaises(ValueError):b.sil_summary_data(data,ctx)
    def test_summary_context_schema_rejected(self):
        for ctx in [{'schema_version':'2.0','articles':{}},{'schema_version':'1.1','articles':{'ai-security/test-0/':{'actors':'G0032'}}}]:
            with self.assertRaises(ValueError):b.sil_summary_data(fixture_summary(),ctx)
    def test_legacy_snapshot_source_retention_and_migration(self):
        old=b.collect(None,loaders(),T)
        old['sources']['sil']['source']=b.SIL
        b.validate(old)
        l=loaders();l['sil']=fail
        retained=b.validate(b.collect(old,l,T))
        self.assertEqual(retained['sources']['sil']['source'],b.SIL)
        self.assertEqual(retained['sources']['sil']['status'],'retained')
        self.assertEqual(retained['sources']['sil']['data'],old['sources']['sil']['data'])
        fresh=b.validate(b.collect(retained,loaders(),T))
        self.assertEqual(fresh['sources']['sil']['source'],b.SIL_SUMMARY)
        self.assertEqual(fresh['sources']['sil']['status'],'fetched')
    def test_unsafe_url(self):
        for u in ['javascript:alert(1)','https://bad.example/','../other/']:
            with self.assertRaises(ValueError):b.safe_link(u)
    def test_render(self):
        s=b.collect(None,loaders(),T);s['sources']['sil']['data']['articles'][0]['title']='</script><script>bad()</script>'
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);b.render(s,p);self.assertEqual(json.loads((p/'data/snapshot.json').read_text()),s);self.assertNotIn('</script><script>bad()', (p/'index.html').read_text())
if __name__=='__main__':unittest.main()
