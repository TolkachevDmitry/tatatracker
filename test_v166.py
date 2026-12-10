from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, json
p=Path(__file__).parent
h=(p/'index.html').read_text()
for name in ['data.js','legacy.js','app.js']:
 h=h.replace(f'<script src="{name}"></script>', '<script>'+ (p/name).read_text().replace('</script',r'<\/script')+'</script>')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block')
 page=c.new_page(); errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 page.add_init_script('Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v}})()})')
 page.goto('about:blank');page.set_content(h,wait_until='domcontentloaded')
 page.evaluate('''()=>{for(const [id,stage,stars,starProgress,priority] of [['ashlarva',2,20,3,true],['sealing',2,21,4,true],['gopher',2,21,2,true],['kittazap',2,21,3,false],['roost',2,36,0,false]])entries[id]=cleanEntry({stage,stars,starProgress,priority,feed:4},find(id));extras.inventory.rod=3000;save();render()}''')
 def ids(group):return page.locator(f'[data-collection-group={group}] [data-open]').evaluate_all('(xs)=>xs.map(x=>x.dataset.open)')
 assert ids('favorites')==['gopher','ashlarva','sealing'],ids('favorites')
 assert ids('others')==['roost','kittazap']
 page.locator('#collectionSort').select_option('stars-desc');assert ids('favorites')==['sealing','gopher','ashlarva'];assert ids('others')==['roost','kittazap']
 page.locator('#collectionSort').select_option('stars-asc');assert ids('favorites')==['ashlarva','gopher','sealing'];assert ids('others')==['kittazap','roost']
 page.locator('[data-view=list]').click();assert page.locator('[data-collection-group=favorites] .collection-list').count()==1;assert ids('favorites')==['ashlarva','gopher','sealing']
 page.locator('[data-view=grid]').click();assert page.locator('[data-collection-group=favorites] .collection-grid').count()==1
 page.locator('#search').fill('Charflutter');assert ids('favorites')==['ashlarva'];assert not page.locator('[data-collection-group=others]').count();page.locator('#search').fill('')
 page.locator('[data-open=kittazap]').click();page.locator('[data-action=priority]').click();page.locator('[data-action=back]').click();assert 'kittazap' in ids('favorites') and 'kittazap' not in ids('others')
 page.locator('[data-open=ashlarva]').click();page.locator('[data-grade=DEF]').select_option('B');page.wait_for_timeout(350)
 assert '5/7' in page.locator('#overview').inner_text();assert '4 → 5' in page.locator('#toast').inner_text();assert page.locator('#toast').is_visible()
 assert 'Ручные буквы обновляют ступень' not in page.locator('#feeding-block').inner_text();assert 'По буквам определена ступень' not in page.locator('#feeding-block').inner_text()
 page.wait_for_timeout(2400);assert not page.locator('#toast').is_visible()
 backup=page.evaluate('localStorage.getItem("tatatracker-v2")');page.goto('about:blank');page.set_content(h,wait_until='domcontentloaded');page.evaluate('(x)=>{localStorage.setItem("tatatracker-v2",x);const saved=JSON.parse(x);entries=cleanState(saved.entries);extras=cleanExtras(saved.extras);render()}',backup)
 assert page.locator('#collectionSort').input_value()=='stars-asc';assert 'kittazap' in ids('favorites');assert page.evaluate('extras.inventory.rod')==3000
 page.locator('[data-open=ashlarva]').click();assert '5/7' in page.locator('#overview').inner_text();assert not page.locator('#toast').is_visible();assert 'Ручные буквы обновляют ступень' not in page.locator('#feeding-block').inner_text()
 assert not errors,errors
 # screenshot with actual local portraits embedded for the preview only
 page.locator('[data-action=back]').click();page.locator('#collectionSort').select_option('stars-desc')
 images={x.name:'data:image/webp;base64,'+base64.b64encode(x.read_bytes()).decode() for x in (p/'portraits').glob('*.webp')}
 page.evaluate('''async (imgs)=>{for(const im of document.querySelectorAll('img')){const name=(im.getAttribute('src')||'').split('/').pop();if(imgs[name]){im.src=imgs[name];im.loading='eager';await im.decode();im.classList.add('loaded');im.style.display='';im.previousElementSibling.style.display='none'}}}''',images)
 page.locator('nav').evaluate("el=>el.style.position='static'");page.wait_for_timeout(250);page.screenshot(path=str(p.parent/'TataTracker-v1.6.6-collection.png'),full_page=True)
 print('PASS: favorites sections, name/star sorting and partial tie-break, search, list/grid, favorite toggle, temporary toast, saved progress and sort after simulated reload; mobile Chromium; mocked storage, SW blocked.')
 b.close()
