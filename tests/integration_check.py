"""Release gate: actual browser navigation into the public sibling tools."""
import json, re, sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright, expect

site=Path(sys.argv[1] if len(sys.argv)>1 else 'site')
snapshot=json.loads((site/'data/snapshot.json').read_text(encoding='utf-8'))
html=(site/'index.html').read_text(encoding='utf-8')
base='https://peridotan.github.io/'
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':1366,'height':768}, locale='ja-JP')
    page=context.new_page()
    page.set_default_timeout(30000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def reset():
        page.goto('about:blank')
        page.set_content(html)
        expect(page.locator('.articles .article')).to_have_count(6)
    def nav(locator, path):
        with page.expect_navigation(wait_until='domcontentloaded',timeout=60000) as result:
            locator.click()
        response=result.value
        assert response and response.ok, f'Navigation failed: {path}'
        assert page.url.startswith(base+path),page.url
    def ready_tid():
        expect(page.locator('#load-status')).to_contain_text('MITRE ATT&CK Enterprise data loaded',timeout=60000)
    reset()
    # All three actual sibling tabs.
    for i,path in enumerate(['security-intelligence-library/','threat-investigation-dashboard/','vulnerability-intelligence-dashboard/']):
        reset()
        nav(page.locator('[data-suite-key]').nth(i+1),path)
        if i==1: ready_tid()
        if i==2: expect(page.locator('#load-status')).to_contain_text('Emerging loaded',timeout=60000)
        print('PASS route',path,flush=True)
    reset()
    nav(page.locator('#environment-settings-link'),'threat-investigation-dashboard/')
    ready_tid()
    assert urlparse(page.url).fragment=='my-environment'
    assert not urlparse(page.url).query
    expect(page.locator('#shared-env-state')).to_be_visible()
    expect(page.locator('#environment-product-add')).to_be_visible()
    print('PASS direct Environment Profile editor entry',flush=True)
    # Check actual published article/review/archive URLs (not third-party legal URLs or raw JSON).
    reset()
    urls=page.locator('.article-title,.review .title,.review .ctx').evaluate_all('xs=>[...new Set(xs.map(x=>x.href))]')
    assert len(urls)>=10
    for url in urls:
        assert url.startswith(base+'security-intelligence-library/')
        response=context.request.get(url,timeout=45000)
        assert response.ok, f'{response.status}: {url}'
        response.dispose()
    print(f'PASS SIL article/review/archive links {len(urls)}',flush=True)
    # Use an actual KEV CVE from the generated data, not invented test data.
    recent=snapshot['sources']['kev']['data']['recent']
    assert recent,'No recent KEV entry for integration check'
    cve=recent[0]['id']
    reset()
    page.locator('#cve').fill(cve)
    nav(page.locator('#cve-form button'),'vulnerability-intelligence-dashboard/')
    expect(page.locator('#external-launch-context')).to_contain_text(cve,timeout=60000)
    expect(page.locator('#external-launch-context')).to_contain_text('1/1 CVEs found',timeout=60000)
    expect(page.locator('#scope-context')).to_contain_text('PORTAL CVE CONTEXT')
    assert parse_qs(urlparse(page.url).query).get('cve')==[cve]
    print('PASS VID CVE search and context filter',cve,flush=True)
    # The known entity identifiers are documented in Suite Integration Contract v1.0.
    for kind,ident in [('actor','G0032'),('technique','T1078'),('software','S1242')]:
        reset()
        page.locator('#entity-type').select_option(kind)
        page.locator('#entity-id').fill(ident)
        nav(page.locator('#tid-form button'),'threat-investigation-dashboard/')
        ready_tid()
        expect(page.locator('#investigation-query')).to_have_value(ident)
        expect(page.locator('#investigation-result-status')).to_have_text('WAITING')
        expect(page.locator('#investigation-start')).to_be_enabled()
        page.locator('#investigation-start').click()
        expect(page.locator('#investigation-result-status')).to_have_text('RESULT',timeout=30000)
        print('PASS TID entity preselection and explicit investigation',kind,ident,flush=True)
    # Current articles may not always contain multiple Technique context values.
    reset()
    context_links=page.locator('.article .ctx').evaluate_all('xs=>xs.map(x=>x.href)')
    multi=next((url for url in context_links if len(parse_qs(urlparse(url).query).get('technique',[]))>1 and 'entity' not in parse_qs(urlparse(url).query)),None)
    if multi:
        ids=parse_qs(urlparse(multi).query)['technique']
        loc=page.locator('.article .ctx').filter(has_text='関連ATT&CK')
        for i in range(loc.count()):
            if loc.nth(i).get_attribute('href')==multi:
                nav(loc.nth(i),'threat-investigation-dashboard/')
                break
        ready_tid()
        for ident in ids:
            expect(page.locator('#external-launch-context .external-context-entity').filter(has_text=re.compile('^'+re.escape(ident)+'$'))).to_be_visible()
        expect(page.locator('#investigation-result-status')).to_have_text('WAITING')
        assert 'entity' not in parse_qs(urlparse(page.url).query)
        print('PASS multi-Technique handoff without automatic investigation',flush=True)
    else:
        print('SKIP multi-Technique live handoff: no matching current article (fixture QA covers URL generation)',flush=True)
    assert not errors, errors
    browser.close()
print('Live sibling-site integration QA: PASS')
