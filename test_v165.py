from pathlib import Path
from playwright.sync_api import sync_playwright
import json,mimetypes
p=Path(__file__).parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
 page=c.new_page(); errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 h=(p/'index.html').read_text()
 for name in ['data.js','legacy.js','app.js']:
  h=h.replace(f'<script src="{name}"></script>', '<script>'+ (p/name).read_text().replace('</script',r'<\/script')+'</script>')
 page.add_init_script('Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v}})()})')
 page.goto('about:blank');page.set_content(h,wait_until='domcontentloaded')
 page.evaluate('''()=>{entries.ashlarva=cleanEntry({stage:2,stars:20,feed:4,grades:{DEF:'C'}},find('ashlarva'));entries.sealing=cleanEntry({stage:2,stars:20,feed:4,progress:{'2-0-0':2000}},find('sealing'));extras.inventory={'fire-30':20,'fire-10':10,'fire-5':4,cookie:10,rod:3000,torch:7000,balloons:10000,wish:9};save();render()}''')
 page.locator('[data-open=ashlarva]').click()
 page.locator('[data-grade=DEF]').select_option('B');page.wait_for_timeout(350)
 assert '5/7' in page.locator('#overview').inner_text()
 assert page.locator('#toast').is_visible() and '4 → 5' in page.locator('#toast').inner_text()
 txt=page.locator('#foodResult').inner_text().replace('\xa0',' ')
 assert '1 180' in txt and '730' in txt and '450' in txt and '+30 · 20 шт.' in txt,txt
 assert 'Универсальные боксы' in page.locator('#detailStarResult').inner_text()
 page.wait_for_timeout(2400);assert not page.locator('#toast').is_visible()
 backup=page.evaluate('localStorage.getItem("tatatracker-v2")');page.goto('about:blank');page.set_content(h,wait_until='domcontentloaded');page.evaluate('(x)=>{localStorage.setItem("tatatracker-v2",x);const saved=JSON.parse(x);entries=cleanState(saved.entries);extras=cleanExtras(saved.extras);render()}',backup);page.locator('[data-open=ashlarva]').click()
 assert '5/7' in page.locator('#overview').inner_text() and not page.locator('#toast').is_visible()
 assert 'По буквам определена ступень' not in page.locator('#feeding-block').inner_text()
 assert '1 180' in page.locator('#foodResult').inner_text().replace('\xa0',' ')
 page.locator('[data-tab=collection]').click();page.locator('[data-open=sealing]').click()
 txt=page.locator('#events-block').inner_text().replace('\xa0',' ')
 assert '3 000' in txt and '1 000' in txt and '7 000' in txt and '30 000' in txt,txt
 assert page.locator('[data-progress="2-0-0"]').input_value()=='2000'
 assert page.evaluate('status(find("sealing"),entries.sealing).groups[0]')==False
 page.locator('[data-tab=inventory]').click();page.locator('[data-inv=rod]').fill('4500');page.locator('[data-inv=rod]').press('Tab')
 page.locator('[data-tab=collection]').click();page.locator('[data-open=sealing]').click()
 txt=page.locator('#events-block').inner_text().replace('\xa0',' ')
 assert '4 500' in txt and 'Запаса хватает' in txt,txt
 assert page.locator('[data-progress="2-0-0"]').input_value()=='2000'
 assert not errors,errors
 print('PASS: transient notification, simulated storage reload, inventory food deficit, event stock and alternatives, inventory edit reflected, no auto-completion, universal boxes display. Chromium inline fixture with mocked localStorage; SW disabled.')
 b.close()
