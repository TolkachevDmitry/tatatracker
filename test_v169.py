from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).parent
h=(p/'index.html').read_text()
for name in ['data.js','legacy.js','app.js']:
 h=h.replace(f'<script src="{name}"></script>', '<script>'+ (p/name).read_text().replace('</script',r'<\/script')+'</script>')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
 page=c.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 page.add_init_script('Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v}})()})')
 page.goto('about:blank');page.set_content(h,wait_until='domcontentloaded')
 page.evaluate('''()=>{for(const [id,stars,feed] of [['ashlarva',36,7],['gopher',21,8],['kittazap',36,7]])entries[id]=cleanEntry({stage:2,stars,feed},find(id));save();render()}''')
 tile=page.locator('[data-open=ashlarva]');assert 'Готов к эволюции' in tile.inner_text();assert 'В развитии' in page.locator('[data-open=gopher]').inner_text()
 assert page.locator('.stat').filter(has_text='К эволюции').locator('b').inner_text()=='2'
 page.locator('[data-view=list]').click();assert 'Готов к эволюции' in tile.inner_text()
 tile.click();assert 'Готов к эволюции' in page.locator('#overview').inner_text();assert page.locator('[data-action=evolve]').count()==0
 assert page.locator('#overview.is-ready').count()==1
 page.evaluate('''()=>{const l=find(selected),e=entries[selected];l.steps[e.stage].groups.forEach((g,i)=>e.progress[`${e.stage}-${i}-0`]=g[0].target);save();render()}''')
 assert 'Готов к эволюции' in page.locator('#overview').inner_text();assert page.locator('[data-action=evolve]').count()==1
 page.locator('[data-action=back]').click();assert page.locator('.stat').filter(has_text='К эволюции').locator('b').inner_text()=='2';assert 'Готов к эволюции' in tile.inner_text()
 page.locator('[data-tab=planner]').click();assert page.locator('[data-open]').evaluate_all('(xs)=>xs.map(x=>x.dataset.open)')[:3]==['ashlarva','kittazap','gopher']
 assert not errors,errors
 print('PASS: mobile grid/list, preparation count, detail status, evolve gate, stable status after event completion and planner ordering; simulated storage, SW blocked')
 b.close()
