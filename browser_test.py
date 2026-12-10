from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).parent
h=(p/'index.html').read_text();
for f in ['data.js','legacy.js','app.js']:
 h=h.replace(f'<script src="{f}"></script>', '<script>'+ (p/f).read_text().replace('</script','<\\/script')+'</script>')
(p.parent/'TataTracker-v1.4-Preview.html').write_text(h)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
 errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 page.add_init_script('Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v}})()})')
 page.goto('about:blank');page.set_content(h,wait_until='domcontentloaded');page.locator('[data-tab=catalog]').click(timeout=4000)
 assert page.locator('.catalog-card').count()==71
 page.locator('#search').fill('Bastogard');assert page.locator('.catalog-card').count()==1
 page.locator('.catalog-card').click();page.locator('[data-action=add]').click();assert page.locator('[data-field=stars]').count()==1
 page.locator('[data-field=starRank]').select_option('21');page.wait_for_timeout(300);page.locator('[data-field=starProgress]').fill('4');page.locator('[data-field=starProgress]').press('Tab');page.wait_for_timeout(300);assert 'Ещё 3 копий' in page.locator('.star-progress').inner_text();assert '4/7' in page.locator('.star-progress').inner_text();assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).entries.gopher.starProgress')==4;assert page.locator('.detail img').first.get_attribute('src').startswith(('https://clashofcritters.wiki.gg/','https://raw.githubusercontent.com/','https://clashofcrittersbr.github.io/')) if page.locator('.detail img').count() else True;page.locator('[data-field=stage]').select_option('2');page.wait_for_timeout(300);page.locator('[data-field=stars]').fill('36');page.locator('[data-field=stars]').press('Tab');page.wait_for_timeout(300);assert page.locator('[data-field=stars]').input_value()=='36'
 page.locator('[data-tab=inventory]').click();page.locator('[data-inv=rock-30]').fill('99');page.locator('[data-inv=rock-30]').press('Tab');page.locator('[data-tab=planner]').click();assert 'Распределение еды' in page.locator('#app').inner_text()
 page.locator('[data-tab=tools]').click();page.locator('#cFrom').fill('21');page.locator('#cTo').fill('24');page.locator('#cProgress').fill('4');assert 'До цели 17' in page.locator('#copyOutput').inner_text();page.locator('[data-ev-m="5"]').fill('12');assert page.locator('#ev5').inner_text()=='9\xa0600' or page.locator('#ev5').inner_text().replace(' ','').replace('\xa0','')=='9600'
 page.locator('[data-tab=settings]').click();page.locator('#themeSelect').select_option('light');assert page.locator('html').get_attribute('data-theme')=='light'
 page.locator('[data-tab=collection]').click();assert page.locator('.catalog-card').count()==1
 page.locator('.catalog-card').click();page.locator('summary').filter(has_text='Точный учёт еды').click();page.locator('[data-field=feed]').fill('8');page.locator('[data-field=feed]').press('Tab');page.wait_for_timeout(300)
 page.locator('[data-progress="2-0-1"]').fill('7200');page.locator('[data-progress="2-0-1"]').press('Tab');page.wait_for_timeout(300)
 page.locator('[data-progress="2-1-0"]').fill('50');page.locator('[data-progress="2-1-0"]').press('Tab');page.wait_for_timeout(300)
 assert page.locator('[data-action=evolve]').count()==1
 page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(p.parent/'TataTracker-v1.4-Preview-preview.png'))
 page.locator('summary').filter(has_text='Уточнить требования').click();page.locator('[name=stars]').fill('35');page.locator('[name=confirm]').check();page.locator('#overrideForm button[type=submit]').click();assert page.locator('[data-action=evolve]').count()==0
 assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).entries.gopher.feed')==8
 page.locator('[data-tab=tools]').click();page.locator('[name=name]').fill('Уютная ферма');page.locator('[name=date]').fill('2026-12-20');page.locator('#eventForm button').click();assert 'Уютная ферма' in page.locator('#app').inner_text()
 page.locator('[data-tab=settings]').click();assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).extras.inventory["rock-30"]')==99
 # backup import (v1) and migration
 page.locator('#importFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':b'{"version":1,"entries":{"gopher":{"stage":2,"stars":36,"feed":8,"progress":{"2-0-1":7200,"2-1-0":50}}}}'})
 page.wait_for_timeout(300);page.locator('[data-tab=collection]').click();page.locator('.catalog-card').click();assert page.locator('[data-action=evolve]').count()==1
 page.locator('[data-field=stage]').select_option('1');page.wait_for_timeout(300)
 page.locator('[data-field=trialFeed]').select_option('2');page.wait_for_timeout(300);assert page.locator('[data-field=trialFeed]').input_value()=='2'
 page.locator('[data-field=trialFeed]').select_option('3');page.wait_for_timeout(300);assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).entries.gopher.trialFeed')==3
 page.locator('[data-field=stage]').select_option('2');page.wait_for_timeout(300)
 for k,g in [('ATK','A'),('DEF','B'),('HP','C')]:
  page.locator(f'[data-grade={k}]').select_option(g);page.wait_for_timeout(300)
 assert page.locator('[data-action=evolve]').count()==0
 assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).entries.gopher.grades.HP')=='C'
 page.locator('[data-grade=HP]').select_option('B');page.wait_for_timeout(300)
 assert page.locator('[data-action=evolve]').count()==1
 assert not errors,errors
 print('PASS: Chromium mobile UI, search, collection edit, inventory, planner, event calculator, theme, readiness, local overrides, calendar, v1 backup migration; mocked storage on about:blank.');b.close()
