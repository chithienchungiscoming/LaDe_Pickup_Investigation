"""Optional real-browser checks. pip install playwright; playwright install chromium.

Uses a local HTTP server and intercepts synthetic Power BI requests: no live embed.
Run from any directory. --browser accepts an existing Chromium executable.
"""
import argparse
import json
import threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def translate_path(self,path):
        if path.startswith('/project/'): path=path[len('/project'):]
        return super().translate_path(path)

def main(browser_path,output):
    output.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    results=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(**({'executable_path':browser_path} if browser_path else {}))
            for width in (1440,768,390,320):
                page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
                errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(base+'/project/')
                page.wait_for_url('**/project/dashboard/')
                assert page.locator('#report-fallback').is_visible()
                assert page.locator('iframe').count()==0
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                # Labels must neither overlap headings nor wrap into individual characters.
                for head in page.locator('.section-head').all():
                    label=head.locator('.section-count').bounding_box()
                    title=head.locator('h2').bounding_box()
                    assert label['x']+label['width']<=title['x'] or label['y']+label['height']<=title['y']
                page.keyboard.press('Tab')
                assert page.locator('.skip-link').evaluate('(e)=>e===document.activeElement')
                page.keyboard.press('Enter')
                assert page.locator('main').evaluate('(e)=>e===document.activeElement')
                assert page.evaluate('getComputedStyle(document.documentElement).scrollBehavior')=='auto'
                page.locator('summary').focus()
                page.keyboard.press('Enter')
                assert page.locator('details').get_attribute('open') is not None
                chart=page.locator('.chart-scroll')
                if width<768:
                    chart.focus();page.keyboard.press('ArrowRight');page.wait_for_timeout(200)
                    assert chart.evaluate('(e)=>e.scrollLeft')>0
                # Resolve all static local links under a project-site prefix.
                links=page.locator('a[href]').evaluate_all('(es)=>es.map(e=>e.href)')
                for url in set(links):
                    if url.startswith(base):
                        assert page.request.get(url.split('#')[0]).ok,url
                page.screenshot(path=str(output/f'desktop-{width}.png'),full_page=True)
                assert not errors,errors
                results.append({'viewport':[width,900],'overflow':False,'heading_overlap':False,
                    'keyboard_skip_and_details':'passed','reduced_motion':'passed','local_http_links':'passed','page_errors':errors})
                page.close()
            page=browser.new_page(java_script_enabled=False,viewport={'width':390,'height':844})
            page.goto(base+'/dashboard/')
            assert page.locator('#report-fallback').is_visible()
            page.close()
            for value in ('','https://example.com/view?r=invalid','https://app.powerbi.com/view?r=LOCAL_TEST_ONLY'):
                page=browser.new_page(viewport={'width':390,'height':844})
                page.route('**/site-config.js',lambda route:route.fulfill(content_type='text/javascript',body='window.LADE_CONFIG='+json.dumps({'powerBiEmbedUrl':value,'repositoryUrl':''})))
                requests=[]
                page.route('https://app.powerbi.com/**',lambda route:(requests.append(route.request.url),route.fulfill(status=503,body='Local simulated unavailable report')))
                page.goto(base+'/project/dashboard/')
                assert not requests
                if 'LOCAL_TEST_ONLY' in value:
                    page.locator('#load-report').focus();page.keyboard.press('Enter')
                    page.wait_for_function("document.querySelector('iframe') !== null")
                    assert page.locator('iframe').count()==1
                    assert page.locator('iframe').get_attribute('title')
                    assert page.locator('#open-report').is_visible()
                    assert page.locator('#embed-links a[download]').is_visible()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    page.screenshot(path=str(output/'embed-unavailable-390.png'),full_page=True)
                else:
                    assert page.locator('#report-fallback').is_visible()
                    assert page.locator('iframe').count()==0
                page.close()
            version=browser.version
            browser.close()
        result={'browser':'Chromium '+version,'viewports':results,'javascript_disabled':'passed',
            'synthetic_embed':'passed: lazy load, keyboard activation, unavailable-report escape links',
            'live_powerbi':'not tested; no URL supplied','accessibility_scope':'keyboard, semantic markup, reflow and reduced motion; no screen-reader or full WCAG audit'}
        (output/'website_checks.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps(result,indent=2))
    finally: server.shutdown();server.server_close()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser')
    parser.add_argument('--output',type=Path,default=ROOT/'validation/browser-results')
    args=parser.parse_args();main(args.browser,args.output)
