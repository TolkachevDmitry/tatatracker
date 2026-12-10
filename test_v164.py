from pathlib import Path
import base64
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).parent
h=(p/'index.html').read_text()
for f in ['data.js','legacy.js','app.js']:
 js=(p/f).read_text()
 if f=='app.js':
  # Only the test fixture uses data URIs; the shipped app retains local paths.
  for img in (p/'portraits').glob('*.webp'):
   js=js.replace('"portraits/'+img.name+'"','"data:image/webp;base64,'+base64.b64encode(img.read_bytes()).decode()+'"')
 h=h.replace(f'<script src="{f}"></script>', '<script>'+js.replace('</script',r'<\/script')+'</script>')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1,color_scheme='light')
 page=c.new_page(); errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 page.add_init_script('Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v}})()})');page.goto('about:blank');page.set_content(h,wait_until='domcontentloaded')
 cat=json.loads((p/'catalog.json').read_text()); ids={name:(l['id'],i) for l in cat for i,name in enumerate(l['forms'])}
 entries={}
 for name,stars,feed,sp in [('Seaswirl',20,4,6),('Beavervolt',21,5,3),('Orchitoria',36,7,3),('Rocker',12,3,2)]:
  id,stage=ids[name]; entries[id]={'stage':stage,'stars':stars,'feed':feed,'starProgress':sp,'trialFeed':2 if name=='Rocker' else None,'points':345 if name=='Seaswirl' else 0,'copies':0,'grades':{},'progress':{}}
 page.evaluate('(x)=>localStorage.setItem("tatatracker-v2",JSON.stringify(x))',{'entries':entries,'extras':{'theme':'light'}});page.evaluate('entries=cleanState(JSON.parse(localStorage.getItem("tatatracker-v2")).entries);extras=cleanExtras(JSON.parse(localStorage.getItem("tatatracker-v2")).extras);theme();render()')
 assert page.locator('.collection-tile').count()==4
 assert page.locator('.collection-grid').evaluate('(e)=>getComputedStyle(e).gridTemplateColumns.split(" ").length')==2
 assert '2/3' in page.locator(f'[data-open="{ids["Rocker"][0]}"]').inner_text()
 assert '4/8' in page.locator(f'[data-open="{ids["Seaswirl"][0]}"]').inner_text()
 assert page.locator('.collection-tile img').count()==4
 page.wait_for_function('Array.from(document.querySelectorAll(".collection-tile img")).every(i=>i.complete&&i.naturalWidth>0)')
 assert page.locator('.collection-tile img.loaded').count()==4
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 # no screenshot needed
 page.locator('[data-view=list]').click();assert page.locator('.collection-tile').count()==0 and page.locator('.catalog-card').count()==4
 page.evaluate('entries=cleanState(JSON.parse(localStorage.getItem("tatatracker-v2")).entries);extras=cleanExtras(JSON.parse(localStorage.getItem("tatatracker-v2")).extras);theme();render()');assert page.locator('.collection-tile').count()==0
 page.locator('[data-view=grid]').click();assert page.locator('.collection-tile').count()==4
 page.locator(f'[data-open="{ids["Seaswirl"][0]}"]').click()
 order=page.locator('#app > *').evaluate_all('(xs)=>xs.map(x=>x.id||x.className)'); assert order.index('overview')<order.index('stars-block')<order.index('feeding-block')<order.index('events-block'),order
 assert '118' in page.locator('#overview').inner_text(); assert '4/8' in page.locator('#overview').inner_text()
 assert 'Условие 1' not in page.locator('#events-block').inner_text();assert page.locator('.event-chip').count()==3
 assert '118' in page.locator('#detailStarResult').inner_text();page.locator('#detailStarTarget').select_option('21');assert '1 копий' in page.locator('#detailStarResult').inner_text()
 page.locator('#foodTarget').select_option('8');page.locator('#foodValue').select_option('10');assert '203' in page.locator('#foodResult').inner_text()
 page.locator('[data-keep=precise-food] summary').click();page.locator('[data-field=feed]').fill('5');page.locator('[data-field=feed]').press('Tab');page.wait_for_timeout(350);assert '5/8' in page.locator('#overview').inner_text();assert page.locator('#foodValue').input_value()=='10';assert page.locator('#detailStarTarget').input_value()=='21'
 scale=page.locator('[data-keep=feed-scale]');scale.locator('summary').click()
 assert scale.locator('.base-row').count()==3
 assert page.locator('.grade-grid select').evaluate_all('(xs)=>xs.map(x=>x.dataset.grade)')==['ATK','HP','DEF']
 assert scale.locator('.base-row b').evaluate_all('(xs)=>xs.map(x=>x.textContent.split(" ")[0])')==['ATK','HP','DEF']
 assert scale.locator('[data-feed-level] b').evaluate_all('(xs)=>xs.map(x=>x.textContent.split(" ")[0])')==page.evaluate('FEED_PATHS.Seaswirl.rows.slice(FEED_PATHS.Seaswirl.base_count).map(r=>r.stat)')

 assert scale.locator('[data-feed-level]').count()==16
 assert scale.locator('[data-feed-level] .feed-number').all_text_contents()==[str(i) for i in range(1,17)]
 assert scale.locator('[data-feed-level].done').count()==5
 assert 'DEF B' in page.locator('#foodTarget option[value="8"]').inner_text()
 page.locator('#foodTarget').select_option('8');assert scale.locator('.feed-target').get_attribute('data-feed-level')=='8'
 page.locator('#foodTarget').select_option('7');assert scale.locator('.feed-target').get_attribute('data-feed-level')=='7'
 page.locator('#foodTarget').select_option('8');assert scale.locator('.feed-target-label:visible').count()==1
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 scale.screenshot(path=str(p.parent/'TataTracker-v1.6.4-feeding.png'))
 page.locator('[data-field=feed]').fill('6');page.locator('[data-field=feed]').press('Tab');page.wait_for_timeout(350)
 assert scale.evaluate('(e)=>e.open') and scale.locator('[data-feed-level].done').count()==6
 assert scale.locator('.feed-target').get_attribute('data-feed-level')=='8'
 page.locator('[data-field=feed]').fill('5');page.locator('[data-field=feed]').press('Tab');page.wait_for_timeout(350)
 page.locator('[data-tab=collection]').click();assert '5/8' in page.locator(f'[data-open="{ids["Seaswirl"][0]}"]').inner_text()
 assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).entries.sealing.feed')==5
 # Reproduce the reported manual rank mismatch from Voltazar.
 page.evaluate("entries.kittazap=cleanEntry({stage:2,stars:21,starProgress:3,feed:0,grades:{ATK:'C',DEF:'C',HP:'B'},progress:{'2-0-1':123}},find('kittazap'));save();render()")
 tile=page.locator('[data-open=kittazap]');assert '—/7' in tile.inner_text();tile.click()
 assert '—/7' in page.locator('#overview').inner_text()
 assert 'Укажи текущую ступень' in page.locator('#foodResult').inner_text()
 assert page.locator('[data-grade=HP]').input_value()=='B'
 assert page.locator('[aria-label="Зомби-шутер"]').input_value()=='123'
 page.locator('[data-grade=DEF]').select_option('B');page.wait_for_timeout(300)
 assert '6/7' in page.locator('#overview').inner_text()
 assert '640' in page.locator('#foodResult').inner_text()
 assert '22' in page.locator('#foodResult').inner_text()
 page.locator('[data-keep=precise-food] summary').click();assert page.locator('[data-field=feed]').input_value()=='6'
 page.locator('[data-field=points]').fill('100');page.locator('[data-field=points]').press('Tab');page.wait_for_timeout(350)
 assert '540' in page.locator('#foodResult').inner_text()
 page.locator('[data-tab=collection]').click();assert '6/7' in tile.inner_text()
 assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).entries.kittazap.grades.HP')=='B'
 assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).entries.kittazap.progress["2-0-1"]')==123
 # Charflutter: one manual letter changes the level and the calculator.
 page.evaluate("entries.ashlarva=cleanEntry({stage:2,stars:20,feed:4,grades:{DEF:'C'}},find('ashlarva'));save();render()")
 tile=page.locator('[data-open=ashlarva]');assert '4/7' in tile.inner_text();tile.click()
 assert '1 620' in page.locator('#foodResult').inner_text().replace('\xa0',' ')
 page.locator('[data-grade=DEF]').select_option('B');page.wait_for_timeout(350)
 assert '5/7' in page.locator('#overview').inner_text()
 assert '1 180' in page.locator('#foodResult').inner_text().replace('\xa0',' ')
 assert page.locator('[data-grade=HP] option:checked').inner_text()=='Авто: C'
 assert page.evaluate('JSON.parse(localStorage.getItem("tatatracker-v2")).entries.ashlarva.feed')==5
 page.locator('[data-tab=collection]').click();assert '5/7' in tile.inner_text()
 # Voltazar: manual inputs from zero step, with remaining inputs on Auto.
 page.evaluate("entries.kittazap=cleanEntry({stage:2,stars:21,feed:0,grades:{}},find('kittazap'));save();render()")
 tile=page.locator('[data-open=kittazap]');tile.click()
 for stat,grade in [('ATK','C'),('HP','C'),('DEF','B')]:
  page.locator('[data-grade='+stat+']').select_option(grade);page.wait_for_timeout(300)
 assert '5/7' in page.locator('#overview').inner_text()
 assert '1 180' in page.locator('#foodResult').inner_text().replace('\xa0',' ')
 page.locator('[data-grade=HP]').select_option('B');page.wait_for_timeout(350)
 assert '6/7' in page.locator('#overview').inner_text()
 assert '640' in page.locator('#foodResult').inner_text()
 page.locator('[data-tab=collection]').click();assert '6/7' in tile.inner_text()
 page.locator('[data-tab=inventory]').click();assert 'Зомби-шутер' in page.locator('#app').inner_text()
 assert not errors,errors
 print('PASS: ATK HP DEF order, unchanged upgrade order, numbered feeding scale, base rows, calculator target highlight, open state, mobile grid, list preference, detail order, event chips, exact star and food calculations, storage writes, local portrait data (inline fixture). HTTP/PWA not tested.')
 b.close()
