"""Pre-deploy browser QA using the generated public data snapshot."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

site = Path(sys.argv[1] if len(sys.argv)>1 else 'site')
snapshot = json.loads((site/'data/snapshot.json').read_text(encoding='utf-8'))
html = (site/'index.html').read_text(encoding='utf-8')
errors = []
with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':1366,'height':768}, locale='ja-JP')
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content(html)
    page.evaluate('document.fonts.ready')
    assert page.locator('.article').count() == 6
    assert page.locator('.review-grid .review').count() == 2
    assert page.locator('.prototype').inner_text() == 'v1.0.2'
    links=page.locator('.suite-topbar-links [data-suite-key]')
    assert links.count()==4
    assert links.evaluate_all('xs=>xs.map(a=>a.dataset.suiteKey)')==['portal','library','investigate','vulnerability']
    assert page.locator('.suite-topbar-links [aria-current=page]').get_attribute('data-suite-key')=='portal'
    for key, field, selector in [('kev','count','#kev-count'),('emerging','count','#em-count'),('tid','actors','#actor-count'),('tid','techniques','#tech-count')]:
        value = snapshot['sources'][key]['data'][field]
        assert int(page.locator(selector).inner_text().replace(',','')) == value
    for w,h in [(1280,720),(1366,768),(1920,1080),(390,844),(360,780)]:
        page.set_viewport_size({'width':w,'height':h})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), f'horizontal overflow at {w}x{h}'
        for link in links.all():
            rect=link.bounding_box()
            assert rect and rect['x']>=0 and rect['x']+rect['width']<=w+1
            assert link.evaluate('e=>e.scrollWidth<=e.clientWidth+2')
        if w>=1280:
            bottom=page.locator('main').evaluate('e=>Math.ceil(e.getBoundingClientRect().bottom)')
            assert bottom<=h, f'main bottom {bottom}px > {h}px at {w}x{h}'
            for sel in ['.articles .article:last-child','.review-grid','#cve-form','#tid-form']:
                rect=page.locator(sel).bounding_box()
                assert rect and rect['y']>=0 and rect['y']+rect['height']<=h, f'{sel} clipped at {w}x{h}'
        print(f'PASS viewport {w}x{h}', flush=True)
    page.set_viewport_size({'width':1366,'height':768})
    page.locator('#theme').click()
    assert page.locator('body').evaluate("e=>e.classList.contains('dark')")
    page.locator('#font').click()
    assert page.locator('body').evaluate("e=>e.classList.contains('large')")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.locator('#font').click()
    page.locator('#theme').click()
    # Format validation and URL handoff are tested without opening external sites.
    page.locator('#cve').fill('INVALID')
    page.locator('#cve-form button').click()
    assert page.locator('#cve-error').is_visible()
    page.locator('#entity-id').fill('INVALID')
    page.locator('#tid-form button').click()
    assert page.locator('#tid-error').is_visible()
    assert page.evaluate("new URL(cveURL('CVE-2026-12345')).searchParams.get('cve')")=='CVE-2026-12345'
    assert page.evaluate("new URL(entityURL('technique','T1078.001')).searchParams.get('entity')")=='technique:T1078.001'
    page.evaluate("window.fetch=async()=>({ok:false,status:503})")
    before=page.locator('#kev-count').inner_text()
    page.locator('#refresh').click()
    page.wait_for_function("!document.getElementById('refresh').disabled")
    assert page.locator('#kev-count').inner_text()==before
    assert '再取得失敗' in page.locator('#snapshot-status').inner_text()
    assert not errors, errors
    browser.close()
print('Production snapshot browser QA: PASS')
