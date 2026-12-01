"""Optional local UI smoke test. Requires playwright and Chromium."""
import os, tempfile
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
import test_build as t
s=t.b.collect(None,t.loaders(),t.T); l=t.loaders();l['kev']=t.fail;s=t.b.collect(s,l,'2026-12-01T00:00:00+00:00')
with tempfile.TemporaryDirectory() as d:
    t.b.render(s,Path(d));html=(Path(d)/'index.html').read_text()
    with sync_playwright() as p:
        opts={'args':['--no-sandbox']}
        if os.environ.get('CHROMIUM_PATH'): opts['executable_path']=os.environ['CHROMIUM_PATH']
        browser=p.chromium.launch(**opts);page=browser.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html)
        assert page.locator('.article').count()==6;assert page.locator('#kev-count').inner_text()=='1';assert '前回値を保持' in page.locator('#vid-state').inner_text();assert page.locator('#em-count').inner_text()=='2';assert page.locator('#tech-count').inner_text()=='2'
        q=parse_qs(urlparse(page.locator('.article .ctx').first.get_attribute('href')).query);assert q['technique']==['T1078','T1190'] and 'entity' not in q
        for w,h in [(1280,720),(1366,768),(1920,1080),(390,844),(360,780)]:
            page.set_viewport_size({'width':w,'height':h});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.locator('#theme').click();assert page.locator('body').evaluate("e=>e.classList.contains('dark')");page.locator('button[data-font-size=large]').click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.locator('button[data-font-size=standard]').click();page.locator('#theme').click()
        page.evaluate("window.fetch=async()=>({ok:false,status:503})");page.locator('#refresh').click();page.wait_for_function("!document.getElementById('refresh').disabled");assert page.locator('#kev-count').inner_text()=='1';assert '再取得失敗' in page.locator('#snapshot-status').inner_text();assert not errors,errors
        browser.close()
        print('Browser smoke test: PASS')
